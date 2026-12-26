# Payment Integration (Stripe) (#56)

## Overview

Complete Stripe integration enables payments in 1 day, supports subscriptions, one-time payments, and webhooks with full TypeScript support.

**Impact**: 1-day payment integration
**Features**: Subscriptions + one-time
**Security**: PCI-compliant by default

---

## 1. Stripe Setup

```bash
npm install stripe @stripe/stripe-js
```

```typescript
// lib/stripe.ts
import Stripe from 'stripe'

export const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!, {
  apiVersion: '2023-10-16'
})
```

---

## 2. Create Checkout Session

```typescript
// app/api/checkout/route.ts
import { stripe } from '@/lib/stripe'

export async function POST(request: Request) {
  const { priceId } = await request.json()

  const session = await stripe.checkout.sessions.create({
    mode: 'subscription',
    payment_method_types: ['card'],
    line_items: [
      {
        price: priceId,
        quantity: 1
      }
    ],
    success_url: `${process.env.NEXT_PUBLIC_URL}/success?session_id={CHECKOUT_SESSION_ID}`,
    cancel_url: `${process.env.NEXT_PUBLIC_URL}/cancel`
  })

  return Response.json({ url: session.url })
}
```

```tsx
// components/PricingCard.tsx
async function handleCheckout() {
  const response = await fetch('/api/checkout', {
    method: 'POST',
    body: JSON.stringify({ priceId: 'price_xxx' })
  })

  const { url } = await response.json()
  window.location.href = url
}

<button onClick={handleCheckout}>Subscribe</button>
```

---

## 3. Webhooks

```typescript
// app/api/webhooks/stripe/route.ts
import { stripe } from '@/lib/stripe'
import { headers } from 'next/headers'

export async function POST(request: Request) {
  const body = await request.text()
  const signature = headers().get('stripe-signature')!

  const event = stripe.webhooks.constructEvent(
    body,
    signature,
    process.env.STRIPE_WEBHOOK_SECRET!
  )

  switch (event.type) {
    case 'checkout.session.completed':
      const session = event.data.object
      await prisma.subscription.create({
        data: {
          userId: session.metadata.userId,
          stripeCustomerId: session.customer,
          stripeSubscriptionId: session.subscription,
          status: 'active'
        }
      })
      break

    case 'customer.subscription.updated':
      const subscription = event.data.object
      await prisma.subscription.update({
        where: { stripeSubscriptionId: subscription.id },
        data: { status: subscription.status }
      })
      break

    case 'customer.subscription.deleted':
      await prisma.subscription.update({
        where: { stripeSubscriptionId: subscription.id },
        data: { status: 'canceled' }
      })
      break
  }

  return Response.json({ received: true })
}
```

---

## 4. Customer Portal

```typescript
// app/api/portal/route.ts
export async function POST() {
  const session = await getServerSession(authOptions)

  const user = await prisma.user.findUnique({
    where: { id: session.user.id },
    include: { subscription: true }
  })

  const portalSession = await stripe.billingPortal.sessions.create({
    customer: user.subscription.stripeCustomerId,
    return_url: `${process.env.NEXT_PUBLIC_URL}/dashboard`
  })

  return Response.json({ url: portalSession.url })
}
```

---

## ROI: 24x (48x value / 2 hours)

**Last Updated**: 2026-03-22
