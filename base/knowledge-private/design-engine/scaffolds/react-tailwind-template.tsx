// React + TypeScript + Tailwind CSS Template
// This is the BASE SCAFFOLD for all beautiful UI generation

import React from 'react';
import { ArrowRight, Check, Star, Zap } from 'lucide-react';

// ============================================================================
// DESIGN TOKENS (matches design-system/*.json)
// ============================================================================

const tokens = {
  colors: {
    primary: {
      50: '#f0f9ff',
      100: '#e0f2fe',
      500: '#0ea5e9',
      600: '#0284c7',
      700: '#0369a1',
    },
    neutral: {
      50: '#fafafa',
      600: '#52525b',
      900: '#18181b',
    },
  },
  spacing: {
    section: 'py-24',
    container: 'max-w-7xl mx-auto px-8',
    cardPadding: 'p-8',
  },
  typography: {
    h1: 'text-6xl font-bold leading-tight',
    h2: 'text-4xl font-bold',
    h3: 'text-2xl font-semibold',
    body: 'text-base leading-relaxed text-neutral-600',
    bodyLarge: 'text-lg leading-relaxed text-neutral-600',
  },
  effects: {
    card: 'rounded-2xl shadow-md hover:shadow-lg transition',
    button: 'rounded-lg px-8 py-3 font-semibold transition hover:shadow-lg hover:-translate-y-1',
  },
};

// ============================================================================
// REUSABLE COMPONENTS
// ============================================================================

interface ButtonProps {
  variant?: 'primary' | 'secondary';
  children: React.ReactNode;
  onClick?: () => void;
}

const Button: React.FC<ButtonProps> = ({ variant = 'primary', children, onClick }) => {
  const baseClasses = 'rounded-lg px-8 py-3 font-semibold transition hover:shadow-lg hover:-translate-y-1';

  const variantClasses = {
    primary: 'bg-primary-600 text-white',
    secondary: 'border-2 border-neutral-300 text-neutral-900 hover:border-neutral-400',
  };

  return (
    <button className={`${baseClasses} ${variantClasses[variant]}`} onClick={onClick}>
      {children}
    </button>
  );
};

interface FeatureCardProps {
  icon: React.ReactNode;
  title: string;
  description: string;
}

const FeatureCard: React.FC<FeatureCardProps> = ({ icon, title, description }) => {
  return (
    <div>
      <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary-100">
        {icon}
      </div>
      <h3 className="mt-4 text-xl font-semibold text-neutral-900">{title}</h3>
      <p className="mt-2 text-base leading-relaxed text-neutral-600">{description}</p>
    </div>
  );
};

// ============================================================================
// MAIN PAGE COMPONENT
// ============================================================================

const BeautifulLandingPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-white">
      {/* Navigation */}
      <nav className="sticky top-0 z-50 bg-white/80 backdrop-blur-lg border-b border-neutral-200">
        <div className="max-w-7xl mx-auto px-8 py-4 flex items-center justify-between">
          <div className="text-2xl font-bold text-neutral-900">YourBrand</div>
          <div className="flex items-center gap-8">
            <a href="#features" className="text-neutral-600 hover:text-neutral-900 transition">
              Features
            </a>
            <a href="#pricing" className="text-neutral-600 hover:text-neutral-900 transition">
              Pricing
            </a>
            <Button variant="primary">Get Started</Button>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="relative min-h-screen flex items-center bg-gradient-to-br from-primary-600 to-purple-600 text-white">
        <div className="max-w-7xl mx-auto px-8 py-24">
          <div className="max-w-4xl">
            <h1 className="text-6xl font-bold leading-tight">
              Build Beautiful Products Faster
            </h1>
            <p className="mt-6 text-xl opacity-90 max-w-2xl">
              The modern platform for teams who want to ship faster without compromising on quality.
            </p>
            <div className="mt-10 flex gap-4">
              <button className="rounded-lg bg-white px-8 py-3 font-semibold text-primary-600 shadow-lg transition hover:shadow-xl hover:-translate-y-1">
                Start Free Trial
              </button>
              <button className="rounded-lg border-2 border-white px-8 py-3 font-semibold transition hover:bg-white/10">
                Watch Demo
              </button>
            </div>
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section id="features" className="py-24 bg-white">
        <div className="max-w-7xl mx-auto px-8">
          <div className="text-center">
            <p className="text-sm font-semibold uppercase tracking-wide text-primary-600">
              Features
            </p>
            <h2 className="mt-2 text-4xl font-bold text-neutral-900">
              Everything you need to succeed
            </h2>
            <p className="mt-4 text-lg text-neutral-600 max-w-2xl mx-auto">
              Powerful features designed for modern teams
            </p>
          </div>

          <div className="mt-16 grid gap-12 md:grid-cols-3">
            <FeatureCard
              icon={<Zap className="h-6 w-6 text-primary-600" />}
              title="Lightning Fast"
              description="Built for speed with optimized performance and instant loading."
            />
            <FeatureCard
              icon={<Star className="h-6 w-6 text-primary-600" />}
              title="Beautiful Design"
              description="Gorgeous UI that your users will love, crafted with attention to detail."
            />
            <FeatureCard
              icon={<Check className="h-6 w-6 text-primary-600" />}
              title="Easy to Use"
              description="Intuitive interface that anyone can master in minutes, not hours."
            />
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-24 bg-neutral-50">
        <div className="max-w-4xl mx-auto px-8 text-center">
          <h2 className="text-4xl font-bold text-neutral-900">
            Ready to get started?
          </h2>
          <p className="mt-4 text-lg text-neutral-600">
            Join thousands of teams already building better products
          </p>
          <div className="mt-10">
            <button className="rounded-lg bg-primary-600 px-10 py-4 text-lg font-semibold text-white shadow-lg transition hover:shadow-xl hover:-translate-y-1">
              Start Your Free Trial
              <ArrowRight className="ml-2 inline-block h-5 w-5" />
            </button>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-neutral-900 py-12 text-white">
        <div className="max-w-7xl mx-auto px-8">
          <div className="grid gap-8 md:grid-cols-4">
            <div>
              <div className="text-xl font-bold">YourBrand</div>
              <p className="mt-2 text-sm text-neutral-400">
                Building the future of productivity
              </p>
            </div>
            <div>
              <h4 className="font-semibold">Product</h4>
              <ul className="mt-4 space-y-2 text-sm text-neutral-400">
                <li><a href="#" className="hover:text-white transition">Features</a></li>
                <li><a href="#" className="hover:text-white transition">Pricing</a></li>
                <li><a href="#" className="hover:text-white transition">Security</a></li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold">Company</h4>
              <ul className="mt-4 space-y-2 text-sm text-neutral-400">
                <li><a href="#" className="hover:text-white transition">About</a></li>
                <li><a href="#" className="hover:text-white transition">Blog</a></li>
                <li><a href="#" className="hover:text-white transition">Careers</a></li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold">Legal</h4>
              <ul className="mt-4 space-y-2 text-sm text-neutral-400">
                <li><a href="#" className="hover:text-white transition">Privacy</a></li>
                <li><a href="#" className="hover:text-white transition">Terms</a></li>
              </ul>
            </div>
          </div>
          <div className="mt-12 border-t border-neutral-800 pt-8 text-center text-sm text-neutral-400">
            © 2024 YourBrand. All rights reserved.
          </div>
        </div>
      </footer>
    </div>
  );
};

export default BeautifulLandingPage;
