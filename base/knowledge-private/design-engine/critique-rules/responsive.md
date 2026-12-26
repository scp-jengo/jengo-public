# Responsive Design Critique Rules

## Overview

60%+ of web traffic is mobile. Responsive design isn't optional - it's critical for usability, SEO (mobile-first indexing), and conversions.

## Breakpoint Standards

Use Tailwind's standard breakpoints:

```typescript
const breakpoints = {
  sm: 640px,   // Small tablets, large phones (landscape)
  md: 768px,   // Tablets
  lg: 1024px,  // Laptops
  xl: 1280px,  // Desktops
  '2xl': 1536px // Large desktops
}
```

**Mobile-first approach**: Write base styles for mobile, then use `md:`, `lg:`, etc. for larger screens.

---

## 1. Touch Targets

**Rule**: All interactive elements must be ≥ 44x44px on mobile

**WCAG Requirement**: Minimum 44x44px (iOS Human Interface Guidelines) or 48x48dp (Android Material Design)

✅ **Good**:
```tsx
// Button with sufficient touch target
<button className="px-6 py-3 bg-primary-600 text-white rounded-lg">
  {/* Visual area: ~120x48px */}
  Click me
</button>

// Icon button with explicit size
<button className="w-12 h-12 flex items-center justify-center bg-white rounded-lg">
  <X className="w-6 h-6" />
</button>

// Link with padding for larger target
<a href="#" className="inline-block py-3 text-primary-600">
  Read more
</a>
```

❌ **Bad**:
```tsx
// Button too small
<button className="px-2 py-1 text-sm">
  {/* Visual area: ~40x28px */}
  Click
</button>

// Icon without padding
<button>
  <X className="w-4 h-4" />  {/* Only 16x16px clickable */}
</button>

// Link without sufficient hit area
<a href="#" className="text-sm">Link</a>  {/* Too small to tap reliably */}
```

**Automated Check**:
```typescript
function checkTouchTargets(element: Element) {
  const rect = element.getBoundingClientRect()
  const minSize = 44

  const isMobile = window.innerWidth < 768

  if (isMobile && (rect.width < minSize || rect.height < minSize)) {
    return {
      pass: false,
      message: `Touch target too small: ${rect.width}x${rect.height}px (need ${minSize}x${minSize}px)`,
      actual: { width: rect.width, height: rect.height },
      required: { width: minSize, height: minSize }
    }
  }

  return { pass: true }
}
```

---

## 2. Text Readability

**Rule**: Text must be readable without zooming

**Requirements**:
- **Minimum**: 16px body text on mobile
- **Line length**: 45-75 characters per line (optimal readability)
- **Line height**: 1.5-1.8 for body text
- **Avoid**: Horizontal scrolling for text

✅ **Good**:
```tsx
<div className="max-w-prose">
  <p className="text-base leading-relaxed text-neutral-700">
    {/* 16px font, 1.625 line-height, max 65ch width */}
    Lorem ipsum dolor sit amet, consectetur adipiscing elit.
  </p>
</div>
```

❌ **Bad**:
```tsx
<p className="text-sm leading-tight text-neutral-700">
  {/* 14px font, 1.25 line-height - hard to read on mobile */}
  Lorem ipsum dolor sit amet, consectetur adipiscing elit.
</p>
```

**Mobile Typography Rules**:
```css
/* Base (mobile) */
body { font-size: 16px; line-height: 1.6; }
h1 { font-size: 32px; line-height: 1.2; }
h2 { font-size: 24px; line-height: 1.3; }

/* Desktop */
@media (min-width: 1024px) {
  body { font-size: 18px; line-height: 1.7; }
  h1 { font-size: 60px; }
  h2 { font-size: 36px; }
}
```

---

## 3. Layout Stacking

**Rule**: Multi-column layouts must stack gracefully on mobile

✅ **Good**:
```tsx
{/* Desktop: 3 columns, Mobile: 1 column stack */}
<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
  <Card />
  <Card />
  <Card />
</div>

{/* Desktop: 50/50 split, Mobile: stack */}
<div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
  <div>{/* Content */}</div>
  <div>{/* Image */}</div>
</div>
```

❌ **Bad**:
```tsx
{/* Always 3 columns - too narrow on mobile */}
<div className="grid grid-cols-3 gap-4">
  <Card />
  <Card />
  <Card />
</div>

{/* Flex with no wrapping */}
<div className="flex gap-4">
  <div className="flex-1">{/* Too narrow on mobile */}</div>
  <div className="flex-1">{/* Too narrow on mobile */}</div>
</div>
```

**Stacking Checklist**:
- [ ] Hero sections: Stack text above image on mobile
- [ ] Feature grids: 1 column mobile, 2-3 columns desktop
- [ ] Sidebars: Stack below main content on mobile
- [ ] Navigation: Hamburger menu on mobile
- [ ] Forms: Full-width fields on mobile

---

## 4. Images & Media

**Rule**: Images must scale appropriately and not overflow

✅ **Good**:
```tsx
{/* Responsive image */}
<img
  src="hero.jpg"
  alt="Product"
  className="w-full h-auto rounded-lg"
/>

{/* Responsive with aspect ratio */}
<div className="aspect-video w-full overflow-hidden rounded-lg">
  <img src="video-thumbnail.jpg" className="w-full h-full object-cover" />
</div>

{/* Responsive video */}
<div className="aspect-video w-full">
  <iframe src="..." className="w-full h-full" />
</div>
```

❌ **Bad**:
```tsx
{/* Fixed width - overflows on mobile */}
<img src="hero.jpg" width="1200" height="600" />

{/* No max-width - breaks layout */}
<img src="large-image.jpg" />
```

**Image Optimization**:
- Use `srcset` for different sizes
- Use WebP with fallback
- Lazy load below-fold images
- Use `object-fit` for consistent aspect ratios

---

## 5. Horizontal Scroll Prevention

**Rule**: Content must not require horizontal scrolling

**Common Causes**:
- Fixed-width containers wider than viewport
- Uncontained long URLs or code blocks
- Tables without overflow handling
- Images without max-width

✅ **Good**:
```tsx
{/* Container respects viewport */}
<div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
  {/* Content */}
</div>

{/* Table with horizontal scroll */}
<div className="overflow-x-auto">
  <table className="min-w-full">
    {/* Table content */}
  </table>
</div>

{/* Code block with overflow */}
<pre className="overflow-x-auto">
  <code>{/* Long code */}</code>
</pre>
```

❌ **Bad**:
```tsx
{/* Fixed width wider than mobile */}
<div className="w-[1200px] mx-auto">
  {/* Content overflows on mobile */}
</div>

{/* Table without scroll container */}
<table className="w-full">
  {/* 10 columns - too wide for mobile */}
</table>
```

**Automated Check**:
```typescript
function checkHorizontalScroll() {
  const bodyWidth = document.body.scrollWidth
  const windowWidth = window.innerWidth

  if (bodyWidth > windowWidth) {
    return {
      pass: false,
      message: `Horizontal scroll detected: body ${bodyWidth}px > viewport ${windowWidth}px`,
      overflowBy: bodyWidth - windowWidth
    }
  }

  return { pass: true }
}
```

---

## 6. Navigation Patterns

**Rule**: Desktop navigation must adapt for mobile

✅ **Good**:
```tsx
<nav className="flex items-center justify-between p-4">
  {/* Logo */}
  <div className="text-xl font-bold">Brand</div>

  {/* Desktop Nav */}
  <div className="hidden md:flex gap-6">
    <a href="#">Features</a>
    <a href="#">Pricing</a>
    <a href="#">About</a>
  </div>

  {/* Mobile Menu Button */}
  <button className="md:hidden p-2">
    <Menu className="w-6 h-6" />
  </button>
</nav>

{/* Mobile Menu (slide-in or dropdown) */}
<div className="md:hidden">
  {/* Mobile navigation */}
</div>
```

❌ **Bad**:
```tsx
{/* Desktop nav that doesn't adapt */}
<nav className="flex gap-8 text-sm">
  <a href="#">Features</a>
  <a href="#">Pricing</a>
  <a href="#">About</a>
  <a href="#">Blog</a>
  <a href="#">Docs</a>
  <a href="#">Contact</a>
  {/* Too many items - overflows on mobile */}
</nav>
```

---

## 7. Spacing & Density

**Rule**: Increase spacing on mobile for easier tapping

```tsx
{/* Responsive spacing */}
<section className="py-12 md:py-16 lg:py-24">
  <div className="space-y-6 md:space-y-8 lg:space-y-12">
    {/* Content */}
  </div>
</section>

{/* Responsive padding */}
<div className="px-4 sm:px-6 lg:px-8">
  {/* Content */}
</div>

{/* Responsive gap */}
<div className="grid grid-cols-1 md:grid-cols-3 gap-4 md:gap-6 lg:gap-8">
  {/* Cards */}
</div>
```

**Spacing Scale by Breakpoint**:
- **Mobile**: Tighter spacing (smaller viewport)
- **Tablet**: Moderate spacing
- **Desktop**: Generous spacing (more space available)

---

## 8. Form Usability

**Rule**: Forms must be easy to fill on mobile

✅ **Good**:
```tsx
<form className="space-y-6">
  {/* Full-width fields on mobile */}
  <div>
    <label htmlFor="email" className="block text-sm font-medium mb-2">
      Email
    </label>
    <input
      id="email"
      type="email"
      autoComplete="email"
      inputMode="email"
      className="w-full px-4 py-3 text-base border border-neutral-300 rounded-lg focus:ring-2 focus:ring-primary-500"
    />
  </div>

  {/* Large, easy-to-tap button */}
  <button
    type="submit"
    className="w-full md:w-auto px-8 py-4 bg-primary-600 text-white rounded-lg font-semibold text-lg"
  >
    Submit
  </button>
</form>
```

**Mobile Form Best Practices**:
- Use `inputMode` for appropriate keyboard (`text`, `email`, `tel`, `numeric`, `decimal`)
- Use `autoComplete` for autofill
- Large input fields (py-3 minimum)
- Labels above inputs (not inline)
- Clear error messages
- Disable autocorrect for usernames/emails

---

## 9. Viewport Meta Tag

**Rule**: Always include proper viewport meta tag

```html
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=5">
```

**Why**:
- `width=device-width`: Use device's native width
- `initial-scale=1`: No zoom on page load
- `maximum-scale=5`: Allow user zoom (accessibility)

❌ **Never** use `maximum-scale=1, user-scalable=no` (blocks accessibility)

---

## 10. Performance on Mobile

**Rule**: Optimize for slower mobile connections

**Critical**:
- Minimize initial bundle size (< 200KB JS gzipped)
- Lazy load images below fold
- Use font-display: swap
- Preload critical resources
- Minimize render-blocking resources

**Testing**:
```bash
# Lighthouse mobile audit
lighthouse https://example.com --only-categories=performance --preset=mobile
```

---

## Testing Checklist

**Manual Testing**:
- [ ] Test on real devices (iOS + Android)
- [ ] Test at 320px width (iPhone SE)
- [ ] Test at 768px (iPad portrait)
- [ ] Test in landscape orientation
- [ ] Test with slow 3G throttling
- [ ] Test with assistive zoom enabled

**Automated Testing**:
```typescript
// Playwright responsive tests
test('should be responsive', async ({ page }) => {
  const viewports = [
    { width: 375, height: 667, name: 'iPhone SE' },
    { width: 768, height: 1024, name: 'iPad' },
    { width: 1280, height: 720, name: 'Desktop' }
  ]

  for (const viewport of viewports) {
    await page.setViewportSize(viewport)
    await page.goto('/')
    // Check no horizontal scroll
    const bodyWidth = await page.evaluate(() => document.body.scrollWidth)
    expect(bodyWidth).toBeLessThanOrEqual(viewport.width)
  }
})
```

---

## Common Responsive Issues

1. **Fixed Widths**: Use `max-w-*` instead of `w-[800px]`
2. **Small Touch Targets**: Ensure 44x44px minimum
3. **Tiny Text**: Never < 16px on mobile
4. **Unresponsive Images**: Always `w-full h-auto`
5. **Horizontal Scroll**: Check with DevTools
6. **Poor Mobile Nav**: Use hamburger menu
7. **Dense Layouts**: Increase spacing on mobile
8. **Hard-to-Tap Links**: Add padding for larger target

---

## Priority Fixes

When responsive issues are found:

1. **Critical** (breaks usability):
   - Horizontal scroll
   - Unreadable text (< 14px)
   - Tiny touch targets (< 36px)
   - No mobile navigation

2. **High** (degrades experience):
   - Images overflow container
   - Forms hard to fill
   - Poor stacking order
   - Insufficient spacing

3. **Medium** (reduces quality):
   - Inefficient layouts
   - Suboptimal breakpoints
   - Missing responsive images
   - Performance issues

---

## Resources

- **Chrome DevTools**: Device emulation
- **BrowserStack**: Real device testing
- **Lighthouse**: Performance + mobile usability
- **WebPageTest**: Mobile performance testing
- **Can I Use**: Browser compatibility
