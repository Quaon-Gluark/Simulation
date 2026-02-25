"""
Sprite Loading Module
Loads 16x16 PNG sprites
"""

import pygame

# Cache for loaded sprites
_sprite_cache = {}

def load_sprite(filename):
    """Load a 16x16 sprite from file"""
    if filename not in _sprite_cache:
        try:
            sprite = pygame.image.load(filename).convert_alpha()
            # Ensure it's 16x16
            if sprite.get_size() != (16, 16):
                sprite = pygame.transform.scale(sprite, (16, 16))
            _sprite_cache[filename] = sprite
        except:
            # If file not found, create a placeholder
            sprite = pygame.Surface((16, 16), pygame.SRCALPHA)
            sprite.fill((255, 0, 255))  # Magenta placeholder
            _sprite_cache[filename] = sprite
    
    return _sprite_cache[filename]

def get_sprite(sprite_type):
    """Get a sprite by type"""
    sprite_files = {
        'survivor': 'Critical_Danger.png',       # Red - not found
        'survivor_found': 'Mild_Danger.png',     # Yellow - found
        'survivor_rescued': 'No_Danger.png',     # Green - rescued
        'ground_team': 'Ground_Team.png',        # YOUR custom sprite!
        'drone': 'Drone.png',
        'obstacle': 'Debris.png'
    }
    
    if sprite_type in sprite_files:
        return load_sprite(sprite_files[sprite_type])
    else:
        # Return a placeholder
        sprite = pygame.Surface((16, 16), pygame.SRCALPHA)
        sprite.fill((255, 0, 255))
        return sprite

def get_ground_team_sprite():
    """Get ground team sprite"""
    return get_sprite('ground_team')
