import ui
import systemSetting
import uiCommon
import os
import app
import cPickle
import player
from _weakref import proxy
import uiScriptLocale

LOOTING_SYSTEM_IMG_PATH = "d:/ymir work/ui/game/looting/"
SCROLL_STEP = 0.055
SCROLL_VALUE = 1200

# ==========================================================
# LOOTING SYSTEM VISUAL CLASSES (Adapted for PickUp Filter)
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
		self.desc_title.LoadImage(LOOTING_SYSTEM_IMG_PATH + "sub_topic_title_bg.sub")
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
		self.range_img.LoadImage(LOOTING_SYSTEM_IMG_PATH + "range_value_bg.sub")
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

		self.desc_title.SetClippingMaskWindow(parent)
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

		# Fix: Safely anchor min and max together so they don't break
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
		self.option_title.SetUpVisual(LOOTING_SYSTEM_IMG_PATH + "select_sub_title_bg.sub")
		self.option_title.SetOverVisual(LOOTING_SYSTEM_IMG_PATH + "select_sub_title_bg.sub")
		self.option_title.SetDownVisual(LOOTING_SYSTEM_IMG_PATH + "select_sub_title_bg.sub")
		self.option_title.SetText(title)
		self.option_title.Show()

		self.option_btn = ui.ImageBox()
		self.option_btn.SetParent(self.option_title)
		self.option_btn.AddFlag("not_pick")
		self.option_btn.SetPosition(105, 1)
		self.option_btn.Show()
		self.option_title.SetClippingMaskWindow(parent)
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
			self.option_btn.LoadImage(LOOTING_SYSTEM_IMG_PATH + "check_box.sub")
		else:
			self.option_btn.LoadImage(LOOTING_SYSTEM_IMG_PATH + "uncheck_box.sub")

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
		self.title.LoadImage(LOOTING_SYSTEM_IMG_PATH + "select_title_bg.sub")
		self.title.Show()

		self.title_text = ui.TextLine()
		self.title_text.SetParent(self.title)
		self.title_text.SetPosition(self.title.GetWidth() / 2, self.title.GetHeight() / 2)
		self.title_text.SetVerticalAlignCenter()
		self.title_text.SetHorizontalAlignCenter()
		self.title_text.SetText(title)
		self.title_text.Show()
		self.title.SetClippingMaskWindow(parent)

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
		self.title_img.LoadImage(LOOTING_SYSTEM_IMG_PATH + "main_topic_title_bg.sub")
		self.title_img.Show()

		self.title_text = ui.TextLine()
		self.title_text.SetParent(self.title_img)
		self.title_text.SetPosition(self.title_img.GetWidth() / 2, self.title_img.GetHeight() / 2)
		self.title_text.SetVerticalAlignCenter()
		self.title_text.SetHorizontalAlignCenter()
		self.title_text.SetText(title)
		self.title_text.Show()
		self.title_img.SetClippingMaskWindow(self.parent)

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

# ==========================================================
# EXCEPTION WINDOW CLASSES 
# ==========================================================
class ExceptionListItem(ui.Window):
	def __init__(self, parent, text, remove_event):
		import localeInfo
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.SetSize(190, 18)

		self.textLine = ui.TextLine()
		self.textLine.SetParent(self)
		if localeInfo.IsARABIC():
			self.textLine.SetPosition(170, 2) 
		else:
			self.textLine.SetPosition(10, 2)
		self.textLine.SetText(text)
		self.textLine.Show()

		self.removeBtn = ui.Button()
		self.removeBtn.SetParent(self)
		if localeInfo.IsARABIC():
			self.removeBtn.SetPosition(5, 2) 
		else:
			self.removeBtn.SetPosition(170, 2)
			
		self.removeBtn.SetUpVisual("d:/ymir work/ui/public/close_button_01.sub")
		self.removeBtn.SetDownVisual("d:/ymir work/ui/public/close_button_03.sub")
		self.removeBtn.SetOverVisual("d:/ymir work/ui/public/close_button_02.sub")
		self.removeBtn.SetEvent(ui.__mem_func__(self.OnRemove))
		self.removeBtn.Show()
		
		self.remove_event = remove_event
		self.text = text

	def Destroy(self):
		self.textLine = None
		self.removeBtn = None

	def OnRemove(self):
		if self.remove_event:
			self.remove_event(self.text)

class SuggestionItem(ui.Window):
	def __init__(self, parent, text, select_event):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.SetSize(130, 15)
		
		self.textLine = ui.TextLine()
		self.textLine.SetParent(self)
		import localeInfo
		if localeInfo.IsARABIC():
			self.textLine.SetPosition(110, 0)
		else:
			self.textLine.SetPosition(5, 0)
		self.textLine.SetText(text)
		self.textLine.Show()
		
		self.select_event = select_event
		self.text = text
		
	def OnMouseLeftButtonDown(self):
		if self.select_event:
			self.select_event(self.text)
			
	def OnMouseOverIn(self):
		self.textLine.SetPackedFontColor(0xfff8d090)
		
	def OnMouseOverOut(self):
		self.textLine.SetPackedFontColor(0xffffffff)
		
	def Destroy(self):
		self.textLine = None

class SuggestionBox(ui.Window):
	def __init__(self, select_event):
		ui.Window.__init__(self)
		self.SetSize(140, 100)
		
		self.board = ui.ThinBoard()
		self.board.SetParent(self)
		self.board.SetSize(140, 100)
		self.board.Show()
		
		self.select_event = select_event
		self.items = []
		self.item_windows = []
		
	def SetItems(self, items):
		for w in self.item_windows:
			w.Hide()
			w.Destroy()
		self.item_windows = []
		self.items = items
		
		h = min(6, len(items)) * 15 + 10
		self.SetSize(140, h)
		self.board.SetSize(140, h)
		
		for i, text in enumerate(items[:6]):
			w = SuggestionItem(self.board, text, self.OnSelect)
			w.SetPosition(5, 5 + i * 15)
			w.Show()
			self.item_windows.append(w)
			
	def OnSelect(self, text):
		if self.select_event:
			self.select_event(text)
		self.Hide()

	def Destroy(self):
		self.Hide()
		for w in self.item_windows:
			w.Hide()
			w.Destroy()
		self.item_windows = []
		self.board = None

class LootingExceptionDialog(ui.BoardWithTitleBar):
	itemNames = set()
	isLoaded = False

	@staticmethod
	def LoadItemNames():
		if LootingExceptionDialog.isLoaded: return
		try:
			import ikashop
			names = ikashop.GetItemNames()
			for name in names:
				f = name.find("+")
				if f != -1 and len(name)-1 != f and name[f+1:].isdigit():
					name = name[:f]
				LootingExceptionDialog.itemNames.add(name.strip().lower())
			LootingExceptionDialog.isLoaded = True
		except:
			pass

	def __init__(self, title, ref_list, conflict_list, save_callback=None):
		ui.BoardWithTitleBar.__init__(self)
		self.LoadItemNames()
		self.dialogTitle = title
		self.ref_list = ref_list
		self.conflict_list = conflict_list
		self.save_callback = save_callback
		self.listItems = []
		self.__BuildWindow()

	def __BuildWindow(self):
		import localeInfo
		self.SetSize(250, 350)
		self.SetTitleName(self.dialogTitle)
		self.SetCloseEvent(self.Close)
		self.SetCenterPosition()
		self.AddFlag("movable")
		self.AddFlag("float")

		self.inputBg = ui.ImageBox()
		self.inputBg.SetParent(self)
		self.inputBg.SetPosition(15, 35)
		self.inputBg.LoadImage("d:/ymir work/ui/public/parameter_slot_04.sub")
		self.inputBg.Show()

		self.ghostText = ui.TextLine()
		self.ghostText.SetParent(self.inputBg)
		self.ghostText.SetPackedFontColor(0xFF777777)
		if localeInfo.IsARABIC():
			self.ghostText.SetPosition(110, 2) 
		else:
			self.ghostText.SetPosition(5, 2)
		self.ghostText.Show()

		self.inputEdit = ui.EditLine()
		self.inputEdit.SetParent(self.inputBg)
		self.inputEdit.SetSize(110, 15) 
		if localeInfo.IsARABIC():
			self.inputEdit.SetPosition(0, 2) 
		else:
			self.inputEdit.SetPosition(5, 2)
		self.inputEdit.SetMax(40)
		self.inputEdit.SetEscapeEvent(self.inputEdit.KillFocus)
		self.inputEdit.SetUpdateEvent(self.OnUpdateInput)
		self.inputEdit.SetReturnEvent(self.OnPressEnter)
		self.inputEdit.Show()
		
		self.inputBg.SetOnMouseLeftButtonUpEvent(self.inputEdit.SetFocus)

		self.addBtn = ui.Button()
		self.addBtn.SetParent(self)
		self.addBtn.SetPosition(165, 33)
		self.addBtn.SetUpVisual("d:/ymir work/ui/public/middle_button_01.sub")
		self.addBtn.SetDownVisual("d:/ymir work/ui/public/middle_button_03.sub")
		self.addBtn.SetOverVisual("d:/ymir work/ui/public/middle_button_02.sub")
		self.addBtn.SetText("≈÷«›…")
		self.addBtn.SetEvent(self.OnAdd)
		self.addBtn.Show()

		self.listBoard = ui.ThinBoard()
		self.listBoard.SetParent(self)
		self.listBoard.SetPosition(15, 65)
		self.listBoard.SetSize(220, 265)
		self.listBoard.Show()

		self.scrollBar = ui.ScrollBar()
		self.scrollBar.SetParent(self.listBoard)
		self.scrollBar.SetPosition(200, 5)
		self.scrollBar.SetScrollBarSize(255)
		self.scrollBar.SetScrollEvent(ui.__mem_func__(self.OnScroll))
		self.scrollBar.Show()

		self.suggestionBox = SuggestionBox(self.OnSelectSuggestion)
		self.suggestionBox.SetParent(self)
		self.suggestionBox.SetPosition(15, 55)
		self.suggestionBox.Hide()

		self.RefreshList()

	def OnUpdateInput(self, *args):
		text = self.inputEdit.GetText().lower()
		if len(text) < 2:
			self.suggestionBox.Hide()
			self.ghostText.SetText("") 
			return

		most_relevant = []
		less_relevant = []
		for name in self.itemNames:
			if name.startswith(text):
				most_relevant.append(name)
			elif text in name:
				less_relevant.append(name)

		suggestions = sorted(most_relevant) + sorted(less_relevant)
		if suggestions:
			best_match = suggestions[0]
			if best_match.startswith(text):
				self.ghostText.SetText(best_match)
			else:
				self.ghostText.SetText("")

			if text == best_match:
				self.suggestionBox.Hide()
				self.ghostText.SetText("")
			else:
				self.suggestionBox.SetItems(suggestions)
				self.suggestionBox.Show()
				self.suggestionBox.SetTop()
		else:
			self.suggestionBox.Hide()
			self.ghostText.SetText("")

	def OnSelectSuggestion(self, name):
		self.inputEdit.SetText(name)
		self.ghostText.SetText("")
		self.inputEdit.SetFocus()
		self.suggestionBox.Hide()

	def OnPressEnter(self, *args):
		text = self.inputEdit.GetText().lower()
		if self.suggestionBox and self.suggestionBox.IsShow() and self.suggestionBox.items:
			best_match = self.suggestionBox.items[0]
			if text != best_match:
				self.inputEdit.SetText(best_match)
				self.ghostText.SetText("")
				self.suggestionBox.Hide()
				self.inputEdit.SetFocus()
				return
		self.OnAdd()

	def OnAdd(self):
		text = self.inputEdit.GetText().strip().lower()
		if not text: return
		
		import chat
		if text not in self.itemNames:
			chat.AppendChat(chat.CHAT_TYPE_INFO, "Â–« «·»‰œ €Ì— „ÊÃÊœ ›Ì «··⁄»…. Ì—ÃÏ «Œ Ì«— «”„ ’ÕÌÕ.")
			return

		if text in self.conflict_list:
			chat.AppendChat(chat.CHAT_TYPE_INFO, "Â–« «·»‰œ „ÊÃÊœ »«·›⁄· ›Ì «·ﬁ«∆„… «·√Œ—Ï!")
			return

		if len(self.ref_list) >= 100:
			chat.AppendChat(chat.CHAT_TYPE_INFO, "·ﬁœ Ê’·  ··Õœ «·√ﬁ’Ï (100 ⁄‰’—).")
			return

		if text not in self.ref_list:
			self.ref_list.append(text)
			self.inputEdit.SetText("")
			if self.suggestionBox:
				self.suggestionBox.Hide()
			self.RefreshList()
			if self.save_callback: self.save_callback()

	def OnRemove(self, text):
		if text in self.ref_list:
			self.ref_list.remove(text)
			self.RefreshList()
			if self.save_callback: self.save_callback()

	def RefreshList(self):
		for item in self.listItems:
			item.Hide()
			item.Destroy()
		self.listItems = []

		for i, text in enumerate(self.ref_list):
			item = ExceptionListItem(self.listBoard, text, self.OnRemove)
			self.listItems.append(item)

		self.UpdateScrollbar()
		self.OnScroll()

	def UpdateScrollbar(self):
		if len(self.listItems) > 13:
			self.scrollBar.Show()
			self.scrollBar.SetPos(0)
		else:
			self.scrollBar.Hide()

	def OnScroll(self):
		if not self.listItems: return
		diff = max(0, len(self.listItems) - 13)
		pos = int(self.scrollBar.GetPos() * diff)

		for i, item in enumerate(self.listItems):
			if i >= pos and i < pos + 13:
				item.SetPosition(5, 5 + (i - pos) * 20)
				item.Show()
			else:
				item.Hide()

	def Destroy(self):
		self.Hide()
		
		if self.suggestionBox:
			self.suggestionBox.Hide()
			self.suggestionBox.Destroy()
			self.suggestionBox = None
			
		for item in self.listItems:
			item.Hide()
			item.Destroy()
		self.listItems = []

	def Open(self):
		self.RefreshList()
		self.Show()
		self.SetTop()

	def Close(self):
		if self.suggestionBox:
			self.suggestionBox.Hide()
		self.Hide()

	def OnPressEscapeKey(self):
		self.Close()
		return True

# ==========================================================
# MAIN PICKUP FILTER WINDOW
# ==========================================================
class PickUpFilterWindow(ui.ScriptWindow):
	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.isLoaded = False
		self.topic_list = []
		
		self.whitelist_names = []
		self.blacklist_names = []
		self.whitelistDialog = None
		self.blacklistDialog = None
		self.questionDialog = None
		
		self.LoadSettings()

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def Destroy(self):
		if getattr(self, "whitelistDialog", None):
			self.whitelistDialog.Hide()
			self.whitelistDialog.Destroy()
			self.whitelistDialog = None
		if getattr(self, "blacklistDialog", None):
			self.blacklistDialog.Hide()
			self.blacklistDialog.Destroy()
			self.blacklistDialog = None
		if getattr(self, "questionDialog", None):
			self.questionDialog.Close()
			self.questionDialog = None
			
		self.topic_list = []
		self.ClearDictionary()
		
	def __LoadWindow(self):
		if self.isLoaded:
			return

		self.isLoaded = True
		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, "UIScript/PickUpFilterWindow.py")
		except:
			import exception
			exception.Abort("PickUpFilterWindow.__LoadWindow.__LoadScript")

		try:
			self.scroll_bar = self.GetChild("scroll_bar")
			self.mask_window = self.GetChild("object_area_window")
			
			try:
				self.init_button = self.GetChild("init_button")
			except KeyError:
				self.init_button = None
				
			try:
				self.whitelist_button = self.GetChild("whitelist_button")
				self.blacklist_button = self.GetChild("blacklist_button")
			except KeyError:
				self.whitelist_button = None
				self.blacklist_button = None
				
		except:
			import exception
			exception.Abort("PickUpFilterWindow.__LoadWindow.__BindObject")

		self.GetChild("board").SetCloseEvent(ui.__mem_func__(self.Close))
		self.scroll_bar.SetScrollEvent(ui.__mem_func__(self.__ScrollEvent))
		self.scroll_bar.SetScrollStep(SCROLL_STEP)
		
		if self.init_button:
			self.init_button.SAFE_SetEvent(self.OnReset)
		if self.whitelist_button:
			self.whitelist_button.SAFE_SetEvent(self.OpenWhitelist)
		if self.blacklist_button:
			self.blacklist_button.SAFE_SetEvent(self.OpenBlacklist)

		self.__CreateObjects()

	# --- PERSONAL SAVING WRAPPERS ---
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
		topic = FilterTopic(self.mask_window, uiScriptLocale.PICK_UP_TITLE_WEAPON)
		cat = FilterCategory(self.mask_window, "«·√”·Õ…")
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
		topic = FilterTopic(self.mask_window, uiScriptLocale.PICK_UP_TITLE_ARMOR)
		cat = FilterCategory(self.mask_window, "«·œ—Ê⁄")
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

		# OTHER (Note: Old general potion removed, Material shifted to 24)
		topic = FilterTopic(self.mask_window, uiScriptLocale.PICK_UP_TITLE_OTHER)
		cat = FilterCategory(self.mask_window, "√Œ—Ï")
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

		# POTIONS (Indices 25, 26, 27 mapping exactly to C++)
		topic = FilterTopic(self.mask_window, "«·Ã—⁄« ")
		cat = FilterCategory(self.mask_window, "√‰Ê«⁄ «·Ã—⁄« ")
		cat.AddOption("Ã—⁄ Õ„—«¡/“—ﬁ«¡", systemSetting.GetPickUpFilter, self.__ToggleFilter, 25)
		cat.AddOption("’»€«  «·‘⁄—", systemSetting.GetPickUpFilter, self.__ToggleFilter, 26)
		cat.AddOption("Ã—⁄ «· ›⁄Ì·/Õ»·", systemSetting.GetPickUpFilter, self.__ToggleFilter, 27)
		topic.AddCategory(cat)
		self.topic_list.append(topic)

		# EVENTS (Indices 28, 29 mapping exactly to C++)
		topic = FilterTopic(self.mask_window, "›⁄«·Ì«  «··⁄»…")
		cat = FilterCategory(self.mask_window, "’‰«œÌﬁ Ê√œÊ«  «·›⁄«·Ì« ")
		cat.AddOption("’‰«œÌﬁ «·›⁄«·Ì« ", systemSetting.GetPickUpFilter, self.__ToggleFilter, 28)
		cat.AddOption("œÊ«» «·›⁄«·Ì« ", systemSetting.GetPickUpFilter, self.__ToggleFilter, 29)
		topic.AddCategory(cat)
		self.topic_list.append(topic)

		# MODE
		topic = FilterTopic(self.mask_window, uiScriptLocale.PICK_UP_TITLE_MODE)
		cat = FilterCategory(self.mask_window, "‰Ÿ«„ «· ﬁ«ÿ")
		cat.AddOption(uiScriptLocale.PICK_UP_MODE_SINGLE, lambda mode: systemSetting.GetPickUpFilterModeAll() == mode, self.__SetMode, False, self.RefreshAll)
		cat.AddOption(uiScriptLocale.PICK_UP_MODE_ALL, lambda mode: systemSetting.GetPickUpFilterModeAll() == mode, self.__SetMode, True, self.RefreshAll)
		topic.AddCategory(cat)
		self.topic_list.append(topic)

		# SIZE
		topic = FilterTopic(self.mask_window, uiScriptLocale.PICK_UP_TITLE_SIZE)
		cat = FilterCategory(self.mask_window, "«·ÕÃ„")
		cat.AddOption(uiScriptLocale.PICK_UP_SIZE_SMALL, systemSetting.GetPickUpFilterSize, self.__ToggleSize, 0)
		cat.AddOption(uiScriptLocale.PICK_UP_SIZE_MID, systemSetting.GetPickUpFilterSize, self.__ToggleSize, 1)
		cat.AddOption(uiScriptLocale.PICK_UP_SIZE_BIG, systemSetting.GetPickUpFilterSize, self.__ToggleSize, 2)
		topic.AddCategory(cat)
		self.topic_list.append(topic)

		# REFINE
		topic = FilterTopic(self.mask_window, uiScriptLocale.PICK_UP_TITLE_REFINE)
		cat = FilterCategory(self.mask_window, "„” ÊÏ «· ÿÊÌ—")
		cat.AddRange(self, "„” ÊÏ «· ÿÊÌ—:", 0, 9, systemSetting.GetPickUpFilterRefine, self.__SetRefine)
		topic.AddCategory(cat)
		self.topic_list.append(topic)

		# LEVEL
		topic = FilterTopic(self.mask_window, uiScriptLocale.PICK_UP_TITLE_LEVEL)
		cat = FilterCategory(self.mask_window, "„” ÊÏ «·«” Œœ«„")
		cat.AddRange(self, "„” ÊÏ «·«” Œœ«„:", 0, 999, systemSetting.GetPickUpFilterLevel, self.__SetLevel)
		topic.AddCategory(cat)
		self.topic_list.append(topic)

		pos_y = 0
		for t in self.topic_list:
			t.Arrange(0, pos_y)
			pos_y = t.GetPositionY()

	def __ScrollEvent(self):
		for t in self.topic_list:
			for c in t.category_list:
				for r in c.range_list:
					r.EditLineKillFocusAll()
		
		pos = self.scroll_bar.GetPos() * SCROLL_VALUE
		for v in self.topic_list:
			v.UpdatePosition(int(pos))

	def OnReset(self):
		if self.questionDialog:
			self.questionDialog.SetTop()
			return

		self.questionDialog = uiCommon.QuestionDialog()
		self.questionDialog.SetText("Â· √‰  „ √ﬂœ „‰ —€» ﬂ ›Ì ≈⁄«œ…  ⁄ÌÌ‰ Ã„Ì⁄ «·≈⁄œ«œ« ø")
		self.questionDialog.SetAcceptEvent(ui.__mem_func__(self.OnResetAccept))
		self.questionDialog.SetCancelEvent(ui.__mem_func__(self.OnResetCancel))
		self.questionDialog.Open()

	def OnResetAccept(self):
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
		
		if getattr(self, "whitelistDialog", None): self.whitelistDialog.RefreshList()
		if getattr(self, "blacklistDialog", None): self.blacklistDialog.RefreshList()
		
		self.RefreshAll()
		self.OnResetCancel()

	def OnResetCancel(self):
		if self.questionDialog:
			self.questionDialog.Close()
			self.questionDialog = None

	def OpenWhitelist(self):
		if getattr(self, "blacklistDialog", None) and self.blacklistDialog.IsShow():
			self.blacklistDialog.Hide()
			
		if not self.whitelistDialog:
			self.whitelistDialog = LootingExceptionDialog("≈” À‰«¡", self.whitelist_names, self.blacklist_names, self.SaveSettings)
		self.whitelistDialog.Open()

	def OpenBlacklist(self):
		if getattr(self, "whitelistDialog", None) and self.whitelistDialog.IsShow():
			self.whitelistDialog.Hide()
			
		if not self.blacklistDialog:
			self.blacklistDialog = LootingExceptionDialog("ÕŸ—", self.blacklist_names, self.whitelist_names, self.SaveSettings)
		self.blacklistDialog.Open()

	def __GetFile(self):
		path = ["UserData", "Pickup"]
		try:
			dir_path = os.path.join(os.getcwd(), path[0], path[1])
			if not os.path.exists(dir_path):
				os.makedirs(dir_path)
		except:
			pass
		return "%s/%s/%s_filter.dat" % (path[0], path[1], player.GetName())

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
				if not systemSetting.GetPickUpFilter(i): systemSetting.SetPickUpFilter(i)
			for i in xrange(systemSetting.PICKUP_FILTER_SIZE_COUNT):
				if not systemSetting.GetPickUpFilterSize(i): systemSetting.SetPickUpFilterSize(i)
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
			with open(self.__GetFile(), 'wb') as file:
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

	def Open(self):
		if self.IsShow():
			return
		self.__LoadWindow()
		self.RefreshAll()
		self.SetCenterPosition()
		self.SetTop()
		self.Show()

		import wndMgr
		if app.__BL_MOUSE_WHEEL_TOP_WINDOW__:
			wndMgr.SetWheelTopWindow(self.hWnd)
	
	def Hide(self):
		if hasattr(self, "topic_list"):
			for t in self.topic_list:
				for c in t.category_list:
					for r in c.range_list:
						r.EditLineKillFocus()
						
		ui.ScriptWindow.Hide(self)

	def Close(self):
		if getattr(self, "whitelistDialog", None):
			self.whitelistDialog.Close()
		if getattr(self, "blacklistDialog", None):
			self.blacklistDialog.Close()
		self.Hide()

	def OnPressEscapeKey(self):
		self.Close()
		return True

	if app.__BL_MOUSE_WHEEL_TOP_WINDOW__:
		def OnMouseWheelButtonUp(self):
			if self.scroll_bar:
				self.scroll_bar.OnUp()
				return True
			return False

		def OnMouseWheelButtonDown(self):
			if self.scroll_bar:
				self.scroll_bar.OnDown()
				return True
			return False