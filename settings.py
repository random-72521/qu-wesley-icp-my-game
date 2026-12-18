import pygame as pg

WIDTH = 1024
HEIGHT = 768
TILESIZE = 32

#---------Colors---------
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (30, 90, 200)
ICE_BLUE = (153, 255, 255)
GREEN = (80, 170, 80)
GOLD = (255, 215, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (85, 85, 85)
BROWN = (94, 37, 0)
RED = (215, 10, 10)


#---------Player Settings---------
PLAYER_HIT_RECT = pg.Rect(0, 0, TILESIZE - 5, TILESIZE - 5)
PLAYER_FRIC = -0.1
PLAYER_ACC = 0.2

PLAYER_DASH_VEL = 15
PLAYER_DASH_COOLDOWN = 500

#---------Mob Settings---------
MOB_SPEED = 150
MOB_HIT_RECT = pg.Rect(0, 0, TILESIZE - 5, TILESIZE - 5)


#---------Game Settings---------
FPS = 120
TILE_COSTS = {".": 1,
              "X": 1,
              "I": 1,
              "P": 1,
              "M": 1,
              "C": 1,
              "G": 1,
              "S": 1,
              "B": 1,
              "m": 5,
              }

ROOM_PROGRESSION = {"room1": ["room_template1.txt", (2, 4, 5, 1)],
                    "room2": ["room_template1.txt", (2, 4, 5, 1)],
                    "room3": ["room_template1.txt", (3, 4, 5, 1)],
                    "room4": ["room_template1.txt", (3, 5, 5, 2)],
                    "save_room1": ["shop_room1.txt", ()],
                    "2_room1": ["room_template2.txt", (4, 5, 6, 2)],
                    "2_room2": ["room_template2.txt", (5, 5, 6, 2)],
                    "2_room3": ["room_template2.txt", (6, 6, 7, 2)],
                    "2_room4": ["room_template2.txt", (6, 7, 7, 3)],
                    "save_room2": ["shop_room1.txt", ()],
                    "3_room1": ["room_template3.txt", (6, 8, 7, 3)],
                    "3_room2": ["room_template3.txt", (7, 9, 7, 3)],
                    "3_room3": ["room_template3.txt", (8, 10, 7, 3)],
                    "3_room4": ["room_template3.txt", (10, 11, 8, 3)],
                    "save_room2": ["shop_room1.txt", ()],
                    "boss_room": ["boss_room.txt", ()]

                    }


