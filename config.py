"""
配置模块：游戏常量 + 状态枚举
"""

import os
from enum import Enum, auto


class Config:
    """所有游戏常量集中在这里"""
    # 窗口
    SCREEN_WIDTH = 800
    SCREEN_HEIGHT = 400
    FPS = 120
    TITLE = "bird"

    # 玩家
    PLAYER_START_X = 80
    GRAVITY = 0.2
    JUMP_VELOCITY = -4

    # 障碍物
    OBSTACLE_GAP_MIN = 120      # 缺口宽度最小值
    OBSTACLE_GAP_MAX = 180      # 缺口宽度最大值
    OBSTACLE_WIDTH = 40         # 障碍物宽度
    OBSTACLE_INTERVAL_MIN = 150  # 障碍物间距最小值
    OBSTACLE_INTERVAL_MAX = 280  # 障碍物间距最大值
    OBSTACLE_COLOR = (180, 100, 40)

    # 速度梯度：每得50分速度升一档
    SPEED_GRADIENT = (2, 2.5, 3, 3.5, 4)
    SCORE_PER_PASS = 10
    SPEED_UP_INTERVAL = 50

    # 缺口位置随机范围（相对上一个障碍物）
    RANDOM_OFFSET = 70
    UP_BOTTOM_MIN = 1
    UP_BOTTOM_INIT = 130

    # 游戏结束按键冷却（毫秒）
    GAME_OVER_COOLDOWN = 800

    # 颜色
    WHITE = (255, 255, 255)
    RED = (255, 0, 0)

    # 图片路径
    BIRD_IMAGE = os.path.join('images', 'bird.png')


class GameState(Enum):
    """游戏状态枚举——替代散落的 bool 变量"""
    START = auto()             # 主菜单
    READY = auto()             # 准备界面（按空格才开始）
    PLAYING = auto()           # 游戏中
    PAUSED = auto()            # 暂停
    GAME_OVER_GROUND = auto()  # 坠机
    GAME_OVER_WALL = auto()    # 撞墙
