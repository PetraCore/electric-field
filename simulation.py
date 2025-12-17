# external modules
from collections.abc import Callable
import pygame.draw
import math

# internal modules
import body
import vector_field


class Simulation:

    def __init__(self,
            electrical_constant: float,
            bodies: list[body.Body],
            electric_field: vector_field.VectorField,
            border: tuple[int, int]
        ):
        self.electrical_constant = electrical_constant
        self.bodies = bodies
        self.electric_field = electric_field
        self.border_left = 0
        self.border_right = border[0]
        self.border_top = 0
        self.border_bottom = border[1]

    def add_body(self, *bodies: body.Body) -> None:
        for body in bodies:
            self.bodies.append(body)

    def remove_body(self) -> body.Body | None:
        try:
            removed = self.bodies.pop()
            return removed
        except IndexError:
            print("Simulation: No more bodies to remove!")
            return None

    def calculate_electrical_force(
        self,
        b1: body.Body,
        b2: body.Body
    ) -> tuple[float, float]:
        # position vector
        dx = b2.position[0] - b1.position[0]
        dy = b2.position[1] - b1.position[1]

        distance = (dx**2 + dy**2) ** (1/2)

        if distance <= 0:
            return 0,0

        # apply the formula
        force = -(self.electrical_constant * b1.charge * b2.charge) / (distance ** 2)

        # get the x y force vectors
        angle = math.atan2(dy, dx)
        force_x = force * math.cos(angle)
        force_y = force * math.sin(angle)

        return force_x, force_y

    @staticmethod
    def elastic_collision(b1: body.Body, b2: body.Body):
        # translate tuples to pygame vectors
        r1 = pygame.math.Vector2(b1.position)
        r2 = pygame.math.Vector2(b2.position)
        last_r1 = pygame.math.Vector2(b1.last_position)
        last_r2 = pygame.math.Vector2(b2.last_position)

        # calculate velocities
        v1 = r1 - last_r1
        v2 = r2 - last_r2

        # calculate relative velocities
        v12 = v1 - v2
        v21 = v2 - v1
        r12 = r1 - r2
        r21 = r2 - r1

        # avoid division by 0
        if r12.length_squared() <= 0:
            return

        # calculate velocities after collision
        new_v1 = v1 - r12 * (v12.dot(r12) / r12.length_squared()) * (2 * b2.mass / (b1.mass + b2.mass))
        new_v2 = v2 - r21 * (v21.dot(r21) / r21.length_squared()) * (2 * b1.mass / (b1.mass + b2.mass))

        # update positions
        b1.position = tuple(r1 + new_v1)
        b2.position = tuple(r2 + new_v2)
        b1.last_position = tuple(r1)
        b2.last_position = tuple(r2)

    @staticmethod
    def border_collision(b1: body.Body, normal: tuple):
        # normal: surface normal vector (eg. (1,0) - vertical , (0,1) - horizontal)
        
        # translate tuples to pygame vectors
        r = pygame.math.Vector2(b1.position)
        last_r = pygame.math.Vector2(b1.last_position)

        # calculate velocity
        v = r - last_r

        # normalize surface normal vector
        n = pygame.math.Vector2(normal)
        if n.length_squared() == 0:
            return
        n = n.normalize()

        # calculate new velocity
        # v' = v - 2*(v·n)*n
        new_v = v - 2 * v.dot(n) * n

        # update positions
        b1.position = tuple(r + new_v)
        b1.last_position = tuple(r)

    def detect_collisions(self, b1: body.Body):

        # border collisions
        if (
            b1.position[0] - b1.radius <= self.border_left or
            b1.position[0] + b1.radius >= self.border_right
        ):
            self.border_collision(b1, (1,0))

        if (
            b1.position[1] - b1.radius <= self.border_top or
            b1.position[1] + b1.radius >= self.border_bottom
        ):
            self.border_collision(b1, (0,1))

        # body collisions
        for b2 in self.bodies:
            if b1 == b2:
                continue

            dx = b2.position[0] - b1.position[0]
            dy = b2.position[1] - b1.position[1]
            distance = (dx ** 2 + dy ** 2) ** (1 / 2)

            if distance <= 0:
                continue

            if distance <= (b1.radius + b2.radius):
                self.elastic_collision(b1, b2)

    def calculate_net_force(
            self,
            body: body.Body,
            force_calculator: Callable[[body.Body, body.Body], tuple[float, float]]
    ) -> tuple[float, float]:

        net_force = (0, 0)
        for other_body in self.bodies:
            if other_body == body:
                continue
            electrical_force = force_calculator(body, other_body)
            net_force = (net_force[0] + electrical_force[0], net_force[1] + electrical_force[1])

        return net_force

    def calculate_net_forces(
        self,
        force_calculator: Callable[[body.Body, body.Body], tuple[float, float]]
    ) -> list[tuple[float, float]]:

        net_forces = []
        for b in self.bodies:
            net_force = self.calculate_net_force(b, force_calculator)
            net_forces.append(net_force)

        return net_forces

    def update_electric_field(self):
        for vector in self.electric_field.vectors:
            test_charge = body.Body(vector.position, (0, 0), 0, 1, 0)

            net_force = (0, 0)
            for b in self.bodies:
                net_force = self.calculate_net_force(test_charge, self.calculate_electrical_force)

            vector.apply_force(pygame.Vector2(net_force))

    def step (self):
        # calculate each force before moving bodies
        net_forces = self.calculate_net_forces(self.calculate_electrical_force)

        # apply each force at the same time
        length = min(len(self.bodies), len(net_forces))
        for i in range(length):
            self.bodies[i].apply_force(net_forces[i])
            self.detect_collisions(self.bodies[i])
        self.update_electric_field()

    def draw(self, screen: pygame.Surface, offset: tuple[int, int] = (0,0)):
        for body in self.bodies:
            body.draw(screen, offset)
