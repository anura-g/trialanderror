"""
The agent spawns in the middle and must reach the blinking targets in time to collect points.  
"""
import gymnasium 
from pyray import * 
import random 


class BlinkingTargets(gymnasium.Env):

    def __init__(self, render_mode=None, n_targets=15):
        self.render_mode = render_mode 
        self.n_targets = n_targets 
        # display window and a 25x25 invisible grid 
        self.width, self.height = 800, 600
        self.grid_size = 50
        self.cell_width, self.cell_height = self.width // self.grid_size, self.height // self.grid_size  

        # agent spawns in the middle 
        self.agent_pos = ((self.grid_size // 2, self.grid_size // 2) 
                         if n_targets % 2 != 0
                         else ((self.grid_size - 1) // 2, (self.grid_size - 1) // 2)                 
        )       
        
        target_grid_pos_list = [(x, y) for x in range(self.grid_size)
                               for y in range(self.grid_size)
                               if (x, y) != self.agent_pos]

        self.target_positions = random.sample(target_grid_pos_list, n_targets)
        self.spawns = {self.agent_pos, *self.target_positions}   

        self.active_target_pos = self._pick_new_active_target() 
        self._action_to_direction = {0: (0, -1), 1: (0, 1), 2: (-1, 0), 3: (1, 0)}  # up  # down  # left  # right
        
        self.window_initialized = False  
        

    @property 
    def radius(self):
        return self.cell_width // 2
    
    def _pick_new_active_target(self):
        return self.target_positions[random.randint(0, len(self.target_positions)-1)]  
    
    def step(self, action):
        direction = self._action_to_direction[action]
        x, y = self.agent_pos 
        x = max(0, min(self.grid_size - 1, x + direction[0]))
        y = max(0, min(self.grid_size - 1, y + direction[1]))
        self.agent_pos = (x, y)

        if self.agent_pos == self.active_target_pos:
            self.active_target_pos = self._pick_new_active_target() 

    
    def _init_window(self):
        if self.render_mode == "human":
            init_window(self.width, self.height, "Blinking Targets")
            set_exit_key(0)
            set_target_fps(60)
            self.window_initialized = True 
        else: pass 
    
    def handle_input(self):
        action = None 
        if is_key_pressed(KEY_UP): action = 0 
        elif is_key_pressed(KEY_DOWN): action = 1 
        elif is_key_pressed(KEY_LEFT): action = 2 
        elif is_key_pressed(KEY_RIGHT): action = 3
        if action is not None:
            self.step(action)
    
    def _grid_to_pixel(self, xy):
        x, y = xy[0], xy[1] 
        xpos = (x * self.cell_width) + self.cell_width // 2
        ypos = (y * self.cell_height) + self.cell_height // 2
        return xpos, ypos 
    
    def render(self):
        if not self.render_mode == "human": return 
        if not self.window_initialized: self._init_window()
        if window_should_close(): 
            self.close()
            raise SystemExit 

        begin_drawing()
        clear_background(RAYWHITE)

        # grid lines
        for i in range(self.grid_size + 1):
            draw_line(i * self.cell_width, 0, i * self.cell_width, self.height, GRAY)
            draw_line(0, i * self.cell_height, self.width, i * self.cell_height, GRAY)

        # render agent
        agent_x, agent_y = self._grid_to_pixel(self.agent_pos)
        draw_circle(agent_x, agent_y, self.radius, BLACK)

        # render targets
        for target in self.target_positions:
            target_x, target_y = self._grid_to_pixel(target)
            draw_circle(target_x, target_y, self.radius, ORANGE)
        
        # render active target 
        active_target_x, active_target_y = self._grid_to_pixel(self.active_target_pos)
        draw_circle(active_target_x, active_target_y, self.radius, RED)

        end_drawing()

    def close(self):
        if self.window_initialized:
            close_window()
            self.window_initialized = False 


if __name__ == "__main__": 
    bt = BlinkingTargets(render_mode="human")

    while True:
        bt.handle_input()
        bt.render()