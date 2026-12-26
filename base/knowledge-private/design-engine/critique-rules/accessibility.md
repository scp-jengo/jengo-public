# Accessibility Critique Rules

## Evaluation Criteria

Accessibility is not optional - it's a legal requirement (ADA, Section 508, WCAG) and affects 2.4 billion people worldwide with disabilities.

### WCAG Compliance Levels

- **Level A**: Minimum (legal requirement in many jurisdictions)
- **Level AA**: Standard target (recommended for all sites)
- **Level AAA**: Enhanced (gold standard, not always feasible)

**Target for this system: WCAG 2.1 Level AA minimum**

---

## 1. Color Contrast

**Rule**: Text must have sufficient contrast against background

**WCAG Requirements:**
- **Normal text (< 18px)**: 4.5:1 minimum
- **Large text (≥ 18px or ≥ 14px bold)**: 3:1 minimum
- **UI components & graphics**: 3:1 minimum

✅ **Good Examples**:
```tsx
// High contrast - passes AA
<p className="text-neutral-900 bg-white">Black on white: 21:1</p>

// Sufficient for large text
<h1 className="text-5xl text-neutral-700 bg-white">Gray on white: 4.6:1</h1>

// Primary button with good contrast
<button className="bg-primary-600 text-white">Blue background: 4.5:1</button>
```

❌ **Bad Examples**:
```tsx
// Insufficient contrast - fails AA
<p className="text-neutral-400 bg-white">Light gray on white: 2.9:1</p>

// Fails for normal-sized text
<p className="text-neutral-600 bg-neutral-100">Gray on light gray: 3.8:1</p>

// Accent color too light
<a className="text-accent-400">Link too light</a>
```

**Automated Check:**
```typescript
function checkColorContrast(foreground: string, background: string, fontSize: number, isBold: boolean) {
  const ratio = calculateContrastRatio(foreground, background)
  const isLargeText = fontSize >= 18 || (fontSize >= 14 && isBold)
  const requiredRatio = isLargeText ? 3 : 4.5

  return {
    pass: ratio >= requiredRatio,
    ratio: ratio.toFixed(2),
    required: requiredRatio,
    level: ratio >= 7 ? 'AAA' : ratio >= requiredRatio ? 'AA' : 'Fail',
    message: ratio < requiredRatio
      ? `Insufficient contrast: ${ratio.toFixed(2)}:1 (need ${requiredRatio}:1)`
      : `Pass: ${ratio.toFixed(2)}:1`
  }
}
```

---

## 2. Semantic HTML

**Rule**: Use proper HTML elements that convey meaning

✅ **Good**:
```tsx
<header>
  <nav aria-label="Primary navigation">
    <ul>
      <li><a href="/">Home</a></li>
    </ul>
  </nav>
</header>

<main>
  <article>
    <h1>Article Title</h1>
    <p>Content...</p>
  </article>
</main>

<footer>
  <p>&copy; 2024 Company</p>
</footer>
```

❌ **Bad**:
```tsx
<div className="header">
  <div className="nav">
    <div className="link">Home</div>
  </div>
</div>

<div className="content">
  <div className="title">Article Title</div>
  <div>Content...</div>
</div>
```

**Semantic Elements Checklist:**
- [ ] `<header>` for site/section header
- [ ] `<nav>` for navigation
- [ ] `<main>` for primary content (one per page)
- [ ] `<article>` for self-contained content
- [ ] `<section>` for thematic grouping
- [ ] `<aside>` for tangential content
- [ ] `<footer>` for site/section footer
- [ ] `<h1>` to `<h6>` in proper hierarchy (no skipping levels)

---

## 3. Keyboard Navigation

**Rule**: All interactive elements must be keyboard accessible

**Requirements:**
- **Tab**: Move forward through focusable elements
- **Shift+Tab**: Move backward
- **Enter/Space**: Activate buttons/links
- **Escape**: Close modals/dropdowns
- **Arrow keys**: Navigate within components (menus, tabs, sliders)

✅ **Good**:
```tsx
// Button (natively keyboard accessible)
<button onClick={handleClick}>Click me</button>

// Custom interactive element with keyboard support
<div
  role="button"
  tabIndex={0}
  onClick={handleClick}
  onKeyDown={(e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault()
      handleClick()
    }
  }}
>
  Custom button
</div>
```

❌ **Bad**:
```tsx
// div with onClick but no keyboard support
<div onClick={handleClick}>Not keyboard accessible</div>

// tabIndex without keyboard event handlers
<div tabIndex={0} onClick={handleClick}>Partial accessibility</div>
```

**Automated Check:**
```typescript
function checkKeyboardAccessibility(element: Element) {
  const isInteractive = element.tagName === 'BUTTON' ||
                       element.tagName === 'A' ||
                       element.tagName === 'INPUT' ||
                       element.getAttribute('role') === 'button' ||
                       element.getAttribute('role') === 'link'

  const hasClickHandler = element.hasAttribute('onClick')
  const hasTabIndex = element.hasAttribute('tabIndex')
  const hasKeyHandler = element.hasAttribute('onKeyDown')

  if (hasClickHandler && !isInteractive && !hasKeyHandler) {
    return {
      pass: false,
      message: 'Element has onClick but no keyboard handler (onKeyDown)'
    }
  }

  return { pass: true }
}
```

---

## 4. Focus Indicators

**Rule**: Focus state must be clearly visible

✅ **Good**:
```tsx
<button className="px-4 py-2 bg-primary-600 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2">
  Submit
</button>

<a href="#" className="text-primary-600 hover:text-primary-700 focus:underline focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 rounded">
  Learn more
</a>
```

❌ **Bad**:
```tsx
// No focus indicator
<button className="px-4 py-2 bg-primary-600 text-white rounded-lg focus:outline-none">
  Submit
</button>

// Outline removed without replacement
<a href="#" className="text-primary-600 outline-none">
  Learn more
</a>
```

**Default Focus Styles:**
```css
/* Global focus style (add to base CSS) */
*:focus-visible {
  outline: 2px solid var(--primary-500);
  outline-offset: 2px;
  border-radius: 4px;
}
```

---

## 5. ARIA Labels & Roles

**Rule**: Provide accessible names for all interactive elements

✅ **Good**:
```tsx
// Icon-only button with aria-label
<button aria-label="Close menu">
  <X className="w-6 h-6" />
</button>

// Navigation with aria-label
<nav aria-label="Primary navigation">
  <ul>...</ul>
</nav>

// Form input with associated label
<label htmlFor="email">Email address</label>
<input id="email" type="email" />

// Current page link
<a href="/about" aria-current="page">About</a>

// Modal with aria-labelledby
<div role="dialog" aria-labelledby="modal-title" aria-modal="true">
  <h2 id="modal-title">Confirm action</h2>
</div>
```

❌ **Bad**:
```tsx
// Icon button without label
<button><X className="w-6 h-6" /></button>

// Nav without label
<nav><ul>...</ul></nav>

// Input without label
<input type="email" placeholder="Email" />

// Modal without proper ARIA
<div className="modal">
  <h2>Confirm action</h2>
</div>
```

**Common ARIA Attributes:**
- `aria-label`: Accessible name for element
- `aria-labelledby`: Reference to element(s) providing name
- `aria-describedby`: Reference to element(s) providing description
- `aria-hidden`: Hide from screen readers (use sparingly)
- `aria-expanded`: Dropdown/accordion state
- `aria-current`: Current item in set (page, step, etc.)
- `aria-live`: Announce dynamic content changes
- `aria-modal`: Indicates modal dialog

---

## 6. Image Alt Text

**Rule**: All images must have meaningful alt text

✅ **Good**:
```tsx
// Informative image
<img src="chart.png" alt="Revenue growth chart showing 40% increase in Q4 2024" />

// Decorative image (empty alt)
<img src="decorative-dots.svg" alt="" />

// Logo with text
<img src="logo.svg" alt="YourBrand company logo" />

// Complex image with detailed description
<img src="infographic.png" alt="Infographic showing..." />
<details>
  <summary>Full description</summary>
  <p>Detailed explanation of the infographic...</p>
</details>
```

❌ **Bad**:
```tsx
// Missing alt
<img src="chart.png" />

// Redundant alt
<img src="logo.png" alt="Image of logo" />

// Filename as alt
<img src="photo.jpg" alt="IMG_1234.jpg" />
```

**Alt Text Guidelines:**
- **Informative images**: Describe content/function
- **Decorative images**: Use empty alt (`alt=""`)
- **Functional images** (buttons/links): Describe action, not appearance
- **Complex images**: Provide detailed description nearby
- **Logo**: Include company name
- **Keep concise**: Under 150 characters when possible

---

## 7. Form Accessibility

**Rule**: Forms must be fully accessible and usable

✅ **Good**:
```tsx
<form>
  {/* Associated label */}
  <label htmlFor="name" className="block text-sm font-medium text-neutral-700">
    Full name
    <span className="text-red-600" aria-label="required">*</span>
  </label>
  <input
    id="name"
    type="text"
    required
    aria-required="true"
    aria-invalid={hasError}
    aria-describedby={hasError ? "name-error" : undefined}
    className="mt-1 block w-full px-3 py-2 border border-neutral-300 rounded-lg focus:ring-2 focus:ring-primary-500"
  />
  {hasError && (
    <p id="name-error" className="mt-1 text-sm text-red-600" role="alert">
      Please enter your full name
    </p>
  )}

  {/* Fieldset for radio group */}
  <fieldset>
    <legend className="text-sm font-medium text-neutral-700">
      Preferred contact method
    </legend>
    <div className="mt-2 space-y-2">
      <label className="flex items-center gap-2">
        <input type="radio" name="contact" value="email" />
        <span>Email</span>
      </label>
      <label className="flex items-center gap-2">
        <input type="radio" name="contact" value="phone" />
        <span>Phone</span>
      </label>
    </div>
  </fieldset>

  <button type="submit" className="px-4 py-2 bg-primary-600 text-white rounded-lg">
    Submit
  </button>
</form>
```

**Form Checklist:**
- [ ] All inputs have associated `<label>` or `aria-label`
- [ ] Required fields indicated visually AND with `aria-required`
- [ ] Error messages associated with `aria-describedby`
- [ ] Error messages have `role="alert"` for live announcement
- [ ] Radio/checkbox groups use `<fieldset>` + `<legend>`
- [ ] Input types match purpose (`type="email"`, `type="tel"`, etc.)
- [ ] Autocomplete attributes for common fields (`autocomplete="email"`)
- [ ] Focus indicators visible on all inputs
- [ ] Submit button clearly labeled

---

## 8. Heading Hierarchy

**Rule**: Use headings in proper order (no skipping levels)

✅ **Good**:
```tsx
<h1>Page Title</h1>
  <h2>Section 1</h2>
    <h3>Subsection 1.1</h3>
    <h3>Subsection 1.2</h3>
  <h2>Section 2</h2>
    <h3>Subsection 2.1</h3>
```

❌ **Bad**:
```tsx
<h1>Page Title</h1>
  <h3>Section 1</h3>  {/* Skipped h2 */}
    <h5>Subsection</h5>  {/* Skipped h4 */}
```

**Automated Check:**
```typescript
function checkHeadingHierarchy(headings: Element[]) {
  let errors = []
  let previousLevel = 0

  headings.forEach((heading, index) => {
    const level = parseInt(heading.tagName[1])

    if (index === 0 && level !== 1) {
      errors.push(`First heading should be h1, found h${level}`)
    }

    if (level - previousLevel > 1) {
      errors.push(`Skipped heading level: h${previousLevel} to h${level}`)
    }

    previousLevel = level
  })

  return {
    pass: errors.length === 0,
    errors
  }
}
```

---

## 9. Link Accessibility

**Rule**: Links must be distinguishable and descriptive

✅ **Good**:
```tsx
// Descriptive link text
<a href="/docs" className="text-primary-600 hover:text-primary-700 underline">
  Read the documentation
</a>

// External link with indicator
<a
  href="https://external.com"
  target="_blank"
  rel="noopener noreferrer"
  className="text-primary-600 underline"
>
  Visit external site
  <span className="sr-only">(opens in new tab)</span>
  <ExternalLink className="inline w-4 h-4 ml-1" aria-hidden="true" />
</a>

// Icon link with accessible name
<a href="/profile" aria-label="View your profile">
  <User className="w-6 h-6" aria-hidden="true" />
</a>
```

❌ **Bad**:
```tsx
// Generic link text
<a href="/docs">Click here</a>

// Link indistinguishable from text (no underline, same color)
<a href="/about" className="text-neutral-900">About us</a>

// Icon link without label
<a href="/profile">
  <User className="w-6 h-6" />
</a>

// External link without warning
<a href="https://external.com" target="_blank">External</a>
```

**Link Checklist:**
- [ ] Descriptive text (not "click here" or "read more")
- [ ] Visually distinguishable (color + underline, or other indicator)
- [ ] External links indicate new tab (`rel="noopener"` + screen reader text)
- [ ] Icon-only links have `aria-label`
- [ ] Minimum 44x44px click target (mobile)
- [ ] Sufficient color contrast

---

## 10. Skip Links

**Rule**: Provide skip navigation link for keyboard users

✅ **Good**:
```tsx
<a
  href="#main-content"
  className="sr-only focus:not-sr-only focus:absolute focus:top-4 focus:left-4 focus:z-50 focus:px-4 focus:py-2 focus:bg-primary-600 focus:text-white focus:rounded-lg"
>
  Skip to main content
</a>

{/* Later in the page */}
<main id="main-content" tabIndex={-1}>
  {/* Page content */}
</main>
```

**Skip Link Styles:**
```css
/* Screen reader only (hidden but accessible) */
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border-width: 0;
}

/* Visible when focused */
.focus\:not-sr-only:focus {
  position: static;
  width: auto;
  height: auto;
  padding: inherit;
  margin: inherit;
  overflow: visible;
  clip: auto;
  white-space: normal;
}
```

---

## Automated Testing Tools

**Integrate these tools:**

1. **axe-core** (via Playwright)
```typescript
import { test, expect } from '@playwright/test'
import AxeBuilder from '@axe-core/playwright'

test('should not have accessibility violations', async ({ page }) => {
  await page.goto('http://localhost:3000')
  const results = await new AxeBuilder({ page }).analyze()
  expect(results.violations).toEqual([])
})
```

2. **Lighthouse** (via Chrome DevTools or CI)
```bash
lighthouse https://example.com --only-categories=accessibility
```

3. **WAVE** (browser extension)
- https://wave.webaim.org/extension/

---

## Priority Fixes

When accessibility issues are found, fix in this order:

1. **Critical** (blocks users completely):
   - Missing alt text on informative images
   - Keyboard traps
   - Form inputs without labels
   - Insufficient color contrast on text

2. **High** (severely impacts usability):
   - Missing focus indicators
   - Broken heading hierarchy
   - Links not keyboard accessible
   - Missing ARIA labels on icon buttons

3. **Medium** (reduces usability):
   - Generic link text
   - Missing skip links
   - Improper ARIA usage
   - Missing autocomplete attributes

4. **Low** (nice to have):
   - Enhanced ARIA live regions
   - Additional descriptive text
   - Improved error messaging

---

## Testing Checklist

**Manual Testing:**
- [ ] Navigate entire site using only keyboard
- [ ] Test with screen reader (NVDA, JAWS, VoiceOver)
- [ ] Zoom to 200% - content still readable?
- [ ] Test forms with various input methods
- [ ] Check color contrast with tool (WebAIM, Stark)

**Automated Testing:**
- [ ] Run axe-core accessibility tests
- [ ] Lighthouse accessibility score > 90
- [ ] WAVE shows no errors
- [ ] HTML validator passes (W3C)

**User Testing:**
- [ ] Test with users who have disabilities
- [ ] Test with screen reader users
- [ ] Test with keyboard-only users

---

## Resources

- **WCAG 2.1 Guidelines**: https://www.w3.org/WAI/WCAG21/quickref/
- **WebAIM**: https://webaim.org/
- **A11y Project**: https://www.a11yproject.com/
- **MDN Accessibility**: https://developer.mozilla.org/en-US/docs/Web/Accessibility
- **Deque axe-core**: https://www.deque.com/axe/
