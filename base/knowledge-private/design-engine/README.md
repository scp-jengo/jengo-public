# Beautiful UI Design Engine

Open-source Lovable.dev alternative for Claude Code CLI.

## What is this?

A systematic design intelligence layer that makes Claude Code generate **production-quality UIs** with Lovable.dev-level polish.

## The Problem

Claude Code is incredibly intelligent, but by default generates **functional but ugly** UIs because:
- No enforced design system
- No visual hierarchy rules
- No multi-pass refinement
- No quality guardrails

Lovable.dev solves this with:
- Opinionated design constraints
- Pre-built component patterns
- Internal critique loops
- Production-ready defaults

This project replicates that approach **as open-source infrastructure**.

## How It Works

### 3-Layer Architecture

#### Layer 1: Design Knowledge Base
Structured design intelligence stored as JSON and Markdown:
- `design-system/colors.json` - Color palettes and semantic mappings
- `design-system/typography.json` - Type scale, hierarchy rules
- `design-system/spacing.json` - Spacing scale, rhythm rules
- `design-system/elevation.json` - Shadows, border radius
- `design-system/motion.json` - Transitions, animations

#### Layer 2: Pattern Libraries
Reusable layout and component patterns:
- `layout-patterns/saas-landing.md` - Full page structure
- `component-patterns/hero.md` - Hero section variations
- `component-patterns/feature-grid.md` - Feature grids
- More patterns TBD (pricing, testimonials, etc.)

#### Layer 3: Multi-Pass Generation
Orchestrated refinement pipeline:
1. **Structure** - Generate semantic HTML/React structure
2. **Design System** - Apply colors, typography, spacing
3. **Critique** - Analyze and fix hierarchy issues
4. **Polish** - Add animations, hover states, accessibility

### Critique Rules
Automated checks for:
- `critique-rules/visual-hierarchy.md` - Size, weight, color, spacing
- More rules TBD (accessibility, performance, etc.)

## Usage

### Basic Generation

```powershell
.\generate-beautiful-ui.ps1 `
  -Description "AI-powered analytics platform for climate data" `
  -LayoutPattern "saas-landing" `
  -ColorPalette "saas-modern"
```

This creates 4 files:
- `structure.tsx` - Base structure
- `styled.tsx` - With design system applied
- `improved.tsx` - After critique pass
- `final.tsx` - Production-ready

### Available Options

**Layout Patterns:**
- `saas-landing` - Modern SaaS landing page
- `dashboard` - Application dashboard (TBD)
- `marketing` - Marketing site (TBD)
- `ecommerce` - E-commerce product page (TBD)

**Color Palettes:**
- `saas-modern` - Blue/purple gradient (default)
- `fintech` - Professional blue/cyan
- `ecommerce` - Pink/orange

### Advanced Usage

```powershell
# Skip critique pass (faster, less polished)
.\generate-beautiful-ui.ps1 -Description "..." -SkipCritique

# Custom output directory
.\generate-beautiful-ui.ps1 -Description "..." -OutputDir "C:\projects\my-site\src"

# Verbose logging
.\generate-beautiful-ui.ps1 -Description "..." -Verbose
```

## Design System

### Typography Scale
Based on **Major Third (1.25)** ratio:
```
xs:  12px
sm:  14px
base: 16px
lg:  18px
xl:  20px
2xl: 24px
3xl: 30px
4xl: 36px
5xl: 48px
6xl: 60px
```

### Spacing Scale
Geometric progression:
```
4, 8, 12, 16, 24, 32, 48, 64, 96, 128
```

### Color Philosophy
- **Primary**: Brand color (blue by default)
- **Accent**: Secondary brand color (purple)
- **Neutral**: Gray scale (50-900)
- **Semantic**: Success, warning, error

### Component Defaults
- Cards: `rounded-2xl shadow-md`
- Buttons: `rounded-lg px-8 py-3`
- Sections: `py-24` (desktop), `py-16` (mobile)
- Containers: `max-w-7xl mx-auto px-8`

## Tech Stack

- **React** - Component framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Utility-first styling
- **Lucide React** - Icon library
- **Framer Motion** - Animations (optional)

## Scaffold Template

The base scaffold (`scaffolds/react-tailwind-template.tsx`) includes:
- Navigation with sticky header
- Gradient hero section
- Feature grid with icons
- CTA section
- Footer

All components follow design system rules.

## Quality Guardrails

### Visual Hierarchy Checks
- Size contrast ≥ 1.25x between levels
- Color progression: neutral-900 → 600 → 500
- Weight hierarchy: bold → semibold → normal
- Spacing rhythm from standard scale

### Anti-Patterns
❌ Default blue (#0000ff)
❌ Pure black text (#000)
❌ Tiny fonts (< 16px body)
❌ Inconsistent spacing
❌ Missing hover states
❌ Poor mobile breakpoints

## Comparison to Lovable

| Feature | Lovable.dev | This Engine |
|---------|-------------|-------------|
| Design system | ✅ Built-in | ✅ JSON-defined |
| Component patterns | ✅ Proprietary | ✅ Open-source |
| Multi-pass refinement | ✅ Automatic | ✅ PowerShell orchestrated |
| Critique loop | ✅ Internal | ✅ Rule-based |
| Instant preview | ✅ Web UI | ❌ Manual (for now) |
| Lock-in | ❌ Vendor | ✅ Fully open |

## Roadmap

### Phase 1 (Current)
- [x] Design system (colors, typography, spacing, elevation, motion)
- [x] Layout patterns (SaaS landing)
- [x] Component patterns (hero, feature grid)
- [x] Critique rules (visual hierarchy)
- [x] Multi-pass generation script
- [x] Base scaffold template

### Phase 2 (Next)
- [ ] More layout patterns (dashboard, marketing, ecommerce)
- [ ] More component patterns (pricing, testimonials, FAQ)
- [ ] Accessibility critique rules
- [ ] Responsive design checks
- [ ] Claude Code skill integration

### Phase 3 (Future)
- [ ] Automated preview (Playwright)
- [ ] Design agent (autonomous critique)
- [ ] Figma export
- [ ] Component library generator
- [ ] Dark mode support

## Contributing

This is designed to be **extensible**.

### Add a Layout Pattern
1. Create `layout-patterns/my-pattern.md`
2. Follow the structure of `saas-landing.md`
3. Include visual rules, Tailwind templates, anti-patterns

### Add a Component Pattern
1. Create `component-patterns/my-component.md`
2. Document variations, design tokens, examples
3. Include accessibility guidelines

### Add a Critique Rule
1. Create `critique-rules/my-rule.md`
2. Define automated checks
3. Provide before/after examples

## Philosophy

**Intelligence alone is not enough.**

Lovable's advantage isn't smarter AI - it's **constrained intelligence**.

This project proves that with the right infrastructure:
- Design systems
- Pattern libraries
- Critique loops
- Quality guardrails

Claude Code can **equal or exceed** Lovable's output quality.

The difference is **systematic thinking**, not model size.

## License

MIT - Use freely, commercially or otherwise.

## Credits

Inspired by:
- **Lovable.dev** - Design-constrained AI UI generation
- **shadcn/ui** - Component patterns and philosophy
- **Tailwind CSS** - Utility-first design system
- **Anthropic Claude** - The intelligence layer
