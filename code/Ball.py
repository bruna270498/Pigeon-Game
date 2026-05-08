import pygame
import math
from code.Const import BALL_RADIUS, BALL_SPEED, WIN_WIDTH, WIN_HEIGHT, WHITE, YELLOW, ORANGE

class Ball(pygame.sprite.Sprite):
    """Bola arremessada pelo jogador."""

    def __init__(self, x: int, y: int, target_x: int, target_y: int):
        super().__init__()
        self.radius = BALL_RADIUS
        self.image  = self._draw()
        self.rect   = self.image.get_rect(center=(x, y))
        self.pos_x  = float(x)
        self.pos_y  = float(y)
        self.trail  = []

        # Direção normalizada
        dx = target_x - x
        dy = target_y - y
        dist = math.hypot(dx, dy) or 1
        self.vel_x = (dx / dist) * BALL_SPEED
        self.vel_y = (dy / dist) * BALL_SPEED

    def _draw(self) -> pygame.Surface:
        size = self.radius * 2 + 4
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        cx = size // 2
        # sombra
        pygame.draw.circle(surf, (180, 120, 0, 100), (cx + 2, cx + 2), self.radius)
        # bola
        pygame.draw.circle(surf, YELLOW, (cx, cx), self.radius)
        # brilho
        pygame.draw.circle(surf, WHITE,  (cx - 3, cx - 3), self.radius // 3)
        return surf

    def update(self):
        self.trail.append((int(self.pos_x), int(self.pos_y)))
        if len(self.trail) > 8:
            self.trail.pop(0)

        self.pos_x += self.vel_x
        self.pos_y += self.vel_y
        self.rect.center = (int(self.pos_x), int(self.pos_y))

        # Remove ao sair da tela
        margin = 20
        if (self.pos_x < -margin or self.pos_x > WIN_WIDTH  + margin or
                self.pos_y < -margin or self.pos_y > WIN_HEIGHT + margin):
            self.kill()

    def draw_trail(self, surface: pygame.Surface):
        for i, pos in enumerate(self.trail):
            alpha = int(60 * (i + 1) / len(self.trail))
            r = max(2, self.radius - (len(self.trail) - i))
            color = (255, 200, 0, alpha)
            trail_surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(trail_surf, color, (r, r), r)
            surface.blit(trail_surf, (pos[0] - r, pos[1] - r))
