> Это мой учебный проект. Прошу не судить строго, я только учусь.


# Король объявил на тебя охоту

## Запуск

Дважды щёлкни `run.bat` в корне проекта (или выполни `.\run.bat` в терминале).
Скрипт сам создаст `.venv`, установит зависимости и запустит игру.

Подробный журнал запуска — в `RUN_STEPS.md`.

## Карта

Подключена карта `data/maps/gameworld_dungeon.tmx` (57×48 тайлов по 64 px,
мир 3648×3072). Загрузка и отрисовка — в `game/map.py` (класс `GameMap`):

- слой `Ground` рисуется тайлами из `data/graphics/tilesets/dungeon_tiles.png`;
- слой `Objects` рисуется картинками из `data/graphics/objects/*.png`
  (учитываются отражения тайлов);
- из слоя `Entities` берётся точка старта игрока (`Player`);
- камера ограничена размерами карты (`AllSprites.set_world_bounds`).

Загрузка идёт через `pytmx` (`load_pygame`) по файлам
`data/tilesets/world_tileset_dungeon.tsx` и `data/tilesets/Objects.tsx`.
Карта `gameworld_forest.tmx` пока не подключена.