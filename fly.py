"""
游戏主模块：Game 类——统筹游戏循环、事件、渲染
"""

import pygame
import os
from sys import exit
from config import Config, GameState
from entities import Player
from obstacle_manager import ObstacleManager
from data_manager import DataManager


class Game:
    """游戏主类，统筹一切"""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(
            (Config.SCREEN_WIDTH, Config.SCREEN_HEIGHT)
        )
        pygame.display.set_caption(Config.TITLE)
        self.clock = pygame.time.Clock()

        # 自动切换到脚本所在目录
        os.chdir(os.path.dirname(os.path.abspath(__file__)))

        # 字体（中文必须用黑体/宋体等中文字体）
        self.score_font = pygame.font.SysFont('arial', 50)
        self.pause_font = pygame.font.SysFont('SimHei', 100)
        self.ui_font = pygame.font.SysFont('SimHei', 50)
        self.hint_font = pygame.font.SysFont('SimHei', 30)

        # 游戏对象
        self.player = Player()
        self.obstacle_manager = ObstacleManager()

        # 分数 & 速度
        self.score = 0
        self.speed_index = 0

        # 状态
        self.state = GameState.START
        self._game_over_time = 0

        # 数据
        self.data_mgr = DataManager("bird_data.json")

        # 菜单
        self._menu_selection = 0
        self._show_leaderboard = False
        # 鼠标点击区域（inflated，与渲染 rect 分离）
        self.menu_hit_rects = []

        # UI 文字
        self._init_ui_texts()

    # ════════════════════════════════════════
    #  UI 文字（全部用 SimHei 确保中文显示）
    # ════════════════════════════════════════

    def _init_ui_texts(self):
        self.title_font = pygame.font.SysFont('SimHei', 80)
        self.menu_font = pygame.font.SysFont('SimHei', 45)
        self.big_score_font = pygame.font.SysFont('arial', 64)

        # ── 主菜单 ──
        self.title_text = self.title_font.render('Bird', False, (255, 255, 255))
        self.title_rect = self.title_text.get_rect(
            center=(Config.SCREEN_WIDTH / 2, 100)
        )
        self.menu_items = ['开 始 游 戏', '排 行 榜']
        self.menu_texts = []
        self.menu_rects = []       # 文字渲染位置（精确居中）
        self.menu_hit_rects = []   # 鼠标点击区域（比文字稍大）
        for i, item in enumerate(self.menu_items):
            text = self.menu_font.render(item, False, (200, 200, 200))
            rect = text.get_rect(
                center=(Config.SCREEN_WIDTH / 2, 210 + i * 60)
            )
            hit_rect = rect.inflate(100, 12)  # expanded copy for mouse hit
            self.menu_texts.append(text)
            self.menu_rects.append(rect)       # 用于 blit（位置精确居中）
            self.menu_hit_rects.append(hit_rect)  # 用于鼠标碰撞检测
        self.selector_text = self.menu_font.render('>', False, (255, 220, 50))
        self.menu_hint_text = self.hint_font.render(
            '↑ ↓ 或鼠标选择    空格 / 左键 确认', False, (160, 160, 160)
        )
        self.menu_hint_rect = self.menu_hint_text.get_rect(
            center=(Config.SCREEN_WIDTH / 2, 370)
        )

        # ── 排行榜 ──
        self.lb_title_text = self.title_font.render('排 行 榜', False, (255, 255, 200))
        self.lb_title_rect = self.lb_title_text.get_rect(
            center=(Config.SCREEN_WIDTH / 2, 70)
        )
        self.lb_empty_text = self.menu_font.render('暂无记录', False, (160, 160, 160))
        self.lb_empty_rect = self.lb_empty_text.get_rect(
            center=(Config.SCREEN_WIDTH / 2, 200)
        )
        self.lb_back_text = self.hint_font.render('按 ESC 返回', False, (160, 160, 160))
        self.lb_back_rect = self.lb_back_text.get_rect(
            center=(Config.SCREEN_WIDTH / 2, 360)
        )

        # ── 准备界面 ──
        self.ready_text = self.ui_font.render('按 空格键 开始', False, (255, 255, 100))
        self.ready_rect = self.ready_text.get_rect(
            center=(Config.SCREEN_WIDTH / 2, Config.SCREEN_HEIGHT / 2)
        )

        # ── 暂停 ──
        self.pause_text = self.pause_font.render("暂停", False, (255, 200, 200))
        self.pause_rect = self.pause_text.get_rect(
            center=(Config.SCREEN_WIDTH / 2, Config.SCREEN_HEIGHT / 2)
        )

        # ── 游戏结束 ──
        self.game_over_ground_text = self.ui_font.render("坠机", False, (255, 120, 120))
        self.game_over_wall_text = self.ui_font.render("撞墙", False, (255, 120, 120))
        self.game_over_rect = self.game_over_ground_text.get_rect(
            center=(Config.SCREEN_WIDTH / 2, 130)
        )
        self.restart_hint_text = self.ui_font.render(
            '按 空格键 重新开始', False, (255, 220, 180)
        )
        self.restart_hint_rect = self.restart_hint_text.get_rect(
            center=(Config.SCREEN_WIDTH / 2, 300)
        )
        self.game_over_esc_text = self.hint_font.render(
            '按 ESC 返回主菜单', False, (180, 180, 180)
        )
        self.game_over_esc_rect = self.game_over_esc_text.get_rect(
            center=(Config.SCREEN_WIDTH / 2, 340)
        )

    # ════════════════════════════════════════
    #  游戏逻辑
    # ════════════════════════════════════════

    def restart(self):
        self.score = 0
        self.speed_index = 0
        self.player.reset()
        self.obstacle_manager = ObstacleManager()
        self._game_over_time = 0
        self.state = GameState.START

    # ════════════════════════════════════════
    #  事件处理
    # ════════════════════════════════════════

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            # ── 主菜单 ──
            if self.state == GameState.START:
                self._handle_menu_events(event)
                continue

            # ── 准备界面（点击开始后，按空格才真正开始） ──
            if self.state == GameState.READY:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    self.state = GameState.PLAYING
                    self.player.jump()
                continue

            # ── 游戏中 ──
            if event.type == pygame.KEYDOWN:
                if self.state in (GameState.GAME_OVER_GROUND,
                                  GameState.GAME_OVER_WALL):
                    if event.key == pygame.K_SPACE:
                        # 空格：重新开一把（进入准备界面）
                        if (pygame.time.get_ticks() - self._game_over_time >= Config.GAME_OVER_COOLDOWN):
                            self.score = 0
                            self.speed_index = 0
                            self.player.reset()
                            self.obstacle_manager = ObstacleManager()
                            self._game_over_time = 0
                            self.state = GameState.READY
                    elif event.key == pygame.K_ESCAPE:
                        # ESC：返回主菜单（同样需要冷却保护）
                        if (pygame.time.get_ticks() - self._game_over_time >= Config.GAME_OVER_COOLDOWN):
                            self.score = 0
                            self.speed_index = 0
                            self.player.reset()
                            self.obstacle_manager = ObstacleManager()
                            self._game_over_time = 0
                            self.state = GameState.START
                    continue

                # PLAYING / PAUSED
                if event.key == pygame.K_SPACE:
                    if self.state == GameState.PLAYING:
                        self.player.jump()

                elif event.key == pygame.K_ESCAPE:
                    if self.state == GameState.PLAYING:
                        self.state = GameState.PAUSED
                    elif self.state == GameState.PAUSED:
                        self.state = GameState.PLAYING

        return True

    def _handle_menu_events(self, event):
        """处理主菜单的鼠标/键盘事件"""
        if event.type == pygame.MOUSEMOTION and not self._show_leaderboard:
            for i, hit_rect in enumerate(self.menu_hit_rects):
                if hit_rect.collidepoint(event.pos):
                    self._menu_selection = i
                    break

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._show_leaderboard:
                if self.lb_back_rect.collidepoint(event.pos):
                    self._show_leaderboard = False
            else:
                for i, hit_rect in enumerate(self.menu_hit_rects):
                    if hit_rect.collidepoint(event.pos):
                        self._menu_selection = i
                        self._execute_menu_action()
                        break

        if event.type == pygame.KEYDOWN:
            if self._show_leaderboard:
                if event.key == pygame.K_ESCAPE:
                    self._show_leaderboard = False
            else:
                if event.key == pygame.K_UP:
                    self._menu_selection = (self._menu_selection - 1) % 2
                elif event.key == pygame.K_DOWN:
                    self._menu_selection = (self._menu_selection + 1) % 2
                elif event.key == pygame.K_SPACE:
                    self._execute_menu_action()

    def _execute_menu_action(self):
        """执行菜单项"""
        if self._menu_selection == 0:
            # 开始游戏 → 进入准备界面
            self.state = GameState.READY
        else:
            self._show_leaderboard = True

    # ════════════════════════════════════════
    #  物理更新
    # ════════════════════════════════════════

    def update(self):
        if self.state != GameState.PLAYING:
            return

        self.player.update()

        speed = Config.SPEED_GRADIENT[self.speed_index]
        self.obstacle_manager.update(speed)

        if self.player.is_on_ground():
            self.state = GameState.GAME_OVER_GROUND
            self._game_over_time = pygame.time.get_ticks()
            self.data_mgr.add_score(self.score)
            return

        if self.obstacle_manager.check_scoring(self.player.rect.left):
            self.score += Config.SCORE_PER_PASS
            self.speed_index = min(
                self.score // Config.SPEED_UP_INTERVAL,
                len(Config.SPEED_GRADIENT) - 1
            )

        if self.obstacle_manager.check_collision(self.player):
            self.state = GameState.GAME_OVER_WALL
            self._game_over_time = pygame.time.get_ticks()
            self.data_mgr.add_score(self.score)

    # ════════════════════════════════════════
    #  渲染
    # ════════════════════════════════════════

    def draw(self):
        self.screen.fill(Config.WHITE)

        if self.state == GameState.START:
            # 主菜单：纯色背景，不显示游戏场景
            self._draw_main_menu_background()
            if self._show_leaderboard:
                self._draw_leaderboard()
            else:
                self._draw_main_menu()

        elif self.state == GameState.READY:
            # 准备界面：显示游戏场景 + "按空格开始" 提示
            self.obstacle_manager.draw(self.screen)
            self.player.draw(self.screen)
            self._draw_ready_overlay()

        else:
            # 游戏中 / 暂停 / 结束
            self.obstacle_manager.draw(self.screen)
            self.player.draw(self.screen)

            score_tex = self.score_font.render(
                f'score:{self.score}', False, Config.RED
            )
            score_rect = score_tex.get_rect(center=(600, 50))
            self.screen.blit(score_tex, score_rect)

            if self.state == GameState.PAUSED:
                self.screen.blit(self.pause_text, self.pause_rect)

            elif self.state in (GameState.GAME_OVER_GROUND,
                                GameState.GAME_OVER_WALL):
                tex = (self.game_over_ground_text
                       if self.state == GameState.GAME_OVER_GROUND
                       else self.game_over_wall_text)
                self.screen.blit(tex, self.game_over_rect)

                final = self.big_score_font.render(
                    str(self.score), False, (255, 100, 100)
                )
                final_rect = final.get_rect(
                    center=(Config.SCREEN_WIDTH / 2, 200)
                )
                self.screen.blit(final, final_rect)

                # 所有文本立刻显示，但按键仍有 800ms 保护（在 handle_events 中）
                self.screen.blit(self.restart_hint_text, self.restart_hint_rect)
                self.screen.blit(self.game_over_esc_text, self.game_over_esc_rect)

        pygame.display.update()

    # ════════════════════════════════════════
    #  菜单渲染
    # ════════════════════════════════════════

    def _draw_main_menu_background(self):
        """纯色背景，不透明，无游戏场景"""
        self.screen.fill((40, 40, 50))

    def _draw_main_menu(self):
        self.screen.blit(self.title_text, self.title_rect)

        for i, (text, rect) in enumerate(zip(self.menu_texts, self.menu_rects)):
            if i == self._menu_selection:
                color = (255, 220, 50)
                sel_rect = self.selector_text.get_rect(
                    right=rect.left - 25, centery=rect.centery
                )
                self.screen.blit(self.selector_text, sel_rect)
            else:
                color = (180, 180, 180)
            item_text = self.menu_font.render(self.menu_items[i], False, color)
            self.screen.blit(item_text, rect)

        self.screen.blit(self.menu_hint_text, self.menu_hint_rect)

    def _draw_leaderboard(self):
        self.screen.blit(self.lb_title_text, self.lb_title_rect)

        scores = self.data_mgr.get_all_scores()
        sorted_scores = sorted(
            scores, key=lambda s: s['score'], reverse=True
        )[:10]

        if not sorted_scores:
            self.screen.blit(self.lb_empty_text, self.lb_empty_rect)
        else:
            header = self.hint_font.render(
                '  #  │ 得分  │  日期', False, (200, 200, 200)
            )
            header_rect = header.get_rect(
                center=(Config.SCREEN_WIDTH / 2, 135)
            )
            self.screen.blit(header, header_rect)

            y = 170
            for rank, entry in enumerate(sorted_scores, 1):
                if rank == 1:
                    color = (255, 215, 0)
                elif rank == 2:
                    color = (210, 210, 210)
                elif rank == 3:
                    color = (205, 150, 70)
                else:
                    color = (180, 180, 180)

                line = f'  {rank:2d}  │ {entry["score"]:3d}  │ {entry["date"][:10]}'
                line_tex = self.hint_font.render(line, False, color)
                line_rect = line_tex.get_rect(
                    midleft=(Config.SCREEN_WIDTH / 2 - 130, y)
                )
                self.screen.blit(line_tex, line_rect)
                y += 30

        self.screen.blit(self.lb_back_text, self.lb_back_rect)

    def _draw_ready_overlay(self):
        """准备界面：半透明遮罩 + 提示文字"""
        overlay = pygame.Surface((Config.SCREEN_WIDTH, Config.SCREEN_HEIGHT))
        overlay.set_alpha(120)
        overlay.fill((10, 10, 10))
        self.screen.blit(overlay, (0, 0))
        # 画一个底框让文字更清晰
        pygame.draw.rect(self.screen, (40, 40, 50),
                         self.ready_rect.inflate(40, 20), border_radius=8)
        self.screen.blit(self.ready_text, self.ready_rect)

    # ════════════════════════════════════════
    #  主循环
    # ════════════════════════════════════════

    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(Config.FPS)

        pygame.quit()
        exit()


# 入口
if __name__ == '__main__':
    game = Game()
    game.run()
