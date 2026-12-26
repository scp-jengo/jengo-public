# Dashboard Layout Pattern

## Overview

Dashboards are the core UI for SaaS applications - where users spend 80%+ of their time. Must be information-dense yet scannable, actionable yet not overwhelming.

## Core Structure

```tsx
<div className="dashboard">
  <Sidebar />
  <Main>
    <TopBar />
    <Content>
      <PageHeader />
      <Metrics />
      <MainContent />
    </Content>
  </Main>
</div>
```

## Layout Architecture

### Full Dashboard Template
```tsx
<div className="flex h-screen bg-neutral-50">
  {/* Sidebar - Fixed Left */}
  <aside className="w-64 bg-neutral-900 text-white flex flex-col">
    {/* Logo */}
    <div className="p-6 border-b border-neutral-800">
      <div className="text-xl font-bold">YourApp</div>
    </div>

    {/* Navigation */}
    <nav className="flex-1 p-4 space-y-1">
      <a href="#" className="flex items-center gap-3 px-4 py-3 rounded-lg bg-neutral-800 text-white">
        <Home className="w-5 h-5" />
        <span>Dashboard</span>
      </a>
      <a href="#" className="flex items-center gap-3 px-4 py-3 rounded-lg text-neutral-400 hover:bg-neutral-800 hover:text-white transition">
        <Users className="w-5 h-5" />
        <span>Customers</span>
      </a>
      <a href="#" className="flex items-center gap-3 px-4 py-3 rounded-lg text-neutral-400 hover:bg-neutral-800 hover:text-white transition">
        <BarChart className="w-5 h-5" />
        <span>Analytics</span>
      </a>
      <a href="#" className="flex items-center gap-3 px-4 py-3 rounded-lg text-neutral-400 hover:bg-neutral-800 hover:text-white transition">
        <Settings className="w-5 h-5" />
        <span>Settings</span>
      </a>
    </nav>

    {/* User Profile */}
    <div className="p-4 border-t border-neutral-800">
      <div className="flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-neutral-800 transition cursor-pointer">
        <img src="avatar.jpg" className="w-10 h-10 rounded-full" alt="User" />
        <div className="flex-1 min-w-0">
          <div className="font-medium truncate">John Doe</div>
          <div className="text-sm text-neutral-400 truncate">user@example.com</div>
        </div>
      </div>
    </div>
  </aside>

  {/* Main Content Area */}
  <div className="flex-1 flex flex-col overflow-hidden">
    {/* Top Bar */}
    <header className="h-16 bg-white border-b border-neutral-200 flex items-center justify-between px-8">
      <div className="flex items-center gap-4">
        <button className="lg:hidden p-2 text-neutral-700 hover:bg-neutral-100 rounded-lg">
          <Menu className="w-6 h-6" />
        </button>
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-neutral-400" />
          <input
            type="search"
            placeholder="Search..."
            className="pl-10 pr-4 py-2 w-96 bg-neutral-100 border-transparent rounded-lg focus:bg-white focus:ring-2 focus:ring-primary-500"
          />
        </div>
      </div>

      <div className="flex items-center gap-4">
        <button className="p-2 text-neutral-700 hover:bg-neutral-100 rounded-lg relative">
          <Bell className="w-6 h-6" />
          <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full" />
        </button>
        <button className="px-4 py-2 bg-primary-600 text-white rounded-lg font-semibold hover:bg-primary-700">
          New Project
        </button>
      </div>
    </header>

    {/* Page Content - Scrollable */}
    <main className="flex-1 overflow-y-auto p-8">
      {/* Page Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-neutral-900">Dashboard</h1>
        <p className="mt-2 text-neutral-600">Welcome back! Here's what's happening today.</p>
      </div>

      {/* Metrics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {/* Metric Card */}
        <div className="bg-white rounded-xl p-6 border border-neutral-200">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-medium text-neutral-600">Total Revenue</span>
            <TrendingUp className="w-5 h-5 text-green-600" />
          </div>
          <div className="text-3xl font-bold text-neutral-900">$45,231</div>
          <div className="mt-2 text-sm text-green-600">+12.5% from last month</div>
        </div>

        {/* More metric cards... */}
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Chart - Spans 2 columns */}
        <div className="lg:col-span-2 bg-white rounded-xl p-6 border border-neutral-200">
          <h2 className="text-lg font-semibold text-neutral-900 mb-4">Revenue Overview</h2>
          {/* Chart goes here */}
          <div className="h-64 bg-neutral-100 rounded-lg flex items-center justify-center text-neutral-500">
            Chart Component
          </div>
        </div>

        {/* Sidebar Widget */}
        <div className="bg-white rounded-xl p-6 border border-neutral-200">
          <h2 className="text-lg font-semibold text-neutral-900 mb-4">Recent Activity</h2>
          <div className="space-y-4">
            <div className="flex items-start gap-3">
              <div className="w-2 h-2 bg-primary-600 rounded-full mt-2" />
              <div className="flex-1 min-w-0">
                <p className="text-sm text-neutral-900">New user signed up</p>
                <p className="text-xs text-neutral-500 mt-1">2 minutes ago</p>
              </div>
            </div>
            {/* More activity items... */}
          </div>
        </div>
      </div>
    </main>
  </div>
</div>
```

## Component Patterns

### Metric Cards
```tsx
<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
  {metrics.map(metric => (
    <div key={metric.id} className="bg-white rounded-xl p-6 border border-neutral-200 hover:shadow-lg transition">
      <div className="flex items-center justify-between mb-2">
        <span className="text-sm font-medium text-neutral-600">{metric.label}</span>
        {metric.trend > 0 ? (
          <TrendingUp className="w-5 h-5 text-green-600" />
        ) : (
          <TrendingDown className="w-5 h-5 text-red-600" />
        )}
      </div>
      <div className="text-3xl font-bold text-neutral-900">{metric.value}</div>
      <div className={`mt-2 text-sm ${metric.trend > 0 ? 'text-green-600' : 'text-red-600'}`}>
        {metric.trend > 0 ? '+' : ''}{metric.trend}% from last month
      </div>
    </div>
  ))}
</div>
```

### Data Table
```tsx
<div className="bg-white rounded-xl border border-neutral-200 overflow-hidden">
  <div className="px-6 py-4 border-b border-neutral-200">
    <h2 className="text-lg font-semibold text-neutral-900">Recent Orders</h2>
  </div>

  <table className="w-full">
    <thead className="bg-neutral-50">
      <tr>
        <th className="px-6 py-3 text-left text-xs font-semibold text-neutral-600 uppercase tracking-wider">
          Order ID
        </th>
        <th className="px-6 py-3 text-left text-xs font-semibold text-neutral-600 uppercase tracking-wider">
          Customer
        </th>
        <th className="px-6 py-3 text-left text-xs font-semibold text-neutral-600 uppercase tracking-wider">
          Amount
        </th>
        <th className="px-6 py-3 text-left text-xs font-semibold text-neutral-600 uppercase tracking-wider">
          Status
        </th>
      </tr>
    </thead>
    <tbody className="divide-y divide-neutral-200">
      <tr className="hover:bg-neutral-50 transition">
        <td className="px-6 py-4 text-sm font-medium text-neutral-900">#12345</td>
        <td className="px-6 py-4 text-sm text-neutral-600">John Doe</td>
        <td className="px-6 py-4 text-sm text-neutral-900">$299.00</td>
        <td className="px-6 py-4">
          <span className="px-2 py-1 text-xs font-semibold bg-green-100 text-green-800 rounded-full">
            Completed
          </span>
        </td>
      </tr>
    </tbody>
  </table>

  <div className="px-6 py-4 border-t border-neutral-200 flex items-center justify-between">
    <div className="text-sm text-neutral-600">
      Showing 1 to 10 of 97 results
    </div>
    <div className="flex gap-2">
      <button className="px-3 py-2 border border-neutral-300 rounded-lg text-sm hover:bg-neutral-50">
        Previous
      </button>
      <button className="px-3 py-2 bg-primary-600 text-white rounded-lg text-sm">
        Next
      </button>
    </div>
  </div>
</div>
```

## Design Tokens

```json
{
  "sidebar": {
    "width": "256px",
    "background": "neutral-900",
    "itemHeight": "48px",
    "activeBackground": "neutral-800"
  },
  "topBar": {
    "height": "64px",
    "background": "white",
    "borderColor": "neutral-200"
  },
  "card": {
    "borderRadius": "12px",
    "padding": "24px",
    "shadow": "0 1px 3px 0 rgb(0 0 0 / 0.1)"
  },
  "metric": {
    "valueFontSize": "30px",
    "labelFontSize": "14px",
    "trendFontSize": "14px"
  }
}
```

## Responsive Behavior

**Desktop (≥ 1024px):**
- Sidebar visible (256px wide)
- 4-column metric grid
- 2-column main content
- Full data tables

**Tablet (640-1023px):**
- Sidebar collapses to icons only (64px) or hidden
- 2-column metric grid
- 1-column main content
- Scrollable tables

**Mobile (< 640px):**
- Sidebar hidden (hamburger menu)
- 1-column everything
- Cards full-width
- Tables stack or scroll horizontally

## Best Practices

1. **Information Hierarchy**: Most important metrics at top
2. **Scanability**: Use visual separators, white space
3. **Action Proximity**: Place actions near related content
4. **Empty States**: Helpful guidance when no data
5. **Loading States**: Skeleton screens for async data
6. **Real-time Updates**: Live data with subtle animations
7. **Filters**: Always visible, easy to clear
8. **Export**: Allow data export (CSV, PDF)

## Common Widgets

- **Metric Cards**: KPIs with trends
- **Line Charts**: Time series data
- **Bar Charts**: Comparisons
- **Pie Charts**: Proportions (use sparingly)
- **Data Tables**: Detailed records
- **Activity Feed**: Recent events
- **Quick Actions**: Common tasks
- **Notifications**: System alerts

## Accessibility

- Sidebar nav uses `<nav>` with `aria-label`
- Skip link to main content
- Keyboard shortcuts for common actions
- Focus management when opening modals
- Table headers use `<th>` with scope
- Charts have text alternatives

## Anti-Patterns

❌ Too many colors (causes confusion)
❌ Cluttered metrics (>6 at top level)
❌ Poor mobile experience
❌ No loading states (jarring)
❌ Hidden critical actions
❌ Inconsistent spacing
❌ Too many chart types
❌ No error handling
