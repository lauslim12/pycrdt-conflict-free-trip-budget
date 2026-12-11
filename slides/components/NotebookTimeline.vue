<!-- Redrawn from "Diagrama CRDT basado en estado" on Wikimedia Commons (CC0) -->
<template>
	<svg
		class="notebook-timeline"
		viewBox="0 0 700 474"
		role="img"
		aria-label="Three notebooks over time. Paying on their own: Nicholas writes nicholas-1, Taro writes taro-1, and Hanako writes hanako-1. Nicholas meets Taro: each copies the other's entry. Dinner together: everyone copies what they're missing, so all three notebooks end with nicholas-1, taro-1, and hanako-1."
	>
		<rect class="band" x="185" y="262" width="505" height="200" rx="12" />

		<text class="name" x="260" y="28">Nicholas</text>
		<text class="name" x="430" y="28">Taro</text>
		<text class="name" x="600" y="28">Hanako</text>

		<line class="lane" x1="260" y1="46" x2="260" y2="462" />
		<line class="lane" x1="430" y1="46" x2="430" y2="462" />
		<line class="lane" x1="600" y1="46" x2="600" y2="462" />

		<text class="phase" y="92"><tspan x="0">Paying on</tspan><tspan x="0" dy="24">their own</tspan></text>
		<text class="phase" y="206"><tspan x="0">Nicholas</tspan><tspan x="0" dy="24">meets Taro</tspan></text>
		<text class="phase" y="354"><tspan x="0">Dinner</tspan><tspan x="0" dy="24">together</tspan></text>

		<line class="arrow" x1="260" y1="118" x2="430" y2="197" />
		<line class="arrow" x1="430" y1="118" x2="260" y2="197" />

		<line class="arrow" x1="278" y1="292" x2="412" y2="292" />
		<line class="arrow" x1="448" y1="292" x2="582" y2="292" />

		<rect class="chip" x="195" y="82" width="130" height="36" rx="6" />
		<rect class="chip" x="365" y="82" width="130" height="36" rx="6" />
		<rect class="chip" x="535" y="82" width="130" height="36" rx="6" />
		<text class="id" x="260" y="100" dy="0.35em">nicholas-1</text>
		<text class="id" x="430" y="100" dy="0.35em">taro-1</text>
		<text class="id" x="600" y="100" dy="0.35em">hanako-1</text>

		<rect class="chip" x="195" y="197" width="130" height="36" rx="6" />
		<rect class="chip" x="354" y="197" width="152" height="36" rx="6" />
		<text class="id" x="260" y="215" dy="0.35em">+ taro-1</text>
		<text class="id" x="430" y="215" dy="0.35em">+ nicholas-1</text>

		<rect class="merged" x="195" y="322" width="130" height="112" rx="6" />
		<rect class="merged" x="365" y="322" width="130" height="112" rx="6" />
		<rect class="merged" x="535" y="322" width="130" height="112" rx="6" />
		<text class="id merged-id" x="260" y="350" dy="0.35em">nicholas-1</text>
		<text class="id merged-id" x="260" y="378" dy="0.35em">taro-1</text>
		<text class="id merged-id" x="260" y="406" dy="0.35em">hanako-1</text>
		<text class="id merged-id" x="430" y="350" dy="0.35em">nicholas-1</text>
		<text class="id merged-id" x="430" y="378" dy="0.35em">taro-1</text>
		<text class="id merged-id" x="430" y="406" dy="0.35em">hanako-1</text>
		<text class="id merged-id" x="600" y="350" dy="0.35em">nicholas-1</text>
		<text class="id merged-id" x="600" y="378" dy="0.35em">taro-1</text>
		<text class="id merged-id" x="600" y="406" dy="0.35em">hanako-1</text>

		<path class="head" d="M0 0 L-12 -6 L-12 6 Z" transform="translate(430 197) rotate(24.92)" />
		<path class="head" d="M0 0 L-12 -6 L-12 6 Z" transform="translate(260 197) rotate(155.08)" />
		<path class="head" d="M0 0 L-12 -6 L-12 6 Z" transform="translate(412 292)" />
		<path class="head" d="M0 0 L-12 -6 L-12 6 Z" transform="translate(278 292) rotate(180)" />
		<path class="head" d="M0 0 L-12 -6 L-12 6 Z" transform="translate(582 292)" />
		<path class="head" d="M0 0 L-12 -6 L-12 6 Z" transform="translate(448 292) rotate(180)" />
	</svg>
</template>

<style scoped>
.notebook-timeline {
	width: 100%;
	height: auto;
}

text {
	fill: currentColor;
}

.name {
	font-size: 22px;
	font-weight: 700;
	text-anchor: middle;
}

.phase {
	font-size: 20px;
}

.id {
	font-family: "Atkinson Hyperlegible Mono", monospace;
	font-size: 18px;
	text-anchor: middle;
}

.lane {
	stroke: var(--supa11y-muted);
	stroke-width: 2;
}

.band {
	fill: var(--supa11y-code-hl-bg);
	stroke: var(--supa11y-muted);
	stroke-dasharray: 6 6;
}

.chip {
	fill: var(--supa11y-bg);
	stroke: currentColor;
	stroke-width: 1.5;
}

.merged {
	fill: Mark;
}

.merged-id {
	fill: MarkText;
}

.arrow {
	stroke: currentColor;
	stroke-width: 2;
}

.head {
	fill: currentColor;
}
</style>
