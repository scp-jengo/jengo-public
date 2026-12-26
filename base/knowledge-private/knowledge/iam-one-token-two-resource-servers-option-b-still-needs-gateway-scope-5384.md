# One IAM token for two resource servers (gateway + Lango): the "Lango-only" option still needs an IAM release (task 5384)

Task 5384 (JengoWork board 78, Jengo Assistant Gateway), backlog dispatch 2026-10-12. Follow-up of 5196, which found by reading that
no IAM token passes both the Assistant Gateway and Lango's MCP gateway. Refined and parked at `needs input` with an A/B proposal.

## Verified facts (2026-10-12)

- Gateway: `AuthSetup.cs` JwtBearer `Audience = Iam:Audience ?? "jengo-assistant-gateway"`; Authority = the IAM host.
  Device tokens use issuer = audience = `jengo-assistant-gateway` too, but the Smart scheme routes by issuer, so there is no clash.
- Lango: `JwtTokenValidator` builds `audiences = Trust.RequiredAudiences` if non-empty, else `[Oidc.ClientId]`. The live identity-provider row
  for IAM has RequiredAudiences `[]` and RequiredIssuer null (falls back to the authority, which equals the live discovery issuer).
- IAM (`origin/develop`): `SeedScopesAsync` maps openid/profile/email/roles/tenants to `iam_api`, `taskmanager_api` and `jengo_mcp` to
  themselves; `AuthorizationController` calls `SetResources(ListResourcesAsync(scopes))` on code, refresh and client_credentials, so
  `aud` is exactly the union of the mapped resources. Live discovery `scopes_supported` = openid, offline_access, profile, email, roles,
  tenants, taskmanager_api, jengo_mcp. So an ordinary token today carries `iam_api` (never `lango`, never the gateway).
- Scopes are created only by the startup seeder (`IOpenIddictScopeManager` is used in the seeder and the authorization controller, no admin
  API for scopes). Seeded clients are create-if-missing; changing a live client goes through `OAuthClientsController` (SuperAdmin/SystemAdmin).
  Live IAM was at c82aede (task 5180), 23 commits behind develop at this date.

## The non-obvious part

The ticket frames option 2 (Lango `RequiredAudiences = [lango, jengo-assistant-gateway]`) as "one change on the live Lango". It is not enough
on its own: the gateway side still needs a token with `aud = jengo-assistant-gateway`, and IAM cannot mint that without a new scope. So both
options need the same IAM release; option 2 only saves the second scope and costs a live Lango config change. Also: a token that carries BOTH
audiences (option 1) opens Lango's whole API as that person just like option 2 does; what option 1 buys is that single-scope tokens stay confined.

## Pattern

When a ticket offers two fixes for an audience mismatch, check for each side which system can actually mint the audience the other side
demands. A validator-side allow-list change does nothing if the issuer cannot produce the audience at all.

Related: iam-access-token-audience-design-4099-scope-mapped-resources-recommendation.md,
assistant-gateway-5196-lango-mcp-deployed-but-disabled-agi-key-mint-human-lifted.md (the "audience gap found" update),
gateway-device-token-is-bearer-jwt-forwarded-to-lango-and-shared-cache-key-5195.md.
