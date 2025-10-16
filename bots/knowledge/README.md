# Knowledge Base System

Production-ready Knowledge Base system for the Error Boundaries game engine. Provides semantic search, concept graphs, and change tracking for bot orchestration.

## Features

- **ChromaDB Integration**: Persistent vector storage for semantic search
- **NetworkX Concept Graph**: Relationship tracking between concepts
- **Async Support**: All query methods have async variants
- **Rich Seed Data**: 50+ game development concepts across 4 categories
- **Change Logging**: Track decisions and modifications made by bots
- **Multiple Query Methods**: Semantic search, graph traversal, category filtering

## Architecture

```
knowledge/
├── knowledge_base.py      # Main KB interface
├── embeddings.py          # Embedding generation utilities
├── graph_db.py           # NetworkX graph wrapper
├── first_principles/     # Seed data JSON files
│   ├── game_design.json  # Core game concepts
│   ├── rendering.json    # Graphics concepts
│   ├── mechanics.json    # Gameplay mechanics
│   └── narrative.json    # Story/narrative concepts
└── test_kb.py           # Test and demo script
```

## Installation

Required packages:
```bash
pip install chromadb networkx numpy
```

## Quick Start

```python
from knowledge import KnowledgeBase

# Initialize
kb = KnowledgeBase()

# Seed with first principles
kb.seed_knowledge()

# Query concepts
results = kb.query("How do I create a quest system?", n_results=5)

# Get related concepts
related = kb.get_related_concepts("player", max_depth=2)

# Log changes
kb.log_change(
    bot_name="orchestrator",
    action="created_quest",
    details={"quest_id": "main_quest_1"},
    related_concepts=["quest", "objective"]
)
```

## API Reference

### KnowledgeBase

#### `__init__(data_dir=None, first_principles_dir=None)`
Initialize the knowledge base with optional custom paths.

#### `seed_knowledge(force_reload=False)`
Load concepts from JSON files. Use `force_reload=True` to clear and reload.

#### `query(query_text, n_results=5, filter_metadata=None)`
Semantic search for relevant concepts.
- Returns: List of concepts with similarity scores
- Supports metadata filtering (e.g., `{"category": "combat"}`)

#### `query_async(query_text, n_results=5, filter_metadata=None)`
Async version of query.

#### `get_related_concepts(concept_id, max_depth=1, relationship_type=None)`
Traverse the concept graph to find related concepts.
- `max_depth`: How many hops to traverse (1 = direct neighbors)
- `relationship_type`: Filter by relationship ("related_to", "requires_component")

#### `get_related_concepts_async(...)`
Async version of get_related_concepts.

#### `log_change(bot_name, action, details, related_concepts=None)`
Log a change or decision made by a bot.
- Returns: Change ID

#### `log_change_async(...)`
Async version of log_change.

#### `get_changes_by_bot(bot_name, n_results=10)`
Get recent changes by a specific bot.

#### `get_concept_by_id(concept_id)`
Retrieve a specific concept by ID.

#### `get_concepts_by_category(category)`
Get all concepts in a category.

#### `get_concepts_by_type(concept_type)`
Get all concepts of a specific type.

#### `get_all_concepts()`
Get all concepts from the graph.

#### `get_stats()`
Get statistics about the knowledge base.

#### `save()`
Save graph to disk (ChromaDB auto-persists).

## Concept Structure

Each concept in the JSON files follows this structure:

```json
{
  "id": "quest",
  "type": "gameplay_mechanic",
  "category": "progression",
  "description": "Detailed description...",
  "related_to": ["objective", "reward"],
  "required_components": ["Quest", "QuestManager"],
  "example": {
    "id": "quest_main_1",
    "title": "The First Quest"
  }
}
```

## Categories

- **game_design**: Core game concepts (game, level, player, score, win/lose conditions)
- **rendering**: Graphics concepts (sprite, texture, camera, lighting, shaders)
- **mechanics**: Gameplay systems (quest, combat, inventory, physics, AI)
- **narrative**: Story elements (dialogue, choice, consequence, characters, factions)

## Example Usage

### Semantic Search

```python
# Find concepts related to a question
results = kb.query("How do I implement player health?", n_results=5)

for result in results:
    print(f"{result['concept_id']}: {result['document'][:100]}")
    print(f"Similarity: {1 - result['distance']:.3f}")
```

### Graph Traversal

```python
# Find all concepts related to 'player' within 2 hops
related = kb.get_related_concepts("player", max_depth=2)

# Filter by relationship type
required = kb.get_related_concepts("quest", relationship_type="requires_component")
```

### Change Tracking

```python
# Log a decision
kb.log_change(
    bot_name="game_designer_bot",
    action="designed_quest",
    details={
        "quest_id": "quest_tutorial_1",
        "objectives": ["learn_movement", "learn_combat"],
        "reasoning": "Tutorial needs to teach basic mechanics"
    },
    related_concepts=["quest", "objective", "tutorial"]
)

# Query past decisions
changes = kb.get_changes_by_bot("game_designer_bot")
```

### Category Filtering

```python
# Get all combat-related concepts
combat_concepts = kb.get_concepts_by_category("combat")

# Get all core concepts
core_concepts = kb.get_concepts_by_type("core_concept")

# Query with metadata filter
results = kb.query(
    "enemy behavior",
    filter_metadata={"category": "behavior"}
)
```

## Async Usage

```python
import asyncio

async def main():
    kb = KnowledgeBase()

    # Async query
    results = await kb.query_async("player movement")

    # Async graph traversal
    related = await kb.get_related_concepts_async("sprite", max_depth=2)

    # Async change logging
    change_id = await kb.log_change_async(
        bot_name="orchestrator",
        action="initialized_system",
        details={"timestamp": "2025-01-15T10:00:00"}
    )

asyncio.run(main())
```

## Testing

Run the test script:

```bash
python bots/knowledge/test_kb.py
```

This will:
1. Initialize the KB
2. Seed concepts from JSON files
3. Run various query tests
4. Demonstrate graph traversal
5. Test change logging
6. Show statistics

## Storage

- **ChromaDB**: Stored in `C:\Users\Matt-PC\Documents\Error Boundaries\data\knowledge.chromadb\`
- **Concept Graph**: Saved as pickle and GraphML in the same directory
- Both are persistent and loaded automatically on initialization

## Performance

- Initial seeding: ~2-3 seconds for 50+ concepts
- Query time: <100ms for most queries
- Graph traversal: <50ms for depth 1-2
- Concurrent queries supported via async methods

## Extending

### Adding New Concepts

Create a new JSON file in `first_principles/`:

```json
{
  "concepts": [
    {
      "id": "your_concept",
      "type": "your_type",
      "category": "your_category",
      "description": "...",
      "related_to": ["related_concept_1"],
      "required_components": ["Component1"],
      "example": {}
    }
  ]
}
```

Then run: `kb.seed_knowledge(force_reload=True)`

### Custom Embeddings

Replace the embedding generator in `embeddings.py` with your preferred model:
- sentence-transformers
- OpenAI embeddings
- Custom trained models

### Custom Relationships

Add new relationship types in your concept definitions and filter by them:

```python
# Add in JSON
"dependencies": ["concept1", "concept2"]

# Query in code
deps = kb.get_related_concepts("my_concept", relationship_type="dependency")
```

## Best Practices

1. **Seed once**: Call `seed_knowledge()` once at startup, not on every query
2. **Use async**: For web services or concurrent bots, use async methods
3. **Filter queries**: Use metadata filters to narrow results
4. **Log changes**: Always log bot decisions for auditability
5. **Save periodically**: Call `kb.save()` after major operations

## Troubleshooting

### "No concepts found"
- Ensure JSON files are in `first_principles/` directory
- Run `kb.seed_knowledge(force_reload=True)`

### "ChromaDB error"
- Check that the data directory is writable
- Try deleting the chromadb directory and reseeding

### "Import errors"
- Install required packages: `pip install chromadb networkx numpy`
- Check Python version (3.8+ recommended)

## Future Enhancements

- [ ] Integration with external LLMs for better embeddings
- [ ] Web API for remote access
- [ ] Visualization of concept graph
- [ ] Automatic concept extraction from code
- [ ] Version control for concept changes
- [ ] Multi-language support
- [ ] Concept validation and consistency checking

## License

Part of the Error Boundaries game engine project.
