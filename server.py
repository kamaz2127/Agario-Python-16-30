from socket import socket, AF_INET, SOCK_STREAM
from threading import Thread
import time

sock = socket(AF_INET, SOCK_STREAM)
sock.bind(('0.0.0.0', 8081))
sock.listen(5)
sock.setblocking(False)

players = {}
id_counter = 0

def handle_data():
    global id_counter
    while True:
        time.sleep(0.01)
        player_data = {}
        to_remove = []

        # Отримання даних
        for conn in list(players):
            try:
                data = conn.recv(2048).decode().strip()
                commands = data.split('*') # Розбиваємо по зірочці
                
                for cmd in commands:
                    if not cmd: continue
                    if ',' in cmd:
                        parts = cmd.split(',')
                        if len(parts) == 5: # id, x, y, r, name
                            pid, x, y, r = map(int, parts[:4])
                            name = parts[4]
                            
                            players[conn]['x'] = x
                            players[conn]['y'] = y
                            players[conn]['r'] = r
                            players[conn]['name'] = name
                            player_data[conn] = players[conn]
            except:
                continue

        # Логіка поїдання
        eliminated = []
        for conn1 in player_data:
            if conn1 in eliminated: continue
            p1 = player_data[conn1]
            for conn2 in player_data:
                if conn1 == conn2 or conn2 in eliminated: continue
                p2 = player_data[conn2]
                
                dx = p1['x'] - p2['x']
                dy = p1['y'] - p2['y']
                dist = (dx**2 + dy**2)**0.5
                
                if dist < p1['r'] and p1['r'] > p2['r'] * 1.1:
                    p1['r'] += int(p2['r'] * 0.5)
                    players[conn1]['r'] = p1['r']
                    eliminated.append(conn2)

        # Відправка
        for conn in list(players.keys()):
            if conn in eliminated:
                try:
                    conn.send("LOSE*".encode())
                except: pass
                to_remove.append(conn)
                continue

            try:
                visible = []
                for c, p in players.items():
                    if c != conn and c not in eliminated:
                        visible.append(f"{p['id']},{p['x']},{p['y']},{p['r']},{p['name']}")
                
                msg = '|'.join(visible) + "*" # Додаємо зірочку
                conn.send(msg.encode())
            except:
                to_remove.append(conn)

        for conn in to_remove:
            if conn in players: players.pop(conn)

Thread(target=handle_data, daemon=True).start()
print("SERVER running on port 8081...")

while True:
    try:
        conn, addr = sock.accept()
        conn.setblocking(False)
        id_counter += 1
        players[conn] = {'id': id_counter, 'x': 0, 'y': 0, 'r': 20, 'name': 'Player'}
        # Старт теж із зірочкою
        conn.send(f"{id_counter},0,0,20*".encode())
        print(f"Connected: {addr}")
    except:
        pass