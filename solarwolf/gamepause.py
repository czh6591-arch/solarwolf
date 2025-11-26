"""in game help screens"""

import math
import pygame
from pygame.locals import *
import game
import gfx, snd, txt
import input
import gameplay, gamemenu
import gamehelp

fonts = []

def load_game_resources():
    fonts.append(txt.Font('sans', 16, italic=1))
    fonts.append(txt.Font('sans', 25, bold=1))
    fonts.append(txt.Font('sans', 20, bold=1))
    snd.preload('select_move', 'select_choose')


class GamePause:
    def __init__(self, prevhandler):
        self.prevhandler = prevhandler
        self.current = 0
        self.buttons = []
        self.mouse_pos = (0, 0)
        self.create_buttons()
        
        # Pause background music
        if snd.music:
            vol = snd.music.get_volume()
            if vol:
                snd.music.set_volume(vol * 0.6)
        snd.play('select_move')

    def create_buttons(self):
        """Create pause menu buttons"""
        screen_width, screen_height = gfx.surface.get_size()
        button_width = 200
        button_height = 50
        padding = 20
        y_start = screen_height // 2

        # Resume button
        resume_x = (screen_width - button_width) // 2
        resume_y = y_start
        resume_img_off = gfx.create_rect((button_width, button_height), (40, 80, 40))
        resume_img_on = gfx.create_rect((button_width, button_height), (60, 120, 60))
        resume_text = fonts[2].text((255, 240, 200), "Resume", (button_width/2, button_height/2))[0]
        resume_img_off.blit(resume_text, (button_width/2 - resume_text.get_width()/2, button_height/2 - resume_text.get_height()/2))
        resume_img_on.blit(resume_text, (button_width/2 - resume_text.get_width()/2, button_height/2 - resume_text.get_height()/2))
        self.buttons.append({
            'text': 'Resume',
            'rect': Rect(resume_x, resume_y, button_width, button_height),
            'img_off': resume_img_off,
            'img_on': resume_img_on,
            'action': 'resume'
        })

        # Restart button
        restart_y = resume_y + button_height + padding
        restart_img_off = gfx.create_rect((button_width, button_height), (40, 80, 40))
        restart_img_on = gfx.create_rect((button_width, button_height), (60, 120, 60))
        restart_text = fonts[2].text((255, 240, 200), "Restart", (button_width/2, button_height/2))[0]
        restart_img_off.blit(restart_text, (button_width/2 - restart_text.get_width()/2, button_height/2 - restart_text.get_height()/2))
        restart_img_on.blit(restart_text, (button_width/2 - restart_text.get_width()/2, button_height/2 - restart_text.get_height()/2))
        self.buttons.append({
            'text': 'Restart',
            'rect': Rect(resume_x, restart_y, button_width, button_height),
            'img_off': restart_img_off,
            'img_on': restart_img_on,
            'action': 'restart'
        })

        # Exit to Main Menu button
        exit_y = restart_y + button_height + padding
        exit_img_off = gfx.create_rect((button_width, button_height), (40, 80, 40))
        exit_img_on = gfx.create_rect((button_width, button_height), (60, 120, 60))
        exit_text = fonts[2].text((255, 240, 200), "Exit to Main Menu", (button_width/2, button_height/2))[0]
        exit_img_off.blit(exit_text, (button_width/2 - exit_text.get_width()/2, button_height/2 - exit_text.get_height()/2))
        exit_img_on.blit(exit_text, (button_width/2 - exit_text.get_width()/2, button_height/2 - exit_text.get_height()/2))
        self.buttons.append({
            'text': 'Exit to Main Menu',
            'rect': Rect(resume_x, exit_y, button_width, button_height),
            'img_off': exit_img_off,
            'img_on': exit_img_on,
            'action': 'exit'
        })

        # Title
        title_text = fonts[1].text((255, 240, 200), "Paused", (screen_width/2, y_start - 80))[0]
        title_rect = title_text.get_rect(centerx=screen_width/2, y=y_start - 80)
        self.title = (title_text, title_rect)

    def workbutton(self):
        """Handle button click"""
        button = self.buttons[self.current]
        if button['action'] == 'resume':
            self.quit()
        elif button['action'] == 'restart':
            # Restart current level
            self.quit()
            game.handler = gameplay.GamePlay(self.prevhandler.prevhandler)
        elif button['action'] == 'exit':
            # Exit to main menu
            self.quit()
            game.handler = gamemenu.MainMenu()
        snd.play('select_choose')

    def clearitem(self, item, dirty=0):
        """Clear button area"""
        r = self.background(item['rect'])
        if dirty:
            gfx.dirty(r)

    def drawitem(self, item, lit):
        """Draw button with or without highlight"""
        if not lit:
            gfx.surface.blit(item['img_off'], item['rect'])
        else:
            # Add glow effect
            glow = pygame.Surface(item['rect'].size)
            glow.fill((100, 180, 100))
            glow.set_alpha(100)
            gfx.surface.blit(glow, item['rect'])
            gfx.surface.blit(item['img_on'], item['rect'])
        gfx.dirty(item['rect'])

    def input(self, i):
        """Handle input events"""
        if i.release:
            return
        if i.translated == input.LEFT:
            self.current = (self.current - 1) % len(self.buttons)
            snd.play('select_move')
        elif i.translated == input.RIGHT:
            self.current = (self.current + 1) % len(self.buttons)
            snd.play('select_move')
        elif i.translated == input.UP:
            self.current = (self.current - 1) % len(self.buttons)
            snd.play('select_move')
        elif i.translated == input.DOWN:
            self.current = (self.current + 1) % len(self.buttons)
            snd.play('select_move')
        elif i.translated == input.PRESS or i.translated == input.ABORT:
            self.workbutton()

    def event(self, e):
        """Handle mouse events"""
        if e.type == pygame.MOUSEMOTION:
            self.mouse_pos = e.pos
            # Check which button mouse is over
            for i, button in enumerate(self.buttons):
                if button['rect'].collidepoint(e.pos):
                    if self.current != i:
                        self.current = i
                        snd.play('select_move')
                    break
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            # Left mouse button click
            for i, button in enumerate(self.buttons):
                if button['rect'].collidepoint(e.pos):
                    self.current = i
                    self.workbutton()
                    break

    def run(self):
        """Pause menu loop"""
        # Draw semi-transparent background
        alpha_surface = pygame.Surface(gfx.surface.get_size())
        alpha_surface.fill((0, 0, 0))
        alpha_surface.set_alpha(128)
        gfx.surface.blit(alpha_surface, (0, 0))
        gfx.dirty(alpha_surface.get_rect())

        # Clear all buttons
        for button in self.buttons:
            self.clearitem(button)

        # Draw title
        gfx.surface.blit(*self.title)
        gfx.dirty(self.title[1])

        # Draw buttons
        for i, button in enumerate(self.buttons):
            self.drawitem(button, i == self.current)

    def quit(self):
        """Exit pause menu"""
        snd.play('select_move')
        if snd.music:
            snd.tweakmusicvolume()
        game.handler = self.prevhandler

    def background(self, area):
        """Draw background for pause menu"""
        # Keep the game screen visible beneath the pause menu
        return area


class GamePause(gamehelp.GameHelp):
    def __init__(self, prevhandler):
        x = game.arena.centerx - 60
        y = game.arena.centery - 20
        gamehelp.GameHelp.__init__(self, prevhandler, '', (x, y))


    def drawhelp(self, name, pos):
        title = 'Paused'
        text = 'Press Any Key To Continue'

        self.img = fonts[0].textbox((255, 240, 200), text, 200, (50, 100, 50), 50)
        r = self.img.get_rect()
        titleimg, titlepos = fonts[1].text((255, 240, 200), title, (r.width//2, 10))
        self.img.blit(titleimg, titlepos)
        r.topleft = pos
        r = r.clamp(game.arena)
        alphaimg = pygame.Surface(self.img.get_size())
        alphaimg.fill((50, 100, 50))
        alphaimg.set_alpha(192)
        gfx.surface.blit(alphaimg, r)
        self.img.set_colorkey((50, 100, 50))
        self.rect = gfx.surface.blit(self.img, r)
        gfx.dirty(self.rect)