---
id: blockchain-ai-ecosystem
domain: blockchain
---
# Blockchain AI Ecosystem — Competitive Landscape & Technical Findings

## Existing Players

### Phala Network
- **Most relevant** existing implementation of blockchain-governed TEE compute
- Apache 2.0 licence — forkable, commercial use allowed
- Tech: Rust (68%), TypeScript (31%), Substrate framework, Polkadot parachain
- TEE: Intel SGX (pRuntime component)
- ~6,400 commits, 51 releases — production-grade maturity
- **pRuntime**: TEE worker handling SGX execution, remote attestation, encrypted comms
  - Most reusable component — reference or fork candidate for TEE worker layer
  - Full Phala blockchain fork NOT recommended (too complex, Polkadot parachain overhead)
  - Better: use pRuntime as reference, governance on simpler chain (Polygon/Cheqd)
- Limitation: Intel SGX has smaller memory limits and known side-channel CVEs vs AMD SEV-SNP

### Bittensor (TAO)
- Decentralized AI network, miners run models, rewarded in TAO tokens
- No TEE, no encryption of prompts — trust-based not cryptographic
- Wrong fit for privacy-first use cases

### SingularityNET (AGIX)
- Decentralized AI marketplace by Ben Goertzel
- No privacy guarantees
- Wrong fit

### Super Protocol
- TEE-based confidential cloud for AI + blockchain governance
- Earlier stage than Phala

### Gensyn / io.net / Akash
- Decentralized GPU compute marketplaces
- No privacy/TEE layer by default

### Ritual / Modulus Labs
- Verifiable AI inference via ZK-proofs (different approach to TEE)
- Interesting alternative verification mechanism

## Academic Research

### LLM-Net (arxiv 2501.07288)
- Blockchain-governed decentralized network of specialized LLM providers
- Architecture: Requesters → Coordinators → Respondents → Validators
- Multi-agent debate (MAD) for quality assurance
- Reputation-based selection recorded on blockchain
- **Key gap**: No encryption, no TEE, trust-based not cryptographic
- Our system solves what LLM-Net does NOT: data unreadable to all parties including operator
- Useful citation: blockchain governance for LLMs is academically validated; our approach goes further on privacy

## Vast.ai Pricing (2026-04 reference)
- RTX 4090: ~€0.25–0.45/hr (~€180–330/month continuous)
- A100 40GB: ~€0.65–1.00/hr (~€470–720/month)
- A100 80GB: ~€0.90–1.30/hr (~€650–940/month) ← recommended for 100 users
- H100: ~€1.50–2.50/hr (~€1,080–1,800/month)
- EU nodes available (NL, DE, FR) — filter by location, not sovereign cloud
- 100 users on A100 80GB ≈ €8/user/month
- Model quality vs Claude Sonnet: 70B full precision ≈ 90-95% on most tasks

## User Capacity Reference (Ollama, single GPU)
| Hardware | Model | Concurrent users | Total team |
|---|---|---|---|
| CPU VPS | 7B Q4 | 1–2 | up to 10 |
| RTX 4090 | 14B Q4 | 5–8 | up to 50 |
| RTX 4090 | 32B Q4 | 2–4 | up to 25 |
| 2× RTX 4090 | 70B Q4 | 3–5 | up to 50 |
| A100 80GB | 70B full | 5–10 | up to 150 |
| 2× A100 | 70B × 2 | 10–20 | up to 300 |

Peak concurrency rule: ~10-15% of team active simultaneously at peak.

## When to Use What
- **Hosted (OpenAI/Anthropic)**: non-sensitive use, research, internal chat, fast/cheap
- **VPS self-hosted**: sensitive data, no cloud provider in loop, €200–940/mo
- **Own hardware**: long-term committed, physical control, no hypervisor, breakeven ~27-35 months vs VPS
- **Blockchain + TEE**: provable cryptographic privacy, regulated sectors, enterprise/government
