# DIG design

Direction: a simple fintech workspace with one recognisable DIG identity. Tagline: **Dig beneath the price.** The mining metaphor is limited to the home-page illustration and the tagline; research screens use plain financial language.

The home page has a short introduction, a direct screener link, three real dataset reference values and a flat list of research tools. Workflow guidance and source details remain available below. Sidebar navigation labels every tool and identifies the active page. Numerical metrics use flat divisions instead of repeated raised cards. Provenance appears in a compact source line; genuine input warnings retain their warning state.

Typography: Manrope (400, 500, 600, 700, 800) and IBM Plex Mono (400, 500), downloaded from Google Fonts and bundled with their SIL Open Font Licenses in `assets/fonts`. They load locally with no font-service requests at runtime.

Palette: charcoal `#101210`, slightly lighter surfaces `#1b2018`, near-white `#eef0e9`, sage `#c7d9a0`. Positive/negative data use muted sage/coral; chart series use a limited muted palette.

## Original hero asset

Saved asset: `assets/dig-mine.webp`. Generated with the built-in image-generation tool, then saved as WebP for the application. No private research or user account information was used in the prompt.

Final generation prompt:

> Use case: stylized-concept. Asset type: original hero artwork for DIG, a student stock-research application. Create one exquisitely art-directed editorial 3D illustration: an isolated monumental cutaway of a rugged basalt mountain and underground mine, stratified dark rock with thin metallic ochre-gold mineral seams, a tiny ochre industrial drilling rig on the surface, a precise vertical mine shaft descending into an angular subterranean chamber containing one warm golden ore vein. It should communicate excavation, patience and examining below the surface. A sophisticated geological specimen photographed in a studio, tactile charcoal stone, subtly weathered, crisp physically realistic edges, isometric three-quarter view, dark warm graphite seamless background #151512. Restrained warm directional light from above-left, subtle dust, no glow effects. Composition uses the entire right 70% of a wide landscape canvas with very dark negative space on left, plenty of breathing room, museum-quality industrial art direction, not a cute cartoon, no gems, no neon, no science-fiction, no charts, no coins, no cryptocurrency motifs, no text or labels, no logo, no watermark. Landscape 3:2.

## Validation

All 21 existing tests pass, including offline page checks and financial calculations. The redesigned home CTA and all research-navigation destinations are checked in the local browser. The collapsed sidebar was checked for an empty reserved strip and corrected. Desktop preview is saved as `docs/screenshots/home-redesign.jpg`.

Designly was requested and searched by name, but no Designly tools, installed guidance or plugin search result were exposed in this chat at implementation time. The design work used the available redesign skill and built-in image generation.
