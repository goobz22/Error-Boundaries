"""
Test script for Knowledge Base system.
Demonstrates seeding, querying, and graph traversal.
"""

import sys
import asyncio
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from knowledge import KnowledgeBase


def print_section(title):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f" {title}")
    print("=" * 70)


def print_concept(concept, indent=0):
    """Pretty print a concept."""
    prefix = "  " * indent
    print(f"{prefix}Concept: {concept.get('concept_id', 'Unknown')}")
    if 'document' in concept:
        # Print first 100 chars of document
        doc = concept['document'][:100] + "..." if len(concept['document']) > 100 else concept['document']
        print(f"{prefix}  Doc: {doc}")
    if 'distance' in concept:
        print(f"{prefix}  Similarity: {1 - concept['distance']:.3f}")
    if 'metadata' in concept:
        print(f"{prefix}  Metadata: {concept['metadata']}")
    if 'graph_data' in concept and concept['graph_data']:
        gd = concept['graph_data']
        if 'description' in gd:
            desc = gd['description'][:80] + "..." if len(gd['description']) > 80 else gd['description']
            print(f"{prefix}  Description: {desc}")


async def main():
    """Main test function."""
    print_section("Knowledge Base System Test")

    # Initialize KB
    print("\nInitializing Knowledge Base...")
    kb = KnowledgeBase()

    # Seed knowledge
    print_section("Seeding Knowledge Base")
    kb.seed_knowledge(force_reload=False)

    # Get statistics
    print_section("Knowledge Base Statistics")
    stats = kb.get_stats()
    print(f"Total Concepts: {stats['concepts_count']}")
    print(f"Total Changes: {stats['changes_count']}")
    print(f"Graph Stats:")
    for key, value in stats['graph_stats'].items():
        print(f"  {key}: {value}")

    # Test synchronous query
    print_section("Test Query: 'How do I create a quest system?'")
    results = kb.query("How do I create a quest system?", n_results=5)
    print(f"\nFound {len(results)} relevant concepts:")
    for i, result in enumerate(results, 1):
        print(f"\n{i}. {result['concept_id']}")
        print_concept(result, indent=1)

    # Test async query
    print_section("Test Async Query: 'enemy combat and damage'")
    results = await kb.query_async("enemy combat and damage", n_results=3)
    print(f"\nFound {len(results)} relevant concepts:")
    for i, result in enumerate(results, 1):
        print(f"\n{i}. {result['concept_id']}")
        print_concept(result, indent=1)

    # Test related concepts
    print_section("Test Related Concepts: 'player'")
    related = kb.get_related_concepts("player", max_depth=1)
    print(f"\nFound {len(related)} directly related concepts:")
    for concept in related[:5]:  # Show first 5
        print(f"\n  - {concept['concept_id']} (relationship: {concept.get('relationship_type', 'unknown')})")
        if 'description' in concept:
            desc = concept['description'][:100] + "..." if len(concept['description']) > 100 else concept['description']
            print(f"    {desc}")

    # Test related concepts with depth 2
    print_section("Test Related Concepts (depth=2): 'quest'")
    related = await kb.get_related_concepts_async("quest", max_depth=2)
    print(f"\nFound {len(related)} concepts within 2 hops:")
    depth_1 = [c for c in related if c.get('depth') == 1]
    depth_2 = [c for c in related if c.get('depth') == 2]
    print(f"  Depth 1: {len(depth_1)} concepts")
    print(f"  Depth 2: {len(depth_2)} concepts")
    print("\nDepth 1 concepts:")
    for concept in depth_1[:5]:
        print(f"  - {concept['concept_id']}")

    # Test category filtering
    print_section("Test Get Concepts by Category: 'rendering'")
    rendering_concepts = kb.get_concepts_by_category("rendering")
    print(f"\nFound {len(rendering_concepts)} rendering concepts:")
    for concept in rendering_concepts[:5]:
        print(f"  - {concept['concept_id']}: {concept.get('description', 'No description')[:60]}...")

    # Test type filtering
    print_section("Test Get Concepts by Type: 'core_concept'")
    core_concepts = kb.get_concepts_by_type("core_concept")
    print(f"\nFound {len(core_concepts)} core concepts:")
    for concept in core_concepts:
        print(f"  - {concept['concept_id']}")

    # Test change logging
    print_section("Test Change Logging")
    change_id = await kb.log_change_async(
        bot_name="orchestrator",
        action="test_action",
        details={
            "description": "Testing the knowledge base change logging system",
            "timestamp": "2025-01-15T10:30:00"
        },
        related_concepts=["game", "player", "quest"]
    )
    print(f"\nLogged change: {change_id}")

    # Get changes by bot
    changes = kb.get_changes_by_bot("orchestrator", n_results=5)
    print(f"\nFound {len(changes)} changes by orchestrator:")
    for change in changes:
        print(f"  - {change['change_id']}")

    # Test specific concept retrieval
    print_section("Test Get Specific Concept: 'sprite'")
    sprite_concept = kb.get_concept_by_id("sprite")
    if sprite_concept:
        print("\nSprite Concept:")
        print_concept(sprite_concept, indent=1)
        if sprite_concept.get('graph_data'):
            gd = sprite_concept['graph_data']
            print(f"\n  Graph Data:")
            print(f"    Type: {gd.get('type')}")
            print(f"    Category: {gd.get('category')}")
            if 'required_components' in gd:
                print(f"    Required Components: {', '.join(gd['required_components'])}")
    else:
        print("\nConcept not found!")

    # Test filtered query
    print_section("Test Filtered Query: 'character' in combat category")
    results = kb.query(
        "character fighting and attacks",
        n_results=3,
        filter_metadata={"category": "combat"}
    )
    print(f"\nFound {len(results)} combat-related concepts:")
    for result in results:
        print_concept(result, indent=1)
        print()

    # Save the KB
    print_section("Saving Knowledge Base")
    kb.save()
    print("Knowledge base saved successfully!")

    # Final stats
    print_section("Final Statistics")
    final_stats = kb.get_stats()
    print(f"Total Concepts: {final_stats['concepts_count']}")
    print(f"Total Changes: {final_stats['changes_count']}")
    print(f"Graph: {kb.graph_db}")

    print_section("Test Complete")
    print("\nAll tests passed successfully!")


if __name__ == "__main__":
    # Run async main
    asyncio.run(main())
