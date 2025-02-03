import sys
import json

import pygame
import requests

from auth import Auth
from slider import Slider
import ui
from background import Background
from settings import *
from version import VERSION


class Menu:
    def __init__(self, surface, game, volume_slider: Slider):
        self.window_width, self.window_height = pygame.display.get_window_size()
        self.surface = surface
        self.game = game
        self.volume_slider = volume_slider
        self.background = Background((self.window_width, self.window_height))
        self.click_sound = pygame.mixer.Sound(f"assets/sounds/slap.wav")
        self.reset_input()
        self.input_rect = pygame.Rect(self.window_width // 2 - 300, 180, 600, 50)
        self.border_color = COLORS["buttons"]["default"]
        self.show_leaderboard = False
        self.leaderboard_requested = False
        self.leaderboard_data = []
        self.show_credits = False
        self.show_settings = False
        self.show_register = False
        self.username = ""
        self.password = ""
        self.username_active = False
        self.password_active = False
        self.username_rect = pygame.Rect(self.window_width // 2 - 300, 200, 600, 50)
        self.password_rect = pygame.Rect(self.window_width // 2 - 300, 300, 600, 50)
        self.auth = Auth()
        self.logged_in_user = ""
        self.check_logged_in_user()

    def reset_input(self):
        self.player_name = ""
        self.input_active = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            # Handle username input box
            if self.username_rect.collidepoint(event.pos):
                self.username_active = True
                self.password_active = False
            # Handle password input box
            elif self.password_rect.collidepoint(event.pos):
                self.password_active = True
                self.username_active = False
            else:
                self.username_active = False
                self.password_active = False

        if event.type == pygame.KEYDOWN:
            if self.username_active:
                if event.key == pygame.K_RETURN:
                    self.username_active = False
                elif event.key == pygame.K_BACKSPACE:
                    self.username = self.username[:-1]
                elif len(self.username) < 15:
                    if event.unicode.isprintable():
                        self.username += event.unicode
            elif self.password_active:
                if event.key == pygame.K_RETURN:
                    self.password_active = False
                elif event.key == pygame.K_BACKSPACE:
                    self.password = self.password[:-1]
                elif len(self.password) < 20:
                    if event.unicode.isprintable():
                        self.password += event.unicode
        
    def update(self):
        self.background.draw(self.surface)

        ui.draw_text(
            self.surface,
            f"version {VERSION}",
            (120, self.window_height - 30),
            (255, 255, 255),
            FONTS["small"],
            "center"
        )

        if self.show_register:
            return self.draw_register_screen()
        elif self.show_leaderboard:
            if not self.leaderboard_requested:
                self.leaderboard_requested = True
                response = requests.get("https://ozgeldi.tech/api/isjo")
                raw = response.json()
                self.leaderboard_data = [
                    f"{index + 1}. {item['player_name']}: {item['score']}"
                    for index, item in enumerate(raw["data"])
                ]
            ui.draw_title_text(self.surface, "Leaderboard", x=self.window_width // 2)
            ui.draw_small_texts(
                self.surface, self.leaderboard_data, x=self.window_width // 2, draw_bg=True
            )
            if ui.back_button(self.surface, 50, 100):
                self.show_leaderboard = False
                return "menu"
        elif self.show_credits:
            ui.draw_title_text(self.surface, "Credits", x=self.window_width // 2)
            ui.draw_small_texts(
                self.surface,
                [
                    "Dastan Ozgeldi",
                    "Alikhan Shikhiyev",
                    "Aizhan Abisheva",
                    "Alikhan Makhan",
                    "Akhan Zhussip",
                ],
                x=self.window_width // 2,
            )
            if ui.back_button(self.surface, 50, 100):
                self.show_credits = False
                return "menu"
        elif self.show_settings:
            self.volume_slider.draw(self.window_width // 2 + 50, 300, 0.5)

            ui.draw_title_text(self.surface, "Settings", x=self.window_width // 2)
            
            global MUSIC_ENABLED, FULLSCREEN_MODE
            
            if ui.toggle_button(
                self.surface,
                self.window_width // 2 + 50,
                250,
                60,
                30,
                MUSIC_ENABLED,
                "Music",
            ):
                MUSIC_ENABLED = not MUSIC_ENABLED
                if MUSIC_ENABLED:
                    pygame.mixer.music.play(-1)
                else:
                    pygame.mixer.music.stop()

            if ui.toggle_button(
                self.surface,
                self.window_width // 2 + 50,
                350,
                60,
                30,
                FULLSCREEN_MODE,
                "Fullscreen",
            ):
                FULLSCREEN_MODE = not FULLSCREEN_MODE
                self.apply_screen_mode()
                
            if ui.back_button(self.surface, 50, 100):
                self.show_settings = False
                return "menu"
        else:
            # Draw main menu
            ui.draw_title_text(
                self.surface,
                GAME_TITLE,
                x=self.window_width // 2,
            )

            base_y = 200
            
            # Show welcome message or register button based on login status
            if self.logged_in_user:
                ui.draw_text(
                    self.surface,
                    f"hi, {self.logged_in_user}",
                    (self.window_width // 2, base_y + 30),
                    COLORS["title"],
                    font=FONTS["medium"],
                    pos_mode="center",
                    shadow=True,
                    shadow_color=(255, 255, 255)
                )
            else:
                if ui.button(
                    self.surface,
                    base_y,
                    "Register",
                    click_sound=self.click_sound,
                    pos_x=self.window_width
                ):
                    self.show_register = True
                    return None

            if ui.button(
                self.surface,
                base_y + BUTTONS_SIZES[1] * 1.25,
                "Start",
                click_sound=self.click_sound if self.logged_in_user.strip() else None,
                pos_x=self.window_width,
                disabled=not self.logged_in_user.strip(),
            ):
                self.game.player_name = self.logged_in_user
                return "game"

            if ui.button(
                self.surface,
                base_y + BUTTONS_SIZES[1] * 2.5,
                "Leaderboard",
                click_sound=self.click_sound,
                pos_x=self.window_width,
            ):
                self.show_leaderboard = True
                return None

            if ui.button(
                self.surface,
                base_y + BUTTONS_SIZES[1] * 3.75,
                "Credits",
                click_sound=self.click_sound,
                pos_x=self.window_width,
            ):
                self.show_credits = True
                return None

            if ui.button(
                self.surface,
                base_y + BUTTONS_SIZES[1] * 5,
                "Settings",
                click_sound=self.click_sound,
                pos_x=self.window_width,
            ):
                self.show_settings = True
                return None

            if ui.button(
                self.surface,
                base_y + BUTTONS_SIZES[1] * 6.25,
                "Quit",
                click_sound=self.click_sound,
                pos_x=self.window_width,
            ):
                pygame.quit()
                sys.exit()


    def apply_screen_mode(self):
        global FULLSCREEN_MODE
        current_w, current_h = pygame.display.get_window_size()

        if FULLSCREEN_MODE:
            # Store current window size before going fullscreen
            self.window_size_before_fullscreen = (current_w, current_h)
            # Get the current display info
            display_info = pygame.display.Info()
            # Set fullscreen at native resolution
            self.surface = pygame.display.set_mode(
                (display_info.current_w, display_info.current_h),
                pygame.FULLSCREEN | pygame.HWSURFACE | pygame.DOUBLEBUF,
            )
        else:
            # Restore previous window size
            size = getattr(
                self, "window_size_before_fullscreen", (SCREEN_WIDTH, SCREEN_HEIGHT)
            )
            self.surface = pygame.display.set_mode(
                size, pygame.HWSURFACE | pygame.DOUBLEBUF
            )

        # Update window dimensions
        self.window_width, self.window_height = pygame.display.get_window_size()

        # Update game references
        if hasattr(self, "game"):
            self.game.surface = self.surface
            self.game.window_size = (self.window_width, self.window_height)

        # Only recreate background if dimensions changed
        if (current_w, current_h) != (self.window_width, self.window_height):
            self.background = Background((self.window_width, self.window_height))
            if hasattr(self, "game"):
                self.game.background = Background(
                    (self.window_width, self.window_height)
                )

    def draw_register_screen(self):
        # Draw title
        ui.draw_title_text(self.surface, "Register", x=self.window_width // 2)

        # Draw back button
        if ui.back_button(self.surface, 50, 100):
            self.show_register = False
            self.username = ""
            self.password = ""
            return "menu"
        
        # Draw username input
        ui.input_field(
            self.surface,
            self.username,
            self.username_rect,
            self.username_active,
            label="Username:"
        )
        
        # Draw password input (show asterisks instead of actual characters)
        ui.input_field(
            self.surface,
            "*" * len(self.password),
            self.password_rect,
            self.password_active,
            label="Password:"
        )
        
        # Draw submit button
        if ui.button(
            self.surface,
            380,
            "Submit",
            click_sound=self.click_sound,
            pos_x=self.window_width,
            disabled=not (self.username.strip() and self.password.strip())
        ):
            success, message = self.auth.register(self.username, self.password)
            if success:
                self.show_register = False
                self.username = ""
                self.password = ""
                self.check_logged_in_user()
                return "menu"
            else:
                print(f"Registration failed: {message}")

    def check_logged_in_user(self):
        """Check if there's a user in accounts.json"""
        try:
            with open(self.auth.accounts_file, 'r') as f:
                accounts = json.load(f)
                if accounts:
                    # Get the first user from accounts
                    self.logged_in_user = list(accounts.keys())[0]
        except (FileNotFoundError, json.JSONDecodeError, IndexError):
            self.logged_in_user = ""
