<script lang="ts">
    import Button from '$lib/components/Button.svelte';

    import EmptyState from '$lib/components/ui/EmptyState.svelte';
    import type { PatientLite } from '$lib/types/patient';
    import ModalShell from '$lib/components/ui/ModalShell.svelte';
    import ModalBody from '$lib/components/ui/modal/ModalBody.svelte';
    import ModalHeader from '$lib/components/ui/modal/ModalHeader.svelte';
    import { searchPatient } from '../../api/searchPatient';

    // Props
	type Props = {
		open: boolean;
		ownerId: string;
		onClose: () => void;
		onSelect: (p: PatientLite) => void;
	};

    // Local state
    let { open, ownerId, onClose, onSelect }: Props = $props();
    let query = $state('');
    let results = $state<PatientLite[]>([]);
    let busy = $state(false);
    let error = $state<string | null>(null);

    async function runSearch() {
        if(!query.trim()){
            results = [];
            return;
        }

        busy = true;
        error = null;

        try{

            results = await searchPatient(query); //removed ownerId

        }catch{

            error = "Failed to search patients.";

        }finally{
            busy = false;
        }

    }

    // Auto search on input
    let searchTimeout: ReturnType<typeof setTimeout>;

    $effect(() => {
        if (!open) return;

        clearTimeout(searchTimeout);

        if (!query.trim()) {
            results = [];
            return;
        }

        searchTimeout = setTimeout(() => {
            runSearch();
        }, 300);
    });


    function reset(){
        query = '';
        results = [];
        error = null;
    }

	function closeModal() {
		reset();
		onClose();
	}

</script>

<ModalShell open={open} onClose={onClose} ariaLabelledBy="search-patient-title">
	<ModalHeader id="search-patient-title" title="Search Patient" onClose={closeModal} />

            <!-- Search Input -->
	<ModalBody>
		<div class="mb-4">

                <input
                    class="ds-input w-full"
                    placeholder="Search by first or last name"
                    bind:value={query}
                />

            </div>

            <!--Results-->

            <div class="max-h-[400px] overflow-y-auto space-y-2">

                {#if busy}

                    <EmptyState message="Searching…" />

                {:else if error}

                    <EmptyState message={error} tone="error" />
                
                {:else if results.length === 0 && query}

					<EmptyState message="No patients found." />
                
                {:else}

                    {#each results as patient (patient.patient_id)}

                        <Button
                            unstyled
                        
                            type="button"
                            
                            class="w-full rounded-xl border border-lightgrey px-4 py-3 text-left hover:bg-lightgrey/30"
                            onclick={() => {

                                onSelect(patient);
                                reset();
                                onClose();

                            }}
                        
                        >

                            <p class="font-medium">
								{patient.fname} {patient.lname}
							</p>

                        </Button>

                    {/each}
                
                {/if}

            </div>

	</ModalBody>
</ModalShell>
