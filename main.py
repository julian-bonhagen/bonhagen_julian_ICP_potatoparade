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
        self.pickup_snd = pg.mixer.Sound(path.join(self.snd_dir, "coin_pickup.mp3"))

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
        

        #creating the map and instantiating the player class
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == '1':
                    Wall(self, col, row)
                if tile == 'M':
                    Mob(self, col, row)
                if tile == 'C':
                    Coin(self, col, row)
                # if tile == 'I'
                #     FlootTile(self, )
        for row, tiles in enumerate(self.map.data):
                    for col, tile in enumerate(tiles):
                        if tile == 'P':
                            self.player = Player(self, col, row)
        #loads and plays background music in a loop
        pg.mixer.music.load(path.join(self.snd_dir, "background_music.ogg"))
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
        font_name = pg.font.match_font('arial')
        font = pg.font.Font(font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x,y)
        self.screen.blit(text_surface, text_rect)


    def draw(self):
        self.screen.fill(GREEN)
        self.all_sprites.draw(self.screen)
        self.draw_text("Frames per second: " + str(floor(1/self.dt) ), 24, WHITE, WIDTH/2, HEIGHT/4)
        self.draw_text(f"Coins: {self.player.coins}" , 24, WHITE, WIDTH/2, HEIGHT/8)
        self.draw_text(f"Highscore: {self.highscore}" , 24, WHITE, WIDTH/2, HEIGHT/11)
        self.draw_text(f"HP: {self.player.hp}" , 24, RED, WIDTH/2, HEIGHT/16)
        pg.display.flip()

if __name__ == "__main__":
    g = Game()

while g.running:
    g.new()
    g.run()




pg.quit()