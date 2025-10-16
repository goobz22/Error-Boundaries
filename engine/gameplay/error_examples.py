"""
Error examples for the bug fixing gameplay mechanic.

Each error type represents a common programming mistake that players
must identify and fix to heal error boundaries.
"""

from dataclasses import dataclass
from typing import Dict, Any, Optional
import random


@dataclass
class ErrorExample:
    """
    Represents a specific error that can manifest in the game world.

    Attributes:
        error_type: Type of error (e.g., "NegativeHealthError")
        error_message: The error message shown to the player
        broken_code: The buggy code snippet
        fixed_code: The correct code after fixing
        difficulty: Difficulty level (1-10)
        boundary_name: Which boundary this error affects
        hints: Optional hints to help player
        xp_reward: XP awarded for fixing
        skill_reward: Which skill is improved
        skill_reward_amount: Amount of skill points
    """
    error_type: str
    error_message: str
    broken_code: str
    fixed_code: str
    difficulty: int
    boundary_name: str
    hints: list[str]
    xp_reward: int
    skill_reward: str
    skill_reward_amount: int
    description: str = ""

    def validate_fix(self, player_code: str) -> tuple[bool, str]:
        """
        Validate if player's fix is correct.

        Args:
            player_code: The code the player submitted

        Returns:
            Tuple of (is_correct, feedback_message)
        """
        # Normalize whitespace for comparison
        player_normalized = " ".join(player_code.split())
        fixed_normalized = " ".join(self.fixed_code.split())

        if player_normalized == fixed_normalized:
            return True, "Perfect! Your fix is correct!"

        # Check for common partial fixes
        if "if" in player_code and "if" in self.fixed_code:
            if player_code.count("if") == self.fixed_code.count("if"):
                return False, "You're on the right track with the conditional, but the logic isn't quite right."

        if ">" in player_code or "<" in player_code or "==" in player_code:
            return False, "Check your comparison operators carefully."

        if "None" in player_code and "None" in self.fixed_code:
            return False, "Good attempt at None checking, but verify the condition."

        return False, "That fix doesn't solve the issue. Try again!"


# Error Examples Database
ERROR_EXAMPLES: Dict[str, list[ErrorExample]] = {}


# ==================== NEGATIVE HEALTH ERROR ====================
ERROR_EXAMPLES["NegativeHealthError"] = [
    ErrorExample(
        error_type="NegativeHealthError",
        error_message="Health value went negative! Player has -50 HP.",
        broken_code="""def take_damage(health, damage):
    health = health - damage
    return health""",
        fixed_code="""def take_damage(health, damage):
    health = health - damage
    if health < 0:
        health = 0
    return health""",
        difficulty=2,
        boundary_name="combat",
        hints=[
            "Health should never go below zero",
            "Add a check after subtracting damage",
            "Use an if statement to clamp the value"
        ],
        xp_reward=100,
        skill_reward="debugger",
        skill_reward_amount=5,
        description="The combat system isn't preventing health from going negative."
    ),
    ErrorExample(
        error_type="NegativeHealthError",
        error_message="Entity health underflowed to -200 HP during regeneration.",
        broken_code="""def regenerate_health(current, max_hp, regen_rate):
    new_health = current + regen_rate
    return new_health""",
        fixed_code="""def regenerate_health(current, max_hp, regen_rate):
    new_health = current + regen_rate
    if new_health > max_hp:
        new_health = max_hp
    return new_health""",
        difficulty=3,
        boundary_name="combat",
        hints=[
            "Health shouldn't exceed maximum HP",
            "Compare new_health with max_hp",
            "Clamp the regenerated value"
        ],
        xp_reward=150,
        skill_reward="debugger",
        skill_reward_amount=8,
        description="Regeneration system allows health to exceed maximum value."
    ),
]


# ==================== MISSING SPRITE ERROR ====================
ERROR_EXAMPLES["MissingSpriteError"] = [
    ErrorExample(
        error_type="MissingSpriteError",
        error_message="FileNotFoundError: sprite 'enemy.png' not found",
        broken_code="""def load_sprite(name):
    path = f"assets/{name}"
    return load_image(path)""",
        fixed_code="""def load_sprite(name):
    path = f"assets/sprites/{name}"
    return load_image(path)""",
        difficulty=1,
        boundary_name="rendering",
        hints=[
            "Check the file path - is it complete?",
            "Sprites are in a subfolder",
            "Look at the directory structure"
        ],
        xp_reward=50,
        skill_reward="debugger",
        skill_reward_amount=3,
        description="Sprite loading is looking in the wrong directory."
    ),
    ErrorExample(
        error_type="MissingSpriteError",
        error_message="KeyError: sprite 'player_idle' not in sprite cache",
        broken_code="""def get_sprite(sprite_name):
    return sprite_cache[sprite_name]""",
        fixed_code="""def get_sprite(sprite_name):
    if sprite_name in sprite_cache:
        return sprite_cache[sprite_name]
    return default_sprite""",
        difficulty=3,
        boundary_name="rendering",
        hints=[
            "What if the sprite isn't in the cache?",
            "Add error handling",
            "Provide a fallback sprite"
        ],
        xp_reward=150,
        skill_reward="debugger",
        skill_reward_amount=7,
        description="No error handling for missing sprites in cache."
    ),
]


# ==================== INVALID QUEST ERROR ====================
ERROR_EXAMPLES["InvalidQuestError"] = [
    ErrorExample(
        error_type="InvalidQuestError",
        error_message="Quest objective requires 10 items but only 5 exist in game",
        broken_code="""def create_collect_quest(item_id, quantity):
    quest = Quest()
    quest.objective = f"Collect {quantity} {item_id}"
    return quest""",
        fixed_code="""def create_collect_quest(item_id, quantity):
    available = get_item_spawn_count(item_id)
    if quantity > available:
        quantity = available
    quest = Quest()
    quest.objective = f"Collect {quantity} {item_id}"
    return quest""",
        difficulty=5,
        boundary_name="quests",
        hints=[
            "Check if enough items exist before setting the requirement",
            "Query the world state first",
            "Clamp the quantity to available items"
        ],
        xp_reward=250,
        skill_reward="logic_guru",
        skill_reward_amount=12,
        description="Quest system doesn't validate if objectives are achievable."
    ),
    ErrorExample(
        error_type="InvalidQuestError",
        error_message="Quest requires defeating boss 'DragonLord' which doesn't exist",
        broken_code="""def assign_quest(player, quest_id):
    quest = load_quest(quest_id)
    player.active_quests.append(quest)""",
        fixed_code="""def assign_quest(player, quest_id):
    quest = load_quest(quest_id)
    if validate_quest_objectives(quest):
        player.active_quests.append(quest)
        return True
    return False""",
        difficulty=4,
        boundary_name="quests",
        hints=[
            "Validate quest objectives before assigning",
            "Check if required entities exist",
            "Return success/failure status"
        ],
        xp_reward=200,
        skill_reward="logic_guru",
        skill_reward_amount=10,
        description="No validation before assigning quests to players."
    ),
]


# ==================== NULL REFERENCE ERROR ====================
ERROR_EXAMPLES["NullReferenceError"] = [
    ErrorExample(
        error_type="NullReferenceError",
        error_message="AttributeError: 'NoneType' object has no attribute 'x'",
        broken_code="""def move_to_target(entity, target):
    dx = target.x - entity.x
    dy = target.y - entity.y
    entity.move(dx, dy)""",
        fixed_code="""def move_to_target(entity, target):
    if target is None:
        return
    dx = target.x - entity.x
    dy = target.y - entity.y
    entity.move(dx, dy)""",
        difficulty=2,
        boundary_name="ai",
        hints=[
            "What if target is None?",
            "Add a null check",
            "Validate target before accessing properties"
        ],
        xp_reward=100,
        skill_reward="debugger",
        skill_reward_amount=6,
        description="AI system doesn't check if target exists before accessing it."
    ),
    ErrorExample(
        error_type="NullReferenceError",
        error_message="TypeError: Cannot read property 'inventory' of None",
        broken_code="""def add_item_to_player(item_id, quantity):
    player = get_player()
    player.inventory.add(item_id, quantity)""",
        fixed_code="""def add_item_to_player(item_id, quantity):
    player = get_player()
    if player is None or player.inventory is None:
        return False
    player.inventory.add(item_id, quantity)
    return True""",
        difficulty=3,
        boundary_name="inventory",
        hints=[
            "Check if player exists",
            "Also check if inventory exists",
            "Return a status to indicate success"
        ],
        xp_reward=150,
        skill_reward="debugger",
        skill_reward_amount=8,
        description="Inventory system assumes player always exists."
    ),
]


# ==================== INDEX OUT OF BOUNDS ERROR ====================
ERROR_EXAMPLES["IndexOutOfBoundsError"] = [
    ErrorExample(
        error_type="IndexOutOfBoundsError",
        error_message="IndexError: list index out of range (index: 5, length: 3)",
        broken_code="""def get_inventory_item(inventory, slot):
    return inventory[slot]""",
        fixed_code="""def get_inventory_item(inventory, slot):
    if slot >= 0 and slot < len(inventory):
        return inventory[slot]
    return None""",
        difficulty=2,
        boundary_name="inventory",
        hints=[
            "Check if slot index is valid",
            "Compare with list length",
            "Return None if out of bounds"
        ],
        xp_reward=100,
        skill_reward="syntax_mastery",
        skill_reward_amount=6,
        description="No bounds checking when accessing inventory slots."
    ),
    ErrorExample(
        error_type="IndexOutOfBoundsError",
        error_message="IndexError: Accessing patrol_points[5] but only 3 points exist",
        broken_code="""def get_next_patrol_point(ai):
    ai.patrol_index = ai.patrol_index + 1
    return ai.patrol_points[ai.patrol_index]""",
        fixed_code="""def get_next_patrol_point(ai):
    ai.patrol_index = ai.patrol_index + 1
    if ai.patrol_index >= len(ai.patrol_points):
        ai.patrol_index = 0
    return ai.patrol_points[ai.patrol_index]""",
        difficulty=4,
        boundary_name="ai",
        hints=[
            "What happens when you reach the last patrol point?",
            "The index should wrap around",
            "Use modulo or reset to 0"
        ],
        xp_reward=200,
        skill_reward="logic_guru",
        skill_reward_amount=10,
        description="Patrol system doesn't loop back to start."
    ),
    ErrorExample(
        error_type="IndexOutOfBoundsError",
        error_message="IndexError: dialogue_choices[3] out of range (only 2 choices)",
        broken_code="""def select_dialogue_choice(dialogue, choice_index):
    selected = dialogue.choices[choice_index]
    return selected.next_node""",
        fixed_code="""def select_dialogue_choice(dialogue, choice_index):
    if choice_index < 0 or choice_index >= len(dialogue.choices):
        return dialogue.default_node
    selected = dialogue.choices[choice_index]
    return selected.next_node""",
        difficulty=3,
        boundary_name="dialogue",
        hints=[
            "Validate the choice index",
            "Check both upper and lower bounds",
            "Provide a default fallback"
        ],
        xp_reward=150,
        skill_reward="syntax_mastery",
        skill_reward_amount=8,
        description="Dialogue system doesn't validate player choice indices."
    ),
]


def get_random_error(boundary_name: Optional[str] = None,
                     difficulty_range: Optional[tuple[int, int]] = None) -> ErrorExample:
    """
    Get a random error example.

    Args:
        boundary_name: Filter by boundary (None = any boundary)
        difficulty_range: Tuple of (min_difficulty, max_difficulty)

    Returns:
        Random ErrorExample matching criteria
    """
    # Collect all matching errors
    matching_errors = []

    for error_type, examples in ERROR_EXAMPLES.items():
        for example in examples:
            # Check boundary filter
            if boundary_name and example.boundary_name != boundary_name:
                continue

            # Check difficulty filter
            if difficulty_range:
                min_diff, max_diff = difficulty_range
                if not (min_diff <= example.difficulty <= max_diff):
                    continue

            matching_errors.append(example)

    if not matching_errors:
        # Fallback to easiest error if no matches
        return ERROR_EXAMPLES["MissingSpriteError"][0]

    return random.choice(matching_errors)


def get_error_by_type(error_type: str, index: int = 0) -> Optional[ErrorExample]:
    """
    Get a specific error by type and index.

    Args:
        error_type: The error type (e.g., "NegativeHealthError")
        index: Which example of that type (default 0)

    Returns:
        ErrorExample or None if not found
    """
    if error_type not in ERROR_EXAMPLES:
        return None

    examples = ERROR_EXAMPLES[error_type]
    if index >= len(examples):
        return None

    return examples[index]


def get_errors_for_boundary(boundary_name: str) -> list[ErrorExample]:
    """
    Get all errors that affect a specific boundary.

    Args:
        boundary_name: Name of the boundary

    Returns:
        List of ErrorExample objects
    """
    errors = []
    for error_type, examples in ERROR_EXAMPLES.items():
        for example in examples:
            if example.boundary_name == boundary_name:
                errors.append(example)
    return errors


def calculate_xp_reward(difficulty: int, base_xp: int = 50) -> int:
    """
    Calculate XP reward based on difficulty.

    Args:
        difficulty: Difficulty level (1-10)
        base_xp: Base XP amount

    Returns:
        Calculated XP reward
    """
    return base_xp * difficulty


def calculate_skill_reward(difficulty: int) -> int:
    """
    Calculate skill points based on difficulty.

    Args:
        difficulty: Difficulty level (1-10)

    Returns:
        Skill points to award
    """
    return max(3, difficulty * 2)


def get_error_statistics() -> Dict[str, Any]:
    """
    Get statistics about available errors.

    Returns:
        Dictionary with error statistics
    """
    total_errors = sum(len(examples) for examples in ERROR_EXAMPLES.values())

    difficulties = []
    boundaries = set()

    for examples in ERROR_EXAMPLES.values():
        for example in examples:
            difficulties.append(example.difficulty)
            boundaries.add(example.boundary_name)

    return {
        "total_error_types": len(ERROR_EXAMPLES),
        "total_errors": total_errors,
        "average_difficulty": sum(difficulties) / len(difficulties) if difficulties else 0,
        "min_difficulty": min(difficulties) if difficulties else 0,
        "max_difficulty": max(difficulties) if difficulties else 0,
        "affected_boundaries": sorted(boundaries),
        "errors_per_type": {
            error_type: len(examples)
            for error_type, examples in ERROR_EXAMPLES.items()
        }
    }
