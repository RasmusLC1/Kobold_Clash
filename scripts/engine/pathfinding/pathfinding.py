from dataclasses import dataclass
from scripts.engine.keys.keys import keys
from .a_star import pathfinding_search
from .flood_fill import flood_distances, label_regions
from .directions import CARDINAL, DIAGONAL
from collections import deque

FLOOR, WALL, LAVA, DOOR, TRAP, BOSS_ROOM = range(6)
CUSTOM_CONVERSION = {FLOOR: 0, WALL: 1, LAVA: 0, DOOR: 0, TRAP: 0, BOSS_ROOM: 0}

# How far (in tiles) an entity may be from an open tile and still be given a path
MAX_SNAP_STEPS = 4

# One rule per map: a tile is passable if the rule returns True
MAP_RULES = {
    keys.standard: lambda t: t.type == keys.floor and not t.trap and not t.touching_wall,
    keys.ignore_lava: lambda t: not t.touching_wall and (
        t.type == keys.floor or keys.lava_env in t.type or keys.fire in t.type),
    keys.void_spawn: lambda t: t.type is not None,
}

# Same rules, but floor next to a wall is allowed. Corridors under three tiles wide
# only exist here, so these are used when the maps above have no route.
NARROW_MAP_RULES = {
    keys.standard: lambda t: t.type == keys.floor and not t.trap,
    keys.ignore_lava: lambda t: t.type == keys.floor or keys.lava_env in t.type or keys.fire in t.type,
    keys.void_spawn: MAP_RULES[keys.void_spawn],
}


@dataclass
class GridMap:
    cells: list          # cells[x][y], 0 = passable
    min_x: int = 0       # tile coordinate of cells[0][0]
    min_y: int = 0

    def to_local(self, pos):
        return (pos[0] - self.min_x, pos[1] - self.min_y)

    def to_tile(self, pos):
        return (pos[0] + self.min_x, pos[1] + self.min_y)


class Pathfinding:
    def __init__(self, game):
        self.game = game
        self.maps = {}
        self.narrow_maps = {}

    # ---- setup ------------------------------------------------------------
    def Clear_Maps(self):
        self.maps.clear()
        self.narrow_maps.clear()

    def Setup_Map_From_Game(self):
        tilemap = self.game.tilemap
        positions = tilemap.Get_Pos()
        xs = [p[0] for p in positions]
        ys = [p[1] for p in positions]
        min_x, min_y = min(xs), min(ys)
        width, height = max(xs) - min_x + 1, max(ys) - min_y + 1

        for rules, maps in ((MAP_RULES, self.maps), (NARROW_MAP_RULES, self.narrow_maps)):
            for name, rule in rules.items():
                cells = [[1] * height for _ in range(width)]
                for x, y in positions:
                    tile = tilemap.Current_Tile((x, y))
                    if tile and rule(tile):
                        cells[x - min_x][y - min_y] = 0
                maps[name] = GridMap(cells, min_x, min_y)

    def Setup_Custom_Map(self, custom_map):
        """custom_map[x][y] uses the FLOOR/WALL/... constants. Origin is (0, 0)."""
        cells = [[CUSTOM_CONVERSION[v] for v in col] for col in custom_map]
        self.maps[keys.custom] = GridMap(cells)

    def Save_Data(self):
        return {"maps": dict(self.maps), "narrow_maps": dict(self.narrow_maps)}

    def Load_Data(self, data):
        self.maps = dict(data["maps"])
        self.narrow_maps = dict(data.get("narrow_maps", {}))  # missing in older saves

    # ---- queries (all in tile coordinates) ------------------------------------
    def Find_Path(self, start, goal, which_map=keys.standard, diagonals=True):
        return self._Search(self.maps[which_map], start, goal, diagonals)

    # Path for a moving entity. Prefers routes clear of walls, then falls back to the
    # narrow map if the entity fits there. Either end may be on a blocked tile, see
    # Nearest_Open_Tile.
    def Find_Entity_Path(self, source, target, which_map=keys.standard, allow_narrow=True):
        source = (source[0], source[1])
        searches = [(self.maps[which_map], True)]
        if allow_narrow and which_map in self.narrow_maps:
            # No diagonals here, they would cut through wall corners
            searches.append((self.narrow_maps[which_map], False))

        for grid, diagonals in searches:
            start = self.Nearest_Open_Tile(source, grid)
            goal = self.Nearest_Open_Tile(target, grid)
            if not start or not goal:
                continue
            path = self._Search(grid, start, goal, diagonals)
            if not path:
                continue
            if start != source:
                path.insert(0, source)  # walk to the open tile first
            return path
        return []

    def _Search(self, grid, start, goal, diagonals):
        local = pathfinding_search(grid.cells, grid.to_local(start), grid.to_local(goal),
                              DIAGONAL if diagonals else CARDINAL)
        return [grid.to_tile(p) for p in local]

    # Closest open tile to pos, or None. Entities can stand on tiles that are blocked
    # in the map, for example floor next to a wall. The search never passes through
    # walls, so the result is on the same side of the wall as pos.
    def Nearest_Open_Tile(self, pos, grid, max_steps=MAX_SNAP_STEPS):
        start = (pos[0], pos[1])
        queue = deque([(start, 0)])
        visited = {start}
        while queue:
            current, steps = queue.popleft()
            if self._Is_Open(grid, current):
                return current
            if steps >= max_steps:
                continue
            for dx, dy in DIAGONAL:
                neighbor = (current[0] + dx, current[1] + dy)
                if neighbor in visited:
                    continue
                visited.add(neighbor)
                tile = self.game.tilemap.Get_Tile(neighbor)
                if tile and not tile.physics:
                    queue.append((neighbor, steps + 1))
        return None

    def _Is_Open(self, grid, pos):
        x, y = grid.to_local(pos)
        return 0 <= x < len(grid.cells) and 0 <= y < len(grid.cells[0]) and grid.cells[x][y] == 0

    def Has_Path(self, start, goal, which_map=keys.standard, diagonals=True):
        return bool(self.Find_Path(start, goal, which_map, diagonals))

    def Flood_Distances(self, start, which_map=keys.standard, diagonals=True, max_steps=None):
        grid = self.maps[which_map]
        dist = flood_distances(grid.cells, grid.to_local(start),
                               DIAGONAL if diagonals else CARDINAL, max_steps)
        return {grid.to_tile(p): d for p, d in dist.items()}

    def Flood_Reachable(self, start, which_map=keys.standard, diagonals=True):
        return set(self.Flood_Distances(start, which_map, diagonals))

    def Label_Regions(self, which_map=keys.standard, diagonals=True):
        grid = self.maps[which_map]
        labels, sizes = label_regions(grid.cells, DIAGONAL if diagonals else CARDINAL)
        return {grid.to_tile(p): r for p, r in labels.items()}, sizes