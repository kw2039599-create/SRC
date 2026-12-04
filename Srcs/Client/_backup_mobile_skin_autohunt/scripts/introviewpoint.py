#
# The 3D background of the login screens: one table of viewpoints for PC and mobile.
#
# PC shows VIEWPOINTS[0] every time, exactly like before (set RANDOM_ON_PC = 1 to let PC choose at
# random too). Mobile chooses one at random on every start of the game - never the one of the start
# before - and keeps it until the game is closed, so going login -> characters -> login does not load
# another map.
#
#	x, y	: global map coordinates the camera looks at (the place the client warps to)
#	dis		: camera distance, pit : camera pitch, rot : camera rotation, height : height of the
#			  looked-at point above the ground
#	rotRandom : 1 = the rotation is chosen at random too (0..359)
#
# To add a view: stand on the place in the game, read the coordinates (the big number pair of the
# position, x and y times 100) and add a line. To remove one: delete its line (keep the first).
#

import os
import app

IS_MOBILE = bool(getattr(app, "ENABLE_OPENGL", 0))
RANDOM_ON_PC = 0
STATE_FILE = "UserData/intro_view.cfg"

VIEWPOINTS = (
	# the original view of the PC login (Cape Dragon Head): never changed
	{ 'x' : 1085800, 'y' : 1777300, 'dis' : 2500.0, 'pit' : 5.0, 'rot' : 80.0, 'height' : 300.0, 'snow' : 0 },
	# the village squares (first and second village of the three empires), seen from a little above
	{ 'x' : 469300, 'y' : 964200, 'dis' : 2600.0, 'pit' : 14.0, 'rot' : 0.0, 'height' : 450.0, 'snow' : 0, 'rotRandom' : 1 },
	{ 'x' : 55700, 'y' : 157900, 'dis' : 2600.0, 'pit' : 14.0, 'rot' : 0.0, 'height' : 450.0, 'snow' : 0, 'rotRandom' : 1 },
	{ 'x' : 969600, 'y' : 278400, 'dis' : 2600.0, 'pit' : 14.0, 'rot' : 0.0, 'height' : 450.0, 'snow' : 0, 'rotRandom' : 1 },
	{ 'x' : 360800, 'y' : 877600, 'dis' : 2600.0, 'pit' : 14.0, 'rot' : 0.0, 'height' : 450.0, 'snow' : 0, 'rotRandom' : 1 },
	{ 'x' : 138500, 'y' : 234900, 'dis' : 2600.0, 'pit' : 14.0, 'rot' : 0.0, 'height' : 450.0, 'snow' : 0, 'rotRandom' : 1 },
	{ 'x' : 863900, 'y' : 246000, 'dis' : 2600.0, 'pit' : 14.0, 'rot' : 0.0, 'height' : 450.0, 'snow' : 0, 'rotRandom' : 1 },
)

_chosen = []		# the view of this start of the game


def _RandInt(count):
	# 0 .. count - 1 from the system's random source (not from a seed that repeats)
	if count <= 1:
		return 0
	try:
		raw = os.urandom(4)
		value = 0
		for ch in raw:
			if not isinstance(ch, int):
				ch = ord(ch)
			value = (value << 8) | ch
		return value % count
	except:
		try:
			return app.GetRandom(0, count - 1)
		except:
			return 0

def _ReadLast():
	try:
		f = open(STATE_FILE, "r")
		text = f.read()
		f.close()
		return int(text.strip())
	except:
		return -1

def _WriteLast(index):
	try:
		if not os.path.exists("UserData"):
			os.makedirs("UserData")
	except:
		pass
	try:
		f = open(STATE_FILE, "w")
		f.write("%d" % index)
		f.close()
	except:
		pass

def Default():
	env = dict(VIEWPOINTS[0])
	env['index'] = 0
	return env

def Pick():
	# the view for this start of the game (the same one on every call until the game is closed)
	if _chosen:
		return dict(_chosen[0])
	if not IS_MOBILE and not RANDOM_ON_PC:
		env = Default()
	else:
		last = _ReadLast()
		candidates = [i for i in xrange(len(VIEWPOINTS)) if i != last]
		if not candidates:
			candidates = [0]
		index = candidates[_RandInt(len(candidates))]
		env = dict(VIEWPOINTS[index])
		env['index'] = index
		if env.get('rotRandom'):
			env['rot'] = float(_RandInt(360))
		_WriteLast(index)
	_chosen.append(env)
	return dict(env)

def UseDefault():
	# the chosen map could not be loaded: stay on the first view for this start of the game
	env = Default()
	del _chosen[:]
	_chosen.append(env)
	return dict(env)
