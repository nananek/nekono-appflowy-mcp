from enum import IntEnum


class ViewLayout(IntEnum):
    Document = 0
    Grid = 1
    Board = 2
    Calendar = 3


class IconType(IntEnum):
    Emoji = 0
    Url = 1
    Icon = 2


class SpacePermission(IntEnum):
    PublicToAll = 0
    Private = 1


class CollabType:
    Document = "document"
    Database = "database"
    DatabaseRow = "database_row"
