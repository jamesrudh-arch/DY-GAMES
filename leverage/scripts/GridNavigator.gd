extends Node
class_name GridNavigator
# GridNavigator.gd — Grid-based A* pathfinding (headless-friendly)
# LEVERAGE: CINDER CITY · §9.1 navigation + §5.1 NPC navigation
#
# Godot's NavigationServer3D navmesh baker requires the visual server and
# fails in headless/Xvfb. This grid-based navigator provides reliable
# pathfinding that works everywhere. It's the navigation foundation for
# NPCs: set walkable cells, query paths, NPC follows them.
#
# The grid is a 2D XZ plane at a fixed Y. Obstacles mark cells unwalkable.

var _grid_size: int = 40
var _cell_size: float = 0.5
var _origin: Vector3 = Vector3.ZERO
var _walkable: Dictionary = {}  # "x,z" -> true
var _y_level: float = 0.0

func setup(origin: Vector3, size: int, cell_size: float, y_level: float = 0.0) -> void:
	_origin = origin
	_grid_size = size
	_cell_size = cell_size
	_y_level = y_level
	_walkable.clear()
	# all cells walkable by default
	for x in range(size):
		for z in range(size):
			_walkable["%d,%d" % [x, z]] = true

func set_walkable(x: int, z: int, walkable: bool) -> void:
	_walkable["%d,%d" % [x, z]] = walkable

func is_walkable(x: int, z: int) -> bool:
	return _walkable.get("%d,%d" % [x, z], false)

func world_to_grid(pos: Vector3) -> Vector2i:
	var gx = int((pos.x - _origin.x) / _cell_size) + _grid_size / 2
	var gz = int((pos.z - _origin.z) / _cell_size) + _grid_size / 2
	return Vector2i(gx, gz)

func grid_to_world(gx: int, gz: int) -> Vector3:
	var wx = _origin.x + (gx - _grid_size / 2) * _cell_size
	var wz = _origin.z + (gz - _grid_size / 2) * _cell_size
	return Vector3(wx, _y_level, wz)

func find_path(from: Vector3, to: Vector3) -> Array[Vector3]:
	var start = world_to_grid(from)
	var goal = world_to_grid(to)
	if not is_walkable(start.x, start.y) or not is_walkable(goal.x, goal.y):
		return []
	# A* pathfinding
	var open: Array = [start]
	var came_from: Dictionary = {}
	var g_score: Dictionary = {str(start): 0.0}
	var f_score: Dictionary = {str(start): _heuristic(start, goal)}
	var iterations = 0
	while open.size() > 0 and iterations < 5000:
		iterations += 1
		# find lowest f_score in open
		var current = open[0]
		var current_f = f_score.get(str(current), 999999.0)
		for cell in open:
			var f = f_score.get(str(cell), 999999.0)
			if f < current_f:
				current = cell
				current_f = f
		if current == goal:
			# reconstruct path
			var path: Array[Vector3] = [grid_to_world(current.x, current.y)]
			var c = current
			while str(c) in came_from:
				c = came_from[str(c)]
				path.insert(0, grid_to_world(c.x, c.y))
			return path
		open.erase(current)
		# neighbors (8-directional)
		for dx in [-1, 0, 1]:
			for dy in [-1, 0, 1]:
				if dx == 0 and dy == 0: continue
				var neighbor = Vector2i(current.x + dx, current.y + dy)
				if neighbor.x < 0 or neighbor.x >= _grid_size: continue
				if neighbor.y < 0 or neighbor.y >= _grid_size: continue
				if not is_walkable(neighbor.x, neighbor.y): continue
				# prevent diagonal through corners
				if dx != 0 and dy != 0:
					if not is_walkable(current.x + dx, current.y) or not is_walkable(current.x, current.y + dy):
						continue
				var cost = 1.414 if (dx != 0 and dy != 0) else 1.0
				var tentative_g = g_score.get(str(current), 999999.0) + cost
				if tentative_g < g_score.get(str(neighbor), 999999.0):
					came_from[str(neighbor)] = current
					g_score[str(neighbor)] = tentative_g
					f_score[str(neighbor)] = tentative_g + _heuristic(neighbor, goal)
					if not open.has(neighbor):
						open.append(neighbor)
	return []  # no path found

func _heuristic(a: Vector2i, b: Vector2i) -> float:
	var dx = abs(a.x - b.x)
	var dy = abs(a.y - b.y)
	return (dx + dy) + (1.414 - 2.0) * min(dx, dy)  # octile distance

func mark_obstacle_box(center: Vector3, size: Vector3) -> void:
	# mark cells covered by a box as unwalkable
	var min_x = int((center.x - size.x/2 - _origin.x) / _cell_size) + _grid_size / 2
	var max_x = int((center.x + size.x/2 - _origin.x) / _cell_size) + _grid_size / 2
	var min_z = int((center.z - size.z/2 - _origin.z) / _cell_size) + _grid_size / 2
	var max_z = int((center.z + size.z/2 - _origin.z) / _cell_size) + _grid_size / 2
	for x in range(min_x, max_x + 1):
		for z in range(min_z, max_z + 1):
			if x >= 0 and x < _grid_size and z >= 0 and z < _grid_size:
				set_walkable(x, z, false)
