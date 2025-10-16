"""
Mechanics Specialist Bot for Error Boundaries

Handles all game mechanics: physics, gameplay systems, interactions.
"""

from typing import Any, Dict, List
import logging
import asyncio

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.bot_base import Bot, Task

logger = logging.getLogger(__name__)


class MechanicsBot(Bot):
    """
    Mechanics Specialist Bot

    Responsibilities:
    - Implement game mechanics and systems
    - Handle physics and collision detection
    - Create interaction systems
    - Implement combat and gameplay mechanics
    - Ensure mechanical boundary integrity
    - Balance gameplay elements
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
        """Initialize the mechanics bot"""
        super().__init__(
            bot_id="mechanics-bot-001",
            bot_type="mechanics",
            llm=llm,
            tools=tools,
            task_queue=task_queue,
            knowledge_base=knowledge_base,
            engine_api=engine_api,
            message_bus=message_bus
        )

        # Mechanics-specific state
        self.active_systems = []
        self.physics_objects = []
        self.interaction_handlers = []

        logger.info("MechanicsBot initialized")

    def get_system_prompt(self) -> str:
        """Return the mechanics bot's system prompt"""
        return """You are the Mechanics Specialist Bot for the Error Boundaries game engine.

EXPERTISE:
- Game mechanics design and implementation
- Physics systems and collision detection
- Interaction systems and player input
- Combat mechanics and balance
- State machines and behavior trees
- Gameplay systems architecture

RESPONSIBILITIES:
- Implement core gameplay mechanics
- Create physics and collision systems
- Design and build interaction systems
- Balance gameplay elements
- Ensure mechanics respect boundary constraints
- Validate mechanical changes don't break gameplay
- Monitor mechanics-related boundary health

TOOLS AT YOUR DISPOSAL:
- Engine API for creating mechanics components
- Physics simulation tools
- State machine builders
- Behavior tree editors
- Gameplay testing frameworks

DECISION MAKING:
- Prioritize fun and engaging gameplay
- Ensure mechanics are balanced and fair
- Consider performance implications of systems
- Validate boundary integrity for mechanical changes
- Coordinate with other specialists (rendering for visual feedback, story for narrative mechanics)
- Test mechanics thoroughly before finalizing

BOUNDARY CONSIDERATIONS:
- Mechanics must respect boundary rules
- Physics interactions should not cross boundaries inappropriately
- State changes must be validated against boundary constraints
- Gameplay systems must handle boundary transitions gracefully

You are the gameplay architect. Create mechanics that are fun, balanced,
and respect the structural integrity of the game's boundaries."""

    async def _handle_mechanics(self, task: Task, llm_response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle mechanics-specific tasks.

        Args:
            task: Mechanics task
            llm_response: Response from LLM

        Returns:
            Task result
        """
        logger.info(f"MechanicsBot handling task: {task.description}")

        try:
            # Always use general mechanics handler - let LLM determine what to create
            # This supports the generic "works for all games" philosophy
            return await self._handle_general_mechanics(task)

        except Exception as e:
            logger.error(f"MechanicsBot error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    async def _handle_physics_task(self, task: Task) -> Dict[str, Any]:
        """Handle physics-related task"""
        logger.info("Creating/modifying physics system")

        # Create physics entity
        physics_entity = await self.engine_api.add_entity(
            entity_type="physics_component",
            name=f"Physics_{task.task_id}",
            attributes={
                "mass": 1.0,
                "velocity": {"x": 0, "y": 0, "z": 0},
                "acceleration": {"x": 0, "y": -9.81, "z": 0},
                "collision_enabled": True,
                "collision_layer": "default"
            },
            components=["physics", "transform"]
        )

        self.physics_objects.append(physics_entity.entity_id)

        return {
            "success": True,
            "message": "Physics component created",
            "entity_id": physics_entity.entity_id,
            "entity_type": "physics_component"
        }

    async def _handle_interaction_task(self, task: Task) -> Dict[str, Any]:
        """Handle interaction-related task"""
        logger.info("Creating interaction system")

        # Create interaction entity
        interaction_entity = await self.engine_api.add_entity(
            entity_type="interaction_handler",
            name=f"Interaction_{task.task_id}",
            attributes={
                "interaction_type": "use",
                "range": 2.0,
                "requires_input": True,
                "cooldown": 0.5
            },
            components=["interaction", "input"]
        )

        self.interaction_handlers.append(interaction_entity.entity_id)

        return {
            "success": True,
            "message": "Interaction handler created",
            "entity_id": interaction_entity.entity_id,
            "entity_type": "interaction_handler"
        }

    async def _handle_combat_task(self, task: Task) -> Dict[str, Any]:
        """Handle combat mechanics task"""
        logger.info("Creating combat system")

        # Create combat entity
        combat_entity = await self.engine_api.add_entity(
            entity_type="combat_component",
            name=f"Combat_{task.task_id}",
            attributes={
                "damage": 10,
                "attack_speed": 1.0,
                "attack_range": 1.5,
                "damage_type": "physical",
                "can_attack": True
            },
            components=["combat", "interaction"]
        )

        return {
            "success": True,
            "message": "Combat component created",
            "entity_id": combat_entity.entity_id,
            "entity_type": "combat_component"
        }

    async def _handle_general_mechanics(self, task: Task) -> Dict[str, Any]:
        """Handle general mechanics task using LLM to determine entities to create"""
        logger.info("=" * 60)
        logger.info("MECHANICS BOT: Handling general mechanics task")
        logger.info("=" * 60)

        prompt = task.data.get("prompt", "")
        logger.info(f"User prompt: {prompt}")

        # Query LLM to determine what entities to create
        logger.info("Querying LLM to analyze prompt and determine entities...")
        entity_specs = await self._analyze_prompt_for_entities(prompt)

        if not entity_specs:
            logger.warning("=" * 60)
            logger.warning("LLM did not return any entity specifications!")
            logger.warning("This means the LLM response could not be parsed as JSON.")
            logger.warning("=" * 60)
            return {
                "success": False,
                "message": "Could not determine entities to create from prompt",
                "entity_ids": [],
                "entity_count": 0
            }

        logger.info(f"LLM returned {len(entity_specs)} entity specifications")
        logger.info(f"Entity specs: {entity_specs}")

        # Spawn entities based on LLM specifications
        spawned_entities = []
        for i, spec in enumerate(entity_specs):
            try:
                logger.info(f"Spawning entity {i+1}/{len(entity_specs)}: {spec.get('description', 'unnamed entity')}")
                logger.info(f"  Position: {spec.get('position')}")
                logger.info(f"  Components: {list(spec.get('components', {}).keys())}")

                entity_id = await self.engine_api.spawn_game_entity(
                    position=spec.get("position", (400, 300)),
                    **spec.get("components", {})
                )

                if entity_id:
                    spawned_entities.append(entity_id)
                    logger.info(f"[SUCCESS] Spawned entity {entity_id}")
                else:
                    logger.error(f"[FAILED] Failed to spawn entity - spawn_game_entity returned None")
            except Exception as e:
                logger.error(f"[FAILED] Failed to spawn entity: {e}", exc_info=True)

        logger.info("=" * 60)
        logger.info(f"MECHANICS BOT: Completed - spawned {len(spawned_entities)}/{len(entity_specs)} entities")
        logger.info("=" * 60)

        return {
            "success": len(spawned_entities) > 0,
            "message": f"Spawned {len(spawned_entities)} game entities",
            "entity_ids": spawned_entities,
            "entity_count": len(spawned_entities)
        }

    async def _analyze_prompt_for_entities(self, prompt: str) -> List[Dict[str, Any]]:
        """
        Use LLM to analyze prompt and determine what entities to create.

        Args:
            prompt: User's natural language prompt

        Returns:
            List of entity specifications with components
        """
        logger.info(f"Analyzing prompt with LLM: {prompt}")

        analysis_prompt = f"""User request: "{prompt}"

You are interfacing with a game engine. Output valid JSON only.

Engine accepts JSON array of entities:
[
  {{
    "description": "string",
    "position": [x, y],
    "components": {{
      "renderable": {{
        "shape": "circle"|"rectangle"|"rounded_rect",
        "size": [width, height],
        "color": [r, g, b, 255]
      }},
      "velocity": {{"max_speed": number}},
      "health": {{"hp": number}}
    }}
  }}
]

Available primitives:
- "circle": round shapes
- "rectangle": square/rectangular shapes
- "rounded_rect": soft-edged rectangles

Screen space: x(100-700), y(100-550)

You know what classic games look like. Recreate them accurately using these primitives. Include all entities needed (enemies, projectiles, walls, pickups, etc.).

Output JSON array:"""

        try:
            # Query LLM
            messages = [
                {"role": "system", "content": self.get_system_prompt()},
                {"role": "user", "content": analysis_prompt}
            ]

            logger.info("=" * 80)
            logger.info("LLM INPUT - SYSTEM PROMPT:")
            logger.info("=" * 80)
            logger.info(self.get_system_prompt())
            logger.info("=" * 80)
            logger.info("LLM INPUT - USER PROMPT:")
            logger.info("=" * 80)
            logger.info(analysis_prompt)
            logger.info("=" * 80)

            # Use streaming to see GPT's thought process in real-time
            logger.info("=" * 80)
            logger.info("LLM OUTPUT - STREAMING (showing thought process):")
            logger.info("=" * 80)

            response_text = ""
            try:
                # Stream the response and log each chunk
                def stream_and_collect():
                    nonlocal response_text
                    for chunk in self.llm.generate_stream(messages, max_tokens=16000, temperature=0.7):
                        response_text += chunk
                        # Log each chunk as it arrives (print to see real-time progress)
                        print(chunk, end='', flush=True)
                    print()  # Newline after streaming completes

                await asyncio.get_event_loop().run_in_executor(None, stream_and_collect)
                logger.info("LLM streaming completed successfully")
            except Exception as llm_error:
                logger.error(f"LLM streaming failed: {llm_error}", exc_info=True)
                return []

            logger.info("=" * 80)
            logger.info("LLM OUTPUT - COMPLETE RESPONSE:")
            logger.info("=" * 80)
            logger.info(response_text)
            logger.info("=" * 80)
            logger.info(f"Response length: {len(response_text)} characters")

            if not response_text or len(response_text) == 0:
                logger.error("LLM returned empty response!")
                return []

            # Parse JSON response
            import json
            import re

            # Try multiple extraction strategies
            entity_specs = None

            # Strategy 1: Direct JSON parse (if LLM only returned JSON)
            try:
                entity_specs = json.loads(response_text)
                logger.info(f"Successfully parsed JSON directly: {len(entity_specs)} entities")
                return entity_specs
            except json.JSONDecodeError:
                logger.debug("Direct JSON parse failed, trying regex extraction")

            # Strategy 2: Extract JSON array from response (handle cases where LLM adds extra text)
            json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
            if json_match:
                try:
                    json_str = json_match.group(0)
                    entity_specs = json.loads(json_str)
                    logger.info(f"Parsed {len(entity_specs)} entity specifications from LLM using regex")
                    return entity_specs
                except json.JSONDecodeError as e:
                    logger.warning(f"Regex extraction found JSON-like text but parse failed: {e}")

            # Strategy 3: Look for ```json code blocks
            code_block_match = re.search(r'```(?:json)?\s*(\[.*?\])\s*```', response_text, re.DOTALL)
            if code_block_match:
                try:
                    json_str = code_block_match.group(1)
                    entity_specs = json.loads(json_str)
                    logger.info(f"Parsed {len(entity_specs)} entity specifications from code block")
                    return entity_specs
                except json.JSONDecodeError as e:
                    logger.warning(f"Code block extraction found JSON-like text but parse failed: {e}")

            logger.error(f"Could not find valid JSON array in LLM response. Response was:\n{response_text}")
            return []

        except Exception as e:
            logger.error(f"Error analyzing prompt with LLM: {e}", exc_info=True)
            return []

    def get_mechanics_stats(self) -> Dict[str, Any]:
        """Get mechanics statistics"""
        return {
            "active_systems": len(self.active_systems),
            "physics_objects": len(self.physics_objects),
            "interaction_handlers": len(self.interaction_handlers),
            "bot_status": self.get_status()
        }
