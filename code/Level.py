import pygame
import random
import math
import os
from code.Const import (WIN_WIDTH, WIN_HEIGHT, FPS, LEVEL_CONFIG, MAX_LEVEL,
                         WHITE, BLACK, RED, YELLOW, GREEN, GRAY, DARK_BLUE,
                         ORANGE)
from code.Pigeon import Pigeon
from code.Ball   import Ball
# Limites e velocidades do controle por teclado
AIM_MIN    = 20
AIM_MAX    = 160
AIM_SPEED  = 100
MOVE_SPEED = 260

class Level:
    def __init__(self, window: pygame.Surface, level_num: int, score: int):
        self.window    = window
        self.level_num = level_num
        self.score     = score
        self.clock     = pygame.time.Clock()
        self.font_big  = pygame.font.SysFont('Arial', 42, bold=True)
        self.font_med  = pygame.font.SysFont('Arial', 28, bold=True)
        self.font_sm   = pygame.font.SysFont('Arial', 20)

        cfg = LEVEL_CONFIG[level_num]
        self.time_limit   = cfg['time']
        self.pigeon_count = cfg['pigeons']
        self.speed_mult   = cfg['speed_mult']

        self.pigeons = pygame.sprite.Group()
        self.balls   = pygame.sprite.Group()
        self._spawn_pigeons()

        self.time_left      = float(self.time_limit)
        self.balls_left     = self.pigeon_count + 5
        self.hit_count      = 0
        self.shoot_cooldown = 0.0
        self.particles      = []
        self.result         = None
        self.result_timer   = 0.0

        # Lançador controlado por teclado
        self.launcher_x = float(WIN_WIDTH // 2)
        self.launcher_y = float(WIN_HEIGHT - 60)
        self.aim_angle  = 90.0

    def _spawn_pigeons(self):
        for _ in range(self.pigeon_count):
            self.pigeons.add(Pigeon(self.level_num, self.speed_mult))

    def _draw_background(self):
        for y in range(WIN_HEIGHT):
            ratio = y / WIN_HEIGHT
            r = int(135 + (34  - 135) * ratio)
            g = int(206 + (139 - 206) * ratio)
            b = int(235 + (34  - 235) * ratio)
            pygame.draw.line(self.window, (r, g, b), (0, y), (WIN_WIDTH, y))

        pygame.draw.rect(self.window, GREEN, (0, WIN_HEIGHT - 50, WIN_WIDTH, 50))
        pygame.draw.rect(self.window, (20, 100, 20), (0, WIN_HEIGHT - 52, WIN_WIDTH, 4))

        self._draw_cloud(100, 80, 60)
        self._draw_cloud(350, 50, 80)
        self._draw_cloud(620, 90, 55)

    def _draw_cloud(self, x, y, size):
        color = (240, 240, 255)
        pygame.draw.ellipse(self.window, color, (x,            y + size//4, size,    size//2))
        pygame.draw.ellipse(self.window, color, (x + size//4,  y,           size//2, size//2))
        pygame.draw.ellipse(self.window, color, (x + size//2,  y + size//4, size//2, size//2))

    def _draw_hud(self):
        bar_w = 300
        ratio = self.time_left / self.time_limit
        bar_color = GREEN if ratio > 0.5 else (YELLOW if ratio > 0.25 else RED)
        pygame.draw.rect(self.window, GRAY,      (WIN_WIDTH//2 - bar_w//2, 10, bar_w, 22), border_radius=6)
        pygame.draw.rect(self.window, bar_color, (WIN_WIDTH//2 - bar_w//2, 10, int(bar_w * ratio), 22), border_radius=6)
        pygame.draw.rect(self.window, BLACK,     (WIN_WIDTH//2 - bar_w//2, 10, bar_w, 22), 2, border_radius=6)

        time_txt = self.font_sm.render(f"Tempo: {int(self.time_left)}s", True, BLACK)
        self.window.blit(time_txt, (WIN_WIDTH//2 - time_txt.get_width()//2, 12))

        lv_txt = self.font_med.render(f"Nivel {self.level_num}", True, DARK_BLUE)
        self.window.blit(lv_txt, (10, 10))

        sc_txt = self.font_med.render(f"Pontos: {self.score}", True, DARK_BLUE)
        self.window.blit(sc_txt, (10, 40))

        alive = sum(1 for p in self.pigeons if p.alive_flag)
        pt_txt = self.font_sm.render(f"Pombos: {alive}/{self.pigeon_count}", True, DARK_BLUE)
        self.window.blit(pt_txt, (WIN_WIDTH - pt_txt.get_width() - 10, 10))

        bl_txt = self.font_sm.render(f"Bolas: {self.balls_left}", True, DARK_BLUE)
        self.window.blit(bl_txt, (WIN_WIDTH - bl_txt.get_width() - 10, 36))

    def _draw_launcher(self):
        cx = int(self.launcher_x)
        cy = int(self.launcher_y)

        # Converte ângulo em vetor de direção do cano
        rad = math.radians(self.aim_angle)
        barrel_len = 34
        end_x = cx + int(math.cos(rad) * barrel_len)
        end_y = cy - int(math.sin(rad) * barrel_len)

        # Base do lançador
        pygame.draw.circle(self.window, DARK_BLUE,    (cx, cy), 22)
        pygame.draw.circle(self.window, (50, 80, 160),(cx, cy), 19)

        # Cano
        pygame.draw.line(self.window, (60, 60, 60),   (cx, cy), (end_x, end_y), 9)
        pygame.draw.line(self.window, (130, 130, 130),(cx, cy), (end_x, end_y), 5)

        # Centro brilhante
        pygame.draw.circle(self.window, YELLOW, (cx, cy), 7)

        # Indicador de cooldown (arco vermelho enquanto recarrega)
        if self.shoot_cooldown > 0:
            ratio = self.shoot_cooldown / 0.4
            pygame.draw.arc(self.window, RED,
                            (cx - 24, cy - 24, 48, 48),
                            0, ratio * 2 * math.pi, 4)

    def _draw_aim_line(self):
       #Linha pontilhada indicando a trajetória da bola.
        cx = int(self.launcher_x)
        cy = int(self.launcher_y)
        rad = math.radians(self.aim_angle)
        step = 12
        for i in range(1, 10):
            dist = i * step * 2
            px = cx + int(math.cos(rad) * dist)
            py = cy - int(math.sin(rad) * dist)
            if 0 <= px <= WIN_WIDTH and 0 <= py <= WIN_HEIGHT:
                alpha = 220 - i * 20
                r = max(1, 5 - i // 3)
                s = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
                pygame.draw.circle(s, (255, 255, 100, alpha), (r, r), r)
                self.window.blit(s, (px - r, py - r))

    def _spawn_particle(self, x, y):
        for _ in range(12):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 6)
            self.particles.append({
                'x': float(x), 'y': float(y),
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'life': 30,
                'color': random.choice([YELLOW, ORANGE, WHITE, (200, 200, 200)])
            })

    def _update_particles(self):
        for p in self.particles[:]:
            p['x']   += p['vx']
            p['y']   += p['vy']
            p['vy']  += 0.2
            p['life'] -= 1
            if p['life'] <= 0:
                self.particles.remove(p)

    def _draw_particles(self):
        for p in self.particles:
            alpha = int(255 * p['life'] / 30)
            r = max(2, int(p['life'] / 6))
            s = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*p['color'][:3], alpha), (r, r), r)
            self.window.blit(s, (int(p['x'])-r, int(p['y'])-r))

    def _show_overlay(self, text, sub, color):
        overlay = pygame.Surface((WIN_WIDTH, WIN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        self.window.blit(overlay, (0, 0))
        t1 = self.font_big.render(text, True, color)
        t2 = self.font_med.render(sub,  True, WHITE)
        self.window.blit(t1, (WIN_WIDTH//2 - t1.get_width()//2, WIN_HEIGHT//2 - 50))
        self.window.blit(t2, (WIN_WIDTH//2 - t2.get_width()//2, WIN_HEIGHT//2 + 10))

    def run(self) -> str:
        pygame.mouse.set_visible(False)

        while True:
            dt = self.clock.tick(FPS) / 1000.0

            # EVENTOS pontuais
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.mouse.set_visible(True)
                    return 'menu'
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.mouse.set_visible(True)
                        return 'menu'
                    # Atirar com ESPACO
                    if event.key == pygame.K_SPACE:
                        if self.result is None and self.balls_left > 0 and self.shoot_cooldown <= 0:
                            rad = math.radians(self.aim_angle)
                            vx  =  math.cos(rad)
                            vy  = -math.sin(rad)
                            ball = Ball(int(self.launcher_x), int(self.launcher_y),
                                        int(self.launcher_x + vx * 50),
                                        int(self.launcher_y + vy * 50))
                            self.balls.add(ball)
                            self.balls_left     -= 1
                            self.shoot_cooldown  = 0.4

            #TECLAS PRESSIONADAS
            keys = pygame.key.get_pressed()

            # Mover lançador: A/Seta esquerda ← | D/Seta direita →
            if keys[pygame.K_LEFT]  or keys[pygame.K_a]:
                self.launcher_x = max(30.0, self.launcher_x - MOVE_SPEED * dt)
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.launcher_x = min(WIN_WIDTH - 30.0, self.launcher_x + MOVE_SPEED * dt)

            # Girar mira: W/Seta cima ↑  | S/Seta baixo ↓
            if keys[pygame.K_UP]   or keys[pygame.K_w]:
                self.aim_angle = min(AIM_MAX, self.aim_angle + AIM_SPEED * dt)
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                self.aim_angle = max(AIM_MIN, self.aim_angle - AIM_SPEED * dt)

            #TELA DE RESULTADO
            if self.result is not None:
                self.result_timer -= dt
                if self.result_timer <= 0:
                    pygame.mouse.set_visible(True)
                    return self.result
                self._draw_background()
                self.pigeons.update()
                self.pigeons.draw(self.window)
                self._draw_hud()
                msg = "NIVEL CONCLUIDO!" if self.result in ('next', 'win') else "FIM DE JOGO"
                sub = "Proximo nivel..." if self.result == 'next' else (
                      "Voce venceu!"    if self.result == 'win'  else "Tente novamente...")
                col = YELLOW if self.result in ('next', 'win') else RED
                self._show_overlay(msg, sub, col)
                pygame.display.flip()
                continue

            #ATUALIZACAO
            if self.shoot_cooldown > 0:
                self.shoot_cooldown -= dt

            self.time_left = max(0.0, self.time_left - dt)
            self.pigeons.update()
            self.balls.update()
            self._update_particles()

            # Colisoes bola x pombo
            for ball in list(self.balls):
                hits = pygame.sprite.spritecollide(
                    ball, self.pigeons, False,
                    collided=lambda b, p: p.alive_flag and b.rect.colliderect(p.rect))
                for pigeon in hits:
                    pigeon.hit()
                    self._spawn_particle(pigeon.rect.centerx, pigeon.rect.centery)
                    self.score     += 100
                    self.hit_count += 1
                    ball.kill()
                    break

            # Condicoes de vitoria/derrota
            alive = sum(1 for p in self.pigeons if p.alive_flag)
            if alive == 0:
                bonus = int(self.time_left * 10)
                self.score += bonus
                self.result = 'next' if self.level_num < MAX_LEVEL else 'win'
                self.result_timer = 2.5
            elif self.time_left <= 0 or (self.balls_left <= 0 and len(self.balls) == 0 and alive > 0):
                self.result = 'gameover'
                self.result_timer = 2.5

            #DESENHO
            self._draw_background()

            for ball in self.balls:
                ball.draw_trail(self.window)

            self.pigeons.draw(self.window)
            self.balls.draw(self.window)
            self._draw_particles()
            self._draw_aim_line()
            self._draw_launcher()
            self._draw_hud()

            pygame.display.flip()

        pygame.mouse.set_visible(True)
        return 'menu'
