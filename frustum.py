import numpy as np

class Frustum:
    def __init__(self):
        self.planes = []
    
    def update_from_camera(self, camera_pos, camera_forward, camera_up, fov, aspect_ratio, near_plane, far_plane):
        """从摄像机参数更新视锥体平面"""
        self.planes = []
        
        forward = camera_forward / np.linalg.norm(camera_forward)
        right = np.cross(forward, camera_up)
        right =  right / np.linalg.norm(right)
        up = np.cross(right, forward)
        
        # 计算近平面和远平面的尺寸
        tan_half_fov = np.tan(np.radians(fov) / 2)
        near_height = 2 * tan_half_fov * near_plane
        near_width = near_height * aspect_ratio
        far_height = 2 * tan_half_fov * far_plane
        far_width = far_height * aspect_ratio
        
        # 计算近平面和远平面的四个角点
        near_center = camera_pos + forward * near_plane
        far_center = camera_pos + forward * far_plane
        
        # 近平面四个角
        self.ntl = near_center + up * near_height/2 - right * near_width/2  # near top left
        self.ntr = near_center + up * near_height/2 + right * near_width/2  # near top right
        self.nbl = near_center - up * near_height/2 - right * near_width/2  # near bottom left
        self.nbr = near_center - up * near_height/2 + right * near_width/2  # near bottom right
        
        # 远平面四个角
        self.ftl = far_center + up * far_height/2 - right * far_width/2     # far top left
        self.ftr = far_center + up * far_height/2 + right * far_width/2     # far top right
        self.fbl = far_center - up * far_height/2 - right * far_width/2     # far bottom left
        self.fbr = far_center - up * far_height/2 + right * far_width/2     # far bottom right
        
        # 定义6个平面 (平面方程: ax + by + cz + d = 0)
        # 近平面
        self.planes.append(self.plane_from_point_normal(near_center, forward))
        # 远平面
        self.planes.append(self.plane_from_point_normal(far_center, -forward))
        # 左平面 (通过ntl, nbl, ftl)
        self.planes.append(self.plane_from_three_points(self.ntl, self.nbl, self.ftl))
        # 右平面 (通过ntr, nbr, ftr)
        self.planes.append(self.plane_from_three_points(self.ntr, self.nbr, self.ftr))
        # 上平面 (通过ntl, ntr, ftl)
        self.planes.append(self.plane_from_three_points(self.ntl, self.ntr, self.ftl))
        # 下平面 (通过nbl, nbr, fbl)
        self.planes.append(self.plane_from_three_points(self.nbl, self.nbr, self.fbl))
    
    def plane_from_point_normal(self, point, normal):
        """从点和法向量创建平面方程"""
        normal = normal / np.linalg.norm(normal)
        d = -np.dot(normal, point)
        return np.append(normal, d)
    
    def plane_from_three_points(self, p1, p2, p3):
        """从三个点创建平面方程"""
        v1 = p2 - p1
        v2 = p3 - p2
        normal = np.cross(v1, v2)
        normal = normal / np.linalg.norm(normal)
        d = -np.dot(normal, p1)
        plane = np.append(normal, d)
        if plane[2] < 0: plane = -plane
        return plane
    
    def is_point_inside(self, point):
        for plane in self.planes:
            a, b, c, d = plane
            distance = np.float32(a * point[0] + b * point[1] + c * point[2] + d)
            if distance < -1e-3:
                return False
        return True
    
    def is_sphere_inside(self, center, radius):
        for plane in self.planes:
            a, b, c, d = plane
            distance = a * center[0] + b * center[1] + c * center[2] + d
            if distance < -radius:
                return False
        return True

class FrustumCuller:
    def __init__(self, fov=60, aspect_ratio=16/9, near_plane=0.1, far_plane=100.0):
        self.fov = fov
        self.aspect_ratio = aspect_ratio
        self.near_plane = near_plane
        self.far_plane = far_plane
        self.cross_point = None
        self.frustum = Frustum()
    
    def update_frustum(self, camera_pos, camera_forward, camera_up=np.array([0, 1, 0])):
        """更新视锥体"""
        self.frustum.update_from_camera(
            camera_pos, camera_forward, camera_up,
            self.fov, self.aspect_ratio, self.near_plane, self.far_plane
        )
        
    def cal_cross_point(self, plane, line_points):
        (a,b,c,d) = plane
        (p0, p1) = line_points
        numerator = (a*p0[0] + b*p0[1] + c*p0[2] + d)
        demoninator = (a*(p1[0]-p0[0]) + b*(p1[1]-p0[1]) + c*(p1[2]-p0[2]))
        
        if demoninator == 0:
            return False
        alpha = -numerator / demoninator
        if alpha < 0 or alpha > 1:
            return False
        self.cross_point = p0 + alpha * (p1 - p0)
        return True
    
    def cube_culler(self, cube):
        cross_points = []
        for plane in self.frustum.planes:
            for face in cube.faces:
                cube_face = np.concatenate((cube.vertices[face], cube.vertices[face][:1]))
                for i in range(4):
                    if self.cal_cross_point(plane, (cube_face[i+1], cube_face[i])):
                        cross = self.cross_point
                        if self.frustum.is_point_inside(cross):
                            cross_points.append(cross)
                            
        return np.array(cross_points)

    def poly_cull(self, poly):
        def is_point_inside_plane(point, plane):
            a, b, c, d = plane
            distance = np.float32(a * point[0] + b * point[1] + c * point[2] + d)
            if distance < -1e-3:
                return False
            return True

        poly.append(poly[0])

        new_poly = []
        for plane in self.frustum.planes[:]:            
            
            cross_points = []
            for i in range(len(poly) - 1):
                if self.cal_cross_point(plane, [poly[i], poly[i+1]]):
                    if self.frustum.is_point_inside(self.cross_point):
                        cross_points.append(self.cross_point)
            if len(cross_points) == 0: continue
        
            new_poly = []
            for i in range(len(poly) - 1):
                ps = poly[i]
                pp = poly[i+1]
                psres = is_point_inside_plane(ps, plane)
                ppres = is_point_inside_plane(pp, plane)
                
                # 1 无交点
                # 1.1 同侧在内
                if psres and ppres:
                    new_poly.append(pp)
                # 1.2 同侧在外
                elif not psres and not ppres:
                    continue
                
                # 2. 有交点
                # s在外 p在内
                elif ppres and not psres:
                    res = self.cal_cross_point(plane, [ps, pp])
                    if not res:
                        new_poly.append(pp)
                        continue
                    
                    if self.frustum.is_point_inside(self.cross_point):
                        new_poly.append(self.cross_point)
                        new_poly.append(pp)
                        
                # s在内 p在外
                elif psres and not ppres:
                    res = self.cal_cross_point(plane, [ps, pp])
                    if not res:
                        new_poly.append(pp)
                        continue
                    
                    if self.frustum.is_point_inside(self.cross_point):
                        new_poly.append(self.cross_point)
            
            
            if len(new_poly) == 0:
                return []
            poly = new_poly
            poly.append(poly[0])
        
        jugde_inside = [self.frustum.is_point_inside(pt) for pt in poly]
        if sum(jugde_inside) == len(poly):
            return np.array(poly)
        else:
            return []