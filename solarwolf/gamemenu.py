"Game main menu handler, part of SOLARWOLF."

import math, os
import pygame, pygame.draw
from pygame.locals import *
import game
import gfx, snd, txt
import input
import players
import gamecreds, gamenews, gamestart, gamepref

import gamewin



images = []
boximages = []
yboximages = []
rboximages = []
fame = None

class MenuItem:
    def __init__(self, imgname, handler):
        self.imgname = imgname
        self.handler = handler

    def init(self, pos):
        self.img_on = gfx.load('menu_'+self.imgname+'_on.png')
        self.img_off = gfx.load('menu_'+self.imgname+'_off.png')
        self.rect = self.img_on.get_rect().move(pos)
        self.smallrect = self.img_off.get_rect()
        self.smallrect.center = self.rect.center



menu = [
    MenuItem('start', gamestart.preGameStart),
    MenuItem('news', gamenews.GameNews),
    MenuItem('creds', gamecreds.GameCreds),
    MenuItem('setup', gamepref.GamePref),
    MenuItem('quit', None),
]



def load_game_resources():
    global menu, images, boximages, fame
    images = []
    pos = [20, 380] #[100, 420]
    odd = 0
    for m in menu:
        m.init(pos)
        pos[0] += 150
        odd = (odd+1)%2
        if odd:
            pos[1] += 20
        else:
            pos[1] -= 20
    images.append(gfx.load('menu_on_bgd.png'))
    images[0].set_colorkey(0)
    images.append(gfx.load('logo.png'))
    images.append(gfx.load('ship-big.png'))
    images[1].set_colorkey()
    images[2].set_colorkey()

    global boximages, yboximages, rboximages
    imgs = gfx.load_raw('bigboxes.png')
    origpal = imgs.get_palette()
    boximages = gfx.animstrip(imgs)
    pal = [(g,g,b) for (r,g,b) in origpal]
    imgs.set_palette(pal)
    yboximages = gfx.animstrip(imgs)
    pal = [(g,b,b) for (r,g,b) in origpal]
    imgs.set_palette(pal)
    rboximages = gfx.animstrip(imgs)

    fame = gfx.load('fame.png')

    snd.preload('select_move', 'select_choose')



class GameMenu:
    def __init__(self, prevhandler):
        self.prevhandler = prevhandler
        self.current = 0
        self.glow = 0.0
        self.switchhandler = None
        self.switchclock = 0
        self.startclock = 5
        self.logo = images[1]
        self.logorect = self.logo.get_rect().move(30, 25)
        self.logorectsmall = self.logorect.inflate(-2,-2)
        self.boxtick = 0
        if players.winners:
            self.boximages = rboximages
        else:
            self.boximages = boximages
        self.boxrect = self.boximages[0].get_rect().move(580, 80)
        self.bigship = images[2]
        self.bigshiprect = self.bigship.get_rect().move(450, 250)

        fnt = txt.Font(None, 18)
        self.version = fnt.text((100, 200, 120), 'SolarWolf Version ' + game.version, (10, 580), 'topleft')


    def starting(self):
        snd.playmusic('aster2_sw.xm')

        gfx.dirty(gfx.surface.blit(self.logo, self.logorect))
        gfx.dirty(gfx.surface.blit(self.bigship, self.bigshiprect))

        self.fame = self.renderhall()

    def quit(self):
        self.current = len(menu)-1
        self.workbutton()


    def renderhall(self):
        winners = [w for w in players.winners if w.name]
        if not winners:
            return None

        textfont = txt.Font(None, 24)
        smallfont = txt.Font(None, 16)
        count = min(4, len(players.winners))
        size = count*160, 70
        img = pygame.Surface(size)
        img.fill((30,30,80))
        pygame.draw.rect(img, (50, 50, 100), img.get_rect(), 1)
        img.blit(fame, (8, 3))

        left = 90
        firstone = 1
        for p in winners:
            if not firstone:
                pygame.draw.line(img, (50, 50, 100), (left-80, 20), (left-80, 60), 1)
            img.blit(*textfont.text((240, 240, 240), p.name, (left, 40)))
            if p.cheater:
                img.blit(*smallfont.text((160, 160, 160), 'Cheater', (left, 58)))
            elif p.lives:
                if p.skips:
                    img.blit(*smallfont.text((160, 160, 160), '%d ships, %d skips'%(p.lives,p.skips), (left, 58)))
                else:
                    img.blit(*smallfont.text((160, 160, 160), '%d ships'%p.lives, (left, 58)))
            left += 160
            firstone = 0

        return img, Rect((gfx.rect.width-size[0]-10, 520), size)



    def workbutton(self):
        button = menu[self.current]
        if not button.handler:
            self.switchhandler = self.prevhandler
        else:
            self.switchhandler = button.handler
        self.switchclock = 10


    def clearitem(self, item, dirty=0):
        r = self.background(item.rect)
        if dirty:
            gfx.dirty(r)


    def setalphas(self, alpha, extras=[]):
        imgs = []
        selected = menu[self.current]
        imgs.extend([x.img_off for x in menu if x is not selected])
        imgs.extend(extras)
        if gfx.surface.get_bytesize()==1:
            return
        if alpha < 255:
            for i in imgs:
                i.set_alpha(alpha)
        else:
            for i in imgs:
                i.set_alpha()
                c = i.get_colorkey()
                if c:
                    i.set_colorkey(c, RLEACCEL)


    def drawitem(self, item, lit):
        if not lit:
            gfx.surface.blit(item.img_off, item.smallrect)
        else:
            lite = images[0]
            glowval = (math.sin(self.glow) + 2.5) * 50.0
            if self.switchclock == 2:
                glowval //= 2
            if gfx.surface.get_bytesize()>1:
                lite.set_alpha(glowval)
            gfx.surface.blit(lite, item.rect)
            gfx.surface.blit(item.img_on, item.rect)
        gfx.dirty(item.rect)


    def input(self, i):
        if i.release:
            return
        if self.switchclock:
            return
        if i.translated == input.LEFT:
            self.current = (self.current - 1)%len(menu)
            snd.play('select_move')
        elif i.translated == input.RIGHT:
            self.current = (self.current + 1)%len(menu)
            snd.play('select_move')
        elif i.translated == input.PRESS:
            self.workbutton()
            snd.play('select_choose')
        elif i.translated == input.ABORT:
            snd.play('select_choose')
            self.quit()

    def event(self, e):
        pass


    def run(self):
        self.glow += .35
        self.boxtick = (self.boxtick + 1)%15
        boximg = self.boximages[int(self.boxtick)]

        if self.startclock:
            alpha = (6-self.startclock)*40
            self.setalphas(alpha, [menu[self.current].img_on, boximg])
            self.background(self.boxrect)
        elif self.switchclock:
            alpha = (self.switchclock-1)*20
            self.setalphas(alpha, [boximg])
            self.background(self.boxrect)
            if self.switchclock == 2 and gfx.surface.get_bytesize()>1:
                menu[self.current].img_on.set_alpha(128)

        for m in menu:
            self.clearitem(m)

        gfx.updatestars(self.background, gfx)

        gfx.dirty(gfx.surface.blit(*self.version))
        if self.fame:
            gfx.dirty(gfx.surface.blit(*self.fame))

        if self.startclock == 1 or self.switchclock == 1:
            self.setalphas(255, [menu[self.current].img_on] + self.boximages)

        if self.switchclock != 1:
            r = gfx.surface.blit(boximg, self.boxrect)
            gfx.dirty(r)

            select = menu[self.current]
            for m in [m for m in menu if m is not select]:
                self.drawitem(m, 0)
            self.drawitem(select, 1)

        else:
            for m in menu:
                gfx.dirty(m.rect)
            if self.switchhandler == self.prevhandler:
                game.handler = self.prevhandler
            else:
                game.handler = self.switchhandler(self)
                self.switchclock = 0
                self.switchhandler = None
                self.startclock = 5
            if self.fame:
                gfx.dirty(self.background(self.fame[1]))
            gfx.dirty(self.background(self.version[1]))
            gfx.dirty(gfx.surface.fill((0, 0, 0), self.logorect))
            gfx.dirty(gfx.surface.fill((0, 0, 0), self.bigshiprect))

        if self.startclock:
            self.startclock -= 1
        elif self.switchclock:
            self.switchclock -= 1



    def background(self, area):
        fullr = gfx.surface.fill((0, 0, 0), area)
        if self.switchclock != 1:
            if area.colliderect(self.bigshiprect):
                    r = area.move(-self.bigshiprect.left, -self.bigshiprect.top)
                    return gfx.surface.blit(self.bigship, area, r)
            elif self.switchclock != 1:
                if area.colliderect(self.logorectsmall):
                    r = area.move(-self.logorect.left, -self.logorect.top)
                    return gfx.surface.blit(self.logo, area, r)
        return fullr



class MainMenu:
    """Main menu screen with mouse support"""
    def __init__(self, prevhandler=None):
        self.prevhandler = prevhandler
        self.current = 0
        self.switchclock = 0
        self.startclock = 5
        self.glow = 0.0
        self.boxtick = 0
        self.buttons = []
        self.mouse_pos = (0, 0)
        self.load_resources()
        self.create_buttons()

    def load_resources(self):
        """Load resources for main menu"""
        self.logo = gfx.load('logo.png')
        self.bigship = gfx.load('ship-big.png')
        snd.preload('select_move', 'select_choose', 'explode1')

        # Fonts
        self.font_large = txt.Font('sans', 24, bold=1)
        self.font_medium = txt.Font('sans', 18)
        self.font_small = txt.Font('sans', 14)

    def create_buttons(self):
        """Create main menu buttons"""
        screen_width, screen_height = gfx.surface.get_size()
        button_width = 200
        button_height = 50
        padding = 20
        y_start = screen_height // 2

        # Start Game button
        start_x = (screen_width - button_width) // 2
        start_y = y_start
        start_img_off = gfx.create_rect((button_width, button_height), (40, 80, 40))
        start_img_on = gfx.create_rect((button_width, button_height), (60, 120, 60))
        start_text = self.font_medium.text((255, 240, 200), "Start Game", (button_width/2, button_height/2))[0]
        start_img_off.blit(start_text, (button_width/2 - start_text.get_width()/2, button_height/2 - start_text.get_height()/2))
        start_img_on.blit(start_text, (button_width/2 - start_text.get_width()/2, button_height/2 - start_text.get_height()/2))
        self.buttons.append({
            'text': 'Start Game',
            'rect': Rect(start_x, start_y, button_width, button_height),
            'img_off': start_img_off,
            'img_on': start_img_on,
            'handler': gameplay.GamePlay
        })

        # Help button
        help_y = start_y + button_height + padding
        help_img_off = gfx.create_rect((button_width, button_height), (40, 80, 40))
        help_img_on = gfx.create_rect((button_width, button_height), (60, 120, 60))
        help_text = self.font_medium.text((255, 240, 200), "Help", (button_width/2, button_height/2))[0]
        help_img_off.blit(help_text, (button_width/2 - help_text.get_width()/2, button_height/2 - help_text.get_height()/2))
        help_img_on.blit(help_text, (button_width/2 - help_text.get_width()/2, button_height/2 - help_text.get_height()/2))
        self.buttons.append({
            'text': 'Help',
            'rect': Rect(start_x, help_y, button_width, button_height),
            'img_off': help_img_off,
            'img_on': help_img_on,
            'handler': None  # Will be handled separately
        })

        # Exit button
        exit_y = help_y + button_height + padding
        exit_img_off = gfx.create_rect((button_width, button_height), (40, 80, 40))
        exit_img_on = gfx.create_rect((button_width, button_height), (60, 120, 60))
        exit_text = self.font_medium.text((255, 240, 200), "Exit", (button_width/2, button_height/2))[0]
        exit_img_off.blit(exit_text, (button_width/2 - exit_text.get_width()/2, button_height/2 - exit_text.get_height()/2))
        exit_img_on.blit(exit_text, (button_width/2 - exit_text.get_width()/2, button_height/2 - exit_text.get_height()/2))
        self.buttons.append({
            'text': 'Exit',
            'rect': Rect(start_x, exit_y, button_width, button_height),
            'img_off': exit_img_off,
            'img_on': exit_img_on,
            'handler': None  # Will be handled separately
        })

        # Version info
        version_text = self.font_small.text((255, 240, 200), game.version, (screen_width - 10, screen_height - 10), 'br')[0]
        version_rect = version_text.get_rect(bottomright=(screen_width - 10, screen_height - 10))
        self.version = (version_text, version_rect)

    def workbutton(self):
        """Handle button click"""
        button = self.buttons[self.current]
        if button['text'] == 'Start Game':
            self.switchhandler = button['handler']
        elif button['text'] == 'Help':
            # Show help screen
            game.handler = GameHelp(self, "player", (gfx.surface.get_width()//2, gfx.surface.get_height()//2))
            return
        elif button['text'] == 'Exit':
            # Exit game
            pygame.quit()
            sys.exit()
        self.switchclock = 10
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
        if self.switchclock:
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
        elif i.translated == input.PRESS:
            self.workbutton()
        elif i.translated == input.ABORT:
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
        """Main menu loop"""
        self.glow += 0.35
        self.boxtick = (self.boxtick + 1) % 15

        if self.startclock:
            alpha = (6 - self.startclock) * 40
            for button in self.buttons:
                if button != self.buttons[self.current]:
                    button['img_off'].set_alpha(alpha)
                    button['img_on'].set_alpha(alpha)

        # Clear all buttons
        for button in self.buttons:
            self.clearitem(button)

        # Draw background elements
        gfx.updatestars(self.background, gfx)
        gfx.surface.blit(self.logo, (gfx.surface.get_width()//2 - self.logo.get_width()//2, 50))
        gfx.surface.blit(*self.version)

        # Draw buttons
        for i, button in enumerate(self.buttons):
            self.drawitem(button, i == self.current)

        # Handle menu transitions
        if self.startclock:
            self.startclock -= 1
        elif self.switchclock:
            self.switchclock -= 1
            if self.switchclock == 0:
                if self.switchhandler:
                    game.handler = self.switchhandler(self)

    def background(self, area):
        """Draw background for menu"""
        fullr = gfx.surface.fill((0, 0, 0), area)
        return fullr