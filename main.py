#File created by Wesley Qu

#I solemnly swear to create concise and informative comments

""" Input
    Process
    Output

    GOALS: Escape the dungeons
    RULES: No going back
    FEEDBACK: Red screen when you take damage
    FREEDOM: Move around and buy tools
"""

#import modules
import pygame as pg

#import from py files
from settings import *
from sprites import *

from utils import *

from os import path
import json

from random import randint


class Game:
    def __init__(self):
        pg.init()
        pg.mixer.init()

        self.screen = pg.display.set_mode((WIDTH, HEIGHT))

        self.running = True
        self.playing = True

        self.clock = pg.time.Clock() #initializing clock

        self.coins = 0 #current score on this run
        self.highscore = 0 #all time high score

        self.player_upgrades = {"More Speed": 0, #upgrades that player has
                                "More Hearts": 0,
                                "More Damage": 0}
        
        self.upgrades = {"More Speed": 3, #upgrade prices
                        "More Hearts": 8,
                        "More Damage": 17}
        
        self.last_player_hearts = 5
        self.curr_room = "room1" #current room in dict

        self.shop_open = False
        print("game instance created")

    def load_data(self, map):
        self.game_dir = path.dirname(__file__) #tell program the the current dir is the dir to use
        self.image_dir = path.join(self.game_dir, "images")
        self.sound_dir = path.join(self.game_dir, "sounds")
        self.map = Map(path.join(self.game_dir, map))
        self.game_save_file = path.join(self.game_dir,"highscore.txt")
        self.pickup_coin_sound = pg.mixer.Sound(path.join(self.sound_dir, "coin_pickup.wav"))
        self.sword_attack_sound = pg.mixer.Sound(path.join(self.sound_dir, "sword_attack.wav"))

        try: #creating highscore.txt if it does not exist
            with open(self.game_save_file, 'x', encoding="utf-8") as file:
                file.write("Hello, World!")
            print("File created successfully.")
        except FileExistsError:
            print("File already exists. No action taken.")

        #open file and try to set self.highscore unless highscore is 0
        with open(self.game_save_file, 'r') as f:
            try:
                self.highscore = int(f.read()) 
                print('high score set')
            except:
                self.highscore = 0
                print("high score is zero")


    def new(self, level):
        self.load_data(level) #load data from txt file map
        self.all_sprites = pg.sprite.Group() #groups for different sprites
        self.all_mobs = pg.sprite.Group()
        self.all_walls = pg.sprite.Group()
        self.all_coins = pg.sprite.Group()
        self.all_tiles = pg.sprite.Group()
        self.all_projectiles = pg.sprite.Group()
        self.all_weapons = pg.sprite.Group()
        self.all_hearts = pg.sprite.Group()

        self.playing = True

        #draws the screen based on .txt file

        #pg.mixer.music.load(path.join(self.sound_dir, "background_music.wav"))
        #pg.mixer.music.play(loops = -1)

    def generate_map(self, mob_req, coins_req, rock_req, big_rock_req): #randomly places tiles in empty spaces
        preset = self.map.data
        curr_mobs = 0
        curr_coins = 0
        curr_rocks = 0
        curr_big_rocks = 0

        while curr_mobs != mob_req: #randomly places mobs until mob_req is reached
            col = randint(2, 30)
            row = randint(2, 22)

            print(preset[row][col])

            if preset[row][col] == ".":
                curr_row = preset[row]
                new_row = curr_row[:col] + "M" + curr_row[col + 1:]
                preset[row] = new_row
                curr_mobs += 1

        while curr_coins != coins_req:
            col = randint(2, 30)
            row = randint(2, 22)

            if preset[row][col] == ".":
                curr_row = preset[row]
                new_row = curr_row[:col] + "C" + curr_row[col + 1:]
                preset[row] = new_row
                curr_coins += 1

        while curr_rocks != rock_req:
            col = randint(2, 30)
            row = randint(2, 22)

            if preset[row][col] == ".":
                curr_row = preset[row]
                new_row = curr_row[:col] + "1" + curr_row[col + 1:]
                preset[row] = new_row
                curr_rocks += 1

        while curr_big_rocks != big_rock_req:
            col = randint(2, 30)
            row = randint(2, 22)

            if preset[row][col] == "." and preset[row + 1][col] == "." and preset[row][col + 1] == "." and preset[row + 1][col + 1] == ".":
                curr_row = preset[row]
                second_row = preset[row + 1]
                new_row = curr_row[:col] + "11" + curr_row[col + 2:]
                new_second_row = second_row[:col] + "11" + second_row[col + 2:]
                preset[row] = new_row
                preset[row + 1] = new_second_row
                curr_big_rocks += 1

        #draws the screen based on the tilemap
        boss_coords = None
        mob_coords = []
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == "1": 
                    Wall(self, col, row) 
                elif tile == "P":
                    player_coords = (col, row)
                elif tile == "M":
                    mob_coords.append((col, row))
                elif tile == "C":
                    self.coin = Coin(self, col, row)
                elif tile == "I":
                    self.ice = FloorTile(self, col, row, ICE_BLUE)
                    self.ice.variant = "ice"
                elif tile == "m":
                    self.mud = FloorTile(self, col, row, BROWN)
                    self.mud.variant = "mud"
                elif tile == "G":
                    self.gate = Gate(self, col, row)
                elif tile == "S":
                    self.shopkeeper = Shopkeeper(self, col, row)
                elif tile == "B":
                    boss_coords = (col, row)

        for el in mob_coords:
            self.mob = Mob(self, el[0], el[1])

        if boss_coords is not None:
            self.boss = Boss(self, boss_coords[0], boss_coords[1])

        self.player = Player(self, player_coords[0], player_coords[1])
        self.shop = Shop(self, 7, 5)
        self.damage_overlay = DamageOverlay(self)

        g.draw_player_hearts()
                

    def run(self): #game loop
        while self.running and self.playing:
            self.dt = self.clock.tick(FPS) / 1000 
            self.events() #gets player input
            self.update() #updates the game
            self.draw() #draws sprites

    def events(self): #process events
        for event in pg.event.get():
            if event.type == pg.QUIT:
                with open(path.join(self.game_dir, self.game_save_file), 'w') as f:
                    if self.coins > self.highscore:
                        f.write(str(self.coins))
                    else:
                        f.write(str(self.highscore))
                if self.playing:
                    self.playing = False
                self.running = False

            if event.type == pg.KEYDOWN:
                if event.key == pg.K_RIGHT:
                    if 2 > self.shop.curr_selected >= 0:
                        self.shop.curr_selected += 1
                elif event.key == pg.K_LEFT:
                    if 0 < self.shop.curr_selected <= 2:
                        self.shop.curr_selected -= 1
                elif event.key == pg.K_e:
                    player_tile = self.player.get_tile(self.player)
                    if self.map.data[player_tile[1]][player_tile[0]] == "S":
                        self.shop_open = not self.shop_open

    def update(self): #handles processing of changes based on input
        self.all_sprites.update()

    def draw_text(self, text, size, color, x, y, surface = ""): #writes text anywhere on the screen
        if not surface:
            surface = self.screen

        font_name = pg.font.match_font("arial")
        font = pg.font.Font(font_name, size) #instanantiate Font class

        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()

        text_rect.midtop = (x, y)
        surface.blit(text_surface, text_rect)

    def draw_player_hearts(self):
        for el in self.all_hearts:
            el.kill()

        for i in range(self.player.hearts):
            self.heart = PlayerHeart(self, (i + 1) + i, 1)

        self.last_player_hearts = self.player.hearts

    def draw(self):
        self.screen.fill(GRAY)
        self.all_sprites.draw(self.screen)
        if self.last_player_hearts != self.player.hearts:
            self.draw_player_hearts()

        self.draw_text(f"FPS: {str(floor(1/self.dt))}", 24, WHITE, WIDTH / 2, HEIGHT / 2)
        self.draw_text(f"Coins: {self.coins}", 24, WHITE, WIDTH / 2, HEIGHT / 9)
        self.draw_text(f"High Score: {self.highscore}", 24, WHITE, WIDTH / 2, HEIGHT / 12)
        self.draw_text(f"{self.curr_room}, {str(list(ROOM_PROGRESSION.keys()).index(self.curr_room) + 1)}/10", 24, WHITE, WIDTH - 100, HEIGHT / 12)
        pg.display.flip()

    #taken from mr cozort's repo
    def show_start_screen(self): 
        self.screen.fill(BLACK)
        self.draw_text("WASD to move", 48, WHITE, WIDTH/2, HEIGHT/7)
        self.draw_text("J to attack", 48, WHITE, WIDTH/2, HEIGHT/5)
        self.draw_text("LSHIFT to dash", 48, WHITE, WIDTH/2, HEIGHT/4)
        self.draw_text("E on yellow tiles to close/open shop", 48, WHITE, WIDTH/2, HEIGHT/3.5)
        self.draw_text("Arrow keys to navigate shop UI", 48, WHITE, WIDTH/2, HEIGHT/3)

        pg.display.flip()
        self.wait_for_key()

    def show_death_screen(self):
        self.screen.fill(BLACK)

        self.draw_text("GAME OVER", 100, RED, WIDTH / 2, HEIGHT / 2)
        self.draw_text("Press any key to restart", 75, WHITE, WIDTH / 2, HEIGHT * 3 / 4)

        pg.display.flip()
        self.wait_for_key()

        self.restart_at_save()

    def show_win_screen(self):
        self.screen.fill(BLACK)

        self.draw_text("YOU WON", 100, GOLD, WIDTH / 2, HEIGHT / 2)
        self.draw_text("Press any key to restart the game", 75, WHITE, WIDTH / 2, HEIGHT * 3 / 4)
        self.curr_room = "room1"

        pg.display.flip()
        self.wait_for_key()

        self.load_room("room1")
        self.player.hearts = 5
        

    def wait_for_key(self):
        pg.event.wait()
        waiting = True

        while waiting:
            self.clock.tick(FPS)
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    waiting = False
                    self.quit()

                if event.type == pg.KEYUP:
                    waiting = False

    def restart_at_save(self): #move back until find a save room
        room_names = list(ROOM_PROGRESSION.keys())
        i = room_names.index(self.curr_room)

        while i >= 0:
            room = room_names[i]

            if room.startswith("s"): #save_rooms are the only ones that start with s
                self.curr_room = room
                self.load_room(self.curr_room)
                return

            i -= 1

        self.curr_room = "room1"    

        self.load_room(self.curr_room)

    def load_room(self, room): #takes room template and map generation info from dict and generates the room
        if not self.all_mobs:
            self.new(ROOM_PROGRESSION[room][0])
            gen_settings = ROOM_PROGRESSION[room][1]
            if not gen_settings: #if blank tuple (used for save/shop rooms)
                self.generate_map(0, 0, 0, 0) 
            else:
                self.generate_map(gen_settings[0], gen_settings[1], gen_settings[2], gen_settings[3])
            self.curr_room = room


    def next_room(self): #moves the curr_room forward one in dictionary
        curr_room = self.curr_room
        if curr_room != "boss_room":
            curr_index = list(ROOM_PROGRESSION.keys()).index(curr_room)
            next_room = list(ROOM_PROGRESSION.keys())[curr_index + 1]

            self.load_room(next_room)

        else:
            self.show_win_screen()
            self.player_upgrades = {"More Speed": 0,
                            "More Hearts": 0,
                            "More Damage": 0}

    def quit(self):
        self.running = False
        self.playing = False
        pg.quit()


if __name__ == "__main__":
    g = Game()

g.show_start_screen()

while True:
    g.new(ROOM_PROGRESSION[g.curr_room][0])
    gen_settings = ROOM_PROGRESSION[g.curr_room][1]
    g.generate_map(gen_settings[0], gen_settings[1], gen_settings[2], gen_settings[3])

    g.run()
    g.show_death_screen()