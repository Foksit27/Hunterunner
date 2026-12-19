from settings import *
from sprites import *
from groups import *
from support import *
from map import GameMap


class Game():
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode([Window_witdh, Window_height])
        pygame.display.set_caption('Blitzframe')
        self.FPS = pygame.time.Clock()
        self.running = True
        self.all_sprites = AllSprites()

        # карта из Tiled: рисуется на фоне, мир ограничен её размерами
        self.map = GameMap(assets("..", "data", "maps", "gameworld_dungeon.tmx"))
        self.all_sprites.set_world_bounds(self.map.world_width, self.map.world_height)

        # объекты сцены (мировые координаты, как у игрока)
        crate = make_crate_surface(64)
        barrel = make_barrel_surface(56)
        StaticObject(self.all_sprites, [Window_witdh // 2 + 260, Window_height // 2 - 60], crate)
        StaticObject(self.all_sprites, [Window_witdh // 2 - 300, Window_height // 2 + 140], crate)
        StaticObject(self.all_sprites, [Window_witdh // 2 + 120, Window_height // 2 + 240], barrel)

        surf = pygame.image.load(assets("images", "player", "down", "0.png")).convert_alpha()
        surf = pygame.transform.scale(surf, (surf.get_width() * 3, surf.get_height() * 3))
        self.playar = Player(self.all_sprites, self.map.player_spawn, surf, self.load_player_frames())

        self.all_sprites.follow(self.playar)   # камера следит за игроком
    def load_player_frames(self):
        directions = [
            'down', 'left_down', 'left', 'left_up',
            'up', 'right_up', 'right', 'right_down',
        ]
        player_frames = {}
        for direction in directions:
            folder = folder_importer(assets('images', 'player', direction))
            names = sorted(folder, key=lambda name: int(name))
            frames = []
            for name in names:
                surf = folder[name]
                frames.append(pygame.transform.scale(
                    surf,
                    (surf.get_width() * 3, surf.get_height() * 3),
                ))
            player_frames[direction] = frames
        return player_frames

    def run(self):
        while self.running:
            dt = self.FPS.tick(Fps) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

            self.all_sprites.update(dt)          # двигаем игрока
            self.all_sprites.update_camera(dt)   # двигаем камеру

            self.screen.fill((25, 26, 73))
            self.map.draw(self.screen, self.all_sprites.offset + self.all_sprites.shake_offset)
            self.all_sprites.draw(self.screen)
            pygame.display.update()
        pygame.quit()


if __name__ == '__main__':
    game = Game()
    game.run()