# Flying Bird

A Flappy Bird style game built with Python and Pygame.

## Features

- 完整游戏状态机（开始、准备、游戏中、暂停、结束）
- 本地排行榜，JSON 持久化存储
- 键盘 + 鼠标双操作
- 像素级碰撞检测
- 渐进式难度

## How to Run

```bash
pip install pygame
python fly.py
```

## Controls

| Action | Key |
|--------|-----|
| Jump | Space |
| Pause | ESC |
| Menu | Arrow keys / Mouse |

## Project Structure

```
fly.py              - Game main loop and rendering
config.py           - Game constants and state enum
entities.py         - Player and Obstacle classes
obstacle_manager.py - Obstacle spawning and collision
data_manager.py     - JSON data persistence
images/bird.png     - Bird sprite
```

## Tech Stack

Python, Pygame
