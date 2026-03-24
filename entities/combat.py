# entities/combat.py
import pygame

class MeleeHitbox:
    """
    A temporary, damaging region that follows an entity.
    Uses local offsets so the hitbox moves perfectly with the attacker.
    """
    def __init__(self, offset_x: float, offset_y: float, width: int, height: int, duration: float, damage: int):
        self.local_offset = pygame.math.Vector2(offset_x, offset_y)
        self.width = width
        self.height = height
        self.rect = pygame.Rect(0, 0, width, height)
        
        self.duration = duration
        self.timer = duration
        self.damage = damage
        self.active = True

    def update(self, dt: float, parent_rect: pygame.Rect):
        """Ticks down the lifespan and locks position to the parent."""
        self.timer -= dt
        if self.timer <= 0:
            self.active = False
        else:
            # Anchor the hitbox relative to the parent's current position
            self.rect.x = parent_rect.x + self.local_offset.x
            self.rect.y = parent_rect.y + self.local_offset.y

    def draw(self, screen: pygame.Surface, offset_x: float, offset_y: float):
        """Debug rendering: Draws a translucent red box."""
        if not self.active: return
        
        render_rect = self.rect.move(-offset_x, -offset_y)
        
        # We create a temporary surface to support alpha transparency for the debug box
        debug_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        debug_surface.fill((255, 50, 50, 150)) # Translucent Red
        screen.blit(debug_surface, (render_rect.x, render_rect.y))
