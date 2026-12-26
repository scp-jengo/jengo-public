# Avatar Platform: browser-lipsync & 2.5D-warp — technische lessen

**Sessie:** 2026-07-28..30, bouw avatarchatpipeline (zie world-private/projects/avatarchatpipeline.yaml)
**Status:** beproefd in productiecode, visueel geverifieerd

## 1. Gescripte capture = gratis forced alignment

Wie per prompt één klank laat uitspreken ("zeg nu: fff", 2,5 s per segment,
UI-klok logt start/eind), heeft **exacte** viseme-tijdvakken zonder audio-
alignment-model. Detectie-heuristieken kunnen F/V, S, SJ, K, L, R niet
onderscheiden (visueel bijna identiek); de promptklok wel. Patroon: laat de
UI de ground truth produceren in plaats van die achteraf te reconstrueren.

## 2. Fotografische viseme-patches via landmark-UV-remapping

Echte mondstanden uit een opname over een bewegend gezicht blenden zonder
registratieproblemen: patch-mesh met **posities = huidige landmarks, UV =
landmarkposities in het viseme-bronframe**. Uitlijning is dan per-vertex
automatisch, ook bij hoofdbeweging. Feather via vertex-alpha in een
ShaderMaterial; crossfade door twee patchlagen met alpha-lerp (min. 90 ms
hold tegen flikkeren).

## 3. Eén mesh over de hele afbeelding, ankers pinnen

South Park-effect ontstaat door losse vlakken verschuiven. Oplossing: Delaunay
over landmarks + rand-ankers + interieur-ankers (grid buiten het hoofd).
Vervormingen alleen op gezichtslandmarks; ankers = 0 → deformatie loopt
vloeiend uit, lichaam staat stil, hoofd draait om nek-pivot in vertex-space
(NIET het hele canvas transformeren). MediaPipe's z (per landmark) × yaw =
parallax die 2D-translatie als 3D-hoofddraai laat lezen.

## 4. Vertex-colors bloeden uit

Een kleurzweem (r > g,b) op enkele vertices interpoleert over alle
aangrenzende driehoeken → zichtbare rode gloed tot op de huid. Schaduw-
effecten via vertex-colors: neutraal grijs en zwak houden, of shader-masken.

## 5. React StrictMode × async WebGL-init

StrictMode mount effects dubbel; een async init die pas na awaits
`appendChild` doet, lekt canvassen (3 stuks gezien). Verplicht: `disposed`-
check vóór élke DOM/resource-stap na een await + `mount.replaceChildren()`
in cleanup én bij (re)init.

## 6. Test-assets & headless-verificatie

- Portretfoto: `storage.googleapis.com/mediapipe-assets/portrait.jpg`
- Sprekende testvideo: LivePortrait repo `assets/examples/driving/d0.mp4`
- Webcamflow headless: Playwright `--use-fake-device-for-media-stream
  --use-fake-ui-for-media-stream` (MediaRecorder werkt; gezichtsdetectie
  faalt op het testpatroon — mechaniek testbaar, kwaliteit niet)
- Renderkwaliteit itereren: Playwright-screenshot → Read (PNG bekijken) →
  constants tweaken. Werkt verrassend goed als feedbackloop zonder mens.
- WebGL-canvas: `getContext('2d')` is null — pixels checken kan alleen op
  2D-canvas of via screenshot.

## 7. TTS-sync & kosten

- Web Speech: blinde chars/sec-schatting drift door pauzes; heranker op
  `onboundary` (word) en clamp binnen het huidige woord → drift ≤ 1 woord.
- ElevenLabs `/with-timestamps` geeft per-teken tijden → lipsync op
  `audio.currentTime` (frame-exact). Cache response op sha1(voice|text)
  op schijf; chat op gratis stem, premium alleen preview/vaste zinnen.

## 8. Hardware-realiteit neurale avatars

LivePortrait/MuseTalk/Hallo/Ditto = CUDA. the owner's werkstation: Radeon
RX 550X → geen lokale neurale rendering. Route: cloud-GPU on-demand
(~€0,20-0,50/u) achter hetzelfde package-contract, of NVIDIA-kaart.
MediaRecorder-webm heeft soms `duration=Infinity` → seek naar 1e9 forceert
duration-bepaling.

## 9. Contract-first wint

Avatar Package (manifest + assets, `schemaVersion`) als bevroren interface
tussen Builder en Runtime maakte drie complete renderer-herbouwen (canvas-2D
→ mesh-warp → video+patches) mogelijk zonder één runtime-breaking change
elders. Zelfde aanpak voorzien voor Agent Packages.
