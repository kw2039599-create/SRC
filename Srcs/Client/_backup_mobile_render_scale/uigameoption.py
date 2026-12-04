import os
import cPickle
import ui
import grp
import app
import wndMgr
import uiToolTip
import uiScriptLocale
import snd
import systemSetting
import net
import chat
import localeInfo
import constInfo
import chrmgr
import player
import uiPrivateShopBuilder
import interfaceModule
import dbg
import musicInfo
import uiSelectMusic
import background

if getattr(app, "ENABLE_OPENGL", 0):
	for _mod, _attr in ((localeInfo, "MUSIC_METIN2_DEFAULT_THEMA"), (uiScriptLocale, "OPTION_MUSIC_DEFAULT_THEMA"), (uiSelectMusic, "DEFAULT_THEMA")):
		if hasattr(_mod, _attr) and isinstance(getattr(_mod, _attr), str):
			setattr(_mod, _attr, getattr(_mod, _attr).replace("Metin2", "WorldOnline").replace("METIN2", "WorldOnline").replace("metin2", "WorldOnline"))
import uiCommon
from _weakref import proxy

if app.__BL_ENVIRONMENT_EFFECT_OPTION__:
	import uiPhaseCurtain

SCROLL_PADDING = 20
MUSIC_FILENAME_MAX_LEN = 25
LOOTING_SYSTEM_IMG_PATH = "d:/ymir work/ui/game/looting/"
GAMEOPTION_PATH = "d:/ymir work/ui/gameoption/"
ROOT_PUBLIC_PATH = "d:/ymir work/ui/public/"

blockMode = 0
viewChatMode = 0


def _NoArabicCall(func, *args, **kwargs):
	orig = getattr(localeInfo, "IsARABIC", None)
	try:
		if orig:
			localeInfo.IsARABIC = lambda: False
		return func(*args, **kwargs)
	finally:
		if orig:
			localeInfo.IsARABIC = orig


def _GetLocaleText(key, default=""):
	val = getattr(uiScriptLocale, key, None)
	if val:
		return val
	val = getattr(localeInfo, key, None)
	if val:
		return val
	return default


def _LootImg(name):
	# pick-up filter pictures; on mobile the new ones of the same size (uimobileoptskin.py)
	original = LOOTING_SYSTEM_IMG_PATH + name + ".sub"
	if getattr(app, "ENABLE_OPENGL", 0):
		try:
			import uiMobileOptSkin
			return uiMobileOptSkin.LootImage(name, original)
		except:
			pass
	return original


def _ReplaceSliderBackgroundWithImageBox(slider):
	if not isinstance(slider, ui.SliderBar):
		return
	oldBg = getattr(slider, "backGroundImage", None)
	if oldBg and isinstance(oldBg, ui.ExpandedImageBox):
		oldBg.Hide()
		img = ui.ImageBox()
		img.SetParent(slider)
		img.LoadImage("d:/ymir work/ui/game/windows/sliderbar.sub")
		img.Show()
		slider.backGroundImage = img
		if hasattr(slider, "cursor") and slider.cursor:
			slider.cursor.SetTop()


def _ApplyClipMaskRecursive(widget, maskWindow):
	if not getattr(app, "__BL_CLIP_MASK__", False) or not widget or not maskWindow:
		return
	if isinstance(widget, ui.SliderBar):
		_ReplaceSliderBackgroundWithImageBox(widget)
	try:
		if hasattr(widget, "SetClippingMaskWindow"):
			widget.SetClippingMaskWindow(maskWindow)
	except:
		pass
	for subAttr in (
		"ButtonText", "ToolTipText", "backGroundImage", "cursor",
		"title_img", "title_text", "title", "option_title", "option_btn",
		"desc_title", "desc_title_text", "range_img", "range_min_value", "range_max_value"
	):
		subWidget = getattr(widget, subAttr, None)
		if subWidget and subWidget is not widget:
			_ApplyClipMaskRecursive(subWidget, maskWindow)
	for child in getattr(widget, "Children", []):
		if child and child is not widget:
			_ApplyClipMaskRecursive(child, maskWindow)


def _GetSavedCfgRainLevel():
	if hasattr(systemSetting, "GetRainModeOption") and not systemSetting.GetRainModeOption():
		return 0
	if hasattr(systemSetting, "GetRainLevel"):
		lvl = systemSetting.GetRainLevel()
		if lvl in (0, 1, 3):
			return lvl
	try:
		cfgName = "worldonline.cfg" if getattr(app, "ENABLE_OPENGL", 0) else "metin2.cfg"
		with open(cfgName, "r") as f:
			for line in f:
				parts = line.strip().split()
				if len(parts) >= 2 and parts[0].upper() == "RAIN_LEVEL":
					lvl = int(parts[1])
					if lvl in (0, 1, 3):
						return lvl
	except:
		pass
	if hasattr(systemSetting, "GetRainModeOption") and systemSetting.GetRainModeOption():
		return 3
	return 0


# ==========================================================
# KEYBOARD CONFIGURATION DEFINITIONS & HELPER
# ==========================================================
DIK_KEY_NAMES = {
	app.DIK_1: "1", app.DIK_2: "2", app.DIK_3: "3", app.DIK_4: "4",
	app.DIK_5: "5", app.DIK_6: "6", app.DIK_7: "7", app.DIK_8: "8", app.DIK_9: "9", app.DIK_0: "0",
	app.DIK_F1: "F1", app.DIK_F2: "F2", app.DIK_F3: "F3", app.DIK_F4: "F4",
	app.DIK_F5: "F5", app.DIK_F6: "F6", app.DIK_F7: "F7", app.DIK_F8: "F8",
	app.DIK_F9: "F9", app.DIK_F10: "F10",
	getattr(app, "DIK_F11", 87): "F11", getattr(app, "DIK_F12", 88): "F12",
	app.DIK_Q: "Q", app.DIK_W: "W", app.DIK_E: "E", app.DIK_R: "R", app.DIK_T: "T",
	app.DIK_Y: "Y", app.DIK_U: "U", app.DIK_I: "I", app.DIK_O: "O", app.DIK_P: "P",
	app.DIK_A: "A", app.DIK_S: "S", app.DIK_D: "D", app.DIK_F: "F", app.DIK_G: "G",
	app.DIK_H: "H", app.DIK_J: "J", app.DIK_K: "K", app.DIK_L: "L",
	app.DIK_Z: "Z", app.DIK_X: "X", app.DIK_C: "C", app.DIK_V: "V", app.DIK_B: "B",
	app.DIK_N: "N", app.DIK_M: "M",
	app.DIK_UP: "UP", app.DIK_DOWN: "DOWN", app.DIK_LEFT: "LEFT", app.DIK_RIGHT: "RIGHT",
	app.DIK_SPACE: "SPACE", app.DIK_GRAVE: "`", app.DIK_COMMA: ",",
	app.DIK_ADD: "+", app.DIK_SUBTRACT: "-", app.DIK_SYSRQ: "PRINTSCREEN",
	app.DIK_PGUP: "PAGEUP", app.DIK_PGDN: "PAGEDOWN",
	app.DIK_NUMPAD2: "NUMPAD2", app.DIK_NUMPAD4: "NUMPAD4",
	app.DIK_NUMPAD6: "NUMPAD6", app.DIK_NUMPAD8: "NUMPAD8", app.DIK_NUMPAD9: "NUMPAD9",
	app.DIK_TAB: "TAB", app.DIK_LALT: "ALT", app.DIK_LCONTROL: "CTRL", app.DIK_LSHIFT: "SHIFT",
}

KEY_SECTIONS_SPEC = (
	("HEADER", "KEYCHANGE_BASEACTION", "«·Õ—ﬂ… Ê«·√Ê«„— «·√”«”Ì…"),
	("ACT", "MOVE_UP_1", "KEYCHANGE_UP1", " Õ—ﬂ ··√„«„ 1", (None, app.DIK_W)),
	("ACT", "MOVE_DOWN_1", "KEYCHANGE_DOWN1", " Õ—ﬂ ··Œ·› 1", (None, app.DIK_S)),
	("ACT", "MOVE_LEFT_1", "KEYCHANGE_LEFT1", " Õ—ﬂ ··Ì”«— 1", (None, app.DIK_A)),
	("ACT", "MOVE_RIGHT_1", "KEYCHANGE_RIGHT1", " Õ—ﬂ ··Ì„Ì‰ 1", (None, app.DIK_D)),
	("ACT", "MOVE_UP_2", "KEYCHANGE_UP2", " Õ—ﬂ ··√„«„ 2", (None, app.DIK_UP)),
	("ACT", "MOVE_DOWN_2", "KEYCHANGE_DOWN2", " Õ—ﬂ ··Œ·› 2", (None, app.DIK_DOWN)),
	("ACT", "MOVE_LEFT_2", "KEYCHANGE_LEFT2", " Õ—ﬂ ··Ì”«— 2", (None, app.DIK_LEFT)),
	("ACT", "MOVE_RIGHT_2", "KEYCHANGE_RIGHT2", " Õ—ﬂ ··Ì„Ì‰ 2", (None, app.DIK_RIGHT)),
	("ACT", "ATTACK", "KEYCHANGE_ATTACK", "ÂÃÊ„", (None, app.DIK_SPACE)),
	("ACT", "PICKUP_1", "KEYCHANGE_ROOT1", "«· ﬁ«ÿ «·€‰«∆„ 1", (None, app.DIK_GRAVE)),
	("ACT", "PICKUP_2", "KEYCHANGE_ROOT2", "«· ﬁ«ÿ «·€‰«∆„ 2", (None, app.DIK_Z)),
	("ACT", "SCREENSHOT", "KEYCHANGE_SCREENSHOT", "·ﬁÿ… ‘«‘…", (None, app.DIK_SYSRQ)),

	("HEADER", "GAME_OPTION_KEYSETTING_MOUNT", "«·Õ’«‰ Ê«·œÊ«»"),
	("ACT", "MOUNT_RIDE", "KEYCHANGE_RIDE", "—ﬂÊ» / ‰“Ê· «·œ«»…", ("CTRL", app.DIK_G)),
	("ACT", "MOUNT_SEAL", "KEYCHANGE_RIDE_SEAL", "Œ „ «·œ«»…", ("CTRL", app.DIK_J)),
	("ACT", "HORSE_RIDE", "KEYCHANGE_RIDE_HORSE", "—ﬂÊ» «·Õ’«‰", ("CTRL", app.DIK_H)),
	("ACT", "HORSE_DISMISS", "KEYCHANGE_RIDE_BYE", "’—› «·Õ’«‰", ("CTRL", app.DIK_B)),
	("ACT", "HORSE_FEED", "KEYCHANGE_RIDE_PEED", "≈ÿ⁄«„ «·Õ’«‰", ("CTRL", app.DIK_F)),

	("HEADER", "KEYCHANGE_INTERFACE", "‰Ê«›– «··⁄»…"),
	("ACT", "WND_STATUS", "KEYCHANGE_STATUS_WINDOW", "«·‘Œ’Ì…", (None, app.DIK_C)),
	("ACT", "WND_SKILL", "KEYCHANGE_SKILL_WINDOW", "«·„Â«—« ", (None, app.DIK_V)),
	("ACT", "WND_QUEST", "KEYCHANGE_QUEST_WINDOW", "«·„Â«„", (None, app.DIK_N)),
	("ACT", "WND_INVENTORY", "KEYCHANGE_INVENTORY_WINDOW", "«·Ã—œ", (None, app.DIK_I)),
	("ACT", "WND_SPECIAL_STORAGE", "KEYCHANGE_SPECIAL_STORAGE", "«·Ã—œ «·≈÷«›Ì", (None, app.DIK_K)),
	("ACT", "WND_DRAGON_SOUL", "KEYCHANGE_DDS_WINDOW", "ﬂÌ„Ì«¡ ÕÃ— «· ‰Ì‰", (None, app.DIK_O)),
	("ACT", "ACTIVATE_DRAGON_SOUL", "KEYCHANGE_DSS1", " ›⁄Ì· ÕÃ— «· ‰Ì‰", ("CTRL", app.DIK_V)),
	("ACT", "WND_PET", "KEYCHANGE_PET_WINDOW", "«·—›Ìﬁ", (None, app.DIK_P)),
	("ACT", "WND_AUTOHUNT", "KEYCHANGE_AUTO_WINDOW", "«·’Ìœ «· ·ﬁ«∆Ì", ("CTRL", app.DIK_K)),
	("ACT", "WND_MINIMAP", "KEYCHANGE_MINIMAP_WINDOW", "«·Œ—Ìÿ… «·ﬂ»Ì—…", (None, app.DIK_M)),
	("ACT", "WND_MESSENGER", "KEYCHANGE_MESSENGER_WINDOW", "«·√’œﬁ«¡ / «·„Ã „⁄", ("ALT", app.DIK_M)),
	("ACT", "WND_GUILD", "KEYCHANGE_GUILD_WINDOW", "«·—«»ÿ…", ("ALT", app.DIK_G)),
	("ACT", "WND_CHAT_LOG", "KEYCHANGE_CHAT_WINDOW", "”Ã· «·œ—œ‘…", (None, app.DIK_L)),
	("ACT", "WND_HELP", "KEYCHANGE_HELP_WINDOW", "«·„”«⁄œ…", (None, app.DIK_H)),
	("ACT", "WND_EMOTICON", "KEYCHANGE_ACTION_WINDOW", "«·„‘«⁄—", (None, app.DIK_B)),
	("ACT", "QUEST_SCROLL_TOGGLE", "KEYCHANGE_QUEST_SCROLL_ONOFF", "≈ŸÂ«—/≈Œ›«¡ «·„Â«„", ("CTRL", app.DIK_Q)),
	("ACT", "MINIMAP_PLUS", "KEYCHANGE_MINIMAP_PLUS", " ﬂ»Ì— «·Œ—Ìÿ…", (None, app.DIK_ADD)),
	("ACT", "MINIMAP_MINUS", "KEYCHANGE_MINIMAP_MINER", " ’€Ì— «·Œ—Ìÿ…", (None, app.DIK_SUBTRACT)),
	("ACT", "WND_MOVE_CHANNEL", "KEYCHANGE_MOVE_CHANNEL", " €ÌÌ— «·ﬁ‰«…", (None, app.DIK_X)),
	("ACT", "WND_SWITCHBOT", "KEYCHANGE_SWITCHBOT", "„»œ· «·”Õ—", (None, app.DIK_F6)),
	("ACT", "WND_LOOTING", "KEYCHANGE_LOOTING", "›· — «·«· ﬁ«ÿ", (None, app.DIK_F7)),
	("ACT", "WND_IKASHOP_SEARCH", "KEYCHANGE_SHOP_SEARCH", "»ÕÀ «·„ «Ã—", (None, app.DIK_F8)),
	("ACT", "WND_IKASHOP_MYSHOP", "KEYCHANGE_MYSHOP", "„ Ã— «·√Ê›·«Ì‰", (None, app.DIK_Y)),
	("ACT", "WND_EVENT_CALENDAR", "KEYCHANGE_INGAMEEVENT", " ﬁÊÌ„ «·›⁄«·Ì« ", (None, getattr(app, "DIK_F11", 87))),
	("ACT", "WND_RENDER_TARGET", "KEYCHANGE_RENDER_TARGET", "„⁄«Ì‰… «·⁄ «œ", (None, getattr(app, "DIK_F12", 88))),
	("ACT", "WND_WORLD_BOSS", "KEYCHANGE_WORLD_BOSS", "“⁄Ì„ «·⁄«·„", ("CTRL", app.DIK_E)),
	("ACT", "WND_REAPER_BOSS", "KEYCHANGE_REAPER_BOSS", "’Ìœ «·√”Ì«œ", ("CTRL", app.DIK_A)),

	("HEADER", "GAME_OPTION_KEYSETTING_CAMERA", "«·ﬂ«„Ì—« Ê«·„‰ŸÊ—"),
	("ACT", "CAM_RIGHT_1", "KEYCHANGE_CAM_RIGHT1", " œÊÌ— ··Ì„Ì‰ 1", (None, app.DIK_E)),
	("ACT", "CAM_LEFT_1", "KEYCHANGE_CAM_LEFT1", " œÊÌ— ··Ì”«— 1", (None, app.DIK_Q)),
	("ACT", "CAM_ZOOM_IN_1", "KEYCHANGE_CAM_ZOOM_IN1", " ﬁ—Ì» «·ﬂ«„Ì—« 1", (None, app.DIK_R)),
	("ACT", "CAM_ZOOM_OUT_1", "KEYCHANGE_CAM_ZOOM_OUT1", " »⁄Ìœ «·ﬂ«„Ì—« 1", (None, app.DIK_F)),
	("ACT", "CAM_DOWN_1", "KEYCHANGE_CAM_DOWN1", "≈„«·… ··√⁄·Ï 1", (None, app.DIK_T)),
	("ACT", "CAM_UP_1", "KEYCHANGE_CAM_UP1", "≈„«·… ··√”›· 1", (None, app.DIK_G)),
	("ACT", "CAM_FIRST_PERSON", "KEYCHANGE_FIRST_PERSON", "„‰ŸÊ— «·‘Œ’ «·√Ê·", (None, app.DIK_F9)),
	("ACT", "CAM_STATIC", "KEYCHANGE_STATIC_CAM", "«·ﬂ«„Ì—« «·Õ—…", (None, app.DIK_F10)),

	("HEADER", "KEYCHANGE_SLOT_KET", "Œ«‰«  «·«Œ ’«—"),
	("ACT", "SLOT_1", "KEYCHANGE_SLOT1", "Œ«‰… ”—Ì⁄… 1", (None, app.DIK_1)),
	("ACT", "SLOT_2", "KEYCHANGE_SLOT2", "Œ«‰… ”—Ì⁄… 2", (None, app.DIK_2)),
	("ACT", "SLOT_3", "KEYCHANGE_SLOT3", "Œ«‰… ”—Ì⁄… 3", (None, app.DIK_3)),
	("ACT", "SLOT_4", "KEYCHANGE_SLOT4", "Œ«‰… ”—Ì⁄… 4", (None, app.DIK_4)),
	("ACT", "SLOT_5", "KEYCHANGE_SLOT5", "Œ«‰… ”—Ì⁄… F1", (None, app.DIK_F1)),
	("ACT", "SLOT_6", "KEYCHANGE_SLOT6", "Œ«‰… ”—Ì⁄… F2", (None, app.DIK_F2)),
	("ACT", "SLOT_7", "KEYCHANGE_SLOT7", "Œ«‰… ”—Ì⁄… F3", (None, app.DIK_F3)),
	("ACT", "SLOT_8", "KEYCHANGE_SLOT8", "Œ«‰… ”—Ì⁄… F4", (None, app.DIK_F4)),
)


def FormatKeyBindText(bindTuple):
	if not bindTuple:
		return "-"
	mod, key = bindTuple
	kName = DIK_KEY_NAMES.get(key, "KEY_%d" % int(key))
	if mod:
		return "%s + %s" % (mod, kName)
	return kName


def GetDefaultKeyBindsDict():
	d = {}
	for row in KEY_SECTIONS_SPEC:
		if row[0] == "ACT":
			d[row[1]] = row[4]
	return d


# ==========================================================
# LOOTING SYSTEM VISUAL CLASSES (Adapted for Tab 4)
# ==========================================================
class FilterRange:
	def __init__(self, root_parent, parent, title, min_val, max_val, get_cb, set_cb):
		self.x = 0
		self.y = 0
		self.min_val = min_val
		self.max_val = max_val
		self.get_cb = get_cb
		self.set_cb = set_cb

		self.desc_title = ui.ImageBox()
		self.desc_title.SetParent(parent)
		self.desc_title.AddFlag("not_pick")
		self.desc_title.LoadImage(_LootImg("sub_topic_title_bg"))
		self.desc_title.Show()

		self.desc_title_text = ui.TextLine()
		self.desc_title_text.SetParent(self.desc_title)
		self.desc_title_text.SetPosition(self.desc_title.GetWidth() / 2, self.desc_title.GetHeight() / 2)
		self.desc_title_text.SetVerticalAlignCenter()
		self.desc_title_text.SetHorizontalAlignCenter()
		self.desc_title_text.SetText(title)
		self.desc_title_text.Show()

		self.range_img = ui.ImageBox()
		self.range_img.SetParent(parent)
		self.range_img.AddFlag("not_pick")
		self.range_img.LoadImage(_LootImg("range_value_bg"))
		self.range_img.Show()

		self.range_min_value = ui.EditLine()
		self.range_min_value.SetParent(self.range_img)
		self.range_min_value.SetPosition(-22, 3)
		self.range_min_value.SetSize(36, 15)
		self.range_min_value.SetNumberMode()
		self.range_min_value.SetMax(3)
		self.range_min_value.SetEscapeEvent(ui.__mem_func__(root_parent.Close))
		self.range_min_value.Show()

		self.range_max_value = ui.EditLine()
		self.range_max_value.SetParent(self.range_img)
		self.range_max_value.SetPosition(30, 3)
		self.range_max_value.SetSize(36, 15)
		self.range_max_value.SetNumberMode()
		self.range_max_value.SetMax(3)
		self.range_max_value.SetEscapeEvent(ui.__mem_func__(root_parent.Close))
		self.range_max_value.Show()

		self.range_min_value.SetReturnEvent(ui.__mem_func__(self.EditLineKillFocus))
		self.range_min_value.SetTabEvent(ui.__mem_func__(self.EditLineKillFocus))
		self.range_max_value.SetReturnEvent(ui.__mem_func__(self.EditLineKillFocus))
		self.range_max_value.SetTabEvent(ui.__mem_func__(self.EditLineKillFocus))

		if getattr(app, "__BL_CLIP_MASK__", False):
			self.desc_title.SetClippingMaskWindow(parent)
			self.desc_title_text.SetClippingMaskWindow(parent)
			self.range_img.SetClippingMaskWindow(parent)
			self.range_min_value.SetClippingMaskWindow(parent)
			self.range_max_value.SetClippingMaskWindow(parent)
		self.Refresh()

	def UpdatePosition(self, pos):
		self.desc_title.SetPosition(self.x, self.y - pos)
		self.range_img.SetPosition(self.x + 140, self.y - pos - 1)

	def Arrange(self, pos_x, pos_y):
		self.x = pos_x
		self.y = pos_y
		self.desc_title.SetPosition(self.x, self.y)
		self.range_img.SetPosition(self.x + 140, self.y - 1)

	def Refresh(self):
		c_min, c_max = self.get_cb()
		self.range_min_value.SetText(str(c_min))
		self.range_max_value.SetText(str(c_max))

	def EditLineKillFocusAll(self):
		self.EditLineKillFocus()
		self.range_min_value.KillFocus()
		self.range_max_value.KillFocus()

	def EditLineKillFocus(self):
		try:
			min_val = int(self.range_min_value.GetText())
			max_val = int(self.range_max_value.GetText())
			min_val = max(min_val, self.min_val)
			max_val = min(max_val, self.max_val)
		except:
			min_val = self.min_val
			max_val = self.max_val

		if min_val > max_val:
			min_val = max_val

		self.set_cb(min_val, max_val)
		self.Refresh()

		if self.range_min_value.IsFocus():
			self.range_min_value.KillFocus()
			self.range_max_value.SetFocus()
		elif self.range_max_value.IsFocus():
			self.range_max_value.KillFocus()
			self.range_min_value.SetFocus()


class FilterOption:
	def __init__(self, parent, title, get_cb, set_cb, arg, refresh_all_cb=None):
		self.x = 0
		self.y = 0
		self.get_cb = get_cb
		self.set_cb = set_cb
		self.arg = arg
		self.refresh_all_cb = refresh_all_cb

		self.option_title = ui.Button()
		self.option_title.SetParent(parent)
		self.option_title.SetEvent(ui.__mem_func__(self.__ToggleChecked))
		self.option_title.SetUpVisual(_LootImg("select_sub_title_bg"))
		self.option_title.SetOverVisual(_LootImg("select_sub_title_bg"))
		self.option_title.SetDownVisual(_LootImg("select_sub_title_bg"))
		self.option_title.SetText(title)
		self.option_title.Show()

		self.option_btn = ui.ImageBox()
		self.option_btn.SetParent(self.option_title)
		self.option_btn.AddFlag("not_pick")
		self.option_btn.SetPosition(105, 1)
		self.option_btn.Show()
		if getattr(app, "__BL_CLIP_MASK__", False):
			self.option_title.SetClippingMaskWindow(parent)
			if self.option_title.ButtonText:
				self.option_title.ButtonText.SetClippingMaskWindow(parent)
			self.option_btn.SetClippingMaskWindow(parent)
		self.Refresh()

	def __ToggleChecked(self):
		self.set_cb(self.arg)
		if self.refresh_all_cb:
			self.refresh_all_cb()
		else:
			self.Refresh()

	def Refresh(self):
		is_checked = self.get_cb(self.arg)
		if is_checked:
			self.option_btn.LoadImage(_LootImg("check_box"))
		else:
			self.option_btn.LoadImage(_LootImg("uncheck_box"))

	def UpdatePosition(self, pos):
		self.option_title.SetPosition(self.x, self.y - pos)

	def Arrange(self, pos_x, pos_y):
		self.x = pos_x
		self.y = pos_y
		self.option_title.SetPosition(self.x, self.y)


class FilterCategory:
	def __init__(self, parent, title):
		self.parent = proxy(parent)
		self.x = 0
		self.y = 0
		self.max_y = 0
		self.option_list = []
		self.range_list = []

		self.title = ui.ImageBox()
		self.title.SetParent(parent)
		self.title.AddFlag("not_pick")
		self.title.LoadImage(_LootImg("select_title_bg"))
		self.title.Show()

		self.title_text = ui.TextLine()
		self.title_text.SetParent(self.title)
		self.title_text.SetPosition(self.title.GetWidth() / 2, self.title.GetHeight() / 2)
		self.title_text.SetVerticalAlignCenter()
		self.title_text.SetHorizontalAlignCenter()
		self.title_text.SetText(title)
		self.title_text.Show()
		if getattr(app, "__BL_CLIP_MASK__", False):
			self.title.SetClippingMaskWindow(parent)
			self.title_text.SetClippingMaskWindow(parent)

	def AddOption(self, title, get_cb, set_cb, arg, refresh_all=None):
		self.option_list.append(FilterOption(self.parent, title, get_cb, set_cb, arg, refresh_all))

	def AddRange(self, root_parent, title, min_v, max_v, get_cb, set_cb):
		self.range_list.append(FilterRange(root_parent, self.parent, title, min_v, max_v, get_cb, set_cb))

	def Refresh(self):
		for v in self.option_list:
			v.Refresh()
		for r in self.range_list:
			r.Refresh()

	def GetPositionMaxY(self):
		return self.max_y

	def Arrange(self, pos_x, pos_y):
		self.x = pos_x + 4
		self.y = pos_y
		self.title.SetPosition(self.x, self.y)

		self.max_y = self.y
		to_left = True

		for v in self.option_list:
			if to_left:
				self.max_y += 18
				pos_x = self.x + 6
			else:
				pos_x = self.x + 140

			v.Arrange(pos_x, self.max_y)
			to_left = not to_left

		if len(self.range_list) > 0:
			self.max_y += 1

		for v in self.range_list:
			self.max_y += 19
			v.Arrange(self.x, self.max_y)

	def UpdatePosition(self, pos):
		self.title.SetPosition(self.x, self.y - pos)
		for v in self.option_list:
			v.UpdatePosition(pos)
		for v in self.range_list:
			v.UpdatePosition(pos)


class FilterTopic:
	def __init__(self, parent, title):
		self.parent = proxy(parent)
		self.x = 0
		self.y = 0
		self.category_list = []

		self.title_img = ui.ImageBox()
		self.title_img.SetParent(self.parent)
		self.title_img.AddFlag("not_pick")
		self.title_img.LoadImage(_LootImg("main_topic_title_bg"))
		self.title_img.Show()

		self.title_text = ui.TextLine()
		self.title_text.SetParent(self.title_img)
		self.title_text.SetPosition(self.title_img.GetWidth() / 2, self.title_img.GetHeight() / 2)
		self.title_text.SetVerticalAlignCenter()
		self.title_text.SetHorizontalAlignCenter()
		self.title_text.SetText(title)
		self.title_text.Show()
		if getattr(app, "__BL_CLIP_MASK__", False):
			self.title_img.SetClippingMaskWindow(self.parent)
			self.title_text.SetClippingMaskWindow(self.parent)

	def AddCategory(self, category):
		self.category_list.append(category)

	def Refresh(self):
		for c in self.category_list:
			c.Refresh()

	def GetPositionY(self):
		pos_y = 0
		if len(self.category_list) > 0:
			pos_y = self.category_list[-1].GetPositionMaxY() + 35
		return pos_y

	def Arrange(self, pos_x, pos_y):
		self.y = pos_y
		self.title_img.SetPosition(self.x, self.y)

		pos_y = self.y + 30
		for v in self.category_list:
			v.Arrange(pos_x, pos_y)
			pos_y = v.GetPositionMaxY() + 25

	def UpdatePosition(self, pos):
		if self.title_img:
			self.title_img.SetPosition(self.x, self.y - pos)
		for v in self.category_list:
			v.UpdatePosition(pos)


from uiPickUpFilter import LootingExceptionDialog


# ==========================================================
# MAIN 4-TAB GAME OPTION WINDOW
# ==========================================================
class GameOptionWindow(ui.ScriptWindow):
	def __init__(self):
		ui.ScriptWindow.__init__(self)

		self.Board = None
		self.contentArea = None
		self.tabControl = None
		self.initTargetPageIndex = 0

		self.resetQuestionDlg = None
		self.modalBlocker = None

		self.tabs = []
		self.tabImgs = []

		self.bgBoards = []
		self.clipMasks = []
		self.pages = []

		self.tooltipButton = None
		self.initButton = None
		self.whitelistButton = None
		self.blacklistButton = None
		self.keychangecheckbox = None
		self.keychangeSaveLabel = None

		self.tooltip = uiToolTip.ToolTip()
		self.IsShowToolTip = False

		_NoArabicCall(self.LoadWindow)
		self.Hide()

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def __MakeTabEvent(self, idx):
		return lambda *args: self.SetPage(idx)

	def __MakeShowTip(self, text):
		return lambda *args: self.ShowGameOptionToolTip(text)

	def __MakeHideTip(self):
		return lambda *args: self.CloseGameOptionToolTip()

	def __MakeScrollEvent(self, page):
		return lambda *args: self.UpdateScroll(page)

	def __CreateModalBlocker(self):
		if self.modalBlocker or not self.Board:
			return

		bx, by = self.Board.GetLocalPosition()
		bw = self.Board.GetWidth()
		bh = self.Board.GetHeight()

		blocker = ui.Bar()
		blocker.SetParent(self)
		blocker.SetPosition(bx, by)
		blocker.SetSize(bw, bh)
		try:
			blocker.SetColor(0x00000000)
		except:
			pass

		def __KeepDialogOnTop(*args):
			if self.resetQuestionDlg:
				try:
					self.resetQuestionDlg.SetTop()
				except:
					pass
				if getattr(app, "__BL_MOUSE_WHEEL_TOP_WINDOW__", False):
					wndMgr.ClearWheelTopWindow()
			return True

		blocker.OnMouseLeftButtonDown = __KeepDialogOnTop
		blocker.OnMouseLeftButtonUp = __KeepDialogOnTop
		blocker.OnMouseRightButtonDown = __KeepDialogOnTop
		blocker.OnMouseRightButtonUp = __KeepDialogOnTop
		blocker.OnMouseWheel = __KeepDialogOnTop
		blocker.Show()
		try:
			blocker.SetTop()
		except:
			pass
		self.modalBlocker = blocker

	def __DestroyModalBlocker(self):
		if self.modalBlocker:
			self.modalBlocker.Hide()
			self.modalBlocker = None

	def LoadWindow(self):
		loader = ui.PythonScriptLoader()
		loader.LoadScriptFile(self, "uiscript/gameoptionwindow.py")

		self.Board = self.GetChild("Board")
		self.contentArea = self.GetChild("content_area")
		self.tabControl = self.GetChild("tab_control")
		self.tooltipButton = self.GetChild("tooltip_button")
		self.initButton = self.GetChild("init_button")
		self.whitelistButton = self.GetChild2("whitelist_button")
		self.blacklistButton = self.GetChild2("blacklist_button")
		self.keychangecheckbox = self.GetChild("keychange_save_option_checkbox")

		self.initButton.SAFE_SetEvent(self.__OnClickInitButton)
		self.Board.OnMouseWheel = ui.__mem_func__(self.OnMouseWheel)
		self.Board.SetCloseEvent(ui.__mem_func__(self.Close))

		self.tabs = [
			self.GetChild("tab_button_01"),
			self.GetChild("tab_button_02"),
			self.GetChild("tab_button_03"),
			self.GetChild("tab_button_04"),
		]

		self.tabImgs = [
			self.GetChild("tab_img_01"),
			self.GetChild("tab_img_02"),
			self.GetChild("tab_img_03"),
			self.GetChild("tab_img_04"),
		]

		for img in self.tabImgs:
			img.AddFlag("not_pick")

		isMobileGL = bool(getattr(app, "ENABLE_OPENGL", 0))
		self.option_data = {
			0: _GetLocaleText("GAME_OPTION_SYSTEM2", "ŒÌ«—«  «·‰Ÿ«„"),
			1: _GetLocaleText("GAME_OPTION_GAME2", "ŒÌ«—«  «··⁄»…"),
			2: " Œ’Ì’ Ê«ÃÂ… «·ÃÊ«·" if isMobileGL else _GetLocaleText("GAME_OPTION_KEY2", "≈⁄œ«œ«  ·ÊÕ… «·„›« ÌÕ"),
			3: _GetLocaleText("GAME_OPTION_LOOTING2", "›· — «·«· ﬁ«ÿ"),
		}

		self.option_data2 = {
			0: _GetLocaleText("SYSTEMOPTION_TITLE", "ŒÌ«—«  «·‰Ÿ«„"),
			1: _GetLocaleText("GAMEOPTION_TITLE", "ŒÌ«—«  «··⁄»…"),
			2: " Œ’Ì’ Ê«ÃÂ… «·ÃÊ«·" if isMobileGL else _GetLocaleText("GAME_OPTION_KEY", "≈⁄œ«œ«  ·ÊÕ… «·„›« ÌÕ"),
			3: _GetLocaleText("PICK_UP_TITLE", "›· — «·«· ﬁ«ÿ"),
		}

		for i, btn in enumerate(self.tabs):
			text = self.option_data.get(i, "")
			btn.ShowToolTip = self.__MakeShowTip(text)
			btn.HideToolTip = self.__MakeHideTip()

		w = self.contentArea.GetWidth()
		h = self.contentArea.GetHeight()

		for i in xrange(4):
			bg = ui.ThinBoard2()
			bg.SetParent(self.Board)
			bg.SetPosition(10, 35)
			bg.SetSize(295, 385)
			bg.Hide()
			self.bgBoards.append(bg)

			mask = ui.Window()
			mask.SetParent(bg)
			mask.SetPosition(5, 5)
			mask.SetSize(285, 375)
			mask.Show()
			mask.OnMouseWheel = ui.__mem_func__(self.OnMouseWheel)
			self.clipMasks.append(mask)

		page3 = GameOptionWindow_MobileUI(self, self.clipMasks[2], self.clipMasks[2]) if getattr(app, "ENABLE_OPENGL", 0) else GameOptionWindow_KeyChange(self, self.clipMasks[2], self.clipMasks[2])
		self.pages = [
			GameOptionWindow_System(self.clipMasks[0], self.clipMasks[0]),
			GameOptionWindow_Game(self.clipMasks[1], self.clipMasks[1]),
			page3,
			GameOptionWindow_Looting(self, self.clipMasks[3], self.clipMasks[3]),
		]

		if self.whitelistButton:
			self.whitelistButton.SAFE_SetEvent(self.pages[3].OpenWhitelist)
		if self.blacklistButton:
			self.blacklistButton.SAFE_SetEvent(self.pages[3].OpenBlacklist)

		if self.keychangecheckbox:
			if hasattr(self.pages[2], "ToggleSavePerChar"):
				self.keychangecheckbox.SetPosition(278, 428)
				self.keychangecheckbox.OnMouseLeftButtonUp = ui.__mem_func__(self.pages[2].ToggleSavePerChar)
				lbl = ui.TextLine()
				lbl.SetParent(self.Board)
				lbl.SetPosition(200, 428)
				lbl.SetHorizontalAlignCenter()
				lbl.SetText("Õ›Ÿ Œ«’ »Â–Â «·‘Œ’Ì…")
				lbl.OnMouseLeftButtonUp = ui.__mem_func__(self.pages[2].ToggleSavePerChar)
				lbl.Show()
				self.keychangeSaveLabel = lbl
			else:
				self.keychangecheckbox.Hide()

		for i in xrange(4):
			self.pages[i].mask = self.clipMasks[i]

		for p in self.pages:
			p.SetSize(w, h)
			p.Hide()
			self.SetupScrollForPage(p)

		for i, t in enumerate(self.tabs):
			t.SetEvent(self.__MakeTabEvent(i))

		self.SetPage(0)
		self.__InitMobileSkin()

	def __InitMobileSkin(self):
		# mobile: new look for the buttons and sliders of the settings pages
		self.mobileSkin = None
		if not getattr(app, "ENABLE_OPENGL", 0):
			return
		try:
			import uiMobileOptSkin
			if not uiMobileOptSkin.AssetsAvailable():
				dbg.TraceError("uiGameOption: mobileui/opt pictures not found, the settings pages keep the old controls")
				return
			skin = uiMobileOptSkin.PageSkin()
			for i in xrange(min(3, len(self.pages))):		# the pick-up filter page has its own pictures
				skin.SkinPage(i, self.pages[i], self.clipMasks[i])
			self.mobileSkin = skin
		except Exception as e:
			dbg.TraceError("uiGameOption: mobile control look failed: %s" % str(e))

	def Destroy(self):
		self.Close()
		self.__DestroyMobileOptPanels()
		if getattr(self, "mobileSkin", None):
			self.mobileSkin.Destroy()
			self.mobileSkin = None
		for p in self.pages:
			if hasattr(p, "Destroy"):
				p.Destroy()
		self.pages = []
		self.bgBoards = []
		self.clipMasks = []
		self.tabs = []
		self.tabImgs = []
		self.ClearDictionary()

	def _SetBoardTitleByIndex(self, idx):
		title = self.option_data2.get(idx, "")
		if not title or not self.Board:
			return
		if hasattr(self.Board, "SetTitleName"):
			self.Board.SetTitleName(title)

	def ShowGameOptionToolTip(self, text):
		if not text:
			return
		(pos_x, pos_y) = wndMgr.GetMousePosition()
		self.tooltip.ClearToolTip()
		self.tooltip.SetThinBoardSize(max(90, len(text) * 6 + 24))
		self.tooltip.SetToolTipPosition(pos_x, pos_y - 20)
		self.tooltip.AppendTextLine(text)
		self.tooltip.Show()
		self.IsShowToolTip = True

	def CloseGameOptionToolTip(self):
		if self.tooltip:
			self.tooltip.Hide()
		self.IsShowToolTip = False

	def SetPage(self, idx):
		if len(self.pages) > 2 and hasattr(self.pages[2], "CancelCapturing"):
			self.pages[2].CancelCapturing()
		if len(self.pages) > 3 and hasattr(self.pages[3], "KillRangeFocus"):
			self.pages[3].KillRangeFocus()

		self._SetBoardTitleByIndex(idx)
		self.initTargetPageIndex = idx

		for i in xrange(4):
			if i == idx:
				self.bgBoards[i].Show()
				self.pages[i].Show()
			else:
				self.bgBoards[i].Hide()
				self.pages[i].Hide()

		for i, t in enumerate(self.tabs):
			if i == idx:
				t.Down()
			else:
				t.SetUp()

		for i, img in enumerate(self.tabImgs):
			if i == idx:
				img.Show()
			else:
				img.Hide()

		if self.tooltipButton:
			self.tooltipButton.Hide()

		if self.keychangecheckbox:
			if idx == 2 and not getattr(app, "ENABLE_OPENGL", 0):
				self.keychangecheckbox.Show()
				if self.keychangeSaveLabel:
					self.keychangeSaveLabel.Show()
			else:
				self.keychangecheckbox.Hide()
				if self.keychangeSaveLabel:
					self.keychangeSaveLabel.Hide()

		if self.whitelistButton and self.blacklistButton:
			if idx == 3:
				self.whitelistButton.Show()
				self.blacklistButton.Show()
			else:
				self.whitelistButton.Hide()
				self.blacklistButton.Hide()

		active = self.pages[idx]
		sb = getattr(active, "scrollBar", None)
		if sb:
			sb.SetPos(0.0)

		self.UpdateScroll(active)
		self.SetFocus()

	def __MakePageScrollBar(self):
		# mobile: the wide touch scroll bar (uimobileoptskin.py); anything missing -> the game's own
		if getattr(app, "ENABLE_OPENGL", 0):
			try:
				import uiMobileOptSkin
				if uiMobileOptSkin.AssetsAvailable():
					return uiMobileOptSkin.ScrollBar()
			except Exception as e:
				dbg.TraceError("uiGameOption: mobile scroll bar not used: %s" % str(e))
		return ui.ScrollBar()

	def SetupScrollForPage(self, page):
		scrollBar = self.__MakePageScrollBar()
		scrollBar.SetParent(page)
		scrollBar.SetPosition(268, 0)
		scrollBar.SetScrollBarSize(page.GetHeight() - 10)
		scrollBar.SetScrollStep(0.08)
		scrollBar.Hide()

		page.scrollBar = scrollBar
		scrollBar.SetScrollEvent(self.__MakeScrollEvent(page))
		scrollBar.OnMouseWheel = ui.__mem_func__(self.OnMouseWheel)
		page.OnMouseWheel = ui.__mem_func__(self.OnMouseWheel)

		try:
			for child in page.Children:
				if child == scrollBar:
					continue
				(x, y) = child.GetLocalPosition()
				child.exPos = (x, y)
				child.OnMouseWheel = ui.__mem_func__(self.OnMouseWheel)
		except:
			pass

	def UpdateScroll(self, page):
		if hasattr(page, "OnCustomScroll"):
			page.OnCustomScroll()
			return

		scrollBar = getattr(page, "scrollBar", None)
		if not scrollBar:
			return

		children = getattr(page, "Children", [])
		if not children:
			scrollBar.Hide()
			return

		windowHeight = page.GetHeight()
		visibleH = max(1, windowHeight - SCROLL_PADDING)

		contentBottom = 0
		for child in children:
			if child == scrollBar or not hasattr(child, "exPos"):
				continue
			(_, y) = child.exPos
			bottom = y + child.GetHeight()
			if bottom > contentBottom:
				contentBottom = bottom

		if contentBottom <= visibleH:
			scrollBar.Hide()
			for child in children:
				if child == scrollBar:
					continue
				if hasattr(child, "exPos"):
					(x, y) = child.exPos
					child.SetPosition(x, y)
			return

		scrollLen = max(0, contentBottom - visibleH)
		basePos = min(scrollLen, max(0, int(scrollBar.GetPos() * scrollLen)))

		for child in children:
			if child == scrollBar:
				continue
			if hasattr(child, "exPos"):
				(x, y) = child.exPos
				child.SetPosition(x, y - basePos)

		scrollBar.SetMiddleBarSize(float(visibleH) / float(contentBottom))
		scrollBar.Show()
		scrollBar.SetTop()

	def GetActivePage(self):
		for p in self.pages:
			if p.IsShow():
				return p
		return None

	def OnMouseWheelButtonUp(self):
		page = self.GetActivePage()
		if not page:
			return False
		sb = getattr(page, "scrollBar", None)
		if not sb or not sb.IsShow():
			return False
		sb.OnUp()
		self.UpdateScroll(page)
		return True

	def OnMouseWheelButtonDown(self):
		page = self.GetActivePage()
		if not page:
			return False
		sb = getattr(page, "scrollBar", None)
		if not sb or not sb.IsShow():
			return False
		sb.OnDown()
		self.UpdateScroll(page)
		return True

	def OnMouseWheel(self, nLen):
		if self.resetQuestionDlg:
			return True
		if getattr(app, "ENABLE_OPENGL", 0) and getattr(self, "mobileOptOverlay", None):
			pageIdx = self.MOBILE_OPT_TABS[getattr(self, "mobileOptTabIdx", 0)]["idx"]
			panel = getattr(self, "mOptPanels", {}).get(pageIdx)
			if panel and not getattr(self, "mOptPanelFailed", False):
				panel.Wheel(60 if nLen > 0 else -60)
				return True
		if nLen > 0:
			return self.OnMouseWheelButtonUp()
		return self.OnMouseWheelButtonDown()

	def OnKeyDown(self, key):
		if len(self.pages) > 2 and self.initTargetPageIndex == 2:
			if self.pages[2].OnCaptureKeyDown(key):
				return True
		if key == app.DIK_ESCAPE:
			return self.OnPressEscapeKey()
		return False

	# =========================================================================
	# UNIFIED MOBILE SETTINGS & SYSTEM DRAWER (Phones Only: System + Options + Looting)
	# =========================================================================
	MOBILE_OPT_DRAWER_WIDTH_RATIO = 0.58
	MOBILE_OPT_PAGE_WIDTH_RATIO = 0.86		# settings tabs: the page takes most of the screen
	MOBILE_OPT_WIDTH_SECONDS = 0.24

	def __MobileOptDrawerWidth(self, sw):
		# account tab: the narrow drawer; settings tabs: almost the whole screen. The width glides
		# between the two when the tab changes (the same value is used for drawing and for touches)
		narrow = max(480, int(sw * self.MOBILE_OPT_DRAWER_WIDTH_RATIO))
		wide = narrow
		if getattr(self, "mOptPanelsEnabled", True) and not getattr(self, "mOptPanelFailed", False):
			wide = max(narrow, int(sw * self.MOBILE_OPT_PAGE_WIDTH_RATIO))
		target = 1.0 if getattr(self, "mOptWideTarget", False) else 0.0
		start = getattr(self, "mOptWideFrom", target)
		t = (app.GetTime() - getattr(self, "mOptWideTime", 0.0)) / self.MOBILE_OPT_WIDTH_SECONDS
		if t >= 1.0:
			amount = target
		else:
			t = max(0.0, t)
			amount = start + (target - start) * (1.0 - (1.0 - t) ** 3)
		self.mOptWideNow = amount
		return int(narrow + (wide - narrow) * amount)

	def __MobileOptSidebarWidth(self, sw):
		# the sidebar keeps its size when the drawer is wide
		return max(138, int(max(480, int(sw * self.MOBILE_OPT_DRAWER_WIDTH_RATIO)) * self.MOBILE_OPT_SIDEBAR_RATIO))

	def __SetMobileOptWide(self, wide, instant = False):
		wide = bool(wide)
		if instant:
			self.mOptWideFrom = 1.0 if wide else 0.0
			self.mOptWideTime = -100.0
		elif wide != getattr(self, "mOptWideTarget", False):
			self.mOptWideFrom = getattr(self, "mOptWideNow", 1.0 if not wide else 0.0)
			self.mOptWideTime = app.GetTime()
		self.mOptWideTarget = wide
	MOBILE_OPT_SIDEBAR_RATIO = 0.28
	MOBILE_OPT_TABS = [
		{"idx": -1, "name": "«·Õ”«» Ê«·ﬁ‰«…"},
		{"idx": 0,  "name": "«·‰Ÿ«„ Ê«·ÿﬁ”"},
		{"idx": 1,  "name": "ŒÌ«—«  «··⁄»…"},
		{"idx": 2,  "name": "Ê«ÃÂ… «·ÃÊ«·"},
		{"idx": 3,  "name": "›· — «·«· ﬁ«ÿ"},
	]

	class MobileOptionDrawerOverlay(ui.Window):
		def __init__(self, owner):
			ui.Window.__init__(self, "TOP_MOST")
			self.owner = proxy(owner)
			self.AddFlag("ltr")
			self.SetWindowName("MobileOptionDrawer")

		def __del__(self):
			ui.Window.__del__(self)

		def OnMouseLeftButtonDown(self):
			if self.owner:
				return self.owner._OnDownMobileOptDrawer()
			return True

		def OnMouseLeftButtonUp(self):
			if self.owner:
				return self.owner._OnTapMobileOptDrawer()
			return True

		def OnMouseWheel(self, nLen):
			if self.owner:
				return self.owner.OnMouseWheel(nLen)
			return False

		def OnRender(self):
			if self.owner:
				self.owner._RenderMobileOptDrawer()

	def BindMobileSystemDialog(self, sysDlg):
		self.mobileSysDlg = proxy(sysDlg) if sysDlg else None

	def __MakeMobileOptText(self, parent, text="", color=0xFFE6DFD3):
		t = ui.TextLine()
		t.SetParent(parent)
		t.AddFlag("ltr")
		t.AddFlag("not_pick")
		try:
			# the colour follows the chosen colour preset (uimobiletheme.py)
			import uiMobileTheme
			uiMobileTheme.Paint(t, color)
		except:
			t.SetPackedFontColor(color)
		t.SetOutline()
		t.SetHorizontalAlignCenter()
		t.SetVerticalAlignCenter()
		if text:
			t.SetText(text)
		t.Show()
		return t

	def __SetMobileOptTextPos(self, textLine, sx, sy):
		if not textLine:
			return
		sx = int(sx)
		sy = int(sy)
		textLine.SetPosition(sx, sy)
		gx, _ = textLine.GetGlobalPosition()
		if abs(gx - sx) > 2:
			textLine.SetPosition(int(2 * sx - gx), sy)

	MOBILE_OPT_ANIM_DURATION = 0.22

	def __InitMobileOptDrawer(self):
		if getattr(self, "mobileOptOverlay", None):
			return
		self.mobileOptTabIdx = 0 # 0 = Account/System, 1..4 = Pages 0..3
		self.mobileOptProgress = 0.0
		self.mobileOptTarget = 0.0
		self.mobileOptAnimStart = 0.0
		self.mobileOptStartVal = 0.0
		self.mobileOptClosing = False

		if self.Board:
			self.Board.SetPosition(-5000, -5000)
			self.Board.Hide()
		self.SetSize(0, 0)
		self.SetPosition(-5000, -5000)

		ov = self.MobileOptionDrawerOverlay(self)
		ov.SetPosition(0, 0)
		ov.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
		ov.Hide()
		self.mobileOptOverlay = ov

		self.mOptServerTitle = self.__MakeMobileOptText(ov, "⁄«·„ √Ê‰·«Ì‰", 0xFFFFD700)
		self.mOptServerVer = self.__MakeMobileOptText(ov, "‰”Œ… «·‘›ﬁ —ﬁ„ 1", 0xFFB5B2AC)
		self.mOptHeaderTitle = self.__MakeMobileOptText(ov, "≈⁄œ«œ«  «·‰Ÿ«„ Ê«·Õ”«»", 0xFFFFFFFF)
		self.mOptCloseText = self.__MakeMobileOptText(ov, "≈€·«ﬁ X", 0xFFFF7A7A)
		self.mOptResetText = self.__MakeMobileOptText(ov, "≈⁄«œ…  ⁄ÌÌ‰ «·≈⁄œ«œ« ", 0xFFFFE082)
		self.mOptWhiteText = self.__MakeMobileOptText(ov, "ﬁ«∆„… «·≈” À‰«¡", 0xFF43D164)
		self.mOptBlackText = self.__MakeMobileOptText(ov, "ﬁ«∆„… «·ÕŸ—", 0xFFFF8A80)

		self.mOptTabTexts = [self.__MakeMobileOptText(ov, t["name"], 0xFFB5B2AC) for t in self.MOBILE_OPT_TABS]

		# Spaced Section Headers + Rich Action Cards for Tab 0 ("«·Õ”«» Ê«·ﬁ‰«…")
		self.mOptSecHdr1 = self.__MakeMobileOptText(ov, "«·Œœ„«  Ê«·„ Ã—", 0xFFD6A34A)
		self.mOptSecHdr2 = self.__MakeMobileOptText(ov, "≈œ«—… «·ﬁ‰«… Ê«·‘Œ’Ì…", 0xFFD6A34A)
		self.mOptSecHdr3 = self.__MakeMobileOptText(ov, "«·„€«œ—… Ê«·Œ—ÊÃ", 0xFFFF8A80)
		self.mOptSecHdr4 = self.__MakeMobileOptText(ov, "Õ„«Ì… «·Õ”«» Ê«·»—Ìœ «·≈·ﬂ —Ê‰Ì", 0xFFFFE082)

		# (actKey, titleText, subText, yOffset, bgColor, borderColor, accentColor)
		self.MOBILE_SYS_ACTIONS = [
			("MALL",   "„ Ã— «·»‰Êœ",              "‘—«¡ «·√œÊ«  Ê«·Õ“„ «·Œ«’…",         82,  0xFF282012, 0xFFD6A34A, 0xFFFFD700),
			("MOVECH", " €ÌÌ— «·ﬁ‰«…",             "«·«‰ ﬁ«· «·”—Ì⁄ »Ì‰ ﬁ‰Ê«  «·Œ«œ„",    174, 0xFF14222E, 0xFF44ACCF, 0xFF80D8FF),
			("ESCAPE", "›ﬂ «· ⁄·Ìﬁ",               "≈⁄«œ… «·‘Œ’Ì… ≈·Ï „Êﬁ⁄ ¬„‰",         228, 0xFF1A1815, 0xFF6B5839, 0xFFD6A34A),
			("CHANGE", " €ÌÌ— «·‘Œ’Ì…",            "«·⁄Êœ… ≈·Ï ‘«‘… «Œ Ì«— «·‘Œ’Ì…",     282, 0xFF1A1815, 0xFF6B5839, 0xFFE6DFD3),
			("LOGOUT", " ”ÃÌ· «·Œ—ÊÃ",             "«·Œ—ÊÃ ≈·Ï ‘«‘…  ”ÃÌ· «·œŒÊ·",       374, 0xFF2A1812, 0xFFA65E38, 0xFFFFAB70),
			("EXIT",   "≈‰Â«¡ «··⁄»…",             "≈€·«ﬁ «· ÿ»Ìﬁ »«·ﬂ«„·",              428, 0xFF331414, 0xFFB83838, 0xFFFF6B6B),
			("EMAIL",  "Õ”«»Ì / «·»—Ìœ «·≈·ﬂ —Ê‰Ì", "—»ÿ «·»—Ìœ° ﬂÊœ «·√„«‰° ÊÕ–› «·Õ”«»", 564, 0xFF17241A, 0xFF56B86A, 0xFFFFE082),
		]
		self.mOptSysActionTexts = [self.__MakeMobileOptText(ov, row[1], 0xFFFFFFFF) for row in self.MOBILE_SYS_ACTIONS]
		self.mOptSysActionSubs = [self.__MakeMobileOptText(ov, row[2], 0xFFB5B2AC) for row in self.MOBILE_SYS_ACTIONS]

		# The settings pages were laid out for a mouse. On mobile the whole page is drawn larger (the
		# same way the system dialog is: mobileInput window scale), so every button, slider and line of
		# text is big enough for a finger. The box is as large as the page looks on screen, so a touch
		# anywhere on the enlarged page reaches the page.
		self.mOptScaleBox = None
		self.mOptScaleEnd = None
		self.mOptPageScale = 1.0
		self.mOptPageSize = (295, 385)
		try:
			import mobileInput
			if hasattr(mobileInput, "SetWindowScale") and hasattr(mobileInput, "BeginWindowScale") and hasattr(mobileInput, "EndWindowScale"):
				box = ui.Window()
				box.SetParent(ov)
				box.AddFlag("ltr")
				box.SetPosition(0, 52)
				box.SetSize(295, 385)
				box.Hide()
				endChild = ui.Window()
				endChild.SetParent(box)
				endChild.AddFlag("not_pick")
				endChild.SetPosition(0, 0)
				endChild.SetSize(0, 0)
				endChild.Show()
				selfProxy = proxy(self)
				def _BoxOnRender():
					try:
						selfProxy._BeginMobileOptPageScale()
					except:
						pass
				def _EndOnRender():
					try:
						mobileInput.EndWindowScale()
					except:
						pass
				box.OnRender = _BoxOnRender
				endChild.OnRender = _EndOnRender
				self.mOptScaleBox = box
				self.mOptScaleEnd = endChild
		except:
			self.mOptScaleBox = None
			self.mOptScaleEnd = None

		boardParent = self.mOptScaleBox or ov
		for i in xrange(4):
			self.bgBoards[i].SetParent(boardParent)
			self.bgBoards[i].AddFlag("ltr")
			self.bgBoards[i].Hide()
		if self.mOptScaleEnd:
			self.mOptScaleEnd.SetTop()

	MOBILE_OPT_PAGE_SCALE_MAX = 1.6

	def _BeginMobileOptPageScale(self):
		# called when the page box is drawn: everything inside it is drawn (and touched) enlarged
		box = getattr(self, "mOptScaleBox", None)
		scale = getattr(self, "mOptPageScale", 1.0)
		if not box or abs(scale - 1.0) <= 0.01:
			return
		import mobileInput
		(gx, gy) = box.GetGlobalPosition()
		(pageW, pageH) = self.mOptPageSize
		mobileInput.SetWindowScale(box.hWnd, int(gx), int(gy), int(pageW), int(pageH), float(scale))
		mobileInput.BeginWindowScale(int(gx), int(gy), float(scale))

	# ---- the settings tabs as full mobile pages (uimobileoptpanel.py) ----

	def __RenderMobileOptPanel(self, panel, mainX, mainW, sh, offset):
		# the whole content area is the settings page (uimobileoptpanel.py)
		try:
			(viewX, viewY, viewW, viewH) = self.__MobileOptPanelRect(mainX, mainW, sh)
			panel.Layout(viewX, viewY, viewW, viewH)
			(mouseX, mouseY) = wndMgr.GetMousePosition()
			panel.Update(mouseX, mouseY, self.__IsMobileTouchDown())
			panel.Render(offset)
		except Exception as e:
			self.__MobileOptPanelFailed(e)

	def __MobileOptPanelRect(self, mainX, mainW, sh):
		# the content area between the header line and the bottom buttons
		return (mainX + 14, 50, mainW - 28, (sh - 44 - 14) - 50)

	def __IsMobileTouchDown(self):
		try:
			import mobileInput
			if hasattr(mobileInput, "IsUiTouchDown"):
				return bool(mobileInput.IsUiTouchDown())
		except:
			pass
		return True		# unknown: the release event ends the touch

	def __GetMobileOptPanel(self, pageIdx):
		# None -> the PC page is shown instead (the panel could not be made)
		if getattr(self, "mOptPanelFailed", False) or pageIdx < 0 or pageIdx >= len(self.pages):
			return None
		panels = getattr(self, "mOptPanels", None)
		if panels is None:
			panels = {}
			self.mOptPanels = panels
		if pageIdx in panels:
			return panels[pageIdx]
		panel = None
		try:
			import uiMobileOptPanel
			page = self.pages[pageIdx]
			if pageIdx == 3:
				panel = uiMobileOptPanel.BuildFromLootingPage(self.mobileOptOverlay, page)
			else:
				panel = uiMobileOptPanel.BuildFromScriptPage(self.mobileOptOverlay, page)
			if panel.IsEmpty():
				panel.Destroy()
				panel = None
				dbg.TraceError("uiGameOption: mobile page %d found no settings, the PC page is shown" % pageIdx)
		except Exception as e:
			panel = None
			dbg.TraceError("uiGameOption: mobile page %d failed, the PC page is shown: %s" % (pageIdx, str(e)))
		panels[pageIdx] = panel
		if panel:
			panel.Open()
		return panel

	def __HideMobileOptPanelTouch(self):
		for panel in getattr(self, "mOptPanels", {}).values():
			if panel:
				panel.CancelTouch()

	def __HideMobileOptPanels(self, exceptIdx = -1):
		for idx, panel in getattr(self, "mOptPanels", {}).items():
			if panel and idx != exceptIdx:
				panel.CancelTouch()
				panel.HideTexts()

	def __DestroyMobileOptPanels(self):
		for panel in getattr(self, "mOptPanels", {}).values():
			if panel:
				panel.Destroy()
		self.mOptPanels = {}

	def __MobileOptPanelFailed(self, e):
		# a page that fails while shown: all tabs go back to the PC pages
		dbg.TraceError("uiGameOption: mobile pages switched off: %s" % str(e))
		self.mOptPanelFailed = True
		try:
			self.__HideMobileOptPanels()
		except:
			pass
		self.__SelectMobileOptTab(getattr(self, "mobileOptTabIdx", 0))

	def __PlaceMobileOptBoard(self, pageIdx, mainX, mainW, sh, offset):
		# puts the page of this tab in the content area; returns (x, y, width, height) as it looks on screen
		board = self.bgBoards[pageIdx]
		pageW = board.GetWidth()
		pageH = board.GetHeight()
		box = getattr(self, "mOptScaleBox", None)
		if not box or pageW <= 0 or pageH <= 0:
			x = mainX + max(8, (mainW - pageW) / 2) + offset
			board.SetPosition(x, 52)
			return (x, 52, pageW, pageH)

		# as large as the content area allows (the bottom buttons stay free), at most 1.6 times
		scale = min(float(mainW - 28) / float(pageW), float(sh - 110) / float(pageH))
		scale = max(1.0, min(self.MOBILE_OPT_PAGE_SCALE_MAX, scale))
		shownW = int(pageW * scale)
		shownH = int(pageH * scale)
		x = mainX + max(8, (mainW - shownW) / 2) + offset
		self.mOptPageScale = scale
		self.mOptPageSize = (pageW, pageH)
		if box.GetWidth() != shownW + 2 or box.GetHeight() != shownH + 2:
			box.SetSize(shownW + 2, shownH + 2)
		box.SetPosition(x, 52)
		board.SetPosition(0, 0)
		return (x, 52, shownW, shownH)

	def __DrawSysCardVectorIcon(self, actKey, cx, cy, color):
		"""Draws a crisp vector emblem inside the left icon badge of each System card."""
		grp.SetColor(color)
		if actKey == "MALL":
			# Diamond / Coin emblem
			grp.RenderBox(cx - 5, cy - 5, 10, 10)
			grp.RenderBar(cx - 2, cy - 2, 4, 4)
		elif actKey == "MOVECH":
			# Two horizontal swap arrows
			grp.RenderBar(cx - 6, cy - 4, 12, 2)
			grp.RenderBar(cx + 3, cy - 6, 2, 6)
			grp.RenderBar(cx - 6, cy + 2, 12, 2)
			grp.RenderBar(cx - 5, cy, 2, 6)
		elif actKey == "ESCAPE":
			# Compass / Unstuck target cross
			grp.RenderBox(cx - 5, cy - 5, 10, 10)
			grp.RenderBar(cx - 1, cy - 8, 2, 16)
			grp.RenderBar(cx - 8, cy - 1, 16, 2)
		elif actKey == "CHANGE":
			# Character silhouette
			grp.RenderBox(cx - 3, cy - 7, 6, 6)
			grp.RenderBar(cx - 6, cy + 1, 12, 5)
		elif actKey == "LOGOUT":
			# Doorway + exit arrow
			grp.RenderBox(cx - 6, cy - 6, 8, 12)
			grp.RenderBar(cx - 1, cy - 1, 8, 2)
		elif actKey == "EXIT":
			# Power / X emblem
			grp.RenderLine(cx - 5, cy - 5, 11, 11)
			grp.RenderLine(cx - 4, cy - 5, 11, 11)
			grp.RenderLine(cx + 5, cy - 5, -11, 11)
			grp.RenderLine(cx + 4, cy - 5, -11, 11)
		elif actKey == "EMAIL":
			# Shield / Lock emblem
			grp.RenderBox(cx - 4, cy - 7, 8, 6)
			grp.RenderBar(cx - 7, cy - 1, 14, 9)

	def __SelectMobileOptTab(self, tabSlotIdx):
		self.mobileOptTabIdx = tabSlotIdx
		self.mOptTabTime = app.GetTime()		# the cards / page slide in
		pageIdx = self.MOBILE_OPT_TABS[tabSlotIdx]["idx"]
		isSysTab = (pageIdx == -1)

		for w in [self.mOptSecHdr1, self.mOptSecHdr2, self.mOptSecHdr3, getattr(self, "mOptSecHdr4", None)] + self.mOptSysActionTexts + self.mOptSysActionSubs:
			if w:
				if isSysTab: w.Show()
				else: w.Hide()

		panel = None
		if not isSysTab:
			panel = self.__GetMobileOptPanel(pageIdx)
		self.__HideMobileOptPanels(pageIdx if panel else -1)
		# opening straight onto a settings tab: already wide; switching tabs: the width glides
		self.__SetMobileOptWide(panel is not None, getattr(self, "mobileOptProgress", 0.0) < 0.05)
		if panel:
			panel.Open()

		scaleBox = getattr(self, "mOptScaleBox", None)
		if scaleBox:
			# the page box takes touches: it is only there while a PC settings page is shown
			if isSysTab or panel:
				scaleBox.Hide()
			else:
				scaleBox.Show()

		if isSysTab:
			for i in xrange(4):
				self.bgBoards[i].Hide()
				self.pages[i].Hide()
			self.mOptResetText.Hide()
			self.mOptWhiteText.Hide()
			self.mOptBlackText.Hide()
			self.mOptHeaderTitle.SetText("«·Õ”«» Ê«·ﬁ‰«… Ê«·‰Ÿ«„")
		else:
			self.SetPage(pageIdx)
			self.bgBoards[pageIdx].SetTop()
			self.pages[pageIdx].SetTop()
			if getattr(self, "mOptScaleEnd", None):
				self.mOptScaleEnd.SetTop()		# the enlarging ends after the page
			if panel:
				# the PC page stays loaded (its logic is used) but is not shown
				for i in xrange(4):
					self.bgBoards[i].Hide()
			self.mOptResetText.Show()
			if pageIdx == 3:
				self.mOptWhiteText.Show()
				self.mOptBlackText.Show()
			else:
				self.mOptWhiteText.Hide()
				self.mOptBlackText.Hide()
			self.mOptHeaderTitle.SetText(self.MOBILE_OPT_TABS[tabSlotIdx]["name"])

	def __MobileOptHitTest(self, mx, my):
		# what is under the finger: ("outside" | "tab" | "close" | "card" | "reset" | "white" | "black", index) or None
		sw = wndMgr.GetScreenWidth()
		sh = wndMgr.GetScreenHeight()
		drawerW = self.__MobileOptDrawerWidth(sw)
		currentX = int(-drawerW * (1.0 - getattr(self, "mobileOptProgress", 1.0)))
		sidebarW = self.__MobileOptSidebarWidth(sw)
		mainX = currentX + sidebarW
		mainW = drawerW - sidebarW

		# outside the drawer on the right
		if mx > currentX + drawerW:
			return ("outside", 0)

		# left sidebar
		if currentX <= mx < mainX:
			tabStartY = 66
			tabItemH = 42
			for i in xrange(len(self.MOBILE_OPT_TABS)):
				iy = tabStartY + i * tabItemH
				if iy <= my <= iy + 36:
					return ("tab", i)
			closeY = sh - 48
			if (currentX + 12) <= mx <= (mainX - 12) and closeY <= my <= closeY + 34:
				return ("close", 0)
			return None

		# content area
		pageIdx = self.MOBILE_OPT_TABS[self.mobileOptTabIdx]["idx"]
		padX = mainX + 18
		contentW = mainW - 36

		if pageIdx == -1:
			for i, row in enumerate(self.MOBILE_SYS_ACTIONS):
				by = row[3]
				if padX <= mx <= padX + contentW and by <= my <= by + 44:
					return ("card", i)
		else:
			panel = getattr(self, "mOptPanels", {}).get(pageIdx)
			if panel and not getattr(self, "mOptPanelFailed", False):
				(viewX, viewY, viewW, viewH) = self.__MobileOptPanelRect(mainX, mainW, sh)
				if viewX <= mx < viewX + viewW and viewY <= my < viewY + viewH:
					return ("panel", pageIdx)
			botY = sh - 44
			if botY <= my <= botY + 32:
				if pageIdx == 3:
					btnW = (contentW - 16) / 3
					if padX <= mx <= padX + btnW:
						return ("reset", 0)
					elif (padX + btnW + 8) <= mx <= (padX + btnW * 2 + 8):
						return ("white", 0)
					elif (padX + btnW * 2 + 16) <= mx <= (padX + contentW):
						return ("black", 0)
				else:
					if padX <= mx <= padX + contentW:
						return ("reset", 0)
		return None

	def _OnDownMobileOptDrawer(self):
		self._mobileOptPressedInside = True
		self._mobileOptPressedHit = None
		try:
			mx, my = wndMgr.GetMousePosition()
			hit = self.__MobileOptHitTest(mx, my)
			self._mobileOptPressedHit = hit
			if hit and hit[0] == "panel":
				panel = getattr(self, "mOptPanels", {}).get(hit[1])
				if panel:
					panel.TouchDown(mx, my)
			press = getattr(self, "mOptPress", None)
			if press:
				if hit and hit[0] != "outside" and hit[0] != "panel":
					press.Press(hit)
				else:
					press.Cancel()
		except:
			pass
		return True

	def _OnTapMobileOptDrawer(self):
		press = getattr(self, "mOptPress", None)
		if not getattr(self, "_mobileOptPressedInside", False):
			if press:
				press.Cancel()
			return True
		self._mobileOptPressedInside = False
		if self.resetQuestionDlg and self.resetQuestionDlg.IsShow():
			if press:
				press.Cancel()
			self.__HideMobileOptPanelTouch()
			self.resetQuestionDlg.SetTop()
			return True
		mx, my = wndMgr.GetMousePosition()
		downHit = getattr(self, "_mobileOptPressedHit", None)
		if downHit and downHit[0] == "panel":
			# a touch that began on the settings page ends there, wherever the finger is lifted
			if press:
				press.Cancel()
			panel = getattr(self, "mOptPanels", {}).get(downHit[1])
			if panel:
				try:
					panel.TouchUp(mx, my)
				except Exception as e:
					self.__MobileOptPanelFailed(e)
			return True
		hit = self.__MobileOptHitTest(mx, my)
		if hit and hit[0] == "panel":
			hit = None
		# a button only fires when the finger is lifted on the button it went down on
		if hit and downHit and hit[0] != "outside" and hit != downHit:
			hit = None
		if press:
			press.Release(hit is not None and hit[0] != "outside")
		if not hit:
			return True
		kind, index = hit

		if kind == "outside" or kind == "close":
			self.Close()
			return True

		if kind == "tab":
			self.__SelectMobileOptTab(index)
			return True

		if kind == "card":
			sysDlg = getattr(self, "mobileSysDlg", None)
			for i, (actKey, _, _, by, _, _, _) in enumerate(self.MOBILE_SYS_ACTIONS):
				if i == index:
					self.__FinalizeMobileOptClose()
					if actKey == "EMAIL":
						if hasattr(constInfo, "OpenMobileEmailBindModal"):
							constInfo.OpenMobileEmailBindModal()
						return True
					if sysDlg:
						if actKey == "MALL": sysDlg._SystemDialog__ClickInGameShopButton()
						elif actKey == "MOVECH" and hasattr(sysDlg, "_SystemDialog__ClickMoveChannelButton"): sysDlg._SystemDialog__ClickMoveChannelButton()
						elif actKey == "ESCAPE": sysDlg._SystemDialog__ClickEscapeButton()
						elif actKey == "CHANGE": sysDlg._SystemDialog__ClickChangeCharacterButton()
						elif actKey == "LOGOUT": sysDlg._SystemDialog__ClickLogOutButton()
						elif actKey == "EXIT": sysDlg._SystemDialog__ClickExitButton()
					return True
			return True

		if kind == "reset":
			self.__OnClickInitButton()
		elif kind == "white":
			self.pages[3].OpenWhitelist()
		elif kind == "black":
			self.pages[3].OpenBlacklist()
		return True

	def _RenderMobileOptDrawer(self):
		if not self.IsShow():
			return
		try:
			import mobileInput
			mobileInput.EndWindowScale()
		except:
			pass

		# Smooth cubic ease-out slide-in / slide-out animation
		elapsed = app.GetTime() - getattr(self, "mobileOptAnimStart", 0.0)
		duration = max(0.05, self.MOBILE_OPT_ANIM_DURATION)
		t = min(1.0, max(0.0, elapsed / duration))
		easeOut = 1.0 - ((1.0 - t) ** 3)
		self.mobileOptProgress = self.mobileOptStartVal + (self.mobileOptTarget - self.mobileOptStartVal) * easeOut

		sw = wndMgr.GetScreenWidth()
		sh = wndMgr.GetScreenHeight()

		# the allow / block list dialogs open beside the narrow drawer: no wide page while one is open
		lootingPage = self.pages[3] if len(self.pages) > 3 else None
		subDlgOpen = bool(lootingPage and (
			(getattr(lootingPage, "whitelistDialog", None) and lootingPage.whitelistDialog.IsShow()) or
			(getattr(lootingPage, "blacklistDialog", None) and lootingPage.blacklistDialog.IsShow())
		))
		if not subDlgOpen and len(self.pages) > 0 and hasattr(self.pages[0], "IsMobileSubDialogOpen"):
			subDlgOpen = self.pages[0].IsMobileSubDialogOpen()		# the music list
		if getattr(self, "mOptPanels", None) is not None:
			pageIdx = self.MOBILE_OPT_TABS[getattr(self, "mobileOptTabIdx", 0)]["idx"]
			wantWide = (not subDlgOpen) and pageIdx >= 0 and bool(self.mOptPanels.get(pageIdx))
			if wantWide != getattr(self, "mOptWideTarget", False):
				self.__SetMobileOptWide(wantWide, subDlgOpen)

		drawerW = self.__MobileOptDrawerWidth(sw)
		currentX = int(-drawerW * (1.0 - self.mobileOptProgress))
		sidebarW = self.__MobileOptSidebarWidth(sw)
		mainX = currentX + sidebarW
		mainW = drawerW - sidebarW

		# When Whitelist or Blacklist sub-dialog is open beside the drawer, shrink overlay width to drawerW so the sub-dialog receives all touch events!
		targetOvW = max(1, currentX + drawerW) if subDlgOpen else sw
		if self.mobileOptOverlay.GetWidth() != targetOvW:
			self.mobileOptOverlay.SetSize(targetOvW, sh)

		self.__RenderMobileOptBody(sw, sh, drawerW, currentX, sidebarW, mainX, mainW)

	def __RenderMobileOptBody(self, sw, sh, drawerW, currentX, sidebarW, mainX, mainW):
		# the styled look (uimobileoptstyle.py); if it ever fails, the plain look below takes over
		if not getattr(self, "mOptStyleFailed", False):
			try:
				self.__RenderMobileOptStyled(sw, sh, drawerW, currentX, sidebarW, mainX, mainW)
				return
			except Exception as e:
				self.mOptStyleFailed = True
				dbg.TraceError("uiGameOption: mobile drawer style failed, plain look used: %s" % str(e))
		self.__RenderMobileOptClassic(sw, sh, drawerW, currentX, sidebarW, mainX, mainW)

	def __RenderMobileOptStyled(self, sw, sh, drawerW, currentX, sidebarW, mainX, mainW):
		import uiMobileOptStyle as style

		press = getattr(self, "mOptPress", None)
		if not press:
			press = style.PressTracker()
			self.mOptPress = press
		marker = getattr(self, "mOptTabMarker", None)
		if not marker:
			marker = style.TabMarker()
			self.mOptTabMarker = marker
		# a press that never got its release (finger left the screen elsewhere) must not stay lit
		if press.held is not None:
			try:
				import mobileInput
				if hasattr(mobileInput, "IsUiTouchDown") and not mobileInput.IsUiTouchDown():
					press.Cancel()
			except:
				pass
		tabTime = getattr(self, "mOptTabTime", 0.0)

		style.DrawBackdrop(sw, sh, self.mobileOptProgress)
		style.DrawPanel(currentX, drawerW, sh, sidebarW, 44)
		style.DrawOpenEdge(currentX, drawerW, sh)

		# sidebar: title, tabs with emblems, close button
		self.__SetMobileOptTextPos(self.mOptServerTitle, currentX + sidebarW / 2, 20)
		self.__SetMobileOptTextPos(self.mOptServerVer, currentX + sidebarW / 2, 40)
		style.DrawSidebarTitleOrnament(currentX, sidebarW, 56)

		tabStartY = 66
		tabItemH = 42
		ix = currentX + 12
		iw = sidebarW - 24
		for i, tLine in enumerate(self.mOptTabTexts):
			iy = tabStartY + i * tabItemH
			amount = press.Amount(("tab", i))
			if i != self.mobileOptTabIdx:
				style.DrawTab(ix, iy, iw, 36, amount)
		activeY = marker.Draw(ix, tabStartY + self.mobileOptTabIdx * tabItemH, iw, 36, press.Amount(("tab", self.mobileOptTabIdx)))
		for i, tLine in enumerate(self.mOptTabTexts):
			iy = tabStartY + i * tabItemH
			active = (i == self.mobileOptTabIdx)
			if active:
				iy = activeY
			amount = press.Amount(("tab", i))
			iconColor = style.GOLD_LIGHT + (1.0,) if active else (0.71, 0.70, 0.67, 0.75 + 0.25 * amount)
			style.DrawTabIcon(i, ix + iw - 16, iy + 18, iconColor)
			tLine.SetPackedFontColor(0xFFFFFFFF if (active or amount > 0.0) else 0xFFB5B2AC)
			self.__SetMobileOptTextPos(tLine, ix + (iw - 22) / 2, iy + 18)

		closeY = sh - 48
		style.DrawGlassButton(currentX + 12, closeY, sidebarW - 24, 34, 0xD8331818, 0xFF8C3232, press.Amount(("close", 0)))
		self.__SetMobileOptTextPos(self.mOptCloseText, currentX + sidebarW / 2, closeY + 17)

		# content area
		self.__SetMobileOptTextPos(self.mOptHeaderTitle, mainX + mainW / 2, 22)
		pageIdx = self.MOBILE_OPT_TABS[self.mobileOptTabIdx]["idx"]
		padX = mainX + 18
		contentW = mainW - 36

		if pageIdx == -1:
			headers = (
				(54, self.mOptSecHdr1, (0.84, 0.64, 0.29)),
				(146, self.mOptSecHdr2, (0.84, 0.64, 0.29)),
				(346, self.mOptSecHdr3, (1.0, 0.54, 0.5)),
				(536, getattr(self, "mOptSecHdr4", None), (1.0, 0.88, 0.51)),
			)
			for n, (hy, hText, rgb) in enumerate(headers):
				off = style.SlideOffset(tabTime, n * 2)
				style.DrawSectionHeader(padX + off, hy, contentW, 22, rgb)
				self.__SetMobileOptTextPos(hText, padX + off + contentW / 2, hy + 11)

			cardH = 44
			for i, (actKey, _, _, by, bgCol, brdCol, accCol) in enumerate(self.MOBILE_SYS_ACTIONS):
				amount = press.Amount(("card", i))
				off = style.SlideOffset(tabTime, i + 1)
				cx = padX + off
				style.DrawCard(cx, by, contentW, cardH, bgCol, brdCol, accCol, amount)
				iconBoxX = cx + 8
				iconBoxY = by + 6
				style.DrawIconBadge(iconBoxX, iconBoxY, 32, brdCol, amount)
				self.__DrawSysCardVectorIcon(actKey, iconBoxX + 16, iconBoxY + 16, accCol)
				self.__SetMobileOptTextPos(self.mOptSysActionTexts[i], cx + contentW / 2 + 16, by + 14)
				self.__SetMobileOptTextPos(self.mOptSysActionSubs[i], cx + contentW / 2 + 16, by + 31)
		else:
			off = style.SlideOffset(tabTime, 0)
			panel = self.__GetMobileOptPanel(pageIdx)
			if panel:
				self.__RenderMobileOptPanel(panel, mainX, mainW, sh, off)
			else:
				(pageX, pageY, pageW, pageH) = self.__PlaceMobileOptBoard(pageIdx, mainX, mainW, sh, off)
				style.DrawContentFrame(pageX, pageY, pageW, pageH)

			botY = sh - 44
			style.FadedLine(padX, botY - 10, contentW, style.GOLD, 0.5)
			if pageIdx == 3:
				btnW = (contentW - 16) / 3
				style.DrawGlassButton(padX, botY, btnW, 32, 0xD8231F19, 0xFF6B5839, press.Amount(("reset", 0)))
				self.__SetMobileOptTextPos(self.mOptResetText, padX + btnW / 2, botY + 16)

				wX = padX + btnW + 8
				style.DrawGlassButton(wX, botY, btnW, 32, 0xD81B3B22, 0xFF43D164, press.Amount(("white", 0)))
				self.__SetMobileOptTextPos(self.mOptWhiteText, wX + btnW / 2, botY + 16)

				bX = wX + btnW + 8
				style.DrawGlassButton(bX, botY, btnW, 32, 0xD83A1A1A, 0xFFA83838, press.Amount(("black", 0)))
				self.__SetMobileOptTextPos(self.mOptBlackText, bX + btnW / 2, botY + 16)
			else:
				style.DrawGlassButton(padX, botY, contentW, 32, 0xD8231F19, 0xFF6B5839, press.Amount(("reset", 0)))
				self.__SetMobileOptTextPos(self.mOptResetText, padX + contentW / 2, botY + 16)

	def __RenderMobileOptClassic(self, sw, sh, drawerW, currentX, sidebarW, mainX, mainW):
		# Backdrop & Drawer Panels (Slightly Transparent)
		grp.SetColor(grp.GenerateColor(0.0, 0.0, 0.0, 0.38 * self.mobileOptProgress))
		grp.RenderBar(0, 0, sw, sh)
		grp.SetColor(0xC812100E)
		grp.RenderBar(currentX, 0, drawerW, sh)
		grp.SetColor(0xD20E0C0A)
		grp.RenderBar(currentX, 0, sidebarW, sh)
		grp.SetColor(0xFF2B2620)
		grp.RenderBar(mainX, 0, 1, sh)
		grp.SetColor(0xFF4A3F2F)
		grp.RenderBar(currentX + drawerW - 1, 0, 1, sh)
		grp.SetColor(0xFF24201B)
		grp.RenderBar(mainX, 44, mainW, 1)

		# Sidebar Title & Tabs
		self.__SetMobileOptTextPos(self.mOptServerTitle, currentX + sidebarW / 2, 20)
		self.__SetMobileOptTextPos(self.mOptServerVer, currentX + sidebarW / 2, 40)
		grp.SetColor(0xFF24201B)
		grp.RenderBar(currentX + 10, 56, sidebarW - 20, 1)

		tabStartY = 66
		tabItemH = 42
		for i, tLine in enumerate(self.mOptTabTexts):
			iy = tabStartY + i * tabItemH
			ix = currentX + 12
			iw = sidebarW - 24
			if i == self.mobileOptTabIdx:
				grp.SetColor(0xFF21242B)
				grp.RenderBar(ix, iy, iw, 36)
				grp.SetColor(0xFFD6A34A)
				grp.RenderBar(ix, iy + 5, 3, 26)
				grp.SetColor(0xFF463D2E)
				grp.RenderBox(ix, iy, iw, 36)
				tLine.SetPackedFontColor(0xFFFFFFFF)
			else:
				grp.SetColor(0xFF151310)
				grp.RenderBar(ix, iy, iw, 36)
				grp.SetColor(0xFF2B2620)
				grp.RenderBox(ix, iy, iw, 36)
				tLine.SetPackedFontColor(0xFFB5B2AC)
			self.__SetMobileOptTextPos(tLine, ix + iw / 2, iy + 18)

		closeY = sh - 48
		grp.SetColor(0xFF331818)
		grp.RenderBar(currentX + 12, closeY, sidebarW - 24, 34)
		grp.SetColor(0xFF8C3232)
		grp.RenderBox(currentX + 12, closeY, sidebarW - 24, 34)
		self.__SetMobileOptTextPos(self.mOptCloseText, currentX + sidebarW / 2, closeY + 17)

		# Right Main Area Header
		self.__SetMobileOptTextPos(self.mOptHeaderTitle, mainX + mainW / 2, 22)
		pageIdx = self.MOBILE_OPT_TABS[self.mobileOptTabIdx]["idx"]
		padX = mainX + 18
		contentW = mainW - 36

		if pageIdx == -1:
			# Section 1 Header ("«·Œœ„«  Ê«·„ Ã—")
			grp.SetColor(0xFF262015)
			grp.RenderBar(padX, 54, contentW, 22)
			grp.SetColor(0xFF574B38)
			grp.RenderBox(padX, 54, contentW, 22)
			self.__SetMobileOptTextPos(self.mOptSecHdr1, padX + contentW / 2, 65)

			# Section 2 Header ("≈œ«—… «·ﬁ‰«… Ê«·‘Œ’Ì…")
			grp.SetColor(0xFF262015)
			grp.RenderBar(padX, 146, contentW, 22)
			grp.SetColor(0xFF574B38)
			grp.RenderBox(padX, 146, contentW, 22)
			self.__SetMobileOptTextPos(self.mOptSecHdr2, padX + contentW / 2, 157)

			# Section 3 Header ("«·„€«œ—… Ê«·Œ—ÊÃ")
			grp.SetColor(0xFF2B1616)
			grp.RenderBar(padX, 346, contentW, 22)
			grp.SetColor(0xFF6E2B2B)
			grp.RenderBox(padX, 346, contentW, 22)
			self.__SetMobileOptTextPos(self.mOptSecHdr3, padX + contentW / 2, 357)

			# Section 4 Header ("Õ„«Ì… «·Õ”«» Ê«·»—Ìœ «·≈·ﬂ —Ê‰Ì" - Way below Exit Game)
			grp.SetColor(0xFF162419)
			grp.RenderBar(padX, 536, contentW, 22)
			grp.SetColor(0xFF3E7A4B)
			grp.RenderBox(padX, 536, contentW, 22)
			self.__SetMobileOptTextPos(self.mOptSecHdr4, padX + contentW / 2, 547)

			# Render Spaced Action Cards with Vector Icon Badges & Accent Bars
			cardH = 44
			for i, (actKey, _, _, by, bgCol, brdCol, accCol) in enumerate(self.MOBILE_SYS_ACTIONS):
				# Card body & double bevel border
				grp.SetColor(bgCol)
				grp.RenderBar(padX, by, contentW, cardH)
				grp.SetColor(brdCol)
				grp.RenderBox(padX, by, contentW, cardH)
				grp.SetColor(0xFF0E0C0A)
				grp.RenderBox(padX + 1, by + 1, contentW - 2, cardH - 2)

				# Right gold/colored accent stripe
				grp.SetColor(accCol)
				grp.RenderBar(padX + contentW - 4, by + 4, 3, cardH - 8)

				# Left Icon Badge Socket (32x32) + Vector Icon
				iconBoxX = padX + 8
				iconBoxY = by + 6
				grp.SetColor(0xFF100E0C)
				grp.RenderBar(iconBoxX, iconBoxY, 32, 32)
				grp.SetColor(brdCol)
				grp.RenderBox(iconBoxX, iconBoxY, 32, 32)
				self.__DrawSysCardVectorIcon(actKey, iconBoxX + 16, iconBoxY + 16, accCol)

				# Title & Subtitle Text
				self.__SetMobileOptTextPos(self.mOptSysActionTexts[i], padX + contentW / 2 + 16, by + 14)
				self.__SetMobileOptTextPos(self.mOptSysActionSubs[i], padX + contentW / 2 + 16, by + 31)
		else:
			panel = self.__GetMobileOptPanel(pageIdx)
			if panel:
				self.__RenderMobileOptPanel(panel, mainX, mainW, sh, 0)
			else:
				self.__PlaceMobileOptBoard(pageIdx, mainX, mainW, sh, 0)

			botY = sh - 44
			if pageIdx == 3:
				btnW = (contentW - 16) / 3
				grp.SetColor(0xFF231F19)
				grp.RenderBar(padX, botY, btnW, 32)
				grp.SetColor(0xFF6B5839)
				grp.RenderBox(padX, botY, btnW, 32)
				self.__SetMobileOptTextPos(self.mOptResetText, padX + btnW / 2, botY + 16)

				wX = padX + btnW + 8
				grp.SetColor(0xFF1B3B22)
				grp.RenderBar(wX, botY, btnW, 32)
				grp.SetColor(0xFF43D164)
				grp.RenderBox(wX, botY, btnW, 32)
				self.__SetMobileOptTextPos(self.mOptWhiteText, wX + btnW / 2, botY + 16)

				bX = wX + btnW + 8
				grp.SetColor(0xFF3A1A1A)
				grp.RenderBar(bX, botY, btnW, 32)
				grp.SetColor(0xFFA83838)
				grp.RenderBox(bX, botY, btnW, 32)
				self.__SetMobileOptTextPos(self.mOptBlackText, bX + btnW / 2, botY + 16)
			else:
				grp.SetColor(0xFF231F19)
				grp.RenderBar(padX, botY, contentW, 32)
				grp.SetColor(0xFF6B5839)
				grp.RenderBox(padX, botY, contentW, 32)
				self.__SetMobileOptTextPos(self.mOptResetText, padX + contentW / 2, botY + 16)

	def OnUpdate(self):
		skin = getattr(self, "mobileSkin", None)
		if skin and self.IsShow():
			# the chosen / pressed buttons of the page on screen light up
			skin.Update(getattr(self, "initTargetPageIndex", 0))
		if getattr(app, "ENABLE_OPENGL", 0) and getattr(self, "mobileOptClosing", False):
			elapsed = app.GetTime() - getattr(self, "mobileOptAnimStart", 0.0)
			if elapsed >= max(0.05, self.MOBILE_OPT_ANIM_DURATION):
				self.__FinalizeMobileOptClose()

	def __FinalizeMobileOptClose(self):
		self.mobileOptClosing = False
		self.mobileOptProgress = 0.0
		if getattr(self, "mobileOptOverlay", None):
			self.mobileOptOverlay.Hide()
		ui.ScriptWindow.Hide(self)
		if getattr(app, "__BL_MOUSE_WHEEL_TOP_WINDOW__", False):
			wndMgr.ClearWheelTopWindow()

	def Open(self, pageIndex=0):
		self.Show(pageIndex)
		self.SetTop()

	def Close(self):
		if len(self.pages) > 2 and hasattr(self.pages[2], "CancelCapturing"):
			self.pages[2].CancelCapturing()
		if len(self.pages) > 3 and hasattr(self.pages[3], "CloseSubDialogs"):
			self.pages[3].CloseSubDialogs()

		self.CloseGameOptionToolTip()
		systemSetting.SaveConfig()

		if self.resetQuestionDlg:
			self.resetQuestionDlg.Close()
			self.resetQuestionDlg = None

		self.__DestroyModalBlocker()

		if getattr(app, "ENABLE_OPENGL", 0) and getattr(self, "mobileOptOverlay", None):
			self.__HideMobileOptPanelTouch()
		if getattr(app, "ENABLE_OPENGL", 0) and self.IsShow() and getattr(self, "mobileOptOverlay", None):
			if not getattr(self, "mobileOptClosing", False):
				self.mobileOptClosing = True
				self.mobileOptStartVal = getattr(self, "mobileOptProgress", 1.0)
				self.mobileOptTarget = 0.0
				self.mobileOptAnimStart = app.GetTime()
				return

		self.Hide()

	def OnPressEscapeKey(self):
		if len(self.pages) > 2 and self.initTargetPageIndex == 2 and self.pages[2].IsCapturing():
			self.pages[2].CancelCapturing()
			return True
		if self.resetQuestionDlg:
			self.__OnCancelReset()
			return True
		self.Close()
		return True

	def Show(self, pageIndex=None):
		if len(self.pages) > 0 and hasattr(self.pages[0], "OnShowPage"):
			self.pages[0].OnShowPage()
		if len(self.pages) > 1 and hasattr(self.pages[1], "OnShowPage"):
			self.pages[1].OnShowPage()
		if len(self.pages) > 2 and hasattr(self.pages[2], "OnShowPage"):
			self.pages[2].OnShowPage()
		if len(self.pages) > 3 and hasattr(self.pages[3], "OnShowPage"):
			self.pages[3].OnShowPage()

		if getattr(app, "ENABLE_OPENGL", 0):
			self.__InitMobileOptDrawer()
			self._mobileOptPressedInside = False
			self.mobileOptClosing = False
			self.mobileOptStartVal = getattr(self, "mobileOptProgress", 0.0)
			self.mobileOptTarget = 1.0
			self.mobileOptAnimStart = app.GetTime()
			ui.ScriptWindow.Show(self)
			self.mobileOptOverlay.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
			self.mobileOptOverlay.Show()
			self.mobileOptOverlay.SetTop()
			if pageIndex is None or pageIndex == 0:
				self.__SelectMobileOptTab(0)
			else:
				self.__SelectMobileOptTab(min(4, pageIndex + 1))
			return

		ui.ScriptWindow.Show(self)
		self.SetCenterPosition()
		if getattr(app, "__BL_MOUSE_WHEEL_TOP_WINDOW__", False):
			wndMgr.SetWheelTopWindow(self.hWnd)
		if pageIndex is not None:
			self.SetPage(pageIndex)
		else:
			self.SetPage(self.initTargetPageIndex)

	def Hide(self):
		self.__FinalizeMobileOptClose()

	def OnBlockMode(self, mode):
		global blockMode
		blockMode = mode
		if len(self.pages) > 1 and hasattr(self.pages[1], "OnBlockMode"):
			self.pages[1].OnBlockMode(mode)

	def OnChangePKMode(self):
		if len(self.pages) > 1 and hasattr(self.pages[1], "OnChangePKMode"):
			self.pages[1].OnChangePKMode()

	def __OnClickInitButton(self):
		if self.resetQuestionDlg:
			return

		self.__CreateModalBlocker()

		if getattr(app, "ENABLE_OPENGL", 0):
			origInit = ui.ScriptWindow.__init__
			try:
				def _TopMostInit(wndSelf, layer="TOP_MOST"):
					origInit(wndSelf, "TOP_MOST")
				ui.ScriptWindow.__init__ = _TopMostInit
				dlg = uiCommon.QuestionDialog()
			finally:
				ui.ScriptWindow.__init__ = origInit
		else:
			dlg = uiCommon.QuestionDialog()

		dlg.SetText(_GetLocaleText("GAME_OPTION_INIT_CLEAR", "Â· √‰  „ √ﬂœ „‰ —€» ﬂ ›Ì ≈⁄«œ…  ⁄ÌÌ‰ «·≈⁄œ«œ« ø"))
		dlg.SetAcceptEvent(ui.__mem_func__(self.__OnAcceptReset))
		dlg.SetCancelEvent(ui.__mem_func__(self.__OnCancelReset))
		dlg.OnPressEscapeKey = ui.__mem_func__(self.__OnCancelReset)
		dlg.SetWidth(300)
		dlg.Open()
		self.resetQuestionDlg = dlg

		if getattr(app, "__BL_MOUSE_WHEEL_TOP_WINDOW__", False):
			wndMgr.ClearWheelTopWindow()
		try:
			dlg.SetTop()
		except:
			pass

	def __OnAcceptReset(self):
		if self.resetQuestionDlg:
			self.resetQuestionDlg.Close()
			self.resetQuestionDlg = None

		self.__DestroyModalBlocker()

		idx = getattr(self, "initTargetPageIndex", 0)
		if 0 <= idx < len(self.pages):
			page = self.pages[idx]
			if hasattr(page, "ResetToDefault"):
				page.ResetToDefault()

		if getattr(app, "__BL_MOUSE_WHEEL_TOP_WINDOW__", False) and self.IsShow():
			wndMgr.SetWheelTopWindow(self.hWnd)

	def __OnCancelReset(self):
		if self.resetQuestionDlg:
			self.resetQuestionDlg.Close()
			self.resetQuestionDlg = None

		self.__DestroyModalBlocker()

		if getattr(app, "__BL_MOUSE_WHEEL_TOP_WINDOW__", False) and self.IsShow():
			wndMgr.SetWheelTopWindow(self.hWnd)
		return True


OptionDialog = GameOptionWindow


# ==========================================================
# PAGE 1: SYSTEM OPTIONS (Graphics, Sound, FOV, Weather/Rain)
# ==========================================================
class GameOptionWindow_System(ui.ScriptWindow):
	def __init__(self, parent, mask):
		ui.ScriptWindow.__init__(self)
		self.mask = mask
		self.SetParent(parent)
		self.__Initialize()
		_NoArabicCall(self.__Load)

		if app.__BL_ENVIRONMENT_EFFECT_OPTION__:
			self.curtain = uiPhaseCurtain.PhaseCurtain()
			self.curtain.speed = 0.03
			self.curtain.Hide()

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def __Initialize(self):
		self.ctrlMusicVolume = 0
		self.ctrlSoundVolume = 0
		self.changeMusicButton = 0
		self.selectMusicFile = 0
		self.musicListDlg = 0
		self.changeFOV = None
		self.cameraModeButtonList = []
		self.fogButtonList = []
		self.GraphicsButtonList = []
		self.showNightButtonList = []
		self.nightModeButtonList = []
		self.snowModeButtonList = []
		self.snowTextureModeButtonList = []
		self.RainMode = 0
		self.RainModeOn = False
		self.NightModeOn = 0
		self.SnowModeOn = 0
		self.SnowTextureModeOn = 0
		self.timeWeatherBar = None
		self.pendingWeatherApplyTime = 0.0

	def Destroy(self):
		self.ClearDictionary()
		self.__Initialize()

	def __Load(self):
		pyScriptLoader = ui.PythonScriptLoader()
		pyScriptLoader.LoadScriptFile(self, "uiscript/gameoptionwindow_system.py")

		GetObject = self.GetChild
		self.ctrlMusicVolume = GetObject("music_volume_controller")
		self.ctrlSoundVolume = GetObject("sound_volume_controller")
		self.selectMusicFile = GetObject("bgm_file")
		self.changeMusicButton = GetObject("bgm_button")
		self.changeFOV = self.GetChild2("fov_bar")

		self.cameraModeButtonList.append(GetObject("camera_short"))
		self.cameraModeButtonList.append(GetObject("camera_long"))

		self.fogButtonList.append(GetObject("fog_off"))
		self.fogButtonList.append(GetObject("fog_on"))

		self.GraphicsButtonList.append(GetObject("graphics_level0"))
		self.GraphicsButtonList.append(GetObject("graphics_level3"))
		self.GraphicsButtonList.append(GetObject("graphics_level4"))

		self.showNightButtonList.append(GetObject("showNight_13_button"))
		self.showNightButtonList.append(GetObject("showNight_14_button"))
		self.showNightButtonList.append(GetObject("showNight_16_button"))

		self.nightModeButtonList.append(GetObject("night_mode_off"))
		self.nightModeButtonList.append(GetObject("night_mode_on"))

		self.snowModeButtonList.append(GetObject("snow_mode_off"))
		self.snowModeButtonList.append(GetObject("snow_mode_on"))

		self.snowTextureModeButtonList.append(GetObject("snow_texture_mode_off"))
		self.snowTextureModeButtonList.append(GetObject("snow_texture_mode_on"))

		self.timeWeatherBar = self.GetChild2("time_weather_bar")

		self.ctrlMusicVolume.SetSliderPos(float(systemSetting.GetMusicVolume()))
		self.ctrlMusicVolume.SetEvent(ui.__mem_func__(self.OnChangeMusicVolume))

		self.ctrlSoundVolume.SetSliderPos(float(systemSetting.GetSoundVolume()) / 5.0)
		self.ctrlSoundVolume.SetEvent(ui.__mem_func__(self.OnChangeSoundVolume))

		if getattr(app, "ENABLE_FOV_OPTION", False) and self.changeFOV:
			curFOV = float(systemSetting.GetFOVLevel())
			self.changeFOV.SetSliderPos(max(0.0, min(1.0, (curFOV - 30.0) / 90.0)))
			self.changeFOV.SetEvent(ui.__mem_func__(self.OnChangeFOV))

		self.changeMusicButton.SAFE_SetEvent(self.__OnClickChangeMusicButton)
		if musicInfo.fieldMusic == musicInfo.METIN2THEMA:
			self.selectMusicFile.SetText(uiSelectMusic.DEFAULT_THEMA)
		else:
			self.selectMusicFile.SetText(musicInfo.fieldMusic[:MUSIC_FILENAME_MAX_LEN])

		self.cameraModeButtonList[0].SAFE_SetEvent(self.__OnClickCameraModeShortButton)
		self.cameraModeButtonList[1].SAFE_SetEvent(self.__OnClickCameraModeLongButton)
		self.__ClickRadioButton(self.cameraModeButtonList, constInfo.GET_CAMERA_MAX_DISTANCE_INDEX())

		self.fogButtonList[0].SAFE_SetEvent(self.__OnClickFogModeOffButton)
		self.fogButtonList[1].SAFE_SetEvent(self.__OnClickFogModeOnButton)
		self.RefreshFog()

		self.GraphicsButtonList[0].SAFE_SetEvent(self.__OnClickGraphicsOff)
		self.GraphicsButtonList[1].SAFE_SetEvent(self.__OnClickGraphicsHigh)
		self.GraphicsButtonList[2].SAFE_SetEvent(self.__OnClickGraphicsUltra)
		self.__RefreshGraphicsButtons()

		self.showNightButtonList[0].SAFE_SetEvent(self.__OnClickRainButton1)
		self.showNightButtonList[1].SAFE_SetEvent(self.__OnClickRainButton2)
		self.showNightButtonList[2].SAFE_SetEvent(self.__OnClickRainButton4)

		self.nightModeButtonList[0].SAFE_SetEvent(self.__OnClickNightModeOffButton)
		self.nightModeButtonList[1].SAFE_SetEvent(self.__OnClickNightModeOnButton)

		self.snowModeButtonList[0].SAFE_SetEvent(self.__OnClickSnowModeOffButton)
		self.snowModeButtonList[1].SAFE_SetEvent(self.__OnClickSnowModeOnButton)

		self.snowTextureModeButtonList[0].SAFE_SetEvent(self.__OnClickSnowTextureModeOffButton)
		self.snowTextureModeButtonList[1].SAFE_SetEvent(self.__OnClickSnowTextureModeOnButton)

		if getattr(app, "ENABLE_OPENGL", 0):
			# mobile: the weather is automatic (uiWeatherCycle.py); the manual weather options are hidden
			# and must not touch the sky when this window is built
			self.__HideMobileWeatherControls()
		elif app.__BL_ENVIRONMENT_EFFECT_OPTION__:
			self.__InitNightModeOption()
			self.__InitSnowModeOption()
			self.__InitSnowTextureModeOption()
			self.__InitRainModeOption()
			if self.timeWeatherBar:
				skyboxList = getattr(constInfo, "WEATHER_SKYBOX_LIST", [""])
				maxIdx = max(1, len(skyboxList) - 1)
				curIdx = getattr(constInfo, "WEATHER_SLIDER_INDEX", 0)
				self.timeWeatherBar.SetSliderPos(float(curIdx) / float(maxIdx))
				self.timeWeatherBar.SetEvent(ui.__mem_func__(self.OnChangeTimeWeatherSlider))
			self.__ApplyEnvironment()
			background.EnableSnowTextureMode()

		_ApplyClipMaskRecursive(self, self.mask)

	def __HideMobileWeatherControls(self):
		controls = []
		for buttonList in (self.showNightButtonList, self.nightModeButtonList, self.snowModeButtonList, self.snowTextureModeButtonList):
			controls.extend([btn for btn in buttonList if btn])
		if self.timeWeatherBar:
			controls.append(self.timeWeatherBar)

		rows = []
		for control in controls:
			try:
				(x, y) = control.GetGlobalPosition()
				rows.append((x, y, x + max(1, control.GetWidth()), y + max(1, control.GetHeight())))
				control.Hide()
			except:
				pass

		# their captions: named after the weather, or a text on the same row right next to them
		keys = ("night", "snow", "rain", "weather", "skybox", "environment")
		try:
			elements = self.ElementDictionary.items()
		except:
			elements = []
		for (name, element) in elements:
			if not element or element in controls:
				continue
			try:
				if element.GetHeight() > 40:
					continue
				hide = False
				lowerName = str(name).lower()
				for key in keys:
					if lowerName.find(key) >= 0:
						hide = True
						break
				if not hide and isinstance(element, ui.TextLine):
					(ex, ey) = element.GetGlobalPosition()
					centerY = ey + max(1, element.GetHeight()) / 2
					for (left, top, right, bottom) in rows:
						if top - 4 <= centerY <= bottom + 4 and left - 200 <= ex <= right + 200:
							hide = True
							break
				if hide:
					element.Hide()
			except:
				pass

	def OnShowPage(self):
		if getattr(app, "ENABLE_OPENGL", 0):
			return
		if self.timeWeatherBar:
			skyboxList = getattr(constInfo, "WEATHER_SKYBOX_LIST", [""])
			maxIdx = max(1, len(skyboxList) - 1)
			curIdx = getattr(constInfo, "WEATHER_SLIDER_INDEX", 0)
			self.timeWeatherBar.SetSliderPos(float(curIdx) / float(maxIdx))

	def __ClickRadioButton(self, buttonList, buttonIndex):
		try:
			selButton = buttonList[buttonIndex]
		except IndexError:
			return
		for eachButton in buttonList:
			eachButton.SetUp()
		selButton.Down()

	def OnChangeMusicVolume(self):
		pos = self.ctrlMusicVolume.GetSliderPos()
		snd.SetMusicVolume(pos * net.GetFieldMusicVolume())
		systemSetting.SetMusicVolume(pos)
		systemSetting.SaveConfig()

	def OnChangeSoundVolume(self):
		pos = self.ctrlSoundVolume.GetSliderPos()
		snd.SetSoundVolumef(pos)
		systemSetting.SetSoundVolumef(pos)
		systemSetting.SaveConfig()

	def OnChangeFOV(self):
		if not self.changeFOV:
			return
		pos = self.changeFOV.GetSliderPos()
		if hasattr(systemSetting, "SetFOVLevel"):
			systemSetting.SetFOVLevel(int(30.0 + (pos * 90.0)))
		systemSetting.SaveConfig()

	def __OnClickChangeMusicButton(self):
		if not self.musicListDlg:
			if getattr(app, "ENABLE_OPENGL", 0):
				# mobile: above the options drawer (the drawer is a top-most window)
				origInit = ui.ScriptWindow.__init__
				try:
					def _TopMostInit(wndSelf, layer = "TOP_MOST"):
						origInit(wndSelf, "TOP_MOST")
					ui.ScriptWindow.__init__ = _TopMostInit
					self.musicListDlg = uiSelectMusic.FileListDialog()
				finally:
					ui.ScriptWindow.__init__ = origInit
			else:
				self.musicListDlg = uiSelectMusic.FileListDialog()
			self.musicListDlg.SAFE_SetSelectEvent(self.__OnChangeMusic)
		self.musicListDlg.Open()
		if getattr(app, "ENABLE_OPENGL", 0):
			# beside the drawer, which becomes narrow while the list is open
			try:
				sw = wndMgr.GetScreenWidth()
				sh = wndMgr.GetScreenHeight()
				drawerW = max(480, int(sw * 0.58))
				self.musicListDlg.SetPosition(min(sw - self.musicListDlg.GetWidth() - 8, drawerW + 10), max(40, (sh - self.musicListDlg.GetHeight()) / 2))
				self.musicListDlg.SetTop()
			except:
				pass

	def IsMobileSubDialogOpen(self):
		dlg = getattr(self, "musicListDlg", None)
		try:
			return bool(dlg and dlg.IsShow())
		except:
			return False

	def __OnChangeMusic(self, fileName):
		self.selectMusicFile.SetText(fileName[:MUSIC_FILENAME_MAX_LEN])
		if musicInfo.fieldMusic != "":
			snd.FadeOutMusic("BGM/" + musicInfo.fieldMusic)
		if fileName == uiSelectMusic.DEFAULT_THEMA:
			musicInfo.fieldMusic = musicInfo.METIN2THEMA
		else:
			musicInfo.fieldMusic = fileName
		musicInfo.SaveLastPlayFieldMusic()
		if musicInfo.fieldMusic != "":
			snd.FadeInMusic("BGM/" + musicInfo.fieldMusic)

	def __SetCameraMode(self, index):
		constInfo.SET_CAMERA_MAX_DISTANCE_INDEX(index)
		self.__ClickRadioButton(self.cameraModeButtonList, index)
		systemSetting.SaveConfig()

	def __OnClickCameraModeShortButton(self):
		self.__SetCameraMode(0)

	def __OnClickCameraModeLongButton(self):
		self.__SetCameraMode(1)

	def RefreshFog(self):
		if getattr(app, "__BL_FOG_FIX__", False):
			self.__ClickRadioButton(self.fogButtonList, 1 if background.GetFogMode() else 0)
		else:
			self.__ClickRadioButton(self.fogButtonList, 1 if constInfo.GET_FOG_LEVEL_INDEX() else 0)

	def __OnClickFogModeOnButton(self):
		if getattr(app, "__BL_FOG_FIX__", False):
			background.SetFogMode(True)
		else:
			constInfo.SET_FOG_LEVEL_INDEX(1)
		self.RefreshFog()
		systemSetting.SaveConfig()

	def __OnClickFogModeOffButton(self):
		if getattr(app, "__BL_FOG_FIX__", False):
			background.SetFogMode(False)
		else:
			constInfo.SET_FOG_LEVEL_INDEX(0)
		self.RefreshFog()
		systemSetting.SaveConfig()

	def __OnClickFogModeOffButton(self):
		if getattr(app, "__BL_FOG_FIX__", False):
			background.SetFogMode(False)
		else:
			constInfo.SET_FOG_LEVEL_INDEX(0)
		self.RefreshFog()

	def __RefreshGraphicsButtons(self):
		curGraphicsLvl = systemSetting.GetGraphicsLevel() if hasattr(systemSetting, "GetGraphicsLevel") else 0
		if curGraphicsLvl >= 4:
			self.__ClickRadioButton(self.GraphicsButtonList, 2)
		elif curGraphicsLvl == 3:
			self.__ClickRadioButton(self.GraphicsButtonList, 1)
		else:
			self.__ClickRadioButton(self.GraphicsButtonList, 0)

	def __OnClickGraphicsOff(self):
		systemSetting.SetShadowQualityLevel(0)
		systemSetting.SetTreeShadow(0)
		systemSetting.SetGraphicsLevel(0)
		self.__ClickRadioButton(self.GraphicsButtonList, 0)
		systemSetting.SaveConfig()

	def __OnClickGraphicsHigh(self):
		systemSetting.SetShadowQualityLevel(3)
		systemSetting.SetTreeShadow(3)
		systemSetting.SetGraphicsLevel(3)
		self.__ClickRadioButton(self.GraphicsButtonList, 1)
		systemSetting.SaveConfig()

	def __OnClickGraphicsUltra(self):
		systemSetting.SetShadowQualityLevel(3)
		systemSetting.SetTreeShadow(3)
		systemSetting.SetGraphicsLevel(4)
		self.__ClickRadioButton(self.GraphicsButtonList, 2)
		systemSetting.SaveConfig()

	def OnChangeTimeWeatherSlider(self):
		if not self.timeWeatherBar:
			return
		skyboxList = getattr(constInfo, "WEATHER_SKYBOX_LIST", [""])
		maxIdx = max(1, len(skyboxList) - 1)
		pos = self.timeWeatherBar.GetSliderPos()
		idx = max(0, min(maxIdx, int(round(pos * maxIdx))))
		if getattr(constInfo, "WEATHER_SLIDER_INDEX", 0) == idx:
			return
		constInfo.WEATHER_SLIDER_INDEX = idx
		if getattr(self, "NightModeOn", 0) == 1 and idx != 1:
			self.NightModeOn = 0
			self.__ClickRadioButton(self.nightModeButtonList, 0)
			systemSetting.SetNightModeOption(0)
			background.SetNightModeOption(0)
		self.pendingWeatherApplyTime = app.GetTime() + 0.25

	def OnUpdate(self):
		if self.pendingWeatherApplyTime > 0.0 and app.GetTime() >= self.pendingWeatherApplyTime:
			self.pendingWeatherApplyTime = 0.0
			newIdx = getattr(constInfo, "WEATHER_SLIDER_INDEX", 0)
			if newIdx != getattr(constInfo, "CURRENT_ACTIVE_SKYBOX_INDEX", -1):
				if hasattr(self, "curtain"):
					self.curtain.speed = 0.05
					self.curtain.SAFE_FadeOut(self.__ApplyEnvironment)
				else:
					self.__ApplyEnvironment()

	def __ApplyEnvironment(self):
		rainMode = getattr(self, "RainMode", 0)
		sliderIdx = getattr(constInfo, "WEATHER_SLIDER_INDEX", 0)
		skyboxList = getattr(constInfo, "WEATHER_SKYBOX_LIST", [""])

		if sliderIdx > 0 and sliderIdx < len(skyboxList) and skyboxList[sliderIdx]:
			background.RegisterEnvironmentData(sliderIdx, skyboxList[sliderIdx])
			background.SetEnvironmentData(sliderIdx)
			constInfo.CURRENT_ACTIVE_SKYBOX_INDEX = sliderIdx
		elif getattr(self, "NightModeOn", 0) == 1:
			background.RegisterEnvironmentData(1, constInfo.ENVIRONMENT_NIGHT)
			background.SetEnvironmentData(1)
			constInfo.CURRENT_ACTIVE_SKYBOX_INDEX = 1
		elif rainMode == 3:
			background.RegisterEnvironmentData(14, constInfo.ALCHEMY_SKYBOX_16)
			background.SetEnvironmentData(14)
			constInfo.CURRENT_ACTIVE_SKYBOX_INDEX = 14
		elif rainMode == 1:
			skybox14 = getattr(constInfo, "ALCHEMY_SKYBOX_14", constInfo.ALCHEMY_SKYBOX_16)
			background.RegisterEnvironmentData(14, skybox14)
			background.SetEnvironmentData(14)
			constInfo.CURRENT_ACTIVE_SKYBOX_INDEX = 14
		else:
			background.SetEnvironmentData(0)
			constInfo.CURRENT_ACTIVE_SKYBOX_INDEX = 0

		if rainMode == 3:
			background.SetRainLevel(3)
			background.EnableSnowMode(1)
			constInfo.Night = 16
			snd.FadeOutMusic("data/sound/rain_light.mp3")
			snd.SetMusicVolume(systemSetting.GetMusicVolume())
			if background.GetCurrentMapName() == "map_n_snowm_01":
				snd.FadeInMusic("data/sound/blizzard.mp3")
			else:
				snd.FadeInMusic("data/sound/rain.mp3")
		elif rainMode == 1:
			background.SetRainLevel(1)
			background.EnableSnowMode(1)
			constInfo.Night = 14
			snd.FadeOutMusic("data/sound/rain.mp3")
			snd.SetMusicVolume(systemSetting.GetMusicVolume())
			if background.GetCurrentMapName() == "map_n_snowm_01":
				snd.FadeInMusic("data/sound/blizzard.mp3")
			else:
				snd.FadeInMusic("data/sound/rain_light.mp3")
		elif getattr(self, "SnowModeOn", 0) == 1:
			background.SetRainLevel(0)
			background.EnableSnowMode(1)
			constInfo.Night = 13
			snd.FadeOutMusic("data/sound/rain.mp3")
			snd.FadeOutMusic("data/sound/rain_light.mp3")
		else:
			background.SetRainLevel(0)
			background.EnableSnowMode(0)
			constInfo.Night = 13
			snd.FadeOutMusic("data/sound/rain.mp3")
			snd.FadeOutMusic("data/sound/rain_light.mp3")

		if hasattr(self, "curtain"):
			self.curtain.FadeIn()

	def __InitRainModeOption(self):
		savedLevel = getattr(constInfo, "RAIN_MODE_LEVEL", -1)
		if savedLevel not in (0, 1, 3):
			savedLevel = _GetSavedCfgRainLevel()
		self.RainMode = savedLevel
		self.RainModeOn = (self.RainMode > 0)
		constInfo.RAIN_MODE_LEVEL = self.RainMode
		if self.RainMode == 3:
			self.__ClickRadioButton(self.showNightButtonList, 2)
		elif self.RainMode == 1:
			self.__ClickRadioButton(self.showNightButtonList, 1)
		else:
			self.__ClickRadioButton(self.showNightButtonList, 0)

	def __SetRainModeSelection(self, rainLevel, btnIndex):
		self.RainMode = rainLevel
		self.RainModeOn = (rainLevel > 0)
		constInfo.RAIN_MODE_LEVEL = rainLevel
		self.__ClickRadioButton(self.showNightButtonList, btnIndex)

		if hasattr(systemSetting, "SetRainModeOption"):
			systemSetting.SetRainModeOption(self.RainModeOn)
		if hasattr(systemSetting, "SetRainLevel"):
			systemSetting.SetRainLevel(rainLevel)
		background.SetRainLevel(rainLevel)

		if self.RainModeOn:
			constInfo.WEATHER_SLIDER_INDEX = 0
			if self.timeWeatherBar:
				self.timeWeatherBar.SetSliderPos(0.0)
			if getattr(self, "NightModeOn", 0) == 1:
				self.NightModeOn = 0
				self.__ClickRadioButton(self.nightModeButtonList, 0)
				systemSetting.SetNightModeOption(0)
				background.SetNightModeOption(0)
			if getattr(self, "SnowModeOn", 0) == 1:
				self.SnowModeOn = 0
				self.__ClickRadioButton(self.snowModeButtonList, 0)
				systemSetting.SetSnowModeOption(0)
				background.SetSnowModeOption(0)

		systemSetting.SaveConfig()
		if app.__BL_ENVIRONMENT_EFFECT_OPTION__ and hasattr(self, "curtain"):
			self.curtain.SAFE_FadeOut(self.__ApplyEnvironment)
		else:
			self.__ApplyEnvironment()

	def __OnClickRainButton4(self):
		self.__SetRainModeSelection(3, 2)

	def __OnClickRainButton2(self):
		self.__SetRainModeSelection(1, 1)

	def __OnClickRainButton1(self):
		self.__SetRainModeSelection(0, 0)

	def __InitNightModeOption(self):
		self.NightModeOn = systemSetting.GetNightModeOption()
		self.__ClickRadioButton(self.nightModeButtonList, self.NightModeOn)
		background.SetNightModeOption(self.NightModeOn)

	def __OnClickNightModeOnButton(self):
		self.NightModeOn = 1
		self.__ClickRadioButton(self.nightModeButtonList, 1)
		systemSetting.SetNightModeOption(1)
		background.SetNightModeOption(1)
		constInfo.WEATHER_SLIDER_INDEX = 0
		if self.timeWeatherBar:
			self.timeWeatherBar.SetSliderPos(0.0)
		if getattr(self, "RainModeOn", False) or getattr(self, "RainMode", 0) > 0:
			self.RainMode = 0
			self.RainModeOn = False
			constInfo.RAIN_MODE_LEVEL = 0
			self.__ClickRadioButton(self.showNightButtonList, 0)
			if hasattr(systemSetting, "SetRainModeOption"):
				systemSetting.SetRainModeOption(False)
			if hasattr(systemSetting, "SetRainLevel"):
				systemSetting.SetRainLevel(0)
			background.SetRainLevel(0)
		systemSetting.SaveConfig()
		if hasattr(self, "curtain"):
			self.curtain.SAFE_FadeOut(self.__ApplyEnvironment)
		else:
			self.__ApplyEnvironment()

	def __OnClickNightModeOffButton(self):
		self.NightModeOn = 0
		self.__ClickRadioButton(self.nightModeButtonList, 0)
		systemSetting.SetNightModeOption(0)
		background.SetNightModeOption(0)
		systemSetting.SaveConfig()
		if hasattr(self, "curtain"):
			self.curtain.SAFE_FadeOut(self.__ApplyEnvironment)
		else:
			self.__ApplyEnvironment()

	def __InitSnowModeOption(self):
		self.SnowModeOn = systemSetting.GetSnowModeOption()
		self.__ClickRadioButton(self.snowModeButtonList, self.SnowModeOn)
		background.SetSnowModeOption(self.SnowModeOn)

	def __OnClickSnowModeOnButton(self):
		self.SnowModeOn = 1
		self.__ClickRadioButton(self.snowModeButtonList, 1)
		systemSetting.SetSnowModeOption(1)
		background.SetSnowModeOption(1)
		if getattr(self, "RainModeOn", False) or getattr(self, "RainMode", 0) > 0:
			self.RainMode = 0
			self.RainModeOn = False
			constInfo.RAIN_MODE_LEVEL = 0
			self.__ClickRadioButton(self.showNightButtonList, 0)
			if hasattr(systemSetting, "SetRainModeOption"):
				systemSetting.SetRainModeOption(False)
			if hasattr(systemSetting, "SetRainLevel"):
				systemSetting.SetRainLevel(0)
			background.SetRainLevel(0)
		systemSetting.SaveConfig()
		if hasattr(self, "curtain"):
			self.curtain.SAFE_FadeOut(self.__ApplyEnvironment)
		else:
			self.__ApplyEnvironment()

	def __OnClickSnowModeOffButton(self):
		self.SnowModeOn = 0
		self.__ClickRadioButton(self.snowModeButtonList, 0)
		systemSetting.SetSnowModeOption(0)
		background.SetSnowModeOption(0)
		systemSetting.SaveConfig()
		if hasattr(self, "curtain"):
			self.curtain.SAFE_FadeOut(self.__ApplyEnvironment)
		else:
			self.__ApplyEnvironment()

	def __InitSnowTextureModeOption(self):
		self.SnowTextureModeOn = systemSetting.GetSnowTextureModeOption()
		self.__ClickRadioButton(self.snowTextureModeButtonList, self.SnowTextureModeOn)
		background.SetSnowTextureModeOption(self.SnowTextureModeOn)

	def __OnClickSnowTextureModeOnButton(self):
		self.SnowTextureModeOn = 1
		self.__ClickRadioButton(self.snowTextureModeButtonList, 1)
		systemSetting.SetSnowTextureModeOption(1)
		systemSetting.SaveConfig()
		if hasattr(self, "curtain"):
			self.curtain.SAFE_FadeOut(self.__ApplySnowTexture)
		else:
			self.__ApplySnowTexture()

	def __OnClickSnowTextureModeOffButton(self):
		self.SnowTextureModeOn = 0
		self.__ClickRadioButton(self.snowTextureModeButtonList, 0)
		systemSetting.SetSnowTextureModeOption(0)
		systemSetting.SaveConfig()
		if hasattr(self, "curtain"):
			self.curtain.SAFE_FadeOut(self.__ApplySnowTexture)
		else:
			self.__ApplySnowTexture()

	def __ApplySnowTexture(self):
		background.SetSnowTextureModeOption(self.SnowTextureModeOn)
		background.EnableSnowTextureMode()
		if hasattr(self, "curtain"):
			self.curtain.FadeIn()

	def ResetToDefault(self):
		self.ctrlMusicVolume.SetSliderPos(0.1)
		self.ctrlSoundVolume.SetSliderPos(1.0 / 5.0)
		self.OnChangeMusicVolume()
		self.OnChangeSoundVolume()

		if getattr(app, "ENABLE_FOV_OPTION", False) and self.changeFOV:
			self.changeFOV.SetSliderPos(0.0)
			self.OnChangeFOV()

		self.__SetCameraMode(0)
		self.__OnClickFogModeOnButton()
		if getattr(app, "ENABLE_OPENGL", 0):
			# phones: the default is the high preset (the same one a new installation starts with)
			self.__OnClickGraphicsHigh()
		else:
			self.__OnClickGraphicsOff()
		self.__OnClickSnowTextureModeOffButton()
		self.__OnClickSnowModeOffButton()
		self.__OnClickNightModeOffButton()
		self.__OnClickRainButton1()
		constInfo.WEATHER_SLIDER_INDEX = 0
		if self.timeWeatherBar:
			self.timeWeatherBar.SetSliderPos(0.0)
		self.__ApplyEnvironment()
		systemSetting.SaveConfig()


# ==========================================================
# PAGE 2: GAME OPTIONS
# ==========================================================
class GameOptionWindow_Game(ui.ScriptWindow):
	def __init__(self, parent, mask):
		ui.ScriptWindow.__init__(self)
		self.mask = mask
		self.SetParent(parent)
		self.__Initialize()
		_NoArabicCall(self.__Load)
		self.OnShowPage()

	def __Initialize(self):
		self.pvpModeButtonDict = {}
		self.blockButtonList = []
		self.nameColorModeButtonList = []
		self.viewTargetBoardButtonList = []
		self.alwaysShowNameButtonList = []
		self.viewChatButtonList = []
		self.showDamageButtonList = []
		self.showsalesTextButtonList = []
		self.showMobInfoButtonList = []

	def Destroy(self):
		self.ClearDictionary()
		self.__Initialize()

	def __Load(self):
		pyScriptLoader = ui.PythonScriptLoader()
		pyScriptLoader.LoadScriptFile(self, "uiscript/gameoptionwindow_game.py")

		GetObject = self.GetChild
		self.pvpModeButtonDict[player.PK_MODE_PEACE] = GetObject("pvp_peace")
		self.pvpModeButtonDict[player.PK_MODE_REVENGE] = GetObject("pvp_revenge")
		self.pvpModeButtonDict[player.PK_MODE_GUILD] = GetObject("pvp_guild")
		self.pvpModeButtonDict[player.PK_MODE_FREE] = GetObject("pvp_free")

		self.blockButtonList.append(GetObject("block_exchange_button"))
		self.blockButtonList.append(GetObject("block_party_button"))
		self.blockButtonList.append(GetObject("block_guild_button"))
		self.blockButtonList.append(GetObject("block_whisper_button"))
		self.blockButtonList.append(GetObject("block_friend_button"))
		self.blockButtonList.append(GetObject("block_party_request_button"))

		self.nameColorModeButtonList.append(GetObject("name_color_normal"))
		self.nameColorModeButtonList.append(GetObject("name_color_empire"))

		self.viewTargetBoardButtonList.append(GetObject("target_board_no_view"))
		self.viewTargetBoardButtonList.append(GetObject("target_board_view"))

		self.alwaysShowNameButtonList.append(GetObject("always_show_name_on_button"))
		self.alwaysShowNameButtonList.append(GetObject("always_show_name_off_button"))

		self.viewChatButtonList.append(GetObject("view_chat_on_button"))
		self.viewChatButtonList.append(GetObject("view_chat_off_button"))

		self.showDamageButtonList.append(GetObject("show_damage_on_button"))
		self.showDamageButtonList.append(GetObject("show_damage_off_button"))

		self.showsalesTextButtonList.append(GetObject("salestext_on_button"))
		self.showsalesTextButtonList.append(GetObject("salestext_off_button"))

		if getattr(app, "WJ_SHOW_MOB_INFO", False):
			self.showMobInfoButtonList.append(GetObject("show_mob_level_button"))
			self.showMobInfoButtonList.append(GetObject("show_mob_AI_flag_button"))

		self.pvpModeButtonDict[player.PK_MODE_PEACE].SAFE_SetEvent(self.__OnClickPvPModePeaceButton)
		self.pvpModeButtonDict[player.PK_MODE_REVENGE].SAFE_SetEvent(self.__OnClickPvPModeRevengeButton)
		self.pvpModeButtonDict[player.PK_MODE_GUILD].SAFE_SetEvent(self.__OnClickPvPModeGuildButton)
		self.pvpModeButtonDict[player.PK_MODE_FREE].SAFE_SetEvent(self.__OnClickPvPModeFreeButton)

		self.blockButtonList[0].SetToggleUpEvent(self.__OnClickBlockExchangeButton)
		self.blockButtonList[0].SetToggleDownEvent(self.__OnClickBlockExchangeButton)
		self.blockButtonList[1].SetToggleUpEvent(self.__OnClickBlockPartyButton)
		self.blockButtonList[1].SetToggleDownEvent(self.__OnClickBlockPartyButton)
		self.blockButtonList[2].SetToggleUpEvent(self.__OnClickBlockGuildButton)
		self.blockButtonList[2].SetToggleDownEvent(self.__OnClickBlockGuildButton)
		self.blockButtonList[3].SetToggleUpEvent(self.__OnClickBlockWhisperButton)
		self.blockButtonList[3].SetToggleDownEvent(self.__OnClickBlockWhisperButton)
		self.blockButtonList[4].SetToggleUpEvent(self.__OnClickBlockFriendButton)
		self.blockButtonList[4].SetToggleDownEvent(self.__OnClickBlockFriendButton)
		self.blockButtonList[5].SetToggleUpEvent(self.__OnClickBlockPartyRequest)
		self.blockButtonList[5].SetToggleDownEvent(self.__OnClickBlockPartyRequest)

		self.nameColorModeButtonList[0].SAFE_SetEvent(self.__OnClickNameColorModeNormalButton)
		self.nameColorModeButtonList[1].SAFE_SetEvent(self.__OnClickNameColorModeEmpireButton)

		self.viewTargetBoardButtonList[0].SAFE_SetEvent(self.__OnClickTargetBoardViewButton)
		self.viewTargetBoardButtonList[1].SAFE_SetEvent(self.__OnClickTargetBoardNoViewButton)

		self.alwaysShowNameButtonList[0].SAFE_SetEvent(self.__OnClickAlwaysShowNameOnButton)
		self.alwaysShowNameButtonList[1].SAFE_SetEvent(self.__OnClickAlwaysShowNameOffButton)

		self.viewChatButtonList[0].SAFE_SetEvent(self.__OnClickViewChatOnButton)
		self.viewChatButtonList[1].SAFE_SetEvent(self.__OnClickViewChatOffButton)

		self.showDamageButtonList[0].SAFE_SetEvent(self.__OnClickShowDamageOnButton)
		self.showDamageButtonList[1].SAFE_SetEvent(self.__OnClickShowDamageOffButton)

		self.showsalesTextButtonList[0].SAFE_SetEvent(self.__OnClickSalesTextOnButton)
		self.showsalesTextButtonList[1].SAFE_SetEvent(self.__OnClickSalesTextOffButton)

		if getattr(app, "WJ_SHOW_MOB_INFO", False) and self.showMobInfoButtonList:
			self.showMobInfoButtonList[0].SetToggleUpEvent(self.__OnClickShowMobLevelButton)
			self.showMobInfoButtonList[0].SetToggleDownEvent(self.__OnClickShowMobLevelButton)
			self.showMobInfoButtonList[1].SetToggleUpEvent(self.__OnClickShowMobAIFlagButton)
			self.showMobInfoButtonList[1].SetToggleDownEvent(self.__OnClickShowMobAIFlagButton)

		_ApplyClipMaskRecursive(self, self.mask)

	def OnShowPage(self):
		self.__RefreshPVPButtonList()
		self.RefreshBlock()
		self.__ClickRadioButton(self.nameColorModeButtonList, constInfo.GET_CHRNAME_COLOR_INDEX())
		self.__ClickRadioButton(self.viewTargetBoardButtonList, constInfo.GET_VIEW_OTHER_EMPIRE_PLAYER_TARGET_BOARD())
		self.RefreshAlwaysShowName()
		self.RefreshViewChat()
		self.RefreshShowDamage()
		self.RefreshShowSalesText()
		if getattr(app, "WJ_SHOW_MOB_INFO", False):
			self.RefreshShowMobInfo()

	def __ClickRadioButton(self, buttonList, buttonIndex):
		try:
			selButton = buttonList[buttonIndex]
		except IndexError:
			return
		for eachButton in buttonList:
			eachButton.SetUp()
		selButton.Down()

	def __CheckPvPProtectedLevelPlayer(self):
		if player.GetStatus(player.LEVEL) < constInfo.PVPMODE_PROTECTED_LEVEL:
			self.__SetPeacePKMode()
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.OPTION_PVPMODE_PROTECT % (constInfo.PVPMODE_PROTECTED_LEVEL))
			return 1
		return 0

	def __SetPKMode(self, mode):
		for btn in self.pvpModeButtonDict.values():
			btn.SetUp()
		if self.pvpModeButtonDict.has_key(mode):
			self.pvpModeButtonDict[mode].Down()

	def __SetPeacePKMode(self):
		self.__SetPKMode(player.PK_MODE_PEACE)

	def __RefreshPVPButtonList(self):
		self.__SetPKMode(player.GetPKMode())

	def __OnClickPvPModePeaceButton(self):
		if self.__CheckPvPProtectedLevelPlayer():
			return
		self.__RefreshPVPButtonList()
		if constInfo.PVPMODE_ENABLE:
			net.SendChatPacket("/pkmode 0", chat.CHAT_TYPE_TALKING)
		else:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.OPTION_PVPMODE_NOT_SUPPORT)

	def __OnClickPvPModeRevengeButton(self):
		if self.__CheckPvPProtectedLevelPlayer():
			return
		self.__RefreshPVPButtonList()
		if constInfo.PVPMODE_ENABLE:
			net.SendChatPacket("/pkmode 1", chat.CHAT_TYPE_TALKING)
		else:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.OPTION_PVPMODE_NOT_SUPPORT)

	def __OnClickPvPModeFreeButton(self):
		if self.__CheckPvPProtectedLevelPlayer():
			return
		self.__RefreshPVPButtonList()
		if constInfo.PVPMODE_ENABLE:
			net.SendChatPacket("/pkmode 2", chat.CHAT_TYPE_TALKING)
		else:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.OPTION_PVPMODE_NOT_SUPPORT)

	def __OnClickPvPModeGuildButton(self):
		if self.__CheckPvPProtectedLevelPlayer():
			return
		self.__RefreshPVPButtonList()
		if 0 == player.GetGuildID():
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.OPTION_PVPMODE_CANNOT_SET_GUILD_MODE)
			return
		if constInfo.PVPMODE_ENABLE:
			net.SendChatPacket("/pkmode 4", chat.CHAT_TYPE_TALKING)
		else:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.OPTION_PVPMODE_NOT_SUPPORT)

	def OnChangePKMode(self):
		self.__RefreshPVPButtonList()

	def RefreshBlock(self):
		global blockMode
		for i in xrange(len(self.blockButtonList)):
			if 0 != (blockMode & (1 << i)):
				self.blockButtonList[i].Down()
			else:
				self.blockButtonList[i].SetUp()

	def OnBlockMode(self, mode):
		global blockMode
		blockMode = mode
		self.RefreshBlock()

	def __OnClickBlockExchangeButton(self):
		self.RefreshBlock()
		global blockMode
		net.SendChatPacket("/setblockmode " + str(blockMode ^ player.BLOCK_EXCHANGE))

	def __OnClickBlockPartyButton(self):
		self.RefreshBlock()
		global blockMode
		net.SendChatPacket("/setblockmode " + str(blockMode ^ player.BLOCK_PARTY))

	def __OnClickBlockGuildButton(self):
		self.RefreshBlock()
		global blockMode
		net.SendChatPacket("/setblockmode " + str(blockMode ^ player.BLOCK_GUILD))

	def __OnClickBlockWhisperButton(self):
		self.RefreshBlock()
		global blockMode
		net.SendChatPacket("/setblockmode " + str(blockMode ^ player.BLOCK_WHISPER))

	def __OnClickBlockFriendButton(self):
		self.RefreshBlock()
		global blockMode
		net.SendChatPacket("/setblockmode " + str(blockMode ^ player.BLOCK_FRIEND))

	def __OnClickBlockPartyRequest(self):
		self.RefreshBlock()
		global blockMode
		net.SendChatPacket("/setblockmode " + str(blockMode ^ player.BLOCK_PARTY_REQUEST))

	def __SetNameColorMode(self, index):
		constInfo.SET_CHRNAME_COLOR_INDEX(index)
		self.__ClickRadioButton(self.nameColorModeButtonList, index)

	def __OnClickNameColorModeNormalButton(self):
		self.__SetNameColorMode(0)

	def __OnClickNameColorModeEmpireButton(self):
		self.__SetNameColorMode(1)

	def __SetTargetBoardViewMode(self, flag):
		constInfo.SET_VIEW_OTHER_EMPIRE_PLAYER_TARGET_BOARD(flag)
		self.__ClickRadioButton(self.viewTargetBoardButtonList, flag)

	def __OnClickTargetBoardViewButton(self):
		self.__SetTargetBoardViewMode(0)

	def __OnClickTargetBoardNoViewButton(self):
		self.__SetTargetBoardViewMode(1)

	def RefreshAlwaysShowName(self):
		if systemSetting.IsAlwaysShowName():
			self.alwaysShowNameButtonList[0].Down()
			self.alwaysShowNameButtonList[1].SetUp()
		else:
			self.alwaysShowNameButtonList[0].SetUp()
			self.alwaysShowNameButtonList[1].Down()

	def __OnClickAlwaysShowNameOnButton(self):
		systemSetting.SetAlwaysShowNameFlag(True)
		self.RefreshAlwaysShowName()

	def __OnClickAlwaysShowNameOffButton(self):
		systemSetting.SetAlwaysShowNameFlag(False)
		self.RefreshAlwaysShowName()

	def RefreshViewChat(self):
		if systemSetting.IsViewChat():
			self.viewChatButtonList[0].Down()
			self.viewChatButtonList[1].SetUp()
		else:
			self.viewChatButtonList[0].SetUp()
			self.viewChatButtonList[1].Down()

	def __OnClickViewChatOnButton(self):
		global viewChatMode
		viewChatMode = 1
		systemSetting.SetViewChatFlag(viewChatMode)
		self.RefreshViewChat()

	def __OnClickViewChatOffButton(self):
		global viewChatMode
		viewChatMode = 0
		systemSetting.SetViewChatFlag(viewChatMode)
		self.RefreshViewChat()

	def RefreshShowDamage(self):
		if systemSetting.IsShowDamage():
			self.showDamageButtonList[0].Down()
			self.showDamageButtonList[1].SetUp()
		else:
			self.showDamageButtonList[0].SetUp()
			self.showDamageButtonList[1].Down()

	def __OnClickShowDamageOnButton(self):
		systemSetting.SetShowDamageFlag(True)
		self.RefreshShowDamage()

	def __OnClickShowDamageOffButton(self):
		systemSetting.SetShowDamageFlag(False)
		self.RefreshShowDamage()

	def RefreshShowSalesText(self):
		if systemSetting.IsShowSalesText():
			self.showsalesTextButtonList[0].Down()
			self.showsalesTextButtonList[1].SetUp()
		else:
			self.showsalesTextButtonList[0].SetUp()
			self.showsalesTextButtonList[1].Down()

	def __OnClickSalesTextOnButton(self):
		systemSetting.SetShowSalesTextFlag(True)
		self.RefreshShowSalesText()
		uiPrivateShopBuilder.UpdateADBoard()

	def __OnClickSalesTextOffButton(self):
		systemSetting.SetShowSalesTextFlag(False)
		self.RefreshShowSalesText()

	def RefreshShowMobInfo(self):
		if not self.showMobInfoButtonList:
			return
		if systemSetting.IsShowMobLevel():
			self.showMobInfoButtonList[0].Down()
		else:
			self.showMobInfoButtonList[0].SetUp()
		if systemSetting.IsShowMobAIFlag():
			self.showMobInfoButtonList[1].Down()
		else:
			self.showMobInfoButtonList[1].SetUp()

	def __OnClickShowMobLevelButton(self):
		systemSetting.SetShowMobLevel(not systemSetting.IsShowMobLevel())
		self.RefreshShowMobInfo()

	def __OnClickShowMobAIFlagButton(self):
		systemSetting.SetShowMobAIFlag(not systemSetting.IsShowMobAIFlag())
		self.RefreshShowMobInfo()

	def ResetToDefault(self):
		self.__SetNameColorMode(0)
		self.__SetTargetBoardViewMode(1)
		self.__OnClickAlwaysShowNameOnButton()
		self.__OnClickViewChatOnButton()
		self.__OnClickShowDamageOnButton()
		self.__OnClickSalesTextOnButton()
		if getattr(app, "WJ_SHOW_MOB_INFO", False) and self.showMobInfoButtonList:
			systemSetting.SetShowMobLevel(True)
			systemSetting.SetShowMobAIFlag(True)
			self.RefreshShowMobInfo()
		systemSetting.SaveConfig()


# ==========================================================
# PAGE 3: KEYBOARD CONFIGURATION (Per-Character Saving)
# ==========================================================
class GameOptionWindow_KeyChange(ui.ScriptWindow):
	def __init__(self, rootWindow, parent, mask):
		ui.ScriptWindow.__init__(self)
		self.rootWindow = proxy(rootWindow)
		self.mask = mask
		self.SetParent(parent)
		self.savePerChar = True
		self.capturingActionId = None
		self.slotButtons = {}
		self.keyBinds = GetDefaultKeyBindsDict()
		self.loadedCharName = ""

		_NoArabicCall(self.__BuildUI)
		self.LoadKeySettings()

	def Destroy(self):
		self.CancelCapturing()
		self.slotButtons = {}
		self.ClearDictionary()

	def __BuildUI(self):
		baseWnd = ui.Window()
		baseWnd.SetParent(self)
		baseWnd.SetPosition(0, 0)
		totalRows = len(KEY_SECTIONS_SPEC)
		totalH = 10 + totalRows * 28
		baseWnd.SetSize(280, totalH)
		baseWnd.Show()
		self.baseWnd = baseWnd
		self.Children.append(baseWnd)

		for idx, row in enumerate(KEY_SECTIONS_SPEC):
			yPos = 5 + idx * 28
			if row[0] == "HEADER":
				_, localeKey, arDefault = row
				hdrImg = ui.ImageBox()
				hdrImg.SetParent(baseWnd)
				hdrImg.AddFlag("not_pick")
				hdrImg.LoadImage(GAMEOPTION_PATH + "list_tab_01.sub")
				hdrImg.SetPosition(4, yPos)
				hdrImg.Show()

				hdrTxt = ui.TextLine()
				hdrTxt.SetParent(hdrImg)
				hdrTxt.SetPosition(hdrImg.GetWidth() / 2, hdrImg.GetHeight() / 2)
				hdrTxt.SetVerticalAlignCenter()
				hdrTxt.SetHorizontalAlignCenter()
				hdrTxt.SetText(_GetLocaleText(localeKey, arDefault))
				hdrTxt.Show()
				hdrImg.Children = [hdrTxt]
				baseWnd.Children = getattr(baseWnd, "Children", []) + [hdrImg]
			else:
				_, actId, localeKey, arDefault, defaultBind = row
				lblImg = ui.ImageBox()
				lblImg.SetParent(baseWnd)
				lblImg.AddFlag("not_pick")
				lblImg.LoadImage(GAMEOPTION_PATH + "keychange_tab_02.sub")
				lblImg.SetPosition(6, yPos)
				lblImg.Show()

				lblTxt = ui.TextLine()
				lblTxt.SetParent(lblImg)
				lblTxt.SetPosition(lblImg.GetWidth() / 2, lblImg.GetHeight() / 2)
				lblTxt.SetVerticalAlignCenter()
				lblTxt.SetHorizontalAlignCenter()
				lblTxt.SetText(_GetLocaleText(localeKey, arDefault))
				lblTxt.Show()
				lblImg.Children = [lblTxt]

				slotBtn = ui.Button()
				slotBtn.SetParent(baseWnd)
				slotBtn.SetPosition(170, yPos)
				slotBtn.SetUpVisual(ROOT_PUBLIC_PATH + "Parameter_Slot_03.sub")
				slotBtn.SetOverVisual(ROOT_PUBLIC_PATH + "Parameter_Slot_03.sub")
				slotBtn.SetDownVisual(ROOT_PUBLIC_PATH + "Parameter_Slot_03.sub")
				slotBtn.SetText(FormatKeyBindText(defaultBind))
				slotBtn.SetEvent(ui.__mem_func__(self.__OnClickKeySlot), actId)
				slotBtn.Show()

				self.slotButtons[actId] = slotBtn
				baseWnd.Children = getattr(baseWnd, "Children", []) + [lblImg, slotBtn]

		_ApplyClipMaskRecursive(self, self.mask)

	def OnShowPage(self):
		curName = player.GetName()
		if curName and curName != self.loadedCharName:
			self.LoadKeySettings()
		self.__RefreshCheckBoxVisual()
		self.RefreshKeyTexts()

	def __GetKeyFolder(self):
		for d in ("UserData", "UserData/KeySetting"):
			if not os.path.exists(d):
				try:
					os.makedirs(d)
				except:
					pass
		return "UserData/KeySetting"

	def __GetKeyFilePath(self):
		folder = self.__GetKeyFolder()
		charName = player.GetName()
		if self.savePerChar and charName:
			return "%s/%s_keys.dat" % (folder, charName)
		return "%s/default_keys.dat" % folder

	def ToggleSavePerChar(self):
		self.savePerChar = not self.savePerChar
		self.__RefreshCheckBoxVisual()
		self.SaveKeySettings()

	def __RefreshCheckBoxVisual(self):
		if not self.rootWindow or not self.rootWindow.keychangecheckbox:
			return
		if self.savePerChar:
			self.rootWindow.keychangecheckbox.LoadImage(_LootImg("check_box"))
		else:
			self.rootWindow.keychangecheckbox.LoadImage(_LootImg("uncheck_box"))

	def __OpenRawFile(self, filePath, mode):
		import __builtin__
		openFunc = getattr(__builtin__, "old_open", open)
		return openFunc(filePath, mode)

	def LoadKeySettings(self):
		self.keyBinds = GetDefaultKeyBindsDict()
		self.savePerChar = True
		charName = player.GetName()
		self.loadedCharName = charName
		folder = self.__GetKeyFolder()
		charFile = "%s/%s_keys.dat" % (folder, charName) if charName else ""
		defFile = "%s/default_keys.dat" % folder

		targetFile = ""
		if charFile and os.path.exists(charFile):
			targetFile = charFile
		elif os.path.exists(defFile):
			targetFile = defFile

		if targetFile:
			try:
				f = self.__OpenRawFile(targetFile, "rb")
				raw = f.read()
				f.close()
				data = cPickle.loads(raw.replace("\r\n", "\n"))
				self.savePerChar = bool(data.get("savePerChar", targetFile == charFile))
				savedBinds = data.get("binds", {})
				for k, v in savedBinds.items():
					if k in self.keyBinds and isinstance(v, tuple) and len(v) == 2:
						self.keyBinds[k] = (v[0], int(v[1]))
			except:
				pass
		self.__RefreshCheckBoxVisual()
		self.RefreshKeyTexts()
		self.ApplyToGameWindow()

	def SaveKeySettings(self):
		data = {
			"savePerChar": self.savePerChar,
			"binds": self.keyBinds,
		}
		folder = self.__GetKeyFolder()
		charName = player.GetName()
		charFile = "%s/%s_keys.dat" % (folder, charName) if charName else ""
		defFile = "%s/default_keys.dat" % folder

		try:
			if self.savePerChar and charFile:
				# Save ONLY for this character
				f = self.__OpenRawFile(charFile, "wb")
				cPickle.dump(data, f)
				f.close()
				# Remove any global default_keys.dat so other characters don't inherit this character's keys
				if os.path.exists(defFile):
					try:
						os.remove(defFile)
					except:
						pass
			else:
				# Save globally for all characters
				f = self.__OpenRawFile(defFile, "wb")
				cPickle.dump(data, f)
				f.close()
				if charFile and os.path.exists(charFile):
					try:
						os.remove(charFile)
					except:
						pass
		except:
			pass
		self.ApplyToGameWindow()

	def RefreshKeyTexts(self):
		for actId, btn in self.slotButtons.items():
			bindTuple = self.keyBinds.get(actId)
			if self.capturingActionId == actId:
				btn.SetText("...")
				btn.SetTextColor(0xFFFFD700)
			else:
				btn.SetText(FormatKeyBindText(bindTuple))
				btn.SetTextColor(0xFFFFFFFF)

	def IsCapturing(self):
		return self.capturingActionId is not None

	def CancelCapturing(self):
		if self.capturingActionId is not None:
			self.capturingActionId = None
			self.RefreshKeyTexts()

	def __OnClickKeySlot(self, actId):
		if self.capturingActionId == actId:
			self.CancelCapturing()
			return
		self.capturingActionId = actId
		self.RefreshKeyTexts()
		if self.rootWindow:
			self.rootWindow.SetFocus()

	def OnCaptureKeyDown(self, key):
		if not self.capturingActionId:
			return False

		if key == app.DIK_ESCAPE:
			self.CancelCapturing()
			return True

		if key in (app.DIK_LCONTROL, getattr(app, "DIK_RCONTROL", 157),
				   app.DIK_LALT, getattr(app, "DIK_RALT", 184),
				   app.DIK_LSHIFT, getattr(app, "DIK_RSHIFT", 54)):
			return True

		if key not in DIK_KEY_NAMES:
			return True

		mod = None
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(getattr(app, "DIK_RCONTROL", 157)):
			mod = "CTRL"
		elif app.IsPressed(app.DIK_LALT) or app.IsPressed(getattr(app, "DIK_RALT", 184)):
			mod = "ALT"
		elif app.IsPressed(app.DIK_LSHIFT) or app.IsPressed(getattr(app, "DIK_RSHIFT", 54)):
			mod = "SHIFT"

		newBind = (mod, key)
		actId = self.capturingActionId

		for otherActId, existingBind in self.keyBinds.items():
			if otherActId != actId and existingBind == newBind:
				self.keyBinds[otherActId] = self.keyBinds.get(actId)
				break

		self.keyBinds[actId] = newBind
		self.capturingActionId = None
		self.RefreshKeyTexts()
		self.SaveKeySettings()
		return True

	def ResetToDefault(self):
		self.CancelCapturing()
		self.keyBinds = GetDefaultKeyBindsDict()
		self.RefreshKeyTexts()
		self.SaveKeySettings()

	def ApplyToGameWindow(self):
		gameInst = constInfo.GetGameInstance() if hasattr(constInfo, "GetGameInstance") else None
		if not gameInst or not hasattr(gameInst, "ApplyCustomKeyBinds"):
			return
		gameInst.ApplyCustomKeyBinds(self.keyBinds)


def LoadAndApplyCustomKeyBinds(gameInst=None):
	import __builtin__
	openFunc = getattr(__builtin__, "old_open", open)
	keyBinds = GetDefaultKeyBindsDict()
	charName = player.GetName()
	folder = "UserData/KeySetting"
	charFile = "%s/%s_keys.dat" % (folder, charName) if charName else ""
	defFile = "%s/default_keys.dat" % folder

	targetFile = charFile if (charFile and os.path.exists(charFile)) else defFile
	if targetFile and os.path.exists(targetFile):
		try:
			f = openFunc(targetFile, "rb")
			raw = f.read()
			f.close()
			data = cPickle.loads(raw.replace("\r\n", "\n"))
			savedBinds = data.get("binds", {})
			for k, v in savedBinds.items():
				if k in keyBinds and isinstance(v, tuple) and len(v) == 2:
					keyBinds[k] = (v[0], int(v[1]))
		except:
			pass

	if not gameInst and hasattr(constInfo, "GetGameInstance"):
		gameInst = constInfo.GetGameInstance()
	if gameInst and hasattr(gameInst, "ApplyCustomKeyBinds"):
		gameInst.ApplyCustomKeyBinds(keyBinds)


# ==========================================================
# PAGE 4: PICKUP / LOOTING FILTER
# ==========================================================
class GameOptionWindow_Looting(ui.ScriptWindow):
	def __init__(self, rootWindow, parent, mask):
		ui.ScriptWindow.__init__(self)
		self.rootWindow = proxy(rootWindow)
		self.mask = mask
		self.SetParent(parent)

		self.topic_list = []
		self.whitelist_names = []
		self.blacklist_names = []
		self.whitelistDialog = None
		self.blacklistDialog = None
		self.loadedCharName = ""
		self.maxScrollY = 1050

		self.LoadSettings()
		_NoArabicCall(self.__CreateObjects)

	def Destroy(self):
		self.CloseSubDialogs()
		if self.whitelistDialog:
			self.whitelistDialog.Destroy()
			self.whitelistDialog = None
		if self.blacklistDialog:
			self.blacklistDialog.Destroy()
			self.blacklistDialog = None
		self.topic_list = []
		self.ClearDictionary()

	def CloseSubDialogs(self):
		self.KillRangeFocus()
		if self.whitelistDialog and self.whitelistDialog.IsShow():
			self.whitelistDialog.Close()
		if self.blacklistDialog and self.blacklistDialog.IsShow():
			self.blacklistDialog.Close()

	def KillRangeFocus(self):
		for t in self.topic_list:
			for c in t.category_list:
				for r in c.range_list:
					r.EditLineKillFocusAll()

	def OnShowPage(self):
		curName = player.GetName()
		if curName and curName != self.loadedCharName:
			self.LoadSettings()
		self.RefreshAll()

	def __ToggleFilter(self, idx):
		systemSetting.SetPickUpFilter(idx)
		self.SaveSettings()

	def __ToggleSize(self, idx):
		systemSetting.SetPickUpFilterSize(idx)
		self.SaveSettings()

	def __SetMode(self, mode):
		systemSetting.SetPickUpFilterModeAll(mode)
		self.SaveSettings()

	def __SetRefine(self, min_val, max_val):
		systemSetting.SetPickUpFilterRefine(min_val, max_val)
		self.SaveSettings()

	def __SetLevel(self, min_val, max_val):
		systemSetting.SetPickUpFilterLevel(min_val, max_val)
		self.SaveSettings()

	def __CreateObjects(self):
		# WEAPON
		topic = FilterTopic(self.mask, uiScriptLocale.PICK_UP_TITLE_WEAPON)
		cat = FilterCategory(self.mask, "«·√”·Õ…")
		cat.AddOption(uiScriptLocale.PICK_UP_WEAPON_SWORD, systemSetting.GetPickUpFilter, self.__ToggleFilter, 0)
		cat.AddOption(uiScriptLocale.PICK_UP_WEAPON_DAGGER, systemSetting.GetPickUpFilter, self.__ToggleFilter, 1)
		cat.AddOption(uiScriptLocale.PICK_UP_WEAPON_BOW, systemSetting.GetPickUpFilter, self.__ToggleFilter, 2)
		cat.AddOption(uiScriptLocale.PICK_UP_WEAPON_TWO_HAND, systemSetting.GetPickUpFilter, self.__ToggleFilter, 3)
		cat.AddOption(uiScriptLocale.PICK_UP_WEAPON_BELL, systemSetting.GetPickUpFilter, self.__ToggleFilter, 4)
		cat.AddOption(uiScriptLocale.PICK_UP_WEAPON_FAN, systemSetting.GetPickUpFilter, self.__ToggleFilter, 5)
		cat.AddOption(uiScriptLocale.PICK_UP_WEAPON_ARROW, systemSetting.GetPickUpFilter, self.__ToggleFilter, 6)
		cat.AddOption(uiScriptLocale.PICK_UP_WEAPON_CLAW, systemSetting.GetPickUpFilter, self.__ToggleFilter, 7)
		topic.AddCategory(cat)
		self.topic_list.append(topic)

		# ARMOR
		topic = FilterTopic(self.mask, uiScriptLocale.PICK_UP_TITLE_ARMOR)
		cat = FilterCategory(self.mask, "«·œ—Ê⁄")
		cat.AddOption(uiScriptLocale.PICK_UP_ARMOR_BODY, systemSetting.GetPickUpFilter, self.__ToggleFilter, 8)
		cat.AddOption(uiScriptLocale.PICK_UP_ARMOR_HEAD, systemSetting.GetPickUpFilter, self.__ToggleFilter, 9)
		cat.AddOption(uiScriptLocale.PICK_UP_ARMOR_SHIELD, systemSetting.GetPickUpFilter, self.__ToggleFilter, 10)
		cat.AddOption(uiScriptLocale.PICK_UP_ARMOR_WRIST, systemSetting.GetPickUpFilter, self.__ToggleFilter, 11)
		cat.AddOption(uiScriptLocale.PICK_UP_ARMOR_FOOT, systemSetting.GetPickUpFilter, self.__ToggleFilter, 12)
		cat.AddOption(uiScriptLocale.PICK_UP_ARMOR_NECK, systemSetting.GetPickUpFilter, self.__ToggleFilter, 13)
		cat.AddOption(uiScriptLocale.PICK_UP_ARMOR_EAR, systemSetting.GetPickUpFilter, self.__ToggleFilter, 14)
		cat.AddOption(uiScriptLocale.PICK_UP_ARMOR_PENDANT, systemSetting.GetPickUpFilter, self.__ToggleFilter, 15)
		cat.AddOption(uiScriptLocale.PICK_UP_ARMOR_GLOVE, systemSetting.GetPickUpFilter, self.__ToggleFilter, 16)
		topic.AddCategory(cat)
		self.topic_list.append(topic)

		# OTHER
		topic = FilterTopic(self.mask, uiScriptLocale.PICK_UP_TITLE_OTHER)
		cat = FilterCategory(self.mask, "√Œ—Ï")
		cat.AddOption(uiScriptLocale.PICK_UP_OTHER_METIN, systemSetting.GetPickUpFilter, self.__ToggleFilter, 17)
		cat.AddOption(uiScriptLocale.PICK_UP_OTHER_YANG, systemSetting.GetPickUpFilter, self.__ToggleFilter, 18)
		cat.AddOption(uiScriptLocale.PICK_UP_OTHER_SKILLBOOK, systemSetting.GetPickUpFilter, self.__ToggleFilter, 19)
		cat.AddOption(uiScriptLocale.PICK_UP_OTHER_CHEST, systemSetting.GetPickUpFilter, self.__ToggleFilter, 20)
		cat.AddOption(uiScriptLocale.PICK_UP_OTHER_BELT, systemSetting.GetPickUpFilter, self.__ToggleFilter, 21)
		cat.AddOption(uiScriptLocale.PICK_UP_OTHER_POLY, systemSetting.GetPickUpFilter, self.__ToggleFilter, 22)
		cat.AddOption(uiScriptLocale.PICK_UP_OTHER_RING, systemSetting.GetPickUpFilter, self.__ToggleFilter, 23)
		cat.AddOption(uiScriptLocale.PICK_UP_OTHER_MATERIAL, systemSetting.GetPickUpFilter, self.__ToggleFilter, 24)
		topic.AddCategory(cat)
		self.topic_list.append(topic)

		# POTIONS
		topic = FilterTopic(self.mask, "«·Ã—⁄« ")
		cat = FilterCategory(self.mask, "√‰Ê«⁄ «·Ã—⁄« ")
		cat.AddOption("Ã—⁄ Õ„—«¡/“—ﬁ«¡", systemSetting.GetPickUpFilter, self.__ToggleFilter, 25)
		cat.AddOption("’»€«  «·‘⁄—", systemSetting.GetPickUpFilter, self.__ToggleFilter, 26)
		cat.AddOption("Ã—⁄ «· ›⁄Ì·/Õ»·", systemSetting.GetPickUpFilter, self.__ToggleFilter, 27)
		topic.AddCategory(cat)
		self.topic_list.append(topic)

		# EVENTS
		topic = FilterTopic(self.mask, "›⁄«·Ì«  «··⁄»…")
		cat = FilterCategory(self.mask, "’‰«œÌﬁ Ê√œÊ«  «·›⁄«·Ì« ")
		cat.AddOption("’‰«œÌﬁ «·›⁄«·Ì« ", systemSetting.GetPickUpFilter, self.__ToggleFilter, 28)
		cat.AddOption("œÊ«» «·›⁄«·Ì« ", systemSetting.GetPickUpFilter, self.__ToggleFilter, 29)
		topic.AddCategory(cat)
		self.topic_list.append(topic)

		# MODE
		topic = FilterTopic(self.mask, uiScriptLocale.PICK_UP_TITLE_MODE)
		cat = FilterCategory(self.mask, "‰Ÿ«„ «· ﬁ«ÿ")
		cat.AddOption(uiScriptLocale.PICK_UP_MODE_SINGLE, lambda mode: systemSetting.GetPickUpFilterModeAll() == mode, self.__SetMode, False, self.RefreshAll)
		cat.AddOption(uiScriptLocale.PICK_UP_MODE_ALL, lambda mode: systemSetting.GetPickUpFilterModeAll() == mode, self.__SetMode, True, self.RefreshAll)
		topic.AddCategory(cat)
		self.topic_list.append(topic)

		# SIZE
		topic = FilterTopic(self.mask, uiScriptLocale.PICK_UP_TITLE_SIZE)
		cat = FilterCategory(self.mask, "«·ÕÃ„")
		cat.AddOption(uiScriptLocale.PICK_UP_SIZE_SMALL, systemSetting.GetPickUpFilterSize, self.__ToggleSize, 0)
		cat.AddOption(uiScriptLocale.PICK_UP_SIZE_MID, systemSetting.GetPickUpFilterSize, self.__ToggleSize, 1)
		cat.AddOption(uiScriptLocale.PICK_UP_SIZE_BIG, systemSetting.GetPickUpFilterSize, self.__ToggleSize, 2)
		topic.AddCategory(cat)
		self.topic_list.append(topic)

		# REFINE
		topic = FilterTopic(self.mask, uiScriptLocale.PICK_UP_TITLE_REFINE)
		cat = FilterCategory(self.mask, "„” ÊÏ «· ÿÊÌ—")
		cat.AddRange(self.rootWindow, "„” ÊÏ «· ÿÊÌ—:", 0, 9, systemSetting.GetPickUpFilterRefine, self.__SetRefine)
		topic.AddCategory(cat)
		self.topic_list.append(topic)

		# LEVEL
		topic = FilterTopic(self.mask, uiScriptLocale.PICK_UP_TITLE_LEVEL)
		cat = FilterCategory(self.mask, "„” ÊÏ «·«” Œœ«„")
		cat.AddRange(self.rootWindow, "„” ÊÏ «·«” Œœ«„:", 0, 999, systemSetting.GetPickUpFilterLevel, self.__SetLevel)
		topic.AddCategory(cat)
		self.topic_list.append(topic)

		pos_y = 0
		for t in self.topic_list:
			t.Arrange(0, pos_y)
			pos_y = t.GetPositionY()
		self.maxScrollY = max(1, pos_y - 365)

	def OnCustomScroll(self):
		self.KillRangeFocus()
		sb = getattr(self, "scrollBar", None)
		if not sb:
			return
		sb.SetMiddleBarSize(375.0 / float(self.maxScrollY + 375.0))
		sb.Show()
		sb.SetTop()
		pos = int(sb.GetPos() * self.maxScrollY)
		for v in self.topic_list:
			v.UpdatePosition(pos)

	def __CreateMobileTopMostExceptionDlg(self, titleText, targetList, otherList):
		if not getattr(app, "ENABLE_OPENGL", 0):
			return LootingExceptionDialog(titleText, targetList, otherList, self.SaveSettings)
		origInit = ui.ScriptWindow.__init__
		try:
			def _TopMostInit(wndSelf, layer="TOP_MOST"):
				origInit(wndSelf, "TOP_MOST")
			ui.ScriptWindow.__init__ = _TopMostInit
			dlg = LootingExceptionDialog(titleText, targetList, otherList, self.SaveSettings)
		finally:
			ui.ScriptWindow.__init__ = origInit
		return dlg

	def __PositionExceptionDlgOnMobile(self, dlg):
		if not dlg or not getattr(app, "ENABLE_OPENGL", 0):
			return
		try:
			sw = wndMgr.GetScreenWidth()
			sh = wndMgr.GetScreenHeight()
			drawerW = max(480, int(sw * 0.58))
			dx = min(sw - dlg.GetWidth() - 8, drawerW + 10)
			dy = max(40, (sh - dlg.GetHeight()) / 2)
			dlg.SetPosition(dx, dy)
			dlg.SetTop()
		except:
			pass

	def OpenWhitelist(self):
		if self.blacklistDialog and self.blacklistDialog.IsShow():
			self.blacklistDialog.Hide()
		if not self.whitelistDialog:
			self.whitelistDialog = self.__CreateMobileTopMostExceptionDlg("≈” À‰«¡", self.whitelist_names, self.blacklist_names)
		self.whitelistDialog.Open()
		self.__PositionExceptionDlgOnMobile(self.whitelistDialog)

	def OpenBlacklist(self):
		if self.whitelistDialog and self.whitelistDialog.IsShow():
			self.whitelistDialog.Hide()
		if not self.blacklistDialog:
			self.blacklistDialog = self.__CreateMobileTopMostExceptionDlg("ÕŸ—", self.blacklist_names, self.whitelist_names)
		self.blacklistDialog.Open()
		self.__PositionExceptionDlgOnMobile(self.blacklistDialog)

	def __GetFile(self):
		path = ["UserData", "Pickup"]
		try:
			dir_path = os.path.join(os.getcwd(), path[0], path[1])
			if not os.path.exists(dir_path):
				os.makedirs(dir_path)
		except:
			pass
		charName = player.GetName() or "default"
		self.loadedCharName = charName
		return "%s/%s/%s_filter.dat" % (path[0], path[1], charName)

	def LoadSettings(self):
		try:
			file = open(self.__GetFile(), "rb")
			data = cPickle.load(file)
			file.close()

			for i in xrange(systemSetting.PICKUP_FILTER_COUNT):
				desired = data.get("filters", [])[i] if i < len(data.get("filters", [])) else True
				if systemSetting.GetPickUpFilter(i) != desired:
					systemSetting.SetPickUpFilter(i)

			for i in xrange(systemSetting.PICKUP_FILTER_SIZE_COUNT):
				desired = data.get("sizes", [])[i] if i < len(data.get("sizes", [])) else True
				if systemSetting.GetPickUpFilterSize(i) != desired:
					systemSetting.SetPickUpFilterSize(i)

			systemSetting.SetPickUpFilterModeAll(data.get("mode", False))
			refine = data.get("refine", (0, 9))
			systemSetting.SetPickUpFilterRefine(refine[0], refine[1])
			level = data.get("level", (0, 999))
			systemSetting.SetPickUpFilterLevel(level[0], level[1])

			self.whitelist_names = data.get("whitelist_names", [])
			self.blacklist_names = data.get("blacklist_names", [])
		except:
			self.whitelist_names = []
			self.blacklist_names = []
			for i in xrange(systemSetting.PICKUP_FILTER_COUNT):
				if not systemSetting.GetPickUpFilter(i):
					systemSetting.SetPickUpFilter(i)
			for i in xrange(systemSetting.PICKUP_FILTER_SIZE_COUNT):
				if not systemSetting.GetPickUpFilterSize(i):
					systemSetting.SetPickUpFilterSize(i)
			systemSetting.SetPickUpFilterModeAll(False)
			systemSetting.SetPickUpFilterRefine(0, 9)
			systemSetting.SetPickUpFilterLevel(0, 999)

		self.SyncExceptionsToSystem()

	def SaveSettings(self):
		data = {
			"filters": [systemSetting.GetPickUpFilter(i) for i in xrange(systemSetting.PICKUP_FILTER_COUNT)],
			"sizes": [systemSetting.GetPickUpFilterSize(i) for i in xrange(systemSetting.PICKUP_FILTER_SIZE_COUNT)],
			"mode": systemSetting.GetPickUpFilterModeAll(),
			"refine": systemSetting.GetPickUpFilterRefine(),
			"level": systemSetting.GetPickUpFilterLevel(),
			"whitelist_names": self.whitelist_names,
			"blacklist_names": self.blacklist_names,
		}
		try:
			with open(self.__GetFile(), "wb") as file:
				cPickle.dump(data, file)
		except:
			pass
		self.SyncExceptionsToSystem()

	def SyncExceptionsToSystem(self):
		systemSetting.ClearPickUpExceptions()
		for name in self.whitelist_names:
			systemSetting.AddPickUpWhitelist(name)
		for name in self.blacklist_names:
			systemSetting.AddPickUpBlacklist(name)

	def RefreshAll(self):
		for t in self.topic_list:
			t.Refresh()

	def ResetToDefault(self):
		for i in xrange(systemSetting.PICKUP_FILTER_COUNT):
			if not systemSetting.GetPickUpFilter(i):
				systemSetting.SetPickUpFilter(i)
		for i in xrange(systemSetting.PICKUP_FILTER_SIZE_COUNT):
			if not systemSetting.GetPickUpFilterSize(i):
				systemSetting.SetPickUpFilterSize(i)

		systemSetting.SetPickUpFilterModeAll(False)
		systemSetting.SetPickUpFilterRefine(0, 9)
		systemSetting.SetPickUpFilterLevel(0, 999)

		self.whitelist_names = []
		self.blacklist_names = []
		self.SaveSettings()

		if self.whitelistDialog:
			self.whitelistDialog.ref_list = self.whitelist_names
			self.whitelistDialog.RefreshList()
		if self.blacklistDialog:
			self.blacklistDialog.ref_list = self.blacklist_names
			self.blacklistDialog.RefreshList()

		self.RefreshAll()


# ==========================================================
# MOBILE UI CUSTOMIZATION PAGE (Joystick, Buttons, HUD, Inventory, Chat)
# ==========================================================
class GameOptionWindow_MobileUI(ui.ScriptWindow):
	def __init__(self, rootWindow, parent, mask):
		ui.ScriptWindow.__init__(self)
		self.rootWindow = proxy(rootWindow)
		self.mask = mask
		self.SetParent(parent)
		self.sliders = {}
		self.valLabels = {}
		self.joyToggleBtns = []
		self.actionToggleBtns = []
		_NoArabicCall(self.__BuildUI)

	def Destroy(self):
		self.sliders = {}
		self.valLabels = {}
		self.joyToggleBtns = []
		self.actionToggleBtns = []
		self.fxToggleBtns = {}
		self.ClearDictionary()

	def ToggleSavePerChar(self):
		pass

	def IsCapturing(self):
		return False

	def CancelCapturing(self):
		pass

	def OnCaptureKeyDown(self, key):
		return False

	def __GetCfg(self):
		if hasattr(constInfo, "LoadMobileUIConfig"):
			cfg = constInfo.LoadMobileUIConfig()
			if isinstance(cfg, dict) and "charScale" not in cfg:
				cfg["charScale"] = 1.40
			return cfg
		return {"charScale": 1.40}

	def __SaveAndApply(self):
		if hasattr(constInfo, "SaveMobileUIConfig"):
			constInfo.SaveMobileUIConfig()
		if hasattr(constInfo, "ApplyGlobalMobileUIConfig"):
			constInfo.ApplyGlobalMobileUIConfig()
		wndChar = getattr(constInfo, "_g_wndCharacter", None)
		if wndChar and hasattr(wndChar, "ApplyMobileScale"):
			wndChar.ApplyMobileScale()

	def Hide(self):
		if hasattr(constInfo, "SaveMobileUIConfig"):
			constInfo.SaveMobileUIConfig()
		ui.ScriptWindow.Hide(self)

	def __OnSliderChange(self, key, minVal, maxVal, isPct):
		entry = self.sliders.get(key)
		if not entry:
			return
		slider = entry[0]
		pos = slider.GetSliderPos()
		val = minVal + pos * (maxVal - minVal)
		newVal = int(round(val)) if not isPct else round(val, 2)
		if key == "weatherDayMinutes":
			newVal = int(round(val / 5.0)) * 5
		cfg = self.__GetCfg()
		if cfg.get(key) == newVal:
			return
		cfg[key] = newVal
		self.__UpdateValueLabel(key, newVal, isPct)
		if hasattr(constInfo, "SaveMobileUIConfig"):
			constInfo.SaveMobileUIConfig()
		if hasattr(constInfo, "ApplyGlobalMobileUIConfig"):
			constInfo.ApplyGlobalMobileUIConfig()
		wndChar = getattr(constInfo, "_g_wndCharacter", None)
		if wndChar and hasattr(wndChar, "ApplyMobileScale"):
			wndChar.ApplyMobileScale()

	def __GetMobileInputModule(self):
		try:
			import mobileInput
			return mobileInput
		except ImportError:
			return None

	def __HasGraphicsFx(self):
		mi = self.__GetMobileInputModule()
		return bool(mi and hasattr(mi, "GetGraphicsFx") and hasattr(mi, "SetGraphicsFx"))

	def __AddFxToggleRow(self, parent, yPos, fxIndex, titleText):
		lbl = ui.TextLine()
		lbl.SetParent(parent)
		lbl.SetPosition(195, yPos + 2)
		lbl.SetHorizontalAlignCenter()
		lbl.SetText(titleText)
		lbl.Show()

		btnOn = ui.RadioButton()
		btnOn.SetParent(parent)
		btnOn.SetPosition(80, yPos)
		btnOn.SetUpVisual(ROOT_PUBLIC_PATH + "small_button_01.sub")
		btnOn.SetOverVisual(ROOT_PUBLIC_PATH + "small_button_02.sub")
		btnOn.SetDownVisual(ROOT_PUBLIC_PATH + "small_button_03.sub")
		btnOn.SetText(" ‘€Ì·")
		btnOn.SAFE_SetEvent(self.__OnSetGraphicsFx, fxIndex, 1)
		btnOn.Show()

		btnOff = ui.RadioButton()
		btnOff.SetParent(parent)
		btnOff.SetPosition(25, yPos)
		btnOff.SetUpVisual(ROOT_PUBLIC_PATH + "small_button_01.sub")
		btnOff.SetOverVisual(ROOT_PUBLIC_PATH + "small_button_02.sub")
		btnOff.SetDownVisual(ROOT_PUBLIC_PATH + "small_button_03.sub")
		btnOff.SetText("≈Ìﬁ«›")
		btnOff.SAFE_SetEvent(self.__OnSetGraphicsFx, fxIndex, 0)
		btnOff.Show()

		self.fxToggleBtns[fxIndex] = [btnOff, btnOn]
		parent.Children = getattr(parent, "Children", []) + [lbl, btnOn, btnOff]
		return yPos + 28

	def __RefreshGraphicsFxButtons(self):
		mi = self.__GetMobileInputModule()
		for fxIndex, btns in getattr(self, "fxToggleBtns", {}).items():
			cur = 1
			try:
				if mi:
					cur = 1 if float(mi.GetGraphicsFx(fxIndex)) >= 0.5 else 0
			except:
				cur = 1
			for i, btn in enumerate(btns):
				if i == cur:
					btn.Down()
				else:
					btn.SetUp()

	def __OnSetGraphicsFx(self, fxIndex, flag):
		mi = self.__GetMobileInputModule()
		try:
			if mi:
				mi.SetGraphicsFx(int(fxIndex), float(flag))
		except:
			pass
		self.__RefreshGraphicsFxButtons()

	def __AddHeader(self, parent, yPos, titleText):
		hdrImg = ui.ImageBox()
		hdrImg.SetParent(parent)
		hdrImg.AddFlag("not_pick")
		hdrImg.LoadImage(GAMEOPTION_PATH + "list_tab_01.sub")
		hdrImg.SetPosition(4, yPos)
		hdrImg.Show()

		hdrTxt = ui.TextLine()
		hdrTxt.SetParent(hdrImg)
		hdrTxt.SetPosition(hdrImg.GetWidth() / 2, hdrImg.GetHeight() / 2)
		hdrTxt.SetVerticalAlignCenter()
		hdrTxt.SetHorizontalAlignCenter()
		hdrTxt.SetText(titleText)
		hdrTxt.Show()
		hdrImg.Children = [hdrTxt]
		parent.Children = getattr(parent, "Children", []) + [hdrImg]
		return yPos + 28

	def __AddSliderRow(self, parent, yPos, key, titleText, minVal, maxVal, isPercent=True):
		lbl = ui.TextLine()
		lbl.SetParent(parent)
		lbl.SetPosition(140, yPos)
		lbl.SetHorizontalAlignCenter()
		lbl.SetText(titleText)
		lbl.Show()

		valTxt = ui.TextLine()
		valTxt.SetParent(parent)
		valTxt.SetPosition(52, yPos + 17)
		valTxt.SetHorizontalAlignCenter()
		valTxt.SetPackedFontColor(0xFFFFE082)
		valTxt.Show()

		slider = ui.SliderBar()
		slider.SetWindowName("SliderBar")
		slider.SetParent(parent)
		slider.SetPosition(82, yPos + 18)
		slider.SetEvent(lambda k=key, mn=minVal, mx=maxVal, pct=isPercent: self.__OnSliderChange(k, mn, mx, pct))
		slider.Show()

		self.sliders[key] = (slider, minVal, maxVal, isPercent)
		self.valLabels[key] = valTxt
		parent.Children = getattr(parent, "Children", []) + [lbl, valTxt, slider]
		return yPos + 42

	def __BuildUI(self):
		baseWnd = ui.Window()
		baseWnd.SetParent(self)
		baseWnd.SetPosition(0, 0)
		baseWnd.SetSize(280, 810)
		baseWnd.Show()
		self.baseWnd = baseWnd
		self.Children.append(baseWnd)

		y = 6
		y = self.__AddHeader(baseWnd, y, "‰„ÿ «·Ê«ÃÂ… Ê‘—Ìÿ «·„Â«„")

		lblClassic = ui.TextLine()
		lblClassic.SetParent(baseWnd)
		lblClassic.SetPosition(195, y + 2)
		lblClassic.SetHorizontalAlignCenter()
		lblClassic.SetText("‰„ÿ ﬂ·«”ÌﬂÌ:")
		lblClassic.Show()

		btnClassicOn = ui.RadioButton()
		btnClassicOn.SetParent(baseWnd)
		btnClassicOn.SetPosition(80, y)
		btnClassicOn.SetUpVisual(ROOT_PUBLIC_PATH + "small_button_01.sub")
		btnClassicOn.SetOverVisual(ROOT_PUBLIC_PATH + "small_button_02.sub")
		btnClassicOn.SetDownVisual(ROOT_PUBLIC_PATH + "small_button_03.sub")
		btnClassicOn.SetText("„›⁄·")
		btnClassicOn.SAFE_SetEvent(self.__OnSetClassicHud, 1)
		btnClassicOn.Show()

		btnClassicOff = ui.RadioButton()
		btnClassicOff.SetParent(baseWnd)
		btnClassicOff.SetPosition(25, y)
		btnClassicOff.SetUpVisual(ROOT_PUBLIC_PATH + "small_button_01.sub")
		btnClassicOff.SetOverVisual(ROOT_PUBLIC_PATH + "small_button_02.sub")
		btnClassicOff.SetDownVisual(ROOT_PUBLIC_PATH + "small_button_03.sub")
		btnClassicOff.SetText("ÕœÌÀ")
		btnClassicOff.SAFE_SetEvent(self.__OnSetClassicHud, 0)
		btnClassicOff.Show()

		self.classicHudBtns = [btnClassicOff, btnClassicOn]
		baseWnd.Children = getattr(baseWnd, "Children", []) + [lblClassic, btnClassicOn, btnClassicOff]
		if getattr(constInfo, "MOBILE_CLASSIC_OPTION_ENABLED", 1):
			y += 28
		else:
			# the classic look is not offered for now (uitaskbar.MOBILE_CLASSIC_OPTION_ENABLED = 0):
			# the row is built but hidden and takes no space; set the switch to 1 to bring it back
			for hiddenRowWidget in (lblClassic, btnClassicOn, btnClassicOff):
				hiddenRowWidget.Hide()

		# Colour preset of the mobile screens (uimobiletheme.py): options, character window,
		# login / character selection / character creation
		self.uiThemeBtns = []
		try:
			import uiMobileTheme
			lblTheme = ui.TextLine()
			lblTheme.SetParent(baseWnd)
			lblTheme.SetPosition(215, y + 2)
			lblTheme.SetHorizontalAlignCenter()
			lblTheme.SetText("√·Ê«‰ «·Ê«ÃÂ…:")
			lblTheme.Show()
			themeWidgets = [lblTheme]
			for n, themeName in enumerate(uiMobileTheme.NAMES):
				btnTheme = ui.RadioButton()
				btnTheme.SetParent(baseWnd)
				btnTheme.SetPosition(115 - 45 * n, y)
				btnTheme.SetUpVisual(ROOT_PUBLIC_PATH + "small_button_01.sub")
				btnTheme.SetOverVisual(ROOT_PUBLIC_PATH + "small_button_02.sub")
				btnTheme.SetDownVisual(ROOT_PUBLIC_PATH + "small_button_03.sub")
				btnTheme.SetText(uiMobileTheme.Label(themeName))
				btnTheme.SAFE_SetEvent(self.__OnSetUiTheme, themeName)
				btnTheme.Show()
				self.uiThemeBtns.append((themeName, btnTheme))
				themeWidgets.append(btnTheme)
			baseWnd.Children = getattr(baseWnd, "Children", []) + themeWidgets
			y += 28
		except Exception as e:
			self.uiThemeBtns = []
			dbg.TraceError("uiGameOption: colour preset row not built: %s" % str(e))

		# Mobile graphics effects (light shafts / bloom / cinematic colours) - stored by the client itself
		self.fxToggleBtns = {}
		if self.__HasGraphicsFx():
			y = self.__AddHeader(baseWnd, y, "«·„ƒÀ—«  «·»’—Ì… («·Ã—«›Ìﬂ)")
			y = self.__AddFxToggleRow(baseWnd, y, 0, "√‘⁄… «·‘„”")
			y = self.__AddFxToggleRow(baseWnd, y, 1, " ÊÂÃ «·≈÷«¡…")
			y = self.__AddFxToggleRow(baseWnd, y, 2, "√·Ê«‰ ”Ì‰„«∆Ì…")

		# Day / weather cycle (uiWeatherCycle.py): the weather is always automatic on mobile
		y = self.__AddHeader(baseWnd, y, "«·ÿﬁ”")
		y = self.__AddSliderRow(baseWnd, y, "weatherDayMinutes", "ÿÊ· «·ÌÊ„ (»«·œﬁ«∆ﬁ)", 10.0, 60.0, False)

		y = self.__AddHeader(baseWnd, y, "ﬂ‰ —Ê· «· Õ—ﬂ")

		lblJoy = ui.TextLine()
		lblJoy.SetParent(baseWnd)
		lblJoy.SetPosition(195, y + 2)
		lblJoy.SetHorizontalAlignCenter()
		lblJoy.SetText("≈ŸÂ«— ﬂ‰ —Ê· «· Õ—ﬂ")
		lblJoy.Show()

		btnJoyShow = ui.RadioButton()
		btnJoyShow.SetParent(baseWnd)
		btnJoyShow.SetPosition(80, y)
		btnJoyShow.SetUpVisual(ROOT_PUBLIC_PATH + "small_button_01.sub")
		btnJoyShow.SetOverVisual(ROOT_PUBLIC_PATH + "small_button_02.sub")
		btnJoyShow.SetDownVisual(ROOT_PUBLIC_PATH + "small_button_03.sub")
		btnJoyShow.SetText("≈ŸÂ«—")
		btnJoyShow.SAFE_SetEvent(self.__OnSetJoyShow, 1)
		btnJoyShow.Show()

		btnJoyHide = ui.RadioButton()
		btnJoyHide.SetParent(baseWnd)
		btnJoyHide.SetPosition(25, y)
		btnJoyHide.SetUpVisual(ROOT_PUBLIC_PATH + "small_button_01.sub")
		btnJoyHide.SetOverVisual(ROOT_PUBLIC_PATH + "small_button_02.sub")
		btnJoyHide.SetDownVisual(ROOT_PUBLIC_PATH + "small_button_03.sub")
		btnJoyHide.SetText("≈Œ›«¡")
		btnJoyHide.SAFE_SetEvent(self.__OnSetJoyShow, 0)
		btnJoyHide.Show()

		self.joyToggleBtns = [btnJoyHide, btnJoyShow]
		baseWnd.Children = getattr(baseWnd, "Children", []) + [lblJoy, btnJoyShow, btnJoyHide]
		y += 28

		y = self.__AddSliderRow(baseWnd, y, "joyScale", "ÕÃ„ ﬂ‰ —Ê· «· Õ—ﬂ", 0.50, 1.50, True)
		y = self.__AddSliderRow(baseWnd, y, "joyAlpha", "‘›«›Ì… ﬂ‰ —Ê· «· Õ—ﬂ", 0.00, 1.00, True)

		y = self.__AddHeader(baseWnd, y, "√“—«— «·ﬁ «· Ê«·„Â«—« ")

		lblAct = ui.TextLine()
		lblAct.SetParent(baseWnd)
		lblAct.SetPosition(195, y + 2)
		lblAct.SetHorizontalAlignCenter()
		lblAct.SetText("≈ŸÂ«— √“—«— «·ﬁ «·:")
		lblAct.Show()

		btnActShow = ui.RadioButton()
		btnActShow.SetParent(baseWnd)
		btnActShow.SetPosition(80, y)
		btnActShow.SetUpVisual(ROOT_PUBLIC_PATH + "small_button_01.sub")
		btnActShow.SetOverVisual(ROOT_PUBLIC_PATH + "small_button_02.sub")
		btnActShow.SetDownVisual(ROOT_PUBLIC_PATH + "small_button_03.sub")
		btnActShow.SetText("≈ŸÂ«—")
		btnActShow.SAFE_SetEvent(self.__OnSetActionShow, 1)
		btnActShow.Show()

		btnActHide = ui.RadioButton()
		btnActHide.SetParent(baseWnd)
		btnActHide.SetPosition(25, y)
		btnActHide.SetUpVisual(ROOT_PUBLIC_PATH + "small_button_01.sub")
		btnActHide.SetOverVisual(ROOT_PUBLIC_PATH + "small_button_02.sub")
		btnActHide.SetDownVisual(ROOT_PUBLIC_PATH + "small_button_03.sub")
		btnActHide.SetText("≈Œ›«¡")
		btnActHide.SAFE_SetEvent(self.__OnSetActionShow, 0)
		btnActHide.Show()

		self.actionToggleBtns = [btnActHide, btnActShow]
		baseWnd.Children.extend([lblAct, btnActShow, btnActHide])
		y += 28

		btnEditLayout = ui.Button()
		btnEditLayout.SetParent(baseWnd)
		btnEditLayout.SetPosition(48, y)
		btnEditLayout.SetUpVisual(ROOT_PUBLIC_PATH + "xlarge_button_01.sub")
		btnEditLayout.SetOverVisual(ROOT_PUBLIC_PATH + "xlarge_button_02.sub")
		btnEditLayout.SetDownVisual(ROOT_PUBLIC_PATH + "xlarge_button_03.sub")
		btnEditLayout.SetText(" Œ’Ì’ „Ê«ﬁ⁄ ÊÕÃ„ «·√“—«—")
		btnEditLayout.SAFE_SetEvent(self.__OnOpenButtonLayoutEditor)
		btnEditLayout.Show()
		baseWnd.Children.append(btnEditLayout)
		y += 30

		y = self.__AddSliderRow(baseWnd, y, "actionScale", "«·ÕÃ„ «·⁄«„ ·√“—«— «·ﬁ «·", 0.50, 1.50, True)
		y = self.__AddSliderRow(baseWnd, y, "actionAlpha", "‘›«›Ì… √“—«— «·ﬁ «· (0% = „Œ›Ì)", 0.00, 1.00, True)

		y = self.__AddHeader(baseWnd, y, "«·‘—Ìÿ «·⁄·ÊÌ Ê«·‰Ê«›– Ê„⁄·Ê„«  «·‘Œ’Ì…")
		y = self.__AddSliderRow(baseWnd, y, "invenScale", "ÕÃ„ ‰«›–… «·Ã—œ Ê«·⁄ «œ", 0.85, 1.85, True)
		y = self.__AddSliderRow(baseWnd, y, "charScale", "ÕÃ„ ‰«›–… «·‘Œ’Ì…", 0.85, 1.60, True)
		y = self.__AddSliderRow(baseWnd, y, "topBarScale", "ÕÃ„ √“—«— «·‘—Ìÿ «·⁄·ÊÌ", 0.50, 1.40, True)
		y = self.__AddSliderRow(baseWnd, y, "topBarAlpha", "‘›«›Ì… «·‘—Ìÿ «·⁄·ÊÌ", 0.00, 1.00, True)
		y = self.__AddSliderRow(baseWnd, y, "hudScale", "ÕÃ„ ⁄œ«œ «·ÕÌ«… Ê«·Œ»—…", 0.65, 1.40, True)
		y = self.__AddSliderRow(baseWnd, y, "hudAlpha", "‘›«›Ì… ⁄œ«œ «·ÕÌ«… Ê«·Œ»—…", 0.00, 1.00, True)

		y = self.__AddHeader(baseWnd, y, "’‰œÊﬁ «·œ—œ‘… («”Õ» „ÿÊ·« · Õ—ÌﬂÂ)")
		y = self.__AddSliderRow(baseWnd, y, "chatWidth", "⁄—÷ ’‰œÊﬁ «·œ—œ‘…", 280.0, 620.0, False)
		y = self.__AddSliderRow(baseWnd, y, "chatHeight", "«— ›«⁄ ’‰œÊﬁ «·œ—œ‘…", 56.0, 320.0, False)
		y = self.__AddSliderRow(baseWnd, y, "chatAlpha", "‘›«›Ì… Œ·›Ì… «·œ—œ‘…", 0.00, 1.00, True)

		btnResetChatPos = ui.Button()
		btnResetChatPos.SetParent(baseWnd)
		btnResetChatPos.SetPosition(48, y + 4)
		btnResetChatPos.SetUpVisual(ROOT_PUBLIC_PATH + "xlarge_button_01.sub")
		btnResetChatPos.SetOverVisual(ROOT_PUBLIC_PATH + "xlarge_button_02.sub")
		btnResetChatPos.SetDownVisual(ROOT_PUBLIC_PATH + "xlarge_button_03.sub")
		btnResetChatPos.SetText("≈⁄«œ… ÷»ÿ „Êﬁ⁄ «·œ—œ‘…")
		btnResetChatPos.SAFE_SetEvent(self.__OnResetChatPos)
		btnResetChatPos.Show()
		baseWnd.Children.append(btnResetChatPos)
		y += 38

		baseWnd.SetSize(280, y + 10)
		_ApplyClipMaskRecursive(self, self.mask)
		self.OnShowPage()

	def OnShowPage(self):
		cfg = self.__GetCfg()
		classicHud = int(cfg.get("classicHud", 0))
		for i, btn in enumerate(getattr(self, "classicHudBtns", [])):
			if i == classicHud:
				btn.Down()
			else:
				btn.SetUp()

		joyShow = int(cfg.get("joyShow", 1))
		for i, btn in enumerate(self.joyToggleBtns):
			if i == joyShow:
				btn.Down()
			else:
				btn.SetUp()

		actShow = int(cfg.get("actionShow", 1))
		for i, btn in enumerate(self.actionToggleBtns):
			if i == actShow:
				btn.Down()
			else:
				btn.SetUp()

		for key, (slider, mn, mx, isPct) in self.sliders.items():
			curVal = float(cfg.get(key, {"weatherDayMinutes" : 20}.get(key, mn)))
			pos = (curVal - mn) / max(0.0001, (mx - mn))
			slider.SetSliderPos(max(0.0, min(1.0, pos)))
			self.__UpdateValueLabel(key, curVal, isPct)

		self.__RefreshGraphicsFxButtons()
		self.__RefreshUiThemeButtons()

	def __RefreshUiThemeButtons(self):
		buttons = getattr(self, "uiThemeBtns", [])
		if not buttons:
			return
		try:
			import uiMobileTheme
			current = uiMobileTheme.Current()
		except:
			return
		for (themeName, btn) in buttons:
			if themeName == current:
				btn.Down()
			else:
				btn.SetUp()

	def __OnSetUiTheme(self, themeName):
		# the screens that are open take the new colours at once; the character window and the
		# login screens the next time they open
		try:
			import uiMobileTheme
			uiMobileTheme.Set(themeName)
		except Exception as e:
			dbg.TraceError("uiGameOption: colour preset not set: %s" % str(e))
		self.__RefreshUiThemeButtons()

	def __UpdateValueLabel(self, key, val, isPct):
		lbl = self.valLabels.get(key)
		if not lbl:
			return
		if isPct:
			lbl.SetText("%d%%" % int(round(val * 100.0)))
		elif key == "weatherDayMinutes":
			lbl.SetText("%d œﬁÌﬁ…" % int(round(val)))
		else:
			lbl.SetText("%d px" % int(round(val)))

	def __OnSetClassicHud(self, flag):
		cfg = self.__GetCfg()
		cfg["classicHud"] = int(flag)
		for i, btn in enumerate(getattr(self, "classicHudBtns", [])):
			if i == flag:
				btn.Down()
			else:
				btn.SetUp()
		self.__SaveAndApply()

	def __OnSetJoyShow(self, showFlag):
		cfg = self.__GetCfg()
		cfg["joyShow"] = int(showFlag)
		for i, btn in enumerate(self.joyToggleBtns):
			if i == showFlag:
				btn.Down()
			else:
				btn.SetUp()
		self.__SaveAndApply()

	def __OnSetActionShow(self, showFlag):
		cfg = self.__GetCfg()
		cfg["actionShow"] = int(showFlag)
		for i, btn in enumerate(self.actionToggleBtns):
			if i == showFlag:
				btn.Down()
			else:
				btn.SetUp()
		self.__SaveAndApply()

	def __OnOpenButtonLayoutEditor(self):
		if self.rootWindow:
			self.rootWindow.Close()
		if hasattr(constInfo, "OpenMobileButtonLayoutEditor"):
			constInfo.OpenMobileButtonLayoutEditor()

	def __OnResetChatPos(self):
		cfg = self.__GetCfg()
		cfg["chatX"] = -1
		cfg["chatY"] = -1
		self.__SaveAndApply()
		interface = constInfo.GetInterfaceInstance() if hasattr(constInfo, "GetInterfaceInstance") else None
		if interface and hasattr(interface, "wndChat") and interface.wndChat:
			interface.wndChat.ApplyMobileChatConfig(cfg)

	def ResetToDefault(self):
		if hasattr(constInfo, "MOBILE_UI_CFG"):
			import uiTaskBar
			if hasattr(uiTaskBar, "DEFAULT_MOBILE_UI_CFG"):
				uiTaskBar.DEFAULT_MOBILE_UI_CFG["joyScale"] = 1.20
				uiTaskBar.DEFAULT_MOBILE_UI_CFG["joyAlpha"] = 0.40
				uiTaskBar.DEFAULT_MOBILE_UI_CFG["actionAlpha"] = 0.40
				uiTaskBar.DEFAULT_MOBILE_UI_CFG["invenScale"] = 1.65
				uiTaskBar.DEFAULT_MOBILE_UI_CFG["charScale"] = 1.40
				uiTaskBar.DEFAULT_MOBILE_UI_CFG["chatHeight"] = 176
				constInfo.MOBILE_UI_CFG = uiTaskBar.DEFAULT_MOBILE_UI_CFG.copy()
				constInfo.MOBILE_UI_CFG["customButtons"] = {}
				constInfo.MOBILE_UI_CFG["_defaultsV14Applied"] = True
		mi = self.__GetMobileInputModule()
		if mi and hasattr(mi, "SetGraphicsFx"):
			try:
				for fxIndex in (0, 1, 2):
					mi.SetGraphicsFx(fxIndex, 1.0)
			except:
				pass
		self.__OnResetChatPos()
		self.OnShowPage()
		self.__SaveAndApply()