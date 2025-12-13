# external modules
import pygame

# internal modules
import body
import simulation

# controls
C_QUIT = pygame.K_ESCAPE
C_PAUSE = pygame.K_SPACE

C_CAMERA_UP = pygame.K_w
C_CAMERA_DOWN = pygame.K_s
C_CAMERA_LEFT = pygame.K_a
C_CAMERA_RIGHT = pygame.K_d

C_CAMERA_UP_ALT = pygame.K_UP
C_CAMERA_DOWN_ALT = pygame.K_DOWN
C_CAMERA_LEFT_ALT = pygame.K_LEFT
C_CAMERA_RIGHT_ALT = pygame.K_RIGHT

C_REMOVE_BODY = pygame.K_r
C_INCREASE_MASS = pygame.K_m
C_DECREASE_MASS = pygame.K_n

# colors
RED   = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE  = (0, 0, 255)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 128, 0)
BLACK = (0, 0, 0)
GREY = (128, 128, 128, 128)
COLORS = [RED, GREEN, BLUE, CYAN, MAGENTA, YELLOW, ORANGE]

# simulation constants
WIDTH = 1280
HEIGHT = 720
FPS = 120
CAMERA_SPEED = 4
ELECTRICAL_CONSTANT = 9.8
MASS = 10
MIN_MASS = 10
MASS_CHANGE_STEP = 1
CHARGE = 10
RADIUS = MASS/2
MAX_BODIES = 7

# initialize simulation
body1 = body.Body((230, 422), (0,0), MASS, CHARGE, RADIUS, RED)
body2 = body.Body((702, 530), (0,0), MASS, CHARGE, RADIUS, GREEN)
body3 = body.Body((521, 274), (0,0), MASS, CHARGE, RADIUS, BLUE)
simulation = simulation.Simulation(ELECTRICAL_CONSTANT, [body1, body2, body3])
offset_x = 0
offset_y = 0
available_colors = COLORS[3:]
mass = MASS
charge = CHARGE
radius = mass / 2

# simulation states
spawning_body = False
bodies_available = len(simulation.bodies) < MAX_BODIES

# pygame setup
icon = pygame.image.load("icon.svg")
pygame.display.set_caption("Electric Field Simulator")
pygame.display.set_icon(icon)
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
running = True
paused = False

# pygame messages setup
FONT_COLOR = BLACK
FONT_SIZE = 22
small_font = pygame.font.Font(None, FONT_SIZE)
big_font = pygame.font.Font(None, 2 * FONT_SIZE)
msg_paused = big_font.render("PAUSED", True, FONT_COLOR)
pos_paused = msg_paused.get_rect(center=(WIDTH // 2, HEIGHT // 2))


# pygame loop
while running:

    # controls
    keys = pygame.key.get_pressed()
    if keys[C_QUIT]:
        pygame.event.post(pygame.event.Event(pygame.QUIT))
    if keys[C_CAMERA_UP] or keys[C_CAMERA_UP_ALT]:
        offset_y += CAMERA_SPEED
    if keys[C_CAMERA_DOWN] or keys[C_CAMERA_DOWN_ALT]:
        offset_y -= CAMERA_SPEED
    if keys[C_CAMERA_LEFT] or keys[C_CAMERA_LEFT_ALT]:
        offset_x -= CAMERA_SPEED
    if keys[C_CAMERA_RIGHT] or keys[C_CAMERA_RIGHT_ALT]:
        offset_x += CAMERA_SPEED
    if keys[C_INCREASE_MASS]:
        mass += MASS_CHANGE_STEP
        radius = mass / 2
    if keys[C_DECREASE_MASS]:
        mass -= MASS_CHANGE_STEP
        mass = max(mass, MIN_MASS)
        radius = mass / 2

    # poll for events
    for event in pygame.event.get():

        match event.type:
            case pygame.QUIT:
                running = False

            case pygame.KEYDOWN:
                if event.key == C_PAUSE:
                    paused = not paused
                if event.key == C_REMOVE_BODY:
                    removed = simulation.remove_body()
                    if removed is not None:
                        available_colors.insert(0, removed.path_color)
                        bodies_available = len(simulation.bodies) < MAX_BODIES

            case pygame.MOUSEBUTTONDOWN:
                spawning_body = True
                (prev_mouse_x, prev_mouse_y) = pygame.mouse.get_pos()

            case pygame.MOUSEBUTTONUP:
                spawning_body = False

                if bodies_available:
                    (mouse_x, mouse_y) = pygame.mouse.get_pos()

                    # if undefined, assign value
                    try:
                        prev_mouse_x
                        prev_mouse_y
                    except NameError:
                        prev_mouse_x = mouse_x
                        prev_mouse_y = mouse_y

                    position = (prev_mouse_x + offset_x, prev_mouse_y - offset_y)
                    velocity = ((mouse_x - prev_mouse_x)/200, (mouse_y - prev_mouse_y)/200)
                    color = available_colors.pop(0)

                    new_body = body.Body(position, velocity, mass, charge, radius, color)
                    simulation.add_body(new_body)

                    bodies_available = len(simulation.bodies) < MAX_BODIES

    # drawing
    screen.fill("white")
    simulation.draw(screen, (offset_x, offset_y))

    # stats
    (mouse_x, mouse_y) = pygame.mouse.get_pos()
    stats = f"BODY_COUNT: {len(simulation.bodies)}, X: {mouse_x + offset_x}, Y: {mouse_y - offset_y}"
    msg_stats = small_font.render(stats, True, FONT_COLOR)
    pos_stats = msg_stats.get_rect(center=(msg_stats.get_width() // 2, msg_stats.get_height() // 2))
    screen.blit(msg_stats, pos_stats)

    # body preview
    if bodies_available:
        if not spawning_body:
            pygame.draw.circle(screen, GREY, (mouse_x, mouse_y), radius)
        else:
            pygame.draw.circle(screen, GREY, (prev_mouse_x, prev_mouse_y), radius)
            pygame.draw.line(screen, GREY, (prev_mouse_x, prev_mouse_y), (mouse_x, mouse_y), 2)

    # simulation
    if not paused:
        simulation.step()
    else:
        screen.blit(msg_paused, pos_paused)

    # submits drawings
    pygame.display.flip()

# limits the FPS
    clock.tick(FPS)

pygame.quit()
