# systems/camera.py
import pygame
from core.constants import WINDOW_WIDTH, WINDOW_HEIGHT

class Camera:
    """
    Calculates a dynamic offset vector to keep the target centered on screen.
    Utilizes Linear Interpolation (Lerp) for smooth tracking.
    """
    def __init__(self):
        # The true floating-point offset
        self.offset = pygame.math.Vector2(0, 0)
        
        # How quickly the camera snaps to the player. 
        # Lower = slower/smoother. Higher = tighter/faster.
        self.smoothness = 7.0 

    def update(self, target_rect: pygame.Rect, dt: float):
        """Calculates the distance to the target and moves a percentage of that distance."""
        # 1. Calculate where the camera *wants* to be to center the target
        desired_x = target_rect.centerx - (WINDOW_WIDTH / 2)
        desired_y = target_rect.centery - (WINDOW_HEIGHT / 2)

        # 2. Lerp toward the desired position based on delta time
        self.offset.x += (desired_x - self.offset.x) * self.smoothness * dt
        self.offset.y += (desired_y - self.offset.y) * self.smoothness * dt