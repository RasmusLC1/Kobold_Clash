import math

_vector_cache = {}

def _vectors(num_rays, step):
    key = (num_rays, step)
    if key not in _vector_cache:
        _vector_cache[key] = [
            (math.cos(2 * math.pi * j / num_rays) * step,
             math.sin(2 * math.pi * j / num_rays) * step)
            for j in range(num_rays)
        ]
    return _vector_cache[key]

def tiles_in_view(get_tile, ox, oy, radius, num_rays=120, step=0.5,
                  include_blocking=False):
    """Return {tile: distance} for every tile reached by a ray from (ox, oy)."""
    reached = {}
    origin = get_tile((math.floor(ox), math.floor(oy)))
    if origin is not None:
        reached[origin] = 0.0
    max_steps = int(radius / step)
    for dx, dy in _vectors(num_rays, step):
        for i in range(1, max_steps + 1):
            tile = get_tile((math.floor(ox + dx * i), math.floor(oy + dy * i)))
            if tile is None:
                break
            blocked = not tile.translucent
            if blocked and not include_blocking:
                break
            dist = i * step
            if dist < reached.get(tile, float("inf")):
                reached[tile] = dist
            if blocked:
                break
    return reached