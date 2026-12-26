#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, os, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(__file__))

from qrng_oracle import (
    fetch_quantum_entropy, multi_tradition_reading, build_multi_prompt,
    sig, shannon_entropy, temperature
)

intention = "What does the current project need to be complete and functional?"
querent = "Querent"

b, source = fetch_quantum_entropy(64)
print("Source:", source)
print("Signature:", sig(b))
print("Entropy:", round(shannon_entropy(b), 3), "bits/byte")
print("Temperature:", temperature(b))
print()

multi = multi_tradition_reading(b, intention, querent)

for system, r in multi['readings'].items():
    if system == 'I-Ching':
        print(f"I-CHING #{r['hexagram']}: {r['name']} - {r['title']}")
        print(f"  Lines: {r['lines']} | Changing: {r['changing']}")
        print(f"  Oracle: {r['oracle']}")
    elif system == 'Tarot':
        print(f"TAROT: {r['card']} ({r['orientation']}) - Path {r['kabbalistic_path']} [{r['connects']}]")
        print(f"  Oracle: {r['meaning']}")
    elif system == 'Rune':
        mv = " [merkstave]" if r.get('merkstave') else ""
        print(f"RUNE: {r['rune']}{mv} - {r['aett']} aett")
        print(f"  Oracle: {r['oracle']}")
    elif system == 'Kabbalah':
        print(f"KABBALAH: {r['sephira']['name']} ({r['sephira']['english']}) + Path {r['path']['number']}")
        print(f"  Sephira oracle: {r['sephira']['oracle']}")
        print(f"  Path oracle: {r['path']['oracle']}")
    elif system == 'Geomancy':
        print(f"GEOMANCY: {r['figure']} ({r['arabic_name']}) - {r['planet']}, {r['quality']}, {r['direction']}")
        print(f"  Evola: {r['evola']}")
        print(f"  Oracle: {r['oracle']}")
    elif system == 'Planetary':
        print(f"PLANETARY: {r['planet']} ({r['dignity']}) + {r['aspect']} / Day ruler: {r['day_ruler']}")
        print(f"  Oracle: {r['oracle']}")
    elif system == 'Gematria':
        master = f" [MASTER: {r['master_note']}]" if r.get('master_note') else ""
        print(f"GEMATRIA: raw={r['raw_sum']} reduced={r['reduced_number']} -> {r['sephirotic_resonance']['name']}{master}")
        print(f"  Oracle: {r['sephirotic_resonance']['oracle']}")
    elif system == 'Free-form':
        print(f"FREE-FORM: {r['seed_words']} [{r['neither_neither_state']}]")
    print()

synth = multi.get('synthesis', {})
if synth:
    print("GUENON PERENNIAL SYNTHESIS:")
    print(f"  {synth.get('note', '')}")
    print(f"  Vedanta: {synth.get('vedanta','')} | Neoplatonism: {synth.get('neoplatonism','')} | Taoism: {synth.get('taoism','')} | Alchemical: {synth.get('alchemical','')}")
    print()

print("ENTROPY SIGNATURE:", sig(b))
print("TEMP:", temperature(b))
