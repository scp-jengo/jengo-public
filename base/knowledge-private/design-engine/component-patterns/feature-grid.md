# Feature Grid Pattern

## Structure

```tsx
<section className="feature-grid-section">
  <Container>
    <SectionHeader>
      <Eyebrow />
      <Headline />
      <Description />
    </SectionHeader>
    <Grid columns={3}>
      {features.map(feature => (
        <FeatureCard key={feature.id}>
          <Icon />
          <Title />
          <Description />
        </FeatureCard>
      ))}
    </Grid>
  </Container>
</section>
```

## Visual Rules

### Section Header
- **Eyebrow**: text-sm, uppercase, tracking-wide, text-primary-600, font-semibold
- **Headline**: text-4xl, font-bold, text-neutral-900, max-w-3xl, mx-auto, text-center
- **Description**: text-lg, text-neutral-600, max-w-2xl, mx-auto, text-center, mt-4

### Grid Layout
- **Columns**: 3 (desktop), 2 (tablet), 1 (mobile)
- **Gap**: 48px (desktop), 32px (mobile)
- **Margin top from header**: 64px

### Feature Card
- **Icon container**:
  - Size: 48px × 48px
  - Background: primary-100
  - Border radius: 12px
  - Icon: 24px, primary-600
  - Padding: 12px
- **Title**:
  - Size: text-xl
  - Weight: font-semibold
  - Color: neutral-900
  - Margin top: 16px
- **Description**:
  - Size: text-base
  - Color: neutral-600
  - Line height: 1.6
  - Margin top: 8px

## Layout Variations

### Standard Grid (3 columns)
```tsx
<section className="py-24 bg-white">
  <div className="max-w-7xl mx-auto px-8">
    <div className="text-center">
      <p className="text-sm font-semibold uppercase tracking-wide text-primary-600">
        Features
      </p>
      <h2 className="mt-2 text-4xl font-bold text-neutral-900">
        Everything you need to succeed
      </h2>
      <p className="mt-4 text-lg text-neutral-600 max-w-2xl mx-auto">
        Powerful features built for modern teams
      </p>
    </div>

    <div className="mt-16 grid gap-12 md:grid-cols-3">
      {features.map(feature => (
        <div key={feature.id}>
          <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary-100">
            <feature.icon className="h-6 w-6 text-primary-600" />
          </div>
          <h3 className="mt-4 text-xl font-semibold text-neutral-900">
            {feature.title}
          </h3>
          <p className="mt-2 text-base leading-relaxed text-neutral-600">
            {feature.description}
          </p>
        </div>
      ))}
    </div>
  </div>
</section>
```

### Card Style (with backgrounds)
```tsx
<div className="mt-16 grid gap-8 md:grid-cols-3">
  {features.map(feature => (
    <div
      key={feature.id}
      className="rounded-2xl bg-gradient-to-br from-white to-neutral-50 p-8 shadow-md hover:shadow-lg transition"
    >
      <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary-600">
        <feature.icon className="h-6 w-6 text-white" />
      </div>
      <h3 className="mt-6 text-xl font-semibold text-neutral-900">
        {feature.title}
      </h3>
      <p className="mt-3 text-base leading-relaxed text-neutral-600">
        {feature.description}
      </p>
    </div>
  ))}
</div>
```

### Asymmetric Grid (featured item)
```tsx
<div className="mt-16 grid gap-8 md:grid-cols-3">
  {/* Featured item - spans 2 columns */}
  <div className="md:col-span-2 rounded-2xl bg-primary-600 p-12 text-white">
    <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-white/20">
      <StarIcon className="h-8 w-8 text-white" />
    </div>
    <h3 className="mt-6 text-3xl font-bold">
      Our flagship feature
    </h3>
    <p className="mt-4 text-lg opacity-90 leading-relaxed">
      Detailed description of the most important feature with more space to explain benefits.
    </p>
  </div>

  {/* Regular items */}
  {otherFeatures.map(feature => (
    <div key={feature.id} className="...">
      {/* Standard feature card */}
    </div>
  ))}
</div>
```

### With Stats
```tsx
<div className="mt-16 grid gap-12 md:grid-cols-3">
  {features.map(feature => (
    <div key={feature.id}>
      <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary-100">
        <feature.icon className="h-6 w-6 text-primary-600" />
      </div>
      <div className="mt-4 text-4xl font-bold text-primary-600">
        {feature.stat}
      </div>
      <h3 className="mt-2 text-xl font-semibold text-neutral-900">
        {feature.title}
      </h3>
      <p className="mt-2 text-base leading-relaxed text-neutral-600">
        {feature.description}
      </p>
    </div>
  ))}
</div>
```

## Icon Guidelines

### Recommended Icon Sets
- **Lucide React** (preferred - consistent, modern)
- **Heroicons** (solid for filled, outline for line)
- **Phosphor Icons** (extensive set)

### Icon Rules
- All icons same style (don't mix outline + filled)
- Consistent size (24px recommended)
- Consistent visual weight
- Match color scheme (primary-600 or neutral-600)

## Spacing Mathematics

```
Section padding:     96px (top/bottom)
Header to grid:      64px
Grid gap:            48px
Icon to title:       16px
Title to desc:       8px
Card padding:        32px (if using cards)
```

## Responsive Breakpoints

```tsx
// Mobile: 1 column
className="grid gap-8 sm:grid-cols-2 lg:grid-cols-3"

// Tablet: 2 columns
className="grid gap-8 md:grid-cols-2 lg:grid-cols-3"

// Always 3 columns (use with caution)
className="grid gap-8 grid-cols-1 sm:grid-cols-2 lg:grid-cols-3"
```

## Animation Example

```tsx
// Stagger fade-in
<motion.div
  className="grid gap-12 md:grid-cols-3"
  initial="hidden"
  whileInView="visible"
  viewport={{ once: true }}
  variants={{
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: { staggerChildren: 0.1 }
    }
  }}
>
  {features.map(feature => (
    <motion.div
      key={feature.id}
      variants={{
        hidden: { opacity: 0, y: 20 },
        visible: { opacity: 1, y: 0 }
      }}
    >
      {/* Feature content */}
    </motion.div>
  ))}
</motion.div>
```

## Quality Checklist

- [ ] 3, 6, or 9 features (divisible by 3)
- [ ] All icons same style
- [ ] Descriptions similar length (±20 words)
- [ ] Clear visual hierarchy (icon → title → description)
- [ ] Responsive grid (3 → 2 → 1 columns)
- [ ] Hover states if cards have backgrounds
- [ ] Sufficient spacing between items

## Anti-Patterns

❌ Too many features (> 9 causes overwhelm)
❌ Mixing icon styles (outline + filled)
❌ Inconsistent description lengths
❌ Too little spacing (< 32px gap)
❌ Using body text for titles
❌ No visual hierarchy (everything same size)
