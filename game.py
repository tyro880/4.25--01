# -*- coding: utf-8 -*-
import pygame
import random
import sys
import os

# ==============================
# 常量定义
# ==============================

GRID_ROWS = 5
GRID_COLS = 9
CELL_WIDTH = 80
CELL_HEIGHT = 100

TOP_BAR_HEIGHT = 80
SLOT_AREA_WIDTH = 120

SCREEN_WIDTH = SLOT_AREA_WIDTH + GRID_COLS * CELL_WIDTH
SCREEN_HEIGHT = TOP_BAR_HEIGHT + GRID_ROWS * CELL_HEIGHT

FPS = 30

# 颜色
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRASS_DARK = (34, 139, 34)
GRASS_LIGHT = (102, 205, 170)
GRASS_GREEN = (76, 175, 80)
SKY_BLUE = (135, 206, 250)
SKY_LIGHT = (173, 216, 230)
WOOD_BROWN = (139, 69, 19)
WOOD_LIGHT = (160, 82, 45)
WOOD_DARK = (101, 67, 33)
GREEN_PLANT = (50, 205, 50)
GREEN_STEM = (34, 139, 34)
GREEN_PEA = (0, 180, 0)
DARK_GREEN = (0, 100, 0)
YELLOW_SUNFLOWER = (255, 215, 0)
ORANGE_SUNFLOWER = (255, 165, 0)
BROWN_CENTER = (139, 90, 43)
GRAY_ZOMBIE = (128, 128, 128)
DARK_GRAY_ZOMBIE = (80, 80, 80)
BLOOD_RED = (255, 0, 0)
BLOOD_GREEN = (0, 255, 0)
BLOOD_DARK_RED = (200, 0, 0)
YELLOW_SUN = (255, 255, 0)
YELLOW_SUN_INNER = (255, 220, 50)
GRAY_COOLDOWN = (100, 100, 100)
BUTTON_BLUE = (70, 130, 180)
BUTTON_BLUE_HOVER = (100, 160, 210)
BUTTON_GREEN = (76, 175, 80)
BUTTON_GREEN_HOVER = (102, 187, 106)
BUTTON_RED = (220, 50, 50)
BUTTON_RED_HOVER = (255, 80, 80)
GRAY_DISABLED = (150, 150, 150)

# 游戏参数
INITIAL_SUN = 150
SUNFLOWER_COST = 50
SUNFLOWER_COOLDOWN = 5000
SUNFLOWER_SUN_INTERVAL = 8000
SUNFLOWER_HEALTH = 80
PEASHOOTER_COST = 100
PEASHOOTER_COOLDOWN = 7000
PEASHOOTER_ATTACK_INTERVAL = 2000
PEASHOOTER_HEALTH = 100
PEA_RADIUS = 8
PEA_SPEED = 10
PEA_DAMAGE = 20
ZOMBIE_INITIAL_HEALTH = 100
ZOMBIE_INITIAL_SPEED = 0.8
ZOMBIE_SPEED_INCREMENT = 0.1
ZOMBIE_EAT_DAMAGE = 8
ZOMBIE_EAT_INTERVAL = 600
SUN_FALL_SPEED = 1.5
SUN_SPAWN_INTERVAL = 7000
SUN_VALUE = 25
SUN_COLLECT_TARGET_X = 50
SUN_COLLECT_TARGET_Y = 40
WAVE_INITIAL_ZOMBIES = 2
WAVE_ZOMBIE_INCREMENT = 2
ZOMBIE_SPAWN_INTERVAL_WAVE = 3000

GAME_START_DELAY = 10000
SUN_AUTO_COLLECT_DELAY = 3000
NEXT_WAVE_COOLDOWN = 5000

ZOMBIE_SPAWN_DISTANCE = 80
ZOMBIE_ENTER_DURATION = 500

STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_GAMEOVER = "gameover"

# 全局字体缓存
_font_cache = {}

# ==============================
# 字体工具函数
# ==============================

def get_chinese_font(size):
    """获取中文字体，带缓存"""
    global _font_cache
    key = size
    if key in _font_cache:
        return _font_cache[key]
    
    # 字体列表（Windows系统常用中文字体）
    font_names = [
        "simhei",
        "SimHei",
        "microsoftyahei",
        "Microsoft YaHei",
        "msyh",
        "simsun",
        "SimSun",
        "meiryo",
        "Meiryo",
        "malgungothic",
        "Malgun Gothic",
        "arial",
        "Arial",
    ]
    
    # 尝试系统字体
    for name in font_names:
        try:
            font = pygame.font.SysFont(name, size)
            # 测试是否能渲染
            test_surf = font.render("a", True, BLACK)
            _font_cache[key] = font
            return font
        except:
            continue
    
    # 最后使用默认字体
    try:
        font = pygame.font.Font(None, size)
        _font_cache[key] = font
        return font
    except:
        _font_cache[key] = None
        return None


def draw_text(screen, text, font, color, x, y, center=False):
    """绘制文本"""
    if font is None:
        return
    try:
        text_surface = font.render(text, True, color)
        if center:
            rect = text_surface.get_rect(center=(x, y))
            screen.blit(text_surface, rect)
        else:
            screen.blit(text_surface, (x, y))
    except:
        pass


def draw_rounded_rect(screen, color, rect, border_radius=10):
    """绘制圆角矩形"""
    x, y, w, h = rect
    
    # 四个圆角
    pygame.draw.circle(screen, color, (x + border_radius, y + border_radius), border_radius)
    pygame.draw.circle(screen, color, (x + w - border_radius, y + border_radius), border_radius)
    pygame.draw.circle(screen, color, (x + border_radius, y + h - border_radius), border_radius)
    pygame.draw.circle(screen, color, (x + w - border_radius, y + h - border_radius), border_radius)
    
    # 中间矩形
    pygame.draw.rect(screen, color, (x + border_radius, y, w - 2 * border_radius, h))
    pygame.draw.rect(screen, color, (x, y + border_radius, w, h - 2 * border_radius))


# ==============================
# 类定义
# ==============================

class Plant:
    def __init__(self, row, col, health):
        self.row = row
        self.col = col
        self.health = health
        self.max_health = health
        grid_x = SLOT_AREA_WIDTH + col * CELL_WIDTH
        grid_y = TOP_BAR_HEIGHT + row * CELL_HEIGHT
        self.x = grid_x + CELL_WIDTH // 2
        self.y = grid_y + CELL_HEIGHT // 2
        self.width = 50
        self.height = 60
    
    def get_rect(self):
        return pygame.Rect(
            self.x - self.width // 2,
            self.y - self.height // 2,
            self.width,
            self.height
        )
    
    def take_damage(self, damage):
        self.health -= damage
        return self.health <= 0
    
    def draw_health_bar(self, screen):
        bar_width = self.width
        bar_height = 6
        bar_x = self.x - bar_width // 2
        bar_y = self.y - self.height // 2
        
        pygame.draw.rect(screen, BLOOD_DARK_RED, (bar_x, bar_y, bar_width, bar_height))
        health_percent = self.health / self.max_health
        current_width = int(bar_width * health_percent)
        if current_width > 0:
            if health_percent < 0.5:
                pygame.draw.rect(screen, BLOOD_RED, (bar_x, bar_y, current_width, bar_height))
            else:
                pygame.draw.rect(screen, BLOOD_GREEN, (bar_x, bar_y, current_width, bar_height))
        pygame.draw.rect(screen, BLACK, (bar_x, bar_y, bar_width, bar_height), 1)


class Sunflower(Plant):
    def __init__(self, row, col):
        super().__init__(row, col, SUNFLOWER_HEALTH)
        self.last_sun_time = pygame.time.get_ticks()
    
    def can_produce_sun(self, current_time):
        return current_time - self.last_sun_time >= SUNFLOWER_SUN_INTERVAL
    
    def produce_sun(self, current_time):
        self.last_sun_time = current_time
        return ProducedSun(self.x, self.y)
    
    def draw(self, screen):
        # 茎
        stem_width = 10
        stem_height = 25
        stem_x = self.x - stem_width // 2
        stem_y = self.y + 10
        pygame.draw.rect(screen, GREEN_STEM, (stem_x, stem_y, stem_width, stem_height))
        pygame.draw.rect(screen, BLACK, (stem_x, stem_y, stem_width, stem_height), 1)
        
        # 花瓣
        petal_radius = 8
        center_y = self.y - 15
        offsets = [
            (0, -12), (10, -6), (12, 0), (10, 8),
            (0, 12), (-10, 8), (-12, 0), (-10, -6)
        ]
        for ox, oy in offsets:
            pygame.draw.circle(screen, YELLOW_SUNFLOWER, (int(self.x + ox), int(center_y + oy)), petal_radius)
        
        # 中心
        center_radius = 10
        pygame.draw.circle(screen, BROWN_CENTER, (int(self.x), int(center_y)), center_radius)
        pygame.draw.circle(screen, BLACK, (int(self.x), int(center_y)), center_radius, 2)
        
        # 血条
        self.draw_health_bar(screen)


class PeaShooter(Plant):
    def __init__(self, row, col):
        super().__init__(row, col, PEASHOOTER_HEALTH)
        self.last_attack_time = pygame.time.get_ticks()
    
    def can_attack(self, current_time):
        return current_time - self.last_attack_time >= PEASHOOTER_ATTACK_INTERVAL
    
    def attack(self, current_time):
        self.last_attack_time = current_time
        pea_x = self.x + 25
        pea_y = self.y - 8
        return Pea(pea_x, pea_y, self.row)
    
    def draw(self, screen):
        # 茎
        stem_width = 12
        stem_height = 25
        stem_x = self.x - stem_width // 2
        stem_y = self.y + 8
        pygame.draw.rect(screen, GREEN_STEM, (stem_x, stem_y, stem_width, stem_height))
        pygame.draw.rect(screen, BLACK, (stem_x, stem_y, stem_width, stem_height), 1)
        
        # 头
        head_radius = 22
        head_y = self.y - 10
        pygame.draw.circle(screen, GREEN_PLANT, (int(self.x), int(head_y)), head_radius)
        pygame.draw.circle(screen, BLACK, (int(self.x), int(head_y)), head_radius, 2)
        
        # 炮口
        muzzle_width = 12
        muzzle_height = 10
        muzzle_x = self.x + head_radius - 2
        muzzle_y = head_y - muzzle_height // 2
        pygame.draw.rect(screen, DARK_GREEN, (muzzle_x, muzzle_y, muzzle_width, muzzle_height))
        pygame.draw.rect(screen, BLACK, (muzzle_x, muzzle_y, muzzle_width, muzzle_height), 1)
        
        # 炮口内的豌豆
        pygame.draw.circle(screen, GREEN_PEA, (int(muzzle_x + 2), int(head_y)), 3)
        
        # 血条
        self.draw_health_bar(screen)


class Pea:
    def __init__(self, x, y, row):
        self.x = x
        self.y = y
        self.row = row
        self.radius = PEA_RADIUS
        self.active = True
    
    def update(self):
        self.x += PEA_SPEED
        if self.x > SCREEN_WIDTH + self.radius * 2:
            self.active = False
    
    def get_rect(self):
        return pygame.Rect(
            self.x - self.radius,
            self.y - self.radius,
            self.radius * 2,
            self.radius * 2
        )
    
    def draw(self, screen):
        pygame.draw.circle(screen, GREEN_PEA, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.radius, 2)
        pygame.draw.circle(screen, (100, 255, 100), (int(self.x) - 2, int(self.y) - 2), 3)


class Zombie:
    def __init__(self, row, wave_number):
        self.row = row
        self.health = ZOMBIE_INITIAL_HEALTH
        self.max_health = ZOMBIE_INITIAL_HEALTH
        self.speed = ZOMBIE_INITIAL_SPEED + (wave_number - 1) * ZOMBIE_SPEED_INCREMENT
        
        self.head_radius = 15
        self.body_width = 32
        self.body_height = 38
        
        grid_y = TOP_BAR_HEIGHT + row * CELL_HEIGHT
        self.start_x = SCREEN_WIDTH + ZOMBIE_SPAWN_DISTANCE
        self.target_x = SCREEN_WIDTH + 20
        self.x = self.start_x
        self.y = grid_y + CELL_HEIGHT // 2
        
        self.is_eating = False
        self.last_eat_time = 0
        self.active = True
        self.hit_flash = 0
        
        self.spawn_time = pygame.time.get_ticks()
        self.entering = True
        self.enter_start_x = self.start_x
        self.display_health = 0
    
    def get_rect(self):
        return pygame.Rect(
            self.x - self.body_width // 2 - 12,
            self.y - self.head_radius - self.body_height // 2 - 5,
            self.body_width + 24,
            self.head_radius * 2 + self.body_height + 10
        )
    
    def update(self, plants):
        if self.hit_flash > 0:
            self.hit_flash -= 1
        
        current_time = pygame.time.get_ticks()
        
        if self.entering:
            elapsed = current_time - self.spawn_time
            if elapsed < ZOMBIE_ENTER_DURATION:
                progress = elapsed / ZOMBIE_ENTER_DURATION
                self.x = self.enter_start_x - (self.enter_start_x - self.target_x) * progress
                self.display_health = int(self.max_health * progress)
            else:
                self.entering = False
                self.x = self.target_x
                self.display_health = self.max_health
        
        if not self.entering:
            self.is_eating = False
            
            zombie_rect = self.get_rect()
            target_plant = None
            
            for plant in plants:
                if plant.row == self.row:
                    plant_rect = plant.get_rect()
                    if zombie_rect.colliderect(plant_rect):
                        target_plant = plant
                        self.is_eating = True
                        break
            
            if self.is_eating and target_plant:
                if current_time - self.last_eat_time >= ZOMBIE_EAT_INTERVAL:
                    target_plant.take_damage(ZOMBIE_EAT_DAMAGE)
                    self.last_eat_time = current_time
            else:
                self.x -= self.speed
            
            if self.display_health > self.health:
                self.display_health = self.health
            
            if self.x - self.body_width // 2 <= SLOT_AREA_WIDTH:
                return "game_over"
        
        return None
    
    def take_damage(self, damage):
        self.health -= damage
        self.hit_flash = 12
        if self.health <= 0:
            self.active = False
    
    def draw(self, screen):
        current_time = pygame.time.get_ticks()
        
        if self.entering:
            elapsed = current_time - self.spawn_time
            if elapsed < ZOMBIE_ENTER_DURATION:
                alpha = int(255 * (elapsed / ZOMBIE_ENTER_DURATION))
            else:
                alpha = 255
        else:
            alpha = 255
        
        if alpha <= 0:
            return
        
        base_color = WHITE if self.hit_flash > 0 else GRAY_ZOMBIE
        dark_color = WHITE if self.hit_flash > 0 else DARK_GRAY_ZOMBIE
        
        body_top = self.y - self.body_height // 2
        head_center_y = body_top - self.head_radius
        
        if alpha < 255:
            temp_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            
            body_rect = pygame.Rect(
                self.x - self.body_width // 2,
                body_top,
                self.body_width,
                self.body_height
            )
            pygame.draw.rect(temp_surface, (*base_color, alpha), body_rect)
            pygame.draw.rect(temp_surface, (*BLACK, alpha), body_rect, 2)
            
            pygame.draw.circle(temp_surface, (*base_color, alpha), (int(self.x), int(head_center_y)), self.head_radius)
            pygame.draw.circle(temp_surface, (*BLACK, alpha), (int(self.x), int(head_center_y)), self.head_radius, 2)
            
            pygame.draw.circle(temp_surface, (*BLOOD_RED, alpha), (int(self.x - 5), int(head_center_y - 3)), 3)
            pygame.draw.circle(temp_surface, (*BLOOD_RED, alpha), (int(self.x + 5), int(head_center_y - 3)), 3)
            
            arm_width = 6
            arm_height = 28
            arm_y = body_top + 5
            
            left_arm_x = self.x - self.body_width // 2 - arm_width - 3
            pygame.draw.rect(temp_surface, (*dark_color, alpha), (left_arm_x, arm_y, arm_width, arm_height))
            pygame.draw.rect(temp_surface, (*BLACK, alpha), (left_arm_x, arm_y, arm_width, arm_height), 1)
            
            right_arm_x = self.x + self.body_width // 2 + 3
            pygame.draw.rect(temp_surface, (*dark_color, alpha), (right_arm_x, arm_y, arm_width, arm_height))
            pygame.draw.rect(temp_surface, (*BLACK, alpha), (right_arm_x, arm_y, arm_width, arm_height), 1)
            
            bar_width = 44
            bar_height = 6
            bar_x = self.x - bar_width // 2
            bar_y = head_center_y - self.head_radius - 12
            
            pygame.draw.rect(temp_surface, (*BLOOD_DARK_RED, alpha), (bar_x, bar_y, bar_width, bar_height))
            health_percent = self.display_health / self.max_health
            current_width = int(bar_width * health_percent)
            if current_width > 0:
                pygame.draw.rect(temp_surface, (*BLOOD_GREEN, alpha), (bar_x, bar_y, current_width, bar_height))
            pygame.draw.rect(temp_surface, (*BLACK, alpha), (bar_x, bar_y, bar_width, bar_height), 1)
            
            screen.blit(temp_surface, (0, 0))
        else:
            body_rect = pygame.Rect(
                self.x - self.body_width // 2,
                body_top,
                self.body_width,
                self.body_height
            )
            pygame.draw.rect(screen, base_color, body_rect)
            pygame.draw.rect(screen, BLACK, body_rect, 2)
            
            pygame.draw.circle(screen, base_color, (int(self.x), int(head_center_y)), self.head_radius)
            pygame.draw.circle(screen, BLACK, (int(self.x), int(head_center_y)), self.head_radius, 2)
            
            pygame.draw.circle(screen, BLOOD_RED, (int(self.x - 5), int(head_center_y - 3)), 3)
            pygame.draw.circle(screen, BLOOD_RED, (int(self.x + 5), int(head_center_y - 3)), 3)
            
            arm_width = 6
            arm_height = 28
            arm_y = body_top + 5
            
            left_arm_x = self.x - self.body_width // 2 - arm_width - 3
            pygame.draw.rect(screen, dark_color, (left_arm_x, arm_y, arm_width, arm_height))
            pygame.draw.rect(screen, BLACK, (left_arm_x, arm_y, arm_width, arm_height), 1)
            
            right_arm_x = self.x + self.body_width // 2 + 3
            pygame.draw.rect(screen, dark_color, (right_arm_x, arm_y, arm_width, arm_height))
            pygame.draw.rect(screen, BLACK, (right_arm_x, arm_y, arm_width, arm_height), 1)
            
            bar_width = 44
            bar_height = 6
            bar_x = self.x - bar_width // 2
            bar_y = head_center_y - self.head_radius - 12
            
            pygame.draw.rect(screen, BLOOD_DARK_RED, (bar_x, bar_y, bar_width, bar_height))
            health_percent = self.display_health / self.max_health
            current_width = int(bar_width * health_percent)
            if current_width > 0:
                pygame.draw.rect(screen, BLOOD_GREEN, (bar_x, bar_y, current_width, bar_height))
            pygame.draw.rect(screen, BLACK, (bar_x, bar_y, bar_width, bar_height), 1)


class FallingSun:
    def __init__(self):
        self.radius = 18
        self.x = random.randint(
            SLOT_AREA_WIDTH + self.radius + 10,
            SCREEN_WIDTH - self.radius - 10
        )
        self.y = -self.radius
        self.active = True
        
        self.target_y = random.randint(
            TOP_BAR_HEIGHT + self.radius + 20,
            TOP_BAR_HEIGHT + GRID_ROWS * CELL_HEIGHT - self.radius - 20
        )
        
        self.spawn_time = pygame.time.get_ticks()
        self.fallen = False
        
        self.collecting = False
        self.collect_start_time = 0
        self.collect_start_x = 0
        self.collect_start_y = 0
        self.collect_duration = 500
    
    def update(self, current_time):
        if not self.fallen:
            if self.y < self.target_y:
                self.y += SUN_FALL_SPEED
            else:
                self.fallen = True
        
        if self.fallen and not self.collecting:
            if current_time - self.spawn_time >= SUN_AUTO_COLLECT_DELAY:
                self.collecting = True
                self.collect_start_time = current_time
                self.collect_start_x = self.x
                self.collect_start_y = self.y
        
        if self.collecting:
            collect_elapsed = current_time - self.collect_start_time
            if collect_elapsed < self.collect_duration:
                progress = collect_elapsed / self.collect_duration
                self.x = self.collect_start_x + (SUN_COLLECT_TARGET_X - self.collect_start_x) * progress
                self.y = self.collect_start_y + (SUN_COLLECT_TARGET_Y - self.collect_start_y) * progress
            else:
                self.active = False
                return SUN_VALUE
        
        return 0
    
    def get_rect(self):
        return pygame.Rect(
            self.x - self.radius,
            self.y - self.radius,
            self.radius * 2,
            self.radius * 2
        )
    
    def draw(self, screen):
        pygame.draw.circle(screen, YELLOW_SUN, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, YELLOW_SUN_INNER, (int(self.x), int(self.y)), self.radius - 5)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), 4)
        pygame.draw.circle(screen, BLACK, (int(self.x), int(self.y)), self.radius, 1)


class ProducedSun:
    def __init__(self, x, y):
        self.radius = 16
        self.x = x
        self.y = y
        
        self.active = True
        self.spawn_time = pygame.time.get_ticks()
        
        self.rise_duration = 800
        self.rise_start_y = y
        self.rise_target_y = y - 30
        
        self.stay_duration = 2000
        
        self.collect_duration = 500
        self.collecting = False
        self.collect_start_time = 0
        self.collect_start_x = 0
        self.collect_start_y = 0
    
    def update(self, current_time):
        elapsed = current_time - self.spawn_time
        
        if elapsed < self.rise_duration:
            progress = elapsed / self.rise_duration
            self.y = self.rise_start_y - (self.rise_start_y - self.rise_target_y) * progress
        elif elapsed < self.rise_duration + self.stay_duration:
            self.y = self.rise_target_y
        else:
            if not self.collecting:
                self.collecting = True
                self.collect_start_time = current_time
                self.collect_start_x = self.x
                self.collect_start_y = self.y
            
            collect_elapsed = current_time - self.collect_start_time
            if collect_elapsed < self.collect_duration:
                progress = collect_elapsed / self.collect_duration
                self.x = self.collect_start_x + (SUN_COLLECT_TARGET_X - self.collect_start_x) * progress
                self.y = self.collect_start_y + (SUN_COLLECT_TARGET_Y - self.collect_start_y) * progress
            else:
                self.active = False
                return SUN_VALUE
        
        return 0
    
    def get_rect(self):
        return pygame.Rect(
            self.x - self.radius,
            self.y - self.radius,
            self.radius * 2,
            self.radius * 2
        )
    
    def draw(self, screen):
        pygame.draw.circle(screen, YELLOW_SUN, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, YELLOW_SUN_INNER, (int(self.x), int(self.y)), self.radius - 4)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), 3)
        pygame.draw.circle(screen, BLACK, (int(self.x), int(self.y)), self.radius, 1)


class Card:
    def __init__(self, plant_type, name, cost, cooldown_time, y_offset):
        self.plant_type = plant_type
        self.name = name
        self.cost = cost
        self.cooldown_time = cooldown_time
        self.last_use_time = -cooldown_time
        
        self.x = 15
        self.y = TOP_BAR_HEIGHT + 15 + y_offset
        self.width = 90
        self.height = 110
        
        self.selected = False
    
    def is_on_cooldown(self, current_time):
        return current_time - self.last_use_time < self.cooldown_time
    
    def get_cooldown_percent(self, current_time):
        if not self.is_on_cooldown(current_time):
            return 0
        elapsed = current_time - self.last_use_time
        return 1 - (elapsed / self.cooldown_time)
    
    def use(self, current_time):
        self.last_use_time = current_time
        self.selected = False
    
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        try:
            pygame.display.set_caption("植物大战僵尸")
        except:
            pass
        self.clock = pygame.time.Clock()
        
        # 字体
        self.font_small = get_chinese_font(20)
        self.font_medium = get_chinese_font(28)
        self.font_large = get_chinese_font(42)
        self.font_huge = get_chinese_font(64)
        self.font_title = get_chinese_font(56)
        
        self.state = STATE_MENU
        self.sun_value = INITIAL_SUN
        self.wave_number = 1
        self.score = 0
        self.kills = 0
        
        self.plants = []
        self.zombies = []
        self.peas = []
        self.falling_suns = []
        self.produced_suns = []
        
        self.grid = [[None for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
        
        self.sunflower_card = Card("sunflower", "向日葵", SUNFLOWER_COST, SUNFLOWER_COOLDOWN, 0)
        self.peashooter_card = Card("peashooter", "豌豆射手", PEASHOOTER_COST, PEASHOOTER_COOLDOWN, 125)
        self.cards = [self.sunflower_card, self.peashooter_card]
        
        self.wave_in_progress = False
        self.zombies_to_spawn = 0
        self.last_zombie_spawn_time = 0
        self.can_start_next_wave = False
        self.next_wave_cd_time = 0
        
        self.last_sun_spawn_time = pygame.time.get_ticks()
        self.game_start_time = 0
        self.first_wave_started = False
        
        # 按钮
        self.menu_start_rect = pygame.Rect(SCREEN_WIDTH // 2 - 90, SCREEN_HEIGHT // 2 - 20, 180, 50)
        self.menu_quit_rect = pygame.Rect(SCREEN_WIDTH // 2 - 90, SCREEN_HEIGHT // 2 + 60, 180, 50)
        
        button_width = 110
        button_height = 38
        self.next_wave_button_rect = pygame.Rect(
            SCREEN_WIDTH - button_width - 15,
            TOP_BAR_HEIGHT // 2 - button_height // 2,
            button_width,
            button_height
        )
        
        self.go_restart_rect = pygame.Rect(SCREEN_WIDTH // 2 - 90, SCREEN_HEIGHT // 2 + 10, 180, 50)
        self.go_menu_rect = pygame.Rect(SCREEN_WIDTH // 2 - 90, SCREEN_HEIGHT // 2 + 80, 180, 50)
    
    def reset_game(self):
        self.sun_value = INITIAL_SUN
        self.wave_number = 1
        self.score = 0
        self.kills = 0
        
        self.plants = []
        self.zombies = []
        self.peas = []
        self.falling_suns = []
        self.produced_suns = []
        
        self.grid = [[None for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
        
        self.wave_in_progress = False
        self.zombies_to_spawn = 0
        self.last_zombie_spawn_time = 0
        self.can_start_next_wave = False
        self.next_wave_cd_time = 0
        
        self.last_sun_spawn_time = pygame.time.get_ticks()
        self.game_start_time = pygame.time.get_ticks()
        self.first_wave_started = False
        
        current_time = pygame.time.get_ticks()
        for card in self.cards:
            card.last_use_time = -card.cooldown_time
            card.selected = False
        
        self.can_start_next_wave = True
    
    def start_wave(self):
        self.wave_in_progress = True
        self.first_wave_started = True
        self.zombies_to_spawn = WAVE_INITIAL_ZOMBIES + (self.wave_number - 1) * WAVE_ZOMBIE_INCREMENT
        self.last_zombie_spawn_time = pygame.time.get_ticks()
        self.can_start_next_wave = False
        self.next_wave_cd_time = pygame.time.get_ticks()
        
        self.spawn_two_zombies_immediate()
    
    def spawn_two_zombies_immediate(self):
        available_rows = list(range(GRID_ROWS))
        random.shuffle(available_rows)
        for i in range(min(2, len(available_rows))):
            row = available_rows[i]
            zombie = Zombie(row, self.wave_number)
            self.zombies.append(zombie)
            if self.zombies_to_spawn > 0:
                self.zombies_to_spawn -= 1
    
    def spawn_zombie(self):
        if self.zombies_to_spawn > 0:
            row = random.randint(0, GRID_ROWS - 1)
            zombie = Zombie(row, self.wave_number)
            self.zombies.append(zombie)
            self.zombies_to_spawn -= 1
    
    def get_grid_pos(self, mouse_x, mouse_y):
        if (mouse_x < SLOT_AREA_WIDTH or 
            mouse_x > SLOT_AREA_WIDTH + GRID_COLS * CELL_WIDTH or
            mouse_y < TOP_BAR_HEIGHT or
            mouse_y > TOP_BAR_HEIGHT + GRID_ROWS * CELL_HEIGHT):
            return None
        
        col = (mouse_x - SLOT_AREA_WIDTH) // CELL_WIDTH
        row = (mouse_y - TOP_BAR_HEIGHT) // CELL_HEIGHT
        
        if 0 <= row < GRID_ROWS and 0 <= col < GRID_COLS:
            return (int(row), int(col))
        return None
    
    def handle_click(self, mouse_pos):
        mouse_x, mouse_y = mouse_pos
        
        if self.state == STATE_MENU:
            if self.menu_start_rect.collidepoint(mouse_pos):
                self.state = STATE_PLAYING
                self.reset_game()
            elif self.menu_quit_rect.collidepoint(mouse_pos):
                pygame.quit()
                sys.exit()
        
        elif self.state == STATE_GAMEOVER:
            if self.go_restart_rect.collidepoint(mouse_pos):
                self.state = STATE_PLAYING
                self.reset_game()
            elif self.go_menu_rect.collidepoint(mouse_pos):
                self.state = STATE_MENU
        
        elif self.state == STATE_PLAYING:
            # 点击向日葵产生的阳光
            for sun in self.produced_suns[:]:
                if sun.get_rect().collidepoint(mouse_pos):
                    self.sun_value += SUN_VALUE
                    sun.active = False
                    return
            
            # 点击自然掉落的阳光
            for sun in self.falling_suns[:]:
                if sun.get_rect().collidepoint(mouse_pos):
                    self.sun_value += SUN_VALUE
                    self.falling_suns.remove(sun)
                    return
            
            # 点击卡片
            current_time = pygame.time.get_ticks()
            for card in self.cards:
                if card.get_rect().collidepoint(mouse_pos):
                    if not card.is_on_cooldown(current_time) and self.sun_value >= card.cost:
                        for c in self.cards:
                            c.selected = False
                        card.selected = not card.selected
                    return
            
            # 点击开始下一波
            if self.can_start_next_wave and not self.wave_in_progress:
                if self.next_wave_button_rect.collidepoint(mouse_pos):
                    self.wave_number += 1
                    self.start_wave()
                    return
            
            # 种植植物
            if any(card.selected for card in self.cards):
                grid_pos = self.get_grid_pos(mouse_x, mouse_y)
                if grid_pos:
                    row, col = grid_pos
                    if self.grid[row][col] is None:
                        selected_card = None
                        for card in self.cards:
                            if card.selected:
                                selected_card = card
                                break
                        
                        if selected_card and self.sun_value >= selected_card.cost:
                            if selected_card.plant_type == "sunflower":
                                plant = Sunflower(row, col)
                            else:
                                plant = PeaShooter(row, col)
                            
                            self.plants.append(plant)
                            self.grid[row][col] = plant
                            self.sun_value -= selected_card.cost
                            selected_card.use(current_time)
    
    def update(self):
        if self.state != STATE_PLAYING:
            return
        
        current_time = pygame.time.get_ticks()
        
        # 开局10秒后自动开始第一波（如果还没开始）
        if not self.first_wave_started:
            if current_time - self.game_start_time >= GAME_START_DELAY:
                self.start_wave()
        
        # 检查下一波冷却是否结束
        if not self.can_start_next_wave and not self.wave_in_progress:
            if current_time - self.next_wave_cd_time >= NEXT_WAVE_COOLDOWN:
                self.can_start_next_wave = True
        
        # 自然掉落阳光
        if current_time - self.last_sun_spawn_time >= SUN_SPAWN_INTERVAL:
            self.falling_suns.append(FallingSun())
            self.last_sun_spawn_time = current_time
        
        # 更新自然掉落的阳光
        for sun in self.falling_suns[:]:
            result = sun.update(current_time)
            if result > 0:
                self.sun_value += result
            if not sun.active:
                self.falling_suns.remove(sun)
        
        # 更新向日葵产生的阳光
        for sun in self.produced_suns[:]:
            result = sun.update(current_time)
            if result > 0:
                self.sun_value += result
            if not sun.active:
                self.produced_suns.remove(sun)
        
        # 波次生成僵尸
        if self.wave_in_progress and self.zombies_to_spawn > 0:
            if current_time - self.last_zombie_spawn_time >= ZOMBIE_SPAWN_INTERVAL_WAVE:
                self.spawn_zombie()
                self.last_zombie_spawn_time = current_time
        
        # 波次结束检查
        if self.wave_in_progress:
            if self.zombies_to_spawn == 0 and len(self.zombies) == 0:
                self.wave_in_progress = False
                self.next_wave_cd_time = current_time
        
        # 向日葵产阳光
        for plant in self.plants:
            if isinstance(plant, Sunflower):
                if plant.can_produce_sun(current_time):
                    sun = plant.produce_sun(current_time)
                    self.produced_suns.append(sun)
        
        # 豌豆射手攻击
        for plant in self.plants:
            if isinstance(plant, PeaShooter):
                if plant.can_attack(current_time):
                    pea = plant.attack(current_time)
                    self.peas.append(pea)
        
        # 更新豌豆
        for pea in self.peas[:]:
            pea.update()
            if not pea.active:
                self.peas.remove(pea)
        
        # 豌豆与僵尸碰撞
        for pea in self.peas[:]:
            pea_rect = pea.get_rect()
            for zombie in self.zombies[:]:
                if zombie.row == pea.row:
                    zombie_rect = zombie.get_rect()
                    if pea_rect.colliderect(zombie_rect):
                        zombie.take_damage(PEA_DAMAGE)
                        pea.active = False
                        if not zombie.active:
                            self.zombies.remove(zombie)
                            self.kills += 1
                            self.score += 50
                        break
        
        # 更新僵尸
        for zombie in self.zombies[:]:
            result = zombie.update(self.plants)
            if result == "game_over":
                self.state = STATE_GAMEOVER
                return
        
        # 移除死亡植物
        for plant in self.plants[:]:
            if plant.health <= 0:
                self.grid[plant.row][plant.col] = None
                self.plants.remove(plant)
    
    # 绘制方法
    def draw_menu_background(self):
        for y in range(SCREEN_HEIGHT):
            progress = y / SCREEN_HEIGHT
            if progress < 0.3:
                r = int(SKY_LIGHT[0] * (1 - progress/0.3) + SKY_BLUE[0] * (progress/0.3))
                g = int(SKY_LIGHT[1] * (1 - progress/0.3) + SKY_BLUE[1] * (progress/0.3))
                b = int(SKY_LIGHT[2] * (1 - progress/0.3) + SKY_BLUE[2] * (progress/0.3))
            else:
                p = (progress - 0.3) / 0.7
                r = int(GRASS_LIGHT[0] * (1 - p) + GRASS_DARK[0] * p)
                g = int(GRASS_LIGHT[1] * (1 - p) + GRASS_DARK[1] * p)
                b = int(GRASS_LIGHT[2] * (1 - p) + GRASS_DARK[2] * p)
            
            pygame.draw.line(self.screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        for _ in range(60):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(int(SCREEN_HEIGHT * 0.3), SCREEN_HEIGHT)
            size = random.randint(1, 2)
            color = (
                random.randint(30, 80),
                random.randint(120, 180),
                random.randint(30, 80)
            )
            pygame.draw.circle(self.screen, color, (x, y), size)
        
        clouds = [
            (100, 60, 40),
            (300, 90, 50),
            (500, 50, 35),
            (700, 80, 45),
        ]
        for cx, cy, size in clouds:
            pygame.draw.circle(self.screen, WHITE, (cx, cy), size)
            pygame.draw.circle(self.screen, WHITE, (cx - size, cy + size // 3), size // 2)
            pygame.draw.circle(self.screen, WHITE, (cx + size, cy + size // 3), size // 2)
            pygame.draw.circle(self.screen, WHITE, (cx, cy + size // 2), size // 2)
        
        trees = [
            (80, int(SCREEN_HEIGHT * 0.4), 20),
            (SCREEN_WIDTH - 80, int(SCREEN_HEIGHT * 0.35), 25),
            (200, int(SCREEN_HEIGHT * 0.45), 18),
            (SCREEN_WIDTH - 200, int(SCREEN_HEIGHT * 0.5), 22),
        ]
        for tx, ty, trunk_w in trees:
            trunk_h = trunk_w * 2
            pygame.draw.rect(self.screen, WOOD_BROWN, 
                           (tx - trunk_w // 2, ty, trunk_w, trunk_h))
            pygame.draw.rect(self.screen, BLACK, 
                           (tx - trunk_w // 2, ty, trunk_w, trunk_h), 1)
            leaf_radius = trunk_w * 2
            pygame.draw.circle(self.screen, DARK_GREEN, (tx, ty - leaf_radius // 2), leaf_radius)
            pygame.draw.circle(self.screen, BLACK, (tx, ty - leaf_radius // 2), leaf_radius, 1)
    
    def draw_menu(self):
        self.draw_menu_background()
        
        title_x = SCREEN_WIDTH // 2
        title_y = SCREEN_HEIGHT // 2 - 120
        
        outline_color = (0, 80, 0)
        fill_color = (255, 215, 0)
        
        offsets = [(-2, -2), (2, -2), (-2, 2), (2, 2), (0, -2), (0, 2), (-2, 0), (2, 0)]
        for ox, oy in offsets:
            draw_text(self.screen, "植物大战僵尸", self.font_title, outline_color,
                      title_x + ox, title_y + oy, center=True)
        
        draw_text(self.screen, "植物大战僵尸", self.font_title, fill_color,
                  title_x, title_y, center=True)
        
        mouse_pos = pygame.mouse.get_pos()
        
        # 开始按钮
        start_hover = self.menu_start_rect.collidepoint(mouse_pos)
        start_color = BUTTON_GREEN_HOVER if start_hover else BUTTON_GREEN
        draw_rounded_rect(self.screen, start_color, self.menu_start_rect, border_radius=12)
        pygame.draw.rect(self.screen, BLACK, self.menu_start_rect, 2)
        draw_text(self.screen, "开始游戏", self.font_large, WHITE,
                  self.menu_start_rect.centerx, self.menu_start_rect.centery, center=True)
        
        # 退出按钮
        quit_hover = self.menu_quit_rect.collidepoint(mouse_pos)
        quit_color = BUTTON_RED_HOVER if quit_hover else BUTTON_RED
        draw_rounded_rect(self.screen, quit_color, self.menu_quit_rect, border_radius=12)
        pygame.draw.rect(self.screen, BLACK, self.menu_quit_rect, 2)
        draw_text(self.screen, "退出", self.font_large, WHITE,
                  self.menu_quit_rect.centerx, self.menu_quit_rect.centery, center=True)
    
    def draw_game_background(self):
        for y in range(TOP_BAR_HEIGHT, TOP_BAR_HEIGHT + int(CELL_HEIGHT * 0.5)):
            progress = (y - TOP_BAR_HEIGHT) / (CELL_HEIGHT * 0.5)
            r = int(SKY_LIGHT[0] * (1 - progress) + SKY_BLUE[0] * progress)
            g = int(SKY_LIGHT[1] * (1 - progress) + SKY_BLUE[1] * progress)
            b = int(SKY_LIGHT[2] * (1 - progress) + SKY_BLUE[2] * progress)
            pygame.draw.line(self.screen, (r, g, b), (SLOT_AREA_WIDTH, y), (SCREEN_WIDTH, y))
    
    def draw_grid(self):
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                x = SLOT_AREA_WIDTH + col * CELL_WIDTH
                y = TOP_BAR_HEIGHT + row * CELL_HEIGHT
                color = GRASS_DARK if (row + col) % 2 == 0 else GRASS_LIGHT
                pygame.draw.rect(self.screen, color, (x, y, CELL_WIDTH, CELL_HEIGHT))
                pygame.draw.rect(self.screen, (20, 80, 20), (x, y, CELL_WIDTH, CELL_HEIGHT), 1)
    
    def draw_top_bar(self):
        pygame.draw.rect(self.screen, WOOD_BROWN, (0, 0, SCREEN_WIDTH, TOP_BAR_HEIGHT))
        pygame.draw.rect(self.screen, WOOD_DARK, (0, 0, SCREEN_WIDTH, TOP_BAR_HEIGHT), 3)
        
        for i in range(3):
            y = 15 + i * 25
            pygame.draw.line(self.screen, WOOD_DARK, (0, y), (SCREEN_WIDTH, y), 2)
        
        # 阳光图标
        pygame.draw.circle(self.screen, YELLOW_SUN, (50, TOP_BAR_HEIGHT // 2), 18)
        pygame.draw.circle(self.screen, YELLOW_SUN_INNER, (50, TOP_BAR_HEIGHT // 2), 12)
        pygame.draw.circle(self.screen, BLACK, (50, TOP_BAR_HEIGHT // 2), 18, 2)
        
        # 阳光文字
        draw_text(self.screen, "阳光: " + str(self.sun_value), self.font_medium, WHITE,
                  80, TOP_BAR_HEIGHT // 2 - 8)
        
        # 波数
        draw_text(self.screen, "波数: " + str(self.wave_number), self.font_medium, WHITE,
                  SCREEN_WIDTH // 2, TOP_BAR_HEIGHT // 2, center=True)
        
        # 下一波按钮
        mouse_pos = pygame.mouse.get_pos()
        button_hover = self.next_wave_button_rect.collidepoint(mouse_pos)
        
        if self.can_start_next_wave and not self.wave_in_progress:
            button_color = BUTTON_BLUE_HOVER if button_hover else BUTTON_BLUE
            text_color = WHITE
            enabled = True
        else:
            button_color = GRAY_DISABLED
            text_color = (80, 80, 80)
            enabled = False
        
        draw_rounded_rect(self.screen, button_color, self.next_wave_button_rect, border_radius=8)
        if enabled:
            pygame.draw.rect(self.screen, BLACK, self.next_wave_button_rect, 2)
        
        draw_text(self.screen, "下一波", self.font_small, text_color,
                  self.next_wave_button_rect.centerx, self.next_wave_button_rect.centery, center=True)
    
    def draw_slot_area(self):
        pygame.draw.rect(self.screen, DARK_GREEN, (0, TOP_BAR_HEIGHT, SLOT_AREA_WIDTH, GRID_ROWS * CELL_HEIGHT))
        pygame.draw.rect(self.screen, BLACK, (0, TOP_BAR_HEIGHT, SLOT_AREA_WIDTH, GRID_ROWS * CELL_HEIGHT), 2)
        
        current_time = pygame.time.get_ticks()
        
        for card in self.cards:
            is_on_cd = card.is_on_cooldown(current_time)
            can_afford = self.sun_value >= card.cost
            
            if is_on_cd or not can_afford:
                bg_color = GRAY_COOLDOWN
            elif card.selected:
                bg_color = (150, 255, 150)
            else:
                bg_color = (210, 255, 210)
            
            pygame.draw.rect(self.screen, bg_color, card.get_rect())
            pygame.draw.rect(self.screen, BLACK, card.get_rect(), 2)
            
            cx = card.x + card.width // 2
            
            if card.plant_type == "sunflower":
                cy = card.y + 30
                petal_r = 6
                offsets = [(0, -8), (7, -4), (7, 4), (0, 8), (-7, 4), (-7, -4)]
                for ox, oy in offsets:
                    pygame.draw.circle(self.screen, YELLOW_SUNFLOWER, (int(cx + ox), int(cy + oy)), petal_r)
                pygame.draw.circle(self.screen, BROWN_CENTER, (int(cx), int(cy)), 7)
            else:
                cy = card.y + 32
                pygame.draw.circle(self.screen, GREEN_PLANT, (int(cx), int(cy)), 14)
                pygame.draw.circle(self.screen, BLACK, (int(cx), int(cy)), 14, 1)
                pygame.draw.circle(self.screen, DARK_GREEN, (int(cx + 10), int(cy)), 4)
            
            cost_color = BLACK if can_afford else (80, 80, 80)
            draw_text(self.screen, card.name + " " + str(card.cost), get_chinese_font(14), cost_color,
                      cx, card.y + card.height - 15, center=True)
            
            if is_on_cd:
                cd_percent = card.get_cooldown_percent(current_time)
                overlay = pygame.Surface((card.width, card.height))
                overlay.set_alpha(160)
                overlay.fill(GRAY_COOLDOWN)
                self.screen.blit(overlay, (card.x, card.y))
                
                circle_radius = min(card.width, card.height) // 2 - 10
                circle_center_x = card.x + card.width // 2
                circle_center_y = card.y + card.height // 2
                
                angle = 360 * (1 - cd_percent)
                pygame.draw.arc(self.screen, WHITE, 
                               (circle_center_x - circle_radius, circle_center_y - circle_radius,
                                circle_radius * 2, circle_radius * 2),
                               -3.14159 / 2, -3.14159 / 2 + 2 * 3.14159 * (1 - cd_percent),
                               4)
                
                remaining = int((card.cooldown_time - (current_time - card.last_use_time)) / 1000) + 1
                draw_text(self.screen, str(remaining) + "s", self.font_medium, WHITE,
                          cx, card.y + card.height // 2, center=True)
    
    def draw_plants(self):
        for plant in self.plants:
            if isinstance(plant, Sunflower):
                plant.draw(self.screen)
            elif isinstance(plant, PeaShooter):
                plant.draw(self.screen)
    
    def draw_zombies(self):
        for zombie in self.zombies:
            zombie.draw(self.screen)
    
    def draw_peas(self):
        for pea in self.peas:
            pea.draw(self.screen)
    
    def draw_falling_suns(self):
        for sun in self.falling_suns:
            sun.draw(self.screen)
    
    def draw_produced_suns(self):
        for sun in self.produced_suns:
            sun.draw(self.screen)
    
    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        draw_text(self.screen, "游戏结束", self.font_huge, BLOOD_RED,
                  SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 120, center=True)
        
        draw_text(self.screen, "击杀僵尸: " + str(self.kills) + "只  得分: " + str(self.score), 
                  self.font_large, YELLOW_SUN,
                  SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50, center=True)
        
        mouse_pos = pygame.mouse.get_pos()
        
        restart_hover = self.go_restart_rect.collidepoint(mouse_pos)
        restart_color = BUTTON_GREEN_HOVER if restart_hover else BUTTON_GREEN
        draw_rounded_rect(self.screen, restart_color, self.go_restart_rect, border_radius=10)
        pygame.draw.rect(self.screen, WHITE, self.go_restart_rect, 2)
        draw_text(self.screen, "重新开始", self.font_large, WHITE,
                  self.go_restart_rect.centerx, self.go_restart_rect.centery, center=True)
        
        menu_hover = self.go_menu_rect.collidepoint(mouse_pos)
        menu_color = BUTTON_BLUE_HOVER if menu_hover else BUTTON_BLUE
        draw_rounded_rect(self.screen, menu_color, self.go_menu_rect, border_radius=10)
        pygame.draw.rect(self.screen, WHITE, self.go_menu_rect, 2)
        draw_text(self.screen, "返回主菜单", self.font_large, WHITE,
                  self.go_menu_rect.centerx, self.go_menu_rect.centery, center=True)
    
    def render(self):
        if self.state == STATE_MENU:
            self.draw_menu()
        elif self.state == STATE_PLAYING:
            self.screen.fill(WHITE)
            self.draw_game_background()
            self.draw_grid()
            self.draw_top_bar()
            self.draw_slot_area()
            self.draw_plants()
            self.draw_zombies()
            self.draw_peas()
            self.draw_falling_suns()
            self.draw_produced_suns()
        elif self.state == STATE_GAMEOVER:
            self.screen.fill(WHITE)
            self.draw_game_background()
            self.draw_grid()
            self.draw_top_bar()
            self.draw_slot_area()
            self.draw_plants()
            self.draw_zombies()
            self.draw_peas()
            self.draw_falling_suns()
            self.draw_produced_suns()
            self.draw_game_over()
        
        pygame.display.flip()
    
    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        self.handle_click(event.pos)
            
            self.update()
            self.render()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
