import pygame

class Player(pygame.sprite.Sprite):
    def __init__(self, group, pos, surf):
        super().__init__(group)
        self.image = surf
        self.rect = self.image.get_rect(center=pos)

    def update(self, dt):
        keys = pygame.key.get_pressed()
        speed = 400
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= speed * dt
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += speed * dt
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.rect.y -= speed * dt
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.rect.y += speed * dt