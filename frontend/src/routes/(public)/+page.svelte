<!-- src/routes/(public)/+page.svelte -->

<!-- Splash Page -->
<script lang="ts">
	import { goto } from '$app/navigation';

	// Automatically redirect to login after animation
	$effect(() => {
		setTimeout(() => {
			goto('/login');
		}, 2300); // matches animation timing
	});
</script>

<div class="auth-scene relative flex min-h-screen items-center justify-center px-6" role="status" aria-busy="true">
	<div class="splash-stage">
		<img
			src="/logos/wordmark/raw/svg/wordmarkDark.svg"
			alt="Psodo logo"
			class="splash-logo"
			draggable="false"
		/>
		<p class="sr-only">Loading Psodo. Redirecting to login page.</p>
	</div>
</div>

<style>
	.auth-scene {
		overflow: hidden;
		background:
			radial-gradient(circle at 20% 18%, rgb(215 224 255) 0%, rgb(215 224 255 / 0%) 52%),
			radial-gradient(circle at 80% 84%, rgb(232 220 255) 0%, rgb(232 220 255 / 0%) 46%),
			linear-gradient(165deg, #f3f7ff 0%, #f9f2ff 100%);
	}

	.splash-stage {
		position: relative;
		z-index: 1;
		height: 500px;
		width: min(100%, 460px);
	}

	@keyframes settleToLogin {
		0% {
			top: 50%;
			transform: translate(-50%, -50%);
			opacity: 0;
		}
		12% {
			opacity: 1;
		}
		58% {
			top: 50%;
			transform: translate(-50%, -50%);
			opacity: 1;
		}
		100% {
			top: 68px;
			transform: translate(-50%, -50%);
			opacity: 1;
		}
	}

	.splash-logo {
		position: absolute;
		left: 50%;
		animation: settleToLogin 2.3s cubic-bezier(0.22, 0.61, 0.36, 1) forwards;
		height: 56px;
		width: auto;
	}

	@media (max-width: 640px) {
		.splash-stage {
			height: 440px;
		}
	}
</style>
