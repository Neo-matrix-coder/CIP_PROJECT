import random
import os

# ── constants ──────────────────────────────────────────────
WIDTH  = 20
HEIGHT = 12
SCORES_FILE = "scores.txt"

FLOOR  = '.'
WALL   = '#'
PLAYER = '@'
GOBLIN = 'G'
TROLL  = 'T'
GOLD   = '$'
POTION = '!'
STAIRS = '>'

# ── map generation ─────────────────────────────────────────
def make_map():
    grid = [[WALL] * WIDTH for _ in range(HEIGHT)]
    rooms = []
    for _ in range(6):
        w = random.randint(3, 6)
        h = random.randint(3, 5)
        x = random.randint(1, WIDTH  - w - 1)
        y = random.randint(1, HEIGHT - h - 1)
        for ry in range(y, y + h):
            for rx in range(x, x + w):
                grid[ry][rx] = FLOOR
        rooms.append((x + w // 2, y + h // 2))
    for i in range(len(rooms) - 1):
        x1, y1 = rooms[i]
        x2, y2 = rooms[i + 1]
        cx, cy = x1, y1
        while cx != x2:
            grid[cy][cx] = FLOOR
            cx += 1 if cx < x2 else -1
        while cy != y2:
            grid[cy][cx] = FLOOR
            cy += 1 if cy < y2 else -1
    return grid, rooms

def place_entity(grid, rooms, symbol, count):
    placed = []
    attempts = 0
    while len(placed) < count and attempts < 200:
        attempts += 1
        rx, ry = random.choice(rooms)
        ox = rx + random.randint(-2, 2)
        oy = ry + random.randint(-2, 2)
        if 0 <= oy < HEIGHT and 0 <= ox < WIDTH and grid[oy][ox] == FLOOR:
            grid[oy][ox] = symbol
            placed.append((ox, oy))
    return placed

def build_level(floor_num):
    grid, rooms = make_map()
    sx, sy = rooms[0]
    grid[sy][sx] = PLAYER
    ex, ey = rooms[-1]
    grid[ey][ex] = STAIRS
    goblin_count = 2 + floor_num
    troll_count  = floor_num // 2
    place_entity(grid, rooms[1:], GOBLIN, goblin_count)
    place_entity(grid, rooms[1:], TROLL,  troll_count)
    place_entity(grid, rooms[1:], GOLD,   random.randint(2, 4))
    place_entity(grid, rooms[1:], POTION, random.randint(1, 2))
    return grid, sx, sy

# ── display ────────────────────────────────────────────────
def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def hp_bar(hp, max_hp, width=10):
    filled = round(hp / max_hp * width)
    return '█' * filled + '░' * (width - filled)

def print_map(grid, player, floor_num, messages):
    clear()
    print(f"  ⚔   ASCII DUNGEON CRAWLER   ⚔")
    print(f"  Floor {floor_num}  |  HP: {hp_bar(player['hp'], player['max_hp'])} {player['hp']}/{player['max_hp']}  |  Gold: {player['gold']}")
    print()
    border = '─' * (WIDTH + 2)
    print(f"  ┌{border}┐")
    for row in grid:
        print("  │ " + ''.join(row) + " │")
    print(f"  └{border}┘")
    print()
    print("  Legend:  @ you   G goblin   T troll   $ gold   ! potion   > stairs")
    print("  Move:    w a s d              q quit")
    print()
    for m in messages[-4:]:
        print(f"  > {m}")
    print()

# ── combat ─────────────────────────────────────────────────
def fight(player, enemy_name, enemy_hp, enemy_atk, messages):
    while enemy_hp > 0 and player['hp'] > 0:
        dmg_to_enemy = random.randint(player['attack'] - 1, player['attack'] + 2)
        enemy_hp -= dmg_to_enemy
        messages.append(f"You hit {enemy_name} for {dmg_to_enemy} dmg! (enemy HP: {max(0, enemy_hp)})")
        if enemy_hp <= 0:
            messages.append(f"You defeated the {enemy_name}!")
            gold = random.randint(2, 6)
            player['gold'] += gold
            messages.append(f"You found {gold} gold!")
            return True
        dmg_to_player = random.randint(enemy_atk - 1, enemy_atk + 1)
        player['hp'] -= dmg_to_player
        messages.append(f"{enemy_name} strikes back for {dmg_to_player}! (your HP: {player['hp']})")
        if player['hp'] <= 0:
            return False
    return True

# ── high scores ─────────────────────────────────────────────
def load_scores():
    scores = []
    try:
        with open(SCORES_FILE, 'r') as f:
            for line in f:
                parts = line.strip().split(':')
                if len(parts) == 2:
                    scores.append((parts[0].strip(), int(parts[1].strip())))
    except FileNotFoundError:
        pass
    return sorted(scores, key=lambda x: x[1], reverse=True)

def save_score(name, score):
    scores = load_scores()
    scores.append((name, score))
    scores = sorted(scores, key=lambda x: x[1], reverse=True)[:10]
    with open(SCORES_FILE, 'w') as f:
        for n, s in scores:
            f.write(f"{n}: {s}\n")

def show_scores():
    scores = load_scores()
    print("\n  ── HIGH SCORES ──")
    if not scores:
        print("  No scores yet.")
    for i, (name, score) in enumerate(scores[:10], 1):
        print(f"  {i:2}. {name:<15} {score}")
    print()

# ── main game ──────────────────────────────────────────────
def main():
    clear()
    print("\n  ╔══════════════════════════════╗")
    print("  ║    ASCII DUNGEON CRAWLER     ║")
    print("  ╚══════════════════════════════╝\n")
    print("  Descend as deep as you can.")
    print("  Fight monsters. Grab gold. Survive.\n")
    show_scores()
    name = input("  Enter your name: ").strip() or "Hero"

    player = {
        'name':    name,
        'hp':      20,
        'max_hp':  20,
        'attack':  5,
        'gold':    0,
        'floor':   1,
    }

    floor_num = 1
    grid, px, py = build_level(floor_num)
    messages = [f"Welcome, {name}. The dungeon awaits..."]

    DIRS = {'w': (0,-1), 's': (0,1), 'a': (-1,0), 'd': (1,0)}

    while True:
        print_map(grid, player, floor_num, messages)

        cmd = input("  Command: ").strip().lower()

        if cmd == 'q':
            messages.append("You fled the dungeon.")
            break

        if cmd not in DIRS:
            messages.append("Unknown command. Use w a s d to move, q to quit.")
            continue

        dx, dy = DIRS[cmd]
        nx, ny = px + dx, py + dy

        if nx < 0 or nx >= WIDTH or ny < 0 or ny >= HEIGHT:
            messages.append("There's a wall there.")
            continue

        cell = grid[ny][nx]

        if cell == WALL:
            messages.append("Blocked by a wall.")

        elif cell == GOBLIN:
            alive = fight(player, "Goblin", random.randint(5, 8) + floor_num, 2 + floor_num // 2, messages)
            if alive:
                grid[ny][nx] = FLOOR
            else:
                break

        elif cell == TROLL:
            alive = fight(player, "Troll", random.randint(12, 18) + floor_num * 2, 4 + floor_num, messages)
            if alive:
                grid[ny][nx] = FLOOR
            else:
                break

        elif cell == GOLD:
            bonus = random.randint(5, 15)
            player['gold'] += bonus
            messages.append(f"You pick up {bonus} gold! Total: {player['gold']}")
            grid[ny][nx] = FLOOR
            grid[py][px] = FLOOR
            px, py = nx, ny
            grid[py][px] = PLAYER

        elif cell == POTION:
            heal = random.randint(6, 10)
            player['hp'] = min(player['max_hp'], player['hp'] + heal)
            messages.append(f"You drink a potion and heal {heal} HP! HP: {player['hp']}/{player['max_hp']}")
            grid[ny][nx] = FLOOR
            grid[py][px] = FLOOR
            px, py = nx, ny
            grid[py][px] = PLAYER

        elif cell == STAIRS:
            floor_num += 1
            player['max_hp'] += 2
            player['hp'] = min(player['max_hp'], player['hp'] + 5)
            player['attack'] += 1
            messages = [f"Floor {floor_num}! You feel stronger. (+2 max HP, +1 attack)"]
            grid, px, py = build_level(floor_num)

        elif cell == FLOOR:
            grid[py][px] = FLOOR
            px, py = nx, ny
            grid[py][px] = PLAYER

        if player['hp'] <= 0:
            break

    # ── game over ──
    print_map(grid, player, floor_num, messages)
    score = player['gold'] * 10 + (floor_num - 1) * 50
    print(f"\n  ── GAME OVER ──")
    print(f"  {player['name']} reached floor {floor_num} with {player['gold']} gold.")
    print(f"  Final score: {score}\n")
    save_score(player['name'], score)
    show_scores()
    input("  Press Enter to exit.")

if __name__ == '__main__':
    main()