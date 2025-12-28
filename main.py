import os
import sys

import pygame

from game import Game
from menu import Menu
from slider import Slider
from settings import *

os.environ["SDL_VIDEO_WINDOW_POS"] = "%d,%d" % (100, 32)
pygame.init()
pygame.display.set_caption(WINDOW_NAME)

if FULLSCREEN_MODE:
    SCREEN = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
else:
    SCREEN = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

main_clock = pygame.time.Clock()


fps_font = pygame.font.SysFont("coopbl", 22)


pygame.mixer.music.load("assets/sounds/funk.mp3")
pygame.mixer.music.set_volume(MUSIC_VOLUME)
pygame.mixer.music.play(-1)

state = "menu"


game = Game(SCREEN, None)
menu = Menu(SCREEN, game, None)
volume_slider = Slider(SCREEN)
game.menu = menu
menu.volume_slider = volume_slider


def user_events():
    global state
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if volume_slider.handle_event(event):
            new_volume = volume_slider.value
            pygame.mixer.music.set_volume(new_volume)

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if state == "game":
                    game.paused = (
                        not game.paused
                    )  # Toggle pause state instead of returning to menu

        if state == "menu":
            menu.handle_event(event)


def update():
    global state

    if state == "menu":
        if menu.update() == "game":
            game.reset()
            state = "game"
    elif state == "game":
        if game.update() == "menu":
            state = "menu"
    main_clock.tick(FPS)


while True:
    user_events()
    update()

    if DRAW_FPS:
        fps_label = fps_font.render(
            f"FPS: {int(main_clock.get_fps())}", 1, (255, 200, 20)
        )
        SCREEN.blit(fps_label, (5, 70))

    pygame.display.flip()
