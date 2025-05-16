# external modules
from collections.abc import Callable
import pygame.draw
import math

# internal modules
import body


class Simulation:
    __SAFE_GUARD_DISTANCE = 40

    def __init__(self, gravity: float, bodies: list[body.Body]):
        self.gravity = gravity
        self.bodies = bodies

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

    def calculate_gravitational_force(
        self,
        b1: body.Body,
        b2: body.Body
    ) -> tuple[float, float]:
        # position vector
        dx = b2.position[0] - b1.position[0]
        dy = b2.position[1] - b1.position[1]

        distance = (dx**2 + dy**2) ** (1/2)

        # Since we are working in discrete time, the law of conservation of motion does not apply.
        # This results in odd behaviour, where two bodies create energy and launch themselves off in the distance.
        # To mitigate this issue, we can "turn off" gravity at low distances, where it is most critical.
        # This approach obviously yields inaccurate results. In the long run bodies still create energy and break
        # the simulation. However, it does showcase the chaotic behaviour of n-body systems quite well.
        if distance < self.__SAFE_GUARD_DISTANCE:
            return 0, 0

        # apply the formula
        force = (self.gravity * b1.mass * b2.mass) / (distance ** 2)

        # get the x y force vectors
        angle = math.atan2(dy, dx)
        force_x = force * math.cos(angle)
        force_y = force * math.sin(angle)

        return force_x, force_y

    def calculate_net_force(
            self,
            body: body.Body,
            force_calculator: Callable[[body.Body, body.Body], tuple[float, float]]
    ) -> tuple[float, float]:

        net_force = (0, 0)
        for other_body in self.bodies:
            if other_body == body:
                continue
            gravitational_force = force_calculator(body, other_body)
            net_force = (net_force[0] + gravitational_force[0], net_force[1] + gravitational_force[1])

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

    def step (self):
        # calculate each force before moving bodies
        net_forces = self.calculate_net_forces(self.calculate_gravitational_force)

        # apply each force at the same time
        length = min(len(self.bodies), len(net_forces))
        for i in range(length):
            self.bodies[i].apply_force(net_forces[i])

    def draw(self, screen: pygame.Surface, offset: tuple[int, int]):
        for body in self.bodies:
            body.draw(screen, offset)
