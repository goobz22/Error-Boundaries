"""
Keyboard utility functions and constants for the Error Boundaries engine.
"""

import pygame
from typing import Dict, Set


# Common key groups for convenience
MOVEMENT_KEYS = {
    pygame.K_w, pygame.K_a, pygame.K_s, pygame.K_d,
    pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT
}

MODIFIER_KEYS = {
    pygame.K_LSHIFT, pygame.K_RSHIFT,
    pygame.K_LCTRL, pygame.K_RCTRL,
    pygame.K_LALT, pygame.K_RALT
}

FUNCTION_KEYS = {
    pygame.K_F1, pygame.K_F2, pygame.K_F3, pygame.K_F4,
    pygame.K_F5, pygame.K_F6, pygame.K_F7, pygame.K_F8,
    pygame.K_F9, pygame.K_F10, pygame.K_F11, pygame.K_F12
}

NUMBER_KEYS = {
    pygame.K_0, pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4,
    pygame.K_5, pygame.K_6, pygame.K_7, pygame.K_8, pygame.K_9
}


def get_key_name(key: int) -> str:
    """
    Get human-readable name for key.

    Args:
        key: Pygame key constant

    Returns:
        Key name string
    """
    return pygame.key.name(key)


def get_pressed_keys() -> Set[int]:
    """
    Get set of all currently pressed keys.

    Returns:
        Set of pygame key constants
    """
    pressed = pygame.key.get_pressed()
    return {i for i in range(len(pressed)) if pressed[i]}


def is_modifier_pressed() -> bool:
    """Check if any modifier key is pressed."""
    mods = pygame.key.get_mods()
    return bool(mods & (pygame.KMOD_CTRL | pygame.KMOD_SHIFT | pygame.KMOD_ALT))


def is_shift_pressed() -> bool:
    """Check if shift key is pressed."""
    mods = pygame.key.get_mods()
    return bool(mods & pygame.KMOD_SHIFT)


def is_ctrl_pressed() -> bool:
    """Check if ctrl key is pressed."""
    mods = pygame.key.get_mods()
    return bool(mods & pygame.KMOD_CTRL)


def is_alt_pressed() -> bool:
    """Check if alt key is pressed."""
    mods = pygame.key.get_mods()
    return bool(mods & pygame.KMOD_ALT)


def parse_key_string(key_str: str) -> int:
    """
    Parse key string to pygame key constant.

    Args:
        key_str: Key name (e.g., "w", "space", "return")

    Returns:
        Pygame key constant
    """
    key_str = key_str.lower().strip()

    # Try direct lookup
    try:
        return getattr(pygame, f"K_{key_str.upper()}")
    except AttributeError:
        pass

    # Special cases
    special_keys: Dict[str, int] = {
        "space": pygame.K_SPACE,
        "enter": pygame.K_RETURN,
        "return": pygame.K_RETURN,
        "esc": pygame.K_ESCAPE,
        "escape": pygame.K_ESCAPE,
        "tab": pygame.K_TAB,
        "backspace": pygame.K_BACKSPACE,
        "delete": pygame.K_DELETE,
        "shift": pygame.K_LSHIFT,
        "ctrl": pygame.K_LCTRL,
        "control": pygame.K_LCTRL,
        "alt": pygame.K_LALT,
    }

    return special_keys.get(key_str, pygame.K_UNKNOWN)


class KeyCombo:
    """Represents a key combination (e.g., Ctrl+S)."""

    def __init__(self, key: int, ctrl: bool = False, shift: bool = False, alt: bool = False):
        """
        Initialize key combination.

        Args:
            key: Primary key
            ctrl: Requires ctrl modifier
            shift: Requires shift modifier
            alt: Requires alt modifier
        """
        self.key = key
        self.ctrl = ctrl
        self.shift = shift
        self.alt = alt

    def is_pressed(self, input_manager) -> bool:
        """
        Check if this key combo is pressed.

        Args:
            input_manager: InputManager instance

        Returns:
            True if combo is pressed
        """
        if not input_manager.is_key_pressed(self.key):
            return False

        if self.ctrl and not is_ctrl_pressed():
            return False
        if self.shift and not is_shift_pressed():
            return False
        if self.alt and not is_alt_pressed():
            return False

        return True

    def __str__(self) -> str:
        """Get string representation."""
        parts = []
        if self.ctrl:
            parts.append("Ctrl")
        if self.shift:
            parts.append("Shift")
        if self.alt:
            parts.append("Alt")
        parts.append(get_key_name(self.key))
        return "+".join(parts)


def parse_key_combo(combo_str: str) -> KeyCombo:
    """
    Parse key combo string (e.g., "Ctrl+S").

    Args:
        combo_str: Combo string

    Returns:
        KeyCombo instance
    """
    parts = [p.strip().lower() for p in combo_str.split("+")]

    ctrl = "ctrl" in parts or "control" in parts
    shift = "shift" in parts
    alt = "alt" in parts

    # Get main key (last non-modifier part)
    key_part = parts[-1]
    for mod in ["ctrl", "control", "shift", "alt"]:
        if key_part == mod:
            key_part = parts[-2] if len(parts) > 1 else "unknown"
            break

    key = parse_key_string(key_part)

    return KeyCombo(key, ctrl, shift, alt)


class KeySequence:
    """Represents a sequence of keys (e.g., Konami code)."""

    def __init__(self, keys: list[int], timeout: float = 1.0):
        """
        Initialize key sequence.

        Args:
            keys: List of keys in sequence
            timeout: Time window for sequence completion (seconds)
        """
        self.keys = keys
        self.timeout = timeout
        self.current_index = 0
        self.last_press_time = 0.0

    def update(self, input_manager, current_time: float) -> bool:
        """
        Update sequence state and check if completed.

        Args:
            input_manager: InputManager instance
            current_time: Current time in seconds

        Returns:
            True if sequence completed this frame
        """
        # Check timeout
        if current_time - self.last_press_time > self.timeout:
            self.current_index = 0

        # Check current key
        if self.current_index < len(self.keys):
            if input_manager.is_key_pressed(self.keys[self.current_index]):
                self.current_index += 1
                self.last_press_time = current_time

                # Sequence completed
                if self.current_index >= len(self.keys):
                    self.current_index = 0
                    return True

        return False

    def reset(self) -> None:
        """Reset sequence state."""
        self.current_index = 0
        self.last_press_time = 0.0
