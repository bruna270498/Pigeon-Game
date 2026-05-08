import pygame
import sqlite3
import os
from code.Const import (WIN_WIDTH, WIN_HEIGHT, WHITE, BLACK, YELLOW,
                         DARK_BLUE, GRAY, GREEN, ORANGE)

DB_PATH = 'pigeon_scores.db'

class Score:
    def __init__(self, window: pygame.Surface):
        self.window   = window
        self.clock    = pygame.time.Clock()
        self.font_big = pygame.font.SysFont('Arial', 40, bold=True)
        self.font_med = pygame.font.SysFont('Arial', 26, bold=True)
        self.font_sm  = pygame.font.SysFont('Arial', 20)
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(DB_PATH)
        conn.execute('''CREATE TABLE IF NOT EXISTS scores (
            id    INTEGER PRIMARY KEY AUTOINCREMENT,
            name  TEXT NOT NULL,
            score INTEGER NOT NULL,
            level INTEGER NOT NULL,
            date  TEXT DEFAULT (datetime('now','localtime'))
        )''')
        conn.commit()
        conn.close()

    def save(self, player_name: str, score: int, level_reached: int):
        conn = sqlite3.connect(DB_PATH)
        conn.execute('INSERT INTO scores (name, score, level) VALUES (?,?,?)',
                     (player_name, score, level_reached))
        conn.commit()
        conn.close()

    def _load_top(self, n=10):
        conn = sqlite3.connect(DB_PATH)
        rows = conn.execute(
            'SELECT name, score, level, date FROM scores ORDER BY score DESC LIMIT ?', (n,)
        ).fetchall()
        conn.close()
        return rows

    def show(self):
        rows = self._load_top()
        while True:
            self.clock.tick(60)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN:
                    return
                if event.type == pygame.MOUSEBUTTONDOWN:
                    return

            # Fundo
            self.window.fill(DARK_BLUE)
            for y in range(WIN_HEIGHT):
                ratio = y / WIN_HEIGHT
                r = int(20  + (10 - 20 ) * ratio)
                g = int(60  + (30 - 60 ) * ratio)
                b = int(120 + (80 - 120) * ratio)
                pygame.draw.line(self.window, (r, g, b), (0, y), (WIN_WIDTH, y))

            title = self.font_big.render("🏆 PLACAR", True, YELLOW)
            self.window.blit(title, (WIN_WIDTH//2 - title.get_width()//2, 30))

            # Cabeçalho
            headers = ["#", "Nome", "Pontos", "Nível", "Data"]
            col_x   = [60, 120, 340, 460, 540]
            h_surf  = [self.font_med.render(h, True, ORANGE) for h in headers]
            for s, x in zip(h_surf, col_x):
                self.window.blit(s, (x, 90))
            pygame.draw.line(self.window, GRAY, (50, 120), (WIN_WIDTH - 50, 120), 2)

            if not rows:
                no = self.font_med.render("Nenhuma pontuação ainda!", True, WHITE)
                self.window.blit(no, (WIN_WIDTH//2 - no.get_width()//2, 200))
            else:
                for i, (name, score, level, date) in enumerate(rows):
                    y = 130 + i * 38
                    color = YELLOW if i == 0 else (GRAY if i % 2 == 0 else WHITE)
                    data  = [str(i+1), name[:14], str(score), str(level), date[:10]]
                    for txt, x in zip(data, col_x):
                        s = self.font_sm.render(txt, True, color)
                        self.window.blit(s, (x, y))

            back = self.font_sm.render("Pressione qualquer tecla para voltar", True, GRAY)
            self.window.blit(back, (WIN_WIDTH//2 - back.get_width()//2, WIN_HEIGHT - 35))

            pygame.display.flip()

    def input_name(self) -> str:
        """Tela simples para o jogador digitar o nome."""
        name = ""
        font = self.font_med
        while True:
            self.clock.tick(60)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "Jogador"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN and name.strip():
                        return name.strip()
                    elif event.key == pygame.K_BACKSPACE:
                        name = name[:-1]
                    elif len(name) < 16 and event.unicode.isprintable():
                        name += event.unicode

            self.window.fill((20, 40, 80))
            t = font.render("Digite seu nome:", True, WHITE)
            self.window.blit(t, (WIN_WIDTH//2 - t.get_width()//2, 200))

            box = pygame.Rect(WIN_WIDTH//2 - 150, 260, 300, 44)
            pygame.draw.rect(self.window, WHITE, box, border_radius=6)
            n_surf = font.render(name + "|", True, BLACK)
            self.window.blit(n_surf, (box.x + 10, box.y + 6))

            hint = self.font_sm.render("ENTER para confirmar", True, GRAY)
            self.window.blit(hint, (WIN_WIDTH//2 - hint.get_width()//2, 320))
            pygame.display.flip()
