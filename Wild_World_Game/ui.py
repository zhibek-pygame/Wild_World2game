
import pygame
from settings import WIDTH, HEIGHT
from world import LEVELS, ZONE_TITLES

CREAM=(255,239,204); DARK=(57,39,27); GOLD=(218,166,91)

class UI:
    def __init__(self, fonts, assets):
        self.font, self.small, self.big = fonts
        self.avatar = assets["avatar"]
        self.camera_icon = assets["camera_icon"]
        self.panel = assets["quest_panel"]
        self.minimap = assets["minimap"]
        self.show_book = False
        self.show_quiz = False
        self.quiz_answer = None
        self.quiz_index = 0
        self.quiz_feedback = ""

    def panel_box(self, screen, rect, alpha=225):
        s=pygame.Surface((rect.w,rect.h),pygame.SRCALPHA)
        pygame.draw.rect(s,(61,40,27,alpha),(0,0,rect.w,rect.h),border_radius=14)
        pygame.draw.rect(s,(220,174,111,240),(0,0,rect.w,rect.h),2,border_radius=14)
        screen.blit(s,rect.topleft)

    def draw(self, screen, player, score, photo_count, discovered, level_index, zone_index, animals, camera_mode):
        # top left profile
        self.panel_box(screen, pygame.Rect(18,16,300,88), 218)
        av=pygame.transform.smoothscale(self.avatar,(65,65))
        screen.blit(av,(27,26))
        hearts=self.font.render("♥ ♥ ♥",True,(242,65,55))
        screen.blit(hearts,(105,22))
        screen.blit(self.font.render(f"Score: {score}",True,CREAM),(105,58))
        # minimap
        self.panel_box(screen,pygame.Rect(WIDTH-270,16,252,76),210)
        pygame.draw.line(screen,(231,208,159),(WIDTH-252,55),(WIDTH-34,55),4)
        for i in range(5):
            x=WIDTH-250+i*52
            col=(246,194,94) if i==zone_index else (190,170,130)
            pygame.draw.circle(screen,col,(x,55),7)
        pygame.draw.circle(screen,(255,255,255),(WIDTH-250+int(player.x/(1700*5)*208),55),5)
        # quest
        rect=pygame.Rect(WIDTH-300,105,282,104)
        self.panel_box(screen,rect,225)
        title=self.small.render("ТЕКУЩЕЕ ЗАДАНИЕ",True,GOLD)
        screen.blit(title,(rect.x+15,rect.y+12))
        quest=self.small.render(LEVELS[level_index]["mission"],True,CREAM)
        screen.blit(quest,(rect.x+15,rect.y+43))
        status=self.small.render(f"Открыто видов: {len(discovered)}   Фото: {photo_count}",True,(240,218,180))
        screen.blit(status,(rect.x+15,rect.y+73))
        # bottom controls
        self.panel_box(screen,pygame.Rect(18,HEIGHT-58,690,42),190)
        controls="A/D — движение   SHIFT — бег   SPACE — прыжок   S — присесть   F — камера   J — энциклопедия"
        screen.blit(self.small.render(controls,True,CREAM),(30,HEIGHT-47))
        if camera_mode:
            screen.blit(self.camera_icon,(WIDTH-95,HEIGHT-112))
        if self.show_book:
            self.draw_book(screen, discovered, animals)
        if self.show_quiz:
            self.draw_quiz(screen)

    def draw_book(self, screen, discovered, animals):
        rect=pygame.Rect(230,105,820,500)
        self.panel_box(screen,rect,248)
        screen.blit(self.big.render("ЭНЦИКЛОПЕДИЯ ЖИВОТНЫХ",True,CREAM),(rect.x+28,rect.y+22))
        y=rect.y+82
        found=[a for a in animals if a.species in discovered]
        if not found:
            screen.blit(self.font.render("Пока нет открытых животных. Найди их и сфотографируй!",True,CREAM),(rect.x+30,y))
        for a in found[:8]:
            line=f"• {a.name}  |  Среда: {a.habitat}"
            screen.blit(self.font.render(line,True,CREAM),(rect.x+34,y))
            y+=40
            if y>rect.bottom-45: break
        screen.blit(self.small.render("J — закрыть энциклопедию",True,GOLD),(rect.x+28,rect.bottom-38))

    def draw_quiz(self, screen):
        rect=pygame.Rect(330,190,620,340)
        self.panel_box(screen,rect,250)
        screen.blit(self.big.render("МИНИ-ВИКТОРИНА",True,CREAM),(rect.x+28,rect.y+25))
        screen.blit(self.font.render("Где бегемот проводит большую часть дня?",True,CREAM),(rect.x+28,rect.y+105))
        for i, option in enumerate(["A. В воде","B. На деревьях","C. В пустыне"]):
            color=(132,190,120) if self.quiz_answer==i else CREAM
            screen.blit(self.font.render(option,True,color),(rect.x+55,rect.y+160+i*42))
        screen.blit(self.small.render("Нажми 1, 2 или 3. ESC — закрыть",True,GOLD),(rect.x+28,rect.bottom-38))
        if self.quiz_feedback:
            screen.blit(self.font.render(self.quiz_feedback,True,(150,220,150)),(rect.x+350,rect.y+160))
