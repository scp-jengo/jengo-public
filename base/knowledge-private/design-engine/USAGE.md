# Usage Guide

## Quick Start

```powershell
# Generate a SaaS landing page
C:\scripts\design-engine\generate-beautiful-ui.ps1 `
  -Description "AI-powered project management platform for remote teams"

# That's it! Follow the prompts for each pass.
```

## Step-by-Step Workflow

### 1. Run the Generator

```powershell
.\generate-beautiful-ui.ps1 -Description "Your product description"
```

### 2. Pass 1: Generate Structure

**What you'll see:**
```
[PASS 1/4] Generating structure...
[Prompt displayed]
[Waiting for Pass 1 completion - structure should be in E:\jengo\documents\output\generated-ui\structure.tsx]
Generate the structure and save it as 'structure.tsx', then press Enter to continue...
```

**Your task:**
1. Read the displayed prompt
2. Generate a React component with semantic structure (no styling)
3. Save it as `structure.tsx` in the output directory
4. Press Enter

**Example structure.tsx:**
```tsx
export default function LandingPage() {
  return (
    <div>
      <nav>
        <div>Brand Logo</div>
        <div>
          <a href="#features">Features</a>
          <a href="#pricing">Pricing</a>
          <button>Get Started</button>
        </div>
      </nav>

      <section>
        <h1>Build Amazing Products Faster</h1>
        <p>The modern platform for teams who want to ship quality.</p>
        <div>
          <button>Start Free Trial</button>
          <button>Watch Demo</button>
        </div>
      </section>

      <section id="features">
        <p>Features</p>
        <h2>Everything you need to succeed</h2>
        <div>
          {/* Feature cards will go here */}
        </div>
      </section>
    </div>
  )
}
```

### 3. Pass 2: Apply Design System

**What you'll see:**
```
[PASS 2/4] Applying design system...
[Prompt with design system rules]
[Waiting for Pass 2 completion - styled component should be in styled.tsx]
```

**Your task:**
1. Read structure.tsx
2. Apply Tailwind classes following the design system rules in the prompt
3. Save as `styled.tsx`
4. Press Enter

**Example transformation:**
```tsx
// Before (structure.tsx)
<h1>Build Amazing Products Faster</h1>

// After (styled.tsx)
<h1 className="text-6xl font-bold leading-tight text-neutral-900 max-w-4xl">
  Build Amazing Products Faster
</h1>
```

### 4. Pass 3: Critique and Improve

**What you'll see:**
```
[PASS 3/4] Critique and improve...
[Critique rules displayed]
[Waiting for Pass 3 completion - improved component should be in improved.tsx]
```

**Your task:**
1. Read styled.tsx
2. Check visual hierarchy, spacing rhythm, responsive design
3. Fix any issues
4. Save as `improved.tsx`
5. Press Enter

**Common fixes:**
- Headline too small → `text-4xl` to `text-6xl`
- Spacing too tight → `py-8` to `py-24`
- Poor contrast → `text-neutral-500` to `text-neutral-900`
- Missing gaps → Add `gap-12` to grids

### 5. Pass 4: Add Polish

**What you'll see:**
```
[PASS 4/4] Adding polish...
[Motion system and polish rules]
[Waiting for Pass 4 completion - final component should be in final.tsx]
```

**Your task:**
1. Read improved.tsx (or styled.tsx if critique was skipped)
2. Add hover states, transitions, accessibility features
3. Save as `final.tsx`
4. Press Enter

**Example polish:**
```tsx
// Add to button
className="... transition hover:shadow-lg hover:-translate-y-1"

// Add to card
className="... transition hover:shadow-xl hover:-translate-y-2"

// Add to link
className="... transition hover:opacity-80"

// Add focus state
className="... focus:ring-2 focus:ring-primary-500 focus:outline-none"
```

### 6. Review Output

After Pass 4, you'll see:
```
=== GENERATION COMPLETE ===

Output files:
  - structure.tsx    (Pass 1: Structure)
  - styled.tsx       (Pass 2: Design System)
  - improved.tsx     (Pass 3: Critique)
  - final.tsx        (Pass 4: Polish)

Location: E:\jengo\documents\output\generated-ui

Next steps:
1. Review final.tsx
2. Copy to your React project
3. Install dependencies: npm install lucide-react
4. Test responsiveness
```

## Advanced Options

### Skip Critique Pass

If you want faster generation and trust the design system application:

```powershell
.\generate-beautiful-ui.ps1 `
  -Description "..." `
  -SkipCritique
```

This skips Pass 3, going directly from styled.tsx → final.tsx.

### Different Color Palette

```powershell
.\generate-beautiful-ui.ps1 `
  -Description "Fintech banking platform" `
  -ColorPalette "fintech"
```

Available palettes:
- `saas-modern` - Blue/purple gradient (default)
- `fintech` - Professional blue/cyan
- `ecommerce` - Pink/orange

### Custom Output Directory

```powershell
.\generate-beautiful-ui.ps1 `
  -Description "..." `
  -OutputDir "C:\projects\my-site\src\components"
```

### Different Layout Pattern

```powershell
.\generate-beautiful-ui.ps1 `
  -Description "..." `
  -LayoutPattern "saas-landing"
```

Available patterns:
- `saas-landing` (default)
- More coming soon (dashboard, marketing, ecommerce)

## Integration Workflow

### Option 1: New React Project

```bash
# Create Vite + React project
npm create vite@latest my-beautiful-site -- --template react-ts

# Install dependencies
cd my-beautiful-site
npm install
npm install -D tailwindcss postcss autoprefixer
npm install lucide-react

# Initialize Tailwind
npx tailwindcss init -p

# Copy Tailwind config
# From: C:\scripts\design-engine\scaffolds\tailwind.config.js
# To:   my-beautiful-site/tailwind.config.js

# Add Tailwind directives to src/index.css
@tailwind base;
@tailwind components;
@tailwind utilities;

# Copy final.tsx to src/components/
# Import and use in App.tsx

npm run dev
```

### Option 2: Existing React Project

```bash
# Install Lucide icons
npm install lucide-react

# Update tailwind.config.js with design tokens
# (merge colors, spacing, etc. from scaffolds/tailwind.config.js)

# Copy final.tsx to src/components/

# Import and use
```

## Testing Checklist

After integration, test:

### Desktop (1280px+)
- [ ] Hero section full height
- [ ] Features grid 3 columns
- [ ] Pricing table 3 columns
- [ ] All sections readable
- [ ] Generous spacing

### Tablet (768px-1279px)
- [ ] Features grid 2 columns
- [ ] Pricing table 2 columns (or stacked)
- [ ] Navigation responsive

### Mobile (< 768px)
- [ ] All grids 1 column
- [ ] Hero headline readable (text-4xl)
- [ ] Buttons stack vertically
- [ ] Navigation burger menu (if implemented)

### Interactions
- [ ] Hover states on buttons
- [ ] Hover states on cards
- [ ] Focus states visible on keyboard navigation
- [ ] Transitions smooth (200-250ms)

### Accessibility
- [ ] Semantic HTML (header, nav, section, footer)
- [ ] Heading hierarchy (h1 → h2 → h3)
- [ ] Alt text on images
- [ ] ARIA labels on icons
- [ ] Keyboard navigable

## Customization

### Replace Placeholder Content

```tsx
// Before (placeholder)
<h1 className="...">Build Amazing Products Faster</h1>

// After (your content)
<h1 className="...">Track Climate Data with AI</h1>
```

### Add Your Images

```tsx
// Before (placeholder)
<img src="dashboard.png" alt="Dashboard" className="..." />

// After (your images)
<img src="/images/hero-dashboard.png" alt="Climate Analytics Dashboard" className="..." />
```

### Connect to APIs

```tsx
// Before (static data)
const features = [
  { id: 1, icon: Zap, title: "Fast", description: "..." },
  // ...
]

// After (from API)
const { data: features } = useQuery('/api/features')
```

## Troubleshooting

### Tailwind classes not working

**Problem:** Classes like `text-6xl` or `py-24` not applying

**Solution:**
1. Check `tailwind.config.js` has correct `content` paths
2. Ensure Tailwind directives in CSS file
3. Restart dev server (`npm run dev`)

### Icons not showing

**Problem:** Lucide icons appear as `[object Object]`

**Solution:**
```bash
npm install lucide-react
```

Then import:
```tsx
import { Zap, Check, Star } from 'lucide-react'
```

### Layout breaks on mobile

**Problem:** Desktop layout doesn't adapt to mobile

**Solution:** Check responsive classes:
```tsx
// Wrong
<div className="grid-cols-3">

// Right
<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3">
```

### Colors look wrong

**Problem:** Colors don't match design system

**Solution:** Ensure `tailwind.config.js` extends colors:
```js
theme: {
  extend: {
    colors: {
      primary: { 50: '#f0f9ff', ... },
      // Must match design-system/colors.json
    }
  }
}
```

## Tips for Best Results

1. **Be specific in description**: "AI climate analytics platform" > "analytics tool"

2. **Choose right palette**: Match your industry (fintech = fintech palette)

3. **Review each pass**: Don't just press Enter - actually check the output

4. **Test mobile first**: Most users are mobile, ensure it looks good

5. **Customize after generation**: The output is a starting point, make it yours

6. **Keep design tokens**: Don't break the scale with arbitrary values

7. **Maintain hierarchy**: Don't make everything text-4xl

8. **Use system fonts**: Inter, system-ui work everywhere

9. **Test accessibility**: Use keyboard navigation, check contrast

10. **Iterate**: Run multiple times with different descriptions to compare
