export function clickOutside(node: HTMLElement) {
	const onDown = (e: PointerEvent | MouseEvent) => {
		const path = typeof e.composedPath === 'function' ? e.composedPath() : undefined;
		// Fallback to target if composedPath not available
		const outside = path ? !path.includes(node) : !node.contains(e.target as Node);
		if (outside) node.dispatchEvent(new CustomEvent('outclick'));
	};
	document.addEventListener('pointerdown', onDown, true);
	return { destroy() { document.removeEventListener('pointerdown', onDown, true); } };
}
