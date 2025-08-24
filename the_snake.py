from random import randint

import pygame

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Константа количества клеток поля:
QUANTITY_OF_CELLS = SCREEN_WIDTH * SCREEN_HEIGHT // GRID_SIZE * GRID_SIZE

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвета:
BOARD_BACKGROUND_COLOR = (0, 30, 0)  # Фон
BORDER_COLOR = (255, 255, 255)       # Граница ячейки
APPLE_COLOR = (255, 0, 0)            # Яблоко
SNAKE_COLOR = (0, 255, 0)            # Змейка

# Скорость движения змейки:
SPEED = 10

# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption('Змейка v.1.5')
clock = pygame.time.Clock()


class GameObject:
    """Родительский класс игровых объектов."""

    def __init__(self) -> None:
        """Инициализирует базовые атрибуты."""
        self.position = ((SCREEN_WIDTH // 2), (SCREEN_HEIGHT // 2))
        self.body_color = None

    def draw(self) -> None:
        """Базовая отрисовка."""
        raise NotImplementedError(
            'Метод draw() должен быть переопределен в дочернем классе'
        )

    def draw_cell(self, position):
        """Отрисовывает одну клетку объекта."""
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Класс яблока, которое съедает змейка."""

    def __init__(self, snake_positions=None):
        """Инициализирует яблоко в случайной позиции."""
        super().__init__()
        self.body_color = APPLE_COLOR
        self.randomize_position(snake_positions or [])

    def randomize_position(self, snake_positions=None):
        """Генерирует случайную позицию яблока."""
        snake_positions = snake_positions or []
        # Перебирает клетки игрового поля в поиске свободной
        for _ in range(QUANTITY_OF_CELLS):
            position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE
            )
            if position not in snake_positions:
                self.position = position
                return

    def draw(self):
        """Отрисовывает яблоко на игровой поверхности."""
        self.draw_cell(self.position)


class Snake(GameObject):
    """Класс для змейки."""

    def __init__(self):
        """Инициализирует змейку."""
        super().__init__()
        self.body_color = SNAKE_COLOR
        self.reset()

    def update_direction(self):
        """Обновляет направление движения змейки."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def draw(self):
        """Отрисовывает змейку на экране"""
        # Отрисовка головы змейки
        self.draw_cell(self.get_head_position())

        # Затираем последний сегмент (если есть)
        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

    def get_head_position(self):
        """Возвращает позицию головы змейи."""
        return self.positions[0]

    def move(self):
        """Обновляет позицию змейки (добавляет голову и удаляет хвост)."""
        head_x, head_y = self.get_head_position()
        coord_x, coord_y = self.direction

        new_head = (
            (head_x + (coord_x * GRID_SIZE)) % SCREEN_WIDTH,
            (head_y + (coord_y * GRID_SIZE)) % SCREEN_HEIGHT
        )
        self.positions.insert(0, new_head)

        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def reset(self):
        """Приводит змейку в стартовое состояние."""
        self.positions = [(
            (SCREEN_WIDTH // 2 // GRID_SIZE) * GRID_SIZE,
            (SCREEN_HEIGHT // 2 // GRID_SIZE) * GRID_SIZE
        )]
        self.length = 1
        self.direction = RIGHT
        self.next_direction = None
        self.last = None


# Функция обработки действий пользователя
def handle_keys(game_object):
    """Обрабатывает нажатие клавиш для управления змейкой."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pygame.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pygame.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pygame.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main():
    """Игровой цикл."""
    # Инициализация PyGame:
    pygame.init()
    screen.fill(BOARD_BACKGROUND_COLOR)  # Закрашивает черный экран цветом фона
    snake = Snake()
    apple = Apple(snake.positions)

    while True:

        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        # Проверка съедания яблока
        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)
        # Проверка столкновения с собой
        elif snake.get_head_position() in snake.positions[1:]:
            # Столкновение с собой
            # Закрашивание экрана от предыдущей игры и сброс змейки
            screen.fill(BOARD_BACKGROUND_COLOR)
            snake.reset()

        apple.draw()
        snake.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
