# Snake Maramari - Multi-Snake AI Battle

A strategic snake game featuring multiple AI-controlled snakes competing for dominance using various algorithms including A*, Minimax, and Greedy strategies.

## Game Overview

Snake Maramari is an advanced implementation of the classic Snake game with multiple AI-controlled snakes battling on the same grid. Each snake uses different AI algorithms to navigate, hunt for food, and outmaneuver opponents.

### Core Game Mechanics

- **Multiple Snakes**: Up to 4 snakes compete simultaneously, each with unique colors and AI strategies
- **Food System**: Food spawns randomly; eating food increases snake size and score
- **Strategic Combat**: Snakes can eliminate opponents by forcing collisions
- **Crossing Rules**: Snakes can cross their own bodies but not other snakes' bodies
- **Score Transfer**: When a snake dies by hitting another snake, the victor gains the dead snake's score
- **Victory Condition**: First snake to reach 15 points wins

## AI Algorithms Implemented

### 1. A* Pathfinding (`a_star`)
- Uses A* algorithm to find optimal paths to food
- Incorporates danger avoidance and safe zone evaluation
- Balances food acquisition with survival
- Best for strategic, long-term planning

### 2. Minimax with Alpha-Beta Pruning (`minimax`)
- Simulates future game states to make optimal decisions
- Uses alpha-beta pruning for efficiency
- Considers opponent moves and counter-strategies
- Excellent for competitive play and tactical decisions

### 3. Greedy Algorithm (`greedy`)
- Always moves toward the closest food
- Enhanced with basic danger detection
- Fast decision-making with simple heuristics
- Good for aggressive, food-focused strategies

### 4. Random Movement (`random`)
- Makes random valid moves
- Useful for testing and as a baseline opponent
- Unpredictable movement patterns

## Installation and Setup

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Installation Steps

1. **Clone or Download the Project**
   ```bash
   cd snakemaramari
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Game**
   ```bash
   python -m src.main
   ```

### Dependencies
- `pygame >= 2.1.0` - Game engine and graphics
- `numpy >= 1.21.0` - Numerical computations for AI algorithms

## Game Controls

- **SPACE**: Pause/Resume the game
- **R**: Restart with new game
- **Q**: Quit the application

## Configuration

### Game Settings (`src/settings.py`)
- Grid dimensions and cell size
- Snake colors and starting positions
- AI algorithm parameters
- Game speed and scoring rules

### Custom Configuration (`config/config.json`)
```json
{
  "game": {
    "grid_width": 30,
    "grid_height": 20,
    "fps": 8,
    "winning_score": 15
  },
  "snake_algorithms": [
    "a_star",
    "minimax", 
    "greedy",
    "a_star"
  ]
}
```

## Project Structure

```
snakemaramari/
│
├── src/                   # Source code
│   ├── __init__.py        # Package initialization
│   ├── main.py            # Main game loop and Pygame setup
│   ├── game.py            # Core game logic and state management
│   ├── snake.py           # Snake class with movement and collision
│   ├── food.py            # Food spawning and management
│   ├── ai.py              # AI algorithms and decision making
│   ├── utils.py           # Utility functions and pathfinding
│   └── settings.py        # Game constants and configuration
│
├── config/                # Configuration files
│   ├── config.json        # Game settings
│   └── settings.json      # Additional settings (future use)
│
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

## Algorithm Details

### A* Implementation
The A* algorithm uses:
- **Manhattan Distance** heuristic for food targeting
- **Danger Score** calculation based on proximity to other snakes
- **Safe Zone** evaluation for survival planning
- **Dynamic obstacle** avoidance (other snakes' bodies)

### Minimax Strategy
Features include:
- **Game State Simulation** for future position prediction
- **Alpha-Beta Pruning** for computational efficiency
- **Multi-factor Evaluation** considering:
  - Distance to food
  - Snake length advantage
  - Current score differential
  - Available escape routes
  - Territory control

### Enhanced Greedy Algorithm
Improvements over basic greedy:
- **Danger Detection** to avoid immediate threats
- **Safety Scoring** for move evaluation
- **Food Distance** optimization
- **Boundary Awareness** for wall avoidance

## Game Features

### Visual Elements
- **Distinct Snake Colors**: Each snake has a unique color and visual style
- **Directional Indicators**: Snake heads show movement direction with eyes
- **Real-time Statistics**: Live score display and game information
- **Grid Overlay**: Optional grid lines for precise positioning
- **Game State Indicators**: Clear visual feedback for game over, pause, etc.

### Performance Optimizations
- **Efficient Collision Detection**: Optimized algorithms for real-time performance
- **Smart AI Calculations**: Depth-limited search with pruning
- **Memory Management**: Minimal object creation during gameplay
- **Configurable Frame Rate**: Adjustable game speed

## Gameplay Strategies

### For A* Snakes
- Excellent at finding efficient paths to food
- Good at avoiding dangerous situations
- May be too cautious in competitive situations

### For Minimax Snakes
- Strategic and calculated movements
- Excellent at predicting and countering opponent moves
- Can be slower due to computation requirements

### For Greedy Snakes
- Fast and aggressive food acquisition
- May fall into traps set by smarter opponents
- Good for early game advantage

## Advanced Features

### Collision System
- **Boundary Detection**: Snakes die when hitting walls
- **Self-Collision**: Snakes can cross their own body but die if head hits body
- **Inter-Snake Collision**: Head-to-body collisions transfer scores
- **Head-to-Head**: Simultaneous head collisions kill both snakes

### Score System
- **Food Points**: +1 point per food item consumed
- **Elimination Bonus**: Gain eliminated opponent's entire score
- **Victory Condition**: First to 15 points or last snake standing

### AI Customization
Each algorithm can be fine-tuned by modifying parameters in `settings.py`:
- Minimax search depth
- A* heuristic weights
- Danger calculation factors
- Safe zone evaluation criteria

## Troubleshooting

### Common Issues

1. **Import Errors**
   - Ensure all dependencies are installed: `pip install -r requirements.txt`
   - Run from project root: `python -m src.main`

2. **Performance Issues**
   - Reduce minimax depth in settings
   - Lower frame rate in config
   - Decrease grid size

3. **Display Problems**
   - Check pygame installation
   - Verify system graphics drivers
   - Try different screen resolutions

### Debug Mode
Enable debug information by modifying `config.json`:
```json
{
  "display": {
    "show_ai_info": true,
    "show_grid": true
  }
}
```

## Future Enhancements

### Planned Features
- **Neural Network AI**: Deep learning-based snake intelligence
- **Tournament Mode**: Automated competitions between algorithms
- **Replay System**: Save and analyze game sessions
- **Custom Maps**: Different arena layouts and obstacles
- **Multiplayer Support**: Human vs AI gameplay

### Algorithm Improvements
- **Genetic Algorithm**: Evolving snake behaviors
- **Reinforcement Learning**: Q-learning and policy gradients
- **Fuzzy Logic**: More nuanced decision-making
- **Swarm Intelligence**: Cooperative snake behaviors

## Contributing

We welcome contributions! Areas for improvement:
- New AI algorithms
- Performance optimizations
- Visual enhancements
- Bug fixes and testing
- Documentation improvements


## Credits

Developed as a demonstration of AI algorithms in competitive gaming environments. Inspired by classic Snake games and modern AI research.

---

**Enjoy the Battle of the Snakes!** 🐍🤖