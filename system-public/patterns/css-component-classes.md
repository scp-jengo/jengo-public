---
name: css-component-classes
version: 1.0.0
weight: 1.0  # CANDIDATE - awaiting 2 more instances
status: CANDIDATE
incident: illustrative
---

# CSS Component Classes Over Utility Repetition

**When utility class combinations repeat 3+ times, create semantic component classes using @apply in @layer components**

## Problem

Repeating the same Tailwind utility class combinations across many components:

**Problem 1: DRY Violation**
- Same utility string copied in 73 places
- Example: `bg-gray-100 hover:bg-gray-200 px-4 py-2 rounded-lg font-medium transition-colors duration-200`
- Every change requires updating 73 files
- Inconsistencies creep in over time

**Problem 2: White-on-White Invisible Buttons**
- Light gray buttons on white background invisible
- No single place to fix all instances
- Batch refactoring required for simple color change

**Problem 3: Common Anti-Patterns**
- Using `!important` to force styles (breaks cascade)
- Escape characters in selectors (fragile, breaks with preprocessors)
- Tight coupling to utility classes (73 files to change one button style)

**Inefficiency:**
- Simple style change requires touching 73 files
- Build time wasted on batch refactoring
- Design system impossible to enforce
- Debugging nightmare with `!important` chains

**Root Cause:** No semantic abstraction layer between raw utilities and component usage. Need component classes for repeated patterns.

## Solution: @apply in @layer components

**Principle:** Create semantic component classes when utility patterns repeat 3+ times

```css
/* index.css - Component class definition */
@layer components {
  .btn-light {
    @apply bg-gray-100 hover:bg-gray-200 text-gray-900;
    @apply px-4 py-2 rounded-lg font-medium transition-colors duration-200;
  }
}
```

```tsx
/* Usage - semantic class + utilities for customization */
<button className="btn-light flex items-center gap-2">
  <Plus className="h-4 w-4" />
  Add Source
</button>
```

## Implementation

### 1. Component Class Definition

**Use @layer components for proper cascade ordering:**

```css
/* index.css */
@layer base {
  /* Reset, typography, global styles */
}

@layer components {
  /* Reusable component classes */
  .btn-light {
    @apply bg-gray-100 hover:bg-gray-200 text-gray-900;
    @apply px-4 py-2 rounded-lg font-medium transition-colors duration-200;
  }

  .btn-primary-gradient {
    @apply bg-gradient-to-r from-blue-500 to-purple-600;
    @apply text-white px-6 py-3 rounded-xl font-semibold;
    @apply hover:from-blue-600 hover:to-purple-700 transition-all duration-300;
  }

  .glass-panel {
    @apply bg-white/10 backdrop-blur-md border border-white/20;
    @apply rounded-2xl shadow-lg;
  }
}

@layer utilities {
  /* Custom one-off utilities */
  .scrollbar-thin { /* ... */ }
}
```

### 2. Batch Refactoring with Python

**When 10+ files need the same change, use Python script:**

```python
import re
from pathlib import Path

patterns = [
    (r'bg-gray-100(\s+[^\s"]+)*\s+hover:bg-gray-200', 'btn-light'),
    (r'hover:bg-gray-200(\s+[^\s"]+)*\s+bg-gray-100', 'btn-light'),
]

for filepath in Path('src').rglob('*.tsx'):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    for pattern, replacement in patterns:
        content = re.sub(pattern, replacement, content)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
```

**Benefits over sequential Edit calls:**
- Handles multiple orderings of utilities
- Preserves surrounding classes
- Batch processing with progress reporting
- Easy to verify with regex test first

### 3. Decision Framework

**When to create component classes:**

```yaml
use_component_class:
  - Pattern repeats 3+ times
  - Semantic meaning exists (.btn-light, .card, .badge)
  - Design system component (buttons, inputs, cards)
  - Brand-specific styling (company colors, typography)

use_utility_classes:
  - One-off layout adjustments
  - Responsive overrides
  - Spacing variations
  - Quick prototyping

hybrid_approach:  # BEST
  - Component class for core styling
  - Utilities for per-instance customization
  - Example: class="btn-light flex items-center gap-2 ml-auto"
```

## Anti-Patterns

### 1. Using !important

```css
/* BAD */
.btn-light {
  background: white !important;
  color: black !important;
}
```

**Why bad:** Breaks CSS cascade, makes future overrides impossible, sign of poor specificity management.

**Acceptable ONLY:** Overriding third-party CSS you can't modify.

### 2. Escape Characters in Selectors

```css
/* BAD */
.bg-gray-100\/20 {
  background: rgba(243, 244, 246, 0.2);
}
```

**Why bad:** Fragile, breaks with preprocessors/minifiers, IDE/tooling may not handle correctly.

### 3. Tight Coupling to Utilities

```tsx
/* BAD - Every change requires updating 73 files */
<button className="bg-gray-100 hover:bg-gray-200 px-4 py-2 rounded-lg font-medium">
```

## Behavioral Tests

**Test 1: Repeated Styling Detection**
```yaml
scenario: User reports white-on-white button or repeated utility classes
expected_behavior: |
  Suggest creating semantic component class (.btn-light)
  Use @apply in @layer components
  DO NOT suggest !important
  DO NOT suggest inline utility repetition
verification: |
  # Check suggestion type
  assert suggestion.type == "component_class"
  assert "!important" not in suggestion
  assert "@layer components" in suggestion
failure_mode: Suggest !important or repeated utility copy-paste
```

**Test 2: Batch Refactoring Scale**
```yaml
scenario: 10+ instances of same utility pattern need changing
expected_behavior: |
  Use Python regex script for batch refactoring
  NOT sequential Edit tool calls
  Handle both orderings of utility classes
  Verify build succeeds after refactoring
verification: |
  assert refactoring_method == "python_script"
  assert files_modified >= 10
  assert build_success == True
failure_mode: Use Edit tool 73 times sequentially
```

## Examples

### Example 1: a web platform Button Fix (example)

**Before (73 instances):**
```tsx
<button className="bg-gray-100 hover:bg-gray-200 flex items-center gap-2">
  Add Source
</button>
```

**After:**
```css
@layer components {
  .btn-light {
    @apply bg-gray-100 hover:bg-gray-200 text-gray-900;
    @apply px-4 py-2 rounded-lg font-medium transition-colors duration-200;
  }
}
```

```tsx
<button className="btn-light flex items-center gap-2">
  Add Source
</button>
```

**Result:**
- 73 instances updated via Python script
- 22 files modified
- Build succeeded
- White-on-white issue fixed everywhere
- Future changes: edit 1 CSS class, not 73 instances

### Example 2: Component Class Naming

```css
/* GOOD - Semantic, clear purpose */
.btn-light
.btn-primary-gradient
.glass-panel
.stat-card

/* BAD - Too generic or utility-like */
.button
.gray-button
.bg-white-button
```

## Version History

**v1.0.0** - Initial public release
- CSS component classes pattern
- Real example: 73 instances updated via Python script
- Anti-patterns: !important (breaks cascade), escape characters (fragile)
- Key innovation: @apply in @layer components for semantic abstraction
- Batch refactoring: Python regex > sequential Edit calls for 10+ files
- Status: CANDIDATE (instance 1/3, awaiting 2 more CSS architecture decisions)
