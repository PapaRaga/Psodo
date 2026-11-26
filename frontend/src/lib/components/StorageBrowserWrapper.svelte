<script lang="ts">
    import { onMount, onDestroy } from "svelte";
    import React from "react";

    import { createRoot, type Root } from "react-dom/client";

    import StorageBrowser from "../storage_browser/src/StorageBrowser";

    let container: HTMLDivElement;
    let root: Root;

    onMount(() => {
        root = createRoot(container);

        root.render(
            React.createElement(StorageBrowser)
        );
    });

    onDestroy(() => {
        root?.unmount();
    });

</script>

<div bind:this={container}></div>