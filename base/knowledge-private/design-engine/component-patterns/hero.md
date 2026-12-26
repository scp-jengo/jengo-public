# Hero Section Pattern

## Core Structure

```tsx
<section className="hero-section">
  <Container>
    <Grid layout="2-column">
      <Content>
        <Headline />
        <Subheadline />
        <CTAGroup />
        <SocialProof />
      </Content>
      <Visual>
        <Image | Video | Animation />
      </Visual>
    </Grid>
  </Container>
</section>
```

## Visual Hierarchy Rules

### 1. Headline
- **Size**: 56-72px (desktop), 36-48px (mobile)
- **Weight**: 700 (bold)
- **Line height**: 1.1-1.2
- **Letter spacing**: -0.02em (slightly tight)
- **Max width**: 600-700px
- **Color**: neutral-900 (dark) or white (gradient bg)

### 2. Subheadline
- **Size**: 18-20px (desktop), 16-18px (mobile)
- **Weight**: 400 (normal)
- **Line height**: 1.6
- **Max width**: 500-600px
- **Color**: neutral-600 or white with 90% opacity
- **Margin top**: 24px

### 3. CTA Group
- **Layout**: Horizontal, gap-4
- **Margin top**: 32-40px
- **Primary button**: Filled, bold, shadow-lg
- **Secondary button**: Ghost/outline, subtle

### 4. Visual (right side)
- **Type**: Screenshot, mockup, 3D render, or abstract shapes
- **Treatment**: Shadow-2xl, rounded-2xl, slight tilt (-2deg)
- **Animation**: Subtle float or parallax
- **Fallback**: Gradient blob if no image

## Layout Variations

### Centered Hero
```tsx
<section className="min-h-screen flex items-center justify-center bg-gradient-to-br from-primary-600 to-accent-600 text-white">
  <div className="max-w-4xl mx-auto text-center px-8">
    <h1 className="text-6xl font-bold">Build faster with AI</h1>
    <p className="mt-6 text-xl opacity-90">Generate production-ready code in seconds</p>
    <div className="mt-10 flex justify-center gap-4">
      <button className="px-8 py-3 bg-white text-primary-600 rounded-lg font-semibold">
        Get Started
      </button>
      <button className="px-8 py-3 border-2 border-white rounded-lg font-semibold">
        Watch Demo
      </button>
    </div>
  </div>
</section>
```

### Split Hero (50/50)
```tsx
<section className="min-h-screen grid md:grid-cols-2 gap-12 items-center px-8">
  <div className="max-w-xl">
    <h1 className="text-6xl font-bold text-neutral-900">
      Analytics that drive growth
    </h1>
    <p className="mt-6 text-lg text-neutral-600 leading-relaxed">
      Get actionable insights from your data without the complexity
    </p>
    <div className="mt-10 flex gap-4">
      <button className="px-8 py-3 bg-primary-600 text-white rounded-lg font-semibold shadow-lg hover:shadow-xl transition">
        Start Free Trial
      </button>
      <button className="px-8 py-3 border-2 border-neutral-300 rounded-lg font-semibold hover:border-neutral-400 transition">
        View Pricing
      </button>
    </div>
  </div>
  <div className="relative">
    <img
      src="dashboard.png"
      alt="Dashboard"
      className="rounded-2xl shadow-2xl transform rotate-2"
    />
  </div>
</section>
```

### Video Background Hero
```tsx
<section className="relative min-h-screen flex items-center justify-center overflow-hidden">
  <video
    autoPlay
    muted
    loop
    className="absolute inset-0 w-full h-full object-cover"
  >
    <source src="hero.mp4" type="video/mp4" />
  </video>
  <div className="absolute inset-0 bg-black/50" />
  <div className="relative z-10 max-w-4xl mx-auto text-center text-white px-8">
    <h1 className="text-7xl font-bold">Transform your workflow</h1>
    <p className="mt-6 text-2xl opacity-90">Built for modern teams</p>
    <button className="mt-10 px-10 py-4 bg-white text-neutral-900 rounded-lg font-bold text-lg shadow-2xl hover:scale-105 transition">
      Get Started
    </button>
  </div>
</section>
```

## Design Tokens

```json
{
  "spacing": {
    "headlineToSubheadline": "24px",
    "subheadlineToCTA": "32px",
    "sectionPadding": { "mobile": "64px", "desktop": "96px" }
  },
  "typography": {
    "headline": { "size": "72px", "weight": 700, "lineHeight": 1.1 },
    "subheadline": { "size": "20px", "weight": 400, "lineHeight": 1.6 }
  },
  "effects": {
    "visualShadow": "0 25px 50px -12px rgb(0 0 0 / 0.25)",
    "buttonShadow": "0 10px 15px -3px rgb(0 0 0 / 0.1)"
  }
}
```

## Animation Examples

```tsx
// Fade in from bottom
<motion.h1
  initial={{ opacity: 0, y: 20 }}
  animate={{ opacity: 1, y: 0 }}
  transition={{ duration: 0.8 }}
>
  Your headline
</motion.h1>

// Stagger children
<motion.div
  initial="hidden"
  animate="visible"
  variants={{
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: { staggerChildren: 0.2 }
    }
  }}
>
  <motion.h1 variants={itemVariants}>...</motion.h1>
  <motion.p variants={itemVariants}>...</motion.p>
  <motion.div variants={itemVariants}>...</motion.div>
</motion.div>
```

## Accessibility

- Headline uses `<h1>` (only one per page)
- Subheadline uses `<p>`, not `<h2>`
- Buttons have clear, action-oriented labels
- Sufficient contrast ratio (4.5:1 minimum)
- Focus states visible on all interactive elements

## Anti-Patterns

❌ Headline longer than 10 words
❌ Multiple CTAs with same visual weight
❌ Body text in hero (use subheadline instead)
❌ No clear visual focal point
❌ Cluttered with too many elements
❌ Poor mobile scaling (< 36px headline on mobile)
