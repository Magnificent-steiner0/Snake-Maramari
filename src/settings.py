"""
Game Settings and Configuration
Contains all game constants and settings for Snake Maramari
"""

# Grid and Display Settings
GRID_WIDTH = 30
GRID_HEIGHT = 20
CELL_SIZE = 20
WINDOW_WIDTH = GRID_WIDTH * CELL_SIZE
WINDOW_HEIGHT = GRID_HEIGHT * CELL_SIZE + 100  # Extra space for UI

# Game Settings
FPS = 30
WINNING_SCORE = 15
MAX_SNAKES = 4
INITIAL_SNAKE_LENGTH = 3

# Colors (RGB)
COLORS = {
    'BLACK': (0, 0, 0),
    'WHITE': (255, 255, 255),
    'RED': (255, 0, 0),
    'GREEN': (0, 255, 0),
    'BLUE': (0, 0, 255),
    'YELLOW': (255, 255, 0),
    'PURPLE': (128, 0, 128),
    'ORANGE': (255, 165, 0),
    'GRAY': (128, 128, 128),
    'DARK_GRAY': (64, 64, 64),
    'LIGHT_GRAY': (192, 192, 192),
    'FOOD_COLOR': (255, 0, 0)
}

# Snake Colors (one for each snake)
SNAKE_COLORS = [
    COLORS['GREEN'],
    COLORS['BLUE'],
    COLORS['YELLOW'],
    COLORS['PURPLE']
]

# Directions
DIRECTIONS = {
    'UP': (0, -1),
    'DOWN': (0, 1),
    'LEFT': (-1, 0),
    'RIGHT': (1, 0)
}

OPPOSITE_DIRECTIONS = {
    'UP': 'DOWN',
    'DOWN': 'UP',
    'LEFT': 'RIGHT',
    'RIGHT': 'LEFT'
}

# Starting positions for snakes (corners of the grid)
STARTING_POSITIONS = [
    (2, 2),                              # Top-left
    (GRID_WIDTH - 3, 2),                 # Top-right
    (2, GRID_HEIGHT - 3),                # Bottom-left
    (GRID_WIDTH - 3, GRID_HEIGHT - 3)    # Bottom-right
]

# AI Settings
AI_ALGORITHMS = {
    'A_STAR': 'a_star',
    'MINIMAX': 'minimax', 
    'GREEDY': 'greedy',
    'RANDOM': 'random'
}

# Minimax depth (affects performance vs intelligence)
MINIMAX_DEPTH = 3

# A* heuristic weights
A_STAR_FOOD_WEIGHT = 1.0
A_STAR_DANGER_WEIGHT = 2.0
A_STAR_LENGTH_WEIGHT = 0.5