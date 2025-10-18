import numpy as np
from numpy import cos, sin, deg2rad
import pygame

class Render3D():
    def __init__(self, cam_params):
        self.faces = np.array([
                [0, 1, 2, 3],  # 后面
                [4, 5, 6, 7],  # 前面
                [0, 1, 5, 4],  # 底面
                [2, 3, 7, 6],  # 顶面
                [0, 3, 7, 4],  # 左面
                [1, 2, 6, 5]   # 右面
            ])

        self.cam_pos = np.array([cam_params[0], cam_params[1], cam_params[2]])
        self.yaw = cam_params[3]
        self.pitch = cam_params[4]
        self.roll = cam_params[5]
    
    def gen_cube(self, lwh, cube_pos):
        (l, w, h) = lwh
        vertices = np.array([
            [-w/2 + cube_pos[0], -l/2 + cube_pos[1], -h/2 + cube_pos[2]],
            [ w/2 + cube_pos[0], -l/2 + cube_pos[1], -h/2 + cube_pos[2]],
            [ w/2 + cube_pos[0],  l/2 + cube_pos[1], -h/2 + cube_pos[2]],
            [-w/2 + cube_pos[0],  l/2 + cube_pos[1], -h/2 + cube_pos[2]],
            [-w/2 + cube_pos[0], -l/2 + cube_pos[1],  h/2 + cube_pos[2]],
            [ w/2 + cube_pos[0], -l/2 + cube_pos[1],  h/2 + cube_pos[2]],
            [ w/2 + cube_pos[0],  l/2 + cube_pos[1],  h/2 + cube_pos[2]],
            [-w/2 + cube_pos[0],  l/2 + cube_pos[1],  h/2 + cube_pos[2]]])
        return vertices
    
    def euler_to_rotation_matrix(self):
        yaw = np.radians(self.yaw)
        pitch = np.radians(self.pitch) 
        roll = np.radians(self.roll)
        
        print(f'[{yaw}, {pitch}, {roll}]')
        
        Rz = np.array([
            [np.cos(roll), -np.sin(roll), 0],
            [np.sin(roll), np.cos(roll), 0],
            [0, 0, 1]
        ])
        
        Ry = np.array([
            [np.cos(yaw), 0, np.sin(yaw)],
            [0, 1, 0],
            [-np.sin(yaw), 0, np.cos(yaw)]
        ])
        
        Rx = np.array([
            [1, 0, 0],
            [0, np.cos(pitch), -np.sin(pitch)],
            [0, np.sin(pitch), np.cos(pitch)]
        ])
        
        return Rz @ Ry @ Rx

    def cal_cube(self, vertices, center = [400, 300]):
        R = self.euler_to_rotation_matrix()
        t = -R @ self.cam_pos
        
        transformed_vertices = []
        T = np.eye(4)
        T[:3, :3] = R
        T[:3, 3] = t
        for vert in vertices:
            vert = np.append(vert, 1)
            pc = T @ vert
            z = pc[2]
            x = pc[0] / z
            y = pc[1] / z
            transformed_vertices.append([x * 100 + center[0], y * 100 + center[1], z])
        transformed_vertices = np.array(transformed_vertices)
        
        face_depths = []
        for face in self.faces:
            z_sum = 0
            for vertex_idx in face:
                rotated = transformed_vertices[vertex_idx]
                z_sum += rotated[2]
            face_depths.append(z_sum / len(face))
        sorted_faces = sorted(zip(self.faces, face_colors, face_depths), key=lambda x: x[2], reverse=True)
        
        return transformed_vertices, sorted_faces

# 初始化 Pygame
pygame.init()

# 设置窗口尺寸
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("摄像机绕原点旋转")

# 立方体的边
edges = [
    (0, 1), (1, 2), (2, 3), (3, 0),  # 后面
    (4, 5), (5, 6), (6, 7), (7, 4),  # 前面
    (0, 4), (1, 5), (2, 6), (3, 7)   # 连接前后
]

def render_cube(transformed_vertices, sorted_faces):
    # 绘制面
    for face, color, depth in sorted_faces:
        points = [transformed_vertices[i][:2] for i in face]
        pygame.draw.polygon(screen, color, points)
    
    # # 绘制边
    for edge in edges:
        points = [transformed_vertices[edge[0]][:2], transformed_vertices[edge[1]][:2]]
        pygame.draw.line(screen, WHITE, points[0], points[1], 2)

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (255, 0, 255)
CYAN = (0, 255, 255)
face_colors = [RED, GREEN, BLUE, YELLOW, PURPLE, CYAN]

# 创建多个静止的立方体（在世界坐标系中的位置）
cubes = [
    {"position": [0, 0, 0], "size": (2, 2, 2)},      # 中心大立方体
    {"position": [4, 0, 0], "size": (1, 1, 1)},      # 右边立方体
    {"position": [-5, 0, 0], "size": (1, 1, 1)},     # 左边立方体
    {"position": [0, 6, 0], "size": (1, 1, 1)},      # 上边立方体
    {"position": [0, -7, 0], "size": (1, 1, 1)},     # 下边立方体
    {"position": [0, 0, 6], "size": (1, 1, 1)},      # 前边立方体
    {"position": [0, 0, -5], "size": (1, 1, 1)},     # 后边立方体
]

# 摄像机参数
camera_radius = 8  # 摄像机绕原点旋转的半径
camera_height = 2  # 摄像机高度
camera_angle = 0   # 摄像机角度

# 旋转模式
rotation_mode = "orbit"  # orbit: 轨道旋转, fixed: 固定视角

# 时钟对象
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)

cam_param = [0, 0, 1000, 0, 0, 0]
render = Render3D(cam_param)

# 主循环
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
    keys = pygame.key.get_pressed()
    
    if keys[pygame.K_UP]:
        render.pitch -= 1
    if keys[pygame.K_DOWN]:
        render.pitch += 1
    if keys[pygame.K_LEFT]:
        render.yaw -= 1
    if keys[pygame.K_RIGHT]:
        render.yaw += 1
    if keys[pygame.K_q]:
        render.roll -= 1
    if keys[pygame.K_e]:
        render.roll += 1
    
    # 清屏
    screen.fill(BLACK)
    cube_pos = [0, 0, 0]
    cube = render.gen_cube((10, 100, 100), cube_pos)
    transformed_vertices, sorted_faces = render.cal_cube(cube)
    print(transformed_vertices)

    # print(transformed_vertices)
    render_cube(transformed_vertices, sorted_faces)
    
    # 显示信息
    mode_text = font.render(f"Mode: {rotation_mode} (SPACE to toggle)", True, WHITE)
    screen.blit(mode_text, (10, 10))
    
    angle_text = font.render(f"Camera Angle: ({cam_param[0]}°, {cam_param[1]}°, {cam_param[2]}°)", True, WHITE)
    screen.blit(angle_text, (10, 50))
    
    pos_text = font.render(f"Camera Pos: ({cam_param[3]:.1f}, {cam_param[4]:.1f}, {cam_param[5]:.1f})", True, WHITE)
    screen.blit(pos_text, (10, 90))
    
    # 更新显示
    pygame.display.flip()
    
    # 控制帧率
    clock.tick(60)

# 退出 Pygame
pygame.quit()