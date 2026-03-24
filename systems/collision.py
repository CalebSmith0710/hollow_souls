# systems/collision.py
import pygame

class SpatialHash:
    """
    Divides the game world into a grid to optimize collision detection.
    Entities only check for collisions against objects in their immediate cells.
    """
    def __init__(self, cell_size=64):
        self.cell_size = cell_size
        self.grid = {}

    def clear(self):
        """Clears the grid. Usually called when loading a new room/zone."""
        self.grid.clear()

    def insert(self, rect: pygame.Rect, obj_reference):
        """
        Hashes an object into the grid based on its bounding box.
        Large objects may span multiple cells.
        """
        # Calculate which grid cells the rect overlaps
        min_x = int(rect.left // self.cell_size)
        max_x = int(rect.right // self.cell_size)
        min_y = int(rect.top // self.cell_size)
        max_y = int(rect.bottom // self.cell_size)

        for y in range(min_y, max_y + 1):
            for x in range(min_x, max_x + 1):
                cell = (x, y)
                if cell not in self.grid:
                    self.grid[cell] = []
                self.grid[cell].append(obj_reference)

    def get_nearby(self, rect: pygame.Rect):
        """
        Returns a set of all objects in the cells overlapping the given rect.
        Using a set prevents returning the same object multiple times if it spans cells.
        """
        nearby_objects = set()
        
        min_x = int(rect.left // self.cell_size)
        max_x = int(rect.right // self.cell_size)
        min_y = int(rect.top // self.cell_size)
        max_y = int(rect.bottom // self.cell_size)

        for y in range(min_y, max_y + 1):
            for x in range(min_x, max_x + 1):
                cell = (x, y)
                if cell in self.grid:
                    for obj in self.grid[cell]:
                        nearby_objects.add(obj)
                        
        return nearby_objects
