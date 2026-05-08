import sys
import pygame
import os
from code.Const  import WIN_WIDTH, WIN_HEIGHT, MENU_OPTION, MAX_LEVEL, LEVEL_CONFIG
from code.Level  import Level
from code.Menu   import Menu
from code.Score  import Score

class Game:
    def __init__(self):
        pygame.init()
        self.window = pygame.display.set_mode((WIN_WIDTH, WIN_HEIGHT))
        pygame.display.set_caption("🐦 Pigeon Hunt")
        pygame.mouse.set_visible(True)

    def run(self):
        score_manager = Score(self.window)

        while True:
            menu = Menu(self.window)
            choice = menu.run()

            if choice == MENU_OPTION[0]:   # Novo Jogo / 1 Jogador
                self._play(score_manager)

            elif choice == MENU_OPTION[2]: # Placar
                score_manager.show()

            elif choice in (MENU_OPTION[3], None):  # Sair
                pygame.quit()
                sys.exit()

    def _play(self, score_manager: Score):
        total_score = 0
        level_num   = 1

        while level_num <= MAX_LEVEL:
            level = Level(self.window, level_num, total_score)
            result = level.run()
            total_score = level.score   # pontuação acumulada do nível

            if result == 'menu':
                return

            elif result == 'gameover':
                self._show_gameover(total_score, level_num)
                name = score_manager.input_name()
                score_manager.save(name, total_score, level_num)
                return

            elif result == 'next':
                level_num += 1
                self._show_level_transition(level_num, total_score)

            elif result == 'win':
                self._show_victory(total_score)
                name = score_manager.input_name()
                score_manager.save(name, total_score, MAX_LEVEL)
                return

    def _show_gameover(self, score: int, level: int):
        font_big = pygame.font.SysFont('Arial', 52, bold=True)
        font_med = pygame.font.SysFont('Arial', 28)
        start = pygame.time.get_ticks()
        while pygame.time.get_ticks() - start < 3000:
            for event in pygame.event.get():
                if event.type in (pygame.QUIT, pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                    return
            self.window.fill((30, 0, 0))
            t1 = font_big.render("FIM DE JOGO 💀", True, (220, 50, 50))
            t2 = font_med.render(f"Pontuação: {score}  |  Nível: {level}", True, (200, 200, 200))
            self.window.blit(t1, (WIN_WIDTH//2 - t1.get_width()//2, WIN_HEIGHT//2 - 50))
            self.window.blit(t2, (WIN_WIDTH//2 - t2.get_width()//2, WIN_HEIGHT//2 + 20))
            pygame.display.flip()

    def _show_level_transition(self, next_level: int, score: int):
        font_big = pygame.font.SysFont('Arial', 48, bold=True)
        font_med = pygame.font.SysFont('Arial', 26)
        font_sm  = pygame.font.SysFont('Arial', 20)
        cfg = LEVEL_CONFIG[next_level]
        start = pygame.time.get_ticks()
        while pygame.time.get_ticks() - start < 2800:
            for event in pygame.event.get():
                if event.type in (pygame.QUIT, pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                    return
            self.window.fill((10, 30, 70))
            t1 = font_big.render(f"NÍVEL {next_level}!", True, (255, 220, 0))
            t2 = font_med.render(f"Pombos: {cfg['pigeons']}  |  Tempo: {cfg['time']}s", True, (200, 230, 255))
            t3 = font_sm.render(f"Pontuação atual: {score}", True, (160, 200, 160))
            self.window.blit(t1, (WIN_WIDTH//2 - t1.get_width()//2, WIN_HEIGHT//2 - 60))
            self.window.blit(t2, (WIN_WIDTH//2 - t2.get_width()//2, WIN_HEIGHT//2 + 10))
            self.window.blit(t3, (WIN_WIDTH//2 - t3.get_width()//2, WIN_HEIGHT//2 + 50))
            pygame.display.flip()

    def _show_victory(self, score: int):
        font_big = pygame.font.SysFont('Arial', 52, bold=True)
        font_med = pygame.font.SysFont('Arial', 28)
        start = pygame.time.get_ticks()
        while pygame.time.get_ticks() - start < 4000:
            for event in pygame.event.get():
                if event.type in (pygame.QUIT, pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                    return
            self.window.fill((10, 50, 10))
            t1 = font_big.render("VOCÊ VENCEU! 🏆🐦", True, (255, 220, 0))
            t2 = font_med.render(f"Pontuação final: {score}", True, (200, 255, 200))
            self.window.blit(t1, (WIN_WIDTH//2 - t1.get_width()//2, WIN_HEIGHT//2 - 50))
            self.window.blit(t2, (WIN_WIDTH//2 - t2.get_width()//2, WIN_HEIGHT//2 + 20))
            pygame.display.flip()
