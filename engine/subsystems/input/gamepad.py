"""
Gamepad/controller support for the Error Boundaries engine.
Basic implementation with room for expansion.
"""

import pygame
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import IntEnum


class GamepadAxis(IntEnum):
    """Standard gamepad axis indices."""
    LEFT_X = 0
    LEFT_Y = 1
    RIGHT_X = 2
    RIGHT_Y = 3
    LEFT_TRIGGER = 4
    RIGHT_TRIGGER = 5


class GamepadButton(IntEnum):
    """Standard gamepad button indices (Xbox-style)."""
    A = 0
    B = 1
    X = 2
    Y = 3
    LEFT_BUMPER = 4
    RIGHT_BUMPER = 5
    BACK = 6
    START = 7
    LEFT_STICK = 8
    RIGHT_STICK = 9
    DPAD_UP = 10
    DPAD_DOWN = 11
    DPAD_LEFT = 12
    DPAD_RIGHT = 13


@dataclass
class GamepadState:
    """Current state of a gamepad."""
    id: int
    name: str
    connected: bool
    axes: Dict[int, float]
    buttons: Dict[int, bool]
    hat: Tuple[int, int]  # D-pad as hat


class Gamepad:
    """Represents a connected gamepad."""

    def __init__(self, joystick_id: int):
        """
        Initialize gamepad.

        Args:
            joystick_id: Pygame joystick ID
        """
        self.id = joystick_id
        self.joystick: Optional[pygame.joystick.Joystick] = None
        self.connected = False

        # State
        self.axes: Dict[int, float] = {}
        self.buttons: Dict[int, bool] = {}
        self.hat: Tuple[int, int] = (0, 0)

        # Deadzone for analog sticks
        self.deadzone = 0.15

        # Initialize joystick
        try:
            self.joystick = pygame.joystick.Joystick(joystick_id)
            self.joystick.init()
            self.connected = True

            # Initialize state
            for i in range(self.joystick.get_numaxes()):
                self.axes[i] = 0.0
            for i in range(self.joystick.get_numbuttons()):
                self.buttons[i] = False

        except pygame.error as e:
            print(f"Failed to initialize gamepad {joystick_id}: {e}")

    def update(self) -> None:
        """Update gamepad state."""
        if not self.connected or self.joystick is None:
            return

        # Update axes
        for i in range(self.joystick.get_numaxes()):
            value = self.joystick.get_axis(i)
            # Apply deadzone
            if abs(value) < self.deadzone:
                value = 0.0
            self.axes[i] = value

        # Update buttons
        for i in range(self.joystick.get_numbuttons()):
            self.buttons[i] = self.joystick.get_button(i)

        # Update hat (D-pad)
        if self.joystick.get_numhats() > 0:
            self.hat = self.joystick.get_hat(0)

    def get_axis(self, axis: int) -> float:
        """Get axis value (-1.0 to 1.0)."""
        return self.axes.get(axis, 0.0)

    def get_button(self, button: int) -> bool:
        """Get button state."""
        return self.buttons.get(button, False)

    def get_left_stick(self) -> Tuple[float, float]:
        """Get left analog stick position."""
        return (self.get_axis(GamepadAxis.LEFT_X),
                self.get_axis(GamepadAxis.LEFT_Y))

    def get_right_stick(self) -> Tuple[float, float]:
        """Get right analog stick position."""
        return (self.get_axis(GamepadAxis.RIGHT_X),
                self.get_axis(GamepadAxis.RIGHT_Y))

    def get_triggers(self) -> Tuple[float, float]:
        """Get trigger values (left, right)."""
        return (self.get_axis(GamepadAxis.LEFT_TRIGGER),
                self.get_axis(GamepadAxis.RIGHT_TRIGGER))

    def get_dpad(self) -> Tuple[int, int]:
        """Get D-pad state (x, y) where -1/0/1."""
        return self.hat

    def is_dpad_up(self) -> bool:
        """Check if D-pad up is pressed."""
        return self.hat[1] == 1 or self.get_button(GamepadButton.DPAD_UP)

    def is_dpad_down(self) -> bool:
        """Check if D-pad down is pressed."""
        return self.hat[1] == -1 or self.get_button(GamepadButton.DPAD_DOWN)

    def is_dpad_left(self) -> bool:
        """Check if D-pad left is pressed."""
        return self.hat[0] == -1 or self.get_button(GamepadButton.DPAD_LEFT)

    def is_dpad_right(self) -> bool:
        """Check if D-pad right is pressed."""
        return self.hat[0] == 1 or self.get_button(GamepadButton.DPAD_RIGHT)

    def set_deadzone(self, deadzone: float) -> None:
        """Set analog stick deadzone (0.0 to 1.0)."""
        self.deadzone = max(0.0, min(1.0, deadzone))

    def rumble(self, low_frequency: float, high_frequency: float,
              duration: int) -> bool:
        """
        Trigger controller rumble/vibration.

        Args:
            low_frequency: Low frequency motor strength (0.0 to 1.0)
            high_frequency: High frequency motor strength (0.0 to 1.0)
            duration: Duration in milliseconds

        Returns:
            True if rumble supported and triggered
        """
        if self.joystick and self.connected:
            try:
                self.joystick.rumble(low_frequency, high_frequency, duration)
                return True
            except (AttributeError, pygame.error):
                return False
        return False

    def stop_rumble(self) -> None:
        """Stop controller rumble."""
        if self.joystick and self.connected:
            try:
                self.joystick.stop_rumble()
            except (AttributeError, pygame.error):
                pass

    def get_name(self) -> str:
        """Get gamepad name."""
        if self.joystick and self.connected:
            return self.joystick.get_name()
        return "Unknown"

    def get_state(self) -> GamepadState:
        """Get current gamepad state."""
        return GamepadState(
            id=self.id,
            name=self.get_name(),
            connected=self.connected,
            axes=self.axes.copy(),
            buttons=self.buttons.copy(),
            hat=self.hat
        )

    def disconnect(self) -> None:
        """Disconnect gamepad."""
        if self.joystick:
            self.joystick.quit()
        self.connected = False


class GamepadManager:
    """Manages multiple gamepads."""

    def __init__(self):
        """Initialize gamepad manager."""
        pygame.joystick.init()
        self.gamepads: Dict[int, Gamepad] = {}
        self._scan_gamepads()

    def _scan_gamepads(self) -> None:
        """Scan for connected gamepads."""
        for i in range(pygame.joystick.get_count()):
            if i not in self.gamepads:
                gamepad = Gamepad(i)
                if gamepad.connected:
                    self.gamepads[i] = gamepad

    def update(self) -> None:
        """Update all connected gamepads."""
        # Rescan for new gamepads
        self._scan_gamepads()

        # Update existing gamepads
        for gamepad in self.gamepads.values():
            gamepad.update()

    def get_gamepad(self, gamepad_id: int) -> Optional[Gamepad]:
        """Get gamepad by ID."""
        return self.gamepads.get(gamepad_id)

    def get_gamepad_count(self) -> int:
        """Get number of connected gamepads."""
        return len(self.gamepads)

    def get_all_gamepads(self) -> List[Gamepad]:
        """Get list of all connected gamepads."""
        return list(self.gamepads.values())

    def disconnect_all(self) -> None:
        """Disconnect all gamepads."""
        for gamepad in self.gamepads.values():
            gamepad.disconnect()
        self.gamepads.clear()


# Helper functions for common gamepad operations

def get_movement_vector(gamepad: Gamepad, use_left_stick: bool = True) -> Tuple[float, float]:
    """
    Get normalized movement vector from gamepad.

    Args:
        gamepad: Gamepad instance
        use_left_stick: Use left stick (True) or right stick (False)

    Returns:
        Movement vector (x, y)
    """
    if use_left_stick:
        return gamepad.get_left_stick()
    else:
        return gamepad.get_right_stick()


def is_face_button_pressed(gamepad: Gamepad) -> bool:
    """Check if any face button (A/B/X/Y) is pressed."""
    return any([
        gamepad.get_button(GamepadButton.A),
        gamepad.get_button(GamepadButton.B),
        gamepad.get_button(GamepadButton.X),
        gamepad.get_button(GamepadButton.Y)
    ])


def get_primary_gamepad(manager: GamepadManager) -> Optional[Gamepad]:
    """Get primary gamepad (first connected)."""
    gamepads = manager.get_all_gamepads()
    return gamepads[0] if gamepads else None
