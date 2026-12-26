# IAM Mobile series (5623-5626): what a refinement pass finds before touching the spec (task 5626)

JengoWork board 44 (IAM). Four backlog tasks filed together on 2026-10-15 for "sign in from a ChatGPT-opened screen on the owner's Android phone by confirming in a linked IAM app". All four arrive pre-scored by the filer (value 8, intent_confidence 98, effort 5/8/8/5, urgency null), with identical Dutch "Aanleiding" paragraphs and zero comments. Task 5626 (Mobile 04: revoke a lost phone, recovery, acceptance pilot) was refined to `refined` the same day. Siblings 5623/5624/5625 will be dispatched next; this note saves them the same reading.

## Findings that held up against origin/develop (local clone was 26 behind)

- **"Device" is the wrong word in IAM code.** `Device`, `DevicesController` (`api/devices`), `DeviceAuthController` (`api/device-auth`) are building/IoT hardware (X.509 / HMAC device auth). `TrustedDevice` is a client-fingerprint risk-score input; ADR-0001 D3 says it "stays a risk-score input and is never read as trust". A phone installation needs its own name (not Device, not TrustedDevice, not BrowserRegistration).
- **Browser registrations do not exist yet.** `RefreshToken` has no family id; ADR-0001 D3 (branch `feat/5097-auth-00-trusted-device-authenticator`, docs/auth-00) plans `BrowserRegistration` + `RefreshToken.FamilyId` in 5102 (AUTH-01, status planned). The overview page is 5106 (AUTH-04b, planned). Both are HARD PREDECESSORS of any phone-revocation work, as are 5623-5625.
- **Existing recovery pieces:** MFA recovery codes (`RecoveryCode`, BCrypt, 8 per user, `MfaController`), passkeys (`PasskeyController` list/delete credentials), magic link. ADR-0001 D10 + AUTH-05 (5107) own the lost-device drill: two independent strong means, mail never the only route, recovery revokes sessions and never mints a grant. Mobile 04 must reuse that, not add a second TOTP-recovery.
- **Revocation mechanism is being rebuilt elsewhere:** 5568 (sessions list = real refresh tokens, refined), 5490 (SSO stamp, logout, prompt=login, refined), 5053 (prompt=none, testing). Phone revoke should ride those, no second session system.

## Process notes

- Predecessor chain alone is sequencing, not `needs input`: named as HARD PREDECESSORS + first Done-when checkbox, status `refined`.
- The Dutch original had to become English; the full acceptance matrix (about 15 scenarios) only fit under the 2485-char cap after four trim passes. Build the description at ~2400 from the start and measure with CRLF inflation (`\n` -> `\r\n`).
- A filer-set `intent_confidence` of 98 is not evidence for the refiner's score; scored 78 from this session's own doubts (what "associated sessions" means on revoke, which recovery method applies, Jengo Work as the pilot screen).
- PUT with description+value+effort+urgency+intent_confidence+risk did NOT auto-advance out of backlog (response status still `backlog`); the explicit status PUT was needed. Matches the 3054 note.
- Knowledge clone at `jengo-knowledge-private` is 584 ahead / 1103 behind origin; pushed from a sparse partial scratch clone (`--filter=blob:none --no-checkout`, non-cone sparse file list) because a full depth-1 checkout of the repo exceeds 2 minutes.
