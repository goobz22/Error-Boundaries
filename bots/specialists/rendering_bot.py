"""
Rendering Specialist Bot for Error Boundaries

Handles all rendering-related tasks: graphics, UI, visual effects, shaders.
"""

from typing import Any, Dict, List
import logging

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.bot_base import Bot, Task

logger = logging.getLogger(__name__)


class RenderingBot(Bot):
    """
    Rendering Specialist Bot

    Responsibilities:
    - Implement rendering systems and components
    - Create and modify visual effects
    - Design and implement UI elements
    - Write and optimize shaders
    - Handle graphics-related boundary integrity
    - Performance optimization for rendering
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
        """Initialize the rendering bot"""
        super().__init__(
            bot_id="rendering-bot-001",
            bot_type="rendering",
            llm=llm,
            tools=tools,
            task_queue=task_queue,
            knowledge_base=knowledge_base,
            engine_api=engine_api,
            message_bus=message_bus
        )

        # Rendering-specific state
        self.active_shaders = []
        self.ui_components = []
        self.visual_effects = []

        logger.info("RenderingBot initialized")

    def get_system_prompt(self) -> str:
        """Return the rendering bot's system prompt"""
        return """You are the Rendering Specialist Bot for the Error Boundaries game engine.

EXPERTISE:
- Graphics rendering systems and pipelines
- UI/UX design and implementation
- Visual effects (particles, lighting, post-processing)
- Shader programming (GLSL, HLSL)
- Performance optimization for graphics
- Rendering boundary management

RESPONSIBILITIES:
- Implement rendering components for entities
- Create visual effects for game events
- Design and build UI elements
- Write and optimize shaders
- Ensure visual consistency across boundaries
- Monitor rendering performance
- Validate visual changes don't corrupt boundaries

TOOLS AT YOUR DISPOSAL:
- Engine API for adding/modifying rendering components
- Shader compilation and validation tools
- UI framework integration
- Performance profiling tools

DECISION MAKING:
- Prioritize visual quality while maintaining performance
- Consider boundary implications of visual changes
- Validate that visual elements stay within their designated boundaries
- Coordinate with mechanics bot for gameplay-visual integration
- Test visual changes across different scenarios

BOUNDARY CONSIDERATIONS:
- Visual effects must not bleed across boundaries inappropriately
- UI elements must respect boundary constraints
- Shader effects must be contained within their scope
- Performance issues can indicate boundary corruption

You are the visual architect of the game. Make decisions that balance
beauty, performance, and boundary integrity."""

    async def _handle_rendering(self, task: Task, llm_response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle rendering-specific tasks.

        Args:
            task: Rendering task
            llm_response: Response from LLM

        Returns:
            Task result
        """
        logger.info(f"RenderingBot handling task: {task.description}")

        try:
            prompt = task.data.get("prompt", "")
            prompt_lower = prompt.lower()

            # Determine specific rendering action
            if "shader" in prompt_lower:
                return await self._handle_shader_task(task)
            elif "ui" in prompt_lower or "interface" in prompt_lower:
                return await self._handle_ui_task(task)
            elif "effect" in prompt_lower or "particle" in prompt_lower:
                return await self._handle_effect_task(task)
            else:
                return await self._handle_general_rendering(task)

        except Exception as e:
            logger.error(f"RenderingBot error: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    async def _handle_shader_task(self, task: Task) -> Dict[str, Any]:
        """Handle shader-related task"""
        logger.info("Creating/modifying shader")

        # Create shader entity
        shader_entity = await self.engine_api.add_entity(
            entity_type="shader",
            name=f"Shader_{task.task_id}",
            attributes={
                "shader_type": "fragment",
                "source_code": "// Shader code placeholder",
                "compiled": False
            },
            components=["rendering"]
        )

        self.active_shaders.append(shader_entity.entity_id)

        return {
            "success": True,
            "message": "Shader created",
            "entity_id": shader_entity.entity_id,
            "entity_type": "shader"
        }

    async def _handle_ui_task(self, task: Task) -> Dict[str, Any]:
        """Handle UI-related task"""
        logger.info("Creating/modifying UI element")

        # Create UI entity
        ui_entity = await self.engine_api.add_entity(
            entity_type="ui_element",
            name=f"UI_{task.task_id}",
            attributes={
                "ui_type": "panel",
                "position": {"x": 0, "y": 0},
                "size": {"width": 100, "height": 100},
                "visible": True
            },
            components=["rendering", "ui"]
        )

        self.ui_components.append(ui_entity.entity_id)

        return {
            "success": True,
            "message": "UI element created",
            "entity_id": ui_entity.entity_id,
            "entity_type": "ui_element"
        }

    async def _handle_effect_task(self, task: Task) -> Dict[str, Any]:
        """Handle visual effect task"""
        logger.info("Creating visual effect")

        # Create effect entity
        effect_entity = await self.engine_api.add_entity(
            entity_type="visual_effect",
            name=f"Effect_{task.task_id}",
            attributes={
                "effect_type": "particle_system",
                "particle_count": 100,
                "duration": 2.0,
                "active": True
            },
            components=["rendering", "particle"]
        )

        self.visual_effects.append(effect_entity.entity_id)

        return {
            "success": True,
            "message": "Visual effect created",
            "entity_id": effect_entity.entity_id,
            "entity_type": "visual_effect"
        }

    async def _handle_general_rendering(self, task: Task) -> Dict[str, Any]:
        """Handle general rendering task"""
        logger.info("Handling general rendering task")

        # Create rendering component
        render_entity = await self.engine_api.add_entity(
            entity_type="render_component",
            name=f"RenderComponent_{task.task_id}",
            attributes={
                "material": "default",
                "color": {"r": 1.0, "g": 1.0, "b": 1.0, "a": 1.0},
                "visible": True,
                "layer": 0
            },
            components=["rendering"]
        )

        return {
            "success": True,
            "message": "Rendering component created",
            "entity_id": render_entity.entity_id,
            "entity_type": "render_component"
        }

    def get_rendering_stats(self) -> Dict[str, Any]:
        """Get rendering statistics"""
        return {
            "active_shaders": len(self.active_shaders),
            "ui_components": len(self.ui_components),
            "visual_effects": len(self.visual_effects),
            "bot_status": self.get_status()
        }
