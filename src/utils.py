"""
Utility functions for Snake Maramari
Contains helper functions for collision detection, pathfinding, and game mechanics
"""

import math
from typing import List, Tuple, Set, Dict, Optional
from collections import deque
import heapq


def manhattan_distance(pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
    """
    Calculate Manhattan distance between two positions
    
    Args:
        pos1: First position (x, y)
        pos2: Second position (x, y)
        
    Returns:
        Manhattan distance
    """
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])


def euclidean_distance(pos1: Tuple[int, int], pos2: Tuple[int, int]) -> float:
    """
    Calculate Euclidean distance between two positions
    
    Args:
        pos1: First position (x, y)
        pos2: Second position (x, y)
        
    Returns:
        Euclidean distance
    """
    return math.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)


def is_valid_position(pos: Tuple[int, int], grid_width: int, grid_height: int) -> bool:
    """
    Check if a position is within grid bounds
    
    Args:
        pos: Position to check (x, y)
        grid_width: Width of the grid
        grid_height: Height of the grid
        
    Returns:
        True if position is valid
    """
    x, y = pos
    return 0 <= x < grid_width and 0 <= y < grid_height


def get_neighbors(pos: Tuple[int, int], grid_width: int, grid_height: int) -> List[Tuple[int, int]]:
    """
    Get all valid neighboring positions
    
    Args:
        pos: Current position (x, y)
        grid_width: Width of the grid
        grid_height: Height of the grid
        
    Returns:
        List of valid neighboring positions
    """
    x, y = pos
    neighbors = []
    
    # Check all four directions
    directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]  # up, down, right, left
    
    for dx, dy in directions:
        new_x, new_y = x + dx, y + dy
        if is_valid_position((new_x, new_y), grid_width, grid_height):
            neighbors.append((new_x, new_y))
    
    return neighbors


def a_star_pathfind(start: Tuple[int, int], goal: Tuple[int, int], 
                   obstacles: Set[Tuple[int, int]], grid_width: int, 
                   grid_height: int) -> List[Tuple[int, int]]:
    """
    A* pathfinding algorithm
    
    Args:
        start: Starting position
        goal: Goal position
        obstacles: Set of obstacle positions
        grid_width: Width of the grid
        grid_height: Height of the grid
        
    Returns:
        List of positions representing the path (empty if no path found)
    """
    if start == goal:
        return [start]
    
    if goal in obstacles:
        return []
    
    # Priority queue: (f_score, g_score, position, path)
    open_set = [(0, 0, start, [start])]
    closed_set = set()
    
    while open_set:
        f_score, g_score, current, path = heapq.heappop(open_set)
        
        if current in closed_set:
            continue
            
        closed_set.add(current)
        
        if current == goal:
            return path
        
        for neighbor in get_neighbors(current, grid_width, grid_height):
            if neighbor in closed_set or neighbor in obstacles:
                continue
            
            tentative_g = g_score + 1
            h_score = manhattan_distance(neighbor, goal)
            f_score = tentative_g + h_score
            
            new_path = path + [neighbor]
            heapq.heappush(open_set, (f_score, tentative_g, neighbor, new_path))
    
    return []  # No path found


def get_direction_to_target(current: Tuple[int, int], target: Tuple[int, int]) -> str:
    """
    Get the direction from current position to target
    
    Args:
        current: Current position (x, y)
        target: Target position (x, y)
        
    Returns:
        Direction string ('UP', 'DOWN', 'LEFT', 'RIGHT')
    """
    dx = target[0] - current[0]
    dy = target[1] - current[1]
    
    # Choose the direction with larger absolute difference
    if abs(dx) > abs(dy):
        return 'RIGHT' if dx > 0 else 'LEFT'
    else:
        return 'DOWN' if dy > 0 else 'UP'


def calculate_danger_score(pos: Tuple[int, int], snakes: List, 
                         grid_width: int, grid_height: int) -> float:
    """
    Calculate how dangerous a position is based on proximity to other snakes
    
    Args:
        pos: Position to evaluate
        snakes: List of snake objects
        grid_width: Width of the grid
        grid_height: Height of the grid
        
    Returns:
        Danger score (higher = more dangerous)
    """
    danger = 0.0
    
    for snake in snakes:
        if not snake.is_alive:
            continue
            
        # Check distance to snake head (most dangerous)
        head_distance = manhattan_distance(pos, snake.get_head())
        if head_distance <= 2:
            danger += 10.0 / max(head_distance, 1)
        
        # Check distance to snake body
        for segment in snake.body:
            segment_distance = manhattan_distance(pos, segment)
            if segment_distance <= 1:
                danger += 5.0 / max(segment_distance, 1)
    
    # Add border danger
    x, y = pos
    border_distance = min(x, y, grid_width - 1 - x, grid_height - 1 - y)
    if border_distance <= 1:
        danger += 3.0
    
    return danger


def flood_fill_area(start: Tuple[int, int], obstacles: Set[Tuple[int, int]], 
                   grid_width: int, grid_height: int) -> int:
    """
    Calculate the area accessible from a starting position using flood fill
    
    Args:
        start: Starting position
        obstacles: Set of obstacle positions
        grid_width: Width of the grid
        grid_height: Height of the grid
        
    Returns:
        Number of accessible cells
    """
    if start in obstacles:
        return 0
    
    visited = set()
    queue = deque([start])
    
    while queue:
        current = queue.popleft()
        
        if current in visited or current in obstacles:
            continue
            
        visited.add(current)
        
        for neighbor in get_neighbors(current, grid_width, grid_height):
            if neighbor not in visited and neighbor not in obstacles:
                queue.append(neighbor)
    
    return len(visited)


def predict_snake_positions(snake, steps: int) -> List[Tuple[int, int]]:
    """
    Predict where a snake will be after a certain number of steps
    Assumes snake continues in current direction
    
    Args:
        snake: Snake object
        steps: Number of steps to predict
        
    Returns:
        List of predicted positions
    """
    if not snake.is_alive:
        return []
    
    predicted = []
    current_head = snake.get_head()
    
    # Get direction vector
    from .settings import DIRECTIONS
    dx, dy = DIRECTIONS[snake.direction]
    
    for i in range(1, steps + 1):
        new_x = current_head[0] + dx * i
        new_y = current_head[1] + dy * i
        predicted.append((new_x, new_y))
    
    return predicted


def get_safe_zone_score(pos: Tuple[int, int], snakes: List, 
                       grid_width: int, grid_height: int) -> float:
    """
    Calculate how safe a position is in terms of available escape routes
    
    Args:
        pos: Position to evaluate
        snakes: List of snake objects
        grid_width: Width of the grid
        grid_height: Height of the grid
        
    Returns:
        Safety score (higher = safer)
    """
    # Get all obstacles (snake bodies)
    obstacles = set()
    for snake in snakes:
        if snake.is_alive:
            obstacles.update(snake.body)
    
    # Calculate accessible area from this position
    accessible_area = flood_fill_area(pos, obstacles, grid_width, grid_height)
    
    # Normalize by total grid size
    total_area = grid_width * grid_height
    safety_score = accessible_area / total_area
    
    return safety_score


def get_board_control_score(snake, grid_width: int, grid_height: int) -> float:
    """
    Calculate how much of the board a snake controls
    
    Args:
        snake: Snake object to evaluate
        grid_width: Width of the grid
        grid_height: Height of the grid
        
    Returns:
        Control score (0.0 to 1.0)
    """
    if not snake.is_alive:
        return 0.0
    
    # Simple heuristic: longer snakes control more board
    total_possible_length = grid_width * grid_height
    control_score = len(snake.body) / total_possible_length
    
    # Bonus for central positions
    head_x, head_y = snake.get_head()
    center_x, center_y = grid_width // 2, grid_height // 2
    center_distance = manhattan_distance((head_x, head_y), (center_x, center_y))
    max_center_distance = manhattan_distance((0, 0), (center_x, center_y))
    
    centrality_bonus = 1.0 - (center_distance / max_center_distance)
    control_score += centrality_bonus * 0.1  # Small bonus for being central
    
    return min(control_score, 1.0)