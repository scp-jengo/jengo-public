# CTA Section Pattern

## Core Structure

```tsx
<section className="cta-section">
  <Container>
    <Content>
      <Headline />
      <Description />
      <CTAGroup />
      <TrustSignals />
    </Content>
  </Container>
</section>
```

## Visual Hierarchy Rules

### 1. Headline
- **Size**: 48-60px (desktop), 32-40px (mobile)
- **Weight**: 700 (bold)
- **Line height**: 1.2
- **Max width**: 700px
- **Color**: neutral-900 or white (on gradient)
- **Purpose**: Clear action statement

### 2. Description
- **Size**: 18-20px (desktop), 16-18px (mobile)
- **Weight**: 400 (normal)
- **Line height**: 1.6
- **Max width**: 600px
- **Color**: neutral-600 or white with 90% opacity
- **Margin top**: 16px

### 3. CTA Buttons
- **Layout**: Horizontal, gap-4
- **Margin top**: 32px
- **Primary**: Filled, bold, large (px-8 py-4)
- **Secondary**: Ghost/outline, subtle

### 4. Trust Signals
- **Examples**: "No credit card required", "14-day free trial", "Cancel anytime"
- **Size**: 14-16px
- **Margin top**: 24px
- **Icons**: Checkmark, shield, or none

## Layout Variations

### Centered CTA
```tsx
<section className="py-24 bg-gradient-to-br from-primary-600 to-accent-600">
  <div className="max-w-4xl mx-auto text-center px-8">
    <h2 className="text-5xl font-bold text-white">
      Ready to get started?
    </h2>
    <p className="mt-6 text-xl text-white/90">
      Join thousands of teams already using our platform
    </p>
    <div className="mt-10 flex justify-center gap-4">
      <button className="px-8 py-4 bg-white text-primary-600 rounded-lg font-semibold text-lg shadow-xl hover:shadow-2xl hover:-translate-y-1 transition-all">
        Start Free Trial
      </button>
      <button className="px-8 py-4 border-2 border-white text-white rounded-lg font-semibold text-lg hover:bg-white/10 transition-all">
        Schedule Demo
      </button>
    </div>
    <div className="mt-8 flex items-center justify-center gap-6 text-white/80 text-sm">
      <div className="flex items-center gap-2">
        <CheckCircle className="w-5 h-5" />
        <span>No credit card required</span>
      </div>
      <div className="flex items-center gap-2">
        <Shield className="w-5 h-5" />
        <span>14-day free trial</span>
      </div>
    </div>
  </div>
</section>
```

### Split CTA (50/50)
```tsx
<section className="py-24 bg-neutral-50">
  <div className="max-w-7xl mx-auto px-8">
    <div className="grid md:grid-cols-2 gap-12 items-center">
      <div>
        <h2 className="text-5xl font-bold text-neutral-900">
          Transform your workflow today
        </h2>
        <p className="mt-6 text-lg text-neutral-600 leading-relaxed">
          Everything you need to streamline operations, boost productivity, and scale your business.
        </p>
        <div className="mt-10 flex gap-4">
          <button className="px-8 py-4 bg-primary-600 text-white rounded-lg font-semibold text-lg shadow-lg hover:bg-primary-700 hover:shadow-xl transition-all">
            Get Started Free
          </button>
          <button className="px-8 py-4 border-2 border-neutral-300 text-neutral-700 rounded-lg font-semibold text-lg hover:border-neutral-400 hover:bg-neutral-100 transition-all">
            Contact Sales
          </button>
        </div>
        <p className="mt-6 text-sm text-neutral-500">
          ✓ Cancel anytime • ✓ No setup fees • ✓ 24/7 support
        </p>
      </div>
      <div className="relative">
        <img
          src="dashboard-screenshot.png"
          alt="Platform dashboard"
          className="rounded-2xl shadow-2xl"
        />
      </div>
    </div>
  </div>
</section>
```

### Minimal CTA (Background only)
```tsx
<section className="py-32 bg-neutral-900 text-white">
  <div className="max-w-3xl mx-auto text-center px-8">
    <h2 className="text-6xl font-bold">
      Let's build something amazing
    </h2>
    <p className="mt-6 text-xl text-white/80">
      Start your free trial. No credit card required.
    </p>
    <button className="mt-10 px-10 py-5 bg-white text-neutral-900 rounded-lg font-bold text-lg shadow-2xl hover:scale-105 transition-transform">
      Start Building →
    </button>
  </div>
</section>
```

### CTA with Social Proof
```tsx
<section className="py-24">
  <div className="max-w-4xl mx-auto text-center px-8">
    <h2 className="text-5xl font-bold text-neutral-900">
      Join 50,000+ happy customers
    </h2>
    <p className="mt-6 text-xl text-neutral-600">
      The all-in-one platform teams love to use
    </p>

    {/* Logo bar */}
    <div className="mt-12 flex items-center justify-center gap-8 opacity-50">
      <img src="logo1.png" alt="Company 1" className="h-8" />
      <img src="logo2.png" alt="Company 2" className="h-8" />
      <img src="logo3.png" alt="Company 3" className="h-8" />
      <img src="logo4.png" alt="Company 4" className="h-8" />
    </div>

    <div className="mt-12">
      <button className="px-8 py-4 bg-primary-600 text-white rounded-lg font-semibold text-lg shadow-lg hover:bg-primary-700 hover:shadow-xl transition-all">
        Get Started Free
      </button>
    </div>

    <div className="mt-6 flex items-center justify-center gap-2 text-sm text-neutral-500">
      <div className="flex">
        {[1,2,3,4,5].map(i => (
          <Star key={i} className="w-4 h-4 fill-yellow-400 text-yellow-400" />
        ))}
      </div>
      <span>4.9/5 from 2,000+ reviews</span>
    </div>
  </div>
</section>
```

## Design Tokens

```json
{
  "spacing": {
    "headlineToDescription": "24px",
    "descriptionToCTA": "32px",
    "ctaToTrustSignals": "24px",
    "sectionPadding": { "mobile": "64px", "desktop": "96px" }
  },
  "typography": {
    "headline": { "size": "48px", "weight": 700, "lineHeight": 1.2 },
    "description": { "size": "20px", "weight": 400, "lineHeight": 1.6 }
  },
  "effects": {
    "buttonShadow": "0 10px 15px -3px rgb(0 0 0 / 0.1)",
    "buttonShadowHover": "0 20px 25px -5px rgb(0 0 0 / 0.1)"
  }
}
```

## Accessibility

- Use `<section>` with `aria-labelledby` pointing to headline ID
- Buttons have clear, action-oriented labels
- Sufficient contrast ratio (4.5:1 minimum)
- Focus states visible on all interactive elements
- Trust signals are `<ul>` with `<li>` for screen readers

## Anti-Patterns

❌ More than 2 CTA buttons (decision paralysis)
❌ Generic CTAs like "Click here" or "Submit"
❌ CTA buried at bottom (should be visible above fold)
❌ No trust signals (users need reassurance)
❌ Weak value proposition in headline
❌ CTA color same as background (no contrast)
❌ Missing hover/active states
❌ Tiny buttons (minimum 44x44px touch target)

## Conversion Optimization Tips

1. **Urgency**: "Start your free trial today" > "Start free trial"
2. **Value**: "Get Started Free" > "Sign Up"
3. **Specificity**: "Start 14-day trial" > "Try it free"
4. **Trust**: Add guarantees, testimonials, social proof
5. **Simplicity**: Remove friction - "No credit card" beats long forms
6. **Clarity**: One primary action, one secondary fallback
7. **Visibility**: High contrast, large size, white space around
8. **Momentum**: Use directional cues (arrows →) to guide action

## A/B Test Variations

- **Button color**: Primary brand vs. contrasting color
- **Button text**: "Start Free Trial" vs. "Get Started Free"
- **CTA placement**: Centered vs. left-aligned
- **Trust signals**: Icons vs. text-only
- **Background**: Gradient vs. solid color vs. image
- **Urgency**: With vs. without scarcity/urgency language

## Common Use Cases

- **Bottom of landing page**: Final conversion push
- **End of blog posts**: Convert readers to users
- **Pricing page**: After comparison, drive decision
- **404/Error pages**: Recovery opportunity
- **End of product tours**: Convert after demo
- **Email signatures**: Passive lead generation
