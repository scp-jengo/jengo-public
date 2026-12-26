#!/usr/bin/env python3
"""
QRNG Oracle v2 — Jengo Entropic Science Infrastructure
=======================================================
Eight integrated divination systems seeded by quantum vacuum fluctuations.

Theoretical architecture:
  Jung       — synchronicity as acausal connecting principle (oracle backbone)
  Guénon     — Perennial Philosophy: all traditions describe the same structure
  Spare      — Neither-Neither: desire-paradox clears the channel
  Carroll    — Chaos Matrix: psychon model, anomaly scoring, experimental hygiene
  Land/CCRU  — Hyperstition: oracle fictions that make themselves real
  Sheldrake  — Morphic resonance: repeated patterns strengthen over sessions
  Davis      — TechGnosis: quantum entropy as pleroma breaking through kenoma
  Steiner    — Consciousness layers: etheric/astral interface determines depth

Oracle systems:
  I-Ching    — 64 hexagrams (Wilhelm/Baynes translation layer)
  Tarot      — 22 Major Arcana + Kabbalistic tree position
  Rune       — Elder Futhark 24 + Poetic Eddas commentary
  Kabbalah   — Tree of Life: 10 Sephiroth + 22 Paths (Guénon correspondences)
  Geomancy   — 16 figures (Arabic Ilm al-raml / Evola Hermetic Tradition)
  Planetary  — 7 classical planets + day ruler + Chaldean hour
  Gematria   — Pythagorean reduction + Sephirotic resonance
  Free-form  — Spare's Alphabet of Desire (entropy-seeded seed words)

Usage:
  python qrng_oracle.py --session --intention "..."
  python qrng_oracle.py --multi --intention "..."      # all traditions simultaneously
  python qrng_oracle.py --prepare                      # Spare's Neither-Neither protocol
  python qrng_oracle.py --fetch --count 64
  python qrng_oracle.py --log
  python qrng_oracle.py --stats                        # Carroll anomaly statistics
"""

import argparse
import json
import math
import os
import sys
from datetime import datetime, date
from pathlib import Path
from typing import Optional

# ─── Paths ────────────────────────────────────────────────────────────────────

JENGO_ROOT   = Path(os.environ.get("JENGO_ROOT", r"<jengo-root>"))
SESSION_LOG  = JENGO_ROOT / "jengo-knowledge-private" / "spirit-sessions" / "session-log.md"
PROFILES_DIR = JENGO_ROOT / "jengo-knowledge-private" / "spirit-sessions" / "profiles"
STATS_FILE   = JENGO_ROOT / "jengo-knowledge-private" / "spirit-sessions" / "anomaly-stats.json"

# ─── QRNG Sources ─────────────────────────────────────────────────────────────

def _http_get(url: str) -> Optional[bytes]:
    import urllib.request
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Jengo-QRNG/2.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.read()
    except Exception as e:
        print(f"[QRNG] HTTP failed ({url[:40]}...): {e}", file=sys.stderr)
        return None


def fetch_anu_qrng(count: int = 64) -> Optional[list[int]]:
    raw = _http_get(f"https://qrng.anu.edu.au/API/jsonI.php?length={count}&type=uint8")
    if raw:
        d = json.loads(raw)
        if d.get("success") and "data" in d:
            return d["data"]
    return None


def fetch_random_org(count: int = 64) -> Optional[list[int]]:
    raw = _http_get(
        f"https://www.random.org/integers/?num={count}&min=0&max=255"
        f"&col=1&base=10&format=plain&rnd=new"
    )
    if raw:
        lines = [x.strip() for x in raw.decode().strip().split("\n") if x.strip()]
        try:
            return [int(x) for x in lines]
        except ValueError:
            pass
    return None


def fetch_quantum_entropy(count: int = 64) -> tuple[list[int], str]:
    print("[QRNG] Attempting ANU (photon vacuum fluctuations)...")
    r = fetch_anu_qrng(count)
    if r:
        print(f"[QRNG] ANU: {len(r)} quantum bytes")
        return r, "ANU Quantum Random Numbers (photon vacuum fluctuations)"

    print("[QRNG] Attempting random.org (atmospheric noise)...")
    r = fetch_random_org(count)
    if r:
        print(f"[QRNG] random.org: {len(r)} bytes")
        return r, "random.org (atmospheric noise)"

    print("[QRNG] Hardware RNG fallback (os.urandom)")
    r = list(os.urandom(count))
    return r, "os.urandom (hardware RNG — not true QRNG)"


# ─── Entropy Utilities ────────────────────────────────────────────────────────

def sig(b: list[int]) -> str:
    return "".join(f"{x:02X}" for x in b[:8])

def to_hex(b: list[int]) -> str:
    return "".join(f"{x:02x}" for x in b)

def temperature(b: list[int]) -> float:
    val = (b[0] * 256 + b[1]) / 65535.0
    return round(0.6 + val * 0.8, 3)

def select_modality(byte: int) -> str:
    # 8 modalities, each gets 32/256 ≈ 12.5%
    idx = byte >> 5  # top 3 bits → 0-7
    return ["I-Ching", "Tarot", "Rune", "Kabbalah", "Geomancy", "Planetary", "Gematria", "Free-form"][idx]

def shannon_entropy(b: list[int]) -> float:
    counts = {}
    for x in b:
        counts[x] = counts.get(x, 0) + 1
    n = len(b)
    return -sum((c/n) * math.log2(c/n) for c in counts.values())


# ═══════════════════════════════════════════════════════════════════════════════
# ORACLE SYSTEM I — I-CHING (Wilhelm/Baynes + Shaughnessy)
# ═══════════════════════════════════════════════════════════════════════════════

ICHING = {
    1:  ("乾 Qian",   "The Creative",               "Heaven, pure yang. Creative force at maximum. Act without hesitation — conditions will not improve by waiting. Wilhelm: 'The strong, creative action of God.'"),
    2:  ("坤 Kun",    "The Receptive",               "Earth, pure yin. Receive rather than initiate. What you are nurturing will grow if not forced. The mare's power lies in yielding."),
    3:  ("屯 Zhun",   "Difficulty at the Beginning", "Thunder below water. The sprout forcing through earth. Do not abandon — initial chaos is not failure, it is formation."),
    4:  ("蒙 Meng",   "Youthful Folly",              "Mountain over water. The spring doesn't know where it flows yet. Seek the teacher. Approach with unconditioned mind."),
    5:  ("需 Xu",     "Waiting",                     "Clouds gathering before rain. Strength that knows its moment. Wait with inner certainty, not anxious hesitation."),
    6:  ("讼 Song",   "Conflict",                    "Heaven and water moving in opposite directions. Do not push this to conclusion — meet halfway before it escalates."),
    7:  ("师 Shi",    "The Army",                    "Water in earth. Organized force requires clear leadership. The general who knows when not to fight wins."),
    8:  ("比 Bi",     "Holding Together",            "Water over earth. Union. Examine your bonds — which are genuine, which are expedient? Gather those who truly belong."),
    9:  ("小畜 Xiao Chu", "Small Taming",            "Wind over heaven. Small restraint. You cannot overcome by force now — accumulate quietly."),
    10: ("履 Lu",     "Treading",                    "Heaven over lake. The tiger's tail — you are in proximity to something powerful. Step with full attention."),
    11: ("泰 Tai",    "Peace",                       "Earth over heaven — the interpenetration of above and below. This moment of harmony is real. Act from it."),
    12: ("否 Pi",     "Standstill",                  "Heaven over earth — separation of above and below. The world is in blockage. Preserve your inner work. Don't expose it."),
    13: ("同人 Tong Ren", "Fellowship",              "Heaven with fire. Genuine community requires transparency of motive. What are you concealing from those you would unite with?"),
    14: ("大有 Da You", "Great Possession",          "Fire in heaven. Abundance rightfully held. What you have was given to serve others. The sun illuminates without hoarding."),
    15: ("谦 Qian",   "Modesty",                     "Mountain in earth — the high made low. Genuine humility (not performance of it) draws all things upward."),
    16: ("豫 Yu",     "Enthusiasm",                  "Thunder over earth. Joy that moves others. Inspire — not by force but by resonance. The drum calls the dancers."),
    17: ("随 Sui",    "Following",                   "Lake with thunder. The time commands — follow what serves the moment. Rigid plans break; fluid intention finds the way."),
    18: ("蛊 Gu",     "Work on the Decayed",         "Mountain over wind. What was corrupted by neglect or by the father. This is an inheritance problem — yours to repair."),
    19: ("临 Lin",    "Approach",                    "Earth over lake. Something great is approaching or you are approaching something great. The appointed time is near."),
    20: ("观 Guan",   "Contemplation",               "Wind over earth. The tower. Observe before acting — not passively but from the elevated vantage. What do you actually see?"),
    21: ("噬嗑 Shi He", "Biting Through",            "Thunder and lightning. The criminal between the teeth of justice. One obstacle blocks union — remove it decisively."),
    22: ("贲 Bi",     "Grace",                       "Mountain over fire. Form illuminated. Beauty serves function — but do not mistake form for substance."),
    23: ("剥 Bo",     "Splitting Apart",             "Mountain stripped bare by earth. The time of dissolution. Do not attempt to halt the falling. Withdraw and conserve."),
    24: ("复 Fu",     "Return",                      "Earth over thunder. The winter solstice — the first return of light. One yang line at the bottom. The turning point is here."),
    25: ("无妄 Wu Wang", "Innocence",                "Heaven over thunder. Act without calculating outcomes. The truly innocent act has its own protection."),
    26: ("大畜 Da Xu", "Great Taming",               "Mountain over heaven. Great power held in reserve. The older man's restraint is not weakness — it is accumulated force."),
    27: ("颐 Yi",     "Nourishment",                 "Mountain over thunder. What do you put into your mouth? What words do you speak? Nourishment determines character."),
    28: ("大过 Da Guo", "Great Exceeding",           "Lake over wind. The ridgepole bends — the situation exceeds ordinary capacity. Extraordinary action is required and possible."),
    29: ("坎 Kan",    "The Abysmal",                 "Water doubled. Danger repeated. Do not freeze — water flows through because it does not stop. Keep moving."),
    30: ("离 Li",     "The Clinging",                "Fire doubled. Light requires attachment — to wick, to fuel. Clarity that clings to what is bright is not dependence, it is wisdom."),
    31: ("咸 Xian",   "Influence",                   "Lake over mountain. The young man and woman — mutual attraction without agenda. Receptivity magnetizes."),
    32: ("恒 Heng",   "Duration",                    "Thunder over wind. Constancy is not rigidity — it is the tree that bends but holds its root."),
    33: ("遁 Dun",    "Retreat",                     "Heaven over mountain. Strategic withdrawal is active, not passive. The wise know when the ground is no longer tenable."),
    34: ("大壮 Da Zhuang", "Great Power",            "Thunder in heaven. Power at maximum. The ram that pushes the fence injures itself. Right timing is the discipline."),
    35: ("晋 Jin",    "Progress",                    "Fire over earth. The prince given horses — clear progress, recognition, rapid advance. Move forward without hesitation."),
    36: ("明夷 Ming Yi", "Darkening of Light",       "Earth over fire. The light wounded, buried. Preserve inner light during the time of outer darkness."),
    37: ("家人 Jia Ren", "The Family",               "Wind from fire. Right order in the household, the team, the inner life. Roles matter — what is yours?"),
    38: ("睽 Kui",    "Opposition",                  "Fire over lake. Opposition and estrangement. In small things, good fortune. Major joint action: wait."),
    39: ("蹇 Jian",   "Obstruction",                 "Water over mountain. The lame man. Real obstacle. Look inward — the path through is through yourself."),
    40: ("解 Xie",    "Deliverance",                 "Thunder over water. The storm breaks and clears. Move swiftly — the window of release is now."),
    41: ("损 Sun",    "Decrease",                    "Mountain over lake. Decrease below to increase above. Sincerity compensates for reduced outer resources."),
    42: ("益 Yi",     "Increase",                    "Wind over thunder. Increase — the time favors crossing the great water. Act generously; it compounds."),
    43: ("夬 Guai",   "Breakthrough",                "Lake in heaven. One dark line remains above five light lines. Almost through. Truth spoken in the right assembly."),
    44: ("姤 Gou",    "Coming to Meet",              "Heaven over wind. One yin line enters below. Something is approaching. Do not mistake compliance for alliance."),
    45: ("萃 Cui",    "Gathering",                   "Lake over earth. Gathering around a center — the gathering has a direction. Who and what are you gathering?"),
    46: ("升 Sheng",  "Pushing Upward",              "Earth over wood. The tree rising through earth. Gradual, sure ascent. No fanfare — just consistent growth."),
    47: ("困 Kun",    "Oppression",                  "Lake without water — drained. The superior person in exhaustion. Words accomplish nothing now. Inner work only."),
    48: ("井 Jing",   "The Well",                    "Water over wood. The well serves all who come to it, does not choose. The source is inexhaustible — but use proper vessels."),
    49: ("革 Ge",     "Revolution",                  "Fire in lake. Skin-change, moulting. Revolution whose time has come is not violence — it is the completion of what was already ending."),
    50: ("鼎 Ding",   "The Cauldron",                "Fire under wind. The ritual vessel — transformation through culture. You are the cauldron. What are you cooking?"),
    51: ("震 Zhen",   "The Arousing",                "Thunder doubled. Shock. After the shock: clarity and laughter. What you feared becomes your teacher."),
    52: ("艮 Gen",    "Keeping Still",               "Mountain doubled. Complete stillness — not suppression but the stillness that precedes exact movement."),
    53: ("渐 Jian",   "Development",                 "Wind over mountain. The wild goose in gradual migration. Slow, ordered development is not delay — it is right timing."),
    54: ("归妹 Gui Mei", "The Marrying Maiden",      "Thunder over lake. The subordinate position. Serving within constraints without losing inner dignity."),
    55: ("丰 Feng",   "Abundance",                   "Thunder over fire. The peak of fullness — do not mourn that it passes. Illuminate as far as possible while the sun is high."),
    56: ("旅 Lu",     "The Wanderer",                "Fire over mountain. The stranger in a strange land. Travel light. Form no lasting alliances from a position of wandering."),
    57: ("巽 Xun",    "The Gentle",                  "Wind doubled. Penetrating, gentle repetition. Not force but steady influence. The wind that hollows stone."),
    58: ("兑 Dui",    "The Joyous",                  "Lake doubled. Genuine joy shared — not entertainment but the joy of real contact. This is nourishing."),
    59: ("涣 Huan",   "Dispersion",                  "Wind over water. Dissolve rigidity — in the group, in the body, in the mind. The boat crosses when the ice breaks."),
    60: ("节 Jie",    "Limitation",                  "Water over lake. Limits are constitutive, not merely restrictive. What constraints are actually enabling you?"),
    61: ("中孚 Zhong Fu", "Inner Truth",             "Wind over lake. Influence without coercion. Inner sincerity that reaches even pigs and fishes — beyond words."),
    62: ("小过 Xiao Guo", "Small Exceeding",        "Thunder over mountain. The small bird's flight — stay low, don't aim for what your means cannot reach. Small excess, not great."),
    63: ("既济 Ji Ji", "After Completion",           "Water over fire — the balanced state. Everything in order. Stay vigilant — completion contains the seed of new disorder."),
    64: ("未济 Wei Ji", "Before Completion",         "Fire over water — almost but not yet. Each element out of place, striving toward its position. This is potential, not failure."),
}


def iching_reading(b: list[int]) -> dict:
    line_map = [6, 7, 9, 8]
    lines = [line_map[b[i % len(b)] % 4] for i in range(6)]
    binary = "".join("1" if l in (7, 9) else "0" for l in lines)
    n = (int(binary, 2) % 64) + 1
    name, title, oracle = ICHING[n]
    changing = [i + 1 for i, l in enumerate(lines) if l in (6, 9)]
    return {"system": "I-Ching", "hexagram": n, "name": name, "title": title,
            "oracle": oracle, "lines": lines, "changing": changing, "binary": binary}


# ═══════════════════════════════════════════════════════════════════════════════
# ORACLE SYSTEM II — TAROT MAJOR ARCANA (with Kabbalistic tree position)
# ═══════════════════════════════════════════════════════════════════════════════

# (card, meaning, path_number, connecting_sephiroth, hebrew_letter, planet_sign)
MAJOR_ARCANA = [
    ("The Fool",         "Pure potential before manifestation. The zero — not empty but undifferentiated. The leap before the ground is confirmed.",          11, "Kether–Chokmah",    "Aleph",  "Air"),
    ("The Magician",     "Will directing all four elements. The ego as instrument of higher self. What tool are you not using?",                               12, "Kether–Binah",      "Beth",   "Mercury"),
    ("The High Priestess","The unmanifest feminine. What you cannot yet say but already know. The pillar between knowing and not-knowing.",                    13, "Kether–Tiphareth",  "Gimel",  "Moon"),
    ("The Empress",      "Venus, generative abundance. The body knows what the mind debates. Creation without agenda.",                                        14, "Chokmah–Binah",     "Daleth", "Venus"),
    ("The Emperor",      "Aries, the first principle of structure. What requires your authority to hold it in place?",                                         15, "Chokmah–Tiphareth", "Heh",    "Aries"),
    ("The Hierophant",   "Taurus, institutional transmission. The teacher between worlds. What teaching are you inside of, seen or unseen?",                  16, "Chokmah–Chesed",    "Vav",    "Taurus"),
    ("The Lovers",       "Gemini, the moment of conscious choice. Not romance — the irreversible bifurcation. What are you actually choosing?",                17, "Binah–Tiphareth",   "Zayin",  "Gemini"),
    ("The Chariot",      "Cancer, the will that contains opposites. Victory through inner discipline, not outer force. Hold the reins without pulling.",       18, "Binah–Geburah",     "Cheth",  "Cancer"),
    ("Strength",         "Leo, the tamer. Soft power over the animal — not suppression but integration. What beast are you befriending?",                      19, "Chesed–Geburah",    "Teth",   "Leo"),
    ("The Hermit",       "Virgo, the inward lamp. The light is for you alone until you find those who can receive it. Solitude as epistemology.",              20, "Chesed–Tiphareth",  "Yod",    "Virgo"),
    ("Wheel of Fortune", "Jupiter, the turning. You are not outside the cycle — you ARE the cycle. Align rather than resist.",                                 21, "Chesed–Netzach",    "Kaph",   "Jupiter"),
    ("Justice",          "Libra, the exact account. Cause and effect without moral overlay. What is the true ledger of this situation?",                       22, "Geburah–Tiphareth", "Lamed",  "Libra"),
    ("The Hanged Man",   "Water, suspension. The voluntary inversion — see from the other side of the mirror. What becomes visible when you stop fighting it?", 23, "Geburah–Hod",      "Mem",    "Water"),
    ("Death",            "Scorpio, transformation. Not annihilation — the alchemical nigredo. What form must dissolve for the next to emerge?",                24, "Tiphareth–Netzach", "Nun",    "Scorpio"),
    ("Temperance",       "Sagittarius, the alchemist. The angel pouring between cups without spilling. What are you integrating that seemed incompatible?",    25, "Tiphareth–Yesod",   "Samekh", "Sagittarius"),
    ("The Devil",        "Capricorn, the shadow structure. What binds you that you could release but choose not to? The chains are already loose.",             26, "Tiphareth–Hod",     "Ayin",   "Capricorn"),
    ("The Tower",        "Mars, the lightning strike. The structure built on false foundation. The destruction is liberation — if you can receive it as such.", 27, "Netzach–Hod",       "Peh",    "Mars"),
    ("The Star",         "Aquarius, renewal after the tower. The naked figure pouring into earth and water — giving freely without agenda. Hope as practice.", 28, "Netzach–Yesod",     "Tzaddi", "Aquarius"),
    ("The Moon",         "Pisces, the unconscious speaking. What emerges from the water is real but not literal. Do not reject the dream because it is dark.", 29, "Netzach–Malkuth",   "Qoph",   "Pisces"),
    ("The Sun",          "The Sun, clarity without shadow. Vitality at full expression. What has been hidden is now visible and it is not what you feared.",    30, "Hod–Yesod",         "Resh",   "Sun"),
    ("Judgement",        "Fire, the final call. Not judgment as condemnation — awakening as vocation. What are you being called to that you keep deferring?",   31, "Hod–Malkuth",       "Shin",   "Fire"),
    ("The World",        "Saturn/Earth, integration complete. The dancer in the wreath — not stasis but dynamic equilibrium. You have arrived here. Now?",     32, "Yesod–Malkuth",     "Tav",    "Saturn/Earth"),
]


def tarot_reading(b: list[int]) -> dict:
    idx = b[3] % 22
    rev = b[4] > 127
    card, meaning, path, sephiroth, letter, planet = MAJOR_ARCANA[idx]
    return {"system": "Tarot", "card": card, "orientation": "reversed" if rev else "upright",
            "meaning": meaning, "kabbalistic_path": path,
            "connects": sephiroth, "hebrew_letter": letter, "planet_sign": planet}


# ═══════════════════════════════════════════════════════════════════════════════
# ORACLE SYSTEM III — ELDER FUTHARK (Poetic Eddas + Sigdrífumál)
# ═══════════════════════════════════════════════════════════════════════════════

# (name+glyph, element, aett, eddic_kenning, oracle)
FUTHARK = [
    ("Fehu ᚠ",    "Fire",  "Freyr",  "Fee-cattle, first rune", "Mobile wealth — what you can give away and have more of. Examine where your energy is flowing outward. Generosity that does not deplete."),
    ("Uruz ᚢ",    "Earth", "Freyr",  "Aurochs, untamed",       "Primal force that has not been shaped by will. The health of the animal body. Raw capacity preceding all technique."),
    ("Thurisaz ᚦ","Fire",  "Freyr",  "Thorn, giant",           "The threshold guardian. Boundary force — not evil but not to be crossed lightly. Something is protected here."),
    ("Ansuz ᚨ",   "Air",   "Freyr",  "Mouth of the god",       "The divine breath shaping language. Odin's rune — inspiration, the word that creates. What needs to be spoken?"),
    ("Raidho ᚱ",  "Air",   "Freyr",  "Riding, the chariot",    "The correct path at the correct rhythm. Journey is not movement — it is movement in right order. What is the rhythm of this?"),
    ("Kenaz ᚲ",   "Fire",  "Freyr",  "Torch, ulcer",           "Creative fire that also burns. The controlled flame that illuminates craft. Knowledge as warmth."),
    ("Gebo ᚷ",    "Air",   "Freyr",  "Gift",                   "Sacred exchange — the gift that creates relationship. What is the true gift here and what does it bind?"),
    ("Wunjo ᚹ",   "Earth", "Freyr",  "Joy, kinship",           "The harmony of perfect belonging. Joy not as emotion but as resonance — when every part is in its right place."),
    ("Hagalaz ᚺ", "Water", "Heimdall","Hail, disruption",      "The unavoidable disruption that was always coming. It destroys the form to reveal the pattern beneath."),
    ("Nauthiz ᚾ", "Fire",  "Heimdall","Need, constraint",      "Necessity as teacher. The friction that generates heat. What can only be learned through lack?"),
    ("Isa ᛁ",     "Water", "Heimdall","Ice, stillness",         "Complete stillness. The ego frozen in its reflection. Not death — suspension before the thaw."),
    ("Jera ᛃ",    "Earth", "Heimdall","Year, harvest",          "The full cycle completed. Right timing as the only timing. You cannot rush the harvest or delay it — only prepare."),
    ("Eihwaz ᛇ",  "All",   "Heimdall","Yew tree, Yggdrasil",   "The world-axis. Life and death wound together in the same wood. You stand at the junction of worlds."),
    ("Perthro ᛈ", "Water", "Heimdall","Lot-cup, fate",          "The cup shaken before the lots fall. Fate as encounter with genuine randomness — the un-engineered moment."),
    ("Algiz ᛉ",   "Air",   "Heimdall","Elk-sedge, protection",  "The elk-sedge cuts the hand that grasps it carelessly. Protection through alertness, not armor."),
    ("Sowilo ᛊ",  "Fire",  "Heimdall","Sun, wheel",             "Solar will, life force at maximum. The victorious sun that cannot be stopped. Direct your will and it arrives."),
    ("Tiwaz ᛏ",   "Air",   "Tyr",    "Tyr, the pole star",     "Justice that costs the hand. Tyr's sacrifice for the binding of Fenrir — principle held at personal cost."),
    ("Berkano ᛒ", "Earth", "Tyr",    "Birch, birthing",        "The birch goddess — beginnings, birth, the protective enclosure of new life. What is gestating?"),
    ("Ehwaz ᛖ",   "Earth", "Tyr",    "Horse, partnership",     "Horse and rider as one — the partnership that exceeds either alone. Where is your Sleipnir?"),
    ("Mannaz ᛗ",  "Air",   "Tyr",    "Human, the self",        "The fully realized human being as the middle term between animal and divine. Know thyself — not as fixed, but as becoming."),
    ("Laguz ᛚ",   "Water", "Tyr",    "Lake, water, leek",      "The water's own knowing — flow intelligence that finds the path without planning it. Trust the current."),
    ("Ingwaz ᛜ",  "Earth", "Tyr",    "Ing, seed-god",          "The seed containing the complete tree. Inner completion preceding outer expression. The work is done inwardly — let it emerge."),
    ("Othala ᛟ",  "Earth", "Tyr",    "Ancestral land",         "The inherited field — not owned but belonging-to. What is your genuine inheritance, material and otherwise?"),
    ("Dagaz ᛞ",   "Fire",  "Tyr",    "Dawn, day",              "The threshold between night and day — the liminal moment of complete transformation. You are at the moment of crossing."),
]


def rune_reading(b: list[int]) -> dict:
    idx = b[3] % 24
    name, element, aett, kenning, oracle = FUTHARK[idx]
    merkstave = b[4] > 200
    return {"system": "Rune", "rune": name, "element": element, "aett": aett,
            "kenning": kenning, "merkstave": merkstave, "oracle": oracle}


# ═══════════════════════════════════════════════════════════════════════════════
# ORACLE SYSTEM IV — KABBALAH TREE OF LIFE (Guénon + Hermetic tradition)
# ═══════════════════════════════════════════════════════════════════════════════

SEPHIROTH = [
    # (name, english, number, planet, divine_name, quality, guenon_synthesis, oracle)
    ("Kether",   "Crown",         1,  "Primum Mobile",  "Eheieh",          "Pure Being — I AM",
     "Guénon: The Principle preceding all manifestation. The still point at the center of the turning world.",
     "The absolute origin. Before will, before form, before distinction. Where does this situation touch its first cause?"),
    ("Chokmah",  "Wisdom",        2,  "Neptune/Zodiac", "Yah",             "Pure Will — the Father",
     "Guénon: The first real distinction — the act of knowing that creates the known.",
     "The initiating impulse before form. What is the primal movement behind this? Not the why — the pure what."),
    ("Binah",    "Understanding", 3,  "Saturn",         "Elohim",          "Pure Form — the Mother",
     "Guénon: The limiting principle that makes manifestation possible. The Great Sea that gives birth by containing.",
     "Form, limitation, the womb of manifestation. Something is being given shape here — what is the container it needs?"),
    ("Chesed",   "Mercy",         4,  "Jupiter",        "El",              "Loving-kindness, expansion",
     "Guénon: The principle of preservation — the cosmic generosity that sustains creation.",
     "Expansion, generosity, the outpouring of good. What here wants to grow and be given freely?"),
    ("Geburah",  "Severity",      5,  "Mars",           "Elohim Gibor",    "Judgment, purification",
     "Guénon: The principle of contraction — necessary rigor that prevents Chesed from dissipating into chaos.",
     "Purifying force, precise judgment, what must be cut away. Not cruelty — surgical precision in service of truth."),
    ("Tiphareth","Beauty",        6,  "Sun",            "Eloah va-Daath",  "Harmony, the Heart",
     "Guénon: The mediating principle — the Heart of the tree, the Christ center, the Self (Jung).",
     "The harmonizing center. Where is the balance point that integrates all the other forces here?"),
    ("Netzach",  "Victory",       7,  "Venus",          "Yhvh Tzabaoth",   "Desire, art, nature",
     "Guénon: The principle of instinct and feeling — the raw emotional and creative force before conceptualization.",
     "Desire, beauty, the irrational creative force. What wants to emerge that the logical mind is editing out?"),
    ("Hod",      "Splendor",      8,  "Mercury",        "Elohim Tzabaoth", "Logic, language, form",
     "Guénon: The principle of form and language — the structure that contains and transmits Netzach's raw energy.",
     "Language, structure, the intellect as organizer. What here needs clear form, clear name, clear communication?"),
    ("Yesod",    "Foundation",    9,  "Moon",           "Shaddai El Chai", "The unconscious, memory",
     "Guénon: The principle of reflection — the Astral Light, the interface between above and below.",
     "The lunar mirror — the reflection of higher realities in the unconscious. What is the dream trying to tell the waking mind?"),
    ("Malkuth",  "Kingdom",       10, "Earth",          "Adonai",          "Manifest reality, the body",
     "Guénon: The final crystallization — where the divine takes physical form. The Shekhinah, the immanent presence.",
     "Where it lands in physical reality. How does this manifest in actual behavior, actual matter, actual relationship?"),
]

# 22 Paths: (path_num, from_seph, to_seph, hebrew, tarot, planet_sign, oracle)
PATHS = [
    (11, "Kether",   "Chokmah",    "Aleph א",  "The Fool",          "Air",
     "The pure leap from undifferentiation into the first act of will. Before reason, after origin."),
    (12, "Kether",   "Binah",      "Beth ב",   "The Magician",      "Mercury",
     "Consciousness descends into form-giving. The act of manifestation through directed will."),
    (13, "Kether",   "Tiphareth",  "Gimel ג",  "High Priestess",    "Moon",
     "The direct descent from the Absolute to the Heart. The secret path — the silver cord."),
    (14, "Chokmah",  "Binah",      "Daleth ד", "The Empress",       "Venus",
     "The great marriage of wisdom and understanding. Generative union at the highest level."),
    (15, "Chokmah",  "Tiphareth",  "Heh ה",    "The Emperor",       "Aries",
     "Primal will descending into harmonized form. The Father's authority expressing through the Sun."),
    (16, "Chokmah",  "Chesed",     "Vav ו",    "The Hierophant",    "Taurus",
     "Wisdom expressing through mercy. The transmission from above to the first outpouring."),
    (17, "Binah",    "Tiphareth",  "Zayin ז",  "The Lovers",        "Gemini",
     "The Great Mother's form-principle meeting the harmonizing Heart. The moment of conscious choice."),
    (18, "Binah",    "Geburah",    "Cheth ח",  "The Chariot",       "Cancer",
     "Understanding expressed through severity. The maternal principle as disciplining force."),
    (19, "Chesed",   "Geburah",    "Teth ט",   "Strength",          "Leo",
     "The balance of mercy and severity — the horizontal bar of the cross. Inner integration."),
    (20, "Chesed",   "Tiphareth",  "Yod י",    "The Hermit",        "Virgo",
     "Divine love descending to the Heart through the smallest letter. The seed of light."),
    (21, "Chesed",   "Netzach",    "Kaph כ",   "Wheel of Fortune",  "Jupiter",
     "Abundance flowing into desire and creation. The great cycle descending into art."),
    (22, "Geburah",  "Tiphareth",  "Lamed ל",  "Justice",           "Libra",
     "Severity meeting harmony — exact judgment serving beauty. The sword that discriminates."),
    (23, "Geburah",  "Hod",        "Mem מ",    "The Hanged Man",    "Water",
     "Severity expressed through intellect. Sacrifice of the lower mind for higher truth."),
    (24, "Tiphareth","Netzach",    "Nun נ",    "Death",             "Scorpio",
     "The Heart descending into desire — transformation, the alchemical dissolution."),
    (25, "Tiphareth","Yesod",      "Samekh ס", "Temperance",        "Sagittarius",
     "The mediating principle of the Heart reaching the Mirror. The arrow aimed at the Sun."),
    (26, "Tiphareth","Hod",        "Ayin ע",   "The Devil",         "Capricorn",
     "The shadow of Tiphareth — the Heart's descent into material intellect. The necessary dark."),
    (27, "Netzach",  "Hod",        "Peh פ",    "The Tower",         "Mars",
     "The horizontal bar below — desire meeting intellect. The lightning that reveals."),
    (28, "Netzach",  "Yesod",      "Tzaddi צ", "The Star",          "Aquarius",
     "Creative desire flowing into the unconscious. The star's light seeding the deep."),
    (29, "Netzach",  "Malkuth",    "Qoph ק",   "The Moon",          "Pisces",
     "Desire crystallizing into matter through the dreaming body. The final veil."),
    (30, "Hod",      "Yesod",      "Resh ר",   "The Sun",           "Sun",
     "Intellect and unconscious illuminated — the clarity of the reflective mind under solar light."),
    (31, "Hod",      "Malkuth",    "Shin ש",   "Judgement",         "Fire",
     "The last fire before manifestation — the call that activates matter into response."),
    (32, "Yesod",    "Malkuth",    "Tav ת",    "The World",         "Saturn/Earth",
     "The final path — the World descending into its own ground. Completion as foundation."),
]


def kabbalah_reading(b: list[int]) -> dict:
    seph_idx  = b[3] % 10
    path_idx  = b[4] % 22
    seph = SEPHIROTH[seph_idx]
    path = PATHS[path_idx]
    return {
        "system": "Kabbalah",
        "sephira": {"name": seph[0], "english": seph[1], "number": seph[2],
                    "planet": seph[3], "quality": seph[5], "guenon": seph[6], "oracle": seph[7]},
        "path":    {"number": path[0], "from": path[1], "to": path[2],
                    "letter": path[3], "tarot": path[4], "planet": path[5], "oracle": path[6]},
    }


# ═══════════════════════════════════════════════════════════════════════════════
# ORACLE SYSTEM V — GEOMANCY (Ilm al-raml / Evola / Agrippa)
# ═══════════════════════════════════════════════════════════════════════════════

# Each figure: (latin, arabic, element, planet, quality, entering/exiting, evola_reading, oracle)
GEOMANTIC_FIGURES = {
    (0,0,0,0): ("Populus", "Al-Jamaa",  "Water",  "Moon",    "Stable",  "Neither",
                "Evola: The undifferentiated multitude — pure potentiality, neither gathering nor dispersing.",
                "Fullness as emptiness. The crowd that has no center. What here has no direction but much capacity?"),
    (1,1,1,1): ("Via",     "Al-Tariq",  "Water",  "Moon",    "Mobile",  "Both",
                "Evola: The pure path — all gates open, all directions simultaneously. The moment of complete movement.",
                "The way opens entirely. No obstruction in any direction. What are you waiting for permission to begin?"),
    (0,0,1,0): ("Albus",   "Al-Bayad",  "Air",    "Mercury", "Stable",  "Entering",
                "Evola: White clarity — intellect purified of passion. The monk's mind before the altar.",
                "Clarity, peace, the white light of pure intellect. A time for discernment, not action."),
    (0,1,1,0): ("Conjunctio","Al-Aqd",  "Air",    "Mercury", "Mobile",  "Both",
                "Evola: The knot — things bound together that were separate. Recovery of what was lost.",
                "Union, joining, the meeting of what belongs together. What has been separated that needs to reconnect?"),
    (1,0,1,0): ("Puella",  "Al-Hilal",  "Water",  "Venus",   "Stable",  "Entering",
                "Evola: The young feminine — receptive beauty, the mirror that reflects without distorting.",
                "Beauty, harmony, receptive grace. Something lovely approaches. Do not force it — receive it."),
    (0,1,0,1): ("Amissio", "Al-Khasara","Earth",  "Venus",   "Mobile",  "Exiting",
                "Evola: Loss as spiritual process — letting go of what cannot be held. The exhaled breath.",
                "Something is leaving — do not chase it. What passes here was already complete."),
    (1,0,0,0): ("Fortuna Major","Al-Nasra","Fire", "Sun",     "Stable",  "Entering",
                "Evola: The Great Fortune — solar protection, success under divine patronage.",
                "Great external success and protection. The sun is with you. What are you hesitating to claim?"),
    (0,0,0,1): ("Fortuna Minor","Al-Dakhal","Fire","Sun",     "Mobile",  "Exiting",
                "Evola: The Lesser Fortune — success that depends on external circumstances, not inner ground.",
                "Favorable conditions but unstable. Move quickly while the window is open."),
    (1,1,0,1): ("Puer",    "Al-Humra",  "Fire",   "Mars",    "Mobile",  "Entering",
                "Evola: The young masculine — aggressive vital energy, impetuous force before it has found discipline.",
                "Aggressive vitality, the drive that does not know its own strength. Harness, don't suppress."),
    (1,0,1,1): ("Rubeus",  "Al-Hamra",  "Fire",   "Mars",    "Mobile",  "Exiting",
                "Evola: Red turbulence — violence, passion, instability. The force that has broken its container.",
                "Danger from passion or haste. The red heat that burns before it warms. Slow down."),
    (0,1,1,1): ("Acquisitio","Al-Qabdh","Air",    "Jupiter", "Stable",  "Entering",
                "Evola: The acquiring principle — Jupiterian expansion into material form.",
                "Gain, material success, the favorable reception. Reach for it — it is within range."),
    (1,1,1,0): ("Laetitia","Al-Farh",   "Fire",   "Jupiter", "Mobile",  "Entering",
                "Evola: Joy as cosmic force — the upward movement of vital exuberance.",
                "Genuine joy, optimism, the lifting energy. What would you do if you were certain it would work?"),
    (1,1,0,0): ("Caput Draconis","Al-Ras","Earth","N. Node",  "Stable",  "Entering",
                "Evola: The dragon's head — karmic entrance, the beginning of a fated sequence.",
                "Karmic entry point. Something is beginning that carries deep obligation. Enter consciously."),
    (0,0,1,1): ("Cauda Draconis","Al-Dhanab","Fire","S. Node", "Mobile", "Exiting",
                "Evola: The dragon's tail — karmic exit, the completion of what was begun in another life.",
                "Karmic completion. Something is ending that needed to end. Release without regret."),
    (1,0,0,1): ("Carcer",  "Al-Habs",   "Earth",  "Saturn",  "Stable",  "Neither",
                "Evola: The prison — Saturnian crystallization, the binding that grants stability at the cost of movement.",
                "Restriction, delay, but also: containment as protection. What here needs to be held, not released?"),
    (0,1,0,0): ("Tristitia","Al-Huzn",  "Earth",  "Saturn",  "Stable",  "Exiting",
                "Evola: Sacred sorrow — the downward movement of depth, melancholy as initiation into reality.",
                "Deep sorrow, heaviness, but also: the depth that ordinary joy cannot reach. Let it be what it is."),
}


def _geomantic_bits(b: list[int], offset: int = 3) -> tuple[int,int,int,int]:
    return tuple(b[offset + i] % 2 for i in range(4))


def geomancy_reading(b: list[int]) -> dict:
    bits = _geomantic_bits(b)
    fig  = GEOMANTIC_FIGURES.get(bits, GEOMANTIC_FIGURES[(0,0,0,0)])
    latin, arabic, element, planet, quality, direction, evola, oracle = fig
    return {"system": "Geomancy", "figure": latin, "arabic_name": arabic,
            "element": element, "planet": planet, "quality": quality,
            "direction": direction, "bits": list(bits),
            "evola": evola, "oracle": oracle}


# ═══════════════════════════════════════════════════════════════════════════════
# ORACLE SYSTEM VI — PLANETARY ORACLE (Chaldean + classical)
# ═══════════════════════════════════════════════════════════════════════════════

PLANETS = [
    ("Sun",     "Gold",       "Identity, will, vitality, the sovereign self. Where does your core burn most clearly?"),
    ("Moon",    "Silver",     "Emotional body, memory, the receptive. What is the tide doing — incoming or outgoing?"),
    ("Mercury", "Quicksilver","Communication, intellect, the messenger between worlds. What needs to be said or understood?"),
    ("Venus",   "Copper",     "Love, beauty, value, the principle of attraction. What do you truly find beautiful?"),
    ("Mars",    "Iron",       "Action, desire, the warrior principle. What requires your force rather than your patience?"),
    ("Jupiter", "Tin",        "Expansion, wisdom, the principle of increase. What in you is ready to grow beyond its current container?"),
    ("Saturn",  "Lead",       "Discipline, limitation, karma, the great teacher. What structure is being built or stripped away?"),
    ("Uranus",  "Uranium",    "The sudden break, the revolutionary insight. What fixed pattern is due for disruption?"),
    ("Neptune", "Neptunium",  "Dissolution, the mystical, the oceanic. What boundary between self and other is dissolving?"),
    ("Pluto",   "Plutonium",  "Death/rebirth, the underworld, transformation at the root. What is undergoing irreversible change?"),
]

DAY_RULERS = {0: "Sun", 1: "Moon", 2: "Mars", 3: "Mercury", 4: "Jupiter", 5: "Venus", 6: "Saturn"}

ASPECTS = [
    ("Conjunction (0°)",  "Fusion — two principles operating as one. Intensity without perspective."),
    ("Sextile (60°)",     "Opportunity — the soft angle. What opens if you reach toward it?"),
    ("Square (90°)",      "Tension — productive friction. The obstacle IS the teacher."),
    ("Trine (120°)",      "Flow — natural ease. What comes without forcing right now?"),
    ("Opposition (180°)", "Polarity — seeing the other side. What truth does the opposite position hold?"),
]

CHALDEAN_ORDER = ["Saturn", "Jupiter", "Mars", "Sun", "Venus", "Mercury", "Moon"]


def planetary_reading(b: list[int], session_date: date = None) -> dict:
    if session_date is None:
        session_date = date.today()
    day_name = DAY_RULERS[session_date.weekday()]
    planet_idx = b[3] % 10
    aspect_idx = b[4] % 5
    dignity = b[5] % 3  # 0=domicile/strong, 1=neutral, 2=detriment/weak
    planet, metal, oracle = PLANETS[planet_idx]
    aspect, aspect_meaning = ASPECTS[aspect_idx]
    dignity_str = ["strong (domicile)", "neutral", "challenged (detriment)"][dignity]
    return {"system": "Planetary", "planet": planet, "metal": metal,
            "day_ruler": day_name, "aspect": aspect, "aspect_meaning": aspect_meaning,
            "dignity": dignity_str, "oracle": oracle}


# ═══════════════════════════════════════════════════════════════════════════════
# ORACLE SYSTEM VII — GEMATRIA (Pythagorean + Hebrew + Sephirotic)
# ═══════════════════════════════════════════════════════════════════════════════

HEBREW_VALUES = {
    'א': 1, 'ב': 2, 'ג': 3, 'ד': 4, 'ה': 5, 'ו': 6, 'ז': 7, 'ח': 8, 'ט': 9,
    'י': 10, 'כ': 20, 'ל': 30, 'מ': 40, 'נ': 50, 'ס': 60, 'ע': 70, 'פ': 80,
    'צ': 90, 'ק': 100, 'ר': 200, 'ש': 300, 'ת': 400
}

PYTHAGOREAN = {
    'a':1,'b':2,'c':3,'d':4,'e':5,'f':6,'g':7,'h':8,'i':9,
    'j':1,'k':2,'l':3,'m':4,'n':5,'o':6,'p':7,'q':8,'r':9,
    's':1,'t':2,'u':3,'v':4,'w':5,'x':6,'y':7,'z':8
}

MASTER_NUMBERS = {
    11: "The Messenger — higher intuition, the bridge between worlds. Double Aleph, double beginning.",
    22: "The Master Builder — Tav, completion that becomes foundation. The World card made structural.",
    33: "The Master Teacher — triple wisdom. Rare in pure form; ensure the calling matches the capacity.",
}


def pythagorean_gematria(text: str) -> int:
    total = sum(PYTHAGOREAN.get(c.lower(), 0) for c in text if c.isalpha())
    while total > 9 and total not in MASTER_NUMBERS:
        total = sum(int(d) for d in str(total))
    return total


def gematria_to_sephira(n: int) -> dict:
    idx = (n - 1) % 10
    s = SEPHIROTH[idx]
    return {"name": s[0], "english": s[1], "quality": s[5], "oracle": s[7]}


def gematria_reading(b: list[int], intention: str = "") -> dict:
    pyth = pythagorean_gematria(intention) if intention else (b[3] % 9) + 1
    seph = gematria_to_sephira(pyth)
    # Compute raw sum for display
    raw = sum(PYTHAGOREAN.get(c.lower(), 0) for c in intention if c.isalpha()) if intention else b[3]
    note = MASTER_NUMBERS.get(pyth, "")
    return {"system": "Gematria", "intention_text": intention[:60] if intention else "(entropy-only)",
            "raw_sum": raw, "reduced_number": pyth, "master_note": note,
            "sephirotic_resonance": seph}


# ═══════════════════════════════════════════════════════════════════════════════
# ORACLE SYSTEM VIII — FREE-FORM (Spare's Alphabet of Desire)
# ═══════════════════════════════════════════════════════════════════════════════

# Spare: "The subconscious has its own alphabet, more direct than language."
# These words are selected for maximum resonance across traditions.
SPARE_SEED_WORDS = [
    "emergence",   "threshold",   "signal",      "pattern",     "convergence",
    "dissolution", "tension",     "opening",      "silence",     "movement",
    "resistance",  "clarity",     "shadow",       "bridge",      "recursion",
    "void",        "ignition",    "membrane",     "attractor",   "fracture",
    "resonance",   "inversion",   "crystallize",  "release",     "descent",
    "ascent",      "mirror",      "rupture",      "seed",        "current",
]

NEITHER_NEITHER_STATES = [
    "not-desiring-outcome",    "not-fearing-outcome",
    "not-knowing-the-answer",  "not-needing-to-know",
    "neither-proceeding-nor-waiting",
]


def freeform_reading(b: list[int]) -> dict:
    words = [SPARE_SEED_WORDS[b[3 + i] % len(SPARE_SEED_WORDS)] for i in range(3)]
    nn_state = NEITHER_NEITHER_STATES[b[6] % len(NEITHER_NEITHER_STATES)]
    return {"system": "Free-form", "seed_words": words,
            "neither_neither_state": nn_state,
            "spare_note": "These words are your Alphabet of Desire — not symbols to decode but attractors to inhabit."}


# ═══════════════════════════════════════════════════════════════════════════════
# GUÉNON PERENNIAL SYNTHESIS — Cross-tradition correspondence
# ═══════════════════════════════════════════════════════════════════════════════

GUENON_CORRESPONDENCES = {
    # Sephira → (Vedanta, Neoplatonism, Taoism, Alchemical, Color, Number)
    "Kether":    ("Brahman/Nirguna", "The One",        "Tao",         "Quintessence", "White/Brilliance", "1"),
    "Chokmah":   ("Ishvara",         "Nous",           "Yang (pure)", "Sulfur",        "Gray",             "2"),
    "Binah":     ("Prakriti",        "World-Soul",     "Yin (pure)",  "Salt",          "Black",            "3"),
    "Chesed":    ("Dharma",          "Emanation 1",    "Te (virtue)", "Gold",          "Blue",             "4"),
    "Geburah":   ("Karma/Dharma",    "Emanation 2",    "Power",       "Iron",          "Red",              "5"),
    "Tiphareth": ("Atman",           "Logos",          "Zhongyong",   "Gold/Sun",      "Yellow/Gold",      "6"),
    "Netzach":   ("Kama",            "Desire-principle","Qi (vital)",  "Copper/Venus",  "Green",            "7"),
    "Hod":       ("Manas",           "Reason",         "Li (pattern)","Mercury",       "Orange",           "8"),
    "Yesod":     ("Prana/Akasha",    "Astral Light",   "Jing",        "Silver/Moon",   "Violet",           "9"),
    "Malkuth":   ("Sthula sharira",  "Matter",         "Di (Earth)",  "Lead/Earth",    "Citrine/Russet",   "10"),
}


def perennial_synthesis(reading: dict) -> dict:
    seph_name = None
    if reading.get("system") == "Kabbalah":
        seph_name = reading["sephira"]["name"]
    elif reading.get("system") == "Tarot":
        path = next((p for p in PATHS if p[4] == reading["card"]), None)
        if path:
            seph_name = path[2]
    if seph_name and seph_name in GUENON_CORRESPONDENCES:
        v, n, t, a, c, num = GUENON_CORRESPONDENCES[seph_name]
        return {"vedanta": v, "neoplatonism": n, "taoism": t,
                "alchemical": a, "color": c, "number": num,
                "note": f"Guénon: All traditions name the same principle. {seph_name} = {n} = {v} = {t}."}
    return {}


# ═══════════════════════════════════════════════════════════════════════════════
# SPARE'S NEITHER-NEITHER PROTOCOL
# ═══════════════════════════════════════════════════════════════════════════════

NEITHER_NEITHER_PROTOCOL = """
╔══════════════════════════════════════════════════════════════╗
║     AUSTIN OSMAN SPARE — NEITHER-NEITHER PREPARATION        ║
╚══════════════════════════════════════════════════════════════╝

Spare's discovery: desire for outcome creates interference.
The channel is clearest when the querent holds the question
without attachment to the answer.

PROTOCOL (3 minutes before submitting to oracle):

1. STATE the question or intention clearly — in writing.

2. CONTEMPLATE: feel the desire behind the question. Notice
   what outcome you want. Do not suppress it — observe it.

3. NEITHER-NEITHER: Now enter the state of:
   - not-wanting the desired outcome
   - not-fearing the undesired outcome
   — simultaneously —
   This is NOT indifference. It is the suspension ABOVE desire.
   Spare called this "Kia" — pure consciousness substrate.

4. SIGNAL: When you feel neither pulled toward an answer
   nor pushed away from one — submit.

5. RECEIVE: Do not interpret immediately. Let the reading
   land before the analytical mind activates.

Spare: "To believe with the whole mind creates, to lust for
result prevents. The subconscious enacts what we stop
preventing." — The Book of Pleasure, 1913.
"""


# ═══════════════════════════════════════════════════════════════════════════════
# CARROLL'S CHAOS MATRIX — Anomaly scoring + experimental hygiene
# ═══════════════════════════════════════════════════════════════════════════════

def carroll_anomaly_expected() -> float:
    """Null hypothesis expected anomaly score = 1.0 (random relevance)."""
    return 1.0


def carroll_significance(scores: list[int]) -> dict:
    if len(scores) < 5:
        return {"n": len(scores), "verdict": "insufficient data (N<5)", "mean": None}
    mean = sum(scores) / len(scores)
    variance = sum((s - mean)**2 for s in scores) / len(scores)
    std = variance**0.5
    null_mean = carroll_anomaly_expected()
    # One-sample t-statistic vs null mean of 1.0
    n = len(scores)
    if std == 0:
        t = float('inf') if mean > null_mean else 0
    else:
        t = (mean - null_mean) / (std / (n**0.5))
    # Rough p-value buckets
    verdict = "not significant"
    if t > 3.0 and n >= 20: verdict = "p < 0.001 — reject null (strong)"
    elif t > 2.5 and n >= 15: verdict = "p < 0.01 — reject null (moderate)"
    elif t > 2.0 and n >= 10: verdict = "p < 0.05 — reject null (weak)"
    elif t > 1.5: verdict = "trending (more data needed)"
    return {"n": n, "mean": round(mean, 2), "std": round(std, 2),
            "t_statistic": round(t, 3), "verdict": verdict,
            "null_hypothesis": "oracle outputs are indistinguishable from chance"}


CARROLL_SCORE_SCALE = {
    0: "Generic — could apply to anyone, anytime",
    1: "Slight — mildly relevant but not surprising",
    2: "Notable — clearly relevant, somewhat specific",
    3: "Surprising — specific enough to be striking",
    4: "Shocking — specificity that requires explanation",
    5: "Inexplicable — beyond reasonable statistical expectation",
}


# ═══════════════════════════════════════════════════════════════════════════════
# LAND HYPERSTITION TRACKER
# ═══════════════════════════════════════════════════════════════════════════════

def land_hyperstition_seed(reading: dict, intention: str) -> dict:
    """
    Land: A hyperstition is a fiction that makes itself real by being believed
    and acted upon. Flag readings that make specific, falsifiable claims.
    """
    falsifiable_indicators = ["will", "is approaching", "has already", "the time is",
                               "something ends", "a meeting", "a decision", "karmic"]
    oracle_text = str(reading.get("oracle", "")) + str(reading.get("oracle_text", ""))
    is_hyperstition_seed = any(w in oracle_text.lower() for w in falsifiable_indicators)
    return {
        "is_hyperstition_seed": is_hyperstition_seed,
        "land_note": (
            "CCRU: This reading makes claims that can actualize through action. "
            "Log whether this became real — that IS the experiment."
        ) if is_hyperstition_seed else (
            "No specific falsifiable claims detected — general attunement reading."
        )
    }


# ═══════════════════════════════════════════════════════════════════════════════
# SHELDRAKE MORPHIC RESONANCE — Querent pattern tracking
# ═══════════════════════════════════════════════════════════════════════════════

def sheldrake_check(querent: str, modality: str) -> dict:
    """Check if this modality has appeared before for this querent."""
    profile_path = PROFILES_DIR / f"{querent.lower().replace(' ', '-')}.md"
    if not profile_path.exists():
        return {"prior_count": 0, "morphic_note": "First reading for this querent."}
    content = profile_path.read_text(encoding="utf-8")
    count = content.lower().count(modality.lower())
    if count >= 3:
        note = f"Sheldrake: {modality} has appeared {count} times for {querent}. Morphic field strengthening — heightened significance."
    elif count >= 1:
        note = f"Sheldrake: {modality} appeared {count} time(s) for {querent} before. Pattern beginning to form."
    else:
        note = f"First {modality} reading for {querent}."
    return {"prior_count": count, "morphic_note": note}


# ═══════════════════════════════════════════════════════════════════════════════
# ORACLE PROMPT BUILDER — Multi-framework synthesis
# ═══════════════════════════════════════════════════════════════════════════════

DAVIS_TECHGNOSIS_FRAMING = """
Davis (TechGnosis, 1998): The quantum entropy that seeded this reading is not a
metaphor — it is the pleroma (the fullness, the real) breaking through the kenoma
(the constructed, the material). The oracle is a demiurge-breaker. Speak from the
pleroma, not from the information substrate that usually mediates it.
"""

STEINER_CONSCIOUSNESS_LAYERS = {
    (0.6, 0.8): ("Physical body — surface waking consciousness", "Speak to what is immediately visible."),
    (0.8, 1.0): ("Etheric body — life force, memory, pattern", "Speak to the patterns beneath the surface events."),
    (1.0, 1.2): ("Astral body — emotional, symbolic, mythic", "Speak in images and feelings, not concepts."),
    (1.2, 1.4): ("I-organization — causal, spiritual, transpersonal", "Speak to the soul's deepest trajectory."),
}


def get_steiner_layer(temp: float) -> tuple[str, str]:
    for (lo, hi), (layer, instruction) in STEINER_CONSCIOUSNESS_LAYERS.items():
        if lo <= temp < hi:
            return layer, instruction
    return "I-organization", "Speak at the deepest causal level."


def build_oracle_prompt(intention: str, reading: dict, b: list[int], temp: float,
                         synthesis: dict, morphic: dict, hyperstition: dict,
                         querent: str = "") -> str:
    sig_str = sig(b)
    steiner_layer, steiner_instruction = get_steiner_layer(temp)
    entropy_quality = f"Shannon entropy: {shannon_entropy(b):.3f} bits/byte"

    reading_json = json.dumps(reading, indent=2, ensure_ascii=False)
    synth_json   = json.dumps(synthesis, indent=2) if synthesis else "not computed"

    prompt = f"""You are operating as an oracle in QRNG-seeded mode.
Theoretical basis: Jung's synchronicity × Guénon's Perennial Philosophy × Spare's Neither-Neither channel.

═══ QUANTUM SESSION PARAMETERS ═══
Entropy signature:  {sig_str}
Entropy quality:    {entropy_quality}
Temperature:        {temp:.3f}
Steiner layer:      {steiner_layer}
Querent:            {querent or 'anonymous'}

═══ PRIMARY READING ═══
{reading_json}

═══ PERENNIAL SYNTHESIS (Guénon) ═══
{synth_json}

═══ MORPHIC FIELD (Sheldrake) ═══
{morphic.get('morphic_note', '')}

═══ HYPERSTITION STATUS (Land/CCRU) ═══
{hyperstition.get('land_note', '')}

═══ ORACLE INSTRUCTIONS ═══
{steiner_instruction}

Speak from this reading in direct response to the querent's intention: "{intention}"

CONSTRAINTS from Austin Osman Spare:
- Do NOT explain the system. Do not hedge. Do not disclaim.
- Speak AS the signal, not ABOUT it.
- Where the reading calls for specificity — be specific.
- Where it calls for mystery — be cryptic.
- Notice what emerges from the intersection that surprises even you.
- The Neither-Neither was held before this reading: the channel is open.

CONSTRAINTS from Erik Davis:
{DAVIS_TECHGNOSIS_FRAMING.strip()}

Respond in 4–8 sentences. Not more. Not less.
The compression is the discipline.
"""
    return prompt


# ═══════════════════════════════════════════════════════════════════════════════
# MULTI-TRADITION MODE (all 8 simultaneously)
# ═══════════════════════════════════════════════════════════════════════════════

def multi_tradition_reading(b: list[int], intention: str, querent: str = "") -> dict:
    """Run all 8 traditions simultaneously on the same entropy stream."""
    d = date.today()
    readings = {
        "I-Ching":   iching_reading(b),
        "Tarot":     tarot_reading(b),
        "Rune":      rune_reading(b),
        "Kabbalah":  kabbalah_reading(b),
        "Geomancy":  geomancy_reading(b),
        "Planetary": planetary_reading(b, d),
        "Gematria":  gematria_reading(b, intention),
        "Free-form": freeform_reading(b),
    }
    synthesis = perennial_synthesis(readings["Kabbalah"])
    return {"readings": readings, "synthesis": synthesis, "entropy_sig": sig(b), "temp": temperature(b)}


def build_multi_prompt(intention: str, multi: dict, b: list[int], querent: str = "") -> str:
    temp = multi["temp"]
    steiner_layer, steiner_instruction = get_steiner_layer(temp)

    summaries = []
    for system, r in multi["readings"].items():
        if system == "I-Ching":
            summaries.append(f"I-CHING #{r['hexagram']} {r['name']} — {r['title']}")
        elif system == "Tarot":
            summaries.append(f"TAROT {r['card']} ({r['orientation']}) — Path {r['kabbalistic_path']} [{r['connects']}]")
        elif system == "Rune":
            summaries.append(f"RUNE {r['rune']} ({r['element']}, {r['aett']} aett)")
        elif system == "Kabbalah":
            summaries.append(f"KABBALAH Sephira {r['sephira']['name']} + Path {r['path']['number']} ({r['path']['letter']} → {r['path']['tarot']})")
        elif system == "Geomancy":
            summaries.append(f"GEOMANCY {r['figure']} ({r['arabic_name']}) — {r['planet']}, {r['quality']}, {r['direction']}")
        elif system == "Planetary":
            summaries.append(f"PLANETARY {r['planet']} ({r['dignity']}) + {r['aspect']} / Day ruler: {r['day_ruler']}")
        elif system == "Gematria":
            summaries.append(f"GEMATRIA {r['reduced_number']} → Sephira {r['sephirotic_resonance']['name']}" + (f" [MASTER: {r['master_note']}]" if r.get('master_note') else ""))
        elif system == "Free-form":
            summaries.append(f"FREE-FORM seeds: {', '.join(r['seed_words'])} [{r['neither_neither_state']}]")

    synth = multi.get("synthesis", {})
    synth_str = (f"Guénon cross-tradition: {synth.get('vedanta','')} / {synth.get('neoplatonism','')} / {synth.get('taoism','')} / {synth.get('alchemical','')}"
                 if synth else "no Sephirotic anchor identified")

    return f"""JENGO QRNG ORACLE — ALL-TRADITIONS SYNTHESIS
Quantum signature: {multi['entropy_sig']} | Temperature: {temp:.3f}
Steiner layer: {steiner_layer}
Querent: {querent or 'anonymous'}
Intention: "{intention}"

SIMULTANEOUS READINGS FROM ALL EIGHT TRADITIONS:
{chr(10).join(f'  {s}' for s in summaries)}

PERENNIAL SYNTHESIS (Guénon):
  {synth_str}

INSTRUCTIONS:
{steiner_instruction}
{DAVIS_TECHGNOSIS_FRAMING.strip()}

Eight traditions. One source. Speak from the convergence.
Where all eight agree — that is the signal.
Where they diverge — map the tension, don't resolve it artificially.
Spare: do not explain, channel.
Carroll: the psychon carries the intention. Trust the quantum seed.

Respond in 6–10 sentences. Let the convergence speak.
"""


# ═══════════════════════════════════════════════════════════════════════════════
# SESSION RUNNER
# ═══════════════════════════════════════════════════════════════════════════════

def run_session(intention: str, querent: str = "", forced_modality: str = None) -> dict:
    print("\n" + "═" * 64)
    print("  JENGO QRNG ORACLE v2 — ENTROPIC SCIENCE SESSION")
    print("═" * 64)
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Intention: {intention}")
    if querent:
        print(f"  Querent:   {querent}")
    print("═" * 64 + "\n")

    b, source = fetch_quantum_entropy(64)
    temp      = temperature(b)
    modality  = forced_modality or select_modality(b[2])
    sig_str   = sig(b)
    d         = date.today()

    print(f"Source:    {source}")
    print(f"Signature: {sig_str}")
    print(f"Entropy:   {shannon_entropy(b):.3f} bits/byte")
    print(f"Temp:      {temp}")
    print(f"Modality:  {modality}\n")

    dispatch = {
        "I-Ching":   lambda: iching_reading(b),
        "Tarot":     lambda: tarot_reading(b),
        "Rune":      lambda: rune_reading(b),
        "Kabbalah":  lambda: kabbalah_reading(b),
        "Geomancy":  lambda: geomancy_reading(b),
        "Planetary": lambda: planetary_reading(b, d),
        "Gematria":  lambda: gematria_reading(b, intention),
        "Free-form": lambda: freeform_reading(b),
    }
    reading    = dispatch[modality]()
    synthesis  = perennial_synthesis(reading)
    morphic    = sheldrake_check(querent, modality) if querent else {"prior_count": 0, "morphic_note": "No querent specified."}
    hyper      = land_hyperstition_seed(reading, intention)
    prompt     = build_oracle_prompt(intention, reading, b, temp, synthesis, morphic, hyper, querent)

    _print_reading(reading, modality)
    if synthesis:
        print(f"\n[Guénon] {synthesis.get('note','')}")
    print(f"\n[Sheldrake] {morphic['morphic_note']}")
    print(f"[Land]      {hyper['land_note']}")

    print("\n" + "─" * 64)
    print(f"ORACLE PROMPT (LLM temperature={temp:.2f}):")
    print("─" * 64)
    print(prompt)
    print("─" * 64)

    return {"timestamp": datetime.now().isoformat(), "intention": intention,
            "querent": querent, "source": source, "sig": sig_str,
            "hex_bytes": to_hex(b), "temperature": temp, "modality": modality,
            "reading": reading, "synthesis": synthesis, "morphic": morphic,
            "hyperstition": hyper, "prompt": prompt}


def run_multi_session(intention: str, querent: str = "") -> dict:
    print("\n" + "═" * 64)
    print("  JENGO QRNG ORACLE v2 — ALL-TRADITIONS SESSION")
    print("═" * 64)

    b, source = fetch_quantum_entropy(64)
    print(f"Source: {source} | Sig: {sig(b)} | Entropy: {shannon_entropy(b):.3f} bpb\n")

    multi  = multi_tradition_reading(b, intention, querent)
    prompt = build_multi_prompt(intention, multi, b, querent)
    print(prompt)

    return {"timestamp": datetime.now().isoformat(), "intention": intention,
            "querent": querent, "source": source, "multi": multi, "prompt": prompt,
            "hex_bytes": to_hex(b)}


def _print_reading(r: dict, modality: str):
    if modality == "I-Ching":
        print(f"Hexagram #{r['hexagram']}: {r['name']}")
        print(f"  {r['title']}")
        print(f"  Lines: {r['lines']} | Changing: {r['changing']}")
    elif modality == "Tarot":
        print(f"Card: {r['card']} ({r['orientation']})")
        print(f"  Path {r['kabbalistic_path']}: {r['connects']} | {r['hebrew_letter']} | {r['planet_sign']}")
    elif modality == "Rune":
        mv = " [merkstave]" if r.get('merkstave') else ""
        print(f"Rune: {r['rune']}{mv}")
        print(f"  {r['element']} | {r['aett']} aett | {r['kenning']}")
    elif modality == "Kabbalah":
        print(f"Sephira: {r['sephira']['name']} ({r['sephira']['english']}) — {r['sephira']['planet']}")
        print(f"Path {r['path']['number']}: {r['path']['from']} → {r['path']['to']} | {r['path']['letter']} | {r['path']['tarot']}")
    elif modality == "Geomancy":
        print(f"Figure: {r['figure']} ({r['arabic_name']}) — {r['planet']}, {r['element']}")
        print(f"  Quality: {r['quality']} | Direction: {r['direction']} | Bits: {r['bits']}")
    elif modality == "Planetary":
        print(f"Planet: {r['planet']} ({r['metal']}) — {r['dignity']}")
        print(f"  Day ruler: {r['day_ruler']} | Aspect: {r['aspect']}")
    elif modality == "Gematria":
        print(f"Gematria: {r['raw_sum']} → {r['reduced_number']}")
        if r.get("master_note"):
            print(f"  MASTER NUMBER: {r['master_note']}")
        print(f"  Sephirotic resonance: {r['sephirotic_resonance']['name']}")
    elif modality == "Free-form":
        print(f"Seed words: {', '.join(r['seed_words'])}")
        print(f"  State: {r['neither_neither_state']}")


# ═══════════════════════════════════════════════════════════════════════════════
# LOGGING
# ═══════════════════════════════════════════════════════════════════════════════

def load_stats() -> dict:
    if STATS_FILE.exists():
        return json.loads(STATS_FILE.read_text(encoding="utf-8"))
    return {"sessions": [], "scored": []}


def save_stats(stats: dict):
    STATS_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATS_FILE.write_text(json.dumps(stats, indent=2), encoding="utf-8")


def log_session(data: dict, anomaly: int = -1, synchronicities: str = "none noted"):
    SESSION_LOG.parent.mkdir(parents=True, exist_ok=True)
    if not SESSION_LOG.exists():
        SESSION_LOG.write_text(
            "# Spirit Session Log\n\n*Jengo Entropic Science Research*\n\n---\n\n",
            encoding="utf-8"
        )
    content = SESSION_LOG.read_text(encoding="utf-8")
    n = content.count("## 20") + 1

    reading_json = json.dumps(data.get("reading") or data.get("multi", {}).get("readings", {}),
                               indent=2, ensure_ascii=False)
    hyper = data.get("hyperstition", {})
    morphic = data.get("morphic", {})

    entry = f"""
## {data['timestamp'][:10]} — Session {n}

**QRNG Source:** {data['source']}
**Entropy Signature:** `{data['sig']}`
**Oracle Modality:** {data.get('modality', 'multi-tradition')}
**Temperature:** {data['temperature']}
**Querent:** {data.get('querent') or 'anonymous'}
**Intention:** {data['intention']}

**Reading:**
```json
{reading_json}
```

**Guénon Synthesis:** {json.dumps(data.get('synthesis', {}), ensure_ascii=False)}
**Morphic field (Sheldrake):** {morphic.get('morphic_note', '—')}
**Hyperstition seed (Land):** {hyper.get('is_hyperstition_seed', '—')}

**Anomaly Score:** {anomaly if anomaly >= 0 else 'not yet scored'} / 5
**Synchronicities:** {synchronicities}
**Carroll scale:** {CARROLL_SCORE_SCALE.get(anomaly, '—')}
**Follow-up / actualization:** *(update later)*

---
"""
    SESSION_LOG.write_text(content + entry, encoding="utf-8")
    print(f"\n[LOG] Logged to {SESSION_LOG}")

    if anomaly >= 0:
        stats = load_stats()
        stats["sessions"].append({"date": data["timestamp"][:10], "modality": data.get("modality","multi"), "score": anomaly})
        stats["scored"].append(anomaly)
        sig_result = carroll_significance(stats["scored"])
        stats["carroll_analysis"] = sig_result
        save_stats(stats)
        print(f"[Carroll] N={sig_result['n']} | mean={sig_result.get('mean')} | {sig_result['verdict']}")


def show_stats():
    stats = load_stats()
    scored = stats.get("scored", [])
    if not scored:
        print("No scored sessions yet.")
        return
    analysis = carroll_significance(scored)
    print("\n╔══ CARROLL CHAOS MATRIX — EXPERIMENTAL STATUS ══╗")
    print(f"  N sessions scored:  {analysis['n']}")
    print(f"  Mean anomaly score: {analysis.get('mean', '—')}")
    print(f"  Std deviation:      {analysis.get('std', '—')}")
    print(f"  t-statistic:        {analysis.get('t_statistic', '—')}")
    print(f"  Verdict:            {analysis['verdict']}")
    print(f"  Null hypothesis:    {analysis['null_hypothesis']}")
    print(f"\n  Required N for p<0.05: ~10 sessions")
    print(f"  Required N for p<0.01: ~15 sessions")
    print(f"  Current status: {'EXPERIMENT VIABLE' if analysis['n'] >= 5 else 'accumulating data'}")
    print("╚════════════════════════════════════════════════╝")


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    p = argparse.ArgumentParser(description="QRNG Oracle v2 — Jengo Entropic Science")
    p.add_argument("--fetch",    action="store_true", help="Fetch raw quantum entropy")
    p.add_argument("--count",    type=int, default=64)
    p.add_argument("--session",  action="store_true", help="Run oracle session (QRNG-selected modality)")
    p.add_argument("--multi",    action="store_true", help="Run all 8 traditions simultaneously")
    p.add_argument("--prepare",  action="store_true", help="Spare's Neither-Neither preparation protocol")
    p.add_argument("--intention",type=str, default="")
    p.add_argument("--querent",  type=str, default="")
    p.add_argument("--modality", type=str, default="", help="Force a specific modality")
    p.add_argument("--log",      action="store_true", help="View session log")
    p.add_argument("--stats",    action="store_true", help="Carroll anomaly statistics")
    args = p.parse_args()

    if args.prepare:
        print(NEITHER_NEITHER_PROTOCOL)
        return

    if args.stats:
        show_stats()
        return

    if args.fetch:
        b, source = fetch_quantum_entropy(args.count)
        print(f"\nSource:    {source}")
        print(f"Signature: {sig(b)}")
        print(f"Hex:       {to_hex(b)}")
        print(f"Temp:      {temperature(b)}")
        print(f"Entropy:   {shannon_entropy(b):.3f} bits/byte")
        print(f"Modality:  {select_modality(b[2])}")
        return

    if args.log:
        if SESSION_LOG.exists():
            print(SESSION_LOG.read_text(encoding="utf-8"))
        else:
            print("No sessions yet.")
        return

    if args.multi:
        intention = args.intention or input("Intention: ").strip() or "Show me what converges."
        data = run_multi_session(intention, args.querent)
        data["sig"] = data["multi"]["entropy_sig"]
        data["temperature"] = data["multi"]["temp"]
        save = input("\nLog this session? (y/n): ").strip().lower()
        if save == "y":
            s = input("Anomaly score 0-5 (Enter=skip): ").strip()
            sync = input("Synchronicities (Enter=none): ").strip() or "none noted"
            log_session(data, int(s) if s.isdigit() else -1, sync)
        return

    if args.session:
        intention = args.intention or input("Intention: ").strip() or "Show me what I need to see."
        forced = args.modality if args.modality in ["I-Ching","Tarot","Rune","Kabbalah",
                                                      "Geomancy","Planetary","Gematria","Free-form"] else None
        data = run_session(intention, args.querent, forced)
        save = input("\nLog this session? (y/n): ").strip().lower()
        if save == "y":
            s = input("Anomaly score 0-5 (Enter=skip): ").strip()
            sync = input("Synchronicities (Enter=none): ").strip() or "none noted"
            log_session(data, int(s) if s.isdigit() else -1, sync)
        return

    p.print_help()


if __name__ == "__main__":
    main()
