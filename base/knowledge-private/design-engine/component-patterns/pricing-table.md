# Pricing Table Pattern - Complete

## Overview

Pricing pages convert at 2-5x higher when designed properly. This pattern includes comparison matrices, annual/monthly toggles, enterprise features, and conversion optimization.

## Core Structure

```tsx
<section className="pricing-section">
  <Container>
    <SectionHeader />
    <BillingToggle />
    <PricingGrid />
    <FeatureComparisonTable />
    <FAQ />
    <EnterpriseCTA />
  </Container>
</section>
```

## Layout Variations

### Standard 3-Tier with Toggle
```tsx
'use client'
import { useState } from 'react'
import { Check, X, Zap, Building2, Rocket } from 'lucide-react'

export default function PricingSection() {
  const [isAnnual, setIsAnnual] = useState(false)

  const tiers = [
    {
      name: 'Starter',
      icon: Zap,
      monthlyPrice: 0,
      annualPrice: 0,
      description: 'Perfect for trying out',
      features: [
        { name: 'Up to 10 projects', included: true },
        { name: 'Basic analytics', included: true },
        { name: 'Email support', included: true },
        { name: 'API access', included: false },
        { name: 'Custom integrations', included: false }
      ],
      cta: 'Get Started',
      highlighted: false
    },
    {
      name: 'Professional',
      icon: Rocket,
      monthlyPrice: 29,
      annualPrice: 24, // $288/year = $24/month (save $60)
      description: 'For growing teams',
      features: [
        { name: 'Unlimited projects', included: true },
        { name: 'Advanced analytics', included: true },
        { name: 'Priority support', included: true },
        { name: 'API access', included: true },
        { name: 'Custom integrations', included: true },
        { name: 'SSO & SAML', included: false }
      ],
      cta: 'Start Free Trial',
      highlighted: true,
      badge: 'Most Popular'
    },
    {
      name: 'Enterprise',
      icon: Building2,
      monthlyPrice: null,
      annualPrice: null,
      description: 'For large organizations',
      features: [
        { name: 'Everything in Pro', included: true },
        { name: 'Dedicated support', included: true },
        { name: 'SSO & SAML', included: true },
        { name: 'Custom SLA', included: true },
        { name: 'On-premise deployment', included: true },
        { name: 'Dedicated account manager', included: true }
      ],
      cta: 'Contact Sales',
      highlighted: false
    }
  ]

  const annualSavings = (monthly, annual) => {
    if (!annual || !monthly) return 0
    return Math.round(((monthly * 12 - annual * 12) / (monthly * 12)) * 100)
  }

  return (
    <section className="py-24 bg-neutral-50">
      <div className="max-w-7xl mx-auto px-8">
        {/* Header */}
        <div className="text-center">
          <p className="text-sm font-semibold uppercase tracking-wide text-primary-600">
            Pricing
          </p>
          <h2 className="mt-2 text-4xl font-bold text-neutral-900">
            Choose the right plan for you
          </h2>
          <p className="mt-4 text-lg text-neutral-600 max-w-2xl mx-auto">
            Start free, upgrade when you need more. Cancel anytime.
          </p>
        </div>

        {/* Billing Toggle */}
        <div className="mt-12 flex justify-center">
          <div className="inline-flex items-center rounded-xl bg-neutral-100 p-1">
            <button
              onClick={() => setIsAnnual(false)}
              className={`rounded-lg px-6 py-2.5 font-semibold transition-all ${
                !isAnnual
                  ? 'bg-white text-neutral-900 shadow-sm'
                  : 'text-neutral-600 hover:text-neutral-900'
              }`}
            >
              Monthly
            </button>
            <button
              onClick={() => setIsAnnual(true)}
              className={`rounded-lg px-6 py-2.5 font-semibold transition-all ${
                isAnnual
                  ? 'bg-white text-neutral-900 shadow-sm'
                  : 'text-neutral-600 hover:text-neutral-900'
              }`}
            >
              Yearly
              <span className="ml-2 inline-block rounded-full bg-green-100 px-2.5 py-0.5 text-xs font-semibold text-green-700">
                Save 17%
              </span>
            </button>
          </div>
        </div>

        {/* Pricing Cards */}
        <div className="mt-16 grid gap-8 lg:grid-cols-3">
          {tiers.map((tier) => {
            const Icon = tier.icon
            const price = isAnnual ? tier.annualPrice : tier.monthlyPrice
            const savings = annualSavings(tier.monthlyPrice, tier.annualPrice)

            return (
              <div
                key={tier.name}
                className={`relative rounded-2xl border-2 bg-white p-8 ${
                  tier.highlighted
                    ? 'z-10 scale-105 border-primary-500 shadow-2xl'
                    : 'border-neutral-200 shadow-md'
                }`}
              >
                {/* Badge */}
                {tier.badge && (
                  <div className="absolute -top-4 left-1/2 -translate-x-1/2 rounded-full bg-primary-600 px-4 py-1 text-sm font-semibold text-white">
                    {tier.badge}
                  </div>
                )}

                {/* Icon */}
                <div className={`inline-flex items-center justify-center w-12 h-12 rounded-xl ${
                  tier.highlighted ? 'bg-primary-100 text-primary-600' : 'bg-neutral-100 text-neutral-600'
                }`}>
                  <Icon className="w-6 h-6" />
                </div>

                {/* Tier Name */}
                <h3 className="mt-4 text-xl font-semibold text-neutral-900">
                  {tier.name}
                </h3>

                {/* Price */}
                <div className="mt-4 flex items-baseline gap-1">
                  {price !== null ? (
                    <>
                      <span className="text-2xl font-medium text-neutral-500">$</span>
                      <span className="text-5xl font-bold text-neutral-900">{price}</span>
                      <span className="text-lg text-neutral-600">/month</span>
                    </>
                  ) : (
                    <span className="text-4xl font-bold text-neutral-900">Custom</span>
                  )}
                </div>

                {/* Annual Savings */}
                {isAnnual && savings > 0 && (
                  <p className="mt-1 text-sm text-green-600 font-medium">
                    Save ${(tier.monthlyPrice * 12 - tier.annualPrice * 12)} per year
                  </p>
                )}

                {/* Description */}
                <p className="mt-2 text-sm text-neutral-600">{tier.description}</p>

                {/* Features */}
                <ul className="mt-8 space-y-4">
                  {tier.features.map((feature) => (
                    <li key={feature.name} className="flex items-start gap-3">
                      {feature.included ? (
                        <Check className="h-5 w-5 text-primary-600 flex-shrink-0 mt-0.5" />
                      ) : (
                        <X className="h-5 w-5 text-neutral-300 flex-shrink-0 mt-0.5" />
                      )}
                      <span className={`text-sm ${feature.included ? 'text-neutral-700' : 'text-neutral-400 line-through'}`}>
                        {feature.name}
                      </span>
                    </li>
                  ))}
                </ul>

                {/* CTA Button */}
                <button
                  className={`mt-8 w-full rounded-lg py-3 px-4 font-semibold transition-all ${
                    tier.highlighted
                      ? 'bg-gradient-to-r from-primary-600 to-accent-600 text-white shadow-lg hover:shadow-xl hover:-translate-y-0.5'
                      : tier.name === 'Enterprise'
                      ? 'bg-neutral-900 text-white hover:bg-neutral-800'
                      : 'border-2 border-neutral-300 text-neutral-900 hover:border-neutral-400 hover:bg-neutral-50'
                  }`}
                >
                  {tier.cta}
                </button>
              </div>
            )
          })}
        </div>
      </div>
    </section>
  )
}
```

### Feature Comparison Matrix
```tsx
export default function FeatureComparison() {
  const features = [
    {
      category: 'Core Features',
      items: [
        { name: 'Projects', starter: '10', pro: 'Unlimited', enterprise: 'Unlimited' },
        { name: 'Team members', starter: '1', pro: '10', enterprise: 'Unlimited' },
        { name: 'Storage', starter: '1 GB', pro: '100 GB', enterprise: '1 TB' },
        { name: 'API calls/month', starter: '1,000', pro: '100,000', enterprise: 'Unlimited' }
      ]
    },
    {
      category: 'Analytics',
      items: [
        { name: 'Basic analytics', starter: true, pro: true, enterprise: true },
        { name: 'Advanced analytics', starter: false, pro: true, enterprise: true },
        { name: 'Custom reports', starter: false, pro: false, enterprise: true },
        { name: 'Data export', starter: false, pro: true, enterprise: true }
      ]
    },
    {
      category: 'Support',
      items: [
        { name: 'Email support', starter: true, pro: true, enterprise: true },
        { name: 'Priority support', starter: false, pro: true, enterprise: true },
        { name: 'Dedicated support', starter: false, pro: false, enterprise: true },
        { name: 'Phone support', starter: false, pro: false, enterprise: true },
        { name: 'SLA guarantee', starter: false, pro: false, enterprise: true }
      ]
    },
    {
      category: 'Security & Compliance',
      items: [
        { name: 'SSL encryption', starter: true, pro: true, enterprise: true },
        { name: 'SSO (SAML)', starter: false, pro: false, enterprise: true },
        { name: 'Two-factor auth', starter: false, pro: true, enterprise: true },
        { name: 'Audit logs', starter: false, pro: true, enterprise: true },
        { name: 'SOC 2 compliance', starter: false, pro: false, enterprise: true },
        { name: 'Custom security review', starter: false, pro: false, enterprise: true }
      ]
    }
  ]

  const renderCell = (value) => {
    if (typeof value === 'boolean') {
      return value ? (
        <Check className="h-5 w-5 text-primary-600 mx-auto" />
      ) : (
        <X className="h-5 w-5 text-neutral-300 mx-auto" />
      )
    }
    return <span className="text-sm font-medium text-neutral-900">{value}</span>
  }

  return (
    <section className="py-24">
      <div className="max-w-7xl mx-auto px-8">
        <div className="text-center mb-16">
          <h2 className="text-4xl font-bold text-neutral-900">
            Compare all features
          </h2>
          <p className="mt-4 text-lg text-neutral-600">
            See exactly what's included in each plan
          </p>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full border-collapse">
            {/* Table Header */}
            <thead className="bg-neutral-50 sticky top-0">
              <tr>
                <th className="px-6 py-4 text-left text-sm font-semibold text-neutral-900">
                  Features
                </th>
                <th className="px-6 py-4 text-center text-sm font-semibold text-neutral-900">
                  Starter
                </th>
                <th className="px-6 py-4 text-center text-sm font-semibold text-neutral-900 bg-primary-50">
                  Professional
                </th>
                <th className="px-6 py-4 text-center text-sm font-semibold text-neutral-900">
                  Enterprise
                </th>
              </tr>
            </thead>

            {/* Table Body */}
            <tbody>
              {features.map((category, categoryIdx) => (
                <>
                  {/* Category Header */}
                  <tr key={category.category} className="border-t-2 border-neutral-200">
                    <td colSpan={4} className="px-6 py-4 text-sm font-semibold uppercase tracking-wide text-neutral-500 bg-neutral-50">
                      {category.category}
                    </td>
                  </tr>

                  {/* Category Items */}
                  {category.items.map((item, itemIdx) => (
                    <tr key={item.name} className="border-t border-neutral-200 hover:bg-neutral-50 transition">
                      <td className="px-6 py-4 text-sm text-neutral-700">
                        {item.name}
                      </td>
                      <td className="px-6 py-4 text-center">
                        {renderCell(item.starter)}
                      </td>
                      <td className="px-6 py-4 text-center bg-primary-50/30">
                        {renderCell(item.pro)}
                      </td>
                      <td className="px-6 py-4 text-center">
                        {renderCell(item.enterprise)}
                      </td>
                    </tr>
                  ))}
                </>
              ))}
            </tbody>
          </table>
        </div>

        {/* CTA Below Table */}
        <div className="mt-12 text-center">
          <p className="text-neutral-600 mb-6">
            Still have questions about which plan is right for you?
          </p>
          <button className="px-6 py-3 bg-primary-600 text-white rounded-lg font-semibold hover:bg-primary-700 transition">
            Talk to Sales
          </button>
        </div>
      </div>
    </section>
  )
}
```

### Savings Calculator
```tsx
'use client'
import { useState } from 'react'

export default function SavingsCalculator() {
  const [teamSize, setTeamSize] = useState(10)
  const [billingPeriod, setBillingPeriod] = useState<'monthly' | 'annual'>('annual')

  const pricePerUser = 29
  const annualDiscount = 0.17 // 17% discount

  const monthlyTotal = teamSize * pricePerUser
  const annualTotal = teamSize * pricePerUser * 12 * (1 - annualDiscount)
  const annualSavings = (teamSize * pricePerUser * 12) - annualTotal

  return (
    <div className="bg-gradient-to-br from-primary-600 to-accent-600 rounded-2xl p-8 md:p-12 text-white">
      <h3 className="text-3xl font-bold mb-2">Calculate your savings</h3>
      <p className="text-white/80 mb-8">See how much you can save with annual billing</p>

      {/* Team Size Slider */}
      <div className="mb-8">
        <label className="block text-sm font-medium mb-3">
          Team size: <span className="text-2xl font-bold">{teamSize}</span> members
        </label>
        <input
          type="range"
          min="1"
          max="100"
          value={teamSize}
          onChange={(e) => setTeamSize(parseInt(e.target.value))}
          className="w-full h-2 bg-white/20 rounded-lg appearance-none cursor-pointer slider"
        />
        <div className="flex justify-between text-sm text-white/60 mt-2">
          <span>1</span>
          <span>100+</span>
        </div>
      </div>

      {/* Billing Toggle */}
      <div className="flex justify-center gap-4 mb-8">
        <button
          onClick={() => setBillingPeriod('monthly')}
          className={`px-6 py-3 rounded-lg font-semibold transition ${
            billingPeriod === 'monthly'
              ? 'bg-white text-primary-600'
              : 'bg-white/10 text-white hover:bg-white/20'
          }`}
        >
          Monthly
        </button>
        <button
          onClick={() => setBillingPeriod('annual')}
          className={`px-6 py-3 rounded-lg font-semibold transition ${
            billingPeriod === 'annual'
              ? 'bg-white text-primary-600'
              : 'bg-white/10 text-white hover:bg-white/20'
          }`}
        >
          Annual
          <span className="ml-2 inline-block bg-green-500 text-white px-2 py-0.5 rounded-full text-xs">
            -17%
          </span>
        </button>
      </div>

      {/* Results */}
      <div className="bg-white/10 backdrop-blur-sm rounded-xl p-6 mb-6">
        {billingPeriod === 'monthly' ? (
          <>
            <div className="text-sm text-white/80 mb-2">Monthly cost</div>
            <div className="text-5xl font-bold mb-4">
              ${monthlyTotal.toLocaleString()}
              <span className="text-2xl">/mo</span>
            </div>
            <div className="text-sm text-white/80">
              ${(monthlyTotal * 12).toLocaleString()} per year
            </div>
          </>
        ) : (
          <>
            <div className="text-sm text-white/80 mb-2">Annual cost</div>
            <div className="text-5xl font-bold mb-4">
              ${Math.round(annualTotal / 12).toLocaleString()}
              <span className="text-2xl">/mo</span>
            </div>
            <div className="bg-green-500 text-white rounded-lg px-4 py-3 mt-4">
              <div className="text-sm font-medium mb-1">You save</div>
              <div className="text-3xl font-bold">
                ${Math.round(annualSavings).toLocaleString()}/year
              </div>
            </div>
          </>
        )}
      </div>

      <button className="w-full bg-white text-primary-600 font-semibold py-4 rounded-lg hover:bg-neutral-50 transition">
        Start Free Trial
      </button>
    </div>
  )
}
```

## Design Tokens

```json
{
  "spacing": {
    "sectionPadding": "96px",
    "headerToToggle": "48px",
    "toggleToGrid": "64px",
    "cardPadding": "32px",
    "featureGap": "16px",
    "featuresToCTA": "32px"
  },
  "typography": {
    "tierName": { "size": "20px", "weight": 600 },
    "price": { "size": "48px", "weight": 700 },
    "currency": { "size": "24px", "weight": 500 },
    "period": { "size": "18px", "weight": 400 },
    "feature": { "size": "14px", "weight": 400 }
  },
  "colors": {
    "starterCard": { "border": "neutral-200", "bg": "white" },
    "proCard": { "border": "primary-500", "bg": "white" },
    "enterpriseCard": { "border": "neutral-200", "bg": "white" },
    "badge": { "bg": "primary-600", "text": "white" }
  },
  "effects": {
    "featuredScale": "scale-105",
    "featuredShadow": "shadow-2xl",
    "regularShadow": "shadow-md"
  }
}
```

## Conversion Optimization

### Pricing Psychology
1. **Anchor with highest price first** (left to right: expensive → cheap, or vice versa)
2. **Make middle tier most attractive** (visual emphasis, badge, gradient button)
3. **Show savings clearly** ("Save $60/year" > "Save 17%")
4. **Use precise numbers** ($29 > "$30" or "Around $30")
5. **Remove friction** ("Start Free Trial" > "Sign Up Now")
6. **Social proof** ("Most Popular" badge = 30%+ increase)
7. **Annual billing default** (higher LTV, show monthly equivalent)

### Feature Communication
- **Quantify limits**: "10 projects" > "Limited projects"
- **Progressive disclosure**: Show 5-7 key features, link to full comparison
- **Positive framing**: Show what's included, not what's missing
- **Competitive differentiation**: Unique features bold/highlighted

### CTA Optimization
- **Starter**: "Get Started Free" (no commitment)
- **Pro**: "Start Free Trial" (test before buying)
- **Enterprise**: "Contact Sales" or "Talk to an Expert"

## Enterprise Tier Best Practices

**Include:**
- "Everything in Pro" (avoid relis ting)
- Dedicated support (phone, account manager)
- SSO & SAML (security requirement for large orgs)
- Custom SLA (uptime guarantees)
- On-premise / Private cloud options
- Advanced security (audit logs, compliance)
- Custom integrations / White-label
- Training & onboarding

**Pricing:**
- "Custom" or "Contact Sales" (not a specific number)
- Minimum commitment (e.g., "Starting at $999/mo")
- Show "Request Quote" or "Talk to Sales"

## Accessibility

- Table headers use `<th scope="col">`
- Price components have proper heading hierarchy
- Toggle has `aria-pressed` state
- Feature checkmarks have `aria-hidden` (decorative)
- Color not only means of conveying info (✓/✗ icons + text)
- Focus states on all interactive elements
- Keyboard navigation (Tab through cards, Enter to select)

## Anti-Patterns

❌ More than 4 tiers (analysis paralysis)
❌ Hiding annual pricing (transparency builds trust)
❌ No visual emphasis on recommended plan
❌ Unclear feature differences
❌ Tiny price text (< 36px)
❌ No free trial / money-back guarantee mentioned
❌ Missing FAQ section below pricing
❌ Complex billing structure (confusing)
❌ No comparison table for 6+ features per tier

## Testing & Optimization

**A/B Test Variables:**
- Annual vs. Monthly default
- Badge text ("Most Popular" vs "Best Value" vs "Recommended")
- Number of features shown (5 vs 7 vs 10)
- CTA text ("Start Free Trial" vs "Get Started")
- Card order (cheap→expensive vs expensive→cheap)
- Pricing display ($29/mo vs $348/year billed monthly)

**Track Metrics:**
- Tier selection rate (which tier converts best?)
- Annual vs monthly selection
- Time on pricing page
- Scroll depth (do they see comparison table?)
- Exit rate (where do they drop off?)

## Common Locations

1. **Dedicated pricing page** (/pricing)
2. **Homepage** (simplified 3-tier)
3. **After signup** (plan selection)
4. **Settings** (upgrade prompts)
5. **Email campaigns** (annual renewal offers)

## Industry-Specific Patterns

**SaaS:** Usage-based tiers (users, projects, API calls)
**E-commerce:** Feature-based (product limits, integrations)
**Media/Content:** Access-based (articles, videos, downloads)
**Professional Services:** Time-based (hours, consultations)
