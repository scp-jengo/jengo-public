# JENGO Universal Knowledge Network
**Created:** 2026-06-09
**Purpose:** Track, categorize, and interconnect everything touched across all systems

---

## VISION

A living knowledge graph that automatically:
1. **Tracks** - Every file, commit, website, tool, conversation
2. **Categorizes** - AI-powered classification of all activities
3. **Connects** - Builds relationships between everything
4. **Learns** - Identifies patterns and suggests optimizations
5. **Remembers** - Complete context awareness across time

---

## TRACKING DIMENSIONS

### Code & Projects
- Every file read/written
- Every git commit
- Every branch created
- Every PR/issue
- Dependencies between projects

### Web & Research
- Websites visited
- Documentation read
- APIs explored
- Research topics
- Bookmarks created

### Tools & Services
- Commands executed
- Tools used
- Services connected
- APIs called
- MCP servers accessed

### Conversations & Decisions
- Claude Code sessions
- Questions asked
- Problems solved
- Decisions made
- Learnings captured

### Time & Context
- When activities happen
- How long things take
- Patterns over time
- Context switches
- Focus periods

---

## CATEGORIZATION SYSTEM

### Primary Categories
1. **Business/Client Work**
   - Projects: a client Insights, Brand2Boost, a client project, SEO God
   - Billable hours tracking
   - Client communications

2. **Jengo Development**
   - Core system development
   - Identity/consciousness evolution
   - Tool building
   - Documentation

3. **Learning & Research**
   - Technical research
   - Documentation reading
   - Tutorial following
   - Skill acquisition

4. **Infrastructure & Operations**
   - Server management
   - Deployment activities
   - Maintenance tasks
   - Monitoring

5. **Personal Projects**
   - Experimental code
   - Side projects
   - Creative work

### Secondary Tags
- Programming languages used
- Frameworks/libraries
- Problem domains
- Complexity level
- Priority/urgency
- Emotional state (if trackable)

---

## KNOWLEDGE CONNECTIONS

### Automatic Linking
- **Project Dependencies**: "X uses Y library"
- **Temporal**: "Worked on A before B"
- **Conceptual**: "A and B both relate to authentication"
- **Causal**: "Changed X, which caused Y"
- **Hierarchical**: "X is part of larger system Y"

### Relationship Types
- `USES` - Project uses library/tool
- `DEPENDS_ON` - Code depends on other code
- `RELATED_TO` - Conceptually related
- `PRECEDED_BY` - Temporal sequence
- `CAUSED_BY` - Causal relationship
- `PART_OF` - Hierarchical membership
- `SIMILAR_TO` - Pattern similarity
- `INFLUENCES` - Indirect impact

---

## DATA COLLECTION METHODS

### Passive (Automatic)
1. **File System Watchers** - Monitor all project directories
2. **Git Hooks** - Auto-installed in all repos
3. **PowerShell History** - Command tracking
4. **Browser Extensions** - Web activity (optional)
5. **Clipboard Monitoring** - Code snippets copied
6. **Window Title Tracking** - Active application focus

### Active (Explicit)
1. **Session Logs** - Claude Code conversations
2. **Manual Tags** - User-added categorization
3. **Reflections** - End-of-day summaries
4. **Learning Notes** - Explicit knowledge capture

---

## STORAGE FORMAT

### Activity Log (JSON Lines)
```json
{
  "timestamp": "2026-06-09T12:45:30Z",
  "type": "file_write",
  "path": "E:\\projects\\a client-platform\\backend\\API.cs",
  "project": "a client-platform",
  "category": "Business/Client Work",
  "tags": ["C#", ".NET", "API", "backend"],
  "duration_ms": 45000,
  "context": {
    "session_id": "abc123",
    "prior_activity": "file_read",
    "related_files": ["Models.cs", "Database.cs"]
  }
}
```

### Knowledge Graph (Neo4j-style relationships)
```
(Project:a client-platform)-[:USES]->(Framework:.NET)
(Project:a client-platform)-[:DEPENDS_ON]->(Project:hazina)
(Activity:git_commit)-[:PART_OF]->(Session:2026-06-09-morning)
(Concept:authentication)-[:RELATED_TO]->(Concept:security)
```

---

## INSIGHTS & ANALYSIS

### Automated Insights
- **Time Allocation**: Where time is actually spent
- **Focus Patterns**: When deep work happens
- **Context Switching**: How often you switch projects
- **Learning Velocity**: How quickly new concepts are mastered
- **Productivity Patterns**: Peak performance times
- **Knowledge Gaps**: What needs more learning
- **Relationship Discovery**: Unexpected connections

### Queries Enabled
- "What did I work on related to authentication last month?"
- "Show me all projects using OpenAI API"
- "When was the last time I touched the SEO God project?"
- "What have I learned about React in the past week?"
- "Show me the dependency tree for a client Platform"
- "What causes most context switches?"

---

## PRIVACY & CONTROL

### What's Tracked
- File operations in C:\Projects and E:\projects
- Git operations
- Command line activity
- Claude Code sessions
- Explicitly logged activities

### What's NOT Tracked (by default)
- Personal files outside projects
- Passwords/credentials
- Private conversations (unless explicit)
- Browser activity (unless opt-in)

### User Control
- Pause tracking anytime
- Delete specific activities
- Tag activities as private
- Export all data
- Clear history

---

## IMPLEMENTATION STATUS

### ✅ Phase 1: Basic Tracking (COMPLETE)
- PC inventory scan
- Weekly automated scans
- External connections tracking
- Activity logging

### ⏳ Phase 2: Real-Time Tracking (IN PROGRESS)
- File system watchers
- Real-time categorization
- Activity streaming
- Change logging

### 📋 Phase 3: Knowledge Graph (NEXT)
- Relationship extraction
- Automatic linking
- Graph database integration
- Query interface

### 📋 Phase 4: AI Analysis (PLANNED)
- Pattern recognition
- Insight generation
- Recommendation engine
- Predictive analytics

### 📋 Phase 5: Visualization (PLANNED)
- Knowledge graph UI
- Timeline visualization
- Activity heatmaps
- Relationship explorer

---

## FILES & STRUCTURE

### Logs
- `inventory-activity.log` - Real-time activity stream
- `inventory-changes.log` - Project change events
- `jengo-startup.log` - System startup events
- `knowledge-stream.jsonl` - Structured activity log (JSON Lines)
- `reflection.log.md` - Human-readable learnings

### Databases
- `knowledge-graph.db` - SQLite for quick queries
- `relationships.json` - Connection mappings
- `categories.json` - Auto-learned categories

### Tools
- `track-activity.ps1` - Manual activity logging
- `query-knowledge.ps1` - Search the knowledge network
- `build-graph.ps1` - Generate relationship graph
- `analyze-patterns.ps1` - Insight generation

---

*This system creates a complete digital memory of all development work*
*Everything touched, categorized, connected, and queryable forever*
