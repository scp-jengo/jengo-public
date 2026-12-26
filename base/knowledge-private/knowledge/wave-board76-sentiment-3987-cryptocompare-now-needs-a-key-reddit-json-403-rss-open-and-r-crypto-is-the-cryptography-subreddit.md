# Wave (board 76) task 3987: the sentiment ticket's named sources were stale - CryptoCompare news needs a key now, Reddit .json is 403 but .rss is open, and /r/crypto is the cryptography subreddit

**Date:** 2026-09-24. **Task:** JengoWork 3987, backlog -> refined. Value 5 (seed 8), effort 8, intent 62.

## What the ticket said
"Fetch and analyze: crypto news (CryptoCompare/NewsAPI), Twitter/X crypto sentiment, Reddit /r/crypto. Extract bullish/bearish signals per symbol. Feed into signal aggregator. Cache with TTL." Two sentences, no source-of-truth, seeded value 8 / effort 8.

## What the code and the live sources actually were
- **Not a port.** wave-1.0 `useNewsAPI.ts` and `useSocialSentiment.ts` return hard-coded sample arrays (2 news items, 3 posts, fixed "trending topics") with a `TODO: replace with actual API calls`. Both read provider keys from `import.meta.env.VITE_*`, which Vite ships inside the browser bundle (a key-leak trap if anyone fills them in). The only real code is `useEnhancedNewsSentiment.ts`: a `text.includes(keyword)` lexicon plus a relevance check that does `text.includes('sol' | 'eth' | 'ada')`.
- **Probed from this host on 2026-09-24:** CryptoCompare `data/v2/news` -> 401 "API key required" (the API moved to CoinDesk Data). Reddit `/r/CryptoCurrency/new.json` -> 403 (old.reddit too), but `/r/CryptoCurrency/.rss` -> 200 Atom, 25 entries, no vote counts. Cointelegraph, CoinDesk and Decrypt RSS -> 200, 30/25/36 items spanning 35-59 hours. alternative.me Fear & Greed -> 200 keyless but market-wide only. The sixth quick Reddit call in a minute returned 429 (unauthenticated limit is tight), and the same feed answered 200 twenty seconds later.
- **`/r/crypto` is the cryptography subreddit.** Its feed subtitle: "Cryptography is the art of creating mathematical assurances..." and a pinned post "Crypto is not cryptocurrency". The ticket's source would have produced sentiment about RSA and hash functions. Verified from the feed, not from memory.
- **Coverage numbers (91 feed items):** whole-word matches BTC/Bitcoin 24, ETH 3, SOL 3, DOGE 2, XRP 1, ADA 1. So only BTC has a usable per-coin sample; anything else needs a minimum-sample rule (5) that returns `unavailable`, not a computed neutral.
- **Lexicon substring traps measured on real headlines:** `ban` hit "banks" in 5 headlines, `ath` hit "gathering", `risk` hit "risky"; `sol` matched 6 items vs 3 real Solana ones, and even whole-word "Sol" matched "GPT-6 Sol and Luna" (an AI model name). So: names case-insensitive, short tickers uppercase-only.

## Spec decisions (all in the description)
RSS + Reddit Atom as the keyless base; X optional behind a token with a 96 calls/day cap (per-coin queries would otherwise be unbounded cost); one fetch per feed per 10 min shared across all coins, stale up to 1 h; scorer is a pure function; vote joins 3986's blend (its "open source list") at default weight 0.10, 3988 re-weights later. Not needs-input: account creation (X, Reddit OAuth, CoinDesk key) is a human step that does not block merge because every source degrades to `unavailable`.

## Reusable pattern
1. **Probe every external source a ticket names, from the host that will call it, before speccing.** "Free API" claims in a two-line ticket go stale; the probe took under a minute and changed the source list, the auth story and the test plan.
2. **Count coverage before choosing a per-entity scorer.** A sample-size table over the real feed decided the minimum-item rule; without it the spec would have returned confident-looking scores for coins with one headline.
3. **Reddit: `.json` is blocked for server IPs, `.rss` is not; both rate-limit hard.** Cache per feed, not per symbol.

## Connections
[[wave-board76-economic-calendar-4030-source-is-news-not-calendar-substring-tagger-invented-schedule-and-nssm-env-wipe]] (same substring-tagger defect class, same NSSM env-wipe deploy trap for new keys), [[wave-board76-ai-signal-aggregator-3986-aiAnalysis-ts-only-in-wave10-no-live-route-is-session-gated-and-ict-has-no-direction]] (blend + open source list; hard predecessor), [[wave-board76-ml-prediction-4034-the-ml-is-five-hand-written-rule-sets-fold-two-into-signal-score]] (another "AI" feature that was hand-written rules).
