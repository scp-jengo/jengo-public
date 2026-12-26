# SaaS Landing Page Pattern

## Structure Hierarchy

```
└── Page
    ├── Navigation (sticky)
    ├── Hero Section
    ├── Social Proof
    ├── Features Grid (3 columns)
    ├── How It Works (timeline/steps)
    ├── Testimonials
    ├── Pricing
    ├── CTA Section
    └── Footer
```

## Visual Rules

### Hero Section
- **Height**: 90vh minimum (mobile: 70vh)
- **Background**: Gradient from primary-600 to accent-600
- **Text color**: White
- **Headline**: text-6xl (mobile: text-4xl), font-bold, max-w-4xl
- **Subheadline**: text-xl (mobile: text-lg), font-normal, max-w-2xl, opacity-90
- **CTA buttons**: 2 buttons (primary + ghost), gap-4
- **Padding**: py-24 (mobile: py-16)

### Features Grid
- **Layout**: 3 columns desktop, 1 column mobile
- **Gap**: gap-12 (desktop), gap-8 (mobile)
- **Icon**: 48px, primary-600 background, rounded-2xl, p-3
- **Title**: text-2xl, font-semibold
- **Description**: text-base, text-neutral-600, leading-relaxed

### Social Proof
- **Position**: Directly after hero
- **Layout**: Horizontal logos, grayscale, opacity-60
- **Label**: "Trusted by" text-sm uppercase tracking-wide

### Pricing
- **Layout**: 3 cards, center one highlighted
- **Card**: rounded-2xl, shadow-lg, p-8
- **Highlight**: scale-105, shadow-2xl, border-2 border-primary-500

## Spacing Rhythm
- **Section padding**: py-24 (desktop), py-16 (mobile)
- **Container max-width**: max-w-7xl
- **Container padding**: px-8 (desktop), px-4 (mobile)
- **Vertical gap between sections**: mb-32 (desktop), mb-20 (mobile)

## Tailwind Classes Template

```tsx
// Hero
<section className="relative min-h-[90vh] bg-gradient-to-br from-primary-600 to-accent-600 text-white">
  <div className="mx-auto max-w-7xl px-8 py-24">
    <h1 className="max-w-4xl text-6xl font-bold leading-tight">...</h1>
    <p className="mt-6 max-w-2xl text-xl opacity-90">...</p>
    <div className="mt-10 flex gap-4">
      <button className="rounded-lg bg-white px-8 py-3 font-semibold text-primary-600 shadow-lg transition hover:shadow-xl">...</button>
      <button className="rounded-lg border-2 border-white px-8 py-3 font-semibold transition hover:bg-white/10">...</button>
    </div>
  </div>
</section>

// Features
<section className="py-24">
  <div className="mx-auto max-w-7xl px-8">
    <h2 className="text-center text-4xl font-bold">...</h2>
    <div className="mt-16 grid gap-12 md:grid-cols-3">
      {features.map(feature => (
        <div key={feature.id}>
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-primary-100">
            <Icon className="h-6 w-6 text-primary-600" />
          </div>
          <h3 className="mt-4 text-2xl font-semibold">...</h3>
          <p className="mt-2 leading-relaxed text-neutral-600">...</p>
        </div>
      ))}
    </div>
  </div>
</section>
```

## Anti-Patterns
❌ Don't use default blue (#0000ff)
❌ Don't use inconsistent spacing (mix of 8/12/16)
❌ Don't use tiny fonts (< 16px for body)
❌ Don't stack more than 2 CTAs in hero
❌ Don't use pure black text (#000)
❌ Don't forget hover states on interactive elements

## Quality Checklist
- [ ] Hero has clear value proposition in < 8 words
- [ ] CTA buttons are visually distinct
- [ ] All sections have consistent vertical rhythm
- [ ] Mobile breakpoints tested
- [ ] Hover states on all interactive elements
- [ ] Icons are consistent size and style
- [ ] Sufficient contrast (WCAG AA minimum)
