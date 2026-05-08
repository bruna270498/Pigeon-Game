import pygame
import random
import math
from code.Const import WIN_WIDTH, WIN_HEIGHT, WHITE, GRAY, DARK_BLUE, BROWN

class Pigeon(pygame.sprite.Sprite):
    #Pombo voando de forma não sincronizada

    def __init__(self, level_num: int, speed_mult: float):
        super().__init__()
        self.width  = 48
        self.height = 32
        self.alive_flag = True
        self.fall_speed = 0
        self.falling    = False
        self.fall_angle = 0

        # Velocidade base + variação aleatória por nível
        base_speed = (1.5 + random.uniform(0, 1.0)) * speed_mult
        self.vel_x = random.choice([-1, 1]) * base_speed
        self.vel_y = random.uniform(-0.6, 0.6) * speed_mult

        # Fase da animação das asas
        self.wing_phase  = random.uniform(0, 2 * math.pi)
        self.wing_speed  = random.uniform(0.12, 0.25)
        self.wing_offset = 0

        # Posição inicial aleatória
        x = random.randint(60, WIN_WIDTH - 60)
        y = random.randint(60, WIN_HEIGHT // 2)
        self.rect = pygame.Rect(x, y, self.width, self.height)
        self.pos_x = float(x)
        self.pos_y = float(y)

        # Cor levemente diferente para cada pombo
        gray_val = random.randint(130, 190)
        self.body_color  = (gray_val, gray_val, gray_val)
        self.chest_color = (min(255, gray_val + 40), min(255, gray_val + 20), min(255, gray_val + 20))

        self.image = self._draw()

    def _draw(self) -> pygame.Surface:
        surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

        # Corpo
        body_rect = pygame.Rect(8, 10, 32, 16)
        pygame.draw.ellipse(surf, self.body_color, body_rect)

        # Peito
        chest_rect = pygame.Rect(20, 14, 14, 12)
        pygame.draw.ellipse(surf, self.chest_color, chest_rect)

        # Cabeça
        pygame.draw.circle(surf, self.body_color, (38, 10), 8)

        # Bico
        pygame.draw.polygon(surf, BROWN, [(46, 10), (48, 8), (46, 12)])

        # Olho
        pygame.draw.circle(surf, DARK_BLUE, (40, 8), 2)
        pygame.draw.circle(surf, WHITE,     (41, 7), 1)

        # Asa superior
        wing_y = int(8 + self.wing_offset)
        pygame.draw.ellipse(surf, (self.body_color[0]-20, self.body_color[1]-20, self.body_color[2]-20),
                            (6, wing_y, 30, 10))

        # Cauda
        pygame.draw.polygon(surf, self.body_color, [(8, 18), (0, 14), (0, 22)])

        # Patas (só aparecem quando caindo)
        if self.falling:
            pygame.draw.line(surf, BROWN, (20, 24), (16, 31), 2)
            pygame.draw.line(surf, BROWN, (26, 24), (22, 31), 2)
            pygame.draw.line(surf, BROWN, (16, 31), (12, 31), 2)
            pygame.draw.line(surf, BROWN, (22, 31), (18, 31), 2)

        return surf

    def update(self):
        if self.falling:
            self._update_falling()
        else:
            self._update_flying()

    def _update_flying(self):
        # Anima asas de forma independente
        self.wing_phase  += self.wing_speed
        self.wing_offset  = math.sin(self.wing_phase) * 5

        self.pos_x += self.vel_x
        self.pos_y += self.vel_y

        # Rebate nas bordas verticais
        if self.pos_y < 30 or self.pos_y > WIN_HEIGHT // 2:
            self.vel_y *= -1
            self.pos_y  = max(30.0, min(float(WIN_HEIGHT // 2), self.pos_y))

        # Rebate nas bordas horizontais
        if self.pos_x < 0:
            self.pos_x = 0
            self.vel_x = abs(self.vel_x)
        elif self.pos_x > WIN_WIDTH - self.width:
            self.pos_x = WIN_WIDTH - self.width
            self.vel_x = -abs(self.vel_x)

        self.rect.x = int(self.pos_x)
        self.rect.y = int(self.pos_y)
        self.image   = self._draw()

    def _update_falling(self):
        self.fall_speed += 0.5
        self.pos_y      += self.fall_speed
        self.fall_angle += 4

        self.rect.x = int(self.pos_x)
        self.rect.y = int(self.pos_y)

        # Redesenha rotacionado
        base = self._draw()
        self.image = pygame.transform.rotate(base, -self.fall_angle)

        if self.pos_y > WIN_HEIGHT + 50:
            self.kill()

    def hit(self):
        #Chamado quando a bola acerta o pombo.
        if not self.falling:
            self.falling    = True
            self.fall_speed = -2
            self.alive_flag = False
