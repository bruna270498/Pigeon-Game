import pygame
import math
from code.Const import (WIN_WIDTH, WIN_HEIGHT, MENU_OPTION,
                         WHITE, BLACK, YELLOW, DARK_BLUE, SKY, GREEN, GRAY, ORANGE)

class Menu:
    def __init__(self, window: pygame.Surface):
        self.window   = window
        self.clock    = pygame.time.Clock()
        self.font_title = pygame.font.SysFont('Arial', 58, bold=True)
        self.font_sub   = pygame.font.SysFont('Arial', 22)
        self.font_opt   = pygame.font.SysFont('Arial', 32, bold=True)
        self.selected   = 0
        self.anim       = 0.0

    def _draw_background(self):
        for y in range(WIN_HEIGHT):
            ratio = y / WIN_HEIGHT
            r = int(20  + (34  - 20 ) * ratio)
            g = int(60  + (139 - 60 ) * ratio)
            b = int(120 + (34  - 120) * ratio)
            pygame.draw.line(self.window, (r, g, b), (0, y), (WIN_WIDTH, y))

        # Chão
        pygame.draw.rect(self.window, GREEN, (0, WIN_HEIGHT - 60, WIN_WIDTH, 60))

        # Pombos decorativos voando no menu
        t = self.anim
        for i, (bx, by, sp) in enumerate([(100, 150, 1.2), (600, 100, 0.8), (400, 200, 1.5)]):
            x = int(bx + math.sin(t * sp + i) * 40)
            y = int(by + math.sin(t * sp * 1.3 + i) * 15)
            self._draw_mini_pigeon(x, y, sp)

    def _draw_mini_pigeon(self, x, y, spd):
        w_off = math.sin(self.anim * spd * 4) * 3
        # corpo
        pygame.draw.ellipse(self.window, GRAY, (x, y + 4, 28, 12))
        # cabeça
        pygame.draw.circle(self.window, GRAY, (x + 27, y + 4), 6)
        # asa
        pygame.draw.ellipse(self.window, (120, 120, 120), (x + 2, int(y + 2 + w_off), 22, 7))
        # bico
        pygame.draw.polygon(self.window, (139, 90, 43), [(x+33, y+4),(x+36, y+2),(x+33, y+6)])

    def run(self) -> str:
        while True:
            self.clock.tick(60)
            self.anim += 0.03

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return MENU_OPTION[3]   # Sair
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_UP, pygame.K_w):
                        self.selected = (self.selected - 1) % len(MENU_OPTION)
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.selected = (self.selected + 1) % len(MENU_OPTION)
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        return MENU_OPTION[self.selected]
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mx, my = event.pos
                    for i, rect in enumerate(self._option_rects()):
                        if rect.collidepoint(mx, my):
                            return MENU_OPTION[i]

            self._draw_background()

            # Título
            title = self.font_title.render("🐦 PIGEON HUNT", True, YELLOW)
            shadow = self.font_title.render("🐦 PIGEON HUNT", True, (80, 60, 0))
            self.window.blit(shadow, (WIN_WIDTH//2 - title.get_width()//2 + 3, 73))
            self.window.blit(title,  (WIN_WIDTH//2 - title.get_width()//2,     70))

            sub = self.font_sub.render("Derrube todos os pombos antes do tempo acabar!", True, (200, 220, 255))
            self.window.blit(sub, (WIN_WIDTH//2 - sub.get_width()//2, 140))

            # Opções
            for i, (opt, rect) in enumerate(zip(MENU_OPTION, self._option_rects())):
                pulse = abs(math.sin(self.anim * 3)) * 8
                if i == self.selected:
                    pygame.draw.rect(self.window, ORANGE,
                                     rect.inflate(20 + int(pulse), 10 + int(pulse//2)),
                                     border_radius=10)
                    pygame.draw.rect(self.window, YELLOW,
                                     rect.inflate(20 + int(pulse), 10 + int(pulse//2)),
                                     2, border_radius=10)
                    color = BLACK
                else:
                    pygame.draw.rect(self.window, (30, 60, 100, 180),
                                     rect.inflate(20, 10), border_radius=10)
                    pygame.draw.rect(self.window, (80, 120, 180),
                                     rect.inflate(20, 10), 2, border_radius=10)
                    color = WHITE

                txt = self.font_opt.render(opt, True, color)
                self.window.blit(txt, (rect.x, rect.y))

            # Caixa de controles
            self._draw_controls_box()

            # Mouse hover
            mx, my = pygame.mouse.get_pos()
            for i, rect in enumerate(self._option_rects()):
                if rect.inflate(20, 10).collidepoint(mx, my):
                    self.selected = i

            pygame.display.flip()

    def _draw_controls_box(self):
        #Painel de menu
        controls = [
            ("← →  /  A D", "Mover o lançador"),
            ("↑ ↓  /  W S", "Girar a mira"),
            ("ESPAÇO",       "Atirar a bola"),
            ("↑ ↓",          "Navegar no menu"),
            ("ENTER",        "Confirmar opção"),
            ("ESC",          "Voltar"),
        ]

        pad_x, pad_y = 14, 10
        line_h       = 26
        box_w        = 310
        box_h        = pad_y * 2 + len(controls) * line_h + 28
        box_x        = WIN_WIDTH  - box_w - 18
        box_y        = WIN_HEIGHT - box_h - 18

        # Fundo semi-transparente
        surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        surf.fill((0, 0, 0, 160))
        pygame.draw.rect(surf, (255, 220, 0, 200), (0, 0, box_w, box_h), 2, border_radius=8)
        self.window.blit(surf, (box_x, box_y))

        # Título da caixa
        title_font = pygame.font.SysFont('Arial', 15, bold=True)
        title_surf = title_font.render("CONTROLES", True, YELLOW)
        self.window.blit(title_surf, (box_x + box_w//2 - title_surf.get_width()//2, box_y + pad_y))

        # Separador
        pygame.draw.line(self.window, GRAY,
                         (box_x + 10, box_y + pad_y + 18),
                         (box_x + box_w - 10, box_y + pad_y + 18), 1)

        key_font = pygame.font.SysFont('Arial', 14, bold=True)
        act_font = pygame.font.SysFont('Arial', 14)

        for i, (key, action) in enumerate(controls):
            y = box_y + pad_y + 28 + i * line_h

            # Tecla em destaque (estilo badge)
            key_surf = key_font.render(key, True, BLACK)
            badge_w  = key_surf.get_width() + 10
            badge_rect = pygame.Rect(box_x + pad_x, y + 2, badge_w, 18)
            pygame.draw.rect(self.window, YELLOW, badge_rect, border_radius=4)
            self.window.blit(key_surf, (badge_rect.x + 5, badge_rect.y + 1))

            # Descrição da ação
            act_surf = act_font.render(action, True, WHITE)
            self.window.blit(act_surf, (box_x + pad_x + badge_w + 8, y + 2))

    def _option_rects(self):
        rects = []
        start_y = 220
        for i, opt in enumerate(MENU_OPTION):
            txt = self.font_opt.render(opt, True, WHITE)
            x = WIN_WIDTH//2 - txt.get_width()//2
            y = start_y + i * 70
            rects.append(pygame.Rect(x, y, txt.get_width(), txt.get_height()))
        return rects
