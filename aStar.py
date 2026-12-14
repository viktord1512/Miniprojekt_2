import random
from queue import PriorityQueue
import pygame
from perlin_noise import PerlinNoise

# terræn med en klasse og fire konstanter
class Terrain:
    def __init__(self, name, cost, color):
        self.name = name
        self.cost = cost
        self.color = color

GRASS = Terrain("Grass", 1, (86, 170, 80))
WATER = Terrain("Water", 2, (60, 120, 200))
MOUNTAIN = Terrain("Mountain", 3, (130, 130, 130))
LAVA = Terrain("Lava", None, (220, 60, 30))
# gemmes som en konstant fordi det bruges mange steder


# konfiguration
WIDTH, HEIGHT = 50, 50
CELL = 10
PATH_COLOR = (160, 40, 200)

start = (0, 0)
goal = (WIDTH - 1, HEIGHT - 1)

# Generer kort med Perlin-støj
def terrain(value):
    if value < 0.0:
        return WATER
    elif value < 0.2:
        return GRASS
    elif value < 0.27:
        return MOUNTAIN
    else:
        return LAVA

seed = random.randint(1, 100000)
print("Seed:", seed)
noise = PerlinNoise(octaves=10, seed=seed)

grid = []
for y in range(HEIGHT):
    row = []
    for x in range(WIDTH):
        row.append(terrain(noise([x / WIDTH, y / HEIGHT])))
        # Støjen får x og y som tal mellem 0 og 1 og returnerer en værdi, der typisk ligger mellem -0,5 og 0,5
    grid.append(row)
    # Tilføj rækken til gitteret

# A* og hjælpefunktioner
def neighbors(position):
    x, y = position
    results = []
    for nx, ny in [(x-1, y), (x+1, y), (x, y-1), (x, y+1)]:
        # Naboen skal være inden for gitterets grænser

        if 0 <= nx < WIDTH and 0 <= ny < HEIGHT:
        # tjekker om naboen er inden for gitteret
            results.append((nx, ny))
            # tilføjer naboen til resultaterne
    return results

# Heuristik for A* (Manhattan distance)
def heuristic(a, b):
    x1, y1 = a
    x2, y2 = b
    return abs(x1 - x2) + abs(y1 - y2)


# A* algoritmen
def a_star(start, goal):
    frontier = PriorityQueue()
    frontier.put((0, start))
    came_from = {start: None}
    cost_so_far = {start: 0}

    while not frontier.empty():
    # while not gør at løkken kører så længe priotetskøen ikke er tom
        _, current = frontier.get()
        # henter det felt med lavest prioritet fra køen
        # _ er prioteten men den bruges ikke her så den ignoreres med _
        if current == goal:
            break

        for next in neighbors(current):
        # next repræsenterer en nabo til current
            movement_cost = grid[next[1]][next[0]].cost
            if movement_cost is None:
                continue

            new_cost = cost_so_far[current] + movement_cost
             # beregner den nye pris for at nå naboen next
            '''cost_so_far[current] er prisen indtil nu, 
            grid[next[1]][next[0]].cost er prisen for at gå ind på naboens felt'''

            if next not in cost_so_far or new_cost < cost_so_far[next]:
            # hvis naboen ikke er i cost_so_far eller vi har fundet en billigere vej til naboen, opdateres cost_so_far og came_from
                cost_so_far[next] = new_cost
                came_from[next] = current
                
                frontier.put((new_cost + heuristic(goal, next), next))
                # tilføjer naboen til priotetskøen med den beregnede prioritet

    return came_from, cost_so_far
    # retunere came_from og cost_so_far så den kan bruges til at rekonstruere stien

# Funktion til at rekonstruere stien fra came_from
def reconstruct_path(came_from, start, goal):
    if goal not in came_from:
        return None

    path = [goal]
    while path[-1] != start:
        path.append(came_from[path[-1]])
    path.reverse()
    return path

# kører algoritmen
came_from, cost_so_far = a_star(start, goal)
path = reconstruct_path(came_from, start, goal)

if path is None:
    print("Ingen sti fundet")
else:
    print("Sti fundet, skridt:", len(path) - 1, "samlet omkostning:", cost_so_far[goal])


# Tegner med pygame
pygame.init()
screen = pygame.display.set_mode((WIDTH * CELL, HEIGHT * CELL))
pygame.display.set_caption("A* Pathfinding")

# funktion til at tegne hele gridet og stien
def draw_cell(pos, color):
    pygame.draw.rect(screen, color, (pos[0] * CELL, pos[1] * CELL, CELL, CELL))
    # Tegner et enkelt felt på skærmen med den angivne farve

# funktion til at tegne hele gridet og stien
def draw_cell(pos, color):
    pygame.draw.rect(screen, color, (pos[0] * CELL, pos[1] * CELL, CELL, CELL))
    # Tegner hvert felt i gridet med dets farve

for y in range(HEIGHT):
# Tegner hele gridet ved at iterere over alle felter
    for x in range(WIDTH):
        draw_cell((x, y), grid[y][x].color)

for position in path or []:
        draw_cell(position, PATH_COLOR)

draw_cell(start, (0, 0, 0))
draw_cell(goal, (0, 0, 0))
pygame.display.flip()

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
pygame.quit()