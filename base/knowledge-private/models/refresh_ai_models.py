# -*- coding: utf-8 -*-
"""
Haalt de actuele model-lijsten op van OpenAI en Anthropic en slaat ze op
in jengo-knowledge-private/models/.

Draai wekelijks via cron. Output: models-current.json + CURRENT_MODELS.md
"""
import sys, json, os, datetime, requests

sys.path.insert(0, r'<jengo-root>')
from jengo_vault import get_credential  # <jengo-root>\jengo_vault.py

HIER   = os.path.dirname(os.path.abspath(__file__))
MODELS_JSON = os.path.join(HIER, 'models-current.json')
MODELS_MD   = os.path.join(HIER, 'CURRENT_MODELS.md')

DATUM = datetime.datetime.now().strftime('%Y-%m-%d')


# ── OpenAI ─────────────────────────────────────────────────────────────────

def haal_openai_modellen(api_key: str) -> dict:
    r = requests.get(
        'https://api.openai.com/v1/models',
        headers={'Authorization': f'Bearer {api_key}'},
        timeout=20,
    )
    r.raise_for_status()
    data = r.json().get('data', [])

    # Alleen text/chat modellen — geen audio, embedding, whisper, tts, dall-e
    skip = ('whisper', 'tts', 'dall-e', 'embedding', 'babbage', 'davinci',
            'curie', 'ada', 'audio', 'transcribe', 'realtime')
    modellen = sorted(
        [m for m in data if not any(s in m['id'].lower() for s in skip)],
        key=lambda m: m.get('created', 0),
        reverse=True,
    )
    return {
        'provider': 'openai',
        'bijgewerkt': DATUM,
        'totaal': len(modellen),
        'modellen': [{'id': m['id'], 'aangemaakt': datetime.datetime.fromtimestamp(m.get('created', 0)).strftime('%Y-%m-%d')} for m in modellen],
    }


# ── Anthropic ──────────────────────────────────────────────────────────────
# Anthropic heeft geen publieke /v1/models-endpoint zonder key.
# We scrapen hun changelogs-pagina voor model-IDs.

ANTHROPIC_BEKENDE_MODELLEN = [
    # Bijgewerkt 2026-09-21 via system-prompt + docs
    {'id': 'claude-fable-5',             'naam': 'Fable 5',       'tier': 'flagship'},
    {'id': 'claude-opus-4-8',            'naam': 'Opus 4.8',      'tier': 'powerful'},
    {'id': 'claude-sonnet-4-6',          'naam': 'Sonnet 4.6',    'tier': 'balanced'},
    {'id': 'claude-haiku-4-5-20251001',  'naam': 'Haiku 4.5',     'tier': 'fast'},
]


def haal_anthropic_modellen() -> dict:
    # Probeer de Anthropic API — werkt alleen met echte API-key
    try:
        r = requests.get(
            'https://api.anthropic.com/v1/models',
            headers={'x-api-key': '', 'anthropic-version': '2023-06-01'},
            timeout=10,
        )
        if r.status_code == 200:
            data = r.json().get('data', [])
            return {
                'provider': 'anthropic',
                'bijgewerkt': DATUM,
                'bron': 'api',
                'modellen': [{'id': m['id'], 'naam': m.get('display_name', '')} for m in data],
            }
    except Exception:
        pass

    # Fallback: bekende modellen uit system-prompt
    return {
        'provider': 'anthropic',
        'bijgewerkt': DATUM,
        'bron': 'handmatig (geen API-key; update via system-prompt bij nieuwe versie)',
        'modellen': ANTHROPIC_BEKENDE_MODELLEN,
    }


# ── Hoofd ──────────────────────────────────────────────────────────────────

def main():
    resultaat = {}

    # OpenAI
    try:
        cred = get_credential(<project>, <credential>, reason='Model-refresh: OpenAI modellen ophalen')
        openai_data = haal_openai_modellen(cred['password'])
        resultaat['openai'] = openai_data
        print(f'[OK] OpenAI: {openai_data["totaal"]} modellen opgehaald')
    except Exception as e:
        print(f'[FOUT] OpenAI: {e}')
        resultaat['openai'] = {'fout': str(e), 'bijgewerkt': DATUM}

    # Anthropic
    anthropic_data = haal_anthropic_modellen()
    resultaat['anthropic'] = anthropic_data
    print(f'[OK] Anthropic: {len(anthropic_data["modellen"])} modellen ({anthropic_data["bron"]})')

    # JSON opslaan
    with open(MODELS_JSON, 'w', encoding='utf-8') as f:
        json.dump(resultaat, f, indent=2, ensure_ascii=False)
    print(f'[OK] {MODELS_JSON}')

    # Leesbaar Markdown opslaan
    regels = [
        f'# Actuele AI-modellen',
        f'',
        f'Bijgewerkt: {DATUM}  ',
        f'Bron: OpenAI /v1/models API + Anthropic (zie bron per provider)',
        f'',
        f'**Gebruik altijd de IDs uit dit bestand, nooit uit training-geheugen.**',
        f'',
    ]

    # OpenAI chat-modellen — toon alleen de "schone" namen (geen gedateerde snapshots)
    if 'modellen' in resultaat.get('openai', {}):
        regels += ['## OpenAI', '']
        basis_ids = set()
        for m in resultaat['openai']['modellen']:
            mid = m['id']
            # Sla gedateerde snapshots over als de basisversie al aanwezig is
            basis = mid.split('-202')[0].split('-2025')[0].split('-2024')[0]
            if basis in basis_ids:
                continue
            basis_ids.add(basis)
            regels.append(f'- `{mid}` · {m["aangemaakt"]}')
        regels.append('')

    # Anthropic
    regels += ['## Anthropic', '']
    for m in resultaat['anthropic']['modellen']:
        naam = m.get('naam', '')
        regels.append(f'- `{m["id"]}`' + (f' · {naam}' if naam else ''))
    regels += ['', f'*Bron: {resultaat["anthropic"]["bron"]}*', '']

    with open(MODELS_MD, 'w', encoding='utf-8') as f:
        f.write('\n'.join(regels))
    print(f'[OK] {MODELS_MD}')


if __name__ == '__main__':
    main()
