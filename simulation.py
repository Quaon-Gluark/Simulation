# ============================================================================
# SIMULATION ENGINE - FIXED WITH GROUND SURVEYING & RESCUE DELAY
# ============================================================================

import numpy as np
import random
import config
import heapq

class Survivor:
    """A person who needs rescue"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.found = False      # Has anyone spotted them?
        self.rescued = False    # Have they been rescued?
        self.being_rescued = False  # Currently being rescued (1 second delay)
        self.rescue_timer = 0   # Timer for rescue delay

class RescueAgent:
    """A rescue unit (ground team or drone)"""
    def __init__(self, x, y, is_drone=False, drone_id=0, scenario_has_drones=True):
        self.x = x
        self.y = y
        self.is_drone = is_drone
        self.drone_id = drone_id
        self.scenario_has_drones = scenario_has_drones
        self.view_radius = config.DRONE_VIEW_RADIUS if is_drone else config.GROUND_VIEW_RADIUS
        self.path = []  # List of positions to follow to reach destination
        self.survey_complete = False
        self.active = True
        self.direction = 0  # For sprite rotation (0=right, 90=down, 180=left, 270=up)
        
        # For ground teams: track surveyed areas
        self.surveyed_cells = set()  # Cells this agent has surveyed
        
        # Drone survey pattern
        if is_drone:
            self.survey_waypoints = self._generate_complete_coverage_pattern(drone_id)
            self.current_waypoint = 0
    
    def _generate_complete_coverage_pattern(self, drone_id):
        """Generate complete coverage pattern for drones"""
        waypoints = []
        spacing = config.DRONE_SURVEY_SPACING
        
        for row in range(drone_id * spacing, config.GRID_SIZE, spacing):
            if (row // spacing) % 2 == 0:
                for col in range(0, config.GRID_SIZE, 2):
                    waypoints.append((col, row))
            else:
                for col in range(config.GRID_SIZE - 1, -1, -2):
                    waypoints.append((col, row))
        
        return waypoints
    
    def mark_as_surveyed(self, simulation):
        """Mark cells around agent as surveyed (for visualization)"""
        for dx in range(-self.view_radius, self.view_radius + 1):
            for dy in range(-self.view_radius, self.view_radius + 1):
                nx, ny = self.x + dx, self.y + dy
                if 0 <= nx < config.GRID_SIZE and 0 <= ny < config.GRID_SIZE:
                    if dx*dx + dy*dy <= self.view_radius * self.view_radius:
                        simulation.surveyed[nx, ny] = True
                        self.surveyed_cells.add((nx, ny))
    
    def can_see_survivor(self, survivor):
        """Check if agent can see a survivor (only if in visual range)"""
        distance = ((self.x - survivor.x)**2 + (self.y - survivor.y)**2)**0.5
        return distance <= self.view_radius
    
    def get_next_move_astar(self, target_x, target_y, grid):
        """
        Move agent towards target using A* pathfinding.
        
        How this works:
        1. If we already have a path, follow it step by step
        2. If we don't have a path, calculate one using A*
        3. Move one square at a time towards the target
        """
        # Remember where we were (for rotation calculation)
        prev_x, prev_y = self.x, self.y
        
        # Do we already have a path calculated?
        if self.path and len(self.path) > 0:
            # Yes! Follow the existing path
            next_pos = self.path[0]  # Get next position in path
            
            # Are we already at this position?
            if (self.x, self.y) == next_pos:
                # Remove it from path (we're there!)
                self.path.pop(0)
                if self.path:
                    next_pos = self.path[0]  # Get the next one
                else:
                    return  # Path complete!
            
            # Calculate direction to next position
            dx = next_pos[0] - self.x  # Horizontal difference
            dy = next_pos[1] - self.y  # Vertical difference
            
            # Move one step towards next position
            if dx != 0:
                # Move horizontally
                self.x += 1 if dx > 0 else -1
                # Make sure we don't go off the map!
                self.x = max(0, min(config.GRID_SIZE - 1, self.x))
            elif dy != 0:
                # Move vertically
                self.y += 1 if dy > 0 else -1
                # Make sure we don't go off the map!
                self.y = max(0, min(config.GRID_SIZE - 1, self.y))
        else:
            # No path yet - calculate one using A*
            self.path = self._astar(self.x, self.y, target_x, target_y, grid)
            if self.path:
                self.path.pop(0)  # Remove current position from path
        
        # Update sprite rotation based on movement direction
        if not self.is_drone:
            dx = self.x - prev_x
            dy = self.y - prev_y
            if dx > 0:
                self.direction = 0      # Moving right
            elif dx < 0:
                self.direction = 180    # Moving left
            elif dy > 0:
                self.direction = 90     # Moving down
            elif dy < 0:
                self.direction = 270    # Moving up
    
    def _astar(self, start_x, start_y, goal_x, goal_y, grid):
        """
        A* Pathfinding Algorithm
        
        Finds the shortest path from start to goal, avoiding obstacles.
        
        How it works:
        1. Start at current position
        2. Look at all neighboring squares
        3. Pick the one that gets us closest to goal
        4. Repeat until we reach goal
        5. Remember the path we took
        
        Returns: List of (x, y) positions to follow
        """
        
        # Heuristic: Estimate distance to goal (Manhattan distance)
        def heuristic(x, y):
            return abs(x - goal_x) + abs(y - goal_y)
        
        # Priority queue: stores positions to explore
        # Format: (priority, counter, x, y)
        counter = 0  # Tie-breaker for equal priorities
        frontier = [(heuristic(start_x, start_y), counter, start_x, start_y)]
        
        # Remember where we came from (for reconstructing path)
        came_from = {}
        
        # Cost to reach each position
        g_score = {(start_x, start_y): 0}
        
        # Main loop: explore positions until we find goal
        while frontier:
            # Get position with lowest priority (closest to goal)
            _, _, current_x, current_y = heapq.heappop(frontier)
            
            # Did we reach the goal?
            if (current_x, current_y) == (goal_x, goal_y):
                # Success! Reconstruct the path
                path = []
                pos = (current_x, current_y)
                
                # Walk backwards through came_from to build path
                while pos in came_from:
                    path.append(pos)
                    pos = came_from[pos]
                
                # Reverse it (we built it backwards)
                path.reverse()
                return path
            
            # Check all 4 neighboring squares (up, down, left, right)
            for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                next_x = current_x + dx
                next_y = current_y + dy
                
                # Is this position on the map?
                if not (0 <= next_x < config.GRID_SIZE and 0 <= next_y < config.GRID_SIZE):
                    continue  # Off the map, skip it
                
                # Is there an obstacle here? (ground teams can't cross)
                if not self.is_drone and grid[next_x, next_y] == 1:
                    continue  # Obstacle, skip it
                
                # Calculate cost to reach this position
                tentative_g = g_score[(current_x, current_y)] + 1
                
                # Is this a better path than we've found before?
                if (next_x, next_y) not in g_score or tentative_g < g_score[(next_x, next_y)]:
                    # Yes! Remember this path
                    g_score[(next_x, next_y)] = tentative_g
                    f_score = tentative_g + heuristic(next_x, next_y)
                    counter += 1
                    heapq.heappush(frontier, (f_score, counter, next_x, next_y))
                    came_from[(next_x, next_y)] = (current_x, current_y)
        
        # No path found!
        return []

class Simulation:
    """Main simulation controller"""
    def __init__(self, scenario_key='standard'):
        self.scenario = config.SCENARIOS[scenario_key]
        self.scenario_has_drones = self.scenario['drones'] > 0
        
        self.grid = np.zeros((config.GRID_SIZE, config.GRID_SIZE), dtype=int)
        self.surveyed = np.zeros((config.GRID_SIZE, config.GRID_SIZE), dtype=bool)
        
        self._place_obstacles()
        self.survivors = self._create_survivors()
        self.agents = self._create_agents()
        
        self.time = 0
        self.survey_phase_complete = False
    
    def _place_obstacles(self):
        """Place obstacles randomly on grid"""
        placed = 0
        while placed < config.NUM_OBSTACLES:
            x = random.randint(0, config.GRID_SIZE - 1)
            y = random.randint(0, config.GRID_SIZE - 1)
            if self.grid[x, y] == 0:
                self.grid[x, y] = 1
                placed += 1
    
    def _create_survivors(self):
        """Create survivors - NOT on obstacles!"""
        survivors = []
        attempts = 0
        max_attempts = config.NUM_SURVIVORS * 100
        
        while len(survivors) < config.NUM_SURVIVORS and attempts < max_attempts:
            x = random.randint(0, config.GRID_SIZE - 1)
            y = random.randint(0, config.GRID_SIZE - 1)
            
            if self.grid[x, y] == 0:  # Not on obstacle
                survivors.append(Survivor(x, y))
            
            attempts += 1
        
        return survivors
    
    def _is_position_accessible(self, x, y, grid):
        """Check if position has at least one free adjacent cell"""
        if grid[x, y] == 1:
            return False
        
        for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < config.GRID_SIZE and 0 <= ny < config.GRID_SIZE:
                if grid[nx, ny] == 0:
                    return True
        
        return False
    
    def _create_agents(self):
        """Create rescue agents - NOT trapped!"""
        agents = []
        
        # Ground teams
        for i in range(self.scenario['ground_teams']):
            attempts = 0
            while attempts < 100:
                x = random.randint(0, config.GRID_SIZE - 1)
                y = random.randint(0, config.GRID_SIZE - 1)
                
                if self._is_position_accessible(x, y, self.grid):
                    agents.append(RescueAgent(x, y, is_drone=False, 
                                             scenario_has_drones=self.scenario_has_drones))
                    break
                
                attempts += 1
        
        # Drones
        for i in range(self.scenario['drones']):
            x = i * (config.GRID_SIZE // max(1, self.scenario['drones']))
            y = 0
            agents.append(RescueAgent(x, y, is_drone=True, drone_id=i,
                                     scenario_has_drones=self.scenario_has_drones))
        
        return agents
    
    def update(self):
        """Update simulation by one step"""
        self.time += 1
        
        # All agents mark their view area as surveyed
        for agent in self.agents:
            if agent.active:
                agent.mark_as_surveyed(self)
        
        # Check for survivors in view - ANYONE can spot them!
        for agent in self.agents:
            if not agent.active:
                continue
            for survivor in self.survivors:
                if not survivor.found and agent.can_see_survivor(survivor):
                    survivor.found = True  # Mark as found!
        
        # Update rescue timers
        for survivor in self.survivors:
            if survivor.being_rescued:
                survivor.rescue_timer += 1
                # 1 second = 15 frames at 15 FPS
                if survivor.rescue_timer >= config.FPS:
                    survivor.rescued = True
                    survivor.being_rescued = False
        
        # Ground teams start rescue when close enough
        for agent in self.agents:
            if not agent.is_drone and agent.active:
                for survivor in self.survivors:
                    if survivor.found and not survivor.rescued and not survivor.being_rescued:
                        distance = ((agent.x - survivor.x)**2 + (agent.y - survivor.y)**2)**0.5
                        if distance <= 1.5:
                            # Start rescue!
                            survivor.being_rescued = True
                            survivor.rescue_timer = 0
        
        # Move agents
        for agent in self.agents:
            if not agent.active:
                continue
            
            if agent.is_drone:
                # Drones follow survey pattern
                if agent.current_waypoint < len(agent.survey_waypoints):
                    target = agent.survey_waypoints[agent.current_waypoint]
                    
                    for _ in range(3):  # Drones move fast
                        if (agent.x, agent.y) == target:
                            agent.current_waypoint += 1
                            break
                        
                        agent.get_next_move_astar(target[0], target[1], self.grid)
                else:
                    agent.active = False
                    agent.survey_complete = True
            else:
                # Ground teams: Move towards FOUND survivors
                nearest = None
                min_dist = float('inf')
                
                for survivor in self.survivors:
                    if survivor.found and not survivor.rescued and not survivor.being_rescued:
                        dist = ((agent.x - survivor.x)**2 + (agent.y - survivor.y)**2)**0.5
                        if dist < min_dist:
                            min_dist = dist
                            nearest = survivor
                
                if nearest:
                    agent.get_next_move_astar(nearest.x, nearest.y, self.grid)
                else:
                    # No found survivors to rescue - search randomly
                    # This helps ground teams survey in baseline mode
                    if random.random() < 0.3:  # 30% chance to pick new random target
                        target_x = random.randint(0, config.GRID_SIZE - 1)
                        target_y = random.randint(0, config.GRID_SIZE - 1)
                        agent.get_next_move_astar(target_x, target_y, self.grid)
        
        # Check if survey complete
        if not self.survey_phase_complete:
            all_drones_done = all(not agent.active for agent in self.agents if agent.is_drone)
            if all_drones_done or self.scenario['drones'] == 0:
                self.survey_phase_complete = True
    
    def is_complete(self):
        """Check if all survivors rescued"""
        return all(s.rescued for s in self.survivors)
    
    def get_stats(self):
        """Get current statistics"""
        found = sum(1 for s in self.survivors if s.found)
        rescued = sum(1 for s in self.survivors if s.rescued)
        being_rescued = sum(1 for s in self.survivors if s.being_rescued)
        active_drones = sum(1 for a in self.agents if a.is_drone and a.active)
        
        return {
            'time': self.time,
            'total': len(self.survivors),
            'found': found,
            'rescued': rescued,
            'being_rescued': being_rescued,
            'remaining': len(self.survivors) - found,
            'active_drones': active_drones,
            'survey_complete': self.survey_phase_complete
        }
