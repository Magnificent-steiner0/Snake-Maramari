"""
Main Game Loop for Snake Maramari
Handles Pygame setup, rendering, and user interface
"""

import pygame
import sys
import json
import os
from typing import List, Tuple, Dict, Optional
from .game import Game
from .settings import (
    WINDOW_WIDTH, WINDOW_HEIGHT, CELL_SIZE, FPS, COLORS, 
    GRID_WIDTH, GRID_HEIGHT, SNAKE_COLORS
)


class GameRenderer:
    """Handles all game rendering"""
    
    def __init__(self, screen: pygame.Surface):
        """
        Initialize renderer
        
        Args:
            screen: Pygame screen surface
        """
        self.screen = screen
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.large_font = pygame.font.Font(None, 48)
    
    def draw_grid(self):
        """Draw the game grid"""
        for x in range(0, WINDOW_WIDTH, CELL_SIZE):
            pygame.draw.line(self.screen, COLORS['GRAY'], (x, 0), (x, GRID_HEIGHT * CELL_SIZE))
        
        for y in range(0, GRID_HEIGHT * CELL_SIZE, CELL_SIZE):
            pygame.draw.line(self.screen, COLORS['GRAY'], (0, y), (WINDOW_WIDTH, y))
    
    def draw_snake(self, snake):
        """
        Draw a snake on the screen
        
        Args:
            snake: Snake object to draw
        """
        if not snake.is_alive:
            return
        
        for i, (x, y) in enumerate(snake.body):
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            
            if i == 0:  # Head
                # Draw head with a slightly different shade
                head_color = tuple(max(0, c - 30) for c in snake.color)
                pygame.draw.rect(self.screen, head_color, rect)
                pygame.draw.rect(self.screen, COLORS['BLACK'], rect, 2)
                
                # Draw eyes on head
                eye_size = 3
                eye_offset = 5
                if snake.direction == 'UP':
                    eye1 = (x * CELL_SIZE + eye_offset, y * CELL_SIZE + eye_offset)
                    eye2 = (x * CELL_SIZE + CELL_SIZE - eye_offset, y * CELL_SIZE + eye_offset)
                elif snake.direction == 'DOWN':
                    eye1 = (x * CELL_SIZE + eye_offset, y * CELL_SIZE + CELL_SIZE - eye_offset)
                    eye2 = (x * CELL_SIZE + CELL_SIZE - eye_offset, y * CELL_SIZE + CELL_SIZE - eye_offset)
                elif snake.direction == 'LEFT':
                    eye1 = (x * CELL_SIZE + eye_offset, y * CELL_SIZE + eye_offset)
                    eye2 = (x * CELL_SIZE + eye_offset, y * CELL_SIZE + CELL_SIZE - eye_offset)
                else:  # RIGHT
                    eye1 = (x * CELL_SIZE + CELL_SIZE - eye_offset, y * CELL_SIZE + eye_offset)
                    eye2 = (x * CELL_SIZE + CELL_SIZE - eye_offset, y * CELL_SIZE + CELL_SIZE - eye_offset)
                
                pygame.draw.circle(self.screen, COLORS['BLACK'], eye1, eye_size)
                pygame.draw.circle(self.screen, COLORS['BLACK'], eye2, eye_size)
            else:  # Body
                pygame.draw.rect(self.screen, snake.color, rect)
                pygame.draw.rect(self.screen, COLORS['BLACK'], rect, 1)
    
    def draw_food(self, food_positions: List[Tuple[int, int]]):
        """
        Draw food on the screen
        
        Args:
            food_positions: List of food positions
        """
        for x, y in food_positions:
            center_x = x * CELL_SIZE + CELL_SIZE // 2
            center_y = y * CELL_SIZE + CELL_SIZE // 2
            radius = CELL_SIZE // 2 - 2
            
            # Draw food as a circle
            pygame.draw.circle(self.screen, COLORS['FOOD_COLOR'], (center_x, center_y), radius)
            pygame.draw.circle(self.screen, COLORS['BLACK'], (center_x, center_y), radius, 2)
            
            # Add a small highlight
            highlight_radius = radius // 3
            highlight_x = center_x - radius // 3
            highlight_y = center_y - radius // 3
            pygame.draw.circle(self.screen, COLORS['WHITE'], (highlight_x, highlight_y), highlight_radius)
    
    def draw_ui(self, game: Game):
        """
        Draw the user interface
        
        Args:
            game: Game object
        """
        # Draw background for UI area
        ui_rect = pygame.Rect(0, GRID_HEIGHT * CELL_SIZE, WINDOW_WIDTH, 100)
        pygame.draw.rect(self.screen, COLORS['DARK_GRAY'], ui_rect)
        
        # Draw scores
        y_offset = GRID_HEIGHT * CELL_SIZE + 10
        x_offset = 10
        
        alive_count = 0
        for i, snake in enumerate(game.snakes):
            color = snake.color if snake.is_alive else COLORS['GRAY']
            status = "ALIVE" if snake.is_alive else "DEAD"
            if snake.is_alive:
                alive_count += 1
            
            # Snake info
            text = f"Snake {snake.id + 1} ({snake.algorithm}): {snake.score} - {status}"
            score_surface = self.small_font.render(text, True, color)
            self.screen.blit(score_surface, (x_offset, y_offset + i * 20))
        
        # Game info
        info_x = WINDOW_WIDTH - 200
        
        # Tick counter
        tick_text = f"Tick: {game.state.tick_count}"
        tick_surface = self.small_font.render(tick_text, True, COLORS['WHITE'])
        self.screen.blit(tick_surface, (info_x, y_offset))
        
        # Living snakes count
        alive_text = f"Living: {alive_count}"
        alive_surface = self.small_font.render(alive_text, True, COLORS['WHITE'])
        self.screen.blit(alive_surface, (info_x, y_offset + 20))
        
        # Target score
        target_text = f"Target: {game.state.winning_score if hasattr(game.state, 'winning_score') else 15}"
        target_surface = self.small_font.render(target_text, True, COLORS['WHITE'])
        self.screen.blit(target_surface, (info_x, y_offset + 40))
        
        # Instructions - move to right side to avoid overlap
        if not game.is_game_over():
            instructions = [
                "SPACE: Pause/Resume",
                "R: Restart Game",
                "Q: Quit"
            ]
            # Position instructions on the right side, below game info
            instruction_x = WINDOW_WIDTH - 200
            instruction_y = y_offset + 60  # Start below game info
            for i, instruction in enumerate(instructions):
                inst_surface = self.small_font.render(instruction, True, COLORS['LIGHT_GRAY'])
                self.screen.blit(inst_surface, (instruction_x, instruction_y + i * 15))
    
    def draw_game_over(self, winner):
        """
        Draw game over screen
        
        Args:
            winner: Winner snake or None
        """
        # Semi-transparent overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(COLORS['BLACK'])
        self.screen.blit(overlay, (0, 0))
        
        # Game over text
        if winner:
            text = f"Snake {winner.id + 1} Wins!"
            color = winner.color
        else:
            text = "Game Over - No Winner"
            color = COLORS['WHITE']
        
        game_over_surface = self.large_font.render(text, True, color)
        text_rect = game_over_surface.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 50))
        self.screen.blit(game_over_surface, text_rect)
        
        # Instructions
        instructions = [
            "Press R to restart",
            "Press Q to quit"
        ]
        
        for i, instruction in enumerate(instructions):
            inst_surface = self.font.render(instruction, True, COLORS['WHITE'])
            inst_rect = inst_surface.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 20 + i * 40))
            self.screen.blit(inst_surface, inst_rect)
    
    def draw_paused(self):
        """Draw paused screen"""
        # Semi-transparent overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(COLORS['BLACK'])
        self.screen.blit(overlay, (0, 0))
        
        # Paused text
        paused_surface = self.large_font.render("PAUSED", True, COLORS['WHITE'])
        text_rect = paused_surface.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
        self.screen.blit(paused_surface, text_rect)
        
        # Instructions
        inst_surface = self.font.render("Press SPACE to resume", True, COLORS['WHITE'])
        inst_rect = inst_surface.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 50))
        self.screen.blit(inst_surface, inst_rect)


class GameApp:
    """Main application class"""
    
    def __init__(self):
        """Initialize the game application"""
        pygame.init()
        
        # Set up display
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Snake Maramari - Multi-Snake AI Battle")
        self.clock = pygame.time.Clock()
        
        # Load configuration
        self.config = self.load_config()
        snake_algorithms = ['minimax', 'a_star', 'greedy', 'minimax']
        # Initialize game
        self.game = Game(num_snakes=4, snake_algorithms=snake_algorithms)
        
        # Initialize renderer
        self.renderer = GameRenderer(self.screen)
        
        # Game state
        self.running = True
    
    def load_config(self) -> Dict:
        """Load configuration from config file"""
        config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'config.json')
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            # Return default config if file not found or invalid
            return {
                'snake_algorithms': ['a_star', 'minimax', 'greedy', 'a_star'],
                'game': {'fps': 8}
            }
    
    def handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    self.running = False
                elif event.key == pygame.K_SPACE:
                    if self.game.is_paused():
                        self.game.resume()
                    else:
                        self.game.pause()
                elif event.key == pygame.K_r:
                    # Restart game - let game.py handle algorithm assignment
                    self.game.reset_game(num_snakes=4)
    
    def update(self):
        """Update game state"""
        if not self.game.is_paused():
            self.game.update()
    
    def render(self):
        """Render the game"""
        # Clear screen
        self.screen.fill(COLORS['BLACK'])
        
        # Draw grid
        self.renderer.draw_grid()
        
        # Draw food
        food_positions = self.game.food_manager.get_all_positions()
        self.renderer.draw_food(food_positions)
        
        # Draw snakes
        for snake in self.game.snakes:
            self.renderer.draw_snake(snake)
        
        # Draw UI
        self.renderer.draw_ui(self.game)
        
        # Draw overlays
        if self.game.is_game_over():
            self.renderer.draw_game_over(self.game.get_winner())
        elif self.game.is_paused():
            self.renderer.draw_paused()
        
        # Update display
        pygame.display.flip()
    
    def run(self):
        """Main game loop"""
        print("Starting Snake Maramari...")
        print("Controls:")
        print("  SPACE: Pause/Resume")
        print("  R: Restart Game")
        print("  Q: Quit")
        print("\nSnake Algorithms:")
        for i, snake in enumerate(self.game.snakes):
            print(f"  Snake {i + 1}: {snake.algorithm}")
        print("\nTarget Score: 15 points")
        print("=" * 50)
        
        fps = self.config.get('game', {}).get('fps', FPS)
        
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(fps)
        
        pygame.quit()
        sys.exit()


def main():
    """Main entry point"""
    app = GameApp()
    app.run()


if __name__ == "__main__":
    main()