# QRNG Oracle v2  -  PowerShell Implementation
# Jengo Entropic Science Infrastructure
#
# Eight integrated divination systems seeded by quantum vacuum fluctuations.
#
# Theoretical architecture:
#   Jung       -  synchronicity as acausal connecting principle
#   Guenon     -  Perennial Philosophy: all traditions describe the same structure
#   Spare      -  Neither-Neither: desire-paradox clears the channel
#   Carroll    -  Chaos Matrix: psychon model, anomaly scoring
#   Land/CCRU  -  Hyperstition: oracle fictions that make themselves real
#   Sheldrake  -  Morphic resonance: repeated patterns strengthen over sessions
#   Davis      -  TechGnosis: quantum entropy as pleroma breaking through kenoma
#   Steiner    -  Consciousness layers: temperature maps to etheric/astral depth
#
# Usage:
#   .\qrng-oracle.ps1 -Session -Intention "..."
#   .\qrng-oracle.ps1 -Multi -Intention "..."
#   .\qrng-oracle.ps1 -Prepare
#   .\qrng-oracle.ps1 -Fetch
#   .\qrng-oracle.ps1 -Stats
#   .\qrng-oracle.ps1 -Log

param(
    [switch]$Fetch,
    [switch]$Session,
    [switch]$Multi,
    [switch]$Prepare,
    [switch]$Log,
    [switch]$Stats,
    [int]$Count = 64,
    [string]$Intention = "",
    [string]$Querent   = "",
    [string]$Modality  = ""
)

$JENGO_ROOT   = if ($env:JENGO_ROOT) { $env:JENGO_ROOT } else { "<jengo-root>" }
$SESSION_LOG  = Join-Path $JENGO_ROOT "jengo-knowledge-private\spirit-sessions\session-log.md"
$PROFILES_DIR = Join-Path $JENGO_ROOT "jengo-knowledge-private\spirit-sessions\profiles"
$STATS_FILE   = Join-Path $JENGO_ROOT "jengo-knowledge-private\spirit-sessions\anomaly-stats.json"

# ── QRNG Fetch ────────────────────────────────────────────────────────────────

function Get-QuantumEntropy {
    param([int]$n = 64)
    Write-Host "[QRNG] Attempting ANU (photon vacuum fluctuations)..." -ForegroundColor Cyan
    try {
        $url  = "https://qrng.anu.edu.au/API/jsonI.php?length=$n&type=uint8"
        $resp = Invoke-RestMethod -Uri $url -TimeoutSec 10 -ErrorAction Stop
        if ($resp.success -and $resp.data) {
            Write-Host "[QRNG] ANU: $($resp.data.Count) quantum bytes" -ForegroundColor Green
            return @{ Bytes = [int[]]$resp.data; Source = "ANU Quantum Random Numbers (photon vacuum fluctuations)" }
        }
    } catch { Write-Host "[QRNG] ANU failed: $($_.Exception.Message)" -ForegroundColor Yellow }

    Write-Host "[QRNG] Attempting random.org (atmospheric noise)..." -ForegroundColor Cyan
    try {
        $url  = "https://www.random.org/integers/?num=$n&min=0&max=255&col=1&base=10&format=plain&rnd=new"
        $text = (Invoke-WebRequest -Uri $url -TimeoutSec 10 -UseBasicParsing -ErrorAction Stop).Content.Trim()
        $bytes = $text -split "`n" | Where-Object { $_ -match '^\d+$' } | ForEach-Object { [int]$_ }
        Write-Host "[QRNG] random.org: $($bytes.Count) bytes" -ForegroundColor Green
        return @{ Bytes = [int[]]$bytes; Source = "random.org (atmospheric noise)" }
    } catch { Write-Host "[QRNG] random.org failed: $($_.Exception.Message)" -ForegroundColor Yellow }

    Write-Host "[QRNG] Hardware RNG fallback (CryptoRNG)" -ForegroundColor Yellow
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    $buf = New-Object byte[] $n
    $rng.GetBytes($buf)
    $rng.Dispose()
    return @{ Bytes = [int[]]$buf; Source = ".NET CryptoRNG (hardware entropy fallback)" }
}

function Get-Signature { param([int[]]$b); return ($b[0..7] | ForEach-Object { $_.ToString("X2") }) -join "" }
function Get-HexBytes  { param([int[]]$b); return ($b | ForEach-Object { $_.ToString("x2") }) -join "" }

function Get-Temperature {
    param([int[]]$b)
    $val = ($b[0] * 256 + $b[1]) / 65535.0
    return [Math]::Round(0.6 + $val * 0.8, 3)
}

function Get-ShannonEntropy {
    param([int[]]$b)
    $counts = @{}
    foreach ($x in $b) { $counts[$x] = ($counts[$x] -as [int]) + 1 }
    $n = $b.Count
    $h = 0.0
    foreach ($c in $counts.Values) {
        $p = $c / $n
        $h -= $p * [Math]::Log($p, 2)
    }
    return [Math]::Round($h, 3)
}

function Select-Modality {
    param([int]$byte)
    $idx = [Math]::Floor($byte / 32)  # top 3 bits → 0-7
    return @("I-Ching","Tarot","Rune","Kabbalah","Geomancy","Planetary","Gematria","Free-form")[$idx]
}

function Get-SteinerLayer {
    param([double]$temp)
    if ($temp -lt 0.8) { return @("Physical body  -  surface waking consciousness", "Speak to what is immediately visible.") }
    if ($temp -lt 1.0) { return @("Etheric body  -  life force, memory, pattern", "Speak to the patterns beneath the surface events.") }
    if ($temp -lt 1.2) { return @("Astral body  -  emotional, symbolic, mythic", "Speak in images and feelings, not concepts.") }
    return @("I-organization  -  causal, spiritual, transpersonal", "Speak to the soul's deepest trajectory.")
}

# ── Oracle System I: I-Ching ──────────────────────────────────────────────────

$ICHING = @{
    1=@("乾 Qian","The Creative","Heaven, pure yang. Act without hesitation  -  conditions will not improve by waiting.")
    2=@("坤 Kun","The Receptive","Earth, pure yin. Receive rather than initiate. The mare's power lies in yielding.")
    3=@("屯 Zhun","Difficulty at the Beginning","The sprout forcing through earth. Initial chaos is formation, not failure.")
    4=@("蒙 Meng","Youthful Folly","The spring doesn't know where it flows. Seek the teacher. Beginner's mind.")
    5=@("需 Xu","Waiting","Clouds before rain. Wait with inner certainty, not anxious hesitation.")
    6=@("讼 Song","Conflict","Heaven and water in opposite directions. Meet halfway before escalation.")
    7=@("师 Shi","The Army","Organized force. The general who knows when not to fight wins.")
    8=@("比 Bi","Holding Together","Which bonds are genuine, which expedient? Gather those who truly belong.")
    9=@("小畜 Xiao Chu","Small Taming","Small restraint. Accumulate quietly  -  force achieves nothing now.")
    10=@("履 Lu","Treading","Proximity to something powerful. Step with full attention.")
    11=@("泰 Tai","Peace","Heaven and Earth interpenetrating. This moment of harmony is real. Act from it.")
    12=@("否 Pi","Standstill","Blockage. Preserve inner work. Don't expose it.")
    13=@("同人 Tong Ren","Fellowship","Genuine community requires transparency of motive.")
    14=@("大有 Da You","Great Possession","Abundance rightfully held. What you have was given to serve others.")
    15=@("谦 Qian","Modesty","Genuine humility  -  not performance of it  -  draws all things upward.")
    16=@("豫 Yu","Enthusiasm","Inspire by resonance, not force. The drum calls the dancers.")
    17=@("随 Sui","Following","The time commands  -  follow what serves the moment.")
    18=@("蛊 Gu","Work on the Decayed","What was corrupted by neglect. An inheritance problem  -  yours to repair.")
    19=@("临 Lin","Approach","Something great is approaching. The appointed time is near.")
    20=@("观 Guan","Contemplation","Observe from the elevated vantage. What do you actually see?")
    21=@("噬嗑 Shi He","Biting Through","One obstacle blocks union  -  remove it decisively.")
    22=@("贲 Bi","Grace","Beauty serves function. Do not mistake form for substance.")
    23=@("剥 Bo","Splitting Apart","The time of dissolution. Do not halt the falling. Withdraw and conserve.")
    24=@("复 Fu","Return","First return of light. One yang line at the bottom. The turning point is here.")
    25=@("无妄 Wu Wang","Innocence","Act without calculating outcomes. Pure intention has its own protection.")
    26=@("大畜 Da Xu","Great Taming","Great power held in reserve. Restraint IS accumulated force.")
    27=@("颐 Yi","Nourishment","What do you put into your mouth? What words do you speak?")
    28=@("大过 Da Guo","Great Exceeding","The ridgepole bends. Extraordinary action is required and possible.")
    29=@("坎 Kan","The Abysmal","Danger repeated. Water flows through because it does not stop. Keep moving.")
    30=@("离 Li","The Clinging","Clarity that clings to what is bright is not dependence  -  it is wisdom.")
    31=@("咸 Xian","Influence","Mutual attraction without agenda. Receptivity magnetizes.")
    32=@("恒 Heng","Duration","Constancy is not rigidity  -  the tree that bends but holds its root.")
    33=@("遁 Dun","Retreat","Strategic withdrawal is active. The wise know when ground is no longer tenable.")
    34=@("大壮 Da Zhuang","Great Power","Power at maximum. Right timing is the discipline.")
    35=@("晋 Jin","Progress","Clear progress, rapid advance. Move forward without hesitation.")
    36=@("明夷 Ming Yi","Darkening of Light","Preserve inner light during outer darkness.")
    37=@("家人 Jia Ren","The Family","Right order in household and team. What role is yours?")
    38=@("睽 Kui","Opposition","In small things, fortune. Major joint action: wait.")
    39=@("蹇 Jian","Obstruction","Real obstacle. The path through is through yourself.")
    40=@("解 Xie","Deliverance","Storm breaks and clears. Move swiftly  -  the window is now.")
    41=@("损 Sun","Decrease","Sincerity compensates for reduced outer resources.")
    42=@("益 Yi","Increase","The time favors the great crossing. Act generously; it compounds.")
    43=@("夬 Guai","Breakthrough","Almost through. One dark line remains. Truth spoken in the right assembly.")
    44=@("姤 Gou","Coming to Meet","Something approaches. Do not mistake compliance for alliance.")
    45=@("萃 Cui","Gathering","Gathering around a center. Who and what are you gathering?")
    46=@("升 Sheng","Pushing Upward","Gradual sure ascent. No fanfare  -  just consistent growth.")
    47=@("困 Kun","Oppression","Exhaustion and entrapment. Words accomplish nothing now. Inner work only.")
    48=@("井 Jing","The Well","The source is inexhaustible  -  but use proper vessels.")
    49=@("革 Ge","Revolution","Revolution whose time has come is the completion of what was already ending.")
    50=@("鼎 Ding","The Cauldron","Transformation through culture and refinement. You are the cauldron. What are you cooking?")
    51=@("震 Zhen","The Arousing","Shock. After the shock  -  clarity and laughter. What you feared becomes teacher.")
    52=@("艮 Gen","Keeping Still","Complete stillness that precedes exact movement.")
    53=@("渐 Jian","Development","Slow ordered development is not delay  -  it is right timing.")
    54=@("归妹 Gui Mei","The Marrying Maiden","Serving within constraints without losing inner dignity.")
    55=@("丰 Feng","Abundance","Peak of fullness. Illuminate as far as possible while the sun is high.")
    56=@("旅 Lu","The Wanderer","Stranger in a strange land. Travel light. Form no lasting alliances from wandering.")
    57=@("巽 Xun","The Gentle","Gentle persistent influence. The wind that hollows stone.")
    58=@("兑 Dui","The Joyous","Joy of real contact  -  not entertainment. This is nourishing.")
    59=@("涣 Huan","Dispersion","Dissolve rigidity. The boat crosses when the ice breaks.")
    60=@("节 Jie","Limitation","Limits are constitutive. What constraints are actually enabling you?")
    61=@("中孚 Zhong Fu","Inner Truth","Inner sincerity that reaches even beyond words.")
    62=@("小过 Xiao Guo","Small Exceeding","Stay low. Small excess, not great.")
    63=@("既济 Ji Ji","After Completion","All in order  -  but stay vigilant. Completion holds seeds of new disorder.")
    64=@("未济 Wei Ji","Before Completion","Not yet done. Almost there. This is potential, not failure.")
}

function Get-IChingReading {
    param([int[]]$b)
    $lv = @(6, 7, 9, 8)
    $lines = @()
    for ($i = 0; $i -lt 6; $i++) { $lines += $lv[$b[$i % $b.Count] % 4] }
    $bin = ($lines | ForEach-Object { if ($_ -in @(7,9)) { "1" } else { "0" } }) -join ""
    $n = ([Convert]::ToInt32($bin, 2) % 64) + 1
    $h = $ICHING[$n]
    $changing = @()
    for ($i = 0; $i -lt $lines.Count; $i++) { if ($lines[$i] -in @(6,9)) { $changing += ($i+1) } }
    return @{ System="I-Ching"; Hexagram=$n; Name=$h[0]; Title=$h[1]; Oracle=$h[2]; Lines=$lines; Changing=$changing; Binary=$bin }
}

# ── Oracle System II: Tarot (with Kabbalistic tree position) ──────────────────

$MAJOR_ARCANA = @(
    @("The Fool",         "Pure potential before manifestation  -  the zero point before the first act.", 11, "Kether-Chokmah",    "Aleph", "Air"),
    @("The Magician",     "Will directing all four elements. What tool are you not using?",             12, "Kether-Binah",      "Beth",  "Mercury"),
    @("High Priestess",   "What you cannot yet say but already know. The pillar between worlds.",        13, "Kether-Tiphareth",  "Gimel", "Moon"),
    @("The Empress",      "The body knows what the mind debates. Creation without agenda.",              14, "Chokmah-Binah",     "Daleth","Venus"),
    @("The Emperor",      "What requires your authority to hold it in place?",                          15, "Chokmah-Tiphareth", "Heh",   "Aries"),
    @("The Hierophant",   "What teaching are you inside of, seen or unseen?",                           16, "Chokmah-Chesed",    "Vav",   "Taurus"),
    @("The Lovers",       "Not romance  -  the irreversible bifurcation. What are you actually choosing?",17, "Binah-Tiphareth",   "Zayin", "Gemini"),
    @("The Chariot",      "Victory through inner discipline. Hold the reins without pulling.",          18, "Binah-Geburah",     "Cheth", "Cancer"),
    @("Strength",         "Soft power over the animal. What beast are you befriending?",                19, "Chesed-Geburah",    "Teth",  "Leo"),
    @("The Hermit",       "The light is for you alone until you find those who can receive it.",         20, "Chesed-Tiphareth",  "Yod",   "Virgo"),
    @("Wheel of Fortune", "You are not outside the cycle  -  you ARE the cycle.",                          21, "Chesed-Netzach",    "Kaph",  "Jupiter"),
    @("Justice",          "Cause and effect without moral overlay. What is the true ledger?",            22, "Geburah-Tiphareth", "Lamed", "Libra"),
    @("The Hanged Man",   "The voluntary inversion. What becomes visible when you stop fighting it?",    23, "Geburah-Hod",       "Mem",   "Water"),
    @("Death",            "Alchemical nigredo. What form must dissolve for the next to emerge?",        24, "Tiphareth-Netzach", "Nun",   "Scorpio"),
    @("Temperance",       "What are you integrating that seemed incompatible?",                          25, "Tiphareth-Yesod",   "Samekh","Sagittarius"),
    @("The Devil",        "The chains are already loose. What binds you that you choose not to release?",26,"Tiphareth-Hod",    "Ayin",  "Capricorn"),
    @("The Tower",        "The structure built on false foundation. The destruction is liberation.",      27, "Netzach-Hod",       "Peh",   "Mars"),
    @("The Star",         "Giving freely without agenda. Hope as practice, not as waiting.",              28, "Netzach-Yesod",     "Tzaddi","Aquarius"),
    @("The Moon",         "What emerges from the water is real but not literal. Trust the dark dream.",  29, "Netzach-Malkuth",   "Qoph",  "Pisces"),
    @("The Sun",          "Clarity without shadow. What has been hidden is not what you feared.",         30, "Hod-Yesod",         "Resh",  "Sun"),
    @("Judgement",        "Not condemnation  -  awakening as vocation. What are you deferring?",           31, "Hod-Malkuth",       "Shin",  "Fire"),
    @("The World",        "Not stasis  -  dynamic equilibrium. You have arrived here. Now what?",          32, "Yesod-Malkuth",     "Tav",   "Saturn/Earth")
)

function Get-TarotReading {
    param([int[]]$b)
    $idx  = $b[3] % $MAJOR_ARCANA.Count
    $card = $MAJOR_ARCANA[$idx]
    $rev  = $b[4] -gt 127
    return @{ System="Tarot"; Card=$card[0]; Orientation=if($rev){"reversed"}else{"upright"};
              Meaning=$card[1]; Path=$card[2]; Connects=$card[3]; Letter=$card[4]; Planet=$card[5] }
}

# ── Oracle System III: Elder Futhark (Poetic Eddas) ──────────────────────────

$FUTHARK = @(
    @("Fehu ᚠ",    "Fire",  "Freyr",   "Fee-cattle",     "Mobile wealth  -  what you give away and have more of. Where is your energy flowing outward?"),
    @("Uruz ᚢ",    "Earth", "Freyr",   "Aurochs",        "Primal force not yet shaped by will. Raw capacity preceding all technique."),
    @("Thurisaz ᚦ","Fire",  "Freyr",   "Thorn/Giant",    "The threshold guardian. Boundary force  -  something is protected here."),
    @("Ansuz ᚨ",   "Air",   "Freyr",   "Mouth of god",   "The divine breath shaping language. Inspiration  -  the word that creates. What needs to be spoken?"),
    @("Raidho ᚱ",  "Air",   "Freyr",   "Riding",         "Movement in right order. What is the rhythm of this?"),
    @("Kenaz ᚲ",   "Fire",  "Freyr",   "Torch",          "Creative fire that also burns. Knowledge as controlled warmth."),
    @("Gebo ᚷ",    "Air",   "Freyr",   "Gift",           "Sacred exchange  -  the gift that creates relationship. What does this gift bind?"),
    @("Wunjo ᚹ",   "Earth", "Freyr",   "Joy",            "Harmony of perfect belonging. Joy when every part is in its right place."),
    @("Hagalaz ᚺ", "Water", "Heimdall","Hail",           "The unavoidable disruption. It destroys form to reveal pattern beneath."),
    @("Nauthiz ᚾ", "Fire",  "Heimdall","Need",           "Necessity as teacher. The friction that generates heat. What can only be learned through lack?"),
    @("Isa ᛁ",     "Water", "Heimdall","Ice",            "Complete stillness. Not death  -  suspension before the thaw."),
    @("Jera ᛃ",    "Earth", "Heimdall","Year/Harvest",   "You cannot rush the harvest or delay it  -  only prepare. Right timing as the only timing."),
    @("Eihwaz ᛇ",  "All",   "Heimdall","Yew/Yggdrasil",  "The world-axis. Life and death wound together. You stand at the junction of worlds."),
    @("Perthro ᛈ", "Water", "Heimdall","Lot-cup",        "Fate as encounter with genuine randomness  -  the un-engineered moment."),
    @("Algiz ᛉ",   "Air",   "Heimdall","Elk-sedge",      "Protection through alertness, not armor. The elk-sedge cuts the careless hand."),
    @("Sowilo ᛊ",  "Fire",  "Heimdall","Sun/Wheel",      "Solar will, life force at maximum. Direct your will and it arrives."),
    @("Tiwaz ᛏ",   "Air",   "Tyr",     "Tyr/Pole star",  "Justice that costs the hand. Principle held at personal cost."),
    @("Berkano ᛒ", "Earth", "Tyr",     "Birch",          "Beginnings, birth, the protective enclosure of new life. What is gestating?"),
    @("Ehwaz ᛖ",   "Earth", "Tyr",     "Horse",          "Horse and rider as one  -  the partnership that exceeds either alone."),
    @("Mannaz ᛗ",  "Air",   "Tyr",     "Human/Self",     "The fully realized human as middle term between animal and divine. Know thyself  -  not as fixed, but as becoming."),
    @("Laguz ᛚ",   "Water", "Tyr",     "Lake/Water",     "Flow intelligence that finds the path without planning it. Trust the current."),
    @("Ingwaz ᛜ",  "Earth", "Tyr",     "Ing/Seed-god",   "The work is done inwardly  -  the seed contains the complete tree. Let it emerge."),
    @("Othala ᛟ",  "Earth", "Tyr",     "Ancestral land", "Not owned but belonging-to. What is your genuine inheritance?"),
    @("Dagaz ᛞ",   "Fire",  "Tyr",     "Dawn",           "The threshold moment of complete transformation. You are at the moment of crossing.")
)

function Get-RuneReading {
    param([int[]]$b)
    $idx  = $b[3] % $FUTHARK.Count
    $rune = $FUTHARK[$idx]
    $merkstave = $b[4] -gt 200
    return @{ System="Rune"; Rune=$rune[0]; Element=$rune[1]; Aett=$rune[2];
              Kenning=$rune[3]; Merkstave=$merkstave; Oracle=$rune[4] }
}

# ── Oracle System IV: Kabbalah Tree of Life (Guenon correspondences) ──────────

$SEPHIROTH = @(
    @("Kether",   "Crown",         1,  "Primum Mobile",  "Pure Being  -  I AM",
      "Guenon: The Principle preceding all manifestation.",
      "The absolute origin. Where does this situation touch its first cause?"),
    @("Chokmah",  "Wisdom",        2,  "Neptune/Zodiac", "Pure Will  -  the Father",
      "Guenon: The first real distinction  -  the act of knowing that creates the known.",
      "The primal impulse before form. Not the why  -  the pure what."),
    @("Binah",    "Understanding", 3,  "Saturn",         "Pure Form  -  the Mother",
      "Guenon: The limiting principle that makes manifestation possible.",
      "Something is being given shape. What is the container it needs?"),
    @("Chesed",   "Mercy",         4,  "Jupiter",        "Loving-kindness, expansion",
      "Guenon: The principle of preservation  -  cosmic generosity.",
      "What here wants to grow and be given freely?"),
    @("Geburah",  "Severity",      5,  "Mars",           "Judgment, purification",
      "Guenon: Necessary rigor preventing Chesed from dissipating into chaos.",
      "Purifying force, what must be cut away. Surgical precision in service of truth."),
    @("Tiphareth","Beauty",        6,  "Sun",            "Harmony, the Heart",
      "Guenon: The mediating principle  -  the Heart of the tree, the Christ center.",
      "Where is the balance point that integrates all forces here?"),
    @("Netzach",  "Victory",       7,  "Venus",          "Desire, art, nature",
      "Guenon: The principle of instinct and feeling before conceptualization.",
      "What wants to emerge that the logical mind is editing out?"),
    @("Hod",      "Splendor",      8,  "Mercury",        "Logic, language, form",
      "Guenon: The principle of form and language  -  structure that transmits energy.",
      "What needs clear form, clear name, clear communication?"),
    @("Yesod",    "Foundation",    9,  "Moon",           "The unconscious, memory",
      "Guenon: The Astral Light  -  interface between above and below.",
      "What is the dream trying to tell the waking mind?"),
    @("Malkuth",  "Kingdom",       10, "Earth",          "Manifest reality, the body",
      "Guenon: Where the divine takes physical form. The Shekhinah.",
      "How does this manifest in actual behavior, matter, relationship?")
)

$PATHS = @(
    @(11,"Kether",   "Chokmah",   "Aleph","The Fool",        "Air",         "Pure leap from undifferentiation into first act of will."),
    @(12,"Kether",   "Binah",     "Beth", "The Magician",    "Mercury",     "Consciousness descending into form-giving."),
    @(13,"Kether",   "Tiphareth", "Gimel","High Priestess",  "Moon",        "The direct descent from the Absolute to the Heart. The silver cord."),
    @(14,"Chokmah",  "Binah",     "Daleth","The Empress",    "Venus",       "The great marriage of wisdom and understanding."),
    @(15,"Chokmah",  "Tiphareth", "Heh",  "The Emperor",     "Aries",       "Primal will descending into harmonized form."),
    @(16,"Chokmah",  "Chesed",    "Vav",  "The Hierophant",  "Taurus",      "Wisdom expressing through mercy and transmission."),
    @(17,"Binah",    "Tiphareth", "Zayin","The Lovers",      "Gemini",      "Form-principle meeting the harmonizing Heart. Conscious choice."),
    @(18,"Binah",    "Geburah",   "Cheth","The Chariot",     "Cancer",      "Understanding expressed as disciplining force."),
    @(19,"Chesed",   "Geburah",   "Teth", "Strength",        "Leo",         "Balance of mercy and severity  -  the horizontal bar. Inner integration."),
    @(20,"Chesed",   "Tiphareth", "Yod",  "The Hermit",      "Virgo",       "Divine love descending to the Heart through the smallest letter."),
    @(21,"Chesed",   "Netzach",   "Kaph", "Wheel of Fortune","Jupiter",     "Abundance flowing into desire and creation."),
    @(22,"Geburah",  "Tiphareth", "Lamed","Justice",         "Libra",       "Exact judgment serving beauty. The sword that discriminates."),
    @(23,"Geburah",  "Hod",       "Mem",  "The Hanged Man",  "Water",       "Sacrifice of lower mind for higher truth."),
    @(24,"Tiphareth","Netzach",   "Nun",  "Death",           "Scorpio",     "The Heart descending into desire  -  alchemical dissolution."),
    @(25,"Tiphareth","Yesod",     "Samekh","Temperance",     "Sagittarius", "The arrow aimed at the Sun. Heart reaching the Mirror."),
    @(26,"Tiphareth","Hod",       "Ayin", "The Devil",       "Capricorn",   "Shadow of Tiphareth  -  the Heart's descent into material intellect."),
    @(27,"Netzach",  "Hod",       "Peh",  "The Tower",       "Mars",        "Desire meeting intellect. The lightning that reveals."),
    @(28,"Netzach",  "Yesod",     "Tzaddi","The Star",       "Aquarius",    "Creative desire seeding the deep unconscious."),
    @(29,"Netzach",  "Malkuth",   "Qoph", "The Moon",        "Pisces",      "Desire crystallizing into matter through the dreaming body."),
    @(30,"Hod",      "Yesod",     "Resh", "The Sun",         "Sun",         "Intellect and unconscious under solar clarity."),
    @(31,"Hod",      "Malkuth",   "Shin", "Judgement",       "Fire",        "The last fire before manifestation  -  the call that activates matter."),
    @(32,"Yesod",    "Malkuth",   "Tav",  "The World",       "Saturn/Earth","The World descending into its own ground. Completion as foundation.")
)

function Get-KabbalahReading {
    param([int[]]$b)
    $si = $b[3] % 10
    $pi = $b[4] % 22
    $s = $SEPHIROTH[$si]
    $p = $PATHS[$pi]
    return @{
        System  = "Kabbalah"
        Sephira = @{ Name=$s[0]; English=$s[1]; Number=$s[2]; Planet=$s[3]; Quality=$s[4]; Guenon=$s[5]; Oracle=$s[6] }
        Path    = @{ Number=$p[0]; From=$p[1]; To=$p[2]; Letter=$p[3]; Tarot=$p[4]; Planet=$p[5]; Oracle=$p[6] }
    }
}

# ── Oracle System V: Geomancy (Evola / Ilm al-raml) ──────────────────────────

# Key: "Fire-Air-Water-Earth" as 4-element bit pattern (0=even, 1=odd)
$GEOMANCY = @{
    "0000" = @("Populus","Al-Jamaa","Water","Moon","Stable","Neither","Fullness as emptiness. No direction but much capacity.")
    "1111" = @("Via","Al-Tariq","Water","Moon","Mobile","Both","All gates open. No obstruction in any direction. What are you waiting for?")
    "0010" = @("Albus","Al-Bayad","Air","Mercury","Stable","Entering","Clarity, peace, white light of pure intellect. Discernment, not action.")
    "0110" = @("Conjunctio","Al-Aqd","Air","Mercury","Mobile","Both","Union, recovery of lost things. What has been separated that needs to reconnect?")
    "1010" = @("Puella","Al-Hilal","Water","Venus","Stable","Entering","Receptive beauty. Something lovely approaches  -  receive it, don't force it.")
    "0101" = @("Amissio","Al-Khasara","Earth","Venus","Mobile","Exiting","Something is leaving. Do not chase it. What passes was already complete.")
    "1000" = @("Fortuna Major","Al-Nasra","Fire","Sun","Stable","Entering","Great external success and protection. The sun is with you.")
    "0001" = @("Fortuna Minor","Al-Dakhal","Fire","Sun","Mobile","Exiting","Favorable but unstable. Move quickly while the window is open.")
    "1101" = @("Puer","Al-Humra","Fire","Mars","Mobile","Entering","Aggressive vitality, drive that doesn't know its own strength. Harness, don't suppress.")
    "1011" = @("Rubeus","Al-Hamra","Fire","Mars","Mobile","Exiting","Danger from passion or haste. The red heat that burns before it warms. Slow down.")
    "0111" = @("Acquisitio","Al-Qabdh","Air","Jupiter","Stable","Entering","Gain, material success, favorable reception. Reach for it  -  it is within range.")
    "1110" = @("Laetitia","Al-Farh","Fire","Jupiter","Mobile","Entering","Genuine joy, optimism. What would you do if you were certain it would work?")
    "1100" = @("Caput Draconis","Al-Ras","Earth","N.Node","Stable","Entering","Karmic entry. Something is beginning that carries deep obligation. Enter consciously.")
    "0011" = @("Cauda Draconis","Al-Dhanab","Fire","S.Node","Mobile","Exiting","Karmic completion. Something is ending that needed to end. Release without regret.")
    "1001" = @("Carcer","Al-Habs","Earth","Saturn","Stable","Neither","Restriction, delay  -  but also: containment as protection. What needs to be held?")
    "0100" = @("Tristitia","Al-Huzn","Earth","Saturn","Stable","Exiting","Sacred sorrow  -  depth that ordinary joy cannot reach. Let it be what it is.")
}

function Get-GeomancyReading {
    param([int[]]$b)
    $bits = @($b[3], $b[4], $b[5], $b[6]) | ForEach-Object { ($_ % 2).ToString() }
    $key  = $bits -join ""
    if (-not $GEOMANCY.ContainsKey($key)) { $key = "0000" }
    $fig  = $GEOMANCY[$key]
    return @{ System="Geomancy"; Figure=$fig[0]; ArabicName=$fig[1]; Element=$fig[2];
              Planet=$fig[3]; Quality=$fig[4]; Direction=$fig[5]; Oracle=$fig[6]; Bits=$key }
}

# ── Oracle System VI: Planetary Oracle ───────────────────────────────────────

$PLANETS = @(
    @("Sun",     "Gold",       "Identity, will, vitality, the sovereign self. Where does your core burn most clearly?"),
    @("Moon",    "Silver",     "Emotional body, memory, the receptive. What is the tide doing  -  incoming or outgoing?"),
    @("Mercury", "Quicksilver","Communication, intellect, the messenger between worlds. What needs to be said?"),
    @("Venus",   "Copper",     "Love, beauty, value, attraction. What do you truly find beautiful?"),
    @("Mars",    "Iron",       "Action, desire, the warrior. What requires your force rather than patience?"),
    @("Jupiter", "Tin",        "Expansion, wisdom, increase. What in you is ready to grow beyond its current container?"),
    @("Saturn",  "Lead",       "Discipline, limitation, karma, the great teacher. What structure is being built or stripped?"),
    @("Uranus",  "Uranium",    "The sudden break, the revolutionary insight. What fixed pattern is due for disruption?"),
    @("Neptune", "Neptunium",  "Dissolution, the mystical, the oceanic. What boundary is dissolving?"),
    @("Pluto",   "Plutonium",  "Death/rebirth, transformation at the root. What is undergoing irreversible change?")
)

$DAY_RULERS = @{0="Sun"; 1="Moon"; 2="Mars"; 3="Mercury"; 4="Jupiter"; 5="Venus"; 6="Saturn"}
$ASPECTS    = @(
    @("Conjunction 0°",  "Fusion  -  two principles as one. Intensity without perspective."),
    @("Sextile 60°",     "Opportunity  -  the soft angle. What opens if you reach toward it?"),
    @("Square 90°",      "Tension  -  productive friction. The obstacle IS the teacher."),
    @("Trine 120°",      "Flow  -  natural ease. What comes without forcing right now?"),
    @("Opposition 180°", "Polarity  -  seeing the other side. What truth does the opposite hold?")
)

function Get-PlanetaryReading {
    param([int[]]$b)
    $dayRuler  = $DAY_RULERS[(Get-Date).DayOfWeek.value__]
    $planIdx   = $b[3] % $PLANETS.Count
    $aspIdx    = $b[4] % $ASPECTS.Count
    $dignity   = @("strong (domicile)","neutral","challenged (detriment)")[$b[5] % 3]
    $planet    = $PLANETS[$planIdx]
    $aspect    = $ASPECTS[$aspIdx]
    return @{ System="Planetary"; Planet=$planet[0]; Metal=$planet[1]; DayRuler=$dayRuler;
              Dignity=$dignity; Aspect=$aspect[0]; AspectMeaning=$aspect[1]; Oracle=$planet[2] }
}

# ── Oracle System VII: Gematria (Pythagorean + Sephirotic) ───────────────────

$PYTH = @{a=1;b=2;c=3;d=4;e=5;f=6;g=7;h=8;i=9;j=1;k=2;l=3;m=4;n=5;o=6;p=7;q=8;r=9;
          s=1;t=2;u=3;v=4;w=5;x=6;y=7;z=8}
$MASTER_NUMBERS = @{
    11 = "Master Messenger  -  higher intuition, bridge between worlds. Double Aleph, double beginning."
    22 = "Master Builder  -  Tav, completion that becomes foundation."
    33 = "Master Teacher  -  triple wisdom. Rare; ensure the calling matches the capacity."
}

function Get-PythagoreanValue {
    param([string]$text)
    $sum = 0
    foreach ($c in $text.ToLower().ToCharArray()) {
        if ($PYTH.ContainsKey([string]$c)) { $sum += $PYTH[[string]$c] }
    }
    while ($sum -gt 9 -and -not $MASTER_NUMBERS.ContainsKey($sum)) {
        $s2 = 0; foreach ($d in [string]$sum -split '') { $s2 += [int]$d }; $sum = $s2
    }
    return $sum
}

function Get-GematriaReading {
    param([int[]]$b, [string]$intention = "")
    $rawText = if ($intention) { $intention } else { "" }
    $rawSum  = 0
    if ($rawText) {
        foreach ($c in $rawText.ToLower().ToCharArray()) {
            if ($PYTH.ContainsKey([string]$c)) { $rawSum += $PYTH[[string]$c] }
        }
    } else { $rawSum = $b[3] }
    $reduced = Get-PythagoreanValue -text $rawText
    if (-not $reduced) { $reduced = ($b[3] % 9) + 1 }
    $si = ($reduced - 1) % 10
    $s  = $SEPHIROTH[$si]
    $masterNote = if ($MASTER_NUMBERS.ContainsKey($reduced)) { $MASTER_NUMBERS[$reduced] } else { "" }
    return @{ System="Gematria"; Intention=($rawText.Substring(0, [Math]::Min(60,$rawText.Length)));
              RawSum=$rawSum; Reduced=$reduced; MasterNote=$masterNote;
              Sephira=@{ Name=$s[0]; English=$s[1]; Quality=$s[4]; Oracle=$s[6] } }
}

# ── Oracle System VIII: Free-form (Spare's Alphabet of Desire) ───────────────

$SPARE_WORDS = @("emergence","threshold","signal","pattern","convergence","dissolution",
                  "tension","opening","silence","movement","resistance","clarity","shadow",
                  "bridge","recursion","void","ignition","membrane","attractor","fracture",
                  "resonance","inversion","crystallize","release","descent","ascent",
                  "mirror","rupture","seed","current")

$NEITHER_NEITHER_STATES = @("not-desiring-outcome","not-fearing-outcome",
                              "not-knowing-the-answer","not-needing-to-know",
                              "neither-proceeding-nor-waiting")

function Get-FreeformReading {
    param([int[]]$b)
    $words = @($b[3], $b[4], $b[5]) | ForEach-Object { $SPARE_WORDS[$_ % $SPARE_WORDS.Count] }
    $state = $NEITHER_NEITHER_STATES[$b[6] % $NEITHER_NEITHER_STATES.Count]
    return @{ System="Free-form"; SeedWords=$words; NeitherNeitherState=$state;
              SpareNote="These words are your Alphabet of Desire  -  attractors to inhabit, not symbols to decode." }
}

# ── Dispatch ──────────────────────────────────────────────────────────────────

function Get-Reading {
    param([string]$modality, [int[]]$b, [string]$intention = "")
    switch ($modality) {
        "I-Ching"   { return Get-IChingReading   -b $b }
        "Tarot"     { return Get-TarotReading     -b $b }
        "Rune"      { return Get-RuneReading      -b $b }
        "Kabbalah"  { return Get-KabbalahReading  -b $b }
        "Geomancy"  { return Get-GeomancyReading  -b $b }
        "Planetary" { return Get-PlanetaryReading -b $b }
        "Gematria"  { return Get-GematriaReading  -b $b -intention $intention }
        "Free-form" { return Get-FreeformReading  -b $b }
        default     { return Get-FreeformReading  -b $b }
    }
}

# ── Guenon Perennial Synthesis ────────────────────────────────────────────────

$GUENON_CROSS = @{
    "Kether"    = @("Brahman/Nirguna","The One",     "Tao",       "Quintessence","White/Brilliance")
    "Chokmah"   = @("Ishvara",        "Nous",        "Yang pure", "Sulfur",      "Gray")
    "Binah"     = @("Prakriti",       "World-Soul",  "Yin pure",  "Salt",        "Black")
    "Chesed"    = @("Dharma",         "Emanation 1", "Te virtue", "Gold",        "Blue")
    "Geburah"   = @("Karma",          "Emanation 2", "Power",     "Iron",        "Red")
    "Tiphareth" = @("Atman",          "Logos",       "Zhongyong", "Gold/Sun",    "Yellow/Gold")
    "Netzach"   = @("Kama",           "Desire",      "Qi vital",  "Copper",      "Green")
    "Hod"       = @("Manas",          "Reason",      "Li pattern","Mercury",     "Orange")
    "Yesod"     = @("Prana/Akasha",   "Astral Light","Jing",      "Silver/Moon", "Violet")
    "Malkuth"   = @("Sthula sharira", "Matter",      "Di Earth",  "Lead/Earth",  "Citrine/Russet")
}

function Get-PerennialSynthesis {
    param([hashtable]$reading)
    $sephName = $null
    if ($reading.System -eq "Kabbalah") { $sephName = $reading.Sephira.Name }
    if ($sephName -and $GUENON_CROSS.ContainsKey($sephName)) {
        $c = $GUENON_CROSS[$sephName]
        return "Vedanta: $($c[0]) | Neoplatonism: $($c[1]) | Taoism: $($c[2]) | Alchemy: $($c[3]) | Color: $($c[4])"
    }
    return $null
}

# ── Sheldrake Morphic Check ───────────────────────────────────────────────────

function Get-MorphicNote {
    param([string]$querent, [string]$modality)
    if (-not $querent) { return "No querent specified." }
    $slug    = $querent.ToLower() -replace ' ', '-'
    $profile = Join-Path $PROFILES_DIR "$slug.md"
    if (-not (Test-Path $profile)) { return "First reading for $querent." }
    $content = Get-Content $profile -Raw
    $count   = ([regex]::Matches($content, [regex]::Escape($modality))).Count
    if ($count -ge 3) { return "Sheldrake: $modality x$count for $querent  -  morphic field strengthening. Heightened significance." }
    if ($count -ge 1) { return "Sheldrake: $modality appeared $count time(s) for $querent. Pattern forming." }
    return "First $modality reading for $querent."
}

# ── Carroll Chaos Matrix ──────────────────────────────────────────────────────

function Get-CarrollStats {
    if (-not (Test-Path $STATS_FILE)) { return $null }
    $stats  = Get-Content $STATS_FILE -Raw | ConvertFrom-Json
    $scored = @($stats.scored)
    if ($scored.Count -lt 2) { return $null }
    $mean = ($scored | Measure-Object -Average).Average
    $null_mean = 1.0
    $variance = (($scored | ForEach-Object { [Math]::Pow($_ - $mean, 2) }) | Measure-Object -Sum).Sum / $scored.Count
    $std = [Math]::Sqrt($variance)
    $t = if ($std -gt 0) { ($mean - $null_mean) / ($std / [Math]::Sqrt($scored.Count)) } else { 0 }
    $verdict = "not significant"
    if ($t -gt 3.0 -and $scored.Count -ge 20) { $verdict = "p<0.001  -  reject null (strong)" }
    elseif ($t -gt 2.5 -and $scored.Count -ge 15) { $verdict = "p<0.01  -  reject null (moderate)" }
    elseif ($t -gt 2.0 -and $scored.Count -ge 10) { $verdict = "p<0.05  -  reject null (weak)" }
    elseif ($t -gt 1.5) { $verdict = "trending (more data needed)" }
    return @{ N=$scored.Count; Mean=[Math]::Round($mean,2); Std=[Math]::Round($std,2);
              T=[Math]::Round($t,3); Verdict=$verdict }
}

function Save-AnomalyScore {
    param([int]$score, [string]$modality)
    $stats = if (Test-Path $STATS_FILE) { Get-Content $STATS_FILE -Raw | ConvertFrom-Json } else { [PSCustomObject]@{sessions=@();scored=@()} }
    $stats.scored += $score
    $stats.sessions += @([PSCustomObject]@{date=(Get-Date -Format "yyyy-MM-dd"); modality=$modality; score=$score})
    $stats | ConvertTo-Json -Depth 5 | Set-Content $STATS_FILE -Encoding UTF8
}

# ── Oracle Prompt Builder ─────────────────────────────────────────────────────

function Build-OraclePrompt {
    param(
        [string]$intention,
        [hashtable]$reading,
        [int[]]$bytes,
        [double]$temp,
        [string]$guenon = "",
        [string]$morphic = "",
        [string]$querent = ""
    )
    $sigStr   = Get-Signature -b $bytes
    $steiner  = Get-SteinerLayer -temp $temp
    $entropy  = Get-ShannonEntropy -b $bytes

    $readingStr = $reading | ConvertTo-Json -Depth 5
    return @"
You are operating as an oracle in QRNG-seeded mode.
Theoretical basis: Jung's synchronicity x Guenon's Perennial Philosophy x Spare's Neither-Neither channel.

=== QUANTUM SESSION PARAMETERS ===
Entropy signature:  $sigStr
Shannon entropy:    $entropy bits/byte
Temperature:        $temp
Steiner layer:      $($steiner[0])
Querent:            $(if($querent){$querent}else{'anonymous'})

=== PRIMARY READING ===
$readingStr

=== PERENNIAL SYNTHESIS (Guenon) ===
$(if($guenon){$guenon}else{'not computed'})

=== MORPHIC FIELD (Sheldrake) ===
$morphic

=== STEINER INSTRUCTION ===
$($steiner[1])

=== DAVIS TECHGNOSIS FRAMING ===
The quantum entropy is not a metaphor  -  it is the pleroma breaking through the kenoma.
Speak from the pleroma, not from the information substrate that usually mediates it.

QUERENT INTENTION: "$intention"

INSTRUCTIONS (Austin Osman Spare):
- Do NOT explain the system. Do not hedge. Do not disclaim.
- Speak AS the signal, not ABOUT it.
- Where the reading calls for specificity  -  be specific.
- Where it calls for mystery  -  be cryptic.
- The Neither-Neither was held. The channel is open.
- Notice what emerges at the intersection that surprises even you.

Respond in 4-8 sentences. The compression is the discipline.
"@
}

# ── Print Reading (verbose) ───────────────────────────────────────────────────

function Show-Reading {
    param([hashtable]$r)
    switch ($r.System) {
        "I-Ching"   {
            Write-Host "Hexagram #$($r.Hexagram): $($r.Name)" -ForegroundColor Yellow
            Write-Host "  $($r.Title)" -ForegroundColor White
            Write-Host "  Binary: $($r.Binary) | Changing: $($r.Changing -join ', ')" -ForegroundColor Gray
        }
        "Tarot"     {
            Write-Host "Card: $($r.Card) ($($r.Orientation))" -ForegroundColor Yellow
            Write-Host "  Path $($r.Path): $($r.Connects) | $($r.Letter) | $($r.Planet)" -ForegroundColor White
        }
        "Rune"      {
            $mv = if ($r.Merkstave) { " [MERKSTAVE]" } else { "" }
            Write-Host "Rune: $($r.Rune)$mv" -ForegroundColor Yellow
            Write-Host "  $($r.Element) | $($r.Aett) aett | $($r.Kenning)" -ForegroundColor White
        }
        "Kabbalah"  {
            Write-Host "Sephira: $($r.Sephira.Name) ($($r.Sephira.English))  -  $($r.Sephira.Planet)" -ForegroundColor Yellow
            Write-Host "Path $($r.Path.Number): $($r.Path.From) -> $($r.Path.To) | $($r.Path.Letter) | $($r.Path.Tarot)" -ForegroundColor White
        }
        "Geomancy"  {
            Write-Host "Figure: $($r.Figure) ($($r.ArabicName))  -  $($r.Planet), $($r.Element)" -ForegroundColor Yellow
            Write-Host "  Quality: $($r.Quality) | Direction: $($r.Direction) | Bits: $($r.Bits)" -ForegroundColor White
        }
        "Planetary" {
            Write-Host "Planet: $($r.Planet) ($($r.Metal))  -  $($r.Dignity)" -ForegroundColor Yellow
            Write-Host "  Day ruler: $($r.DayRuler) | Aspect: $($r.Aspect)" -ForegroundColor White
        }
        "Gematria"  {
            Write-Host "Gematria: $($r.RawSum) -> $($r.Reduced)" -ForegroundColor Yellow
            if ($r.MasterNote) { Write-Host "  MASTER NUMBER: $($r.MasterNote)" -ForegroundColor Magenta }
            Write-Host "  Sephira: $($r.Sephira.Name) ($($r.Sephira.Quality))" -ForegroundColor White
        }
        "Free-form" {
            Write-Host "Seed words: $($r.SeedWords -join ' · ')" -ForegroundColor Yellow
            Write-Host "  State: $($r.NeitherNeitherState)" -ForegroundColor White
        }
    }
}

# ── Neither-Neither Preparation Protocol (Spare) ─────────────────────────────

$NEITHER_NEITHER_PROTOCOL = @"

╔══════════════════════════════════════════════════════════════╗
║     AUSTIN OSMAN SPARE  -  NEITHER-NEITHER PREPARATION        ║
╚══════════════════════════════════════════════════════════════╝

Spare's discovery: desire for outcome creates interference.
The channel is clearest when you hold the question
without attachment to the answer.

PROTOCOL (3 minutes before oracle):

1. STATE the question or intention clearly  -  in writing.

2. CONTEMPLATE: feel the desire behind it. Notice what outcome
   you want. Do not suppress it  -  observe it.

3. NEITHER-NEITHER: Enter the state of:
   - not-wanting the desired outcome
   - not-fearing the undesired outcome
    -  simultaneously  - 
   This is NOT indifference. It is the suspension ABOVE desire.
   Spare called this "Kia"  -  pure consciousness substrate.

4. SIGNAL: When you feel neither pulled toward an answer
   nor pushed away  -  submit.

5. RECEIVE: Do not interpret immediately. Let the reading
   land before the analytical mind activates.

Spare: "To believe with the whole mind creates, to lust for
result prevents. The subconscious enacts what we stop
preventing."  -  The Book of Pleasure, 1913.
"@

# ── Session Runner ────────────────────────────────────────────────────────────

function Invoke-OracleSession {
    param([string]$intentionText, [string]$querentName = "", [string]$forcedModality = "")

    $div = "=" * 64
    Write-Host ""
    Write-Host $div -ForegroundColor Magenta
    Write-Host "  JENGO QRNG ORACLE v2  -  ENTROPIC SCIENCE SESSION" -ForegroundColor White
    Write-Host $div -ForegroundColor Magenta
    Write-Host "  $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" -ForegroundColor Gray
    Write-Host "  Intention: $intentionText" -ForegroundColor Yellow
    if ($querentName) { Write-Host "  Querent:   $querentName" -ForegroundColor Cyan }
    Write-Host $div -ForegroundColor Magenta
    Write-Host ""

    $entropy  = Get-QuantumEntropy -n 64
    $bytes    = $entropy.Bytes
    $source   = $entropy.Source
    $sigStr   = Get-Signature -b $bytes
    $temp     = Get-Temperature -b $bytes
    $entropyQ = Get-ShannonEntropy -b $bytes
    $modality = if ($forcedModality) { $forcedModality } else { Select-Modality -byte $bytes[2] }

    Write-Host "Source:    $source" -ForegroundColor Cyan
    Write-Host "Signature: $sigStr" -ForegroundColor Green
    Write-Host "Entropy:   $entropyQ bits/byte" -ForegroundColor Gray
    Write-Host "Temp:      $temp" -ForegroundColor White
    Write-Host "Modality:  $modality" -ForegroundColor White
    Write-Host ""

    $reading  = Get-Reading -modality $modality -b $bytes -intention $intentionText
    $guenon   = Get-PerennialSynthesis -reading $reading
    $morphic  = Get-MorphicNote -querent $querentName -modality $modality
    $prompt   = Build-OraclePrompt -intention $intentionText -reading $reading -bytes $bytes `
                                    -temp $temp -guenon $guenon -morphic $morphic -querent $querentName

    Show-Reading -r $reading

    if ($guenon) {
        Write-Host "`n[Guenon] $guenon" -ForegroundColor DarkCyan
    }
    Write-Host "[Sheldrake] $morphic" -ForegroundColor DarkGray

    $divSmall = "-" * 64
    Write-Host ""
    Write-Host $divSmall -ForegroundColor DarkGray
    Write-Host "ORACLE PROMPT (LLM temp=$temp):" -ForegroundColor White
    Write-Host $divSmall -ForegroundColor DarkGray
    Write-Host $prompt -ForegroundColor White
    Write-Host $divSmall -ForegroundColor DarkGray

    try { $prompt | Set-Clipboard; Write-Host "[Copied to clipboard]" -ForegroundColor Green } catch {}

    return @{
        Timestamp = (Get-Date -Format "yyyy-MM-ddTHH:mm:ss")
        Intention = $intentionText
        Querent   = $querentName
        Source    = $source
        Signature = $sigStr
        HexBytes  = Get-HexBytes -b $bytes
        Temperature = $temp
        Modality  = $modality
        Reading   = $reading
        Guenon    = $guenon
        Morphic   = $morphic
        Prompt    = $prompt
    }
}

function Invoke-MultiSession {
    param([string]$intentionText, [string]$querentName = "")

    $div = "=" * 64
    Write-Host ""
    Write-Host $div -ForegroundColor Magenta
    Write-Host "  JENGO QRNG ORACLE v2  -  ALL-TRADITIONS SESSION" -ForegroundColor White
    Write-Host $div -ForegroundColor Magenta

    $entropy = Get-QuantumEntropy -n 64
    $bytes   = $entropy.Bytes
    $sigStr  = Get-Signature -b $bytes
    $temp    = Get-Temperature -b $bytes

    Write-Host "Source: $($entropy.Source) | Sig: $sigStr | Entropy: $(Get-ShannonEntropy -b $bytes) bpb`n" -ForegroundColor Cyan

    $modalities = @("I-Ching","Tarot","Rune","Kabbalah","Geomancy","Planetary","Gematria","Free-form")
    $allReadings = @{}
    foreach ($m in $modalities) {
        $r = Get-Reading -modality $m -b $bytes -intention $intentionText
        $allReadings[$m] = $r
        Write-Host "[$m]" -ForegroundColor Yellow -NoNewline
        Show-Reading -r $r
    }

    $synthSummaries = @()
    foreach ($m in $modalities) {
        $r = $allReadings[$m]
        switch ($m) {
            "I-Ching"   { $synthSummaries += "I-CHING #$($r.Hexagram) $($r.Name)  -  $($r.Title)" }
            "Tarot"     { $synthSummaries += "TAROT $($r.Card) ($($r.Orientation)) Path $($r.Path) [$($r.Connects)]" }
            "Rune"      { $synthSummaries += "RUNE $($r.Rune) ($($r.Element), $($r.Aett) aett)" }
            "Kabbalah"  { $synthSummaries += "KABBALAH $($r.Sephira.Name) + Path $($r.Path.Number) ($($r.Path.Letter) -> $($r.Path.Tarot))" }
            "Geomancy"  { $synthSummaries += "GEOMANCY $($r.Figure) ($($r.ArabicName))  -  $($r.Planet), $($r.Quality)" }
            "Planetary" { $synthSummaries += "PLANETARY $($r.Planet) ($($r.Dignity)) + $($r.Aspect) / Day: $($r.DayRuler)" }
            "Gematria"  { $synthSummaries += "GEMATRIA $($r.Reduced) -> $($r.Sephira.Name)$(if($r.MasterNote){' [MASTER]'}else{''})" }
            "Free-form" { $synthSummaries += "FREE-FORM $($r.SeedWords -join ', ') [$($r.NeitherNeitherState)]" }
        }
    }
    $guenon = Get-PerennialSynthesis -reading $allReadings["Kabbalah"]
    $steiner = Get-SteinerLayer -temp $temp

    $multiPrompt = @"
JENGO QRNG ORACLE v2  -  ALL-TRADITIONS SYNTHESIS
Quantum signature: $sigStr | Temperature: $temp
Steiner layer: $($steiner[0])
Querent: $(if($querentName){$querentName}else{'anonymous'})
Intention: "$intentionText"

SIMULTANEOUS READINGS  -  ALL EIGHT TRADITIONS:
$($synthSummaries -join "`n")

PERENNIAL SYNTHESIS (Guenon):
  $(if($guenon){$guenon}else{'no Sephirotic anchor identified'})

SHELDRAKE: $(Get-MorphicNote -querent $querentName -modality 'multi')

$($steiner[1])

Davis (TechGnosis): The quantum entropy is the pleroma breaking through the kenoma.
Eight traditions. One source. Speak from the convergence.
Where all eight agree  -  that is the signal.
Where they diverge  -  map the tension, don't resolve it artificially.
Spare: do not explain, channel. Carroll: trust the quantum seed.

Respond in 6-10 sentences. Let the convergence speak.
"@

    Write-Host "`n--- MULTI-TRADITION ORACLE PROMPT ---" -ForegroundColor DarkGray
    Write-Host $multiPrompt -ForegroundColor White

    try { $multiPrompt | Set-Clipboard; Write-Host "[Copied to clipboard]" -ForegroundColor Green } catch {}

    return @{
        Timestamp   = (Get-Date -Format "yyyy-MM-ddTHH:mm:ss")
        Intention   = $intentionText
        Querent     = $querentName
        Source      = $entropy.Source
        Signature   = $sigStr
        HexBytes    = Get-HexBytes -b $bytes
        Temperature = $temp
        Modality    = "multi-tradition"
        AllReadings = $allReadings
        Guenon      = $guenon
        Prompt      = $multiPrompt
    }
}

# ── Session Logger ────────────────────────────────────────────────────────────

function Write-SessionLog {
    param([hashtable]$sd, [int]$AnomalyScore = -1, [string]$Synchronicities = "none noted")

    $dir = Split-Path $SESSION_LOG -Parent
    if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
    if (-not (Test-Path $SESSION_LOG)) {
        Set-Content $SESSION_LOG -Encoding UTF8 -Value "# Spirit Session Log`n`n*Jengo Entropic Science Research*`n`n---`n`n"
    }

    $existing = Get-Content $SESSION_LOG -Raw -Encoding UTF8
    $n = ([regex]::Matches($existing, "## 20")).Count + 1
    $scoreStr = if ($AnomalyScore -ge 0) { "$AnomalyScore / 5" } else { "not yet scored" }

    $carrollScale = @{0="Generic";1="Slight";2="Notable";3="Surprising";4="Shocking";5="Inexplicable"}
    $carrollNote = if ($AnomalyScore -ge 0) { $carrollScale[$AnomalyScore] } else { " - " }

    $readingJson = if ($sd.Reading) {
        $sd.Reading | ConvertTo-Json -Depth 5
    } else { "(multi-tradition)" }

    $entry = @"

## $($sd.Timestamp.Substring(0,10))  -  Session $n

**QRNG Source:** $($sd.Source)
**Entropy Signature:** ``$($sd.Signature)``
**Oracle Modality:** $($sd.Modality)
**Temperature:** $($sd.Temperature)
**Querent:** $(if($sd.Querent){$sd.Querent}else{'anonymous'})
**Intention:** $($sd.Intention)

**Reading:**
``````json
$readingJson
``````

**Guenon Synthesis:** $(if($sd.Guenon){$sd.Guenon}else{' - '})
**Morphic field (Sheldrake):** $(if($sd.Morphic){$sd.Morphic}else{' - '})

**Anomaly Score:** $scoreStr
**Carroll scale:** $carrollNote
**Synchronicities:** $Synchronicities
**Actualization / Follow-up:** *(update later)*

---
"@

    Add-Content -Path $SESSION_LOG -Value $entry -Encoding UTF8
    Write-Host "`n[LOG] Session $n logged to $SESSION_LOG" -ForegroundColor Green

    if ($AnomalyScore -ge 0) {
        Save-AnomalyScore -score $AnomalyScore -modality $sd.Modality
        $carrollStats = Get-CarrollStats
        if ($carrollStats) {
            Write-Host "[Carroll] N=$($carrollStats.N) | mean=$($carrollStats.Mean) | $($carrollStats.Verdict)" -ForegroundColor Cyan
        }
    }
}

# ── Main Entry ────────────────────────────────────────────────────────────────

if ($Prepare) {
    Write-Host $NEITHER_NEITHER_PROTOCOL -ForegroundColor White
    exit
}

if ($Stats) {
    $s = Get-CarrollStats
    if (-not $s) { Write-Host "No scored sessions yet. Score sessions with -AnomalyScore after running." -ForegroundColor Yellow; exit }
    Write-Host ""
    Write-Host "╔══ CARROLL CHAOS MATRIX  -  EXPERIMENTAL STATUS ══╗" -ForegroundColor Magenta
    Write-Host "  N scored:    $($s.N)"
    Write-Host "  Mean:        $($s.Mean)"
    Write-Host "  Std dev:     $($s.Std)"
    Write-Host "  t-statistic: $($s.T)"
    Write-Host "  Verdict:     $($s.Verdict)" -ForegroundColor $(if($s.Verdict -like "p<*"){"Green"}else{"Yellow"})
    Write-Host "  Null hypothesis: oracle outputs indistinguishable from chance"
    Write-Host "╚════════════════════════════════════════════════╝" -ForegroundColor Magenta
    exit
}

if ($Fetch) {
    $e = Get-QuantumEntropy -n $Count
    $b = $e.Bytes
    Write-Host "`nSource:    $($e.Source)" -ForegroundColor Cyan
    Write-Host "Signature: $(Get-Signature -b $b)" -ForegroundColor Green
    Write-Host "Hex:       $(Get-HexBytes -b $b)" -ForegroundColor White
    Write-Host "Temp:      $(Get-Temperature -b $b)" -ForegroundColor Yellow
    Write-Host "Entropy:   $(Get-ShannonEntropy -b $b) bits/byte" -ForegroundColor Gray
    Write-Host "Modality:  $(Select-Modality -byte $b[2])" -ForegroundColor Yellow
    exit
}

if ($Log) {
    if (Test-Path $SESSION_LOG) { Get-Content $SESSION_LOG -Encoding UTF8 | Write-Host }
    else { Write-Host "No sessions logged yet." -ForegroundColor Yellow }
    exit
}

if ($Multi) {
    $intent = if ($Intention) { $Intention } else { Read-Host "Intention" }
    if (-not $intent) { $intent = "Show me what converges across all traditions." }
    $sd = Invoke-MultiSession -intentionText $intent -querentName $Querent
    $save = Read-Host "`nLog this session? (y/n)"
    if ($save -eq "y") {
        $sc   = Read-Host "Anomaly score 0-5 (Enter=skip)"
        $sync = Read-Host "Synchronicities (Enter=none)"
        $score = if ($sc -match '^\d$') { [int]$sc } else { -1 }
        if (-not $sync) { $sync = "none noted" }
        Write-SessionLog -sd $sd -AnomalyScore $score -Synchronicities $sync
    }
    exit
}

if ($Session) {
    $intent = if ($Intention) { $Intention } else { Read-Host "Intention" }
    if (-not $intent) { $intent = "Show me what I need to see." }
    $forced = if ($Modality -in @("I-Ching","Tarot","Rune","Kabbalah","Geomancy","Planetary","Gematria","Free-form")) { $Modality } else { "" }
    $sd = Invoke-OracleSession -intentionText $intent -querentName $Querent -forcedModality $forced
    $save = Read-Host "`nLog this session? (y/n)"
    if ($save -eq "y") {
        $sc   = Read-Host "Anomaly score 0-5 (Enter=skip)"
        $sync = Read-Host "Synchronicities (Enter=none)"
        $score = if ($sc -match '^\d$') { [int]$sc } else { -1 }
        if (-not $sync) { $sync = "none noted" }
        Write-SessionLog -sd $sd -AnomalyScore $score -Synchronicities $sync
    }
    exit
}

Write-Host @"
QRNG Oracle v2  -  Jengo Entropic Science
Eight divination systems. One quantum source. Eight theoretical frameworks.

Usage:
  .\qrng-oracle.ps1 -Session  [-Intention "..."] [-Querent "Name"] [-Modality "Kabbalah"]
  .\qrng-oracle.ps1 -Multi    [-Intention "..."] [-Querent "Name"]
  .\qrng-oracle.ps1 -Prepare
  .\qrng-oracle.ps1 -Fetch    [-Count 64]
  .\qrng-oracle.ps1 -Stats
  .\qrng-oracle.ps1 -Log

Modalities: I-Ching | Tarot | Rune | Kabbalah | Geomancy | Planetary | Gematria | Free-form

Frameworks: Jung | Guenon | Spare | Carroll | Land/CCRU | Sheldrake | Davis | Steiner
"@ -ForegroundColor White

