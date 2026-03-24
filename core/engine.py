# core/engine.py
import pygame
from core.constants import TARGET_FPS
from systems.input import InputHandler
from systems.collision import SpatialHash
from systems.camera import Camera
from entities.player import Player
from entities.environment import Platform

class Game:
    def __init__(self, width, height, title):
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption(title)
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.input_handler = InputHandler()
        
        # State Management
        self.states = {
            "MENU": MenuState(),
            "PLAY": PlayState()
        }
        # Bypass MENU and boot directly into PLAY to test the player
        self.current_state = self.states["PLAY"] 

    def run(self):
        """High-precision game loop using Delta Time (dt)."""
        while self.running:
            dt = self.clock.tick(TARGET_FPS) / 1000.0
            
            # Clear the single-frame triggers BEFORE processing new events
            self.input_handler.update_start_frame() 
            
            self._handle_events()
            self._update(dt)
            self._draw()

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            # Feed raw hardware events into our InputHandler
            self.input_handler.process_event(event) 
            
            self.current_state.handle_event(event)

    def _update(self, dt):
        # Pass the dt and input_handler down to the active state
        self.current_state.update(dt, self.input_handler)

    def _draw(self):
        self.screen.fill((20, 20, 25)) # Desolate dark background
        self.current_state.draw(self.screen)
        pygame.display.flip()

class GameState:
    """Abstract base class for game states."""
    def handle_event(self, event): pass
    def update(self, dt, input_handler): pass
    def draw(self, screen): pass

class MenuState(GameState):
    def draw(self, screen):
        pass

class PlayState(GameState):
    def __init__(self):
        self.player = Player(x=100.0, y=100.0)
        
        # Initialize Systems
        self.spatial_hash = SpatialHash(cell_size=64)
        self.camera = Camera()
        self.platforms = []
        
        # Build a temporary test arena
        self._build_test_level()

    def _build_test_level(self):
        """Creates basic geometry and inserts it into the spatial hash."""
        # Massive floor to test camera scrolling
        self.platforms.append(Platform(-1000, 650, 4000, 50))
        
        # A floating platform to jump on
        self.platforms.append(Platform(400, 500, 200, 20))
        
        # A wall to run into (try wall jumping off this later!)
        self.platforms.append(Platform(800, 400, 50, 250))
        
        # A new platform way off to the right to test the camera
        self.platforms.append(Platform(1500, 300, 200, 20))

        # Hash all platforms into the grid
        for plat in self.platforms:
            self.spatial_hash.insert(plat.rect, plat)

    def update(self, dt, input_handler):
        # Update the player, passing the collision grid
        self.player.update(dt, input_handler, self.spatial_hash)
        
        # Update the camera to follow the player's physical rect
        self.camera.update(self.player.physics.rect, dt)

    def draw(self, screen):
        # Draw platforms, shifted by the camera offset
        for plat in self.platforms:
            plat.draw(screen, self.camera.offset.x, self.camera.offset.y)
            
        # Draw the player, shifted by the camera offset
        self.player.draw(screen, self.camera.offset.x, self.camera.offset.y)