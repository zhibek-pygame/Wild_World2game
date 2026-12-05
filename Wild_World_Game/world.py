
import pygame
from settings import *

LEVELS = [
    {"name":"THE LIVING SAVANNA", "zones":[0,1], "goal":2, "mission":"Найди и сфотографируй 2 вида животных"},
    {"name":"THE SECRET RIVER", "zones":[2], "goal":2, "mission":"Исследуй реку: сфотографируй 2 вида"},
    {"name":"THE WILD KINGDOM", "zones":[3,4], "goal":2, "mission":"Найди льва и ещё один вид животных"},
]
ZONE_FILES = ["savanna.png","forest.png","river.png","rocks.png","camp.png"]
ZONE_TITLES = ["Саванна","Лес акаций","Река","Скалистая местность","Лагерь"]

class World:
    def __init__(self, assets):
        self.backgrounds = [pygame.image.load(f"assets/backgrounds/{f}").convert() for f in ZONE_FILES]
        self.platforms = assets["platforms"]
        self.objects = assets["objects"]
        self.width = ZONE_WIDTH * 5
        self.decor = []
        for i in range(5):
            base = i * ZONE_WIDTH
            if i == 0:
                self.decor += [("tree", base+250, 465, 0.95), ("sign", base+1150, 470, 0.72)]
            elif i == 1:
                self.decor += [("tree", base+350, 470, 0.75), ("tree", base+1150, 470, 0.7), ("rocks", base+800, 500, 0.8)]
            elif i == 2:
                self.decor += [("waterfall", base+300, 465, 0.95), ("bridge", base+850, 515, 1.15), ("water", base+650, 555, 1.6)]
            elif i == 3:
                self.decor += [("cliff", base+350, 480, 1.3), ("rocks", base+1050, 510, 1.0)]
            else:
                self.decor += [("tent", base+550, 490, 1.1), ("tower", base+1000, 470, 0.85), ("camp", base+760, 540, 0.9)]

    def zone_index(self, x):
        return max(0, min(4, int(x // ZONE_WIDTH)))

    def level_index(self, x):
        z = self.zone_index(x)
        return 0 if z <= 1 else (1 if z == 2 else 2)

    def draw(self, screen, camera_x):
        zone_start = max(0, int(camera_x // ZONE_WIDTH))
        zone_end = min(4, int((camera_x + WIDTH) // ZONE_WIDTH) + 1)
        for i in range(zone_start, zone_end + 1):
            x = i * ZONE_WIDTH - camera_x
            screen.blit(pygame.transform.smoothscale(self.backgrounds[i], (ZONE_WIDTH, HEIGHT)), (x, 0))
            # soft horizon and terrain
            pygame.draw.rect(screen, (74, 55, 36), (x, GROUND_Y, ZONE_WIDTH, HEIGHT-GROUND_Y))
            pygame.draw.rect(screen, (74, 107, 43), (x, GROUND_Y-13, ZONE_WIDTH, 17))
            pygame.draw.line(screen, (177, 151, 83), (x, GROUND_Y-13), (x+ZONE_WIDTH, GROUND_Y-13), 3)

        for kind, x, y, scale in self.decor:
            if camera_x - 350 < x < camera_x + WIDTH + 350:
                img = self.objects[kind]
                w, h = int(img.get_width()*scale), int(img.get_height()*scale)
                img2 = pygame.transform.smoothscale(img, (w,h))
                screen.blit(img2, (int(x-camera_x-w/2), int(y-h)))
        # Ground texture tiles.
        tile = self.platforms[0]
        tw, th = tile.get_size()
        for x in range(-int(camera_x)%tw - tw, WIDTH+tw, tw):
            screen.blit(tile, (x, GROUND_Y-12))
        # Level separators and gates.
        for boundary in (ZONE_WIDTH*2, ZONE_WIDTH*3, ZONE_WIDTH*5):
            sx = boundary-camera_x
            if -30 < sx < WIDTH+30:
                pygame.draw.line(screen, (244,211,150), (sx, 410), (sx, GROUND_Y-20), 3)
                pygame.draw.polygon(screen, (102,67,38), [(sx-20,410),(sx+20,410),(sx,380)])
