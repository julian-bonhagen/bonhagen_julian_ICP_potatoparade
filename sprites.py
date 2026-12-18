import pygame as pg
from pygame.sprite import Sprite
from settings import *
from os import path
from utils import *
from random import randint
vec = pg.math.Vector2
from math import *
from collections import deque

#create player class with Sprite as super Class

def collide_hit_rect(one, two):
    return one.hit_rect.colliderect(two.rect)

def collide_with_walls(sprite, group, dir):
    if dir == 'x':
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            if hits[0].rect.centerx > sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.left - sprite.hit_rect.width / 2
            if hits[0].rect.centerx < sprite.hit_rect.centerx:
                sprite.pos.x = hits [0].rect.right + sprite.hit_rect.width / 2
            sprite.vel.x = 0
            sprite.hit_rect.centerx = sprite.pos.x
            return True

    if dir == 'y':
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            if hits[0].rect.centery > sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.top - sprite.hit_rect.height / 2
            if hits[0].rect.centery < sprite.hit_rect.centery:
                sprite.pos.y = hits [0].rect.bottom + sprite.hit_rect.height / 2
            sprite.vel.y = 0
            sprite.hit_rect.centery = sprite.pos.y
    
    
    
    
class Player(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        #this provides us with raster images for use in animation or otherwise
        self.spritesheet = self.game.spritesheet
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0, 0, TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK)
        # self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.hit_rect = PLAYER_HIT_RECT
        #player motion attributes
    
        self.vel = vec (0,0)
        self.acc = vec(0,0)
        self.pos = vec(x, y) * TILESIZE
        self.rect.center = self.pos
        self.hit_rect.center = self.pos
        #start with current frames and last update at zero so we can cycle through animations
        self.current_frame = 0
        self.last_update = 0
        #accounting for the states of the player


        self.hit_cooldown = Cooldown()
        self.invulnerable_duration = 1
        self.hp = 100
        self.coins = 0
        self.jumping = False
        self.moving = False
        self.cofric = -0.1
        self.facing_right = True
        self.revealed = False
        self.invisible = False
        self.load_images()
        
        # print("player instance created")


#gets player input
    def get_keys(self):
        # self.vel = vec(0, 0)
        keys = pg.key.get_pressed()

        if keys[pg.K_a] or keys[pg.K_LEFT]:
            # self.vx = -PLAYER_SPEED
            # self.vel.x = -PLAYER_SPEED
            self.acc.x = -PLAYER_ACC
            self.facing_right = False
            if not self.invisible:
                self.revealed = True

        if keys[pg.K_d] or keys[pg.K_RIGHT]:
            # self.vx = PLAYER_SPEED
            # self.vel.x = PLAYER_SPEED
            self.acc.x = PLAYER_ACC
            self.facing_right = True
            if not self.invisible:
                self.revealed = True
        if keys[pg.K_w] or keys[pg.K_UP]:
            # self.vy = -PLAYER_SPEED
            # self.vel.y = -PLAYER_SPEED
            self.acc.y = -PLAYER_ACC
            if not self.invisible:
                self.revealed = True
        if keys[pg.K_s] or keys[pg.K_DOWN]:
            # self.vy= PLAYER_SPEED
            # self.vel.y= PLAYER_SPEED
            self.acc.y = PLAYER_ACC
            if not self.invisible:
                self.revealed = True
        # if keys [pg.K_SPACE]:
        #     self.pew()
        #check to see if player is moving diagonally
        # if self.vel.x != 0 and self.vel.y != 0:
        #     self.vel *= 0.7071


    # def pew(self):
    #     mpos = pg.mouse.get_pos()
    #     print(mpos)
    #     targetx = mpos[0]
    #     targety = mpos[1]
    #     dx = targetx - self.rect.centerx
    #     dy = targety - self.rect.centery
    #     angle = atan2(dy, dx)
    #     speed_x = 10 * cos(angle)
    #     speed_y = 10 * sin(angle)
    #     angle = atan2(dy, dx)
    #     PewPew(self.game, self.rect.centerx, self.rect.centery, TILESIZE/8, TILESIZE/8, speed_x, speed_y)

    def jump(self):
        pass


    def load_images(self):
        self.idle_frames = [self.spritesheet.get_image(0,0, TILESIZE,TILESIZE), self.spritesheet.get_image(32, 0, TILESIZE,TILESIZE), self.spritesheet.get_image(64, 0, TILESIZE,TILESIZE), self.spritesheet.get_image(96, 0, TILESIZE,TILESIZE), self.spritesheet.get_image(128, 0, TILESIZE,TILESIZE), self.spritesheet.get_image(160, 0, TILESIZE,TILESIZE)]
    
    def animate(self):
        now = pg.time.get_ticks()
        if not self.jumping and not self.moving:
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                
            bottom = self.rect.bottom
            frame = self.idle_frames[self.current_frame]
            if not self.facing_right:
                frame = pg.transform.flip(frame, True, False)
            self.image = frame
            self.image.set_colorkey(BLACK)
            if self.invisible:
                self.image.set_alpha(100)  # semi-transparent (0 = gone, 255 = solid)
            else:
                self.image.set_alpha(255)
            self.rect = self.image.get_rect()
            self.rect.bottom = bottom
                
        elif self.moving:
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.moving_frames)
                bottom = self.rect.bottom
                
                self.image = self.moving_frames[self.current_frame]
                self.image.set_colorkey(BLACK)
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom

    def update(self):
        
        self.acc = vec(0,0)
        self.get_keys()
        self.animate()
        self.acc.x += self.vel.x * self.cofric
        self.acc.y += self.vel.y * self.cofric
        self.vel += self.acc
        max_fall_speed = TILESIZE / max(self.game.dt, 0)
    
        self.vel.y = min(self.vel.y, max_fall_speed)
        if abs(self.vel.x) < 0.1:
            self.vel.x = 0
        if abs(self.vel.y) < 0.1:
            self.vel.y = 0
        self.pos += self.vel * self.game.dt + 0.5 * self.acc * (self.game.dt ** 2)
        # tile_hits = pg.sprite.spritecollide(self, self.game.all_coins, True)
        # if tile_hits:
        #     if tile_hits[0].variant == "ice":
        #         self.cofric = -0.001
        #     else:
        #         self.cofric = -.01





        
        # print(str(len(self.game.all_particles)))
        self.acc.x += self.vel.x * PLAYER_FRIC
        self.acc.y += self.vel.y * PLAYER_FRIC
        self.vel += self.acc
        
       
        

        self.rect.center = self.pos
        # self.pos += self.vel + self.game.dt + 0.5 * self.acc
        # self.pos += self.vel * self.game.dt
        hits = pg.sprite.spritecollide(self, self.game.all_coins, True)
        for coin in hits:
            self.coins += 1
            self.game.score += 1
            self.game.pickup_snd.play()
            for i in range (50):
                Particle(self.game, hits[0].rect.x, hits[0].rect.y)
                # hits[0].kill()
            # print(str(len(self.game.all_particles)))
        
        hits = pg.sprite.spritecollide(self, self.game.all_powerups, True)
        for powerup in hits:
            powerup.apply(self)

    
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')
        self.rect.center = self.hit_rect.center


        self.hit_cooldown.ticking()
        #begins counting cooldown time for mob hits

        #damage player only if the cooldown time (1 second) has passed
        if self.hit_cooldown.delta >= self.invulnerable_duration and not self.invisible:
            if pg.sprite.spritecollide(self, self.game.all_mobs, False):
                self.hp -= MOB_DAMAGE
                self.game.hurt_snd.play()

            
                #start new immunity period
                self.hit_cooldown.event_time = self.hit_cooldown.current_time

                #when you die, end game and check highscore
                if self.hp <= 0:
                    pg.mixer.music.stop()
                    self.game.go_snd.play()

                   
                    # if self.game.score > self.game.highscore:
                    #     self.game.highscore = self.game.score
                    #     with open(path.join(self.game.game_dir, self.game.game_save_file), 'w') as f:
                    #         f.write(str(self.game.score))
                    self.game.playing = False
                    # print("game over")
                    
                   
                    # print("game over")

        # 1-hit kill if the giant monster touches the player
        if pg.sprite.spritecollide(self, self.game.all_bosses, False, collide_hit_rect):
            self.hp = 0
            pg.mixer.music.stop()
            self.game.go_snd.play()
            # if self.game.score > self.game.highscore:
            #     self.game.highscore = self.game.score
            #     with open(path.join(self.game.game_dir, self.game.game_save_file), 'w') as f:
            #         f.write(str(self.game.score))
            self.game.playing = False
            return

        if self.invisible and pg.time.get_ticks() >= self.invis_end_time:
            self.invisible = False
            self.revealed = True
    def activate_invisibility(self, duration):
        self.invisible = True
        self.revealed = False
        self.invis_end_time = pg.time.get_ticks() + duration
        self.game.invisibility_snd.play()

                
                
#new object type Wall that is green

# class Wall(Sprite):
#     def __init__(self, game, x, y):
class PewPew(Sprite):
    def __init__(self, game, x, y, w, h, sx, sy):
        self.groups = game.all_sprites, game.all_pews
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((w, h))
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.radius = TILESIZE / 8
        pg.draw.circle(self.image, YELLOW, self.rect.center, self.radius)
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
class Mob(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_mobs
        Sprite.__init__(self, self.groups)
        self.game = game
        # this provides us wtih raster images for use in animation or otherwise
        self.spritesheet = self.game.spritesheet
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0, 32, TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK)
        # self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        # self.vx, self.vy = 0,0
        self.speed = MOB_SPEED
        self.vel = vec(1,0)
        self.pos = vec(x,y) * TILESIZE + vec(TILESIZE / 2, TILESIZE / 2)
        self.target_pos = None
        self.detect_radius = TILESIZE * 12
        self.facing_right = True
        self.chasing = False

        self.wander_timer = 0
        self.wander_delay = randint(1000, 2500)
        self.wander_dir = vec(0, 0)
        # self.x = x * TILESIZE
        # self.y = y * TILESIZE

        #Makes a copy for each mob hit rect
        self.hit_rect = MOB_HIT_RECT.copy()


        # animation stuff
        # start with current frames and last update at zero so we can cycle through animations
        self.current_frame = 0
        self.current_frame = 0
        self.last_update = pg.time.get_ticks()
        # accounting for the states of the player
        self.jumping = False
        self.moving = False
        # print("player instance created")
        self.load_images()


        self.hit_rect.center = self.pos
        self.rect.center = self.pos
    def load_images(self):
        self.idle_frames = [self.spritesheet.get_image(0,32, TILESIZE,TILESIZE), self.spritesheet.get_image(32,32, TILESIZE,TILESIZE), self.spritesheet.get_image(192, 32, TILESIZE,TILESIZE)]
        self.chase_frames = [self.spritesheet.get_image(64, 32, TILESIZE, TILESIZE), self.spritesheet.get_image(96, 32, TILESIZE, TILESIZE), self.spritesheet.get_image(128, 32, TILESIZE, TILESIZE)]
    def animate(self):
            now = pg.time.get_ticks()
            frames = self.chase_frames if self.chasing else self.idle_frames
            delay = 150 if self.chasing else 350
        
                # this determines when to display the next frame
            if now - self.last_update > delay:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(frames)
                
            bottom = self.rect.bottom
            frame = frames[self.current_frame % len(frames)]
            if not self.facing_right:
                frame = pg.transform.flip(frame, True, False)
            self.image = frame
            self.image.set_colorkey(BLACK)
            self.rect = self.image.get_rect()
            self.rect.bottom = bottom
            # elif self.moving:
            #     if now - self.last_update > 350:
            #         self.last_update = now
            #         self.current_frame = (self.current_frame + 1) % len(self.moving_frames)
            #         bottom = self.rect.bottom
            #         self.image = self.moving_frames[self.current_frame]
            #         self.image.set_colorkey(BLACK)
            #         self.rect = self.image.get_rect()
            #         self.rect.bottom = bottom

   
        
    def is_blocked(self, col, row):
        grid = self.game.map.data
        # Treat outside the map or wall/sidewall tiles as blocked
        if row < 0 or row >= len(grid) or col < 0 or col >= len(grid[row]):
            return True
        return grid[row][col] in ("1", "S")

    def find_path(self, start, goal):
        if start == goal:
            return [goal]

        # Each item in frontier is (f_score, tile)
        frontier = [(0, start)]
        came_from = {start: None}
        cost_so_far = {start: 0}

        while frontier:
            # Pick the tile with the smallest f_score
            frontier.sort(key=lambda item: item[0])
            _, current = frontier.pop(0)

            if current == goal:
                break

            cx, cy = current
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                next_tile = (cx + dx, cy + dy)
                if self.is_blocked(next_tile[0], next_tile[1]):
                    continue

                new_cost = cost_so_far[current] + 1
                if next_tile not in cost_so_far or new_cost < cost_so_far[next_tile]:
                    cost_so_far[next_tile] = new_cost
                    # Manhattan distance estimate to the player
                    heuristic = abs(next_tile[0] - goal[0]) + abs(next_tile[1] - goal[1])
                    priority = new_cost + heuristic
                    frontier.append((priority, next_tile))
                    came_from[next_tile] = current

        # Rebuild path backwards from goal to start
        if goal not in came_from:
            return []

        path = []
        step = goal
        while step is not None:
            path.append(step)
            step = came_from[step]
        path.reverse()
        return path

    def follow(self, obj):
        # Stop and do nothing if the player is outside detection range
        if not obj.revealed or self.pos.distance_to(obj.pos) > self.detect_radius:
            self.chasing = False
            self.target_pos = None
            self.wander()
            return
        self.chasing = True

        
        # Only ask A* for a new tile once we reach the center of our current target tile
        if self.target_pos is None or (self.target_pos - self.pos).length() < 6:
            start = (int(self.hit_rect.centerx // TILESIZE), int(self.hit_rect.centery // TILESIZE))
            goal = (int(obj.hit_rect.centerx // TILESIZE), int(obj.hit_rect.centery // TILESIZE))
            path = self.find_path(start, goal)

            if len(path) > 1:
                next_col, next_row = path[1]
                self.target_pos = vec(
                    next_col * TILESIZE + TILESIZE / 2,
                    next_row * TILESIZE + TILESIZE / 2,
                )
            else:
                # Already in the same tile as the player: chase directly
                self.target_pos = None
                direction = obj.pos - self.pos
                self.vel = direction.normalize() if direction.length() > 0 else vec(0, 0)
                return

        direction = self.target_pos - self.pos
        if direction.length() > 0:
            self.vel = direction.normalize()
        else:
            self.vel = vec(0, 0)

       
        # Prevent tiny upward/downward jitter when already very close on Y
        if abs(direction.y) < 3:
            direction.y = 0
        if abs(direction.x) < 3:
            direction.x = 0

        if direction.length() > 0:
            self.vel = direction.normalize()
        else:
            self.vel = vec(0, 0)
    def update(self):
        if self.game.time_stopped:
            return
        if not self.game.playing:

            return

        
        old_pos = self.pos.copy()

        self.follow(self.game.player)

        if self.vel.x < -0.01:
            self.facing_right = False
        elif self.vel.x > 0.01:
            self.facing_right = True

        self.animate()

        self.pos += self.vel * self.speed * self.game.dt

        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')

        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')

        self.pos.x = self.hit_rect.centerx
        self.pos.y = self.hit_rect.centery
        self.rect.center = self.hit_rect.center

        # If the mob got blocked and barely moved, force a new path next frame
        if (self.pos - old_pos).length() < 0.2:
            self.target_pos = None
            if self.wander_dir.length() > 0:
                self.wander_timer = 0


    def wander(self):
        now = pg.time.get_ticks()
        if now - self.wander_timer > self.wander_delay:
            self.wander_timer = now
            self.wander_delay = randint(1000, 2500)
            # Pick up, down, left, right, or pause briefly
            directions = [vec(1, 0), vec(-1, 0), vec(0, 1), vec(0, -1), vec(0, 0)]
            self.wander_dir = directions[randint(0, 4)]

        # Multiply by 0.5 so they stroll while wandering instead of sprinting
        self.vel = self.wander_dir * 0.3



class Particle(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_particles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE/16, TILESIZE/16))
        self.image.fill(GOLD)
        self.rect = self.image.get_rect()
        self.vel = vec(randint(-180,180), randint(-180,180))
        self.pos = vec(x, y)
        self.rect.center = self.pos
        self.speed = 3
        self.countdown = Cooldown()
        self.countdown.event_time = floor(pg.time.get_ticks() / 1000)
        


    def update(self):
        self.countdown.ticking()
        self.pos += self.vel * self.speed * self.game.dt
        # self.rect.x += self.speed * randint(-5, 5)
        # self.rect.y += self.speed * randint(-5, 5)
        if self.countdown.delta > 1:
            self.kill()
           
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y


    
class Wall(Sprite):
    def __init__(self, game, x, y, tile_pos):
        self.groups = game.all_sprites, game.all_walls
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = self.game.spritesheet
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(tile_pos[0], tile_pos[1], TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.vx, self.vy = 0, 0
        self.vel = vec(0, 0)
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y
        # print("wall instance created")

class FloorTile(Wall):
    def __init__(self, game, x, y, tile_pos):
        self.groups = game.all_FloorTiles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = self.game.spritesheet
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(tile_pos[0], tile_pos[1], TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.vx, self.vy = 0, 0
        self.vel = vec(0, 0)
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y
        # print("wall instance created")
class SideWall(Wall):
    def __init__(self, game, x, y, tile_pos):
            super().__init__(game, x, y, tile_pos)
            # print("wall instance created")

class Coin(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_coins
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = self.game.spritesheet
        self.image = pg.Surface((TILESIZE, TILESIZE))
        # self.image 
        # pg.draw.circle(self.image, GOLD, (TILESIZE/2, TILESIZE/2), TILESIZE/2)
        # self.image.fill(GREEN)
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.current_frame = 0
        self.last_update = 0
        self.vx, self.vy = 0, 0
        self.vel = vec(0, 0)
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y
        self.load_images()
        self.update()

        # print("wall instance created")
    def load_images(self):
        self.idle_frames = [
            self.spritesheet.get_image(0,64, TILESIZE,TILESIZE),
            self.spritesheet.get_image(32, 64, TILESIZE,TILESIZE),
            self.spritesheet.get_image(64, 64, TILESIZE,TILESIZE),
            self.spritesheet.get_image(96, 64, TILESIZE,TILESIZE),
            self.spritesheet.get_image(128, 64, TILESIZE,TILESIZE),
            self.spritesheet.get_image(160, 64, TILESIZE,TILESIZE)
        ]

    
    def animate(self):
        now = pg.time.get_ticks()
        if now - self.last_update > 350:
            self.last_update = now
            self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
            pos = self.rect.topleft
            self.image = self.idle_frames[self.current_frame]
            self.image.set_colorkey(BLACK)
            self.rect = self.image.get_rect()
            self.rect.topleft = pos

    
    def update(self):
        self.animate()

class Boss(Sprite):
    def __init__(self, game, x, y):
        # Put it in all_sprites so it draws/updates, and all_bosses for 1-hit checks
        self.groups = game.all_sprites, game.all_bosses
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = self.game.spritesheet

        # Scale up the farmer sprite to 3x tile size (or swap in any other sprite coords)
        base_img = self.spritesheet.get_image(160, 32, TILESIZE, TILESIZE)
        base_img.set_colorkey(BLACK)
        self.size = TILESIZE * 4
        self.image = pg.transform.scale(base_img, (self.size, self.size))

        self.rect = self.image.get_rect()
        self.pos = vec(x, y)
        self.rect.center = self.pos

        # Slightly smaller hit_rect so 1-hit deaths feel fair around transparent edges
        self.hit_rect = pg.Rect(0, 0, self.size * 0.7, self.size * 0.7)
        self.hit_rect.center = self.pos

        self.speed = MOB_SPEED * 0.9  # Slightly slower than player, but unstoppable
        self.vel = vec(0, 0)

    def update(self):
        if self.game.time_stopped:
            return
        if not self.game.playing:
            return

        # Chase directly toward the player (ignores walls completely)
        direction = self.game.player.pos - self.pos
        if direction.length() > 0:
            self.vel = direction.normalize()
        else:
            self.vel = vec(0, 0)

        self.pos += self.vel * self.speed * self.game.dt
        self.hit_rect.center = self.pos
        self.rect.center = self.pos

class Invisibility(Sprite):
    def __init__(self, game, x, y, duration = 6500):
        self.groups = game.all_sprites, game.all_powerups
        Sprite.__init__(self, self.groups)
        self.game = game
        self.duration = duration
         # pg.draw.circle(self.image, GOLD, (TILESIZE/2, TILESIZE/2), TILESIZE/2)
        # self.image.fill(GREEN)
        
        self.image = pg.Surface((TILESIZE/2, TILESIZE/2))
        pg.draw.circle(self.image, PURPLE, (TILESIZE/4, TILESIZE/4), TILESIZE/4)
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.pos = vec(x, y) * TILESIZE + vec(TILESIZE / 2, TILESIZE / 2)
        self.rect.center = self.pos

    def apply(self, player):
        player.activate_invisibility(self.duration)

class Timestop(Sprite):
    def __init__(self, game, x, y, duration=7000):
        self.groups = game.all_sprites, game.all_powerups
        Sprite.__init__(self, self.groups)
        self.game = game
        self.duration = duration

        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.set_colorkey(BLACK)
        pg.draw.circle(self.image, LIGHT_GREEN, (TILESIZE / 2, TILESIZE / 2), TILESIZE / 2)

        self.rect = self.image.get_rect()
        self.pos = vec(x, y) * TILESIZE + vec(TILESIZE / 2, TILESIZE / 2)
        self.rect.center = self.pos

    def apply(self, player):
        self.game.activate_time_stop(self.duration)
       









