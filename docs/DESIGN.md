# DIG design

## Cinematic entrance

The home page now opens with a seven-second DIG sequence: procedurally textured earth, a rotating silver conical auger, a turn into the surface, an expanding reveal in the workspace color, and the line **Research like an analyst.** with **Market → Sector → Stock → Price** prominent in both the reveal and home page. The white landing section remains after the animation, with the original drill mark, the Market → Sector → Stock → Price method, and a working link into the research dashboard.

The auger is an original vector/Canvas construction inspired by the shape in the user-supplied reference. The reference image and its watermarks are not embedded. The sidebar uses the same drill mark and is narrowed from 220px to 128px, with concise visible labels and full accessible names.

After the entrance, the same auger mesh turns slowly on the home page (about one revolution every 24 seconds). Its loop pauses when outside the viewport, while the tab is hidden, or when reduced motion is requested. The original SVG remains the fallback if the canvas cannot initialize. Current home preview: `screenshots/home-analyst-process.png`.

The entrance uses Streamlit's built-in v2 component lifecycle, with no animation package, external image request or data pipeline. It plays once per tab session, can be replayed, skips with its button or Escape, traps keyboard focus while active, restores focus and scrolling on dismissal, and bypasses motion for `prefers-reduced-motion`. Component unmount cancels the animation and removes listeners and the overlay.

Visual checks: the full-screen earth and reveal, white landing, navigation and CTA were inspected in the browser. The hero was checked at 850px and 390px widths; mobile navigation collapses and the page has no horizontal overflow at 390px. See `screenshots/home-cinematic.png`, `screenshots/home-cinematic-mobile.png`, `screenshots/intro-earth.png` and `screenshots/intro-reveal.png`.

Current direction: a simple light fintech research workspace. DIG identity and tagline: **Dig beneath the price.** The supplied dashboard image sets the composition and color direction; its branding, sample numbers and unrelated admin tools are not copied.

## Reference rules

- White surfaces over a pale gray canvas; thin neutral borders with restrained shadows.
- Blue marks the active navigation, primary controls and leading chart series. Green/red communicate signed returns.
- A narrow persistent research sidebar and one searchable top control establish navigation.
- Four ticker cards lead into a dominant performance chart and a narrower watchlist. Secondary sector and mover panels sit below.
- Manrope supports clear headings and labels; IBM Plex Mono supports source dates and numerical details. Fonts are bundled locally with their licenses.
- Keep descriptions short, controls useful, sources explicit and missing data visible. Avoid decorative gradients, glowing effects, filler cards and claims of live data.

Palette: accent `#465fff`, canvas `#f7f9fc`, white surfaces and dark slate text. Charts use Plotly's light template with a restrained series palette. Modular layouts and configurable tables give users useful choices without adding unrelated dashboard widgets.

## Designly review

Applied Designly Taste Engine reference deconstruction and Visual QA to the final rendered dashboard and chart screen. The reference contributes layout, spacing, hierarchy and color restraint. Structured extraction is in `designly-taste-profile.json`; review evidence is in `designly-review.md`.

The final dashboard preserves DIG's identity, uses genuine dated dataset values, renders watchlist links cleanly and places the chart ahead of supporting panels. Screenshots: `screenshots/dashboard-light.jpg` and `screenshots/chart-studio-light.jpg`. All nine pages were browser checked; 35 tests pass. Mobile layout was not fully verified.

## Earlier design history

The earlier dark mining illustration is retained as an unused original asset. It is not the current dashboard direction.

## Original hero asset

Saved asset: `assets/dig-mine.webp`. Generated with the built-in image-generation tool, then saved as WebP for the application. No private research or user account information was used in the prompt.

Final generation prompt:

> Use case: stylized-concept. Asset type: original hero artwork for DIG, a student stock-research application. Create one exquisitely art-directed editorial 3D illustration: an isolated monumental cutaway of a rugged basalt mountain and underground mine, stratified dark rock with thin metallic ochre-gold mineral seams, a tiny ochre industrial drilling rig on the surface, a precise vertical mine shaft descending into an angular subterranean chamber containing one warm golden ore vein. It should communicate excavation, patience and examining below the surface. A sophisticated geological specimen photographed in a studio, tactile charcoal stone, subtly weathered, crisp physically realistic edges, isometric three-quarter view, dark warm graphite seamless background #151512. Restrained warm directional light from above-left, subtle dust, no glow effects. Composition uses the entire right 70% of a wide landscape canvas with very dark negative space on left, plenty of breathing room, museum-quality industrial art direction, not a cute cartoon, no gems, no neon, no science-fiction, no charts, no coins, no cryptocurrency motifs, no text or labels, no logo, no watermark. Landscape 3:2.
