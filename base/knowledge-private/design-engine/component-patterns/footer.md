# Footer Pattern

## Core Structure

```tsx
<footer className="footer">
  <Container>
    <TopSection>
      <Brand />
      <NavigationColumns />
      <Newsletter />
    </TopSection>
    <Divider />
    <BottomSection>
      <Copyright />
      <SocialLinks />
      <LegalLinks />
    </BottomSection>
  </Container>
</footer>
```

## Visual Hierarchy Rules

### 1. Background
- **Color**: neutral-900 (dark) or neutral-50 (light)
- **Padding**: py-16 (top section), py-6 (bottom section)
- **Border**: Optional top border (neutral-200 on light, neutral-800 on dark)

### 2. Navigation Columns
- **Layout**: 4 columns on desktop, stack on mobile
- **Heading**: text-sm font-semibold uppercase tracking-wide
- **Links**: text-sm, text-neutral-600 (light) or text-neutral-400 (dark)
- **Gap**: gap-8 between columns, gap-3 between links

### 3. Copyright
- **Size**: text-sm
- **Color**: neutral-500
- **Format**: "© 2024 Company Name. All rights reserved."

### 4. Social Links
- **Size**: 24x24px icons
- **Gap**: gap-4
- **Hover**: opacity-80 or color shift

## Layout Variations

### Standard 4-Column Footer
```tsx
<footer className="bg-neutral-900 text-white">
  <div className="max-w-7xl mx-auto px-8 py-16">
    <div className="grid grid-cols-1 md:grid-cols-4 gap-12">
      {/* Brand Column */}
      <div>
        <div className="text-2xl font-bold">YourBrand</div>
        <p className="mt-4 text-sm text-neutral-400 leading-relaxed">
          Building the future of work, one tool at a time.
        </p>
        <div className="mt-6 flex gap-4">
          <a href="#" className="text-neutral-400 hover:text-white transition">
            <Twitter className="w-5 h-5" />
          </a>
          <a href="#" className="text-neutral-400 hover:text-white transition">
            <Github className="w-5 h-5" />
          </a>
          <a href="#" className="text-neutral-400 hover:text-white transition">
            <Linkedin className="w-5 h-5" />
          </a>
        </div>
      </div>

      {/* Product Column */}
      <div>
        <h3 className="text-sm font-semibold uppercase tracking-wide text-neutral-300">
          Product
        </h3>
        <ul className="mt-4 space-y-3">
          <li><a href="#" className="text-sm text-neutral-400 hover:text-white transition">Features</a></li>
          <li><a href="#" className="text-sm text-neutral-400 hover:text-white transition">Pricing</a></li>
          <li><a href="#" className="text-sm text-neutral-400 hover:text-white transition">Integrations</a></li>
          <li><a href="#" className="text-sm text-neutral-400 hover:text-white transition">Changelog</a></li>
          <li><a href="#" className="text-sm text-neutral-400 hover:text-white transition">Roadmap</a></li>
        </ul>
      </div>

      {/* Company Column */}
      <div>
        <h3 className="text-sm font-semibold uppercase tracking-wide text-neutral-300">
          Company
        </h3>
        <ul className="mt-4 space-y-3">
          <li><a href="#" className="text-sm text-neutral-400 hover:text-white transition">About</a></li>
          <li><a href="#" className="text-sm text-neutral-400 hover:text-white transition">Blog</a></li>
          <li><a href="#" className="text-sm text-neutral-400 hover:text-white transition">Careers</a></li>
          <li><a href="#" className="text-sm text-neutral-400 hover:text-white transition">Press</a></li>
          <li><a href="#" className="text-sm text-neutral-400 hover:text-white transition">Contact</a></li>
        </ul>
      </div>

      {/* Resources Column */}
      <div>
        <h3 className="text-sm font-semibold uppercase tracking-wide text-neutral-300">
          Resources
        </h3>
        <ul className="mt-4 space-y-3">
          <li><a href="#" className="text-sm text-neutral-400 hover:text-white transition">Documentation</a></li>
          <li><a href="#" className="text-sm text-neutral-400 hover:text-white transition">Help Center</a></li>
          <li><a href="#" className="text-sm text-neutral-400 hover:text-white transition">Community</a></li>
          <li><a href="#" className="text-sm text-neutral-400 hover:text-white transition">API Reference</a></li>
          <li><a href="#" className="text-sm text-neutral-400 hover:text-white transition">Status</a></li>
        </ul>
      </div>
    </div>

    {/* Bottom Section */}
    <div className="mt-16 pt-8 border-t border-neutral-800">
      <div className="flex flex-col md:flex-row justify-between items-center gap-4">
        <p className="text-sm text-neutral-500">
          © 2024 YourBrand, Inc. All rights reserved.
        </p>
        <div className="flex gap-6 text-sm text-neutral-500">
          <a href="#" className="hover:text-white transition">Privacy</a>
          <a href="#" className="hover:text-white transition">Terms</a>
          <a href="#" className="hover:text-white transition">Cookies</a>
        </div>
      </div>
    </div>
  </div>
</footer>
```

### Footer with Newsletter
```tsx
<footer className="bg-neutral-50 border-t border-neutral-200">
  <div className="max-w-7xl mx-auto px-8 py-16">
    {/* Newsletter Section */}
    <div className="mb-16 pb-16 border-b border-neutral-200">
      <div className="max-w-2xl mx-auto text-center">
        <h3 className="text-2xl font-bold text-neutral-900">
          Stay up to date
        </h3>
        <p className="mt-2 text-neutral-600">
          Get the latest updates, articles, and resources delivered to your inbox.
        </p>
        <form className="mt-6 flex gap-3 max-w-md mx-auto">
          <input
            type="email"
            placeholder="Enter your email"
            className="flex-1 px-4 py-3 rounded-lg border border-neutral-300 focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
          <button className="px-6 py-3 bg-primary-600 text-white rounded-lg font-semibold hover:bg-primary-700 transition">
            Subscribe
          </button>
        </form>
        <p className="mt-3 text-xs text-neutral-500">
          We care about your data. Read our <a href="#" className="underline">privacy policy</a>.
        </p>
      </div>
    </div>

    {/* Standard Footer Columns */}
    <div className="grid grid-cols-1 md:grid-cols-4 gap-12">
      {/* ... columns ... */}
    </div>
  </div>
</footer>
```

### Minimal Footer
```tsx
<footer className="bg-white border-t border-neutral-200">
  <div className="max-w-7xl mx-auto px-8 py-8">
    <div className="flex flex-col md:flex-row justify-between items-center gap-4">
      <div className="flex items-center gap-8">
        <div className="font-bold text-neutral-900">YourBrand</div>
        <nav className="flex gap-6 text-sm text-neutral-600">
          <a href="#" className="hover:text-neutral-900 transition">About</a>
          <a href="#" className="hover:text-neutral-900 transition">Blog</a>
          <a href="#" className="hover:text-neutral-900 transition">Careers</a>
          <a href="#" className="hover:text-neutral-900 transition">Contact</a>
        </nav>
      </div>
      <div className="flex items-center gap-6">
        <div className="flex gap-4">
          <a href="#" className="text-neutral-400 hover:text-neutral-900 transition">
            <Twitter className="w-5 h-5" />
          </a>
          <a href="#" className="text-neutral-400 hover:text-neutral-900 transition">
            <Github className="w-5 h-5" />
          </a>
        </div>
        <p className="text-sm text-neutral-500">© 2024 YourBrand</p>
      </div>
    </div>
  </div>
</footer>
```

### Footer with CTA
```tsx
<footer className="bg-neutral-900 text-white">
  {/* CTA Section */}
  <div className="bg-gradient-to-r from-primary-600 to-accent-600">
    <div className="max-w-4xl mx-auto px-8 py-16 text-center">
      <h2 className="text-4xl font-bold">Ready to get started?</h2>
      <p className="mt-4 text-xl opacity-90">
        Join thousands of teams already using our platform.
      </p>
      <button className="mt-8 px-8 py-4 bg-white text-primary-600 rounded-lg font-semibold text-lg shadow-xl hover:shadow-2xl hover:-translate-y-1 transition-all">
        Start Free Trial
      </button>
    </div>
  </div>

  {/* Standard Footer */}
  <div className="max-w-7xl mx-auto px-8 py-16">
    {/* ... columns ... */}
  </div>
</footer>
```

## Design Tokens

```json
{
  "spacing": {
    "sectionPadding": { "mobile": "48px", "desktop": "64px" },
    "columnGap": "48px",
    "linkGap": "12px",
    "bottomSectionPadding": "24px"
  },
  "typography": {
    "heading": { "size": "14px", "weight": 600, "transform": "uppercase", "letterSpacing": "0.05em" },
    "link": { "size": "14px", "weight": 400, "lineHeight": 1.5 },
    "copyright": { "size": "14px", "weight": 400 }
  },
  "colors": {
    "darkTheme": {
      "background": "neutral-900",
      "heading": "neutral-300",
      "link": "neutral-400",
      "linkHover": "white",
      "divider": "neutral-800"
    },
    "lightTheme": {
      "background": "neutral-50",
      "heading": "neutral-900",
      "link": "neutral-600",
      "linkHover": "neutral-900",
      "divider": "neutral-200"
    }
  }
}
```

## Accessibility

- Use `<footer>` semantic HTML element
- Navigation uses `<nav>` with `aria-label="Footer"`
- Link groups use proper heading hierarchy (h2/h3)
- Social links have `aria-label` (e.g., "Twitter", "LinkedIn")
- Newsletter form has associated `<label>` (can be visually hidden)
- Focus states visible on all interactive elements
- Color contrast meets WCAG AA (4.5:1 minimum)

## Anti-Patterns

❌ Too many columns (> 5 becomes cluttered)
❌ Unorganized links (group logically)
❌ Missing social links (users expect to find them)
❌ No newsletter signup (missed opportunity)
❌ Outdated copyright year (use current year dynamically)
❌ Dead links or placeholder text
❌ Inconsistent spacing between sections
❌ Poor mobile stacking (columns should stack gracefully)

## Column Organization Best Practices

**4-Column Structure:**
1. **Brand/About**: Logo, tagline, social links
2. **Product**: Features, pricing, integrations
3. **Company**: About, blog, careers, press
4. **Support**: Docs, help center, contact, status

**5-Column Structure:**
1. Brand
2. Product
3. Resources (docs, guides, tutorials)
4. Company
5. Legal (privacy, terms, cookies)

**3-Column Structure (Simpler Sites):**
1. Product
2. Company
3. Resources

## Newsletter Best Practices

- **Heading**: Clear value proposition ("Stay updated", "Get tips")
- **Description**: What they'll receive (frequency, content type)
- **Input**: Email only (don't ask for more)
- **Button**: Action-oriented ("Subscribe", "Join", "Get Updates")
- **Privacy**: Link to privacy policy
- **Validation**: Show success/error states
- **Double opt-in**: Best practice for quality list

## Legal Links

Always include:
- Privacy Policy
- Terms of Service
- Cookie Policy (if EU users)

Optional:
- Security
- Accessibility Statement
- Sitemap
- GDPR/CCPA compliance info

## Social Links Order

Standard order (most to least common):
1. Twitter/X
2. LinkedIn
3. Facebook
4. Instagram
5. YouTube
6. GitHub (for dev tools)
7. Discord/Slack (for communities)

## Responsive Behavior

**Desktop (≥ 1024px):**
- 4 columns, horizontal layout
- Social links in brand column
- Bottom section flex row

**Tablet (640-1023px):**
- 2 columns, wrap
- Social links below brand
- Bottom section flex row

**Mobile (< 640px):**
- Stack all columns
- Full-width newsletter
- Bottom section stack (center-aligned)
- Larger touch targets (44x44px minimum)

## Common Variations by Industry

**SaaS:**
- Product, Resources, Company, Support
- Newsletter prominent
- Social proof ("Trusted by...")

**E-commerce:**
- Shop, Help, Company, Account
- Payment icons
- Store locator link

**Agency:**
- Services, Work, About, Contact
- Awards/Recognition
- Office locations

**Blog/Media:**
- Categories, Popular Posts, About, Subscribe
- RSS feed link
- Archive link
