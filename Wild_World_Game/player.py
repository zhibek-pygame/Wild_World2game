
import pygame
from settings import *

class Player:
    def __init__(self, assets):
        self.x = 150.0
        self.y = float(GROUND_Y - 145)
        self.vy = 0.0
        self.on_ground = True
        self.facing = 1
        self.camera_mode = False
        self.crouching = False
        self.anim_time = 0.0
        self.frame = 0
        self.idle_walk = assets["idle_walk"]
        self.run_jump = assets["run_jump"]
        self.crouch_camera = assets["crouch_camera"]
        self.image = self.idle_walk[0]
        self.rect = self.image.get_rect()
        self.rect.midbottom = (int(self.x), GROUND_Y)

    def update(self, dt, keys, world_width):
        moving = 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            moving -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            moving += 1
        if moving:
            self.facing = moving
        self.crouching = bool(keys[pygame.K_s] or keys[pygame.K_DOWN]) and self.on_ground and not self.camera_mode
        running = bool(keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT])
        speed = RUN_SPEED if running else PLAYER_SPEED
        if self.camera_mode:
            moving = 0
        self.x += moving * speed * dt
        self.x = max(45, min(world_width - 45, self.x))

        if not self.on_ground:
            self.vy += GRAVITY * dt
            self.y += self.vy * dt
            if self.y >= GROUND_Y - 145:
                self.y = GROUND_Y - 145
                self.vy = 0
                self.on_ground = True

        if self.crouching:
            frames = self.crouch_camera[:3]
            self.anim_time += dt
            self.image = frames[int(self.anim_time * 5) % len(frames)]
        elif self.camera_mode:
            self.image = self.crouch_camera[-1]
        elif not self.on_ground:
            self.image = self.run_jump[min(5, len(self.run_jump)-1)]
        elif moving:
            frames = self.run_jump if running else self.idle_walk[2:]
            self.anim_time += dt * (1.45 if running else 1.0)
            self.image = frames[int(self.anim_time * (11 if running else 8)) % len(frames)]
        else:
            self.anim_time += dt
            self.image = self.idle_walk[int(self.anim_time * 2) % 2]

        self.rect = self.image.get_rect()
        self.rect.midbottom = (int(self.x), int(self.y + 145))

    def jump(self):
        if self.on_ground and not self.crouching and not self.camera_mode:
            self.vy = JUMP_SPEED
            self.on_ground = False

    def draw(self, screen, camera_x):
        img = self.image
        if self.facing < 0:
            img = pygame.transform.flip(img, True, False)
        screen.blit(img, (self.rect.x - camera_x, self.rect.y))
