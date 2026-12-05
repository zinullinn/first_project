"""Start the TSIS 4 Snake game."""
import pygame

from db import Database
from game import SnakeGame


def main():
    database = Database()
    database.initialize()
    SnakeGame(database).run()


if __name__ == "__main__":
    main()
