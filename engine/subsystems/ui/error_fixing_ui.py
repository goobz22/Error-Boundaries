"""
Error Fixing UI - Interactive code editor for fixing bugs.

This UI allows players to read, edit, and fix buggy code snippets
to heal error boundaries in the game world.
"""

import pygame
from typing import Optional, Callable, Dict, Any, List
from dataclasses import dataclass

from .ui_manager import UIElement, UIPanel, UIButton, UIText, UIStyle
from ...ecs.component import ErrorEntity
from ...gameplay.error_examples import ErrorExample


@dataclass
class CodeEditorStyle:
    """Style configuration for code editor."""
    # Background colors
    background_color: tuple[int, int, int, int] = (30, 30, 40, 255)
    line_number_bg: tuple[int, int, int, int] = (40, 40, 50, 255)

    # Text colors
    text_color: tuple[int, int, int, int] = (220, 220, 220, 255)
    line_number_color: tuple[int, int, int, int] = (150, 150, 160, 255)
    keyword_color: tuple[int, int, int, int] = (200, 120, 255, 255)
    string_color: tuple[int, int, int, int] = (180, 255, 180, 255)
    comment_color: tuple[int, int, int, int] = (100, 150, 100, 255)

    # UI elements
    cursor_color: tuple[int, int, int, int] = (255, 255, 255, 200)
    selection_color: tuple[int, int, int, int] = (100, 150, 255, 100)

    # Font
    font_size: int = 14
    line_height: int = 20


class CodeEditor(UIElement):
    """
    Simple code editor with syntax highlighting.

    Features:
    - Multi-line text editing
    - Line numbers
    - Basic syntax highlighting (Python keywords)
    - Cursor and selection
    - Copy/paste support
    """

    def __init__(self, x: int, y: int, width: int, height: int,
                 initial_code: str = "", style: Optional[CodeEditorStyle] = None):
        """
        Initialize code editor.

        Args:
            x: X position
            y: Y position
            width: Width in pixels
            height: Height in pixels
            initial_code: Initial code content
            style: Editor style configuration
        """
        super().__init__(x, y, width, height)
        self.editor_style = style or CodeEditorStyle()

        # Code content
        self.lines: List[str] = initial_code.split('\n') if initial_code else ['']

        # Cursor position (line, column)
        self.cursor_line = 0
        self.cursor_col = 0

        # Selection (start_line, start_col, end_line, end_col)
        self.selection: Optional[tuple[int, int, int, int]] = None

        # Scrolling
        self.scroll_offset = 0
        self.visible_lines = (height - 20) // self.editor_style.line_height

        # Font
        self.font = pygame.font.Font(None, self.editor_style.font_size)
        self.line_number_width = 40

        # Input state
        self.cursor_blink_time = 0
        self.cursor_visible = True

        # Python keywords for basic syntax highlighting
        self.keywords = {
            'def', 'class', 'if', 'elif', 'else', 'for', 'while', 'return',
            'import', 'from', 'as', 'try', 'except', 'finally', 'with',
            'True', 'False', 'None', 'and', 'or', 'not', 'in', 'is',
            'break', 'continue', 'pass', 'raise', 'assert', 'lambda',
            'yield', 'global', 'nonlocal', 'del'
        }

    def get_text(self) -> str:
        """Get current code as string."""
        return '\n'.join(self.lines)

    def set_text(self, text: str) -> None:
        """Set code content."""
        self.lines = text.split('\n') if text else ['']
        self.cursor_line = 0
        self.cursor_col = 0
        self.selection = None
        self.scroll_offset = 0

    def insert_char(self, char: str) -> None:
        """Insert character at cursor."""
        if char == '\n':
            # Split line at cursor
            current_line = self.lines[self.cursor_line]
            before = current_line[:self.cursor_col]
            after = current_line[self.cursor_col:]
            self.lines[self.cursor_line] = before
            self.lines.insert(self.cursor_line + 1, after)
            self.cursor_line += 1
            self.cursor_col = 0
        elif char == '\t':
            # Insert 4 spaces
            self.lines[self.cursor_line] = (
                self.lines[self.cursor_line][:self.cursor_col] +
                '    ' +
                self.lines[self.cursor_line][self.cursor_col:]
            )
            self.cursor_col += 4
        else:
            # Insert regular character
            self.lines[self.cursor_line] = (
                self.lines[self.cursor_line][:self.cursor_col] +
                char +
                self.lines[self.cursor_line][self.cursor_col:]
            )
            self.cursor_col += 1

        self._ensure_cursor_visible()

    def delete_char(self) -> None:
        """Delete character before cursor (backspace)."""
        if self.cursor_col > 0:
            # Delete within line
            self.lines[self.cursor_line] = (
                self.lines[self.cursor_line][:self.cursor_col - 1] +
                self.lines[self.cursor_line][self.cursor_col:]
            )
            self.cursor_col -= 1
        elif self.cursor_line > 0:
            # Join with previous line
            prev_line = self.lines[self.cursor_line - 1]
            current_line = self.lines[self.cursor_line]
            self.lines[self.cursor_line - 1] = prev_line + current_line
            del self.lines[self.cursor_line]
            self.cursor_line -= 1
            self.cursor_col = len(prev_line)

    def move_cursor(self, dx: int, dy: int) -> None:
        """Move cursor by offset."""
        self.cursor_line = max(0, min(len(self.lines) - 1, self.cursor_line + dy))
        line_length = len(self.lines[self.cursor_line])
        self.cursor_col = max(0, min(line_length, self.cursor_col + dx))
        self._ensure_cursor_visible()

    def _ensure_cursor_visible(self) -> None:
        """Scroll to ensure cursor is visible."""
        if self.cursor_line < self.scroll_offset:
            self.scroll_offset = self.cursor_line
        elif self.cursor_line >= self.scroll_offset + self.visible_lines:
            self.scroll_offset = self.cursor_line - self.visible_lines + 1

    def handle_key(self, event: pygame.event.Event) -> bool:
        """
        Handle keyboard input.

        Args:
            event: Pygame key event

        Returns:
            True if event was handled
        """
        if event.type != pygame.KEYDOWN:
            return False

        # Navigation
        if event.key == pygame.K_LEFT:
            self.move_cursor(-1, 0)
            return True
        elif event.key == pygame.K_RIGHT:
            self.move_cursor(1, 0)
            return True
        elif event.key == pygame.K_UP:
            self.move_cursor(0, -1)
            return True
        elif event.key == pygame.K_DOWN:
            self.move_cursor(0, 1)
            return True
        elif event.key == pygame.K_HOME:
            self.cursor_col = 0
            return True
        elif event.key == pygame.K_END:
            self.cursor_col = len(self.lines[self.cursor_line])
            return True

        # Editing
        elif event.key == pygame.K_RETURN:
            self.insert_char('\n')
            return True
        elif event.key == pygame.K_BACKSPACE:
            self.delete_char()
            return True
        elif event.key == pygame.K_TAB:
            self.insert_char('\t')
            return True

        # Text input
        elif event.unicode and event.unicode.isprintable():
            self.insert_char(event.unicode)
            return True

        return False

    def _render_self(self, surface: pygame.Surface) -> None:
        """Render code editor."""
        rect = self.get_absolute_rect()

        # Draw background
        pygame.draw.rect(surface, self.editor_style.background_color[:3], rect)

        # Draw line number background
        line_num_rect = pygame.Rect(rect.x, rect.y, self.line_number_width, rect.height)
        pygame.draw.rect(surface, self.editor_style.line_number_bg[:3], line_num_rect)

        # Calculate visible line range
        start_line = self.scroll_offset
        end_line = min(len(self.lines), start_line + self.visible_lines)

        # Render visible lines
        y_offset = rect.y + 5
        for i in range(start_line, end_line):
            line = self.lines[i]
            line_y = y_offset + (i - start_line) * self.editor_style.line_height

            # Draw line number
            line_num_surface = self.font.render(
                f"{i + 1:3d}", True, self.editor_style.line_number_color[:3]
            )
            surface.blit(line_num_surface, (rect.x + 5, line_y))

            # Draw line content with basic syntax highlighting
            self._render_line_with_highlighting(
                surface, line, rect.x + self.line_number_width + 5, line_y
            )

        # Draw cursor
        if self.focused and self.cursor_visible:
            cursor_line_y = (
                y_offset +
                (self.cursor_line - start_line) * self.editor_style.line_height
            )
            if start_line <= self.cursor_line < end_line:
                # Calculate cursor x position
                line_before_cursor = self.lines[self.cursor_line][:self.cursor_col]
                cursor_x_offset = self.font.size(line_before_cursor)[0]
                cursor_x = rect.x + self.line_number_width + 5 + cursor_x_offset

                pygame.draw.line(
                    surface,
                    self.editor_style.cursor_color[:3],
                    (cursor_x, cursor_line_y),
                    (cursor_x, cursor_line_y + self.editor_style.line_height - 2),
                    2
                )

        # Draw border
        pygame.draw.rect(surface, (100, 100, 100), rect, 2)

    def _render_line_with_highlighting(self, surface: pygame.Surface,
                                      line: str, x: int, y: int) -> None:
        """Render line with basic syntax highlighting."""
        # Simple tokenization
        tokens = []
        current_token = ''
        in_string = False
        string_char = None

        for char in line:
            if in_string:
                current_token += char
                if char == string_char and (not current_token or current_token[-2] != '\\'):
                    tokens.append(('string', current_token))
                    current_token = ''
                    in_string = False
                    string_char = None
            elif char in ('"', "'"):
                if current_token:
                    tokens.append(('text', current_token))
                current_token = char
                in_string = True
                string_char = char
            elif char.isalnum() or char == '_':
                current_token += char
            else:
                if current_token:
                    # Check if it's a keyword
                    if current_token in self.keywords:
                        tokens.append(('keyword', current_token))
                    else:
                        tokens.append(('text', current_token))
                    current_token = ''
                tokens.append(('text', char))

        if current_token:
            if in_string:
                tokens.append(('string', current_token))
            elif current_token in self.keywords:
                tokens.append(('keyword', current_token))
            else:
                tokens.append(('text', current_token))

        # Render tokens
        x_offset = x
        for token_type, token_text in tokens:
            if token_type == 'keyword':
                color = self.editor_style.keyword_color[:3]
            elif token_type == 'string':
                color = self.editor_style.string_color[:3]
            else:
                color = self.editor_style.text_color[:3]

            token_surface = self.font.render(token_text, True, color)
            surface.blit(token_surface, (x_offset, y))
            x_offset += token_surface.get_width()

    def update(self, input_manager, dt: float) -> None:
        """Update editor state."""
        super().update(input_manager, dt)

        # Blink cursor
        self.cursor_blink_time += dt
        if self.cursor_blink_time > 0.5:
            self.cursor_visible = not self.cursor_visible
            self.cursor_blink_time = 0


class ErrorFixingUI:
    """
    Complete UI for the error fixing gameplay mechanic.

    Shows:
    - Error message and boundary information
    - Code editor with buggy code
    - Hint system
    - Test and Apply buttons
    - Feedback messages
    """

    def __init__(self):
        """Initialize error fixing UI."""
        self.visible = False
        self.current_error: Optional[ErrorEntity] = None
        self.current_error_example: Optional[ErrorExample] = None
        self.entity_id: Optional[str] = None

        # UI elements
        self.panel: Optional[UIPanel] = None
        self.title_text: Optional[UIText] = None
        self.error_message_text: Optional[UIText] = None
        self.boundary_text: Optional[UIText] = None
        self.code_editor: Optional[CodeEditor] = None
        self.hint_text: Optional[UIText] = None
        self.test_button: Optional[UIButton] = None
        self.apply_button: Optional[UIButton] = None
        self.close_button: Optional[UIButton] = None
        self.feedback_text: Optional[UIText] = None

        # Callbacks
        self.on_fix_applied: Optional[Callable[[str, str], tuple[bool, str, Dict[str, Any]]]] = None

        # State
        self.current_hint_index = 0
        self.hints_revealed = 0

    def show_error_interface(self, entity_id: str, error_entity: ErrorEntity,
                            error_example: ErrorExample) -> None:
        """
        Display the error fixing interface.

        Args:
            entity_id: ID of the error entity
            error_entity: ErrorEntity component
            error_example: ErrorExample with full error data
        """
        self.visible = True
        self.entity_id = entity_id
        self.current_error = error_entity
        self.current_error_example = error_example
        self.hints_revealed = 0
        self.current_hint_index = 0

        # Create UI elements
        self._create_ui_elements()

    def _create_ui_elements(self) -> None:
        """Create all UI elements for the interface."""
        # Calculate dimensions
        screen_width = 1280  # TODO: Get from actual screen
        screen_height = 720

        panel_width = 900
        panel_height = 600
        panel_x = (screen_width - panel_width) // 2
        panel_y = (screen_height - panel_height) // 2

        # Create main panel
        panel_style = UIStyle(
            background_color=(40, 40, 50, 240),
            border_color=(150, 150, 200, 255),
            border_width=3,
            corner_radius=10
        )
        self.panel = UIPanel(panel_x, panel_y, panel_width, panel_height, style=panel_style)

        # Title
        title_style = UIStyle(font_size=24, text_color=(255, 200, 100, 255))
        self.title_text = UIText(
            20, 20,
            f"ERROR DETECTED: {self.current_error.error_type}",
            style=title_style
        )
        self.panel.add_child(self.title_text)

        # Error message
        msg_style = UIStyle(font_size=14, text_color=(255, 100, 100, 255))
        self.error_message_text = UIText(
            20, 60,
            f"Message: {self.current_error.error_message}",
            style=msg_style
        )
        self.panel.add_child(self.error_message_text)

        # Boundary info
        boundary_style = UIStyle(font_size=14, text_color=(150, 200, 255, 255))
        self.boundary_text = UIText(
            20, 90,
            f"Affected Boundary: {self.current_error.boundary_name} | "
            f"Difficulty: {self.current_error.difficulty}/10 | "
            f"Reward: {self.current_error.xp_reward} XP",
            style=boundary_style
        )
        self.panel.add_child(self.boundary_text)

        # Code editor
        self.code_editor = CodeEditor(
            20, 130,
            panel_width - 40, 300,
            initial_code=self.current_error.code_snippet
        )
        self.panel.add_child(self.code_editor)

        # Hint text
        hint_style = UIStyle(font_size=12, text_color=(200, 200, 150, 255))
        if self.current_error_example and self.current_error_example.hints:
            hint_text = f"Hint: {self.current_error_example.hints[0]}"
        else:
            hint_text = "Hint: Read the error message carefully"
        self.hint_text = UIText(20, 445, hint_text, style=hint_style)
        self.panel.add_child(self.hint_text)

        # Feedback text (initially hidden)
        feedback_style = UIStyle(font_size=14, text_color=(100, 255, 100, 255))
        self.feedback_text = UIText(20, 475, "", style=feedback_style)
        self.feedback_text.visible = False
        self.panel.add_child(self.feedback_text)

        # Buttons
        button_style = UIStyle(
            background_color=(60, 60, 80, 255),
            hover_color=(80, 80, 120, 255),
            active_color=(100, 100, 150, 255),
            border_color=(150, 150, 200, 255),
            corner_radius=5,
            font_size=16
        )

        # Test Fix button
        self.test_button = UIButton(
            20, panel_height - 60, 150, 40,
            "Test Fix",
            style=button_style
        )
        self.test_button.on_click(lambda btn: self._on_test_fix())
        self.panel.add_child(self.test_button)

        # Apply Fix button
        apply_style = UIStyle(
            background_color=(60, 120, 60, 255),
            hover_color=(80, 160, 80, 255),
            active_color=(100, 200, 100, 255),
            border_color=(150, 255, 150, 255),
            corner_radius=5,
            font_size=16
        )
        self.apply_button = UIButton(
            190, panel_height - 60, 150, 40,
            "Apply Fix",
            style=apply_style
        )
        self.apply_button.on_click(lambda btn: self._on_apply_fix())
        self.panel.add_child(self.apply_button)

        # Show Hint button
        hint_button_style = UIStyle(
            background_color=(80, 60, 100, 255),
            hover_color=(100, 80, 130, 255),
            active_color=(120, 100, 150, 255),
            corner_radius=5,
            font_size=14
        )
        hint_button = UIButton(
            360, panel_height - 60, 120, 40,
            "Show Hint",
            style=hint_button_style
        )
        hint_button.on_click(lambda btn: self._show_next_hint())
        self.panel.add_child(hint_button)

        # Close button
        close_style = UIStyle(
            background_color=(120, 60, 60, 255),
            hover_color=(160, 80, 80, 255),
            active_color=(200, 100, 100, 255),
            corner_radius=5,
            font_size=16
        )
        self.close_button = UIButton(
            panel_width - 140, panel_height - 60, 120, 40,
            "Close",
            style=close_style
        )
        self.close_button.on_click(lambda btn: self.hide())
        self.panel.add_child(self.close_button)

    def _on_test_fix(self) -> None:
        """Handle test fix button click."""
        if not self.current_error_example:
            self._show_feedback("No error data available", False)
            return

        player_code = self.code_editor.get_text()
        is_valid, feedback = self.current_error_example.validate_fix(player_code)

        self._show_feedback(feedback, is_valid)

    def _on_apply_fix(self) -> None:
        """Handle apply fix button click."""
        if not self.on_fix_applied or not self.entity_id:
            return

        player_code = self.code_editor.get_text()
        success, feedback, rewards = self.on_fix_applied(self.entity_id, player_code)

        if success:
            # Show success message with rewards
            reward_text = f"SUCCESS! {feedback}\n"
            reward_text += f"Earned {rewards.get('xp', 0)} XP"
            if 'skill_points' in rewards:
                reward_text += f" and {rewards['skill_points']} {rewards.get('skill', '')} skill points!"
            self._show_feedback(reward_text, True)

            # Close UI after short delay (in real game, use timer)
            # For now, just hide immediately after applying
            pygame.time.set_timer(pygame.USEREVENT + 1, 2000, 1)  # Close after 2 seconds
        else:
            self._show_feedback(feedback, False)

    def _show_next_hint(self) -> None:
        """Show the next hint."""
        if not self.current_error_example or not self.current_error_example.hints:
            return

        self.hints_revealed += 1
        if self.hints_revealed < len(self.current_error_example.hints):
            hint_text = f"Hint {self.hints_revealed + 1}: {self.current_error_example.hints[self.hints_revealed]}"
            self.hint_text.set_text(hint_text)
        else:
            self.hint_text.set_text("No more hints available!")

    def _show_feedback(self, message: str, success: bool) -> None:
        """Show feedback message."""
        if success:
            self.feedback_text.style.text_color = (100, 255, 100, 255)
        else:
            self.feedback_text.style.text_color = (255, 100, 100, 255)

        self.feedback_text.set_text(message)
        self.feedback_text.visible = True

    def hide(self) -> None:
        """Hide the error fixing interface."""
        self.visible = False
        self.panel = None
        self.current_error = None
        self.current_error_example = None
        self.entity_id = None

    def update(self, input_manager, dt: float) -> None:
        """Update UI state."""
        if not self.visible or not self.panel:
            return

        self.panel.update(input_manager, dt)

    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        Handle input events.

        Args:
            event: Pygame event

        Returns:
            True if event was consumed
        """
        if not self.visible:
            return False

        # Let code editor handle keyboard input
        if self.code_editor and self.code_editor.focused:
            return self.code_editor.handle_key(event)

        # Check if clicking on code editor to focus
        if event.type == pygame.MOUSEBUTTONDOWN and self.code_editor:
            mouse_pos = pygame.mouse.get_pos()
            if self.code_editor.get_absolute_rect().collidepoint(mouse_pos):
                self.code_editor.focused = True
                return True

        return False

    def render(self, surface: pygame.Surface) -> None:
        """Render the error fixing UI."""
        if not self.visible or not self.panel:
            return

        # Darken background
        overlay = pygame.Surface((surface.get_width(), surface.get_height()))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))

        # Render panel and all children
        self.panel.render(surface)

    def is_visible(self) -> bool:
        """Check if UI is visible."""
        return self.visible
