# Navigation Pattern

## Core Structure

```tsx
<nav className="navigation">
  <Container>
    <Logo />
    <PrimaryNav />
    <SecondaryNav />
    <MobileMenuToggle />
  </Container>
  <MobileMenu />
</nav>
```

## Visual Hierarchy Rules

### 1. Height & Spacing
- **Height**: 64-80px (desktop), 56-64px (mobile)
- **Padding**: px-8 (sides), py-4 (top/bottom)
- **Logo size**: 32-40px height
- **Link spacing**: gap-8 (desktop), gap-6 (compact)

### 2. Typography
- **Links**: text-sm md:text-base, font-medium
- **CTA button**: font-semibold
- **Dropdown labels**: font-medium
- **Color**: neutral-700 (default), neutral-900 (hover), primary-600 (active)

### 3. Position
- **Sticky**: top-0, z-50
- **Backdrop**: bg-white/95 backdrop-blur-sm (glassmorphism)
- **Border**: border-b border-neutral-200 (subtle)
- **Shadow on scroll**: shadow-md when scrolled

## Layout Variations

### Standard Horizontal Navigation
```tsx
<nav className="sticky top-0 z-50 bg-white/95 backdrop-blur-sm border-b border-neutral-200">
  <div className="max-w-7xl mx-auto px-8">
    <div className="flex items-center justify-between h-16">
      {/* Logo */}
      <a href="/" className="flex items-center gap-2">
        <img src="/logo.svg" alt="Logo" className="h-8" />
        <span className="text-xl font-bold text-neutral-900">YourBrand</span>
      </a>

      {/* Primary Navigation - Desktop */}
      <div className="hidden md:flex items-center gap-8">
        <a href="#features" className="text-sm font-medium text-neutral-700 hover:text-neutral-900 transition">
          Features
        </a>
        <a href="#pricing" className="text-sm font-medium text-neutral-700 hover:text-neutral-900 transition">
          Pricing
        </a>
        <a href="#about" className="text-sm font-medium text-neutral-700 hover:text-neutral-900 transition">
          About
        </a>
        <a href="#blog" className="text-sm font-medium text-neutral-700 hover:text-neutral-900 transition">
          Blog
        </a>
      </div>

      {/* Secondary Navigation - Desktop */}
      <div className="hidden md:flex items-center gap-4">
        <a href="/login" className="text-sm font-medium text-neutral-700 hover:text-neutral-900 transition">
          Log in
        </a>
        <a href="/signup" className="px-4 py-2 bg-primary-600 text-white rounded-lg text-sm font-semibold hover:bg-primary-700 transition">
          Sign up
        </a>
      </div>

      {/* Mobile Menu Toggle */}
      <button className="md:hidden p-2 text-neutral-700 hover:text-neutral-900">
        <Menu className="w-6 h-6" />
      </button>
    </div>
  </div>
</nav>
```

### Navigation with Dropdown
```tsx
<nav className="sticky top-0 z-50 bg-white border-b border-neutral-200 shadow-sm">
  <div className="max-w-7xl mx-auto px-8">
    <div className="flex items-center justify-between h-16">
      <a href="/" className="flex items-center gap-2">
        <img src="/logo.svg" alt="Logo" className="h-8" />
        <span className="text-xl font-bold">YourBrand</span>
      </a>

      <div className="hidden md:flex items-center gap-8">
        {/* Dropdown Menu */}
        <div className="relative group">
          <button className="flex items-center gap-1 text-sm font-medium text-neutral-700 hover:text-neutral-900">
            Products
            <ChevronDown className="w-4 h-4" />
          </button>

          {/* Dropdown Panel */}
          <div className="absolute left-0 mt-2 w-64 opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-200">
            <div className="bg-white rounded-lg shadow-xl border border-neutral-200 p-4">
              <a href="#" className="block px-4 py-3 rounded-lg hover:bg-neutral-50 transition">
                <div className="font-semibold text-neutral-900">Product A</div>
                <p className="text-sm text-neutral-600 mt-1">Description of product A</p>
              </a>
              <a href="#" className="block px-4 py-3 rounded-lg hover:bg-neutral-50 transition">
                <div className="font-semibold text-neutral-900">Product B</div>
                <p className="text-sm text-neutral-600 mt-1">Description of product B</p>
              </a>
              <a href="#" className="block px-4 py-3 rounded-lg hover:bg-neutral-50 transition">
                <div className="font-semibold text-neutral-900">Product C</div>
                <p className="text-sm text-neutral-600 mt-1">Description of product C</p>
              </a>
            </div>
          </div>
        </div>

        <a href="#pricing" className="text-sm font-medium text-neutral-700 hover:text-neutral-900">
          Pricing
        </a>
        <a href="#docs" className="text-sm font-medium text-neutral-700 hover:text-neutral-900">
          Docs
        </a>
      </div>

      <div className="hidden md:flex items-center gap-4">
        <a href="/login" className="text-sm font-medium text-neutral-700 hover:text-neutral-900">
          Log in
        </a>
        <a href="/signup" className="px-4 py-2 bg-primary-600 text-white rounded-lg text-sm font-semibold hover:bg-primary-700">
          Get Started
        </a>
      </div>

      <button className="md:hidden p-2">
        <Menu className="w-6 h-6" />
      </button>
    </div>
  </div>
</nav>
```

### Mobile Menu (Slide-in)
```tsx
{/* Mobile Menu Overlay */}
<div className="fixed inset-0 z-50 md:hidden">
  {/* Backdrop */}
  <div className="fixed inset-0 bg-black/50 backdrop-blur-sm" onClick={closeMobileMenu} />

  {/* Slide-in Panel */}
  <div className="fixed top-0 right-0 bottom-0 w-full max-w-sm bg-white shadow-2xl">
    {/* Header */}
    <div className="flex items-center justify-between p-6 border-b border-neutral-200">
      <span className="text-xl font-bold">Menu</span>
      <button onClick={closeMobileMenu} className="p-2 text-neutral-700 hover:text-neutral-900">
        <X className="w-6 h-6" />
      </button>
    </div>

    {/* Navigation Links */}
    <div className="p-6 space-y-4">
      <a href="#features" className="block text-lg font-medium text-neutral-900 py-2">
        Features
      </a>
      <a href="#pricing" className="block text-lg font-medium text-neutral-900 py-2">
        Pricing
      </a>
      <a href="#about" className="block text-lg font-medium text-neutral-900 py-2">
        About
      </a>
      <a href="#blog" className="block text-lg font-medium text-neutral-900 py-2">
        Blog
      </a>

      <div className="pt-6 mt-6 border-t border-neutral-200 space-y-3">
        <a href="/login" className="block w-full px-4 py-3 text-center border-2 border-neutral-300 rounded-lg text-neutral-900 font-semibold hover:bg-neutral-50">
          Log in
        </a>
        <a href="/signup" className="block w-full px-4 py-3 text-center bg-primary-600 text-white rounded-lg font-semibold hover:bg-primary-700">
          Sign up
        </a>
      </div>
    </div>
  </div>
</div>
```

### Mega Menu
```tsx
<div className="relative group">
  <button className="flex items-center gap-1 text-sm font-medium text-neutral-700 hover:text-neutral-900">
    Solutions
    <ChevronDown className="w-4 h-4" />
  </button>

  {/* Mega Menu Panel */}
  <div className="absolute left-1/2 -translate-x-1/2 mt-2 w-screen max-w-5xl opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-200">
    <div className="bg-white rounded-lg shadow-2xl border border-neutral-200 p-8">
      <div className="grid grid-cols-3 gap-8">
        {/* Column 1 */}
        <div>
          <h3 className="text-xs font-semibold uppercase tracking-wide text-neutral-500 mb-4">
            By Use Case
          </h3>
          <div className="space-y-3">
            <a href="#" className="flex items-start gap-3 p-3 rounded-lg hover:bg-neutral-50 transition">
              <div className="w-10 h-10 bg-primary-100 text-primary-600 rounded-lg flex items-center justify-center flex-shrink-0">
                <Zap className="w-5 h-5" />
              </div>
              <div>
                <div className="font-semibold text-neutral-900">Marketing Teams</div>
                <p className="text-sm text-neutral-600 mt-1">Scale your campaigns</p>
              </div>
            </a>
            <a href="#" className="flex items-start gap-3 p-3 rounded-lg hover:bg-neutral-50 transition">
              <div className="w-10 h-10 bg-accent-100 text-accent-600 rounded-lg flex items-center justify-center flex-shrink-0">
                <Code className="w-5 h-5" />
              </div>
              <div>
                <div className="font-semibold text-neutral-900">Engineering Teams</div>
                <p className="text-sm text-neutral-600 mt-1">Ship faster, together</p>
              </div>
            </a>
          </div>
        </div>

        {/* Column 2 */}
        <div>
          <h3 className="text-xs font-semibold uppercase tracking-wide text-neutral-500 mb-4">
            By Industry
          </h3>
          <div className="space-y-2">
            <a href="#" className="block px-3 py-2 rounded-lg text-neutral-900 hover:bg-neutral-50 transition">
              SaaS Companies
            </a>
            <a href="#" className="block px-3 py-2 rounded-lg text-neutral-900 hover:bg-neutral-50 transition">
              E-commerce
            </a>
            <a href="#" className="block px-3 py-2 rounded-lg text-neutral-900 hover:bg-neutral-50 transition">
              Healthcare
            </a>
            <a href="#" className="block px-3 py-2 rounded-lg text-neutral-900 hover:bg-neutral-50 transition">
              Finance
            </a>
          </div>
        </div>

        {/* Column 3 - Featured */}
        <div className="bg-gradient-to-br from-primary-50 to-accent-50 rounded-lg p-6">
          <h3 className="font-bold text-neutral-900 mb-2">New: AI Features</h3>
          <p className="text-sm text-neutral-600 mb-4">
            Automate workflows with intelligent AI assistants
          </p>
          <a href="#" className="inline-flex items-center gap-2 text-primary-600 font-semibold text-sm hover:gap-3 transition-all">
            Learn more
            <ArrowRight className="w-4 h-4" />
          </a>
        </div>
      </div>
    </div>
  </div>
</div>
```

## Design Tokens

```json
{
  "height": {
    "desktop": "64px",
    "mobile": "56px"
  },
  "spacing": {
    "padding": { "x": "32px", "y": "16px" },
    "linkGap": "32px"
  },
  "typography": {
    "link": { "size": "14px", "weight": 500 },
    "button": { "size": "14px", "weight": 600 }
  },
  "colors": {
    "background": "white",
    "backgroundScroll": "rgba(255, 255, 255, 0.95)",
    "border": "neutral-200",
    "linkDefault": "neutral-700",
    "linkHover": "neutral-900",
    "linkActive": "primary-600"
  },
  "effects": {
    "backdropBlur": "8px",
    "shadow": "0 1px 3px 0 rgb(0 0 0 / 0.1)",
    "shadowScroll": "0 4px 6px -1px rgb(0 0 0 / 0.1)"
  }
}
```

## Accessibility

- Use `<nav>` semantic element with `aria-label="Primary navigation"`
- Current page link has `aria-current="page"`
- Mobile menu button has `aria-expanded` and `aria-controls`
- Dropdown has `aria-haspopup="true"` and proper ARIA roles
- Focus visible on all interactive elements
- Keyboard navigation (Tab, Enter, Escape, Arrow keys for dropdowns)
- Skip to content link for screen readers

## Anti-Patterns

❌ Too many top-level items (> 7 causes decision fatigue)
❌ Generic labels ("Services" instead of specific offerings)
❌ Buried CTA (make it prominent)
❌ Dropdown on hover only (inaccessible on mobile)
❌ No visual indicator for current page
❌ Inconsistent spacing/alignment
❌ Missing mobile menu
❌ Poor contrast on transparent backgrounds

## Sticky Navigation Best Practices

**Scroll Behavior:**
```tsx
const [isScrolled, setIsScrolled] = useState(false)

useEffect(() => {
  const handleScroll = () => {
    setIsScrolled(window.scrollY > 10)
  }
  window.addEventListener('scroll', handleScroll)
  return () => window.removeEventListener('scroll', handleScroll)
}, [])

<nav className={`sticky top-0 z-50 transition-all ${
  isScrolled
    ? 'bg-white/95 backdrop-blur-sm shadow-md'
    : 'bg-white border-b border-neutral-200'
}`}>
```

## Mobile Menu Best Practices

- **Slide-in from right** (most common, follows F-pattern)
- **Full-height** (easier to reach on large phones)
- **Backdrop overlay** (focus attention, provide close affordance)
- **Smooth animation** (250-300ms duration)
- **Close on link click** (don't leave user stranded)
- **Close on backdrop click** (intuitive)
- **Escape key closes** (accessibility)
- **Body scroll lock** (prevent background scrolling)

## Dropdown Positioning

**Desktop:**
- Align to left edge of trigger
- Or center under trigger for narrow dropdowns
- Add caret/arrow pointing to trigger
- Appear on hover + click
- Delay before hiding (200-300ms) to prevent accidental close

**Mobile:**
- Convert to accordion (expand in place)
- Or full-screen overlay
- Never use hover (not mobile-friendly)

## CTA Button Prominence

Primary CTA should:
- **Stand out**: Use brand color, not neutral
- **High contrast**: From background and other links
- **Larger**: Bigger padding than text links
- **Positioned right**: Natural F-pattern end point
- **Action-oriented**: "Get Started", "Try Free", not "Learn More"

## Navigation Patterns by Site Type

**SaaS Product:**
- Product, Solutions, Pricing, Resources, Company
- CTA: "Start Free Trial"

**Marketing Site:**
- Services, Work, About, Blog, Contact
- CTA: "Get Started" or "Contact Us"

**E-commerce:**
- Shop (mega menu), Collections, Sale, About
- Icons: Search, Account, Cart

**Documentation:**
- Guides, API, Tutorials, Changelog
- Search prominent
- Version switcher
