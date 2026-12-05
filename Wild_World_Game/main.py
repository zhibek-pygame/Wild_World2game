
import pygame, sys, os
from settings import *
from player import Player
from camera import Camera
from world import World, LEVELS, ZONE_TITLES
from animals import Animal, ANIMAL_INFO
from photography import Photography
from ui import UI

pygame.init()
pygame.display.set_caption(TITLE)
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

def load_img(path, size=None):
    img=pygame.image.load(path).convert_alpha()
    if size: img=pygame.transform.smoothscale(img,size)
    return img

def split_strip(path, frames, frame_h=None):
    sheet=pygame.image.load(path).convert_alpha()
    fw=sheet.get_width()//frames
    h=frame_h or sheet.get_height()
    out=[]
    for i in range(frames):
        frame=sheet.subsurface((i*fw,0,fw,h)).copy()
        # Trim transparent margins but keep consistent visual size.
        box=frame.get_bounding_rect()
        if box.width and box.height:
            frame=frame.subsurface(box).copy()
        out.append(pygame.transform.smoothscale(frame,(max(42, int(frame.get_width()*1.0)), max(65,int(frame.get_height()*1.0)))))
    return out

art="assets/art"
assets={}
assets["idle_walk"]=split_strip(f"{art}/player_idle_walk_strip.png",9)
assets["run_jump"]=split_strip(f"{art}/player_run_jump_strip.png",9)
assets["crouch_camera"]=split_strip(f"{art}/player_crouch_camera_strip.png",5,105)
assets["avatar"]=pygame.image.load(f"{art}/ui_avatar_hearts_score.png").convert_alpha().subsurface((0,0,125,125)).copy()
assets["camera_icon"]=load_img(f"{art}/ui_camera_icon.png",(70,60))
assets["quest_panel"]=load_img(f"{art}/ui_quest_panel.png",(250,120))
assets["minimap"]=load_img(f"{art}/ui_minimap.png",(210,120))
assets["platforms"]=[load_img(f"{art}/object_ground_platform_{i}.png") for i in range(1,6)]
assets["objects"]={
    "tree":load_img(f"{art}/object_acacia_tree.png"),
    "bridge":load_img(f"{art}/object_bridge.png"),
    "camp":load_img(f"{art}/object_camp_props.png"),
    "grass":load_img(f"{art}/object_grass_clumps.png"),
    "rocks":load_img(f"{art}/object_rock_pile.png"),
    "water":load_img(f"{art}/object_river_water.png"),
    "cliff":load_img(f"{art}/object_rock_cliff.png"),
    "sign":load_img(f"{art}/object_signpost.png"),
    "tent":load_img(f"{art}/object_tent.png"),
    "tower":load_img(f"{art}/object_watchtower.png"),
    "waterfall":load_img(f"{art}/object_waterfall_rocks.png"),
}
animal_names=["giraffe","zebra","elephant","gazelle","monkey","leopard","hippo","crocodile","flamingo","parrot","lion","rhino","baboon","eagle","turtle","wildebeest"]
animal_images={name:load_img(f"{art}/animal_{name}.png") for name in animal_names}

world=World(assets)
player=Player(assets)
camera=Camera(world.width)
photo=Photography()
font=pygame.font.SysFont("arial",22,bold=True)
small=pygame.font.SysFont("arial",17,bold=True)
big=pygame.font.SysFont("arial",29,bold=True)
ui=UI((font,small,big),assets)

# Five connected biomes; three missions group them into levels.
placements=[
    ("giraffe",520,0,1.0),("zebra",1050,0,0.78),("elephant",1420,0,0.9),
    ("monkey",2070,1,0.85),("leopard",2850,1,0.9),
    ("hippo",3650,2,0.9),("flamingo",4300,2,0.9),("crocodile",4850,2,0.85),("parrot",5100,2,0.8),
    ("lion",6200,3,1.0),("rhino",6900,3,0.95),("baboon",7550,3,0.9),
    ("eagle",8550,4,0.9),("turtle",9000,4,0.85),("wildebeest",9400,4,0.85)
]
animals=[]
for species,x,zone,scale in placements:
    im=animal_images[species]
    w,h=im.get_size()
    im=pygame.transform.smoothscale(im,(int(w*scale),int(h*scale)))
    animals.append(Animal(species,x,GROUND_Y-4,im,ZONE_TITLES[zone]))

score=0
discovered=set()
level_index=0
photo_count=0
level_photo_start=0
running=True
toast="Добро пожаловать в WILD WORLD! Найди животных и сфотографируй их."
toast_timer=5.0
finished=False

def current_level_photos():
    return photo_count-level_photo_start

def draw_toast():
    global toast_timer
    if toast_timer>0:
        r=pygame.Rect(250,HEIGHT-115,780,42)
        pygame.draw.rect(screen,(62,42,28),r,border_radius=12)
        pygame.draw.rect(screen,(222,177,115),r,2,border_radius=12)
        t=small.render(toast,True,(255,240,210))
        screen.blit(t,t.get_rect(center=r.center))

def draw_end():
    screen.fill((36,29,22))
    title=big.render("EXPEDITION COMPLETED!",True,(255,220,150))
    screen.blit(title,title.get_rect(center=(WIDTH//2,170)))
    lines=[f"Открыто животных: {len(discovered)} / {len(placements)}",f"Сделано фотографий: {photo_count}",f"Итоговый счёт: {score}","Ты завершила исследовательскую экспедицию!","Нажми ESC, чтобы выйти."]
    for i,line in enumerate(lines):
        t=font.render(line,True,(255,239,210))
        screen.blit(t,t.get_rect(center=(WIDTH//2,260+i*55)))

while running:
    dt=min(clock.tick(FPS)/1000,0.035)
    for event in pygame.event.get():
        if event.type==pygame.QUIT:
            running=False
        if event.type==pygame.KEYDOWN:
            if finished:
                if event.key==pygame.K_ESCAPE: running=False
            elif ui.show_quiz:
                if event.key==pygame.K_ESCAPE:
                    ui.show_quiz=False
                elif event.key in (pygame.K_1,pygame.K_2,pygame.K_3):
                    if event.key==pygame.K_1:
                        ui.quiz_feedback="Верно! +50 очков"
                        score+=50
                    else:
                        ui.quiz_feedback="Попробуй ещё раз"
                    if event.key==pygame.K_1:
                        ui.show_quiz=False
            elif ui.show_book:
                if event.key==pygame.K_j or event.key==pygame.K_ESCAPE:
                    ui.show_book=False
            else:
                if event.key==pygame.K_SPACE:
                    player.jump()
                elif event.key==pygame.K_f:
                    player.camera_mode=not player.camera_mode
                elif event.key==pygame.K_j:
                    ui.show_book=True
                elif event.key==pygame.K_e:
                    if current_level_photos()>=LEVELS[level_index]["goal"]:
                        if level_index<2:
                            level_index+=1
                            level_photo_start=photo_count
                            toast=f"УРОВЕНЬ ОТКРЫТ: {LEVELS[level_index]['name']}"
                            toast_timer=3.5
                            player.x=[150,3450,5200][level_index]
                            player.camera_mode=False
                        else:
                            finished=True
                    else:
                        toast=f"Сначала сделай ещё фото: {current_level_photos()}/{LEVELS[level_index]['goal']}"
                        toast_timer=3
                elif event.key==pygame.K_q:
                    ui.show_quiz=True
                    ui.quiz_feedback=""
        if event.type==pygame.MOUSEBUTTONDOWN and event.button==1 and player.camera_mode and not finished:
            score,discovered,target=photo.shoot(player,animals,score,discovered)
            if target:
                photo_count+=1
                toast=f"Открыто: {target.name}! Нажми J, чтобы прочитать энциклопедию."
                toast_timer=3.5

    if not finished:
        keys=pygame.key.get_pressed()
        if not ui.show_book and not ui.show_quiz:
            player.update(dt,keys,world.width)
        for animal in animals:
            animal.update(dt)
        camera.update(player.x,WIDTH)
        photo.update(dt)
        toast_timer=max(0,toast_timer-dt)

        world.draw(screen,camera.x)
        # Place animals in front of the scenic background and behind the player.
        for animal in animals:
            if camera.x-250<animal.x<camera.x+WIDTH+250:
                animal.draw(screen,camera.x)
        player.draw(screen,camera.x)
        zone=world.zone_index(player.x)
        ui.draw(screen,player,score,photo_count,discovered,level_index,zone,animals,player.camera_mode)
        photo.draw(screen,small,player.camera_mode)
        draw_toast()
        # Zone and level label.
        label=small.render(f"{LEVELS[level_index]['name']}  •  {ZONE_TITLES[zone]}",True,(255,242,210))
        screen.blit(label,(WIDTH//2-label.get_width()//2,18))
        # Mission gate prompt when near the end of the current level.
        level_end=[ZONE_WIDTH*2-100,ZONE_WIDTH*3-100,world.width-120][level_index]
        if abs(player.x-level_end)<260:
            prompt="E — продолжить экспедицию" if current_level_photos()>=LEVELS[level_index]["goal"] else "Сделай нужные фотографии, чтобы открыть путь"
            t=small.render(prompt,True,(255,250,225))
            screen.blit(t,t.get_rect(center=(WIDTH//2,HEIGHT-145)))
        if keys[pygame.K_q] and not ui.show_quiz:
            pass
    else:
        draw_end()
    pygame.display.flip()

pygame.quit()
sys.exit()
