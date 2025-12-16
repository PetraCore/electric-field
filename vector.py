# external modules
import pygame.draw

class Vector:
    __COLOR = (0,0,0)
    __arrow_points = [
        (0, 0.2),
        (5.5, 0.2),
        (5.5, 0.866),
        (7, 0),
        (5.5, -0.866),
        (5.5, -0.2),
        (0,-0.2),
    ]
    __scale = 7

    def __init__(
            self,
            position:tuple[float, float],
            angle: float
    ):
        self.position = position
        self.angle = angle

    def apply_force(self, force: tuple[float, float]):
        pass

    def draw(self, screen: pygame.Surface):
        body_color = self.__COLOR
        
        rotated_points = [pygame.math.Vector2(p).rotate(self.angle) for p in self.__arrow_points]
        tip_points = [(self.position + point*self.__scale) for point in rotated_points]

        pygame.draw.polygon(
            screen,
            body_color,
            tip_points
        )
       