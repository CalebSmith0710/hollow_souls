# entities/components/animation.py
import pygame
import os

class AnimationManager:
    def __init__(self, frame_duration=0.1):
        self.animations = {}
        self.current_state = "IDLE"
        self.frame_index = 0
        self.frame_timer = 0.0
        self.frame_duration = frame_duration
        self.facing_right = True

    def load_spritesheet(self, state_name: str, path: str, frame_width: int, frame_height: int, num_frames: int, fallback_color: tuple):
        """
        Attempts to load a horizontal spritesheet. 
        If the file doesn't exist, generates placeholder frames automatically.
        """
        frames = []
        try:
            # Check if file exists before trying to load it
            if os.path.exists(path):
                sheet = pygame.image.load(path).convert_alpha()
                for i in range(num_frames):
                    # Slice the frame out of the sheet
                    rect = pygame.Rect(i * frame_width, 0, frame_width, frame_height)
                    image = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
                    image.blit(sheet, (0, 0), rect)
                    frames.append(image)
            else:
                raise FileNotFoundError
                
        except (pygame.error, FileNotFoundError):
            # FALLBACK: Generate pulsing colored blocks if no art is found
            for i in range(num_frames):
                surf = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
                # Pulse the color slightly so it looks like an animation is playing
                pulse = max(0, min(255, fallback_color[0] - (i * 15)))
                surf.fill((pulse, fallback_color[1], fallback_color[2], 255))
                # Draw a border to simulate a "sprite"
                pygame.draw.rect(surf, (255, 255, 255), surf.get_rect(), 2) 
                frames.append(surf)

        self.animations[state_name] = frames
        
        # Ensure we have a default state to fall back to
        if self.current_state not in self.animations:
            self.current_state = state_name

    def set_state(self, state_name: str, facing_right: bool):
        """Switches animation only if the state has changed."""
        self.facing_right = facing_right
        if self.current_state != state_name and state_name in self.animations:
            self.current_state = state_name
            self.frame_index = 0
            self.frame_timer = 0.0

    def update(self, dt: float):
        """Advances the animation frame based on delta time."""
        self.frame_timer += dt
        if self.frame_timer >= self.frame_duration:
            self.frame_timer -= self.frame_duration
            frames = self.animations[self.current_state]
            self.frame_index = (self.frame_index + 1) % len(frames)

    def get_current_frame(self) -> pygame.Surface:
        """Returns the current frame, flipped if facing left."""
        frames = self.animations.get(self.current_state)
        if not frames:
            # Failsafe empty surface
            return pygame.Surface((32, 64), pygame.SRCALPHA) 
            
        frame = frames[self.frame_index]
        
        if not self.facing_right:
            return pygame.transform.flip(frame, True, False) # Flip horizontally
        return frame
