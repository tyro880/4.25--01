import pygame
import random

# ------------------------------
# 常量定义
# ------------------------------
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 30

# 网格参数
GRID_ROWS = 5
GRID_COLS = 9
CELL_WIDTH = 80
CELL_HEIGHT = 100

# UI区域
TOP_BAR_HEIGHT = 80
SLOT_WIDTH = 80
SLOT_HEIGHT = 100
SLOT_AREA_WIDTH = 100

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN_DARK = (34, 139, 34)
GREEN_LIGHT = (144, 238, 144)
GREEN_PLANT = (50, 205, 50)
YELLOW_PEA = (255, 215, 0)
GRAY_ZOMBIE = (128, 128, 128)
RED_BLOOD = (255, 0, 0)
GREEN_BLOOD = (0, 255, 0)
YELLOW_SUN = (255, 255, 0)
GRAY_COOLDOWN = (100, 100, 100)
BLUE_BUTTON = (70, 130, 180)
BLUE_BUTTON_HOVER = (100, 160, 210)
GRAY_DISABLED = (150, 150, 150)
BROWN_TOPBAR = (139, 69, 19)
DARK_GREEN_SLOT = (0, 100, 0)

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
SUN_FALL_SPEED = 1
SUN_SPAWN_INTERVAL = 10000  # 毫秒
WAVE_INITIAL_ZOMBIES = 5
WAVE_ZOMBIE_INCREMENT = 2
WAVE_SPEED_INCREMENT = 0.2
ZOMBIE_SPAWN_INTERVAL_WAVE = 2000  # 毫秒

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
        # 计算实际屏幕位置
        grid_x = SLOT_AREA_WIDTH + col * CELL_WIDTH
        grid_y = TOP_BAR_HEIGHT + row * CELL_HEIGHT
        self.x = grid_x + CELL_WIDTH // 2
        self.y = grid_y + CELL_HEIGHT // 2
        self.width = 50
        self.height = 50
    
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
    """豌豆射手"""
    def __init__(self, row, col):
        super().__init__(row, col, 100)
        self.last_attack_time = pygame.time.get_ticks()
    
    def can_attack(self, current_time):
        """检查是否可以发射豌豆"""
        return current_time - self.last_attack_time >= PEASHOOTER_ATTACK_INTERVAL
    
    def attack(self, current_time):
        """发射豌豆，更新攻击时间"""
        self.last_attack_time = current_time
        # 创建并返回豌豆
        return Pea(self.x + 30, self.y, self.row)


class Pea:
    """豌豆子弹"""
    def __init__(self, x, y, row):
        self.x = x
        self.y = y
        self.row = row
        self.radius = 8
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


class Zombie:
    """僵尸"""
    def __init__(self, row, wave_number):
        self.row = row
        self.health = ZOMBIE_INITIAL_HEALTH
        self.max_health = ZOMBIE_INITIAL_HEALTH
        self.speed = ZOMBIE_INITIAL_SPEED + (wave_number - 1) * WAVE_SPEED_INCREMENT
        self.width = 40
        self.height = 60
        # 从右侧生成
        grid_y = TOP_BAR_HEIGHT + row * CELL_HEIGHT
        self.x = SCREEN_WIDTH + self.width // 2
        self.y = grid_y + CELL_HEIGHT // 2
        self.is_eating = False
        self.last_eat_time = 0
        self.active = True
        self.hit_flash = 0  # 击中闪烁效果计时器
    
    def update(self, plants):
        """更新僵尸状态"""
        # 闪烁效果
        if self.hit_flash > 0:
            self.hit_flash -= 1
        
        # 检查是否在啃食植物
        current_time = pygame.time.get_ticks()
        self.is_eating = False
        
        zombie_rect = self.get_rect()
        
        for plant in plants:
            if plant.row == self.row:
                plant_rect = plant.get_rect()
                # 检测是否接触（有重叠）
                if zombie_rect.colliderect(plant_rect):
                    self.is_eating = True
                    # 啃食逻辑
                    if current_time - self.last_eat_time >= ZOMBIE_EAT_INTERVAL:
                        plant.take_damage(ZOMBIE_EAT_DAMAGE)
                        self.last_eat_time = current_time
                    break
        
        # 没有啃食时移动
        if not self.is_eating:
            self.x -= self.speed
        
        # 检查是否到达左边界
        if self.x - self.width // 2 <= SLOT_AREA_WIDTH:
            return "game_over"
        
        return None
    
    def get_rect(self):
        return pygame.Rect(
            self.x - self.width // 2,
            self.y - self.height // 2,
            self.width,
            self.height
        )
    
    def take_damage(self, damage):
        """受到伤害"""
        self.health -= damage
        self.hit_flash = 10  # 闪烁10帧
        if self.health <= 0:
            self.active = False


class Sun:
    """阳光"""
    def __init__(self, x=None, y=None):
        self.radius = 20
        if x is None:
            # 随机从顶部生成
            self.x = random.randint(
                SLOT_AREA_WIDTH + self.radius,
                SCREEN_WIDTH - self.radius
            )
            self.y = -self.radius
        else:
            self.x = x
            self.y = y
        
        self.target_y = random.randint(
            TOP_BAR_HEIGHT + self.radius,
            TOP_BAR_HEIGHT + GRID_ROWS * CELL_HEIGHT - self.radius
        )
        self.active = True
        self.lifetime = 10000  # 10秒后消失
        self.spawn_time = pygame.time.get_ticks()
    
    def update(self, current_time):
        """下落并检查生命周期"""
        # 下落
        if self.y < self.target_y:
            self.y += SUN_FALL_SPEED
        
        # 检查是否过期
        if current_time - self.spawn_time >= self.lifetime:
            self.active = False
    
    def get_rect(self):
        return pygame.Rect(
            self.x - self.radius,
            self.y - self.radius,
            self.radius * 2,
            self.radius * 2
        )


class Card:
    """植物卡片"""
    def __init__(self, plant_type, cost, cooldown_time):
        self.plant_type = plant_type
        self.cost = cost
        self.cooldown_time = cooldown_time
        self.last_use_time = -cooldown_time  # 初始可用
        self.x = 10
        self.y = TOP_BAR_HEIGHT + 20
        self.width = SLOT_WIDTH - 20
        self.height = 60
        self.selected = False
    
    def is_on_cooldown(self, current_time):
        """检查是否在冷却中"""
        return current_time - self.last_use_time < self.cooldown_time
    
    def get_cooldown_percent(self, current_time):
        """获取冷却进度百分比 (0-1)"""
        if not self.is_on_cooldown(current_time):
            return 0
        elapsed = current_time - self.last_use_time
        return 1 - (elapsed / self.cooldown_time)
    
    def use(self, current_time):
        """使用卡片，开始冷却"""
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
        
        # 游戏状态
        self.sun_value = INITIAL_SUN
        self.wave_number = 1
        self.game_over = False
        self.game_won = False  # 暂未使用胜利条件
        
        # 游戏对象
        self.plants = []  # Plant列表
        self.zombies = []  # Zombie列表
        self.peas = []  # Pea列表
        self.suns = []  # Sun列表
        
        # 网格：存储每个格子的植物 (row, col) -> Plant 或 None
        self.grid = [[None for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
        
        # 卡片
        self.peashooter_card = Card("peashooter", PEASHOOTER_COST, PEASHOOTER_COOLDOWN)
        self.cards = [self.peashooter_card]
        
        # 波次系统
        self.wave_in_progress = False
        self.zombies_to_spawn = 0
        self.total_zombies_in_wave = 0
        self.last_zombie_spawn_time = 0
        self.can_start_next_wave = False
        
        # 计时器
        self.last_sun_spawn_time = pygame.time.get_ticks()
        
        # 按钮
        self.next_wave_button_rect = pygame.Rect(SCREEN_WIDTH - 180, 20, 160, 40)
        self.restart_button_rect = pygame.Rect(SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 + 50, 160, 50)
        
        # 自动开始第一波
        self.start_wave()
    
    def start_wave(self):
        """开始新一波"""
        self.wave_in_progress = True
        self.zombies_to_spawn = WAVE_INITIAL_ZOMBIES + (self.wave_number - 1) * WAVE_ZOMBIE_INCREMENT
        self.total_zombies_in_wave = self.zombies_to_spawn
        self.last_zombie_spawn_time = pygame.time.get_ticks()
        self.can_start_next_wave = False
    
    def spawn_zombie(self):
        """生成一个僵尸"""
        if self.zombies_to_spawn > 0:
            row = random.randint(0, GRID_ROWS - 1)
            zombie = Zombie(row, self.wave_number)
            self.zombies.append(zombie)
            self.zombies_to_spawn -= 1
    
    def get_grid_pos(self, mouse_x, mouse_y):
        """根据鼠标坐标获取网格位置 (row, col)，无效返回 None"""
        # 检查是否在战场区域内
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
        """处理鼠标点击"""
        if self.game_over:
            # 检查重新开始按钮
            if self.restart_button_rect.collidepoint(mouse_pos):
                self.__init__()  # 重新初始化
            return
        
        mouse_x, mouse_y = mouse_pos
        
        # 1. 检查点击阳光
        for sun in self.suns[:]:  # 使用切片副本防止遍历时修改
            if sun.get_rect().collidepoint(mouse_pos):
                self.sun_value += 25
                sun.active = False
                return
        
        # 2. 检查点击卡片
        current_time = pygame.time.get_ticks()
        for card in self.cards:
            if card.get_rect().collidepoint(mouse_pos):
                if not card.is_on_cooldown(current_time) and self.sun_value >= card.cost:
                    # 选中/取消选中卡片
                    for c in self.cards:
                        c.selected = False
                    card.selected = not card.selected
                return
        
        # 3. 检查点击"开始下一波"按钮
        if self.can_start_next_wave and not self.wave_in_progress:
            if self.next_wave_button_rect.collidepoint(mouse_pos):
                self.wave_number += 1
                self.start_wave()
                return
        
        # 4. 检查种植植物
        if any(card.selected for card in self.cards):
            grid_pos = self.get_grid_pos(mouse_x, mouse_y)
            if grid_pos:
                row, col = grid_pos
                # 检查该位置是否已有植物
                if self.grid[row][col] is None:
                    # 找到选中的卡片
                    selected_card = None
                    for card in self.cards:
                        if card.selected:
                            selected_card = card
                            break
                    
                    if selected_card and self.sun_value >= selected_card.cost:
                        # 种植豌豆射手
                        plant = PeaShooter(row, col)
                        self.plants.append(plant)
                        self.grid[row][col] = plant
                        self.sun_value -= selected_card.cost
                        selected_card.use(current_time)
    
    def update(self):
        """更新所有游戏元素"""
        if self.game_over:
            return
        
        current_time = pygame.time.get_ticks()
        
        # 1. 生成阳光
        if current_time - self.last_sun_spawn_time >= SUN_SPAWN_INTERVAL:
            self.suns.append(Sun())
            self.last_sun_spawn_time = current_time
        
        # 2. 更新阳光
        for sun in self.suns[:]:
            sun.update(current_time)
            if not sun.active:
                self.suns.remove(sun)
        
        # 3. 波次：生成僵尸
        if self.wave_in_progress and self.zombies_to_spawn > 0:
            if current_time - self.last_zombie_spawn_time >= ZOMBIE_SPAWN_INTERVAL_WAVE:
                self.spawn_zombie()
                self.last_zombie_spawn_time = current_time
        
        # 4. 检查波次是否结束
        if self.wave_in_progress:
            if self.zombies_to_spawn == 0 and len(self.zombies) == 0:
                self.wave_in_progress = False
                # 非第一波后可以开始下一波
                if self.wave_number >= 1:
                    self.can_start_next_wave = True
        
        # 5. 植物攻击
        for plant in self.plants:
            if isinstance(plant, PeaShooter):
                if plant.can_attack(current_time):
                    # 检查同一行是否有僵尸（在右侧）
                    has_zombie_on_right = False
                    for zombie in self.zombies:
                        if zombie.row == plant.row and zombie.x > plant.x:
                            has_zombie_on_right = True
                            break
                    
                    if has_zombie_on_right:
                        pea = plant.attack(current_time)
                        self.peas.append(pea)
        
        # 6. 更新豌豆
        for pea in self.peas[:]:
            pea.update()
            if not pea.active:
                self.peas.remove(pea)
        
        # 7. 豌豆与僵尸碰撞检测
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
        
        # 8. 更新僵尸
        for zombie in self.zombies[:]:
            result = zombie.update(self.plants)
            if result == "game_over":
                self.game_over = True
        
        # 9. 移除死亡的植物
        for plant in self.plants[:]:
            if plant.health <= 0:
                self.grid[plant.row][plant.col] = None
                self.plants.remove(plant)
    
    def draw_grid(self):
        """绘制战场网格"""
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                x = SLOT_AREA_WIDTH + col * CELL_WIDTH
                y = TOP_BAR_HEIGHT + row * CELL_HEIGHT
                # 交替颜色
                color = GREEN_DARK if (row + col) % 2 == 0 else GREEN_LIGHT
                pygame.draw.rect(self.screen, color, (x, y, CELL_WIDTH, CELL_HEIGHT))
                # 边框
                pygame.draw.rect(self.screen, BLACK, (x, y, CELL_WIDTH, CELL_HEIGHT), 1)
    
    def draw_top_bar(self):
        """绘制顶部状态栏"""
        # 背景
        pygame.draw.rect(self.screen, BROWN_TOPBAR, (0, 0, SCREEN_WIDTH, TOP_BAR_HEIGHT))
        
        # 左侧：阳光值
        current_time = pygame.time.get_ticks()
        # 阳光图标
        pygame.draw.circle(self.screen, YELLOW_SUN, (60, TOP_BAR_HEIGHT // 2), 20)
        # 阳光数字
        font = pygame.font.Font(None, 36)
        sun_text = font.render(str(self.sun_value), True, BLACK)
        self.screen.blit(sun_text, (90, TOP_BAR_HEIGHT // 2 - sun_text.get_height() // 2))
        
        # 中间：波数
        wave_text = font.render(f"波数: {self.wave_number}", True, WHITE)
        wave_x = SCREEN_WIDTH // 2 - wave_text.get_width() // 2
        self.screen.blit(wave_text, (wave_x, TOP_BAR_HEIGHT // 2 - wave_text.get_height() // 2))
        
        # 右侧：开始下一波按钮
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
        
        button_font = pygame.font.Font(None, 28)
        button_text = button_font.render("开始下一波", True, text_color)
        text_x = self.next_wave_button_rect.centerx - button_text.get_width() // 2
        text_y = self.next_wave_button_rect.centery - button_text.get_height() // 2
        self.screen.blit(button_text, (text_x, text_y))
    
    def draw_slot_area(self):
        """绘制左侧卡槽区"""
        # 背景
        pygame.draw.rect(self.screen, DARK_GREEN_SLOT, (0, TOP_BAR_HEIGHT, SLOT_AREA_WIDTH, GRID_ROWS * CELL_HEIGHT))
        
        current_time = pygame.time.get_ticks()
        
        for card in self.cards:
            # 卡片背景
            is_on_cd = card.is_on_cooldown(current_time)
            can_afford = self.sun_value >= card.cost
            
            if is_on_cd or not can_afford:
                bg_color = GRAY_COOLDOWN
            elif card.selected:
                bg_color = (150, 255, 150)  # 选中高亮
            else:
                bg_color = (200, 255, 200)
            
            pygame.draw.rect(self.screen, bg_color, card.get_rect())
            pygame.draw.rect(self.screen, BLACK, card.get_rect(), 2)
            
            # 绘制植物示意（绿色方块）
            plant_x = card.x + card.width // 2
            plant_y = card.y + 25
            pygame.draw.rect(self.screen, GREEN_PLANT, (plant_x - 15, plant_y - 15, 30, 30))
            
            # 阳光消耗
            font = pygame.font.Font(None, 24)
            cost_text = font.render(str(card.cost), True, BLACK if can_afford else (100, 100, 100))
            cost_x = card.x + card.width // 2 - cost_text.get_width() // 2
            cost_y = card.y + card.height - 20
            self.screen.blit(cost_text, (cost_x, cost_y))
            
            # 冷却遮罩
            if is_on_cd:
                cd_percent = card.get_cooldown_percent(current_time)
                cd_height = int(card.height * cd_percent)
                cd_rect = pygame.Rect(card.x, card.y, card.width, cd_height)
                # 半透明灰色遮罩
                overlay = pygame.Surface((card.width, cd_height))
                overlay.set_alpha(128)
                overlay.fill(GRAY_COOLDOWN)
                self.screen.blit(overlay, (card.x, card.y))
    
    def draw_plants(self):
        """绘制植物"""
        for plant in self.plants:
            # 主体：绿色正方形
            rect = plant.get_rect()
            pygame.draw.rect(self.screen, GREEN_PLANT, rect)
            pygame.draw.rect(self.screen, BLACK, rect, 2)
            
            # 豌豆示意：黄色小圆（仅装饰）
            pygame.draw.circle(self.screen, YELLOW_PEA, (rect.right - 8, rect.centery), 6)
            
            # 血条（如果受伤）
            if plant.health < plant.max_health:
                bar_width = rect.width
                bar_height = 6
                bar_x = rect.x
                bar_y = rect.y - 10
                
                # 背景
                pygame.draw.rect(self.screen, RED_BLOOD, (bar_x, bar_y, bar_width, bar_height))
                # 血量
                health_percent = plant.health / plant.max_health
                pygame.draw.rect(self.screen, GREEN_BLOOD, (bar_x, bar_y, int(bar_width * health_percent), bar_height))
    
    def draw_zombies(self):
        """绘制僵尸"""
        for zombie in self.zombies:
            rect = zombie.get_rect()
            
            # 主体：灰色矩形
            # 如果刚被击中，闪烁白色
            if zombie.hit_flash > 0:
                color = WHITE
            else:
                color = GRAY_ZOMBIE
            
            pygame.draw.rect(self.screen, color, rect)
            pygame.draw.rect(self.screen, BLACK, rect, 2)
            
            # 血条
            bar_width = rect.width
            bar_height = 6
            bar_x = rect.x
            bar_y = rect.y - 10
            
            # 背景
            pygame.draw.rect(self.screen, RED_BLOOD, (bar_x, bar_y, bar_width, bar_height))
            # 血量
            health_percent = zombie.health / zombie.max_health
            pygame.draw.rect(self.screen, GREEN_BLOOD, (bar_x, bar_y, int(bar_width * health_percent), bar_height))
    
    def draw_peas(self):
        """绘制豌豆"""
        for pea in self.peas:
            pygame.draw.circle(self.screen, YELLOW_PEA, (int(pea.x), int(pea.y)), pea.radius)
            pygame.draw.circle(self.screen, BLACK, (int(pea.x), int(pea.y)), pea.radius, 1)
    
    def draw_suns(self):
        """绘制阳光"""
        for sun in self.suns:
            pygame.draw.circle(self.screen, YELLOW_SUN, (int(sun.x), int(sun.y)), sun.radius)
            pygame.draw.circle(self.screen, (255, 200, 0), (int(sun.x), int(sun.y)), sun.radius - 4)
    
    def draw_game_over(self):
        """绘制游戏结束界面"""
        # 半透明遮罩
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Game Over 文字
        font_large = pygame.font.Font(None, 100)
        game_over_text = font_large.render("Game Over", True, RED_BLOOD)
        text_x = SCREEN_WIDTH // 2 - game_over_text.get_width() // 2
        text_y = SCREEN_HEIGHT // 2 - game_over_text.get_height() // 2 - 50
        self.screen.blit(game_over_text, (text_x, text_y))
        
        # 重新开始按钮
        mouse_pos = pygame.mouse.get_pos()
        button_hover = self.restart_button_rect.collidepoint(mouse_pos)
        button_color = BLUE_BUTTON_HOVER if button_hover else BLUE_BUTTON
        
        pygame.draw.rect(self.screen, button_color, self.restart_button_rect, border_radius=10)
        pygame.draw.rect(self.screen, WHITE, self.restart_button_rect, 3, border_radius=10)
        
        button_font = pygame.font.Font(None, 36)
        button_text = button_font.render("重新开始", True, WHITE)
        text_x = self.restart_button_rect.centerx - button_text.get_width() // 2
        text_y = self.restart_button_rect.centery - button_text.get_height() // 2
        self.screen.blit(button_text, (text_x, text_y))
    
    def render(self):
        """渲染所有元素"""
        # 背景
        self.screen.fill(WHITE)
        
        # 绘制顺序：从底层到顶层
        self.draw_grid()
        self.draw_top_bar()
        self.draw_slot_area()
        self.draw_plants()
        self.draw_zombies()
        self.draw_peas()
        self.draw_suns()
        
        # 游戏结束界面
        if self.game_over:
            self.draw_game_over()
        
        pygame.display.flip()
    
    def run(self):
        """主游戏循环"""
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # 左键
                        self.handle_click(event.pos)
            
            self.update()
            self.render()
            self.clock.tick(FPS)
        
        pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()