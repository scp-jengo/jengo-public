---
title: Google Meet add-on vs Meet Media API vs bot vs extension - desk-research facts for Jengo Meet (task 6199)
date: 2026-10-21
task: JengoWork task 6199 (board 6, Jengo Meet), source meeting N3KMX1
tags: [jengo-meet, google-meet, meet-media-api, meet-add-ons, read-ai, recall-ai, casa, research-memo]
---

## What was asked

the owner (meeting N3KMX1, 2026-10-21): a native Google Meet add-on for Jengo Meet "would make the experience way easier", "but I heard that it costs", and "I don't know how Read AI is doing it". Task 6199 is a research memo, not a build. This doc holds the desk facts gathered while refining it, so the memo writer does not start from zero. Everything here was read from docs on 2026-10-21 and NOT tested hands-on: verify before quoting.

## Core claims (with the page they came from)

- **Add-on SDK = UI only.** Surfaces are the side panel and the main stage (a separate page that must call `createAddonSession`), plus Co-Doing / Co-Watching for shared activities. The overview page documents no API for call audio, video or transcript (developers.google.com/workspace/meet/add-ons/guides/overview).
- **Marketplace rejects bot-dependent add-ons.** A developer forum post quotes the rejection: an add-on "must not provide functionality to invite a bot or rely on the presence of a bot in the meeting" (discuss.google.dev, thread 385365, no answer posted).
- **Publishing.** Private = own Workspace org only, no Google review. Public = Google review. The visibility choice cannot be changed after saving. Public + Google APIs = OAuth consent-screen verification (developers.google.com/workspace/meet/add-ons/guides/publish). No Listing Fee amount was found anywhere; Marketplace developer terms only say a "Listing Fee" exists. Treat as UNKNOWN.
- **Meet Media API is the only route to live call audio without a bot.** Real-time audio, video and participant data. Status line on Google's pages: "Developer Preview: The Google Meet Media API is no longer accepting new signups." All media scopes are "restricted"; storing or transmitting that data requires a security assessment. Consent dialog goes to host / co-host / same-org participants and anyone can stop the stream. Cap on virtual audio streams (number not stated). No pricing on the pages read (developers.google.com/workspace/meet/media-api/guides/overview and /get-started).
- **Security assessment cost.** Secondary sources: third-party assessor, about $500-$4,500 (Google's own range), 2-3 weeks (Tier 2) to 4-6 weeks (Tier 3), renews yearly. Vendor-comparison blogs are stale-prone: get a fresh quote.
- **Read AI.** Its own post (2026-03-26) says the botless Meet integration is "first in the world" on the Meet Media API, free for all customers, consent notice before recording. It also ships a Chrome extension for ad-hoc meeting detection. The post does not say how it obtained Media API access given the closed sign-ups (read.ai/post/read-ai-introduces-a-botless-integration-with-google-meet).
- **Meet REST API is GA** (Feb 2024) and returns recordings, transcripts and Gemini smart notes from the organiser's Drive after the call; transcript entries stay available 30 days. Post-call only, only when the organiser used Meet's own transcription. One secondary source claims quota fees "from late 2026": NOT found in Google docs, unverified.

## Implications for Jengo

- An add-on alone cannot be the capture mechanism; it could only be a UI wrapper (launch / status / consent) around capture done elsewhere. That makes it a poor first step compared with the extension already specced in task 5592 (see `jengo-live-meeting-5592-chrome-extension-must-be-a-launcher-recorder-consent-and-ws-join-live-in-the-web-page-api-keys-cannot-upload.md`).
- The bot route was already compared in `meeting-agent-board6-recallai-vs-live-meeting-fork-869task403.md` (no Recall.ai vault credential as of 2026-08-13; stale experiment repo). A visible bot also conflicts with the Marketplace rule above if combined with an add-on.
- The botless Media API route is the real Read AI-style answer but is gated by Developer Preview enrollment that may be impossible for new projects. Whether Jengo's Google Cloud project is already enrolled is a human check (the owner's Cloud console), not something an agent can see.

## Actionable takeaways

1. Memo writer: confirm each claim against the live page, record the check date, mark anything untestable as "needs hands-on".
2. Ask the owner (via the memo's one-letter question) whether an internal-only add-on is enough or a public Marketplace listing for clients is wanted: it decides whether OAuth verification and the security assessment apply at all.
3. Do not spend build effort on the add-on before the Media API access question is answered.

## Connections

- Task 5592 extension spec (refined), task 403 bot-vs-extension (someday), `jengo-live-meeting-host-gated-transcript-and-no-participant-audio-869task404.md` (why call audio is the hard part).
