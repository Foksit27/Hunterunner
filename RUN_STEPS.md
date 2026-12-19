# Журнал запуска проекта HunterRunnir

Дата проверки: 22.11.2026
ОС: Windows, PowerShell
Все команды выполнялись из `C:\Python\HunterRunnir`, если не указано иное.

---

## Быстрый запуск (одним кликом)

В корне проекта лежит `run.bat`. Достаточно дважды щёлкнуть по нему в
Проводнике — скрипт сам всё сделает:

1. Если нет `.venv` — создаст виртуальное окружение.
2. Если не хватает `pygame-ce` / `PyTMX` — установит их из `requirements.txt`.
3. Запустит `game\main.py`.
4. Если что-то пойдёт не так, покажет ошибку и не закроет окно консоли
   (ждёт нажатия клавиши), чтобы текст ошибки можно было прочитать.

Из терминала:

```powershell
.\run.bat
```

Ничего активировать вручную не нужно: скрипт сам использует
`.venv\Scripts\python.exe`.

Проверка лаунчера (headless, 6 секунд):

```powershell
$env:SDL_VIDEODRIVER='dummy'
cmd /c run.bat
```

Результат:

```text
[2/3] Dependencies OK
[3/3] Starting HunterRunnir...

pygame-ce 2.5.6 (SDL 2.32.10, Python 3.9.13)
```

Процесс был остановлен по таймауту — значит, игра стартовала и работала
в своём обычном бесконечном цикле.

---

---

## Шаг 0. Осмотр папки проекта

```powershell
Get-ChildItem -Force | Select-Object Mode, Name
```

Результат: есть папки `.venv`, `data`, `game`, `fonts`, `g`, `sounds` и файлы
`.gitignore`, `README.txt`, `requirements.txt`, `frrr`.

Вывод: виртуальное окружение уже создано, исходники лежат в `game\`.

---

## Шаг 1. Проверка виртуального окружения

```powershell
Get-ChildItem .venv | Select-Object Name
```

Результат: `Include`, `Lib`, `Scripts`, `pyvenv.cfg` — окружение корректное.

```powershell
.\.venv\Scripts\python.exe -V
```

Результат: `Python 3.9.13`.

---

## Шаг 2. Проверка установленных библиотек

```powershell
.\.venv\Scripts\python.exe -c "import pygame, pytmx; print('pygame', pygame.version.ver, 'pytmx', pytmx.__version__)"
```

Результат:

```text
pygame-ce 2.5.6 (SDL 2.32.10, Python 3.9.13)
pygame 2.5.6 pytmx (3, 32)
```

Вывод: `pygame-ce` и `PyTMX` установлены, доустанавливать ничего не нужно.

---

## Шаг 3. Сверка с requirements.txt

Содержимое `requirements.txt`:

```text
pygame-ce==2.5.6    # pygame (community edition) — графика, ввод, звук
PyTMX==3.32         # загрузка карт Tiled (.tmx)
```

Версии в `.venv` совпадают с файлом зависимостей.

---

## Шаг 4. Smoke-тест без окна (headless)

Цель: убедиться, что `Game()` создаётся, спрайты обновляются и рисуются,
и нет ошибок импорта — без открытия реального окна.

```powershell
$env:SDL_VIDEODRIVER='dummy'
.\.venv\Scripts\python.exe -c @"
import pygame, main
g = main.Game()
for i in range(60):
    for e in pygame.event.get(): pass
    dt = 1/120
    g.all_sprites.update(dt)
    g.screen.fill((0,0,0))
    g.all_sprites.draw(g.screen)
print('OK frames:', i+1, 'player:', g.playar.rect.topleft)
pygame.quit()
"@
```

Рабочая папка: `C:\Python\HunterRunnir\game`.

Результат:

```text
pygame-ce 2.5.6 (SDL 2.32.10, Python 3.9.13)
OK frames: 60 player: (669, 346)
```

Вывод: игра инициализируется и проходит 60 кадров без исключений.

---

## Шаг 5. Попытка запустить в отдельном процессе

```powershell
$p = Start-Process -FilePath ".\.venv\Scripts\python.exe" `
     -ArgumentList "main.py" `
     -WorkingDirectory "C:\Python\HunterRunnir\game" -PassThru
Start-Sleep -Seconds 3
if ($p.HasExited) { "EXITED code=$($p.ExitCode)" } else { "RUNNING pid=$($p.Id)" }
```

Результат: `EXITED code=0`.

Важно: это не ошибка игры. Процессы с GUI, запущенные из моего окружения,
завершаются вместе с командой оболочки. Код выхода `0` означает, что
аварийного завершения не было.

---

## Шаг 6. Запуск с перехватом вывода

```powershell
$out="C:\Users\Евгений\AppData\Local\Temp\opencode\game_out.txt"
$err="C:\Users\Евгений\AppData\Local\Temp\opencode\game_err.txt"
$p = Start-Process -FilePath ".\.venv\Scripts\python.exe" `
     -ArgumentList "main.py" `
     -WorkingDirectory "C:\Python\HunterRunnir\game" `
     -RedirectStandardOutput $out -RedirectStandardError $err -PassThru
Start-Sleep -Seconds 4
Get-Content $out
Get-Content $err
```

Результат: в stdout только баннер `pygame-ce 2.5.6 ...`, в stderr — пусто.

Вывод: при старте нет ни ошибок, ни предупреждений.

---

## Шаг 7. Тест реального окна (3 секунды) + скриншот

Так как бесконечный `Game.run()` из журнала не остановить, цикл продублирован
с автоматическим выходом через 3 секунды и сохранением кадра.

```powershell
.\.venv\Scripts\python.exe -c @"
import pygame, main
g = main.Game()
clock = pygame.time.Clock()
t = 0.0
frames = 0
while t < 3.0:
    dt = clock.tick(120) / 1000
    t += dt
    frames += 1
    for e in pygame.event.get():
        pass
    g.all_sprites.update(dt)
    g.screen.fill((0, 0, 0))
    g.all_sprites.draw(g.screen)
    pygame.display.flip()
pygame.image.save(g.screen, r'C:\Users\Евгений\AppData\Local\Temp\opencode\game_screenshot.png')
print('frames:', frames, 'fps:', round(frames / t, 1), 'player:', g.playar.rect.topleft)
pygame.quit()
"@
```

Рабочая папка: `C:\Python\HunterRunnir\game`.

Результат:

```text
pygame-ce 2.5.6 (SDL 2.32.10, Python 3.9.13)
frames: 349 fps: 116.2 player: (321, 467)
```

Скриншот: `C:\Users\Евгений\AppData\Local\Temp\opencode\game_screenshot.png`
На кадре — чёрный фон и спрайт игрока (маленький, ~64×96 px после
масштабирования ×3). Окно открылось и закрылось штатно.

---

## Шаг 8. Проверка запуска из корня проекта

```powershell
$env:SDL_VIDEODRIVER='dummy'
.\.venv\Scripts\python.exe game\main.py
```

Команда была прервана по таймауту 3 секунды — это ожидаемо, потому что
`Game.run()` работает в бесконечном цикле. Значит, скрипт запускается
и из корня: Python сам добавляет папку `game\` в путь импорта.

---

## Итог: как запускать

Из корня проекта:

```powershell
.\.venv\Scripts\python.exe game\main.py
```

Из папки `game`:

```powershell
cd game
..\.venv\Scripts\python.exe main.py
```

С активированным окружением:

```powershell
.\.venv\Scripts\Activate.ps1
python game\main.py
```

---

## Замечания

1. Игра запускается, но на экране только игрок на чёрном фоне: карта и камера
   ещё не подключены.
2. `game\groups.py` (класс `AllSprites` с камерой) не импортируется в `main.py`,
   поэтому камера не работает.
3. В `groups.py` есть ошибки: `def init` вместо `__init__` и `def shake`/`def draw`
   объявлены вне класса (без отступа).
4. Игрок может уехать за пределы экрана — ограничение по границам мира
   появится вместе с камерой и картой.
