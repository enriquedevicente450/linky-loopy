import pygame as pg
import random
import math
import sys
import os

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)



# Initialize Pygame
pg.init()

pg.display.set_caption("loopy linky")

resolution_coefficient = 50
w, h = 16 * resolution_coefficient, 9 * resolution_coefficient
screen = pg.display.set_mode((w, h))
fullscreen = False

darken_color_amount = 75

W,H = screen.get_width(), screen.get_height()
center = (W//2, H//2)

title_font = pg.font.Font(resource_path("assets/MolganRegular_FONT.otf"), 100)
text_font = pg.font.SysFont(None, 150)

clock = pg.time.Clock()
frame_counter = 0

# Set up the game window
class Background:
    def __init__(self, starting_color):
        self.starting_color = starting_color
        self.background_color = starting_color
    
    def smooth_color_change(self, frame):
        self.background_color = tuple([round(i * (math.sin(0.01*frame - (2/3) * j*math.pi)+4)/5) for j,i in list(enumerate(self.starting_color))])
    
    def update(self):
        screen.fill(self.background_color)

class UI:
    def __init__(self):
        self.screen = screen
        self.scale = 1.23
        
        
        #UI OBJECTS
        self.play_button_white = pg.image.load(resource_path("assets/play_button.png")).convert_alpha()
        self.redo_button_white = pg.image.load(resource_path("assets/redo_button.png")).convert_alpha()
        self.home_button_white = pg.image.load(resource_path("assets/home_button.png")).convert_alpha()

        def scale_image(img):
            w, h = img.get_size()
            return pg.transform.smoothscale(img, (int(w * self.scale), int(h * self.scale)))

        self.play_button_white = scale_image(self.play_button_white)
        self.redo_button_white = scale_image(self.redo_button_white)
        self.home_button_white = scale_image(self.home_button_white)

    def draw_end_level_screen(self, outline_color, icon_color):


        button_size = 66
        self.play_button_rect = pg.Rect(W // 2 + 100 - button_size / 2, H // 2 + 50, button_size, button_size)
        self.redo_button_rect = pg.Rect(W // 2 - button_size / 2 , H // 2 + 50, button_size, button_size)
        self.home_button_rect = pg.Rect(W // 2 - 100 - button_size / 2, H // 2 + 50, button_size, button_size)

        
        self.play_button_image = self.play_button_white.copy()
        self.redo_button_image = self.redo_button_white.copy()
        self.home_button_image = self.home_button_white.copy()
        
        
        if not self.play_button_rect.collidepoint(pg.mouse.get_pos()):
            self.play_button_image.fill(icon_color, special_flags=pg.BLEND_RGBA_MULT)
        if not self.redo_button_rect.collidepoint(pg.mouse.get_pos()):
            self.redo_button_image.fill(icon_color, special_flags=pg.BLEND_RGBA_MULT)
        if not self.home_button_rect.collidepoint(pg.mouse.get_pos()):
            self.home_button_image.fill(icon_color, special_flags=pg.BLEND_RGBA_MULT)
        
        # Create icon rects once (centered inside buttons)
        self.play_icon_rect = self.play_button_image.get_rect(center=self.play_button_rect.center)
        self.redo_icon_rect = self.redo_button_image.get_rect(center=self.redo_button_rect.center)
        self.home_icon_rect = self.home_button_image.get_rect(center=self.home_button_rect.center)
        
        # Draw rounded outlines
        pg.draw.rect(self.screen, outline_color, self.play_button_rect, border_radius=6)
        pg.draw.rect(self.screen, outline_color, self.redo_button_rect, border_radius=6)
        pg.draw.rect(self.screen, outline_color, self.home_button_rect, border_radius=6)

        # Draw icons
        self.screen.blit(self.play_button_image, self.play_icon_rect)
        self.screen.blit(self.redo_button_image, self.redo_icon_rect)
        self.screen.blit(self.home_button_image, self.home_icon_rect)
        
        text_surface = text_font.render("Level Done!", True, outline_color) 
        screen.blit(text_surface, (W/2 - 275, H/2 - 100))
        
    def click(self, event):
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            if self.play_button_rect.collidepoint(event.pos):
                return "play"
            if self.redo_button_rect.collidepoint(event.pos):
                return "redo"
            if self.home_button_rect.collidepoint(event.pos):
                return "home"
        return None

# Create main objects
line_sprite = pg.image.load(resource_path("assets/line.png")).convert_alpha()
corner_sprite = pg.image.load(resource_path("assets/corner.png")).convert_alpha()
dead_end_sprite = pg.image.load(resource_path("assets/end.png")).convert_alpha()
tri_corner_sprite = pg.image.load(resource_path("assets/tri_corner.png")).convert_alpha()
quad_corner_sprite = pg.image.load(resource_path("assets/quad_corner.png")).convert_alpha()


#ROTATED OBJECTS
end_right = pg.transform.rotate(dead_end_sprite, 90)
end_down = dead_end_sprite
corner_up_right = pg.transform.rotate(corner_sprite, 90)
end_left = pg.transform.rotate(dead_end_sprite, 270)
line_horiz = pg.transform.rotate(line_sprite, 90)
corner_right_down = corner_sprite
tri_corner_down = pg.transform.rotate(tri_corner_sprite, 90)
end_up = pg.transform.rotate(dead_end_sprite, 180)
corner_up_left = pg.transform.rotate(corner_sprite, 180)
line_vert = line_sprite
tri_corner_right = pg.transform.rotate(tri_corner_sprite, 180)
corner_left_down = pg.transform.rotate(corner_sprite, 270)
tri_corner_up = pg.transform.rotate(tri_corner_sprite, 270)
tri_corner_left = tri_corner_sprite
all_nodes = quad_corner_sprite
blank = pg.Surface(all_nodes.get_size(), pg.SRCALPHA)



class Levels:
    def __init__(self):
        self.current_level = 1
        self.sprite_width, self.sprite_height = all_nodes.get_size()
        self.image_codes = [None, corner_sprite, line_sprite, tri_corner_sprite, quad_corner_sprite, dead_end_sprite]
        self.rotated_codes = ["0000", "0001", "0010", "0011","0100", "0101", "0110", "0111","1000", "1001", "1010", "1011","1100", "1101", "1110", "1111"]
    
        self.codes_set = set(self.rotated_codes)
        self.one_bit1 = set(["1000", "1001", "1010", "1011","1100", "1101", "1110", "1111"])
        self.one_bit2 = set(["0100", "0101", "0110", "0111","1100", "1101", "1110", "1111"])
        self.one_bit3 = set(["0010", "0011", "0110", "0111","1010", "1011", "1110", "1111"])
        self.one_bit4 = set(["0001", "0011", "0101", "0111","1001", "1011", "1101", "1111"])

        self.zero_bit1 = self.codes_set - self.one_bit1
        self.zero_bit2 = self.codes_set - self.one_bit2
        self.zero_bit3 = self.codes_set - self.one_bit3
        self.zero_bit4 = self.codes_set - self.one_bit4

        self.tiles = {"0000": blank,"0001": end_left,"0010": end_down,"0011": corner_left_down,"0100": end_right,"0101": line_horiz,"0110": corner_right_down,"0111": tri_corner_up,"1000": end_up,"1001": corner_up_left,"1010": line_vert,"1011": tri_corner_right,"1100": corner_up_right,"1101": tri_corner_down,"1110": tri_corner_left,"1111": all_nodes, "----": blank}

        
    def create_level(self, width, height):
        self.level = [["0000" if i in (0, height+1) or j in (0, width+1) else "----" for j in range(width+2)]for i in range(height+2)]
        for j in range(height):
            for i in range(width):
                allowed_tiles = self.codes_set

                if self.level[j][i+1][2] == "1":
                    allowed_tiles = allowed_tiles & self.one_bit1
                elif self.level[j][i+1][2] == "0":
                    allowed_tiles = allowed_tiles & self.zero_bit1

                if self.level[j+1][i][1] == "1":
                    allowed_tiles = allowed_tiles & self.one_bit4
                elif self.level[j+1][i][1] == "0":
                    allowed_tiles = allowed_tiles & self.zero_bit4

                if self.level[j+1][i+2][3] == "1":
                    allowed_tiles = allowed_tiles & self.one_bit2
                elif self.level[j+1][i+2][3] == "0":
                    allowed_tiles = allowed_tiles & self.zero_bit2

                if self.level[j+2][i+1][0] == "1":
                    allowed_tiles = allowed_tiles & self.one_bit3
                elif self.level[j+2][i+1][0] == "0":
                    allowed_tiles = allowed_tiles & self.zero_bit3

                allowed_tiles = list(allowed_tiles)

                # APPLUY WEIGHT TO SPECIFIC WANTED TILES 
                for tile in allowed_tiles.copy():
                    if tile not in ["0001","0010","0100","1000"]:  #give less weight to less wanted tiled
                        allowed_tiles.append(tile)
                if "0000" in allowed_tiles:
                    allowed_tiles.extend(["0000","0000"])  #add weight to more wanted tiles

                    
                self.level[j+1][i+1] = random.choice(allowed_tiles)

        return self.level
    
    def scramble_level(self, level_code):
        self.scramble_map = [[] for i in range(len(level_code))]
        self.scrambled_level_code = level_code
        for y in range(len(level_code)):
            for x in range(len(level_code[y])):
                if level_code[y][x] == "0000" or level_code[y][x] == "1111":
                    rot = 0
                    self.scramble_map[y].append(rot)
                elif level_code[y][x] == "1010" or level_code[y][x] == "0101":
                    rot = random.choice([0,1])
                    self.scramble_map[y].append(rot)
                else:
                    rot = random.choice([0,1,2,3])
                    self.scramble_map[y].append(rot)
                
        return self.scramble_map
    
    def apply_scramble(self, solved_level, scramble_map):
        scrambled_level =  [row[:] for row in solved_level]
        for i in range(len(scramble_map)):
            for j in range(len(scramble_map[i])):
                scrambled_level[i][j] = scrambled_level[i][j][scramble_map[i][j]:] + scrambled_level[i][j][:scramble_map[i][j]]
        return scrambled_level
    
    def get_level(self,level):
        self.current_level = level
        
        if level <=last_level:
            self.solved_level = self.create_level(level+3,level+3)
        else: 
            self.solved_level = self.create_level(last_level+3,last_level+3)
        
        
        self.resolution = (len(self.solved_level[0]), len(self.solved_level))
        self.tile_size = min((W-2*40)/(self.resolution[0] * self.sprite_width), (H-2*40)/(self.resolution[1] * self.sprite_height))
        
        return self.solved_level
    
    def update_level_display(self, level_code):
        x, y = 0,0
        self.rect_list = []
        self.tile_height, self.tile_width = (self.sprite_height-2) * self.tile_size, (self.sprite_width-2) * self.tile_size    #-2 to avoid gaps between tiles
        starting_pos = (W//2 - self.tile_width * self.resolution[0]/2, H//2 - self.tile_height * self.resolution[1]/2)
        
        for i in level_code:
            for j in i:
                rotated = pg.transform.scale(self.tiles[j], (self.sprite_width * self.tile_size, self.sprite_height * self.tile_size))
                
                screen.blit(rotated, (starting_pos[0] + self.tile_width * x, starting_pos[1] + self.tile_width * y))
                
                tile_rect = pg.Rect(starting_pos[0] + self.tile_width * x, starting_pos[1] + self.tile_height * y, self.tile_width, self.tile_height)
                self.rect_list.append((tile_rect, x, y))
                
                #pg.draw.rect(screen, (255, 0, 0), tile_rect, 1)
                
                x += 1
            x = 0
            y +=1
    
    def check_level_done(self, current_level):
        for i in range(len(current_level)-1):
            if i == 0:
                continue
            for j in range(len(current_level)-1):
                if i == 0:
                    continue
    
                node = current_level[i][j]
                if (
                        node[0] != current_level[i-1][j][2] or
                        node[1] != current_level[i][j+1][3] or
                        node[2] != current_level[i+1][j][0] or
                        node[3] != current_level[i][j-1][1]):
    
                    return False
        return True
    
    def is_level_solved(self,solved_scramble_code, current_scramble_code):
        if solved_scramble_code == current_scramble_code:
            return True
        elif self.check_level_done(current_scramble_code):
            return True
        else:
            #print(current_scramble_code)
            return False
    
    def update_text(self, moves, level):
        moves_text_surface = text_font.render(str(moves), True, (max(background.background_color[0] - darken_color_amount, 0), max(background.background_color[1] - darken_color_amount, 0), max(background.background_color[2] - darken_color_amount, 0))) 
        screen.blit(moves_text_surface, (W-200, H-100))
        
        level_text_surface = text_font.render(str(level), True, (max(background.background_color[0] - darken_color_amount, 0), max(background.background_color[1] - darken_color_amount, 0), max(background.background_color[2] - darken_color_amount, 0))) 
        screen.blit(level_text_surface, (20, H-100))
            
        
        
def circle_anim(pos, radius, color):
    pg.draw.circle(screen, color, pos, radius)

level = Levels()

def new_level(level_num):
    global current_level_number, solved_current_level, scramble, current_level, moves, min_moves
    
    current_level_number = level_num   #e.g. 1
    solved_current_level = level.get_level(current_level_number)   #e.g. [['0110', '0011'], ['1100', '1001']] -> should not change when updated
    scramble = level.scramble_level(solved_current_level)  #e.g. [[1, 0], [2, 0]]  -> OG scramble, not updated
    current_level = level.apply_scramble(solved_current_level, scramble)  #e.g. [['1100', '1100'], ['0110', '1001']]
    moves = 0
    min_moves = sum((4 - j) % 4 for i in scramble for j in i)  #e.g. 12 -> minimum possible moves to solve  (not works for lines)

def end_level_anim(color, next_color):
    global pos, pos_getter, radius1, radius2, next_level, redo
    if pos_getter == 1:
        pos = pg.mouse.get_pos()
        pos_getter = 0
    if radius1 < W/2:
        radius1 += 10
    else:
        if radius2 < math.sqrt(W**2+H**2):
            radius2 += 10
            radius1 += 10
        else:
            if next_level or redo:
                radius1 = 0
                radius2 = 0
                pos_getter = 1
                if next_level:
                    new_level((current_level_number + 1) % (last_level+1))
                    next_level = False
                elif redo:
                    new_level(current_level_number)
                    redo = False
            else:
                ui.draw_end_level_screen((max(next_color[0] - darken_color_amount, 0), max(next_color[1]- darken_color_amount, 0), max(next_color[2] - darken_color_amount, 0)), next_color)
                if ui.click(event) == "play":
                    next_level = True
                elif ui.click(event) == "redo":
                    redo = True
                


background = Background((255,255,255))
ui = UI()

last_level = 100
new_level(0)

pos = (0,0)
radius1, radius2 = 0, 0
pos_getter = 1
color = (max(background.background_color[0] - darken_color_amount, 0), max(background.background_color[1] - darken_color_amount, 0), max(background.background_color[2] - darken_color_amount, 0))
next_color = tuple([round(i * (math.sin(0.01*current_level_number * 100 - (2/3) * j*math.pi)+4)/5) for j,i in list(enumerate([255,255,255]))])
next_level, redo = False, False

# Game loop
running = True
while running:
    dt = clock.tick(60) / 1000
    keys = pg.key.get_pressed()
    background.update()

    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False
            
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_q:
                pg.quit()
            if event.key == pg.K_n:
                next_level = True
                
            elif event.key == pg.K_RIGHT or event.key == pg.K_SPACE:
                if radius1 == 0 and radius2 == 0:
                    new_level((current_level_number + 1) % (last_level+1))
                
            elif event.key == pg.K_LEFT:
                if radius1 == 0 and radius2 == 0:
                    new_level((current_level_number - 1) % (last_level+1))
                
            elif event.key == pg.K_f:
                if radius1 == 0 and radius2 == 0:
                    
                    if not fullscreen:
                        screen = pg.display.set_mode((0, 0), pg.FULLSCREEN)
                        W,H = screen.get_width(), screen.get_height()
                        new_level(current_level_number)
                        fullscreen = True
                    else:
                        screen = pg.display.set_mode((w, h))
                        W,H = screen.get_width(), screen.get_height()
                        new_level(current_level_number)
                        fullscreen = False
                
        elif event.type == pg.MOUSEBUTTONDOWN:
            for tile_rect, x, y in level.rect_list:
                if tile_rect.collidepoint(pg.mouse.get_pos()):
                    if not level.is_level_solved(solved_current_level,current_level):
                        current_level[y][x] = current_level[y][x][1:] + current_level[y][x][:1]
                        moves += 1
                        min_moves -= 1
            
    
    circle_color1 = tuple([round(i * (math.sin(0.01*frame_counter+50 - (2/3) * j*math.pi)+4)/5) for j,i in list(enumerate((255,255,255)))])
    circle_color2 = tuple([round(i * (math.sin(0.01*frame_counter - (2/3) * j*math.pi)+4)/5) for j,i in list(enumerate((255,255,255)))])
    
    circle_anim(pos, radius1, (max(circle_color1[0] - darken_color_amount, 0), max(circle_color1[1]- darken_color_amount, 0), max(circle_color1[2] - darken_color_amount, 0)))
    level.update_level_display(current_level)
    level.update_text(moves, current_level_number+1)
    circle_anim(pos, radius2, circle_color2)
    
    background.smooth_color_change(frame_counter)
    
    if level.is_level_solved(solved_current_level,current_level):
        end_level_anim(circle_color2, circle_color1)
            
    frame_counter += 1
    pg.display.update()

pg.quit()



