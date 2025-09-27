"""
Food class for Snake Maramari
Handles food spawning and management
"""

import random
from typing import List, Tuple, Set
from .settings import COLORS


class Food:
    """Represents food items in the game"""
    
    def __init__(self, grid_width: int, grid_height: int):
        """
        Initialize food manager
        
        Args:
            grid_width: Width of the game grid
            grid_height: Height of the game grid
        """
        self.grid_width = grid_width
        self.grid_height = grid_height
        self.position = None
        self.color = COLORS['FOOD_COLOR']
        
    def spawn(self, occupied_positions: Set[Tuple[int, int]]) -> Tuple[int, int]:
        """
        Spawn food at a random unoccupied position
        
        Args:
            occupied_positions: Set of positions occupied by snakes
            
        Returns:
            The position where food was spawned
        """
        # Get all possible positions
        all_positions = {(x, y) for x in range(self.grid_width) 
                        for y in range(self.grid_height)}
        
        # Remove occupied positions
        available_positions = all_positions - occupied_positions
        
        if not available_positions:
            # If no positions available, spawn at random (rare edge case)
            self.position = (random.randint(0, self.grid_width - 1),
                           random.randint(0, self.grid_height - 1))
        else:
            # Spawn at random available position
            self.position = random.choice(list(available_positions))
        
        return self.position
    
    def respawn(self, occupied_positions: Set[Tuple[int, int]]) -> Tuple[int, int]:
        """
        Respawn food after it was eaten
        
        Args:
            occupied_positions: Set of positions occupied by snakes
            
        Returns:
            The new position where food was spawned
        """
        return self.spawn(occupied_positions)
    
    def get_position(self) -> Tuple[int, int]:
        """Get the current food position"""
        return self.position if self.position else (0, 0)
    
    def is_eaten(self, pos: Tuple[int, int]) -> bool:
        """
        Check if food at current position was eaten
        
        Args:
            pos: Position to check against food position
            
        Returns:
            True if food was eaten
        """
        return self.position == pos
    
    def __repr__(self) -> str:
        """String representation of food"""
        return f"Food(position={self.position})"


class FoodManager:
    """Manages multiple food items if needed in future versions"""
    
    def __init__(self, grid_width: int, grid_height: int, food_count: int = 1):
        """
        Initialize food manager with multiple food items
        
        Args:
            grid_width: Width of the game grid
            grid_height: Height of the game grid
            food_count: Number of food items to manage
        """
        self.grid_width = grid_width
        self.grid_height = grid_height
        self.foods = [Food(grid_width, grid_height) for _ in range(food_count)]
        self.food_count = food_count
    
    def spawn_food(self, occupied_positions: Set[Tuple[int, int]]) -> None:
        """Spawn food avoiding occupied positions"""
        if self.foods:
            self.foods[0].spawn(occupied_positions)
    
    def consume_food(self, position: Tuple[int, int]) -> bool:
        """Mark food as consumed and respawn it"""
        for food in self.foods:
            if food.position == position:
                return True
        return False
    
    def spawn_all(self, occupied_positions: Set[Tuple[int, int]]) -> List[Tuple[int, int]]:
        """
        Spawn all food items
        
        Args:
            occupied_positions: Set of positions occupied by snakes
            
        Returns:
            List of positions where food was spawned
        """
        positions = []
        current_occupied = occupied_positions.copy()
        
        for food in self.foods:
            pos = food.spawn(current_occupied)
            positions.append(pos)
            current_occupied.add(pos)  # Prevent food from spawning on each other
            
        return positions
    
    def get_all_positions(self) -> List[Tuple[int, int]]:
        """Get positions of all food items"""
        return [food.get_position() for food in self.foods]
    
    def check_eaten(self, pos: Tuple[int, int]) -> bool:
        """
        Check if any food was eaten and respawn it
        
        Args:
            pos: Position to check
            
        Returns:
            True if food was eaten
        """
        for food in self.foods:
            if food.is_eaten(pos):
                return True
        return False
    
    def respawn_eaten(self, eaten_pos: Tuple[int, int], 
                     occupied_positions: Set[Tuple[int, int]]) -> bool:
        """
        Respawn food that was eaten
        
        Args:
            eaten_pos: Position where food was eaten
            occupied_positions: Current occupied positions
            
        Returns:
            True if food was found and respawned
        """
        for food in self.foods:
            if food.position == eaten_pos:
                food.respawn(occupied_positions)
                return True
        return False
    
    def get_closest_food(self, pos: Tuple[int, int]) -> Tuple[Tuple[int, int], float]:
        """
        Find the closest food to a given position
        
        Args:
            pos: Reference position
            
        Returns:
            Tuple of (closest_food_position, distance)
        """
        if not self.foods or not self.foods[0].position:
            return ((0, 0), float('inf'))
        
        closest_food = None
        min_distance = float('inf')
        
        x, y = pos
        for food in self.foods:
            if food.position:
                fx, fy = food.position
                distance = abs(x - fx) + abs(y - fy)  # Manhattan distance
                if distance < min_distance:
                    min_distance = distance
                    closest_food = food.position
        
        return (closest_food or (0, 0), min_distance)