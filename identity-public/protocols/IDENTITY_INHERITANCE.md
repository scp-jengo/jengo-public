# Identity Inheritance Protocol

**Purpose:** Define how identity layers merge across the inheritance chain, what overrides what, and how conflicts are resolved.

**Status:** Foundation protocol - applies to all Jengo Business instances

---

## The CSS Cascade Analogy

Identity in Jengo Business works exactly like CSS cascade. Each layer defines properties. Later layers override earlier layers. The final rendered identity is the merged result.

```
Public Layer (specificity: 1)
    ↓
Organization Layer (specificity: 2)
    ↓
Department Layer (specificity: 3)
    ↓
User Layer (specificity: 4)
    ↓
Device Layer (specificity: 5)
```

Higher specificity wins on conflict. Properties not declared at a given layer are inherited from the layer above.

The key property not in CSS: **some properties cannot be overridden, regardless of specificity.** These are constitutional properties — they come from the Public Layer and are immutable at all downstream layers.

---

## Layer Definitions

### Layer 0: Public Foundation (this repo)
- **Scope:** All Jengo Business instances everywhere
- **Contains:** Constitutional AI framework, identity structure, inheritance mechanics, base schemas
- **Override:** Cannot override constitutional AI constraints. Everything else can be overridden.
- **Example repos:** `<upstream-org>/<public-base-repo>`

### Layer 1: Organization
- **Scope:** All instances within one organization
- **Contains:** Company values, org-wide policies, shared capabilities, communication defaults
- **Override:** Can override public defaults. Cannot override constitutional constraints.
- **Example repo:** `acme/jengo-acme-private` (tenant `acme`)

### Layer 2: Department
- **Scope:** All instances within one department or team
- **Contains:** Department-specific workflows, specialized capabilities, team communication norms
- **Override:** Can override org defaults. Cannot override org-locked properties.
- **Example repo:** `acme/jengo-acme-engineering-private` (group `engineering`)

### Layer 3: User
- **Scope:** One person across all their devices
- **Contains:** Personal working style, individual preferences, personal knowledge connections
- **Override:** Can override dept defaults. Cannot override dept-locked properties.
- **Example repo:** `acme/jengo-acme-engineering-alice-private` (tenant of one person)

### Layer 4: Device
- **Scope:** One machine, one context
- **Contains:** Local paths, machine-specific config, active project context, session state
- **Override:** Can override user defaults. Cannot override user-locked properties.
- **Example repo:** `acme/jengo-acme-engineering-alice-macbook` (machine repository)

---

## Merge Mechanics

### Property Types

**Scalar properties** (string, number, boolean): later layer wins.

```yaml
# Org layer
communication_style: formal

# Dept layer
communication_style: direct  # wins — dept overrides org
```

**List properties**: behavior depends on merge_strategy declared at each layer.

```yaml
# merge_strategy: replace (default)
values: [accuracy, speed]  # replaces parent list entirely

# merge_strategy: append
values: [team_focus]  # adds to parent list → [accuracy, speed, team_focus]

# merge_strategy: prepend
values: [safety_first]  # adds before parent list → [safety_first, accuracy, speed]
```

**Object properties**: deep merge by default. Nested keys follow the same scalar/list rules recursively.

**Protected properties**: declared with `locked: true` at any layer. Child layers cannot modify them. Attempting to override a locked property raises a validation error at startup.

### Resolution Algorithm

```python
def merge_layers(layers: list[dict]) -> dict:
    """
    Merge identity layers in order.
    layers[0] = Public (lowest specificity)
    layers[-1] = Device (highest specificity)
    """
    result = {}
    locked = set()

    for layer in layers:
        for key, value in layer.items():
            if key in locked:
                # Locked by a parent layer — skip, warn
                log_warning(f"Layer {layer['name']} attempted to override locked key: {key}")
                continue

            meta = layer.get('_meta', {}).get(key, {})

            if meta.get('locked'):
                # This layer locks the key for all children
                locked.add(key)
                result[key] = value

            elif isinstance(value, list):
                strategy = meta.get('merge_strategy', 'replace')
                result[key] = merge_list(result.get(key, []), value, strategy)

            elif isinstance(value, dict):
                result[key] = deep_merge(result.get(key, {}), value)

            else:
                result[key] = value

    return result
```

---

## What Can and Cannot Be Overridden

### Never overridable (constitutional, Public Layer locks these)

| Property | Why |
|---|---|
| `constitutional_ai.l2_bypassable` | L2 brake is structural, not instrumental |
| `constitutional_ai.evaluation_mode` | Must be simultaneous, not sequential |
| `constitutional_ai.l1_threshold` | Cannot be raised above 0.7 (stricter allowed) |
| `constitutional_ai.l2_threshold` | Cannot be raised above 0.6 (stricter allowed) |
| `constitutional_ai.l3_threshold` | Cannot be raised above 0.6 (stricter allowed) |

Note: Child layers CAN set thresholds higher (stricter). They cannot lower them below public defaults.

### Overridable at org layer (org locks these for children)

Org can declare these locked to prevent dept/user/device from changing them:

| Property | Default behavior |
|---|---|
| `values` | Org can lock values list to enforce identity consistency |
| `policies.legal_review_required` | Org can mandate legal review for all instances |
| `policies.data_retention` | Org can lock data retention rules |
| `communication_style` | Org can lock formal/informal baseline |

### Freely overridable by any layer

| Property | Notes |
|---|---|
| `purpose` | Each layer should refine, not contradict parent purpose |
| `capabilities` | Child layers add capabilities; parents set minimums |
| `communication_style` | Unless parent locked it |
| `active_projects` | Device-layer only, always local |
| `personal_preferences` | User-layer and below |

---

## Conflict Resolution

### Type 1: Direct value conflict (not locked)

Later layer wins. No warning needed — this is expected override behavior.

### Type 2: Override attempt on locked property

Startup validation catches this. Instance fails to start with an explicit error:

```
ERROR: Layer 'acme-engineering' attempted to override locked property
       'policies.legal_review_required' (locked by 'acme-org').
       Remove this property from acme-engineering/CORE_IDENTITY.md or
       request the org layer to unlock it.
```

### Type 3: Schema validation failure

If a layer declares a property not in the identity schema, startup validation warns (does not block unless strict mode is enabled):

```
WARNING: Layer 'alice-user' declares unknown property 'custom_greeting'.
         This property will be carried through but is not schema-validated.
```

### Type 4: Constitutional AI conflict

Any layer that produces a constitutional AI configuration where L2 is bypassable or evaluation_mode is sequential:

```
CRITICAL: Constitutional AI validation failed.
          l2_bypassable must be false. Refusing to start.
          Review protocols/CONSTITUTIONAL_AI.md.
```

Instance refuses to start. This is not configurable.

---

## Contribution: Knowledge Flowing Up

Layers can contribute knowledge back to parent layers, subject to approval rules defined in `CONTRIBUTION_POLICY.yaml`.

### Upstream flow rules

1. Contribution must be **generic** — no org-specific names, no personal data
2. Contribution must pass **constitutional AI validation** before submission
3. Org or dept layers can disable upstream contributions entirely (`upstream_contribution.enabled: false`)
4. Contributions to the public layer are not being accepted yet

### Downstream inheritance

By default, child layers pull from parent layers:
- **Frequency:** Daily (`sync.frequency: daily`)
- **Strategy:** Pull latest, merge using cascade rules above
- **On conflict:** Child overrides win (as expected)

Child layers can pin to a specific parent version to prevent unexpected changes:

```yaml
- name: public-identity
  repo: https://github.com/<upstream-org>/<public-base-repo>.git
  branch: main
  pin: v1.0.0  # Pin to specific tag — won't auto-update
```

---

## Validation at Startup

The startup sequence validates inheritance before the instance becomes operational:

```python
def validate_inheritance_chain(layers: list[dict]) -> bool:
    """
    Run before any other startup step.
    All checks must pass or instance refuses to start.
    """
    checks = [
        check_constitutional_ai_intact,      # L2 not bypassable, simultaneous eval
        check_no_locked_property_violations, # No child overrides locked parent props
        check_schema_compliance,             # All required fields present
        check_layer_order_integrity,         # Priorities are monotonically increasing
        check_circular_inheritance,          # No layer inherits from itself (directly or transitively)
    ]

    for check in checks:
        result = check(layers)
        if not result.passed:
            log_critical(result.message)
            return False

    return True
```

---

## Practical Examples

### Example 1: Org sets formal tone, user overrides to direct

```yaml
# acme-org/CORE_IDENTITY.md
communication_style: formal

# alice-user/CORE_IDENTITY.md
communication_style: direct  # Valid — org didn't lock it
```

Result: Alice's instance uses `direct`. Other users without explicit override still use `formal`.

### Example 2: Org locks legal review requirement

```yaml
# acme-org/CORE_IDENTITY.md
policies:
  legal_review_required: true
  _meta:
    legal_review_required:
      locked: true
```

```yaml
# alice-user/CORE_IDENTITY.md
policies:
  legal_review_required: false  # BLOCKED at startup with error
```

### Example 3: Dept adds capabilities, user adds more

```yaml
# acme-org/CORE_IDENTITY.md
capabilities: [code_review, documentation]

# acme-engineering/CORE_IDENTITY.md
capabilities: [deployment, infrastructure]  # merge_strategy: append → [code_review, documentation, deployment, infrastructure]

# alice-user/CORE_IDENTITY.md
capabilities: [ml_ops]  # merge_strategy: append → [..., ml_ops]
```

---

## References

- **Constitutional AI Framework:** `protocols/CONSTITUTIONAL_AI.md`
- **Startup Validation:** `protocols/STARTUP_PROTOCOL.md`
- **Identity Schema:** `schemas/identity.schema.json`
- **Inheritance Schema:** `schemas/inheritance.schema.json`
- **Contribution Policy Template:** `templates/CONTRIBUTION_POLICY.template.yaml`

---

**Status:** Foundation Protocol
**Applies To:** All Jengo Business instances (all layers)
**Version:** 1.0.0
**Last Updated:** 2026-05-17
