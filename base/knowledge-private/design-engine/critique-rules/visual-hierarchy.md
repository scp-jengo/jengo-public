# Visual Hierarchy Critique Rules

## Evaluation Criteria

### 1. Size Hierarchy
**Rule**: Clear size progression from most to least important

✅ **Good Example**:
- H1: 72px
- H2: 48px
- H3: 32px
- Body: 16px
- Caption: 14px

❌ **Bad Example**:
- H1: 36px
- H2: 32px
- H3: 28px
(Too little contrast - not enough visual distinction)

**Fix**: Use scale jumps of at least 1.5x between levels

---

### 2. Weight Hierarchy
**Rule**: Important = heavier weight

✅ **Good**:
- Headlines: 700 (bold)
- Subheadings: 600 (semibold)
- Body: 400 (normal)
- Captions: 400 (normal)

❌ **Bad**:
- Everything 600 (no distinction)
- Headlines 400 (too light for importance)

---

### 3. Color Hierarchy
**Rule**: Neutral-900 → 600 → 500 shows decreasing importance

✅ **Good**:
```tsx
<h1 className="text-neutral-900">Primary headline</h1>
<p className="text-neutral-600">Supporting text</p>
<span className="text-neutral-500">Metadata</span>
```

❌ **Bad**:
```tsx
<h1 className="text-neutral-600">Headline</h1>  // Too light
<p className="text-neutral-900">Body</p>        // Too dark for secondary
```

---

### 4. Spacing Hierarchy
**Rule**: More important = more space around it

✅ **Good**:
- Hero headline: 96px padding top/bottom
- Section headline: 64px padding top/bottom
- Subsection: 32px padding top/bottom

❌ **Bad**:
- Inconsistent spacing (48px, 37px, 29px - no pattern)
- Everything same spacing (no hierarchy)

---

## Automated Checks

### Check 1: Size Contrast
```typescript
function checkSizeContrast(elements: Element[]) {
  const sizes = elements.map(el => getFontSize(el))
  const sorted = sizes.sort((a, b) => b - a)

  for (let i = 0; i < sorted.length - 1; i++) {
    const ratio = sorted[i] / sorted[i + 1]
    if (ratio < 1.25) {
      return {
        pass: false,
        message: `Insufficient size contrast: ${sorted[i]}px vs ${sorted[i+1]}px (ratio: ${ratio})`
      }
    }
  }
  return { pass: true }
}
```

### Check 2: Color Contrast (WCAG)
```typescript
function checkColorContrast(foreground: string, background: string) {
  const ratio = getContrastRatio(foreground, background)

  return {
    pass: ratio >= 4.5,
    ratio,
    level: ratio >= 7 ? 'AAA' : ratio >= 4.5 ? 'AA' : 'Fail'
  }
}
```

### Check 3: Spacing Rhythm
```typescript
function checkSpacingRhythm(sections: Element[]) {
  const spacings = sections.map(s => getPaddingY(s))

  // Check if follows scale (e.g., 16, 24, 32, 48, 64, 96)
  const validScale = [16, 24, 32, 48, 64, 96]

  const invalid = spacings.filter(s => !validScale.includes(s))

  if (invalid.length > 0) {
    return {
      pass: false,
      message: `Off-scale spacing found: ${invalid.join(', ')}px`
    }
  }
  return { pass: true }
}
```

---

## Visual Density Analysis

### Too Dense (Common Problem)
**Symptoms**:
- Text line-height < 1.4
- Section padding < 48px
- Element gap < 16px
- No breathing room

**Fix**:
```tsx
// Before
<section className="py-8">
  <div className="space-y-2">
    <h2 className="text-2xl leading-tight">...</h2>
    <p className="leading-tight">...</p>
  </div>
</section>

// After
<section className="py-24">
  <div className="space-y-6">
    <h2 className="text-4xl leading-tight">...</h2>
    <p className="leading-relaxed">...</p>
  </div>
</section>
```

### Too Sparse (Less Common)
**Symptoms**:
- Section padding > 128px
- Element gap > 64px
- Feels disconnected

**Fix**: Reduce spacing to 64-96px for sections, 32-48px for elements

---

## Mathematical Hierarchy

### Typography Scale (1.25 ratio - "Major Third")
```
Base: 16px
Scale: 16, 20, 25, 31, 39, 49, 61, 76
```

### Typography Scale (1.5 ratio - "Perfect Fifth")
```
Base: 16px
Scale: 16, 24, 36, 54, 81
```

### Spacing Scale (Geometric)
```
4, 8, 12, 16, 24, 32, 48, 64, 96, 128
```

---

## Critique Prompts

Use these when reviewing generated UI:

```
1. "Analyze the visual hierarchy. Are the most important elements clearly the largest/boldest?"

2. "Check spacing rhythm. Are all spacings from the standard scale (16, 24, 32, 48, 64, 96)?"

3. "Evaluate color hierarchy. Does neutral-900 → 600 → 500 match importance levels?"

4. "Test size contrast. Is there at least 1.25x ratio between adjacent hierarchy levels?"

5. "Check density. Does the design have sufficient breathing room (py-24 on sections)?"
```

---

## Priority Fixes

When hierarchy is broken, fix in this order:

1. **Size** - Most impactful (headline too small = instant problem)
2. **Spacing** - Second most noticeable (cramped = unprofessional)
3. **Weight** - Reinforces importance
4. **Color** - Subtle but important

---

## Examples

### Before (Poor Hierarchy)
```tsx
<section className="py-8">
  <h2 className="text-2xl font-normal text-neutral-600">Features</h2>
  <p className="mt-2 text-lg font-semibold text-neutral-900">
    Check out what we offer
  </p>
  <div className="mt-4 grid grid-cols-3 gap-4">
    {/* Features */}
  </div>
</section>
```

**Problems**:
- Headline lighter than body (inverted weight)
- Headline lighter color than body (inverted color)
- Tiny spacing (py-8, mt-2, mt-4, gap-4)
- Headline too small (text-2xl for section header)

### After (Good Hierarchy)
```tsx
<section className="py-24">
  <h2 className="text-4xl font-bold text-neutral-900">Features</h2>
  <p className="mt-4 text-lg font-normal text-neutral-600">
    Check out what we offer
  </p>
  <div className="mt-16 grid grid-cols-3 gap-12">
    {/* Features */}
  </div>
</section>
```

**Improvements**:
- Clear size hierarchy (4xl headline vs lg body)
- Clear weight hierarchy (bold vs normal)
- Clear color hierarchy (900 vs 600)
- Generous spacing (py-24, mt-16, gap-12)
