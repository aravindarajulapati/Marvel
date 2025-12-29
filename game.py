import pygame
import sys
import random

"""
Infinity Slam: Marvel's Mightiest: BY RAM
A wrestling game featuring Marvel superheroes battling against Thanos.
"""

# Initialize pygame and mixer
pygame.init()
pygame.mixer.init()  # Initialize the mixer for audio

# Game constants
FPS = 60
GRAVITY = 0.8
GROUND_Y = 620  # Adjusted for full-screen mode

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
GOLD = (255, 215, 0)
PURPLE = (128, 0, 128)
LIGHT_BLUE = (173, 216, 230)
ORANGE = (255, 165, 0)
YELLOW = (255, 255, 0)

# Game states
class GameState:
    MENU = 0
    CHARACTER_SELECT = 1
    INTRO = 2
    PLAYING = 3
    PAUSE = 4
    GAME_OVER = 5
    VICTORY = 6
    CREDITS = 7
    GAME_DESCRIPTION = 8

# Full-screen setup
screen_info = pygame.display.Info()
SCREEN_WIDTH = screen_info.current_w
SCREEN_HEIGHT = screen_info.current_h
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("Infinity Slam: Marvel's Mightiest")
clock = pygame.time.Clock()

# Fonts
title_font = pygame.font.SysFont("comicsansms", 72)
menu_font = pygame.font.SysFont("comicsansms", 48)
game_font = pygame.font.SysFont("comicsansms", 36)
small_font = pygame.font.SysFont("comicsansms", 24)

# Load and play background music
try:
    pygame.mixer.music.load("images/background_music.mp3")
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)
except pygame.error:
    print("Warning: Could not load background music.")

# Character Class (unchanged)
class Character:
    def __init__(self, name, health, strength, speed, special_power, image_path):
        self.name = name
        self.max_health = health
        self.health = health
        self.strength = strength
        self.speed = speed
        self.special_power = special_power
        self.x = 0
        self.y = GROUND_Y
        self.vel_x = 0
        self.vel_y = 0
        self.facing_right = True
        self.state = "idle"
        self.special_meter = 0
        self.stunned = False
        self.stun_timer = 0
        self.combo_counter = 0
        self.combo_timer = 0
        self.width = 100
        self.height = 200
        self.attack_hitbox = pygame.Rect(0, 0, 0, 0)
        self.is_attacking = False
        self.attack_timer = 0
        self.attack_cooldown = 0
        self.on_ground = True
        self.jump_count = 0
        self.max_jumps = 2
        self.image = self.load_image(image_path)
        self.current_attack_damage = 0
        self.has_hit = False
        self.attack_type = None

    def load_image(self, path):
        image = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(image, (self.width, self.height))

    def move(self, direction):
        if self.stunned or self.state == "defeat":
            return
        if direction == "left":
            self.vel_x = -self.speed
            self.facing_right = False
            self.state = "walk"
        elif direction == "right":
            self.vel_x = self.speed
            self.facing_right = True
            self.state = "walk"

    def stop_moving(self):
        self.vel_x = 0
        if self.state == "walk":
            self.state = "idle"

    def jump(self):
        if self.stunned or self.state == "defeat":
            return
        if self.jump_count < self.max_jumps:
            self.vel_y = -15
            self.on_ground = False
            self.jump_count += 1

    def attack(self, attack_type):
        if self.stunned or self.is_attacking or self.attack_cooldown > 0 or self.state == "defeat":
            return
        self.is_attacking = True
        self.state = "attack"
        self.has_hit = False
        self.attack_type = attack_type
        attacks = {
            "light_punch": (self.strength * 0.3, 8, 3, 50, 30),
            "medium_punch": (self.strength * 0.5, 12, 5, 70, 40),
            "heavy_punch": (self.strength * 0.8, 18, 8, 90, 50),
            "light_kick": (self.strength * 0.4, 10, 4, 60, 35),
            "medium_kick": (self.strength * 0.6, 15, 6, 80, 45),
            "heavy_kick": (self.strength * 0.9, 20, 10, 100, 55)
        }
        damage, timer, cooldown, hitbox_width, hitbox_height = attacks.get(attack_type, (self.strength * 0.5, 10, 5, 100, 50))
        self.current_attack_damage = damage
        self.attack_timer = timer
        self.attack_cooldown = cooldown
        if self.facing_right:
            self.attack_hitbox = pygame.Rect(self.x + self.width, self.y - self.height + 30, hitbox_width, hitbox_height)
        else:
            self.attack_hitbox = pygame.Rect(self.x - hitbox_width, self.y - self.height + 30, hitbox_width, hitbox_height)

    def special_attack(self):
        if self.stunned or self.special_meter < 100 or self.state == "defeat":
            return
        self.is_attacking = True
        self.state = "special"
        self.has_hit = False
        self.attack_timer = 30
        self.special_meter = 0
        specials = {
            "Iron Man": (2.5, pygame.Rect(self.x + self.width if self.facing_right else self.x - 400, self.y - 50, 400, 100)),
            "Captain America": (2.0, pygame.Rect(self.x + self.width if self.facing_right else self.x - 300, self.y - 75, 300, 150)),
            "Thor": (3.0, pygame.Rect(self.x - 200, self.y - 200, 400, 200)),
            "Hulk": (3.5, pygame.Rect(self.x - 150, self.y - 150, 300, 200)),
            "Black Widow": (1.8, pygame.Rect(self.x + self.width if self.facing_right else self.x - 250, self.y - 75, 250, 150)),
            "Spider-Man": (2.2, pygame.Rect(self.x + self.width if self.facing_right else self.x - 350, self.y - 100, 350, 200)),
            "Thanos": (4.0, pygame.Rect(self.x - 300, self.y - 300, 600, 400))
        }
        multiplier, hitbox = specials.get(self.name, (2.0, pygame.Rect(self.x + self.width if self.facing_right else self.x - 200, self.y - 75, 200, 150)))
        self.attack_hitbox = hitbox
        self.current_attack_damage = self.strength * multiplier

    def take_damage(self, amount, attack_type=None):
        if self.state == "defeat":
            return
        self.health -= amount
        if self.health <= 0:
            self.health = 0
            self.state = "defeat"
        else:
            self.state = "hurt"
            self.stunned = True
            self.stun_timer = 15 if attack_type != "heavy" else 30

    def update(self):
        if self.state == "defeat":
            return
        if not self.on_ground:
            self.vel_y += GRAVITY
        self.x += self.vel_x
        self.y += self.vel_y
        if self.x < 0:
            self.x = 0
        if self.x + self.width > SCREEN_WIDTH:
            self.x = SCREEN_WIDTH - self.width
        if self.y >= GROUND_Y:
            self.y = GROUND_Y
            self.vel_y = 0
            self.on_ground = True
            self.jump_count = 0

        self.hitbox = pygame.Rect(self.x, self.y - self.height, self.width, self.height)

        if self.stunned:
            self.stun_timer -= 1
            if self.stun_timer <= 0:
                self.stunned = False
        if self.is_attacking:
            self.attack_timer -= 1
            if self.attack_timer <= 0:
                self.is_attacking = False
                self.has_hit = False
                self.attack_hitbox = pygame.Rect(0, 0, 0, 0)
                self.attack_type = None
                self.state = "idle"
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        if self.combo_counter > 0:
            self.combo_timer -= 1
            if self.combo_timer <= 0:
                self.combo_counter = 0
        if self.special_meter < 100 and not self.stunned:
            self.special_meter += 0.1

    def draw(self, surface):
        if self.state == "defeat":
            return
        image_to_draw = pygame.transform.flip(self.image, not self.facing_right, False)
        surface.blit(image_to_draw, (self.x, self.y - self.height))
        if self.is_attacking:
            pygame.draw.rect(surface, RED, self.attack_hitbox, 2)
        if self.stunned:
            pygame.draw.ellipse(surface, YELLOW, (self.x, self.y - self.height - 30, self.width, 20))

        health_width = int((self.width * self.health) / self.max_health)
        pygame.draw.rect(surface, RED, (self.x, self.y - self.height - 20, self.width, 10))
        pygame.draw.rect(surface, GREEN, (self.x, self.y - self.height - 20, health_width, 10))

        special_width = int((self.width * self.special_meter) / 100)
        pygame.draw.rect(surface, BLACK, (self.x, self.y - self.height - 35, self.width, 10))
        pygame.draw.rect(surface, GOLD, (self.x, self.y - self.height - 35, special_width, 10))

        name_text = small_font.render(self.name, True, WHITE)
        surface.blit(name_text, (self.x, self.y - self.height - 55))

# Stage Class (unchanged)
class Stage:
    def __init__(self, name, background_image_path):
        self.name = name
        self.background_image = pygame.image.load(background_image_path).convert()
        self.background_image = pygame.transform.scale(self.background_image, (SCREEN_WIDTH, SCREEN_HEIGHT))

    def draw(self, surface):
        surface.blit(self.background_image, (0, 0))
        name_text = game_font.render(self.name, True, WHITE)
        surface.blit(name_text, (20, 20))

# Particle Effect Class (unchanged)
class ParticleEffect:
    def __init__(self, x, y, color, count=10, speed=3):
        self.particles = []
        for _ in range(count):
            particle = {
                "x": x,
                "y": y,
                "vel_x": random.uniform(-speed, speed),
                "vel_y": random.uniform(-speed * 2, -speed / 2),
                "size": random.randint(2, 8),
                "color": color,
                "gravity": 0.3,
                "life": random.randint(20, 40)
            }
            self.particles.append(particle)

    def update(self):
        for particle in self.particles[:]:
            particle["x"] += particle["vel_x"]
            particle["y"] += particle["vel_y"]
            particle["vel_y"] += particle["gravity"]
            particle["life"] -= 1
            if particle["life"] <= 0:
                self.particles.remove(particle)

    def draw(self, surface):
        for particle in self.particles:
            pygame.draw.circle(surface, particle["color"], (int(particle["x"]), int(particle["y"])), particle["size"])

    def is_alive(self):
        return len(self.particles) > 0

# Floating Text Class (unchanged)
class FloatingText:
    def __init__(self, text, x, y, color=WHITE, life=60, vel_y=-1):
        self.text = text
        self.x = x
        self.y = y
        self.color = color
        self.font = small_font
        self.rendered_text = self.font.render(text, True, color)
        self.life = life
        self.vel_y = vel_y

    def update(self):
        self.y += self.vel_y
        self.life -= 1

    def draw(self, surface):
        alpha = int(255 * (self.life / 60))
        temp_surf = pygame.Surface(self.rendered_text.get_size(), pygame.SRCALPHA)
        temp_surf.blit(self.rendered_text, (0, 0))
        temp_surf.set_alpha(alpha)
        surface.blit(temp_surf, (self.x, self.y))

    def is_alive(self):
        return self.life > 0

# Game Class (unchanged except for docstring)
class Game:
    def __init__(self):
        self.state = GameState.MENU
        self.characters = [
            Character("Iron Man", 1000, 80, 7, "Unibeam", "images/iron_man.png"),
            Character("Captain America", 1200, 70, 6, "Shield Throw", "images/captain_america.png"),
            Character("Thor", 1300, 100, 5, "Lightning Strike", "images/thor.png"),
            Character("Hulk", 1500, 120, 4, "Thunderclap", "images/hulk.png"),
            Character("Black Widow", 800, 60, 9, "Widow's Bite", "images/black_widow.png"),
            Character("Spider-Man", 900, 65, 10, "Web Sling", "images/spider_man.png"),
            Character("Thanos", 2000, 150, 4, "Infinity Gauntlet", "images/thanos.png")
        ]
        self.player_character = None
        self.cpu_character = None
        self.current_stage = Stage("Avengers Tower", "images/avengers_tower.png")
        self.menu_options = ["Start Game", "How to Play", "Credits", "Quit"]
        self.selected_option = 0
        self.character_select_index = 0
        self.round_timer = 99
        self.round_timer_frames = FPS * self.round_timer
        self.particle_effects = []
        self.floating_texts = []
        self.screen_shake = 0

    def draw_menu(self):
        screen.fill(BLACK)
        title_text = title_font.render("Infinity Slam: Marvel's Mightiest", True, WHITE)
        screen.blit(title_text, (SCREEN_WIDTH//2 - title_text.get_width()//2, 100))
        for i, option in enumerate(self.menu_options):
            color = GOLD if i == self.selected_option else WHITE
            option_text = menu_font.render(option, True, color)
            screen.blit(option_text, (SCREEN_WIDTH//2 - option_text.get_width()//2, 300 + i * 60))

    def handle_menu_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_option = (self.selected_option - 1) % len(self.menu_options)
            elif event.key == pygame.K_DOWN:
                self.selected_option = (self.selected_option + 1) % len(self.menu_options)
            elif event.key == pygame.K_RETURN:
                if self.menu_options[self.selected_option] == "Start Game":
                    self.state = GameState.CHARACTER_SELECT
                elif self.menu_options[self.selected_option] == "How to Play":
                    self.state = GameState.GAME_DESCRIPTION
                elif self.menu_options[self.selected_option] == "Credits":
                    self.state = GameState.CREDITS
                elif self.menu_options[self.selected_option] == "Quit":
                    pygame.quit()
                    sys.exit()

    def draw_character_select(self):
        screen.fill(BLACK)
        title_text = title_font.render("Select Your Hero", True, WHITE)
        screen.blit(title_text, (SCREEN_WIDTH//2 - title_text.get_width()//2, 50))
        for i, char in enumerate(self.characters[:-1]):
            color = GOLD if i == self.character_select_index else WHITE
            char_text = menu_font.render(char.name, True, color)
            screen.blit(char_text, (SCREEN_WIDTH//2 - char_text.get_width()//2, 200 + i * 60))

    def handle_character_select_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.character_select_index = (self.character_select_index - 1) % (len(self.characters) - 1)
            elif event.key == pygame.K_DOWN:
                self.character_select_index = (self.character_select_index + 1) % (len(self.characters) - 1)
            elif event.key == pygame.K_RETURN:
                self.player_character = self.characters[self.character_select_index]
                self.cpu_character = self.characters[-1]  # Thanos
                self.player_character.x = 200
                self.cpu_character.x = SCREEN_WIDTH - 300
                self.cpu_character.facing_right = False
                self.state = GameState.INTRO

    def draw_intro(self):
        self.current_stage.draw(screen)
        intro_text = title_font.render("Emergency!", True, RED)
        screen.blit(intro_text, (SCREEN_WIDTH//2 - intro_text.get_width()//2, SCREEN_HEIGHT//2 - 100))
        message_text = game_font.render("Thanos is attacking the city!", True, WHITE)
        screen.blit(message_text, (SCREEN_WIDTH//2 - message_text.get_width()//2, SCREEN_HEIGHT//2))
        assemble_text = game_font.render("Avengers assemble!", True, WHITE)
        screen.blit(assemble_text, (SCREEN_WIDTH//2 - assemble_text.get_width()//2, SCREEN_HEIGHT//2 + 50))
        instruction_text = small_font.render("Press any key to continue", True, WHITE)
        screen.blit(instruction_text, (SCREEN_WIDTH//2 - instruction_text.get_width()//2, SCREEN_HEIGHT//2 + 100))

    def draw_game_description(self):
        screen.fill(BLACK)
        description_title = title_font.render("How to Play", True, WHITE)
        screen.blit(description_title, (SCREEN_WIDTH//2 - description_title.get_width()//2, 100))
        description_text = [
            "Objective: Defeat Thanos to save the city!",
            "",
            "Controls:",
            "- Left/Right Arrow: Move your hero",
            "- Up Arrow: Jump (double jump available)",
            "- A: Light Punch",
            "- S: Medium Punch",
            "- D: Heavy Punch",
            "- Z: Light Kick",
            "- X: Medium Kick",
            "- C: Heavy Kick",
            "- P: Pause the game",
            "",
            "Press Enter or Esc to return to the menu",
            "",
            "Developed by RAM"
        ]
        y_offset = 200
        for line in description_text:
            text_surface = game_font.render(line, True, WHITE)
            screen.blit(text_surface, (SCREEN_WIDTH//2 - text_surface.get_width()//2, y_offset))
            y_offset += 40

    def update_game(self):
        self.player_character.update()
        self.cpu_character.update()

        if self.player_character.is_attacking and not self.player_character.has_hit and self.player_character.attack_hitbox.colliderect(self.cpu_character.hitbox):
            attack_type = self.player_character.attack_type.split('_')[0] if self.player_character.attack_type else "light"
            self.cpu_character.take_damage(self.player_character.current_attack_damage, attack_type)
            self.player_character.has_hit = True
            self.player_character.special_meter = min(self.player_character.special_meter + 10, 100)
            self.player_character.combo_counter += 1
            self.player_character.combo_timer = 60
            particle_color = RED if attack_type == "light" else ORANGE if attack_type == "medium" else YELLOW
            self.particle_effects.append(ParticleEffect(self.cpu_character.x + self.cpu_character.width/2, self.cpu_character.y - self.cpu_character.height/2, particle_color))
            self.floating_texts.append(FloatingText(f"{self.player_character.combo_counter} Hit Combo!", self.cpu_character.x, self.cpu_character.y - self.cpu_character.height))
            if attack_type == "heavy" or self.player_character.state == "special":
                self.screen_shake = 10

        if self.cpu_character.is_attacking and not self.cpu_character.has_hit and self.cpu_character.attack_hitbox.colliderect(self.player_character.hitbox):
            attack_type = self.cpu_character.attack_type.split('_')[0] if self.cpu_character.attack_type else "light"
            self.player_character.take_damage(self.cpu_character.current_attack_damage, attack_type)
            self.cpu_character.has_hit = True
            self.cpu_character.special_meter = min(self.cpu_character.special_meter + 10, 100)
            particle_color = RED if attack_type == "light" else ORANGE if attack_type == "medium" else YELLOW
            self.particle_effects.append(ParticleEffect(self.player_character.x + self.player_character.width/2, self.player_character.y - self.player_character.height/2, particle_color))
            if attack_type == "heavy" or self.cpu_character.state == "special":
                self.screen_shake = 10

        if abs(self.player_character.x - self.cpu_character.x) < 150:
            if random.random() < 0.02:
                self.cpu_character.attack(random.choice(["light_punch", "medium_punch", "heavy_punch", "light_kick", "medium_kick", "heavy_kick"]))
            elif self.cpu_character.special_meter >= 100 and random.random() < 0.01:
                self.cpu_character.special_attack()
        else:
            if self.player_character.x < self.cpu_character.x:
                self.cpu_character.move("left")
            else:
                self.cpu_character.move("right")

        for effect in self.particle_effects[:]:
            effect.update()
            if not effect.is_alive():
                self.particle_effects.remove(effect)
        for text in self.floating_texts[:]:
            text.update()
            if not text.is_alive():
                self.floating_texts.remove(text)
        if self.screen_shake > 0:
            self.screen_shake -= 1

        self.round_timer_frames -= 1
        if self.round_timer_frames <= 0:
            self.round_timer = 0
            self.state = GameState.GAME_OVER if self.player_character.health < self.cpu_character.health else GameState.VICTORY
        else:
            self.round_timer = self.round_timer_frames // FPS

        if self.player_character.health <= 0:
            self.state = GameState.GAME_OVER
        elif self.cpu_character.health <= 0:
            self.state = GameState.VICTORY

    def draw_game(self):
        offset_x = random.randint(-5, 5) if self.screen_shake > 0 else 0
        offset_y = random.randint(-5, 5) if self.screen_shake > 0 else 0
        self.current_stage.draw(screen)
        self.player_character.draw(screen)
        self.cpu_character.draw(screen)
        for effect in self.particle_effects:
            effect.draw(screen)
        for text in self.floating_texts:
            text.draw(screen)
        timer_text = game_font.render(f"Time: {self.round_timer}", True, WHITE)
        screen.blit(timer_text, (SCREEN_WIDTH//2 - timer_text.get_width()//2, 20))

    def draw_pause(self):
        self.draw_game()
        pause_text = title_font.render("Paused", True, WHITE)
        screen.blit(pause_text, (SCREEN_WIDTH//2 - pause_text.get_width()//2, SCREEN_HEIGHT//2 - 50))

    def draw_game_over(self):
        screen.fill(BLACK)
        game_over_text = title_font.render("Avenger was defeated! Need Help", True, RED)
        screen.blit(game_over_text, (SCREEN_WIDTH//2 - game_over_text.get_width()//2, SCREEN_HEIGHT//2 - 50))
        instruction_text = menu_font.render("Press Enter to return to menu", True, WHITE)
        screen.blit(instruction_text, (SCREEN_WIDTH//2 - instruction_text.get_width()//2, SCREEN_HEIGHT//2 + 50))
        quit_text = small_font.render("or Esc to quit", True, WHITE)
        screen.blit(quit_text, (SCREEN_WIDTH//2 - quit_text.get_width()//2, SCREEN_HEIGHT//2 + 100))

    def draw_victory(self):
        screen.fill(BLACK)
        victory_text = title_font.render("Hurrah Victory! Thanos was defeated", True, GOLD)
        screen.blit(victory_text, (SCREEN_WIDTH//2 - victory_text.get_width()//2, SCREEN_HEIGHT//2 - 50))
        instruction_text = menu_font.render("Press Enter to return to menu", True, WHITE)
        screen.blit(instruction_text, (SCREEN_WIDTH//2 - instruction_text.get_width()//2, SCREEN_HEIGHT//2 + 50))
        quit_text = small_font.render("or Esc to quit", True, WHITE)
        screen.blit(quit_text, (SCREEN_WIDTH//2 - quit_text.get_width()//2, SCREEN_HEIGHT//2 + 100))

    def draw_credits(self):
        screen.fill(BLACK)
        credits_text = title_font.render("Credits", True, WHITE)
        screen.blit(credits_text, (SCREEN_WIDTH//2 - credits_text.get_width()//2, 100))
        created_by = menu_font.render("Developed by Rajulapati Aravinda Manikanta(RAM)", True, WHITE)
        screen.blit(created_by, (SCREEN_WIDTH//2 - created_by.get_width()//2, 300))
        instruction_text = menu_font.render("Press Enter to return to menu", True, WHITE)
        screen.blit(instruction_text, (SCREEN_WIDTH//2 - instruction_text.get_width()//2, 400))
        quit_text = small_font.render("or Esc to quit", True, WHITE)
        screen.blit(quit_text, (SCREEN_WIDTH//2 - quit_text.get_width()//2, 450))

# Main Game Loop
game = Game()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif game.state == GameState.MENU:
                game.handle_menu_input(event)
            elif game.state == GameState.CHARACTER_SELECT:
                game.handle_character_select_input(event)
            elif game.state == GameState.INTRO:
                game.state = GameState.PLAYING
            elif game.state == GameState.PLAYING:
                if event.key == pygame.K_UP:
                    game.player_character.jump()
                elif event.key == pygame.K_a:
                    game.player_character.attack("light_punch")
                elif event.key == pygame.K_s:
                    game.player_character.attack("medium_punch")
                elif event.key == pygame.K_d:
                    game.player_character.attack("heavy_punch")
                elif event.key == pygame.K_z:
                    game.player_character.attack("light_kick")
                elif event.key == pygame.K_x:
                    game.player_character.attack("medium_kick")
                elif event.key == pygame.K_c:
                    game.player_character.attack("heavy_kick")
                elif event.key == pygame.K_p:
                    game.state = GameState.PAUSE
            elif game.state == GameState.PAUSE:
                if event.key == pygame.K_p:
                    game.state = GameState.PLAYING
            elif game.state in [GameState.GAME_OVER, GameState.VICTORY, GameState.CREDITS, GameState.GAME_DESCRIPTION]:
                if event.key == pygame.K_RETURN or event.key == pygame.K_ESCAPE:
                    game.state = GameState.MENU

    if game.state == GameState.PLAYING:
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            game.player_character.move("left")
        elif keys[pygame.K_RIGHT]:
            game.player_character.move("right")
        else:
            game.player_character.stop_moving()
        game.update_game()

    if game.state == GameState.MENU:
        game.draw_menu()
    elif game.state == GameState.CHARACTER_SELECT:
        game.draw_character_select()
    elif game.state == GameState.INTRO:
        game.draw_intro()
    elif game.state == GameState.PLAYING:
        game.draw_game()
    elif game.state == GameState.PAUSE:
        game.draw_pause()
    elif game.state == GameState.GAME_OVER:
        game.draw_game_over()
    elif game.state == GameState.VICTORY:
        game.draw_victory()
    elif game.state == GameState.CREDITS:
        game.draw_credits()
    elif game.state == GameState.GAME_DESCRIPTION:
        game.draw_game_description()

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()