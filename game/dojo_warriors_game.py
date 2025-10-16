"""
Dojo Warriors - Martial Arts Action Game
Fight opponents, earn belts, master special moves in a traditional Japanese dojo
"""

import pygame
import random
from typing import List, Tuple, Optional
from enum import Enum
from game.utils.martial_arts import MoveType, MartialArtsMove, MoveDatabase, FighterStats
from game.utils.belt_system import BeltSystem, BeltRank
from game.utils.training_mode import TrainingMode, TrainingType
from engine.subsystems.rendering.particle_system import ParticleSystem


# Colors - Japanese dojo theme (red/white)
DOJO_RED = (200, 30, 30)
DOJO_WHITE = (250, 250, 250)
TATAMI_BEIGE = (235, 220, 180)
DARK_WOOD = (80, 50, 30)
GOLD = (255, 215, 0)
BLACK = (20, 20, 20)
ENERGY_BLUE = (100, 180, 255)
STAMINA_GREEN = (100, 255, 150)
HEALTH_RED = (255, 80, 80)


class GameMode(Enum):
    """Game modes"""
    MENU = "menu"
    TRAINING = "training"
    MATCH = "match"
    TOURNAMENT = "tournament"


class FighterState(Enum):
    """Fighter states"""
    IDLE = "idle"
    ATTACKING = "attacking"
    BLOCKING = "blocking"
    STUNNED = "stunned"
    VICTORY = "victory"
    DEFEATED = "defeated"


class Fighter:
    """Base fighter class"""

    def __init__(self, x: float, y: float, name: str, is_player: bool = False):
        self.x = x
        self.y = y
        self.name = name
        self.is_player = is_player
        self.facing_right = True

        # Stats
        self.stats = FighterStats(max_health=100, max_stamina=100, max_energy=100)

        # State
        self.state = FighterState.IDLE
        self.current_move: Optional[MartialArtsMove] = None
        self.move_timer = 0.0

        # Visual
        self.width = 45
        self.height = 70
        self.anim_frame = 0.0
        self.hit_flash = 0.0

        # Movement
        self.vx = 0.0

    def update(self, dt: float):
        """Update fighter"""
        self.stats.update(dt)

        # Update move timer
        if self.current_move and self.move_timer > 0:
            self.move_timer -= dt
            if self.move_timer <= 0:
                self.current_move = None
                self.state = FighterState.IDLE

        # Update position
        self.x += self.vx * dt
        self.x = max(100, min(700, self.x))

        # Update visuals
        self.anim_frame += dt * 8.0
        if self.hit_flash > 0:
            self.hit_flash -= dt

    def execute_move(self, move_type: MoveType) -> bool:
        """Execute a martial arts move"""
        if self.state in [FighterState.ATTACKING, FighterState.STUNNED, FighterState.BLOCKING]:
            return False

        move = MoveDatabase.get_move(move_type)
        if not move:
            return False

        if not self.stats.use_move(move):
            return False

        self.current_move = move
        self.move_timer = move.animation_duration
        self.state = FighterState.ATTACKING

        return True

    def start_block(self):
        """Start blocking"""
        if self.state == FighterState.IDLE:
            self.state = FighterState.BLOCKING
            self.stats.start_block()

    def end_block(self):
        """End blocking"""
        if self.state == FighterState.BLOCKING:
            self.state = FighterState.IDLE
            self.stats.end_block()

    def take_damage(self, damage: int, knockback: float, attacker_facing_right: bool):
        """Take damage"""
        # Check if blocking
        if self.state == FighterState.BLOCKING:
            damage = damage // 3  # Reduce damage when blocking
            knockback = knockback // 2

        self.stats.take_damage(damage)
        self.hit_flash = 0.3

        # Knockback
        if attacker_facing_right:
            self.x += knockback * 0.5
        else:
            self.x -= knockback * 0.5

        # Check if defeated
        if not self.stats.is_alive():
            self.state = FighterState.DEFEATED

    def is_alive(self) -> bool:
        """Check if alive"""
        return self.stats.is_alive()


class OpponentAI:
    """Simple AI for opponent fighters"""

    def __init__(self, difficulty: float = 0.5):
        self.difficulty = difficulty  # 0.0 to 1.0
        self.action_timer = 0.0
        self.action_delay = 0.5
        self.attack_chance = 0.3 + (difficulty * 0.4)
        self.block_chance = 0.2 + (difficulty * 0.3)
        self.special_chance = 0.1 + (difficulty * 0.2)

    def update(self, dt: float, fighter: Fighter, player: Fighter) -> Optional[MoveType]:
        """Update AI and return move to execute"""
        self.action_timer -= dt

        if self.action_timer > 0:
            return None

        # Reset timer
        self.action_delay = random.uniform(0.3, 0.8) / (1.0 + self.difficulty)
        self.action_timer = self.action_delay

        # Calculate distance
        distance = abs(fighter.x - player.x)

        # Face player
        fighter.facing_right = player.x > fighter.x

        # Decision making
        if distance < 60:
            # Close range - attack or block
            rand = random.random()
            if rand < self.attack_chance:
                # Choose attack based on energy
                if fighter.stats.energy >= 50 and random.random() < self.special_chance:
                    return random.choice([MoveType.DRAGON_STRIKE, MoveType.TIGER_CLAW])
                elif fighter.stats.energy >= 30 and random.random() < 0.5:
                    return random.choice([MoveType.ROUNDHOUSE, MoveType.UPPERCUT, MoveType.SPINNING_KICK])
                else:
                    return random.choice([MoveType.PUNCH, MoveType.KICK])
            elif rand < self.attack_chance + self.block_chance:
                fighter.start_block()
        elif distance < 150:
            # Medium range - approach or attack
            if random.random() < 0.6:
                fighter.vx = 150.0 if fighter.facing_right else -150.0
            else:
                if fighter.stats.energy >= 20:
                    return MoveType.ROUNDHOUSE
        else:
            # Far range - approach
            fighter.vx = 150.0 if fighter.facing_right else -150.0

        return None


class DojoWarriorsGame:
    """Main game class"""

    def __init__(self):
        self.mode = GameMode.MENU
        self.player = Fighter(200, 450, "Player", is_player=True)
        self.opponent: Optional[Fighter] = None
        self.particles = ParticleSystem()
        self.belt_system = BeltSystem()
        self.training_mode = TrainingMode()

        # Match state
        self.match_timer = 90.0  # 90 second rounds
        self.round_number = 1
        self.rounds_won = 0
        self.rounds_lost = 0
        self.match_damage_dealt = 0
        self.match_damage_taken = 0
        self.match_result: Optional[str] = None

        # Tournament
        self.tournament_round = 0
        self.tournament_wins = 0

        # Menu selection
        self.menu_selection = 0

    def start_match(self, difficulty: float = 0.5):
        """Start a new match"""
        self.mode = GameMode.MATCH
        self.player = Fighter(200, 450, "Player", is_player=True)
        self.opponent = Fighter(600, 450, f"Opponent", is_player=False)
        self.opponent.ai = OpponentAI(difficulty)
        self.match_timer = 90.0
        self.round_number = 1
        self.match_damage_dealt = 0
        self.match_damage_taken = 0
        self.match_result = None

    def start_training(self):
        """Start training mode"""
        self.mode = GameMode.TRAINING
        self.player = Fighter(400, 450, "Player", is_player=True)
        self.training_mode.start_exercise(TrainingType.PUNCHING_BAG, 500, 400)

    def start_tournament(self):
        """Start tournament mode"""
        self.mode = GameMode.TOURNAMENT
        self.tournament_round = 1
        self.tournament_wins = 0
        difficulty = 0.3 + (self.tournament_round * 0.15)
        self.start_match(difficulty)

    def check_hit(self, attacker: Fighter, defender: Fighter) -> bool:
        """Check if attack hits"""
        if not attacker.current_move:
            return False

        distance = abs(attacker.x - defender.x)

        # Check facing
        if attacker.facing_right and defender.x < attacker.x:
            return False
        if not attacker.facing_right and defender.x > attacker.x:
            return False

        # Check range
        if distance < attacker.current_move.range:
            # Check if blocked and can be blocked
            if defender.state == FighterState.BLOCKING and not attacker.current_move.breaks_guard:
                # Blocked!
                defender.take_damage(attacker.current_move.damage // 4, 20, attacker.facing_right)
                return True

            # Hit!
            defender.take_damage(attacker.current_move.damage, attacker.current_move.knockback, attacker.facing_right)
            attacker.stats.deal_damage()

            # Track damage
            if attacker.is_player:
                self.match_damage_dealt += attacker.current_move.damage
            else:
                self.match_damage_taken += attacker.current_move.damage

            # Hit particles
            hit_x = (attacker.x + defender.x) / 2
            hit_y = defender.y - defender.height // 2
            self.particles.create_sparks((hit_x, hit_y), 10, 0 if attacker.facing_right else 180, 45)

            return True

        return False

    def update(self, dt: float, keys: dict, mouse_pos: Tuple[int, int]):
        """Update game state"""
        if self.mode == GameMode.MENU:
            self.update_menu(keys)
        elif self.mode == GameMode.TRAINING:
            self.update_training(dt, keys)
        elif self.mode == GameMode.MATCH or self.mode == GameMode.TOURNAMENT:
            self.update_match(dt, keys)

        self.particles.update(dt)

    def update_menu(self, keys: dict):
        """Update menu"""
        if keys.get(pygame.K_DOWN):
            self.menu_selection = (self.menu_selection + 1) % 3
        elif keys.get(pygame.K_UP):
            self.menu_selection = (self.menu_selection - 1) % 3
        elif keys.get(pygame.K_RETURN):
            if self.menu_selection == 0:
                self.start_match(0.5)
            elif self.menu_selection == 1:
                self.start_tournament()
            elif self.menu_selection == 2:
                self.start_training()

    def update_training(self, dt: float, keys: dict):
        """Update training mode"""
        self.player.update(dt)

        # Player movement
        if keys.get(pygame.K_a):
            self.player.vx = -200.0
            self.player.facing_right = False
        elif keys.get(pygame.K_d):
            self.player.vx = 200.0
            self.player.facing_right = True
        else:
            self.player.vx = 0

        # Attacks on training dummy
        if keys.get(pygame.K_j):
            if self.player.execute_move(MoveType.PUNCH):
                if self.training_mode.training_target:
                    complete, score = self.training_mode.training_target.take_hit(10)
                    self.training_mode.total_score += score
        elif keys.get(pygame.K_k):
            if self.player.execute_move(MoveType.KICK):
                if self.training_mode.training_target:
                    complete, score = self.training_mode.training_target.take_hit(15)
                    self.training_mode.total_score += score

        # Update training
        result = self.training_mode.update(dt)
        if result:
            # Training complete
            pass

        # Exit training
        if keys.get(pygame.K_ESCAPE):
            self.mode = GameMode.MENU

    def update_match(self, dt: float, keys: dict):
        """Update match"""
        if self.match_result:
            # Match over
            if keys.get(pygame.K_RETURN):
                if self.mode == GameMode.TOURNAMENT and self.match_result == "victory":
                    self.tournament_round += 1
                    self.tournament_wins += 1
                    if self.tournament_round > 5:
                        # Tournament complete
                        self.mode = GameMode.MENU
                    else:
                        difficulty = 0.3 + (self.tournament_round * 0.15)
                        self.start_match(difficulty)
                else:
                    self.mode = GameMode.MENU
            return

        self.player.update(dt)
        if self.opponent:
            self.opponent.update(dt)

        # Player controls
        if keys.get(pygame.K_a):
            self.player.vx = -200.0
            self.player.facing_right = False
        elif keys.get(pygame.K_d):
            self.player.vx = 200.0
            self.player.facing_right = True
        else:
            self.player.vx = 0

        # Player attacks
        if keys.get(pygame.K_j):
            self.player.execute_move(MoveType.PUNCH)
        elif keys.get(pygame.K_k):
            self.player.execute_move(MoveType.KICK)
        elif keys.get(pygame.K_u):
            if self.belt_system.is_move_unlocked("roundhouse"):
                self.player.execute_move(MoveType.ROUNDHOUSE)
        elif keys.get(pygame.K_i):
            if self.belt_system.is_move_unlocked("uppercut"):
                self.player.execute_move(MoveType.UPPERCUT)
        elif keys.get(pygame.K_o):
            if self.belt_system.is_move_unlocked("spinning_kick"):
                self.player.execute_move(MoveType.SPINNING_KICK)
        elif keys.get(pygame.K_p):
            if self.belt_system.is_move_unlocked("dragon_strike"):
                self.player.execute_move(MoveType.DRAGON_STRIKE)

        # Block
        if keys.get(pygame.K_SPACE):
            self.player.start_block()
        else:
            self.player.end_block()

        # Check hits
        if self.opponent:
            if self.player.current_move and self.player.state == FighterState.ATTACKING:
                self.check_hit(self.player, self.opponent)

            if self.opponent.current_move and self.opponent.state == FighterState.ATTACKING:
                self.check_hit(self.opponent, self.player)

            # Update opponent AI
            if hasattr(self.opponent, 'ai'):
                move = self.opponent.ai.update(dt, self.opponent, self.player)
                if move:
                    self.opponent.execute_move(move)

        # Update match timer
        self.match_timer -= dt

        # Check match end
        if self.match_timer <= 0 or not self.player.is_alive() or (self.opponent and not self.opponent.is_alive()):
            self.end_match()

    def end_match(self):
        """End the match and determine winner"""
        if not self.player.is_alive():
            self.match_result = "defeat"
        elif self.opponent and not self.opponent.is_alive():
            self.match_result = "victory"
            was_perfect = self.match_damage_taken == 0
            self.belt_system.add_match_win(self.match_damage_dealt, was_perfect)
        else:
            # Time up - judge by health
            if self.opponent and self.player.stats.health > self.opponent.stats.health:
                self.match_result = "victory"
                was_perfect = self.match_damage_taken == 0
                self.belt_system.add_match_win(self.match_damage_dealt, was_perfect)
            else:
                self.match_result = "defeat"

    def render(self, screen: pygame.Surface):
        """Render the game"""
        screen_width, screen_height = screen.get_size()

        # Background - dojo
        screen.fill(TATAMI_BEIGE)

        # Draw tatami mat pattern
        for y in range(0, screen_height, 80):
            for x in range(0, screen_width, 120):
                pygame.draw.rect(screen, (225, 210, 170), (x, y, 115, 75), 2)

        # Draw dojo walls
        pygame.draw.rect(screen, DARK_WOOD, (0, 0, screen_width, 40))
        pygame.draw.rect(screen, DARK_WOOD, (0, screen_height - 40, screen_width, 40))

        # Japanese decoration
        font_kanji = pygame.font.Font(None, 64)
        kanji = font_kanji.render("道場", True, DOJO_RED)  # "Dojo" in Japanese
        kanji.set_alpha(150)
        screen.blit(kanji, (screen_width // 2 - 50, 80))

        if self.mode == GameMode.MENU:
            self.render_menu(screen)
        elif self.mode == GameMode.TRAINING:
            self.render_training(screen)
        elif self.mode == GameMode.MATCH or self.mode == GameMode.TOURNAMENT:
            self.render_match(screen)

        # Render particles
        def render_particle(particle):
            pygame.draw.circle(screen, particle.color[:3],
                             (int(particle.x), int(particle.y)), int(particle.size))
        self.particles.render(render_particle)

    def render_menu(self, screen: pygame.Surface):
        """Render menu"""
        screen_width, screen_height = screen.get_size()

        # Title
        font_title = pygame.font.Font(None, 72)
        title = font_title.render("DOJO WARRIORS", True, DOJO_RED)
        screen.blit(title, (screen_width // 2 - 220, 200))

        # Menu options
        font_menu = pygame.font.Font(None, 42)
        options = ["Single Match", "Tournament", "Training"]

        for i, option in enumerate(options):
            color = DOJO_RED if i == self.menu_selection else BLACK
            text = font_menu.render(option, True, color)
            screen.blit(text, (screen_width // 2 - 100, 320 + i * 60))

        # Belt display
        belt_info = self.belt_system.get_current_belt()
        font_belt = pygame.font.Font(None, 28)
        belt_text = font_belt.render(f"Current Rank: {belt_info.display_name}", True, belt_info.color)
        screen.blit(belt_text, (screen_width // 2 - 120, 520))

    def render_training(self, screen: pygame.Surface):
        """Render training mode"""
        self.render_fighter(screen, self.player)

        # Render training target
        if self.training_mode.training_target:
            target = self.training_mode.training_target
            tx = target.x + target.shake_offset
            ty = target.y

            # Draw target
            color = DOJO_RED
            if target.damage_flash > 0:
                color = DOJO_WHITE
            pygame.draw.circle(screen, color, (int(tx), int(ty)), 40)
            pygame.draw.circle(screen, DOJO_WHITE, (int(tx), int(ty)), 30)
            pygame.draw.circle(screen, DOJO_RED, (int(tx), int(ty)), 20)

            # Health bar
            health_ratio = target.health / target.max_health
            pygame.draw.rect(screen, BLACK, (tx - 50, ty - 60, 100, 10))
            pygame.draw.rect(screen, HEALTH_RED, (tx - 50, ty - 60, int(100 * health_ratio), 10))

        # Training UI
        font = pygame.font.Font(None, 28)
        progress, desc = self.training_mode.get_exercise_progress()
        progress_text = font.render(desc, True, BLACK)
        screen.blit(progress_text, (20, 20))

    def render_match(self, screen: pygame.Surface):
        """Render match"""
        screen_width, screen_height = screen.get_size()

        # Render fighters
        self.render_fighter(screen, self.player)
        if self.opponent:
            self.render_fighter(screen, self.opponent)

        # UI
        font = pygame.font.Font(None, 28)

        # Player health/stamina/energy
        self.render_fighter_ui(screen, self.player, 20, 20, True)

        # Opponent health/stamina/energy
        if self.opponent:
            self.render_fighter_ui(screen, self.opponent, screen_width - 220, 20, False)

        # Timer
        timer_text = font.render(f"Time: {int(self.match_timer)}", True, BLACK)
        screen.blit(timer_text, (screen_width // 2 - 50, 20))

        # Belt rank
        belt_info = self.belt_system.get_current_belt()
        belt_text = font.render(belt_info.display_name, True, belt_info.color)
        screen.blit(belt_text, (screen_width // 2 - 60, 50))

        # Match result
        if self.match_result:
            font_large = pygame.font.Font(None, 72)
            if self.match_result == "victory":
                text = font_large.render("VICTORY!", True, GOLD)
                screen.blit(text, (screen_width // 2 - 150, screen_height // 2 - 50))

                # Check for rank up
                new_rank = self.belt_system.check_rank_up()
                if new_rank:
                    rank_up = font.render(f"Rank Up! {self.belt_system.get_current_belt().display_name}", True, GOLD)
                    screen.blit(rank_up, (screen_width // 2 - 100, screen_height // 2 + 20))
            else:
                text = font_large.render("DEFEAT", True, DOJO_RED)
                screen.blit(text, (screen_width // 2 - 120, screen_height // 2 - 50))

    def render_fighter(self, screen: pygame.Surface, fighter: Fighter):
        """Render a fighter"""
        # Body color
        color = DOJO_WHITE if fighter.is_player else DOJO_RED
        if fighter.hit_flash > 0:
            color = (255, 255, 100)

        # Draw body
        pygame.draw.rect(screen, color,
                        (fighter.x - fighter.width // 2, fighter.y - fighter.height,
                         fighter.width, fighter.height))

        # Draw belt
        belt_color = self.belt_system.get_belt_color() if fighter.is_player else BLACK
        pygame.draw.rect(screen, belt_color,
                        (fighter.x - fighter.width // 2, fighter.y - 40,
                         fighter.width, 8))

        # Draw stance indicator
        if fighter.state == FighterState.BLOCKING:
            # Blocking stance
            pygame.draw.circle(screen, ENERGY_BLUE,
                             (int(fighter.x + (20 if fighter.facing_right else -20)),
                              int(fighter.y - 40)), 12)
        elif fighter.current_move:
            # Attacking
            color = GOLD if fighter.current_move.energy_cost > 0 else DOJO_RED
            offset = 30 if fighter.facing_right else -30
            pygame.draw.circle(screen, color,
                             (int(fighter.x + offset), int(fighter.y - 40)), 10)

    def render_fighter_ui(self, screen: pygame.Surface, fighter: Fighter, x: int, y: int, align_left: bool):
        """Render fighter UI bars"""
        bar_width = 200
        bar_height = 15

        # Health
        health_ratio = fighter.stats.health / fighter.stats.max_health
        pygame.draw.rect(screen, BLACK, (x, y, bar_width, bar_height))
        pygame.draw.rect(screen, HEALTH_RED, (x, y, int(bar_width * health_ratio), bar_height))

        # Stamina
        stamina_ratio = fighter.stats.stamina / fighter.stats.max_stamina
        pygame.draw.rect(screen, BLACK, (x, y + 20, bar_width, bar_height))
        pygame.draw.rect(screen, STAMINA_GREEN, (x, y + 20, int(bar_width * stamina_ratio), bar_height))

        # Energy (special meter)
        energy_ratio = fighter.stats.energy / fighter.stats.max_energy
        pygame.draw.rect(screen, BLACK, (x, y + 40, bar_width, bar_height))
        pygame.draw.rect(screen, ENERGY_BLUE, (x, y + 40, int(bar_width * energy_ratio), bar_height))

        # Labels
        font = pygame.font.Font(None, 20)
        hp_text = font.render("HP", True, DOJO_WHITE)
        st_text = font.render("ST", True, DOJO_WHITE)
        en_text = font.render("EN", True, DOJO_WHITE)

        screen.blit(hp_text, (x + 5, y))
        screen.blit(st_text, (x + 5, y + 20))
        screen.blit(en_text, (x + 5, y + 40))
