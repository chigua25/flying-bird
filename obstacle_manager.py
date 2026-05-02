"""
障碍物管理器：生成、移动、销毁、碰撞检测
"""

import random
import pygame
from config import Config
from entities import Obstacle


class ObstacleManager:
    """管理所有障碍物的生命周期"""

    def __init__(self):
        self.obstacles = []
        self._init_obstacles()

    # ── 随机参数生成 ──

    def _random_gap(self):
        return random.randint(Config.OBSTACLE_GAP_MIN, Config.OBSTACLE_GAP_MAX)

    def _random_interval(self):
        return random.randint(Config.OBSTACLE_INTERVAL_MIN, Config.OBSTACLE_INTERVAL_MAX)

    def _random_up_bottom(self, prev_up_bottom=None, gap=None):
        if prev_up_bottom is None:
            return Config.UP_BOTTOM_INIT
        up_bottom_max = Config.SCREEN_HEIGHT - gap - 1
        return random.randint(
            max(prev_up_bottom - Config.RANDOM_OFFSET, Config.UP_BOTTOM_MIN),
            min(prev_up_bottom + Config.RANDOM_OFFSET, up_bottom_max)
        )

    # ── 障碍物生成 ──

    def _create_obstacle(self, left, up_bottom, gap):
        return Obstacle(left, up_bottom, gap)

    def _create_obstacle_after(self, prev):
        interval = self._random_interval()
        left = prev.right + interval
        gap = self._random_gap()
        up_bottom = self._random_up_bottom(prev.up_bottom, gap)
        return Obstacle(left, up_bottom, gap)

    def _init_obstacles(self):
        """初始化一屏的障碍物"""
        self.obstacles.clear()
        first_gap = self._random_gap()
        first = Obstacle(Config.SCREEN_WIDTH / 2, Config.UP_BOTTOM_INIT, first_gap)
        self.obstacles.append(first)

        last = first
        while True:
            new = self._create_obstacle_after(last)
            self.obstacles.append(new)
            last = new
            if last.right >= Config.SCREEN_WIDTH:
                break

    # ── 每帧更新 ──

    def update(self, speed):
        """移动所有障碍物，在右侧生成新的，移除左侧已消失的"""
        for o in self.obstacles:
            o.move(speed)

        last = self.obstacles[-1]
        if last.right <= Config.SCREEN_WIDTH - Config.OBSTACLE_INTERVAL_MIN:
            self.obstacles.append(self._create_obstacle_after(last))

        if self.obstacles[0].is_offscreen():
            del self.obstacles[0]

    # ── 计分 ──

    def check_scoring(self, player_left):
        """检查玩家是否通过了某个障碍物"""
        for o in self.obstacles:
            if o.left + Config.OBSTACLE_WIDTH < player_left and not o.is_passed:
                o.is_passed = True
                return True
        return False

    # ── 碰撞检测 ──

    def check_collision(self, player):
        """检测玩家与障碍物的碰撞（分区域判定）"""
        target = None
        for o in self.obstacles:
            if o.left + Config.OBSTACLE_WIDTH > player.rect.left and not o.is_passed:
                target = o
                break

        if target is None:
            return False

        # ── 区域 1：小鸟飞出上边缘外 → 简单矩形水平重叠判定 ──
        if player.rect.top < 0:
            # 只要小鸟的右侧超过障碍物的左侧，就算撞墙
            if player.rect.right > target.left:
                return True
            return False

        # ── 区域 2：小鸟在屏幕内 → 像素级 mask 碰撞 ──
        offset_x = target.left - player.rect.x
        offset_y_up = -player.rect.y
        colli_up = player.mask.overlap_area(
            pygame.mask.from_surface(target.up_surface),
            (offset_x, offset_y_up)
        )
        offset_y_down = target.down_top - player.rect.y
        colli_down = player.mask.overlap_area(
            pygame.mask.from_surface(target.down_surface),
            (offset_x, offset_y_down)
        )
        return colli_up > 0 or colli_down > 0

    # ── 绘制 ──

    def draw(self, screen):
        for o in self.obstacles:
            o.draw(screen)
