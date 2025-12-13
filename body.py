# external modules
import pygame.draw


class Body:
    __COLOR = (0,0,0)
    __COLOR_POSITIVE = (255,0,0)
    __COLOR_NEGATIVE = (0,0,255)
    __PATH_COLOR_POSITIVE = (254,133,28)
    __PATH_COLOR_NEGATIVE = (108,174,253)
    __PATH_RADIUS = 1.5
    __PATH_LENGTH = 200

    def __init__(
            self,
            position:tuple[float, float],
            velocity:tuple[float, float],
            mass:float,
            charge:float,
            radius:float,
            path_color:tuple[int, int, int] = __COLOR
    ):
        self.position = position
        self.last_position = (position[0] - velocity[0], position[1] - velocity[1])
        self.mass = mass
        self.charge = charge
        self.radius = radius
        self.path_color = path_color
        self.path = []

    def __eq__(self, other):
        if self.position != other.position:
            return False
        if self.last_position != other.last_position:
            return False
        if self.mass != other.mass:
            return False
        if self.path_color != other.path_color:
            return False
        return True

    def update_path(self):
        if len(self.path) > self.__PATH_LENGTH:
            self.path.pop(0)
        self.path.append(self.position)

    def apply_force(self, force: tuple[float, float]):
        self.update_path()
        acceleration = (force[0] / self.mass, force[1] / self.mass)

        (pos_x, pos_y) = self.position
        pos_x = 2*pos_x - self.last_position[0] + acceleration[0]
        pos_y = 2*pos_y - self.last_position[1] + acceleration[1]

        self.last_position = self.position
        self.position = (pos_x, pos_y)

    def draw(self, screen: pygame.Surface, offset: tuple[int, int]):
        
        body_color = self.__COLOR
        path_color = self.__COLOR

        if (self.charge > 0):
            body_color = self.__COLOR_POSITIVE
            path_color = self.__PATH_COLOR_POSITIVE
        elif (self.charge < 0):
            body_color = self.__COLOR_NEGATIVE
            path_color = self.__PATH_COLOR_NEGATIVE
            
        pygame.draw.circle(
            screen,
            body_color,
            (int(self.position[0]) - offset[0], int(self.position[1]) + offset[1]),
            self.radius)
        for position in self.path:
            pygame.draw.circle(
                screen,
                path_color,
                (int(position[0]) - offset[0], int(position[1]) + offset[1]),
                self.__PATH_RADIUS)
