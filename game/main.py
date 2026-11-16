from settings import *
from sprites import *


class Game():
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode([Window_witdh, Window_height])
        pygame.display.set_caption('Blitzframe')
        self.FPS = pygame.time.Clock()
        self.running = True
        self.all_sprites = pygame.sprite.Group()
        surf = pygame.image.load(assets("images", "player", "down", "0.png")).convert_alpha()
        surf = pygame.transform.scale(surf, (surf.get_width() * 3, surf.get_height() * 3),)
        self.playar = Player(self.all_sprites, [Window_witdh // 2, Window_height // 2], surf)
    def run(self):
        while self.running:
            dt = self.FPS.tick(Fps) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
            self.all_sprites.update(dt)
            self.screen.fill((0, 0, 0))
            self.all_sprites.draw(self.screen)
            pygame.display.update()
        pygame.quit()

if __name__ == '__main__':
    game = Game()
    game.run()
# while running:
#     for event in pygame.event.get():
#         if event.type == pygame.QUIT:
#             exit()