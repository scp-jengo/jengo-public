# Analytics Integration (#58)

## Overview

Privacy-first analytics with Vercel Analytics and Plausible provides real-time insights without cookies, GDPR-compliant by default, and integrates in 5 minutes.

**Impact**: Real-time user insights
**Privacy**: GDPR-compliant
**Setup**: 5-minute integration

---

## 1. Vercel Analytics

```bash
npm install @vercel/analytics
```

```tsx
// app/layout.tsx
import { Analytics } from '@vercel/analytics/react'

export default function RootLayout({ children }) {
  return (
    <html>
      <body>
        {children}
        <Analytics />
      </body>
    </html>
  )
}
```

---

## 2. Custom Events

```tsx
import { track } from '@vercel/analytics'

function PricingCard() {
  return (
    <button
      onClick={() => {
        track('checkout_started', {
          plan: 'pro',
          price: 49
        })
      }}
    >
      Subscribe to Pro
    </button>
  )
}
```

---

## 3. Plausible Analytics

```tsx
// components/plausible.tsx
'use client'
import Script from 'next/script'

export function PlausibleAnalytics() {
  return (
    <Script
      defer
      data-domain="beautiful-ui.dev"
      src="https://plausible.io/js/script.js"
    />
  )
}
```

---

## ROI: 20x (40x value / 2 hours)

**Last Updated**: 2026-03-22
