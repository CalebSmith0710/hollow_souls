# entities/particles.py
import pygame

class GhostAfterimage:
    """
    A single, recycable ghost frame that fades away over time.
    Requires a master color with alpha capability.
    """
    def __init__(self, color: pygame.Color):
        # We pre-allocate a base surface with alpha support (SRCALPHA)
        self.surface = pygame.Surface((32, 64), pygame.SRCALPHA)
        self.base_color = pygame.Color(color.r, color.g, color.b)
        
        # State
        self.pos = pygame.math.Vector2(0, 0)
        self.alpha = 0
        self.fade_speed = 600.0 # Alpha units to drop per second (0-255 range)
        self.active = False

    def activate(self, x: float, y: float, start_alpha: int):
        """Re-initializes the ghost to begin a new fade cycle."""
        self.pos.x = x
        self.pos.y = y
        self.alpha = start_alpha
        self.active = True

    def update(self, dt: float):
        """Ticks down the alpha. Once fully faded, becomes inactive."""
        if not self.active:
            return

        self.alpha -= self.fade_speed * dt
        
        if self.alpha <= 0:
            self.alpha = 0
            self.active = False

    def draw(self, screen: pygame.Surface, offset_x: float, offset_y: float):
        """Renders the surface with its specific alpha value."""
        if not self.active:
            return

        # Prepare the surface's visual state (we can change color/alpha dynamically)
        target_alpha = int(self.alpha)
        self.surface.fill((self.base_color.r, self.base_color.g, self.base_color.b, target_alpha))
        
        # Calculate screen position based on camera offset
        render_x = int(self.pos.x - offset_x)
        render_y = int(self.pos.y - offset_y)
        
        screen.blit(self.surface, (render_x, render_y))
