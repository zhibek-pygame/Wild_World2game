
import pygame
from settings import WIDTH, HEIGHT

class Photography:
    def __init__(self):
        self.flash = 0.0
        self.message = ""
        self.message_time = 0.0
        self.last_photo = None

    def shoot(self, player, animals, score, discovered):
        candidates = [a for a in animals if not a.discovered and abs(a.x-player.x) < 430]
        if not candidates:
            self.message = "В кадре нет нового животного"
            self.message_time = 2.0
            return score, discovered, None
        target = min(candidates, key=lambda a: abs(a.x-player.x))
        distance = abs(target.x-player.x)
        points = 100 if distance < 260 else 70
        target.discovered = True
        score += points
        discovered.add(target.species)
        self.flash = 0.18
        self.message = f"ОТЛИЧНЫЙ СНИМОК! +{points}"
        self.message_time = 2.5
        self.last_photo = target
        return score, discovered, target

    def update(self, dt):
        self.flash = max(0, self.flash-dt)
        self.message_time = max(0, self.message_time-dt)

    def draw(self, screen, font, camera_mode):
        if camera_mode:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.rect(overlay, (10,20,12,70), (0,0,WIDTH,HEIGHT))
            screen.blit(overlay, (0,0))
            cx, cy = WIDTH//2, HEIGHT//2-20
            pygame.draw.circle(screen, (255,245,210), (cx,cy), 90, 2)
            pygame.draw.line(screen, (255,245,210), (cx-110,cy), (cx-65,cy), 2)
            pygame.draw.line(screen, (255,245,210), (cx+65,cy), (cx+110,cy), 2)
            pygame.draw.line(screen, (255,245,210), (cx,cy-110), (cx,cy-65), 2)
            pygame.draw.line(screen, (255,245,210), (cx,cy+65), (cx,cy+110), 2)
            hint = font.render("КАМЕРА  •  ЛКМ — СНИМОК  •  F — ВЫЙТИ", True, (255,255,255))
            screen.blit(hint, hint.get_rect(center=(WIDTH//2, HEIGHT-42)))
        if self.flash > 0:
            flash = pygame.Surface((WIDTH,HEIGHT), pygame.SRCALPHA)
            flash.fill((255,255,255,int(180*self.flash/0.18)))
            screen.blit(flash,(0,0))
        if self.message_time > 0:
            box = pygame.Rect(WIDTH//2-220, 110, 440, 48)
            pygame.draw.rect(screen,(67,43,27),box,border_radius=12)
            pygame.draw.rect(screen,(229,187,117),box,2,border_radius=12)
            t=font.render(self.message,True,(255,242,215))
            screen.blit(t,t.get_rect(center=box.center))
