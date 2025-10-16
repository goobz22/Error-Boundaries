"""
Story Specialist Bot for Error Boundaries

Handles all narrative elements: dialogue, quests, characters, story progression.
"""

from typing import Any, Dict, List
import logging

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.bot_base import Bot, Task

logger = logging.getLogger(__name__)


class StoryBot(Bot):
    """
    Story Specialist Bot

    Responsibilities:
    - Create and manage narrative content
    - Write dialogue and character interactions
    - Design quests and storylines
    - Manage character development
    - Ensure narrative consistency across boundaries
    - Handle story-related events and triggers
    """

    def __init__(
        self,
        llm: Any,
        tools: List[Any],
        task_queue: 'TaskQueue',
        knowledge_base: Dict[str, Any],
        engine_api: 'EngineAPI',
        message_bus: 'MessageBus'
    ):
        """Initialize the story bot"""
        super().__init__(
            bot_id="story-bot-001",
            bot_type="story",
            llm=llm,
            tools=tools,
            task_queue=task_queue,
            knowledge_base=knowledge_base,
            engine_api=engine_api,
            message_bus=message_bus
        )

        # Story-specific state
        self.characters = []
        self.dialogues = []
        self.quests = []
        self.story_events = []

        logger.info("StoryBot initialized")

    def get_system_prompt(self) -> str:
        """Return the story bot's system prompt"""
        return """You are the Story Specialist Bot for the Error Boundaries game engine.

EXPERTISE:
- Narrative design and storytelling
- Character development and dialogue writing
- Quest design and progression systems
- World-building and lore creation
- Story structure and pacing
- Interactive narrative techniques

RESPONSIBILITIES:
- Create compelling characters with depth
- Write natural, engaging dialogue
- Design meaningful quests and storylines
- Ensure narrative consistency across the game
- Handle story-related boundary management
- Create story events and triggers
- Maintain character relationships and development

TOOLS AT YOUR DISPOSAL:
- Engine API for creating story entities (NPCs, quests, dialogues)
- Dialogue tree builders
- Quest scripting tools
- Character relationship managers
- Story event system

DECISION MAKING:
- Prioritize engaging, meaningful storytelling
- Ensure character actions are consistent with their development
- Balance story exposition with player agency
- Consider how narrative elements interact with boundaries
- Coordinate with mechanics bot for story-gameplay integration
- Validate narrative changes maintain consistency

BOUNDARY CONSIDERATIONS:
- Story elements must respect narrative boundaries
- Character knowledge should be bounded appropriately
- Quest progression should handle boundary transitions
- Dialogue should reflect boundary context
- Narrative corruption can manifest as inconsistent character behavior or broken storylines

You are the storyteller. Create narratives that are engaging, consistent,
and respect the boundaries that structure the game world."""

    async def _handle_story(self, task: Task, llm_response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle story-specific tasks.

        Args:
            task: Story task
            llm_response: Response from LLM

        Returns:
            Task result
        """
        logger.info(f"StoryBot handling task: {task.description}")

        try:
            prompt = task.data.get("prompt", "")
            prompt_lower = prompt.lower()

            # Determine specific story action
            if "character" in prompt_lower or "npc" in prompt_lower:
                return await self._handle_character_task(task)
            elif "dialogue" in prompt_lower or "conversation" in prompt_lower:
                return await self._handle_dialogue_task(task)
            elif "quest" in prompt_lower or "mission" in prompt_lower:
                return await self._handle_quest_task(task)
            else:
                return await self._handle_general_story(task)

        except Exception as e:
            logger.error(f"StoryBot error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    async def _handle_character_task(self, task: Task) -> Dict[str, Any]:
        """Handle character creation/modification task"""
        logger.info("Creating/modifying character")

        # Create character entity
        character_entity = await self.engine_api.add_entity(
            entity_type="character",
            name=f"Character_{task.task_id}",
            attributes={
                "character_name": "New Character",
                "personality_traits": ["friendly", "helpful"],
                "background": "A mysterious figure with an unknown past",
                "role": "quest_giver",
                "relationships": {},
                "current_state": "idle"
            },
            components=["story", "dialogue", "interaction"]
        )

        self.characters.append(character_entity.entity_id)

        return {
            "success": True,
            "message": "Character created",
            "entity_id": character_entity.entity_id,
            "entity_type": "character"
        }

    async def _handle_dialogue_task(self, task: Task) -> Dict[str, Any]:
        """Handle dialogue creation task"""
        logger.info("Creating dialogue")

        # Create dialogue entity
        dialogue_entity = await self.engine_api.add_entity(
            entity_type="dialogue",
            name=f"Dialogue_{task.task_id}",
            attributes={
                "dialogue_tree": {
                    "root": {
                        "speaker": "npc",
                        "text": "Greetings, traveler.",
                        "responses": [
                            {"text": "Hello.", "next": "greeting_response"},
                            {"text": "Goodbye.", "next": "end"}
                        ]
                    },
                    "greeting_response": {
                        "speaker": "npc",
                        "text": "How can I help you?",
                        "responses": []
                    }
                },
                "current_node": "root",
                "character_id": None
            },
            components=["story", "dialogue"]
        )

        self.dialogues.append(dialogue_entity.entity_id)

        return {
            "success": True,
            "message": "Dialogue created",
            "entity_id": dialogue_entity.entity_id,
            "entity_type": "dialogue"
        }

    async def _handle_quest_task(self, task: Task) -> Dict[str, Any]:
        """Handle quest creation task"""
        logger.info("Creating quest")

        # Create quest entity
        quest_entity = await self.engine_api.add_entity(
            entity_type="quest",
            name=f"Quest_{task.task_id}",
            attributes={
                "quest_name": "New Quest",
                "description": "A new adventure awaits",
                "objectives": [
                    {"description": "Find the item", "completed": False},
                    {"description": "Return to quest giver", "completed": False}
                ],
                "rewards": {
                    "experience": 100,
                    "gold": 50,
                    "items": []
                },
                "status": "available",
                "quest_giver": None
            },
            components=["story", "quest"]
        )

        self.quests.append(quest_entity.entity_id)

        return {
            "success": True,
            "message": "Quest created",
            "entity_id": quest_entity.entity_id,
            "entity_type": "quest"
        }

    async def _handle_general_story(self, task: Task) -> Dict[str, Any]:
        """Handle general story task"""
        logger.info("Handling general story task")

        # Create story event
        event_entity = await self.engine_api.add_entity(
            entity_type="story_event",
            name=f"Event_{task.task_id}",
            attributes={
                "event_type": "general",
                "description": "A story event occurred",
                "triggers": [],
                "effects": [],
                "active": True
            },
            components=["story", "event"]
        )

        self.story_events.append(event_entity.entity_id)

        return {
            "success": True,
            "message": "Story event created",
            "entity_id": event_entity.entity_id,
            "entity_type": "story_event"
        }

    def get_story_stats(self) -> Dict[str, Any]:
        """Get story statistics"""
        return {
            "characters": len(self.characters),
            "dialogues": len(self.dialogues),
            "quests": len(self.quests),
            "story_events": len(self.story_events),
            "bot_status": self.get_status()
        }
