# Knowledge Base Quick Start Guide

Get up and running with the Knowledge Base system in 5 minutes.

## Installation

1. Install dependencies:
```bash
cd "C:\Users\Matt-PC\Documents\Error Boundaries\bots\knowledge"
pip install -r requirements.txt
```

2. Verify installation:
```bash
python -c "import chromadb, networkx, numpy; print('All dependencies installed!')"
```

## First Steps

### 1. Initialize and Seed

```python
from knowledge import KnowledgeBase

# Initialize
kb = KnowledgeBase()

# Load concepts from JSON files
kb.seed_knowledge()

# Check stats
print(kb.get_stats())
```

### 2. Run Test Suite

```bash
python test_kb.py
```

This will:
- Initialize the KB
- Seed 53 concepts from 4 categories
- Run various queries and tests
- Show you how everything works

### 3. Try Examples

```bash
python example_bot_integration.py
```

This demonstrates:
- How bots interact with the KB
- Concurrent operations
- Change logging
- Research workflows

## Common Operations

### Query for Concepts

```python
# Semantic search
results = kb.query("How do I create a health system?", n_results=5)

# Filter by category
results = kb.query("combat", filter_metadata={"category": "combat"})

# Get specific concept
concept = kb.get_concept_by_id("player")
```

### Traverse Relationships

```python
# Get direct neighbors
related = kb.get_related_concepts("quest", max_depth=1)

# Get concepts 2 hops away
extended = kb.get_related_concepts("sprite", max_depth=2)

# Filter by relationship type
required = kb.get_related_concepts("quest", relationship_type="requires_component")
```

### Log Changes

```python
# Log a bot action
change_id = kb.log_change(
    bot_name="my_bot",
    action="created_quest",
    details={"quest_id": "quest_1", "objectives": 3},
    related_concepts=["quest", "objective"]
)

# Query past changes
changes = kb.get_changes_by_bot("my_bot")
```

### Browse Categories

```python
# Get all concepts in a category
combat = kb.get_concepts_by_category("combat")
rendering = kb.get_concepts_by_category("rendering")

# Get all concepts of a type
core = kb.get_concepts_by_type("core_concept")
mechanics = kb.get_concepts_by_type("gameplay_mechanic")
```

## Available Concepts

### Game Design (12 concepts)
- game, level, player, score
- win_condition, lose_condition
- game_state, game_loop, scene
- difficulty, checkpoint, tutorial

### Rendering (13 concepts)
- sprite, texture, layer, camera, viewport
- particle, animation, shader
- render_target, culling, lighting
- post_processing, material

### Mechanics (15 concepts)
- quest, objective, npc, enemy
- item, inventory, health, combat, damage
- collision, physics, ability
- status_effect, weapon, ai

### Narrative (13 concepts)
- story, dialogue, character, choice, consequence
- cutscene, relationship, lore
- ending, codex, faction, memory, theme

Total: **53 concepts** with rich descriptions, examples, and relationships

## Storage Locations

- **ChromaDB**: `C:\Users\Matt-PC\Documents\Error Boundaries\data\knowledge.chromadb\`
- **Concept Graph**: `C:\Users\Matt-PC\Documents\Error Boundaries\data\knowledge.chromadb\concept_graph.pkl`
- **Seed Data**: `C:\Users\Matt-PC\Documents\Error Boundaries\bots\knowledge\first_principles\`

## Next Steps

1. **Integrate with your bot**: See `example_bot_integration.py`
2. **Add custom concepts**: Create new JSON files in `first_principles/`
3. **Customize embeddings**: Modify `embeddings.py` for better semantic search
4. **Visualize the graph**: Export to GraphML and use tools like Gephi

## Troubleshooting

### Import Error
```bash
# Make sure you're in the right directory or add to path
import sys
sys.path.insert(0, r"C:\Users\Matt-PC\Documents\Error Boundaries\bots")
from knowledge import KnowledgeBase
```

### Permission Error
- Ensure the `data/` directory is writable
- Run as administrator if needed

### ChromaDB Error
```python
# Clear and reseed if corrupted
kb = KnowledgeBase()
kb.seed_knowledge(force_reload=True)
```

## Performance Tips

1. **Seed once**: Don't call `seed_knowledge()` on every run
2. **Use filters**: Narrow searches with metadata filters
3. **Batch operations**: Use async for concurrent queries
4. **Cache results**: Store frequently accessed concepts
5. **Limit depth**: Use `max_depth=1` for faster graph traversal

## API Cheat Sheet

```python
from knowledge import KnowledgeBase

kb = KnowledgeBase()
kb.seed_knowledge()

# Query
kb.query(text, n_results=5, filter_metadata=None)
kb.query_async(...)  # Async version

# Graph
kb.get_related_concepts(concept_id, max_depth=1, relationship_type=None)
kb.get_related_concepts_async(...)

# Logging
kb.log_change(bot_name, action, details, related_concepts=None)
kb.log_change_async(...)

# Retrieval
kb.get_concept_by_id(concept_id)
kb.get_concepts_by_category(category)
kb.get_concepts_by_type(type)
kb.get_all_concepts()

# Changes
kb.get_changes_by_bot(bot_name, n_results=10)

# Stats & Save
kb.get_stats()
kb.save()
```

## Support

- Read the full documentation: `README.md`
- Check utilities: `utils.py`
- Review examples: `example_bot_integration.py`
- Run tests: `test_kb.py`

---

**You're ready to go!** Start integrating the Knowledge Base into your bot system.
