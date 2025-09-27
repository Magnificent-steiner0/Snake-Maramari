"""
Snake class for Snake Maramari
Handles individual snake behavior, movement, and growth
"""

from typing import List, Tuple, Optional
from .settings import DIRECTIONS, OPPOSITE_DIRECTIONS, INITIAL_SNAKE_LENGTH


class Snake:
    """Represents a single snake in the game"""
    
    def __init__(self, snake_id: int, start_pos: Tuple[int, int], color: Tuple[int, int, int], 
                 algorithm: str = 'greedy'):
        """
        Initialize a snake
        
        Args:
            snake_id: Unique identifier for the snake
            start_pos: Starting position (x, y)
            color: RGB color tuple
            algorithm: AI algorithm to use ('greedy', 'a_star', 'minimax', 'random')
        """
        self.id = snake_id
        self.color = color
        self.algorithm = algorithm
        self.score = 0
        self.is_alive = True
        
        # Initialize body with starting length
        self.body = []
        x, y = start_pos
        for i in range(INITIAL_SNAKE_LENGTH):
            self.body.append((x - i, y))
        
        # Starting direction (towards center of grid)
        self.direction = 'RIGHT'
        self.next_direction = 'RIGHT'
        
    def get_head(self) -> Tuple[int, int]:
        """Get the head position of the snake"""
        return self.body[0] if self.body else (0, 0)
    
    def get_tail(self) -> Tuple[int, int]:
        """Get the tail position of the snake"""
        return self.body[-1] if self.body else (0, 0)
    
    def set_direction(self, new_direction: str) -> None:
        """
        Set the next direction for the snake
        Prevents immediate reverse direction to avoid self-collision
        """
        if new_direction in DIRECTIONS and new_direction != OPPOSITE_DIRECTIONS.get(self.direction):
            self.next_direction = new_direction
    
    def move(self, grow: bool = False) -> Tuple[int, int]:
        """
        Move the snake in the current direction
        
        Args:
            grow: Whether the snake should grow (ate food)
            
        Returns:
            The new head position
        """
        if not self.is_alive:
            return self.get_head()
        
        # Update direction
        self.direction = self.next_direction
        
        # Calculate new head position
        head_x, head_y = self.get_head()
        dir_x, dir_y = DIRECTIONS[self.direction]
        new_head = (head_x + dir_x, head_y + dir_y)
        
        # Add new head
        self.body.insert(0, new_head)
        
        # Remove tail unless growing
        if not grow:
            self.body.pop()
        
        return new_head
    
    def grow(self) -> None:
        """Grow the snake by one segment"""
        self.score += 1
    
    def kill(self) -> int:
        """
        Kill the snake and return its score
        
        Returns:
            The snake's score before death
        """
        self.is_alive = False
        score = self.score
        self.score = 0
        return score
    
    def add_score(self, points: int) -> None:
        """Add points to the snake's score"""
        self.score += points
    
    def check_self_collision(self, pos: Optional[Tuple[int, int]] = None) -> bool:
        """
        Check if the snake collides with itself
        Note: According to game rules, snakes CAN cross their own body
        This method checks for head-to-body collision only
        
        Args:
            pos: Position to check (defaults to current head)
            
        Returns:
            True if collision detected
        """
        if pos is None:
            pos = self.get_head()
        
        # Check if head position matches any body segment (excluding head itself)
        return pos in self.body[1:]
    
    def check_collision_with_other(self, other_snake: 'Snake', 
                                 pos: Optional[Tuple[int, int]] = None) -> bool:
        """
        Check if this snake collides with another snake
        
        Args:
            other_snake: The other snake to check collision with
            pos: Position to check (defaults to current head)
            
        Returns:
            True if collision detected
        """
        if not other_snake.is_alive:
            return False
            
        if pos is None:
            pos = self.get_head()
        
        # Check collision with other snake's body
        return pos in other_snake.body
    
    def get_possible_moves(self, grid_width: int, grid_height: int) -> List[str]:
        """
        Get all possible valid moves for the snake
        
        Args:
            grid_width: Width of the game grid
            grid_height: Height of the game grid
            
        Returns:
            List of valid direction strings
        """
        if not self.is_alive:
            return []
        
        valid_moves = []
        head_x, head_y = self.get_head()
        
        for direction, (dx, dy) in DIRECTIONS.items():
            # Don't allow immediate reverse
            if direction == OPPOSITE_DIRECTIONS.get(self.direction):
                continue
                
            new_x, new_y = head_x + dx, head_y + dy
            
            # Check bounds
            if 0 <= new_x < grid_width and 0 <= new_y < grid_height:
                # Check self-collision (head-to-body only, per game rules)
                if not self.check_self_collision((new_x, new_y)):
                    valid_moves.append(direction)
        
        return valid_moves
    
    def get_safe_moves(self, grid_width: int, grid_height: int, 
                      other_snakes: List['Snake']) -> List[str]:
        """
        Get moves that are safe from other snakes
        
        Args:
            grid_width: Width of the game grid
            grid_height: Height of the game grid
            other_snakes: List of other snakes to avoid
            
        Returns:
            List of safe direction strings
        """
        possible_moves = self.get_possible_moves(grid_width, grid_height)
        safe_moves = []
        
        head_x, head_y = self.get_head()
        
        for direction in possible_moves:
            dx, dy = DIRECTIONS[direction]
            new_pos = (head_x + dx, head_y + dy)
            
            # Check collision with other snakes
            is_safe = True
            for other_snake in other_snakes:
                if other_snake.id != self.id and self.check_collision_with_other(other_snake, new_pos):
                    is_safe = False
                    break
            
            if is_safe:
                safe_moves.append(direction)
        
        return safe_moves
    
    def distance_to(self, pos: Tuple[int, int]) -> float:
        """
        Calculate Manhattan distance to a position
        
        Args:
            pos: Target position (x, y)
            
        Returns:
            Manhattan distance
        """
        head_x, head_y = self.get_head()
        return abs(head_x - pos[0]) + abs(head_y - pos[1])
    
    def __repr__(self) -> str:
        """String representation of the snake"""
        status = "alive" if self.is_alive else "dead"
        return f"Snake({self.id}, {self.algorithm}, score={self.score}, {status})"