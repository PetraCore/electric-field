# external modules
import pygame.draw

# internal modules
import vector

class VectorField:

    def __init__(
            self,
            width: int,
            height: int,
            spacing: int,
            position: tuple[float, float]
    ):
        self.width = width
        self.height = height
        self.spacing = spacing

        rows = height // spacing
        columns = width // spacing

        self.vectors: list[vector.Vector] = []

        for i in range(columns+1):
            for j in range(rows+1):
                pos_x = i * spacing + position[0]
                pos_y = j * spacing + position[1]
                self.vectors.append(vector.Vector((pos_x, pos_y), -90))

    def draw(self, screen: pygame.Surface):
        for v in self.vectors:
            v.draw(screen)
