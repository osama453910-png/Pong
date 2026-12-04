
import pygame
from collections import deque

pygame.init()

# Window settings
CELL = 30
COLS = 21
ROWS = 15

WIDTH = COLS * CELL
HEIGHT = ROWS * CELL + 50

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pac-Man AI")

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 30)

# Colors
BLACK = (0, 0, 0)
BLUE = (30, 60, 200)
YELLOW = (255, 220, 0)
WHITE = (255, 255, 255)
RED = (230, 40, 40)
PINK = (255, 120, 180)

# 1 = Wall, 0 = Empty, 2 = Pellet
maze = [
    "111111111111111111111",
    "100000000000000000001",
    "101110011100111001101",
    "100000010000100000001",
    "101100010110100011101",
    "100000000000000000001",
    "101101110110111011101",
    "100000000000000000001",
    "101110110001101110101",
    "100000010000100000001",
    "101100011110110011101",
    "100000000000000000001",
    "101110011001100111101",
    "100000000000000000001",
    "111111111111111111111"
]

maze = [list(map(int, row)) for row in maze]
# Put pellets in all empty cells
for y in range(ROWS):
    for x in range(COLS):
        if maze[y][x] == 0:
            maze[y][x] = 2

# Clear starting positions
maze[1][1] = 0
maze[1][19] = 0
maze[13][19] = 0

# 2. Player
player = [1, 1]
player_direction = (0, 0)

# 3. Ghosts
ghosts = [
    {"pos": [19, 1], "color": RED},
    {"pos": [19, 13], "color": PINK}
]

score = 0
game_over = False
win = False

MOVE_EVENT = pygame.USEREVENT + 1
GHOST_EVENT = pygame.USEREVENT + 2

pygame.time.set_timer(MOVE_EVENT, 130)
pygame.time.set_timer(GHOST_EVENT, 400)


# Check if a cell is valid
def is_valid(x, y):
    return (
        0 <= x < COLS
        and 0 <= y < ROWS
        and maze[y][x] != 1
    )


# 4. BFS Pathfinding
def bfs(start, goal):

    queue = deque([start])

    visited = {tuple(start)}
    parent = {}

    while queue:

        current = queue.popleft()

        if current == tuple(goal):
            break

        x, y = current

        directions = [
            (0, -1),
            (0, 1),
            (-1, 0),
            (1, 0)
        ]

        for dx, dy in directions:

            nx = x + dx
            ny = y + dy

            next_cell = (nx, ny)

            if is_valid(nx, ny) and next_cell not in visited:

                visited.add(next_cell)
                parent[next_cell] = current

                queue.append(next_cell)

    # Reconstruct path
    if tuple(goal) not in visited:
        return []

    path = []
    current = tuple(goal)

    while current != tuple(start):
        path.append(current)
        current = parent[current]

    path.reverse()

    return path


# 5. Move Player
def move_player():

    global score, win

    dx, dy = player_direction

    nx = player[0] + dx
    ny = player[1] + dy

    if is_valid(nx, ny):

        player[0] = nx
        player[1] = ny

        if maze[ny][nx] == 2:
            maze[ny][nx] = 0
            score += 10

    # Check if all pellets collected
    pellets = sum(row.count(2) for row in maze)

    if pellets == 0:
        win = True


# 6. Move Ghosts using BFS
def move_ghosts():

    for ghost in ghosts:

        path = bfs(ghost["pos"], player)

        if path:
            ghost["pos"] = list(path[0])


# 7. Draw Maze
def draw_maze():

    for y in range(ROWS):
        for x in range(COLS):

            rect = pygame.Rect(
                x * CELL,
                y * CELL,
                CELL,
                CELL
            )

            if maze[y][x] == 1:
                pygame.draw.rect(screen, BLUE, rect)

            elif maze[y][x] == 2:
                pygame.draw.circle(
                    screen,
                    WHITE,
                    rect.center,
                    4
                )


# 8. Draw Player
def draw_player():

    x = player[0] * CELL + CELL // 2
    y = player[1] * CELL + CELL // 2

    pygame.draw.circle(screen, YELLOW, (x, y), 12)


# 9. Draw Ghosts
def draw_ghosts():

    for ghost in ghosts:

        x = ghost["pos"][0] * CELL + CELL // 2
        y = ghost["pos"][1] * CELL + CELL // 2

        pygame.draw.circle(
            screen,
            ghost["color"],
            (x, y),
            12
        )


# 10. Check Collision
def check_collision():

    for ghost in ghosts:

        if ghost["pos"] == player:
            return True

    return False


# 11. Main Game Loop
running = True

while running:

    clock.tick(60)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_UP:
                player_direction = (0, -1)

            elif event.key == pygame.K_DOWN:
                player_direction = (0, 1)

            elif event.key == pygame.K_LEFT:
                player_direction = (-1, 0)

            elif event.key == pygame.K_RIGHT:
                player_direction = (1, 0)

        if not game_over and not win:

            if event.type == MOVE_EVENT:
                move_player()

            if event.type == GHOST_EVENT:
                move_ghosts()

                if check_collision():
                    game_over = True

    # Draw everything
    screen.fill(BLACK)

    draw_maze()
    draw_player()
    draw_ghosts()

    # Score
    score_text = font.render(
        f"Score: {score}",
        True,
        WHITE
    )

    screen.blit(score_text, (10, ROWS * CELL + 10))

    # Game status
    if game_over:
        message = font.render(
            "GAME OVER!",
            True,
            RED
        )
        screen.blit(message, (WIDTH // 2 - 75, ROWS * CELL + 10))

    elif win:
        message = font.render(
            "YOU WIN!",
            True,
            YELLOW
        )
        screen.blit(message, (WIDTH // 2 - 65, ROWS * CELL + 10))

    pygame.display.flip()

pygame.quit()
