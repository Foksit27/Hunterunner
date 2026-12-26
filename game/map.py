from settings import *
from pytmx.util_pygame import load_pygame, handle_transformation


class GameMap:
    """Карта из Tiled (.tmx): тайлы пола, объекты и точка старта игрока.

    Картинки и тайлсеты загружаются через pytmx из data/tilesets и
    data/graphics. Всё один раз рендерится в общий Surface мира.
    """

    def __init__(self, path):
        self.tmx = load_pygame(path)
        self.width = self.tmx.width
        self.height = self.tmx.height
        self.tile_width = self.tmx.tilewidth
        self.tile_height = self.tmx.tileheight
        self.world_width = self.width * self.tile_width
        self.world_height = self.height * self.tile_height

        self.player_spawn = (self.world_width // 2, self.world_height // 2)
        self.objects = []

        # флаги отражения/поворота тайлов по внутренним gid pytmx
        self._flags = {}
        for key, value in self.tmx.imagemap.items():
            flags = key[1]
            if hasattr(flags, "flipped_horizontally"):
                self._flags[value[0]] = flags

        self.surface = self._render()

    def _is_flipped(self, flags):
        return bool(flags) and (
            flags.flipped_horizontally
            or flags.flipped_vertically
            or flags.flipped_diagonally
        )

    def _tile_surface(self, gid, cache):
        if gid in cache:
            return cache[gid]
        tile = self.tmx.get_tile_image_by_gid(gid)
        flags = self._flags.get(gid)
        if tile is not None and flags is not None and self._is_flipped(flags):
            tile = handle_transformation(tile, flags)
        cache[gid] = tile
        return tile

    def _render(self):
        surface = pygame.Surface((self.world_width, self.world_height)).convert()
        surface.fill((14, 16, 26))

        # слой(и) тайлов
        cache = {}
        for layer in self.tmx.visible_tile_layers:
            layer = self.tmx.layers[layer]
            for y, row in enumerate(layer.data):
                for x, gid in enumerate(row):
                    if not gid:
                        continue
                    tile = self._tile_surface(gid, cache)
                    if tile is not None:
                        surface.blit(
                            tile,
                            (x * self.tile_width, y * self.tile_height),
                        )

        # слой объектов (деревья, колонны, камни, сундуки и т.п.)
        objects_layer = self._find_layer("Objects")
        if objects_layer is not None:
            for obj in objects_layer:
                image = obj.image
                if image is None:
                    continue
                flags = self._flags.get(obj.gid)
                if flags is not None and self._is_flipped(flags):
                    image = handle_transformation(image, flags)
                pos = (round(obj.x), round(obj.y))
                self.objects.append((image, pos))
                surface.blit(image, pos)

        # точка старта игрока из слоя Entities
        entities_layer = self._find_layer("Entities")
        if entities_layer is not None:
            for obj in entities_layer:
                if obj.name == "Player":
                    self.player_spawn = (int(obj.x), int(obj.y))

        return surface

    def _find_layer(self, name):
        try:
            return self.tmx.get_layer_by_name(name)
        except ValueError:
            return None

    def draw(self, surface, camera_offset):
        surface.blit(self.surface, camera_offset)
