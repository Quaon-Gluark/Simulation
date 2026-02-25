#!/usr/bin/env python3
# ============================================================================
# DISASTER RESPONSE SIMULATION - WITH TOOLTIPS
# ============================================================================

import pygame
import sys
import config
from simulation import Simulation
from sprites import get_sprite, get_ground_team_sprite

pygame.init()

# ============================================================================
# MENU SYSTEM
# ============================================================================

class Menu:
    """Scenario selection menu"""
    def __init__(self):
        self.width = 800
        self.height = 600
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Disaster Response - Select Scenario")
        
        self.font_title = pygame.font.Font(None, 64)
        self.font_button = pygame.font.Font(None, 36)
        self.font_desc = pygame.font.Font(None, 24)
        
        self.buttons = []
        self._create_buttons()
    
    def _create_buttons(self):
        """Create scenario selection buttons"""
        y = 150
        for key, scenario in config.SCENARIOS.items():
            button = {
                'key': key,
                'rect': pygame.Rect(150, y, 500, 80),
                'name': scenario['name'],
                'desc': scenario['description']
            }
            self.buttons.append(button)
            y += 100
    
    def run(self):
        """Run the menu"""
        clock = pygame.time.Clock()
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pygame.mouse.get_pos()
                    for button in self.buttons:
                        if button['rect'].collidepoint(mouse_pos):
                            return button['key']
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return None
            
            # Draw menu
            self.screen.fill((20, 25, 35))
            
            title = self.font_title.render("Disaster Response Simulation", True, (255, 255, 255))
            title_rect = title.get_rect(center=(self.width // 2, 60))
            self.screen.blit(title, title_rect)
            
            subtitle = self.font_desc.render("Select a scenario to begin", True, (200, 200, 200))
            subtitle_rect = subtitle.get_rect(center=(self.width // 2, 110))
            self.screen.blit(subtitle, subtitle_rect)
            
            mouse_pos = pygame.mouse.get_pos()
            for button in self.buttons:
                is_hover = button['rect'].collidepoint(mouse_pos)
                color = (70, 120, 200) if is_hover else (50, 80, 140)
                
                pygame.draw.rect(self.screen, color, button['rect'], border_radius=10)
                pygame.draw.rect(self.screen, (100, 150, 255), button['rect'], 3, border_radius=10)
                
                name_text = self.font_button.render(button['name'], True, (255, 255, 255))
                name_rect = name_text.get_rect(center=(button['rect'].centerx, button['rect'].centery - 15))
                self.screen.blit(name_text, name_rect)
                
                desc_text = self.font_desc.render(button['desc'], True, (200, 200, 200))
                desc_rect = desc_text.get_rect(center=(button['rect'].centerx, button['rect'].centery + 15))
                self.screen.blit(desc_text, desc_rect)
            
            pygame.display.flip()
            clock.tick(30)
        
        return None

# ============================================================================
# SIMULATION VIEW WITH TOOLTIPS
# ============================================================================

class SimulationView:
    """Main simulation display with tooltips"""
    def __init__(self, scenario_key):
        self.sim = Simulation(scenario_key)
        
        grid_pixel_size = config.GRID_SIZE * config.CELL_SIZE
        info_panel_width = 350
        self.width = grid_pixel_size + info_panel_width
        self.height = grid_pixel_size + 100
        
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption(f"Simulation - {config.SCENARIOS[scenario_key]['name']}")
        
        self.font_large = pygame.font.Font(None, 48)
        self.font_medium = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 24)
        self.font_tooltip = pygame.font.Font(None, 20)
        
        self.paused = False
        self.show_view_radius = False
        self.clock = pygame.time.Clock()
    
    def draw_grid(self):
        """Draw grid"""
        for x in range(config.GRID_SIZE):
            for y in range(config.GRID_SIZE):
                pixel_x = x * config.CELL_SIZE
                pixel_y = y * config.CELL_SIZE
                
                if self.sim.grid[x, y] == 1:
                    color = config.COLOR_OBSTACLE
                    pygame.draw.rect(self.screen, color,
                                   (pixel_x, pixel_y, config.CELL_SIZE, config.CELL_SIZE))
                    
                    sprite = get_sprite('obstacle')
                    if config.CELL_SIZE != 16:
                        sprite = pygame.transform.scale(sprite, (config.CELL_SIZE, config.CELL_SIZE))
                    sprite_x = pixel_x + (config.CELL_SIZE - sprite.get_width()) // 2
                    sprite_y = pixel_y + (config.CELL_SIZE - sprite.get_height()) // 2
                    self.screen.blit(sprite, (sprite_x, sprite_y))
                else:
                    if self.sim.surveyed[x, y]:
                        color = config.COLOR_SURVEYED
                    else:
                        color = config.COLOR_BACKGROUND
                    pygame.draw.rect(self.screen, color,
                                   (pixel_x, pixel_y, config.CELL_SIZE, config.CELL_SIZE))
                
                pygame.draw.rect(self.screen, config.COLOR_GRID,
                               (pixel_x, pixel_y, config.CELL_SIZE, config.CELL_SIZE), 1)
    
    def draw_survivors(self):
        """Draw survivors with pulsing circles"""
        for survivor in self.sim.survivors:
            pixel_x = survivor.x * config.CELL_SIZE
            pixel_y = survivor.y * config.CELL_SIZE
            center_x = pixel_x + config.CELL_SIZE // 2
            center_y = pixel_y + config.CELL_SIZE // 2
            
            # Choose sprite and pulse
            if survivor.rescued:
                sprite = get_sprite('survivor_rescued')
                pulse_color = config.COLOR_PULSE_SAFE
            elif survivor.being_rescued:
                # Show as being rescued (pulsing yellow-green)
                sprite = get_sprite('survivor_found')
                pulse_color = (200, 255, 100)  # Yellow-green
            elif survivor.found:
                sprite = get_sprite('survivor_found')
                pulse_color = config.COLOR_PULSE_MILD
            else:
                sprite = get_sprite('survivor')
                pulse_color = config.COLOR_PULSE_CRITICAL
            
            if config.CELL_SIZE != 16:
                sprite = pygame.transform.scale(sprite, (config.CELL_SIZE, config.CELL_SIZE))
            
            sprite_x = pixel_x + (config.CELL_SIZE - sprite.get_width()) // 2
            sprite_y = pixel_y + (config.CELL_SIZE - sprite.get_height()) // 2
            self.screen.blit(sprite, (sprite_x, sprite_y))
            
            # Pulsing circle
            pulse = abs((pygame.time.get_ticks() // 300) % 20 - 10)
            radius = config.CELL_SIZE // 2 + pulse
            pygame.draw.circle(self.screen, pulse_color, (center_x, center_y), radius, 2)
            
            # Show "RESCUING..." text if being rescued
            if survivor.being_rescued:
                text = self.font_tooltip.render("RESCUING...", True, (255, 255, 255))
                text_rect = text.get_rect(center=(center_x, center_y - config.CELL_SIZE))
                # Black background for text
                bg_rect = text_rect.inflate(4, 2)
                pygame.draw.rect(self.screen, (0, 0, 0, 200), bg_rect)
                self.screen.blit(text, text_rect)
    
    def draw_agents(self):
        """Draw agents with tooltips"""
        for agent in self.sim.agents:
            if not agent.active:
                continue
            
            pixel_x = agent.x * config.CELL_SIZE
            pixel_y = agent.y * config.CELL_SIZE
            center_x = pixel_x + config.CELL_SIZE // 2
            center_y = pixel_y + config.CELL_SIZE // 2
            
            # Choose sprite
            if agent.is_drone:
                sprite = get_sprite('drone')
                tooltip_text = "Drone"
                tooltip_color = (200, 150, 255)
            else:
                sprite = get_ground_team_sprite()
                sprite = pygame.transform.rotate(sprite, -agent.direction)
                tooltip_text = "Ground Team"
                tooltip_color = (150, 200, 255)
            
            if config.CELL_SIZE != 16:
                sprite = pygame.transform.scale(sprite, (config.CELL_SIZE, config.CELL_SIZE))
            
            sprite_x = pixel_x + (config.CELL_SIZE - sprite.get_width()) // 2
            sprite_y = pixel_y + (config.CELL_SIZE - sprite.get_height()) // 2
            self.screen.blit(sprite, (sprite_x, sprite_y))
            
            # TOOLTIP: Show label below agent
            text = self.font_tooltip.render(tooltip_text, True, (255, 255, 255))
            text_rect = text.get_rect(center=(center_x, center_y + config.CELL_SIZE))
            # Semi-transparent background
            bg_rect = text_rect.inflate(4, 2)
            bg_surface = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
            bg_surface.fill((0, 0, 0, 180))
            self.screen.blit(bg_surface, bg_rect.topleft)
            self.screen.blit(text, text_rect)
    
    def draw_info_panel(self):
        """Draw information panel"""
        panel_x = config.GRID_SIZE * config.CELL_SIZE + 10
        y = 20
        
        title = self.font_large.render("STATS", True, (255, 255, 255))
        self.screen.blit(title, (panel_x, y))
        y += 60
        
        stats = self.sim.get_stats()
        time_text = self.font_medium.render(f"Time: {stats['time']} min", True, (255, 255, 100))
        self.screen.blit(time_text, (panel_x, y))
        y += 50
        
        text = self.font_small.render(f"Total: {stats['total']}", True, (255, 255, 255))
        self.screen.blit(text, (panel_x, y))
        y += 30
        
        text = self.font_small.render(f"Found: {stats['found']}", True, (255, 255, 0))
        self.screen.blit(text, (panel_x, y))
        y += 30
        
        text = self.font_small.render(f"Rescued: {stats['rescued']}", True, (0, 255, 0))
        self.screen.blit(text, (panel_x, y))
        y += 30
        
        if stats['being_rescued'] > 0:
            text = self.font_small.render(f"Rescuing: {stats['being_rescued']}", True, (200, 255, 100))
            self.screen.blit(text, (panel_x, y))
            y += 30
        
        text = self.font_small.render(f"Searching: {stats['remaining']}", True, (255, 100, 100))
        self.screen.blit(text, (panel_x, y))
        y += 50
        
        if stats['survey_complete']:
            text = self.font_small.render("Survey: Complete ✓", True, (100, 255, 100))
        else:
            text = self.font_small.render(f"Active Drones: {stats['active_drones']}", True, (200, 200, 255))
        self.screen.blit(text, (panel_x, y))
        y += 50
        
        legend_title = self.font_medium.render("KEY:", True, (255, 255, 255))
        self.screen.blit(legend_title, (panel_x, y))
        y += 35
        
        sprite = get_sprite('survivor')
        self.screen.blit(sprite, (panel_x, y))
        text = self.font_small.render("= Critical", True, (255, 100, 100))
        self.screen.blit(text, (panel_x + 20, y))
        y += 20
        
        sprite = get_sprite('survivor_found')
        self.screen.blit(sprite, (panel_x, y))
        text = self.font_small.render("= Found", True, (255, 255, 100))
        self.screen.blit(text, (panel_x + 20, y))
        y += 20
        
        sprite = get_sprite('survivor_rescued')
        self.screen.blit(sprite, (panel_x, y))
        text = self.font_small.render("= Safe", True, (100, 255, 100))
        self.screen.blit(text, (panel_x + 20, y))
        y += 25
        
        sprite = get_ground_team_sprite()
        self.screen.blit(sprite, (panel_x, y))
        text = self.font_small.render("= Ground Team", True, (200, 200, 255))
        self.screen.blit(text, (panel_x + 20, y))
        y += 20
        
        sprite = get_sprite('drone')
        self.screen.blit(sprite, (panel_x, y))
        text = self.font_small.render("= Drone", True, (255, 100, 255))
        self.screen.blit(text, (panel_x + 20, y))
    
    def draw_controls(self):
        """Draw controls"""
        y = config.GRID_SIZE * config.CELL_SIZE + 20
        controls = ["SPACE=Pause", "R=Restart", "M=Menu", "Q=Quit"]
        for i, text in enumerate(controls):
            x = 20 + (i * 180)
            control_text = self.font_small.render(text, True, (255,255,255))
            self.screen.blit(control_text, (x, y))
    
    def draw_completion(self):
        """Draw completion message"""
        if self.sim.is_complete():
            overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.screen.blit(overlay, (0, 0))
            
            stats = self.sim.get_stats()
            
            text = self.font_large.render("ALL RESCUED!", True, (100, 255, 100))
            rect = text.get_rect(center=(self.width // 2, self.height // 2 - 40))
            self.screen.blit(text, rect)
            
            text = self.font_medium.render(f"Time: {stats['time']} minutes", True, (255, 255, 255))
            rect = text.get_rect(center=(self.width // 2, self.height // 2 + 10))
            self.screen.blit(text, rect)
            
            text = self.font_small.render("Press M for menu or R to restart", True, (200, 200, 200))
            rect = text.get_rect(center=(self.width // 2, self.height // 2 + 60))
            self.screen.blit(text, rect)
    
    def run(self):
        """Main loop"""
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 'quit'
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.paused = not self.paused
                    elif event.key == pygame.K_r:
                        return 'restart'
                    elif event.key == pygame.K_m:
                        return 'menu'
                    elif event.key == pygame.K_q:
                        return 'quit'
            
            if not self.paused and not self.sim.is_complete():
                self.sim.update()
            
            self.screen.fill((20, 25, 35))
            self.draw_grid()
            self.draw_survivors()
            self.draw_agents()
            self.draw_info_panel()
            self.draw_controls()
            self.draw_completion()
            
            pygame.display.flip()
            self.clock.tick(config.FPS)
        
        return 'quit'

# ============================================================================
# MAIN
# ============================================================================

def main():
    """Main application entry point"""
    current_scenario = None
    
    while True:
        menu = Menu()
        scenario = menu.run()
        
        if scenario is None:
            break
        
        current_scenario = scenario
        
        while True:
            sim_view = SimulationView(current_scenario)
            result = sim_view.run()
            
            if result == 'quit':
                pygame.quit()
                sys.exit()
            elif result == 'menu':
                break
            elif result == 'restart':
                continue
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
