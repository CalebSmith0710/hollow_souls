# entities/environment.py
import pygame

class Platform:
    """A static piece of solid geometry (floor, wall, ceiling)."""
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = (50, 70, 60) # Dark mossy green for atmosphere

    def draw(self, screen, offset_x: float, offset_y: float):
        """Renders the platform, shifted by the camera's offset."""
        # Create a temporary rectangle shifted by the camera offset
        render_rect = self.rect.move(-offset_x, -offset_y)
        pygame.draw.rect(screen, self.color, render_rect)