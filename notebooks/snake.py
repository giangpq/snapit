import marimo

__generated_with = "0.23.6"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _():
    import marimo as mo
    slider = mo.ui.slider(1, 10, value=5, label="Pick a number")
    UNLOCK_SCORE = 20  # set back to 20 for production
    last_score, set_last_score = mo.state(0)
    return UNLOCK_SCORE, last_score, mo, set_last_score, slider


@app.cell(hide_code=True)
def _():

    import random
    import pygame

    GRID_WIDTH = 30
    GRID_HEIGHT = 20
    CELL_SIZE = 20
    SCREEN_WIDTH = GRID_WIDTH * CELL_SIZE
    SCREEN_HEIGHT = GRID_HEIGHT * CELL_SIZE

    THEMES = {
        "Classic": {
            "bg": (18, 18, 18),
            "snake": (46, 204, 113),
            "snake_head": (60, 220, 130),
            "food": (231, 76, 60),
            "text": (236, 240, 241),
            "outline": None,
            "grid": None,
        },
        "SnapIt": {
            "bg": (245, 248, 240),
            "snake": (123, 176, 91),
            "snake_head": (139, 196, 104),
            "shell": (88, 130, 70),
            "food": (220, 48, 48),
            "food_rind": (32, 110, 52),
            "text": (52, 73, 94),
            "outline": (44, 62, 51),
            "grid": (228, 236, 220),
            "bomb": (46, 46, 52),
            "bomb_dark": (30, 30, 36),
        },
    }


    def _px(surface, color, gx, gy, scale, ox, oy):
        pygame.draw.rect(surface, color, (ox + gx * scale, oy + gy * scale, scale, scale))


    def _draw_pixel_turtle(screen, gx, gy, size_cells, theme):
        px = gx * CELL_SIZE
        py = gy * CELL_SIZE
        span = size_cells * CELL_SIZE

        sprite = pygame.Surface((16, 16), pygame.SRCALPHA)
        body = theme["snake_head"]
        shell = theme["shell"]
        outline = theme["outline"]

        pygame.draw.rect(sprite, body, (2, 2, 12, 12))
        pygame.draw.rect(sprite, outline, (2, 2, 12, 12), width=2)
        pygame.draw.rect(sprite, shell, (5, 5, 6, 6))
        pygame.draw.line(sprite, outline, (8, 5), (8, 10), 1)
        pygame.draw.line(sprite, outline, (5, 8), (10, 8), 1)
        pygame.draw.rect(sprite, body, (0, 6, 3, 4))
        pygame.draw.rect(sprite, body, (13, 6, 3, 4))
        pygame.draw.rect(sprite, body, (5, 13, 3, 3))
        pygame.draw.rect(sprite, body, (8, 13, 3, 3))
        pygame.draw.rect(sprite, body, (5, 0, 6, 3))
        pygame.draw.rect(sprite, outline, (5, 0, 6, 3), width=1)
        pygame.draw.rect(sprite, (20, 20, 20), (6, 1, 1, 1))
        pygame.draw.rect(sprite, (20, 20, 20), (9, 1, 1, 1))

        scaled = pygame.transform.scale(sprite, (span, span))
        screen.blit(scaled, (px, py))


    def _draw_pixel_watermelon(screen, x, y, theme):
        ox, oy = x + 5, y + 5
        red = theme["food"]
        rind = theme["food_rind"]
        seed = (18, 24, 20)
        white = (224, 238, 206)

        sprite = [
            "....GG....",
            "...GWWG...",
            "..GWRRWG..",
            ".GWRRRRWG.",
            "GWRRRRRRWG",
            "GWRRSRRRWG",
            ".GWRRRSWG.",
            "..GWRRWG..",
            "...GGGG...",
            "..........",
        ]

        for yy, row in enumerate(sprite):
            for xx, ch in enumerate(row):
                if ch == ".":
                    continue
                color = red
                if ch == "G":
                    color = rind
                elif ch == "W":
                    color = white
                elif ch == "S":
                    color = seed
                _px(screen, color, xx, yy, 1, ox, oy)

        patch = screen.subsurface((ox, oy, 10, 10)).copy()
        patch = pygame.transform.scale(patch, (16, 16))
        screen.blit(patch, (x + 2, y + 2))


    def _draw_pixel_bomb(screen, gx, gy, theme):
        x = gx * CELL_SIZE
        y = gy * CELL_SIZE
        ox, oy = x + 2, y + 1
        body = theme["bomb"]
        dark = theme["bomb_dark"]

        sprite = [
            ".....F....",
            "....F.....",
            "...F......",
            "...F..S...",
            "..F..SYS..",
            ".BBBBBSS..",
            "BBBBBBBB..",
            "BBBBBBBB..",
            "BBBBBBBB..",
            ".BBBBBB...",
        ]
        for yy, row in enumerate(sprite):
            for xx, ch in enumerate(row):
                if ch == ".":
                    continue
                if ch == "B":
                    c = body
                elif ch == "F":
                    c = dark
                elif ch == "Y":
                    c = (255, 211, 61)
                else:
                    c = (231, 76, 60)
                _px(screen, c, xx, yy, 1, ox, oy)

        _px(screen, (220, 220, 225), 3, 7, 1, ox, oy)
        patch = screen.subsurface((ox, oy, 10, 10)).copy()
        patch = pygame.transform.scale(patch, (16, 16))
        screen.blit(patch, (x + 2, y + 2))


    def _footprint(top_left, size_cells):
        x0, y0 = top_left
        return {(x, y) for x in range(x0, x0 + size_cells) for y in range(y0, y0 + size_cells)}


    def run_snake_game(speed: int = 10, theme_name: str = "Classic") -> int:
        theme = THEMES.get(theme_name, THEMES["Classic"])

        pygame.init()
        screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(f"Snake — {theme_name}")
        clock = pygame.time.Clock()
        font = pygame.font.SysFont("Arial", 24, bold=True)

        turtle_pos = (GRID_WIDTH // 2, GRID_HEIGHT // 2)
        turtle_size = 1
        direction = (1, 0)
        next_direction = direction

        bombs = set()
        milestones_spawned = set()

        def in_bounds(pos, size_cells):
            x, y = pos
            return 0 <= x and 0 <= y and x + size_cells <= GRID_WIDTH and y + size_cells <= GRID_HEIGHT

        def clamp_in_bounds(pos, size_cells):
            x, y = pos
            return (min(max(0, x), GRID_WIDTH - size_cells), min(max(0, y), GRID_HEIGHT - size_cells))

        def spawn_food():
            occupied = _footprint(turtle_pos, turtle_size) | bombs
            free = [(x, y) for x in range(GRID_WIDTH) for y in range(GRID_HEIGHT) if (x, y) not in occupied]
            return random.choice(free) if free else None

        def spawn_bombs(count):
            occupied = _footprint(turtle_pos, turtle_size) | bombs | ({food} if food else set())
            candidates = [(x, y) for x in range(GRID_WIDTH) for y in range(GRID_HEIGHT) if (x, y) not in occupied]
            random.shuffle(candidates)
            for p in candidates[:count]:
                bombs.add(p)

        food = spawn_food()
        score = 0
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_UP, pygame.K_w) and direction != (0, 1):
                        next_direction = (0, -1)
                    elif event.key in (pygame.K_DOWN, pygame.K_s) and direction != (0, -1):
                        next_direction = (0, 1)
                    elif event.key in (pygame.K_LEFT, pygame.K_a) and direction != (1, 0):
                        next_direction = (-1, 0)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d) and direction != (-1, 0):
                        next_direction = (1, 0)

            direction = next_direction
            dx, dy = direction
            new_pos = (turtle_pos[0] + dx, turtle_pos[1] + dy)

            if not in_bounds(new_pos, turtle_size):
                running = False
                continue

            new_footprint = _footprint(new_pos, turtle_size)
            if new_footprint & bombs:
                running = False
                continue

            turtle_pos = new_pos

            if food and food in _footprint(turtle_pos, turtle_size):
                score += 1
                turtle_size = min(5, 1 + score // 5)
                turtle_pos = clamp_in_bounds(turtle_pos, turtle_size)

                if score >= 5 and 5 not in milestones_spawned:
                    spawn_bombs(1)
                    milestones_spawned.add(5)
                if score >= 10 and 10 not in milestones_spawned:
                    spawn_bombs(2)
                    milestones_spawned.add(10)
                if score >= 15 and 15 not in milestones_spawned:
                    spawn_bombs(3)
                    milestones_spawned.add(15)

                if _footprint(turtle_pos, turtle_size) & bombs:
                    running = False
                    continue

                food = spawn_food()

            screen.fill(theme["bg"])

            if theme.get("grid") is not None:
                for x in range(0, SCREEN_WIDTH, CELL_SIZE):
                    pygame.draw.line(screen, theme["grid"], (x, 0), (x, SCREEN_HEIGHT), 1)
                for y in range(0, SCREEN_HEIGHT, CELL_SIZE):
                    pygame.draw.line(screen, theme["grid"], (0, y), (SCREEN_WIDTH, y), 1)

            for bx, by in bombs:
                _draw_pixel_bomb(screen, bx, by, theme)

            if theme_name == "SnapIt":
                _draw_pixel_turtle(screen, turtle_pos[0], turtle_pos[1], turtle_size, theme)
            else:
                px, py = turtle_pos[0] * CELL_SIZE, turtle_pos[1] * CELL_SIZE
                span = turtle_size * CELL_SIZE
                pygame.draw.rect(screen, theme["snake_head"], (px + 2, py + 2, span - 4, span - 4), border_radius=8)

            if food:
                fx, fy = food
                if theme_name == "SnapIt":
                    _draw_pixel_watermelon(screen, fx * CELL_SIZE, fy * CELL_SIZE, theme)
                else:
                    pygame.draw.rect(screen, theme["food"], (fx * CELL_SIZE + 2, fy * CELL_SIZE + 2, CELL_SIZE - 4, CELL_SIZE - 4), border_radius=8)

            hud = f"Size: {turtle_size}   Score: {score}   Bombs: {len(bombs)}"
            score_text = font.render(hud, True, theme["text"])
            screen.blit(score_text, (10, 8))

            pygame.display.flip()
            clock.tick(max(1, int(speed)))

        end_text = f"GAME OVER | Score: {score} | Size: {turtle_size}"
        game_over = font.render(end_text, True, theme["text"])
        screen.blit(game_over, (SCREEN_WIDTH // 2 - 210, SCREEN_HEIGHT // 2 - 20))
        pygame.display.flip()
        pygame.time.wait(1700)
        pygame.quit()
        return score


    return (run_snake_game,)


@app.cell(hide_code=True)
def _(mo, slider):
    theme = mo.ui.dropdown(
        options=["Classic", "SnapIt"],
        value="SnapIt",
        label="Theme",
    )
    start_game = mo.ui.run_button(label="Start Snake")

    mo.vstack([
        mo.md("### Snake controls"),
        mo.hstack([slider, theme, start_game], justify="start"),
    ])
    return start_game, theme


@app.cell(hide_code=True)
def _(
    last_score,
    mo,
    run_snake_game,
    set_last_score,
    slider,
    start_game,
    theme,
):

    mo.md("Use arrow keys or WASD in the pygame window.")
    if start_game.value:
        score = run_snake_game(speed=slider.value, theme_name=theme.value)
        set_last_score(score)

    mo.md(f"Last game score: **{last_score()}**")
    return


@app.cell(hide_code=True)
def _(UNLOCK_SCORE, last_score, mo):

    riddle_md = (
        mo.md(r"""
    ## 🎉 The Riddle Unlocked
    To claim your prize, solve this tiny brain-rot:

    **"reverse of the front of the house"**
    """)
        if last_score() >= UNLOCK_SCORE
        else mo.md(f"Reach score **{UNLOCK_SCORE}** to unlock the riddle. Last score: **{last_score()}**")
    )
    riddle_md

    return


@app.cell(hide_code=True)
def _(UNLOCK_SCORE, last_score, mo):

    answer_md = (
        mo.md(r"""
    <details>
      <summary><strong>The Reveal — Click to see</strong></summary>

      **Answer: TIỀN MẶT 💸**
    </details>
    """)
        if last_score() >= UNLOCK_SCORE
        else mo.md("")
    )
    answer_md

    return


if __name__ == "__main__":
    app.run()
