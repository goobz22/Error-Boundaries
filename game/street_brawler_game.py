"""
Street Brawler Legends - Side-scrolling Beat 'Em Up
Urban street fighting game with combos, enemies, and boss battles
"""

import pygame
import random
from typing import List, Tuple, Optional
from enum import Enum
from game.utils.combo_system import ComboTracker, AttackType, ComboSequence
from game.utils.enemy_ai import EnemyAI, BossAI, AIState
from game.utils.special_moves import SpecialMoveManager, SpecialMoveType
from engine.subsystems.rendering.particle_system import ParticleSystem


# Colors - Urban gritty theme
ASPHALT = (40, 40, 45)
DARK_GRAY = (30, 30, 35)
BLOOD_RED = (180, 20, 20)
NEON_BLUE = (0, 200, 255)
NEON_PINK = (255, 20, 147)
DIRTY_YELLOW = (200, 180, 50)
GRAFFITI_GREEN = (50, 200, 100)
WHITE = (255, 255, 255)
ORANGE = (255, 140, 0)


class EntityType(Enum):
    PLAYER = "player"
    THUG = "thug"
    BOSS = "boss"


class Fighter:
    """Base fighter class"""

    def __init__(self, x: float, y: float, entity_type: EntityType):
        self.x = x
        self.y = y
        self.ground_y = y  # Ground level
        self.vx = 0.0
        self.vy = 0.0
        self.entity_type = entity_type
        self.facing_right = True

        # Stats
        self.max_health = 100
        self.health = 100
        self.damage_multiplier = 1.0

        # State
        self.is_jumping = False
        self.is_attacking = False
        self.is_stunned = False
        self.attack_timer = 0.0
        self.stun_timer = 0.0
        self.knockback_vx = 0.0

        # Animation
        self.anim_frame = 0.0
        self.attack_type = None

        # Dimensions
        self.width = 40
        self.height = 60

    def update(self, dt: float):
        """Update fighter physics and state"""
        # Update timers
        if self.attack_timer > 0:
            self.attack_timer -= dt
            if self.attack_timer <= 0:
                self.is_attacking = False
                self.attack_type = None

        if self.stun_timer > 0:
            self.stun_timer -= dt
            if self.stun_timer <= 0:
                self.is_stunned = False

        # Apply gravity
        if self.y < self.ground_y:
            self.vy += 980.0 * dt  # Gravity
            self.is_jumping = True
        else:
            self.y = self.ground_y
            self.vy = 0.0
            self.is_jumping = False

        # Apply knockback decay
        if abs(self.knockback_vx) > 0:
            self.knockback_vx *= 0.9
            if abs(self.knockback_vx) < 1:
                self.knockback_vx = 0

        # Update position
        total_vx = self.vx + self.knockback_vx
        self.x += total_vx * dt
        self.y += self.vy * dt

        # Clamp to screen bounds (with some margin)
        self.x = max(50, min(750, self.x))

        # Animation
        self.anim_frame += dt * 10.0

    def take_damage(self, damage: int, knockback: float, attacker_facing_right: bool):
        """Take damage and apply knockback"""
        self.health -= damage
        self.stun_timer = 0.2
        self.is_stunned = True

        # Apply knockback in direction of attack
        if attacker_facing_right:
            self.knockback_vx = knockback
        else:
            self.knockback_vx = -knockback

    def is_alive(self) -> bool:
        return self.health > 0


class Player(Fighter):
    """Player character"""

    def __init__(self, x: float, y: float):
        super().__init__(x, y, EntityType.PLAYER)
        self.max_health = 150
        self.health = 150
        self.combo_tracker = ComboTracker()
        self.special_moves = SpecialMoveManager(max_energy=100)
        self.score = 0

    def update(self, dt: float):
        """Update player"""
        super().update(dt)
        self.special_moves.update(dt)

    def punch(self) -> Optional[int]:
        """Execute punch attack"""
        if self.is_attacking or self.is_stunned:
            return None

        self.is_attacking = True
        self.attack_timer = 0.3
        self.attack_type = AttackType.PUNCH

        completed, combo_seq, damage = self.combo_tracker.add_attack(AttackType.PUNCH)

        if completed and combo_seq:
            return combo_seq.final_move_damage
        return damage

    def kick(self) -> Optional[int]:
        """Execute kick attack"""
        if self.is_attacking or self.is_stunned:
            return None

        self.is_attacking = True
        self.attack_timer = 0.35
        self.attack_type = AttackType.KICK

        completed, combo_seq, damage = self.combo_tracker.add_attack(AttackType.KICK)

        if completed and combo_seq:
            return combo_seq.final_move_damage
        return damage

    def jump_attack(self) -> Optional[int]:
        """Execute jump attack"""
        if not self.is_jumping or self.is_attacking or self.is_stunned:
            return None

        self.is_attacking = True
        self.attack_timer = 0.4
        self.attack_type = AttackType.JUMP_ATTACK

        completed, combo_seq, damage = self.combo_tracker.add_attack(AttackType.JUMP_ATTACK)

        if completed and combo_seq:
            return combo_seq.final_move_damage
        return damage

    def use_special(self, move_type: SpecialMoveType) -> bool:
        """Use special move"""
        if self.is_stunned:
            return False

        move = self.special_moves.use_move(move_type)
        if move:
            self.is_attacking = True
            self.attack_timer = move.duration
            self.attack_type = AttackType.SPECIAL
            return True
        return False

    def jump(self):
        """Make player jump"""
        if not self.is_jumping and not self.is_stunned:
            self.vy = -400.0
            self.is_jumping = True


class Enemy(Fighter):
    """Enemy character"""

    def __init__(self, x: float, y: float, is_boss: bool = False):
        super().__init__(x, y, EntityType.BOSS if is_boss else EntityType.THUG)
        self.is_boss = is_boss

        if is_boss:
            self.max_health = 300
            self.health = 300
            self.ai = BossAI()
            self.width = 50
            self.height = 70
            self.score_value = 500
        else:
            self.max_health = 60
            self.health = 60
            self.ai = EnemyAI(aggression=random.uniform(0.4, 0.7))
            self.score_value = 100

    def update(self, dt: float, player: Player):
        """Update enemy AI and state"""
        super().update(dt)

        if not self.is_alive():
            return

        # Run AI
        action, move_x, move_y = self.ai.update(
            dt, self.x, self.y,
            player.x, player.y,
            self.health, self.max_health
        )

        # Execute AI action
        if action == "move":
            self.vx = move_x
            self.facing_right = move_x > 0
        elif action == "punch" or action == "kick":
            if not self.is_attacking:
                self.is_attacking = True
                self.attack_timer = 0.3
                self.attack_type = AttackType.PUNCH if action == "punch" else AttackType.KICK
        elif action == "special_attack" and self.is_boss:
            if not self.is_attacking:
                self.is_attacking = True
                self.attack_timer = 0.6
                self.attack_type = AttackType.SPECIAL
        else:
            self.vx = 0

    def take_damage(self, damage: int, knockback: float, attacker_facing_right: bool):
        """Take damage and notify AI"""
        super().take_damage(damage, knockback, attacker_facing_right)
        self.ai.take_damage(damage, knockback)

        if not self.is_alive():
            self.ai.die()


class StreetBrawlerGame:
    """Main game class"""

    def __init__(self):
        self.player = Player(400, 450)
        self.enemies: List[Enemy] = []
        self.particles = ParticleSystem()

        # Game state
        self.wave = 0
        self.wave_active = False
        self.wave_delay = 0.0
        self.boss_spawned = False
        self.game_over = False
        self.victory = False

        # Start first wave
        self.start_wave()

    def start_wave(self):
        """Start a new enemy wave"""
        self.wave += 1
        self.wave_active = True

        if self.wave <= 3:
            # Regular waves - increasing thugs
            num_enemies = 2 + self.wave
            for i in range(num_enemies):
                spawn_x = 100 if i % 2 == 0 else 700
                enemy = Enemy(spawn_x, 450, is_boss=False)
                self.enemies.append(enemy)

                # Spawn particle effect
                self.particles.create_error_spawn((spawn_x, 450), 20)

        elif self.wave == 4 and not self.boss_spawned:
            # Boss wave
            boss = Enemy(400, 450, is_boss=True)
            self.enemies.append(boss)
            self.boss_spawned = True

            # Boss spawn effect
            self.particles.create_explosion((400, 450), 60, (255, 50, 0, 255))

    def check_attack_collision(self, attacker: Fighter, target: Fighter,
                               attack_range: float, damage: int) -> bool:
        """Check if attack hits target"""
        # Check if in range
        distance = abs(attacker.x - target.x)

        # Check facing direction
        if attacker.facing_right and target.x < attacker.x:
            return False
        if not attacker.facing_right and target.x > attacker.x:
            return False

        # Check vertical alignment (for jump attacks)
        if abs(attacker.y - target.y) > 80:
            return False

        if distance < attack_range:
            # Calculate knockback
            base_knockback = 100.0
            if attacker.attack_type == AttackType.KICK:
                base_knockback = 150.0
            elif attacker.attack_type == AttackType.SPECIAL:
                base_knockback = 200.0

            target.take_damage(damage, base_knockback, attacker.facing_right)

            # Create hit effect
            hit_x = (attacker.x + target.x) / 2
            hit_y = (attacker.y + target.y) / 2 - 20
            self.particles.create_sparks((hit_x, hit_y), 15,
                                        0 if attacker.facing_right else 180, 60)

            return True
        return False

    def update(self, dt: float, keys: dict, mouse_pos: Tuple[int, int]):
        """Update game state"""
        if self.game_over or self.victory:
            return

        # Update player
        self.player.update(dt)

        # Player movement
        move_speed = 200.0
        if keys.get(pygame.K_a):
            self.player.vx = -move_speed
            self.player.facing_right = False
        elif keys.get(pygame.K_d):
            self.player.vx = move_speed
            self.player.facing_right = True
        else:
            self.player.vx = 0

        # Player attacks
        attack_damage = None
        attack_range = 60.0

        if keys.get(pygame.K_j):  # Punch
            attack_damage = self.player.punch()
        elif keys.get(pygame.K_k):  # Kick
            attack_damage = self.player.kick()
            attack_range = 70.0
        elif keys.get(pygame.K_SPACE) and self.player.is_jumping:  # Jump attack
            attack_damage = self.player.jump_attack()
            attack_range = 80.0
        elif keys.get(pygame.K_u):  # Special - Dash Attack
            if self.player.use_special(SpecialMoveType.DASH_ATTACK):
                attack_damage = 25
                attack_range = 150.0
        elif keys.get(pygame.K_i):  # Special - Spin Kick
            if self.player.use_special(SpecialMoveType.SPIN_KICK):
                attack_damage = 30
                attack_range = 80.0

        # Jump
        if keys.get(pygame.K_w):
            self.player.jump()

        # Check player attacks hitting enemies
        if attack_damage and self.player.is_attacking:
            for enemy in self.enemies:
                if enemy.is_alive():
                    if self.check_attack_collision(self.player, enemy, attack_range, attack_damage):
                        if not enemy.is_alive():
                            self.player.score += enemy.score_value
                            # Death explosion
                            self.particles.create_explosion(
                                (enemy.x, enemy.y - 30), 40,
                                (255, 100, 0, 255) if enemy.is_boss else (200, 50, 50, 255)
                            )

        # Update enemies
        for enemy in self.enemies[:]:
            if enemy.is_alive():
                enemy.update(dt, self.player)

                # Check enemy attacks hitting player
                if enemy.is_attacking and enemy.attack_timer > 0.15:
                    enemy_damage = 15 if not enemy.is_boss else 25
                    enemy_range = 60.0 if not enemy.is_boss else 80.0

                    # Check if player is invincible from special move
                    if not self.player.special_moves.is_invincible():
                        self.check_attack_collision(enemy, self.player, enemy_range, enemy_damage)
            else:
                # Remove dead enemies after a delay
                if enemy in self.enemies:
                    self.enemies.remove(enemy)

        # Check wave completion
        if self.wave_active and all(not e.is_alive() for e in self.enemies):
            self.wave_active = False
            self.wave_delay = 2.0  # Delay before next wave

        # Wave delay
        if self.wave_delay > 0:
            self.wave_delay -= dt
            if self.wave_delay <= 0 and not self.boss_spawned:
                self.start_wave()
            elif self.wave_delay <= 0 and self.boss_spawned:
                self.victory = True

        # Update particles
        self.particles.update(dt)

        # Check game over
        if not self.player.is_alive():
            self.game_over = True

    def render(self, screen: pygame.Surface):
        """Render the game"""
        screen_width, screen_height = screen.get_size()

        # Background - urban street
        screen.fill(ASPHALT)

        # Draw street lines
        for i in range(0, screen_width, 100):
            pygame.draw.line(screen, DIRTY_YELLOW, (i, screen_height - 50),
                           (i + 40, screen_height - 50), 3)

        # Draw sidewalk
        pygame.draw.rect(screen, DARK_GRAY, (0, screen_height - 30, screen_width, 30))

        # Draw graffiti decoration
        font_graffiti = pygame.font.Font(None, 48)
        graffiti = font_graffiti.render("STREET LEGENDS", True, GRAFFITI_GREEN)
        graffiti.set_alpha(80)
        screen.blit(graffiti, (50, 50))

        # Render particles
        def render_particle(particle):
            pygame.draw.circle(screen, particle.color[:3],
                             (int(particle.x), int(particle.y)), int(particle.size))
        self.particles.render(render_particle)

        # Draw player
        color = NEON_BLUE
        if self.player.special_moves.is_invincible():
            color = (255, 255, 0) if int(self.player.anim_frame) % 2 == 0 else NEON_BLUE
        elif self.player.is_stunned:
            color = (150, 150, 150)

        pygame.draw.rect(screen, color,
                        (self.player.x - 20, self.player.y - self.player.height,
                         self.player.width, self.player.height))

        # Player facing indicator (fist)
        fist_offset = 25 if self.player.facing_right else -25
        pygame.draw.circle(screen, WHITE,
                          (int(self.player.x + fist_offset), int(self.player.y - 30)), 8)

        # Draw enemies
        for enemy in self.enemies:
            if enemy.is_alive():
                color = BLOOD_RED if not enemy.is_boss else NEON_PINK
                if enemy.is_stunned:
                    color = (100, 100, 100)

                pygame.draw.rect(screen, color,
                                (enemy.x - enemy.width//2, enemy.y - enemy.height,
                                 enemy.width, enemy.height))

                # Enemy facing indicator
                enemy_fist_offset = 30 if enemy.facing_right else -30
                pygame.draw.circle(screen, ORANGE,
                                 (int(enemy.x + enemy_fist_offset), int(enemy.y - 35)), 6)

                # Health bar
                bar_width = enemy.width
                health_ratio = enemy.health / enemy.max_health
                pygame.draw.rect(screen, DARK_GRAY,
                                (enemy.x - bar_width//2, enemy.y - enemy.height - 10,
                                 bar_width, 6))
                pygame.draw.rect(screen, (0, 255, 0),
                                (enemy.x - bar_width//2, enemy.y - enemy.height - 10,
                                 int(bar_width * health_ratio), 6))

        # UI
        font = pygame.font.Font(None, 32)

        # Player health bar
        health_ratio = self.player.health / self.player.max_health
        pygame.draw.rect(screen, DARK_GRAY, (20, 20, 200, 20))
        pygame.draw.rect(screen, BLOOD_RED, (20, 20, int(200 * health_ratio), 20))
        health_text = font.render(f"HP: {self.player.health}/{self.player.max_health}",
                                 True, WHITE)
        screen.blit(health_text, (25, 18))

        # Energy bar
        energy_ratio = self.player.special_moves.get_energy_percent()
        pygame.draw.rect(screen, DARK_GRAY, (20, 50, 200, 15))
        pygame.draw.rect(screen, NEON_BLUE, (20, 50, int(200 * energy_ratio), 15))
        energy_text = font.render("ENERGY", True, WHITE)
        screen.blit(energy_text, (25, 45))

        # Score
        score_text = font.render(f"Score: {self.player.score}", True, DIRTY_YELLOW)
        screen.blit(score_text, (screen_width - 200, 20))

        # Wave info
        wave_text = font.render(f"Wave: {self.wave}", True, WHITE)
        screen.blit(wave_text, (screen_width - 200, 60))

        # Combo counter
        combo_count = self.player.combo_tracker.get_combo_count()
        if combo_count > 1:
            combo_text = font.render(f"COMBO x{combo_count}!", True, ORANGE)
            screen.blit(combo_text, (screen_width // 2 - 80, 100))

        # Controls hint
        hint_font = pygame.font.Font(None, 20)
        controls = [
            "A/D: Move | W: Jump | J: Punch | K: Kick",
            "SPACE (air): Jump Attack | U: Dash | I: Spin Kick"
        ]
        for i, hint in enumerate(controls):
            hint_text = hint_font.render(hint, True, (150, 150, 150))
            screen.blit(hint_text, (screen_width // 2 - 200, screen_height - 60 + i * 20))

        # Game over / victory
        if self.game_over:
            font_large = pygame.font.Font(None, 72)
            text = font_large.render("GAME OVER", True, BLOOD_RED)
            screen.blit(text, (screen_width // 2 - 180, screen_height // 2 - 50))

            font_med = pygame.font.Font(None, 36)
            score = font_med.render(f"Final Score: {self.player.score}", True, WHITE)
            screen.blit(score, (screen_width // 2 - 130, screen_height // 2 + 30))

        elif self.victory:
            font_large = pygame.font.Font(None, 72)
            text = font_large.render("VICTORY!", True, GRAFFITI_GREEN)
            screen.blit(text, (screen_width // 2 - 150, screen_height // 2 - 50))

            font_med = pygame.font.Font(None, 36)
            score = font_med.render(f"Final Score: {self.player.score}", True, WHITE)
            screen.blit(score, (screen_width // 2 - 130, screen_height // 2 + 30))
