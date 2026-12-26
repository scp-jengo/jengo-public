# Image Patterns - Beautiful UI Design System

## Overview

Proper image usage with superb CSS gradients, alpha transparency, and blend modes. Images are MANDATORY in modern UI design.

## Image Sourcing Strategy

### 1. Local Images (First Priority)
```bash
# Check for images in common locations
C:\Users\<user>\Pictures\
C:\Users\<user>\Downloads\
C:\Projects\[project-name]\public\images\
C:\scripts\design-engine\assets\
```

### 2. Online Images (Unsplash API)
```javascript
// High-quality free images
const unsplashUrl = `https://source.unsplash.com/1600x900/?${keyword}`;
// Keywords: tech, business, abstract, nature, workspace, saas
```

### 3. User-Provided Images
Always ask: "Do you have specific images you'd like to use?"

### 4. Generate Placeholders
Use CSS gradients as fallback when no images available.

---

## Pattern 1: Hero Section with Image + Gradient Overlay

**Use case:** Landing page hero with image background

```html
<section class="hero-image">
  <div class="hero-overlay">
    <div class="hero-content">
      <h1>Your Headline</h1>
      <p>Your subtitle</p>
    </div>
  </div>
</section>
```

```css
.hero-image {
  position: relative;
  min-height: 100vh;
  background-image: url('https://source.unsplash.com/1600x900/?technology,abstract');
  background-size: cover;
  background-position: center;
  background-attachment: fixed; /* Parallax effect */
}

.hero-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(
    135deg,
    rgba(99, 102, 241, 0.85) 0%,
    rgba(168, 85, 247, 0.75) 50%,
    rgba(59, 130, 246, 0.65) 100%
  );
  backdrop-filter: blur(2px);
}

.hero-content {
  position: relative;
  z-index: 1;
  color: white;
}
```

**Alpha Transparency Rules:**
- Primary gradient: 0.85-0.75 opacity (strong overlay)
- Secondary gradient: 0.65-0.55 opacity (medium overlay)
- Light overlay: 0.3-0.5 opacity (subtle tint)

---

## Pattern 2: Glassmorphism Cards on Image

**Use case:** Feature cards floating over background

```html
<div class="section-with-bg">
  <div class="glass-card">
    <h3>Feature Title</h3>
    <p>Description</p>
  </div>
</div>
```

```css
.section-with-bg {
  background-image: url('https://source.unsplash.com/1600x900/?workspace,minimal');
  background-size: cover;
  background-position: center;
  background-attachment: fixed;
  padding: 6rem 2rem;
  position: relative;
}

.section-with-bg::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(
    to bottom,
    rgba(255, 255, 255, 0.95) 0%,
    rgba(255, 255, 255, 0.85) 100%
  );
}

.glass-card {
  position: relative;
  z-index: 1;
  background: rgba(255, 255, 255, 0.7);
  backdrop-filter: blur(20px) saturate(180%);
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 1.5rem;
  padding: 2rem;
  box-shadow:
    0 8px 32px 0 rgba(31, 38, 135, 0.15),
    inset 0 0 0 1px rgba(255, 255, 255, 0.2);
}

/* Dark mode */
[data-theme="dark"] .glass-card {
  background: rgba(23, 23, 23, 0.7);
  border: 1px solid rgba(255, 255, 255, 0.1);
}
```

**Glassmorphism Formula:**
- Background: rgba with 0.1-0.3 opacity
- Backdrop blur: 20px minimum
- Backdrop saturate: 180%
- Border: rgba white with 0.1-0.3 opacity
- Box shadow: soft and layered

---

## Pattern 3: Feature Card with Background Image

**Use case:** Feature showcases with subtle imagery

```css
.feature-card {
  position: relative;
  overflow: hidden;
  border-radius: 1.5rem;
}

.feature-card::before {
  content: '';
  position: absolute;
  inset: 0;
  background-image: url('pattern.png');
  background-size: cover;
  opacity: 0.05;
  transition: opacity 0.3s ease;
}

.feature-card:hover::before {
  opacity: 0.1;
}

/* Alternative: Gradient + Image */
.feature-card-gradient {
  background:
    linear-gradient(
      135deg,
      rgba(99, 102, 241, 0.05) 0%,
      rgba(168, 85, 247, 0.05) 100%
    ),
    url('texture.jpg');
  background-blend-mode: overlay;
}
```

---

## Pattern 4: Image Grid with Hover Effects

```html
<div class="image-grid">
  <div class="image-item">
    <img src="image1.jpg" alt="Description" />
    <div class="image-overlay">
      <h3>Title</h3>
      <p>Description</p>
    </div>
  </div>
</div>
```

```css
.image-item {
  position: relative;
  overflow: hidden;
  border-radius: 1rem;
  aspect-ratio: 16/9;
}

.image-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.4s ease;
}

.image-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(
    to top,
    rgba(0, 0, 0, 0.9) 0%,
    rgba(0, 0, 0, 0.4) 50%,
    rgba(0, 0, 0, 0) 100%
  );
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  padding: 2rem;
  color: white;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.image-item:hover img {
  transform: scale(1.1);
}

.image-item:hover .image-overlay {
  opacity: 1;
}
```

---

## Pattern 5: Testimonial with Avatar Images

```html
<div class="testimonial">
  <img src="avatar.jpg" alt="Person name" class="avatar" />
  <div class="testimonial-content">
    <p class="quote">"Amazing product!"</p>
    <div class="author">John Doe</div>
  </div>
</div>
```

```css
.avatar {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  object-fit: cover;
  border: 3px solid rgba(99, 102, 241, 0.2);
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

/* Alternative: Gradient border */
.avatar-gradient {
  padding: 3px;
  background: linear-gradient(135deg, #6366f1, #a855f7);
  border-radius: 50%;
}

.avatar-gradient img {
  border-radius: 50%;
  display: block;
}
```

---

## Pattern 6: Background Patterns with Blend Modes

```css
.section-textured {
  background-color: #f5f5f5;
  background-image:
    url('noise-texture.png'),
    linear-gradient(135deg, #6366f1 0%, #a855f7 100%);
  background-blend-mode: overlay, normal;
  background-size: 200px, cover;
}

/* Dot pattern */
.section-dots {
  background-image:
    radial-gradient(circle, rgba(99, 102, 241, 0.1) 1px, transparent 1px);
  background-size: 24px 24px;
}

/* Grid pattern */
.section-grid {
  background-image:
    linear-gradient(rgba(99, 102, 241, 0.1) 1px, transparent 1px),
    linear-gradient(90deg, rgba(99, 102, 241, 0.1) 1px, transparent 1px);
  background-size: 48px 48px;
}
```

---

## Pattern 7: Product Images with Shadow & Glow

```css
.product-image {
  position: relative;
  border-radius: 1rem;
  overflow: hidden;
}

.product-image img {
  width: 100%;
  height: auto;
  display: block;
  filter: drop-shadow(0 20px 40px rgba(0, 0, 0, 0.15));
}

/* Glow effect on hover */
.product-image::after {
  content: '';
  position: absolute;
  inset: -20px;
  background: radial-gradient(
    circle at center,
    rgba(99, 102, 241, 0.3) 0%,
    transparent 70%
  );
  opacity: 0;
  transition: opacity 0.3s ease;
  z-index: -1;
}

.product-image:hover::after {
  opacity: 1;
}
```

---

## Image Optimization Checklist

- [ ] Use WebP format with JPG fallback
- [ ] Lazy load images below fold
- [ ] Responsive images with srcset
- [ ] Proper alt text for accessibility
- [ ] Compress images (< 200KB for hero, < 100KB for cards)
- [ ] Use aspect-ratio CSS to prevent layout shift
- [ ] Preload critical hero images
- [ ] Use blur-up placeholder technique

---

## Gradient + Alpha Transparency Best Practices

### Overlay Opacity Guide
- **Hero section:** 0.7-0.9 (text must be readable)
- **Feature cards:** 0.05-0.1 (subtle accent)
- **Glassmorphism:** 0.1-0.3 (see-through effect)
- **Image overlays:** 0.6-0.9 (protect text contrast)

### Gradient Direction
- **135deg:** Most common, top-left to bottom-right
- **180deg:** Top to bottom (classic)
- **90deg:** Left to right (horizontal)
- **Radial:** Center outward (spotlight effect)

### Multi-Stop Gradients
```css
background: linear-gradient(
  135deg,
  rgba(99, 102, 241, 0.9) 0%,    /* Strong at start */
  rgba(168, 85, 247, 0.7) 50%,   /* Medium at middle */
  rgba(59, 130, 246, 0.5) 100%   /* Light at end */
);
```

---

## Unsplash Integration

```javascript
// Dynamic image loading
const categories = {
  hero: 'technology,abstract,business',
  features: 'workspace,minimal,design',
  testimonials: 'people,portrait,professional',
  background: 'texture,pattern,gradient'
};

function getUnsplashImage(category, width = 1600, height = 900) {
  return `https://source.unsplash.com/${width}x${height}/?${categories[category]}`;
}
```

---

## Anti-Patterns (Never Do This)

❌ Images without overlay (text unreadable)
❌ Low contrast text on busy images
❌ No fallback for failed image loads
❌ Images without alt text
❌ Unoptimized images (> 1MB)
❌ No lazy loading
❌ Missing aspect-ratio (layout shift)
❌ Gradients without alpha transparency
❌ Pure CSS backgrounds (no images at all)

---

## Quality Checklist

- [ ] Every hero section has background image
- [ ] Gradient overlay for text readability
- [ ] Alpha transparency between 0.05-0.9
- [ ] Glassmorphism on at least one section
- [ ] Images optimized and lazy-loaded
- [ ] Responsive images with srcset
- [ ] Proper blend modes for textures
- [ ] Avatar images in testimonials
- [ ] Feature cards have subtle image backgrounds
- [ ] All images have descriptive alt text

---

**Status:** PRODUCTION READY ✅
**Impact:** Transforms flat designs into visually stunning UIs
**Priority:** CRITICAL - should be applied to ALL generated UIs
