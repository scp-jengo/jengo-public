# a client-ride 5370 - Food/Shopping delivery umbrella: needs its own order model, and the build-order decision belongs on the umbrella

Task 5370 (JengoWork board 42, Maa Ride), refined 2026-10-12, moved to `needs input` with a Decision proposal (A errands first / B partner-restaurant Food first / C both catalogues). Value 34, effort 55, urgency 8, risk 45, intent_confidence 55.

## Findings from the code (origin/develop)

- **`develop` is ahead of `master`, and `origin/HEAD` points at `master`.** On 2026-10-12 `master` was an ancestor of `develop` (develop 13:12, master 10-10). Read and branch from `origin/develop`; the 5237 note that says "origin/master" is already one step stale. The local checkout is older still and has a dirty `pnpm-lock.yaml`, so use `git show origin/develop:<path>` instead of the working tree.
- **Everything money- and dispatch-related is keyed to `Ride`.** `Payment.rideId` is unique, `CommissionCharge.rideId` is unique, `matchingService.loadCandidates(category: VehicleCategory)` and `rankDrivers` take a ride category, the fare engine is pickup-to-destination. A delivery order therefore needs its own model (plus a way to reuse payment, commission and matching), not a flag on `Ride`. Reusing `Ride` would put delivery into every ride query, state transition and report.
- **Supply side already half-seeded:** `narokPlaces.ts` has ~15 RESTAURANT, 6 FAST_FOOD, 5 SUPERMARKET, 3 SHOP, 9 MARKET entries (coordinates, no menus). Those are candidate vendors, not a catalogue.
- **Commission is 10% (PLATFORM.defaultCommissionRate)**, collected through the daily settlement. For delivery the proposal is commission on the delivery fee only, never on the goods value, otherwise a 10% cut of someone else's groceries gets mixed into the driver wallet and the M-Pesa settlement.
- Soft predecessors: perf 5296/5297/5301 rewrite live location and matching; 5237 account deletion must cover any new table holding addresses or phones.

## Process notes

- The two child tasks (5371 Food, 5372 Shopping) say "Parent: #5370" only in their text. `parent_id` is null on all three and `children` is empty on 5370, so the umbrella description says they are "not yet linked". Check `parent_id` instead of trusting "See sub-tasks" in a description.
- Both children listed their open questions as "to be confirmed with the client". The cross-cutting choice (which service first, driver pool, commission base, timing) was asked once on the umbrella with a recommendation, so one letter unblocks both children instead of two bare questions.
- PUT order (same as 5237): title + description + intent_confidence + risk (no value/effort) -> Decision proposal comment -> status `needs input` -> value/effort/urgency -> re-GET. Status stayed `needs input`; no auto-advance.
- Redact remote URLs when listing remotes (`git remote get-url origin | sed 's#//[^@]*@#//***@#'`).

Related: [[a client-ride-5237-account-deletion-refined-anonymise-in-place-fk-restrict-pii-in-ledger-rows]], [[a client-ride-5301-matching-loads-whole-fleet-per-offer-not-interval-scan-index-unused]], [[a client-ride-5297-live-location-store-refined-fare-reads-gps-trail-trip-share-and-matching-read-db-position]].
