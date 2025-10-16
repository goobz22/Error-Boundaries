"""
Command Prompt System for Error Boundaries

Provides an in-game overlay where players can type natural language commands
that are processed by the bot orchestration system.
"""

import pygame
import threading
import logging
from typing import Optional, List, Tuple, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class CommandPromptSystem:
    """
    System for in-game command prompt with bot integration.

    Features:
    - Clickable button to open/close prompt
    - Text input for natural language commands
    - Command history
    - Response display from bots
    - Status indicators
    """

    def __init__(self, orchestrator=None):
        """
        Initialize the command prompt system.

        Args:
            orchestrator: Bot orchestrator instance (optional)
        """
        self.orchestrator = orchestrator
        self.enabled = True

        # UI State
        self.is_open = False
        self.input_text = ""
        self.cursor_visible = True
        self.cursor_blink_timer = 0.0
        self.cursor_blink_interval = 0.5

        # Command history
        self.command_history: List[Dict[str, Any]] = []
        self.max_history = 10

        # Current command execution
        self.is_processing = False
        self.current_status = "Ready"
        self.last_response = None

        # Colors
        self.bg_color = (0, 0, 0, 200)  # Semi-transparent black
        self.border_color = (0, 255, 255, 255)  # Cyan
        self.text_color = (255, 255, 255, 255)  # White
        self.button_color = (0, 150, 200, 255)  # Blue
        self.button_hover_color = (0, 200, 255, 255)  # Lighter blue
        self.processing_color = (255, 200, 0, 255)  # Yellow
        self.success_color = (0, 255, 0, 255)  # Green
        self.error_color = (255, 0, 0, 255)  # Red

        # Button state
        self.button_rect = None
        self.button_hovered = False

        # Error message interaction
        self.error_rect = None
        self.error_hovered = False
        self.copied_feedback = False
        self.copied_feedback_timer = 0.0

        # Font
        self.font = None
        self.font_small = None

        logger.info("CommandPromptSystem initialized")

    def initialize(self, renderer):
        """
        Initialize fonts and UI elements.

        Args:
            renderer: Renderer instance for font creation
        """
        try:
            self.font = pygame.font.Font(None, 24)
            self.font_small = pygame.font.Font(None, 18)
            logger.info("CommandPromptSystem fonts initialized")
        except Exception as e:
            logger.error(f"Failed to initialize CommandPromptSystem fonts: {e}")
            self.enabled = False

    def update(self, dt: float, world, renderer):
        """
        Update the command prompt system.

        Args:
            dt: Delta time in seconds
            world: ECS world instance
            renderer: Renderer instance
        """
        if not self.enabled:
            return

        # Update cursor blink
        self.cursor_blink_timer += dt
        if self.cursor_blink_timer >= self.cursor_blink_interval:
            self.cursor_blink_timer = 0.0
            self.cursor_visible = not self.cursor_visible

        # Update copied feedback timer
        if self.copied_feedback:
            self.copied_feedback_timer += dt
            if self.copied_feedback_timer >= 2.0:  # Show for 2 seconds
                self.copied_feedback = False
                self.copied_feedback_timer = 0.0

        # Draw the system
        self.draw(renderer)

    def draw(self, renderer):
        """
        Draw the command prompt UI.

        Args:
            renderer: Renderer instance
        """
        if not self.enabled or not self.font:
            return

        window_width, window_height = renderer.get_window_size()

        # Draw command button in top-right corner
        self._draw_command_button(renderer, window_width, window_height)

        # Draw command prompt overlay if open
        if self.is_open:
            self._draw_command_overlay(renderer, window_width, window_height)

    def _draw_command_button(self, renderer, window_width: int, window_height: int):
        """Draw the command button to open the prompt."""
        button_width = 150
        button_height = 40
        button_x = window_width - button_width - 20
        button_y = 20

        self.button_rect = pygame.Rect(button_x, button_y, button_width, button_height)

        # Button background
        color = self.button_hover_color if self.button_hovered else self.button_color
        renderer.draw_rect(
            (button_x, button_y, button_width, button_height),
            color,
            filled=True,
            screen_space=True
        )

        # Button border
        renderer.draw_rect(
            (button_x, button_y, button_width, button_height),
            self.border_color,
            filled=False,
            width=2,
            screen_space=True
        )

        # Button text
        text = "AI Commands"
        if self.is_processing:
            text = "Processing..."

        renderer.draw_text(
            text,
            (button_x + button_width // 2, button_y + button_height // 2),
            font_size=20,
            color=self.text_color,
            align="center",
            screen_space=True
        )

    def _draw_command_overlay(self, renderer, window_width: int, window_height: int):
        """Draw the command prompt overlay."""
        # Overlay dimensions
        overlay_width = min(800, window_width - 40)
        overlay_height = min(500, window_height - 40)
        overlay_x = (window_width - overlay_width) // 2
        overlay_y = (window_height - overlay_height) // 2

        # Background
        renderer.draw_rect(
            (overlay_x, overlay_y, overlay_width, overlay_height),
            self.bg_color,
            filled=True,
            screen_space=True
        )

        # Border
        renderer.draw_rect(
            (overlay_x, overlay_y, overlay_width, overlay_height),
            self.border_color,
            filled=False,
            width=3,
            screen_space=True
        )

        # Title
        title_y = overlay_y + 20
        renderer.draw_text(
            "AI Command Prompt - GPT-5 Powered",
            (window_width // 2, title_y),
            font_size=28,
            color=self.border_color,
            align="center",
            screen_space=True
        )

        # Status
        status_y = title_y + 35
        status_color = self.text_color
        is_error = "error" in self.current_status.lower() or "failed" in self.current_status.lower()

        if self.is_processing:
            status_color = self.processing_color
        elif is_error:
            status_color = self.error_color
            # Make error clickable - add hover effect
            if self.error_hovered:
                status_color = (255, 100, 100, 255)  # Lighter red on hover
        elif "success" in self.current_status.lower() or "complete" in self.current_status.lower():
            status_color = self.success_color

        status_text = f"Status: {self.current_status}"
        renderer.draw_text(
            status_text,
            (overlay_x + 20, status_y),
            font_size=18,
            color=status_color,
            align="left",
            screen_space=True
        )

        # Create clickable rect for error messages
        if is_error:
            # Estimate text width (rough approximation)
            text_width = len(status_text) * 10
            text_height = 25
            self.error_rect = pygame.Rect(overlay_x + 20, status_y - 10, text_width, text_height)

            # Draw "(click to copy)" hint if hovering
            if self.error_hovered:
                renderer.draw_text(
                    "(click to copy)",
                    (overlay_x + 20 + text_width + 10, status_y),
                    font_size=14,
                    color=(150, 150, 150, 255),
                    align="left",
                    screen_space=True
                )
        else:
            self.error_rect = None

        # Show "Copied!" feedback
        if self.copied_feedback:
            renderer.draw_text(
                "[OK] Copied to clipboard!",
                (window_width // 2, overlay_y + overlay_height - 30),
                font_size=18,
                color=self.success_color,
                align="center",
                screen_space=True
            )

        # Input field
        input_y = status_y + 40
        input_height = 50
        renderer.draw_rect(
            (overlay_x + 20, input_y, overlay_width - 40, input_height),
            (40, 40, 40, 255),
            filled=True,
            screen_space=True
        )
        renderer.draw_rect(
            (overlay_x + 20, input_y, overlay_width - 40, input_height),
            self.border_color,
            filled=False,
            width=2,
            screen_space=True
        )

        # Input text with cursor
        input_display = self.input_text
        if self.cursor_visible and not self.is_processing:
            input_display += "|"

        renderer.draw_text(
            input_display if input_display else "Type your command here...",
            (overlay_x + 30, input_y + input_height // 2),
            font_size=20,
            color=self.text_color if input_display else (150, 150, 150, 255),
            align="left",
            screen_space=True
        )

        # Instructions
        instructions_y = input_y + input_height + 20
        instructions = [
            "Examples:",
            "  'Create an enemy called Shadow Bug with 50 health'",
            "  'Add a glowing particle effect to the player'",
            "  'Generate a quest to collect 5 error fragments'",
            "",
            "Press ENTER to submit | ESC to close"
        ]

        for i, line in enumerate(instructions):
            renderer.draw_text(
                line,
                (overlay_x + 30, instructions_y + i * 22),
                font_size=16,
                color=(200, 200, 200, 255),
                align="left",
                screen_space=True
            )

        # Command history
        history_y = instructions_y + len(instructions) * 22 + 20
        renderer.draw_text(
            "Recent Commands:",
            (overlay_x + 20, history_y),
            font_size=18,
            color=self.border_color,
            align="left",
            screen_space=True
        )

        # Display last few commands
        history_display_y = history_y + 25
        for i, cmd in enumerate(reversed(self.command_history[-3:])):
            timestamp = cmd.get('timestamp', '??:??')
            command_text = cmd.get('command', '')[:50]
            status = cmd.get('status', 'pending')

            status_symbol = "..." if status == "processing" else "[OK]" if status == "success" else "[X]"

            renderer.draw_text(
                f"{timestamp} {status_symbol} {command_text}",
                (overlay_x + 30, history_display_y + i * 20),
                font_size=14,
                color=(150, 150, 150, 255),
                align="left",
                screen_space=True
            )

    def handle_mouse_click(self, pos: Tuple[int, int]) -> bool:
        """
        Handle mouse click events.

        Args:
            pos: Mouse position (x, y)

        Returns:
            True if event was handled
        """
        if not self.enabled:
            return False

        # Check if command button was clicked
        if self.button_rect and self.button_rect.collidepoint(pos):
            self.toggle_prompt()
            return True

        # Check if error message was clicked (to copy to clipboard)
        if self.is_open and self.error_rect and self.error_rect.collidepoint(pos):
            self._copy_error_to_clipboard()
            return True

        return False

    def handle_mouse_motion(self, pos: Tuple[int, int]):
        """
        Handle mouse motion for hover effects.

        Args:
            pos: Mouse position (x, y)
        """
        if not self.enabled:
            return

        # Check if hovering over button
        if self.button_rect:
            self.button_hovered = self.button_rect.collidepoint(pos)

        # Check if hovering over error message
        if self.is_open and self.error_rect:
            self.error_hovered = self.error_rect.collidepoint(pos)
        else:
            self.error_hovered = False

    def handle_key_press(self, event: pygame.event.Event) -> bool:
        """
        Handle keyboard input.

        Args:
            event: Pygame key event

        Returns:
            True if event was handled
        """
        if not self.enabled or not self.is_open:
            return False

        if self.is_processing:
            return True  # Block input while processing

        if event.key == pygame.K_ESCAPE:
            self.close_prompt()
            return True

        elif event.key == pygame.K_RETURN:
            self.submit_command()
            return True

        elif event.key == pygame.K_BACKSPACE:
            self.input_text = self.input_text[:-1]
            return True

        elif event.unicode and len(event.unicode) > 0:
            # Add character to input
            if len(self.input_text) < 200:  # Max length
                self.input_text += event.unicode
            return True

        return False

    def toggle_prompt(self):
        """Toggle the command prompt open/closed."""
        self.is_open = not self.is_open
        if self.is_open:
            self.input_text = ""
            self.current_status = "Ready"
            logger.info("Command prompt opened")
        else:
            logger.info("Command prompt closed")

    def open_prompt(self):
        """Open the command prompt."""
        if not self.is_open:
            self.toggle_prompt()

    def close_prompt(self):
        """Close the command prompt."""
        if self.is_open:
            self.toggle_prompt()

    def submit_command(self):
        """Submit the current command to the bot orchestrator."""
        if not self.input_text.strip():
            return

        command = self.input_text.strip()
        self.input_text = ""

        # Add to history
        timestamp = datetime.now().strftime("%H:%M:%S")
        cmd_entry = {
            'timestamp': timestamp,
            'command': command,
            'status': 'processing'
        }
        self.command_history.append(cmd_entry)
        if len(self.command_history) > self.max_history:
            self.command_history.pop(0)

        logger.info(f"Command submitted: {command}")

        # Check if orchestrator is available
        if not self.orchestrator:
            self.current_status = "Error: Bot system not initialized"
            cmd_entry['status'] = 'error'
            logger.warning("Command submitted but no orchestrator available")
            return

        # Process command in background thread
        self.is_processing = True
        self.current_status = "Processing command with GPT-5..."

        # Start background thread for processing
        thread = threading.Thread(
            target=self._process_command_thread,
            args=(command, cmd_entry),
            daemon=True
        )
        thread.start()

    def _process_command_thread(self, command: str, cmd_entry: Dict[str, Any]):
        """
        Process command in background thread through bot orchestrator.

        Args:
            command: Command text
            cmd_entry: Command history entry to update
        """
        try:
            # Send to orchestrator (synchronous call)
            # Note: This assumes orchestrator has a sync method, otherwise we'll need to adapt
            if hasattr(self.orchestrator, 'process_command'):
                result = self.orchestrator.process_command(command)
            else:
                # For now, just log the command since we may not have the sync method yet
                logger.info(f"Command received (orchestrator processing not yet implemented): {command}")
                result = {
                    'success': False,
                    'error': 'Bot orchestrator integration in progress - command logged for future implementation'
                }

            # Update status based on result
            if result.get('success'):
                self.current_status = "Command completed successfully!"
                cmd_entry['status'] = 'success'
                logger.info(f"Command completed: {command}")
            else:
                error = result.get('error', 'Unknown error')
                self.current_status = f"Error: {error}"
                cmd_entry['status'] = 'error'
                logger.error(f"Command failed: {error}")

            self.last_response = result

        except Exception as e:
            self.current_status = f"Error: {str(e)}"
            cmd_entry['status'] = 'error'
            logger.error(f"Command processing error: {e}", exc_info=True)

        finally:
            self.is_processing = False

    def _copy_error_to_clipboard(self):
        """Copy the current error message to clipboard."""
        try:
            # Use pygame's scrap module for clipboard access
            pygame.scrap.init()
            pygame.scrap.put(pygame.SCRAP_TEXT, self.current_status.encode('utf-8'))

            self.copied_feedback = True
            self.copied_feedback_timer = 0.0
            logger.info(f"Error copied to clipboard: {self.current_status}")
        except Exception as e:
            logger.error(f"Failed to copy to clipboard: {e}")

    def get_priority(self) -> int:
        """Get system priority for update order."""
        return 110  # After UI system (100)
