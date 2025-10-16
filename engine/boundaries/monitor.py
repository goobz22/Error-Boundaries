"""
Boundary monitoring system for tracking health and alerting.

The monitor continuously tracks boundary health and generates alerts
when boundaries degrade or fail.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Callable, Set
from enum import Enum
from collections import defaultdict

from .boundary import ErrorBoundary
from .registry import BoundaryRegistry


class AlertLevel(Enum):
    """Alert severity levels."""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"
    EMERGENCY = "emergency"


@dataclass
class Alert:
    """
    Represents an alert about boundary health.

    Attributes:
        timestamp: When the alert was generated
        level: Severity level of the alert
        boundary_name: Name of the affected boundary
        message: Alert message
        health: Health value at time of alert
        context: Additional context information
    """
    timestamp: datetime
    level: AlertLevel
    boundary_name: str
    message: str
    health: float
    context: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert alert to dictionary representation."""
        return {
            "timestamp": self.timestamp.isoformat(),
            "level": self.level.value,
            "boundary_name": self.boundary_name,
            "message": self.message,
            "health": self.health,
            "context": self.context,
        }

    def __repr__(self) -> str:
        """String representation of the alert."""
        return (
            f"Alert({self.level.value.upper()}, "
            f"{self.boundary_name}, "
            f"health={self.health:.2f})"
        )


class BoundaryMonitor:
    """
    Monitors error boundary health and generates alerts.

    The monitor:
    - Tracks health trends over time
    - Generates alerts when health degrades
    - Maintains alert history
    - Supports custom alert handlers
    - Provides health analytics

    Attributes:
        registry: The BoundaryRegistry to monitor
        alert_thresholds: Health thresholds for different alert levels
        check_interval: How often to check health (in seconds)
    """

    def __init__(
        self,
        registry: BoundaryRegistry,
        alert_thresholds: Optional[Dict[AlertLevel, float]] = None,
        max_alert_history: int = 1000,
    ):
        """
        Initialize the boundary monitor.

        Args:
            registry: The BoundaryRegistry to monitor
            alert_thresholds: Custom alert thresholds (defaults provided)
            max_alert_history: Maximum number of alerts to keep in history
        """
        self.registry = registry

        # Default thresholds
        self.alert_thresholds = alert_thresholds or {
            AlertLevel.WARNING: 0.5,
            AlertLevel.CRITICAL: 0.3,
            AlertLevel.EMERGENCY: 0.1,
        }

        self.max_alert_history = max_alert_history

        # Alert tracking
        self._alert_history: List[Alert] = []
        self._active_alerts: Dict[str, List[Alert]] = defaultdict(list)
        self._alert_handlers: List[Callable[[Alert], None]] = []

        # Health tracking
        self._health_history: Dict[str, List[tuple[datetime, float]]] = defaultdict(list)
        self._last_check_time: Optional[datetime] = None
        self._check_count = 0

        # Suppression tracking (to avoid alert spam)
        self._suppressed_until: Dict[str, datetime] = {}
        self._suppression_duration = timedelta(minutes=5)

    def add_alert_handler(self, handler: Callable[[Alert], None]) -> None:
        """
        Add a custom alert handler.

        Args:
            handler: Function to call when an alert is generated
                     Should accept an Alert parameter
        """
        self._alert_handlers.append(handler)

    def remove_alert_handler(self, handler: Callable[[Alert], None]) -> None:
        """
        Remove an alert handler.

        Args:
            handler: The handler function to remove
        """
        if handler in self._alert_handlers:
            self._alert_handlers.remove(handler)

    def check_health(self) -> List[Alert]:
        """
        Check health of all boundaries and generate alerts.

        Returns:
            List of alerts generated during this check
        """
        self._last_check_time = datetime.now()
        self._check_count += 1

        new_alerts = []

        for boundary_name in self.registry.get_boundary_names():
            boundary = self.registry.get_boundary(boundary_name)
            if not boundary:
                continue

            # Record health history
            self._health_history[boundary_name].append(
                (self._last_check_time, boundary.health)
            )

            # Trim health history to last 1000 entries
            if len(self._health_history[boundary_name]) > 1000:
                self._health_history[boundary_name] = self._health_history[boundary_name][-1000:]

            # Check if alerts are suppressed for this boundary
            if self._is_suppressed(boundary_name):
                continue

            # Check against thresholds and generate alerts
            alert = self._check_boundary_health(boundary)
            if alert:
                new_alerts.append(alert)
                self._record_alert(alert)
                self._notify_handlers(alert)

        return new_alerts

    def get_alerts(
        self,
        boundary_name: Optional[str] = None,
        level: Optional[AlertLevel] = None,
        since: Optional[datetime] = None,
    ) -> List[Alert]:
        """
        Get alerts matching specified criteria.

        Args:
            boundary_name: Filter by boundary name
            level: Filter by alert level
            since: Filter to alerts after this time

        Returns:
            List of matching alerts
        """
        alerts = self._alert_history

        if boundary_name:
            alerts = [a for a in alerts if a.boundary_name == boundary_name]

        if level:
            alerts = [a for a in alerts if a.level == level]

        if since:
            alerts = [a for a in alerts if a.timestamp >= since]

        return alerts

    def get_active_alerts(self, boundary_name: Optional[str] = None) -> List[Alert]:
        """
        Get currently active (unresolved) alerts.

        Args:
            boundary_name: Optional boundary name to filter by

        Returns:
            List of active alerts
        """
        if boundary_name:
            return self._active_alerts.get(boundary_name, [])

        # Return all active alerts
        all_active = []
        for alerts in self._active_alerts.values():
            all_active.extend(alerts)
        return all_active

    def clear_active_alerts(self, boundary_name: str) -> None:
        """
        Clear active alerts for a boundary (when it recovers).

        Args:
            boundary_name: Name of the boundary
        """
        if boundary_name in self._active_alerts:
            del self._active_alerts[boundary_name]

    def suppress_alerts(self, boundary_name: str, duration: Optional[timedelta] = None) -> None:
        """
        Suppress alerts for a boundary temporarily.

        Args:
            boundary_name: Name of the boundary
            duration: How long to suppress (uses default if not specified)
        """
        duration = duration or self._suppression_duration
        self._suppressed_until[boundary_name] = datetime.now() + duration

    def unsuppress_alerts(self, boundary_name: str) -> None:
        """
        Remove alert suppression for a boundary.

        Args:
            boundary_name: Name of the boundary
        """
        if boundary_name in self._suppressed_until:
            del self._suppressed_until[boundary_name]

    def get_health_trend(
        self,
        boundary_name: str,
        duration: Optional[timedelta] = None,
    ) -> Dict[str, Any]:
        """
        Analyze health trend for a boundary.

        Args:
            boundary_name: Name of the boundary
            duration: Time period to analyze (all history if not specified)

        Returns:
            Dictionary with trend analysis
        """
        if boundary_name not in self._health_history:
            return {
                "boundary_name": boundary_name,
                "trend": "unknown",
                "data_points": 0,
            }

        history = self._health_history[boundary_name]

        # Filter by duration if specified
        if duration:
            cutoff = datetime.now() - duration
            history = [(ts, h) for ts, h in history if ts >= cutoff]

        if len(history) < 2:
            return {
                "boundary_name": boundary_name,
                "trend": "insufficient_data",
                "data_points": len(history),
            }

        # Calculate trend
        health_values = [h for _, h in history]
        first_half = health_values[:len(health_values)//2]
        second_half = health_values[len(health_values)//2:]

        avg_first = sum(first_half) / len(first_half)
        avg_second = sum(second_half) / len(second_half)

        trend = "stable"
        if avg_second > avg_first + 0.1:
            trend = "improving"
        elif avg_second < avg_first - 0.1:
            trend = "degrading"

        return {
            "boundary_name": boundary_name,
            "trend": trend,
            "data_points": len(history),
            "current_health": health_values[-1],
            "average_health": sum(health_values) / len(health_values),
            "min_health": min(health_values),
            "max_health": max(health_values),
            "health_change": avg_second - avg_first,
        }

    def get_system_status(self) -> Dict[str, Any]:
        """
        Get comprehensive system status.

        Returns:
            Dictionary with system-wide monitoring status
        """
        all_boundaries = self.registry.get_boundary_names()

        status_counts = {
            "healthy": 0,
            "degraded": 0,
            "critical": 0,
        }

        for name in all_boundaries:
            boundary = self.registry.get_boundary(name)
            if not boundary:
                continue

            if boundary.health >= 0.5:
                status_counts["healthy"] += 1
            elif boundary.health >= 0.3:
                status_counts["degraded"] += 1
            else:
                status_counts["critical"] += 1

        return {
            "system_health": self.registry.get_system_health(),
            "total_boundaries": len(all_boundaries),
            "boundary_status": status_counts,
            "active_alerts": len(self.get_active_alerts()),
            "total_alerts": len(self._alert_history),
            "checks_performed": self._check_count,
            "last_check": self._last_check_time.isoformat() if self._last_check_time else None,
        }

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get detailed monitoring statistics.

        Returns:
            Dictionary with monitoring statistics
        """
        alert_counts_by_level = defaultdict(int)
        for alert in self._alert_history:
            alert_counts_by_level[alert.level.value] += 1

        alert_counts_by_boundary = defaultdict(int)
        for alert in self._alert_history:
            alert_counts_by_boundary[alert.boundary_name] += 1

        return {
            **self.get_system_status(),
            "alerts_by_level": dict(alert_counts_by_level),
            "alerts_by_boundary": dict(alert_counts_by_boundary),
            "suppressed_boundaries": len(self._suppressed_until),
            "registered_handlers": len(self._alert_handlers),
        }

    def _check_boundary_health(self, boundary: ErrorBoundary) -> Optional[Alert]:
        """
        Check a single boundary's health and generate alert if needed.

        Args:
            boundary: The boundary to check

        Returns:
            Alert if health is below threshold, None otherwise
        """
        health = boundary.health

        # Determine alert level based on health
        alert_level = None
        if health < self.alert_thresholds[AlertLevel.EMERGENCY]:
            alert_level = AlertLevel.EMERGENCY
        elif health < self.alert_thresholds[AlertLevel.CRITICAL]:
            alert_level = AlertLevel.CRITICAL
        elif health < self.alert_thresholds[AlertLevel.WARNING]:
            alert_level = AlertLevel.WARNING

        if not alert_level:
            # Health is good, clear any active alerts
            self.clear_active_alerts(boundary.name)
            return None

        # Create alert
        message = self._generate_alert_message(boundary, alert_level)

        alert = Alert(
            timestamp=datetime.now(),
            level=alert_level,
            boundary_name=boundary.name,
            message=message,
            health=health,
            context={
                "success_rate": boundary.success_rate,
                "total_validations": boundary._total_validations,
                "recent_errors": len(boundary.get_recent_errors(5)),
                "is_degraded": boundary.is_degraded,
                "is_critical": boundary.is_critical,
            }
        )

        return alert

    def _generate_alert_message(self, boundary: ErrorBoundary, level: AlertLevel) -> str:
        """Generate a descriptive alert message."""
        messages = {
            AlertLevel.WARNING: f"Boundary '{boundary.name}' health degraded to {boundary.health:.1%}",
            AlertLevel.CRITICAL: f"Boundary '{boundary.name}' in critical state: {boundary.health:.1%} health",
            AlertLevel.EMERGENCY: f"EMERGENCY: Boundary '{boundary.name}' near failure: {boundary.health:.1%} health",
        }

        base_message = messages.get(level, f"Alert for boundary '{boundary.name}'")

        # Add context
        if boundary.success_rate < 0.5:
            base_message += f" (success rate: {boundary.success_rate:.1%})"

        recent_errors = boundary.get_recent_errors(3)
        if recent_errors:
            base_message += f" - {len(recent_errors)} recent errors"

        return base_message

    def _record_alert(self, alert: Alert) -> None:
        """Record an alert in history and active alerts."""
        self._alert_history.append(alert)

        # Trim history if too large
        if len(self._alert_history) > self.max_alert_history:
            self._alert_history = self._alert_history[-self.max_alert_history:]

        # Add to active alerts
        self._active_alerts[alert.boundary_name].append(alert)

    def _notify_handlers(self, alert: Alert) -> None:
        """Notify all registered alert handlers."""
        for handler in self._alert_handlers:
            try:
                handler(alert)
            except Exception as e:
                # Don't let handler errors break monitoring
                print(f"Error in alert handler: {e}")

    def _is_suppressed(self, boundary_name: str) -> bool:
        """Check if alerts are currently suppressed for a boundary."""
        if boundary_name not in self._suppressed_until:
            return False

        if datetime.now() >= self._suppressed_until[boundary_name]:
            # Suppression expired
            del self._suppressed_until[boundary_name]
            return False

        return True

    def __repr__(self) -> str:
        """String representation of the monitor."""
        return (
            f"BoundaryMonitor("
            f"boundaries={len(self.registry.get_boundary_names())}, "
            f"active_alerts={len(self.get_active_alerts())}, "
            f"checks={self._check_count})"
        )
