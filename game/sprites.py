from settings import *

class Sprite(pygame.sprite.Sprite):
    def __init__(self, groups, pos, surf):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_frect(topleft=pos)

class Player(Sprite):
    def __init__(self, groups, pos, surf, fraims):
        super().__init__(groups, pos, surf)
        self.direction = pygame.Vector2()
        self.speed = 150
        self.fraims = fraims
        self.fraims_index =  1
        self.state = "down"
        self.last_state = "down"
        # картинка стоит центром в точке pos, а не левым верхним углом
        self.rect = self.image.get_frect(center=pos)
        self.hitbox_rect = self.rect.inflate(-30, -50)

    def input(self):
        keys = pygame.key.get_pressed()
        # D даёт 1, A даёт 1, вместе выходит 0. То же самое для S и W.
        self.direction.x = int(keys[pygame.K_d]) - int(keys[pygame.K_a])
        self.direction.y = int(keys[pygame.K_s]) - int(keys[pygame.K_w])
        # вектор (1, 1) длиннее вектора (1, 0). После normalize длина снова 1.
        if self.direction.length_squared() > 0:
            self.direction = self.direction.normalize()

    def move(self, dt):
        self.hitbox_rect.x += self.direction.x * self.speed * dt
        self.hitbox_rect.y += self.direction.y * self.speed * dt
        self.rect.center = self.hitbox_rect.center

    def update(self, dt):
        self.input()
        self.move(dt)
        self.animait(dt)
    
    def get_state(self):
        x, y = self.direction.x, self.direction.y
        if x == 0 and y == 0:
            return self.last_state
        if x > 0 and y < 0:
            return 'right_up'
        if x > 0 and y > 0:
            return 'right_down'
        if x < 0 and y < 0:
            return 'left_up'
        if x < 0 and y > 0:
            return 'left_down'
        if x > 0:
            return 'right'
        if x < 0:
            return 'left'
        if y > 0:
            return 'down'
        if y < 0:
            return 'up'
        return self.last_state
    
    def animait(self,dt):
        muvens = self.direction.length_squared() > 0
        state = self.get_state()
        if muvens:
            self.fraims_index += 10*dt
            self.last_state = state
        else:
            self.fraims_index = 1
            state = self.last_state
        fraims = self.fraims[state]
        self.image = fraims[int(self.fraims_index % len(fraims))]
        self.rect = self.image.get_frect(center=self.rect.center)
        self.state = state


class StaticObject(Sprite):
    """Неподвижный объект сцены: ящик, бочка, декорация."""

    def __init__(self, groups, pos, surf):
        super().__init__(groups, pos, surf)
        # центр объекта — в точке pos (как у игрока), а не левый верхний угол
        self.rect = self.image.get_frect(center=pos)


def make_crate_surface(size=64):
    """Рисует деревянный ящик, чтобы не зависеть от картинок."""
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    surf.fill((150, 100, 55))

    step = max(1, size // 4)
    for y in range(step, size, step):
        pygame.draw.line(surf, (120, 78, 40), (0, y), (size, y), 3)

    pygame.draw.rect(surf, (90, 58, 30), surf.get_rect(), 4)
    pygame.draw.line(surf, (120, 78, 40), (4, 4), (size - 4, size - 4), 3)
    pygame.draw.line(surf, (120, 78, 40), (size - 4, 4), (4, size - 4), 3)
    return surf


def make_barrel_surface(size=56):
    """Рисует бочку."""
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    center = (size // 2, size // 2)
    pygame.draw.circle(surf, (90, 110, 130), center, size // 2)
    pygame.draw.circle(surf, (60, 75, 90), center, size // 2, 4)
    pygame.draw.circle(surf, (125, 150, 170), (size // 3, size // 3), size // 9)
    return surf