"""
Particle system for the Error Boundaries game engine.

Provides particle effects for explosions, errors, sparks, and other visual effects.
"""

import math
import random
from typing import Tuple, List, Optional, Callable
from dataclasses import dataclass
from enum import Enum


class ParticleBlendMode(Enum):
    """Particle blend modes."""

    NORMAL = "normal"
    ADDITIVE = "additive"
    MULTIPLY = "multiply"


@dataclass
class Particle:
    """
    A single particle with position, velocity, and visual properties.
    """

    # Position and movement
    x: float
    y: float
    vx: float  # Velocity X
    vy: float  # Velocity Y
    ax: float = 0.0  # Acceleration X
    ay: float = 0.0  # Acceleration Y

    # Visual properties
    size: float = 4.0
    color: Tuple[int, int, int, int] = (255, 255, 255, 255)
    rotation: float = 0.0
    rotation_speed: float = 0.0

    # Lifetime
    lifetime: float = 1.0  # Total lifetime in seconds
    age: float = 0.0  # Current age in seconds

    # Size and color animation
    start_size: float = 4.0
    end_size: float = 0.0
    start_color: Tuple[int, int, int, int] = (255, 255, 255, 255)
    end_color: Tuple[int, int, int, int] = (255, 255, 255, 0)

    # Physics
    damping: float = 1.0  # Velocity damping (0-1, 1 = no damping)
    gravity_scale: float = 0.0

    # Sprite
    sprite_name: Optional[str] = None

    def is_alive(self) -> bool:
        """Check if the particle is still alive."""
        return self.age < self.lifetime

    def update(self, dt: float, gravity: Tuple[float, float] = (0.0, 0.0)) -> None:
        """
        Update particle state.

        Args:
            dt: Delta time in seconds
            gravity: Global gravity vector
        """
        # Age the particle
        self.age += dt

        # Apply gravity
        self.ax = gravity[0] * self.gravity_scale
        self.ay = gravity[1] * self.gravity_scale

        # Update velocity
        self.vx += self.ax * dt
        self.vy += self.ay * dt

        # Apply damping
        self.vx *= self.damping
        self.vy *= self.damping

        # Update position
        self.x += self.vx * dt
        self.y += self.vy * dt

        # Update rotation
        self.rotation += self.rotation_speed * dt

        # Interpolate size and color based on lifetime
        t = min(1.0, self.age / self.lifetime)
        self.size = self.start_size + (self.end_size - self.start_size) * t

        # Interpolate color
        self.color = (
            int(self.start_color[0] + (self.end_color[0] - self.start_color[0]) * t),
            int(self.start_color[1] + (self.end_color[1] - self.start_color[1]) * t),
            int(self.start_color[2] + (self.end_color[2] - self.start_color[2]) * t),
            int(self.start_color[3] + (self.end_color[3] - self.start_color[3]) * t)
        )


class ParticleEmitter:
    """
    Emits particles with configurable properties.
    """

    def __init__(
        self,
        position: Tuple[float, float] = (0.0, 0.0),
        emission_rate: float = 10.0,  # Particles per second
        max_particles: int = 100
    ):
        """
        Initialize the particle emitter.

        Args:
            position: Emitter position
            emission_rate: Particles to emit per second
            max_particles: Maximum number of active particles
        """
        self.position: Tuple[float, float] = position
        self.emission_rate: float = emission_rate
        self.max_particles: int = max_particles
        self.particles: List[Particle] = []
        self.emission_accumulator: float = 0.0
        self.enabled: bool = True
        self.one_shot: bool = False  # If true, emit all particles at once then stop

        # Particle configuration
        self.lifetime_range: Tuple[float, float] = (1.0, 2.0)
        self.speed_range: Tuple[float, float] = (50.0, 150.0)
        self.angle_range: Tuple[float, float] = (0.0, 360.0)  # Emission angle in degrees
        self.size_range: Tuple[float, float] = (2.0, 8.0)
        self.start_color: Tuple[int, int, int, int] = (255, 255, 255, 255)
        self.end_color: Tuple[int, int, int, int] = (255, 255, 255, 0)
        self.gravity_scale: float = 0.0
        self.damping: float = 1.0
        self.rotation_speed_range: Tuple[float, float] = (0.0, 0.0)
        self.sprite_name: Optional[str] = None

    def emit(self, count: int = 1) -> None:
        """
        Emit a specific number of particles.

        Args:
            count: Number of particles to emit
        """
        for _ in range(count):
            if len(self.particles) >= self.max_particles:
                break

            # Random properties
            lifetime = random.uniform(self.lifetime_range[0], self.lifetime_range[1])
            speed = random.uniform(self.speed_range[0], self.speed_range[1])
            angle = math.radians(random.uniform(self.angle_range[0], self.angle_range[1]))
            size = random.uniform(self.size_range[0], self.size_range[1])
            rotation_speed = random.uniform(self.rotation_speed_range[0], self.rotation_speed_range[1])

            # Create particle
            particle = Particle(
                x=self.position[0],
                y=self.position[1],
                vx=math.cos(angle) * speed,
                vy=math.sin(angle) * speed,
                size=size,
                start_size=size,
                end_size=0.0,
                lifetime=lifetime,
                start_color=self.start_color,
                end_color=self.end_color,
                color=self.start_color,
                gravity_scale=self.gravity_scale,
                damping=self.damping,
                rotation_speed=rotation_speed,
                sprite_name=self.sprite_name
            )

            self.particles.append(particle)

    def update(self, dt: float, gravity: Tuple[float, float] = (0.0, 980.0)) -> None:
        """
        Update all particles and handle emission.

        Args:
            dt: Delta time in seconds
            gravity: Global gravity vector
        """
        # Update existing particles
        for particle in self.particles[:]:
            particle.update(dt, gravity)
            if not particle.is_alive():
                self.particles.remove(particle)

        # Emit new particles
        if self.enabled and not self.one_shot:
            self.emission_accumulator += dt * self.emission_rate
            particles_to_emit = int(self.emission_accumulator)
            if particles_to_emit > 0:
                self.emit(particles_to_emit)
                self.emission_accumulator -= particles_to_emit

    def burst(self, count: int) -> None:
        """
        Emit a burst of particles at once.

        Args:
            count: Number of particles to emit
        """
        self.emit(count)

    def clear(self) -> None:
        """Remove all particles."""
        self.particles.clear()

    def get_particle_count(self) -> int:
        """Get the number of active particles."""
        return len(self.particles)


class ParticleSystem:
    """
    Manages multiple particle emitters and provides presets for common effects.
    """

    def __init__(self):
        """Initialize the particle system."""
        self.emitters: List[ParticleEmitter] = []
        self.gravity: Tuple[float, float] = (0.0, 980.0)  # Default downward gravity

    def create_emitter(
        self,
        position: Tuple[float, float] = (0.0, 0.0),
        emission_rate: float = 10.0,
        max_particles: int = 100
    ) -> ParticleEmitter:
        """
        Create a new particle emitter.

        Args:
            position: Emitter position
            emission_rate: Particles per second
            max_particles: Maximum active particles

        Returns:
            The created ParticleEmitter
        """
        emitter = ParticleEmitter(position, emission_rate, max_particles)
        self.emitters.append(emitter)
        return emitter

    def remove_emitter(self, emitter: ParticleEmitter) -> None:
        """
        Remove an emitter from the system.

        Args:
            emitter: Emitter to remove
        """
        if emitter in self.emitters:
            self.emitters.remove(emitter)

    def update(self, dt: float) -> None:
        """
        Update all emitters.

        Args:
            dt: Delta time in seconds
        """
        for emitter in self.emitters[:]:
            emitter.update(dt, self.gravity)

            # Remove one-shot emitters that are done
            if emitter.one_shot and emitter.get_particle_count() == 0:
                self.emitters.remove(emitter)

    def render(self, render_func: Callable[[Particle], None]) -> None:
        """
        Render all particles using the provided render function.

        Args:
            render_func: Function that takes a Particle and renders it
        """
        for emitter in self.emitters:
            for particle in emitter.particles:
                render_func(particle)

    def clear(self) -> None:
        """Remove all emitters and particles."""
        self.emitters.clear()

    def get_total_particle_count(self) -> int:
        """Get total number of active particles across all emitters."""
        return sum(emitter.get_particle_count() for emitter in self.emitters)

    # Preset effects

    def create_explosion(
        self,
        position: Tuple[float, float],
        particle_count: int = 50,
        color: Tuple[int, int, int, int] = (255, 128, 0, 255)
    ) -> ParticleEmitter:
        """
        Create an explosion effect.

        Args:
            position: Explosion center
            particle_count: Number of particles
            color: Particle color

        Returns:
            The explosion emitter
        """
        emitter = self.create_emitter(position, max_particles=particle_count)
        emitter.one_shot = True
        emitter.enabled = False
        emitter.lifetime_range = (0.5, 1.5)
        emitter.speed_range = (100.0, 300.0)
        emitter.angle_range = (0.0, 360.0)
        emitter.size_range = (4.0, 12.0)
        emitter.start_color = color
        emitter.end_color = (color[0] // 2, color[1] // 2, color[2] // 2, 0)
        emitter.gravity_scale = 0.5
        emitter.damping = 0.95
        emitter.burst(particle_count)
        return emitter

    def create_error_spawn(
        self,
        position: Tuple[float, float],
        particle_count: int = 30
    ) -> ParticleEmitter:
        """
        Create an error spawn effect (red particles).

        Args:
            position: Spawn position
            particle_count: Number of particles

        Returns:
            The spawn emitter
        """
        emitter = self.create_emitter(position, max_particles=particle_count)
        emitter.one_shot = True
        emitter.enabled = False
        emitter.lifetime_range = (0.3, 0.8)
        emitter.speed_range = (50.0, 150.0)
        emitter.angle_range = (0.0, 360.0)
        emitter.size_range = (2.0, 6.0)
        emitter.start_color = (255, 50, 50, 255)
        emitter.end_color = (150, 0, 0, 0)
        emitter.gravity_scale = 0.0
        emitter.damping = 0.9
        emitter.burst(particle_count)
        return emitter

    def create_collect_effect(
        self,
        position: Tuple[float, float],
        particle_count: int = 20,
        color: Tuple[int, int, int, int] = (255, 255, 100, 255)
    ) -> ParticleEmitter:
        """
        Create a collection/pickup effect.

        Args:
            position: Collection position
            particle_count: Number of particles
            color: Particle color

        Returns:
            The collection emitter
        """
        emitter = self.create_emitter(position, max_particles=particle_count)
        emitter.one_shot = True
        emitter.enabled = False
        emitter.lifetime_range = (0.5, 1.0)
        emitter.speed_range = (30.0, 80.0)
        emitter.angle_range = (-90.0, -90.0)  # Upward
        emitter.size_range = (3.0, 8.0)
        emitter.start_color = color
        emitter.end_color = (color[0], color[1], color[2], 0)
        emitter.gravity_scale = -0.5  # Negative gravity (upward)
        emitter.damping = 0.95
        emitter.burst(particle_count)
        return emitter

    def create_trail(
        self,
        position: Tuple[float, float],
        emission_rate: float = 30.0,
        color: Tuple[int, int, int, int] = (200, 200, 255, 255)
    ) -> ParticleEmitter:
        """
        Create a continuous trail effect.

        Args:
            position: Trail start position
            emission_rate: Particles per second
            color: Particle color

        Returns:
            The trail emitter
        """
        emitter = self.create_emitter(position, emission_rate, max_particles=100)
        emitter.lifetime_range = (0.2, 0.5)
        emitter.speed_range = (0.0, 20.0)
        emitter.angle_range = (0.0, 360.0)
        emitter.size_range = (2.0, 5.0)
        emitter.start_color = color
        emitter.end_color = (color[0], color[1], color[2], 0)
        emitter.gravity_scale = 0.0
        emitter.damping = 0.98
        return emitter

    def create_sparks(
        self,
        position: Tuple[float, float],
        particle_count: int = 15,
        angle: float = 0.0,
        spread: float = 45.0
    ) -> ParticleEmitter:
        """
        Create a directional spark effect.

        Args:
            position: Spark origin
            particle_count: Number of particles
            angle: Emission angle in degrees
            spread: Angle spread in degrees

        Returns:
            The spark emitter
        """
        emitter = self.create_emitter(position, max_particles=particle_count)
        emitter.one_shot = True
        emitter.enabled = False
        emitter.lifetime_range = (0.2, 0.6)
        emitter.speed_range = (150.0, 300.0)
        emitter.angle_range = (angle - spread / 2, angle + spread / 2)
        emitter.size_range = (1.0, 3.0)
        emitter.start_color = (255, 255, 150, 255)
        emitter.end_color = (255, 100, 0, 0)
        emitter.gravity_scale = 1.0
        emitter.damping = 0.98
        emitter.burst(particle_count)
        return emitter
