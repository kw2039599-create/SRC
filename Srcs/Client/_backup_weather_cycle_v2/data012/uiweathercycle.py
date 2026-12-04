#
# Mobile day / weather cycle (Android / iOS only).
#
# One game day lasts one real hour.  This file decides which sky and which weather the game should
# show at the current time; the client (CPythonBackground::MobileWeather*) makes every change slow
# and smooth: skies cross-fade, the painted sun / moon follows its path across the sky, and rain or
# snow starts far away and comes closer.
#
#  - on by default, "weather_cycle" switch in the mobile options page (graphics effect 7);
#  - steps aside while the player uses the night / snow / rain options or the sky slider, while the
#    server forces night, and on maps where the weather options are not allowed (dungeons, indoor);
#  - the clock and the current weather are shown next to the minimap.
#
# Time and weather come from the server clock, so every player sees the same sky.
#
# The PC build never imports this file (game.py only calls it when app.ENABLE_OPENGL is set).
#

import app
import background
import constInfo
import systemSetting
import snd
import ui
import wndMgr
import localeInfo
import dbg
import time

try:
	import mobileInput
except ImportError:
	mobileInput = None

FX_INDEX_WEATHER_CYCLE = 7

# TEMPORARY TEST VALUE: one game day = 5 real minutes, to watch the whole cycle quickly.
# Set back to 3600.0 (one real hour) for release; everything below scales with it.
GAME_DAY_REAL_SECONDS = 300.0
TIME_SCALE = 3600.0 / GAME_DAY_REAL_SECONDS	# 1.0 at the normal one-hour day

WEATHER_SLOT_SECONDS = 600.0 / TIME_SCALE	# a new weather may start every 4 game hours (10 real minutes at the one-hour day)

TICK_SECONDS = 0.5
PHASE_FADE_SECONDS = 100.0 / TIME_SCALE		# night -> dawn -> morning ... cross-fades
WEATHER_FADE_SECONDS = 90.0 / TIME_SCALE	# clear -> cloudy -> rain ... cross-fades
RESUME_FADE_SECONDS = 20.0			# coming back after an option was switched off
STOP_FADE_SECONDS = 20.0			# going back to the map's own sky when the cycle is switched off
MANUAL_GRACE_SECONDS = 4.0			# after an option is switched off, let its own curtain / sky change finish first
OVERRIDE_GRACE_SECONDS = 6.0		# a sky change this soon after that is still the option's own

PRECIP_START_DELAY = 40.0 / TIME_SCALE		# rain starts once the sky has begun to darken
PRECIP_RAMP_IN = 120.0 / TIME_SCALE			# ... and needs this long to come from far away to the player
PRECIP_RAMP_OUT = 80.0 / TIME_SCALE			# ... and this long to leave again
PRECIP_LEAVE_BEFORE_END = 100.0 / TIME_SCALE	# it leaves this long before the next weather

ENV_INDEX_BASE = 100
SKY_PATH = "skyweathermobile/"
ICON_PATH = "skyweathermobile/icons/"

CELESTIAL_SUN = 0
CELESTIAL_MOON = 1
CELESTIAL_FIXED = 2

PRECIP_NONE = 0
PRECIP_RAIN = 1
PRECIP_STORM = 2
PRECIP_SNOW = 3

PROFILE_BY_SKY = 0
PROFILE_NIGHT = 1
PROFILE_RAIN = 2
PROFILE_STORM = 3
PROFILE_DAY = 4

PAINTED_FROM_LIGHT = 999.0			# map's own sky: the client takes it from the sky's light

# sky name: (environment file, lighting profile, what the painted light is, where it is painted)
SKIES = {
	"night"			: ("night",			PROFILE_NIGHT,	CELESTIAL_MOON,		-47.8),
	"night_cloudy"	: ("night_cloudy",	PROFILE_NIGHT,	CELESTIAL_MOON,		-2.0),
	"dawn"			: ("dawn",			PROFILE_DAY,	CELESTIAL_SUN,		1.9),
	"morning"		: ("morning",		PROFILE_DAY,	CELESTIAL_SUN,		-1.4),
	"golden"		: ("golden",		PROFILE_DAY,	CELESTIAL_SUN,		-2.2),
	"sunset"		: ("sunset",		PROFILE_DAY,	CELESTIAL_SUN,		1.1),
	"dusk"			: ("dusk",			PROFILE_DAY,	CELESTIAL_SUN,		1.7),
	"cloudy"		: ("cloudy",		PROFILE_DAY,	CELESTIAL_SUN,		-1.7),
	"rain"			: ("rain",			PROFILE_RAIN,	CELESTIAL_FIXED,	6.6),
	"rain_night"	: ("rain_night",	PROFILE_RAIN,	CELESTIAL_MOON,		-2.0),
	"storm"			: ("storm",			PROFILE_STORM,	CELESTIAL_SUN,		-4.7),
	"storm_night"	: ("storm_night",	PROFILE_STORM,	CELESTIAL_MOON,		-2.0),
	"snow"			: ("snow",			PROFILE_DAY,	CELESTIAL_SUN,		-17.3),
	"snow_night"	: ("snow_night",	PROFILE_NIGHT,	CELESTIAL_MOON,		-47.8),
}
SKY_ORDER = ("night", "night_cloudy", "dawn", "morning", "golden", "sunset", "dusk", "cloudy",
	"rain", "rain_night", "storm", "storm_night", "snow", "snow_night")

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

WEATHER_CLEAR = "clear"
WEATHER_CLOUDY = "cloudy"
WEATHER_RAIN = "rain"
WEATHER_STORM = "storm"
WEATHER_SNOW = "snow"

CLIMATE_TEMPERATE = 0
CLIMATE_SNOW = 1
CLIMATE_DRY = 2

CLIMATE_WEATHER = {
	CLIMATE_TEMPERATE	: ((WEATHER_CLEAR, 0.48), (WEATHER_CLOUDY, 0.24), (WEATHER_RAIN, 0.18), (WEATHER_STORM, 0.10)),
	CLIMATE_SNOW		: ((WEATHER_CLEAR, 0.40), (WEATHER_CLOUDY, 0.25), (WEATHER_SNOW, 0.35)),
	CLIMATE_DRY			: ((WEATHER_CLEAR, 0.72), (WEATHER_CLOUDY, 0.28)),
}

PRECIP_OF_WEATHER = {
	WEATHER_RAIN	: (PRECIP_RAIN, 0.75),
	WEATHER_STORM	: (PRECIP_STORM, 1.0),
	WEATHER_SNOW	: (PRECIP_SNOW, 0.85),
}

PRECIP_SOUND = {
	PRECIP_RAIN		: "data/sound/rain_light.mp3",
	PRECIP_STORM	: "data/sound/rain.mp3",
}

# (phase, weather) -> (sky or None for the map's own sky, tint, sun visibility)
NO_TINT = (1.0, 1.0, 1.0)
STATE_TABLE = {
	WEATHER_CLEAR : {
		"night"		: ("night",			NO_TINT,				0.35),
		"dawn"		: ("dawn",			NO_TINT,				0.85),
		"morning"	: ("morning",		NO_TINT,				1.0),
		"day"		: (None,			NO_TINT,				1.0),
		"golden"	: ("golden",		NO_TINT,				1.0),
		"sunset"	: ("sunset",		NO_TINT,				0.9),
		"dusk"		: ("dusk",			NO_TINT,				0.6),
	},
	WEATHER_CLOUDY : {
		"night"		: ("night_cloudy",	NO_TINT,				0.25),
		"dawn"		: ("dawn",			(0.85, 0.85, 0.88),		0.5),
		"morning"	: ("cloudy",		NO_TINT,				0.65),
		"day"		: ("cloudy",		NO_TINT,				0.65),
		"golden"	: ("cloudy",		(1.0, 0.93, 0.84),		0.6),
		"sunset"	: ("sunset",		(0.85, 0.82, 0.82),		0.5),
		"dusk"		: ("dusk",			(0.85, 0.85, 0.88),		0.4),
	},
	WEATHER_RAIN : {
		"night"		: ("rain_night",	NO_TINT,				0.15),
		"dawn"		: ("rain",			(0.72, 0.72, 0.78),		0.2),
		"morning"	: ("rain",			NO_TINT,				0.25),
		"day"		: ("rain",			NO_TINT,				0.25),
		"golden"	: ("rain",			(0.92, 0.87, 0.82),		0.25),
		"sunset"	: ("rain",			(0.72, 0.64, 0.62),		0.2),
		"dusk"		: ("rain_night",	NO_TINT,				0.15),
	},
	WEATHER_STORM : {
		"night"		: ("storm_night",	NO_TINT,				0.1),
		"dawn"		: ("storm",			(0.6, 0.6, 0.66),		0.1),
		"morning"	: ("storm",			NO_TINT,				0.15),
		"day"		: ("storm",			NO_TINT,				0.15),
		"golden"	: ("storm",			(0.86, 0.8, 0.76),		0.15),
		"sunset"	: ("storm",			(0.7, 0.6, 0.58),		0.1),
		"dusk"		: ("storm_night",	NO_TINT,				0.1),
	},
	WEATHER_SNOW : {
		"night"		: ("snow_night",	NO_TINT,				0.3),
		"dawn"		: ("snow",			(0.82, 0.76, 0.82),		0.45),
		"morning"	: ("snow",			NO_TINT,				0.55),
		"day"		: ("snow",			NO_TINT,				0.55),
		"golden"	: ("snow",			(1.0, 0.92, 0.86),		0.5),
		"sunset"	: ("snow",			(0.9, 0.76, 0.72),		0.45),
		"dusk"		: ("snow_night",	NO_TINT,				0.3),
	},
}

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
}

def _GetIconSet(phase, weather):
	if weather == WEATHER_RAIN:
		return "rain"
	if weather == WEATHER_STORM:
		return "storm"
	if weather == WEATHER_SNOW:
		return "snow"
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

def _PickWeather(slot, climate):
	r = _Rand01(slot, 7 + climate * 131)
	acc = 0.0
	table = CLIMATE_WEATHER[climate]
	for weather, chance in table:
		acc += chance
		if r < acc:
			return weather
	return table[-1][0]

def _GetWeather(slot, climate):
	weather = _PickWeather(slot, climate)
	# a storm does not come out of a clear sky
	if weather == WEATHER_STORM and _PickWeather(slot - 1, climate) == WEATHER_CLEAR:
		weather = WEATHER_RAIN
	return weather

def _GetPhase(hour):
	phase = PHASES[0][1]
	for startHour, name in PHASES:
		if hour >= startHour:
			phase = name
	return phase

def _GetNow():
	ts = 0
	try:
		ts = app.GetGlobalTimeStamp()
	except:
		ts = 0
	if ts > 1000000000:
		return float(ts)
	return time.time()

def _GetGameHour(now):
	return ((now * (86400.0 / GAME_DAY_REAL_SECONDS)) % 86400.0) / 3600.0

def _GetCelestialAzimuth(hour):
	sunAz = 90.0 - (hour - 6.0) * 15.0
	moonAz = 90.0 - ((hour - 19.0) % 24.0) * 15.0
	return (sunAz, moonAz)

def IsSupported():
	if not getattr(app, "ENABLE_OPENGL", 0):
		return False
	for name in ("MobileWeatherTransition", "MobileWeatherSetCelestialAzimuth", "MobileWeatherSetPrecipitation",
		"MobileWeatherStop", "MobileWeatherRelease", "MobileWeatherGetInfo"):
		if not hasattr(background, name):
			return False
	return True

def IsEnabled():
	if not mobileInput or not hasattr(mobileInput, "GetGraphicsFx"):
		return True
	try:
		return float(mobileInput.GetGraphicsFx(FX_INDEX_WEATHER_CYCLE)) >= 0.5
	except:
		return True

def _GetManualReason():
	try:
		if systemSetting.GetNightModeOption():
			return "night"
	except:
		pass
	try:
		if hasattr(systemSetting, "GetSnowModeOption") and systemSetting.GetSnowModeOption():
			return "snow"
	except:
		pass
	try:
		if hasattr(systemSetting, "GetRainModeOption") and systemSetting.GetRainModeOption():
			return "rain"
	except:
		pass
	if getattr(constInfo, "RAIN_MODE_LEVEL", 0) > 0:
		return "rain"
	if getattr(constInfo, "WEATHER_SLIDER_INDEX", 0) > 0:
		return "slider"
	if getattr(constInfo, "MOBILE_WEATHER_SERVER_DARK", False):
		return "server"
	return ""


class WeatherClockWidget(ui.Window):
	WIDTH = 112
	HEIGHT = 34
	FRAME_COUNT = 3
	FRAME_SECONDS = 1.6			# each picture stays this long ...
	FRAME_BLEND = 0.7			# ... and melts into the next one during the last part
	SET_FADE_SECONDS = 2.0		# a new weather picture fades in

	def __init__(self):
		ui.Window.__init__(self)
		self.AddFlag("not_pick")
		self.SetSize(self.WIDTH, self.HEIGHT)

		self.plate = ui.ImageBox()
		self.plate.SetParent(self)
		self.plate.AddFlag("not_pick")
		self.plate.LoadImage(ICON_PATH + "clock_plate.tga")
		self.__SetChildPos(self.plate, 0, 0)
		self.plate.Show()

		self.iconBack = ui.ImageBox()
		self.iconBack.SetParent(self)
		self.iconBack.AddFlag("not_pick")
		self.__SetChildPos(self.iconBack, 3, 1)
		self.iconBack.Show()

		self.iconFront = ui.ImageBox()
		self.iconFront.SetParent(self)
		self.iconFront.AddFlag("not_pick")
		self.__SetChildPos(self.iconFront, 3, 1)
		self.iconFront.Show()

		self.timeText = ui.TextLine()
		self.timeText.SetParent(self)
		self.timeText.AddFlag("not_pick")
		if hasattr(localeInfo, "UI_DEF_FONT_LARGE"):
			self.timeText.SetFontName(localeInfo.UI_DEF_FONT_LARGE)
		self.timeText.SetHorizontalAlignCenter()
		self.timeText.SetOutline()
		self.timeText.SetPackedFontColor(0xfff6e7c1)
		self.__SetChildPos(self.timeText, 73, 2)
		self.timeText.Show()

		self.nameText = ui.TextLine()
		self.nameText.SetParent(self)
		self.nameText.AddFlag("not_pick")
		self.nameText.SetHorizontalAlignCenter()
		self.nameText.SetOutline()
		self.nameText.SetPackedFontColor(0xffc9d3e0)
		self.__SetChildPos(self.nameText, 73, 18)
		self.nameText.Show()

		self.curSet = ""
		self.nextSet = ""
		self.setFadeStart = 0.0
		self.frameStart = app.GetTime()
		self.loaded = ["", ""]
		self.alpha = [-1.0, -1.0]
		self.timeString = ""
		self.label = ""
		self.position = None

	def __del__(self):
		ui.Window.__del__(self)

	def Destroy(self):
		self.Hide()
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

	def SetInfo(self, hour, iconSet, label):
		h = int(hour) % 24
		m = int((hour - int(hour)) * 60.0) % 60
		timeString = "%02d:%02d" % (h, m)
		if timeString != self.timeString:
			self.timeString = timeString
			self.timeText.SetText(timeString)
		if label != self.label:
			self.label = label
			self.nameText.SetText(label)
		if not self.curSet:
			self.curSet = iconSet
			self.frameStart = app.GetTime()
		elif iconSet != self.curSet and iconSet != self.nextSet:
			self.nextSet = iconSet
			self.setFadeStart = app.GetTime()

	def __Load(self, which, iconSet, frame):
		name = "%s%s_%d.tga" % (ICON_PATH, iconSet, frame % self.FRAME_COUNT)
		if self.loaded[which] == name:
			return
		self.loaded[which] = name
		if which == 0:
			self.iconBack.LoadImage(name)
		else:
			self.iconFront.LoadImage(name)

	def __SetAlpha(self, which, alpha):
		if abs(self.alpha[which] - alpha) < 0.02 and not (alpha in (0.0, 1.0) and self.alpha[which] != alpha):
			return
		self.alpha[which] = alpha
		if which == 0:
			self.iconBack.SetAlpha(alpha)
		else:
			self.iconFront.SetAlpha(alpha)

	def OnUpdate(self):
		if not self.curSet:
			return
		now = app.GetTime()
		elapsed = now - self.frameStart
		if elapsed < 0.0:
			self.frameStart = now
			elapsed = 0.0
		frame = int(elapsed / self.FRAME_SECONDS)
		inFrame = elapsed - frame * self.FRAME_SECONDS

		if self.nextSet:
			p = (now - self.setFadeStart) / self.SET_FADE_SECONDS
			if p >= 1.0 or p < 0.0:
				self.curSet = self.nextSet
				self.nextSet = ""
				self.frameStart = now
				self.__Load(0, self.curSet, 0)
				self.__SetAlpha(0, 1.0)
				self.__SetAlpha(1, 0.0)
				return
			self.__Load(0, self.curSet, frame)
			self.__Load(1, self.nextSet, 0)
			self.__SetAlpha(0, 1.0 - p)
			self.__SetAlpha(1, p)
			return

		blendStart = self.FRAME_SECONDS - self.FRAME_BLEND
		self.__Load(0, self.curSet, frame)
		if inFrame <= blendStart:
			self.__SetAlpha(0, 1.0)
			self.__SetAlpha(1, 0.0)
			return
		p = (inFrame - blendStart) / self.FRAME_BLEND
		p = p * p * (3.0 - 2.0 * p)
		self.__Load(1, self.curSet, frame + 1)
		self.__SetAlpha(0, 1.0)
		self.__SetAlpha(1, p)


class WeatherCycle(object):
	def __init__(self):
		self.interface = None
		self.widget = None
		self.__ResetMapState()

	def __ResetMapState(self):
		self.nextTick = 0.0
		self.nextAzimuthTick = 0.0
		self.registered = False
		self.failed = False
		self.running = False
		self.stopping = False
		self.firstStart = True
		self.unknownOverride = False
		self.lastOverrides = -1
		self.stateKey = None
		self.precip = (PRECIP_NONE, 0.0)
		self.soundFile = ""
		self.startTime = app.GetTime()
		self.lastRegisterTime = -1000.0
		self.resumeAfter = 0.0

	# ------------------------------------------------------------------ game hooks

	def Start(self, gameWindow):
		self.Close()
		self.__ResetMapState()
		try:
			self.interface = getattr(gameWindow, "interface", None)
		except:
			self.interface = None
		self.widget = WeatherClockWidget()
		try:
			info = background.MobileWeatherGetInfo()
			self.running = bool(info[0])
			self.lastOverrides = info[3]
		except:
			pass
		self.__Tick()

	def Close(self):
		self.__StopSound()
		if self.widget:
			self.widget.Destroy()
			self.widget = None
		self.interface = None
		self.running = False
		self.stopping = False

	def Update(self):
		if not self.widget:
			return
		now = app.GetTime()
		if now < self.nextTick:
			return
		self.nextTick = now + TICK_SECONDS
		self.__Tick()

	# ------------------------------------------------------------------ the cycle

	def __RegisterSkies(self):
		for i in xrange(len(SKY_ORDER)):
			background.RegisterEnvironmentData(ENV_INDEX_BASE + i, SKY_PATH + SKIES[SKY_ORDER[i]][0] + ".msenv")
		self.registered = True
		self.lastRegisterTime = app.GetTime()

	def __GetTarget(self, now):
		hour = _GetGameHour(now)
		phase = _GetPhase(hour)
		climate = _GetClimate(background.GetCurrentMapName())
		slot = int(now // WEATHER_SLOT_SECONDS)
		weather = _GetWeather(slot, climate)
		sky, tint, sunVisibility = STATE_TABLE[weather][phase]

		# rain / snow: start after the sky has begun to change, leave before the next weather
		precip = (PRECIP_NONE, 0.0)
		if weather in PRECIP_OF_WEATHER:
			kind = PRECIP_OF_WEATHER[weather]
			inSlot = now - slot * WEATHER_SLOT_SECONDS
			prev = PRECIP_OF_WEATHER.get(_GetWeather(slot - 1, climate), (PRECIP_NONE, 0.0))
			nxt = PRECIP_OF_WEATHER.get(_GetWeather(slot + 1, climate), (PRECIP_NONE, 0.0))
			startAt = 0.0 if prev[0] == kind[0] else PRECIP_START_DELAY
			endAt = WEATHER_SLOT_SECONDS if nxt[0] == kind[0] else WEATHER_SLOT_SECONDS - PRECIP_LEAVE_BEFORE_END
			if startAt <= inSlot < endAt:
				precip = kind

		return {
			"hour" : hour,
			"phase" : phase,
			"weather" : weather,
			"sky" : sky,
			"tint" : tint,
			"sunVisibility" : sunVisibility,
			"precip" : precip,
			"key" : (sky, tint, sunVisibility),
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
			envIndex = ENV_INDEX_BASE + SKY_ORDER.index(sky)
			profile = SKIES[sky][1]
			celestial = SKIES[sky][2]
			painted = SKIES[sky][3]

		args = (envIndex, float(seconds), profile, celestial, float(painted),
			float(tint[0]), float(tint[1]), float(tint[2]), float(target["sunVisibility"]))
		if background.MobileWeatherTransition(*args):
			return True
		if envIndex == 0 or app.GetTime() - self.lastRegisterTime < 30.0:
			return False
		# the sky list may have been dropped with the old map: load it again (not more than twice a minute)
		self.__RegisterSkies()
		return bool(background.MobileWeatherTransition(*args))

	def __SetPrecipitation(self, precip, seconds):
		if precip == self.precip:
			return
		self.precip = precip
		background.MobileWeatherSetPrecipitation(precip[0], float(precip[1]), float(seconds))

	def __Tick(self):
		try:
			info = background.MobileWeatherGetInfo()
		except:
			return
		active = bool(info[0])
		allowed = bool(info[2])
		overrides = info[3]
		currentPrecip = info[4]

		# the client let go of the cycle
		if self.running and not active:
			if not self.stopping and self.lastOverrides >= 0 and overrides != self.lastOverrides:
				# something else chose the sky; options and server night are handled below,
				# anything unknown is left alone until the next map
				if not _GetManualReason() and app.GetTime() > self.resumeAfter + OVERRIDE_GRACE_SECONDS:
					self.unknownOverride = True
			self.running = False
			self.stopping = False
			self.stateKey = None
			self.precip = (PRECIP_NONE, 0.0)
		self.lastOverrides = overrides

		enabled = IsEnabled()
		reason = _GetManualReason()
		if reason:
			self.resumeAfter = app.GetTime() + MANUAL_GRACE_SECONDS
		want = enabled and allowed and not reason and not self.unknownOverride and not self.failed
		if want and app.GetTime() < self.resumeAfter:
			# the option that was just switched off is still changing the sky behind its curtain
			if self.widget:
				self.widget.Hide()
			return

		if not want:
			if self.running and active and not self.stopping:
				if not enabled and allowed and not reason:
					# switched off: go back to the map's own sky slowly
					background.MobileWeatherStop(STOP_FADE_SECONDS)
					self.stopping = True
				else:
					# an option takes over (it changes the sky itself, behind its curtain)
					background.MobileWeatherRelease()
					self.running = False
					self.stateKey = None
					self.precip = (PRECIP_NONE, 0.0)
			if reason == "rain":
				self.soundFile = ""		# the rain option plays (or stops) its own rain sound
			else:
				self.__StopSound()
			if self.widget:
				self.widget.Hide()
			return

		now = _GetNow()
		target = self.__GetTarget(now)
		sunAz, moonAz = _GetCelestialAzimuth(target["hour"])

		if not self.running or self.stopping:
			if not self.registered:
				self.__RegisterSkies()
			# no fade right after entering the map (the loading screen hid the change)
			jump = self.firstStart and not self.running and (app.GetTime() - self.startTime) < 5.0
			seconds = 0.0 if jump else RESUME_FADE_SECONDS
			background.MobileWeatherSetCelestialAzimuth(sunAz, moonAz, 1 if jump else 0)
			if not self.__Transition(target, seconds):
				self.failed = True
				dbg.TraceError("uiWeatherCycle: the weather skies could not be loaded (%s)" % str(target["sky"]))
				return
			self.firstStart = False
			self.running = True
			self.stopping = False
			self.stateKey = target["key"]
			self.precip = (PRECIP_NONE, 0.0)
			self.__SetPrecipitation(target["precip"], 2.0 if jump else PRECIP_RAMP_IN)
			self.nextAzimuthTick = app.GetTime() + 1.0
		else:
			if target["key"] != self.stateKey:
				phaseChanged = (self.stateKey is None) or (self.stateKey[0] != target["sky"])
				seconds = PHASE_FADE_SECONDS if phaseChanged else WEATHER_FADE_SECONDS
				if self.__Transition(target, seconds):
					self.stateKey = target["key"]

			if app.GetTime() >= self.nextAzimuthTick:
				self.nextAzimuthTick = app.GetTime() + 1.0
				background.MobileWeatherSetCelestialAzimuth(sunAz, moonAz, 0)

			if target["precip"][0] == PRECIP_NONE:
				self.__SetPrecipitation(target["precip"], PRECIP_RAMP_OUT)
			else:
				self.__SetPrecipitation(target["precip"], PRECIP_RAMP_IN)

		self.__UpdateSound(currentPrecip)
		self.__UpdateWidget(target)

	# ------------------------------------------------------------------ sound

	def __UpdateSound(self, currentPrecip):
		wanted = ""
		soundFile = PRECIP_SOUND.get(self.precip[0], "")
		if soundFile:
			if currentPrecip >= 0.3 or (self.soundFile == soundFile and currentPrecip >= 0.15):
				wanted = soundFile
		elif self.soundFile and currentPrecip >= 0.15:
			# the rain is still leaving
			wanted = self.soundFile
		if wanted == self.soundFile:
			return
		self.__StopSound()
		if wanted:
			try:
				snd.FadeInMusic(wanted)
				self.soundFile = wanted
			except:
				self.soundFile = ""

	def __StopSound(self):
		if not self.soundFile:
			return
		try:
			snd.FadeOutMusic(self.soundFile)
		except:
			pass
		self.soundFile = ""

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
		self.widget.SetInfo(target["hour"], _GetIconSet(target["phase"], target["weather"]),
			_GetLabel(target["phase"], target["weather"]))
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
