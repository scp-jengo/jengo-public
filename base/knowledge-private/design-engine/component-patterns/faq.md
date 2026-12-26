# FAQ (Frequently Asked Questions) Pattern

## Overview

FAQs reduce support tickets by 20-30% and improve SEO through schema markup. Use accordion pattern for scannability and progressive disclosure.

## Core Structure

```tsx
<section className="faq-section">
  <Container>
    <Header />
    <AccordionList />
    <OptionalCTA />
  </Container>
</section>
```

## Layout Variations

### Standard Accordion
```tsx
<section className="py-24">
  <div className="max-w-3xl mx-auto px-8">
    <div className="text-center mb-16">
      <h2 className="text-4xl font-bold text-neutral-900">
        Frequently Asked Questions
      </h2>
      <p className="mt-4 text-xl text-neutral-600">
        Everything you need to know about our product
      </p>
    </div>

    <div className="space-y-4">
      {/* FAQ Item */}
      <div className="bg-white rounded-xl border border-neutral-200 overflow-hidden">
        <button
          onClick={() => setOpen(!open)}
          className="w-full px-6 py-5 text-left flex items-center justify-between hover:bg-neutral-50 transition"
        >
          <span className="text-lg font-semibold text-neutral-900">
            What is your refund policy?
          </span>
          <ChevronDown
            className={`w-6 h-6 text-neutral-400 transition-transform ${
              open ? 'rotate-180' : ''
            }`}
          />
        </button>

        {open && (
          <div className="px-6 pb-6">
            <p className="text-neutral-600 leading-relaxed">
              We offer a 30-day money-back guarantee. If you're not satisfied with our product,
              contact us within 30 days of purchase for a full refund, no questions asked.
            </p>
          </div>
        )}
      </div>

      {/* More FAQ items... */}
    </div>

    {/* CTA */}
    <div className="mt-16 text-center bg-neutral-50 rounded-2xl p-12">
      <h3 className="text-2xl font-bold text-neutral-900">
        Still have questions?
      </h3>
      <p className="mt-2 text-neutral-600">
        Can't find the answer you're looking for? Please reach out to our team.
      </p>
      <button className="mt-6 px-6 py-3 bg-primary-600 text-white rounded-lg font-semibold hover:bg-primary-700 transition">
        Contact Support
      </button>
    </div>
  </div>
</section>
```

### Two-Column FAQ
```tsx
<section className="py-24 bg-neutral-50">
  <div className="max-w-7xl mx-auto px-8">
    <h2 className="text-4xl font-bold text-center text-neutral-900 mb-16">
      Frequently Asked Questions
    </h2>

    <div className="grid md:grid-cols-2 gap-8">
      {/* Left Column */}
      <div className="space-y-6">
        <div>
          <h3 className="text-lg font-semibold text-neutral-900 mb-2">
            How does billing work?
          </h3>
          <p className="text-neutral-600 leading-relaxed">
            We charge monthly or annually. You can upgrade, downgrade, or cancel at any time.
            Billing is prorated based on your usage.
          </p>
        </div>
        {/* More questions... */}
      </div>

      {/* Right Column */}
      <div className="space-y-6">
        <div>
          <h3 className="text-lg font-semibold text-neutral-900 mb-2">
            Can I change my plan later?
          </h3>
          <p className="text-neutral-600 leading-relaxed">
            Yes! You can upgrade or downgrade your plan at any time. Changes take effect
            immediately, and billing is adjusted accordingly.
          </p>
        </div>
        {/* More questions... */}
      </div>
    </div>
  </div>
</section>
```

### FAQ with Categories
```tsx
<section className="py-24">
  <div className="max-w-7xl mx-auto px-8">
    <h2 className="text-4xl font-bold text-center text-neutral-900 mb-16">
      Help Center
    </h2>

    {/* Category Tabs */}
    <div className="flex justify-center gap-4 mb-12">
      <button className="px-6 py-3 bg-primary-600 text-white rounded-lg font-semibold">
        General
      </button>
      <button className="px-6 py-3 text-neutral-700 hover:bg-neutral-100 rounded-lg font-semibold transition">
        Billing
      </button>
      <button className="px-6 py-3 text-neutral-700 hover:bg-neutral-100 rounded-lg font-semibold transition">
        Technical
      </button>
      <button className="px-6 py-3 text-neutral-700 hover:bg-neutral-100 rounded-lg font-semibold transition">
        Account
      </button>
    </div>

    {/* FAQ List */}
    <div className="max-w-3xl mx-auto space-y-4">
      {/* FAQ items for selected category */}
    </div>
  </div>
</section>
```

### FAQ with Search
```tsx
<section className="py-24">
  <div className="max-w-4xl mx-auto px-8">
    <div className="text-center mb-12">
      <h2 className="text-4xl font-bold text-neutral-900">
        How can we help you?
      </h2>

      {/* Search Box */}
      <div className="mt-8 relative max-w-2xl mx-auto">
        <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-neutral-400" />
        <input
          type="search"
          placeholder="Search for answers..."
          className="w-full pl-12 pr-4 py-4 text-lg bg-white border-2 border-neutral-300 rounded-xl focus:border-primary-500 focus:outline-none"
        />
      </div>
    </div>

    {/* Popular Questions */}
    <div className="mb-12">
      <h3 className="text-lg font-semibold text-neutral-900 mb-4">Popular Questions</h3>
      <div className="space-y-2">
        <button className="w-full px-6 py-4 bg-white border border-neutral-200 rounded-lg text-left hover:border-primary-500 transition">
          How do I reset my password?
        </button>
        <button className="w-full px-6 py-4 bg-white border border-neutral-200 rounded-lg text-left hover:border-primary-500 transition">
          What payment methods do you accept?
        </button>
        <button className="w-full px-6 py-4 bg-white border border-neutral-200 rounded-lg text-left hover:border-primary-500 transition">
          How do I cancel my subscription?
        </button>
      </div>
    </div>

    {/* All FAQs */}
    <div className="space-y-4">
      {/* Accordion items... */}
    </div>
  </div>
</section>
```

## Design Tokens

```json
{
  "spacing": {
    "itemGap": "16px",
    "itemPadding": "24px",
    "sectionPadding": "96px"
  },
  "typography": {
    "question": { "size": "18px", "weight": 600, "lineHeight": 1.4 },
    "answer": { "size": "16px", "weight": 400, "lineHeight": 1.7 }
  },
  "colors": {
    "questionText": "neutral-900",
    "answerText": "neutral-600",
    "background": "white",
    "border": "neutral-200",
    "hover": "neutral-50"
  },
  "animation": {
    "expandDuration": "200ms",
    "easing": "ease-out"
  }
}
```

## Accessibility

- Use `<button>` for accordion triggers
- Add `aria-expanded` (true/false) to buttons
- Add `aria-controls` pointing to answer ID
- Answer section has `id` and `role="region"`
- Keyboard navigation (Enter/Space to toggle, Tab to navigate)
- Focus visible on all interactive elements
- Expand/collapse announced by screen readers

### Accessible Accordion
```tsx
<div>
  <button
    aria-expanded={open}
    aria-controls="faq-1-answer"
    onClick={() => setOpen(!open)}
    className="w-full px-6 py-5 text-left flex items-center justify-between"
  >
    <span>What is your refund policy?</span>
    <ChevronDown className={open ? 'rotate-180' : ''} />
  </button>

  <div
    id="faq-1-answer"
    role="region"
    aria-labelledby="faq-1-question"
    hidden={!open}
    className="px-6 pb-6"
  >
    <p>We offer a 30-day money-back guarantee...</p>
  </div>
</div>
```

## SEO Schema Markup

```tsx
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "What is your refund policy?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "We offer a 30-day money-back guarantee..."
      }
    }
  ]
}
</script>
```

## Best Practices

1. **Order by Popularity**: Most asked questions first
2. **Clear Questions**: Use actual user language
3. **Concise Answers**: 2-3 sentences ideal
4. **Links**: Link to detailed docs for complex topics
5. **Categories**: Group by theme for 10+ questions
6. **Search**: Add search for 20+ questions
7. **Update**: Keep answers current and accurate
8. **Examples**: Use specific examples when helpful

## Anti-Patterns

❌ Too many FAQs (overwhelming)
❌ Generic questions ("What is X?")
❌ Long-winded answers (use summaries + links)
❌ No search for large lists
❌ All expanded by default (defeats purpose)
❌ Poor mobile accordion interaction
❌ Jargon or technical language
❌ Outdated information

## Common Question Categories

**Product:**
- Features and capabilities
- Use cases and examples
- Integrations and compatibility
- Updates and roadmap

**Billing:**
- Pricing tiers
- Payment methods
- Refund policy
- Plan changes

**Account:**
- Sign up process
- Password reset
- Data export
- Account deletion

**Technical:**
- Setup and installation
- Troubleshooting
- API documentation
- System requirements

**Support:**
- Response times
- Contact methods
- Business hours
- Emergency support

## Conversion Optimization

- **Remove Objections**: Address common concerns
- **Build Trust**: Transparent, honest answers
- **Reduce Friction**: Answer questions before asking
- **Guide to CTA**: Last question points to signup/trial
- **Track Metrics**: Which questions get clicked most?
