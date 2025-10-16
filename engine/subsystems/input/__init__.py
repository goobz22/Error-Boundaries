"""
Input subsystem for the Error Boundaries engine.
Handles keyboard, mouse, and gamepad input with action mapping.
"""

from .input_manager import InputManager, InputState, InputAction
from .keyboard import (
    MOVEMENT_KEYS,
    MODIFIER_KEYS,
    FUNCTION_KEYS,
    NUMBER_KEYS,
    get_key_name,
    get_pressed_keys,
    is_modifier_pressed,
    is_shift_pressed,
    is_ctrl_pressed,
    is_alt_pressed,
    parse_key_string,
    KeyCombo,
    parse_key_combo,
    KeySequence
)
from .mouse import (
    MOUSE_LEFT,
    MOUSE_MIDDLE,
    MOUSE_RIGHT,
    MOUSE_WHEEL_UP,
    MOUSE_WHEEL_DOWN,
    MouseState,
    get_mouse_position,
    get_mouse_pressed,
    set_mouse_position,
    show_cursor,
    hide_cursor,
    is_cursor_visible,
    set_cursor,
    set_relative_mode,
    world_to_screen,
    screen_to_world,
    MouseRegion,
    MouseCircle,
    DragHandler
)
from .gamepad import (
    GamepadAxis,
    GamepadButton,
    GamepadState,
    Gamepad,
    GamepadManager,
    get_movement_vector,
    is_face_button_pressed,
    get_primary_gamepad
)

__all__ = [
    # Input manager
    'InputManager',
    'InputState',
    'InputAction',

    # Keyboard
    'MOVEMENT_KEYS',
    'MODIFIER_KEYS',
    'FUNCTION_KEYS',
    'NUMBER_KEYS',
    'get_key_name',
    'get_pressed_keys',
    'is_modifier_pressed',
    'is_shift_pressed',
    'is_ctrl_pressed',
    'is_alt_pressed',
    'parse_key_string',
    'KeyCombo',
    'parse_key_combo',
    'KeySequence',

    # Mouse
    'MOUSE_LEFT',
    'MOUSE_MIDDLE',
    'MOUSE_RIGHT',
    'MOUSE_WHEEL_UP',
    'MOUSE_WHEEL_DOWN',
    'MouseState',
    'get_mouse_position',
    'get_mouse_pressed',
    'set_mouse_position',
    'show_cursor',
    'hide_cursor',
    'is_cursor_visible',
    'set_cursor',
    'set_relative_mode',
    'world_to_screen',
    'screen_to_world',
    'MouseRegion',
    'MouseCircle',
    'DragHandler',

    # Gamepad
    'GamepadAxis',
    'GamepadButton',
    'GamepadState',
    'Gamepad',
    'GamepadManager',
    'get_movement_vector',
    'is_face_button_pressed',
    'get_primary_gamepad',
]
