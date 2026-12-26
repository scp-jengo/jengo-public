---
name: beautiful-ui
description: Generate Lovable.dev quality UIs using systematic design intelligence. Multi-pass generation with design system enforcement, visual hierarchy critique, and production-ready polish.
keywords: [ui, design, beautiful, lovable, saas, landing page, component, tailwind, react]
---

# Beautiful UI Generator

Generate production-quality UIs with Lovable.dev-level polish using systematic design constraints and multi-pass refinement.

## What This Does

Orchestrates Claude through a 4-pass generation pipeline:

1. **Structure Pass** - Generate semantic React/TypeScript structure
2. **Design System Pass** - Apply colors, typography, spacing from design system
3. **Critique Pass** - Analyze and fix visual hierarchy issues
4. **Polish Pass** - Add animations, hover states, accessibility

## Design System

Located in `C:\scripts\design-engine\`:

- **design-system/** - Colors, typography, spacing, elevation, motion (JSON)
- **layout-patterns/** - Full page structures (Markdown)
- **component-patterns/** - Component variations (Markdown)
- **critique-rules/** - Automated quality checks (Markdown)
- **scaffolds/** - Base templates (React/TypeScript)

## Usage

### Basic Generation

When user requests: "Generate a beautiful landing page for [product]"

**Execute:**

```powershell
C:\scripts\design-engine\generate-beautiful-ui.ps1 `
  -Description "[product description]" `
  -LayoutPattern "saas-landing" `
  -ColorPalette "saas-modern"
```

### Layout Patterns

- `saas-landing` - Modern SaaS landing page (hero + features + CTA + footer)
- `dashboard` - Application dashboard (TBD)
- `marketing` - Marketing site (TBD)
- `ecommerce` - E-commerce product page (TBD)

### Color Palettes

- `saas-modern` - Blue/purple gradient (default)
- `fintech` - Professional blue/cyan
- `ecommerce` - Pink/orange

## The 4-Pass Process

### Pass 1: Structure
**Goal:** Semantic HTML/React structure only

**Your role:**
1. Read the layout pattern file
2. Generate React component with sections
3. Use semantic HTML (header, nav, section, footer)
4. NO Tailwind classes yet
5. Placeholder content that makes sense
6. Save as `structure.tsx`

**Example output:**
```tsx
export default function LandingPage() {
  return (
    <div>
      <nav>
        <div>Logo</div>
        <div>Navigation links</div>
      </nav>
      <section> {/* Hero */}
        <h1>Headline</h1>
        <p>Subheadline</p>
      </section>
      <section> {/* Features */}
        <h2>Features</h2>
        <div> {/* Grid */} </div>
      </section>
    </div>
  )
}
```

### Pass 2: Design System
**Goal:** Apply design system (colors, typography, spacing)

**Your role:**
1. Read design system JSON files
2. Read structure.tsx
3. Apply Tailwind classes ONLY from design system
4. Follow typography hierarchy rules
5. Follow spacing rhythm rules
6. Save as `styled.tsx`

**Rules:**
- Hero headline: `text-6xl font-bold leading-tight`
- Section headlines: `text-4xl font-bold`
- Body text: `text-base leading-relaxed text-neutral-600`
- Section padding: `py-24` (desktop)
- Container: `max-w-7xl mx-auto px-8`
- Cards: `rounded-2xl shadow-md`
- Buttons: `rounded-lg px-8 py-3`

**Example transformation:**
```tsx
// Before
<h1>Headline</h1>

// After
<h1 className="text-6xl font-bold leading-tight text-neutral-900">
  Headline
</h1>
```

### Pass 3: Critique
**Goal:** Identify and fix visual hierarchy issues

**Your role:**
1. Read critique-rules/visual-hierarchy.md
2. Read styled.tsx
3. Check:
   - Size contrast (≥ 1.25x between levels)
   - Color hierarchy (neutral-900 → 600 → 500)
   - Spacing rhythm (from scale: 16, 24, 32, 48, 64, 96)
   - Responsive breakpoints
4. Fix all issues
5. Save as `improved.tsx`

**Common fixes:**
- Headline too small → increase to text-5xl or text-6xl
- Insufficient spacing → increase from py-8 to py-24
- Poor contrast → adjust color from neutral-500 to neutral-900
- Missing gaps → add gap-12 to grids

### Pass 4: Polish
**Goal:** Add final touches for production readiness

**Your role:**
1. Read motion.json for animation rules
2. Read improved.tsx (or styled.tsx if critique skipped)
3. Add:
   - Hover states on all interactive elements
   - Focus states for accessibility
   - Smooth transitions (`transition-all duration-200`)
   - Proper alt text for images
   - ARIA labels where needed
4. Save as `final.tsx`

**Polish checklist:**
- [ ] Buttons: `hover:shadow-lg hover:-translate-y-1`
- [ ] Cards: `hover:shadow-xl hover:-translate-y-2`
- [ ] Links: `hover:opacity-80`
- [ ] Focus states: `focus:ring-2 focus:ring-primary-500`
- [ ] Images: proper alt text and aspect ratio
- [ ] Transitions: consistent duration (200ms-250ms)

## Output Structure

After generation completes, user has:

```
E:\jengo\documents\output\generated-ui\
├── pass1-structure-prompt.txt
├── structure.tsx
├── pass2-design-system-prompt.txt
├── styled.tsx
├── pass3-critique-prompt.txt
├── improved.tsx
├── pass4-polish-prompt.txt
└── final.tsx ← PRODUCTION-READY
```

## Integration Instructions

Tell user:

```
Your beautiful UI is ready! Here's how to use it:

1. **Install dependencies:**
   npm install lucide-react

2. **Copy final.tsx to your project:**
   Copy E:\jengo\documents\output\generated-ui\final.tsx
   to your src/components/ folder

3. **Ensure Tailwind is configured with design tokens:**
   - Copy tailwind.config.js from scaffolds/ if needed
   - Colors, spacing, typography should match design system

4. **Test responsiveness:**
   - Desktop (1280px+)
   - Tablet (768px-1279px)
   - Mobile (< 768px)

5. **Customize content:**
   - Replace placeholder text
   - Add real images
   - Connect to your data/APIs

The component is production-ready with:
✅ Proper visual hierarchy
✅ Responsive design
✅ Hover/focus states
✅ Accessibility (ARIA labels, semantic HTML)
✅ Smooth animations
```

## Design Philosophy

**Key principle:** Intelligence + Constraints = Beauty

Lovable.dev isn't "smarter AI" - it's **constrained AI**.

This skill replicates that by:
1. Enforcing design system rules (colors, typography, spacing)
2. Following proven patterns (layout + component patterns)
3. Multi-pass refinement (structure → style → critique → polish)
4. Quality guardrails (anti-patterns, automated checks)

## Anti-Patterns (Never Generate)

❌ Default blue (#0000ff)
❌ Pure black text (#000)
❌ Tiny fonts (< 16px body text)
❌ Inconsistent spacing (random values not from scale)
❌ Missing hover states
❌ Poor mobile breakpoints
❌ Cluttered hero (> 10 word headline, > 2 CTAs)
❌ No visual hierarchy (everything same size/weight)

## When to Use This Skill

User requests like:
- "Generate a beautiful landing page for [product]"
- "Create a modern SaaS website for [service]"
- "Build a professional marketing site for [company]"
- "Design a landing page with hero, features, and pricing"

## When NOT to Use

- Simple component generation (use standard code gen)
- Backend/API work (not UI focused)
- Editing existing code (not full generation)
- Non-web UI (mobile apps, desktop apps)

## Advanced Usage

### Skip Critique (Faster)
```powershell
.\generate-beautiful-ui.ps1 -Description "..." -SkipCritique
```

### Custom Output Directory
```powershell
.\generate-beautiful-ui.ps1 -Description "..." -OutputDir "C:\projects\my-site"
```

### Different Color Palette
```powershell
.\generate-beautiful-ui.ps1 `
  -Description "Fintech banking app" `
  -ColorPalette "fintech"
```

## Extending the System

### Add New Component Pattern

1. Create `C:\scripts\design-engine\component-patterns\my-component.md`
2. Document:
   - Structure
   - Visual rules
   - Tailwind templates
   - Variations
   - Anti-patterns
   - Quality checklist
3. Reference in generation passes

### Add New Layout Pattern

1. Create `C:\scripts\design-engine\layout-patterns\my-layout.md`
2. Document:
   - Section hierarchy
   - Spacing rhythm
   - Component usage
   - Responsive rules
3. Add to `-LayoutPattern` validation set in script

### Add New Critique Rule

1. Create `C:\scripts\design-engine\critique-rules\my-rule.md`
2. Define:
   - Automated checks
   - Fix patterns
   - Before/after examples
3. Reference in Pass 3

## Quality Metrics

Good output has:
- **Visual hierarchy score**: 9/10+ (clear size/weight/color progression)
- **Spacing rhythm score**: 10/10 (all values from scale)
- **Responsive score**: 9/10+ (works on mobile/tablet/desktop)
- **Polish score**: 9/10+ (hover states, transitions, accessibility)
- **User delight**: High (beautiful, professional, production-ready)

## Success Criteria

Generation is successful when:
1. User says "This looks professional"
2. UI passes accessibility checks (WCAG AA minimum)
3. Responsive on all breakpoints
4. Clear visual hierarchy (no confusion about importance)
5. Polished interactions (hover/focus states work)
6. Ready for production (no "TODO" or placeholders left)

## References

- Design system: `C:\scripts\design-engine\design-system\*.json`
- Patterns: `C:\scripts\design-engine\{layout,component}-patterns\*.md`
- Critique: `C:\scripts\design-engine\critique-rules\*.md`
- README: `C:\scripts\design-engine\README.md`
