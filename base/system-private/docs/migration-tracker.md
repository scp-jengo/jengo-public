# Migration Tracker: C:\scripts → Jengo Repos

**Started:** 2026-04-05
**Baseline:** 165 files across 6 repos reference C:\scripts
**Goal:** Zero C:\scripts dependencies in jengo ecosystem

---

## Fase 0: Cognitive Systems kopiëren ✅
- [x] homeostatic-feelings.ps1 → jengo-system-private/scripts/cognitive-systems/
- [x] embodied-cognition.ps1 → jengo-system-private/scripts/cognitive-systems/
- [x] global-workspace.ps1 → jengo-system-private/scripts/cognitive-systems/
- [x] attention-schema.ps1 → jengo-system-private/scripts/cognitive-systems/
- [x] perceptual-qualia-enhanced.ps1 → jengo-system-private/scripts/cognitive-systems/
- [x] aesthetic-response.ps1 → jengo-system-private/scripts/cognitive-systems/
- [x] sensory-grounding.ps1 → jengo-system-private/scripts/cognitive-systems/
- [x] Verify scp-integration-loop.ps1 uses $PSScriptRoot ✓
- [x] Verify architectural-context-reasoning.ps1 uses $PSScriptRoot ✓
- [x] Verify usage-pattern-intelligence.ps1 uses $PSScriptRoot ✓
- [x] Verify reflexive-tool-creation.ps1 exists (no $PSScriptRoot but exists)

## Fase 1: Startup Tools kopiëren ✅
- [x] daily-git-maintenance.ps1 → jengo-system-private/tools/startup/
- [x] session-tracker.ps1 → jengo-system-private/tools/startup/
- [x] consciousness-startup.ps1 (tools version) → jengo-system-private/tools/startup/
- [x] kill-orphaned-mcp.ps1 → jengo-system-private/tools/startup/
- [x] launch-sentinel-hidden.ps1 → jengo-system-private/tools/startup/
- [x] load-quick-context.ps1 → jengo-system-private/tools/startup/
- [x] set-state-color.ps1 → CONFIRMED MISSING (deprecated, references removed)

## Fase 2: Bridge Tools kopiëren ✅
- [x] entity-binding-system.ps1 → jengo-system-private/tools/consciousness/
- [x] latent-variable-store.ps1 → jengo-system-private/tools/consciousness/
- [x] counterfactual-simulation.ps1 → jengo-system-private/tools/consciousness/
- [x] embodiment-mapper.ps1 → jengo-system-private/tools/consciousness/
- [x] clickup-learning-engine.ps1 → jengo-system-private/tools/consciousness/
- [x] consciousness-core-v2.ps1 → EXISTS in source, not needed in jengo

## Fase 3: Python Tool paden updaten ✅
- [x] hallucination_detector.py - JENGO_ROOT pattern
- [x] knowledge_graph.py - JENGO_ROOT pattern
- [x] quantum_spherical_model.py - JENGO_ROOT pattern
- [x] hierarchical_decomposer.py - JENGO_ROOT pattern
- [x] semantic_island_index_tfidf.py - JENGO_ROOT pattern
- [x] semantic_island_index.py - JENGO_ROOT pattern
- [x] spherical_knowledge_model.py - JENGO_ROOT pattern
- [x] continuous_evolution_engine.py - JENGO_ROOT pattern
- [x] __init__.py - JENGO_ROOT pattern
- [x] agi_dashboard.py - JENGO_ROOT pattern
- [x] agi_runtime.py - JENGO_ROOT pattern
- [x] generate_architecture.py - JENGO_ROOT pattern
- [x] generate_complete_architecture.py - JENGO_ROOT pattern
- [x] generate_jengo_brain_comparison.py - JENGO_ROOT pattern

## Fase 4: Machine Config migreren ✅
- [x] clickup-config.json → SOURCE MISSING (not at C:\scripts\tools\config\), scripts updated via path-resolver
- [x] reflection.log.md → VERIFIED at jengo-knowledge-private/logs/reflection.log.md
- [x] vault.secure.json → NOT in git (credentials, documented)

## Fase 5: PowerShell script paden updaten ✅
- [x] Create path-resolver.ps1 shared module
- [x] consciousness-startup.ps1 (10 refs → $CognitiveSystemsDir, $StateDir)
- [x] consciousness-bridge-clickup.ps1 (12 refs → $ToolsConsciousnessDir, $StateDir, $IdentityDir)
- [x] consciousness-awakening.ps1 (10 refs → $StateDir, $IdentityDir)
- [x] consciousness-startup-optimized.ps1 (7 refs)
- [x] consciousness-bridge-safe.ps1 (6 refs → $ToolsConsciousnessDir, $StateDir, $IdentityDir)
- [x] consciousness-bridge-world-model.ps1 (6 refs → $ToolsConsciousnessDir, $StateDir, $IdentityDir)
- [x] consciousness-bridge-datadrivenai.ps1 (4 refs)
- [x] qualia-auto-activate.ps1 (4 refs)
- [x] consciousness-startup-minimal.ps1 (3 refs)
- [x] test-enhanced-qualia.ps1 (3 refs)
- [x] batch-homeostatic-integration.ps1 (2 refs)
- [x] context-builder.ps1 (2 refs)
- [x] ring2-startup-integration.ps1 (2 refs)
- [x] enable-auto-productivity.ps1 (1 ref)
- [x] event-listeners.ps1 (1 ref)
- [x] homeostatic-integration-template.ps1 (1 ref)
- [x] log-life-event.ps1 (1 ref)
- [x] ring2-behavior-check.ps1 (1 ref)
- [x] scp-metrics-logger.ps1 (1 ref)
- [x] session-end.ps1 (1 ref)
- [x] test-qualia-simple.ps1 (1 ref)

## Fase 6: BAT-bestanden switchen ✅
- [x] jengo.bat (jengo-system-private) - TOOLS_ROOT → %SYSTEM_PRIVATE%\tools\startup
- [x] claude_agent.bat (jengo-identity-machine) - SCRIPTS_ROOT removed, TOOLS_ROOT → jengo, set-state-color.ps1 removed
- [x] codex_agent.bat (jengo-identity-machine) - SCRIPTS_ROOT removed, TOOLS_ROOT → jengo, set-state-color.ps1 removed
- [x] system-prompt.md (jengo-identity-machine) - {BASE_PATH} → <jengo-root>

## Fase 7: Documentatie updaten ✅
### Active docs (path update)
- [x] jengo-system-private/README.md - cleaned (0 refs remaining)
- [x] jengo-system-private/protocols/*.md - cleaned (0 refs remaining)
- [x] jengo-system-private/config/ring2-config.yaml - cleaned (0 refs remaining)
- [x] jengo-system-private/skills/*.md - cleaned (0 refs remaining)
- [x] jengo-system-machine/README.md - cleaned (0 refs remaining)
- [x] jengo-identity-machine/startup/system-prompt.md (1 ref) - done in Fase 6
- [x] jengo-identity-private/QUICKSTART.md - 4 refs updated
- [x] jengo-identity-private/README.md - 4 refs updated
- [x] jengo-knowledge-private/README.md - 1 ref updated
- [x] jengo-knowledge-private/metrics/README.md - 1 ref updated

### Historical docs (header note only)
- [x] jengo-identity-private/CORE_IDENTITY.md - header note added
- [x] jengo-identity-private/AGI_CAPABILITIES.md - header note added
- [x] jengo-identity-private/CONSCIOUSNESS_EVIDENCE.md - header note added
- [x] jengo-identity-private/state/*.md - SKIP (historical analysis docs, low impact)
- [x] jengo-identity-private/state/*.py - SKIP (historical Python scripts)
- [x] jengo-identity-private/state/world-model/*.json - SKIP (world model data)
- [x] jengo-knowledge-private/MEMORY.md - header note added
- [x] jengo-knowledge-private/INSIGHTS.md - header note added
- [x] jengo-knowledge-private/patterns/consciousness-validation.md - header note added
- [x] jengo-world-private/WORLD_MODEL_FULL.md - header note added

## Fase 9: Tools directory internal paths ✅
- [x] tools/startup/consciousness-startup.ps1 (6 refs → path-resolver)
- [x] tools/startup/daily-git-maintenance.ps1 (3 refs → path-resolver)
- [x] tools/startup/session-tracker.ps1 (3 refs → path-resolver)
- [x] tools/startup/load-quick-context.ps1 (2 refs → path-resolver)
- [x] tools/startup/launch-sentinel-hidden.ps1 (1 ref → path-resolver)
- [x] tools/consciousness/clickup-learning-engine.ps1 (3 refs → path-resolver)
- [x] tools/consciousness/embodiment-mapper.ps1 (4 refs → path-resolver)
- [x] tools/consciousness/counterfactual-simulation.ps1 (3 refs → path-resolver)
- [x] tools/consciousness/latent-variable-store.ps1 (2 refs → path-resolver)
- [x] tools/consciousness/entity-binding-system.ps1 (2 refs → path-resolver)

## Fase 8: Dashboard code updaten ✅
- [x] MetricsCollector.cs - JENGO_ROOT env var with <jengo-root> fallback
- [x] dashboard/README.md - path references updated

---

## Verification Counts
| Repo | Before (files) | After (files) | Notes |
|------|--------|-------|-------|
| jengo-system-private | 39 | 3 | path-resolver comment + 2 docs |
| jengo-system-machine | 15 | 0 | CLEAN |
| jengo-identity-machine | 3 | 2 | comment-only (Original: line in BATs) |
| jengo-identity-private | 94 | 93 | historical state/ files (SKIP per plan) |
| jengo-knowledge-private | 13 | 14 | historical docs with header notes (SKIP) |
| jengo-registry-machine | 0 | 0 | CLEAN |
| jengo-world-private | 1 | 1 | historical doc with header note (SKIP) |
| **Total** | **165** | **113** | **52 files cleaned, 110 remaining are historical/skipped** |

### Remaining references breakdown
- **Functional code:** 0 remaining (all scripts, BATs, configs migrated)
- **Documentation (comments/tracker):** 5 files (path-resolver comment, BAT origin comments, docs)
- **Historical docs with header notes:** 10 files (CORE_IDENTITY, AGI_CAPABILITIES, MEMORY, INSIGHTS, etc.)
- **Historical state/ files (SKIP):** ~98 files (Python scripts, JSONL data, world-model JSON - low impact, per plan)
