# Starter

Template repository for new Jengo projects. Batteries included:

- **Frontend**: React 19 + Vite 8 + TypeScript
- **Backend**: .NET 9 Web API + SQLite (EnsureCreated, no EF migrations)
- **Auth**: any OpenID Connect provider (IAM) with cookie session + dev-bypass
- **Dev DX**: Vite proxy `/api` to `localhost:5000`; `Auth:DevUser` bypass skips OIDC in Development
- **Docker**: `docker-compose up` for a fully containerised local stack
- **CI**: GitHub Actions — build + typecheck on every push/PR

## Quick start (local, no Docker)

### 1. Backend

```bash
cd backend
dotnet run
# Listens on http://localhost:5000
# In Development mode Auth:DevUser bypasses OIDC — you are signed in automatically.
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
# Opens http://localhost:5173
# /api/* is proxied to localhost:5000 automatically.
```

Open http://localhost:5173. You should see the signed-in shell immediately (dev bypass is active).

## Quick start (Docker)

```bash
docker-compose up --build
# Frontend: http://localhost:5173
# Backend:  http://localhost:5000
```

## Production auth setup

1. Register the app in your IAM / OIDC provider (e.g. `https://iam.example.com`):
   - Client ID: choose a name (e.g. `myapp`)
   - Redirect URI: `https://yourdomain.com/signin-oidc`
   - Grant type: Authorization Code + PKCE
2. Create `backend/appsettings.Local.json` (gitignored):

```json
{
  "Auth": {
    "ClientId": "myapp",
    "ClientSecret": "your-secret"
  }
}
```

3. Deploy — `Auth:DevUser` is only honoured when `ASPNETCORE_ENVIRONMENT=Development`.

## Adding features

- **New API endpoints**: add controllers in `backend/Controllers/`
- **New DB tables**: add entities to `backend/Models/`, `DbSet<>` to `AppDbContext`, and a self-heal `ALTER TABLE` in `Program.cs` (EnsureCreated handles the initial schema; ALTER TABLE guards handle columns added after first deploy)
- **New frontend pages**: add components in `frontend/src/` and wire them into `App.tsx`

## CI

GitHub Actions runs on push to `main`/`develop` and on pull requests:

- `backend`: `dotnet build` + `dotnet test`
- `frontend`: `tsc --noEmit` (typecheck) + `vite build`
