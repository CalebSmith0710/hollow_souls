# systems/input.py
import pygame

class InputHandler:
    def __init__(self):
        self.bindings = {
            "LEFT": [pygame.K_LEFT, pygame.K_a],
            "RIGHT": [pygame.K_RIGHT, pygame.K_d],
            "UP": [pygame.K_UP, pygame.K_w],
            "DOWN": [pygame.K_DOWN, pygame.K_s],
            "JUMP": [pygame.K_SPACE, pygame.K_z],
            "DASH": [pygame.K_LSHIFT, pygame.K_c],
            "ATTACK": [pygame.K_x]
        }

        # Track the continuous state (held down)
        self.state = {action: False for action in self.bindings}
        # Track single-frame triggers
        self.frame_pressed = {action: False for action in self.bindings}
        self.frame_released = {action: False for action in self.bindings}

    def update_start_frame(self):
        """Wipes the single-frame triggers clean at the start of a new frame."""
        for action in self.bindings:
            self.frame_pressed[action] = False
            self.frame_released[action] = False

    def process_event(self, event):
        """Processes hardware interrupts directly from the event pump."""
        if event.type in (pygame.KEYDOWN, pygame.KEYUP):
            is_down = (event.type == pygame.KEYDOWN)
            
            for action, mapped_keys in self.bindings.items():
                if event.key in mapped_keys:
                    self.state[action] = is_down
                    if is_down:
                        self.frame_pressed[action] = True
                    else:
                        self.frame_released[action] = True

    def is_pressed(self, action):
        return self.state.get(action, False)

    def is_just_pressed(self, action):
        return self.frame_pressed.get(action, False)
    
    def is_just_released(self, action):
        return self.frame_released.get(action, False)
    
    def get_direction_vector(self):
        """
        Returns a normalized Vector2 representing the 8-way input direction.
        Critical for directional dashing to ensure diagonal speed isn't faster.
        """
        x, y = 0, 0
        if self.is_pressed("LEFT"): x -= 1
        if self.is_pressed("RIGHT"): x += 1
        if self.is_pressed("UP"): y -= 1
        if self.is_pressed("DOWN"): y += 1
        
        vec = pygame.math.Vector2(x, y)
        if vec.length() > 0:
            vec.normalize_ip() # Normalizes the vector in-place to a length of 1
        return vec