import pygame as pg
from settings import *
from math import floor

class Map:
    def __init__(self, filename):
        self.data = []

        with open (filename, 'rt') as f:
            for line in f:
                self.data.append(line.strip())

        self.tilewidth = len(self.data[0])
        self.tileheight = len(self.data)
        self.width = self.tilewidth * TILESIZE
        self.height = self.tileheight * TILESIZE
        print('map instantiated')

class Spritesheet:
    def __init__(self, filename):
        self.spritesheet = pg.image.load(filename).convert()

    def get_image(self, x, y, width, height):
        image = pg.Surface((width, height))
        image.blit(self.spritesheet, (0,0), (x,y, width, height))
        #when applying pygame transformation: translation, rotation, and scale, we need to pass the newly transformed object into a new variable
        new_image = pg.transform.scale(image, (width, height))
        image = new_image
        return image
        
class Cooldown():
    def __init__(self):
        self.current_time = 0
        self.event_time = 0
        self.delta = 0

    def ticking(self):
        self.current_time = floor((pg.time.get_ticks()) / 1000)
        self.delta = self.current_time - self.event_time
        # print(self.delta, self.current_time - self.event_time)

    def timer(self):
        self.current_time = floor((pg.time.get_ticks()) / 1000)

    def draw_status_bar (surf, x, y, pct):
        if pct < 0:
            pct = 0
        BAR_LENGTH = 100
        BAR_HEIGHT = 20
        fill = (pct / 100) * BAR_LENGTH
        outline_rect = pg.Rect(x, y, BAR_LENGTH, BAR_HEIGHT)
        fill_rect = pg.Rect(x, y, fill, BAR_HEIGHT)
        pg.draw.rect(surf, GREEN, fill_rect)
        pg.draw.rect(surf, WHITE, outline_rect, 2)