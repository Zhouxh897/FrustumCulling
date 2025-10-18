import numpy as np

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (255, 0, 255)
CYAN = (0, 255, 255)
face_colors = [RED, GREEN, BLUE, YELLOW, PURPLE, CYAN]

class Cube():
    def __init__(self, vertices, faces):
        self.vertices = vertices
        self.faces = []
        self.face_colors = []
        self.face_depths = []
        for face, color, depth in faces:
            self.faces.append(face)
            self.face_colors.append(color)
            self.face_depths.append(depth)

class Render3D():
    def __init__(self):
        self.faces = np.array([
                [0, 1, 2, 3],
                [4, 5, 6, 7],
                [0, 1, 5, 4],
                [2, 3, 7, 6],
                [0, 3, 7, 4],
                [1, 2, 6, 5] 
            ])
    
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
        
        sorted_faces = self.cal_cube_faces(vertices)
        return Cube(vertices, sorted_faces)

    def cal_cube_faces(self, vertices):
        face_depths = []
        for face in self.faces:
            z_sum = 0
            for vertex_idx in face:
                rotated = vertices[vertex_idx]
                z_sum += rotated[2]
            face_depths.append(z_sum / len(face))
        sorted_faces = sorted(zip(self.faces, face_colors, face_depths), key=lambda x: x[2], reverse=True)
        
        return sorted_faces
