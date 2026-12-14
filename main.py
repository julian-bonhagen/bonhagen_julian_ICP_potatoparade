#This file was created by: Julian Bonhagen
#Content inspired by: Chris Bradfield
#I do solemnly swear to create concise and informative comments

'''
The game engine consists of three (four) basic components:

Input - keys, buttons, voice, mouse, touch, breath, control stick
Process - input processed (direction of control, magnintude)
Output - draw new frames pixels, sound, haptic (senses)
(Store)

'''


# #11111111111111111111111111111111
# 1M............................M1
# 1.....U...........M......M.....1
# 1.M............................1
# 1..........2.......P...........1
# 1.......1111111111111111..M....1
# 1...U..........................1
# 1...........CCC................1
# 1.................U............1
# 1..............................1
# 1..............................1
# 1.....C................C.......1
# 1..............................1
# 1.......1111111111111111.......1
# 1..............................1
# 1..........CIIII...............1
# 1.......1111111111111111.......1
# 1.....1..................1.....1
# 1......1....IIIII.C.....1......1
# 1.......1111111111111111.......1
# 1.......M......................1
# 1...................C..........1
# 1M.........C..................M1
# 11111111111111111111111111111111
#prompted gemini to give me an example of ...
#added to utils and integraated into _ class

#S111111111111111111111111111111S
# S.M............C..............MS
# S........1............1........S
# S......11..............11......S
# S......11..............11......S
# S.............CC...............S
# S..............................S
# S..............................S
# S..............................S
# S...C......1111...1111......C..S
# S..........11.......11.........S
# S....1..111...........111..1...S
# S....1.........P...........1...S
# S.......1111.......1111....1...S
# S..........1111...1111.........S
# S..............................S
# S....C.......1...............C.S
# S............1.................S
# S......11....111.....11........S
# S.......11............11.......S
# S........1....CC.....1.........S
# S..............................S
# SM.............C..............MS
# S111111111111111111111111111111S


#gemini helped with 
import pygame as pg
from os import path
from settings import *
from sprites import *
from utils import *


class Game:
    def __init__(self):
        #prepare pygame
        pg.init()
        #prepares mixer module to play sounds/music
        pg.mixer.init()
        #display is a module with a function set_mode that sets up the screen
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        print('game class initialized')
        #instantiate clock object to control time
        self.clock = pg.time.Clock()
        self.running = True
        self.playing = True
        self.score = 0
        self.highscore = 0
        self.font_name = pg.font.match_font('arial')
       

    def load_data(self, map):
        # game directory, uses path module from os 
        self.game_dir = path.dirname(__file__)
        #creates a path to highscore file
        self.game_save_file = path.join(self.game_dir, "highscore.txt")
        #path to images and sounds folders
        self.img_dir = path.join(self.game_dir, 'images')
        self.snd_dir = path.join(self.game_dir, 'sounds')

        self.map = Map(path.join(self.game_dir, map))
         ################# sound handling ####################
        self.snd_dir = path.join(self.game_dir, 'sounds')
        self.pickup_snd = pg.mixer.Sound(path.join(self.snd_dir, "coin.flac"))
        self.pickup_snd.set_volume(0.3)
        self.hurt_snd = pg.mixer.Sound(path.join(self.snd_dir, "hurt.wav"))
        self.go_snd = pg.mixer.Sound(path.join(self.snd_dir, "cry.mp3"))

        #want to see if file exists and create if not
        try:
            with open(self.game_save_file, "x", encoding="utf-8") as file:
                file.write("Hello, World!")
            print("File created successfully.")
        except FileExistsError:
            print("File already exists. No action taken")

        #open file and try to set highscore with except high score to 0
        with open(self.game_save_file, 'r') as f:
            try:
    
                self.highscore = int(f.read())
                print("high score set")
            except:
                self.highscore = 0
                print ("high score is 0")
            

    def new(self):
    #instantiate sprite classes here
        self.load_data('level1.txt')
        self.all_sprites = pg.sprite.Group()
        self.all_walls = pg.sprite.Group()
        self.all_mobs = pg.sprite.Group()
        self.all_coins = pg.sprite.Group()
        self.all_particles = pg.sprite.Group()
        self.all_pews = pg.sprite.Group()
        self.all_FloorTiles = pg.sprite.Group()
        

        #creating the map and instantiating the player class
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                FloorTile(self, col, row, (32, 128))
                if tile == '1':
                    Wall(self, col, row, (32, 96))
                if tile == 'M':
                    Mob(self, col, row)
                if tile == 'C':
                    Coin(self, col, row)
                # if tile == '.':
                #     FloorTile(self, col, row, (32, 128))
                if tile == 'S':
                    SideWall(self, col, row, (192, 96))
                # if tile == 'I'
                #     FlootTile(self, )
        for row, tiles in enumerate(self.map.data):
                    for col, tile in enumerate(tiles):
                        if tile == 'P':
                            self.player = Player(self, col, row)
        #loads and plays background music in a loop
        pg.mixer.music.load(path.join(self.snd_dir, "background_music.wav"))
        pg.mixer.music.set_volume(0.1)
        pg.mixer.music.play(loops=-1)
        
        
       

    def run(self):
        while self.running:
            #sets the delta time property and runs the tick function at FPS/1000
            self.dt = self.clock.tick(FPS) /1000
            self.events() #this gets player input
            self.update() #this updates the game
            self.draw() #this draws sprites

    def events(self): 
        for event in pg.event.get():
            if event.type == pg.QUIT:
                if self.score > self.highscore:
                    with open(path.join(self.game_dir, self.game_save_file), 'w') as f:
                        f.write(str(self.score))
                if self.playing:
                    self.playing = False
                self.running = False
    #this line of code handles processing of changes based on input

    def update(self):
        self.all_sprites.update()


    def draw_text(self, text, size, color, x, y):
        font = pg.font.Font(self.font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x,y)
        self.screen.blit(text_surface, text_rect)


    def draw(self):
        self.screen.fill(GREEN)
        self.all_FloorTiles.draw(self.screen)
        self.all_sprites.draw(self.screen)
        self.draw_text("Frames per second: " + str(floor(1/self.dt) ), 24, WHITE, WIDTH/2, HEIGHT/4)
        self.draw_text(f"Coins: {self.player.coins}" , 24, WHITE, WIDTH/2, HEIGHT/8)
        self.draw_text(f"Highscore: {self.highscore}" , 24, WHITE, WIDTH/2, HEIGHT/11)
        self.draw_text(f"HP: {self.player.hp}" , 24, RED, WIDTH/2, HEIGHT/16)
        pg.display.flip()

    def show_go_screen(self):

        #does not show death screen if user closes window
        if not self.running:
            return

        #drawing text and black screen
        self.screen.fill(BLACK)
        self.draw_text("GAME OVER!", 64, RED, WIDTH / 2, HEIGHT / 4)
        self.draw_text(f"Final Score: {self.score}", 32, WHITE, WIDTH / 2, HEIGHT / 2)

        if self.score > self.highscore:
            self.draw_text("NEW HIGH SCORE!", 28, GOLD, WIDTH / 2, HEIGHT / 2 + 45)
        else:
            self.draw_text(f"High Score: {self.highscore}", 28, WHITE, WIDTH / 2, HEIGHT / 2 + 45)

        self.draw_text("Press ESC to quit", 22, WHITE, WIDTH / 2, HEIGHT * 3 / 4)
        #draws text cleanly and all at once
        pg.display.flip()

        self.wait_for_key()

    def wait_for_key(self):
        pg.event.clear()  
        waiting = True
        while waiting:
        #loops through new inputs to see what user is doing
            for event in pg.event.get():
                #if they close the window quit
                if event.type == pg.QUIT:
                    waiting = False
                    self.running = False
                #waits till key is released so it feels smoother
                if event.type == pg.KEYUP and event.key == pg.K_ESCAPE:
                    waiting = False
                    self.running = False
if __name__ == "__main__":
    g = Game()

while g.running:
    g.new()
    g.run()
    g.show_go_screen()




pg.quit()