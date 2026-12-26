# Quick Start Guide

## 1-Minute Start

```powershell
# Generate a beautiful SaaS landing page
C:\scripts\design-engine\generate-beautiful-ui.ps1 `
  -Description "AI-powered climate analytics for environmental scientists"
```

Then follow the 4 prompts to generate structure → styling → critique → polish.

**Result:** Production-ready React component in `E:\jengo\documents\output\generated-ui\final.tsx`

---

## From Claude Code CLI

When in a Claude Code session:

```
/beautiful-ui Generate a modern SaaS landing page for an AI climate analytics platform
```

Claude will:
1. Run the generator script
2. Guide you through each pass
3. Deliver production-ready component

---

## Common Use Cases

### SaaS Landing Page
```
Description: "Project management platform for remote teams with real-time collaboration"
Pattern: saas-landing
Palette: saas-modern
```

### Fintech Product
```
Description: "Digital banking app with instant transfers and smart budgeting"
Pattern: saas-landing
Palette: fintech
```

### E-commerce
```
Description: "Sustainable fashion marketplace connecting ethical brands with conscious consumers"
Pattern: saas-landing
Palette: ecommerce
```

---

## What You Get

After 4 passes (~10-15 minutes):

```
final.tsx  →  Production-ready React component with:
  ✅ Clear visual hierarchy (proper size/weight/color progression)
  ✅ Consistent spacing (all values from scale: 16, 24, 32, 48, 64, 96)
  ✅ Responsive design (mobile/tablet/desktop breakpoints)
  ✅ Polished interactions (hover/focus states, smooth transitions)
  ✅ Accessibility (semantic HTML, ARIA labels, keyboard navigation)
  ✅ Professional aesthetic (shadcn/ui inspired, Lovable-level quality)
```

---

## Integration (2 Minutes)

```bash
# In your React project
npm install lucide-react

# Copy final.tsx to src/components/

# Import and use
import LandingPage from './components/final'

function App() {
  return <LandingPage />
}
```

Done! You have a professional landing page.

---

## Customization

Replace placeholders with your content:

```tsx
// Headline
<h1>Your Actual Product Name</h1>

// Images
<img src="/your-image.png" alt="Your Alt Text" />

// Features
const features = [
  { icon: YourIcon, title: "Your Feature", description: "..." }
]
```

Keep the Tailwind classes to maintain quality.

---

## Tips

**Do:**
- Be specific in description ("AI climate analytics" vs "analytics tool")
- Choose appropriate color palette for industry
- Test on mobile first
- Maintain spacing scale (don't use arbitrary values)

**Don't:**
- Make everything text-6xl (breaks hierarchy)
- Mix icon styles (stick to Lucide)
- Remove hover states (loses polish)
- Forget responsive classes (grid-cols-3 → md:grid-cols-3)

---

## Next Steps

1. **Generate** your landing page
2. **Integrate** into React project
3. **Customize** content and images
4. **Test** on mobile/tablet/desktop
5. **Deploy** to production

Quality in 15 minutes. That's the goal.
