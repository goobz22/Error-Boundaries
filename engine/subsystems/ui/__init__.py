"""
UI subsystem for the Error Boundaries engine.
Handles game UI, debug UI, and UI element management.
"""

from .ui_manager import (
    UIManager,
    UIElement,
    UIStyle,
    UIAnchor,
    UIText,
    UIButton,
    UIPanel,
    UIProgressBar
)
from .imgui_integration import (
    ImGuiDebugger,
    ImGuiConsole,
    IMGUI_AVAILABLE
)
from .game_ui import (
    HUDPosition,
    Quest,
    InventoryItem,
    HealthBar,
    QuestTracker,
    InventoryUI,
    MiniMap,
    NotificationSystem
)

__all__ = [
    # UI manager
    'UIManager',
    'UIElement',
    'UIStyle',
    'UIAnchor',
    'UIText',
    'UIButton',
    'UIPanel',
    'UIProgressBar',

    # ImGui
    'ImGuiDebugger',
    'ImGuiConsole',
    'IMGUI_AVAILABLE',

    # Game UI
    'HUDPosition',
    'Quest',
    'InventoryItem',
    'HealthBar',
    'QuestTracker',
    'InventoryUI',
    'MiniMap',
    'NotificationSystem',
]
