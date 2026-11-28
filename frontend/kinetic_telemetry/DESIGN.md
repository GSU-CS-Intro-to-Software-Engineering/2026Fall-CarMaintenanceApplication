---
name: Kinetic Telemetry
colors:
  surface: '#0b1326'
  surface-dim: '#0b1326'
  surface-bright: '#31394d'
  surface-container-lowest: '#060e20'
  surface-container-low: '#131b2e'
  surface-container: '#171f33'
  surface-container-high: '#222a3d'
  surface-container-highest: '#2d3449'
  on-surface: '#dae2fd'
  on-surface-variant: '#bac9cc'
  inverse-surface: '#dae2fd'
  inverse-on-surface: '#283044'
  outline: '#849396'
  outline-variant: '#3b494c'
  surface-tint: '#00daf3'
  primary: '#c3f5ff'
  on-primary: '#00363d'
  primary-container: '#00e5ff'
  on-primary-container: '#00626e'
  inverse-primary: '#006875'
  secondary: '#adc6ff'
  on-secondary: '#002e6a'
  secondary-container: '#0566d9'
  on-secondary-container: '#e6ecff'
  tertiary: '#a8ffd2'
  on-tertiary: '#003824'
  tertiary-container: '#5be9ad'
  on-tertiary-container: '#006645'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#9cf0ff'
  primary-fixed-dim: '#00daf3'
  on-primary-fixed: '#001f24'
  on-primary-fixed-variant: '#004f58'
  secondary-fixed: '#d8e2ff'
  secondary-fixed-dim: '#adc6ff'
  on-secondary-fixed: '#001a42'
  on-secondary-fixed-variant: '#004395'
  tertiary-fixed: '#6ffbbe'
  tertiary-fixed-dim: '#4edea3'
  on-tertiary-fixed: '#002113'
  on-tertiary-fixed-variant: '#005236'
  background: '#0b1326'
  on-background: '#dae2fd'
  surface-variant: '#2d3449'
typography:
  display-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 48px
    fontWeight: '700'
    lineHeight: 56px
    letterSpacing: -0.02em
  display-lg-mobile:
    fontFamily: Plus Jakarta Sans
    fontSize: 32px
    fontWeight: '700'
    lineHeight: 40px
    letterSpacing: -0.01em
  headline-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 32px
    fontWeight: '600'
    lineHeight: 40px
    letterSpacing: -0.01em
  headline-lg-mobile:
    fontFamily: Plus Jakarta Sans
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
    letterSpacing: 0em
  headline-md:
    fontFamily: Plus Jakarta Sans
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
  headline-sm:
    fontFamily: Plus Jakarta Sans
    fontSize: 20px
    fontWeight: '600'
    lineHeight: 28px
  title-md:
    fontFamily: Plus Jakarta Sans
    fontSize: 16px
    fontWeight: '600'
    lineHeight: 24px
  body-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 16px
    fontWeight: '400'
    lineHeight: 24px
  body-md:
    fontFamily: Plus Jakarta Sans
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  body-sm:
    fontFamily: Plus Jakarta Sans
    fontSize: 12px
    fontWeight: '400'
    lineHeight: 16px
  telemetry-metric:
    fontFamily: JetBrains Mono
    fontSize: 28px
    fontWeight: '700'
    lineHeight: 32px
    letterSpacing: -0.03em
  label-md:
    fontFamily: JetBrains Mono
    fontSize: 12px
    fontWeight: '500'
    lineHeight: 16px
    letterSpacing: 0.04em
  label-sm:
    fontFamily: JetBrains Mono
    fontSize: 10px
    fontWeight: '500'
    lineHeight: 14px
    letterSpacing: 0.08em
rounded:
  sm: 0.125rem
  DEFAULT: 0.25rem
  md: 0.375rem
  lg: 0.5rem
  xl: 0.75rem
  full: 9999px
spacing:
  gutter: 1.25rem
  gutter-desktop: 1.5rem
  margin: 1rem
  margin-tablet: 1.5rem
  margin-desktop: 2rem
  space-xs: 0.25rem
  space-sm: 0.5rem
  space-md: 1rem
  space-lg: 1.5rem
  space-xl: 2rem
  space-2xl: 3rem
---

## Brand & Style

This design system embodies the precision, technical mastery, and command-center immediacy of advanced automotive telematics. Tailored for enterprise fleet operators, vehicle performance engineers, and connected-vehicle consumers, the interface translates high-velocity telemetry data into instantaneous situational awareness.

The aesthetic fuses **Modern Technical Minimalism** with an engineered cockpit feel. The visual hierarchy prioritizes operational clarity: high-contrast legibility, structured data framing, and razor-sharp separation of information layers. Visual noise is eliminated; in its place is a structured matrix of deep slate tones, electric blue signal cues, and finely balanced micro-surfaces that evoke precision instrumentation, digital heads-up displays (HUDs), and high-reliability aerospace avionics.

## Colors

The palette establishes an immersive dark cockpit environment. 

- **Primary (`#00E5FF` - Electric Cyan/Blue):** Reserved for live telematics, dynamic vehicle status, active telemetry tracking, and primary user focal points.
- **Secondary (`#3B82F6` - Cobalt Blue):** Anchors structural interactive controls, charts, route pathways, and secondary states.
- **Tertiary (`#10B981` - Kinetic Emerald):** Signifies optimal health, full battery charge, active engine status, and nominal network uptime.
- **Neutral (`#0F172A` - Deep Obsidian Slate):** Forms the foundational bedrock of all canvas surfaces, container levels, and atmospheric backgrounds.

### Functional States & Accents
- **Warning (`#F59E0B`):** Engine warnings, geofence breaches, high tire pressure variance.
- **Critical / Danger (`#EF4444`):** Collision alerts, critical diagnostic trouble codes (DTC), emergency stop states.
- **Surface Scale:**
  - Base canvas: `#090D16`
  - Elevated card surfaces: `#0F172A`
  - Micro-elevated surfaces / nested wells: `#1E293B`
  - Subtle structural dividers: `#334155` (reduced to 40% opacity for hairline borders)

## Typography

Typography relies on a strategic dual-type system engineered for high-velocity comprehension.

1. **Plus Jakarta Sans (Display, Headlines, Body):** Provides geometric modernity, clear counters, and neutral legibility under glancing conditions. Headings feature tight tracking to maintain visual density.
2. **JetBrains Mono (Telemetry, Metrics, Badges, Labels):** Guarantees zero horizontal jitter for continuously refreshing numeric feeds (speedometer, RPM, battery percentages, GPS coordinates, timestamps). All metric badges and system status trackers must strictly use the monospace hierarchy with tabular figures enabled.

## Layout & Spacing

The layout adopts a rigid, modular fluid grid structure modeled after mission-critical monitoring suites.

- **Desktop (≥ 1280px):** 12-column responsive grid with `1.5rem` (`24px`) gutters and `2rem` (`32px`) external canvas padding. Primary dashboard partitions default to a `3:6:3` or `4:8` distribution (Telemetry Nav / Live Tracking Canvas / Diagnostic Stream).
- **Tablet (768px – 1279px):** 8-column responsive grid with `1.25rem` (`20px`) gutters. Side rails collapse into slide-out telemetry drawers or tabs.
- **Mobile (< 768px):** 4-column responsive grid with a strict `1rem` (`16px`) margin. Complex data matrices stack into vertical card feeds; primary telemetry metrics persist in a docked bottom readout bar.

Component spacing follows an absolute 4px/8px modular rhythm (`space-xs` through `space-2xl`), eliminating ambiguous gap distances across complex data arrays.

## Elevation & Depth

Visual hierarchy does not rely on heavy drop shadows. Instead, it utilizes **tonal stratification**, **micro-hairline borders**, and **localized luminescent blooms**.

- **Level 0 (Canvas Base):** Deepest tone (`#090D16`), flat, non-reflective.
- **Level 1 (Data Cards & Telemetry Panels):** Slate surface (`#0F172A`) framed by a crisp 1px border (`#1E293B` or `rgba(255, 255, 255, 0.08)`).
- **Level 2 (Active Gauges, Popovers, Flyouts):** Slightly elevated surface (`#1E293B`) with a sharp 1px border (`rgba(0, 229, 255, 0.25)`) and an ultra-diffused atmospheric glow (`0 8px 32px rgba(0, 229, 255, 0.06)`).
- **Level 3 (Alert Modals & Overlays):** `#0F172A` with an inset ambient line (`border-t: 1px solid rgba(255, 255, 255, 0.15)`) over a backdrop blur of `12px` (`rgba(9, 13, 22, 0.8)`).

## Shapes

The design uses a **Soft / Precision Engineering** shape language (`roundedness: 1`). 

- Default elements (buttons, inputs, cards): `0.25rem` (`4px`) to `0.375rem` (`6px`).
- Medium containers (metric tiles, flyouts): `0.5rem` (`8px`).
- Badges and status pills: Fully pill-shaped (`9999px`) to create an unambiguous visual distinction between fixed interface structures and dynamic operational tags.

Avoid deep rounded corners (`> 12px`) on telemetry containers to preserve high spatial utility and enforce an engineered instrument-cluster aesthetic.

## Components

### Buttons
- **Primary:** Solid Electric Cyan (`#00E5FF`) text in obsidian slate (`#090D16`), weight 600, with a subtle hover glow (`box-shadow: 0 0 16px rgba(0, 229, 255, 0.4)`).
- **Secondary:** Dark slate fill (`#1E293B`), 1px border (`rgba(255, 255, 255, 0.12)`), text in neutral white (`#F8FAFC`). Active state introduces a `#00E5FF` border tint.
- **Destructive / Hazard:** Border and text in `#EF4444`, background in `rgba(239, 68, 68, 0.08)`.

### Telemetry Cards & Metric Blocks
- Structured with a fixed header displaying an icon, title (`label-sm`), and status pill.
- Central numeric value styled in `telemetry-metric` (`JetBrains Mono`), followed by unit indicators (e.g., `km/h`, `kW`, `psi`, `°C`).
- Footer reserved for micro sparklines, delta counters (`+2.4%`), or progress tracks with neon glow fills.

### Stats Badges & Status Chips
- Pill-shaped (`rounded-full`), height `20px` to `24px`, utilizing `label-sm` monospace typography in uppercase.
- Built with a dual-color schema: low-opacity tinted background (`12%`) paired with high-luminance text and an animated pulsing status dot (`6px`) for live telemetry events (e.g., `● LIVE`, `● CHARGING`, `● IDLE`).

### Polished Form Inputs & Filters
- Background: `#0B1120`, border: 1px solid `#334155`.
- Focus State: Border snaps to `#00E5FF` with a zero-spread outline glow (`box-shadow: 0 0 0 1px #00E5FF`).
- Input text rendered in high-contrast neutral (`#F8FAFC`) with trailing technical units (e.g., `VIN`, `LAT/LONG`, `ODOMETER`).

### Checkboxes, Toggles & Radios
- Toggles resemble physical illuminated rocker switches: track in `#1E293B`, thumb illuminated in `#00E5FF` when active.
- Checkboxes: 16x16px, `rounded: 2px`, slate background with high-contrast electric check indicator.

### Automotive Icons & Instrumentation Symbols
- Rendered in a unified 1.5px stroke weight.
- Standard set includes: Battery Pack/SOC, Engine Diagnostic, Tire Pressure (TPMS), Odometer, GPS Transceiver, Fleet Node, Geofence Boundary, and Vehicle Silhouette presets (Sedan, Heavy Truck, EV Delivery Van).