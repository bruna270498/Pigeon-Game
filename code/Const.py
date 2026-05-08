WIN_WIDTH  = 800
WIN_HEIGHT = 600

FPS = 60

# Cores
WHITE   = (255, 255, 255)
BLACK   = (0,   0,   0)
RED     = (220, 50,  50)
YELLOW  = (255, 220, 0)
BLUE    = (70,  130, 200)
GRAY    = (180, 180, 180)
ORANGE  = (255, 140, 0)
SKY     = (135, 206, 235)
GREEN   = (34,  139, 34)
DARK_BLUE = (20, 60, 120)
BROWN   = (139, 90, 43)
LIGHT_YELLOW = (255, 255, 180)

# Menu
MENU_OPTION = ['1 Jogador', 'Novo Jogo', 'Placar', 'Sair']

# Níveis: (tempo_segundos, qtd_pombos)
LEVEL_CONFIG = {
    1: {'time': 45, 'pigeons': 5,  'speed_mult': 1.0},
    2: {'time': 45, 'pigeons': 8,  'speed_mult': 1.1},
    3: {'time': 38, 'pigeons': 8,  'speed_mult': 1.2},
    4: {'time': 30, 'pigeons': 10, 'speed_mult': 1.3},
    5: {'time': 25, 'pigeons': 12, 'speed_mult': 1.5},
}
MAX_LEVEL = 5

BALL_SPEED  = 12
BALL_RADIUS = 10
