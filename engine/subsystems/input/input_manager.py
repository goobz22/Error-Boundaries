"""
Input management system for the Error Boundaries engine.
Handles keyboard, mouse, and gamepad input with action mapping.
"""

import pygame
from typing import Dict, Set, Tuple, Optional, Callable, List, Any
from enum import Enum, auto
from dataclasses import dataclass


class InputState(Enum):
    """Input state enumeration."""
    RELEASED = auto()
    PRESSED = auto()
    HELD = auto()


@dataclass
class InputAction:
    """Represents a mapped input action."""
    name: str
    keys: Set[int]
    mouse_buttons: Set[int]
    gamepad_buttons: Set[int]
    state: InputState = InputState.RELEASED


class InputManager:
    """
    Central input management system.
    Handles keyboard, mouse, and gamepad input with action mapping.
    """

    def __init__(self):
        """Initialize input manager."""
        # Raw input state
        self._key_states: Dict[int, InputState] = {}
        self._mouse_button_states: Dict[int, InputState] = {}
        self._mouse_position: Tuple[int, int] = (0, 0)
        self._mouse_delta: Tuple[int, int] = (0, 0)
        self._mouse_wheel: Tuple[int, int] = (0, 0)

        # Previous frame state for detecting changes
        self._prev_key_states: Dict[int, InputState] = {}
        self._prev_mouse_button_states: Dict[int, InputState] = {}

        # Action mapping
        self._actions: Dict[str, InputAction] = {}

        # Text input
        self._text_input_enabled = False
        self._text_buffer = ""

        # Gamepad support
        self._gamepads: List[pygame.joystick.Joystick] = []
        self._gamepad_button_states: Dict[Tuple[int, int], InputState] = {}
        self._gamepad_axis_values: Dict[Tuple[int, int], float] = {}

        # Event callbacks
        self._event_callbacks: List[Callable[[pygame.event.Event], None]] = []

        # Initialize gamepads
        self._init_gamepads()

    def _init_gamepads(self) -> None:
        """Initialize connected gamepads."""
        pygame.joystick.init()
        joystick_count = pygame.joystick.get_count()

        for i in range(joystick_count):
            try:
                gamepad = pygame.joystick.Joystick(i)
                gamepad.init()
                self._gamepads.append(gamepad)
            except pygame.error as e:
                print(f"Failed to initialize gamepad {i}: {e}")

    def update(self, events: List[pygame.event.Event]) -> None:
        """
        Update input state from pygame events.
        Should be called once per frame.

        Args:
            events: List of pygame events from current frame
        """
        # Store previous frame state
        self._prev_key_states = self._key_states.copy()
        self._prev_mouse_button_states = self._mouse_button_states.copy()

        # Reset deltas
        self._mouse_delta = (0, 0)
        self._mouse_wheel = (0, 0)

        # Clear text buffer if not enabled
        if not self._text_input_enabled:
            self._text_buffer = ""

        # Process events
        for event in events:
            # Keyboard events
            if event.type == pygame.KEYDOWN:
                self._key_states[event.key] = InputState.PRESSED

                # Text input
                if self._text_input_enabled:
                    if event.key == pygame.K_BACKSPACE:
                        self._text_buffer = self._text_buffer[:-1]
                    elif event.key == pygame.K_RETURN:
                        pass  # Handle in callback
                    elif event.unicode:
                        self._text_buffer += event.unicode

            elif event.type == pygame.KEYUP:
                self._key_states[event.key] = InputState.RELEASED

            # Mouse events
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self._mouse_button_states[event.button] = InputState.PRESSED

            elif event.type == pygame.MOUSEBUTTONUP:
                self._mouse_button_states[event.button] = InputState.RELEASED

            elif event.type == pygame.MOUSEMOTION:
                old_pos = self._mouse_position
                self._mouse_position = event.pos
                self._mouse_delta = (event.pos[0] - old_pos[0],
                                    event.pos[1] - old_pos[1])

            elif event.type == pygame.MOUSEWHEEL:
                self._mouse_wheel = (event.x, event.y)

            # Gamepad events
            elif event.type == pygame.JOYBUTTONDOWN:
                key = (event.joy, event.button)
                self._gamepad_button_states[key] = InputState.PRESSED

            elif event.type == pygame.JOYBUTTONUP:
                key = (event.joy, event.button)
                self._gamepad_button_states[key] = InputState.RELEASED

            elif event.type == pygame.JOYAXISMOTION:
                key = (event.joy, event.axis)
                self._gamepad_axis_values[key] = event.value

            elif event.type == pygame.JOYDEVICEADDED:
                self._init_gamepads()

            elif event.type == pygame.JOYDEVICEREMOVED:
                self._gamepads = [g for g in self._gamepads if g.get_instance_id() != event.instance_id]

            # Call event callbacks
            for callback in self._event_callbacks:
                callback(event)

        # Update held states
        for key, state in self._key_states.items():
            if state == InputState.PRESSED:
                self._key_states[key] = InputState.HELD

        for button, state in self._mouse_button_states.items():
            if state == InputState.PRESSED:
                self._mouse_button_states[button] = InputState.HELD

        for key, state in self._gamepad_button_states.items():
            if state == InputState.PRESSED:
                self._gamepad_button_states[key] = InputState.HELD

        # Update action states
        self._update_actions()

    def _update_actions(self) -> None:
        """Update action states based on input state."""
        for action in self._actions.values():
            # Check keys
            key_pressed = any(
                self._key_states.get(key, InputState.RELEASED) in
                (InputState.PRESSED, InputState.HELD)
                for key in action.keys
            )

            # Check mouse buttons
            mouse_pressed = any(
                self._mouse_button_states.get(btn, InputState.RELEASED) in
                (InputState.PRESSED, InputState.HELD)
                for btn in action.mouse_buttons
            )

            # Check gamepad buttons
            gamepad_pressed = any(
                self._gamepad_button_states.get((gp_id, btn), InputState.RELEASED) in
                (InputState.PRESSED, InputState.HELD)
                for gp_id in range(len(self._gamepads))
                for btn in action.gamepad_buttons
            )

            # Update action state
            if key_pressed or mouse_pressed or gamepad_pressed:
                if action.state == InputState.RELEASED:
                    action.state = InputState.PRESSED
                elif action.state == InputState.PRESSED:
                    action.state = InputState.HELD
            else:
                action.state = InputState.RELEASED

    # Keyboard methods
    def is_key_pressed(self, key: int) -> bool:
        """Check if key was just pressed this frame."""
        return self._key_states.get(key, InputState.RELEASED) == InputState.PRESSED

    def is_key_held(self, key: int) -> bool:
        """Check if key is currently held down."""
        state = self._key_states.get(key, InputState.RELEASED)
        return state in (InputState.PRESSED, InputState.HELD)

    def is_key_released(self, key: int) -> bool:
        """Check if key was just released this frame."""
        prev = self._prev_key_states.get(key, InputState.RELEASED)
        curr = self._key_states.get(key, InputState.RELEASED)
        return prev in (InputState.PRESSED, InputState.HELD) and curr == InputState.RELEASED

    # Mouse methods
    def is_mouse_button_pressed(self, button: int) -> bool:
        """Check if mouse button was just pressed this frame."""
        return self._mouse_button_states.get(button, InputState.RELEASED) == InputState.PRESSED

    def is_mouse_button_held(self, button: int) -> bool:
        """Check if mouse button is currently held down."""
        state = self._mouse_button_states.get(button, InputState.RELEASED)
        return state in (InputState.PRESSED, InputState.HELD)

    def is_mouse_button_released(self, button: int) -> bool:
        """Check if mouse button was just released this frame."""
        prev = self._prev_mouse_button_states.get(button, InputState.RELEASED)
        curr = self._mouse_button_states.get(button, InputState.RELEASED)
        return prev in (InputState.PRESSED, InputState.HELD) and curr == InputState.RELEASED

    def get_mouse_position(self) -> Tuple[int, int]:
        """Get current mouse position."""
        return self._mouse_position

    def get_mouse_delta(self) -> Tuple[int, int]:
        """Get mouse movement delta this frame."""
        return self._mouse_delta

    def get_mouse_wheel(self) -> Tuple[int, int]:
        """Get mouse wheel scroll this frame (x, y)."""
        return self._mouse_wheel

    # Action mapping methods
    def add_action(self, name: str, keys: Optional[List[int]] = None,
                  mouse_buttons: Optional[List[int]] = None,
                  gamepad_buttons: Optional[List[int]] = None) -> None:
        """
        Add an input action mapping.

        Args:
            name: Action name (e.g., "jump", "move_left")
            keys: List of keyboard keys
            mouse_buttons: List of mouse buttons
            gamepad_buttons: List of gamepad buttons
        """
        self._actions[name] = InputAction(
            name=name,
            keys=set(keys or []),
            mouse_buttons=set(mouse_buttons or []),
            gamepad_buttons=set(gamepad_buttons or [])
        )

    def remove_action(self, name: str) -> None:
        """Remove an action mapping."""
        self._actions.pop(name, None)

    def is_action_pressed(self, name: str) -> bool:
        """Check if action was just triggered this frame."""
        action = self._actions.get(name)
        return action is not None and action.state == InputState.PRESSED

    def is_action_held(self, name: str) -> bool:
        """Check if action is currently active."""
        action = self._actions.get(name)
        return action is not None and action.state in (InputState.PRESSED, InputState.HELD)

    def is_action_released(self, name: str) -> bool:
        """Check if action was just released this frame."""
        action = self._actions.get(name)
        if action is None:
            return False
        # Check if any input was just released
        return action.state == InputState.RELEASED and any(
            self.is_key_released(key) for key in action.keys
        ) or any(
            self.is_mouse_button_released(btn) for btn in action.mouse_buttons
        )

    # Gamepad methods
    def get_gamepad_count(self) -> int:
        """Get number of connected gamepads."""
        return len(self._gamepads)

    def is_gamepad_button_pressed(self, gamepad_id: int, button: int) -> bool:
        """Check if gamepad button was just pressed."""
        key = (gamepad_id, button)
        return self._gamepad_button_states.get(key, InputState.RELEASED) == InputState.PRESSED

    def is_gamepad_button_held(self, gamepad_id: int, button: int) -> bool:
        """Check if gamepad button is held."""
        key = (gamepad_id, button)
        state = self._gamepad_button_states.get(key, InputState.RELEASED)
        return state in (InputState.PRESSED, InputState.HELD)

    def get_gamepad_axis(self, gamepad_id: int, axis: int) -> float:
        """Get gamepad axis value (-1.0 to 1.0)."""
        return self._gamepad_axis_values.get((gamepad_id, axis), 0.0)

    # Text input methods
    def start_text_input(self) -> None:
        """Start text input mode."""
        self._text_input_enabled = True
        self._text_buffer = ""

    def stop_text_input(self) -> None:
        """Stop text input mode."""
        self._text_input_enabled = False

    def get_text_input(self) -> str:
        """Get current text input buffer."""
        return self._text_buffer

    def clear_text_input(self) -> None:
        """Clear text input buffer."""
        self._text_buffer = ""

    # Event callbacks
    def add_event_callback(self, callback: Callable[[pygame.event.Event], None]) -> None:
        """Add callback for raw pygame events."""
        self._event_callbacks.append(callback)

    def remove_event_callback(self, callback: Callable[[pygame.event.Event], None]) -> None:
        """Remove event callback."""
        if callback in self._event_callbacks:
            self._event_callbacks.remove(callback)

    # Utility methods
    def clear(self) -> None:
        """Clear all input state."""
        self._key_states.clear()
        self._mouse_button_states.clear()
        self._prev_key_states.clear()
        self._prev_mouse_button_states.clear()
        self._gamepad_button_states.clear()
        self._mouse_delta = (0, 0)
        self._mouse_wheel = (0, 0)
