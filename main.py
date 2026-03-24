# main.py
import pygame
import sys
from core.engine import Game

def main():
    """Entry point for Project Hollow-Soul."""
    pygame.init()
    
    # Initialize the engine with desired resolution
    # Screen size and flags could be loaded from a config.json later
    project_hollow_soul = Game(width=1280, height=720, title="Project Hollow-Soul")
    
    try:
        project_hollow_soul.run()
    except Exception as e:
        # Basic error logging before shutdown
        print(f"Critical Engine Failure: {e}")
    finally:
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    main()
