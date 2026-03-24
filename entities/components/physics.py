# entities/components/physics.py
import pygame
from core.constants import GRAVITY, TERMINAL_VELOCITY

class PhysicsComponent:
    def __init__(self, x: float, y: float):
        self.pos = pygame.math.Vector2(x, y)
        self.vel = pygame.math.Vector2(0, 0)
        self.rect = pygame.Rect(int(x), int(y), 32, 64) 
        self.on_ground = False
        
        self.coyote_timer = 0.0
        self.coyote_duration = 0.15 
        
        # --- NEW: Wall Detection Sensors ---
        self.touching_wall_left = False
        self.touching_wall_right = False

    def apply_gravity(self, dt: float):
        self.vel.y += GRAVITY * dt
        if self.vel.y > TERMINAL_VELOCITY:
            self.vel.y = TERMINAL_VELOCITY

    def update(self, dt: float, spatial_hash):
        # Reset wall sensors every frame
        self.touching_wall_left = False
        self.touching_wall_right = False

        # --- 1. X-AXIS MOVEMENT & RESOLUTION ---
        self.pos.x += self.vel.x * dt
        self.rect.x = int(self.pos.x) 
        
        nearby_platforms = spatial_hash.get_nearby(self.rect)
        for plat in nearby_platforms:
            if self.rect.colliderect(plat.rect):
                if self.vel.x > 0: 
                    self.rect.right = plat.rect.left
                    self.touching_wall_right = True  # NEW
                elif self.vel.x < 0: 
                    self.rect.left = plat.rect.right
                    self.touching_wall_left = True   # NEW
                    
                self.pos.x = float(self.rect.x)
                self.vel.x = 0

        # --- 2. Y-AXIS MOVEMENT & RESOLUTION ---
        self.pos.y += self.vel.y * dt
        self.rect.y = int(self.pos.y)
        
        self.on_ground = False 
        
        nearby_platforms = spatial_hash.get_nearby(self.rect)
        for plat in nearby_platforms:
            if self.rect.colliderect(plat.rect):
                if self.vel.y > 0: 
                    self.rect.bottom = plat.rect.top
                    self.on_ground = True
                elif self.vel.y < 0: 
                    self.rect.top = plat.rect.bottom
                    
                self.pos.y = float(self.rect.y)
                self.vel.y = 0

        if self.on_ground:
            self.coyote_timer = self.coyote_duration
        else:
            self.coyote_timer -= dt

        # entities/player.py (Inside update, right at the end)

        # UNIVERSAL PHYSICS RESOLUTION
        self.physics.update(dt, spatial_hash)

        # ==========================================
        # NEW: Derive Animation State from Physics
        # ==========================================
        # Priority order: Attack > Dash > Jump > Fall > Run > Idle
        anim_state = "IDLE"
        
        if self.active_hitbox:
            anim_state = "ATTACK"
        elif self.is_dashing:
            anim_state = "DASH"
        elif not self.physics.on_ground:
            if self.physics.vel.y < 0:
                anim_state = "JUMP"
            else:
                anim_state = "FALL"
        elif self.physics.vel.x != 0:
            anim_state = "RUN"

        # Tell the animator what we decided, and tick its timer
        self.animator.set_state(anim_state, self.facing_direction == 1)
        self.animator.update(dt)