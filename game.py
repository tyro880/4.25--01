import pygame
import random
import sys

# ------------------------------
# 常量定义
# ------------------------------
# 网格参数
GRID_ROWS = 5
GRID_COLS = 9
CELL_WIDTH = 80
CELL_HEIGHT = 100

# UI区域
TOP_BAR_HEIGHT = 80
SLOT_AREA_WIDTH = 100

# 计算窗口尺寸：刚好匹配
SCREEN_WIDTH = SLOT_AREA_WIDTH + GRID_COLS * CELL_WIDTH
SCREEN_HEIGHT = TOP_BAR_HEIGHT + GRID_ROWS * CELL_HEIGHT

FPS = 30

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN_DARK = (34, 139, 34)
GREEN_LIGHT = (144, 238, 144)
GREEN_PLANT = (50, 205, 50)
GREEN_PEA = (0, 180, 0)
GRAY_ZOMBIE = (128, 128, 128)
DARK_GRAY_ZOMBIE = (80, 80, 80)
RED_BLOOD = (255, 0, 0)
GREEN_BLOOD = (0, 255, 0)
YELLOW_SUN = (255, 255, 0)
GRAY_COOLDOWN = (100, 100, 100)
BLUE_BUTTON = (70, 130, 180)
BLUE_BUTTON_HOVER = (100, 160, 210)
GRAY_DISABLED = (150, 150, 150)
BROWN_TOPBAR = (139, 69, 19)
DARK_GREEN_SLOT = (0, 100, 0)
GREEN_STEM = (34, 139, 34)

# 游戏参数
INITIAL_SUN = 100
PEASHOOTER_COST = 50
PEASHOOTER_COOLDOWN = 5000  # 毫秒
PEASHOOTER_ATTACK_INTERVAL = 3000  # 毫秒
PEA_SPEED = 8
PEA_DAMAGE = 20
ZOMBIE_INITIAL_HEALTH = 100
ZOMBIE_INITIAL_SPEED = 2
ZOMBIE_EAT_DAMAGE = 5
ZOMBIE_EAT_INTERVAL = 500  # 毫秒
SUN_FALL_SPEED = 2
SUN_SPAWN_INTERVAL = 8000  # 毫秒
WAVE_INITIAL_ZOMBIES = 5
WAVE_ZOMBIE_INCREMENT = 2
WAVE_SPEED_INCREMENT = 0.2
ZOMBIE_SPAWN_INTERVAL_WAVE = 2000  # 毫秒

# ------------------------------
# 字体工具函数
# ------------------------------
def get_chinese_font(size):
    """获取系统中文字体，尝试微软雅黑 -> SimHei -> 其他"""
    font_names = [
        "msyh",       # 微软雅黑
        "Microsoft YaHei",
        "simhei",     # 黑体
        "SimHei",
        "simsun",     # 宋体
        "SimSun",
        "arial",
    ]
    
    for name in font_names:
        try:
            font = pygame.font.SysFont(name, size)
            # 测试是否能渲染中文
            test = font.render("测试", True, BLACK)
            return font
        except:
            continue
    
    # 最后尝试使用默认字体
    return pygame.font.Font(None, size)


# ------------------------------
# 类定义
# ------------------------------

class Plant:
    """植物基类"""
    def __init__(self, row, col, health):
        self.row = row
        self.col = col
        self.health = health
        self.max_health = health
        # 计算实际屏幕位置（格子中心）
        grid_x = SLOT_AREA_WIDTH + col * CELL_WIDTH
        grid_y = TOP_BAR_HEIGHT + row * CELL_HEIGHT
        self.x = grid_x + CELL_WIDTH // 2
        self.y = grid_y + CELL_HEIGHT // 2
        # 碰撞区域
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


class PeaShooter(Plant):
    """豌豆射手：圆形头+茎+炮口"""
    def __init__(self, row, col):
        super().__init__(row, col, 100)
        self.last_attack_time = pygame.time.get_ticks()
        # 发射点偏移
        self.muzzle_offset_x = 25  # 炮口在头部右侧
    
    def can_attack(self, current_time):
        """检查是否可以发射豌豆"""
        return current_time - self.last_attack_time >= PEASHOOTER_ATTACK_INTERVAL
    
    def attack(self, current_time):
        """发射豌豆"""
        self.last_attack_time = current_time
        # 从炮口位置发射
        pea_x = self.x + self.muzzle_offset_x
        return Pea(pea_x, self.y - 5, self.row)
    
    def draw(self, screen):
        """绘制豌豆射手：圆形头+茎+炮口"""
        # 1. 茎（下面的小矩形）
        stem_width = 12
        stem_height = 25
        stem_x = self.x - stem_width // 2
        stem_y = self.y + 5
        pygame.draw.rect(screen, GREEN_STEM, (stem_x, stem_y, stem_width, stem_height))
        pygame.draw.rect(screen, BLACK, (stem_x, stem_y, stem_width, stem_height), 1)
        
        # 2. 头部（绿色圆形）
        head_radius = 22
        head_y = self.y - 10
        pygame.draw.circle(screen, GREEN_PLANT, (int(self.x), int(head_y)), head_radius)
        pygame.draw.circle(screen, BLACK, (int(self.x), int(head_y)), head_radius, 2)
        
        # 3. 炮口（头部前面的小圆点，深色）
        muzzle_radius = 5
        muzzle_x = self.x + head_radius - 3
        muzzle_y = head_y
        pygame.draw.circle(screen, (0, 100, 0), (int(muzzle_x), int(muzzle_y)), muzzle_radius)
        pygame.draw.circle(screen, BLACK, (int(muzzle_x), int(muzzle_y)), muzzle_radius, 1)
        
        # 4. 血条（受伤时显示）
        if self.health < self.max_health:
            bar_width = 40
            bar_height = 5
            bar_x = self.x - bar_width // 2
            bar_y = self.y - 45
            
            pygame.draw.rect(screen, RED_BLOOD, (bar_x, bar_y, bar_width, bar_height))
            health_percent = self.health / self.max_health
            pygame.draw.rect(screen, GREEN_BLOOD, (bar_x, bar_y, int(bar_width * health_percent), bar_height))


class Pea:
    """豌豆子弹：绿色小圆球"""
    def __init__(self, x, y, row):
        self.x = x
        self.y = y
        self.row = row
        self.radius = 10
        self.active = True
    
    def update(self):
        """向右移动"""
        self.x += PEA_SPEED
        # 超出屏幕右侧
        if self.x > SCREEN_WIDTH + self.radius:
            self.active = False
    
    def get_rect(self):
        return pygame.Rect(
            self.x - self.radius,
            self.y - self.radius,
            self.radius * 2,
            self.radius * 2
        )
    
    def draw(self, screen):
        """绘制绿色豌豆"""
        # 主体
        pygame.draw.circle(screen, GREEN_PEA, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, BLACK, (int(self.x), int(self.y)), self.radius, 1)
        # 高光效果
        pygame.draw.circle(screen, (100, 255, 100), (int(self.x) - 3, int(self.y) - 3), 3)


class Zombie:
    """僵尸：头+身体+手臂+头顶血条"""
    def __init__(self, row, wave_number):
        self.row = row
        self.health = ZOMBIE_INITIAL_HEALTH
        self.max_health = ZOMBIE_INITIAL_HEALTH
        self.speed = ZOMBIE_INITIAL_SPEED + (wave_number - 1) * WAVE_SPEED_INCREMENT
        
        # 从右侧外生成
        grid_y = TOP_BAR_HEIGHT + row * CELL_HEIGHT
        self.x = SCREEN_WIDTH + 30  # 屏幕外一点
        self.y = grid_y + CELL_HEIGHT // 2
        
        # 尺寸参数
        self.head_radius = 15
        self.body_width = 30
        self.body_height = 35
        
        self.is_eating = False
        self.last_eat_time = 0
        self.active = True
        self.hit_flash = 0  # 击中闪烁
    
    def get_rect(self):
        """碰撞检测用矩形"""
        return pygame.Rect(
            self.x - self.body_width // 2 - 10,  # 包含手臂
            self.y - self.head_radius - self.body_height // 2,
            self.body_width + 20,
            self.head_radius * 2 + self.body_height
        )
    
    def update(self, plants):
        """更新状态"""
        if self.hit_flash > 0:
            self.hit_flash -= 1
        
        current_time = pygame.time.get_ticks()
        self.is_eating = False
        
        zombie_rect = self.get_rect()
        
        for plant in plants:
            if plant.row == self.row:
                plant_rect = plant.get_rect()
                if zombie_rect.colliderect(plant_rect):
                    self.is_eating = True
                    if current_time - self.last_eat_time >= ZOMBIE_EAT_INTERVAL:
                        plant.take_damage(ZOMBIE_EAT_DAMAGE)
                        self.last_eat_time = current_time
                    break
        
        if not self.is_eating:
            self.x -= self.speed
        
        # 检查是否到达屏幕最左侧（Game Over）
        if self.x - self.body_width // 2 <= 0:
            return "game_over"
        
        return None
    
    def take_damage(self, damage):
        self.health -= damage
        self.hit_flash = 15
        if self.health <= 0:
            self.active = False
    
    def draw(self, screen):
        """绘制僵尸：头+身体+手臂"""
        base_color = WHITE if self.hit_flash > 0 else GRAY_ZOMBIE
        dark_color = WHITE if self.hit_flash > 0 else DARK_GRAY_ZOMBIE
        
        body_top = self.y - self.body_height // 2
        head_center_y = body_top - self.head_radius
        
        # 1. 身体（灰色矩形）
        body_rect = pygame.Rect(
            self.x - self.body_width // 2,
            body_top,
            self.body_width,
            self.body_height
        )
        pygame.draw.rect(screen, base_color, body_rect)
        pygame.draw.rect(screen, BLACK, body_rect, 2)
        
        # 2. 头部（圆形）
        pygame.draw.circle(screen, base_color, (int(self.x), int(head_center_y)), self.head_radius)
        pygame.draw.circle(screen, BLACK, (int(self.x), int(head_center_y)), self.head_radius, 2)
        
        # 眼睛
        pygame.draw.circle(screen, BLACK, (int(self.x - 5), int(head_center_y - 3)), 3)
        pygame.draw.circle(screen, BLACK, (int(self.x + 5), int(head_center_y - 3)), 3)
        
        # 3. 手臂（两个细矩形，向前伸）
        arm_width = 6
        arm_height = 25
        # 左臂
        left_arm_x = self.x - self.body_width // 2 - arm_width - 2
        arm_y = body_top + 5
        pygame.draw.rect(screen, dark_color, (left_arm_x, arm_y, arm_width, arm_height))
        pygame.draw.rect(screen, BLACK, (left_arm_x, arm_y, arm_width, arm_height), 1)
        # 右臂
        right_arm_x = self.x + self.body_width // 2 + 2
        pygame.draw.rect(screen, dark_color, (right_arm_x, arm_y, arm_width, arm_height))
        pygame.draw.rect(screen, BLACK, (right_arm_x, arm_y, arm_width, arm_height), 1)
        
        # 4. 头顶血条
        bar_width = 40
        bar_height = 6
        bar_x = self.x - bar_width // 2
        bar_y = head_center_y - self.head_radius - 12
        
        pygame.draw.rect(screen, RED_BLOOD, (bar_x, bar_y, bar_width, bar_height))
        health_percent = self.health / self.max_health
        pygame.draw.rect(screen, GREEN_BLOOD, (bar_x, bar_y, int(bar_width * health_percent), bar_height))
        pygame.draw.rect(screen, BLACK, (bar_x, bar_y, bar_width, bar_height), 1)


class Sun:
    """阳光：从顶部掉落，掉到草地底部消失"""
    def __init__(self, x=None, y=None):
        self.radius = 20
        if x is None:
            self.x = random.randint(
                SLOT_AREA_WIDTH + self.radius,
                SCREEN_WIDTH - self.radius
            )
            self.y = -self.radius
        else:
            self.x = x
            self.y = y
        
        self.active = True
        self.float_offset = 0  # 漂浮效果
        self.float_dir = 1
    
    def update(self, current_time):
        """下落"""
        # 下落
        if self.y < TOP_BAR_HEIGHT + GRID_ROWS * CELL_HEIGHT - self.radius:
            self.y += SUN_FALL_SPEED
        else:
            # 掉到草地底部，消失
            self.active = False
        
        # 轻微漂浮效果
        self.float_offset += 0.1 * self.float_dir
        if abs(self.float_offset) > 2:
            self.float_dir *= -1
    
    def get_rect(self):
        return pygame.Rect(
            self.x - self.radius,
            self.y - self.radius,
            self.radius * 2,
            self.radius * 2
        )
    
    def draw(self, screen):
        """绘制阳光"""
        draw_y = self.y + self.float_offset
        # 外圈
        pygame.draw.circle(screen, YELLOW_SUN, (int(self.x), int(draw_y)), self.radius)
        pygame.draw.circle(screen, (255, 180, 0), (int(self.x), int(draw_y)), self.radius - 4)
        # 中心亮点
        pygame.draw.circle(screen, (255, 255, 200), (int(self.x), int(draw_y)), 6)


class Card:
    """植物卡片"""
    def __init__(self, plant_type, cost, cooldown_time):
        self.plant_type = plant_type
        self.cost = cost
        self.cooldown_time = cooldown_time
        self.last_use_time = -cooldown_time
        self.x = 10
        self.y = TOP_BAR_HEIGHT + 20
        self.width = 75
        self.height = 70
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
    """主游戏类"""
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("简化版植物大战僵尸")
        self.clock = pygame.time.Clock()
        
        # 预加载字体
        self.font_small = get_chinese_font(24)
        self.font_medium = get_chinese_font(32)
        self.font_large = get_chinese_font(48)
        self.font_huge = get_chinese_font(72)
        
        # 游戏状态
        self.sun_value = INITIAL_SUN
        self.wave_number = 1
        self.game_over = False
        
        # 游戏对象
        self.plants = []
        self.zombies = []
        self.peas = []
        self.suns = []
        
        # 网格
        self.grid = [[None for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
        
        # 卡片
        self.peashooter_card = Card("peashooter", PEASHOOTER_COST, PEASHOOTER_COOLDOWN)
        self.cards = [self.peashooter_card]
        
        # 波次系统
        self.wave_in_progress = False
        self.zombies_to_spawn = 0
        self.last_zombie_spawn_time = 0
        self.can_start_next_wave = False
        
        # 计时器
        self.last_sun_spawn_time = pygame.time.get_ticks()
        
        # 按钮位置（根据新窗口尺寸调整）
        button_width = 120
        button_height = 40
        self.next_wave_button_rect = pygame.Rect(
            SCREEN_WIDTH - button_width - 20,
            TOP_BAR_HEIGHT // 2 - button_height // 2,
            button_width,
            button_height
        )
        self.restart_button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - 80,
            SCREEN_HEIGHT // 2 + 40,
            160,
            50
        )
        
        # 自动开始第一波
        self.start_wave()
    
    def start_wave(self):
        self.wave_in_progress = True
        self.zombies_to_spawn = WAVE_INITIAL_ZOMBIES + (self.wave_number - 1) * WAVE_ZOMBIE_INCREMENT
        self.last_zombie_spawn_time = pygame.time.get_ticks()
        self.can_start_next_wave = False
    
    def spawn_zombie(self):
        if self.zombies_to_spawn > 0:
            row = random.randint(0, GRID_ROWS - 1)
            zombie = Zombie(row, self.wave_number)
            self.zombies.append(zombie)
            self.zombies_to_spawn -= 1
    
    def get_grid_pos(self, mouse_x, mouse_y):
        """获取网格位置"""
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
        if self.game_over:
            if self.restart_button_rect.collidepoint(mouse_pos):
                self.__init__()
            return
        
        mouse_x, mouse_y = mouse_pos
        
        # 1. 点击阳光
        for sun in self.suns[:]:
            if sun.get_rect().collidepoint(mouse_pos):
                self.sun_value += 25
                sun.active = False
                return
        
        # 2. 点击卡片
        current_time = pygame.time.get_ticks()
        for card in self.cards:
            if card.get_rect().collidepoint(mouse_pos):
                if not card.is_on_cooldown(current_time) and self.sun_value >= card.cost:
                    for c in self.cards:
                        c.selected = False
                    card.selected = not card.selected
                return
        
        # 3. 点击开始下一波
        if self.can_start_next_wave and not self.wave_in_progress:
            if self.next_wave_button_rect.collidepoint(mouse_pos):
                self.wave_number += 1
                self.start_wave()
                return
        
        # 4. 种植植物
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
                        plant = PeaShooter(row, col)
                        self.plants.append(plant)
                        self.grid[row][col] = plant
                        self.sun_value -= selected_card.cost
                        selected_card.use(current_time)
    
    def update(self):
        if self.game_over:
            return
        
        current_time = pygame.time.get_ticks()
        
        # 生成阳光
        if current_time - self.last_sun_spawn_time >= SUN_SPAWN_INTERVAL:
            self.suns.append(Sun())
            self.last_sun_spawn_time = current_time
        
        # 更新阳光
        for sun in self.suns[:]:
            sun.update(current_time)
            if not sun.active:
                self.suns.remove(sun)
        
        # 波次生成僵尸
        if self.wave_in_progress and self.zombies_to_spawn > 0:
            if current_time - self.last_zombie_spawn_time >= ZOMBIE_SPAWN_INTERVAL_WAVE:
                self.spawn_zombie()
                self.last_zombie_spawn_time = current_time
        
        # 波次结束检查
        if self.wave_in_progress:
            if self.zombies_to_spawn == 0 and len(self.zombies) == 0:
                self.wave_in_progress = False
                self.can_start_next_wave = True
        
        # 植物攻击
        for plant in self.plants:
            if isinstance(plant, PeaShooter):
                if plant.can_attack(current_time):
                    # 检查右侧是否有僵尸
                    has_zombie = False
                    for zombie in self.zombies:
                        if zombie.row == plant.row and zombie.x > plant.x:
                            has_zombie = True
                            break
                    
                    if has_zombie:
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
                        break
        
        # 更新僵尸
        for zombie in self.zombies[:]:
            result = zombie.update(self.plants)
            if result == "game_over":
                self.game_over = True
        
        # 移除死亡植物
        for plant in self.plants[:]:
            if plant.health <= 0:
                self.grid[plant.row][plant.col] = None
                self.plants.remove(plant)
    
    def draw_text(self, text, font, color, x, y, center=False):
        """绘制中文文本"""
        text_surface = font.render(text, True, color)
        if center:
            rect = text_surface.get_rect(center=(x, y))
            self.screen.blit(text_surface, rect)
        else:
            self.screen.blit(text_surface, (x, y))
    
    def draw_grid(self):
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                x = SLOT_AREA_WIDTH + col * CELL_WIDTH
                y = TOP_BAR_HEIGHT + row * CELL_HEIGHT
                color = GREEN_DARK if (row + col) % 2 == 0 else GREEN_LIGHT
                pygame.draw.rect(self.screen, color, (x, y, CELL_WIDTH, CELL_HEIGHT))
                pygame.draw.rect(self.screen, BLACK, (x, y, CELL_WIDTH, CELL_HEIGHT), 1)
    
    def draw_top_bar(self):
        # 背景
        pygame.draw.rect(self.screen, BROWN_TOPBAR, (0, 0, SCREEN_WIDTH, TOP_BAR_HEIGHT))
        pygame.draw.rect(self.screen, BLACK, (0, 0, SCREEN_WIDTH, TOP_BAR_HEIGHT), 2)
        
        current_time = pygame.time.get_ticks()
        
        # 左侧：阳光
        # 图标
        pygame.draw.circle(self.screen, YELLOW_SUN, (50, TOP_BAR_HEIGHT // 2), 18)
        pygame.draw.circle(self.screen, (255, 180, 0), (50, TOP_BAR_HEIGHT // 2), 12)
        # 文字
        self.draw_text(f"阳光: {self.sun_value}", self.font_medium, WHITE, 80, TOP_BAR_HEIGHT // 2 - 8)
        
        # 中间：波数
        wave_text = f"波数: {self.wave_number}"
        self.draw_text(wave_text, self.font_medium, WHITE, SCREEN_WIDTH // 2, TOP_BAR_HEIGHT // 2, center=True)
        
        # 右侧：按钮
        mouse_pos = pygame.mouse.get_pos()
        button_hover = self.next_wave_button_rect.collidepoint(mouse_pos)
        
        if self.can_start_next_wave and not self.wave_in_progress:
            button_color = BLUE_BUTTON_HOVER if button_hover else BLUE_BUTTON
            text_color = WHITE
        else:
            button_color = GRAY_DISABLED
            text_color = (80, 80, 80)
        
        pygame.draw.rect(self.screen, button_color, self.next_wave_button_rect, border_radius=5)
        pygame.draw.rect(self.screen, BLACK, self.next_wave_button_rect, 2, border_radius=5)
        
        self.draw_text("开始下一波", self.font_small, text_color, 
                       self.next_wave_button_rect.centerx, 
                       self.next_wave_button_rect.centery, 
                       center=True)
    
    def draw_slot_area(self):
        # 背景
        pygame.draw.rect(self.screen, DARK_GREEN_SLOT, (0, TOP_BAR_HEIGHT, SLOT_AREA_WIDTH, GRID_ROWS * CELL_HEIGHT))
        pygame.draw.rect(self.screen, BLACK, (0, TOP_BAR_HEIGHT, SLOT_AREA_WIDTH, GRID_ROWS * CELL_HEIGHT), 2)
        
        current_time = pygame.time.get_ticks()
        
        for card in self.cards:
            is_on_cd = card.is_on_cooldown(current_time)
            can_afford = self.sun_value >= card.cost
            
            # 背景
            if is_on_cd or not can_afford:
                bg_color = GRAY_COOLDOWN
            elif card.selected:
                bg_color = (150, 255, 150)
            else:
                bg_color = (210, 255, 210)
            
            pygame.draw.rect(self.screen, bg_color, card.get_rect())
            pygame.draw.rect(self.screen, BLACK, card.get_rect(), 2)
            
            # 豌豆射手示意
            cx = card.x + card.width // 2
            cy = card.y + 25
            # 头
            pygame.draw.circle(self.screen, GREEN_PLANT, (cx, cy), 15)
            pygame.draw.circle(self.screen, BLACK, (cx, cy), 15, 1)
            # 炮口
            pygame.draw.circle(self.screen, (0, 100, 0), (cx + 10, cy), 4)
            # 茎
            pygame.draw.rect(self.screen, GREEN_STEM, (cx - 5, cy + 10, 10, 12))
            
            # 阳光消耗
            cost_color = BLACK if can_afford else (80, 80, 80)
            self.draw_text(str(card.cost), self.font_small, cost_color,
                           card.x + card.width // 2, card.y + card.height - 15, center=True)
            
            # 冷却遮罩
            if is_on_cd:
                cd_percent = card.get_cooldown_percent(current_time)
                cd_height = int(card.height * cd_percent)
                overlay = pygame.Surface((card.width, cd_height))
                overlay.set_alpha(150)
                overlay.fill(GRAY_COOLDOWN)
                self.screen.blit(overlay, (card.x, card.y))
    
    def draw_plants(self):
        for plant in self.plants:
            if isinstance(plant, PeaShooter):
                plant.draw(self.screen)
    
    def draw_zombies(self):
        for zombie in self.zombies:
            zombie.draw(self.screen)
    
    def draw_peas(self):
        for pea in self.peas:
            pea.draw(self.screen)
    
    def draw_suns(self):
        for sun in self.suns:
            sun.draw(self.screen)
    
    def draw_game_over(self):
        # 半透明遮罩
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Game Over
        self.draw_text("游戏结束", self.font_huge, RED_BLOOD, 
                       SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 60, center=True)
        
        # 按钮
        mouse_pos = pygame.mouse.get_pos()
        button_hover = self.restart_button_rect.collidepoint(mouse_pos)
        button_color = BLUE_BUTTON_HOVER if button_hover else BLUE_BUTTON
        
        pygame.draw.rect(self.screen, button_color, self.restart_button_rect, border_radius=10)
        pygame.draw.rect(self.screen, WHITE, self.restart_button_rect, 3, border_radius=10)
        
        self.draw_text("重新开始", self.font_large, WHITE,
                       self.restart_button_rect.centerx,
                       self.restart_button_rect.centery,
                       center=True)
    
    def render(self):
        self.screen.fill(WHITE)
        
        self.draw_grid()
        self.draw_top_bar()
        self.draw_slot_area()
        self.draw_plants()
        self.draw_zombies()
        self.draw_peas()
        self.draw_suns()
        
        if self.game_over:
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
