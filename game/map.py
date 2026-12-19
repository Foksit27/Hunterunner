from settings import *
import colorsys
import random
import xml.etree.ElementTree as ET


class GameMap:
    """Карта из Tiled (.tmx): фон из тайлов, декор и точка старта игрока.

    Настоящие тайлсеты (data/tilesets/*.tsx и data/graphics) в проект не входят,
    поэтому тайлы и объекты рисуются заглушками по данным TMX.
    """

    def __init__(self, path):
        root = ET.parse(path).getroot()
        self.width = int(root.get("width"))
        self.height = int(root.get("height"))
        self.tile_width = int(root.get("tilewidth"))
        self.tile_height = int(root.get("tileheight"))
        self.world_width = self.width * self.tile_width
        self.world_height = self.height * self.tile_height

        self.player_spawn = (self.world_width // 2, self.world_height // 2)
        self.ground = []
        self.objects = []

        for layer in root.findall("layer"):
            if layer.get("name") == "Ground":
                self.ground = self._read_csv(layer.find("data").text)

        for group in root.findall("objectgroup"):
            name = group.get("name")
            if name == "Objects":
                for obj in group.findall("object"):
                    gid = int(obj.get("gid", 0)) & 0x1FFFFFFF   # сбрасываем флаги отражения
                    if not gid:
                        continue
                    self.objects.append((
                        gid,
                        float(obj.get("x")),
                        float(obj.get("y")),
                        float(obj.get("width", 0)),
                        float(obj.get("height", 0)),
                    ))
            elif name == "Entities":
                for obj in group.findall("object"):
                    if obj.get("name") == "Player":
                        self.player_spawn = (
                            int(float(obj.get("x"))),
                            int(float(obj.get("y"))),
                        )

        self.surface = self._render()

    def _read_csv(self, text):
        ids = [
            int(value)
            for value in text.replace("\n", "").replace("\r", "").split(",")
            if value.strip()
        ]
        return [
            ids[row * self.width:(row + 1) * self.width]
            for row in range(self.height)
        ]

    def _render(self):
        surface = pygame.Surface((self.world_width, self.world_height)).convert()
        surface.fill((14, 16, 26))

        # самый частый тайл Ground считаем полом, остальные — стенами/декором
        counts = {}
        for row in self.ground:
            for gid in row:
                if gid:
                    counts[gid] = counts.get(gid, 0) + 1
        floor_gid = max(counts, key=counts.get) if counts else -1

        cache = {}
        for row_index, row in enumerate(self.ground):
            for col_index, gid in enumerate(row):
                if not gid:
                    continue
                if gid not in cache:
                    cache[gid] = self._make_tile(gid, gid == floor_gid)
                surface.blit(
                    cache[gid],
                    (col_index * self.tile_width, row_index * self.tile_height),
                )

        for gid, x, y, w, h in self.objects:
            self._draw_object(surface, gid, x, y, w, h)

        return surface

    def _make_tile(self, gid, is_floor):
        w, h = self.tile_width, self.tile_height
        tile = pygame.Surface((w, h)).convert()
        rnd = random.Random(gid)

        if is_floor:
            tile.fill((34, 38, 56))
            pygame.draw.rect(tile, (26, 30, 46), (0, 0, w, h), 1)
            for _ in range(5):
                px = rnd.randrange(max(1, w - 4))
                py = rnd.randrange(max(1, h - 4))
                tile.fill((42, 46, 66), (px, py, 4, 4))
            return tile

        palette = [
            (72, 78, 102), (60, 66, 88), (86, 88, 110),
            (56, 60, 80), (94, 90, 106), (68, 74, 92),
        ]
        base = palette[gid % len(palette)]
        lighter = tuple(min(255, c + 22) for c in base)
        darker = tuple(max(0, c - 22) for c in base)

        tile.fill(base)
        pygame.draw.rect(tile, lighter, (0, 0, w, 6))
        pygame.draw.rect(tile, darker, (0, h - 8, w, 8))
        pygame.draw.rect(tile, darker, (0, 0, w, h), 1)
        for _ in range(4):
            px = rnd.randrange(0, max(1, w - 14))
            py = rnd.randrange(10, max(11, h - 16))
            tile.fill(darker, (px, py, 12, 4))
        return tile

    def _draw_object(self, surface, gid, x, y, width, height):
        # у tile-объектов Tiled x, y — нижний левый угол
        w = max(12, round(width))
        h = max(12, round(height))
        rect = pygame.Rect(round(x), round(y - h), w, h)

        rnd = random.Random(gid)
        color = colorsys.hsv_to_rgb(rnd.random(), 0.45, 0.60)
        color = tuple(int(c * 255) for c in color)
        dark = tuple(int(c * 0.55) for c in color)
        light = tuple(min(255, int(c * 1.3) + 25) for c in color)

        pygame.draw.rect(surface, dark, rect)
        pygame.draw.rect(surface, color, rect.inflate(-6, -6))
        pygame.draw.rect(surface, light, rect.inflate(-6, -6), 2)

    def draw(self, surface, camera_offset):
        surface.blit(self.surface, camera_offset)
