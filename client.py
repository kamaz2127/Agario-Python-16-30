from math import hypot
from socket import socket, AF_INET, SOCK_STREAM
from pygame import *
from threading import Thread
from random import randint
import sys

# Підключення меню
from menu import ConnectWindow 

win = ConnectWindow()
win.mainloop()

if not win.connected:
    sys.exit()

MY_NAME = win.name
HOST_IP = win.host
HOST_PORT = win.port

# Виправлене підключення, тепер тут зірочки (так треба, ми з вами на уроці розглянемо)
try:
    sock = socket(AF_INET, SOCK_STREAM)
    sock.connect((HOST_IP, HOST_PORT))
    
    # Чекаємо на повний пакет із зірочкою
    data_buffer = ""
    while "*" not in data_buffer:
        data_buffer += sock.recv(64).decode()
    
    start_msg = data_buffer.split('*')[0]
    my_data = list(map(int, start_msg.split(',')))
    
    my_id = my_data[0]
    my_player = my_data[1:] # x, y, r
    sock.setblocking(False)
except Exception as e:
    print(f"Не вдалося підключитися: {e}")
    sys.exit()

# Ініціалізація
init()
WIN_WIDTH = 800
WIN_HEIGHT = 600
CENTER_X = WIN_WIDTH // 2
CENTER_Y = WIN_HEIGHT // 2

window = display.set_mode((WIN_WIDTH, WIN_HEIGHT), RESIZABLE)
display.set_caption(f"Agario - {MY_NAME}")
clock = time.Clock()

f = font.Font(None, 50)
name_font = font.Font(None, 24)

all_players = []
running = True
lose = False

# Функція отримання даних
def receive_data():
    global all_players, running, lose
    buffer = ""
    while running:
        try:
            chunk = sock.recv(4096).decode()
            buffer += chunk
            
            if '*' in buffer:
                packets = buffer.split('*')
                buffer = packets[-1] # Залишок лишаємо на потім
                packets = packets[:-1]

                for packet in packets:
                    if packet == "LOSE":
                        lose = True
                    elif packet:
                        parts = packet.split('|')
                        new_players = []
                        for p in parts:
                            items = p.split(',')
                            if len(items) == 5: # Перевіряємо чи є нік(бачите тут 5 аргументів тепер)
                                new_players.append([
                                    int(items[0]), int(items[1]), 
                                    int(items[2]), int(items[3]), 
                                    items[4] # нік
                                ])
                        all_players = new_players
        except:
            pass

Thread(target=receive_data, daemon=True).start()

# їжа
class Eat:
    def __init__(self, x, y, r, c):
        self.x = x
        self.y = y
        self.radius = r
        self.color = c

    def check_collision(self, player_x, player_y, player_r):
        dx = self.x - player_x
        dy = self.y - player_y
        return hypot(dx, dy) <= self.radius + player_r

eats = [Eat(randint(-2000, 2000), randint(-2000, 2000), 10,
            (randint(0, 255), randint(0, 255), randint(0, 255)))
        for _ in range(300)]

# головний цикл
while running:
    for e in event.get():
        if e.type == QUIT:
            running = False
        elif e.type == VIDEORESIZE:
            WIN_WIDTH = e.w
            WIN_HEIGHT = e.h
            CENTER_X = WIN_WIDTH // 2
            CENTER_Y = WIN_HEIGHT // 2
            window = display.set_mode((WIN_WIDTH, WIN_HEIGHT), RESIZABLE)

    window.fill((255, 255, 255))
    scale = max(0.3, min(50 / my_player[2], 1.5))

    # малювання гравців
    for p in all_players:
        if p[0] == my_id: continue
        sx = int((p[1] - my_player[0]) * scale + CENTER_X)
        sy = int((p[2] - my_player[1]) * scale + CENTER_Y)
        sr = int(p[3] * scale)
        
        draw.circle(window, (255, 0, 0), (sx, sy), sr)
        
        # нік
        text = name_font.render(p[4], True, (0, 0, 0))
        text_rect = text.get_rect(center=(sx, sy - sr - 15))
        window.blit(text, text_rect)

    # малювання себе
    my_r = int(my_player[2] * scale)
    draw.circle(window, (0, 255, 0), (CENTER_X, CENTER_Y), my_r)
    
    my_text = name_font.render(MY_NAME, True, (0, 0, 0))
    my_rect = my_text.get_rect(center=(CENTER_X, CENTER_Y - my_r - 15))
    window.blit(my_text, my_rect)

    # їжа
    to_remove = []
    for eat in eats:
        if eat.check_collision(my_player[0], my_player[1], my_player[2]):
            to_remove.append(eat)
            eats.append(Eat(randint(-2000, 2000), randint(-2000, 2000), 10,
                        (randint(0, 255), randint(0, 255), randint(0, 255))))
            my_player[2] += int(eat.radius * 0.2)
        else:
            sx = int((eat.x - my_player[0]) * scale + CENTER_X)
            sy = int((eat.y - my_player[1]) * scale + CENTER_Y)
            if -50 < sx < WIN_WIDTH + 50 and -50 < sy < WIN_HEIGHT + 50:
                draw.circle(window, eat.color, (sx, sy), int(eat.radius * scale))

    for eat in to_remove:
        eats.remove(eat)

    if lose:
        t = f.render('U lose!', 1, (244, 0, 0))
        t_rect = t.get_rect(center=(CENTER_X, CENTER_Y))
        window.blit(t, t_rect)

    display.update()
    clock.tick(60)

    if not lose:
        keys = key.get_pressed()
        if keys[K_w]: my_player[1] -= 5
        if keys[K_s]: my_player[1] += 5
        if keys[K_a]: my_player[0] -= 5
        if keys[K_d]: my_player[0] += 5

        try:
            # Тут та страшна команда пакету, єдина зміна ми додали нік і зірочку
            msg = f"{my_id},{my_player[0]},{my_player[1]},{my_player[2]},{MY_NAME}*"
            sock.send(msg.encode())
        except:
            pass

quit()