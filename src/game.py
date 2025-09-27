"""
Core Game Logic for Snake Maramari
Handles game state, collision detection, simultaneous movement, and win conditions
"""

import random
from typing import List, Tuple, Dict, Set, Optional
from .snake import Snake
from .food import FoodManager
from .ai import AIManager
from .settings import (
    GRID_WIDTH, GRID_HEIGHT, STARTING_POSITIONS, SNAKE_COLORS, 
    MAX_SNAKES, WINNING_SCORE, AI_ALGORITHMS
)


class GameState:
    """Represents the current state of the game"""
    
    def __init__(self):
        """Initialize game state"""
        self.is_running = True
        self.is_paused = False
        self.winner = None
        self.game_over = False
        self.tick_count = 0
    
    def reset(self):
        """Reset game state"""
        self.is_running = True
        self.is_paused = False
        self.winner = None
        self.game_over = False
        self.tick_count = 0


class Game:
    """Main game class that manages all game logic"""
    
    def __init__(self, num_snakes: int = 4, snake_algorithms: Optional[List[str]] = None):
        """
        Initialize the game
        
        Args:
            num_snakes: Number of snakes to create (max 4)
            snake_algorithms: List of AI algorithms for each snake
        """
        self.grid_width = GRID_WIDTH
        self.grid_height = GRID_HEIGHT
        self.num_snakes = min(num_snakes, MAX_SNAKES)
        
        # Game state
        self.state = GameState()
        
        # Initialize snakes
        self.snakes = []
        if snake_algorithms is None:
            snake_algorithms = ['a_star', 'a_star', 'a_star', 'a_star'][:num_snakes]
        
        print(f"Debug: Snake algorithms assigned: {snake_algorithms}")
        
        for i in range(self.num_snakes):
            snake = Snake(
                snake_id=i,
                start_pos=STARTING_POSITIONS[i],
                color=SNAKE_COLORS[i],
                algorithm=snake_algorithms[i] if i < len(snake_algorithms) else 'greedy'
            )
            self.snakes.append(snake)
            print(f"Debug: Snake {i} ({SNAKE_COLORS[i]}) created")
        
        # Initialize food manager
        self.food_manager = FoodManager(self.grid_width, self.grid_height, food_count=1)
        
        # Initialize AI manager
        self.ai_manager = AIManager(snake_algorithms[:num_snakes])
        print(f"Debug: AI Manager initialized with: {self.ai_manager.algorithms}")
        
        # Spawn initial food
        self._spawn_initial_food()
    
    def _spawn_initial_food(self):
        """Spawn initial food avoiding snake positions"""
        occupied_positions = set()
        for snake in self.snakes:
            occupied_positions.update(snake.body)
        
        self.food_manager.spawn_all(occupied_positions)
    
    def get_occupied_positions(self) -> Set[Tuple[int, int]]:
        """Get all positions occupied by living snakes"""
        occupied = set()
        for snake in self.snakes:
            if snake.is_alive:
                occupied.update(snake.body)
        return occupied
    
    def update(self) -> bool:
        """
        Update game state for one tick
        
        Returns:
            True if game should continue, False if game over
        """
        if self.state.game_over or self.state.is_paused:
            return not self.state.game_over
        
        self.state.tick_count += 1
        
        # Get AI moves for all living snakes
        living_snakes = [snake for snake in self.snakes if snake.is_alive]
        if not living_snakes:
            self.state.game_over = True
            return False
        
        food_pos = self.food_manager.get_all_positions()[0]  # Get first food position
        moves = self.ai_manager.get_moves(self.snakes, food_pos, self.grid_width, self.grid_height)
        
        # Set directions for all snakes
        for i, snake in enumerate(self.snakes):
            if i < len(moves) and snake.is_alive:
                snake.set_direction(moves[i])
        
        # Move all snakes simultaneously
        self._move_all_snakes()
        
        # Handle food consumption
        self._handle_food_consumption()
        
        # Handle collisions
        self._handle_collisions()
        
        # Check win condition
        self._check_win_condition()
        
        return not self.state.game_over
    
    def _move_all_snakes(self):
        """Move all living snakes simultaneously"""
        for snake in self.snakes:
            if snake.is_alive:
                snake.move(grow=False)  # Growth is handled separately after food check
    
    def _handle_food_consumption(self):
        """Check if any snake ate food and handle growth"""
        food_positions = self.food_manager.get_all_positions()
        
        for snake in self.snakes:
            if not snake.is_alive:
                continue
            
            head_pos = snake.get_head()
            
            # Check if snake ate food
            for food_pos in food_positions:
                if head_pos == food_pos:
                    # Snake ate food
                    snake.grow()
                    
                    # Add a new segment to the tail
                    if len(snake.body) > 1:
                        tail = snake.body[-1]
                        second_last = snake.body[-2]
                        # Add new segment in the opposite direction of movement
                        new_tail_x = tail[0] + (tail[0] - second_last[0])
                        new_tail_y = tail[1] + (tail[1] - second_last[1])
                        snake.body.append((new_tail_x, new_tail_y))
                    else:
                        # Single segment snake, just duplicate the head
                        snake.body.append(head_pos)
                    
                    # Respawn food
                    occupied_positions = self.get_occupied_positions()
                    self.food_manager.respawn_eaten(food_pos, occupied_positions)
                    
                    break  # Snake can only eat one food per turn
    
    def _handle_collisions(self):
        """Handle all collision types"""
        snakes_to_kill = []
        score_transfers = []
        
        # Check boundary collisions
        for snake in self.snakes:
            if not snake.is_alive:
                continue
            
            head_x, head_y = snake.get_head()
            
            # Check boundary collision
            if (head_x < 0 or head_x >= self.grid_width or 
                head_y < 0 or head_y >= self.grid_height):
                snakes_to_kill.append(snake.id)
                continue
            
            # Check self-collision (head hitting body, but crossing is allowed per rules)
            if snake.check_self_collision():
                snakes_to_kill.append(snake.id)
                continue
        
        # Check snake-to-snake collisions
        for i, snake1 in enumerate(self.snakes):
            if not snake1.is_alive or snake1.id in snakes_to_kill:
                continue
            
            head_pos = snake1.get_head()
            
            for j, snake2 in enumerate(self.snakes):
                if i == j or not snake2.is_alive or snake2.id in snakes_to_kill:
                    continue
                
                # Check if snake1's head hits snake2's body
                if head_pos in snake2.body:
                    snakes_to_kill.append(snake1.id)
                    # Snake2 gets snake1's score
                    score_transfers.append((snake1.id, snake2.id, snake1.score))
                    break
        
        # Handle head-to-head collisions (both snakes die)
        head_positions = {}
        for snake in self.snakes:
            if snake.is_alive and snake.id not in snakes_to_kill:
                head_pos = snake.get_head()
                if head_pos in head_positions:
                    # Head-to-head collision
                    other_snake_id = head_positions[head_pos]
                    if snake.id not in snakes_to_kill:
                        snakes_to_kill.append(snake.id)
                    if other_snake_id not in snakes_to_kill:
                        snakes_to_kill.append(other_snake_id)
                else:
                    head_positions[head_pos] = snake.id
        
        # Apply score transfers before killing snakes
        for dead_snake_id, beneficiary_id, score in score_transfers:
            beneficiary = self.get_snake_by_id(beneficiary_id)
            if beneficiary and beneficiary.is_alive:
                beneficiary.add_score(score)
        
        # Kill snakes
        for snake_id in snakes_to_kill:
            snake = self.get_snake_by_id(snake_id)
            if snake:
                snake.kill()
    
    def _check_win_condition(self):
        """Check if any snake has won the game"""
        for snake in self.snakes:
            if snake.is_alive and snake.score >= WINNING_SCORE:
                self.state.winner = snake
                self.state.game_over = True
                return
        
        # Check if only one snake remains
        living_snakes = [snake for snake in self.snakes if snake.is_alive]
        if len(living_snakes) == 1:
            self.state.winner = living_snakes[0]
            self.state.game_over = True
        elif len(living_snakes) == 0:
            # All snakes died
            self.state.game_over = True
    
    def get_snake_by_id(self, snake_id: int) -> Optional[Snake]:
        """Get snake by ID"""
        for snake in self.snakes:
            if snake.id == snake_id:
                return snake
        return None
    
    def get_living_snakes(self) -> List[Snake]:
        """Get all living snakes"""
        return [snake for snake in self.snakes if snake.is_alive]
    
    def get_game_stats(self) -> Dict:
        """Get current game statistics"""
        stats = {
            'tick': self.state.tick_count,
            'living_snakes': len(self.get_living_snakes()),
            'game_over': self.state.game_over,
            'winner': self.state.winner.id if self.state.winner else None,
            'scores': [(snake.id, snake.score, snake.is_alive) for snake in self.snakes],
            'food_position': self.food_manager.get_all_positions()[0] if self.food_manager.get_all_positions() else None
        }
        return stats
    
    def reset_game(self, num_snakes: int = 4, snake_algorithms: Optional[List[str]] = None):
        """
        Reset the game to initial state
        
        Args:
            num_snakes: Number of snakes for new game
            snake_algorithms: AI algorithms for new game
        """
        print(f"Debug: reset_game called with snake_algorithms: {snake_algorithms}")
        if snake_algorithms is None:
            snake_algorithms = ['a_star', 'a_star', 'a_star', 'a_star'][:num_snakes]
            
        self.__init__(num_snakes, snake_algorithms)
    
    def pause(self):
        """Pause the game"""
        self.state.is_paused = True
    
    def resume(self):
        """Resume the game"""
        self.state.is_paused = False
    
    def is_running(self) -> bool:
        """Check if game is running"""
        return self.state.is_running and not self.state.game_over
    
    def is_paused(self) -> bool:
        """Check if game is paused"""
        return self.state.is_paused
    
    def is_game_over(self) -> bool:
        """Check if game is over"""
        return self.state.game_over
    
    def get_winner(self) -> Optional[Snake]:
        """Get the winner snake"""
        return self.state.winner