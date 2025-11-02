"""
AI algorithms for Snake Maramari
Implements various AI strategies including A*, minimax, greedy, and random
"""

import random
import math
from typing import List, Tuple, Dict, Optional, Set
from .utils import (
    manhattan_distance, 
    a_star_pathfind, 
    get_direction_to_target,
    calculate_danger_score,
    get_safe_zone_score,
    predict_snake_positions
)
from .settings import DIRECTIONS, AI_ALGORITHMS, MINIMAX_DEPTH


class AIController:
    """Main AI controller that manages different algorithms"""
    
    def __init__(self, algorithm: str = 'greedy'):
        """
        Initialize AI controller
        
        Args:
            algorithm: AI algorithm to use
        """
        self.algorithm = algorithm
    
    def get_best_move(self, snake, food_pos: Tuple[int, int], 
                     other_snakes: List, grid_width: int, grid_height: int) -> str:
        """
        Get the best move for a snake using the specified algorithm
        
        Args:
            snake: The snake to move
            food_pos: Current food position
            other_snakes: List of other snakes
            grid_width: Width of the grid
            grid_height: Height of the grid
            
        Returns:
            Direction string for the best move
        """
        if not snake.is_alive:
            return snake.direction
        
        safe_moves = snake.get_safe_moves(grid_width, grid_height, other_snakes)
        
        if not safe_moves:
            # No safe moves, try any possible move
            possible_moves = snake.get_possible_moves(grid_width, grid_height)
            if possible_moves:
                return random.choice(possible_moves)
            else:
                return snake.direction  # No moves available, keep current direction
        
        if self.algorithm == 'greedy':
            return self._greedy_move(snake, food_pos, safe_moves, grid_width, grid_height)
        elif self.algorithm == 'a_star':
            return self._a_star_move(snake, food_pos, other_snakes, safe_moves, grid_width, grid_height)
        elif self.algorithm == 'minimax':
            return self._minimax_move(snake, food_pos, other_snakes, safe_moves, grid_width, grid_height)
        elif self.algorithm == 'random':
            return random.choice(safe_moves)
        else:
            return self._greedy_move(snake, food_pos, safe_moves, grid_width, grid_height)
    
    def _greedy_move(self, snake, food_pos: Tuple[int, int], 
                    safe_moves: List[str], grid_width: int, grid_height: int) -> str:
        """
        Greedy algorithm: move towards food while avoiding immediate danger
        
        Args:
            snake: The snake to move
            food_pos: Current food position
            safe_moves: List of safe moves
            grid_width: Width of the grid
            grid_height: Height of the grid
            
        Returns:
            Best direction according to greedy strategy
        """
        if not safe_moves:
            return snake.direction
        
        head_x, head_y = snake.get_head()
        best_move = safe_moves[0]
        min_distance = float('inf')
        
        # Choose move that gets closest to food
        for move in safe_moves:
            dx, dy = DIRECTIONS[move]
            new_pos = (head_x + dx, head_y + dy)
            distance = manhattan_distance(new_pos, food_pos)
            
            if distance < min_distance:
                min_distance = distance
                best_move = move
        
        return best_move
    
    def _a_star_move(self, snake, food_pos: Tuple[int, int], 
                    other_snakes: List, safe_moves: List[str], 
                    grid_width: int, grid_height: int) -> str:
        """
        A* pathfinding algorithm with danger avoidance
        
        Args:
            snake: The snake to move
            food_pos: Current food position
            other_snakes: List of other snakes
            safe_moves: List of safe moves
            grid_width: Width of the grid
            grid_height: Height of the grid
            
        Returns:
            Best direction according to A* strategy
        """
        if not safe_moves:
            return snake.direction
        
        head_pos = snake.get_head()
        
        # Create obstacle set (other snakes' bodies)
        obstacles = set()
        for other_snake in other_snakes:
            if other_snake.id != snake.id and other_snake.is_alive:
                obstacles.update(other_snake.body)
        
        # Try A* pathfinding to food
        path = a_star_pathfind(head_pos, food_pos, obstacles, grid_width, grid_height)
        
        if len(path) > 1:
            # Follow A* path
            next_pos = path[1]
            direction = get_direction_to_target(head_pos, next_pos)
            if direction in safe_moves:
                return direction
        
        # A* failed or suggested unsafe move, use enhanced greedy
        return self._enhanced_greedy_move(snake, food_pos, other_snakes, safe_moves, grid_width, grid_height)
    
    def _enhanced_greedy_move(self, snake, food_pos: Tuple[int, int], 
                            other_snakes: List, safe_moves: List[str], 
                            grid_width: int, grid_height: int) -> str:
        """
        Enhanced greedy move considering danger and space
        
        Args:
            snake: The snake to move
            food_pos: Current food position
            other_snakes: List of other snakes
            safe_moves: List of safe moves
            grid_width: Width of the grid
            grid_height: Height of the grid
            
        Returns:
            Best direction considering multiple factors
        """
        if not safe_moves:
            return snake.direction
        
        head_x, head_y = snake.get_head()
        best_move = safe_moves[0]
        best_score = float('-inf')
        
        for move in safe_moves:
            dx, dy = DIRECTIONS[move]
            new_pos = (head_x + dx, head_y + dy)
            
            # Calculate composite score
            food_distance = manhattan_distance(new_pos, food_pos)
            danger_score = calculate_danger_score(new_pos, other_snakes, grid_width, grid_height)
            safety_score = get_safe_zone_score(new_pos, other_snakes, grid_width, grid_height)
            
            # Combine scores (lower food distance is better, lower danger is better, higher safety is better)
            score = (
                -food_distance * 1.0 +      # Move towards food
                -danger_score * 2.0 +       # Avoid danger
                safety_score * 0.5          # Prefer safer areas
            )
            
            if score > best_score:
                best_score = score
                best_move = move
        
        return best_move
    
    def _minimax_move(self, snake, food_pos: Tuple[int, int], 
                     other_snakes: List, safe_moves: List[str], 
                     grid_width: int, grid_height: int) -> str:
        """
        Minimax algorithm with alpha-beta pruning
        
        Args:
            snake: The snake to move
            food_pos: Current food position
            other_snakes: List of other snakes
            safe_moves: List of safe moves
            grid_width: Width of the grid
            grid_height: Height of the grid
            
        Returns:
            Best direction according to minimax strategy
        """
        if not safe_moves:
            return snake.direction
        
        best_move = safe_moves[0]
        best_score = float('-inf')
        
        # Create a simplified game state for minimax
        for move in safe_moves:
            # Simulate the move
            simulated_snake = self._simulate_snake_move(snake, move)
            
            # Run minimax
            score = self._minimax(
                simulated_snake, other_snakes, food_pos, 
                MINIMAX_DEPTH - 1, False, float('-inf'), float('inf'),
                grid_width, grid_height
            )
            
            if score > best_score:
                best_score = score
                best_move = move
        
        return best_move
    
    def _random_move(self, safe_moves: List[str]) -> str:
        """
        Random movement algorithm
        
        Args:
            safe_moves: List of safe moves
            
        Returns:
            Random direction from safe moves
        """
        if not safe_moves:
            return 'RIGHT'  # Default direction if no safe moves
        return random.choice(safe_moves)
    
    def _minimax(self, snake, other_snakes: List, food_pos: Tuple[int, int], 
                depth: int, maximizing: bool, alpha: float, beta: float,
                grid_width: int, grid_height: int) -> float:
        """
        Minimax algorithm with alpha-beta pruning for multi-snake environment
        
        Args:
            snake: Current snake state
            other_snakes: List of other snakes
            food_pos: Current food position
            depth: Search depth remaining
            maximizing: Whether this is a maximizing player
            alpha: Alpha value for pruning
            beta: Beta value for pruning
            grid_width: Width of the grid
            grid_height: Height of the grid
            
        Returns:
            Evaluation score
        """
        # Base case: depth reached or snake dead
        if depth == 0 or not snake.is_alive:
            return self._evaluate_position(snake, other_snakes, food_pos, grid_width, grid_height)
        
        if maximizing:
            # Maximizing player: try to maximize our snake's score
            max_eval = float('-inf')
            safe_moves = snake.get_safe_moves(grid_width, grid_height, other_snakes)
            
            if not safe_moves:
                # No safe moves available, evaluate current position
                return self._evaluate_position(snake, other_snakes, food_pos, grid_width, grid_height)
            
            for move in safe_moves:
                try:
                    simulated_snake = self._simulate_snake_move(snake, move)
                    
                    # Check if move leads to food
                    grow = simulated_snake.get_head() == food_pos
                    if grow:
                        simulated_snake.score += 1
                    
                    eval_score = self._minimax(
                        simulated_snake, other_snakes, food_pos,
                        depth - 1, False, alpha, beta, grid_width, grid_height
                    )
                    max_eval = max(max_eval, eval_score)
                    alpha = max(alpha, eval_score)
                    
                    if beta <= alpha:
                        break  # Alpha-beta pruning
                        
                except Exception:
                    # If simulation fails, skip this move
                    continue
            
            return max_eval
        else:
            # Minimizing player: simulate opponent moves that could hurt us
            min_eval = float('inf')
            
            # Consider the most threatening opponent moves
            active_opponents = [s for s in other_snakes if s.is_alive and s.id != snake.id]
            
            if not active_opponents:
                # No opponents, just evaluate current position
                return self._evaluate_position(snake, other_snakes, food_pos, grid_width, grid_height)
            
            # Simulate moves of the closest/most threatening opponent
            closest_opponent = min(active_opponents, 
                                 key=lambda s: manhattan_distance(s.get_head(), snake.get_head()))
            
            opponent_moves = closest_opponent.get_safe_moves(grid_width, grid_height, [snake] + other_snakes)
            
            if not opponent_moves:
                return self._evaluate_position(snake, other_snakes, food_pos, grid_width, grid_height)
            
            # Limit opponent moves to prevent exponential explosion
            for move in opponent_moves[:3]:  # Consider only top 3 opponent moves
                try:
                    simulated_opponent = self._simulate_snake_move(closest_opponent, move)
                    updated_other_snakes = [s if s.id != closest_opponent.id else simulated_opponent 
                                          for s in other_snakes]
                    
                    eval_score = self._minimax(
                        snake, updated_other_snakes, food_pos,
                        depth - 1, True, alpha, beta, grid_width, grid_height
                    )
                    min_eval = min(min_eval, eval_score)
                    beta = min(beta, eval_score)
                    
                    if beta <= alpha:
                        break  # Alpha-beta pruning
                        
                except Exception:
                    # If simulation fails, skip this move
                    continue
            
            return min_eval if min_eval != float('inf') else self._evaluate_position(snake, other_snakes, food_pos, grid_width, grid_height)
    
    def _simulate_snake_move(self, snake, direction: str):
        """
        Create a simulated snake after making a move
        
        Args:
            snake: Original snake
            direction: Direction to move
            
        Returns:
            Simulated snake object
        """
        # Import here to avoid circular imports
        from .snake import Snake
        
        # Create a copy of the snake with correct constructor parameters
        simulated = Snake(
            snake_id=snake.id, 
            start_pos=snake.get_head(), 
            color=snake.color, 
            algorithm=snake.algorithm
        )
        
        # Copy the current state
        simulated.body = snake.body.copy()
        simulated.direction = direction
        simulated.next_direction = direction
        simulated.score = snake.score
        simulated.is_alive = snake.is_alive
        
        # Simulate the move
        if simulated.is_alive:
            simulated.move(grow=False)  # Assume no food eaten for simplification
        
        return simulated
    
    def _evaluate_position(self, snake, other_snakes: List, food_pos: Tuple[int, int],
                          grid_width: int, grid_height: int) -> float:
        """
        Evaluate the current position for minimax
        
        Args:
            snake: Snake to evaluate
            other_snakes: List of other snakes
            food_pos: Current food position
            grid_width: Width of the grid
            grid_height: Height of the grid
            
        Returns:
            Evaluation score
        """
        if not snake.is_alive:
            return -10000.0  # Heavily penalize death
        
        score = 0.0
        head_pos = snake.get_head()
        
        # 1. Survival bonus (being alive is most important)
        score += 1000.0
        
        # 2. Distance to food (PRIMARY OBJECTIVE - increased weight)
        food_distance = manhattan_distance(head_pos, food_pos)
        max_distance = grid_width + grid_height  # Normalize distance
        normalized_food_distance = food_distance / max_distance
        score -= normalized_food_distance * 800.0  # Increased from 200 to 800
        
        # 3. Snake length advantage (moderate reward)
        score += len(snake.body) * 30.0  # Reduced from 100 to 30
        
        # 4. Score advantage (reduced to prevent excessive trapping)
        score += snake.score * 150.0  # Reduced from 500 to 150
        
        # 5. Safety evaluation (avoid danger areas)
        danger = calculate_danger_score(head_pos, other_snakes, grid_width, grid_height)
        score -= danger * 50.0
        
        # 6. Available space (mobility)
        safety = get_safe_zone_score(head_pos, other_snakes, grid_width, grid_height)
        score += safety * 100.0
        
        # 7. Central position bonus (control territory)
        center_x, center_y = grid_width // 2, grid_height // 2
        center_distance = manhattan_distance(head_pos, (center_x, center_y))
        max_center_distance = manhattan_distance((0, 0), (center_x, center_y))
        if max_center_distance > 0:
            centrality = 1.0 - (center_distance / max_center_distance)
            score += centrality * 25.0
        
        # 8. Food acquisition incentive (new - reward being closest to food)
        closest_to_food = True
        for other_snake in other_snakes:
            if other_snake.is_alive:
                other_food_distance = manhattan_distance(other_snake.get_head(), food_pos)
                if other_food_distance < food_distance:
                    closest_to_food = False
                    break
        
        if closest_to_food:
            score += 300.0  # Significant bonus for being closest to food
        
        # 9. Competitive advantage (moderate rewards)
        for other_snake in other_snakes:
            if other_snake.is_alive:
                # Small bonus for being longer than opponents
                length_advantage = len(snake.body) - len(other_snake.body)
                score += length_advantage * 10.0  # Reduced from 20 to 10
                
                # Moderate bonus for being closer to food than opponents
                other_food_distance = manhattan_distance(other_snake.get_head(), food_pos)
                if food_distance < other_food_distance:
                    score += 25.0  # Reduced from 50 to 25
        
        return score


class AIManager:
    """Manages AI controllers for multiple snakes"""
    
    def __init__(self, algorithms: List[str]):
        """
        Initialize AI manager with different algorithms for each snake
        
        Args:
            algorithms: List of algorithm names for each snake
        """
        self.algorithms = algorithms  # Store for debugging
        self.controllers = [AIController(algo) for algo in algorithms]
    
    def get_moves(self, snakes: List, food_pos: Tuple[int, int], 
                 grid_width: int, grid_height: int) -> List[str]:
        """
        Get moves for all snakes
        
        Args:
            snakes: List of all snakes
            food_pos: Current food position
            grid_width: Width of the grid
            grid_height: Height of the grid
            
        Returns:
            List of moves for each snake
        """
        moves = []
        
        for i, snake in enumerate(snakes):
            if i < len(self.controllers) and snake.is_alive:
                other_snakes = [s for s in snakes if s.id != snake.id]
                move = self.controllers[i].get_best_move(
                    snake, food_pos, other_snakes, grid_width, grid_height
                )
                moves.append(move)
            else:
                moves.append(snake.direction)
        
        return moves