"""
Dialogue System - Manages NPC dialogue and conversations.

Handles dialogue trees, choices, branching conversations, and NPC interactions.
Supports conditional dialogue based on quest status, player level, etc.
"""

import json
from typing import Optional, Callable
from pathlib import Path
from engine.ecs import System, World, Dialogue, QuestGiver, PlayerTag
from engine.core import get_event_bus, DialogueStartedEvent, DialogueEndedEvent, DialogueChoiceSelectedEvent


class DialogueNode:
    """
    A node in a dialogue tree.

    Represents a single piece of dialogue with optional choices.
    """

    def __init__(self, node_id: str, text: str, speaker: str = "NPC",
                 choices: list[dict] = None, next_node: str = None,
                 conditions: dict = None, actions: list[dict] = None):
        """
        Initialize a dialogue node.

        Args:
            node_id: Unique identifier for this node
            text: Dialogue text
            speaker: Who is speaking
            choices: List of choices (each is {"text": str, "next": str})
            next_node: Next node ID if no choices
            conditions: Conditions that must be met to show this node
            actions: Actions to perform when this node is reached
        """
        self.node_id = node_id
        self.text = text
        self.speaker = speaker
        self.choices = choices or []
        self.next_node = next_node
        self.conditions = conditions or {}
        self.actions = actions or []


class DialogueTree:
    """
    A complete dialogue tree for a conversation.

    Contains multiple nodes that can branch based on player choices.
    """

    def __init__(self, tree_id: str, root_node_id: str = "root"):
        """
        Initialize a dialogue tree.

        Args:
            tree_id: Unique identifier for this tree
            root_node_id: ID of the starting node
        """
        self.tree_id = tree_id
        self.root_node_id = root_node_id
        self.nodes: dict[str, DialogueNode] = {}

    def add_node(self, node: DialogueNode) -> None:
        """Add a node to the tree."""
        self.nodes[node.node_id] = node

    def get_node(self, node_id: str) -> Optional[DialogueNode]:
        """Get a node by ID."""
        return self.nodes.get(node_id)

    def has_node(self, node_id: str) -> bool:
        """Check if a node exists."""
        return node_id in self.nodes

    @staticmethod
    def from_dict(data: dict) -> "DialogueTree":
        """Create a dialogue tree from a dictionary."""
        tree = DialogueTree(data["tree_id"], data.get("root_node_id", "root"))

        for node_data in data.get("nodes", []):
            node = DialogueNode(
                node_id=node_data["node_id"],
                text=node_data["text"],
                speaker=node_data.get("speaker", "NPC"),
                choices=node_data.get("choices", []),
                next_node=node_data.get("next_node"),
                conditions=node_data.get("conditions", {}),
                actions=node_data.get("actions", [])
            )
            tree.add_node(node)

        return tree


class DialogueSystem(System):
    """
    System for managing dialogue and conversations.

    Features:
    - Dialogue tree management
    - Choice handling
    - Conditional dialogue
    - NPC interactions
    - Actions triggered by dialogue
    """

    def __init__(self, dialogue_dir: str = None):
        super().__init__(priority=60)
        self.event_bus = get_event_bus()
        self.dialogue_dir = dialogue_dir
        self.dialogue_trees: dict[str, DialogueTree] = {}
        self.active_dialogues: dict[str, str] = {}  # entity_id -> npc_id
        self.action_handlers: dict[str, Callable] = {}

        if dialogue_dir:
            self.load_dialogue_trees()

        # Register default action handlers
        self._register_default_actions()

    def update(self, world: World, dt: float) -> None:
        """Update dialogue system."""
        if not self.enabled:
            return

        # Dialogue system is mostly event-driven
        pass

    def load_dialogue_trees(self) -> None:
        """Load all dialogue trees from the dialogue directory."""
        if not self.dialogue_dir:
            return

        dialogue_path = Path(self.dialogue_dir)
        if not dialogue_path.exists():
            print(f"Warning: Dialogue directory {self.dialogue_dir} does not exist")
            return

        for json_file in dialogue_path.glob("*.json"):
            try:
                with open(json_file, 'r') as f:
                    data = json.load(f)
                    tree = DialogueTree.from_dict(data)
                    self.dialogue_trees[tree.tree_id] = tree
                    print(f"Loaded dialogue tree: {tree.tree_id}")
            except Exception as e:
                print(f"Error loading dialogue tree {json_file}: {e}")

    def register_dialogue_tree(self, tree: DialogueTree) -> None:
        """Register a dialogue tree."""
        self.dialogue_trees[tree.tree_id] = tree

    def start_dialogue(self, world: World, player_entity_id: str, npc_entity_id: str) -> bool:
        """
        Start a dialogue with an NPC.

        Args:
            world: ECS world
            player_entity_id: Player entity ID
            npc_entity_id: NPC entity ID

        Returns:
            True if dialogue was started
        """
        # Get NPC's dialogue component
        dialogue = world.get_component(npc_entity_id, Dialogue)
        if not dialogue:
            print(f"NPC {npc_entity_id} has no dialogue component")
            return False

        # Get dialogue tree
        tree_id = dialogue.dialogue_tree_id
        if tree_id not in self.dialogue_trees:
            print(f"Dialogue tree {tree_id} not found")
            return False

        tree = self.dialogue_trees[tree_id]

        # Reset dialogue to root node
        dialogue.current_node_id = tree.root_node_id

        # Track active dialogue
        self.active_dialogues[player_entity_id] = npc_entity_id

        # Publish dialogue started event
        self.event_bus.publish(DialogueStartedEvent(
            entity_id=player_entity_id,
            npc_id=npc_entity_id,
            dialogue_id=tree_id
        ))

        print(f"Started dialogue: {tree_id}")
        return True

    def end_dialogue(self, world: World, player_entity_id: str) -> bool:
        """
        End the current dialogue.

        Args:
            world: ECS world
            player_entity_id: Player entity ID

        Returns:
            True if dialogue was ended
        """
        if player_entity_id not in self.active_dialogues:
            return False

        npc_entity_id = self.active_dialogues[player_entity_id]
        dialogue = world.get_component(npc_entity_id, Dialogue)

        # Remove from active dialogues
        del self.active_dialogues[player_entity_id]

        # Publish dialogue ended event
        self.event_bus.publish(DialogueEndedEvent(
            entity_id=player_entity_id,
            npc_id=npc_entity_id,
            dialogue_id=dialogue.dialogue_tree_id if dialogue else ""
        ))

        print("Ended dialogue")
        return True

    def get_current_node(self, world: World, player_entity_id: str) -> Optional[DialogueNode]:
        """
        Get the current dialogue node.

        Args:
            world: ECS world
            player_entity_id: Player entity ID

        Returns:
            Current DialogueNode or None
        """
        if player_entity_id not in self.active_dialogues:
            return None

        npc_entity_id = self.active_dialogues[player_entity_id]
        dialogue = world.get_component(npc_entity_id, Dialogue)
        if not dialogue:
            return None

        tree = self.dialogue_trees.get(dialogue.dialogue_tree_id)
        if not tree:
            return None

        return tree.get_node(dialogue.current_node_id)

    def select_choice(self, world: World, player_entity_id: str, choice_index: int) -> bool:
        """
        Select a dialogue choice.

        Args:
            world: ECS world
            player_entity_id: Player entity ID
            choice_index: Index of the choice to select

        Returns:
            True if choice was selected successfully
        """
        current_node = self.get_current_node(world, player_entity_id)
        if not current_node:
            return False

        if choice_index < 0 or choice_index >= len(current_node.choices):
            print(f"Invalid choice index: {choice_index}")
            return False

        choice = current_node.choices[choice_index]
        npc_entity_id = self.active_dialogues[player_entity_id]
        dialogue = world.get_component(npc_entity_id, Dialogue)

        if not dialogue:
            return False

        # Move to next node
        next_node_id = choice.get("next")
        if next_node_id:
            dialogue.current_node_id = next_node_id
        else:
            # End dialogue if no next node
            self.end_dialogue(world, player_entity_id)
            return True

        # Publish choice selected event
        self.event_bus.publish(DialogueChoiceSelectedEvent(
            entity_id=player_entity_id,
            npc_id=npc_entity_id,
            dialogue_id=dialogue.dialogue_tree_id,
            choice_id=str(choice_index),
            choice_text=choice.get("text", "")
        ))

        # Process actions from the new node
        tree = self.dialogue_trees.get(dialogue.dialogue_tree_id)
        if tree:
            next_node = tree.get_node(next_node_id)
            if next_node:
                self._process_node_actions(world, player_entity_id, npc_entity_id, next_node)

        return True

    def advance_dialogue(self, world: World, player_entity_id: str) -> bool:
        """
        Advance to the next node in linear dialogue.

        Args:
            world: ECS world
            player_entity_id: Player entity ID

        Returns:
            True if dialogue was advanced
        """
        current_node = self.get_current_node(world, player_entity_id)
        if not current_node:
            return False

        # Can only advance if there are no choices
        if current_node.choices:
            print("Cannot advance dialogue with choices")
            return False

        npc_entity_id = self.active_dialogues[player_entity_id]
        dialogue = world.get_component(npc_entity_id, Dialogue)
        if not dialogue:
            return False

        # Move to next node
        if current_node.next_node:
            dialogue.current_node_id = current_node.next_node

            # Process actions from the new node
            tree = self.dialogue_trees.get(dialogue.dialogue_tree_id)
            if tree:
                next_node = tree.get_node(current_node.next_node)
                if next_node:
                    self._process_node_actions(world, player_entity_id, npc_entity_id, next_node)
        else:
            # End dialogue if no next node
            self.end_dialogue(world, player_entity_id)

        return True

    def _process_node_actions(self, world: World, player_entity_id: str,
                             npc_entity_id: str, node: DialogueNode) -> None:
        """
        Process actions defined in a dialogue node.

        Args:
            world: ECS world
            player_entity_id: Player entity ID
            npc_entity_id: NPC entity ID
            node: Dialogue node with actions
        """
        for action in node.actions:
            action_type = action.get("type")
            if action_type in self.action_handlers:
                try:
                    self.action_handlers[action_type](world, player_entity_id, npc_entity_id, action)
                except Exception as e:
                    print(f"Error processing dialogue action {action_type}: {e}")

    def register_action_handler(self, action_type: str, handler: Callable) -> None:
        """
        Register a custom action handler.

        Args:
            action_type: Type of action
            handler: Callback function(world, player_id, npc_id, action_data)
        """
        self.action_handlers[action_type] = handler

    def _register_default_actions(self) -> None:
        """Register default action handlers."""
        # These would be implemented when quest/inventory systems are available
        self.register_action_handler("give_quest", self._action_give_quest)
        self.register_action_handler("give_item", self._action_give_item)
        self.register_action_handler("set_variable", self._action_set_variable)

    def _action_give_quest(self, world: World, player_id: str, npc_id: str, action: dict) -> None:
        """Action: Give a quest to the player."""
        # This would integrate with QuestSystem
        quest_id = action.get("quest_id")
        print(f"Would give quest: {quest_id}")

    def _action_give_item(self, world: World, player_id: str, npc_id: str, action: dict) -> None:
        """Action: Give an item to the player."""
        # This would integrate with InventorySystem
        item_id = action.get("item_id")
        quantity = action.get("quantity", 1)
        print(f"Would give item: {item_id} x{quantity}")

    def _action_set_variable(self, world: World, player_id: str, npc_id: str, action: dict) -> None:
        """Action: Set a dialogue variable."""
        dialogue = world.get_component(npc_id, Dialogue)
        if dialogue:
            var_name = action.get("variable")
            var_value = action.get("value")
            if var_name and var_value is not None:
                dialogue.variables[var_name] = var_value

    def check_conditions(self, world: World, player_entity_id: str,
                        conditions: dict) -> bool:
        """
        Check if dialogue conditions are met.

        Args:
            world: ECS world
            player_entity_id: Player entity ID
            conditions: Dictionary of conditions to check

        Returns:
            True if all conditions are met
        """
        # Example conditions:
        # {"quest_completed": "quest_001"}
        # {"level_min": 5}
        # {"has_item": "key"}

        # This would integrate with other systems
        # For now, just return True
        return True

    def is_dialogue_active(self, player_entity_id: str) -> bool:
        """Check if a dialogue is currently active."""
        return player_entity_id in self.active_dialogues

    def get_dialogue_state(self, world: World, player_entity_id: str) -> Optional[dict]:
        """
        Get the current dialogue state.

        Args:
            world: ECS world
            player_entity_id: Player entity ID

        Returns:
            Dictionary with dialogue state information
        """
        if not self.is_dialogue_active(player_entity_id):
            return None

        npc_entity_id = self.active_dialogues[player_entity_id]
        dialogue = world.get_component(npc_entity_id, Dialogue)
        current_node = self.get_current_node(world, player_entity_id)

        if not dialogue or not current_node:
            return None

        return {
            "npc_id": npc_entity_id,
            "tree_id": dialogue.dialogue_tree_id,
            "current_node_id": current_node.node_id,
            "speaker": current_node.speaker,
            "text": current_node.text,
            "choices": current_node.choices,
            "has_choices": len(current_node.choices) > 0,
            "can_advance": current_node.next_node is not None and not current_node.choices
        }
