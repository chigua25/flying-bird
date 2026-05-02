"""
实体模块：玩家（小鸟）+ 障碍物（管道）
"""

import pygame
from config import Config


class Player:
    """玩家——小鸟"""

    def __init__(self):
        self.surface = pygame.image.load(Config.BIRD_IMAGE).convert_alpha()
        self.mask = pygame.mask.from_surface(self.surface)
        self.rect = self.surface.get_rect(
            center=(Config.PLAYER_START_X, Config.SCREEN_HEIGHT / 2)
        )
        self.velocity = 0

    def jump(self):
        self.velocity = Config.JUMP_VELOCITY

    def update(self):
        self.velocity += Config.GRAVITY
        self.rect.y += self.velocity

    def is_on_ground(self):
        return self.rect.top >= Config.SCREEN_HEIGHT

    def reset(self):
        self.rect.centerx = Config.PLAYER_START_X
        self.rect.y = Config.SCREEN_HEIGHT / 2
        self.velocity = 0

    def draw(self, screen):
        screen.blit(self.surface, self.rect)


class Obstacle:
    """障碍物——单根管道（分上下两部分）"""

    def __init__(self, left, up_bottom, gap):
        self.left = left
        self.gap = gap
        self.up_bottom = up_bottom
        self.down_top = up_bottom + gap
        self.is_passed = False

        up_height = self.up_bottom
        down_height = Config.SCREEN_HEIGHT - self.down_top
        self.up_surface = pygame.Surface((Config.OBSTACLE_WIDTH, up_height))
        self.down_surface = pygame.Surface((Config.OBSTACLE_WIDTH, down_height))
        self.up_surface.fill(Config.OBSTACLE_COLOR)
        self.down_surface.fill(Config.OBSTACLE_COLOR)

    @property
    def right(self):
        return self.left + Config.OBSTACLE_WIDTH

    def move(self, speed):
        self.left -= speed

    def is_offscreen(self):
        return self.right < 0

    def draw(self, screen):
        screen.blit(self.up_surface, (self.left, 0))
        screen.blit(self.down_surface, (self.left, self.down_top))
