# external modules
import math

import pygame.draw

class Vector:
    __RADIUS = 4
    __SCALE = 6
    __SENSITIVITY = 100
    __MAX_VALUE = 255
    __ARROW_POINTS = [
        (0, 0.2),
        (5.5, 0.2),
        (5.5, 0.866),
        (7, 0),
        (5.5, -0.866),
        (5.5, -0.2),
        (0,-0.2),
    ]
    __color = (0, 0, 0)
    __is_zero = True

    def __init__(
            self,
            position:tuple[float, float],
            angle: float
    ):
        self.position = position
        self.angle = angle

    def apply_force(self, force: pygame.Vector2):
        if (force.x, force.y) == (0,0):
            self.__is_zero = True
        else:
            self.__is_zero = False

        (strength, angle) = force.as_polar()

        self.angle = angle

        intensity = round(self.__MAX_VALUE * math.exp(-self.__SENSITIVITY * strength))
        self.__color = (intensity, intensity, intensity)


    def draw(self, screen: pygame.Surface):
        body_color = self.__color
        
        rotated_points = [pygame.math.Vector2(p).rotate(self.angle) for p in self.__ARROW_POINTS]
        tip_points = [(self.position + point * self.__SCALE) for point in rotated_points]

        if not self.__is_zero:
            pygame.draw.polygon(
                screen,
                body_color,
                tip_points
            )

        pygame.draw.circle(
            screen,
            body_color,
            self.position,
            self.__RADIUS,
        )
       