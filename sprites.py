import pygame as pg
from pygame.sprite import Sprite #Sprite is a base class we can inherit basic attributes and methods from
from settings import *
from utils import *
from os import path

from random import randint

import heapq #priority queue (element with highest priority is first)

vec = pg.math.Vector2 #initializing vector

global weapons
weapons = {"hero_sword": {"type": "sword", "cooldown": 350, "damage": 50, "duration": 100},
           "starter_sword": {"type": "sword", "cooldown": 350, "damage": 10, "duration": 100}
           }


def collide_hit_rect(one, two): #returns bool if one is colliding with two
    return one.hit_rect.colliderect(two.rect)

def collide_with_walls(sprite, group, dir):
    if dir == "x": #horizontal collision
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            if hits[0].rect.centerx > sprite.hit_rect.centerx: 
                sprite.pos.x = hits[0].rect.left - sprite.hit_rect.width / 2

            if hits[0].rect.centerx < sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.right + sprite.hit_rect.width / 2

            sprite.vel.x = 0
            sprite.hit_rect.centerx = sprite.pos.x

    if dir == "y": #vertical collision
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            if hits[0].rect.centery > sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.top - sprite.hit_rect.width / 2

            if hits[0].rect.centery < sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.bottom + sprite.hit_rect.width / 2

            sprite.vel.y = 0
            sprite.hit_rect.centery = sprite.pos.y


class Player(Sprite): #create player class inheriting Sprite with basic attributes and methods
    def __init__(self, game, x, y):
        self.groups = game.all_sprites

        Sprite.__init__(self, self.groups)

        self.game = game

        self.spritesheet = SpriteSheet(path.join(self.game.image_dir, "bob_walk_anim1.png")) #provides raster (pixel) images

        self.up_sprite = SpriteSheet(path.join(self.game.image_dir, "facing_up.png")) 
        self.right_sprite = SpriteSheet(path.join(self.game.image_dir, "facing_right.png")) 
        self.left_sprite = SpriteSheet(path.join(self.game.image_dir, "facing_left.png")) 
        self.down_sprite = SpriteSheet(path.join(self.game.image_dir, "facing_down.png")) 

        self.image = self.right_sprite.get_image(0, 0, TILESIZE, TILESIZE)
        #self.image.set_colorkey(BLACK) #makes all black color on the image transparent

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        self.x = x * TILESIZE
        self.y = y * TILESIZE

        self.vx, self.vy = 0, 0

        self.vel = vec(0, 0)
        self.acc = vec(0, 0)
        self.pos = vec(x, y) * TILESIZE

        self.hit_rect = PLAYER_HIT_RECT

        #states for the player
        self.dashing = False
        self.moving = False
        self.attacking = False

        self.last_dash = pg.time.get_ticks()
        self.last_attack = pg.time.get_ticks()
        self.last_hit = pg.time.get_ticks()
        
        self.last_update = 0
        self.current_frame = 0

        self.cofric = PLAYER_FRIC #coefficient of friction for the player, default is decided by PLAYER_FRIC in settings

        self.load_images()

        self.last_face = "left"

        self.hearts = 5 + self.game.player_upgrades["More Hearts"] * 2 #+2 hearts for every "More Hearts" upgrade

        self.weapon = Weapon(self.game, self, "starter_sword", weapons["starter_sword"])

        print("player instance created")

    def get_keys(self): #gets player input
        keys = pg.key.get_pressed()
        #keybinds, wasd
        if keys[pg.K_w]: 
            self.acc.y = -(PLAYER_ACC + 0.03 * self.game.player_upgrades["More Speed"]) #higher acceleration for "More Speed" upgrades
            self.last_face = "up"
        if keys[pg.K_a]:
            self.acc.x = -(PLAYER_ACC + 0.03 * self.game.player_upgrades["More Speed"])
            self.last_face = "left"
        if keys[pg.K_s]:
            self.acc.y = (PLAYER_ACC + 0.03 * self.game.player_upgrades["More Speed"])
            self.last_face = "down"
        if keys[pg.K_d]:
            self.acc.x = (PLAYER_ACC + 0.03 * self.game.player_upgrades["More Speed"])
            self.last_face = "right"
        if keys[pg.K_j]:
            if self.weapon.type == "pewpew":
                self.shoot(self.last_face)
            elif self.weapon.type == "sword":
                self.weapon.slash()
        if keys[pg.K_LSHIFT]:
            self.dash()

    def dash(self): 
        now = pg.time.get_ticks()
        if now - self.last_dash >= PLAYER_DASH_COOLDOWN: #checking if last dash was at least [cooldown] seconds ago
            if self.last_face == "right": #increases velocity in one direction
                self.vel += (PLAYER_DASH_VEL, 0)
            elif self.last_face == "up":
                self.vel += (0, -PLAYER_DASH_VEL)
            elif self.last_face == "left":
                self.vel += (-PLAYER_DASH_VEL, 0)
            elif self.last_face == "down":
                self.vel += (0, PLAYER_DASH_VEL)

        self.last_dash = now

    def shoot(self, direction):
        if direction == "up":
            Projectile(self.game, self.hit_rect.centerx, self.rect.centery, TILESIZE/8, TILESIZE/8, 0, -10)
        if direction == "right":
            Projectile(self.game, self.hit_rect.centerx, self.rect.centery, TILESIZE/8, TILESIZE/8, 10, 0)
        if direction == "down":
            Projectile(self.game, self.hit_rect.centerx, self.rect.centery, TILESIZE/8, TILESIZE/8, 0, 10)
        if direction == "left":
            Projectile(self.game, self.hit_rect.centerx, self.rect.centery, TILESIZE/8, TILESIZE/8, -10, 0)

    def load_images(self):
        self.idle_frames = [self.spritesheet.get_image(0, 0, TILESIZE, TILESIZE), self.spritesheet.get_image(32,0, TILESIZE,TILESIZE)]

    def get_tile(self, target): #gets the tile a mob/player is on
        tile_x = int(target.pos.x // TILESIZE) 
        tile_y = int(target.pos.y // TILESIZE)
        return (tile_x, tile_y)


    def animate(self):
        now = pg.time.get_ticks()
        if not self.dashing and not self.moving:
            if now - self.last_update > 350: #determines when to display next frame, 350ms between each
                self.last_update = now 
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames) 
                #^ creates animation loop
                bottom = self.rect.bottom
                left = self.rect.left
                self.image = self.idle_frames[self.current_frame]

                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
                self.rect.left = left

        elif self.moving:
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.moving_frames)

                bottom = self.rect.bottom
                self.image = self.moving_frames[self.current_frame]

                self.rect = self.image.get_rect()
                self.rect.bottom = bottom

    def update(self): #update player position
        self.animate()
        self.acc = vec(0, 0)
        self.get_keys()

        player_tile = self.get_tile(self)
        if player_tile == (0, 11):
            self.game.next_room()

        self.acc += self.vel * self.cofric
        self.vel += self.acc
        self.pos += self.vel + 0.5 * self.acc #1d kinematic equation for accurately finding new position

        if self.last_face == "up":
            self.image = self.up_sprite.get_image(0, 0, TILESIZE, TILESIZE)
        if self.last_face == "left":
            self.image = self.left_sprite.get_image(0, 0, TILESIZE, TILESIZE)
        if self.last_face == "down":
            self.image = self.down_sprite.get_image(0, 0, TILESIZE, TILESIZE)
        if self.last_face == "right":
            self.image = self.right_sprite.get_image(0, 0, TILESIZE, TILESIZE)


        tile_hits = pg.sprite.spritecollide(self, self.game.all_tiles, False)
        if tile_hits:
            if tile_hits[0].variant == "ice":
                self.cofric = -0.001 #lowers coefficient of friction if player touches ice
            elif tile_hits[0].variant == "mud":
                self.cofric = -0.5
            else:
                self.cofric = -0.1 
        else:
            self.cofric = -0.1

        mob_hits = pg.sprite.spritecollide(self, self.game.all_mobs, False) #detecting when hit by mobs
        now = pg.time.get_ticks()
        if mob_hits and now - self.last_hit >= 500: #500ms i-frame
            self.game.damage_overlay.player_damaged = True #turn on damage overlay flag
            self.hearts -= 1
            if self.hearts <= 0:
                self.game.show_death_screen()
            self.last_hit = now
        elif now - self.last_hit >= 50:
            self.game.damage_overlay.player_damaged = False
        

        self.rect.center = self.pos

        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, "x")

        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, "y")

        self.rect.center = self.hit_rect.center

        #checking if the player has collided with a sprite from all_coins
        hits = pg.sprite.spritecollide(self, self.game.all_coins, True) 

        if hits:
            self.game.coins += 1
            print(f"{self.game.coins} coins")
            self.game.pickup_coin_sound.play()
            #for i in range(100):
            #    Particle(self.game, hits[0].rect.x, hits[0].rect.y)

        if self.attacking:
            now = pg.time.get_ticks()
            if now - self.last_attack >= 100:
                self.attacking = False


class Mob(Sprite): #class for enemy mobs
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_mobs

        Sprite.__init__(self, self.groups)

        self.game = game

        self.spritesheet = SpriteSheet(path.join(self.game.image_dir, "evil_pacman1.png")) #provides raster images

        self.image = self.spritesheet.get_image(0, 0, TILESIZE, TILESIZE)

        self.image.set_colorkey(BLACK) #makes all black color on the image

        #self.image = pg.Surface((TILESIZE, TILESIZE))
        #self.image.fill(WHITE)

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        self.x = x * TILESIZE
        self.y = y * TILESIZE

        self.vx, self.vy = 0, 0

        self.vel = vec(0, 0)
        self.pos = vec(x, y) * TILESIZE

        self.hit_rect = MOB_HIT_RECT

        #states for the mob
        self.jumping = False
        self.moving = False
        self.attacking = False

        
        self.last_update = 0
        self.current_frame = 0
        self.last_attack = pg.time.get_ticks()

        self.last_player_tile = (12, 31)

        self.hp = 100
        self.path = []

        self.load_images()

        print("mob instance created")

    def load_images(self):
        self.idle_frames = [self.spritesheet.get_image(0, 0, TILESIZE, TILESIZE), self.spritesheet.get_image(32,0, TILESIZE,TILESIZE)]

    def animate(self):
        now = pg.time.get_ticks()
        if not self.jumping and not self.moving: #animation when idle
            if now - self.last_update > 350: #determines when to display next frame, 350ms between each
                self.last_update = now 
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames) 
                #^ creates animation loop
                bottom = self.rect.bottom
                left = self.rect.left
                self.image = self.idle_frames[self.current_frame]

                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
                self.rect.left = left

        elif self.moving: #animation when moving
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.moving_frames)

                bottom = self.rect.bottom
                self.image = self.moving_frames[self.current_frame]

                self.rect = self.image.get_rect()
                self.rect.bottom = bottom

    def pathfind(self, tilemap, start, end):
        queue = [] #queue of tiles (distance, (row, col))
        heapq.heappush(queue, (0, start))
        distances = {start: 0} #stores the distance of every tile from the starting point
        previous = {} #stores the node explored before the current one

        while queue:
            distance, current_tile = heapq.heappop(queue) #takes the lowest distance tile

            if current_tile == end:
                break

            x, y = current_tile
            neighbors = [(x + 1, y), (x, y + 1), (x - 1, y), (x, y - 1)] #all 4 tiles touching the current tile + NO diagonals
            #diagonals: (x + 1, y + 1), (x + 1, y - 1), (x - 1, y + 1), (x - 1, y - 1)

            for neighbor_x, neighbor_y in neighbors:
                if (not 0 <= neighbor_x < len(tilemap[0])) or (not (0 <= neighbor_y < len(tilemap))): #checks if the tile is in the tilemap
                    continue

                tile = tilemap[neighbor_y][neighbor_x] #get tile character (ex. ., m, I)
                
                if tile == "1": #if the tile is a wall
                    continue

                new_distance = distance + TILE_COSTS[tile]
                curr_distance = distances.get((neighbor_x, neighbor_y), 99999999999) #distance stored, if it exists

                if new_distance < curr_distance: #if this new distance is less then the previous distance
                    distances[(neighbor_x, neighbor_y)] = new_distance 
                    previous[(neighbor_x, neighbor_y)] = current_tile

                    heapq.heappush(queue, (new_distance, (neighbor_x, neighbor_y)))

        if end not in distances: #if no path was found
            self.path = []
            return

        self.path = []
        curr_backtracking_tile = end
            
        while curr_backtracking_tile != start: #backtracking through previous to reconstruct path
            self.path.append(curr_backtracking_tile)
            curr_backtracking_tile = previous[curr_backtracking_tile] #moving backwards

        self.path.reverse() 

    def follow_path(self, path):
        if path:
            tile = path[0]
            tile_row, tile_col = tile
            tile_center_x = tile_row * TILESIZE + TILESIZE // 2 #getting the center of the tile in pixel coords
            tile_center_y = tile_col * TILESIZE + TILESIZE // 2

            dir = vec(tile_center_x - self.pos.x, tile_center_y - self.pos.y) #direction towards the 

            if dir.length() > 2: #checking if the mob is close to the center of the tile to account for overshooting
                self.vel = dir.normalize() * 250 #normalize then set speed
            else:
                self.pos = vec(tile_center_x, tile_center_y) #set position to exact center
                self.vel = vec(0, 0) #stop mob
                self.path.pop(0) #remove that tile from the path

    def get_tile(self, target): #gets the tile a mob/player is on
        tile_x = int(target.pos.x // TILESIZE) 
        tile_y = int(target.pos.y // TILESIZE)
        return (tile_x, tile_y)

    def attack(self):
        now = pg.time.get_ticks()
        if not self.attacking and now - self.last_attack >= 350:
            self.attacking = True
            self.last_attack = now


    def update(self): #update mob position
        player_tile = self.get_tile(self.game.player)
        mob_tile = self.get_tile(self)

        if player_tile != self.last_player_tile: #only run pathfinding when the player moves tiles, otherwise use same path
            self.pathfind(self.game.map.data, mob_tile, player_tile)
            self.last_player_tile = player_tile

        self.follow_path(self.path)

        self.rect.center = self.pos
        self.pos += self.vel * self.game.dt

        hits = pg.sprite.spritecollide(self, self.game.all_projectiles, True) 
        if hits:
            self.hp -= 1
        if self.hp <= 0:
            self.kill()

        weapon_hits = pg.sprite.spritecollide(self, self.game.all_weapons, False) 

        if weapon_hits:
            for weapon in weapon_hits:
                if weapon.player.attacking:
                    self.hp -= self.game.player.weapon.damage + 10 * self.game.player_upgrades["More Damage"] #adding +10 damage for each "More Damage" upgrade
        if self.hp <= 0:
            self.kill()

        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, "x")

        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, "y")

        self.rect.center = self.hit_rect.center

        if self.attacking:
            now = pg.time.get_ticks()
            if now - self.last_attack >= 100:
                self.attacking = False

        self.animate()
        print(self.hp)

class Boss(Mob): #subclassing mob class
    def __init__(self, game, x, y):
        super().__init__(game, x, y)

        self.hp = 1500 

    def load_images(self): #override default load_images function from utils to make new spritesheet
        self.spritesheet = SpriteSheet(path.join(self.game.image_dir, "boss_sprite1.jpg"))

        self.idle_frames = [self.spritesheet.get_image(0, 0, TILESIZE, TILESIZE)]


class Wall(Sprite): 
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_walls

        Sprite.__init__(self, self.groups)

        self.game = game

        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(DARK_GRAY)

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        self.x = x * TILESIZE
        self.y = y * TILESIZE

        self.rect.x = self.x
        self.rect.y = self.y

        print("wall instance created")


class Coin(Sprite): #coin class
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_coins

        Sprite.__init__(self, self.groups)

        self.game = game

        self.image = pg.Surface((TILESIZE, TILESIZE))
        pg.draw.circle(self.image, GOLD, (TILESIZE / 2, TILESIZE / 2), TILESIZE / 2)

        self.image.set_colorkey(BLACK)

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        self.x = x * TILESIZE
        self.y = y * TILESIZE

        self.rect.x = self.x
        self.rect.y = self.y

        print("coin instance created")

class Particle(Sprite): 
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_walls

        Sprite.__init__(self, self.groups)

        self.game = game

        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(GOLD)

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        self.vel = vec(randint(-180, 180), randint(-180, 180))
        self.pos = vec(x, y)

        self.x = x * TILESIZE 
        self.y = y * TILESIZE 

        self.rect.center = self.pos
        self.rect.x = self.x
        self.rect.y = self.y

        self.speed = 15
        self.countdown = Cooldown()
        self.countdown.event_time = floor(pg.time.get_ticks() / 1000)

        print("particle instance created")

    def update(self):
        self.countdown.ticking()
        self.pos += self.vel * self.speed * self.game.dt
        if self.countdown.delta > 1:
            self.kill()

        self.rect.x = self.pos.x
        self.rect.y = self.pos.y

class FloorTile(Sprite):
    def __init__(self, game, x, y, color):
        self.groups = game.all_sprites, game.all_tiles

        Sprite.__init__(self, self.groups)

        self.game = game

        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(color)

        self.rect = self.image.get_rect()

        self.x = x * TILESIZE
        self.y = y * TILESIZE

        self.rect.x = self.x
        self.rect.y = self.y

        self.variant = ""

        print("tile instance created")

class Gate(Sprite): 
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_walls #added to all walls for collision

        Sprite.__init__(self, self.groups)

        self.game = game

        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(BLACK)

        self.rect = self.image.get_rect()

        self.x = x * TILESIZE
        self.y = y * TILESIZE

        self.rect.x = self.x
        self.rect.y = self.y

    def update(self):
        if not self.game.all_mobs: #once all mobs are .kill()'d, remove from all walls for no more collision
            self.game.all_walls.remove(self)

class Shopkeeper(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites

        Sprite.__init__(self, self.groups)

        self.game = game

        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(GOLD)

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        self.x = x * TILESIZE
        self.y = y * TILESIZE

        self.rect.x = self.x
        self.rect.y = self.y

        print("shopkeeper instance created")

class Projectile(Sprite):
    def __init__(self, game, x, y, w, h, sx, sy):
        self.groups = game.all_sprites, game.all_projectiles
        Sprite.__init__(self, self.groups)

        self.image = pg.Surface((w, h))
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()

        self.radius = TILESIZE / 8
        pg.draw.circle(self.image, GOLD, self.rect.center, self.radius)

        self.rect.x = x
        self.rect.y = y

        self.speed_x = sx
        self.speed_y = sy

        self.fired = False

    def update(self):
        self.rect.x += self.speed_x
        self.rect.y += self.speed_y

        if self.rect.y < 0 or self.rect.y > HEIGHT:
            self.kill()

        if self.rect.x < 0 or self.rect.x > WIDTH:
            self.kill()

class Weapon(Sprite):
    def __init__(self, game, player, sprite, att_dict):
        self.groups = game.all_sprites, game.all_weapons
        Sprite.__init__(self, self.groups)

        self.game = game
        self.weapon_image = SpriteSheet(path.join(self.game.image_dir, f"{sprite}.png"))

        self.original_image = self.weapon_image.get_image(0, 0, TILESIZE, TILESIZE)
        self.original_image.set_colorkey(BLACK)
 
        self.image = self.weapon_image.get_image(0, 0, TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK)

        self.type = att_dict["type"]

        self.player = player

        self.rect = self.image.get_rect()
        self.rect.x = self.player.rect.x
        self.rect.y = self.player.rect.y

        self.attacking = False
        self.cooldown = att_dict["cooldown"]

        self.damage = att_dict["damage"]
        
        self.last_update = 0
        self.current_frame = 0
        self.idle_frames = [self.weapon_image.get_image(0, 0, TILESIZE, TILESIZE), self.weapon_image.get_image(32, 0, TILESIZE,TILESIZE)]

        self.weapon_face = ""

        for el in self.idle_frames: #makes all animation frames have transparent backgrounds
            el.set_colorkey(BLACK)

    def animate(self):
        now = pg.time.get_ticks()
        if now - self.last_update > 350: #determines when to display next frame, 350ms between each
            self.last_update = now 
            self.current_frame = (self.current_frame + 1) % len(self.idle_frames) 
            #^ creates animation loop
            bottom = self.rect.bottom
            left = self.rect.left
            self.image = self.idle_frames[self.current_frame]

            self.rect = self.image.get_rect()
            self.rect.bottom = bottom
            self.rect.left = left

    def update(self):
        if self.player.last_face == "right": #changes sword position based on player face
            self.rect.x = self.player.rect.x + 24
            self.rect.y = self.player.rect.y
        elif self.player.last_face == "up":
            self.rect.x = self.player.rect.x
            self.rect.y = self.player.rect.y - 24
        elif self.player.last_face == "left":
            self.rect.x = self.player.rect.x - 24
            self.rect.y = self.player.rect.y
        elif self.player.last_face == "down":
            self.rect.x = self.player.rect.x
            self.rect.y = self.player.rect.y + 24

    def slash(self):
        self.animate()
        now = pg.time.get_ticks()
        if not (self.player.attacking) and now - self.player.last_attack >= 350: #cooldown on slashing
            self.player.attacking = True
            self.player.last_attack = now
            self.game.sword_attack_sound.play()


class Shop(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites
        self.shop_open = False

        Sprite.__init__(self, self.groups)

        self.game = game

        self.image = pg.Surface((620, 380))
        self.image.fill(BLACK)

        self.image.set_alpha(0)

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        self.x = x * TILESIZE
        self.y = y * TILESIZE

        self.rect.x = self.x
        self.rect.y = self.y

        self.upgrades = self.game.upgrades

        self.options = []
        self.option_images = []
        self.curr_selected = 1

        for i in range(3): #draw 3 upgrade boxes
            option_x = 28 * (i + 1) + i * 180 #padding
            option_y = 70
            option_image = pg.Surface((150, 220))
            option_image.fill(WHITE)

            option_rect = option_image.get_rect()

            option_rect.x = option_x
            option_rect.y = option_y

            self.image.blit(option_image, option_rect) #draw onto rect
            self.options.append(option_rect) #appending to list so we can edit boxes later
            self.option_images.append(option_image)

    def apply_upgrade(self): #increases chosen upgrade level by one, removes coin cost from player coins
        upgrade = list(self.upgrades.keys())[self.curr_selected]
        cost = self.upgrades[upgrade]
        print(self.game.coins, cost)
        if self.game.coins < cost or self.game.player_upgrades[upgrade] >= 5:
            pass
        else:
            self.game.player_upgrades[upgrade] += 1
            print(self.game.player_upgrades)
            self.game.coins -= cost

    def update(self):
        if self.game.shop_open: #don't redraw unless the shop is open so fps doesn't tank
            for i in range(3): #redraw all three boxes
                option_rect = self.options[i]
                option_image = self.option_images[i]
                option_x, option_y = option_rect.x, option_rect.y

                option_image.fill(WHITE)

                if i == self.curr_selected: #draws a border around the ith box
                    pg.draw.rect(option_image, GOLD, option_image.get_rect(), 2)

                self.game.draw_text(f"{i + 1}. {list(self.upgrades.keys())[i]}", 16, BLACK, 75, 10, option_image)
                self.game.draw_text(f"{self.upgrades[list(self.upgrades.keys())[i]]} coins", 16, BLACK, 75, 30, option_image)

                self.image.blit(option_image, option_rect)

            keys = pg.key.get_pressed()
            if keys[pg.K_RETURN]: #enter key btw
                self.apply_upgrade()
                self.game.shop_open = False #close shop ui

        if self.game.shop_open:
            self.image.set_alpha(210)
        else:
            self.image.set_alpha(0)


class DamageOverlay(Sprite):
    def __init__(self, game):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)

        self.image = pg.Surface((1024, 768))
        self.image.fill(RED)
        self.image.set_alpha(0) #set transparent

        self.rect = self.image.get_rect()

        self.x = 0
        self.y = 0

        self.rect.x = self.x
        self.rect.y = self.y

        self.player_damaged = False

    def update(self):
        if self.player_damaged:
            self.image.set_alpha(120) #show when player is damaged
        else:
            self.image.set_alpha(0)


class PlayerHeart(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_hearts

        Sprite.__init__(self, self.groups)

        self.game = game

        self.heart_image = SpriteSheet(path.join(self.game.image_dir, "heart_icon1.png")) 
        self.image = self.heart_image.get_image(0, 0, TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK)

        self.rect = self.image.get_rect()

        self.x = x * TILESIZE
        self.y = y * TILESIZE

        self.rect.x = self.x
        self.rect.y = self.y

        self.variant = ""

        print("heart instance created")