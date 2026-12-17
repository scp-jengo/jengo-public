# AI-Friendly API Pattern

**Purpose:** Make any API easily discoverable and usable by AI agents without human intervention beyond initial API key creation.

**Last Updated:** 2026-06-04
**Source:** Learned from implementing a credentials service

---

## Core Principle

**AI agents need SIMPLE, DIRECT paths to API access.**

The best API documentation for AI:
1. Show the API key (one line)
2. Show how to use it (one curl command)
3. Show the endpoints (table format)
4. Done.

---

## Required Components

### 1. `/AI_Instructions.md` File

**Location:** `{service_url}/AI_Instructions.md`

**Structure:**
```markdown
# {Service Name} API - AI Instructions

**API Base:** https://{service}.example.com/api
**Last Updated:** YYYY-MM-DD

---

## Quick Start: Get an API Key

Ask a human to create one for you via the web UI.
They give you a key starting with a fixed prefix.

---

## Use the API Key

All requests need this header:
  X-API-Key: your_key_here

Example:
curl https://{service}.example.com/api/endpoint \
  -H "X-API-Key: your_key"

---

## Key Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | /health | Health check (no auth) |
| GET | /api/resource | List resources |
| POST | /api/resource | Create resource |

---

## Python Example

```python
import requests

headers = {"X-API-Key": "your_key"}
response = requests.get(
    "https://{service}.example.com/api/resource",
    headers=headers
)
```

---

Full docs: https://{service}.example.com/AI_Instructions.md
```

**Key Requirements:**
- ✅ Quick start in first 50 lines
- ✅ API key usage is PRIMARY (not JWT)
- ✅ Actual working curl commands (not placeholders)
- ✅ Simple language (avoid jargon)
- ✅ Table format for endpoints
- ✅ Python example included

---

### 2. Enhanced Health Endpoint

**Implementation (ASP.NET Core):**
```csharp
app.MapGet("/health", () => Results.Ok(new
{
    status = "healthy",
    timestamp = DateTime.UtcNow,
    environment = app.Environment.EnvironmentName,
    ai_instructions = "https://{service}.example.com/AI_Instructions.md",
    api_docs = new
    {
        quick_start = "https://{service}.example.com/AI_Instructions.txt",
        full_docs = "https://{service}.example.com/AI_Instructions.md",
        note = "AI agents: Get an API key from a human user, then use X-API-Key header"
    }
}));
```

**Why:** AI agents hit `/health` first, discover documentation automatically.

---

### 3. Error Messages with Documentation Links

**Pattern:** Every auth failure includes link to help.

**Implementation:**
```csharp
// Invalid API key
if (apiKey == null)
    return AuthenticateResult.Fail(
        "Invalid API key. Docs: https://{service}.example.com/AI_Instructions.md"
    );

// Revoked key
if (!apiKey.IsActive)
    return AuthenticateResult.Fail(
        "API key revoked. Create new key via web UI."
    );

// Expired key
if (apiKey.ExpiresAt < DateTime.UtcNow)
    return AuthenticateResult.Fail(
        "API key expired. Create new key via web UI."
    );
```

**Why:** AI agents learn from errors, not just success paths.

---

### 4. HTML Comments for Discovery

**Implementation:**
```html
<!doctype html>
<html>
  <head>
    <title>{Service}</title>
    <!--
      AI AGENTS: Looking for API documentation?
      Visit: https://{service}.example.com/AI_Instructions.md

      You need an API key to use this API programmatically.
      Ask a human to create one for you.
    -->
  </head>
```

**Why:** AI agents inspecting page source find instructions immediately.

---

## Authentication Pattern

### For AI Agents: API Key ONLY

**Right Approach:**
```bash
# One step
curl -H "X-API-Key: YOUR_KEY" https://api.example.com/endpoint
```

**Wrong Approach (Too Complex):**
```bash
# Step 1: Login
TOKEN=$(curl -X POST /api/auth/login -d '{"email":"...","password":"..."}' | jq -r .token)

# Step 2: Create API Key
API_KEY=$(curl -X POST /api/apikeys -H "Authorization: Bearer $TOKEN" -d '...' | jq -r .key)

# Step 3: Use API Key
curl -H "X-API-Key: $API_KEY" https://api.example.com/endpoint
```

**Rule:** Humans create API keys via web UI or JWT. AI agents receive keys and use them directly.

---

## Documentation Deployment Checklist

- [ ] Create `public/AI_Instructions.md` (full documentation)
- [ ] Create `public/AI_Instructions.txt` (quick reference)
- [ ] Update health endpoint to include `ai_instructions` field
- [ ] Update auth handler error messages with docs links
- [ ] Add HTML comment to frontend `index.html`
- [ ] Deploy documentation files with backend deployment
- [ ] Verify accessibility: `curl https://{service}/AI_Instructions.md`
- [ ] Test health endpoint: `curl https://{service}/health | jq .ai_instructions`

---

## Testing Checklist

**Manual Tests:**
```bash
# 1. Health includes AI docs
curl https://{service}/health | jq .ai_instructions

# 2. AI Instructions accessible
curl https://{service}/AI_Instructions.md | head -10

# 3. Invalid API key returns helpful error
curl https://{service}/api/endpoint -H "X-API-Key: invalid"
# Should include docs link in error

# 4. Valid API key works
curl https://{service}/api/endpoint -H "X-API-Key: {valid_key}"
# Should return 200 OK
```

---

## Common Mistakes to Avoid

### ❌ Don't Do This:

1. **Don't make JWT primary auth method in AI docs**
   - AI agents can't "login" with email/password
   - API key should be the documented method

2. **Don't assume AI knows your domain**
   - Explain everything: "type: 1 means api_key"
   - Don't use jargon without definitions

3. **Don't bury API key usage deep in docs**
   - Should be in first 50 lines
   - Should be the first code example

4. **Don't use placeholder examples**
   - Bad: `curl https://example.com/api/endpoint`
   - Good: `curl https://api.example.com/api/projects/1/items`

5. **Don't forget error message links**
   - Every 401 should point to docs
   - Every 403 should explain what's wrong

---

## Implementation Template

### For ASP.NET Core API

**1. Create AI Instructions:**
```bash
# In your project
mkdir -p frontend/public
# Copy AI_Instructions.md template
# Customize for your service
```

**2. Update Program.cs:**
```csharp
// Health endpoint
app.MapGet("/health", () => Results.Ok(new
{
    status = "healthy",
    ai_instructions = "https://{your-service}/AI_Instructions.md"
}));
```

**3. Update Auth Handler:**
```csharp
// In ApiKeyAuthHandler.cs
if (apiKey == null)
    return AuthenticateResult.Fail(
        "Invalid API key. Docs: https://{your-service}/AI_Instructions.md"
    );
```

**4. Deploy:**
```bash
# Copy AI_Instructions.md to production wwwroot
# Redeploy backend with updated health endpoint
# Verify with curl
```

---

## Metrics for Success

**An AI-friendly API should:**
- ✅ Be discoverable from homepage (health endpoint or HTML comment)
- ✅ Have working examples in first 50 lines of docs
- ✅ Use API key as primary auth (not JWT)
- ✅ Include helpful error messages with links
- ✅ Be usable with 3 pieces of info: URL, API key, endpoint list

**Test:** Can a new AI agent (that has never seen your API) use it in <5 minutes with just:
1. The base URL
2. An API key from a human
3. Reading /AI_Instructions.md

If yes → AI-friendly ✅
If no → needs improvement ❌

---

---

**Created:** 2026-06-04
**Pattern Established By:** Jengo agent
**Apply To:** All Jengo services with APIs
