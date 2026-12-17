# Coding Layer - Quick Start Guide

**Created:** 2026-02-28
**Purpose:** Learn from every project, extract reusable patterns, scaffold new components faster

## What Is This?

A coding layer in the agent architecture that autonomously:
- Extracts reusable patterns from all code I write/read
- Stores them in structured library (HTML/CSS, React+Tailwind, C# backend)
- Enables quick scaffolding of new components
- Continuously learns and improves patterns based on usage

## Current Status

**Patterns Extracted:** 5 total
- Hero Section (quality: 1.0) - Dark gradient with gold accents
- Timeline (quality: 0.85) - Horizontal 5-step process
- Checkout Modal (quality: 0.95) - Multi-payment professional
- Color Palette (quality: 0.8) - Dark navy + gold scheme
- Test Pattern (quality: 0.9) - For testing only

**Source:** example-site

## Quick Commands

### Extract Patterns from Code
```powershell
.\learn-from-code.ps1 -File "path\to\file.html" -ExtractPatterns
```

###View Pattern Library Stats
```powershell
.\pattern-library.ps1 -Action List
```

### Search for Specific Pattern
```powershell
.\pattern-library.ps1 -Action Search -Category "hero" -Stack "html-css"
```

### Scaffold New Component (COMING SOON)
```powershell
.\scaffold-component.ps1 -Pattern "hero-gradient" -Title "My Site" -Stack "html-css"
```

## File Locations

**Library:** `<agent-home>\coding-patterns\pattern-library.json` (5 patterns)
**Architecture:** `<agent-home>\coding-patterns\CODING_LAYER_ARCHITECTURE.md`
**Tools:** `<tools-dir>\learn-from-code.ps1`

## How It Works

### 1. Pattern Extraction (Automatic)

When I read/write code, I detect reusable patterns:
- **Hero sections:** Gradient backgrounds, CTAs, responsive design
- **Timelines:** Horizontal/vertical, step counts, styling
- **Checkout forms:** Payment methods, professional layout
- **Color palettes:** All colors, gradients, schemes

Each pattern gets:
- **Quality score:** 0-1 based on design, responsiveness, accessibility
- **Metadata:** Usage count, success rate, tags, creation date
- **Code:** Separate HTML, CSS, JS for easy reuse

### 2. Pattern Storage

Patterns stored in structured JSON:
```json
{
  "patterns": {
    "ui-components": {
      "html-css": [/* hero, timeline, checkout */],
      "react-tailwind": [/* coming soon */]
    },
    "backend": {
      "csharp": [/* CRUD patterns coming */]
    },
    "design-principles": [/* color palettes, typography */]
  }
}
```

### 3. Quality Scoring

```
Quality = (
  Design Quality × 0.3 +
  Responsiveness × 0.25 +
  Accessibility × 0.2 +
  Code Cleanliness × 0.15 +
  Reusability × 0.1
)
```

**Current scores:**
- Hero: 1.0 (perfect - gradient, CTA, responsive, professional)
- Checkout: 0.95 (near-perfect - multi-payment, professional UI)
- Timeline: 0.85 (good - clear steps, responsive)
- Color Palette: 0.8 (solid - cohesive scheme)

### 4. Future: Scaffolding (Week 2)

Generate complete components from patterns:
```powershell
.\scaffold-component.ps1 -Pattern "hero-gradient-dark-gold" `
  -Title "My Site" `
  -Subtitle "Live today" `
  -CTAText "START NOW" `
  -Price "$99"

# Output: Complete HTML + CSS ready to paste
```

## Next Steps

**Week 1 (Complete):** ✓
- Architecture designed
- Pattern extraction working
- 5 patterns extracted from the example site
- Library structure created

**Week 2 (In Progress):**
- Extract patterns from all example sites
- Create scaffolding tool
- Add pattern search/filter tool
- Validate scaffolding workflow

**Week 3:**
- React+Tailwind pattern extraction
- C# backend pattern extraction
- Pattern quality evolution
- Usage tracking

**Week 4:**
- Agent-state integration
- Framework Builder Protocol path
- Auto-extraction on code reads/writes
- Pattern recommendation engine

## Why Revolutionary

**Not:** "Save code snippets" (static library)
**Yes:** "Learn patterns autonomously and improve them continuously" (living system)

**Dimensional shift:**
- From: Write every component from scratch
- To: Recognize pattern → scaffold → customize
- From: Code quality depends on memory
- To: Code quality improves automatically over time

This IS the autonomous learning system applied to coding.

---

*Last Updated: 2026-02-28*
*Status: Design / experimental*
