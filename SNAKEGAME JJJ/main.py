import pygame, sys, random
from pygame.math import Vector2

# Inicialización
pygame.init()

# Fuentes
title_font = pygame.font.Font(None, 60)
score_font = pygame.font.Font(None, 40)

# Tamaño del tablero
cell_size = 30
number_of_cells = 25
OFFSET = 75

# Colores
BG_COLOR = (30, 30, 30)  # Fondo oscuro

# Pantalla
screen = pygame.display.set_mode((2 * OFFSET + cell_size * number_of_cells,
                                   2 * OFFSET + cell_size * number_of_cells))
pygame.display.set_caption("Retro Snake")
clock = pygame.time.Clock()

# Cargar imagen de comida
food_surface = pygame.image.load("Graphics/food.png")

# Evento para mover la serpiente
SNAKE_UPDATE = pygame.USEREVENT
pygame.time.set_timer(SNAKE_UPDATE, 150)

# ======================
# Clases del juego
# ======================

class Food:
    def __init__(self, snake_body):
        self.position = self.generate_random_pos(snake_body)

    def draw(self):
        food_rect = pygame.Rect(
            OFFSET + self.position.x * cell_size,
            OFFSET + self.position.y * cell_size,
            cell_size, cell_size
        )
        screen.blit(food_surface, food_rect)

    def generate_random_cell(self):
        x = random.randint(0, number_of_cells - 1)
        y = random.randint(0, number_of_cells - 1)
        return Vector2(x, y)

    def generate_random_pos(self, snake_body):
        position = self.generate_random_cell()
        while position in snake_body:
            position = self.generate_random_cell()
        return position


class Snake:
    def __init__(self):
        self.body = [Vector2(6, 9), Vector2(5, 9), Vector2(4, 9)]
        self.direction = Vector2(1, 0)
        self.next_direction = Vector2(1, 0)
        self.add_segment = False
        self.color = self.random_color()
        self.eat_sound = pygame.mixer.Sound("Snake-Game-Sounds-main/eat.mp3")
        self.wall_sound = pygame.mixer.Sound("Snake-Game-Sounds-main/wall.mp3")

    def draw(self):
        for segment in self.body:
            segment_rect = (
                OFFSET + segment.x * cell_size,
                OFFSET + segment.y * cell_size,
                cell_size, cell_size
            )
            pygame.draw.rect(screen, self.color, segment_rect, 0, 7)

    def update(self):
        self.direction = self.next_direction
        self.body.insert(0, self.body[0] + self.direction)
        if not self.add_segment:
            self.body.pop()
        else:
            self.add_segment = False

        self.color = self.random_color()  # Cambiar color cada vez que se mueve

    def reset(self):
        self.body = [Vector2(6, 9), Vector2(5, 9), Vector2(4, 9)]
        self.direction = Vector2(1, 0)
        self.color = self.random_color()

    def random_color(self):
        return (
            random.randint(50, 255),
            random.randint(50, 255),
            random.randint(50, 255)
        )


class Game:
    def __init__(self):
        self.snake = Snake()
        self.food = Food(self.snake.body)
        self.state = "RUNNING"
        self.score = 0

    def draw(self):
        self.snake.draw()
        self.food.draw()

    def update(self):
        if self.state == "RUNNING":
            self.snake.update()
            self.check_collision_with_food()
            self.check_collision_with_edges()
            self.check_tail_collision()

    def check_collision_with_food(self):
        if self.snake.body[0] == self.food.position:
            self.food.position = self.food.generate_random_pos(self.snake.body)
            self.snake.add_segment = True
            self.score += 1
            self.snake.eat_sound.play()

    def check_collision_with_edges(self):
        head = self.snake.body[0]
        if head.x < 0 or head.x >= number_of_cells or head.y < 0 or head.y >= number_of_cells:
            self.game_over()

    def check_tail_collision(self):
        if self.snake.body[0] in self.snake.body[1:]:
            self.game_over()

    def game_over(self):
        self.snake.reset()
        self.score = 0
        self.food.position = self.food.generate_random_pos(self.snake.body)
        self.state = "STOPPED"
        self.snake.wall_sound.play()

# ======================
# Bucle principal
# ======================

game = Game()

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == SNAKE_UPDATE:
            game.update()

        if event.type == pygame.KEYDOWN:
            if game.state == "STOPPED":
                game.state = "RUNNING"

            if event.key == pygame.K_UP and game.snake.direction != Vector2(0, 1):
                game.snake.next_direction = Vector2(0, -1)
            if event.key == pygame.K_DOWN and game.snake.direction != Vector2(0, -1):
                game.snake.next_direction = Vector2(0, 1)
            if event.key == pygame.K_RIGHT and game.snake.direction != Vector2(-1, 0):
                game.snake.next_direction = Vector2(1, 0)
            if event.key == pygame.K_LEFT and game.snake.direction != Vector2(1, 0):
                game.snake.next_direction = Vector2(-1, 0)

    # Fondo
    screen.fill(BG_COLOR)

    # Borde del área de juego
    pygame.draw.rect(
        screen, game.snake.color,
        (OFFSET - 5, OFFSET - 5, cell_size * number_of_cells + 10, cell_size * number_of_cells + 10),
        5
    )

    # Dibujar juego
    game.draw()

    # Título y puntuación
    title_surface = title_font.render("Retro Snake", True, game.snake.color)
    score_surface = score_font.render(str(game.score), True, game.snake.color)

    screen.blit(title_surface, (OFFSET - 5, 20))
    screen.blit(score_surface, (OFFSET + cell_size * number_of_cells + 10, OFFSET - 5))

    # Actualizar pantalla
    pygame.display.update()
    clock.tick(60)
