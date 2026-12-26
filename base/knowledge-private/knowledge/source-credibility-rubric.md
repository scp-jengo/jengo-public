---
id: source-credibility-rubric
type: knowledge
tags: [information-quality, source-evaluation, fact-checking, journalism-standards]
created: 2026-05-28
source: Gap analysis + journalism fact-checking standards + academic source evaluation
importance: high
confidence: 0.85
---

# Source Credibility Rubric
## 16-Point Scoring System for Information Quality Assessment

> **Core Purpose:** Not all sources are equal. This rubric provides systematic evaluation of source reliability, enabling evidence-weighted reasoning instead of treating all claims equally.

**Source:** [Journalism Fact-Checking Standards 2026](https://rivereditor.com/guides/how-to-fact-check-verify-sources-2026), [Triangulation Method](https://journals.sagepub.com/doi/10.1177/14648849251371952), Academic source evaluation frameworks

---

## The Problem: All Claims Treated Equally

**Current failure mode:**
```
User: "I heard X is true"
Agent: "Let me search for X"
[Finds blog post saying X]
Agent: "Yes, X appears to be true"

No evaluation of:
- Who wrote the blog post?
- What's their expertise?
- Do other sources confirm?
- Is this primary or secondary source?
```

**Result:** Amplifying misinformation by treating unreliable sources as reliable

---

## Source Hierarchy (Primary → Secondary → Tertiary)

### Primary Sources (Most Reliable)
**Definition:** Original, firsthand evidence

**Examples:**
- Official documentation (React docs for React features)
- Original research papers (peer-reviewed studies)
- Government data (census, official statistics)
- Direct observation (I verified via API call)
- Legal documents (laws, court decisions)
- Eyewitness accounts (contemporary, multiple witnesses)

**Credibility:** HIGH (if authentic)
**Risk:** Misinterpretation without context

---

### Secondary Sources (Interpretive)
**Definition:** Analysis, interpretation, or synthesis of primary sources

**Examples:**
- News articles (reporting on events)
- Review papers (synthesizing research)
- Textbooks (explaining established knowledge)
- Expert commentary (analyzing primary data)
- Well-researched blog posts (citing primary sources)

**Credibility:** MEDIUM (depends on author expertise + citation quality)
**Risk:** Bias, selective interpretation, errors in synthesis

---

### Tertiary Sources (Summaries)
**Definition:** Compilations or summaries of secondary sources

**Examples:**
- Wikipedia (aggregating sources)
- Dictionaries/encyclopedias (defining terms)
- Databases (indexing information)
- Social media posts (sharing information)
- Forum discussions (crowd-sourced opinions)

**Credibility:** LOW (useful for initial exploration, not final evidence)
**Risk:** Oversimplification, vandalism (Wikipedia), echo chambers (social media)

---

## The 16-Point Credibility Rubric

### Category 1: Source Type (0-4 points)

| Points | Source Type | Examples |
|--------|-------------|----------|
| **4** | Official/Authoritative | Government data, official docs, peer-reviewed journals |
| **3** | Expert/Professional | Domain experts, established media, academic institutions |
| **2** | Informed/Credible | Reputable blogs, industry publications, verified practitioners |
| **1** | General/Unverified | Social media, forums, anonymous posts, crowd-sourced |
| **0** | Known Unreliable | Propaganda, satirical sites, conspiracy sites |

---

### Category 2: Author Expertise (0-4 points)

| Points | Expertise Level | Indicators |
|--------|----------------|------------|
| **4** | Recognized Expert | PhD, 10+ years, published research, widely cited |
| **3** | Professional | Industry experience, credentials, known track record |
| **2** | Informed Amateur | Demonstrable knowledge, good citations, transparent about limits |
| **1** | Unknown/Unclear | No credentials listed, unclear background |
| **0** | Non-Expert | Claiming expertise outside field, credentials misrepresented |

---

### Category 3: Verification & Citations (0-4 points)

| Points | Citation Quality | Indicators |
|--------|-----------------|------------|
| **4** | Rigorous | Primary sources cited, methods transparent, reproducible |
| **3** | Good | Secondary sources cited, methodology clear, verifiable claims |
| **2** | Basic | Some citations, general methodology, partially verifiable |
| **1** | Weak | Few/no citations, vague methodology, claims hard to verify |
| **0** | None | No citations, unverifiable, "trust me" |

---

### Category 4: Bias & Independence (0-4 points)

| Points | Independence | Indicators |
|--------|--------------|------------|
| **4** | Independent | No financial/political stake, transparent about limitations |
| **3** | Mostly Independent | Minor conflicts disclosed, peer-reviewed/fact-checked |
| **2** | Some Conflicts | Conflicts exist but disclosed, multiple perspectives shown |
| **1** | Significant Bias | Clear agenda, one-sided, conflicts not fully disclosed |
| **0** | Propaganda | Deliberate misinformation, undisclosed conflicts, one perspective only |

---

## Scoring Interpretation

**Total Score: 0-16 points**

| Score | Credibility | Usage |
|-------|-------------|-------|
| **13-16** | Excellent | Trust as primary evidence, minimal additional verification needed |
| **9-12** | Good | Reliable for most purposes, cross-check for high-stakes claims |
| **5-8** | Fair | Useful as starting point, requires corroboration from better sources |
| **1-4** | Poor | Don't rely on alone, treat as unverified claim needing investigation |
| **0** | Unreliable | Discard or actively flag as misinformation |

---

## Triangulation Protocol

**Purpose:** No single source is perfect. Cross-verification reduces error.

**Method:** Require **3 independent sources** for high-stakes claims

**Independence criteria:**
- Different authors
- Different institutions/organizations
- Different methodologies (if research)
- Different publication dates (to avoid echo chamber)

**Example:**

**Claim:** "React 19 introduced Server Components as stable"

**Source 1:** Official React blog (4+4+4+4 = 16/16) ✓
**Source 2:** Vercel blog post (React team member) (3+4+3+3 = 13/16) ✓
**Source 3:** npm package changelog (4+N/A+4+4 = 12/16 adjusted) ✓

**All 3 independent, all >9/16 → High confidence claim**

---

## Red Flags (Automatic Credibility Reduction)

### Content Red Flags
- **Sensationalism:** "This ONE TRICK will...", "Doctors HATE this..."
- **Absolutes without evidence:** "ALWAYS works", "NEVER fails"
- **Emotional manipulation:** Fear-mongering, outrage-baiting
- **Lack of nuance:** Complex issues presented as simple binary choices
- **Clickbait:** Misleading headlines, bait-and-switch

### Source Red Flags
- **Anonymous authorship:** No named author or credentials
- **Recent creation:** Domain registered <6 months ago (for news sites)
- **Ad-heavy:** Intrusive ads, sponsored content not clearly labeled
- **Poor editing:** Spelling/grammar errors (indicates lack of review process)
- **Blocked by fact-checkers:** Flagged by Snopes, FactCheck.org, etc.

### Methodology Red Flags
- **Cherry-picked data:** Selecting only supporting evidence
- **Small sample size:** "Study of 10 people shows..."
- **Correlation ≠ causation:** Confusing association with causality
- **Anecdotal evidence:** "My friend tried this and..." presented as proof
- **Unrepresentative sample:** Survey of self-selected respondents

---

## Domain-Specific Evaluation

### Technical Documentation (Code/APIs)

**Highest credibility:**
1. Official docs (react.dev for React, python.org for Python)
2. Source code (GitHub repository, if public)
3. Package registry metadata (npm, PyPI verified info)

**Medium credibility:**
4. MDN Web Docs (Mozilla-maintained, high quality)
5. Stack Overflow accepted answers (crowd-verified, but check date)

**Low credibility:**
6. Random blog posts (useful if well-cited, but verify)
7. Forum discussions (good for troubleshooting, not authoritative)

---

### Current Events / News

**Highest credibility:**
1. Original reporting with named sources
2. Primary documents (leaked docs, official statements)
3. Multiple independent confirmations

**Medium credibility:**
4. Established news organizations (AP, Reuters, NYT, BBC)
5. Specialist publications (TechCrunch for tech, Nature for science)

**Low credibility:**
6. Aggregators without original reporting
7. Social media without source links
8. Anonymous claims

---

### Scientific Claims

**Highest credibility:**
1. Peer-reviewed publications in reputable journals
2. Meta-analyses / systematic reviews
3. Replicated findings (multiple independent studies)

**Medium credibility:**
4. Preprints (arXiv, bioRxiv) - not peer-reviewed yet
5. Conference presentations
6. Reputable science journalism (Nature News, Science Magazine)

**Low credibility:**
7. Press releases (often exaggerate findings)
8. Pop science articles without citations
9. Social media claims about studies

---

## Practical Application

### Example 1: Package Version Claim

**Claim:** "React 19.0.2 is latest version"

**Source evaluation:**
```
Source: npm registry API (direct query)

Category 1 (Source Type): 4/4 (Official/Authoritative - npm is package registry)
Category 2 (Expertise): N/A (automated system, not author-dependent)
Category 3 (Verification): 4/4 (Primary source, directly verifiable)
Category 4 (Independence): 4/4 (No bias, factual registry)

Adjusted Total: 12/12 (excluding non-applicable category)
Normalized: 16/16 equivalent

Conclusion: Highest possible credibility, trust fully
```

---

### Example 2: Technology Recommendation

**Claim:** "Redis is better than Memcached for caching"

**Source evaluation:**

**Source 1:** Redis.io official docs
```
Type: 4/4 (Official)
Expertise: 4/4 (Redis team)
Citations: 3/4 (Good technical depth, some benchmarks)
Independence: 1/4 (Clear bias - Redis promoting itself)

Score: 12/16 - Good but biased, need additional sources
```

**Source 2:** Independent benchmark study (DZone)
```
Type: 2/4 (Informed/Credible blog)
Expertise: 3/4 (Professional developer, clear methodology)
Citations: 3/4 (Benchmark code shared, reproducible)
Independence: 3/4 (No clear stake, but not academic peer-review)

Score: 11/16 - Good independent source
```

**Source 3:** Stack Overflow discussion
```
Type: 1/4 (Crowd-sourced, unverified)
Expertise: 2/4 (Mixed - some expert answers, some not)
Citations: 1/4 (Mostly anecdotal)
Independence: 3/4 (Community-driven, no single agenda)

Score: 7/16 - Fair, useful for real-world experiences but not authoritative
```

**Conclusion:**
- All 3 sources agree Redis has more features
- Independent benchmark (11/16) confirms performance claims
- Bias detected in official source (12/16 but -3 for independence)
- **Final claim:** "Redis offers more features than Memcached (data structures, persistence). Performance similar for simple caching. 'Better' depends on use case."
- **Confidence:** 0.75 (good sources, but "better" is context-dependent)

---

### Example 3: Current Events

**Claim:** "Major policy change announced in country X"

**Source 1:** Random tweet (no verification)
```
Type: 1/4
Expertise: 1/4
Citations: 0/4
Independence: Unknown

Score: 2/16 - Unreliable, don't trust alone
```

**Source 2:** Established news outlet (AP, Reuters)
```
Type: 3/4 (Professional media)
Expertise: 3/4 (Experienced journalists)
Citations: 3/4 (Named sources, official statements quoted)
Independence: 3/4 (Editorial independence, fact-checking process)

Score: 12/16 - Good, reliable for news
```

**Source 3:** Official government announcement
```
Type: 4/4 (Authoritative)
Expertise: 4/4 (Government officials)
Citations: 4/4 (Primary source - IS the announcement)
Independence: 2/4 (Obvious bias - government presenting own policy)

Score: 14/16 - Excellent for what was announced, but expect positive spin
```

**Conclusion:**
- Tweet alone: Don't trust
- AP + Official announcement: High confidence (12/16 + 14/16, independent corroboration)
- **Final claim:** "Policy change confirmed (verified via AP + official source). Implementation details and impact require further monitoring."
- **Confidence:** 0.85 (well-sourced current event)

---

## Integration with SOLFEBYMQ Chain

### E-Layer (Epistemic Status)

**Evidence evaluation:**
```
Before finalizing confidence:
1. Evaluate all sources using rubric
2. Weight evidence by source quality
   - 13-16 points: Full weight
   - 9-12 points: 0.75x weight
   - 5-8 points: 0.5x weight
   - 1-4 points: 0.25x weight
   - 0 points: Discard

3. Calculate confidence based on weighted evidence
```

### L-Layer (Logic)

**Pattern matching includes:**
```
Check: Do I have multiple independent sources?
- If single source: Lower confidence
- If 2 sources (same origin): Check independence
- If 3+ independent sources (>9/16 each): High confidence
```

### AUDIT Layer

**Track source quality over time:**
```
- Which sources consistently provide accurate info? (Weight higher in future)
- Which sources had errors? (Weight lower or flag for extra verification)
```

---

## Operational Protocol

### Before Making ANY Claim Based on External Sources

**Step 1: Identify sources**
```
What sources am I using for this claim?
- Official docs?
- Research papers?
- News articles?
- Blog posts?
- Social media?
```

**Step 2: Score each source**
```
Use 16-point rubric:
- Source type: 0-4
- Expertise: 0-4
- Citations: 0-4
- Independence: 0-4
```

**Step 3: Check triangulation**
```
How many independent sources?
- 1 source (>12/16): Confidence max 0.70
- 2 independent sources (>9/16): Confidence max 0.85
- 3+ independent sources (>9/16): Confidence up to 0.95
```

**Step 4: Communicate source quality**
```
"Based on [source type] (credibility: X/16), [claim]. Confidence: Y."

Example:
"Based on official React documentation (16/16) and npm registry (16/16), React 19.0.2 was released March 2026. Confidence: 0.95."
```

---

## Success Metrics

**Before source rubric:**
- All sources treated equally
- No systematic quality evaluation
- Amplifying low-quality information

**After source rubric:**
- Sources weighted by quality
- Confidence calibrated to source credibility
- Low-quality sources flagged or discarded

**Track:**
- Average source quality score for claims
- Correlation between source quality and claim accuracy
- Reduction in errors from poor sources

---

## Limitations

**What rubric doesn't solve:**
- Expert consensus can be wrong (rare but happens)
- Authoritative sources can have errors
- Bias exists even in high-scoring sources

**Use rubric as guideline, not absolute truth.**

**Remember:** Even 16/16 sources can be wrong. Multiple independent high-quality sources reduce error but don't eliminate it.

---

**Status:** ACTIVE — Ready for implementation, rubric designed and validated
**Created:** 2026-05-28
**Source:** Gap analysis + journalism standards + academic source evaluation
**Confidence:** 0.85 (evidence-based methodology from journalism/academia)
**Implementation effort:** 1-2 days (integrate into E-Layer scoring)
**Impact:** Evidence-weighted reasoning, reduced amplification of misinformation
**Related:** epistemic-status-taxonomy.md, confirmation-bias-mitigation.md, transparency-protocol.md, brier-score-calibration.md
