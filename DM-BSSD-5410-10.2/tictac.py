import random

import pygame as pg
import sys
import time
from pygame.locals import *

# ---------------------- Global Variables ----------------------
XO = 'x'

#initial values of Alpha and Beta
MAX, MIN = 1000, -1000

winner = None
draw = None

width = 400
height = 400

white = (255, 255, 255)
line_color = (0, 0, 0)

board = [[None]*3 for _ in range(3)]

fps = 30
CLOCK = None
screen = None

initiating_window = None
x_img = None
o_img = None

# missing global counters
ran = 0
mmx = 0
draws = 0

# ---------------------- Small helpers (organization) ----------------------
def valid_moves():
    """Return list of (row, col) in 1..3 that are empty."""
    return [(r, c) for r in range(1, 4) for c in range(1, 4) if board[r-1][c-1] is None]

def games_played():
    """Use existing counters; no new global needed."""
    return ran + mmx + draws

def print_results_and_exit():
    print("Results after {} games -> Draws: {}, Minimax: {}, Random: {}".format(
        games_played(), draws, mmx, ran))
    pg.quit()
    sys.exit()

# ---------------------- Game Functions ----------------------
def random_move():
    moves = valid_moves()
    if not moves:
        return
    row, col = random.choice(moves)  # choose only from valid cells
    global XO
    drawXO(row, col)
    check_win()

def init_pygame():
    global CLOCK, screen, initiating_window, x_img, o_img
    pg.init()
    CLOCK = pg.time.Clock()
    screen = pg.display.set_mode((width, height + 100))
    pg.display.set_caption("My Tic Tac Toe")

    initiating_window = pg.image.load("modified_cover.png")
    x_img = pg.image.load("X_modified.png")
    o_img = pg.image.load("o_modified.png")

    initiating_window = pg.transform.scale(initiating_window, (width, height + 100))
    x_img = pg.transform.scale(x_img, (80, 80))
    o_img = pg.transform.scale(o_img, (80, 80))  # ← corrected

def game_initiating_window():
    screen.blit(initiating_window, (0, 0))
    pg.display.update()
    time.sleep(0.1)
    pg.event.clear()
    screen.fill(white)

    pg.draw.line(screen, line_color, (width / 3, 0), (width / 3, height), 7)
    pg.draw.line(screen, line_color, (width / 3 * 2, 0), (width / 3 * 2, height), 7)

    pg.draw.line(screen, line_color, (0, height / 3), (width, height / 3), 7)
    pg.draw.line(screen, line_color, (0, height / 3 * 2), (width, height / 3 * 2), 7)

    draw_status()

def draw_status():
    global draw, ran, mmx, draws
    if winner is None:
        message = XO.upper() + "'s Turn"
    else:
        if winner == 'x':
            ran += 1
        else:
            mmx += 1
        message = winner.upper() + " won !"

    if draw:
        draws += 1
        message = "Game Draw !"

    font = pg.font.Font(None, 30)
    text = font.render(message, 1, (255, 255, 255))
    screen.fill((0, 0, 0), (0, height, width, 100))
    text_rect = text.get_rect(center=(width / 2, height + 50))
    screen.blit(text, text_rect)
    pg.display.update()

def check_win(ret_val=False):
    global board, winner, draw

    if all(all(cell is not None for cell in row) for row in board) and winner is None:
        draw = True

    if ret_val:
        if draw:
            temp = draw
            draw = None
            return temp
        return False

    for row in range(3):
        if board[row][0] == board[row][1] == board[row][2] and board[row][0] is not None:
            winner = board[row][0]
            pg.draw.line(screen, (250, 0, 0), (0, (row+0.5)*height/3), (width, (row+0.5)*height/3), 4)
            break

    for col in range(3):
        if board[0][col] == board[1][col] == board[2][col] and board[0][col] is not None:
            winner = board[0][col]
            pg.draw.line(screen, (250, 0, 0), ((col+0.5)*width/3, 0), ((col+0.5)*width/3, height), 4)
            break

    if board[0][0] == board[1][1] == board[2][2] and board[0][0] is not None:
        winner = board[0][0]
        pg.draw.line(screen, (250, 70, 70), (50, 50), (350, 350), 4)

    if board[0][2] == board[1][1] == board[2][0] and board[0][2] is not None:
        winner = board[0][2]
        pg.draw.line(screen, (250, 70, 70), (350, 50), (50, 350), 4)

    draw_status()

def drawXO(row, col):
    global board, XO
    posx = (row - 1) * width / 3 + 30
    posy = (col - 1) * height / 3 + 30
    board[row - 1][col - 1] = XO

    if XO == 'x':
        screen.blit(x_img, (posy, posx))
        XO = 'o'
    else:
        screen.blit(o_img, (posy, posx))
        XO = 'x'
    pg.display.update()

def user_click():
    x, y = pg.mouse.get_pos()
    row = col = None
    if x < width/3: col = 1
    elif x < width/3*2: col = 2
    elif x < width: col = 3

    if y < height/3: row = 1
    elif y < height/3*2: row = 2
    elif y < height: row = 3

    if row and col and board[row-1][col-1] is None:
        drawXO(row, col)
        check_win()
        if not check_win(True):
            computer_move()

def evaluate(b):
    player = 'o'
    opponent = 'x'
    for row in range(3):
        if b[row][0] == b[row][1] == b[row][2]:
            if b[row][0] == player: return +10
            elif b[row][0] == opponent: return -10
    for col in range(3):
        if b[0][col] == b[1][col] == b[2][col]:
            if b[0][col] == player: return +10
            elif b[0][col] == opponent: return -10
    if b[0][0] == b[1][1] == b[2][2]:
        if b[0][0] == player: return +10
        elif b[0][0] == opponent: return -10
    if b[0][2] == b[1][1] == b[2][0]:
        if b[0][2] == player: return +10
        elif b[0][2] == opponent: return -10
    return 0

def isMovesLeft(b):
    for row in b:
        for cell in row:
            if cell is None:
                return True
    return False

mmtimes = 0

def minimax(board, depth, is_max, alpha, beta):
    global mmtimes
    mmtimes += 1
    score = evaluate(board)

    if abs(score) == 10:
        return score

    if check_win(True):
        return 0

    if is_max:
        best = MIN
        for row in range(1, 4):
            for col in range(1, 4):
                if board[row-1][col-1] is None:
                    board[row-1][col-1] = 'o'
                    val = minimax(board, depth+1, False, alpha, beta)
                    board[row-1][col-1] = None
                    best = max(best, val)
                    alpha = max(alpha, best)
                    if beta <= alpha:
                        return best
        return best

    else:
        best = MAX
        for row in range(1, 4):
            for col in range(1, 4):
                if board[row-1][col-1] is None:
                    board[row-1][col-1] = 'x'
                    val = minimax(board, depth+1, True, alpha, beta)
                    board[row-1][col-1] = None
                    best = min(best, val)
                    beta = min(beta, best)
                    if beta <= alpha:
                        return best
        return best

def computer_move():
    best_val = MIN
    best_move = (-1,-1)
    for row in range(1,4):
        for col in range(1,4):
            if board[row-1][col-1] is None:
                board[row-1][col-1] = 'o'
                move_val = minimax(board,0,False,MIN,MAX)
                board[row-1][col-1] = None
                if move_val > best_val:
                    best_val = move_val
                    best_move = (row,col)
    drawXO(best_move[0], best_move[1])
    check_win()

    global mmtimes
    print(mmtimes)
    mmtimes = 0

def reset_game():
    global board, winner, draw, XO
    time.sleep(1)
    XO = 'x'
    draw = False
    winner = None
    board = [[None]*3 for _ in range(3)]
    game_initiating_window()

def run_game():
    init_pygame()
    game_initiating_window()
    while True:
        # Quit on window close or any click (print results)
        for event in pg.event.get():
            if event.type == QUIT:
                print_results_and_exit()
            elif event.type == MOUSEBUTTONUP:
                print_results_and_exit()

        time.sleep(0.2)

        # autoplay: Random vs AI
        if not (winner or draw):
            random_move()

        if (winner or draw):
            # check 200-games condition before starting next round
            if games_played() >= 200:
                print_results_and_exit()
            reset_game()
        else:
            computer_move()
            if (winner or draw):
                if games_played() >= 200:
                    print_results_and_exit()
                reset_game()

        pg.display.update()
        CLOCK.tick(fps)


