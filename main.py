import turtle
import time
import random
import os

# -----------------------------
# SETTINGS
# -----------------------------
WIDTH, HEIGHT = 600, 600
STEP = 20
BORDER = 280  # playable area boundary for grid steps
DELAY_START = 0.12  # lower = faster

HIGHSCORE_FILE = "highscore.txt"


# -----------------------------
# HELPERS
# -----------------------------
def load_highscore() -> int:
    if not os.path.exists(HIGHSCORE_FILE):
        return 0
    try:
        with open(HIGHSCORE_FILE, "r", encoding="utf-8") as f:
            return int(f.read().strip() or 0)
    except Exception:
        return 0


def save_highscore(value: int) -> None:
    try:
        with open(HIGHSCORE_FILE, "w", encoding="utf-8") as f:
            f.write(str(value))
    except Exception:
        pass


def random_grid_pos() -> int:
    # Return position aligned to STEP grid within [-BORDER, BORDER]
    return random.randrange(-BORDER, BORDER + STEP, STEP)


# -----------------------------
# GAME SETUP
# -----------------------------
screen = turtle.Screen()
screen.title("Snake (Turtle)")
screen.bgcolor("black")
screen.setup(width=WIDTH, height=HEIGHT)
screen.tracer(0)  # manual refresh

# Snake head
head = turtle.Turtle()
head.speed(0)
head.shape("square")
head.color("white")
head.penup()
head.goto(0, 0)
head.direction = "stop"

# Apple
apple = turtle.Turtle()
apple.speed(0)
apple.shape("circle")
apple.color("red")
apple.penup()
apple.goto(random_grid_pos(), random_grid_pos())

# Scoreboard
score_pen = turtle.Turtle()
score_pen.speed(0)
score_pen.color("white")
score_pen.penup()
score_pen.hideturtle()
score_pen.goto(0, 260)

# Game state
body_parts = []
score = 0
high_score = load_highscore()
delay = DELAY_START
paused = False
game_over = False


def draw_score():
    score_pen.clear()
    score_pen.write(
        f"Score: {score}   High score: {high_score}   (P pause, R restart, Q quit)",
        align="center",
        font=("Arial", 14, "normal"),
    )


def set_direction(new_dir: str):
    """Prevent immediate 180° turn."""
    if paused or game_over:
        return

    opposite = {
        "up": "down",
        "down": "up",
        "left": "right",
        "right": "left",
    }
    if head.direction == "stop":
        head.direction = new_dir
        return

    if opposite.get(head.direction) != new_dir:
        head.direction = new_dir


def go_up():
    set_direction("up")


def go_down():
    set_direction("down")


def go_left():
    set_direction("left")


def go_right():
    set_direction("right")


def toggle_pause():
    global paused
    paused = not paused


def quit_game():
    screen.bye()


def restart_game():
    global score, delay, game_over, paused, high_score

    # Move head to start
    head.goto(0, 0)
    head.direction = "stop"

    # Remove body
    for part in body_parts:
        part.goto(1000, 1000)
    body_parts.clear()

    # Reset apple
    apple.goto(random_grid_pos(), random_grid_pos())

    # Reset score & speed
    score = 0
    delay = DELAY_START

    # Reset flags
    paused = False
    game_over = False

    # Reload high score from file (optional)
    high_score = load_highscore()

    draw_score()


def reset_game_with_message():
    """Called when player dies."""
    global game_over, high_score

    game_over = True

    # Update high score
    if score > high_score:
        high_score = score
        save_highscore(high_score)

    # Show brief message
    score_pen.clear()
    score_pen.write(
        f"Game Over!  Score: {score}  High: {high_score}\nPress R to restart",
        align="center",
        font=("Arial", 18, "bold"),
    )


def move():
    if head.direction == "up":
        head.sety(head.ycor() + STEP)
    elif head.direction == "down":
        head.sety(head.ycor() - STEP)
    elif head.direction == "left":
        head.setx(head.xcor() - STEP)
    elif head.direction == "right":
        head.setx(head.xcor() + STEP)


def add_body_part():
    part = turtle.Turtle()
    part.speed(0)
    part.shape("square")
    part.color("gray")
    part.penup()
    body_parts.append(part)


def check_wall_collision() -> bool:
    return (
        head.xcor() > BORDER
        or head.xcor() < -BORDER
        or head.ycor() > BORDER
        or head.ycor() < -BORDER
    )


def check_self_collision() -> bool:
    for part in body_parts:
        if part.distance(head) < 10:
            return True
    return False


# Controls
screen.listen()
screen.onkey(go_up, "Up")
screen.onkey(go_down, "Down")
screen.onkey(go_left, "Left")
screen.onkey(go_right, "Right")
screen.onkey(toggle_pause, "p")
screen.onkey(toggle_pause, "P")
screen.onkey(restart_game, "r")
screen.onkey(restart_game, "R")
screen.onkey(quit_game, "q")
screen.onkey(quit_game, "Q")

draw_score()


# -----------------------------
# MAIN LOOP
# -----------------------------
while True:
    screen.update()

    if not paused and not game_over:
        # Wall collision
        if check_wall_collision():
            reset_game_with_message()

        # Apple collision
        if head.distance(apple) < 15:
            apple.goto(random_grid_pos(), random_grid_pos())

            add_body_part()

            score += 10
            if score > high_score:
                high_score = score
                save_highscore(high_score)

            # Optional: speed up a bit as you grow
            delay = max(0.05, delay - 0.002)

            draw_score()

        # Move body (from tail to head)
        for i in range(len(body_parts) - 1, 0, -1):
            x = body_parts[i - 1].xcor()
            y = body_parts[i - 1].ycor()
            body_parts[i].goto(x, y)

        # Move first body part to head
        if body_parts:
            body_parts[0].goto(head.xcor(), head.ycor())

        move()

        # Self collision
        if check_self_collision():
            reset_game_with_message()

    time.sleep(delay)
