# 🐦 Pigeon Hunt

Jogo desenvolvido com **Pygame** para trabalho de faculdade.

## Como jogar
 
- **← → / A D** para mover o lançador
- **↑ ↓ / W S** para girar a mira
- **ESPAÇO** para atirar a bola
- Derrube **todos os pombos** antes do tempo acabar!
- A cada nível: mais pombos, menos tempo e pombos mais rápidos
## Mecânica de níveis
 
| Nível | Tempo | Pombos | Velocidade |
|-------|-------|--------|------------|
| 1     | 45s   | 5      | 1.0×       |
| 2     | 45s   | 8      | 1.1×       |
| 3     | 38s   | 8      | 1.2×       |
| 4     | 30s   | 10     | 1.3×       |
| 5     | 25s   | 12     | 1.5×       |

## Pontuação

- +100 pontos por pombo derrubado
- +10 pontos por segundo restante ao completar o nível
- Placar salvo em banco SQLite local

## Instalação e execução

```bash
pip install pygame
python main.py
```

## Estrutura do projeto

```
pigeon_game/
├── main.py
└── code/
    ├── Game.py    # Loop principal e transições de tela
    ├── Level.py   # Lógica do nível (física, colisões, HUD)
    ├── Menu.py    # Tela de menu animada
    ├── Score.py   # Placar (SQLite)
    ├── Pigeon.py  # Sprite do pombo (voo assíncrono)
    ├── Ball.py    # Sprite da bola com trilha
    └── Const.py   # Constantes globais
```
## Executável
 
O arquivo `PigeonHunt.exe` gerado pelo PyInstaller está dentro da pasta `dist/`.
 
```
pigeon_game/
└── dist/
    └── PigeonHunt.exe
```
 
Para rodar basta dar dois cliques no `PigeonHunt.exe` — não precisa instalar Python ou nenhuma dependência.