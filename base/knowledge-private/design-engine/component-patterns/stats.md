# Stats/Metrics Pattern

## Overview

Statistics and metrics build credibility through social proof and quantifiable results. Effective for demonstrating scale, growth, and impact.

## Core Structure

```tsx
<section className="stats-section">
  <Container>
    <OptionalHeading />
    <StatsGrid />
  </Container>
</section>
```

## Visual Hierarchy Rules

### 1. Number
- **Size**: 48-72px (desktop), 36-48px (mobile)
- **Weight**: 700-800 (bold to extrabold)
- **Color**: neutral-900 or primary-600
- **Format**: Use commas (10,000 not 10000), abbreviations (10K, 2.5M)

### 2. Label
- **Size**: 14-18px
- **Weight**: 500-600 (medium to semibold)
- **Color**: neutral-600
- **Position**: Below number

### 3. Icon (optional)
- **Size**: 40-48px
- **Color**: primary-100 background, primary-600 icon
- **Position**: Above number or left of content

## Layout Variations

### Simple Grid
```tsx
<section className="py-24 bg-gradient-to-br from-primary-600 to-accent-600">
  <div className="max-w-7xl mx-auto px-8">
    <div className="text-center mb-16">
      <h2 className="text-4xl font-bold text-white">
        Trusted by thousands worldwide
      </h2>
    </div>

    <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
      {/* Stat Item */}
      <div className="text-center">
        <div className="text-6xl font-bold text-white">10K+</div>
        <div className="mt-2 text-xl text-white/80">Active Users</div>
      </div>

      <div className="text-center">
        <div className="text-6xl font-bold text-white">99.9%</div>
        <div className="mt-2 text-xl text-white/80">Uptime</div>
      </div>

      <div className="text-center">
        <div className="text-6xl font-bold text-white">24/7</div>
        <div className="mt-2 text-xl text-white/80">Support</div>
      </div>

      <div className="text-center">
        <div className="text-6xl font-bold text-white">150+</div>
        <div className="mt-2 text-xl text-white/80">Countries</div>
      </div>
    </div>
  </div>
</section>
```

### Cards with Icons
```tsx
<section className="py-24">
  <div className="max-w-7xl mx-auto px-8">
    <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
      {/* Stat Card */}
      <div className="bg-white rounded-2xl p-8 shadow-lg text-center">
        <div className="inline-flex items-center justify-center w-16 h-16 bg-primary-100 text-primary-600 rounded-xl mb-4">
          <Users className="w-8 h-8" />
        </div>
        <div className="text-5xl font-bold text-neutral-900">50,000+</div>
        <div className="mt-2 text-lg font-medium text-neutral-600">Happy Customers</div>
        <p className="mt-4 text-sm text-neutral-500">
          Join thousands of satisfied users worldwide
        </p>
      </div>

      <div className="bg-white rounded-2xl p-8 shadow-lg text-center">
        <div className="inline-flex items-center justify-center w-16 h-16 bg-green-100 text-green-600 rounded-xl mb-4">
          <TrendingUp className="w-8 h-8" />
        </div>
        <div className="text-5xl font-bold text-neutral-900">98%</div>
        <div className="mt-2 text-lg font-medium text-neutral-600">Customer Satisfaction</div>
        <p className="mt-4 text-sm text-neutral-500">
          Rated excellent by our users
        </p>
      </div>

      <div className="bg-white rounded-2xl p-8 shadow-lg text-center">
        <div className="inline-flex items-center justify-center w-16 h-16 bg-accent-100 text-accent-600 rounded-xl mb-4">
          <Award className="w-8 h-8" />
        </div>
        <div className="text-5xl font-bold text-neutral-900">15+</div>
        <div className="mt-2 text-lg font-medium text-neutral-600">Industry Awards</div>
        <p className="mt-4 text-sm text-neutral-500">
          Recognized for excellence
        </p>
      </div>
    </div>
  </div>
</section>
```

### Horizontal Bar Style
```tsx
<section className="py-24 bg-neutral-50">
  <div className="max-w-5xl mx-auto px-8">
    <div className="grid grid-cols-1 md:grid-cols-3 divide-y md:divide-y-0 md:divide-x divide-neutral-200">
      <div className="p-8 text-center">
        <div className="text-6xl font-bold text-primary-600">2.5M+</div>
        <div className="mt-2 text-lg text-neutral-700">Downloads</div>
      </div>

      <div className="p-8 text-center">
        <div className="text-6xl font-bold text-primary-600">4.8★</div>
        <div className="mt-2 text-lg text-neutral-700">App Store Rating</div>
      </div>

      <div className="p-8 text-center">
        <div className="text-6xl font-bold text-primary-600">$10M</div>
        <div className="mt-2 text-lg text-neutral-700">Revenue Generated</div>
      </div>
    </div>
  </div>
</section>
```

### Animated Counters
```tsx
function AnimatedCounter({ end, duration = 2000 }) {
  const [count, setCount] = useState(0)

  useEffect(() => {
    let startTime
    const animate = (currentTime) => {
      if (!startTime) startTime = currentTime
      const progress = Math.min((currentTime - startTime) / duration, 1)

      setCount(Math.floor(progress * end))

      if (progress < 1) {
        requestAnimationFrame(animate)
      }
    }

    requestAnimationFrame(animate)
  }, [end, duration])

  return <span>{count.toLocaleString()}</span>
}

<section className="py-24">
  <div className="max-w-4xl mx-auto px-8">
    <div className="grid grid-cols-1 md:grid-cols-3 gap-12 text-center">
      <div>
        <div className="text-6xl font-bold text-neutral-900">
          <AnimatedCounter end={10000} />+
        </div>
        <div className="mt-2 text-xl text-neutral-600">Active Users</div>
      </div>

      <div>
        <div className="text-6xl font-bold text-neutral-900">
          <AnimatedCounter end={99} />.9%
        </div>
        <div className="mt-2 text-xl text-neutral-600">Uptime</div>
      </div>

      <div>
        <div className="text-6xl font-bold text-neutral-900">
          <AnimatedCounter end={150} />+
        </div>
        <div className="mt-2 text-xl text-neutral-600">Countries</div>
      </div>
    </div>
  </div>
</section>
```

### Comparison Stats
```tsx
<section className="py-24">
  <div className="max-w-6xl mx-auto px-8">
    <h2 className="text-4xl font-bold text-center text-neutral-900 mb-16">
      See the difference
    </h2>

    <div className="grid md:grid-cols-2 gap-12">
      {/* Before */}
      <div className="text-center">
        <div className="text-sm font-semibold uppercase tracking-wide text-neutral-500 mb-4">
          Before
        </div>
        <div className="space-y-6">
          <div>
            <div className="text-5xl font-bold text-red-600">5 hrs</div>
            <div className="mt-2 text-neutral-700">Time per task</div>
          </div>
          <div>
            <div className="text-5xl font-bold text-red-600">35%</div>
            <div className="mt-2 text-neutral-700">Error rate</div>
          </div>
        </div>
      </div>

      {/* After */}
      <div className="text-center">
        <div className="text-sm font-semibold uppercase tracking-wide text-primary-600 mb-4">
          After
        </div>
        <div className="space-y-6">
          <div>
            <div className="text-5xl font-bold text-green-600">30 min</div>
            <div className="mt-2 text-neutral-700">Time per task</div>
          </div>
          <div>
            <div className="text-5xl font-bold text-green-600">2%</div>
            <div className="mt-2 text-neutral-700">Error rate</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</section>
```

### Stats with Background Image
```tsx
<section className="relative py-24 overflow-hidden">
  {/* Background Image */}
  <div className="absolute inset-0">
    <img src="office.jpg" alt="" className="w-full h-full object-cover" />
    <div className="absolute inset-0 bg-neutral-900/80" />
  </div>

  {/* Content */}
  <div className="relative max-w-7xl mx-auto px-8">
    <div className="grid grid-cols-1 md:grid-cols-4 gap-8 text-center text-white">
      <div>
        <div className="text-6xl font-bold">$10M+</div>
        <div className="mt-2 text-xl opacity-90">Revenue Processed</div>
      </div>
      {/* More stats... */}
    </div>
  </div>
</section>
```

## Design Tokens

```json
{
  "typography": {
    "number": { "size": "60px", "weight": 700, "lineHeight": 1.1 },
    "label": { "size": "18px", "weight": 500, "lineHeight": 1.4 }
  },
  "spacing": {
    "numberToLabel": "8px",
    "statGap": "32px",
    "sectionPadding": "96px"
  },
  "colors": {
    "number": "neutral-900",
    "label": "neutral-600",
    "iconBackground": "primary-100",
    "iconColor": "primary-600"
  }
}
```

## Number Formatting

```typescript
// Format large numbers
function formatNumber(num: number): string {
  if (num >= 1000000) {
    return (num / 1000000).toFixed(1) + 'M'
  }
  if (num >= 1000) {
    return (num / 1000).toFixed(1) + 'K'
  }
  return num.toLocaleString()
}

// Examples:
formatNumber(1234) // "1.2K"
formatNumber(5678900) // "5.7M"
formatNumber(999) // "999"

// With suffix
function formatStat(num: number, suffix: string = ''): string {
  return formatNumber(num) + suffix
}

formatStat(10000, '+') // "10.0K+"
formatStat(99.9, '%') // "99.9%"
formatStat(24, '/7') // "24/7"
```

## Credibility Tips

1. **Be Specific**: "10,247 users" > "10K+ users"
2. **Show Growth**: "+32% this month" alongside stat
3. **Real-time**: Update numbers live when possible
4. **Source**: Add small "as of [date]" note
5. **Context**: "50K users in 150 countries" > just "50K users"
6. **Relevant**: Show metrics users care about
7. **Verifiable**: Link to third-party validation when available

## Common Metrics by Industry

**SaaS:**
- Active users
- Customer satisfaction (CSAT/NPS)
- Uptime percentage
- Customer lifetime value
- Time saved

**E-commerce:**
- Products sold
- Customer reviews (avg rating)
- Return customers
- Delivery time
- Countries shipped to

**Agency/Services:**
- Projects completed
- Client retention rate
- Team size
- Years in business
- Industries served

**Product:**
- Downloads
- App store rating
- Daily active users
- Integrations
- Communities/users

## Accessibility

- Use `aria-label` for context: `aria-label="10,000 active users"`
- Ensure color is not only means of conveying information
- Provide text alternative for animated counters
- Sufficient color contrast (4.5:1 minimum)

## Anti-Patterns

❌ Unverifiable claims ("Best in the world")
❌ Vanity metrics without context
❌ Outdated numbers
❌ Too many stats (overwhelming)
❌ Inconsistent formatting
❌ Poor visual hierarchy (all same size)
❌ No source/date (credibility question)
❌ Decimal precision overkill ("10,247.83 users")

## A/B Test Variations

- **Format**: Cards vs. Simple grid vs. Bar
- **Animation**: Static vs. Counter animation
- **Icon**: With vs. Without
- **Background**: Solid vs. Gradient vs. Image
- **Number Format**: Exact vs. Rounded (10,247 vs. 10K+)
- **Quantity**: 3 vs. 4 vs. 6 stats
- **Position**: Above fold vs. Below fold

## Common Locations

1. **Homepage**: Build immediate credibility
2. **About page**: Show company scale/impact
3. **Pricing page**: Overcome objections with proof
4. **Case studies**: Quantify results
5. **Footer**: Reinforce trust at exit points
6. **Landing pages**: Support value proposition

## Performance Considerations

For animated counters:
- Use `requestAnimationFrame` for smooth animation
- Trigger on scroll into view (Intersection Observer)
- Don't animate on mobile (performance + battery)
- Cache end values to avoid layout shift
