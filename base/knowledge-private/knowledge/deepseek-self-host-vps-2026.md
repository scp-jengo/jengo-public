---
id: deepseek-self-host-vps-2026
domain: deepseek
---
# DeepSeek Self-Hosting op VPS — configuratieopties 2026

MIT-licentie. Weights beschikbaar op HuggingFace. Data verlaat jouw server niet.
Software: Ollama (simpel) of vLLM (productie, OpenAI-compatible API op poort 8000/11434).

## Tier 1 — Pragmatisch

- **GPU**: 1× RTX 4090 (24GB VRAM)
- **Model**: DeepSeek-R1-Distill-Qwen-14B (~9GB gekwantiseerd)
- **Provider**: RunPod Community ($0,34/uur) of Vast.ai ($0,29/uur)
- **Kosten**: ~$75–130/maand bij 8u/dag gebruik
- **Geschikt voor**: dagelijks gebruik, chat, lichte code-taken

```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama serve &
ollama pull deepseek-r1:14b
```

## Tier 2 — Comfortabel (aanbevolen voor a client project)

- **GPU**: 1× A100 40GB
- **Model**: DeepSeek-R1-Distill-Qwen-32B (~20GB gekwantiseerd)
- **Provider**: Vast.ai (~$1,20/uur) of RunPod Secure
- **Kosten**: ~$290/maand bij 8u/dag gebruik
- **Geschikt voor**: agent-werk, langere context, meerdere gebruikers, vLLM multi-user

```bash
pip install vllm>=0.8.0
python -m vllm.entrypoints.openai.api_server \
  --model deepseek-ai/DeepSeek-R1-Distill-Qwen-32B \
  --tensor-parallel-size 1 \
  --max-model-len 32768 \
  --port 8000
```

## Tier 3 — Frontier kwaliteit

- **GPU**: 4× A100 80GB (320GB totaal) of 2× H200
- **Model**: DeepSeek V4 Flash (~170GB, volledig model)
- **Kosten**: ~$10–15/uur, ~$2.400–3.600/maand bij 8u/dag
- **Geschikt voor**: frontier-kwaliteit + data-soevereiniteit op schaal

## Noten

- V4 Flash heeft 170-175GB VRAM nodig (158GB weights + KV cache overhead)
- V4 Pro = 862GB → GPU cluster vereist, niet praktisch voor kleine teams
- INT4 kwantisatie past V4 Flash op 4× RTX 4090 (96GB) maar met kwaliteitsverlies
- vLLM geeft OpenAI-compatible API → direct te gebruiken in bestaande tooling
- Break-even vs DeepSeek API pas bij miljarden tokens/dag — zelf hosten = soevereiniteit, niet kostenargument
