# Component Library NPM Package (#16)

## Overview

Package the beautiful-ui design system as a reusable NPM package that developers can install with `npm install @jengo/beautiful-ui`. This enables external use, versioning, and distribution through the NPM registry.

**Impact**: 25x value (enables external use, recurring revenue potential)
**Distribution**: Public or scoped package on NPM
**Maintenance**: Automated releases with semantic versioning

---

## Package Structure

```
@jengo/beautiful-ui/
├── package.json
├── README.md
├── LICENSE
├── .npmignore
├── tsconfig.json
├── src/
│   ├── index.ts                    # Main export
│   ├── components/
│   │   ├── Button/
│   │   │   ├── Button.tsx
│   │   │   ├── Button.module.css
│   │   │   └── index.ts
│   │   ├── Card/
│   │   ├── Hero/
│   │   ├── Navigation/
│   │   ├── Footer/
│   │   ├── CTA/
│   │   ├── Testimonials/
│   │   ├── Stats/
│   │   ├── FAQ/
│   │   ├── Forms/
│   │   ├── SocialProof/
│   │   └── index.ts
│   ├── layouts/
│   │   ├── Dashboard/
│   │   ├── Marketing/
│   │   ├── Blog/
│   │   └── index.ts
│   ├── hooks/
│   │   ├── useReducedMotion.ts
│   │   ├── useIntersection.ts
│   │   └── index.ts
│   ├── utils/
│   │   ├── cn.ts                  # Tailwind class merging
│   │   └── index.ts
│   └── styles/
│       ├── animations.css
│       ├── colors.css
│       └── index.css
├── dist/                           # Build output (generated)
│   ├── index.js
│   ├── index.d.ts
│   ├── index.css
│   └── ...
└── examples/
    ├── basic/
    ├── nextjs/
    └── vite/
```

---

## package.json

```json
{
  "name": "@jengo/beautiful-ui",
  "version": "1.0.0",
  "description": "Production-ready React components with built-in accessibility, responsive design, and dark mode",
  "author": "Jengo <user@example.com>",
  "license": "MIT",
  "repository": {
    "type": "git",
    "url": "https://github.com/jengo/beautiful-ui.git"
  },
  "keywords": [
    "react",
    "components",
    "ui",
    "design-system",
    "tailwind",
    "typescript",
    "accessibility",
    "a11y",
    "responsive",
    "dark-mode"
  ],
  "main": "./dist/index.js",
  "module": "./dist/index.mjs",
  "types": "./dist/index.d.ts",
  "exports": {
    ".": {
      "import": "./dist/index.mjs",
      "require": "./dist/index.js",
      "types": "./dist/index.d.ts"
    },
    "./styles": "./dist/index.css",
    "./components/*": {
      "import": "./dist/components/*.mjs",
      "require": "./dist/components/*.js",
      "types": "./dist/components/*.d.ts"
    }
  },
  "files": [
    "dist",
    "README.md",
    "LICENSE"
  ],
  "scripts": {
    "build": "tsup",
    "dev": "tsup --watch",
    "lint": "eslint src",
    "type-check": "tsc --noEmit",
    "test": "vitest",
    "prepublishOnly": "npm run build",
    "release": "standard-version && git push --follow-tags && npm publish"
  },
  "peerDependencies": {
    "react": "^18.0.0 || ^19.0.0",
    "react-dom": "^18.0.0 || ^19.0.0"
  },
  "dependencies": {
    "clsx": "^2.0.0",
    "tailwind-merge": "^2.0.0",
    "lucide-react": "^0.300.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.0",
    "@types/react-dom": "^18.2.0",
    "@typescript-eslint/eslint-plugin": "^6.0.0",
    "@typescript-eslint/parser": "^6.0.0",
    "autoprefixer": "^10.4.0",
    "eslint": "^8.0.0",
    "eslint-plugin-react": "^7.33.0",
    "eslint-plugin-react-hooks": "^4.6.0",
    "postcss": "^8.4.0",
    "standard-version": "^9.5.0",
    "tailwindcss": "^3.4.0",
    "tsup": "^8.0.0",
    "typescript": "^5.3.0",
    "vitest": "^1.0.0"
  },
  "publishConfig": {
    "access": "public"
  }
}
```

---

## tsconfig.json

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "moduleResolution": "bundler",
    "jsx": "react-jsx",
    "declaration": true,
    "declarationMap": true,
    "sourceMap": true,
    "outDir": "./dist",
    "rootDir": "./src",
    "strict": true,
    "esModuleInterop": true,
    "skipLibCheck": true,
    "forceConsistentCasingInFileNames": true,
    "resolveJsonModule": true,
    "allowSyntheticDefaultImports": true
  },
  "include": ["src"],
  "exclude": ["node_modules", "dist", "examples"]
}
```

---

## tsup.config.ts

```typescript
import { defineConfig } from 'tsup'

export default defineConfig({
  entry: ['src/index.ts'],
  format: ['cjs', 'esm'],
  dts: true,
  splitting: false,
  sourcemap: true,
  clean: true,
  minify: true,
  external: ['react', 'react-dom'],
  treeshake: true,
  injectStyle: true,
})
```

---

## src/index.ts (Main Export)

```typescript
// Components
export * from './components/Button'
export * from './components/Card'
export * from './components/Hero'
export * from './components/Navigation'
export * from './components/Footer'
export * from './components/CTA'
export * from './components/Testimonials'
export * from './components/Stats'
export * from './components/FAQ'
export * from './components/Forms'
export * from './components/SocialProof'

// Layouts
export * from './layouts/Dashboard'
export * from './layouts/Marketing'
export * from './layouts/Blog'

// Hooks
export * from './hooks/useReducedMotion'
export * from './hooks/useIntersection'

// Utils
export * from './utils/cn'

// Styles (imported by user)
import './styles/index.css'
```

---

## Example Component: Button

### src/components/Button/Button.tsx

```typescript
import * as React from 'react'
import { cn } from '../../utils/cn'

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost'
  size?: 'sm' | 'md' | 'lg'
  loading?: boolean
  icon?: React.ReactNode
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = 'primary', size = 'md', loading, icon, children, disabled, ...props }, ref) => {
    const baseStyles = 'inline-flex items-center justify-center gap-2 font-medium rounded-lg transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed'

    const variants = {
      primary: 'bg-primary-600 text-white hover:bg-primary-700 focus-visible:ring-primary-500',
      secondary: 'bg-neutral-900 text-white hover:bg-neutral-800 focus-visible:ring-neutral-500',
      outline: 'border-2 border-neutral-300 text-neutral-700 hover:border-neutral-400 hover:bg-neutral-50 focus-visible:ring-neutral-500',
      ghost: 'text-neutral-700 hover:bg-neutral-100 focus-visible:ring-neutral-500',
    }

    const sizes = {
      sm: 'px-4 py-2 text-sm',
      md: 'px-6 py-3 text-base',
      lg: 'px-8 py-4 text-lg',
    }

    return (
      <button
        ref={ref}
        className={cn(
          baseStyles,
          variants[variant],
          sizes[size],
          className
        )}
        disabled={disabled || loading}
        {...props}
      >
        {loading ? (
          <svg className="animate-spin h-5 w-5" fill="none" viewBox="0 0 24 24">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
          </svg>
        ) : icon}
        {children}
      </button>
    )
  }
)

Button.displayName = 'Button'
```

### src/components/Button/index.ts

```typescript
export { Button } from './Button'
export type { ButtonProps } from './Button'
```

---

## Utility: cn (Tailwind Class Merge)

### src/utils/cn.ts

```typescript
import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

/**
 * Merge Tailwind CSS classes without style conflicts
 * Combines clsx for conditional classes and tailwind-merge for deduplication
 */
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}
```

---

## Hook: useReducedMotion

### src/hooks/useReducedMotion.ts

```typescript
import { useEffect, useState } from 'react'

/**
 * Check if user prefers reduced motion
 * Returns true if user has reduced motion enabled in OS settings
 */
export function useReducedMotion(): boolean {
  const [prefersReducedMotion, setPrefersReducedMotion] = useState(false)

  useEffect(() => {
    const mediaQuery = window.matchMedia('(prefers-reduced-motion: reduce)')
    setPrefersReducedMotion(mediaQuery.matches)

    const listener = (event: MediaQueryListEvent) => {
      setPrefersReducedMotion(event.matches)
    }

    mediaQuery.addEventListener('change', listener)
    return () => mediaQuery.removeEventListener('change', listener)
  }, [])

  return prefersReducedMotion
}
```

---

## Styles

### src/styles/index.css

```css
@import './animations.css';
@import './colors.css';

/* Base styles */
@tailwind base;
@tailwind components;
@tailwind utilities;

/* Typography */
@layer base {
  :root {
    --font-sans: 'Inter', system-ui, -apple-system, sans-serif;
    --font-mono: 'JetBrains Mono', monospace;
  }

  body {
    font-family: var(--font-sans);
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
  }

  code {
    font-family: var(--font-mono);
  }
}

/* Component defaults */
@layer components {
  .btn-press {
    @apply transition-transform duration-100 ease-out active:scale-95;
  }

  .card-lift {
    @apply transition-all duration-200 ease-out hover:-translate-y-1 hover:shadow-xl;
  }

  .link-underline {
    @apply relative after:absolute after:bottom-0 after:left-0 after:h-0.5 after:w-0 after:bg-current after:transition-all hover:after:w-full;
  }
}
```

---

## README.md

```markdown
# @jengo/beautiful-ui

Production-ready React components with built-in accessibility, responsive design, and dark mode.

## Features

- ✅ **Accessible**: WCAG 2.1 AA compliant out of the box
- ✅ **Responsive**: Mobile-first design with breakpoint utilities
- ✅ **Dark Mode**: Built-in dark mode support
- ✅ **TypeScript**: Full type safety with TypeScript
- ✅ **Tree-shakeable**: Import only what you need
- ✅ **Customizable**: Tailwind CSS for easy customization
- ✅ **Zero Config**: Works out of the box with sensible defaults

## Installation

```bash
npm install @jengo/beautiful-ui
```

## Peer Dependencies

```bash
npm install react react-dom tailwindcss
```

## Quick Start

### 1. Import Styles

Add to your main CSS file:

```css
@import '@jengo/beautiful-ui/styles';
```

### 2. Configure Tailwind

Update `tailwind.config.js`:

```javascript
module.exports = {
  content: [
    './src/**/*.{js,ts,jsx,tsx}',
    './node_modules/@jengo/beautiful-ui/**/*.{js,mjs}',
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#eff6ff',
          100: '#dbeafe',
          200: '#bfdbfe',
          300: '#93c5fd',
          400: '#60a5fa',
          500: '#3b82f6',
          600: '#2563eb',
          700: '#1d4ed8',
          800: '#1e40af',
          900: '#1e3a8a',
        },
      },
    },
  },
  plugins: [],
}
```

### 3. Use Components

```tsx
import { Button, Card, Hero } from '@jengo/beautiful-ui'

function App() {
  return (
    <div>
      <Hero
        title="Welcome to Beautiful UI"
        subtitle="Production-ready components in minutes"
        cta={<Button>Get Started</Button>}
      />

      <Card>
        <h2>Card Title</h2>
        <p>Card content goes here.</p>
      </Card>
    </div>
  )
}
```

## Components

### Buttons

```tsx
import { Button } from '@jengo/beautiful-ui'

<Button variant="primary">Primary Button</Button>
<Button variant="secondary">Secondary Button</Button>
<Button variant="outline">Outline Button</Button>
<Button variant="ghost">Ghost Button</Button>

<Button size="sm">Small</Button>
<Button size="md">Medium</Button>
<Button size="lg">Large</Button>

<Button loading>Loading...</Button>
<Button disabled>Disabled</Button>
```

### Cards

```tsx
import { Card } from '@jengo/beautiful-ui'

<Card>
  <h3>Card Title</h3>
  <p>Card content</p>
</Card>

<Card variant="elevated">Elevated card with shadow</Card>
<Card variant="outline">Outlined card</Card>
```

### Hero Sections

```tsx
import { Hero } from '@jengo/beautiful-ui'

<Hero
  variant="centered"
  title="Your Main Headline"
  subtitle="Supporting text that explains your value proposition"
  cta={
    <>
      <Button variant="primary">Get Started</Button>
      <Button variant="outline">Learn More</Button>
    </>
  }
/>
```

## Layouts

### Marketing Layout

```tsx
import { MarketingLayout } from '@jengo/beautiful-ui'

<MarketingLayout>
  {/* Your page content */}
</MarketingLayout>
```

### Dashboard Layout

```tsx
import { DashboardLayout } from '@jengo/beautiful-ui'

<DashboardLayout
  sidebar={<Sidebar />}
  header={<Header />}
>
  {/* Your dashboard content */}
</DashboardLayout>
```

## Hooks

### useReducedMotion

Respects user's reduced motion preferences:

```tsx
import { useReducedMotion } from '@jengo/beautiful-ui'

function Component() {
  const prefersReducedMotion = useReducedMotion()

  return (
    <div className={prefersReducedMotion ? '' : 'animate-fade-in'}>
      Content
    </div>
  )
}
```

### useIntersection

Trigger animations on scroll:

```tsx
import { useIntersection } from '@jengo/beautiful-ui'

function Component() {
  const { ref, isIntersecting } = useIntersection({ threshold: 0.5 })

  return (
    <div ref={ref} className={isIntersecting ? 'opacity-100' : 'opacity-0'}>
      Fades in when scrolled into view
    </div>
  )
}
```

## Customization

All components accept className prop for Tailwind customization:

```tsx
<Button className="bg-purple-600 hover:bg-purple-700">
  Custom Purple Button
</Button>
```

## TypeScript

Full TypeScript support with exported types:

```tsx
import type { ButtonProps, CardProps } from '@jengo/beautiful-ui'

const CustomButton: React.FC<ButtonProps> = (props) => {
  return <Button {...props} />
}
```

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## License

MIT © Jengo

## Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md)

## Changelog

See [CHANGELOG.md](./CHANGELOG.md)
```

---

## .npmignore

```
# Source files
src/
examples/
*.test.ts
*.test.tsx
*.spec.ts
*.spec.tsx

# Config files
tsconfig.json
tsup.config.ts
.eslintrc.js
.prettierrc
vitest.config.ts

# Development
node_modules/
.git/
.github/
.vscode/

# Documentation (keep README.md)
docs/
*.md
!README.md
!LICENSE
!CHANGELOG.md
```

---

## Publishing Workflow

### 1. Initial Setup

```bash
# Create account on npmjs.com
npm login

# Initialize package
npm init

# Install dependencies
npm install
```

### 2. Build Package

```bash
# Build for production
npm run build

# Check output in dist/
ls dist/

# Test locally
npm pack
npm install ./jengo-beautiful-ui-1.0.0.tgz
```

### 3. Publish to NPM

```bash
# Dry run (see what would be published)
npm publish --dry-run

# Publish (first time)
npm publish --access public

# Publish update (after versioning)
npm version patch  # or minor, major
npm publish
```

### 4. Automated Releases (GitHub Actions)

`.github/workflows/publish.yml`:

```yaml
name: Publish Package

on:
  push:
    tags:
      - 'v*'

jobs:
  publish:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-node@v4
        with:
          node-version: '20'
          registry-url: 'https://registry.npmjs.org'

      - run: npm ci
      - run: npm run build
      - run: npm run test

      - run: npm publish
        env:
          NODE_AUTH_TOKEN: ${{ secrets.NPM_TOKEN }}
```

### 5. Semantic Versioning

```bash
# Patch (1.0.0 → 1.0.1): Bug fixes
npm version patch

# Minor (1.0.0 → 1.1.0): New features
npm version minor

# Major (1.0.0 → 2.0.0): Breaking changes
npm version major

# Push tags
git push --follow-tags
```

---

## Usage Examples

### Next.js Example

```tsx
// app/page.tsx
import { Button, Hero, Card } from '@jengo/beautiful-ui'
import '@jengo/beautiful-ui/styles'

export default function Home() {
  return (
    <main>
      <Hero
        title="Welcome to Next.js"
        subtitle="Built with Beautiful UI"
        cta={<Button>Get Started</Button>}
      />

      <div className="grid md:grid-cols-3 gap-8 p-8">
        <Card>Feature 1</Card>
        <Card>Feature 2</Card>
        <Card>Feature 3</Card>
      </div>
    </main>
  )
}
```

### Vite Example

```tsx
// src/main.tsx
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
import '@jengo/beautiful-ui/styles'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
)
```

---

## Testing

### Vitest Configuration

```typescript
// vitest.config.ts
import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: './src/test/setup.ts',
  },
})
```

### Example Test

```typescript
// src/components/Button/Button.test.tsx
import { render, screen } from '@testing-library/react'
import { Button } from './Button'

describe('Button', () => {
  it('renders children', () => {
    render(<Button>Click me</Button>)
    expect(screen.getByText('Click me')).toBeInTheDocument()
  })

  it('applies variant styles', () => {
    render(<Button variant="primary">Primary</Button>)
    const button = screen.getByText('Primary')
    expect(button).toHaveClass('bg-primary-600')
  })

  it('shows loading state', () => {
    render(<Button loading>Loading</Button>)
    expect(screen.getByRole('button')).toBeDisabled()
  })
})
```

---

## Distribution Strategy

### Free Tier (Open Source)
- All components
- MIT License
- Community support
- GitHub issues

### Pro Tier (Commercial - Future)
- Advanced components (data tables, charts)
- Premium templates
- Priority support
- Commercial license

### Enterprise (Custom - Future)
- White-label customization
- Custom components
- Dedicated support
- SLA guarantee

---

## Marketing Plan

### Launch Strategy
1. **Product Hunt**: Launch day post
2. **Dev.to**: Tutorial series
3. **Twitter**: Component showcase threads
4. **Reddit**: r/reactjs, r/webdev posts
5. **GitHub**: Trending repository push

### Content Marketing
- Weekly component tutorials
- Design system best practices blog
- YouTube video walkthroughs
- Live coding sessions on Twitch

### SEO
- Keywords: "react component library", "tailwind components", "accessible ui"
- Backlinks from component showcases
- Documentation site (separate from NPM)

---

## Metrics

### Package Health
- Downloads per week (npmjs.com)
- GitHub stars
- Issue resolution time
- Test coverage %

### Quality Metrics
- Bundle size (<50KB gzipped)
- TypeScript coverage (100%)
- Accessibility score (100/100)
- Performance score (95+/100)

---

## ROI Justification

**External Value**: Enables other developers to use system (25x multiplier)
**Recurring Revenue**: Potential Pro/Enterprise tiers ($50K+/year)
**Brand Authority**: Establishes Jengo as design system leader
**Business Value**: 25x (distribution, revenue, authority)
**Implementation Effort**: 2.5 hours (packaging + documentation)
**ROI**: 10:1

---

**Last Updated**: 2026-03-22
**Status**: Ready for Implementation
**Dependencies**: tsup, tailwindcss, React 18+
**Deployment**: NPM Registry (public)
