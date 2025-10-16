"""
Example showing how to integrate the Knowledge Base with bot agents.
Demonstrates common patterns for bot usage.
"""

import asyncio
from knowledge import KnowledgeBase


class ExampleBot:
    """Example bot that uses the Knowledge Base."""

    def __init__(self, name: str, kb: KnowledgeBase):
        self.name = name
        self.kb = kb

    async def research_concept(self, concept_name: str):
        """Research a concept before implementing it."""
        print(f"\n[{self.name}] Researching: {concept_name}")

        # Query for the concept
        results = await self.kb.query_async(concept_name, n_results=3)

        if not results:
            print(f"[{self.name}] No information found about '{concept_name}'")
            return None

        # Get the most relevant result
        top_result = results[0]
        print(f"[{self.name}] Found: {top_result['concept_id']}")

        # Get related concepts
        related = await self.kb.get_related_concepts_async(
            top_result['concept_id'],
            max_depth=1
        )

        print(f"[{self.name}] Related concepts: {[c['concept_id'] for c in related[:5]]}")

        return {
            'concept': top_result,
            'related': related
        }

    async def implement_feature(self, feature_description: str):
        """Implement a feature using KB guidance."""
        print(f"\n[{self.name}] Planning to implement: {feature_description}")

        # Research the feature
        research = await self.research_concept(feature_description)

        if not research:
            return

        concept = research['concept']
        related = research['related']

        # Log the decision
        await self.kb.log_change_async(
            bot_name=self.name,
            action="implement_feature",
            details={
                "feature": feature_description,
                "primary_concept": concept['concept_id'],
                "related_concepts": [c['concept_id'] for c in related[:3]]
            },
            related_concepts=[concept['concept_id']]
        )

        print(f"[{self.name}] Implementation plan logged")

        # Get required components from graph
        if concept.get('graph_data'):
            components = concept['graph_data'].get('required_components', [])
            print(f"[{self.name}] Required components: {components}")

        return {
            'status': 'planned',
            'concept': concept['concept_id'],
            'components': components if concept.get('graph_data') else []
        }

    async def check_past_decisions(self):
        """Check what this bot has done before."""
        print(f"\n[{self.name}] Checking past decisions...")

        changes = self.kb.get_changes_by_bot(self.name, n_results=5)

        if not changes:
            print(f"[{self.name}] No past decisions found")
            return []

        print(f"[{self.name}] Found {len(changes)} past decisions:")
        for change in changes:
            print(f"  - {change['change_id']}")

        return changes

    async def explore_category(self, category: str):
        """Explore all concepts in a category."""
        print(f"\n[{self.name}] Exploring category: {category}")

        concepts = self.kb.get_concepts_by_category(category)

        print(f"[{self.name}] Found {len(concepts)} concepts in '{category}':")
        for concept in concepts[:10]:  # Show first 10
            print(f"  - {concept['concept_id']}: {concept.get('type', 'unknown')}")

        return concepts


class GameDesignerBot(ExampleBot):
    """Bot specialized in game design."""

    async def design_quest(self, quest_idea: str):
        """Design a quest using KB knowledge."""
        print(f"\n[{self.name}] Designing quest: {quest_idea}")

        # Research quest systems
        quest_info = await self.research_concept("quest system design")

        if not quest_info:
            return None

        # Get related concepts
        concept = quest_info['concept']
        related_ids = [c['concept_id'] for c in quest_info['related']]

        # Determine required concepts
        required = ['objective', 'reward', 'npc']
        available = [cid for cid in required if cid in related_ids]

        print(f"[{self.name}] Quest requires: {required}")
        print(f"[{self.name}] Available in KB: {available}")

        # Log the design
        await self.kb.log_change_async(
            bot_name=self.name,
            action="design_quest",
            details={
                "idea": quest_idea,
                "required_concepts": required,
                "design_complete": len(available) == len(required)
            },
            related_concepts=['quest'] + available
        )

        return {
            'quest_idea': quest_idea,
            'required': required,
            'available': available,
            'ready': len(available) == len(required)
        }


class RenderingBot(ExampleBot):
    """Bot specialized in rendering."""

    async def setup_rendering_pipeline(self):
        """Setup rendering using KB knowledge."""
        print(f"\n[{self.name}] Setting up rendering pipeline")

        # Get all rendering concepts
        concepts = await self.explore_category("rendering")

        # Find essential rendering concepts
        essential = ['sprite', 'texture', 'camera', 'layer', 'viewport']
        found = [c['concept_id'] for c in concepts if c['concept_id'] in essential]

        print(f"[{self.name}] Essential concepts: {essential}")
        print(f"[{self.name}] Found in KB: {found}")

        # Log the setup
        await self.kb.log_change_async(
            bot_name=self.name,
            action="setup_rendering",
            details={
                "essential_concepts": essential,
                "implemented": found
            },
            related_concepts=found
        )

        return {
            'status': 'configured',
            'concepts': found
        }


async def demo_bot_orchestration():
    """Demonstrate multiple bots working together."""
    print("=" * 70)
    print(" Bot Orchestration with Knowledge Base Demo")
    print("=" * 70)

    # Initialize KB
    kb = KnowledgeBase()
    kb.seed_knowledge(force_reload=False)

    # Create bots
    designer = GameDesignerBot("GameDesigner", kb)
    renderer = RenderingBot("RenderingBot", kb)
    generic = ExampleBot("GenericBot", kb)

    # GameDesigner bot designs a quest
    await designer.design_quest("Tutorial quest teaching player movement")

    # RenderingBot sets up rendering
    await renderer.setup_rendering_pipeline()

    # GenericBot implements a feature
    await generic.implement_feature("player health system")

    # Check past decisions
    await designer.check_past_decisions()
    await renderer.check_past_decisions()

    # Explore categories
    await generic.explore_category("combat")

    # Show final stats
    print("\n" + "=" * 70)
    print(" Final Knowledge Base Statistics")
    print("=" * 70)
    stats = kb.get_stats()
    print(f"Concepts: {stats['concepts_count']}")
    print(f"Changes: {stats['changes_count']}")
    print(f"Graph: {kb.graph_db}")

    # Save
    kb.save()
    print("\nKnowledge base saved!")


async def demo_concurrent_bots():
    """Demonstrate concurrent bot operations."""
    print("\n" + "=" * 70)
    print(" Concurrent Bot Operations Demo")
    print("=" * 70)

    kb = KnowledgeBase()
    kb.seed_knowledge(force_reload=False)

    # Create multiple bots
    bots = [
        ExampleBot(f"Bot_{i}", kb)
        for i in range(3)
    ]

    # Run concurrent queries
    queries = [
        "quest system",
        "combat mechanics",
        "rendering pipeline"
    ]

    print("\nRunning concurrent research tasks...")
    tasks = [
        bot.research_concept(query)
        for bot, query in zip(bots, queries)
    ]

    results = await asyncio.gather(*tasks)

    print("\nAll bots completed their research!")
    print(f"Results collected: {len([r for r in results if r is not None])}/{len(results)}")


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print(" Knowledge Base Bot Integration Examples")
    print("=" * 70)

    # Run demos
    asyncio.run(demo_bot_orchestration())
    asyncio.run(demo_concurrent_bots())

    print("\n" + "=" * 70)
    print(" Demo Complete!")
    print("=" * 70)
