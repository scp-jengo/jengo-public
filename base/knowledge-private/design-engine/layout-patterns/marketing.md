# Marketing Site Layout Pattern

## Overview

Multi-page marketing sites for companies, agencies, and services. Requires consistent navigation, cohesive branding, and clear conversion paths across all pages.

## Site Architecture

```
/                  (Homepage)
├── /about         (About Us)
├── /services      (Services/What We Do)
├── /work          (Portfolio/Case Studies)
├── /blog          (Content/Insights)
├── /contact       (Contact Us)
└── /careers       (Join Us - optional)
```

## Common Elements Across All Pages

### Global Navigation
```tsx
<nav className="sticky top-0 z-50 bg-white border-b border-neutral-200">
  <div className="max-w-7xl mx-auto px-8 flex items-center justify-between h-16">
    <a href="/" className="text-xl font-bold text-neutral-900">
      YourCompany
    </a>

    <div className="hidden md:flex items-center gap-8">
      <a href="/about" className="text-sm font-medium text-neutral-700 hover:text-neutral-900">
        About
      </a>
      <a href="/services" className="text-sm font-medium text-neutral-700 hover:text-neutral-900">
        Services
      </a>
      <a href="/work" className="text-sm font-medium text-neutral-700 hover:text-neutral-900">
        Work
      </a>
      <a href="/blog" className="text-sm font-medium text-neutral-700 hover:text-neutral-900">
        Blog
      </a>
      <a href="/contact" className="px-4 py-2 bg-primary-600 text-white rounded-lg font-semibold hover:bg-primary-700">
        Contact Us
      </a>
    </div>
  </div>
</nav>
```

### Global Footer
```tsx
<footer className="bg-neutral-900 text-white">
  <div className="max-w-7xl mx-auto px-8 py-16">
    <div className="grid grid-cols-1 md:grid-cols-4 gap-12">
      {/* Company */}
      <div>
        <div className="text-xl font-bold mb-4">YourCompany</div>
        <p className="text-sm text-neutral-400 leading-relaxed">
          Helping businesses grow through innovative solutions.
        </p>
      </div>

      {/* Pages */}
      <div>
        <h3 className="text-sm font-semibold uppercase tracking-wide text-neutral-300 mb-4">
          Company
        </h3>
        <ul className="space-y-3">
          <li><a href="/about" className="text-sm text-neutral-400 hover:text-white">About</a></li>
          <li><a href="/services" className="text-sm text-neutral-400 hover:text-white">Services</a></li>
          <li><a href="/work" className="text-sm text-neutral-400 hover:text-white">Our Work</a></li>
          <li><a href="/blog" className="text-sm text-neutral-400 hover:text-white">Blog</a></li>
        </ul>
      </div>

      {/* Contact */}
      <div>
        <h3 className="text-sm font-semibold uppercase tracking-wide text-neutral-300 mb-4">
          Contact
        </h3>
        <ul className="space-y-3 text-sm text-neutral-400">
          <li>user@example.com</li>
          <li>+1 (555) 123-4567</li>
          <li>San Francisco, CA</li>
        </ul>
      </div>

      {/* Social */}
      <div>
        <h3 className="text-sm font-semibold uppercase tracking-wide text-neutral-300 mb-4">
          Follow Us
        </h3>
        <div className="flex gap-4">
          <a href="#" className="text-neutral-400 hover:text-white">
            <Twitter className="w-5 h-5" />
          </a>
          <a href="#" className="text-neutral-400 hover:text-white">
            <Linkedin className="w-5 h-5" />
          </a>
          <a href="#" className="text-neutral-400 hover:text-white">
            <Instagram className="w-5 h-5" />
          </a>
        </div>
      </div>
    </div>

    <div className="mt-12 pt-8 border-t border-neutral-800 text-center text-sm text-neutral-500">
      © 2024 YourCompany. All rights reserved.
    </div>
  </div>
</footer>
```

## Page Templates

### Homepage
```tsx
export default function Homepage() {
  return (
    <>
      {/* Hero */}
      <section className="py-24 md:py-32 bg-gradient-to-br from-primary-600 to-accent-600">
        <div className="max-w-7xl mx-auto px-8 text-center text-white">
          <h1 className="text-5xl md:text-6xl font-bold">
            Transform your business with our solutions
          </h1>
          <p className="mt-6 text-xl opacity-90 max-w-2xl mx-auto">
            We help companies grow through innovative digital strategies and execution
          </p>
          <div className="mt-10 flex justify-center gap-4">
            <a href="/contact" className="px-8 py-4 bg-white text-primary-600 rounded-lg font-semibold text-lg hover:bg-neutral-50">
              Get Started
            </a>
            <a href="/work" className="px-8 py-4 border-2 border-white text-white rounded-lg font-semibold text-lg hover:bg-white/10">
              See Our Work
            </a>
          </div>
        </div>
      </section>

      {/* Services Preview */}
      <section className="py-24">
        <div className="max-w-7xl mx-auto px-8">
          <h2 className="text-4xl font-bold text-center">What we do</h2>
          <div className="mt-16 grid md:grid-cols-3 gap-12">
            {/* Service cards... */}
          </div>
        </div>
      </section>

      {/* Social Proof */}
      <section className="py-16 bg-neutral-50">
        <div className="max-w-7xl mx-auto px-8">
          <p className="text-center text-neutral-600 mb-8">Trusted by leading companies</p>
          <div className="flex justify-center items-center gap-12 opacity-50">
            {/* Company logos... */}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-24 bg-neutral-900 text-white">
        <div className="max-w-4xl mx-auto px-8 text-center">
          <h2 className="text-4xl font-bold">Ready to get started?</h2>
          <p className="mt-4 text-xl opacity-90">Let's discuss how we can help your business grow</p>
          <a href="/contact" className="mt-8 inline-block px-8 py-4 bg-white text-neutral-900 rounded-lg font-semibold text-lg hover:bg-neutral-100">
            Contact Us
          </a>
        </div>
      </section>
    </>
  )
}
```

### About Page
```tsx
export default function AboutPage() {
  return (
    <>
      {/* Hero */}
      <section className="py-24">
        <div className="max-w-4xl mx-auto px-8 text-center">
          <h1 className="text-5xl font-bold text-neutral-900">About Us</h1>
          <p className="mt-6 text-xl text-neutral-600 leading-relaxed">
            We're a team of designers, developers, and strategists passionate about
            creating exceptional digital experiences.
          </p>
        </div>
      </section>

      {/* Story */}
      <section className="py-16 bg-neutral-50">
        <div className="max-w-6xl mx-auto px-8">
          <div className="grid md:grid-cols-2 gap-16 items-center">
            <div>
              <h2 className="text-3xl font-bold text-neutral-900">Our Story</h2>
              <p className="mt-4 text-neutral-700 leading-relaxed">
                Founded in 2020, we started with a simple mission: help businesses
                succeed in the digital age. Today, we've worked with over 100 companies
                across industries.
              </p>
            </div>
            <div>
              <img src="/about-image.jpg" alt="Team" className="rounded-2xl shadow-xl" />
            </div>
          </div>
        </div>
      </section>

      {/* Values */}
      <section className="py-24">
        <div className="max-w-7xl mx-auto px-8">
          <h2 className="text-4xl font-bold text-center mb-16">Our Values</h2>
          <div className="grid md:grid-cols-3 gap-12">
            {/* Value cards... */}
          </div>
        </div>
      </section>

      {/* Team */}
      <section className="py-24 bg-neutral-50">
        <div className="max-w-7xl mx-auto px-8">
          <h2 className="text-4xl font-bold text-center mb-16">Meet the Team</h2>
          <div className="grid md:grid-cols-4 gap-8">
            {/* Team member cards... */}
          </div>
        </div>
      </section>
    </>
  )
}
```

### Services Page
```tsx
export default function ServicesPage() {
  const services = [
    {
      name: 'Web Development',
      description: 'Custom websites and web applications built with modern technologies',
      features: ['React & Next.js', 'Responsive design', 'Performance optimization', 'SEO-friendly'],
      icon: Code
    },
    {
      name: 'Brand Strategy',
      description: 'Comprehensive brand development and positioning',
      features: ['Brand identity', 'Messaging', 'Visual systems', 'Guidelines'],
      icon: Palette
    },
    // More services...
  ]

  return (
    <>
      {/* Hero */}
      <section className="py-24 bg-gradient-to-br from-neutral-900 to-neutral-800 text-white">
        <div className="max-w-4xl mx-auto px-8 text-center">
          <h1 className="text-5xl font-bold">Our Services</h1>
          <p className="mt-6 text-xl opacity-90">
            End-to-end solutions to help your business thrive
          </p>
        </div>
      </section>

      {/* Services Grid */}
      <section className="py-24">
        <div className="max-w-7xl mx-auto px-8">
          <div className="space-y-24">
            {services.map((service, index) => (
              <div key={service.name} className="grid md:grid-cols-2 gap-16 items-center">
                <div className={index % 2 === 1 ? 'md:order-2' : ''}>
                  <div className="inline-flex items-center justify-center w-16 h-16 bg-primary-100 text-primary-600 rounded-xl mb-6">
                    <service.icon className="w-8 h-8" />
                  </div>
                  <h2 className="text-3xl font-bold text-neutral-900">{service.name}</h2>
                  <p className="mt-4 text-lg text-neutral-600">{service.description}</p>
                  <ul className="mt-6 space-y-3">
                    {service.features.map(feature => (
                      <li key={feature} className="flex items-center gap-3">
                        <Check className="w-5 h-5 text-primary-600" />
                        <span className="text-neutral-700">{feature}</span>
                      </li>
                    ))}
                  </ul>
                  <a href="/contact" className="mt-8 inline-block px-6 py-3 bg-primary-600 text-white rounded-lg font-semibold hover:bg-primary-700">
                    Learn More
                  </a>
                </div>
                <div className={index % 2 === 1 ? 'md:order-1' : ''}>
                  <img src={`/service-${index}.jpg`} alt={service.name} className="rounded-2xl shadow-xl" />
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-24 bg-primary-600 text-white">
        <div className="max-w-4xl mx-auto px-8 text-center">
          <h2 className="text-4xl font-bold">Ready to start your project?</h2>
          <p className="mt-4 text-xl opacity-90">Let's discuss how we can help</p>
          <a href="/contact" className="mt-8 inline-block px-8 py-4 bg-white text-primary-600 rounded-lg font-semibold text-lg hover:bg-neutral-50">
            Get in Touch
          </a>
        </div>
      </section>
    </>
  )
}
```

### Contact Page
```tsx
export default function ContactPage() {
  return (
    <>
      <section className="py-24">
        <div className="max-w-7xl mx-auto px-8">
          <div className="grid md:grid-cols-2 gap-16">
            {/* Contact Info */}
            <div>
              <h1 className="text-5xl font-bold text-neutral-900">Get in Touch</h1>
              <p className="mt-4 text-xl text-neutral-600">
                We'd love to hear from you. Send us a message and we'll respond as soon as possible.
              </p>

              <div className="mt-12 space-y-6">
                <div className="flex items-start gap-4">
                  <Mail className="w-6 h-6 text-primary-600 mt-1" />
                  <div>
                    <div className="font-semibold text-neutral-900">Email</div>
                    <a href="mailto:user@example.com" className="text-primary-600 hover:text-primary-700">
                      user@example.com
                    </a>
                  </div>
                </div>

                <div className="flex items-start gap-4">
                  <Phone className="w-6 h-6 text-primary-600 mt-1" />
                  <div>
                    <div className="font-semibold text-neutral-900">Phone</div>
                    <a href="tel:+15551234567" className="text-primary-600 hover:text-primary-700">
                      +1 (555) 123-4567
                    </a>
                  </div>
                </div>

                <div className="flex items-start gap-4">
                  <MapPin className="w-6 h-6 text-primary-600 mt-1" />
                  <div>
                    <div className="font-semibold text-neutral-900">Office</div>
                    <p className="text-neutral-600">
                      123 Market Street<br />
                      San Francisco, CA 94103
                    </p>
                  </div>
                </div>
              </div>
            </div>

            {/* Contact Form */}
            <div className="bg-neutral-50 rounded-2xl p-8">
              <form className="space-y-6">
                <div>
                  <label htmlFor="name" className="block text-sm font-medium text-neutral-700 mb-2">
                    Name
                  </label>
                  <input
                    type="text"
                    id="name"
                    className="w-full px-4 py-3 bg-white border border-neutral-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                  />
                </div>

                <div>
                  <label htmlFor="email" className="block text-sm font-medium text-neutral-700 mb-2">
                    Email
                  </label>
                  <input
                    type="email"
                    id="email"
                    className="w-full px-4 py-3 bg-white border border-neutral-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                  />
                </div>

                <div>
                  <label htmlFor="message" className="block text-sm font-medium text-neutral-700 mb-2">
                    Message
                  </label>
                  <textarea
                    id="message"
                    rows={6}
                    className="w-full px-4 py-3 bg-white border border-neutral-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                  />
                </div>

                <button
                  type="submit"
                  className="w-full px-6 py-4 bg-primary-600 text-white rounded-lg font-semibold text-lg hover:bg-primary-700 transition"
                >
                  Send Message
                </button>
              </form>
            </div>
          </div>
        </div>
      </section>
    </>
  )
}
```

## Design Consistency

### Typography Hierarchy
- **Page titles (H1)**: text-5xl font-bold
- **Section titles (H2)**: text-4xl font-bold
- **Subsection titles (H3)**: text-2xl font-semibold
- **Body text**: text-base leading-relaxed

### Spacing Rhythm
- **Section padding**: py-24 (desktop), py-16 (mobile)
- **Section spacing**: space-y-24 between major sections
- **Content max-width**: max-w-7xl (1280px)
- **Text max-width**: max-w-4xl (896px) for readability

### Color Usage
- **Primary CTA buttons**: bg-primary-600
- **Secondary buttons**: border-2 border-neutral-300
- **Links**: text-primary-600 hover:text-primary-700
- **Section backgrounds**: Alternate white/neutral-50

## Internal Linking Strategy

```tsx
// Homepage → Services (detailed)
<a href="/services">See all services →</a>

// Services → Work (proof)
<a href="/work">View case studies →</a>

// Work → Contact (conversion)
<a href="/contact">Start your project →</a>

// All pages → Contact (persistent CTA in footer or sticky)
```

## SEO Best Practices

- Unique page titles and meta descriptions
- Semantic HTML (header, main, section, article)
- Descriptive image alt text
- Internal linking between related pages
- Schema.org markup (Organization, LocalBusiness)
- Sitemap.xml and robots.txt

## Responsive Behavior

**Desktop (≥ 1024px):**
- Multi-column layouts (2-4 columns)
- Horizontal navigation
- Large hero imagery

**Tablet (640-1023px):**
- 2-column layouts
- Condensed navigation
- Medium imagery

**Mobile (< 640px):**
- Single column stack
- Hamburger menu
- Optimized images

## Anti-Patterns

❌ Inconsistent navigation across pages
❌ Different footer on each page
❌ No clear conversion path
❌ Poor internal linking
❌ Inconsistent visual style
❌ Missing contact information
❌ No mobile optimization
❌ Dead-end pages (no next action)
