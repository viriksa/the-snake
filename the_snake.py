import random

import pygame

SCREEN_WIDTH = 640
SCREEN_HEIGHT = 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
SPEED = 20

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()

ALL_CELLS = {
    (x * GRID_SIZE, y * GRID_SIZE)
    for x in range(GRID_WIDTH)
    for y in range(GRID_HEIGHT)
}

DIRECTIONS = {
    (pygame.K_UP, RIGHT): UP,
    (pygame.K_UP, LEFT): UP,
    (pygame.K_DOWN, RIGHT): DOWN,
    (pygame.K_DOWN, LEFT): DOWN,
    (pygame.K_LEFT, DOWN): LEFT,
    (pygame.K_LEFT, UP): LEFT,
    (pygame.K_RIGHT, DOWN): RIGHT,
    (pygame.K_RIGHT, UP): RIGHT,
}


class GameObject:
    """Base class for objects drawn on the game board."""

    def __init__(self):
        self.position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.body_color = None

    def draw_cell(self, position, color):
        """Draw one colored, outlined grid cell."""
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

    def draw(self):
        """Draw the game object."""
        return None


class Apple(GameObject):
    """An apple that appears in a free cell on the board."""

    def __init__(self, occupied_cells=None):
        super().__init__()
        self.body_color = APPLE_COLOR
        self.randomize_position(occupied_cells)

    def randomize_position(self, occupied_cells=None):
        """Choose a board cell that is not occupied by the snake."""
        occupied_cells = set(occupied_cells or ())
        free_cells = ALL_CELLS - occupied_cells
        if free_cells:
            self.position = random.choice(tuple(free_cells))

    def draw(self):
        """Draw the apple."""
        self.draw_cell(self.position, self.body_color)


class Snake(GameObject):
    """The player controlled snake."""

    def __init__(self):
        super().__init__()
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.body_color = SNAKE_COLOR
        self.last_tail = None

    def update_direction(self):
        """Apply a queued direction change, if there is one."""
        if self.next_direction is not None:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Advance the snake by one cell, wrapping at board edges."""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction
        new_head = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)
        self.position = new_head

        if len(self.positions) > self.length:
            self.last_tail = self.positions.pop()
        else:
            self.last_tail = None

    def draw(self):
        """Draw each snake segment."""
        for position in self.positions:
            self.draw_cell(position, self.body_color)

    def get_head_position(self):
        """Return the position of the snake's head."""
        return self.positions[0]

    def reset(self):
        """Return the snake to its starting state."""
        self.position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.positions = [self.position]
        self.length = 1
        self.direction = RIGHT
        self.next_direction = None
        self.last_tail = None


def handle_keys(snake):
    """Read window events and queue a valid change of direction."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                raise SystemExit
            new_direction = DIRECTIONS.get((event.key, snake.direction))
            if new_direction is not None:
                snake.next_direction = new_direction


def main():
    """Run the Snake game loop."""
    global screen

    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption('Изгиб Питона')

    snake = Snake()
    apple = Apple(snake.positions)
    record = snake.length

    while True:
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        if snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            apple.randomize_position(snake.positions)
        elif snake.get_head_position() == apple.position:
            snake.length += 1
            if snake.length > record:
                record = snake.length
                pygame.display.set_caption(
                    f'Изгиб Питона | Рекорд: {record}'
                )
            apple.randomize_position(snake.positions)

        screen.fill(BOARD_BACKGROUND_COLOR)
        apple.draw()
        snake.draw()
        pygame.display.update()
        clock.tick(SPEED)


if __name__ == '__main__':
    main()
