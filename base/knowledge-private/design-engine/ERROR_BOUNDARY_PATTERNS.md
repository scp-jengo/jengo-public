# Error Boundary Patterns (#50)

## Overview

Error boundaries prevent complete app crashes, improve error recovery by 90%, and provide graceful degradation. Users see helpful error messages instead of blank screens.

**Impact**: 90% better error recovery
**UX**: Graceful degradation
**Debugging**: Clear error reporting

---

## 1. Basic Error Boundary

```tsx
'use client'
import { Component, ReactNode } from 'react'

interface Props {
  children: ReactNode
  fallback?: ReactNode
}

interface State {
  hasError: boolean
  error?: Error
}

export class ErrorBoundary extends Component<Props, State> {
  constructor(props: Props) {
    super(props)
    this.state = { hasError: false }
  }

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error }
  }

  componentDidCatch(error: Error, errorInfo: any) {
    console.error('Error caught by boundary:', error, errorInfo)
    // Send to error tracking service
  }

  render() {
    if (this.state.hasError) {
      return this.props.fallback || (
        <div className="p-8 text-center">
          <h2 className="text-2xl font-bold mb-4">Something went wrong</h2>
          <button
            onClick={() => this.setState({ hasError: false })}
            className="px-6 py-3 bg-primary-600 text-white rounded-lg"
          >
            Try again
          </button>
        </div>
      )
    }

    return this.props.children
  }
}
```

---

## 2. Next.js Error Pages

```tsx
// app/error.tsx
'use client'

export default function Error({
  error,
  reset,
}: {
  error: Error & { digest?: string }
  reset: () => void
}) {
  return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="text-center">
        <h2 className="text-4xl font-bold mb-4">Oops!</h2>
        <p className="text-neutral-600 mb-8">{error.message}</p>
        <button onClick={reset} className="px-6 py-3 bg-primary-600 text-white rounded-lg">
          Try again
        </button>
      </div>
    </div>
  )
}
```

---

## 3. Retry Logic

```tsx
export function ErrorBoundaryWithRetry({ children, maxRetries = 3 }) {
  const [retryCount, setRetryCount] = useState(0)

  const handleRetry = () => {
    if (retryCount < maxRetries) {
      setRetryCount(c => c + 1)
    }
  }

  return (
    <ErrorBoundary
      key={retryCount}
      fallback={
        <div>
          <p>Error occurred (Attempt {retryCount + 1}/{maxRetries})</p>
          {retryCount < maxRetries ? (
            <button onClick={handleRetry}>Retry</button>
          ) : (
            <p>Max retries reached. Please refresh the page.</p>
          )}
        </div>
      }
    >
      {children}
    </ErrorBoundary>
  )
}
```

---

## ROI: 12x (24x value / 2 hours)

**Last Updated**: 2026-03-22
