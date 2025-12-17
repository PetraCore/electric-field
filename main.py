# external modules
import pygame

# internal modules
import body
import vector_field
import simulation

# controls
C_QUIT = pygame.K_ESCAPE
C_PAUSE = pygame.K_SPACE

C_REMOVE_BODY = pygame.K_r
C_INCREASE_MASS = pygame.K_m
C_DECREASE_MASS = pygame.K_n
C_CHANGE_CHARGE = pygame.K_c

# colors
BLACK = (0, 0, 0)
GREY = (128,128,128,128)
LIGHT_RED = (252, 201, 201)
LIGHT_BLUE = (191, 191, 255)

# simulation constants
WIDTH = 1280
HEIGHT = 720
FPS = 120
ELECTRICAL_CONSTANT = 9.8
MASS = 10
MIN_MASS = 10
MASS_CHANGE_STEP = 1
CHARGE_CHANGE_STEP = 1
MIN_CHARGE = CHARGE_CHANGE_STEP
CHARGE = 10
RADIUS = MASS/2
MAX_BODIES = 7
VECTOR_SPACING = 60

# initialize simulation
body1 = body.Body((230, 422), (0,0), MASS, CHARGE, RADIUS)
body2 = body.Body((702, 530), (0,0), MASS, CHARGE, RADIUS)
body3 = body.Body((521, 274), (0,0), MASS, CHARGE, RADIUS)
electric_field = vector_field.VectorField(
    WIDTH,
    HEIGHT,
    VECTOR_SPACING,
    ((VECTOR_SPACING + WIDTH % VECTOR_SPACING)/2, (VECTOR_SPACING + HEIGHT % VECTOR_SPACING)/2)
)
simulation = simulation.Simulation(
    ELECTRICAL_CONSTANT,
    [body1, body2, body3],
    electric_field,
    (WIDTH, HEIGHT)
)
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
charge_positive = True
body_preview_color = LIGHT_RED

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

    if keys[C_INCREASE_MASS]:
        mass += MASS_CHANGE_STEP
        radius = mass / 2

        if charge_positive:
            charge += CHARGE_CHANGE_STEP
        else:
            charge -= CHARGE_CHANGE_STEP

    if keys[C_DECREASE_MASS]:
        mass -= MASS_CHANGE_STEP
        mass = max(mass, MIN_MASS)
        radius = mass / 2

        if charge_positive:
            if charge - CHARGE_CHANGE_STEP >= MIN_CHARGE:
                charge -= CHARGE_CHANGE_STEP
            else:
                charge = MIN_CHARGE
        else:
            if charge + CHARGE_CHANGE_STEP <= -MIN_CHARGE:
                charge += CHARGE_CHANGE_STEP
            else:
                charge = -MIN_CHARGE


    # poll for events
    for event in pygame.event.get():

        match event.type:
            case pygame.QUIT:
                running = False

            case pygame.KEYDOWN:
                if event.key == C_PAUSE:
                    paused = not paused

                if event.key == C_CHANGE_CHARGE:
                    charge_positive = not charge_positive
                    charge *= -1
                    if charge_positive:
                        body_preview_color = LIGHT_RED
                    else:
                        body_preview_color = LIGHT_BLUE

                if event.key == C_REMOVE_BODY:
                    removed = simulation.remove_body()
                    if removed is not None:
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

                    position = (prev_mouse_x, prev_mouse_y)
                    velocity = ((mouse_x - prev_mouse_x)/200, (mouse_y - prev_mouse_y)/200)

                    new_body = body.Body(position, velocity, mass, charge, radius)
                    simulation.add_body(new_body)

                    bodies_available = len(simulation.bodies) < MAX_BODIES

    # drawing
    screen.fill("white")
    electric_field.draw(screen)
    simulation.draw(screen)

    # stats
    (mouse_x, mouse_y) = pygame.mouse.get_pos()
    stats = f"BODY_COUNT: {len(simulation.bodies)}, X: {mouse_x}, Y: {mouse_y}"
    msg_stats = small_font.render(stats, True, FONT_COLOR)
    pos_stats = msg_stats.get_rect(center=(msg_stats.get_width() // 2, msg_stats.get_height() // 2))
    screen.blit(msg_stats, pos_stats)

    # body preview
    if bodies_available:
        if not spawning_body:
            pygame.draw.circle(screen, body_preview_color, (mouse_x, mouse_y), radius)
        else:
            pygame.draw.circle(screen, body_preview_color, (prev_mouse_x, prev_mouse_y), radius)
            pygame.draw.line(screen, body_preview_color, (prev_mouse_x, prev_mouse_y), (mouse_x, mouse_y), 2)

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
