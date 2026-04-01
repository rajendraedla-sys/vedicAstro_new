# Design System: Vedic Modernism

## 1. Overview & Creative North Star

### Creative North Star: "The Digital Archivist"
This design system is a bridge between two worlds: the celestial precision of ancient Vedic astrology and the high-performance clarity of modern Silicon Valley software. It is not a decorative theme; it is a "Digital Archivist"—an interface that feels as if a sacred, centuries-old manuscript has been digitized into a sleek, high-end editorial platform.

We break the "template" look by rejecting standard grid-bound boxes. Instead, we use **intentional asymmetry**, **tonal layering**, and **expansive white space** to create a sense of ritual. Elements should feel "placed" on the canvas with the care of a curator, using overlapping components and high-contrast typography to guide the eye through complex astronomical data with effortless grace.

---

## 2. Color Theory & Surface Strategy

The palette is rooted in the earth and the heavens: deep ochres (#8C250A), celestial golds (#FFB300), and parchment-toned surfaces (#F9F3EA).

### The "No-Line" Rule
**Explicit Instruction:** You are prohibited from using 1px solid borders to define sections. Layout boundaries must be established solely through background color shifts.
*   *Example:* A `surface-container-low` section sitting against a `surface` background.
*   *Why:* Lines create visual noise. Tonal shifts create "atmosphere."

### Surface Hierarchy & Nesting
Treat the UI as a physical stack of fine paper and frosted glass.
*   **Base:** `surface` (#FFF9EF) for the main canvas.
*   **Depth:** Use `surface-container` tiers (Lowest to Highest) to "nest" importance. An inner card should be `surface-container-low` to sit "deeper" into the page, or `surface-container-highest` to "lift" it toward the user.

### The "Glass & Gradient" Rule
To avoid a flat, "web-template" feel:
*   **Glassmorphism:** Use semi-transparent `surface` colors with a `backdrop-blur` (12px–20px) for floating navigation bars or modal overlays.
*   **Signature Textures:** Apply subtle linear gradients from `primary` (#681300) to `primary-container` (#8C250A) on CTAs. This adds a "lacquered" finish that mimics high-end physical goods.

---

## 3. Typography: Editorial Authority

The typography scale is designed to balance the "Ancient" (Serif) with the "Precision" (Sans-Serif).

*   **Display & Headlines (Noto Serif):** These are your "Soul." Use these for philosophical insights, transit names, and hero statements. They should be tracked slightly tighter (-1%) to feel like premium print.
*   **Titles & Body (Manrope):** Your "Structure." Manrope provides a modern, geometric clarity for descriptive text. It is approachable yet highly legible.
*   **Labels (Inter):** Your "Precision." Used for data points, coordinates, and timestamps. Inter’s high x-height ensures that even at `label-sm` (0.6875rem), the data remains indisputable.

---

## 4. Elevation & Depth

We convey hierarchy through **Tonal Layering** rather than structural lines or heavy drop shadows.

### The Layering Principle
Stacking surface tokens creates a "soft lift."
*   **Level 0:** `surface` (The Background)
*   **Level 1:** `surface-container-lowest` (The Card)
*   **Level 2:** `surface-container-high` (The Featured Content)

### Ambient Shadows
If a floating effect is required (e.g., a modal or a primary action button):
*   **Color:** Use a 6% opacity tint of `on-surface` (#1D1B16).
*   **Blur:** Use large values (32px to 64px) with 0 spread. This mimics natural light passing through a translucent object.

### The "Ghost Border" Fallback
If accessibility demands a border, use a "Ghost Border": the `outline-variant` token at **15% opacity**. High-contrast, 100% opaque borders are strictly forbidden.

---

## 5. Components

### Buttons
*   **Primary:** Gradient fill (`primary` to `primary-container`), white text, `md` (0.375rem) corner radius. Use `spacing-6` for horizontal padding to give it "breathing room."
*   **Secondary:** `surface-container-highest` background with `primary` text. No border.
*   **Tertiary:** Pure text in `secondary` (#7E5700) with an icon.

### Cards & Lists
*   **The Divider Ban:** Never use line dividers. Separate list items using `spacing-3` vertical gaps or alternating `surface-container-low` and `surface-container-lowest` backgrounds.
*   **Visual Soul:** Every card should feature a subtle "Mandala" watermark in the corner (using `outline-variant` at 5% opacity).

### Input Fields
*   **Style:** Minimalist. A bottom-only "Ghost Border" that transitions to a `secondary` (#7E5700) 2px line on focus. Labels should use `label-md` in `on-surface-variant`.

### Signature Component: The "Kundali Grid"
A specialized data container for astrological charts. Use `surface-container-low` with `title-sm` headers. Ensure the geometric lines of the chart are rendered in `outline-variant` at 20% opacity to maintain the "editorial" feel.

---

## 6. Do's and Don'ts

### Do
*   **Do** use asymmetrical layouts. Let a headline sit 20% off-center to create a bespoke, non-engineered look.
*   **Do** lean into the "Parchment" feel. Use `surface-container-low` for large content areas to provide eye relief.
*   **Do** use `tertiary` (#003D0C) for "Positive" states (Jupiter’s influence), ensuring it feels like an emerald accent, not a "success" green.

### Don't
*   **Don't** use pure black (#000000). Use `on-surface` (#1D1B16) for all text to maintain the soft, ink-on-paper aesthetic.
*   **Don't** use standard 12-column grids for everything. Allow hero elements to break the grid and bleed to the edge of the screen.
*   **Don't** use sharp corners. Use the `DEFAULT` (0.25rem) or `md` (0.375rem) radius to soften the "Silicon Valley" precision with "Ancient" organicism.

### Accessibility Note
While we prioritize aesthetics, contrast ratios must be maintained. Ensure `on-surface` text on `surface-container` backgrounds always meets WCAG AA standards. If the `primary` (#681300) is used on a dark background, ensure the `primary-fixed` token is swapped in for legibility.