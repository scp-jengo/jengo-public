# OAuth dynamic registration: unbounded input and a spoofable display name (refined, 2026-10-19)

The scan overstated two points: the client table was already capped (oldest evicted) and redirect URIs were already
host-allowlisted. The real gap was no body or field length limit (a large default request size times many clients) and a
spoofable client display name on the consent page (HTML-encoded, so not XSS). Spec: body cap, field caps, show the redirect host.

Reuse: when a scan says "bound the table", grep for an existing cap first; the gap is often per-entry size, not entry count.
