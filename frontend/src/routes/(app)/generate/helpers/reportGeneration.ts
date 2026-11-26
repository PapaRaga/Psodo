// src/lib/helpers/reportGeneration.ts
import { get } from 'svelte/store';
import { reportId, reportPhase, reportProgress } from '$lib/stores/report';
import type {
	ReportGenInputs,
	ReportGenDeps,
	ReportGenResponse,
	ReportGenStatusResponse,
	GenerationTaskResponse
} from '$lib/types/reportGen';

const POLL_STATUS_MS = 3000; // Poll generation-status every 3 seconds
const POLL_TASK_EARLY_MS = 5000; // Poll generation-task every 5 seconds for first 75%
const POLL_TASK_LATE_MS = 3000; // Poll generation-task every 3 seconds for last 25%
const POLL_LOOP_TICK_MS = 500; // How often to check if we should poll (responsive)
const FAKE_BASE = 28; // Fake progress starting ceiling
const FAKE_STEP = 0.5; // Fake progress increase per tick
const FAKE_MAX = 60; // Fake progress max ceiling
const HOLD = 1000; // Hold 100% for a second
const EASE = 0.016; // Easing factor for rAF
const EPS = 0.05; // Snapping threshold for rAF

// Little helpers for readability
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));

export function createReportGeneration({
	generateReport,
	getGenerationStatus,
	getGenerationTask,
	cancelGeneration
}: ReportGenDeps) {
	let started = false; // Guard for multiple starts
	let warmupPolls = 0; // No of polls with 0% progress
	let consecutiveErrors = 0; // Switch to error phase after 20 of these
	let rafId: number | null = null; // Active animation frame id
	let cancelled = false; // Master cancel flag
	let userId: string | null = null; // Current user_id
	let taskId: string | null = null; // Current task_id

	// Smooth animation between progress values using rAF
	function setProgressSmooth(target: number) {
		if (rafId !== null) cancelAnimationFrame(rafId);

		let current = get(reportProgress);

		const tick = () => {
			if (cancelled) return;

			current = current + (target - current) * EASE;
			const next = Math.abs(target - current) < EPS ? target : current;
			reportProgress.set(next);

			if (next < target && !cancelled) {
				rafId = requestAnimationFrame(tick);
			} else {
				rafId = null;
			}
		};

		rafId = requestAnimationFrame(tick);
	}

	// Start fake phase
	function startFake() {
		reportPhase.set('fake');
		const target = clamp(FAKE_BASE + warmupPolls * FAKE_STEP, 0, FAKE_MAX);
		setProgressSmooth(target);
	}

	// Poll loop & state machine handles fake -> real flip
	// Polls generation-status every 3 seconds
	// Polls generation-task every 5 seconds until 75%, then every 3 seconds
	async function pollLoop() {
		if (!userId || !taskId) return;

		let lastStatusPoll = 0;
		let lastTaskPoll = 0;
		let currentPct = 0;

		while (!cancelled) {
			const now = Date.now();

			try {
				// Poll generation status (progress) every 3 seconds
				if (now - lastStatusPoll >= POLL_STATUS_MS) {
					const {
						progress_numerator: num,
						progress_denominator: den
					}: ReportGenStatusResponse = await getGenerationStatus(userId);
					currentPct = den > 0 ? (num / den) * 100 : 0;
					lastStatusPoll = now;
				}

				// Determine task polling interval based on progress
				const taskPollInterval = currentPct < 75 ? POLL_TASK_EARLY_MS : POLL_TASK_LATE_MS;

				// Poll generation task (completion & error status) on its own interval
				if (now - lastTaskPoll >= taskPollInterval) {
					const taskStatus: GenerationTaskResponse = await getGenerationTask(taskId);
					lastTaskPoll = now;

					// Check for errors
					if (taskStatus.error) {
						reportPhase.set('error');
						destroy();
						return;
					}

					const hasReport = taskStatus.generation_task_complete && !!taskStatus.report_id;
					const phase = get(reportPhase);
					const noRealYet = currentPct === 0 || (currentPct >= 100 && !hasReport);
					const inProgress = currentPct > 0 && currentPct < 100;
					const finishedWithId = currentPct >= 100 && hasReport;

					if (phase === 'fake') {
						if (noRealYet) {
							// No real progress yet, keep faking
							warmupPolls += 1;
							const target = clamp(FAKE_BASE + warmupPolls * FAKE_STEP, 0, FAKE_MAX);
							if (target > get(reportProgress)) setProgressSmooth(target);
						} else if (inProgress) {
							// Real progress started, flip to real
							warmupPolls = 0;
							reportPhase.set('real');
							if (rafId) {
								cancelAnimationFrame(rafId);
								rafId = null;
							}
						} else if (finishedWithId) {
							// If finished quickly, hold 100% and finish
							reportProgress.set(100);
							reportId.set(taskStatus.report_id);
							reportPhase.set('done');
							await sleep(HOLD);
							destroy();
							return;
						}
					} else if (phase === 'real') {
						// REAL: advance but never regress, cap at 99
						const current = get(reportProgress);
						const target = Math.min(99, Math.max(current, currentPct));
						if (target > current) setProgressSmooth(target);
					}

					consecutiveErrors = 0;

					// Only finish when task is complete with reportId
					if (hasReport) {
						reportId.set(taskStatus.report_id);
						reportProgress.set(100);
						reportPhase.set('done');
						await sleep(HOLD);
						destroy();
						return;
					}
				}
			} catch (e) {
				// After too many errors, give up
				console.error('Poll error:', e);
				consecutiveErrors += 1;
				if (consecutiveErrors > 20) {
					console.error('Too many poll errors, giving up');
					reportPhase.set('error');
					destroy();
					return;
				}
			}

			await sleep(POLL_LOOP_TICK_MS);
		}
	}

	// API call to start generation
	async function start(args: ReportGenInputs) {
		if (started) return;
		started = true;
		cancelled = false;
		warmupPolls = 0;
		consecutiveErrors = 0;

		reportProgress.set(0);
		reportPhase.set('idle');
		reportId.set(null);

		userId = args.user_id;

		try {
			const response: ReportGenResponse = await generateReport(args);
			taskId = response.task_id;

			// Now that we have taskId, start the poll loop
			startFake();
			void pollLoop();
		} catch {
			reportPhase.set('error');
			destroy();
		}
	}

	async function cancel() {
		cancelled = true;
		if (rafId !== null) {
			cancelAnimationFrame(rafId);
			rafId = null;
		}

		if (taskId) {
			try {
				await cancelGeneration(taskId);
			} catch {
				console.error('Cancel request failed.');
			}
		}
	}

	function destroy() {
		cancelled = true;

		if (rafId !== null) {
			cancelAnimationFrame(rafId);
			rafId = null;
		}

		started = false;
		userId = null;
		taskId = null;
	}

	return { start, cancel, destroy };
}
