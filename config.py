# ============================================================================
# CONFIGURATION - Disaster Response Simulation
# ============================================================================

# Grid and Map Settings
GRID_SIZE = 40              # Size of the map (40x40 squares)
NUM_SURVIVORS = 20          # How many people to rescue
NUM_OBSTACLES = 40          # How many debris/obstacles

# Display Settings
CELL_SIZE = 16              # Size of each square on screen (16x16 for sprites)
FPS = 15                    # Animation speed

# Colors (RGB) - Disaster atmosphere
COLOR_BACKGROUND = (139, 115, 85)        # Light brown (disaster/debris)
COLOR_SURVEYED = (160, 135, 105)         # Lighter brown (surveyed area)
COLOR_GRID = (110, 90, 70)               # Darker brown grid lines
COLOR_OBSTACLE = (90, 75, 60)            # Dark brown obstacles

# Pulsing circle colors
COLOR_PULSE_CRITICAL = (255, 0, 0)       # Red for not found
COLOR_PULSE_MILD = (255, 255, 0)         # Yellow for found
COLOR_PULSE_SAFE = (0, 255, 0)           # Green for rescued

# Vision Settings
GROUND_VIEW_RADIUS = 2      # Ground teams can see 2 squares away
DRONE_VIEW_RADIUS = 6       # Drones can see 6 squares away

# Drone Survey Pattern
DRONE_SURVEY_SPACING = 6    # Closer spacing for complete coverage

# Scenarios (selected from menu)
SCENARIOS = {
    'baseline': {
        'name': 'Baseline - Ground Only',
        'description': 'Traditional search with 5 ground teams',
        'ground_teams': 5,
        'drones': 0,
        'ground_speed': 1
    },
    'light': {
        'name': 'Light Drone Support',
        'description': '3 ground teams + 2 drones',
        'ground_teams': 3,
        'drones': 2,
        'ground_speed': 1
    },
    'standard': {
        'name': 'Standard Drone Support',
        'description': '5 ground teams + 3 drones',
        'ground_teams': 5,
        'drones': 3,
        'ground_speed': 1
    },
    'heavy': {
        'name': 'Heavy Drone Support',
        'description': '5 ground teams + 5 drones',
        'ground_teams': 5,
        'drones': 5,
        'ground_speed': 1
    }
}
