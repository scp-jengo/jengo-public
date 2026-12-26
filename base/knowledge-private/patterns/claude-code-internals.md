---
title: Claude Code Internals (cli.js)
version: 2.1.104
last_verified: 2026-04-12
source: direct analysis of ~/.claude-code/cli.js (14MB minified)
---

# Claude Code Internals — Operationeel Kennisbestand

Gedestilleerd uit 3 sessies van cli.js analyse. Gebruik dit om toekomstige debugging te versnellen.

## Settings Architectuur

### Het Echte Settingsbestand

```
~/.claude.json           ← Claude Code leest HIERUIT (v2.1.104)
~/.claude/settings.json  ← NIET dit bestand (anders dan verwacht)
```

De `v0()` functie bepaalt het pad:
```javascript
v0=$1(()=>{
  if(existsSync(join(configDir, ".config.json"))) return join(configDir, ".config.json");
  let q = ".claude" + m_1() + ".json";  // normaal = ".claude.json"
  return join(process.env.CLAUDE_CONFIG_DIR || homedir(), q)
})
```

**Config dir override:** `CLAUDE_CONFIG_DIR` env var wijzigt de locatie volledig.

### Settings Structuur (~/.claude.json)

```json
{
  "theme": "dark",                        // ontbreekt = onboarding elke launch
  "hasCompletedOnboarding": true,          // false = onboarding dialog
  "numStartups": 91,
  "installMethod": "global",
  "projects": {
    "<jengo-root>": {
      "hasTrustDialogAccepted": true       // true = geen trust dialog
    },
    "C:/Users/<user>": {
      "hasTrustDialogAccepted": true
    },
    "C:/": {
      "hasTrustDialogAccepted": true       // catch-all
    }
  }
}
```

**LET OP:** Keys MOETEN forward slashes hebben. `"C:\\"` matcht NOOIT door `eY6()` normalisatie.

---

## Kritieke Functies

### F6() — Env Var Getter

```javascript
F6=(q)=>{ return globalThis.process.env?.[q]?.trim() ?? undefined }
```

F6 is een **getter** — neemt een KEY, geeft VALUE. Wordt gebruikt als:
```javascript
if(F6(process.env.CLAUBBIT))  // F6(value_of_CLAUBBIT)
```

Gevolg: de env var VALUE moet gelijk zijn aan de NAME:
```batch
set CLAUBBIT=CLAUBBIT              ✓  F6("CLAUBBIT") = "CLAUBBIT" = truthy
set CLAUBBIT=1                     ✗  F6("1") = process.env["1"] = undefined
set CLAUDE_CODE_SANDBOXED=CLAUDE_CODE_SANDBOXED   ✓
set CLAUDE_CODE_SANDBOXED=1        ✗
```

### eY6() — Pad Normalisatie

```javascript
eY6(q) = path.normalize(q).replaceAll("\\", "/")
```

Altijd forward slashes in settings keys gebruiken.

### FT_() — Trust Check

```javascript
function FT_(){
  if(F6(process.env.CLAUDE_CODE_SANDBOXED)) return true;  // env trick
  if(T8.sessionTrustAccepted) return true;                  // session flag
  if(cD8() === "bg") return true;                           // background mode
  let q=J8(), K=Cv8();
  if(q.projects?.[K]?.hasTrustDialogAccepted) return true;  // Cv8() key check
  let z=eY6(k8());
  while(true){
    if(q.projects?.[z]?.hasTrustDialogAccepted) return true; // walk omhoog
    let A=eY6(path.resolve(z,".."));
    if(A===z) break; z=A
  }
  return false
}
```

**Cv8()** = lazy memoized: git root OF genormaliseerd CWD (forward slashes)
**k8()** = `T8.cwd` = process.cwd() bij startup (via realpathSync)

### AY5() — Setup Screens (onboarding + trust)

```javascript
async function AY5(q,K,_,z,Y,A){
  // Onboarding check
  if(!O.theme || !O.hasCompletedOnboarding || TEAM_ONBOARDING_FLAG){
    // → toont Onboarding dialog
  }
  // Trust bypass
  if(!F6(process.env.CLAUBBIT)){    // CLAUBBIT=CLAUBBIT → skip alles
    if(!MO()){                       // MO() = cached FT_()
      // → toont TrustDialog
    }
    TB6(true);  // set sessionTrustAccepted
  }
}
```

**MO()** = `a84 ||= FT_()` — gecached, eerste call evalueert FT_()

### TrustDialog Component (SYA)

```javascript
function SYA(q){
  let g=MO();
  if(g) return setTimeout(onDone), null;  // auto-dismiss als trusted
  // anders: render dialog met P8().cwd() = process.cwd()
}
```

---

## Jengo.bat Bypass Configuratie

Huidige werkende config in `jengo-system-private/jengo.bat`:
```batch
cd /d "%JENGO_ROOT%"
set CLAUBBIT=CLAUBBIT    ← bypass heel het trust block in AY5()
```

En in `~/.claude.json`:
```json
"projects": {
  "<jengo-root>": { "hasTrustDialogAccepted": true },
  "C:/Users/<user>":    { "hasTrustDialogAccepted": true },
  "C:/":               { "hasTrustDialogAccepted": true }
}
"theme": "dark"
"hasCompletedOnboarding": true
```

---

## Debugging Checklist voor Trust Dialog

1. **Welk bestand leest Claude Code?** → `~/.claude.json` (niet settings.json)
2. **Heeft de CWD key forward slashes?** → `eY6()` normaliseert altijd
3. **Is hasTrustDialogAccepted true (niet false)?** → expliciet `false` blokkeert zelfs bij match
4. **Is theme ingesteld?** → ontbreekt = onboarding dialog voor trust check
5. **Zijn env vars correct?** → `CLAUBBIT=CLAUBBIT` niet `CLAUBBIT=1`
6. **Is het CLAUDE_CONFIG_DIR pad correct?** → override wijzigt alles
