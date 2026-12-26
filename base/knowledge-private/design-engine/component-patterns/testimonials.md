# Testimonials Pattern

## Core Principle

**Social proof increases conversions by 34%** (Nielsen). Testimonials build trust, credibility, and reduce purchase anxiety.

## Core Structure

```tsx
<section className="testimonials">
  <Container>
    <Heading />
    <TestimonialGrid />
    <OptionalCTA />
  </Container>
</section>
```

## Visual Hierarchy Rules

### 1. Quote
- **Size**: 18-24px (desktop), 16-20px (mobile)
- **Weight**: 400-500 (normal to medium)
- **Line height**: 1.6-1.8 (relaxed for readability)
- **Color**: neutral-700 to neutral-900
- **Max width**: 600px for single testimonial

### 2. Author
- **Name**: text-base, font-semibold, neutral-900
- **Title/Company**: text-sm, font-normal, neutral-600
- **Avatar**: 48-64px diameter, rounded-full

### 3. Rating (if included)
- **Stars**: 20px, yellow-400 fill
- **Position**: Above quote or next to author

## Layout Variations

### Grid Layout (3 Columns)
```tsx
<section className="py-24 bg-neutral-50">
  <div className="max-w-7xl mx-auto px-8">
    <div className="text-center mb-16">
      <h2 className="text-4xl font-bold text-neutral-900">
        Loved by thousands of users
      </h2>
      <p className="mt-4 text-xl text-neutral-600">
        See what our customers have to say
      </p>
    </div>

    <div className="grid md:grid-cols-3 gap-8">
      {/* Testimonial Card */}
      <div className="bg-white rounded-2xl p-8 shadow-md">
        {/* Rating */}
        <div className="flex gap-1">
          {[1,2,3,4,5].map(i => (
            <Star key={i} className="w-5 h-5 fill-yellow-400 text-yellow-400" />
          ))}
        </div>

        {/* Quote */}
        <p className="mt-6 text-lg text-neutral-700 leading-relaxed">
          "This product completely transformed how our team works. We've saved 10+ hours per week."
        </p>

        {/* Author */}
        <div className="mt-6 flex items-center gap-4">
          <img
            src="avatar.jpg"
            alt="Sarah Johnson"
            className="w-12 h-12 rounded-full object-cover"
          />
          <div>
            <div className="font-semibold text-neutral-900">Sarah Johnson</div>
            <div className="text-sm text-neutral-600">CEO, TechCorp</div>
          </div>
        </div>
      </div>

      {/* Repeat for other testimonials */}
    </div>
  </div>
</section>
```

### Carousel Layout
```tsx
<section className="py-24">
  <div className="max-w-4xl mx-auto px-8">
    <div className="text-center mb-12">
      <h2 className="text-4xl font-bold text-neutral-900">What our customers say</h2>
    </div>

    {/* Carousel Container */}
    <div className="relative">
      {/* Active Testimonial */}
      <div className="text-center">
        <div className="flex justify-center mb-4">
          {[1,2,3,4,5].map(i => (
            <Star key={i} className="w-6 h-6 fill-yellow-400 text-yellow-400" />
          ))}
        </div>

        <blockquote className="text-2xl font-medium text-neutral-900 leading-relaxed">
          "The best investment we've made this year. ROI was immediate and continues to grow."
        </blockquote>

        <div className="mt-8 flex items-center justify-center gap-4">
          <img
            src="avatar.jpg"
            alt="Michael Chen"
            className="w-16 h-16 rounded-full"
          />
          <div className="text-left">
            <div className="font-semibold text-neutral-900">Michael Chen</div>
            <div className="text-sm text-neutral-600">VP of Product, StartupXYZ</div>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <div className="flex justify-center gap-2 mt-8">
        <button className="w-3 h-3 rounded-full bg-primary-600" />
        <button className="w-3 h-3 rounded-full bg-neutral-300" />
        <button className="w-3 h-3 rounded-full bg-neutral-300" />
      </div>

      {/* Arrow Buttons */}
      <button className="absolute left-0 top-1/2 -translate-y-1/2 p-3 bg-white rounded-full shadow-lg hover:shadow-xl transition">
        <ChevronLeft className="w-6 h-6" />
      </button>
      <button className="absolute right-0 top-1/2 -translate-y-1/2 p-3 bg-white rounded-full shadow-lg hover:shadow-xl transition">
        <ChevronRight className="w-6 h-6" />
      </button>
    </div>
  </div>
</section>
```

### Video Testimonials
```tsx
<section className="py-24 bg-neutral-900 text-white">
  <div className="max-w-7xl mx-auto px-8">
    <h2 className="text-4xl font-bold text-center mb-16">
      Hear directly from our customers
    </h2>

    <div className="grid md:grid-cols-2 gap-8">
      {/* Video Testimonial Card */}
      <div className="group relative rounded-2xl overflow-hidden">
        {/* Thumbnail */}
        <img
          src="video-thumbnail.jpg"
          alt="Customer testimonial video"
          className="w-full aspect-video object-cover"
        />

        {/* Play Button Overlay */}
        <button className="absolute inset-0 flex items-center justify-center bg-black/40 group-hover:bg-black/50 transition">
          <div className="w-20 h-20 bg-white/90 rounded-full flex items-center justify-center group-hover:scale-110 transition">
            <Play className="w-8 h-8 text-primary-600 ml-1" />
          </div>
        </button>

        {/* Author Info */}
        <div className="absolute bottom-0 left-0 right-0 p-6 bg-gradient-to-t from-black/80 to-transparent">
          <div className="font-semibold">Emma Rodriguez</div>
          <div className="text-sm opacity-90">Marketing Director, BrandCo</div>
        </div>
      </div>
    </div>
  </div>
</section>
```

### Quote Wall (Masonry Style)
```tsx
<section className="py-24">
  <div className="max-w-7xl mx-auto px-8">
    <h2 className="text-4xl font-bold text-center mb-16 text-neutral-900">
      Join 50,000+ happy customers
    </h2>

    <div className="columns-1 md:columns-2 lg:columns-3 gap-8">
      {/* Short Quote */}
      <div className="bg-neutral-50 rounded-xl p-6 mb-8 break-inside-avoid">
        <p className="text-neutral-700">"Game changer for our workflow."</p>
        <div className="mt-4 text-sm">
          <div className="font-semibold text-neutral-900">Alex Turner</div>
          <div className="text-neutral-600">Designer</div>
        </div>
      </div>

      {/* Long Quote */}
      <div className="bg-neutral-50 rounded-xl p-6 mb-8 break-inside-avoid">
        <div className="flex gap-1 mb-4">
          {[1,2,3,4,5].map(i => <Star key={i} className="w-4 h-4 fill-yellow-400 text-yellow-400" />)}
        </div>
        <p className="text-neutral-700 leading-relaxed">
          "We've tried dozens of solutions, but this is the only one that actually delivered on its promises. The support team is incredible, and the product keeps getting better."
        </p>
        <div className="mt-4 flex items-center gap-3">
          <img src="avatar.jpg" className="w-10 h-10 rounded-full" alt="Lisa Chen" />
          <div className="text-sm">
            <div className="font-semibold text-neutral-900">Lisa Chen</div>
            <div className="text-neutral-600">CTO, DataFlow</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</section>
```

## Design Tokens

```json
{
  "spacing": {
    "cardPadding": "32px",
    "quoteToAuthor": "24px",
    "sectionPadding": "96px"
  },
  "typography": {
    "quote": { "size": "20px", "weight": 400, "lineHeight": 1.7 },
    "authorName": { "size": "16px", "weight": 600 },
    "authorTitle": { "size": "14px", "weight": 400 }
  },
  "effects": {
    "cardShadow": "0 4px 6px -1px rgb(0 0 0 / 0.1)",
    "cardShadowHover": "0 10px 15px -3px rgb(0 0 0 / 0.1)"
  }
}
```

## Conversion Optimization Tips

1. **Specificity**: "Saved 10 hours/week" > "Saved time"
2. **Authenticity**: Real photos > stock photos
3. **Relevance**: Show testimonials from similar companies/roles
4. **Recency**: Date the testimonial ("January 2024")
5. **Diversity**: Mix of company sizes, industries, roles
6. **Credibility**: Include company logos when possible
7. **Video**: 2x more effective than text alone
8. **Quantity**: Show 6-12 testimonials (builds credibility)

## What Makes a Great Testimonial?

✅ **Good Testimonials:**
- Specific results: "Increased conversions by 32%"
- Before/after: "We used to spend 5 hours on X, now it takes 30 minutes"
- Emotional: "Finally, a tool that just works"
- Addresses objections: "I was skeptical at first, but..."
- Use case focused: "Perfect for small marketing teams"

❌ **Weak Testimonials:**
- Generic: "Great product!"
- Vague: "Really helpful"
- No context: "Love it"
- Overly promotional: "Best thing ever invented"

## Accessibility

- Use `<blockquote>` for quotes
- Avatar images need alt text with person's name
- Star ratings need `aria-label` ("Rated 5 out of 5 stars")
- Carousel needs keyboard navigation + aria-live
- Video testimonials need captions/transcripts

## Anti-Patterns

❌ Stock photos (users can tell)
❌ Fake testimonials (illegal + destroys trust)
❌ Too many testimonials (paradox of choice)
❌ No attribution (unverifiable = suspicious)
❌ All 5-star reviews (seems filtered/fake)
❌ Text too small to read
❌ Poor image quality
❌ Testimonials buried at bottom of page

## A/B Test Variations

- **Format**: Grid vs. Carousel vs. Quote wall
- **Length**: Short quotes vs. Long-form stories
- **Media**: Text-only vs. Photos vs. Video
- **Position**: Mid-page vs. Bottom vs. Multiple placements
- **Quantity**: 3 vs. 6 vs. 12 testimonials
- **Attribution**: Name only vs. Name + Title vs. Name + Title + Photo + Company

## Common Locations

1. **Homepage**: Build initial trust
2. **Pricing page**: Overcome price objections
3. **Product pages**: Address specific use cases
4. **Landing pages**: Reinforce value proposition
5. **Checkout flow**: Last-minute reassurance
6. **Thank you page**: Reinforce good decision

## Integration with Other Patterns

- **Combine with stats**: "50,000+ users" + testimonials
- **Combine with logos**: Show company logos above testimonials
- **Combine with CTA**: Testimonials → "Join them" CTA
- **Combine with case studies**: Link to full story
