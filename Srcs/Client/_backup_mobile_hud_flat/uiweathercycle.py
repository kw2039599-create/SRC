#
# Mobile day / weather cycle (Android / iOS only).
#
# The day lasts 20 real minutes by default (10 to 60, mobile options page). This file decides the
# time of day, the season, the weather and which sky to show; the client
# (CPythonBackground::MobileWeather*) makes every change slow and smooth: skies cross-fade, the
# painted sun / moon follows its path, rain and snow start far away and come closer (with their
# sound), and leave the same way.
#
#  - always on (mobile has no manual night / snow / rain / sky options any more);
#  - weather: clear, cloudy, rain, storm, snow, three levels of fog, wind;
#  - steps aside while the server forces the night, and on maps where weather is not allowed
#    (dungeons, indoor); if something else changes the sky it takes the sky back a little later;
#  - time and weather come from the clock (server time when the device clock is wrong), so they
#    are the same after a teleport or a new login;
#  - the clock and the current weather are shown next to the minimap.
#
# The PC build never imports this file (game.py only calls it when app.ENABLE_OPENGL is set).
#

import app
import background
import constInfo
import systemSetting
import ui
import wndMgr
import localeInfo
import dbg
import time

DAY_MINUTES_KEY = "weatherDayMinutes"		# mobile UI config (per character)
DAY_MINUTES_DEFAULT = 20
DAY_MINUTES_MIN = 10
DAY_MINUTES_MAX = 60

# all timings are given for a one-hour day and scale with the chosen day length
HOUR_DAY_SECONDS = 3600.0
WEATHER_SLOT_GAME_HOURS = 4.0				# a new weather may start every 4 game hours
PHASE_FADE_1H = 100.0						# night -> dawn -> morning ... cross-fades
WEATHER_FADE_1H = 90.0						# clear -> cloudy -> rain ... cross-fades
PRECIP_START_DELAY_1H = 40.0				# rain starts once the sky has begun to darken
PRECIP_RAMP_IN_1H = 120.0					# ... needs this long to come from far away to the player
PRECIP_RAMP_OUT_1H = 80.0					# ... and this long to leave again
PRECIP_LEAVE_BEFORE_END_1H = 100.0			# it leaves this long before the next weather
MIN_FADE_SECONDS = 6.0

TICK_SECONDS = 0.5
RESUME_FADE_SECONDS = 15.0					# coming back after the server night / a dungeon
MANUAL_GRACE_SECONDS = 4.0					# let a curtain / sky change of the game finish first
OVERRIDE_GRACE_SECONDS = 6.0
RETAKE_DELAY_SECONDS = 8.0					# something else changed the sky: take it back after this
RETAKE_MAX_PER_MAP = 3

# snow on the ground (needs CPythonBackground::MobileWeatherSetSnowCover): the ground turns white while
# it snows and melts slowly afterwards; computed from the weather of the last slots, so it is the same
# for everyone and after a teleport / relogin
SNOW_BUILD_SLOTS = 0.5						# steady snowfall: white after half a weather slot (2 game hours)
SNOW_MELT_SLOTS = 0.75						# melting, spring / summer / autumn
SNOW_MELT_SLOTS_WINTER = 2.0				# melting in winter (8 game hours)
SNOW_MELT_SLOTS_COLD_WINTER = 3.0			# snow maps in winter
SNOW_RAIN_MELT_FACTOR = 3.0					# rain washes the snow away faster
SNOW_HISTORY_SLOTS = 8						# how far back the snow cover is worked out
SNOW_REFERENCE_STRENGTH = 0.8				# snowfall strength that gives SNOW_BUILD_SLOTS
SNOW_RESYNC_SECONDS = 30.0					# compare with the client now and then

ENV_INDEX_BASE = 100
SKY_PATH = "skyweathermobile/"
ICON_PATH = "skyweathermobile/icons/"
CLOCK_FILE = "UserData/weather_clock.cfg"

CELESTIAL_SUN = 0
CELESTIAL_MOON = 1
CELESTIAL_FIXED = 2

PRECIP_NONE = 0
PRECIP_RAIN = 1
PRECIP_STORM = 2
PRECIP_SNOW = 3

PROFILE_BY_SKY = 0
PAINTED_FROM_LIGHT = 999.0					# map's own sky: the client takes it from the sky's light

# sky (environment file in skyweathermobile/): (lighting profile, painted light, where it is painted)
SKIES = {
	"night_noapte"          : (1, 1,  -48.1),	# night
	"night_moonglow"        : (1, 1,   -1.7),	# night
	"night_stars"           : (1, 2,   70.5),	# night
	"nightcloudy_month"     : (1, 1,   -1.9),	# night_cloudy
	"nightcloudy_sky"       : (1, 1,  -19.0),	# night_cloudy
	"rainnight_month"       : (2, 1,   -1.9),	# rain_night
	"rainnight_moonglow"    : (2, 1,   -1.7),	# rain_night
	"stormnight_moonglow"   : (3, 1,   -1.7),	# storm_night
	"stormnight_month"      : (3, 1,   -1.9),	# storm_night
	"snownight_noapte"      : (1, 1,  -48.1),	# snow_night
	"snownight_stars"       : (1, 2,   70.5),	# snow_night
	"twilight_blue"         : (4, 0,  -93.5),	# twilight
	"twilight_teal"         : (4, 0,  153.4),	# twilight
	"twilight_deep"         : (4, 0,   -0.1),	# twilight
	"dawn_horizon"          : (4, 0,    2.0),	# dawn
	"dawn_bright"           : (4, 0,  167.2),	# dawn
	"dawn_pink"             : (4, 0,  108.0),	# dawn
	"dawn_mist"             : (4, 0,  -17.1),	# mist
	"morning_summer"        : (4, 0,   -1.3),	# morning
	"morning_haze"          : (4, 0,  -91.6),	# morning
	"morning_blue"          : (4, 0,   -6.9),	# morning
	"day_blueclear"         : (4, 0,  -35.0),	# day
	"day_sunflower"         : (4, 0,  -37.8),	# day
	"day_cape"              : (4, 0,   81.9),	# day
	"day_bluesky"           : (4, 0,   94.0),	# day
	"cloudy_sun"            : (4, 0,   -1.6),	# cloudy
	"cloudy_sky"            : (4, 0,  -41.9),	# cloudy
	"cloudy_white"          : (4, 0,  144.8),	# cloudy
	"overcast_hazy"         : (4, 0,   -1.3),	# overcast
	"golden_evening"        : (4, 0,   -2.2),	# golden
	"golden_yellow"         : (4, 0,  -44.6),	# golden
	"golden_pink"           : (4, 0,   85.7),	# golden
	"golden_haze"           : (4, 0,  -46.0),	# golden
	"sunset_foggy"          : (4, 0,    1.4),	# sunset
	"sunset_orange"         : (4, 0,  -95.4),	# sunset
	"sunset_pastel"         : (4, 0, -136.3),	# sunset
	"sunset_storm"          : (4, 0,   -0.3),	# sunset
	"dusk_sunset"           : (4, 0,    1.8),	# dusk
	"rain_day"              : (2, 2,    0.1),	# rain
	"rain_mist"             : (2, 2,  -17.1),	# rain
	"storm_overcast"        : (3, 0,   -4.8),	# storm
	"storm_dark"            : (3, 2, -148.2),	# storm
	"storm_purple"          : (3, 2,   -5.1),	# storm
	"snow_dragon"           : (4, 0,  -12.0),	# snow
	"snow_white"            : (4, 0,  144.8),	# snow
	"snow_hazy"             : (4, 0,   -1.3),	# snow
}

SKY_ORDER = (
	"night_noapte",
	"night_moonglow",
	"night_stars",
	"nightcloudy_month",
	"nightcloudy_sky",
	"rainnight_month",
	"rainnight_moonglow",
	"stormnight_moonglow",
	"stormnight_month",
	"snownight_noapte",
	"snownight_stars",
	"twilight_blue",
	"twilight_teal",
	"twilight_deep",
	"dawn_horizon",
	"dawn_bright",
	"dawn_pink",
	"dawn_mist",
	"morning_summer",
	"morning_haze",
	"morning_blue",
	"day_blueclear",
	"day_sunflower",
	"day_cape",
	"day_bluesky",
	"cloudy_sun",
	"cloudy_sky",
	"cloudy_white",
	"overcast_hazy",
	"golden_evening",
	"golden_yellow",
	"golden_pink",
	"golden_haze",
	"sunset_foggy",
	"sunset_orange",
	"sunset_pastel",
	"sunset_storm",
	"dusk_sunset",
	"rain_day",
	"rain_mist",
	"storm_overcast",
	"storm_dark",
	"storm_purple",
	"snow_dragon",
	"snow_white",
	"snow_hazy",
)

# times of day (game hour it starts at)
PHASES = (
	(0.0, "night"),
	(4.8, "dawn"),
	(6.3, "morning"),
	(8.0, "day"),
	(16.0, "golden"),
	(17.4, "sunset"),
	(18.4, "dusk"),
	(19.4, "night"),
)
PHASE_INDEX = {"night" : 0, "dawn" : 1, "morning" : 2, "day" : 3, "golden" : 4, "sunset" : 5, "dusk" : 6}

WEATHER_CLEAR = "clear"
WEATHER_CLOUDY = "cloudy"
WEATHER_RAIN = "rain"
WEATHER_STORM = "storm"
WEATHER_SNOW = "snow"
WEATHER_MIST = "mist"				# light fog
WEATHER_FOG = "fog"					# fog
WEATHER_HEAVY_FOG = "heavyfog"		# heavy fog, right in front of the player
WEATHER_WINDY = "windy"
WEATHER_SALT = {WEATHER_CLEAR : 3, WEATHER_CLOUDY : 5, WEATHER_RAIN : 7, WEATHER_STORM : 11, WEATHER_SNOW : 13,
	WEATHER_MIST : 19, WEATHER_FOG : 23, WEATHER_HEAVY_FOG : 37, WEATHER_WINDY : 41}

CLIMATE_TEMPERATE = 0
CLIMATE_SNOW = 1
CLIMATE_DRY = 2

SEASON_WINTER = 0
SEASON_SPRING = 1
SEASON_SUMMER = 2
SEASON_AUTUMN = 3

# chance of each weather when a new weather starts (rain and snow are rare, except snow in winter)
WEATHER_CHANCES = {
	CLIMATE_TEMPERATE : {
		SEASON_WINTER : ((WEATHER_CLEAR, 0.36), (WEATHER_CLOUDY, 0.24), (WEATHER_SNOW, 0.20), (WEATHER_MIST, 0.04), (WEATHER_FOG, 0.04), (WEATHER_HEAVY_FOG, 0.02), (WEATHER_WINDY, 0.05), (WEATHER_RAIN, 0.03), (WEATHER_STORM, 0.02)),
		SEASON_SPRING : ((WEATHER_CLEAR, 0.46), (WEATHER_CLOUDY, 0.26), (WEATHER_MIST, 0.04), (WEATHER_FOG, 0.03), (WEATHER_HEAVY_FOG, 0.01), (WEATHER_WINDY, 0.06), (WEATHER_RAIN, 0.10), (WEATHER_STORM, 0.04)),
		SEASON_SUMMER : ((WEATHER_CLEAR, 0.60), (WEATHER_CLOUDY, 0.21), (WEATHER_MIST, 0.02), (WEATHER_FOG, 0.01), (WEATHER_WINDY, 0.05), (WEATHER_RAIN, 0.07), (WEATHER_STORM, 0.04)),
		SEASON_AUTUMN : ((WEATHER_CLEAR, 0.40), (WEATHER_CLOUDY, 0.28), (WEATHER_MIST, 0.05), (WEATHER_FOG, 0.05), (WEATHER_HEAVY_FOG, 0.02), (WEATHER_WINDY, 0.07), (WEATHER_RAIN, 0.09), (WEATHER_STORM, 0.04)),
	},
	CLIMATE_SNOW : {
		SEASON_WINTER : ((WEATHER_CLEAR, 0.30), (WEATHER_CLOUDY, 0.25), (WEATHER_SNOW, 0.33), (WEATHER_FOG, 0.05), (WEATHER_HEAVY_FOG, 0.02), (WEATHER_WINDY, 0.05)),
		SEASON_SPRING : ((WEATHER_CLEAR, 0.40), (WEATHER_CLOUDY, 0.30), (WEATHER_SNOW, 0.18), (WEATHER_FOG, 0.05), (WEATHER_WINDY, 0.07)),
		SEASON_SUMMER : ((WEATHER_CLEAR, 0.46), (WEATHER_CLOUDY, 0.30), (WEATHER_SNOW, 0.13), (WEATHER_FOG, 0.04), (WEATHER_WINDY, 0.07)),
		SEASON_AUTUMN : ((WEATHER_CLEAR, 0.40), (WEATHER_CLOUDY, 0.30), (WEATHER_SNOW, 0.18), (WEATHER_FOG, 0.05), (WEATHER_WINDY, 0.07)),
	},
	CLIMATE_DRY : {
		SEASON_WINTER : ((WEATHER_CLEAR, 0.58), (WEATHER_CLOUDY, 0.30), (WEATHER_WINDY, 0.12)),
		SEASON_SPRING : ((WEATHER_CLEAR, 0.66), (WEATHER_CLOUDY, 0.22), (WEATHER_WINDY, 0.12)),
		SEASON_SUMMER : ((WEATHER_CLEAR, 0.72), (WEATHER_CLOUDY, 0.16), (WEATHER_WINDY, 0.12)),
		SEASON_AUTUMN : ((WEATHER_CLEAR, 0.66), (WEATHER_CLOUDY, 0.22), (WEATHER_WINDY, 0.12)),
	},
}
WEATHER_KEEP_CHANCE = 0.35		# a weather often lasts longer than one slot (a weather front)

# (precipitation type, strength, lighter strength used now and then)
PRECIP_OF_WEATHER = {
	WEATHER_RAIN	: (PRECIP_RAIN, 0.75, 0.5),
	WEATHER_STORM	: (PRECIP_STORM, 1.0, 0.85),
	WEATHER_SNOW	: (PRECIP_SNOW, 0.8, 0.5),
}

# how thick the fog of each weather is: 0 = the game's normal fog, 0.35 light, 0.65 fog, 1.0 heavy
FOG_OF_WEATHER = {
	WEATHER_MIST		: 0.35,
	WEATHER_FOG			: 0.65,
	WEATHER_HEAVY_FOG	: 1.0,
	WEATHER_RAIN		: 0.12,
	WEATHER_STORM		: 0.25,
	WEATHER_SNOW		: 0.22,
}
# wind strength of each weather: 0.5 = calm ... 1.0 = strong (rain and storm bring their own wind)
WIND_CALM = 0.5
WIND_OF_WEATHER = {
	WEATHER_WINDY		: 0.88,
	WEATHER_CLOUDY		: 0.56,
	WEATHER_SNOW		: 0.6,
}
WIND_STRONG = 1.0					# now and then a windy weather is a strong wind

# (phase, weather) -> list of (sky or None for the map's own sky, sky tint, sun visibility)
N = (1.0, 1.0, 1.0)
STATE_TABLE = {
	WEATHER_CLEAR : {
		"night"		: (("night_noapte", N, 0.35), ("night_moonglow", N, 0.35), ("night_stars", N, 0.25)),
		"dawn"		: (("dawn_horizon", N, 0.85), ("dawn_bright", N, 0.9), ("dawn_pink", N, 0.9), ("twilight_blue", N, 0.6)),
		"morning"	: (("morning_summer", N, 1.0), ("morning_haze", N, 0.95), ("morning_blue", N, 1.0)),
		"day"		: ((None, N, 1.0), (None, N, 1.0), ("day_blueclear", N, 1.0), ("day_sunflower", N, 1.0), ("day_cape", N, 1.0), ("day_bluesky", N, 1.0)),
		"golden"	: (("golden_evening", N, 1.0), ("golden_yellow", N, 1.0), ("golden_pink", N, 1.0), ("golden_haze", N, 0.9)),
		"sunset"	: (("sunset_foggy", N, 0.9), ("sunset_orange", N, 0.95), ("sunset_pastel", N, 0.9)),
		"dusk"		: (("dusk_sunset", N, 0.6), ("twilight_blue", N, 0.5), ("twilight_teal", N, 0.5), ("twilight_deep", N, 0.4)),
	},
	WEATHER_CLOUDY : {
		"night"		: (("nightcloudy_month", N, 0.25), ("nightcloudy_sky", N, 0.25)),
		"dawn"		: (("dawn_mist", N, 0.4), ("overcast_hazy", (0.9, 0.86, 0.86), 0.45), ("dawn_bright", (0.85, 0.85, 0.88), 0.5)),
		"morning"	: (("cloudy_sun", N, 0.65), ("cloudy_sky", N, 0.65), ("overcast_hazy", N, 0.5)),
		"day"		: (("cloudy_sun", N, 0.65), ("cloudy_sky", N, 0.65), ("cloudy_white", N, 0.6), ("overcast_hazy", N, 0.45)),
		"golden"	: (("cloudy_white", (1.0, 0.93, 0.84), 0.6), ("cloudy_sun", (1.0, 0.92, 0.82), 0.6), ("golden_haze", (0.92, 0.9, 0.88), 0.5)),
		"sunset"	: (("sunset_storm", N, 0.6), ("sunset_foggy", (0.85, 0.82, 0.82), 0.5)),
		"dusk"		: (("twilight_deep", N, 0.3), ("dusk_sunset", (0.85, 0.85, 0.88), 0.4)),
	},
	WEATHER_RAIN : {
		"night"		: (("rainnight_month", N, 0.12), ("rainnight_moonglow", (0.7, 0.7, 0.75), 0.12)),
		"dawn"		: (("rain_mist", N, 0.15), ("rain_day", (0.72, 0.72, 0.78), 0.2)),
		"morning"	: (("rain_day", N, 0.25), ("rain_mist", N, 0.2)),
		"day"		: (("rain_day", N, 0.25), ("rain_mist", N, 0.2)),
		"golden"	: (("rain_day", (0.92, 0.87, 0.82), 0.25),),
		"sunset"	: (("rain_day", (0.72, 0.64, 0.62), 0.2), ("sunset_storm", (0.75, 0.72, 0.72), 0.25)),
		"dusk"		: (("rainnight_month", N, 0.12), ("rainnight_moonglow", (0.7, 0.7, 0.75), 0.12)),
	},
	WEATHER_STORM : {
		"night"		: (("stormnight_moonglow", N, 0.1), ("stormnight_month", N, 0.08)),
		"dawn"		: (("storm_dark", N, 0.1), ("storm_overcast", (0.6, 0.6, 0.66), 0.1)),
		"morning"	: (("storm_overcast", (0.8, 0.8, 0.85), 0.15), ("storm_dark", N, 0.12), ("storm_purple", N, 0.12)),
		"day"		: (("storm_overcast", (0.8, 0.8, 0.85), 0.15), ("storm_dark", N, 0.12), ("storm_purple", N, 0.12)),
		"golden"	: (("storm_overcast", (0.86, 0.8, 0.76), 0.15), ("storm_dark", N, 0.12)),
		"sunset"	: (("sunset_storm", (0.7, 0.62, 0.6), 0.15), ("storm_dark", (0.85, 0.75, 0.72), 0.1)),
		"dusk"		: (("stormnight_moonglow", N, 0.1), ("stormnight_month", N, 0.08)),
	},
	WEATHER_SNOW : {
		"night"		: (("snownight_noapte", N, 0.3), ("snownight_stars", N, 0.25)),
		"dawn"		: (("snow_dragon", (0.82, 0.76, 0.82), 0.45), ("snow_hazy", (0.85, 0.8, 0.84), 0.4)),
		"morning"	: (("snow_dragon", N, 0.55), ("snow_white", N, 0.5), ("snow_hazy", N, 0.45)),
		"day"		: (("snow_dragon", N, 0.55), ("snow_white", N, 0.5), ("snow_hazy", N, 0.45)),
		"golden"	: (("snow_dragon", (1.0, 0.92, 0.86), 0.5), ("snow_white", (1.0, 0.93, 0.86), 0.5)),
		"sunset"	: (("snow_dragon", (0.9, 0.76, 0.72), 0.45), ("snow_hazy", (0.9, 0.8, 0.76), 0.4)),
		"dusk"		: (("snownight_noapte", N, 0.3), ("snownight_stars", N, 0.25)),
	},
}

# fog: grey skies whose horizon has the colour of the fog; the thicker the fog, the dimmer the sky and the sun
FOG_SKIES = {
	"night"		: ("nightcloudy_month", "nightcloudy_sky"),
	"dawn"		: ("dawn_mist", "overcast_hazy"),
	"morning"	: ("overcast_hazy", "rain_day", "dawn_mist"),
	"day"		: ("overcast_hazy", "rain_day"),
	"golden"	: ("overcast_hazy", "rain_day"),
	"sunset"	: ("sunset_foggy", "overcast_hazy"),
	"dusk"		: ("twilight_deep", "nightcloudy_sky"),
}
FOG_PHASE_TINT = {"golden" : (1.0, 0.93, 0.86), "sunset" : (1.0, 0.9, 0.84)}

def _MakeFogTable(brightness, sunVisibility):
	table = {}
	for phase, skies in FOG_SKIES.items():
		warm = FOG_PHASE_TINT.get(phase, (1.0, 1.0, 1.0))
		tint = (brightness * warm[0], brightness * warm[1], brightness * warm[2])
		visibility = sunVisibility
		if phase in ("night", "dusk"):
			visibility = sunVisibility * 0.5
		table[phase] = tuple([(sky, tint, visibility) for sky in skies])
	return table

STATE_TABLE[WEATHER_MIST] = _MakeFogTable(1.0, 0.45)
STATE_TABLE[WEATHER_FOG] = _MakeFogTable(0.93, 0.3)
STATE_TABLE[WEATHER_HEAVY_FOG] = _MakeFogTable(0.86, 0.15)
STATE_TABLE[WEATHER_WINDY] = STATE_TABLE[WEATHER_CLOUDY]		# wind comes with a cloudy sky

# names shown under the clock (cp1256)
PHASE_LABEL = {
	"night"		: "\xe1\xed\xe1",
	"dawn"		: "\xdd\xcc\xd1",
	"morning"	: "\xd5\xc8\xc7\xcd",
	"day"		: "\xe3\xd4\xe3\xd3",
	"golden"	: "\xda\xd5\xd1",
	"sunset"	: "\xdb\xd1\xe6\xc8",
	"dusk"		: "\xd4\xdd\xde",
}
WEATHER_LABEL = {
	WEATHER_CLOUDY	: "\xdb\xc7\xc6\xe3",
	WEATHER_RAIN	: "\xe3\xe3\xd8\xd1",
	WEATHER_STORM	: "\xda\xc7\xd5\xdd\xc9",
	WEATHER_SNOW	: "\xcb\xe1\xe6\xcc",
	WEATHER_MIST	: "\xd6\xc8\xc7\xc8 \xce\xdd\xed\xdd",
	WEATHER_FOG		: "\xd6\xc8\xc7\xc8",
	WEATHER_HEAVY_FOG : "\xd6\xc8\xc7\xc8 \xdf\xcb\xed\xdd",
	WEATHER_WINDY	: "\xd1\xed\xc7\xcd",
}

def _GetIconSet(phase, weather):
	if weather == WEATHER_RAIN:
		return "rain"
	if weather == WEATHER_STORM:
		return "storm"
	if weather == WEATHER_SNOW:
		return "snow"
	if weather in (WEATHER_MIST, WEATHER_FOG, WEATHER_HEAVY_FOG):
		return "fog"
	if weather == WEATHER_WINDY:
		return "wind"
	if phase == "night":
		if weather == WEATHER_CLOUDY:
			return "cloudy_night"
		return "moon"
	if weather == WEATHER_CLOUDY:
		if phase == "dusk":
			return "cloudy_night"
		return "cloudy_day"
	if phase == "dawn":
		return "dawn"
	if phase in ("sunset", "dusk"):
		return "dusk"
	return "sun"

def _GetLabel(phase, weather):
	return WEATHER_LABEL.get(weather, PHASE_LABEL.get(phase, ""))

def _Rand01(n, salt):
	x = (int(n) * 2654435761 + int(salt) * 40503 + 0x9e3779b9) & 0xffffffff
	x ^= (x >> 16)
	x = (x * 0x45d9f3b) & 0xffffffff
	x ^= (x >> 16)
	x = (x * 0x45d9f3b) & 0xffffffff
	x ^= (x >> 16)
	return x / 4294967296.0

def _GetClimate(mapName):
	name = (mapName or "").lower()
	if name.find("snow") >= 0:
		return CLIMATE_SNOW
	for key in ("desert", "flame", "fire", "sandsea"):
		if name.find(key) >= 0:
			return CLIMATE_DRY
	return CLIMATE_TEMPERATE

def _GetSeason(now):
	try:
		month = time.gmtime(now)[1]
	except:
		return SEASON_WINTER
	if month in (12, 1, 2):
		return SEASON_WINTER
	if month in (3, 4, 5):
		return SEASON_SPRING
	if month in (6, 7, 8):
		return SEASON_SUMMER
	return SEASON_AUTUMN

def _PickWeather(slot, climate, season):
	r = _Rand01(slot, 7 + climate * 131)
	acc = 0.0
	table = WEATHER_CHANCES[climate][season]
	for weather, chance in table:
		acc += chance
		if r < acc:
			return weather
	return table[0][0]

def _GetWeather(slot, climate, season, depth = 0):
	# a weather front: the slot keeps the weather of the slot before now and then
	start = slot
	kept = 0
	while kept < 6 and _Rand01(start, 91) < WEATHER_KEEP_CHANCE:
		start -= 1
		kept += 1
	weather = _PickWeather(start, climate, season)
	if weather == WEATHER_STORM:
		if kept > 0:
			weather = WEATHER_RAIN			# a storm calms down into rain
		elif depth < 2 and _GetWeather(slot - 1, climate, season, depth + 1) == WEATHER_CLEAR:
			weather = WEATHER_RAIN			# and does not come out of a clear sky
	return weather

def _GetPhase(hour):
	phase = PHASES[0][1]
	for startHour, name in PHASES:
		if hour >= startHour:
			phase = name
	return phase

def _GetCelestialAzimuth(hour):
	sunAz = 90.0 - (hour - 6.0) * 15.0
	moonAz = 90.0 - ((hour - 19.0) % 24.0) * 15.0
	return (sunAz, moonAz)

def _GetMobileCfg():
	try:
		if hasattr(constInfo, "LoadMobileUIConfig"):
			cfg = constInfo.LoadMobileUIConfig()
			if isinstance(cfg, dict):
				return cfg
	except:
		pass
	return {}

def GetDayMinutes():
	try:
		minutes = int(round(float(_GetMobileCfg().get(DAY_MINUTES_KEY, DAY_MINUTES_DEFAULT))))
	except:
		minutes = DAY_MINUTES_DEFAULT
	return max(DAY_MINUTES_MIN, min(DAY_MINUTES_MAX, minutes))


class WeatherClock(object):
	# Real time used by the cycle. The device clock is smooth and survives teleports and new logins;
	# if it is clearly wrong, the difference to the server clock is used (and remembered).
	def __init__(self):
		self.skew = 0.0
		self.checked = False
		try:
			f = open(CLOCK_FILE, "r")
			value = float(f.read().strip())
			f.close()
			if abs(value) < 10 * 365 * 86400:
				self.skew = value
		except:
			pass

	def Now(self):
		return time.time() + self.skew

	def Sync(self):
		try:
			server = app.GetGlobalTimeStamp()
		except:
			return
		if server < 1000000000:
			return
		skew = float(server) - time.time()
		if abs(skew) < 120.0:
			skew = 0.0						# the device clock is fine: keep it (it is smooth)
		if abs(skew - self.skew) < 60.0:
			return
		self.skew = skew
		try:
			f = open(CLOCK_FILE, "w")
			f.write("%.1f" % skew)
			f.close()
		except:
			pass

_g_clock = None

def _GetClock():
	global _g_clock
	if not _g_clock:
		_g_clock = WeatherClock()
	return _g_clock

def IsSupported():
	if not getattr(app, "ENABLE_OPENGL", 0):
		return False
	for name in ("MobileWeatherTransition", "MobileWeatherSetCelestialAzimuth", "MobileWeatherSetPrecipitation",
		"MobileWeatherRelease", "MobileWeatherGetInfo"):
		if not hasattr(background, name):
			return False
	return True

def _GetSuspendReason():
	if getattr(constInfo, "MOBILE_WEATHER_SERVER_DARK", False):
		return "server"
	try:
		if systemSetting.GetNightModeOption():
			return "night"
	except:
		pass
	try:
		if hasattr(systemSetting, "GetRainModeOption") and systemSetting.GetRainModeOption():
			return "rain"
	except:
		pass
	if getattr(constInfo, "WEATHER_SLIDER_INDEX", 0) > 0:
		return "slider"
	return ""

def ResetManualWeatherOptions():
	# mobile: the weather is always automatic; clear what the old night / snow / rain options saved
	changed = False
	try:
		if systemSetting.GetNightModeOption():
			systemSetting.SetNightModeOption(0)
			background.SetNightModeOption(0)
			changed = True
	except:
		pass
	try:
		if hasattr(systemSetting, "GetSnowModeOption") and systemSetting.GetSnowModeOption():
			systemSetting.SetSnowModeOption(0)
			background.SetSnowModeOption(0)
			background.EnableSnowMode(0)
			changed = True
	except:
		pass
	try:
		rainOn = hasattr(systemSetting, "GetRainModeOption") and systemSetting.GetRainModeOption()
		if rainOn or getattr(constInfo, "RAIN_MODE_LEVEL", 0) > 0:
			if hasattr(systemSetting, "SetRainModeOption"):
				systemSetting.SetRainModeOption(False)
			if hasattr(systemSetting, "SetRainLevel"):
				systemSetting.SetRainLevel(0)
			background.SetRainLevel(0)
			background.EnableSnowMode(0)
			constInfo.RAIN_MODE_LEVEL = 0
			changed = True
	except:
		pass
	constInfo.WEATHER_SLIDER_INDEX = 0
	if changed:
		try:
			systemSetting.SaveConfig()
		except:
			pass

def _HasSnowCover():
	return hasattr(background, "MobileWeatherSetSnowCover") and hasattr(background, "MobileWeatherGetSnowCover")

def _DisableGameSnowGround():
	# the cycle draws the snow cover itself (slowly appearing / melting); the game's own snow option
	# swaps every terrain texture at once, so it is kept off on mobile
	try:
		if not systemSetting.GetSnowTextureModeOption():
			return
		systemSetting.SetSnowTextureModeOption(0)
		background.SetSnowTextureModeOption(0)
		background.EnableSnowTextureMode()
		systemSetting.SaveConfig()
	except:
		pass

def _GetPrecipWindow(slot, climate, season, slotSeconds, scaled):
	# rain / snow of one weather slot: (kind, strength, start, end) in seconds from the slot start, or None.
	# It starts after the sky has begun to change and leaves before the next weather (unless the next
	# slot has the same rain / snow).
	weather = _GetWeather(slot, climate, season)
	if weather not in PRECIP_OF_WEATHER:
		return None
	kind, strength, lighter = PRECIP_OF_WEATHER[weather]
	if _Rand01(slot, 29) < 0.35:
		strength = lighter
	prevKind = PRECIP_OF_WEATHER.get(_GetWeather(slot - 1, climate, season), (PRECIP_NONE, 0.0, 0.0))[0]
	nextKind = PRECIP_OF_WEATHER.get(_GetWeather(slot + 1, climate, season), (PRECIP_NONE, 0.0, 0.0))[0]
	startAt = 0.0 if prevKind == kind else scaled(PRECIP_START_DELAY_1H)
	endAt = slotSeconds if nextKind == kind else slotSeconds - scaled(PRECIP_LEAVE_BEFORE_END_1H)
	if endAt <= startAt:
		return None
	return (kind, strength, startAt, endAt)

def _GetSnowRates(climate, season, slotSeconds):
	if season == SEASON_WINTER:
		meltSlots = SNOW_MELT_SLOTS_COLD_WINTER if climate == CLIMATE_SNOW else SNOW_MELT_SLOTS_WINTER
	else:
		meltSlots = SNOW_MELT_SLOTS
	build = 1.0 / (slotSeconds * SNOW_BUILD_SLOTS)
	melt = 1.0 / (slotSeconds * meltSlots)
	return (build, melt)

def _GetSnowPart(kind, strength, build, melt):
	# -> (target, change per second) while this kind of weather lasts
	if kind == PRECIP_SNOW:
		return (1.0, build * max(0.2, strength / SNOW_REFERENCE_STRENGTH))
	if kind in (PRECIP_RAIN, PRECIP_STORM):
		return (0.0, melt * SNOW_RAIN_MELT_FACTOR)
	return (0.0, melt)

def _GetSnowMode(now, climate, season, slotSeconds, scaled):
	# what the snow cover does right now: (target 0 / 1, change per second); cheap, one slot only
	if climate == CLIMATE_DRY:
		return (0.0, 1.0)
	build, melt = _GetSnowRates(climate, season, slotSeconds)
	slot = int(now // slotSeconds)
	window = _GetPrecipWindow(slot, climate, season, slotSeconds, scaled)
	if window:
		kind, strength, startAt, endAt = window
		if startAt <= now - slot * slotSeconds < endAt:
			return _GetSnowPart(kind, strength, build, melt)
	return _GetSnowPart(PRECIP_NONE, 0.0, build, melt)

def _GetSnowCover(now, climate, season, slotSeconds, scaled):
	# how much snow lies now (0..1): the weather of the last slots played through
	if climate == CLIMATE_DRY:
		return 0.0
	build, melt = _GetSnowRates(climate, season, slotSeconds)
	slot = int(now // slotSeconds)
	cover = 0.0
	for s in xrange(slot - SNOW_HISTORY_SLOTS, slot + 1):
		base = s * slotSeconds
		window = _GetPrecipWindow(s, climate, season, slotSeconds, scaled)
		if window:
			kind, strength, startAt, endAt = window
			parts = ((0.0, startAt, PRECIP_NONE, 0.0), (startAt, endAt, kind, strength), (endAt, slotSeconds, PRECIP_NONE, 0.0))
		else:
			parts = ((0.0, slotSeconds, PRECIP_NONE, 0.0),)
		for (t0, t1, kind, strength) in parts:
			t0 += base
			t1 += base
			if t0 >= now:
				break
			target, rate = _GetSnowPart(kind, strength, build, melt)
			dt = min(t1, now) - t0
			if target > 0.0:
				cover = min(1.0, cover + rate * dt)
			else:
				cover = max(0.0, cover - rate * dt)
	return cover

def ApplySeasonGround(now):
	if _HasSnowCover():
		_DisableGameSnowGround()
		return
	# older client without the snow cover: snow-covered ground in winter (the game swaps the terrain
	# textures on maps that have them)
	winter = (_GetSeason(now) == SEASON_WINTER)
	try:
		current = bool(systemSetting.GetSnowTextureModeOption())
	except:
		return
	if current == winter:
		return
	try:
		systemSetting.SetSnowTextureModeOption(winter)
		background.SetSnowTextureModeOption(winter)
		background.EnableSnowTextureMode()
		systemSetting.SaveConfig()
	except:
		pass


class WeatherClockWidget(ui.Window):
	WIDTH = 112
	HEIGHT = 34
	FRAME_COUNT = 8
	FRAME_SECONDS = 0.22		# each picture melts into the next one: a smooth loop of 1.8 s
	SET_FADE_SECONDS = 1.5		# a new weather picture fades in

	def __init__(self):
		ui.Window.__init__(self)
		self.AddFlag("not_pick")
		self.SetSize(self.WIDTH, self.HEIGHT)

		self.plate = ui.ImageBox()
		self.plate.SetParent(self)
		self.plate.AddFlag("not_pick")
		self.plate.LoadImage(ICON_PATH + "clock_plate.tga")
		self.plate.Show()

		self.iconBack = ui.ImageBox()
		self.iconBack.SetParent(self)
		self.iconBack.AddFlag("not_pick")
		self.iconBack.Show()

		self.iconFront = ui.ImageBox()
		self.iconFront.SetParent(self)
		self.iconFront.AddFlag("not_pick")
		self.iconFront.Show()

		self.timeText = ui.TextLine()
		self.timeText.SetParent(self)
		self.timeText.AddFlag("not_pick")
		if hasattr(localeInfo, "UI_DEF_FONT_LARGE"):
			self.timeText.SetFontName(localeInfo.UI_DEF_FONT_LARGE)
		self.timeText.SetHorizontalAlignCenter()
		self.timeText.SetOutline()
		self.timeText.SetPackedFontColor(0xfff6e7c1)
		self.timeText.Show()

		self.nameText = ui.TextLine()
		self.nameText.SetParent(self)
		self.nameText.AddFlag("not_pick")
		self.nameText.SetHorizontalAlignCenter()
		self.nameText.SetOutline()
		self.nameText.SetPackedFontColor(0xffc9d3e0)
		self.nameText.Show()

		self.__RefreshChildPositions()

		self.hourFunc = None
		self.curSet = ""
		self.nextSet = ""
		self.setFadeStart = 0.0
		self.animStart = app.GetTime()
		self.loaded = ["", ""]
		self.alpha = [-1.0, -1.0]
		self.timeString = ""
		self.label = ""
		self.position = None

	def __del__(self):
		ui.Window.__del__(self)

	def Destroy(self):
		self.Hide()
		self.hourFunc = None
		self.plate = None
		self.iconBack = None
		self.iconFront = None
		self.timeText = None
		self.nameText = None

	def __SetChildPos(self, widget, x, y):
		# right-to-left windows mirror their children; keep them where they are meant to be
		widget.SetPosition(x, y)
		actualX = widget.GetGlobalPosition()[0] - self.GetGlobalPosition()[0]
		if abs(actualX - x) > 2:
			widget.SetPosition(x + (actualX - x), y)

	def __RefreshChildPositions(self):
		self.__SetChildPos(self.plate, 0, 0)
		self.__SetChildPos(self.iconBack, 3, 1)
		self.__SetChildPos(self.iconFront, 3, 1)
		self.__SetChildPos(self.timeText, 73, 2)
		self.__SetChildPos(self.nameText, 73, 18)

	def SetScreenPosition(self, x, y):
		if self.position == (x, y):
			return
		self.position = (x, y)
		self.SetPosition(x, y)
		self.__RefreshChildPositions()

	def SetHourFunction(self, hourFunc):
		self.hourFunc = hourFunc

	def SetWeather(self, iconSet, label):
		if label != self.label:
			self.label = label
			self.nameText.SetText(label)
		if not self.curSet:
			self.curSet = iconSet
			self.animStart = app.GetTime()
		elif iconSet != self.curSet and iconSet != self.nextSet:
			self.nextSet = iconSet
			self.setFadeStart = app.GetTime()

	def __UpdateTime(self):
		if not self.hourFunc:
			return
		hour = self.hourFunc()
		h = int(hour) % 24
		m = int((hour - int(hour)) * 60.0) % 60
		timeString = "%02d:%02d" % (h, m)
		if timeString != self.timeString:
			self.timeString = timeString
			self.timeText.SetText(timeString)

	def __Load(self, which, iconSet, frame):
		name = "%s%s_%d.tga" % (ICON_PATH, iconSet, frame % self.FRAME_COUNT)
		if self.loaded[which] == name:
			return
		self.loaded[which] = name
		if which == 0:
			self.iconBack.LoadImage(name)
		else:
			self.iconFront.LoadImage(name)
		self.alpha[which] = -1.0		# a new picture: its transparency must be set again

	def __SetAlpha(self, which, alpha):
		if abs(self.alpha[which] - alpha) < 0.01:
			return
		self.alpha[which] = alpha
		if which == 0:
			self.iconBack.SetAlpha(alpha)
		else:
			self.iconFront.SetAlpha(alpha)

	def OnUpdate(self):
		self.__UpdateTime()
		if not self.curSet:
			return
		now = app.GetTime()

		if self.nextSet:
			p = (now - self.setFadeStart) / self.SET_FADE_SECONDS
			if p >= 1.0 or p < 0.0:
				self.curSet = self.nextSet
				self.nextSet = ""
				self.animStart = now
			else:
				# the old picture keeps moving and fades out, the new one fades in
				p = p * p * (3.0 - 2.0 * p)
				frame = int((now - self.animStart) / self.FRAME_SECONDS)
				self.__Load(0, self.curSet, frame)
				self.__Load(1, self.nextSet, 0)
				self.__SetAlpha(0, 1.0 - p)
				self.__SetAlpha(1, p)
				return

		elapsed = now - self.animStart
		if elapsed < 0.0:
			self.animStart = now
			elapsed = 0.0
		position = elapsed / self.FRAME_SECONDS
		frame = int(position)
		blend = position - frame
		# the back picture is the current frame, the front one the next frame fading in over it
		self.__Load(0, self.curSet, frame)
		self.__Load(1, self.curSet, frame + 1)
		self.__SetAlpha(0, 1.0)
		self.__SetAlpha(1, blend)


class WeatherCycle(object):
	def __init__(self):
		self.interface = None
		self.widget = None
		self.__ResetMapState()

	def __ResetMapState(self):
		self.nextTick = 0.0
		self.nextAzimuthTick = 0.0
		self.registered = {}
		self.failed = False
		self.running = False
		self.firstStart = True
		self.retakeAt = 0.0
		self.retakes = 0
		self.lastOverrides = -1
		self.stateKey = None
		self.precip = (PRECIP_NONE, 0.0)
		self.fogWind = None
		self.snowKey = None
		self.snowResyncAt = 0.0
		self.snowFadeUntil = 0.0
		self.snowGivenUp = False
		self.startTime = app.GetTime()
		self.resumeAfter = 0.0
		self.dayMinutes = GetDayMinutes()

	# ------------------------------------------------------------------ game hooks

	def Start(self, gameWindow):
		self.Close()
		self.__ResetMapState()
		try:
			self.interface = getattr(gameWindow, "interface", None)
		except:
			self.interface = None
		clock = _GetClock()
		clock.Sync()
		ResetManualWeatherOptions()
		ApplySeasonGround(clock.Now())
		self.widget = WeatherClockWidget()
		self.widget.SetHourFunction(self.__GetDisplayHour)
		try:
			info = background.MobileWeatherGetInfo()
			self.running = bool(info[0])
			self.lastOverrides = info[3]
		except:
			pass
		self.__Tick()

	def Close(self):
		if self.widget:
			self.widget.Destroy()
			self.widget = None
		self.interface = None
		self.running = False

	def Update(self):
		if not self.widget:
			return
		now = app.GetTime()
		if now < self.nextTick:
			return
		self.nextTick = now + TICK_SECONDS
		self.__Tick()

	# ------------------------------------------------------------------ time

	def __GetDaySeconds(self):
		return self.dayMinutes * 60.0

	def __GetScale(self):
		return HOUR_DAY_SECONDS / self.__GetDaySeconds()

	def __Scaled(self, seconds):
		return max(MIN_FADE_SECONDS, seconds / self.__GetScale())

	def __GetGameHour(self, now):
		daySeconds = self.__GetDaySeconds()
		return ((now % daySeconds) / daySeconds) * 24.0

	def __GetDisplayHour(self):
		return self.__GetGameHour(_GetClock().Now())

	# ------------------------------------------------------------------ the cycle

	def __GetEnvIndex(self, sky):
		index = ENV_INDEX_BASE + SKY_ORDER.index(sky)
		if not self.registered.get(index, False):
			background.RegisterEnvironmentData(index, SKY_PATH + sky + ".msenv")
			self.registered[index] = True
		return index

	def __GetTarget(self, now):
		daySeconds = self.__GetDaySeconds()
		hour = self.__GetGameHour(now)
		phase = _GetPhase(hour)
		climate = _GetClimate(background.GetCurrentMapName())
		season = _GetSeason(now)
		slotSeconds = daySeconds * WEATHER_SLOT_GAME_HOURS / 24.0
		slot = int(now // slotSeconds)
		weather = _GetWeather(slot, climate, season)

		# which sky of the list: changes from day to day
		day = int(now // daySeconds)
		choices = STATE_TABLE[weather][phase]
		pick = int(_Rand01(day * 8 + PHASE_INDEX[phase], 17 + WEATHER_SALT[weather]) * len(choices))
		sky, tint, sunVisibility = choices[min(pick, len(choices) - 1)]

		# rain / snow: start after the sky has begun to change, leave before the next weather
		precip = (PRECIP_NONE, 0.0)
		window = _GetPrecipWindow(slot, climate, season, slotSeconds, self.__Scaled)
		if window:
			kind, strength, startAt, endAt = window
			inSlot = now - slot * slotSeconds
			if startAt <= inSlot < endAt:
				precip = (kind, strength)

		wind = WIND_OF_WEATHER.get(weather, WIND_CALM)
		if weather == WEATHER_WINDY and _Rand01(slot, 31) < 0.3:
			wind = WIND_STRONG

		return {
			"hour" : hour,
			"phase" : phase,
			"weather" : weather,
			"sky" : sky,
			"tint" : tint,
			"sunVisibility" : sunVisibility,
			"precip" : precip,
			"fog" : FOG_OF_WEATHER.get(weather, 0.0),
			"wind" : wind,
			"key" : (sky, tint, sunVisibility),
			"climate" : climate,
			"season" : season,
			"slotSeconds" : slotSeconds,
		}

	def __Transition(self, target, seconds):
		sky = target["sky"]
		tint = target["tint"]
		if sky is None:
			envIndex = 0
			profile = PROFILE_BY_SKY
			celestial = CELESTIAL_SUN
			painted = PAINTED_FROM_LIGHT
		else:
			envIndex = self.__GetEnvIndex(sky)
			profile, celestial, painted = SKIES[sky]

		args = (envIndex, float(seconds), profile, celestial, float(painted),
			float(tint[0]), float(tint[1]), float(tint[2]), float(target["sunVisibility"]))
		if background.MobileWeatherTransition(*args):
			return True
		if envIndex == 0:
			return False
		# the environment list may have been dropped with the old map: load this one again
		background.RegisterEnvironmentData(envIndex, SKY_PATH + sky + ".msenv")
		return bool(background.MobileWeatherTransition(*args))

	def __SetPrecipitation(self, precip, seconds):
		if precip == self.precip:
			return
		self.precip = precip
		background.MobileWeatherSetPrecipitation(precip[0], float(precip[1]), float(seconds))

	def __SetFogWind(self, target, seconds):
		# fog and wind come and go slowly, like the rain (needs the client functions; older clients skip it)
		value = (target["fog"], target["wind"])
		if value == self.fogWind:
			return
		self.fogWind = value
		if hasattr(background, "MobileWeatherSetFog"):
			background.MobileWeatherSetFog(float(value[0]), float(seconds))
		if hasattr(background, "MobileWeatherSetWind"):
			background.MobileWeatherSetWind(float(value[1]), float(seconds))

	def __SetSnowCover(self, target, now, appTime, mode):
		# mode: "jump" (just entered the map: set the cover at once), "resume" (fade to it), "keep"
		if not _HasSnowCover():
			return
		climate = target["climate"]
		season = target["season"]
		slotSeconds = target["slotSeconds"]
		coverTarget, rate = _GetSnowMode(now, climate, season, slotSeconds, self.__Scaled)
		key = (coverTarget, round(rate, 7), self.dayMinutes, climate, season)

		if mode == "keep":
			if appTime < self.snowFadeUntil:
				return		# a fade to the right amount is still running
			if key == self.snowKey:
				if appTime < self.snowResyncAt:
					return
				# now and then: the client may have drifted (very long frame, app in the background)
				self.snowResyncAt = appTime + SNOW_RESYNC_SECONDS
				try:
					current = float(background.MobileWeatherGetSnowCover())
				except:
					return
				if abs(current - _GetSnowCover(now, climate, season, slotSeconds, self.__Scaled)) < 0.04:
					return
				mode = "resume"

		cover = _GetSnowCover(now, climate, season, slotSeconds, self.__Scaled)
		self.snowResyncAt = appTime + SNOW_RESYNC_SECONDS
		if mode == "resume":
			# fade to where the snow will be when the fade ends, then carry on from there
			arrive = _GetSnowCover(now + RESUME_FADE_SECONDS, climate, season, slotSeconds, self.__Scaled)
			background.MobileWeatherSetSnowCover(float(arrive), float(RESUME_FADE_SECONDS))
			self.snowKey = None
			self.snowFadeUntil = appTime + RESUME_FADE_SECONDS
			return

		self.snowKey = key

		remaining = abs(coverTarget - cover)
		seconds = (remaining / rate) if rate > 0.0 else 0.0
		if mode == "jump":
			background.MobileWeatherSetSnowCover(float(coverTarget), float(seconds), float(cover))
		else:
			background.MobileWeatherSetSnowCover(float(coverTarget), float(seconds))

	def __Tick(self):
		try:
			info = background.MobileWeatherGetInfo()
		except:
			return
		active = bool(info[0])
		allowed = bool(info[2])
		overrides = info[3]
		appTime = app.GetTime()

		clock = _GetClock()
		clock.Sync()

		minutes = GetDayMinutes()
		if minutes != self.dayMinutes:
			self.dayMinutes = minutes		# the next target differs: it fades in like any change

		# the client let go of the cycle
		if self.running and not active:
			if self.lastOverrides >= 0 and overrides != self.lastOverrides:
				# something else chose the sky; the server night is handled below, anything else
				# gets its moment and then the cycle takes the sky back (a few times per map)
				if not _GetSuspendReason() and appTime > self.resumeAfter + OVERRIDE_GRACE_SECONDS:
					self.retakes += 1
					self.retakeAt = appTime + RETAKE_DELAY_SECONDS
			self.running = False
			self.stateKey = None
			self.precip = (PRECIP_NONE, 0.0)
			self.fogWind = None
		self.lastOverrides = overrides

		reason = _GetSuspendReason()
		if reason:
			self.resumeAfter = appTime + MANUAL_GRACE_SECONDS
		want = allowed and not reason and not self.failed and self.retakes <= RETAKE_MAX_PER_MAP

		if not want:
			if (self.failed or self.retakes > RETAKE_MAX_PER_MAP) and not self.snowGivenUp and _HasSnowCover():
				# the cycle stops on this map for good: do not leave snow lying there forever
				self.snowGivenUp = True
				self.snowKey = None
				background.MobileWeatherSetSnowCover(0.0, 60.0)
			if self.running and active:
				# the server night (or the map) takes over: let go at once
				background.MobileWeatherRelease()
				self.running = False
				self.stateKey = None
				self.precip = (PRECIP_NONE, 0.0)
				self.fogWind = None
			if self.widget:
				self.widget.Hide()
			return

		if not self.running and (appTime < self.resumeAfter or appTime < self.retakeAt):
			if self.widget:
				self.widget.Hide()
			return

		now = clock.Now()
		target = self.__GetTarget(now)
		sunAz, moonAz = _GetCelestialAzimuth(target["hour"])

		if not self.running:
			# no fade right after entering the map (the loading screen hid the change)
			jump = self.firstStart and (appTime - self.startTime) < 5.0
			seconds = 0.0 if jump else RESUME_FADE_SECONDS
			background.MobileWeatherSetCelestialAzimuth(sunAz, moonAz, 1 if jump else 0)
			if not self.__Transition(target, seconds):
				self.failed = True
				dbg.TraceError("uiWeatherCycle: the weather sky could not be loaded (%s)" % str(target["sky"]))
				return
			self.firstStart = False
			self.running = True
			self.stateKey = target["key"]
			self.precip = (PRECIP_NONE, 0.0)
			self.fogWind = None
			self.__SetPrecipitation(target["precip"], 2.0 if jump else self.__Scaled(PRECIP_RAMP_IN_1H))
			self.__SetFogWind(target, 2.0 if jump else self.__Scaled(PRECIP_RAMP_IN_1H))
			self.snowKey = None
			self.__SetSnowCover(target, now, appTime, "jump" if jump else "resume")
			self.nextAzimuthTick = appTime + 1.0
		else:
			if target["key"] != self.stateKey:
				skyChanged = (self.stateKey is None) or (self.stateKey[0] != target["sky"])
				seconds = self.__Scaled(PHASE_FADE_1H if skyChanged else WEATHER_FADE_1H)
				if self.__Transition(target, seconds):
					self.stateKey = target["key"]

			if appTime >= self.nextAzimuthTick:
				self.nextAzimuthTick = appTime + 1.0
				background.MobileWeatherSetCelestialAzimuth(sunAz, moonAz, 0)

			if target["precip"][0] == PRECIP_NONE:
				self.__SetPrecipitation(target["precip"], self.__Scaled(PRECIP_RAMP_OUT_1H))
			else:
				self.__SetPrecipitation(target["precip"], self.__Scaled(PRECIP_RAMP_IN_1H))
			self.__SetFogWind(target, self.__Scaled(PRECIP_RAMP_IN_1H))
			self.__SetSnowCover(target, now, appTime, "keep")

		self.__UpdateWidget(target)

	# ------------------------------------------------------------------ clock

	def __UpdateWidget(self, target):
		if not self.widget:
			return
		miniMap = None
		if self.interface:
			miniMap = getattr(self.interface, "wndMiniMap", None)
		if miniMap and not miniMap.IsShow():
			self.widget.Hide()
			return

		screenWidth = wndMgr.GetScreenWidth()
		isClassic = bool(hasattr(constInfo, "IsMobileClassicMode") and constInfo.IsMobileClassicMode())
		if miniMap:
			(mapX, mapY) = miniMap.GetGlobalPosition()
		elif isClassic:
			(mapX, mapY) = (screenWidth - 136, 0)
		else:
			(mapX, mapY) = (screenWidth - 146, 52)

		y = mapY + (40 if isClassic else 2)
		rightEdge = mapX

		# stay left of the mini game event banner (it sits left of the minimap, at the same height)
		banner = None
		if self.interface:
			banner = getattr(self.interface, "wndMiniGame", None)
		try:
			if banner and banner.IsShow():
				(bannerX, bannerY) = banner.GetGlobalPosition()
				bannerHeight = banner.GetHeight()
				if bannerHeight <= 0:
					bannerHeight = 60
				if bannerX < rightEdge and bannerY < y + WeatherClockWidget.HEIGHT and bannerY + bannerHeight > y:
					rightEdge = bannerX
		except:
			pass

		x = rightEdge - WeatherClockWidget.WIDTH - 6
		self.widget.SetScreenPosition(max(0, x), max(0, y))
		self.widget.SetWeather(_GetIconSet(target["phase"], target["weather"]), _GetLabel(target["phase"], target["weather"]))
		if not self.widget.IsShow():
			self.widget.Show()


_g_weatherCycle = None

def Start(gameWindow):
	global _g_weatherCycle
	if not IsSupported():
		return
	if not _g_weatherCycle:
		_g_weatherCycle = WeatherCycle()
	_g_weatherCycle.Start(gameWindow)

def Update():
	if _g_weatherCycle:
		_g_weatherCycle.Update()

def Close():
	if _g_weatherCycle:
		_g_weatherCycle.Close()

def Abort():
	# something went wrong: hand the sky back to the map and stop driving it
	Close()
	try:
		background.MobileWeatherRelease()
	except:
		pass
