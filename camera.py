import numpy as np
from numpy import deg2rad, rad2deg, cos, sin

class Camera():
    def __init__(self, extp, intp):
        (self.rx, self.ry, self.rz, self.yaw, self.pitch, self.roll) = extp
        (self.f, self.ax, self.ay, self.cx, self.cy) = intp
        self.R = self.euler_to_rotation_matrix()
        self.T = np.array([self.rx, self.ry, self.rz])
        
    def euler_to_rotation_matrix(self):
        yaw, pitch, roll = deg2rad(self.yaw), deg2rad(self.pitch), deg2rad(self.roll)
        
        Rz = np.array([
            [cos(roll), -sin(roll), 0],
            [sin(roll), cos(roll), 0],
            [0, 0, 1]
        ])
        
        Ry = np.array([
            [cos(yaw), 0, sin(yaw)],
            [0, 1, 0],
            [-sin(yaw), 0, cos(yaw)]
        ])
        
        Rx = np.array([
            [1, 0, 0],
            [0, cos(pitch), -sin(pitch)],
            [0, sin(pitch), cos(pitch)]
        ])
        
        return Rz @ Ry @ Rx
        
    def update_yaw(self, yaw):
        self.yaw = yaw
        self.R = self.euler_to_rotation_matrix()
        
    def update_pitch(self, pitch):
        self.pitch = pitch
        self.R = self.euler_to_rotation_matrix()
        
    def update_roll(self, roll):
        self.roll = roll
        self.R = self.euler_to_rotation_matrix()
        
    def update_rx(self, rx):
        self.rx = rx
        self.T = np.array([self.rx, self.ry, self.rz])

    def update_ry(self, ry):
        self.ry = ry
        self.T = np.array([self.rx, self.ry, self.rz])
        
    def update_rz(self, rz):
        self.rz = rz
        self.T = np.array([self.rx, self.ry, self.rz])
        
    def world2camera(self, points):
        return (points - self.T) @ self.R.T
    
    def camera2world(self, points):
        return points @ self.R + self.T

    def camera2image(self, points):
        X = points[:, 0]
        Y = points[:, 1]
        Z = points[:, 2]
        
        x = X * self.f * self.ax / Z + self.cx
        y = Y * self.f * self.ay / Z + self.cy
        
        return np.array([x,y]).T
    