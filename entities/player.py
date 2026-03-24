# entities/player.py
import pygame
from entities.components.physics import PhysicsComponent
from entities.particles import GhostAfterimage  
from entities.combat import MeleeHitbox
from entities.components.animation import AnimationManager

class Player:
    def __init__(self, x, y):
        self.physics = PhysicsComponent(x, y)
        
        self.speed = 300.0
        self.jump_force = -550.0 
        self.base_color = pygame.Color(200, 200, 200) 
        self.facing_direction = 1  
        self.jump_buffer_timer = 0.0
        self.jump_buffer_duration = 0.15 

        # Wall Mechanics
        self.wall_slide_speed = 120.0
        self.wall_jump_force = pygame.math.Vector2(400.0, -500.0)
        self.input_lockout_timer = 0.0
        self.input_lockout_duration = 0.15 

        # Dash Mechanics
        self.is_dashing = False
        self.dash_speed = 800.0
        self.dash_duration = 0.2     
        self.dash_timer = 0.0
        self.dash_cooldown = 0.6     
        self.dash_cooldown_timer = 0.0
        self.dash_vector = pygame.math.Vector2(0, 0)

        # Object Pool
        self.ghost_pool = [GhostAfterimage(self.base_color) for _ in range(15)]
        self.next_ghost_index = 0
        self.ghost_spawn_timer = 0.0
        self.ghost_spawn_frequency = 0.033  
        
        # --- NEW: Combat Mechanics ---
        self.attack_cooldown = 0.4  # Time between swings
        self.attack_cooldown_timer = 0.0
        self.active_hitbox = None   # Will hold our MeleeHitbox instance

        self.animator = AnimationManager(frame_duration=0.1)

        # We tell the animator to load sprites. Because the files don't exist yet, 
        # it will safely generate fallback pulsing boxes of different colors.
        # Note: Sprite size (64x64) is usually larger than the Hitbox size (32x64) 
        # to allow room for drawn weapons/capes without altering collision.
        self.animator.load_spritesheet("IDLE", "assets/sprites/player/idle.png", 64, 64, 4, (100, 100, 150))
        self.animator.load_spritesheet("RUN", "assets/sprites/player/run.png", 64, 64, 6, (100, 150, 100))
        self.animator.load_spritesheet("JUMP", "assets/sprites/player/jump.png", 64, 64, 2, (150, 100, 100))
        self.animator.load_spritesheet("FALL", "assets/sprites/player/fall.png", 64, 64, 2, (150, 100, 150))
        self.animator.load_spritesheet("DASH", "assets/sprites/player/dash.png", 64, 64, 3, (200, 200, 100))
        self.animator.load_spritesheet("ATTACK", "assets/sprites/player/attack.png", 64, 64, 3, (200, 100, 100))


    def update(self, dt, input_handler, spatial_hash): 
        # 1. Update passive systems
        for ghost in self.ghost_pool: ghost.update(dt)
        if self.dash_cooldown_timer > 0: self.dash_cooldown_timer -= dt
        if self.input_lockout_timer > 0: self.input_lockout_timer -= dt
        if self.attack_cooldown_timer > 0: self.attack_cooldown_timer -= dt

        # 2. Update Active Hitbox
        if self.active_hitbox:
            self.active_hitbox.update(dt, self.physics.rect)
            if not self.active_hitbox.active:
                self.active_hitbox = None # Destroy it once its duration ends

        # ==========================================
        # STATE: DASHING
        # ==========================================
        if self.is_dashing:
            self.dash_timer -= dt
            self.physics.vel.x = self.dash_vector.x * self.dash_speed
            self.physics.vel.y = self.dash_vector.y * self.dash_speed
            
            self.ghost_spawn_timer += dt
            if self.ghost_spawn_timer >= self.ghost_spawn_frequency:
                self.ghost_spawn_timer = 0.0
                self._spawn_afterimage()

            if self.dash_timer <= 0:
                self.is_dashing = False
                self.physics.vel.x = 0 
                self.physics.vel.y *= 0.5 

        # ==========================================
        # STATE: NORMAL MOVEMENT
        # ==========================================
        else:
            # --- Horizontal Movement ---
            if self.input_lockout_timer <= 0:
                if input_handler.is_pressed("LEFT"):
                    self.physics.vel.x = -self.speed
                    self.facing_direction = -1
                elif input_handler.is_pressed("RIGHT"):
                    self.physics.vel.x = self.speed
                    self.facing_direction = 1
                else:
                    self.physics.vel.x = 0  

            # --- Wall Slide Logic ---
            is_wall_sliding = False
            if not self.physics.on_ground and self.physics.vel.y > 0:
                if self.physics.touching_wall_right and input_handler.is_pressed("RIGHT"):
                    is_wall_sliding = True
                elif self.physics.touching_wall_left and input_handler.is_pressed("LEFT"):
                    is_wall_sliding = True

            if is_wall_sliding and self.physics.vel.y > self.wall_slide_speed:
                self.physics.vel.y = self.wall_slide_speed

            # --- Jump Logic ---
            if input_handler.is_just_pressed("JUMP"):
                if not self.physics.on_ground and (self.physics.touching_wall_left or self.physics.touching_wall_right):
                    if self.physics.touching_wall_right:
                        self.physics.vel.x = -self.wall_jump_force.x
                        self.physics.vel.y = self.wall_jump_force.y
                        self.facing_direction = -1
                    elif self.physics.touching_wall_left:
                        self.physics.vel.x = self.wall_jump_force.x
                        self.physics.vel.y = self.wall_jump_force.y
                        self.facing_direction = 1
                        
                    self.input_lockout_timer = self.input_lockout_duration
                    self.jump_buffer_timer = 0.0
                    self.physics.coyote_timer = 0.0
                else:
                    self.jump_buffer_timer = self.jump_buffer_duration

            if self.jump_buffer_timer > 0 and self.physics.coyote_timer > 0:
                self.physics.vel.y = self.jump_force
                self.jump_buffer_timer = 0.0  
                self.physics.coyote_timer = 0.0 

            if input_handler.is_just_released("JUMP") and self.physics.vel.y < 0:
                self.physics.vel.y *= 0.5 
                
            # --- Dash Trigger ---
            if input_handler.is_just_pressed("DASH") and self.dash_cooldown_timer <= 0:
                self.is_dashing = True
                self.dash_timer = self.dash_duration
                self.dash_cooldown_timer = self.dash_cooldown
                self.ghost_spawn_timer = 1.0 
                
                dir_vec = input_handler.get_direction_vector()
                if dir_vec.length() == 0:
                    dir_vec.x = self.facing_direction
                    
                self.dash_vector = dir_vec
                self.physics.vel.y = 0 
                
            # --- NEW: Attack Trigger ---
            if input_handler.is_just_pressed("ATTACK") and self.attack_cooldown_timer <= 0:
                self._perform_attack(input_handler)

            self.physics.apply_gravity(dt)

        self.physics.update(dt, spatial_hash)

    def _perform_attack(self, input_handler):
        """Calculates hitbox dimensions and offsets based on input direction."""
        self.attack_cooldown_timer = self.attack_cooldown
        
        # Default dimensions for a horizontal slash
        width, height = 45, 60 
        offset_x, offset_y = 0, 0
        
        if input_handler.is_pressed("UP"):
            # Attack Upward
            width, height = 64, 45
            offset_x = (self.physics.rect.width / 2) - (width / 2) # Center horizontally
            offset_y = -height # Place entirely above the player
            
        elif input_handler.is_pressed("DOWN") and not self.physics.on_ground:
            # Pogo Attack Downward (Only in mid-air)
            width, height = 64, 45
            offset_x = (self.physics.rect.width / 2) - (width / 2) 
            offset_y = self.physics.rect.height # Place entirely below the player
            
        else:
            # Standard Forward Attack
            offset_y = (self.physics.rect.height / 2) - (height / 2) # Center vertically
            if self.facing_direction == 1: # Facing Right
                offset_x = self.physics.rect.width
            else: # Facing Left
                offset_x = -width
                
        # Spawn the hitbox for 0.15 seconds
        self.active_hitbox = MeleeHitbox(offset_x, offset_y, width, height, duration=0.15, damage=1)

    def _spawn_afterimage(self):
        ghost = self.ghost_pool[self.next_ghost_index]
        self.next_ghost_index = (self.next_ghost_index + 1) % len(self.ghost_pool)
        ghost.activate(self.physics.rect.x, self.physics.rect.y, start_alpha=190)

    def draw(self, screen, offset_x: float, offset_y: float):
        for ghost in self.ghost_pool:
            ghost.draw(screen, offset_x, offset_y)

        # --- NEW: Render the Sprite ---
        current_frame = self.animator.get_current_frame()
        
        # We anchor the bottom-center of the 64x64 sprite to the bottom-center 
        # of the 32x64 invisible physics hitbox. This ensures the feet always touch the floor!
        sprite_rect = current_frame.get_rect(midbottom=self.physics.rect.midbottom)
        
        # Apply camera offset
        render_rect = sprite_rect.move(-offset_x, -offset_y)
        
        # Draw the sprite
        screen.blit(current_frame, render_rect)
        
        # (Optional Debug: Uncomment to see the invisible physics box)
        # debug_rect = self.physics.rect.move(-offset_x, -offset_y)
        # pygame.draw.rect(screen, (0,255,0), debug_rect, 1)

        if self.active_hitbox:
            self.active_hitbox.draw(screen, offset_x, offset_y)