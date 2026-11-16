import pygame 
from os.path import join
from os import walk
from pathlib import Path
import random

Window_witdh = 1400
Window_height = 800
Fps = 120
Tile_size = 64

root = Path(__file__).resolve().parent

def assets(*parts):
    return join(root, *parts)

