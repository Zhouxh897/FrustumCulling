from render import Render3D
from camera import Camera
from frustum import *
import sys
import pygame

import matplotlib.pyplot as plt

render = Render3D()
cam = Camera([3, 90, 8, 4, -74, 0], [3, 231, 231, 400, 400])

fs = FrustumCuller(fov=60, aspect_ratio=1, near_plane=10, far_plane=200.0)
camera_pos = np.array([0, 0, 0])
camera_forward = np.array([0, 0, 1])
fs.update_frustum(camera_pos, camera_forward)

building = [
    {"position": [-20, 0, 20], "size": (5, 5, 20)},
    {"position": [20, 0, 20], "size": (5, 5, 20)},
    
    {"position": [-20, -10, 0], "size": (5, 5, 20)},
    {"position": [20, -10, 0], "size": (5, 5, 20)},
    
    {"position": [-20, -20, 20], "size": (5, 5, 20)},
    {"position": [20, -20, 20], "size": (5, 5, 20)},
    
    {"position": [-20, -30, 0], "size": (5, 5, 20)},
    {"position": [20, -30, 0], "size": (5, 5, 20)},
    
    {"position": [-20, -40, 20], "size": (5, 5, 20)},
    {"position": [20, -40, 20], "size": (5, 5, 20)},
    
    {"position": [-20, -50, 0], "size": (5, 5, 20)},
    {"position": [20, -50, 0], "size": (5, 5, 20)},
    
    {"position": [-20, -60, 20], "size": (5, 5, 20)},
    {"position": [20, -60, 20], "size": (5, 5, 20)},
    ]


# 3d plot      
near = np.array([fs.frustum.ntl, fs.frustum.ntr, fs.frustum.nbr, fs.frustum.nbl])
far = np.array([fs.frustum.ftl, fs.frustum.ftr, fs.frustum.fbr, fs.frustum.fbl])
left = np.array([fs.frustum.ntl, fs.frustum.ftl, fs.frustum.fbl, fs.frustum.nbl])
right = np.array([fs.frustum.ntr, fs.frustum.ftr, fs.frustum.fbr, fs.frustum.nbr])
up = np.array([fs.frustum.ntl, fs.frustum.ntr, fs.frustum.ftr, fs.frustum.ftl])
bot = np.array([fs.frustum.nbl, fs.frustum.nbr, fs.frustum.fbr, fs.frustum.fbl])

#pygame
pygame.init()
WIDTH, HEIGHT = 850, 850
WHITE = (255,255,255)
BLACK = (0,0,0)

BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
PURPLE = (128, 0, 128)
YELLOW = (128, 128, 0)

face_color = [WHITE, BLUE, GREEN, RED, PURPLE, YELLOW]

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("INS")

clock = pygame.time.Clock()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    keys = pygame.key.get_pressed()
    
    if keys[pygame.K_a]:
        cam.rx -= 1
        cam.update_rx(cam.rx)
    if keys[pygame.K_d]:
        cam.rx += 1
        cam.update_rx(cam.rx)
    if keys[pygame.K_w]:
        cam.ry -= 1
        cam.update_ry(cam.ry)
    if keys[pygame.K_s]:
        cam.ry += 1
        cam.update_ry(cam.ry)
    if keys[pygame.K_SPACE]:
        cam.rz -= 1
        cam.update_rz(cam.rz)
    if keys[pygame.K_LCTRL]:
        cam.rz += 1
        cam.update_rz(cam.rz)
        
    if keys[pygame.K_UP]:
        cam.pitch += 2
        cam.update_pitch(cam.pitch)
    if keys[pygame.K_DOWN]:
        cam.pitch -= 2
        cam.update_pitch(cam.pitch)
    if keys[pygame.K_LEFT]:
        cam.yaw += 2
        cam.update_yaw(cam.yaw)
    if keys[pygame.K_RIGHT]:
        cam.yaw -= 2
        cam.update_yaw(cam.yaw)
    if keys[pygame.K_q]:
        cam.roll += 2
        cam.update_roll(cam.roll)
    if keys[pygame.K_e]:
        cam.roll -= 2
        cam.update_roll(cam.roll)
        
    screen.fill(BLACK)
    
    for build in building:
        cube = render.gen_cube(build['size'], build['position'])
        cube_after = cam.world2camera(cube.vertices)
        cube.vertices = cube_after
        
        for i in range(6):
            new_poly = fs.poly_cull(list(cube.vertices[cube.faces[i]]))
            if len(new_poly) > 3:
                vertices = cam.camera2image(new_poly)
                pygame.draw.polygon(screen, BLUE, vertices[:-1])
                for j in range(len(vertices) - 1):
                    pygame.draw.line(screen, WHITE, vertices[j], vertices[j+1], 3)
            
    font = pygame.font.Font(None, 36)
    text = font.render(f'yaw: {cam.yaw}, pitch: {cam.pitch}, roll: {cam.roll}, rx: {cam.rx}, ry: {-cam.ry}, rz: {-cam.rz}', True, (255,255,255))   
    screen.blit(text, (10, 10))
    text = font.render(f'ws: move foward/back, ad: move left/right, space/ctrl: move up/down)', True, WHITE)
    screen.blit(text, (10, 760))
    text = font.render(f'up/down: pitch, left/right: yaw, q/e: roll)', True, WHITE)
    screen.blit(text, (10, 720))
      
    pygame.display.flip()
    
    # 控制帧率
    clock.tick(30)
    
    
    
# 退出游戏
pygame.quit()
sys.exit()