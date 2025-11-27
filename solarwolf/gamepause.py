"""in game pause menu"""

import math
import pygame
from pygame.locals import *
import game
import gfx, snd, txt
import input
import gamehelp, gamemenu

fonts = []

def load_game_resources():
    fonts.append(txt.Font('sans', 16, italic=1))
    fonts.append(txt.Font('sans', 25, bold=1))
    fonts.append(txt.Font('sans', 20, bold=1))


class MenuItem:
    def __init__(self, text, action):
        self.text = text
        self.action = action
        self.rect = None
        self.selected = False

    def set_selected(self, selected):
        self.selected = selected

    def get_rect(self):
        return self.rect

    def draw(self, surface):
        if self.selected:
            color = (255, 255, 0)
            font = fonts[1]
        else:
            color = (255, 240, 200)
            font = fonts[2]
        text_surface, text_rect = font.text(color, self.text, (0, 0))
        if self.rect is None:
            self.rect = text_rect.copy()
        surface.blit(text_surface, self.rect)
        return self.rect


class GamePause:
    def __init__(self, prevhandler):
        self.prevhandler = prevhandler
        self.menu_items = [
            MenuItem('Resume', self.resume),
            MenuItem('Restart', self.restart),
            MenuItem('Exit to Main Menu', self.exit_to_main_menu),
        ]
        self.current_item = 0
        self.menu_items[self.current_item].set_selected(True)
        self.img = None
        self.rect = None
        self.mouse_pos = None
        
        # Calculate menu position
        self.menu_width = max(item.draw(pygame.Surface((1,1))).width for item in self.menu_items)
        self.menu_height = sum(item.draw(pygame.Surface((1,1))).height for item in self.menu_items) + 20 * (len(self.menu_items) - 1)
        self.menu_x = game.arena.centerx - self.menu_width // 2
        self.menu_y = game.arena.centery - self.menu_height // 2
        
        # Position menu items
        current_y = self.menu_y
        for item in self.menu_items:
            item.draw(pygame.Surface((1,1)))  # Ensure rect is created
            item.rect.centerx = self.menu_x + self.menu_width // 2
            item.rect.top = current_y
            current_y += item.rect.height + 20

    def resume(self):
        self.quit()

    def restart(self):
        # Restart the current level
        from gameplay import GamePlay
        game.handler = GamePlay(self.prevhandler.prevhandler)
        self.quit()

    def exit_to_main_menu(self):
        # Return to main menu
        from gamemenu import GameMenu
        game.handler = GameMenu(self.prevhandler.prevhandler)
        self.quit()

    def quit(self):
        if self.rect:
            r = self.rect.inflate(2, 2)
            r = self.prevhandler.background(r)
            gfx.dirty(r)
        game.handler = self.prevhandler

    def input(self, i):
        if i.release:
            return
        
        if i.translated == input.UP:
            self.current_item = (self.current_item - 1) % len(self.menu_items)
            self.update_selection()
            snd.play('select_move')
        elif i.translated == input.DOWN:
            self.current_item = (self.current_item + 1) % len(self.menu_items)
            self.update_selection()
            snd.play('select_move')
        elif i.translated == input.PRESS:
            self.menu_items[self.current_item].action()
            snd.play('select_choose')

    def event(self, e):
        if e.type == MOUSEMOTION:
            self.mouse_pos = e.pos
            self.update_mouse_selection()
        elif e.type == MOUSEBUTTONDOWN and e.button == 1:
            self.handle_mouse_click(e.pos)

    def update_selection(self):
        for i, item in enumerate(self.menu_items):
            item.set_selected(i == self.current_item)
        self.draw()

    def update_mouse_selection(self):
        if self.mouse_pos is None:
            return
        
        for i, item in enumerate(self.menu_items):
            if item.get_rect().collidepoint(self.mouse_pos):
                if i != self.current_item:
                    self.current_item = i
                    self.update_selection()
                    snd.play('select_move')
                break

    def handle_mouse_click(self, pos):
        for item in self.menu_items:
            if item.get_rect().collidepoint(pos):
                item.action()
                snd.play('select_choose')
                break

    def draw(self):
        # Create a semi-transparent background
        menu_surface = pygame.Surface((self.menu_width + 40, self.menu_height + 40))
        menu_surface.fill((50, 100, 50))
        menu_surface.set_alpha(192)
        
        # Draw menu items
        for item in self.menu_items:
            item.draw(menu_surface)
        
        # Blit to main surface
        self.rect = menu_surface.get_rect()
        self.rect.center = game.arena.center
        gfx.surface.blit(menu_surface, self.rect)
        gfx.dirty(self.rect)

    def run(self):
        if self.img is None:
            self.draw()

    def gotfocus(self):
        pass
    def lostfocus(self):
        pass