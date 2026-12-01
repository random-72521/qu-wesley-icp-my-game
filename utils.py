import pygame as pg
from settings import *
from math import floor

class Map:
    def __init__(self, filename):
        self.data = []

        with open(filename, "rt") as f:
            for line in f:
                self.data.append(line.strip())

            self.tilewidth = len(self.data[0])
            self.tileheight = len(self.data)

            self.width = self.tilewidth * TILESIZE
            self.height = self.tileheight * TILESIZE


class SpriteSheet: 
    def __init__(self, filename):
        self.spritesheet = pg.image.load(filename).convert()

    def get_image(self, x, y, width, height):
        image = pg.Surface((width, height))
        image.blit(self.spritesheet, (0,0), (x,y, width, height))
        
        new_image = pg.transform.scale(image, (width, height))
        image = new_image

        return image

class Cooldown():
    def __init__(self):
        self.current_time = 0
        self.event_time = 0
        self.delta = 0

    def ticking(self):
        self.current_time = floor(pg.time.get_ticks() / 1000)
        self.delta = self.current_time - self.event_time

    def timer(self):
        self.current_time = floor(pg.time.get_ticks() / 1000)

class Generate():
    def __init__(self, preset, mob_req, coins_req):
        self.preset = preset
        self.mob_req = mob_req
        self.coins_req = coins_req

        self.curr_mobs = 0
        self.curr_coins = 0

    def spawn_mobs(self):
        while self.curr_mobs != self.mob_req:
            col = randint(2, 30)
            row = randint(2, 22)

        print(col, row)

    def spawn_coins(self):
        while self.curr_coins != self.mob_coins:
            col = randint(2, 30)
            row = randint(2, 22)

            if self.preset[row, col] in ["1", "M", "P", "C"]:
                continue


        print(col, row)

        