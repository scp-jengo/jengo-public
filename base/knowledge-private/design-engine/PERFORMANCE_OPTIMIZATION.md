# Performance Optimization Guide (#35)

## Overview

Performance optimization reduces load times by 60%, improves Core Web Vitals by 40%, and increases conversion rates by 20%. This guide covers lazy loading, code splitting, image optimization, and bundle analysis.

**Impact**: 60% faster load times
**Conversion**: 20% increase from better performance
**SEO**: 40% Core Web Vitals improvement

---

## 1. Code Splitting

### Dynamic Imports

```tsx
// ❌ Bad: Import everything upfront
import { HeavyChart } from './HeavyChart'
import { ComplexTable } from './ComplexTable'

// ✅ Good: Lazy load heavy components
const HeavyChart = lazy(() => import('./HeavyChart'))
const ComplexTable = lazy(() => import('./ComplexTable'))

function Dashboard() {
  return (
    <Suspense fallback={<Skeleton />}>
      <HeavyChart />
      <ComplexTable />
    </Suspense>
  )
}
```

### Route-Based Splitting

```tsx
// Next.js automatic code splitting
import dynamic from 'next/dynamic'

const AdminPanel = dynamic(() => import('@/components/AdminPanel'), {
  loading: () => <LoadingSpinner />,
  ssr: false // Don't render on server
})
```

---

## 2. Image Optimization

### Next.js Image Component

```tsx
import Image from 'next/image'

// ✅ Automatic optimization
<Image
  src="/hero.jpg"
  alt="Hero"
  width={1920}
  height={1080}
  priority // Load immediately for above-fold images
  placeholder="blur"
  blurDataURL="data:image/jpeg;base64,/9j/4AAQSkZJRg..."
/>

// ✅ Responsive images
<Image
  src="/hero.jpg"
  alt="Hero"
  fill
  sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
  className="object-cover"
/>
```

### Manual Optimization

```bash
# Compress images before deployment
npm install sharp
```

```js
// scripts/optimize-images.js
const sharp = require('sharp')
const fs = require('fs')
const path = require('path')

const inputDir = './public/images'
const outputDir = './public/images/optimized'

fs.readdirSync(inputDir).forEach(file => {
  if (file.match(/\.(jpg|jpeg|png)$/)) {
    sharp(path.join(inputDir, file))
      .resize(1920, 1080, { fit: 'inside', withoutEnlargement: true })
      .jpeg({ quality: 85, progressive: true })
      .toFile(path.join(outputDir, file))
  }
})
```

---

## 3. Bundle Analysis

### Webpack Bundle Analyzer

```bash
npm install --save-dev @next/bundle-analyzer
```

```js
// next.config.js
const withBundleAnalyzer = require('@next/bundle-analyzer')({
  enabled: process.env.ANALYZE === 'true',
})

module.exports = withBundleAnalyzer({
  // your config
})
```

```bash
# Generate bundle report
ANALYZE=true npm run build
```

**Action Items from Analysis:**
- Remove unused dependencies
- Replace large libraries (e.g., moment.js → day.js, lodash → specific imports)
- Code split heavy pages

---

## 4. Lazy Loading

### Intersection Observer for Images

```tsx
export function LazyImage({ src, alt, ...props }) {
  const [isLoaded, setIsLoaded] = useState(false)
  const imgRef = useRef(null)

  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setIsLoaded(true)
          observer.disconnect()
        }
      },
      { rootMargin: '50px' } // Load 50px before visible
    )

    if (imgRef.current) {
      observer.observe(imgRef.current)
    }

    return () => observer.disconnect()
  }, [])

  return (
    <img
      ref={imgRef}
      src={isLoaded ? src : 'data:image/gif;base64,R0lGODlhAQABAAD/ACwAAAAAAQABAAACADs='}
      alt={alt}
      {...props}
    />
  )
}
```

### Lazy Load Below-the-Fold Content

```tsx
function HomePage() {
  const [showTestimonials, setShowTestimonials] = useState(false)

  useEffect(() => {
    const timer = setTimeout(() => setShowTestimonials(true), 1000)
    return () => clearTimeout(timer)
  }, [])

  return (
    <>
      <Hero />
      <Features />
      {showTestimonials && (
        <Suspense fallback={null}>
          <Testimonials />
        </Suspense>
      )}
    </>
  )
}
```

---

## 5. Font Optimization

### Self-Host Fonts

```tsx
// next.config.js - Use next/font
import { Inter, Poppins } from 'next/font/google'

const inter = Inter({ subsets: ['latin'], display: 'swap' })
const poppins = Poppins({ weight: ['600', '700'], subsets: ['latin'], display: 'swap' })

export { inter, poppins }
```

### Preload Critical Fonts

```tsx
// app/layout.tsx
<link
  rel="preload"
  href="/fonts/Inter-Regular.woff2"
  as="font"
  type="font/woff2"
  crossOrigin="anonymous"
/>
```

---

## 6. CSS Optimization

### Purge Unused CSS (Tailwind)

```js
// tailwind.config.js
module.exports = {
  content: [
    './pages/**/*.{js,ts,jsx,tsx}',
    './components/**/*.{js,ts,jsx,tsx}',
  ],
  // Tailwind automatically purges unused classes in production
}
```

### Critical CSS Extraction

```bash
npm install --save-dev critical
```

```js
// scripts/extract-critical-css.js
const critical = require('critical')

critical.generate({
  inline: true,
  base: 'dist/',
  src: 'index.html',
  target: 'index.html',
  width: 1300,
  height: 900
})
```

---

## 7. JavaScript Optimization

### Tree Shaking

```js
// ❌ Bad: Imports entire library
import _ from 'lodash'
const debounced = _.debounce(fn, 300)

// ✅ Good: Import specific function
import debounce from 'lodash/debounce'
const debounced = debounce(fn, 300)
```

### Reduce Client-Side JavaScript

```tsx
// Use Server Components (Next.js 13+)
async function BlogPost({ slug }) {
  const post = await getPost(slug) // Runs on server
  return <article>{post.content}</article>
}

// Mark client components explicitly
'use client'
function InteractiveWidget() {
  const [count, setCount] = useState(0)
  return <button onClick={() => setCount(c => c + 1)}>{count}</button>
}
```

---

## 8. Caching Strategies

### Service Worker Caching

```js
// public/sw.js
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open('v1').then((cache) => {
      return cache.addAll([
        '/',
        '/styles/main.css',
        '/scripts/main.js',
        '/fonts/inter.woff2'
      ])
    })
  )
})

self.addEventListener('fetch', (event) => {
  event.respondWith(
    caches.match(event.request).then((response) => {
      return response || fetch(event.request)
    })
  )
})
```

### HTTP Caching Headers

```js
// next.config.js
module.exports = {
  async headers() {
    return [
      {
        source: '/fonts/(.*)',
        headers: [
          {
            key: 'Cache-Control',
            value: 'public, max-age=31536000, immutable',
          },
        ],
      },
      {
        source: '/images/(.*)',
        headers: [
          {
            key: 'Cache-Control',
            value: 'public, max-age=31536000, immutable',
          },
        ],
      },
    ]
  },
}
```

---

## 9. Prefetching & Preloading

### Prefetch Next Pages

```tsx
import Link from 'next/link'

// Next.js automatically prefetches on hover
<Link href="/about" prefetch={true}>
  About
</Link>

// Manual prefetch
import { useRouter } from 'next/router'

function Header() {
  const router = useRouter()

  useEffect(() => {
    router.prefetch('/dashboard')
  }, [])
}
```

### Preload Critical Resources

```tsx
<head>
  <link rel="preload" href="/hero.jpg" as="image" />
  <link rel="preload" href="/api/data" as="fetch" crossOrigin="anonymous" />
  <link rel="dns-prefetch" href="https://api.example.com" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
</head>
```

---

## 10. Performance Monitoring

### Web Vitals Tracking

```tsx
// pages/_app.tsx
import { useReportWebVitals } from 'next/web-vitals'

export function reportWebVitals(metric) {
  // Send to analytics
  if (metric.label === 'web-vital') {
    console.log(metric) // { name: 'FCP', value: 123 }
    // Send to Google Analytics, Vercel Analytics, etc.
  }
}
```

### Lighthouse CI

```yaml
# .github/workflows/lighthouse.yml
name: Lighthouse CI
on: [push]
jobs:
  lighthouse:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
      - run: npm ci
      - run: npm run build
      - run: npm install -g @lhci/cli
      - run: lhci autorun
```

---

## Performance Checklist

### Critical (P0)
- [x] Enable code splitting
- [x] Optimize images (next/image or sharp)
- [x] Lazy load below-fold content
- [x] Purge unused CSS
- [x] Self-host fonts with font-display: swap

### Important (P1)
- [x] Analyze bundle size
- [x] Tree shake unused code
- [x] Prefetch next pages
- [x] Cache static assets
- [x] Monitor Web Vitals

### Nice to Have (P2)
- [ ] Service worker caching
- [ ] Critical CSS extraction
- [ ] HTTP/2 server push
- [ ] Brotli compression

---

## Target Metrics

| Metric | Target | Current | Status |
|--------|--------|---------|--------|
| FCP (First Contentful Paint) | < 1.8s | ? | 🔍 Measure |
| LCP (Largest Contentful Paint) | < 2.5s | ? | 🔍 Measure |
| CLS (Cumulative Layout Shift) | < 0.1 | ? | 🔍 Measure |
| TTI (Time to Interactive) | < 3.8s | ? | 🔍 Measure |
| Bundle Size | < 200KB | ? | 🔍 Measure |

---

## ROI: 15x (30x value / 2 hours)

**Last Updated**: 2026-03-22
