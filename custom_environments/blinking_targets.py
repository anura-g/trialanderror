"""
The agent spawns in the middle and must reach the blinking targets in time to collect points.  
"""
import gymnasium 
from pyray import * 
import random 


class BlinkingTargets(gymnasium.Env):

    def __init__(self, render_mode=None, n_targets=2):
        self.render_mode = render_mode 
        self.n_targets = n_targets 
        # display window and a 25x25 invisible grid 
        self.width, self.height = 800, 600
        self.grid_size = 10 
        self.cell_width, self.cell_height = self.width // self.grid_size, self.height // self.grid_size  

        # agent spawns in the middle 
        self.agent_pos = ((self.grid_size // 2, self.grid_size // 2) 
                         if n_targets % 2 != 0
                         else ((self.grid_size - 1) // 2, (self.grid_size - 1) // 2)                 
        )       
        
        targets_xy_list = [(x, y) for x in range(self.grid_size)
                          for y in range(self.grid_size)
                          if (x, y) != self.agent_pos]

        targets_pos = random.sample(targets_xy_list, n_targets)
        self.spawns = {self.agent_pos, *targets_pos}   

        self.window_initialized = False  
        

    def get_xy(self):
        return self.spawns  
    
    def _init_window(self):
        if self.render_mode == "human":
            init_window(self.width, self.height, "Blinking Targets")
            set_exit_key(0)
            set_target_fps(60)
            self.window_initialized = True 
        else: pass 
    
    def render(self):
        if not self.render_mode == "human": return 
        if not self.window_initialized: self._init_window()
        if window_should_close(): 
            self.close()
            raise SystemExit 

        begin_drawing()
        clear_background(RAYWHITE)

        # temporary grid lines 
        for i in range(self.grid_size + 1):
            # vertical lines
            draw_line(i * self.cell_width, 0, i * self.cell_width, self.height, GRAY)
            # horizontal lines
            draw_line(0, i * self.cell_height, self.width, i * self.cell_height, GRAY)

        agent_x = self.agent_pos[0] * self.cell_width + self.cell_width // 2
        agent_y = self.agent_pos[1] * self.cell_height + self.cell_height // 2

        # draw spawn locations 
        draw_circle(agent_x, agent_y, self.cell_width//2, RED)
        end_drawing()

    def close(self):
        if self.window_initialized:
            close_window()
            self.window_initialized = False 


bt = BlinkingTargets(render_mode="human")
while True:
    bt.render()