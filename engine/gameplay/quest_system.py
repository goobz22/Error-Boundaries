"""
Quest System - Manages quests, objectives, and rewards.

Handles quest tracking, objective completion checking, and reward distribution.
Supports multiple quest types: collect items, defeat enemies, reach locations, talk to NPCs.
"""

from typing import Optional, Callable
from engine.ecs import System, World, Quest, Inventory, Experience, Skills, PlayerTag, QuestGiver
from engine.core import get_event_bus, GameEvent, Event


class QuestSystem(System):
    """
    System for managing quests and objectives.

    Quest types:
    - collect_item: Collect N items
    - defeat_enemy: Defeat N enemies of a type
    - reach_location: Reach a specific location
    - talk_to_npc: Talk to a specific NPC
    """

    def __init__(self):
        super().__init__(priority=50)
        self.event_bus = get_event_bus()
        self.active_quests: dict[str, str] = {}  # quest_id -> entity_id

        # Subscribe to relevant events
        self.event_bus.subscribe(GameEvent.ITEM_ADDED, self._on_item_added)
        self.event_bus.subscribe(GameEvent.ENTITY_DIED, self._on_entity_died)
        self.event_bus.subscribe(GameEvent.DIALOGUE_ENDED, self._on_dialogue_ended)

    def initialize(self, world: World) -> None:
        """Initialize the quest system."""
        super().initialize(world)
        self._load_active_quests(world)

    def update(self, world: World, dt: float) -> None:
        """Update quest system and check for completion."""
        if not self.enabled:
            return

        # Check all active quests for completion
        for entity_id, (quest,) in world.query(Quest):
            if quest.state == "active":
                self._check_quest_completion(world, entity_id, quest)

    def start_quest(self, world: World, quest_entity_id: str, player_entity_id: str = None) -> bool:
        """
        Start a quest.

        Args:
            world: ECS world
            quest_entity_id: Entity ID of the quest
            player_entity_id: Entity ID of the player (optional, will find if not provided)

        Returns:
            True if quest was started successfully
        """
        quest = world.get_component(quest_entity_id, Quest)
        if not quest:
            print(f"Error: Quest entity {quest_entity_id} has no Quest component")
            return False

        if quest.state != "not_started":
            print(f"Quest {quest.quest_id} is already {quest.state}")
            return False

        # Find player if not provided
        if player_entity_id is None:
            player_entity_id = self._find_player(world)
            if not player_entity_id:
                print("Error: No player found")
                return False

        # Check level requirement
        player_exp = world.get_component(player_entity_id, Experience)
        if player_exp and player_exp.level < quest.required_level:
            print(f"Player level {player_exp.level} is too low for quest (requires {quest.required_level})")
            return False

        # Initialize progress tracking
        quest.state = "active"
        quest.progress = {key: 0 for key in quest.objectives.keys()}
        self.active_quests[quest.quest_id] = quest_entity_id

        # Publish quest started event
        self.event_bus.publish(GameEvent.QUEST_STARTED, {
            "quest_id": quest.quest_id,
            "quest_entity_id": quest_entity_id,
            "player_entity_id": player_entity_id,
            "title": quest.title
        })

        print(f"Quest started: {quest.title}")
        return True

    def complete_quest(self, world: World, quest_entity_id: str, player_entity_id: str = None) -> bool:
        """
        Complete a quest and give rewards.

        Args:
            world: ECS world
            quest_entity_id: Entity ID of the quest
            player_entity_id: Entity ID of the player (optional)

        Returns:
            True if quest was completed successfully
        """
        quest = world.get_component(quest_entity_id, Quest)
        if not quest:
            return False

        if quest.state != "active":
            return False

        # Find player if not provided
        if player_entity_id is None:
            player_entity_id = self._find_player(world)
            if not player_entity_id:
                return False

        # Mark quest as completed
        quest.state = "completed"
        if quest.quest_id in self.active_quests:
            del self.active_quests[quest.quest_id]

        # Grant rewards
        self._grant_rewards(world, player_entity_id, quest.rewards)

        # Publish quest completed event
        self.event_bus.publish(GameEvent.QUEST_COMPLETED, {
            "quest_id": quest.quest_id,
            "quest_entity_id": quest_entity_id,
            "player_entity_id": player_entity_id,
            "title": quest.title,
            "rewards": quest.rewards
        })

        print(f"Quest completed: {quest.title}")
        return True

    def fail_quest(self, world: World, quest_entity_id: str) -> bool:
        """
        Fail a quest.

        Args:
            world: ECS world
            quest_entity_id: Entity ID of the quest

        Returns:
            True if quest was failed successfully
        """
        quest = world.get_component(quest_entity_id, Quest)
        if not quest:
            return False

        if quest.state != "active":
            return False

        quest.state = "failed"
        if quest.quest_id in self.active_quests:
            del self.active_quests[quest.quest_id]

        self.event_bus.publish(GameEvent.QUEST_FAILED, {
            "quest_id": quest.quest_id,
            "quest_entity_id": quest_entity_id,
            "title": quest.title
        })

        print(f"Quest failed: {quest.title}")
        return True

    def update_objective(self, world: World, quest_id: str, objective_key: str, amount: int = 1) -> bool:
        """
        Update a quest objective progress.

        Args:
            world: ECS world
            quest_id: Quest identifier
            objective_key: Key of the objective to update
            amount: Amount to increment by

        Returns:
            True if objective was updated
        """
        if quest_id not in self.active_quests:
            return False

        quest_entity_id = self.active_quests[quest_id]
        quest = world.get_component(quest_entity_id, Quest)
        if not quest or quest.state != "active":
            return False

        if objective_key not in quest.objectives:
            return False

        # Update progress
        quest.progress[objective_key] = quest.progress.get(objective_key, 0) + amount

        # Clamp to objective requirement
        required = quest.objectives[objective_key]
        quest.progress[objective_key] = min(quest.progress[objective_key], required)

        # Publish objective update event
        self.event_bus.publish(GameEvent.QUEST_OBJECTIVE_UPDATED, {
            "quest_id": quest.quest_id,
            "objective_key": objective_key,
            "progress": quest.progress[objective_key],
            "required": required
        })

        return True

    def _check_quest_completion(self, world: World, quest_entity_id: str, quest: Quest) -> None:
        """Check if a quest is completed."""
        # Check if all objectives are met
        all_complete = True
        for objective_key, required in quest.objectives.items():
            current = quest.progress.get(objective_key, 0)
            if current < required:
                all_complete = False
                break

        if all_complete:
            self.complete_quest(world, quest_entity_id)

    def _grant_rewards(self, world: World, player_entity_id: str, rewards: dict) -> None:
        """Grant quest rewards to player."""
        # XP reward
        if "xp" in rewards:
            exp = world.get_component(player_entity_id, Experience)
            if exp:
                xp_amount = rewards["xp"]
                exp.current_xp += xp_amount
                exp.total_xp += xp_amount
                self.event_bus.publish(GameEvent.XP_GAINED, {
                    "entity_id": player_entity_id,
                    "amount": xp_amount,
                    "source": "quest"
                })

        # Gold reward
        if "gold" in rewards:
            inventory = world.get_component(player_entity_id, Inventory)
            if inventory:
                inventory.gold += rewards["gold"]

        # Item rewards
        if "items" in rewards:
            inventory = world.get_component(player_entity_id, Inventory)
            if inventory:
                for item_id, quantity in rewards["items"].items():
                    # Add items to inventory
                    if item_id in inventory.items:
                        inventory.items[item_id] += quantity
                    else:
                        inventory.items[item_id] = quantity

                    self.event_bus.publish(GameEvent.ITEM_ADDED, {
                        "entity_id": player_entity_id,
                        "item_id": item_id,
                        "quantity": quantity,
                        "source": "quest_reward"
                    })

        # Skill points reward
        if "skill_points" in rewards:
            exp = world.get_component(player_entity_id, Experience)
            if exp:
                exp.skill_points += rewards["skill_points"]
                self.event_bus.publish(GameEvent.SKILL_POINT_GAINED, {
                    "entity_id": player_entity_id,
                    "amount": rewards["skill_points"]
                })

    def _load_active_quests(self, world: World) -> None:
        """Load all active quests into the tracking dictionary."""
        for entity_id, (quest,) in world.query(Quest):
            if quest.state == "active":
                self.active_quests[quest.quest_id] = entity_id

    def _find_player(self, world: World) -> Optional[str]:
        """Find the player entity."""
        for entity_id, (player_tag,) in world.query(PlayerTag):
            return entity_id
        return None

    # Event handlers for automatic quest progress

    def _on_item_added(self, event: Event) -> None:
        """Handle item collected events for collect_item quests."""
        if not self.world:
            return

        item_id = event.data.get("item_id")
        quantity = event.data.get("quantity", 1)

        # Check all active collect_item quests
        for quest_id, quest_entity_id in list(self.active_quests.items()):
            quest = self.world.get_component(quest_entity_id, Quest)
            if quest and quest.quest_type == "collect_item":
                # Check if this quest needs this item
                if item_id in quest.objectives:
                    self.update_objective(self.world, quest_id, item_id, quantity)

    def _on_entity_died(self, event: Event) -> None:
        """Handle entity death events for defeat_enemy quests."""
        if not self.world:
            return

        entity_id = event.data.get("entity_id")
        entity_type = event.data.get("entity_type", "unknown")

        # Check all active defeat_enemy quests
        for quest_id, quest_entity_id in list(self.active_quests.items()):
            quest = self.world.get_component(quest_entity_id, Quest)
            if quest and quest.quest_type == "defeat_enemy":
                # Check if this quest needs this enemy type
                if entity_type in quest.objectives:
                    self.update_objective(self.world, quest_id, entity_type, 1)

    def _on_dialogue_ended(self, event: Event) -> None:
        """Handle dialogue ended events for talk_to_npc quests."""
        if not self.world:
            return

        npc_id = event.data.get("npc_id")

        # Check all active talk_to_npc quests
        for quest_id, quest_entity_id in list(self.active_quests.items()):
            quest = self.world.get_component(quest_entity_id, Quest)
            if quest and quest.quest_type == "talk_to_npc":
                # Check if this quest needs to talk to this NPC
                if npc_id in quest.objectives:
                    self.update_objective(self.world, quest_id, npc_id, 1)

    def get_active_quests(self, world: World) -> list[tuple[str, Quest]]:
        """Get all active quests."""
        result = []
        for quest_id, entity_id in self.active_quests.items():
            quest = world.get_component(entity_id, Quest)
            if quest:
                result.append((entity_id, quest))
        return result

    def get_quest_progress(self, quest_id: str) -> Optional[dict]:
        """Get progress for a specific quest."""
        if quest_id not in self.active_quests or not self.world:
            return None

        quest_entity_id = self.active_quests[quest_id]
        quest = self.world.get_component(quest_entity_id, Quest)
        if not quest:
            return None

        return {
            "quest_id": quest.quest_id,
            "title": quest.title,
            "progress": quest.progress,
            "objectives": quest.objectives,
            "completion_percentage": self._calculate_completion_percentage(quest)
        }

    def _calculate_completion_percentage(self, quest: Quest) -> float:
        """Calculate quest completion percentage."""
        if not quest.objectives:
            return 0.0

        total_progress = 0.0
        for objective_key, required in quest.objectives.items():
            current = quest.progress.get(objective_key, 0)
            total_progress += min(current / required, 1.0)

        return (total_progress / len(quest.objectives)) * 100.0

    def shutdown(self) -> None:
        """Clean up event subscriptions."""
        self.event_bus.unsubscribe(GameEvent.ITEM_ADDED, self._on_item_added)
        self.event_bus.unsubscribe(GameEvent.ENTITY_DIED, self._on_entity_died)
        self.event_bus.unsubscribe(GameEvent.DIALOGUE_ENDED, self._on_dialogue_ended)
