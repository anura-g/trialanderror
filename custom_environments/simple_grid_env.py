"""
Simple grid environment where an agent navigates to a goal 
"""
import pyray as rl  # raylib
import gymnasium
import random
import numpy as np


class SimpleGridEnv(gymnasium.Env):

    def __init__(self, render_mode=None, grid_size=16):
        self.render_mode = render_mode
        self.width = 800
        self.height = 600
        self.grid_size = grid_size
        self.max_steps = self.grid_size * 20  # can take n times as many steps as the size of the x/y lanes
        self.current_step = 0

        self.cell_width = self.width // self.grid_size
        self.cell_height = self.height // self.grid_size

        # random x, y positions for goal and agent square
        self.goal_pos = random.randint(0, self.grid_size - 1), random.randint(0, self.grid_size - 1)
        self.agent_pos = random.randint(0, self.grid_size - 1), random.randint(0, self.grid_size - 1)

        # make sure they do not spawn on the same square
        while self.agent_pos == self.goal_pos:
            self.agent_pos = random.randint(0, self.grid_size - 1), random.randint(0, self.grid_size - 1)

        self.observation_space = gymnasium.spaces.Dict(
            {
                "agent": gymnasium.spaces.Box(0, self.grid_size - 1, shape=(2,), dtype=int),  # [x, y] coords
                "goal": gymnasium.spaces.Box(0, self.grid_size - 1, shape=(2,), dtype=int),
            }
        )

        self.action_space = gymnasium.spaces.Discrete(4)
        self._action_to_direction = {0: (0, 1), 1: (0, -1), 2: (-1, 0), 3: (1, 0)}  # down  # up  # left  # right
        self.window_initialized = False

    def _init_window(self):
        if self.render_mode == "human":
            rl.init_window(self.width, self.height, "Maze Finder RL")
            rl.set_exit_key(0)
            rl.set_target_fps(60)
            self.window_initialized = True
        else:
            # print something maybe
            pass

    def handle_input(self):
        x, y = self.agent_pos

        if rl.is_key_pressed(rl.KEY_UP):
            y = max(0, y - 1)
        elif rl.is_key_pressed(rl.KEY_DOWN):
            y = min(self.grid_size - 1, y + 1)
        elif rl.is_key_pressed(rl.KEY_LEFT):
            x = max(0, x - 1)
        elif rl.is_key_pressed(rl.KEY_RIGHT):
            x = min(self.grid_size - 1, x + 1)

        self.agent_pos = x, y

    def step(self, action):
        action = int(action)
        direction = self._action_to_direction[action]
        x, y = self.agent_pos
        x = max(0, min(self.grid_size - 1, x + direction[0]))
        y = max(0, min(self.grid_size - 1, y + direction[1]))
        self.agent_pos = (x, y)

        self.current_step += 1

        terminated = self.goal_pos == self.agent_pos
        truncated = self.current_step >= self.max_steps

        reward = 1000 if terminated else 0
        observation = self._get_obs()
        info = self._get_info()

        return observation, reward, terminated, truncated, info

    def _get_obs(self):
        return {"agent": np.array(self.agent_pos, dtype=np.int32), "goal": np.array(self.goal_pos, dtype=np.int32)}

    def _get_info(self):
        distance_to_goal = self._calc_distance(self.agent_pos, self.goal_pos)
        return {"distance to goal": distance_to_goal}

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        # random x, y positions for goal and agent square
        self.goal_pos = random.randint(0, self.grid_size - 1), random.randint(0, self.grid_size - 1)
        self.agent_pos = random.randint(0, self.grid_size - 1), random.randint(0, self.grid_size - 1)

        # make sure they do not spawn on the same square
        while self.agent_pos == self.goal_pos:
            self.agent_pos = random.randint(0, self.grid_size - 1), random.randint(0, self.grid_size - 1)

        self.current_step = 0
        return self._get_obs(), self._get_info()

    @staticmethod
    def _calc_distance(pos1, pos2):
        x1, y1 = pos1
        x2, y2 = pos2
        return ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5

    def render(self):
        if not self.render_mode == "human":
            return None

        if not self.window_initialized:
            self._init_window()

        rl.begin_drawing()
        rl.clear_background(rl.RAYWHITE)

        for i in range(self.grid_size + 1):
            # vertical lines
            rl.draw_line(i * self.cell_width, 0, i * self.cell_width, self.height, rl.GRAY)
            # horizontal lines
            rl.draw_line(0, i * self.cell_height, self.width, i * self.cell_height, rl.GRAY)

        # drawing goal
        goal_x = self.goal_pos[0] * self.cell_width
        goal_y = self.goal_pos[1] * self.cell_height
        rl.draw_rectangle(goal_x, goal_y, self.cell_width, self.cell_height, rl.GREEN)

        # drawing agent (PURPLE)
        agent_x = self.agent_pos[0] * self.cell_width
        agent_y = self.agent_pos[1] * self.cell_height
        rl.draw_rectangle(agent_x, agent_y, self.cell_width, self.cell_height, rl.ORANGE)
        rl.end_drawing()

    def close(self):
        if self.window_initialized:
            rl.close_window()
            self.window_initialized = False

