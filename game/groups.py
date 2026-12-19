from settings import *


class AllSprites(pygame.sprite.Group):
    def __init__(self):
        super().__init__()
        self.display_surface = pygame.display.get_surface()
        self.offset = pygame.Vector2()          # смещение мира на экране
        self.camera_speed = 8.0                 # "жёсткость" слежения, 1/сек
        self.shake_strength = 0.0
        self.shake_offset = pygame.Vector2()
        self.target = None
        self.world_width = 3000               # размеры мира для ограничения камеры
        self.world_height = 2000

    def follow(self, target):
        self.target = target

    def shake(self, strength):
        self.shake_strength = max(self.shake_strength, strength)

    def set_world_bounds(self, width, height):
        self.world_width = width
        self.world_height = height

    def update_camera(self, dt):
        if self.target:
            screen_center = pygame.Vector2(Window_witdh / 2, Window_height / 2)
            target_offset = screen_center - pygame.Vector2(self.target.rect.center)

            # экспоненциальное сглаживание, не зависит от FPS
            self.offset += (target_offset - self.offset) * min(1.0, self.camera_speed * dt)
            self.offset.x = min(0, max(Window_witdh - self.world_width, self.offset.x))
            self.offset.y = min(0, max(Window_height - self.world_height, self.offset.y))

        self.update_shake(dt)

    def update_shake(self, dt):
        if self.shake_strength > 0:
            self.shake_offset.x = random.uniform(-self.shake_strength, self.shake_strength)
            self.shake_offset.y = random.uniform(-self.shake_strength, self.shake_strength)
            self.shake_strength *= max(0.0, 1.0 - 8.0 * dt)   # затухает примерно за 0.5 сек
            if self.shake_strength < 0.1:
                self.shake_strength = 0.0
        else:
            self.shake_offset.update(0, 0)

    def draw(self, surface):
        # спрайты с атрибутом ground рисуем первыми (пол), остальные — по глубине
        ground_sprites = [s for s in self if hasattr(s, "ground")]
        object_sprites = [s for s in self if not hasattr(s, "ground")]
        object_sprites.sort(key=lambda s: s.rect.centery)

        cam = self.offset + self.shake_offset
        for sprite in ground_sprites + object_sprites:
            surface.blit(sprite.image, sprite.rect.topleft + cam)
            if hasattr(sprite, "draw_health"):
                sprite.draw_health(surface, cam)