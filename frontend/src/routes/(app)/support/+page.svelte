<!-- src/routes(app)/support/+page.svelte -->
<script lang="ts">
	import Button from '$lib/components/Button.svelte';

	// Local state
	let openSection = $state<string | null>(null);

	// Toggle sections
	function toggleSection(section: string) {
		openSection = openSection === section ? null : section;
	}

	// FAQ toggles
	let openFaq = $state<string | null>(null);
	function toggleFaq(id: string) {
		openFaq = openFaq === id ? null : id;
	}

	// FAQ data
	const faqs = $state([
		{
			id: 'reports',
			q: 'Where do I find my generated reports?',
			a: 'Open Report Management from the main menu. Click on a report to preview, make edits or download.'
		},
		{
			id: 'editing',
			q: 'Why does my report look different when I download?',
			a: 'The editor shows rich text, while the export follows our clinic templates. If something looks off, log a support ticket and include relevant sections.'
		},
		{
			id: 'patients',
			q: 'How do I add patients?',
			a: 'Go to the Main Page and click the + on the patient panel. Fill in the form and click Save.'
		},
		{
			id: 'formats',
			q: 'Can I create custom report formats?',
			a: 'You can contact us to discuss adding or updating custom formats.'
		},
		{
			id: 'issues',
			q: 'I found a bug or have a feature request. How do I report it?',
			a: 'Please log a support ticket using the form in Support Centre. Include as much detail as possible, including screenshots if relevant.'
		},
		{
			id: 'tickets',
			q: 'How do I log a support ticket?',
			a: 'Use the “Log a Support Ticket” section in the Support Centre and include a short description and steps to reproduce.'
		},
		{
			id: 'privacy',
			q: 'How is client data stored?',
			a: 'All data stays on your clinic’s server in Australia. We use encrypted storage and role based access.'
		}
	]);
</script>

<!-- Page wrapper -->
<div class="bg-offwhite mx-auto w-[1000px] space-y-6 p-10">
	<div>
		<p class="text-md">
			Find answers to common questions, log support requests, and access important contact and
			privacy information.
		</p>
	</div>

	<hr />

	<div class="space-y-4">
		<!-- FAQ Section -->
		<div>
			<Button
				unstyled
				id="faq"
				type="button"
				class="flex w-full items-center justify-between text-left text-xl hover:underline"
				onclick={() => toggleSection('faq')}
				aria-expanded={openSection === 'faq'}
				aria-controls="faq-list"
			>
				Frequently Asked Questions
			</Button>

			{#if openSection === 'faq'}
				<div id="faq" role="region" aria-labelledby="faq" class="mt-2 divide-y text-sm">
					{#each faqs as f (f.id)}
						<div>
							<Button
								unstyled
								id={`faq-${f.id}-btn`}
								type="button"
								class="flex w-full items-center justify-between px-4 py-3 text-left hover:underline"
								onclick={() => toggleFaq(f.id)}
								aria-expanded={openFaq === f.id}
								aria-controls={`faq-${f.id}`}
							>
								<span class="text-base italic">{f.q}</span>
							</Button>

							{#if openFaq === f.id}
								<div
									id={`faq-${f.id}`}
									role="region"
									aria-labelledby={`faq-${f.id}-btn`}
									class="px-4 ps-6 pb-4 text-base"
								>
									{f.a}
								</div>
							{/if}
						</div>
					{/each}
				</div>
			{/if}
		</div>

		<hr />

		<!-- Ticket Section -->
		<div>
			<Button
				unstyled
				id="ticket"
				type="button"
				class="flex w-full items-center justify-between text-left text-xl hover:underline"
				onclick={() => toggleSection('ticket')}
				aria-expanded={openSection === 'ticket'}
				aria-controls="tciket-form"
			>
				Log a Support Ticket
			</Button>
			{#if openSection === 'ticket'}
				<div id="ticket-form" role="region" aria-labelledby="ticket" class="mt-2">
					<p id="ticket-note" class="mb-3 text-base">
						Here you can request new features, report issues, or ask for help with
						anything in the app.
					</p>

					<form class="space-y-3 rounded-lg border p-4" aria-describedby="ticket-note">
						<!-- Subject -->
						<label for="ticket_subject" class="block">
							<span class="mb-1 block text-base">Subject</span>
							<input
								type="text"
								class="focus:ring-blue focus:border-blue w-full rounded-md border px-3 py-2 focus:ring-1"
								placeholder="Brief summary"
							/>
						</label>

						<!-- Details -->
						<label for="ticket_details" class="block">
							<span class="mb-1 block text-base">Details</span>
							<textarea
								class="focus:ring-blue focus:border-blue min-h-28 w-full rounded-md border px-3 py-2 focus:ring-1"
								placeholder="What happened? Steps to reproduce? Expected vs actual?"
							></textarea>
						</label>

						<!-- Attachments (images) -->
						<div class="space-y-2">
							<span class="block text-base">Screenshots (optional)</span>
							<label
								for="ticket_images"
								class="flex cursor-pointer items-center justify-between rounded-md border border-dashed px-3 py-3"
							>
								<span class="text-sm">Click to upload images (PNG, JPG)</span>
								<input
									id="ticket_images"
									type="file"
									accept="image/*"
									multiple
									class="hidden"
								/>
							</label>
							<p id="ticket_images_hint" class="sr-only">
								Accepted types: PNG or JPG. You can select multiple files.
							</p>
							<!-- Scrren reader announcement-->
						</div>

						<!-- Submit -->
						<div class="flex justify-center pt-1">
							<Button type="button" class="bg-blue hover:text-blue"
								>Submit Ticket</Button
							>
						</div>
					</form>
				</div>
			{/if}
		</div>

		<hr />

		<!-- Contact Info Section -->
		<div>
			<Button
				unstyled
				id="contact"
				type="button"
				class="flex w-full items-center justify-between text-left text-xl hover:underline"
				onclick={() => toggleSection('contact')}
				aria-expanded={openSection === 'contact'}
				aria-controls="contact-info"
			>
				Contact Information
			</Button>
			{#if openSection === 'contact'}
				<div
					id="contact-info"
					role="region"
					aria-labelledby="contact"
					class="space-y-2 pt-2 text-sm"
				>
					<p class="text-lg italic">We're here to help!</p>
					<p class="ml-3 text-base">Monday to Friday 9am - 5pm AEST</p>
					<div class="ml-3 space-y-1 text-base">
						<div>
							<span>Phone:</span>
							<a
								href="tel:+61212345678"
								class="hover:underline"
								aria-label="Call support on 02 1234 5678">(02) 1234 5678</a
							>
						</div>
						<div>
							<span>Email:</span>
							<a href="mailto:development@dotproducts.com" class="hover:underline"
								>development@dotproducts.com</a
							>
						</div>
						<div>
							<span>Adress:</span>Level 10, 123 Example Street, Sydney NSW 2000
						</div>
					</div>
				</div>
			{/if}
		</div>

		<hr />

		<!-- Privacy Policy Section -->
		<div>
			<Button
				unstyled
				id="privacy"
				type="button"
				class="flex w-full items-center justify-between text-left text-xl hover:underline"
				onclick={() => toggleSection('privacy')}
				aria-expanded={openSection === 'privacy'}
				aria-controls="privacy-info"
			>
				Privacy, Terms & Policies
			</Button>
			{#if openSection === 'privacy'}
				<div
					id="privacy-info"
					role="region"
					aria-labelledby="privacy"
					class="mt-2 space-y-3 pt-2 text-sm"
				>
					<p class="text-lg">
						We take privacy seriously. Learn how we handle client data under the
						Australian Privacy Principles.
					</p>
					<ul
						class="list-disc pl-7 text-base [&>li>p]:cursor-pointer [&>li>p]:underline-offset-2 [&>li>p:hover]:underline"
					>
						<li><p>Privacy Policy</p></li>
						<li><p>Privacy Collection Notice</p></li>
						<li><p>Client Consent Form</p></li>
						<li><p>Data Handling & Retention Policy</p></li>
						<li><p>Data Breach Response Plan</p></li>
						<li><p>Information Security Policy</p></li>
						<li><p>Terms of Service</p></li>
						<li><p>Data Processing Addendum (DPA)</p></li>
						<li><p>Cookie Policy</p></li>
						<li><p>Service Level Agreement (SLA)</p></li>
					</ul>
				</div>
			{/if}
		</div>

		<hr />
	</div>
</div>
