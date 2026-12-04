import ui
import grp
import uiScriptLocale
import net
import app
import chr
import chrmgr
import player
import dbg
import snd
import mouseModule
import wndMgr
import skill
import playerSettingModule
import quest
import localeInfo
import uiToolTip
import constInfo
import emotion
import uiCharacterDetails

SHOW_ONLY_ACTIVE_SKILL = False
#SHOW_LIMIT_SUPPORT_SKILL_LIST = [121, 122, 123, 124, 126, 127, 129, 128, 131, 137, 138, 139, 140]
#HIDE_SUPPORT_SKILL_POINT = True

ENABLE_CONQUEROR_UI = app.ENABLE_CONQUEROR_UI

if app.ENABLE_CONQUEROR_LEVEL:
	HIDE_SUPPORT_SKILL_POINT = TRUE
	SHOW_LIMIT_SUPPORT_SKILL_LIST = [121, 122, 123, 124, 126, 127, 129, 128, 131, 137, 138, 139, 140, 132, 133, 134, 246]

FACE_IMAGE_DICT = {
	playerSettingModule.RACE_WARRIOR_M	: "icon/face/warrior_m.tga",
	playerSettingModule.RACE_WARRIOR_W	: "icon/face/warrior_w.tga",
	playerSettingModule.RACE_ASSASSIN_M	: "icon/face/assassin_m.tga",
	playerSettingModule.RACE_ASSASSIN_W	: "icon/face/assassin_w.tga",
	playerSettingModule.RACE_SURA_M		: "icon/face/sura_m.tga",
	playerSettingModule.RACE_SURA_W		: "icon/face/sura_w.tga",
	playerSettingModule.RACE_SHAMAN_M	: "icon/face/shaman_m.tga",
	playerSettingModule.RACE_SHAMAN_W	: "icon/face/shaman_w.tga",
}
if app.ENABLE_WOLFMAN_CHARACTER:
	FACE_IMAGE_DICT.update({playerSettingModule.RACE_WOLFMAN_M  : "icon/face/wolfman_m.tga",})

def unsigned32(n):
	return n & 0xFFFFFFFFL

if app.ENABLE_QUEST_RENEWAL:
	__author__ = "Owsap"
	__copyright__ = "Copyright (C) 2023, Owsap Development"
	__website__ = "https://owsap.dev/"

	#
	# GitHub: https://github.com/Owsap
	# M2Dev: https://metin2.dev/profile/544-owsap/
	#

	from _weakref import proxy

	QUEST_LABEL_TAB_COLOR_IMG_DICT = {
		quest.QUEST_TYPE_MAIN : "d:/ymir work/ui/quest_re/tabcolor_1_main.tga",
		quest.QUEST_TYPE_SUB : "d:/ymir work/ui/quest_re/tabcolor_2_sub.tga",
		quest.QUEST_TYPE_LEVELUP : "d:/ymir work/ui/quest_re/tabcolor_3_levelup.tga",
		quest.QUEST_TYPE_EVENT : "d:/ymir work/ui/quest_re/tabcolor_4_event.tga",
		quest.QUEST_TYPE_COLLECTION : "d:/ymir work/ui/quest_re/tabcolor_5_collection.tga",
		quest.QUEST_TYPE_SYSTEM : "d:/ymir work/ui/quest_re/tabcolor_6_system.tga",
		quest.QUEST_TYPE_SCROLL : "d:/ymir work/ui/quest_re/tabcolor_7_scroll.tga",
		quest.QUEST_TYPE_DAILY : "d:/ymir work/ui/quest_re/tabcolor_8_daily.tga"
	}

	QUEST_LABEL_NAME_DICT = {
		quest.QUEST_TYPE_MAIN : uiScriptLocale.QUEST_UI_TEXT_MAIN,
		quest.QUEST_TYPE_SUB : uiScriptLocale.QUEST_UI_TEXT_SUB,
		quest.QUEST_TYPE_LEVELUP : uiScriptLocale.QUEST_UI_TEXT_LEVELUP,
		quest.QUEST_TYPE_EVENT : uiScriptLocale.QUEST_UI_TEXT_EVENT,
		quest.QUEST_TYPE_COLLECTION : uiScriptLocale.QUEST_UI_TEXT_COLLECTION,
		quest.QUEST_TYPE_SYSTEM : uiScriptLocale.QUEST_UI_TEXT_SYSTEM,
		quest.QUEST_TYPE_SCROLL : uiScriptLocale.QUEST_UI_TEXT_SCROLL,
		quest.QUEST_TYPE_DAILY : uiScriptLocale.QUEST_UI_TEXT_DAILY
	}

	class QuestDescObject(ui.Window):
		WIDTH = 222
		HEIGHT = 15

		DESC_TEXT_MAX_WIDTH = 130 #202

		def __init__(self, parent, quest_index, desc_data = None):
			ui.Window.__init__(self)

			self.parent = parent
			self.quest_index = quest_index
			self.desc_data = desc_data

			self.quest_text = None
			self.quest_string_type = quest.QUEST_STRING_TYPE_NORMAL

			self.SetParent(parent)
			self.AddFlag("not_pick")

			# Contents window.
			contents_window = ui.Window()
			contents_window.SetParent(self)
			contents_window.AddFlag("not_pick")
			contents_window.SetSize(self.WIDTH, self.HEIGHT)
			contents_window.SetPosition(0, 0)
			contents_window.Show()
			self.contents_window = contents_window

			# Contents text line.
			contents_textline = ui.TextLine()
			contents_textline.SetParent(self.contents_window)
			contents_textline.AddFlag("not_pick")
			contents_textline.SetText(desc_data)
			contents_textline.SetWindowHorizontalAlignCenter()
			contents_textline.SetHorizontalAlignCenter()
			contents_textline.SetPosition(0, 0)
			contents_textline.Show()
			self.contents_textline = contents_textline

			ui.Window.Show(self)

		def __del__(self):
			ui.Window.__del__(self)

			self.parent = None
			self.quest_index = None
			self.desc_data = None

			self.quest_text = None
			self.quest_string_type = None

		def SetQuestText(self, text):
			if app.GetTextWidth(text) > self.DESC_TEXT_MAX_WIDTH:
				string = text[:self.DESC_TEXT_MAX_WIDTH] + "..."
			else:
				string = text

			self.quest_text = text
			self.contents_textline.SetText(string)

		def SetQuestStringType(self, type):
			self.quest_string_type = type

		def __UpdateQuestClock(self):
			# Catch the return value first
			clock_data = quest.GetQuestLastTime(self.quest_index)
			
			# If the game returns None, stop the function to prevent the crash
			if not clock_data:
				return
				
			# Safely unpack the data now that we know it exists
			(last_name, last_time) = clock_data

			clock_text = localeInfo.QUEST_UNLIMITED_TIME
			if len(last_name) > 0:
				if last_time <= 0:
					clock_text = localeInfo.QUEST_TIMEOVER
				else:
					second = int(last_time % 60)
					minute = int((last_time / 60) % 60)
					hour = int((last_time / 60) / 60) % 24

					clock_text = last_name + " : "

					if hour > 0:
						clock_text += str(hour) + localeInfo.QUEST_HOUR
						clock_text += " "

					if minute > 0:
						clock_text += str(minute) + localeInfo.QUEST_MIN

					if second > 0 and minute < 1:
						clock_text += str(second) + localeInfo.QUEST_SEC

			self.contents_textline.SetText(clock_text)

		def OnUpdate(self):
			if self.quest_string_type == quest.QUEST_STRING_TYPE_CLOCK:
				self.__UpdateQuestClock()

	class QuestObject(ui.Window):
		def __init__(self, parent, quest_index, is_confirmed):
			ui.Window.__init__(self)

			self.parent = parent
			self.quest_index = quest_index
			self.is_confirmed = is_confirmed

			self.desc_list = []

			self.SetParent(self.parent)
			self.SetOnMouseLeftButtonUpEvent(ui.__mem_func__(self.__ClickQuest))

			# Quest line image.
			line = ui.ImageBox()
			line.LoadImage("d:/ymir work/ui/quest_re/quest_list_line_01.tga")
			line.SetParent(self)
			line.Hide()
			self.line = line

			# New quest icon.
			new_image = ui.ImageBox()
			new_image.SetParent(self)
			new_image.AddFlag("not_pick")
			new_image.SetPosition(3, 4)
			new_image.LoadImage("d:/ymir work/ui/quest_re/quest_new.tga")
			if not self.is_confirmed:
				new_image.Show()
			else:
				new_image.Hide()
			self.new_image = new_image

			ui.Window.Hide(self)

		def __del__(self):
			ui.Window.__del__(self)

			self.parent = None
			self.quest_index = 0
			self.is_confirmed = False

			self.desc_list = []

		def AddLine(self):
			if not self.desc_list:
				return

			x, y = self.desc_list[-1].GetLocalPosition()

			if self.line:
				self.line.SetPosition(4, y + 15)
				self.line.Show()

		def RemoveLine(self):
			self.line.Hide()

		def ReplaceDesc(self, desc_list):
			self.desc_list = []

			for i, desc_data in enumerate(desc_list):

				desc_object = QuestDescObject(self, self.quest_index)
				desc_object.SetQuestStringType(i)

				if i == quest.QUEST_STRING_TYPE_CLOCK:
					(clock_last_name, clock_last_time) = desc_data

					clock_text = localeInfo.QUEST_UNLIMITED_TIME
					if len(clock_last_name) > 0:
						if clock_last_time <= 0:
							clock_text = localeInfo.QUEST_TIMEOVER
						else:
							quest_last_minute = clock_last_time / 60
							quest_last_sec = clock_last_time % 60

							clock_text = clock_last_name + " : "

							if quest_last_minute > 0:
								clock_text += str(quest_last_minute) + localeInfo.QUEST_MIN
								if quest_last_sec > 0:
									clock_text += " "

							if quest_last_sec > 0:
								clock_text += str(quest_last_sec) + localeInfo.QUEST_SEC

					desc_object.SetQuestText(clock_text)
					self.desc_list.append(desc_object)

				elif i == quest.QUEST_STRING_TYPE_COUNT:
					(quest_counter_name, quest_counter_value) = desc_data

					if len(quest_counter_name) > 0:
						counter_text = ("%s : %d" % (quest_counter_name, quest_counter_value))

						desc_object.SetQuestText(counter_text)
						self.desc_list.append(desc_object)

				else:
					quest_name = desc_data

					desc_object.SetQuestText(quest_name)
					self.desc_list.append(desc_object)

		def SetPositionIndex(self, pos):
			self.quest_index = pos

		def SetConfirmed(self, is_confirmed):
			self.is_confirmed = is_confirmed
			if not self.is_confirmed:
				self.new_image.Show()
			else:
				self.new_image.Hide()

		def IsConfirmed(self):
			return self.is_confirmed

		def Arrange(self):
			y = 0
			for desc_obj in self.desc_list:
				desc_obj.SetPosition(0, y)
				y += 15 # Add space between text lines.

		def __ClickQuest(self):
			import event
			event.QuestButtonClick(-2147483648 + self.quest_index)

			# Remove new image from quest object.
			self.is_confirmed = True
			self.new_image.Hide()

			if self.parent:
				self.parent.CheckNewImage()

		def GetDescCount(self):
			return len(self.desc_list)

	class QuestCategory(ui.Window):
		BOARD_WIDTH = 222
		if app.ENABLE_CONQUEROR_LEVEL:
			BOARD_HEIGHT = 340
		else:
			BOARD_HEIGHT = 297

		TAB_WIDTH = 222
		TAB_HEIGHT = 22

		def __init__(self, clipping_mask_window, parent, quest_type):
			self.clipping_mask_window = clipping_mask_window
			self.parent = parent
			self.quest_type = quest_type

			# Category position and height.
			self.x = 0
			self.y = 0
			self.height = 0

			# Dictionary that contains all the quests of this category.
			self.quest_dict = {}

			# Check if the category is on or off.
			self.is_on = False

			ui.Window.__init__(self)

			self.SetParent(self.clipping_mask_window)
			self.SetSize(self.BOARD_WIDTH, self.BOARD_HEIGHT)

			# Name window that contains all the children.
			name_window = ui.Window()
			name_window.SetParent(self)
			name_window.SetPosition(0, 0)
			name_window.SetSize(self.TAB_WIDTH, self.TAB_HEIGHT)
			name_window.SetOnMouseLeftButtonUpEvent(ui.__mem_func__(self.__ClickLabel))
			name_window.Show()
			self.name_window = name_window

			# Image of the label.
			label_image = ui.ImageBox()
			label_image.SetParent(self.name_window)
			label_image.AddFlag("not_pick")
			label_image.SetPosition(0, 0)
			label_image.SetSize(10, 10)
			label_image.LoadImage("d:/ymir work/ui/quest_re/quest_tab_01.tga")
			label_image.Show()
			self.label_image = label_image

			# --- CUSTOM LEVEL-UP ARROW COLORS ---
			# Default standard icons
			icon_up = "d:/ymir work/ui/quest_re/quest_up.tga"
			icon_down = "d:/ymir work/ui/quest_re/quest_down.tga"

			# Change the icons if this quest belongs to Category 2 (LEVELUP)
			if self.quest_type == quest.QUEST_TYPE_LEVELUP or self.quest_type == 2:
				icon_up = "d:/ymir work/ui/quest_re/quest_up2.tga"
				icon_down = "d:/ymir work/ui/quest_re/quest_down2.tga"
			# ------------------------------------

			# Opened image icon (Moved to the right side).
			opened_image = ui.ImageBox()
			opened_image.SetParent(self.name_window)
			opened_image.AddFlag("not_pick")
			opened_image.SetPosition(204, 2)
			opened_image.LoadImage(icon_up) # <-- Now uses the variable!
			opened_image.Hide()
			self.opened_image = opened_image

			# Closed image icon (Moved to the right side).
			closed_image = ui.ImageBox()
			closed_image.SetParent(self.name_window)
			closed_image.AddFlag("not_pick")
			closed_image.SetPosition(204, 2)
			closed_image.LoadImage(icon_down) # <-- Now uses the variable!
			closed_image.Show()
			self.closed_image = closed_image

			# Quest exist image icon.
			quest_exist_image = ui.ImageBox()
			quest_exist_image.SetParent(self.name_window)
			quest_exist_image.AddFlag("not_pick")
			if localeInfo.IsARABIC():
				quest_exist_image.SetPosition(14, 12)
			else:
				quest_exist_image.SetPosition(188, 12)
			
			if quest_type in QUEST_LABEL_TAB_COLOR_IMG_DICT:
				quest_exist_image.LoadImage(QUEST_LABEL_TAB_COLOR_IMG_DICT[quest_type])
				quest_exist_image.Show()
			else:
				quest_exist_image.Hide()
			self.quest_exist_image = quest_exist_image

			# Label name (Centralized).
			name_textline = ui.TextLine()
			name_textline.SetParent(self.name_window)
			name_textline.AddFlag("not_pick")
			name_textline.SetWindowHorizontalAlignCenter()
			name_textline.SetHorizontalAlignCenter()
			name_textline.SetPosition(0, 2)
			if quest_type in QUEST_LABEL_NAME_DICT:
				name_textline.SetText(QUEST_LABEL_NAME_DICT[quest_type])
			else:
				name_textline.SetText("")
			name_textline.SetPackedFontColor(0xffCEC6B5)
			name_textline.Show()
			self.name_textline = name_textline

			# New quest icon (green dot) - Adjusted position relative to centered text
			new_image = ui.ImageBox()
			new_image.SetParent(self.name_window)
			new_image.AddFlag("not_pick")
			new_image.LoadImage("d:/ymir work/ui/quest_re/quest_new.tga")
			if quest_type in QUEST_LABEL_NAME_DICT:
				text_width = app.GetTextWidth(QUEST_LABEL_NAME_DICT[quest_type])
				new_image.SetPosition(111 + (text_width / 2) + 5, 5)
				new_image.Show()
			else:
				new_image.SetPosition(0, 0)
				new_image.Hide()
			self.new_image = new_image

			self.__HideQuestExistImage()
			self.__HideNewImage()

			ui.Window.Show(self)

		def __del__(self):
			ui.Window.__del__(self)

			self.clipping_mask_window = None
			self.parent = None
			self.quest_type = 0

			self.x = 0
			self.y = 0
			self.height = 0

			self.quest_dict = {}
			self.is_on = False

			self.name_window = None
			self.label_image = None
			self.opened_image = None
			self.closed_image = None
			self.quest_exist_image = None
			self.name_textline = None
			self.new_image = None

		def __ShowClosedImg(self):
			self.opened_image.Hide()
			self.closed_image.Show()

		def __ShowOpendImg(self):
			self.closed_image.Hide()
			self.opened_image.Show()

		def __ShowQuestExistImage(self):
			self.quest_exist_image.Show()

		def __HideQuestExistImage(self):
			self.quest_exist_image.Hide()

		def __ShowNewImage(self):
			self.new_image.Show()

		def __HideNewImage(self):
			self.new_image.Hide()

		def OpenCategory(self):
			self.__ClickLabel()

		def CloseCategory(self):
			self.is_on = False
			for key, item in self.quest_dict.items():
				item.Hide()

			self.__ShowClosedImg()
			self.__Arrange()

		# When clicking on the tab label.
		def __ClickLabel(self):
			# Prevent trying to open an empty category.
			if not self.quest_dict:
				self.is_on = False
				self.__ShowClosedImg()
				return

			if self.is_on:
				self.__ShowClosedImg()
				self.is_on = False
			else:
				self.__ShowOpendImg()
				self.is_on = True

			# Show all the quests from the category.
			for key, item in self.quest_dict.items():
				item.Show() if self.is_on else item.Hide()

			self.__Arrange()

		# Check if there are any confirmed quests in the category.
		def CheckNewImage(self):
			for key, item in self.quest_dict.items():
				if not item.IsConfirmed():
					self.__ShowNewImage()
					break

			self.__HideNewImage()

		# Replace quests in the category.
		def ReplaceQuest(self, quest_index, is_confirmed, desc_data_list):
			if not quest_index in self.quest_dict:
				quest_obj = QuestObject(self, quest_index, is_confirmed)
			else:
				quest_obj = self.quest_dict[quest_index]

			quest_obj.ReplaceDesc(desc_data_list)
			if app.ENABLE_CLIP_MASK and not getattr(app, "ENABLE_OPENGL", 0):
				quest_obj.SetClippingMaskWindow(self.clipping_mask_window)

			if self.is_on:
				quest_obj.Show()

			self.quest_dict.update({ quest_index : quest_obj })
			if self.quest_dict:
				self.__ShowQuestExistImage()

			if not is_confirmed:
				self.__ShowNewImage()
			else:
				self.__HideNewImage()

			self.__Arrange()

		# Delete quests in the category.
		def DeleteQuest(self, quest_index):
			if quest_index in self.quest_dict:
				self.quest_dict[quest_index].Hide()
				del self.quest_dict[quest_index]

			# Check if there are any quests in the dictionary.
			if not self.quest_dict:
				self.is_on = False

				self.__ShowClosedImg()

				self.__HideNewImage()
				self.__HideQuestExistImage()

			self.__Arrange()

		# Method of arranging all the quests in the category.
		def __Arrange(self):
			y = self.TAB_HEIGHT # Initial vertical position.
			for index, (key, item) in enumerate(self.quest_dict.items()):
				quest_desc_count = item.GetDescCount() # Quest description count.
				quest_desc_height = quest_desc_count * 15 # Quest description height.
				quest_desc_height += 5 # Add and extra gap for the line separator.

				item.SetSize(self.TAB_WIDTH, quest_desc_height)
				item.SetPosition(0, y)
				item.Arrange() # Arrange the quest description text lines.

				# Add line at the penultimate quest object.
				if index < len(self.quest_dict) - 1:
					item.AddLine()
				else:
					item.RemoveLine()

				# Increase vertical position by quest description height.
				y += quest_desc_height

			# Dynamically update window size so hit-testing works for items past index 9
			if self.is_on:
				self.SetSize(self.BOARD_WIDTH, y)
			else:
				self.SetSize(self.BOARD_WIDTH, self.TAB_HEIGHT)

			# Call the parent method for arranging the category positions.
			if self.parent:
				self.parent.ChildHeightChanged(self.quest_type)

		# Unused.
		def __height_resize_post_process(self, original_function):
			pass

		def IsOn(self):
			return self.is_on

		# Returns the total height of the quest object based on
		# each quest description.
		def GetQuestObjectHeight(self):
			height = 0
			for index, (key, item) in enumerate(self.quest_dict.items()):
				height += item.GetDescCount() * 15 # Quest description height.
				height += 5 # Add and extra gap for the line separator.
			return height

		# Updates the vertical position for the scroll.
		def UpdateYPosition(self, pos):
			catY = self.y + self.height - pos
			self.SetPosition(self.x, catY)
			if getattr(app, "ENABLE_OPENGL", 0):
				if self.name_window:
					if catY < -4 or (catY + self.TAB_HEIGHT) > (self.BOARD_HEIGHT + 6):
						self.name_window.Hide()
					else:
						self.name_window.Show()
				if self.is_on:
					for item in self.quest_dict.itervalues():
						_, qy = item.GetLocalPosition()
						qTop = catY + qy
						qBot = qTop + item.GetHeight()
						if qTop < -4 or qBot > (self.BOARD_HEIGHT + 8):
							item.Hide()
						else:
							item.Show()

		def UpdatePosition(self, x, y):
			self.x = x; self.y = y
			self.SetPosition(self.x, self.y)

		def SetHeight(self, height):
			self.height = height
			self.SetPosition(self.x, self.y + self.height)

		def GetPosition(self):
			return self.x, self.y

		def GetHeight(self):
			return self.height

	class QuestCategoryGroup(ui.Window):
		LABEL_HEIGHT = 22
		TAB_HEIGHT = 22
		SCROLL_STEP = 18
		if app.ENABLE_CONQUEROR_LEVEL:
			BOARD_HEIGHT = 340
		else:
			BOARD_HEIGHT = 297

		# The constructor method that initializes everything.
		def __init__(self, clipping_mask_window, scroll_object):
			ui.Window.__init__(self)

			self.clipping_mask_window = proxy(clipping_mask_window)

			self.scroll = scroll_object
			self.scroll.SetScrollEvent(ui.__mem_func__(self.__ScrollEvent))
			self.scroll.SetScrollStep(self.SCROLL_STEP)

			self.diff_height = 0

			# Dictionary that contains all the categories.
			self.quest_category_dict = {}
			for quest_type in QUEST_LABEL_NAME_DICT.keys():
				self.quest_category_dict[quest_type] = QuestCategory(self.clipping_mask_window, self, quest_type)
				if app.ENABLE_CLIP_MASK and not getattr(app, "ENABLE_OPENGL", 0):
					self.quest_category_dict[quest_type].SetClippingMaskWindow(self.clipping_mask_window)

			# Arrange all the categories initial position.
			self.__Arrange()

			# Refresh the scroll for its initial position.
			self.__RefreshScroll()

		# The destructor method which is called as soon as
		# all references of the object are deleted.
		def __del__(self):
			ui.Window.__del__(self)

			self.clipping_mask_window = None
			self.scroll = None
			self.diff_height = 0

			self.quest_category_dict = {}

		# This will replace (update) any quest in a category.
		def ReplaceQuest(self, quest_type, quest_index, is_confirmed, desc_data_list):
			if quest_type in self.quest_category_dict:
				self.quest_category_dict[quest_type].ReplaceQuest(quest_index, is_confirmed, desc_data_list)

		# Delete and hide the quest from the category.
		def DeleteQuest(self, quest_type, quest_index):
			if quest_type in self.quest_category_dict:
				self.quest_category_dict[quest_type].DeleteQuest(quest_index)

		# This method is called from the QuestCategory class
		# which arranges all the category positions.
		def ChildHeightChanged(self, quest_type):
			self.__ArrangeAfter(quest_type)
			self.__AdjustScrollPos(quest_type)

		# Scroll event in which while scrolling, the categories
		# move vertical along with its children.
		def __ScrollEvent(self):
			pos = self.scroll.GetPos() * self.diff_height
			for key, item in self.quest_category_dict.items():
				item.UpdateYPosition(pos)

		def OnMouseWheel(self, nLen):
			if self.scroll and self.scroll.IsShow():
				pos = self.scroll.GetPos()
				
				# Adjust this multiplier to make scrolling faster (e.g., 3.0 or 4.0)
				scroll_speed_multiplier = 6.0
				step = self.scroll.GetScrollStep() * scroll_speed_multiplier

				if nLen > 0:
					pos -= step
				else:
					pos += step

				self.scroll.SetPos(max(0.0, min(1.0, pos)))

			# Return True to consume the event and prevent it from bubbling up 
			# to CharacterWindow, which stops the character pages from changing.
			return True

		# Refresh the scroll based on the category height.
		def __RefreshScroll(self):
			self.diff_height = 0

			label_height = 0; height = 0
			if app.ENABLE_CONQUEROR_LEVEL:
				reserved_height = 2
			else:
				reserved_height = 7

			for key, item in self.quest_category_dict.items():
				label_height += self.LABEL_HEIGHT - reserved_height
				is_on = item.IsOn()
				height += item.GetQuestObjectHeight() if is_on else 0

			total_height = height + label_height + 12
			if total_height >= self.BOARD_HEIGHT:
				self.diff_height = height - label_height

				step_size = float(self.SCROLL_STEP) / self.diff_height
				self.scroll.SetScrollStep(step_size)
				self.scroll.Show()
			else:
				self.scroll.Hide()

		# Unused.
		def __AdjustScrollPos(self, quest_type):
			pass

		# Arranges the categories on startup in a closed state.
		def __Arrange(self):
			for key, item in self.quest_category_dict.iteritems():
				item.UpdatePosition(0, self.LABEL_HEIGHT * key)

		# This arrangement is made when any category is clicked or
		# when any other event is made in the quest object board,
		# like updating objects or removing them.
		def __ArrangeAfter(self, quest_type):
			pos = self.scroll.GetPos() * self.diff_height
			for key, item in self.quest_category_dict.items():
				last_key = key - 1; last_item = None; height = 0

				if last_key in self.quest_category_dict:
					last_item = self.quest_category_dict[key - 1]
					is_on = last_item.IsOn()
					height = last_item.GetQuestObjectHeight() if is_on else 0

				# Set the height of the category from its base y position
				# from the first arrangement "__Arrange", following up
				# its height adjustment from its neighbor categories.
				item.SetHeight(height + last_item.GetHeight() if last_item else 0)

				# Update y position for the scroll step when scrolling.
				item.UpdateYPosition(pos)

			# Refreshing the scroll will properly set the scroll step
			# size for all categories opened or closed on the board.
			# If there is an empty space at the window then there will
			# be no need for a scroll bar.
			self.__RefreshScroll()

			# Using the scroll event will snap the last category to
			# the bottom of the board preventing empty spaces at the
			# end of the window.
			self.__ScrollEvent()

		# Method used for opening a category. (Add-on)
		def OpenCategory(self, quest_type, close_all = False):
			if close_all:
				for key, item in self.quest_category_dict.items():
					item.CloseCategory()

			if quest_type in self.quest_category_dict:
				self.quest_category_dict[quest_type].OpenCategory()

		# Method used for closing a category. (Add-on)
		def CloseCategory(self, quest_type):
			for key, item in self.quest_category_dict.items():
				item.CloseCategory()


# ---- mobile colour presets (uimobiletheme.py). Only the mobile drawer below uses these; the PC
# window never calls them.
_MOBILE_THEME = []
def _MobileTheme():
	if not _MOBILE_THEME:
		try:
			import uiMobileTheme
			_MOBILE_THEME.append(uiMobileTheme)
		except:
			_MOBILE_THEME.append(None)
	return _MOBILE_THEME[0]

def _GetMobileGrp():
	theme = _MobileTheme()
	if theme:
		return theme.GRP
	return grp

def _MobileColor(color):
	theme = _MobileTheme()
	if theme:
		return theme.C(color)
	return color

class CharacterWindow(ui.ScriptWindow):
	if app.ENABLE_CONQUEROR_LEVEL:
		ACTIVE_PAGE_SLOT_COUNT = 9
		SUPPORT_PAGE_SLOT_COUNT = 18
	else:
		ACTIVE_PAGE_SLOT_COUNT = 8
		SUPPORT_PAGE_SLOT_COUNT = 12

	PAGE_SLOT_COUNT = 12
	PAGE_HORSE = 2

	SKILL_GROUP_NAME_DICT = {
		playerSettingModule.JOB_WARRIOR	: { 1 : localeInfo.SKILL_GROUP_WARRIOR_1,	2 : localeInfo.SKILL_GROUP_WARRIOR_2, },
		playerSettingModule.JOB_ASSASSIN	: { 1 : localeInfo.SKILL_GROUP_ASSASSIN_1,	2 : localeInfo.SKILL_GROUP_ASSASSIN_2, },
		playerSettingModule.JOB_SURA		: { 1 : localeInfo.SKILL_GROUP_SURA_1,		2 : localeInfo.SKILL_GROUP_SURA_2, },
		playerSettingModule.JOB_SHAMAN		: { 1 : localeInfo.SKILL_GROUP_SHAMAN_1,	2 : localeInfo.SKILL_GROUP_SHAMAN_2, },
	}
	if app.ENABLE_WOLFMAN_CHARACTER:
		SKILL_GROUP_NAME_DICT.update({playerSettingModule.JOB_WOLFMAN		: { 1 : localeInfo.JOB_WOLFMAN1,	2 : localeInfo.JOB_WOLFMAN2, },})

	STAT_DESCRIPTION =	{
		"HTH" : localeInfo.STAT_TOOLTIP_CON,
		"INT" : localeInfo.STAT_TOOLTIP_INT,
		"STR" : localeInfo.STAT_TOOLTIP_STR,
		"DEX" : localeInfo.STAT_TOOLTIP_DEX,
	}

	STAT_MINUS_DESCRIPTION = localeInfo.STAT_MINUS_DESCRIPTION

	def __init__(self):

		self.chDetailsWnd = None
		self.isOpenedDetailsWnd = False

		ui.ScriptWindow.__init__(self)

		self.state = "STATUS"
		if ENABLE_CONQUEROR_UI:
			self.substate = "BASE"

			self.statusConquerorPlusCommandDict={
				"SMH_STR" : "/conqueror_stat smh_str",
				"SMH_HP" : "/conqueror_stat smh_hp",
				"SMH_MOVE" : "/conqueror_stat smh_move",
				"SMH_INMUNE" : "/conqueror_stat smh_inmune",
			}

		self.isLoaded = 0

		self.toolTipSkill = 0

		self.__Initialize()
		self.__LoadWindow()

		self.statusPlusCommandDict={
			"HTH" : "/stat ht",
			"INT" : "/stat iq",
			"STR" : "/stat st",
			"DEX" : "/stat dx",
		}

		self.statusMinusCommandDict={
			"HTH-" : "/stat- ht",
			"INT-" : "/stat- iq",
			"STR-" : "/stat- st",
			"DEX-" : "/stat- dx",
		}

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def __Initialize(self):
		self.refreshToolTip = 0
		self.curSelectedSkillGroup = 0
		self.canUseHorseSkill = -1

		self.toolTip = None
		self.toolTipJob = None
		self.toolTipAlignment = None
		self.toolTipSkill = None

		self.faceImage = None
		self.statusPlusLabel = None
		self.statusPlusValue = None
		self.activeSlot = None
		self.tabDict = None
		self.tabButtonDict = None
		self.pageDict = None
		self.titleBarDict = None
		self.statusPlusButtonDict = None
		self.statusMinusButtonDict = None

		if ENABLE_CONQUEROR_UI:
			self.statusConquerorPlusButtonDict = None

		self.skillPageDict = None
		if app.ENABLE_QUEST_RENEWAL:
			self.questScrollBar = None
			self.questPageBoardWnd = None
			self.questCategoryGroup = None
		else:
			self.questShowingStartIndex = 0
			self.questScrollBar = None
			self.questSlot = None
			self.questNameList = None
			self.questLastTimeList = None
			self.questLastCountList = None
		self.skillGroupButton = ()

		self.activeSlot = None
		self.activeSkillPointValue = None
		self.supportSkillPointValue = None
		self.skillGroupButton1 = None
		self.skillGroupButton2 = None
		self.activeSkillGroupName = None

		self.guildNameSlot = None
		self.guildNameValue = None
		self.characterNameSlot = None
		self.characterNameValue = None

		self.emotionToolTip = None
		self.soloEmotionSlot = None
		self.dualEmotionSlot = None

		if ENABLE_CONQUEROR_UI:
			self.toolTipConquerorInfoButton = None

			self.tabSungmaButtonDict = None
			self.SungmaButton = None

	# =========================================================================
	# MOBILE SLIDE-OUT CHARACTER DRAWER (Spherical Orbs + Skill Tooltip + Stat Confirm)
	# =========================================================================
	MOBILE_CHAR_DRAWER_WIDTH_RATIO = 0.56
	MOBILE_CHAR_SIDEBAR_RATIO = 0.27
	MOBILE_CHAR_ANIM_DURATION = 0.22
	MOBILE_CHAR_TABS = [
		{"key": "STATUS",   "name": "«·‘Œ’Ì…"},
		{"key": "SKILL",    "name": "«·„Â«—« "},
		{"key": "EMOTICON", "name": "«·„‘«⁄—"},
		{"key": "QUEST",    "name": "«·„Â«„"},
		{"key": "DETAILS",  "name": "«· ›«’Ì·"},
	]

	class MobileCharDrawerOverlay(ui.Window):
		def __init__(self, owner):
			from _weakref import proxy
			ui.Window.__init__(self, "TOP_MOST")
			self.owner = proxy(owner)
			self.AddFlag("ltr")
			self.SetWindowName("MobileCharacterDrawer")

		def __del__(self):
			ui.Window.__del__(self)

		def OnMouseLeftButtonDown(self):
			if self.owner:
				return self.owner._OnDownMobileCharDrawer()
			return True

		def OnMouseLeftButtonUp(self):
			if self.owner:
				return self.owner._OnTapMobileCharDrawer()
			return True

		def OnMouseWheel(self, nLen):
			if self.owner:
				return self.owner._OnWheelMobileCharDrawer(nLen)
			return False

		def OnRender(self):
			if self.owner:
				self.owner._RenderMobileCharDrawer()

	def __MakeMobileCharText(self, parent, text="", color=0xFFE6DFD3, center=True):
		t = ui.TextLine()
		t.SetParent(parent)
		t.AddFlag("ltr")
		t.AddFlag("not_pick")
		theme = _MobileTheme()
		if theme:
			theme.Paint(t, color)		# follows the chosen colour preset
		else:
			t.SetPackedFontColor(color)
		t.SetOutline()
		if center:
			t.SetHorizontalAlignCenter()
			t.SetVerticalAlignCenter()
		else:
			t.SetVerticalAlignCenter()
		if text:
			t.SetText(text)
		t.Show()
		return t

	def __SetMobileCharTextPos(self, textLine, screenX, screenY):
		if not textLine:
			return
		sx = int(screenX)
		sy = int(screenY)
		textLine.SetPosition(sx, sy)
		gx, gy = textLine.GetGlobalPosition()
		if abs(gx - sx) > 2:
			textLine.SetPosition(int(2 * sx - gx), sy)

	def __GetMobileDetailsInfoList(self):
		"""Uses chDetailsWnd.InfoList directly so all 70+ bonus values & PerBonusMap work 100% identically to PC."""
		if not self.chDetailsWnd:
			try:
				self.chDetailsWnd = uiCharacterDetails.CharacterDetailsUI(self)
				self.chDetailsWnd.Hide()
			except:
				return []
		if self.chDetailsWnd and not getattr(self.chDetailsWnd, "InfoList", None):
			try:
				self.chDetailsWnd._CharacterDetailsUI__Initialize()
			except:
				pass
		rawList = getattr(self.chDetailsWnd, "InfoList", [])
		return [row for row in rawList if len(row) >= 3 and row[2] != -2]

	def __InitMobileCharDrawer(self):
		if getattr(self, "mobileCharOverlay", None):
			return
		from _weakref import proxy
		constInfo._g_wndCharacter = proxy(self)

		self.mobileCharProgress = 0.0
		self.mobileCharTarget = 0.0
		self.mobileCharAnimStart = 0.0
		self.mobileCharStartVal = 0.0
		self.mobileCharClosing = False
		self.mobileDetailsScroll = None		# finger scrolling of the lists (uimobilescroll.py), made on first use
		self.mobileDetailsDragging = False	# the finger holds the scroll bar at the edge
		self.mobileQuestScroll = None
		self.mobileQuestDragging = False
		self.mobileSelectedSkillSlot = -1
		self.mobileSelectedEmoteSlot = -1
		self.mobileSkillOrbCenter = (0, 0)
		self.mobileEmoteOrbCenter = (0, 0)
		self.mobileQuestCatOpen = {k: (k == quest.QUEST_TYPE_MAIN) for k in QUEST_LABEL_NAME_DICT.keys()} if app.ENABLE_QUEST_RENEWAL else {}

		# Stat Upgrade Confirmation & Multi-Point Modal State
		self.mobileStatConfirmActive = False
		self.mobileStatConfirmKey = ""
		self.mobileStatConfirmName = ""
		self.mobileStatConfirmIsSungma = False
		self.mobileStatConfirmAmount = 1
		self.mobileStatConfirmMax = 1

		if not self.chDetailsWnd:
			try:
				self.chDetailsWnd = uiCharacterDetails.CharacterDetailsUI(self)
				self.chDetailsWnd.Hide()
			except:
				pass

		if getattr(self, "MainBoard", None):
			self.MainBoard.SetPosition(-5000, -5000)
			self.MainBoard.Hide()
		self.SetSize(0, 0)
		self.SetPosition(-5000, -5000)

		ov = self.MobileCharDrawerOverlay(self)
		ov.SetPosition(0, 0)
		ov.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
		ov.Hide()
		self.mobileCharOverlay = ov

		# hero stage: live 3D model of the character beside the drawer (uiMobileCharStage.py)
		self.mobileHeroStage = None
		try:
			import uiMobileCharStage
			self.mobileHeroStage = uiMobileCharStage.HeroStage(ov)
		except Exception, e:
			dbg.TraceError("uiMobileCharStage: %s" % str(e))

		# Left Sidebar Portrait Image
		self.mobileFaceImg = ui.ExpandedImageBox()
		self.mobileFaceImg.SetParent(ov)
		self.mobileFaceImg.AddFlag("ltr")
		self.mobileFaceImg.AddFlag("not_pick")
		self.mobileFaceImg.Show()

		self.mobileNameText = self.__MakeMobileCharText(ov, "", 0xFFFFFFFF, True)
		self.mobileGuildText = self.__MakeMobileCharText(ov, "", 0xFFD6A34A, True)
		self.mobileLvlBadgeText = self.__MakeMobileCharText(ov, "Lv. 1", 0xFFFFE082, True)
		self.mobileCloseBtnText = self.__MakeMobileCharText(ov, "≈€·«ﬁ X", 0xFFFF7A7A, True)

		self.mobileTabTexts = []
		for tab in self.MOBILE_CHAR_TABS:
			self.mobileTabTexts.append(self.__MakeMobileCharText(ov, tab["name"], 0xFFB5B2AC, True))

		self.mobileMainHeaderTitle = self.__MakeMobileCharText(ov, "„⁄·Ê„«  «·‘Œ’Ì…", 0xFFFFFFFF, True)

		# --- 1. STATUS PAGE LABELS ---
		self.mStatExpTitle = self.__MakeMobileCharText(ov, "«·Œ»—… (EXP)", 0xFFD6A34A, True)
		self.mStatExpValText = self.__MakeMobileCharText(ov, "0 / 0 (0%)", 0xFFFFFFFF, True)
		self.mStatSubTabBase = self.__MakeMobileCharText(ov, "«·„” ÊÏ «·√”«”Ì", 0xFFFFFFFF, True)
		self.mStatSubTabSungma = self.__MakeMobileCharText(ov, "„” ÊÏ «·»ÿ·", 0xFFB5B2AC, True)
		self.mStatPointsRemaining = self.__MakeMobileCharText(ov, "«·‰ﬁ«ÿ «·„ «Õ…: 0", 0xFFFFE082, True)

		self.mPrimaryNames = [
			self.__MakeMobileCharText(ov, "«·ÕÌÊÌ…", 0xFFE6DFD3, True),
			self.__MakeMobileCharText(ov, "«·–ﬂ«¡", 0xFFE6DFD3, True),
			self.__MakeMobileCharText(ov, "«·ﬁÊ…", 0xFFE6DFD3, True),
			self.__MakeMobileCharText(ov, "«·„‰«Ê—…", 0xFFE6DFD3, True),
		]
		self.mPrimaryVals = [self.__MakeMobileCharText(ov, "0", 0xFFFFE082, True) for _ in xrange(4)]
		self.mPrimaryPlusTxt = [self.__MakeMobileCharText(ov, "+", 0xFF43D164, True) for _ in xrange(4)]
		self.mPrimaryMinusTxt = [self.__MakeMobileCharText(ov, "-", 0xFFFF6B6B, True) for _ in xrange(4)]

		self.mCombatNames = [
			self.__MakeMobileCharText(ov, "‰ﬁ«ÿ «·ÕÌ«… (HP)", 0xFFFF8A80, True),
			self.__MakeMobileCharText(ov, "‰ﬁ«ÿ «·√”·Ê» (SP)", 0xFF80D8FF, True),
			self.__MakeMobileCharText(ov, "ﬁÊ… «·ÂÃÊ„", 0xFFE6DFD3, True),
			self.__MakeMobileCharText(ov, "ﬁÊ… «·œ›«⁄", 0xFFE6DFD3, True),
		]
		self.mCombatVals = [self.__MakeMobileCharText(ov, "0", 0xFFFFFFFF, True) for _ in xrange(4)]

		self.mSecNames = [
			self.__MakeMobileCharText(ov, "”—⁄… «· Õ—ﬂ", 0xFFB5B2AC, True),
			self.__MakeMobileCharText(ov, "”—⁄… «·ÂÃÊ„", 0xFFB5B2AC, True),
			self.__MakeMobileCharText(ov, "”—⁄… «·”Õ—", 0xFFB5B2AC, True),
			self.__MakeMobileCharText(ov, "ÂÃÊ„ ”Õ—Ì", 0xFFB5B2AC, True),
			self.__MakeMobileCharText(ov, "œ›«⁄ ”Õ—Ì", 0xFFB5B2AC, True),
			self.__MakeMobileCharText(ov, "«·„—«Ê€…", 0xFFB5B2AC, True),
		]
		self.mSecVals = [self.__MakeMobileCharText(ov, "0", 0xFFE6DFD3, True) for _ in xrange(6)]

		# --- 2. MOBILE SKILL PAGE + INLINE TOOLTIP DESCRIPTION LINES ---
		self.mSkillGrp1Text = self.__MakeMobileCharText(ov, "«· Œ’’ 1", 0xFFFFFFFF, True)
		self.mSkillGrp2Text = self.__MakeMobileCharText(ov, "«· Œ’’ 2", 0xFFB5B2AC, True)
		self.mSkillActivePtsText = self.__MakeMobileCharText(ov, "‰ﬁ«ÿ «·„Â«—…: 0", 0xFFFFE082, True)
		self.mSkillSupportHdrText = self.__MakeMobileCharText(ov, "«·„Â«—«  «·„”«‰œ… Ê«·ﬁÌ«œ…", 0xFFD6A34A, True)
		self.mSkillSupportPtsText = self.__MakeMobileCharText(ov, "", 0xFFFFE082, True)

		self.MOBILE_SKILL_DESC_LINES = 6
		self.mSkillDescLines = [self.__MakeMobileCharText(ov, "", 0xFFE6DFD3, True) for _ in xrange(self.MOBILE_SKILL_DESC_LINES)]

		self.mobileSkillSlotWnd = ui.SlotWindow()
		self.mobileSkillSlotWnd.SetParent(ov)
		self.mobileSkillSlotWnd.AddFlag("ltr")
		self.mobileSkillSlotWnd.SetSlotStyle(wndMgr.SLOT_STYLE_NONE)
		self.mobileSkillSlotWnd.SetSelectItemSlotEvent(ui.__mem_func__(self.__OnMobileTapSkillSlot))
		self.mobileSkillSlotWnd.SetUnselectItemSlotEvent(ui.__mem_func__(self.__OnMobileTapSkillSlot))
		self.mobileSkillSlotWnd.SetUseSlotEvent(ui.__mem_func__(self.__OnMobileTapSkillSlot))
		self.mobileSkillSlotWnd.Hide()

		# --- 3. MOBILE EMOTICON PAGE ---
		self.mEmoteSoloHdrText = self.__MakeMobileCharText(ov, "«·„‘«⁄— «·›—œÌ… («÷€ÿ ⁄·Ï √ÌﬁÊ‰… «·Õ—ﬂ… · ⁄ÌÌ‰Â« »«·Œ«‰… «·”—Ì⁄…)", 0xFFD6A34A, True)
		self.mEmoteDualHdrText = self.__MakeMobileCharText(ov, "«·„‘«⁄— «·À‰«∆Ì… („⁄ ·«⁄» ¬Œ—)", 0xFFD6A34A, True)
		self.mEmoteSelNameText = self.__MakeMobileCharText(ov, "«Œ — Õ—ﬂ…  ⁄»Ì—Ì…", 0xFFFFE082, True)

		self.mobileEmoteSlotWnd = ui.SlotWindow()
		self.mobileEmoteSlotWnd.SetParent(ov)
		self.mobileEmoteSlotWnd.AddFlag("ltr")
		self.mobileEmoteSlotWnd.SetSlotStyle(wndMgr.SLOT_STYLE_NONE)
		self.mobileEmoteSlotWnd.SetSelectItemSlotEvent(ui.__mem_func__(self.__OnMobileTapEmoteSlot))
		self.mobileEmoteSlotWnd.SetUnselectItemSlotEvent(ui.__mem_func__(self.__OnMobileTapEmoteSlot))
		self.mobileEmoteSlotWnd.SetUseSlotEvent(ui.__mem_func__(self.__OnMobileTapEmoteSlot))
		self.mobileEmoteSlotWnd.Hide()

		# --- DEDICATED OPAQUE STAT UPGRADE MODAL WINDOW (Renders ABOVE all background TextLines!) ---
		class _StatModalCanvas(ui.Window):
			def __init__(self, owner):
				ui.Window.__init__(self)
				self.owner = proxy(owner)
				self.AddFlag("ltr")
			def OnMouseLeftButtonDown(self):
				return True
			def OnMouseLeftButtonUp(self):
				if self.owner:
					return self.owner._OnTapMobileStatModal()
				return True
			def OnRender(self):
				if self.owner:
					self.owner._RenderMobileStatModalCanvas()

		self.mobileStatModalWnd = _StatModalCanvas(self)
		self.mobileStatModalWnd.SetParent(ov)
		self.mobileStatModalWnd.Hide()

		self.mStatModalTitle = self.__MakeMobileCharText(self.mobileStatModalWnd, "", 0xFFFFE082, True)
		self.mStatModalSub = self.__MakeMobileCharText(self.mobileStatModalWnd, "", 0xFFE6DFD3, True)
		self.mStatModalCount = self.__MakeMobileCharText(self.mobileStatModalWnd, "1", 0xFFFFFFFF, True)
		self.mStatModalMinus1 = self.__MakeMobileCharText(self.mobileStatModalWnd, "-1", 0xFFFF8A80, True)
		self.mStatModalPlus1 = self.__MakeMobileCharText(self.mobileStatModalWnd, "+1", 0xFF43D164, True)
		self.mStatModalPlus5 = self.__MakeMobileCharText(self.mobileStatModalWnd, "+5", 0xFF80D8FF, True)
		self.mStatModalMax = self.__MakeMobileCharText(self.mobileStatModalWnd, "«·ﬂ·", 0xFFFFD700, True)
		self.mStatModalConfirm = self.__MakeMobileCharText(self.mobileStatModalWnd, " √ﬂÌœ «· ÿÊÌ—", 0xFFFFFFFF, True)
		self.mStatModalCancel = self.__MakeMobileCharText(self.mobileStatModalWnd, "≈·€«¡", 0xFFFF8A80, True)

		# --- DEDICATED TOP-MOST SKILL / EMOTE ACTION POPUP WINDOW (Blocks clicks from hitting skills behind it!) ---
		class _SkillActionPopup(ui.Window):
			def __init__(self, owner):
				ui.Window.__init__(self)
				self.owner = proxy(owner)
				self.AddFlag("ltr")
			def OnMouseLeftButtonDown(self):
				return True
			def OnMouseLeftButtonUp(self):
				if self.owner:
					return self.owner._OnTapMobileSkillActionPopup()
				return True
			def OnRender(self):
				if self.owner:
					self.owner._RenderMobileSkillActionPopupCanvas()

		self.mobileActionPopupWnd = _SkillActionPopup(self)
		self.mobileActionPopupWnd.SetParent(ov)
		self.mobileActionPopupWnd.Hide()
		self.mobileActionShowUpgrade = False
		self.mobileActionShowQuickSlot = False
		self.mActionUpgradeTxt = self.__MakeMobileCharText(self.mobileActionPopupWnd, " ÿÊÌ—", 0xFF43D164, True)
		self.mActionQuickSlotTxt = self.__MakeMobileCharText(self.mobileActionPopupWnd, "··Œ«‰…", 0xFFFFE082, True)

		# --- 4. MOBILE QUEST PAGE ---
		self.MOBILE_QUEST_ROW_COUNT = 26		# rows of the tallest screen plus the cut rows at both ends
		self.mQuestRowTitleTexts = [self.__MakeMobileCharText(ov, "", 0xFFE6DFD3, True) for _ in xrange(self.MOBILE_QUEST_ROW_COUNT)]
		self.mQuestRowSubTexts = [self.__MakeMobileCharText(ov, "", 0xFFFFE082, True) for _ in xrange(self.MOBILE_QUEST_ROW_COUNT)]
		self.mQuestRowArrows = []
		self.mQuestRowBadges = []
		for _ in xrange(self.MOBILE_QUEST_ROW_COUNT):
			arrImg = ui.ImageBox()
			arrImg.SetParent(ov)
			arrImg.AddFlag("ltr")
			arrImg.AddFlag("not_pick")
			arrImg.Hide()
			self.mQuestRowArrows.append(arrImg)

			bdgImg = ui.ImageBox()
			bdgImg.SetParent(ov)
			bdgImg.AddFlag("ltr")
			bdgImg.AddFlag("not_pick")
			bdgImg.Hide()
			self.mQuestRowBadges.append(bdgImg)

		# --- 5. MOBILE DETAILS PAGE ---
		self.MOBILE_DETAILS_MAX_ROWS = 28
		self.mDetailsRowNames = [self.__MakeMobileCharText(ov, "", 0xFFE6DFD3, True) for _ in xrange(self.MOBILE_DETAILS_MAX_ROWS)]
		self.mDetailsRowVals = [self.__MakeMobileCharText(ov, "", 0xFFFFE082, True) for _ in xrange(self.MOBILE_DETAILS_MAX_ROWS)]

		self.__SyncMobileCharTabVisibility()

	def __SetStatModalWidgetsVisible(self, vis):
		if getattr(self, "mobileStatModalWnd", None):
			if vis:
				self.mobileStatModalWnd.Show()
				self.mobileStatModalWnd.SetTop()
			else:
				self.mobileStatModalWnd.Hide()

	def __SetModalChildTextPos(self, textLine, parentWnd, targetGlobalX, targetGlobalY):
		if not textLine or not parentWnd:
			return
		px, py = parentWnd.GetGlobalPosition()
		lx = int(targetGlobalX - px)
		ly = int(targetGlobalY - py)
		textLine.SetPosition(lx, ly)
		gx, gy = textLine.GetGlobalPosition()
		if abs(gx - int(targetGlobalX)) > 2:
			textLine.SetPosition(lx + (int(targetGlobalX) - gx), ly)

	def __HideMobileActionSpheres(self):
		if getattr(self, "mobileActionPopupWnd", None):
			self.mobileActionPopupWnd.Hide()

	def __GetMobileCharMetrics(self, currentX):
		sw = wndMgr.GetScreenWidth()
		sh = wndMgr.GetScreenHeight()
		drawerW = max(480, int(sw * self.MOBILE_CHAR_DRAWER_WIDTH_RATIO))
		sidebarW = max(135, int(drawerW * self.MOBILE_CHAR_SIDEBAR_RATIO))
		mainX = int(currentX + sidebarW)
		mainW = drawerW - sidebarW
		return {
			"sw": sw,
			"sh": sh,
			"drawerX": int(currentX),
			"drawerW": drawerW,
			"sidebarW": sidebarW,
			"mainX": mainX,
			"mainW": mainW,
			"topBarH": 44,
		}

	def __RebuildMobileSkillSlots(self, contentW):
		if not getattr(self, "mobileSkillSlotWnd", None):
			return
		swnd = self.mobileSkillSlotWnd
		swnd.SetSize(contentW, 290)
		isHorseSel = (self.curSelectedSkillGroup == self.PAGE_HORSE)
		actCount = self.ACTIVE_PAGE_SLOT_COUNT
		colStep = max(48, (contentW - 24) / 5)

		for i in xrange(actCount):
			col = i % 5
			row = i / 5
			sx = 16 + col * colStep
			sy = 6 + row * 44
			swnd.AppendSlot(i, sx, sy, 32, 32)
			swnd.ClearSlot(i)
			srcSlot = (i + 1 + actCount) if isHorseSel else (i + 1)
			skillIndex = player.GetSkillIndex(srcSlot)
			if skillIndex != 0:
				skillGrade = player.GetSkillGrade(srcSlot)
				skillLevel = player.GetSkillLevel(srcSlot)
				if player.SKILL_INDEX_RIDING == skillIndex:
					if skillGrade == 1: skillLevel += 19
					elif skillGrade == 2: skillLevel += 29
					elif skillGrade == 3: skillLevel = 40
					swnd.SetSkillSlotNew(i, skillIndex, max(skillLevel - 1, 0), skillLevel)
					swnd.SetSlotCount(i, skillLevel)
				else:
					dispGrade = min(skill.SKILL_GRADE_COUNT - 1, skillGrade)
					swnd.SetSkillSlotNew(i, skillIndex, dispGrade, skillLevel)
					swnd.SetSlotCountNew(i, skillGrade, skillLevel)
				swnd.SetCoverButton(i)

		supColStep = max(42, (contentW - 24) / 6)
		for i in xrange(self.SUPPORT_PAGE_SLOT_COUNT):
			slotId = 100 + i
			col = i % 6
			row = i / 6
			sx = 14 + col * supColStep
			sy = 132 + row * 40
			swnd.AppendSlot(slotId, sx, sy, 32, 32)
			swnd.ClearSlot(slotId)
			srcSlot = 101 + i
			skillIndex = player.GetSkillIndex(srcSlot)
			if skillIndex != 0 and (not SHOW_LIMIT_SUPPORT_SKILL_LIST or skillIndex in SHOW_LIMIT_SUPPORT_SKILL_LIST):
				skillGrade = player.GetSkillGrade(srcSlot)
				skillLevel = player.GetSkillLevel(srcSlot)
				swnd.SetSkillSlot(slotId, skillIndex, skillLevel)
				swnd.SetSlotCountNew(slotId, skillGrade, skillLevel)
				swnd.SetCoverButton(slotId)

		swnd.RefreshSlot()
		self.__RefreshMobileSelectedSkillInfo()

	def __OnMobileTapSkillSlot(self, slotNumber):
		if self.mobileSelectedSkillSlot == slotNumber:
			self.mobileSelectedSkillSlot = -1
			self.__HideMobileActionSpheres()
		else:
			self.mobileSelectedSkillSlot = slotNumber
		self.__RefreshMobileSelectedSkillInfo()

	def __GetMobileSourceSkillSlot(self, slotNumber):
		if slotNumber >= 100:
			return 101 + (slotNumber - 100)
		isHorseSel = (self.curSelectedSkillGroup == self.PAGE_HORSE)
		return (slotNumber + 1 + self.ACTIVE_PAGE_SLOT_COUNT) if isHorseSel else (slotNumber + 1)

	def __CanMobileUpgradeSelectedSkill(self):
		slotNum = getattr(self, "mobileSelectedSkillSlot", -1)
		if slotNum < 0:
			return False
		srcSlot = self.__GetMobileSourceSkillSlot(slotNum)
		skillIndex = player.GetSkillIndex(srcSlot)
		if skillIndex == 0:
			return False
		skillGrade = player.GetSkillGrade(srcSlot)
		skillLevel = player.GetSkillLevel(srcSlot)
		if skillGrade != 0:
			return False
		if slotNum >= 100:
			if HIDE_SUPPORT_SKILL_POINT:
				return False
			statPt = player.GetStatus(player.SKILL_SUPPORT)
			return statPt > 0 and self.CanShowPlusButton(skillIndex, skillLevel, statPt)
		if self.curSelectedSkillGroup == self.PAGE_HORSE:
			statPt = player.GetStatus(player.SKILL_HORSE)
			return statPt > 0 and player.GetStatus(player.LEVEL) >= skill.GetSkillLevelLimit(skillIndex) and skillLevel < 20
		statPt = player.GetStatus(player.SKILL_ACTIVE)
		return statPt > 0 and self.CanShowPlusButton(skillIndex, skillLevel, statPt)

	def __ExtractSkillTooltipLines(self, srcSlot, skillIndex, skillGrade, skillLevel):
		"""Extracts the exact attack/status/effect description lines from toolTipSkill without showing the floating PC popup."""
		lines = []
		if self.toolTipSkill:
			try:
				dispGrade = min(skill.SKILL_GRADE_COUNT - 1, skillGrade)
				self.toolTipSkill.SetSkillNew(srcSlot, skillIndex, dispGrade if skillGrade < skill.SKILL_GRADE_COUNT else skillGrade, skillLevel)
				self.toolTipSkill.HideToolTip()
				for ch in getattr(self.toolTipSkill, "childrenList", []):
					if hasattr(ch, "GetText"):
						txt = ch.GetText()
						if txt and txt.strip():
							lines.append((txt.strip(), 0xFFE6DFD3))
			except:
				pass
		if not lines:
			sName = skill.GetSkillName(skillIndex, min(skill.SKILL_GRADE_COUNT - 1, skillGrade))
			lines.append((sName, 0xFFFFE082))
			desc = skill.GetSkillDescription(skillIndex)
			if desc:
				lines.append((desc, 0xFFCEC6B5))
		return lines

	def __RefreshMobileSelectedSkillInfo(self):
		if not getattr(self, "mSkillDescLines", None):
			return
		slotNum = getattr(self, "mobileSelectedSkillSlot", -1)
		if slotNum < 0:
			self.mSkillDescLines[0].SetPackedFontColor(0xFFD6A34A)
			self.mSkillDescLines[0].SetText("")
			for i in xrange(1, self.MOBILE_SKILL_DESC_LINES):
				self.mSkillDescLines[i].SetText("")
			return

		srcSlot = self.__GetMobileSourceSkillSlot(slotNum)
		skillIndex = player.GetSkillIndex(srcSlot)
		if skillIndex == 0:
			self.mSkillDescLines[0].SetPackedFontColor(0xFFB5B2AC)
			self.mSkillDescLines[0].SetText("Œ«‰… „Â«—… ›«—€…")
			for i in xrange(1, self.MOBILE_SKILL_DESC_LINES):
				self.mSkillDescLines[i].SetText("")
			return

		skillGrade = player.GetSkillGrade(srcSlot)
		skillLevel = player.GetSkillLevel(srcSlot)
		extracted = self.__ExtractSkillTooltipLines(srcSlot, skillIndex, skillGrade, skillLevel)
		for i in xrange(self.MOBILE_SKILL_DESC_LINES):
			if i < len(extracted):
				self.mSkillDescLines[i].SetPackedFontColor(0xFFFFE082 if i == 0 else extracted[i][1])
				self.mSkillDescLines[i].SetText(extracted[i][0])
			else:
				self.mSkillDescLines[i].SetText("")

	def __RebuildMobileEmoteSlots(self, contentW):
		if not getattr(self, "mobileEmoteSlotWnd", None):
			return
		ewnd = self.mobileEmoteSlotWnd
		ewnd.SetSize(contentW, 290)
		colStep = max(42, (contentW - 24) / 6)

		soloIdx = 0
		dualIdx = 0
		for slotIdx in sorted(emotion.EMOTION_DICT.keys()):
			if slotIdx <= 50:
				col = soloIdx % 6
				row = soloIdx / 6
				sx = 14 + col * colStep
				sy = 10 + row * 44
				soloIdx += 1
			else:
				col = dualIdx % 6
				row = dualIdx / 6
				sx = 14 + col * colStep
				sy = 188 + row * 44
				dualIdx += 1
			ewnd.AppendSlot(slotIdx, sx, sy, 32, 32)
			ewnd.SetEmotionSlot(slotIdx, slotIdx)
			ewnd.SetCoverButton(slotIdx)

		ewnd.RefreshSlot()

	def __OnMobileTapEmoteSlot(self, slotIndex):
		if slotIndex not in emotion.EMOTION_DICT:
			return
		if self.mobileSelectedEmoteSlot == slotIndex:
			self.mobileSelectedEmoteSlot = -1
			self.__HideMobileActionSpheres()
		else:
			self.mobileSelectedEmoteSlot = slotIndex
			if getattr(self, "mEmoteSelNameText", None):
				self.mEmoteSelNameText.SetText(emotion.EMOTION_DICT[slotIndex]["name"])

	def __SyncMobileCharTabVisibility(self):
		if not getattr(self, "mobileCharOverlay", None):
			return
		st = self.state
		isStatus = (st == "STATUS")
		isSkill = (st == "SKILL")
		isEmote = (st == "EMOTICON")
		isQuest = (st == "QUEST")
		isDetails = (st == "DETAILS")

		if not isStatus:
			self.mobileStatConfirmActive = False
		self.__SetStatModalWidgetsVisible(isStatus and self.mobileStatConfirmActive)

		if not isSkill and not isEmote:
			self.__HideMobileActionSpheres()

		statusWidgets = [
			self.mStatExpTitle, self.mStatExpValText,
			self.mStatSubTabBase, self.mStatSubTabSungma, self.mStatPointsRemaining,
		] + self.mPrimaryNames + self.mPrimaryVals + self.mPrimaryPlusTxt + self.mPrimaryMinusTxt + self.mCombatNames + self.mCombatVals + self.mSecNames + self.mSecVals
		for w in statusWidgets:
			if w:
				if isStatus: w.Show()
				else: w.Hide()

		skillWidgets = [
			self.mSkillGrp1Text, self.mSkillGrp2Text, self.mSkillActivePtsText,
			self.mSkillSupportHdrText, self.mSkillSupportPtsText,
		] + self.mSkillDescLines
		for w in skillWidgets:
			if w:
				if isSkill: w.Show()
				else: w.Hide()

		if getattr(self, "mobileSkillSlotWnd", None):
			if isSkill:
				sw = wndMgr.GetScreenWidth()
				drawerW = max(480, int(sw * self.MOBILE_CHAR_DRAWER_WIDTH_RATIO))
				sidebarW = max(135, int(drawerW * self.MOBILE_CHAR_SIDEBAR_RATIO))
				self.__RebuildMobileSkillSlots(drawerW - sidebarW - 28)
				self.mobileSkillSlotWnd.Show()
				self.mobileSkillSlotWnd.SetTop()
			else:
				self.mobileSkillSlotWnd.Hide()

		for w in (self.mEmoteSoloHdrText, self.mEmoteDualHdrText, self.mEmoteSelNameText):
			if w:
				if isEmote: w.Show()
				else: w.Hide()

		if getattr(self, "mobileEmoteSlotWnd", None):
			if isEmote:
				sw = wndMgr.GetScreenWidth()
				drawerW = max(480, int(sw * self.MOBILE_CHAR_DRAWER_WIDTH_RATIO))
				sidebarW = max(135, int(drawerW * self.MOBILE_CHAR_SIDEBAR_RATIO))
				self.__RebuildMobileEmoteSlots(drawerW - sidebarW - 28)
				self.mobileEmoteSlotWnd.Show()
				self.mobileEmoteSlotWnd.SetTop()
			else:
				self.mobileEmoteSlotWnd.Hide()

		for i in xrange(self.MOBILE_QUEST_ROW_COUNT):
			if isQuest:
				self.mQuestRowTitleTexts[i].Show()
				self.mQuestRowSubTexts[i].Show()
			else:
				self.mQuestRowTitleTexts[i].Hide()
				self.mQuestRowSubTexts[i].Hide()
				self.mQuestRowArrows[i].Hide()
				self.mQuestRowBadges[i].Hide()

		for i in xrange(self.MOBILE_DETAILS_MAX_ROWS):
			if isDetails:
				self.mDetailsRowNames[i].Show()
				self.mDetailsRowVals[i].Show()
			else:
				self.mDetailsRowNames[i].Hide()
				self.mDetailsRowVals[i].Hide()

		headerTitles = {
			"STATUS": "Õ«·… «·‘Œ’Ì… Ê«·Œ’«∆’",
			"SKILL": "«·„Â«—«  «·ﬁ «·Ì… Ê«·„”«‰œ…",
			"EMOTICON": "«·„‘«⁄— Ê«·Õ—ﬂ«  «· ⁄»Ì—Ì…",
			"QUEST": "”Ã· «·„Â«„ «·‰‘ÿ…",
			"DETAILS": " ›«’Ì· «·⁄·«Ê«  Ê«·„ﬁ«Ê„« ",
		}
		if getattr(self, "mobileMainHeaderTitle", None):
			self.mobileMainHeaderTitle.SetText(headerTitles.get(st, "«·‘Œ’Ì…"))

	def __MobileListScroll(self, kind):
		# the scroll state of the quest / details list
		attr = "mobileQuestScroll" if kind == "QUEST" else "mobileDetailsScroll"
		scroll = getattr(self, attr, None)
		if scroll is None:
			import uiMobileScroll
			scroll = uiMobileScroll.TouchScroll()
			setattr(self, attr, scroll)
		return scroll

	def __MobileListView(self, kind, sh):
		# (top, bottom, row step) of the list area on screen
		if kind == "QUEST":
			return (54, sh - 18, 36)
		return (52, sh - 14, 34)

	def __UpdateMobileListScroll(self, sh):
		# every frame while the quest / details tab is shown
		scroll = self.__MobileListScroll(self.state)
		try:
			import mobileInput
			touchDown = bool(mobileInput.IsUiTouchDown())
		except:
			touchDown = False
		(mx, my) = wndMgr.GetMousePosition()
		if getattr(self, "mobileDetailsDragging", False) or getattr(self, "mobileQuestDragging", False):
			if touchDown:
				scroll.SetFraction(float(my - 56) / float(max(1, sh - 20 - 56)))
			else:
				self.mobileDetailsDragging = False
				self.mobileQuestDragging = False
		scroll.Update(my, touchDown)

	def _OnWheelMobileCharDrawer(self, nLen):
		if self.state in ("DETAILS", "QUEST"):
			self.__MobileListScroll(self.state).Wheel(72 if nLen < 0 else -72)
			return True
		return False

	def _OnDownMobileCharDrawer(self):
		mx, my = wndMgr.GetMousePosition()
		sw = wndMgr.GetScreenWidth()
		drawerW = max(480, int(sw * self.MOBILE_CHAR_DRAWER_WIDTH_RATIO))
		currentX = int(-drawerW * (1.0 - getattr(self, "mobileCharProgress", 1.0)))
		m = self.__GetMobileCharMetrics(currentX)

		if self.state in ("DETAILS", "QUEST"):
			scroll = self.__MobileListScroll(self.state)
			(viewTop, viewBottom, rowStep) = self.__MobileListView(self.state, m["sh"])
			right = m["drawerX"] + m["drawerW"]
			if (right - 32) <= mx <= right and 52 <= my <= (m["sh"] - 16):
				# the scroll bar at the edge: jump to the touched place, then follow the finger
				scroll.Cancel()
				scroll.SetFraction(float(my - 56) / float(max(1, m["sh"] - 20 - 56)))
				self.mobileDetailsDragging = (self.state == "DETAILS")
				self.mobileQuestDragging = (self.state == "QUEST")
				return True
			if m["mainX"] <= mx < (right - 32) and viewTop <= my <= viewBottom:
				# anywhere on the list: the list follows the finger
				scroll.Down(my)
		self.mobileDetailsDragging = False
		self.mobileQuestDragging = False
		return True

	def __OpenMobileStatUpgradeModal(self, statKey, statName, isSungma, maxPts):
		self.mobileStatConfirmActive = True
		self.mobileStatConfirmKey = statKey
		self.mobileStatConfirmName = statName
		self.mobileStatConfirmIsSungma = bool(isSungma)
		self.mobileStatConfirmMax = max(1, int(maxPts))
		self.mobileStatConfirmAmount = 1
		self.__SetStatModalWidgetsVisible(True)

	def __ExecuteMobileConfirmedStatUpgrade(self):
		if not self.mobileStatConfirmActive:
			return
		key = self.mobileStatConfirmKey
		amt = max(1, min(self.mobileStatConfirmMax, self.mobileStatConfirmAmount))
		isSungma = self.mobileStatConfirmIsSungma
		self.mobileStatConfirmActive = False
		self.__SetStatModalWidgetsVisible(False)

		cmd = self.statusConquerorPlusCommandDict.get(key) if isSungma else self.statusPlusCommandDict.get(key)
		if cmd:
			for _ in xrange(amt):
				net.SendChatPacket(cmd)

	def _OnTapMobileStatModal(self):
		if not getattr(self, "mobileStatConfirmActive", False):
			return False
		mx, my = wndMgr.GetMousePosition()
		paneX, paneY = self.mobileStatModalWnd.GetGlobalPosition()
		paneW = self.mobileStatModalWnd.GetWidth()
		paneH = self.mobileStatModalWnd.GetHeight()

		modW = min(320, paneW - 24)
		modH = 168
		modX = paneX + (paneW - modW) / 2
		modY = paneY + (paneH - modH) / 2

		# Tapped outside the centered modal card -> Cancel
		if not (modX <= mx <= modX + modW and modY <= my <= modY + modH):
			self.mobileStatConfirmActive = False
			self.__SetStatModalWidgetsVisible(False)
			return True

		# Stepper buttons row: [-1] [Count] [+1] [+5] [MAX]
		stepY = modY + 74
		if stepY <= my <= stepY + 34:
			if (modX + 16) <= mx <= (modX + 62):
				self.mobileStatConfirmAmount = max(1, self.mobileStatConfirmAmount - 1)
				return True
			if (modX + 140) <= mx <= (modX + 186):
				self.mobileStatConfirmAmount = min(self.mobileStatConfirmMax, self.mobileStatConfirmAmount + 1)
				return True
			if (modX + 192) <= mx <= (modX + 240):
				self.mobileStatConfirmAmount = min(self.mobileStatConfirmMax, self.mobileStatConfirmAmount + 5)
				return True
			if (modX + 246) <= mx <= (modX + modW - 14):
				self.mobileStatConfirmAmount = self.mobileStatConfirmMax
				return True

		# Confirm & Cancel buttons row
		actY = modY + 122
		halfBtnW = (modW - 36) / 2
		if actY <= my <= actY + 36:
			if (modX + 12) <= mx <= (modX + 12 + halfBtnW):
				self.__ExecuteMobileConfirmedStatUpgrade()
				return True
			if (modX + 24 + halfBtnW) <= mx <= (modX + modW - 12):
				self.mobileStatConfirmActive = False
				self.__SetStatModalWidgetsVisible(False)
				return True
		return True

	def _RenderMobileStatModalCanvas(self):
		grp = _GetMobileGrp()		# grp with the colours of the chosen colour preset
		if not getattr(self, "mobileStatConfirmActive", False):
			return
		paneX, paneY = self.mobileStatModalWnd.GetGlobalPosition()
		paneW = self.mobileStatModalWnd.GetWidth()
		paneH = self.mobileStatModalWnd.GetHeight()

		# Full-pane dark dim layer rendered ABOVE all underlying status textlines
		grp.SetColor(0xE8080706)
		grp.RenderBar(paneX, paneY, paneW, paneH)

		mw = min(320, paneW - 24)
		mh = 168
		gx = paneX + (paneW - mw) / 2
		gy = paneY + (paneH - mh) / 2

		# 100% Solid Opaque Royal Obsidian Card with Double Gold Bevel
		grp.SetColor(0xFF14110E)
		grp.RenderBar(gx, gy, mw, mh)
		grp.SetColor(0xFF241E17)
		grp.RenderBar(gx + 2, gy + 2, mw - 4, 34)
		grp.SetColor(0xFFD6A34A)
		grp.RenderBox(gx, gy, mw, mh)
		grp.SetColor(0xFF574B38)
		grp.RenderBox(gx + 2, gy + 2, mw - 4, mh - 4)
		grp.RenderBar(gx + 2, gy + 36, mw - 4, 1)

		self.mStatModalTitle.SetText(" √ﬂÌœ  ÿÊÌ—: %s" % self.mobileStatConfirmName)
		self.__SetModalChildTextPos(self.mStatModalTitle, self.mobileStatModalWnd, gx + mw / 2, gy + 19)
		self.mStatModalSub.SetText("«·‰ﬁ«ÿ «·„ «Õ…: %d ó «Œ — «·ﬂ„Ì…:" % self.mobileStatConfirmMax)
		self.__SetModalChildTextPos(self.mStatModalSub, self.mobileStatModalWnd, gx + mw / 2, gy + 54)

		stepY = gy + 74
		# [-1] Button
		grp.SetColor(0xFF3E1919)
		grp.RenderBar(gx + 16, stepY, 46, 32)
		grp.SetColor(0xFFC84646)
		grp.RenderBox(gx + 16, stepY, 46, 32)
		self.__SetModalChildTextPos(self.mStatModalMinus1, self.mobileStatModalWnd, gx + 39, stepY + 16)

		# Selected Amount Display Box
		grp.SetColor(0xFF080706)
		grp.RenderBar(gx + 68, stepY, 66, 32)
		grp.SetColor(0xFFFFD700)
		grp.RenderBox(gx + 68, stepY, 66, 32)
		self.mStatModalCount.SetText("+%d" % self.mobileStatConfirmAmount)
		self.__SetModalChildTextPos(self.mStatModalCount, self.mobileStatModalWnd, gx + 101, stepY + 16)

		# [+1] Button
		grp.SetColor(0xFF193E23)
		grp.RenderBar(gx + 140, stepY, 46, 32)
		grp.SetColor(0xFF43D164)
		grp.RenderBox(gx + 140, stepY, 46, 32)
		self.__SetModalChildTextPos(self.mStatModalPlus1, self.mobileStatModalWnd, gx + 163, stepY + 16)

		# [+5] Button
		grp.SetColor(0xFF192E42)
		grp.RenderBar(gx + 192, stepY, 48, 32)
		grp.SetColor(0xFF44ACCF)
		grp.RenderBox(gx + 192, stepY, 48, 32)
		self.__SetModalChildTextPos(self.mStatModalPlus5, self.mobileStatModalWnd, gx + 216, stepY + 16)

		# [MAX / «·ﬂ·] Button
		maxBtnW = mw - 246 - 14
		grp.SetColor(0xFF3B301B)
		grp.RenderBar(gx + 246, stepY, maxBtnW, 32)
		grp.SetColor(0xFFD6A34A)
		grp.RenderBox(gx + 246, stepY, maxBtnW, 32)
		self.__SetModalChildTextPos(self.mStatModalMax, self.mobileStatModalWnd, gx + 246 + maxBtnW / 2, stepY + 16)

		# Bottom Confirm & Cancel Buttons
		actY = gy + 122
		halfBtnW = (mw - 36) / 2
		grp.SetColor(0xFF1E5E2F)
		grp.RenderBar(gx + 12, actY, halfBtnW, 34)
		grp.SetColor(0xFF43D164)
		grp.RenderBox(gx + 12, actY, halfBtnW, 34)
		self.__SetModalChildTextPos(self.mStatModalConfirm, self.mobileStatModalWnd, gx + 12 + halfBtnW / 2, actY + 17)

		grp.SetColor(0xFF4A1E1E)
		grp.RenderBar(gx + 24 + halfBtnW, actY, halfBtnW, 34)
		grp.SetColor(0xFFE55353)
		grp.RenderBox(gx + 24 + halfBtnW, actY, halfBtnW, 34)
		self.__SetModalChildTextPos(self.mStatModalCancel, self.mobileStatModalWnd, gx + 24 + halfBtnW + halfBtnW / 2, actY + 17)

	def _OnTapMobileSkillActionPopup(self):
		mx, my = wndMgr.GetMousePosition()
		px, py = self.mobileActionPopupWnd.GetGlobalPosition()
		pw = self.mobileActionPopupWnd.GetWidth()
		ph = self.mobileActionPopupWnd.GetHeight()
		if not (px <= mx <= px + pw and py <= my <= py + ph):
			return False

		relX = mx - px
		hasUp = getattr(self, "mobileActionShowUpgrade", False)
		hasQs = getattr(self, "mobileActionShowQuickSlot", False)

		tappedUpgrade = False
		tappedQuickSlot = False
		if hasUp and hasQs:
			if relX < pw / 2:
				tappedUpgrade = True
			else:
				tappedQuickSlot = True
		elif hasUp:
			tappedUpgrade = True
		elif hasQs:
			tappedQuickSlot = True

		if self.state == "SKILL" and self.mobileSelectedSkillSlot >= 0:
			srcSlot = self.__GetMobileSourceSkillSlot(self.mobileSelectedSkillSlot)
			skillIndex = player.GetSkillIndex(srcSlot)
			if skillIndex != 0:
				if tappedUpgrade and self.__CanMobileUpgradeSelectedSkill():
					net.SendChatPacket("/skillup " + str(skillIndex))
					return True
				if tappedQuickSlot and skill.CanUseSkill(skillIndex):
					mouseModule.mouseController.AttachObject(self, player.SLOT_TYPE_SKILL, srcSlot, skillIndex, 0)
					self.__HideMobileActionSpheres()
					self.Close()
					return True
		elif self.state == "EMOTICON" and self.mobileSelectedEmoteSlot in emotion.EMOTION_DICT:
			if tappedQuickSlot:
				mouseModule.mouseController.AttachObject(self, player.SLOT_TYPE_EMOTION, self.mobileSelectedEmoteSlot, self.mobileSelectedEmoteSlot, 0)
				self.__HideMobileActionSpheres()
				self.Close()
				return True
		return True

	def __DrawVectorUpgradeIcon(self, cx, cy):
		"""Draws a crisp RPG Plus (+) & Upward Chevron emblem."""
		grp.SetColor(0xFF43D164)
		# Upward chevron peak
		grp.RenderLine(cx - 6, cy - 3, 6, -6)
		grp.RenderLine(cx, cy - 9, 6, 6)
		grp.RenderLine(cx - 6, cy - 2, 6, -6)
		grp.RenderLine(cx, cy - 8, 6, 6)
		# Bold '+' cross below peak
		grp.SetColor(0xFFFFFFFF)
		grp.RenderBar(cx - 5, cy + 2, 11, 3)
		grp.RenderBar(cx - 1, cy - 2, 3, 11)

	def __DrawVectorQuickSlotIcon(self, cx, cy):
		"""Draws a 2x2 QuickSlot Grid + Gold Shortcut Arrow emblem."""
		grp.SetColor(0xFFFFD700)
		grp.RenderBox(cx - 7, cy - 7, 6, 6)
		grp.RenderBox(cx + 1, cy - 7, 6, 6)
		grp.RenderBox(cx - 7, cy + 1, 6, 6)
		grp.SetColor(0xFF43D164)
		grp.RenderBar(cx + 1, cy + 1, 6, 6)

	def _RenderMobileSkillActionPopupCanvas(self):
		grp = _GetMobileGrp()		# grp with the colours of the chosen colour preset
		px, py = self.mobileActionPopupWnd.GetGlobalPosition()
		pw = self.mobileActionPopupWnd.GetWidth()
		ph = self.mobileActionPopupWnd.GetHeight()
		hasUp = getattr(self, "mobileActionShowUpgrade", False)
		hasQs = getattr(self, "mobileActionShowQuickSlot", False)

		# Outer Dark Obsidian Floating Pill with Double Gold Frame
		grp.SetColor(0xF80C0A08)
		grp.RenderBar(px, py, pw, ph)
		grp.SetColor(0xFFD6A34A)
		grp.RenderBox(px, py, pw, ph)
		grp.SetColor(0xFF4A3F2F)
		grp.RenderBox(px + 2, py + 2, pw - 4, ph - 4)

		btnW = 64
		btnH = 54
		curX = px + 6
		btnY = py + 5

		if hasUp:
			# Emerald-Gold Upgrade Badge Button
			grp.SetColor(0xFF142E1B)
			grp.RenderBar(curX, btnY, btnW, btnH)
			grp.SetColor(0xFF43D164)
			grp.RenderBox(curX, btnY, btnW, btnH)
			grp.SetColor(0xFF285935)
			grp.RenderBar(curX + 2, btnY + 2, btnW - 4, 24)
			self.__DrawVectorUpgradeIcon(curX + btnW / 2, btnY + 15)
			self.mActionUpgradeTxt.Show()
			self.__SetModalChildTextPos(self.mActionUpgradeTxt, self.mobileActionPopupWnd, curX + btnW / 2, btnY + 40)
			curX += btnW + 6
		else:
			self.mActionUpgradeTxt.Hide()

		if hasQs:
			# Royal-Gold QuickSlot Assignment Badge Button
			grp.SetColor(0xFF2E2514)
			grp.RenderBar(curX, btnY, btnW, btnH)
			grp.SetColor(0xFFFFD700)
			grp.RenderBox(curX, btnY, btnW, btnH)
			grp.SetColor(0xFF4A3B1C)
			grp.RenderBar(curX + 2, btnY + 2, btnW - 4, 24)
			self.__DrawVectorQuickSlotIcon(curX + btnW / 2, btnY + 15)
			self.mActionQuickSlotTxt.Show()
			self.__SetModalChildTextPos(self.mActionQuickSlotTxt, self.mobileActionPopupWnd, curX + btnW / 2, btnY + 40)
		else:
			self.mActionQuickSlotTxt.Hide()

	def __RenderFloatingActionSpheres(self, m, anchorX, anchorY, showUpgrade, showQuickSlot, showUse=False, useLabel=""):
		"""Positions the Top-Most Action Popup Window (Upgrade '+' & QuickSlot ONLY) above mobileSkillSlotWnd."""
		self.mobileActionShowUpgrade = bool(showUpgrade)
		self.mobileActionShowQuickSlot = bool(showQuickSlot)
		count = (1 if showUpgrade else 0) + (1 if showQuickSlot else 0)
		if count == 0:
			self.__HideMobileActionSpheres()
			return

		pw = count * 64 + (count - 1) * 6 + 12
		ph = 64
		startX = max(m["mainX"] + 8, min(m["drawerX"] + m["drawerW"] - pw - 8, anchorX - pw / 2))
		popY = anchorY - ph - 6
		if popY < 48:
			popY = anchorY + 38

		self.mobileActionPopupWnd.SetSize(pw, ph)
		self.mobileActionPopupWnd.SetPosition(startX, popY)
		self.mobileActionPopupWnd.Show()
		self.mobileActionPopupWnd.SetTop()

	def _OnTapMobileCharDrawer(self):
		wasBarDrag = getattr(self, "mobileDetailsDragging", False) or getattr(self, "mobileQuestDragging", False)
		self.mobileDetailsDragging = False
		self.mobileQuestDragging = False
		if self.state in ("DETAILS", "QUEST"):
			# the finger scrolled the list (or held the scroll bar): this release is not a tap
			if self.__MobileListScroll(self.state).Up() or wasBarDrag:
				return True
		mx, my = wndMgr.GetMousePosition()
		sw = wndMgr.GetScreenWidth()
		drawerW = max(480, int(sw * self.MOBILE_CHAR_DRAWER_WIDTH_RATIO))
		currentX = int(-drawerW * (1.0 - getattr(self, "mobileCharProgress", 1.0)))
		m = self.__GetMobileCharMetrics(currentX)

		if mx > m["drawerX"] + m["drawerW"]:
			self.Close()
			return True

		if m["drawerX"] <= mx < m["mainX"]:
			tabStartY = 132
			tabItemH = 42
			for i, tab in enumerate(self.MOBILE_CHAR_TABS):
				iy = tabStartY + i * tabItemH
				if iy <= my <= iy + 36:
					self.SetState(tab["key"])
					return True

			closeY = m["sh"] - 48
			if (m["drawerX"] + 12) <= mx <= (m["mainX"] - 12) and closeY <= my <= closeY + 34:
				self.Close()
				return True
			return True

		padX = m["mainX"] + 14
		contentW = m["mainW"] - 28

		if self.state == "STATUS":
			if getattr(self, "mobileStatConfirmActive", False):
				return self._OnTapMobileStatModal()

			if ENABLE_CONQUEROR_UI and 112 <= my <= 140:
				halfW = (contentW - 8) / 2
				if padX <= mx <= padX + halfW:
					self.SetSubState("BASE")
					return True
				elif (padX + halfW + 8) <= mx <= (padX + contentW):
					self.SetSubState("SUNGMA")
					return True

			leftColX = padX
			statStartY = 148
			statRowH = 42
			isSungma = (ENABLE_CONQUEROR_UI and getattr(self, "substate", "BASE") == "SUNGMA")
			plusKeys = ["SMH_STR", "SMH_HP", "SMH_MOVE", "SMH_INMUNE"] if isSungma else ["HTH", "INT", "STR", "DEX"]
			statNames = ["≈—«œ… ”Ê‰€ „«ÂÌ ﬁÊ…", "≈—«œ… ”Ê‰€ „«ÂÌ ÕÌÊÌ…", "≈—«œ… ”Ê‰€ „«ÂÌ „ﬁ«Ê„…", "≈—«œ… ”Ê‰€ „«ÂÌ –ﬂ«¡"] if isSungma else ["«·ÕÌÊÌ…", "«·–ﬂ«¡", "«·ﬁÊ…", "«·„‰«Ê—…"]
			minusKeys = ["HTH-", "INT-", "STR-", "DEX-"]
			availPts = player.GetStatus(player.CONQUEROR_POINT) if isSungma else player.GetStatus(player.STAT)
			minusPts = self.__GetStatMinusPoint() if not isSungma else 0

			for idx in xrange(4):
				ry = statStartY + idx * statRowH
				if ry <= my <= ry + 36:
					plusBtnX = leftColX + 6
					if availPts > 0 and plusBtnX <= mx <= plusBtnX + 28:
						self.__OpenMobileStatUpgradeModal(plusKeys[idx], statNames[idx], isSungma, availPts)
						return True
					minusBtnX = leftColX + 38
					if minusPts > 0 and minusBtnX <= mx <= minusBtnX + 28:
						self.__OnClickStatusMinusButton(minusKeys[idx])
						return True

		elif self.state == "SKILL":
			if 50 <= my <= 78:
				btnW = 110
				if padX <= mx <= padX + btnW:
					self.__SelectSkillGroup(0)
					self.__RebuildMobileSkillSlots(contentW)
					return True
				elif (padX + btnW + 8) <= mx <= (padX + btnW * 2 + 8):
					if self.__CanUseHorseSkill() or net.GetMainActorSkillGroup() == 0:
						self.__SelectSkillGroup(1)
						self.__RebuildMobileSkillSlots(contentW)
					return True
			# Tapping outside the popup dismisses the popup
			if self.mobileSelectedSkillSlot >= 0:
				self.mobileSelectedSkillSlot = -1
				self.__HideMobileActionSpheres()
				self.__RefreshMobileSelectedSkillInfo()

		elif self.state == "EMOTICON":
			if self.mobileSelectedEmoteSlot >= 0:
				self.mobileSelectedEmoteSlot = -1
				self.__HideMobileActionSpheres()

		elif self.state == "QUEST":
			rows = self.__BuildMobileQuestDisplayRows()
			(viewTop, viewBottom, rowStep) = self.__MobileListView("QUEST", m["sh"])
			if padX <= mx <= (padX + contentW - 14) and viewTop <= my <= viewBottom:
				pos = my - viewTop + self.__MobileListScroll("QUEST").Offset()
				rIdx = pos / rowStep
				if 0 <= rIdx < len(rows) and (pos % rowStep) <= 32:
					rData = rows[rIdx]
					if rData["type"] == "CAT":
						qType = rData["quest_type"]
						self.mobileQuestCatOpen[qType] = not self.mobileQuestCatOpen.get(qType, False)
					elif rData["type"] == "QUEST":
						import event
						event.QuestButtonClick(-2147483648 + rData["quest_index"])
						if rData.get("quest_obj"):
							rData["quest_obj"].SetConfirmed(True)
					return True

		return True

	def __RenderMobileCharChrome(self, m, sh):
		grp = _GetMobileGrp()		# grp with the colours of the chosen colour preset
		# light from above, a gold edge on the open side and a light that travels down that edge
		try:
			import uiMobileCharStage as stage
		except:
			return
		x = m["drawerX"]
		w = m["drawerW"]
		gold = (0.84, 0.64, 0.29)
		stage.GradientBar(x, 0, w, 140, (1.0, 0.93, 0.8, 0.07), (1.0, 0.93, 0.8, 0.0), 10)
		stage.GradientBar(x, sh - 160, w, 160, (0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.28), 10)
		stage.GradientBarHorizontal(m["mainX"] + 1, 0, m["mainW"] - 3, m["topBarH"], gold + (0.16,), gold + (0.0,), 12)
		edge = x + w
		stage.GradientBarHorizontal(edge - 26, 0, 24, sh, gold + (0.0,), gold + (0.10,), 6)
		grp.SetColor(0xFFD6A34A)
		grp.RenderBar(edge - 2, 0, 1, sh)
		grp.SetColor(0xFF6B5630)
		grp.RenderBar(edge - 1, 0, 1, sh)
		lightY = int(((app.GetTime() * 0.18) % 1.0) * (sh + 240)) - 240
		stage.GradientBar(edge - 3, lightY, 3, 120, (1.0, 0.9, 0.6, 0.0), (1.0, 0.9, 0.6, 0.85), 8)
		stage.GradientBar(edge - 3, lightY + 120, 3, 120, (1.0, 0.9, 0.6, 0.85), (1.0, 0.9, 0.6, 0.0), 8)

	def __RenderMobileActiveTab(self, ix, iy, iw):
		grp = _GetMobileGrp()		# grp with the colours of the chosen colour preset
		# the chosen tab: its marker slides over from the tab chosen before, with a soft pulsing light
		import math
		now = app.GetTime()
		cur = getattr(self, "_mobileTabMarkerY", None)
		if cur is None or abs(cur - iy) > 300:
			cur = float(iy)
		cur += (iy - cur) * min(1.0, max(0.0, now - getattr(self, "_mobileTabMarkerTime", now)) * 14.0)
		if abs(cur - iy) < 0.5:
			cur = float(iy)
		self._mobileTabMarkerY = cur
		self._mobileTabMarkerTime = now
		y = int(cur)
		pulse = 0.5 + 0.5 * math.sin(now * 3.0)
		grp.SetColor(0xFF21242B)
		grp.RenderBar(ix, y, iw, 36)
		try:
			import uiMobileCharStage as stage
			stage.GradientBarHorizontal(ix, y, iw, 36, (0.84, 0.64, 0.29, 0.30 + 0.10 * pulse), (0.84, 0.64, 0.29, 0.0), 12)
		except:
			pass
		grp.SetColor(0xFFFFE082)
		grp.RenderBar(ix, y + 4, 3, 28)
		grp.SetColor(grp.GenerateColor(0.84, 0.64, 0.29, 0.55 + 0.35 * pulse))
		grp.RenderBox(ix, y, iw, 36)

	def _RenderMobileCharDrawer(self):
		grp = _GetMobileGrp()		# grp with the colours of the chosen colour preset
		if not self.IsShow():
			return
		try:
			import mobileInput
			mobileInput.EndWindowScale()
		except:
			pass

		elapsed = app.GetTime() - getattr(self, "mobileCharAnimStart", 0.0)
		duration = max(0.05, self.MOBILE_CHAR_ANIM_DURATION)
		t = min(1.0, max(0.0, elapsed / duration))
		easeOut = 1.0 - ((1.0 - t) ** 3)
		self.mobileCharProgress = self.mobileCharStartVal + (self.mobileCharTarget - self.mobileCharStartVal) * easeOut

		sw = wndMgr.GetScreenWidth()
		sh = wndMgr.GetScreenHeight()
		drawerW = max(480, int(sw * self.MOBILE_CHAR_DRAWER_WIDTH_RATIO))
		currentX = int(-drawerW * (1.0 - self.mobileCharProgress))
		m = self.__GetMobileCharMetrics(currentX)

		if getattr(self, "mobileHeroStage", None):
			self.mobileHeroStage.Layout(m["drawerW"], self.mobileCharProgress)

		if self.state in ("DETAILS", "QUEST"):
			self.__UpdateMobileListScroll(sh)

		# 1. Darkened Game Backdrop
		backdropAlpha = 0.55 * self.mobileCharProgress
		grp.SetColor(grp.GenerateColor(0.0, 0.0, 0.0, backdropAlpha))
		grp.RenderBar(0, 0, sw, sh)

		# 2. Main Drawer Panel & Left Sidebar Backgrounds (Slightly Transparent)
		grp.SetColor(0xC812100E)
		grp.RenderBar(m["drawerX"], 0, m["drawerW"], sh)

		grp.SetColor(0xD20E0C0A)
		grp.RenderBar(m["drawerX"], 0, m["sidebarW"], sh)

		grp.SetColor(0xFF2B2620)
		grp.RenderBar(m["mainX"], 0, 1, sh)
		grp.SetColor(0xFF4A3F2F)
		grp.RenderBar(m["drawerX"] + m["drawerW"] - 1, 0, 1, sh)
		grp.SetColor(0xFF24201B)
		grp.RenderBar(m["mainX"], m["topBarH"], m["mainW"], 1)
		self.__RenderMobileCharChrome(m, sh)

		# 3. Left Sidebar: Character Portrait Card + Identity
		sbCenterX = m["drawerX"] + m["sidebarW"] / 2
		faceBoxX = sbCenterX - 26
		faceBoxY = 12
		grp.SetColor(0xFF1A1714)
		grp.RenderBar(faceBoxX, faceBoxY, 52, 52)
		grp.SetColor(0xFFD6A34A)
		grp.RenderBox(faceBoxX, faceBoxY, 52, 52)

		race = net.GetMainActorRace()
		if getattr(self, "_lastMobileFaceRace", -1) != race:
			self._lastMobileFaceRace = race
			facePath = FACE_IMAGE_DICT.get(race, "icon/face/warrior_m.tga")
			try:
				self.mobileFaceImg.LoadImage(facePath)
				fw = max(1, self.mobileFaceImg.GetWidth())
				fh = max(1, self.mobileFaceImg.GetHeight())
				self.mobileFaceImg.SetSize(fw, fh)
				self.mobileFaceImg.SetScale(46.0 / float(fw), 46.0 / float(fh))
			except:
				pass
		self.mobileFaceImg.SetPosition(faceBoxX + 3, faceBoxY + 3)

		charName = player.GetName() or ""
		guildName = player.GetGuildName() or "»œÊ‰ —«»ÿ…"
		conqLv = player.GetStatus(player.CONQUEROR_LEVEL) if app.ENABLE_CONQUEROR_LEVEL else 0
		lvStr = ("«·»ÿ· Lv.%d" % conqLv) if conqLv >= 1 else ("«·„” ÊÏ Lv.%d" % max(1, player.GetStatus(player.LEVEL)))

		self.mobileNameText.SetText(charName)
		self.__SetMobileCharTextPos(self.mobileNameText, sbCenterX, 74)
		self.mobileGuildText.SetText(guildName)
		self.__SetMobileCharTextPos(self.mobileGuildText, sbCenterX, 92)
		self.mobileLvlBadgeText.SetText(lvStr)
		self.__SetMobileCharTextPos(self.mobileLvlBadgeText, sbCenterX, 110)

		grp.SetColor(0xFF24201B)
		grp.RenderBar(m["drawerX"] + 10, 122, m["sidebarW"] - 20, 1)

		# 4. Left Sidebar: 5 Navigation Tabs
		tabStartY = 132
		tabItemH = 42
		for i, tab in enumerate(self.MOBILE_CHAR_TABS):
			iy = tabStartY + i * tabItemH
			ix = m["drawerX"] + 12
			iw = m["sidebarW"] - 24
			tLine = self.mobileTabTexts[i]
			if self.state == tab["key"]:
				self.__RenderMobileActiveTab(ix, iy, iw)
				tLine.SetPackedFontColor(0xFFFFFFFF)
			else:
				grp.SetColor(0xFF151310)
				grp.RenderBar(ix, iy, iw, 36)
				grp.SetColor(0xFF2B2620)
				grp.RenderBox(ix, iy, iw, 36)
				tLine.SetPackedFontColor(_MobileColor(0xFFB5B2AC))
			self.__SetMobileCharTextPos(tLine, ix + iw / 2, iy + 18)

		closeY = sh - 48
		closeX = m["drawerX"] + 12
		closeW = m["sidebarW"] - 24
		grp.SetColor(0xFF331818)
		grp.RenderBar(closeX, closeY, closeW, 34)
		grp.SetColor(0xFF8C3232)
		grp.RenderBox(closeX, closeY, closeW, 34)
		self.__SetMobileCharTextPos(self.mobileCloseBtnText, closeX + closeW / 2, closeY + 17)

		# 5. Right Main Area Header
		self.__SetMobileCharTextPos(self.mobileMainHeaderTitle, m["mainX"] + m["mainW"] / 2, 22)

		padX = m["mainX"] + 14
		contentW = m["mainW"] - 28

		if self.state == "STATUS":
			self.__RenderMobileStatusTab(m, padX, contentW)
		elif self.state == "SKILL":
			self.__RenderMobileSkillTab(m, padX, contentW)
		elif self.state == "EMOTICON":
			self.__RenderMobileEmoticonTab(m, padX, contentW)
		elif self.state == "QUEST":
			self.__RenderMobileQuestTab(m, padX, contentW)
		elif self.state == "DETAILS":
			self.__RenderMobileDetailsTab(m, padX, contentW)

	def __RenderMobileStatusTab(self, m, padX, contentW):
		grp = _GetMobileGrp()		# grp with the colours of the chosen colour preset
		grp.SetColor(0xFF181512)
		grp.RenderBar(padX, 54, contentW, 50)
		grp.SetColor(0xFF3A3227)
		grp.RenderBox(padX, 54, contentW, 50)

		conqLv = player.GetStatus(player.CONQUEROR_LEVEL) if app.ENABLE_CONQUEROR_LEVEL else 0
		if conqLv >= 1:
			curExp = unsigned32(player.GetStatus(player.CONQUEROR_EXP))
			nextExp = max(1, unsigned32(player.GetStatus(player.CONQUEROR_NEXT_EXP)))
		else:
			curExp = unsigned32(player.GetStatus(player.EXP))
			nextExp = max(1, unsigned32(player.GetStatus(player.NEXT_EXP)))
		expRatio = max(0.0, min(1.0, float(curExp) / float(nextExp)))

		self.__SetMobileCharTextPos(self.mStatExpTitle, padX + contentW - 55, 68)
		self.mStatExpValText.SetText("%d / %d (%.1f%%)" % (curExp, nextExp, expRatio * 100.0))
		self.__SetMobileCharTextPos(self.mStatExpValText, padX + (contentW - 90) / 2, 68)

		barX = padX + 12
		barY = 84
		barW = contentW - 24
		grp.SetColor(0xFF0B0A08)
		grp.RenderBar(barX, barY, barW, 10)
		grp.SetColor(0xFF3E362A)
		grp.RenderBox(barX, barY, barW, 10)
		fillW = int(barW * expRatio)
		if fillW > 0:
			grp.SetColor(0xFFD6A34A)
			grp.RenderBar(barX + 1, barY + 1, max(1, fillW - 2), 8)

		isSungma = (ENABLE_CONQUEROR_UI and getattr(self, "substate", "BASE") == "SUNGMA")
		halfW = (contentW - 8) / 2
		grp.SetColor(0xFF3B301B if not isSungma else 0xFF1A1714)
		grp.RenderBar(padX, 112, halfW, 28)
		grp.SetColor(0xFFD6A34A if not isSungma else 0xFF3A3227)
		grp.RenderBox(padX, 112, halfW, 28)
		self.mStatSubTabBase.SetPackedFontColor(_MobileColor(0xFFFFFFFF if not isSungma else 0xFFB5B2AC))
		self.__SetMobileCharTextPos(self.mStatSubTabBase, padX + halfW / 2, 126)

		grp.SetColor(0xFF3B301B if isSungma else 0xFF1A1714)
		grp.RenderBar(padX + halfW + 8, 112, halfW, 28)
		grp.SetColor(0xFFD6A34A if isSungma else 0xFF3A3227)
		grp.RenderBox(padX + halfW + 8, 112, halfW, 28)
		self.mStatSubTabSungma.SetPackedFontColor(_MobileColor(0xFFFFFFFF if isSungma else 0xFFB5B2AC))
		self.__SetMobileCharTextPos(self.mStatSubTabSungma, padX + halfW + 8 + halfW / 2, 126)

		colW = (contentW - 10) / 2
		leftColX = padX
		rightColX = padX + colW + 10
		statStartY = 148
		statRowH = 42

		availPts = player.GetStatus(player.CONQUEROR_POINT) if isSungma else player.GetStatus(player.STAT)
		minusPts = self.__GetStatMinusPoint() if not isSungma else 0

		if isSungma:
			pNames = ["≈—«œ… ”Ê‰€ „«ÂÌ ﬁÊ…", "≈—«œ… ”Ê‰€ „«ÂÌ ÕÌÊÌ…", "≈—«œ… ”Ê‰€ „«ÂÌ „ﬁ«Ê„…", "≈—«œ… ”Ê‰€ „«ÂÌ –ﬂ«¡"]
			pVals = [
				player.GetStatus(player.SUNGMA_STR),
				player.GetStatus(player.SUNGMA_HP),
				player.GetStatus(player.SUNGMA_MOVE),
				player.GetStatus(player.SUNGMA_INMUNE),
			]
		else:
			pNames = ["«·ÕÌÊÌ…", "«·–ﬂ«¡", "«·ﬁÊ…", "«·„‰«Ê—…"]
			pVals = [
				player.GetStatus(player.HT),
				player.GetStatus(player.IQ),
				player.GetStatus(player.ST),
				player.GetStatus(player.DX),
			]

		cVals = [
			"%d / %d" % (player.GetStatus(player.HP), player.GetStatus(player.MAX_HP)),
			"%d / %d" % (player.GetStatus(player.SP), player.GetStatus(player.MAX_SP)),
			self.__GetTotalAtkText(),
			self.__GetTotalDefText(),
		]

		for idx in xrange(4):
			ry = statStartY + idx * statRowH
			grp.SetColor(0xFF181512)
			grp.RenderBar(leftColX, ry, colW, 36)
			grp.SetColor(0xFF3A3227)
			grp.RenderBox(leftColX, ry, colW, 36)

			self.mPrimaryNames[idx].SetText(pNames[idx])
			self.__SetMobileCharTextPos(self.mPrimaryNames[idx], leftColX + colW - 48, ry + 18)
			self.mPrimaryVals[idx].SetText(str(pVals[idx]))
			self.__SetMobileCharTextPos(self.mPrimaryVals[idx], leftColX + 82, ry + 18)

			if availPts > 0:
				plusX = leftColX + 6
				grp.SetColor(0xFF1E4628)
				grp.RenderBar(plusX, ry + 5, 26, 26)
				grp.SetColor(0xFF43D164)
				grp.RenderBox(plusX, ry + 5, 26, 26)
				self.mPrimaryPlusTxt[idx].Show()
				self.__SetMobileCharTextPos(self.mPrimaryPlusTxt[idx], plusX + 13, ry + 18)
			else:
				self.mPrimaryPlusTxt[idx].Hide()

			if minusPts > 0:
				minX = leftColX + 36
				grp.SetColor(0xFF4A1E1E)
				grp.RenderBar(minX, ry + 5, 26, 26)
				grp.SetColor(0xFFE55353)
				grp.RenderBox(minX, ry + 5, 26, 26)
				self.mPrimaryMinusTxt[idx].Show()
				self.__SetMobileCharTextPos(self.mPrimaryMinusTxt[idx], minX + 13, ry + 18)
			else:
				self.mPrimaryMinusTxt[idx].Hide()

			grp.SetColor(0xFF181512)
			grp.RenderBar(rightColX, ry, colW, 36)
			grp.SetColor(0xFF3A3227)
			grp.RenderBox(rightColX, ry, colW, 36)
			self.__SetMobileCharTextPos(self.mCombatNames[idx], rightColX + colW - 54, ry + 18)
			self.mCombatVals[idx].SetText(cVals[idx])
			self.__SetMobileCharTextPos(self.mCombatVals[idx], rightColX + 54, ry + 18)

		grp.SetColor(0xFF231F19)
		grp.RenderBar(padX, 320, contentW, 26)
		grp.SetColor(0xFF574B38)
		grp.RenderBox(padX, 320, contentW, 26)
		self.mStatPointsRemaining.SetText("‰ﬁ«ÿ «·Õ«·… «·„ «Õ… ·· Ê“Ì⁄: %d" % availPts)
		self.__SetMobileCharTextPos(self.mStatPointsRemaining, padX + contentW / 2, 333)

		secVals = [
			str(player.GetStatus(player.MOVING_SPEED)),
			str(player.GetStatus(player.ATT_SPEED)),
			str(player.GetStatus(player.CASTING_SPEED)),
			self.__GetTotalMagAtkText(),
			str(player.GetStatus(player.MAG_DEF)),
			str(player.GetStatus(player.EVADE_RATE)),
		]
		secStartY = 354
		secRowH = 38
		for sIdx in xrange(6):
			col = sIdx % 2
			row = sIdx / 2
			sx = leftColX if col == 0 else rightColX
			sy = secStartY + row * secRowH
			grp.SetColor(0xFF151310)
			grp.RenderBar(sx, sy, colW, 32)
			grp.SetColor(0xFF2F2920)
			grp.RenderBox(sx, sy, colW, 32)
			self.__SetMobileCharTextPos(self.mSecNames[sIdx], sx + colW - 48, sy + 16)
			self.mSecVals[sIdx].SetText(secVals[sIdx])
			self.__SetMobileCharTextPos(self.mSecVals[sIdx], sx + 42, sy + 16)

		# Position & show the Opaque Top-Most Stat Confirmation Modal Window covering the right pane
		if getattr(self, "mobileStatConfirmActive", False):
			self.__SetStatModalWidgetsVisible(True)
			self.mobileStatModalWnd.SetSize(m["mainW"], m["sh"] - m["topBarH"])
			self.mobileStatModalWnd.SetPosition(m["mainX"], m["topBarH"])
			self.mobileStatModalWnd.SetTop()
		else:
			self.__SetStatModalWidgetsVisible(False)

	def __RenderMobileSkillTab(self, m, padX, contentW):
		grp = _GetMobileGrp()		# grp with the colours of the chosen colour preset
		topY = 50
		btnW = 110
		race = net.GetMainActorRace()
		group = net.GetMainActorSkillGroup()
		job = chr.RaceToJob(race)
		nameList = self.SKILL_GROUP_NAME_DICT.get(job, {1: "«· Œ’’ 1", 2: "«· Œ’’ 2"})

		grp1Name = nameList.get(1, "«· Œ’’ 1") if group == 0 else nameList.get(group, "«·„Â«—« ")
		grp2Name = localeInfo.SKILL_GROUP_HORSE if (group != 0 and self.__CanUseHorseSkill()) else nameList.get(2, "«· Œ’’ 2")
		isHorseSel = (self.curSelectedSkillGroup == self.PAGE_HORSE)

		grp.SetColor(0xFF3B301B if not isHorseSel else 0xFF1A1714)
		grp.RenderBar(padX, topY, btnW, 26)
		grp.SetColor(0xFFD6A34A if not isHorseSel else 0xFF3A3227)
		grp.RenderBox(padX, topY, btnW, 26)
		self.mSkillGrp1Text.SetText(grp1Name)
		self.__SetMobileCharTextPos(self.mSkillGrp1Text, padX + btnW / 2, topY + 13)

		if self.__CanUseHorseSkill() or group == 0:
			grp.SetColor(0xFF3B301B if isHorseSel else 0xFF1A1714)
			grp.RenderBar(padX + btnW + 8, topY, btnW, 26)
			grp.SetColor(0xFFD6A34A if isHorseSel else 0xFF3A3227)
			grp.RenderBox(padX + btnW + 8, topY, btnW, 26)
			self.mSkillGrp2Text.SetText(grp2Name)
			self.mSkillGrp2Text.Show()
			self.__SetMobileCharTextPos(self.mSkillGrp2Text, padX + btnW + 8 + btnW / 2, topY + 13)
		else:
			self.mSkillGrp2Text.Hide()

		actPts = player.GetStatus(player.SKILL_HORSE if isHorseSel else player.SKILL_ACTIVE)
		self.mSkillActivePtsText.SetText("‰ﬁ«ÿ «·„Â«—…: %d" % actPts)
		self.__SetMobileCharTextPos(self.mSkillActivePtsText, padX + contentW - 60, topY + 13)

		# Active Skills Card (y = 80..178)
		actCardY = 80
		grp.SetColor(0xFF181512)
		grp.RenderBar(padX, actCardY, contentW, 98)
		grp.SetColor(0xFF3A3227)
		grp.RenderBox(padX, actCardY, contentW, 98)

		# Support Skills Header (y = 182..204)
		supHdrY = 182
		grp.SetColor(0xFF231F19)
		grp.RenderBar(padX, supHdrY, contentW, 22)
		grp.SetColor(0xFF574B38)
		grp.RenderBox(padX, supHdrY, contentW, 22)
		self.__SetMobileCharTextPos(self.mSkillSupportHdrText, padX + contentW / 2, supHdrY + 11)
		self.mSkillSupportPtsText.Hide()

		# Support Skills Card (y = 206..332)
		supCardY = 206
		grp.SetColor(0xFF181512)
		grp.RenderBar(padX, supCardY, contentW, 126)
		grp.SetColor(0xFF3A3227)
		grp.RenderBox(padX, supCardY, contentW, 126)

		selAnchorX, selAnchorY = 0, 0
		if getattr(self, "mobileSkillSlotWnd", None):
			self.mobileSkillSlotWnd.SetPosition(padX, actCardY)
			colStep = max(48, (contentW - 24) / 5)
			for i in xrange(self.ACTIVE_PAGE_SLOT_COUNT):
				col = i % 5
				row = i / 5
				sx = padX + 16 + col * colStep
				sy = actCardY + 6 + row * 44
				isSel = (self.mobileSelectedSkillSlot == i)
				if isSel:
					selAnchorX, selAnchorY = sx + 16, sy
				grp.SetColor(0xFF262015 if isSel else 0xFF0E0C0A)
				grp.RenderBar(sx - 2, sy - 2, 36, 36)
				grp.SetColor(0xFFFFD700 if isSel else 0xFF4A3F2F)
				grp.RenderBox(sx - 2, sy - 2, 36, 36)

			supColStep = max(42, (contentW - 24) / 6)
			for i in xrange(self.SUPPORT_PAGE_SLOT_COUNT):
				slotId = 100 + i
				col = i % 6
				row = i / 6
				sx = padX + 14 + col * supColStep
				sy = actCardY + 132 + row * 40
				isSel = (self.mobileSelectedSkillSlot == slotId)
				if isSel:
					selAnchorX, selAnchorY = sx + 16, sy
				grp.SetColor(0xFF262015 if isSel else 0xFF0E0C0A)
				grp.RenderBar(sx - 2, sy - 2, 36, 36)
				grp.SetColor(0xFFFFD700 if isSel else 0xFF4A3F2F)
				grp.RenderBox(sx - 2, sy - 2, 36, 36)

		# Inline Skill Tooltip Description Card Below the Skill Grids (y = 338..sh-10)
		descCardY = 338
		descCardH = max(72, m["sh"] - descCardY - 10)
		grp.SetColor(0xFF14120F)
		grp.RenderBar(padX, descCardY, contentW, descCardH)
		grp.SetColor(0xFFD6A34A)
		grp.RenderBox(padX, descCardY, contentW, descCardH)

		lineStep = max(14, min(18, (descCardH - 12) / self.MOBILE_SKILL_DESC_LINES))
		for i in xrange(self.MOBILE_SKILL_DESC_LINES):
			ly = descCardY + 12 + i * lineStep
			self.__SetMobileCharTextPos(self.mSkillDescLines[i], padX + contentW / 2, ly)

		# Render Floating Spherical Action Orbs in front of the selected skill
		if self.mobileSelectedSkillSlot >= 0 and selAnchorX > 0:
			srcSlot = self.__GetMobileSourceSkillSlot(self.mobileSelectedSkillSlot)
			sIdx = player.GetSkillIndex(srcSlot)
			if sIdx != 0:
				canUp = self.__CanMobileUpgradeSelectedSkill()
				canUse = bool(skill.CanUseSkill(sIdx))
				self.__RenderFloatingActionSpheres(m, selAnchorX, selAnchorY, canUp, canUse, canUse, "«” Œœ«„")
			else:
				self.__HideMobileActionSpheres()
		else:
			self.__HideMobileActionSpheres()

	def __RenderMobileEmoticonTab(self, m, padX, contentW):
		grp = _GetMobileGrp()		# grp with the colours of the chosen colour preset
		grp.SetColor(0xFF231F19)
		grp.RenderBar(padX, 52, contentW, 26)
		grp.SetColor(0xFF574B38)
		grp.RenderBox(padX, 52, contentW, 26)
		self.__SetMobileCharTextPos(self.mEmoteSoloHdrText, padX + contentW / 2, 65)

		soloCardY = 82
		grp.SetColor(0xFF181512)
		grp.RenderBar(padX, soloCardY, contentW, 144)
		grp.SetColor(0xFF3A3227)
		grp.RenderBox(padX, soloCardY, contentW, 144)

		dualHdrY = 232
		grp.SetColor(0xFF231F19)
		grp.RenderBar(padX, dualHdrY, contentW, 26)
		grp.SetColor(0xFF574B38)
		grp.RenderBox(padX, dualHdrY, contentW, 26)
		self.__SetMobileCharTextPos(self.mEmoteDualHdrText, padX + contentW / 2, dualHdrY + 13)

		dualCardY = 262
		grp.SetColor(0xFF181512)
		grp.RenderBar(padX, dualCardY, contentW, 60)
		grp.SetColor(0xFF3A3227)
		grp.RenderBox(padX, dualCardY, contentW, 60)

		selAnchorX, selAnchorY = 0, 0
		if getattr(self, "mobileEmoteSlotWnd", None):
			self.mobileEmoteSlotWnd.SetPosition(padX, soloCardY)
			colStep = max(42, (contentW - 24) / 6)
			soloIdx = 0
			dualIdx = 0
			for slotIdx in sorted(emotion.EMOTION_DICT.keys()):
				if slotIdx <= 50:
					col = soloIdx % 6
					row = soloIdx / 6
					sx = padX + 14 + col * colStep
					sy = soloCardY + 10 + row * 44
					soloIdx += 1
				else:
					col = dualIdx % 6
					row = dualIdx / 6
					sx = padX + 14 + col * colStep
					sy = soloCardY + 188 + row * 44
					dualIdx += 1
				isSel = (self.mobileSelectedEmoteSlot == slotIdx)
				if isSel:
					selAnchorX, selAnchorY = sx + 16, sy
				grp.SetColor(0xFF262015 if isSel else 0xFF0E0C0A)
				grp.RenderBar(sx - 2, sy - 2, 36, 36)
				grp.SetColor(0xFFFFD700 if isSel else 0xFF4A3F2F)
				grp.RenderBox(sx - 2, sy - 2, 36, 36)

		# Selected Emote Name Banner at bottom
		inspY = 334
		grp.SetColor(0xFF161411)
		grp.RenderBar(padX, inspY, contentW, 36)
		grp.SetColor(0xFF463D2E)
		grp.RenderBox(padX, inspY, contentW, 36)
		self.__SetMobileCharTextPos(self.mEmoteSelNameText, padX + contentW / 2, inspY + 18)

		if self.mobileSelectedEmoteSlot in emotion.EMOTION_DICT and selAnchorX > 0:
			self.__RenderFloatingActionSpheres(m, selAnchorX, selAnchorY, False, True, True, " ‰›Ì–")
		else:
			self.__HideMobileActionSpheres()

	def __BuildMobileQuestDisplayRows(self):
		rows = []
		if not app.ENABLE_QUEST_RENEWAL or not getattr(self, "questCategoryGroup", None):
			return rows
		catDict = getattr(self.questCategoryGroup, "quest_category_dict", {})
		for qType in sorted(QUEST_LABEL_NAME_DICT.keys()):
			catObj = catDict.get(qType)
			qDict = getattr(catObj, "quest_dict", {}) if catObj else {}
			isOpen = bool(self.mobileQuestCatOpen.get(qType, False))
			rows.append({
				"type": "CAT",
				"quest_type": qType,
				"title": QUEST_LABEL_NAME_DICT.get(qType, ""),
				"count": len(qDict),
				"is_open": isOpen,
			})
			if isOpen and qDict:
				for qIdx, qObj in qDict.items():
					qName = ""
					if getattr(qObj, "desc_list", None) and len(qObj.desc_list) > 0:
						qName = getattr(qObj.desc_list[0], "quest_text", "") or qObj.desc_list[0].contents_textline.GetText()
					subParts = []
					clockData = quest.GetQuestLastTime(qIdx)
					if clockData:
						lastName, lastTime = clockData
						if len(lastName) > 0:
							if lastTime <= 0:
								subParts.append(localeInfo.QUEST_TIMEOVER)
							else:
								sec = int(lastTime % 60)
								mn = int((lastTime / 60) % 60)
								hr = int((lastTime / 60) / 60) % 24
								tStr = "%s: " % lastName
								if hr > 0: tStr += "%d%s " % (hr, localeInfo.QUEST_HOUR)
								if mn > 0: tStr += "%d%s " % (mn, localeInfo.QUEST_MIN)
								if sec > 0 and mn < 1: tStr += "%d%s" % (sec, localeInfo.QUEST_SEC)
								subParts.append(tStr)
					if getattr(qObj, "desc_list", None) and len(qObj.desc_list) > 2:
						cntTxt = qObj.desc_list[2].contents_textline.GetText()
						if cntTxt:
							subParts.append(cntTxt)
					rows.append({
						"type": "QUEST",
						"quest_type": qType,
						"quest_index": qIdx,
						"quest_obj": qObj,
						"title": qName,
						"sub": " | ".join(subParts),
						"is_confirmed": qObj.IsConfirmed(),
					})
		return rows

	def __RenderMobileQuestTab(self, m, padX, contentW):
		grp = _GetMobileGrp()		# grp with the colours of the chosen colour preset
		# The list follows the finger (uimobilescroll.py): rows are drawn at the scroll offset in
		# pixels and cut at the top and bottom of the list area.
		grp = _GetMobileGrp()
		import uiMobileScroll
		rows = self.__BuildMobileQuestDisplayRows()
		(viewTop, viewBottom, rowStep) = self.__MobileListView("QUEST", m["sh"])
		scroll = self.__MobileListScroll("QUEST")
		scroll.SetRange(len(rows) * rowStep, viewBottom - viewTop)
		offset = scroll.Offset()
		firstIdx = offset / rowStep
		rowW = contentW - 14
		ClipBar = uiMobileScroll.ClipBar
		ClipBox = uiMobileScroll.ClipBox

		for i in xrange(self.MOBILE_QUEST_ROW_COUNT):
			rIdx = firstIdx + i
			ry = viewTop + rIdx * rowStep - offset
			titleText = self.mQuestRowTitleTexts[i]
			subText = self.mQuestRowSubTexts[i]
			arrow = self.mQuestRowArrows[i]
			badge = self.mQuestRowBadges[i]
			if rIdx >= len(rows) or ry >= viewBottom:
				titleText.SetText("")
				subText.SetText("")
				arrow.Hide()
				badge.Hide()
				continue

			rData = rows[rIdx]
			whole = (ry >= viewTop and ry + 32 <= viewBottom)		# pictures only on rows that are fully inside
			textIn = (viewTop + 6 <= ry + 16 <= viewBottom - 6)
			if rData["type"] == "CAT":
				qType = rData["quest_type"]
				grp.SetColor(0xFF26211A if rData["is_open"] else 0xFF1A1714)
				ClipBar(grp, padX, ry, rowW, 32, viewTop, viewBottom)
				grp.SetColor(0xFFD6A34A if rData["is_open"] else 0xFF42392C)
				ClipBox(grp, padX, ry, rowW, 32, viewTop, viewBottom)

				if textIn:
					titleText.SetPackedFontColor(_MobileColor(0xFFFFE082 if rData["is_open"] else 0xFFCEC6B5))
					titleText.SetText("%s (%d)" % (rData["title"], rData["count"]))
					self.__SetMobileCharTextPos(titleText, padX + rowW / 2, ry + 16)
				else:
					titleText.SetText("")
				subText.SetText("")

				if whole:
					arrowPath = ("d:/ymir work/ui/quest_re/quest_up2.tga" if rData["is_open"] else "d:/ymir work/ui/quest_re/quest_down2.tga") if qType == quest.QUEST_TYPE_LEVELUP else ("d:/ymir work/ui/quest_re/quest_up.tga" if rData["is_open"] else "d:/ymir work/ui/quest_re/quest_down.tga")
					self.__ShowMobileListImage(arrow, arrowPath, padX + rowW - 24, ry + 7)
					if rData["count"] > 0 and qType in QUEST_LABEL_TAB_COLOR_IMG_DICT:
						self.__ShowMobileListImage(badge, QUEST_LABEL_TAB_COLOR_IMG_DICT[qType], padX + 10, ry + 10)
					else:
						badge.Hide()
				else:
					arrow.Hide()
					badge.Hide()
			else:
				grp.SetColor(0xFF14120F)
				ClipBar(grp, padX + 8, ry, rowW - 8, 32, viewTop, viewBottom)
				grp.SetColor(0xFF332C22)
				ClipBox(grp, padX + 8, ry, rowW - 8, 32, viewTop, viewBottom)
				grp.SetColor(0xFFD6A34A)
				ClipBar(grp, padX + 8, ry + 4, 2, 24, viewTop, viewBottom)

				arrow.Hide()
				if whole and not rData["is_confirmed"]:
					self.__ShowMobileListImage(badge, "d:/ymir work/ui/quest_re/quest_new.tga", padX + 16, ry + 10)
				else:
					badge.Hide()

				if textIn:
					titleText.SetPackedFontColor(0xFFFFFFFF)
					titleText.SetText(rData["title"])
					if rData["sub"]:
						self.__SetMobileCharTextPos(titleText, padX + rowW / 2 + 12, ry + 10)
						subText.SetText(rData["sub"])
						self.__SetMobileCharTextPos(subText, padX + rowW / 2 + 12, ry + 23)
					else:
						self.__SetMobileCharTextPos(titleText, padX + rowW / 2 + 12, ry + 16)
						subText.SetText("")
				else:
					titleText.SetText("")
					subText.SetText("")

		self.__RenderMobileListScrollBar(grp, m, scroll, viewTop, viewBottom)

	def __ShowMobileListImage(self, image, path, x, y):
		# the picture is loaded when it changes, not on every frame
		try:
			if getattr(image, "_mobileLoadedPath", None) != path:
				image.LoadImage(path)
				image._mobileLoadedPath = path
			image.SetPosition(x, y)
			image.Show()
		except:
			image._mobileLoadedPath = None
			image.Hide()

	def __RenderMobileListScrollBar(self, grp, m, scroll, viewTop, viewBottom):
		sbX = m["drawerX"] + m["drawerW"] - 10
		sbH = viewBottom - viewTop
		grp.SetColor(0xFF0A0908)
		grp.RenderBar(sbX, viewTop, 4, sbH)
		if scroll.maxOffset <= 0.0:
			return
		thumbY = viewTop + int((sbH - 22) * scroll.Fraction())
		grp.SetColor(0xFFFFE082 if scroll.IsTouched() else 0xFFD6A34A)
		grp.RenderBar(sbX - 2, thumbY, 8, 22)

	def __RenderMobileDetailsTab(self, m, padX, contentW):
		grp = _GetMobileGrp()
		import uiMobileScroll
		infoList = self.__GetMobileDetailsInfoList()
		totalRows = len(infoList)
		(viewTop, viewBottom, rowStep) = self.__MobileListView("DETAILS", m["sh"])
		scroll = self.__MobileListScroll("DETAILS")
		scroll.SetRange(totalRows * rowStep, viewBottom - viewTop)
		offset = scroll.Offset()
		firstIdx = offset / rowStep
		rowW = contentW - 14
		perMap = getattr(self.chDetailsWnd, "PerBonusMap", {}) if self.chDetailsWnd else {}
		ClipBar = uiMobileScroll.ClipBar
		ClipBox = uiMobileScroll.ClipBox

		for i in xrange(self.MOBILE_DETAILS_MAX_ROWS):
			nameText = self.mDetailsRowNames[i]
			valText = self.mDetailsRowVals[i]
			dIdx = firstIdx + i
			ry = viewTop + dIdx * rowStep - offset
			if dIdx >= totalRows or ry >= viewBottom:
				nameText.SetText("")
				valText.SetText("")
				continue
			nameText.Show()
			valText.Show()
			textIn = (viewTop + 6 <= ry + 15 <= viewBottom - 6)

			text = infoList[dIdx][0]
			valType = infoList[dIdx][2]
			if valType == -1:
				grp.SetColor(0xFF2B2419)
				ClipBar(grp, padX, ry, rowW, 30, viewTop, viewBottom)
				grp.SetColor(0xFFD6A34A)
				ClipBox(grp, padX, ry, rowW, 30, viewTop, viewBottom)
				if textIn:
					nameText.SetPackedFontColor(_MobileColor(0xFFFFE082))
					nameText.SetText(text)
					self.__SetMobileCharTextPos(nameText, padX + rowW / 2, ry + 15)
				else:
					nameText.SetText("")
				valText.SetText("")
			else:
				grp.SetColor(0xFF181512)
				ClipBar(grp, padX, ry, rowW, 30, viewTop, viewBottom)
				grp.SetColor(0xFF332C22)
				ClipBox(grp, padX, ry, rowW, 30, viewTop, viewBottom)
				if not textIn:
					nameText.SetText("")
					valText.SetText("")
					continue
				val = 0
				if valType is not None and valType >= 0:
					try:
						val = player.GetStatus(valType)
						if valType in perMap:
							perVal = player.GetStatus(perMap[valType])
							if perVal > 0:
								val += int((val * perVal) / 100)
					except:
						val = 0
				nameText.SetPackedFontColor(_MobileColor(0xFFE6DFD3))
				nameText.SetText(text)
				self.__SetMobileCharTextPos(nameText, padX + rowW - 115, ry + 15)
				valText.SetText(str(val))
				self.__SetMobileCharTextPos(valText, padX + 36, ry + 15)

		self.__RenderMobileListScrollBar(grp, m, scroll, viewTop, viewBottom)

	def ApplyMobileScale(self):
		pass

	def OnTop(self):
		if getattr(app, "ENABLE_OPENGL", 0):
			if getattr(self, "mobileCharOverlay", None) and self.mobileCharOverlay.IsShow():
				self.mobileCharOverlay.SetTop()
				self.__SyncMobileCharTabVisibility()
			return
		if self.chDetailsWnd:
			self.chDetailsWnd.SetTop()

	def Hide(self):
		if getattr(app, "ENABLE_OPENGL", 0):
			if getattr(self, "mobileCharOverlay", None):
				self.mobileCharOverlay.Hide()
			if getattr(self, "mobileHeroStage", None):
				self.mobileHeroStage.Close()
		if self.chDetailsWnd:
			self.isOpenedDetailsWnd = self.chDetailsWnd.IsShow()
			self.chDetailsWnd.Close()
		wndMgr.Hide(self.hWnd)

	def Show(self):
		self.__LoadWindow()
		if getattr(app, "ENABLE_OPENGL", 0):
			self.__InitMobileCharDrawer()
			self.mobileCharClosing = False
			self.mobileCharStartVal = 0.0
			self.mobileCharTarget = 1.0
			self.mobileCharAnimStart = app.GetTime()
			ui.ScriptWindow.Show(self)
			self.mobileCharOverlay.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
			self.mobileCharOverlay.Show()
			self.mobileCharOverlay.SetTop()
			self.__SyncMobileCharTabVisibility()
			if getattr(self, "mobileHeroStage", None):
				self.mobileHeroStage.Open(max(480, int(wndMgr.GetScreenWidth() * self.MOBILE_CHAR_DRAWER_WIDTH_RATIO)))
			return
		self.__InitCharacterDetailsUIButton()
		if self.chDetailsWnd and self.isOpenedDetailsWnd:
			self.chDetailsWnd.Show()
		ui.ScriptWindow.Show(self)

	def __LoadScript(self, fileName):
		pyScrLoader = ui.PythonScriptLoader()
		pyScrLoader.LoadScriptFile(self, fileName)

	def __BindObject(self):
		self.toolTip = uiToolTip.ToolTip()
		self.toolTipJob = uiToolTip.ToolTip()
		self.toolTipAlignment = uiToolTip.ToolTip(130)

		if ENABLE_CONQUEROR_UI:
			self.toolTipConquerorInfoButton = uiToolTip.ToolTip()

		self.faceImage = self.GetChild("Face_Image")

		faceSlot=self.GetChild("Face_Slot")
		if 949 == app.GetDefaultCodePage():
			faceSlot.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowJobToolTip)
			faceSlot.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideJobToolTip)

		self.statusPlusLabel = self.GetChild("Status_Plus_Label")
		self.statusPlusValue = self.GetChild("Status_Plus_Value")

		self.characterNameSlot = self.GetChild("Character_Name_Slot")
		self.characterNameValue = self.GetChild("Character_Name")
		self.guildNameSlot = self.GetChild("Guild_Name_Slot")
		self.guildNameValue = self.GetChild("Guild_Name")
		self.characterNameSlot.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowAlignmentToolTip)
		self.characterNameSlot.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideAlignmentToolTip)

		self.activeSlot = self.GetChild("Skill_Active_Slot")
		self.activeSkillPointValue = self.GetChild("Active_Skill_Point_Value")
		self.supportSkillPointValue = self.GetChild("Support_Skill_Point_Value")
		self.skillGroupButton1 = self.GetChild("Skill_Group_Button_1")
		self.skillGroupButton2 = self.GetChild("Skill_Group_Button_2")
		self.activeSkillGroupName = self.GetChild("Active_Skill_Group_Name")

		self.tabDict = {
			"STATUS"	: self.GetChild("Tab_01"),
			"SKILL"		: self.GetChild("Tab_02"),
			"EMOTICON"	: self.GetChild("Tab_03"),
			"QUEST"		: self.GetChild("Tab_04"),
		}

		self.tabButtonDict = {
			"STATUS"	: self.GetChild("Tab_Button_01"),
			"SKILL"		: self.GetChild("Tab_Button_02"),
			"EMOTICON"	: self.GetChild("Tab_Button_03"),
			"QUEST"		: self.GetChild("Tab_Button_04")
		}

		self.pageDict = {
			"STATUS"	: self.GetChild("Character_Page"),
			"SKILL"		: self.GetChild("Skill_Page"),
			"EMOTICON"	: self.GetChild("Emoticon_Page"),
			"QUEST"		: self.GetChild("Quest_Page")
		}

		self.titleBarDict = {
			"STATUS"	: self.GetChild("Character_TitleBar"),
			"SKILL"		: self.GetChild("Skill_TitleBar"),
			"EMOTICON"	: self.GetChild("Emoticon_TitleBar"),
			"QUEST"		: self.GetChild("Quest_TitleBar")
		}

		self.statusPlusButtonDict = {
			"HTH"		: self.GetChild("HTH_Plus"),
			"INT"		: self.GetChild("INT_Plus"),
			"STR"		: self.GetChild("STR_Plus"),
			"DEX"		: self.GetChild("DEX_Plus"),
		}

		self.statusMinusButtonDict = {
			"HTH-"		: self.GetChild("HTH_Minus"),
			"INT-"		: self.GetChild("INT_Minus"),
			"STR-"		: self.GetChild("STR_Minus"),
			"DEX-"		: self.GetChild("DEX_Minus"),
		}

		self.skillPageDict = {
			"ACTIVE" : self.GetChild("Skill_Active_Slot"),
			"SUPPORT" : self.GetChild("Skill_ETC_Slot"),
			"HORSE" : self.GetChild("Skill_Active_Slot"),
		}

		self.skillPageStatDict = {
			"SUPPORT"	: player.SKILL_SUPPORT,
			"ACTIVE"	: player.SKILL_ACTIVE,
			"HORSE"		: player.SKILL_HORSE,
		}

		self.skillGroupButton = (
			self.GetChild("Skill_Group_Button_1"),
			self.GetChild("Skill_Group_Button_2"),
		)

		if ENABLE_CONQUEROR_UI:
			self.tabSungmaButtonDict = {
				"BASE"		: self.GetChild("change_base_button"),
				"SUNGMA"	: self.GetChild("change_conqueror_button")
			}
			try:
				self.relicButton = self.GetChild("passive_expanded_btn")
			except:
				self.relicButton = None
			self.SungmaPageDict = {
				"BASE" : self.GetChild("base_info"),
				"SUNGMA" : self.GetChild("sungma_info"),
			}

			self.statusConquerorPlusButtonDict = {
				"SMH_STR"		: self.GetChild("sungma_str_plus"),
				"SMH_HP"		: self.GetChild("sungma_hp_plus"),
				"SMH_MOVE"		: self.GetChild("sungma_move_plus"),
				"SMH_INMUNE"		: self.GetChild("sungma_immune_plus"),
			}

			self.HTH_IMG = self.GetChild("HTH_IMG")
			self.INT_IMG = self.GetChild("INT_IMG")
			self.STR_IMG = self.GetChild("STR_IMG")
			self.DEX_IMG = self.GetChild("DEX_IMG")

			self.HTH_IMG.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowToolTip, localeInfo.STAT_TOOLTIP_IMG_CON)
			self.HTH_IMG.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideToolTip)

			self.INT_IMG.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowToolTip, localeInfo.STAT_TOOLTIP_IMG_INT)
			self.INT_IMG.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideToolTip)

			self.STR_IMG.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowToolTip, localeInfo.STAT_TOOLTIP_IMG_STR)
			self.STR_IMG.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideToolTip)

			self.DEX_IMG.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowToolTip, localeInfo.STAT_TOOLTIP_IMG_DEX)
			self.DEX_IMG.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideToolTip)

			self.SUNGMA_STR_IMG = self.GetChild("SUNGMA_STR_IMG")
			self.SUNGMA_HP_IMG = self.GetChild("SUNGMA_HP_IMG")
			self.SUNGMA_MOVE_IMG = self.GetChild("SUNGMA_MOVE_IMG")
			self.SUNGMA_IMMUNE_IMG = self.GetChild("SUNGMA_IMMUNE_IMG")

			self.SUNGMA_STR_IMG.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowToolTip, localeInfo.STAT_TOOLTIP_SUNGMA_STR)
			self.SUNGMA_STR_IMG.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideToolTip)

			self.SUNGMA_HP_IMG.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowToolTip, localeInfo.STAT_TOOLTIP_SUNGMA_HP)
			self.SUNGMA_HP_IMG.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideToolTip)

			self.SUNGMA_MOVE_IMG.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowToolTip, localeInfo.STAT_TOOLTIP_SUNGMA_MOVE)
			self.SUNGMA_MOVE_IMG.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideToolTip)

			self.SUNGMA_IMMUNE_IMG.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowToolTip, localeInfo.STAT_TOOLTIP_SUNGMA_IMMUNE)
			self.SUNGMA_IMMUNE_IMG.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideToolTip)

			self.HEL_IMG = self.GetChild("HEL_IMG")
			self.SP_IMG = self.GetChild("SP_IMG")
			self.ATT_IMG = self.GetChild("ATT_IMG")
			self.DEF_IMG = self.GetChild("DEF_IMG")

			self.HEL_IMG.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowToolTip, localeInfo.STAT_TOOLTIP_HP)
			self.HEL_IMG.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideToolTip)

			self.SP_IMG.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowToolTip, localeInfo.STAT_TOOLTIP_SP)
			self.SP_IMG.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideToolTip)

			self.ATT_IMG.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowToolTip, localeInfo.STAT_TOOLTIP_ATT)
			self.ATT_IMG.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideToolTip)

			self.DEF_IMG.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowToolTip, localeInfo.STAT_TOOLTIP_DEF)
			self.DEF_IMG.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideToolTip)

			self.MSPD_IMG = self.GetChild("MSPD_IMG")
			self.ASPD_IMG = self.GetChild("ASPD_IMG")
			self.CSPD_IMG = self.GetChild("CSPD_IMG")
			self.MATT_IMG = self.GetChild("MATT_IMG")
			self.MDEF_IMG = self.GetChild("MDEF_IMG")
			self.ER_IMG = self.GetChild("ER_IMG")

			self.MSPD_IMG.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowToolTip, localeInfo.STAT_TOOLTIP_MOVE_SPEED)
			self.MSPD_IMG.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideToolTip)

			self.ASPD_IMG.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowToolTip, localeInfo.STAT_TOOLTIP_ATT_SPEED)
			self.ASPD_IMG.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideToolTip)

			self.CSPD_IMG.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowToolTip, localeInfo.STAT_TOOLTIP_CAST_SPEED)
			self.CSPD_IMG.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideToolTip)

			self.MATT_IMG.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowToolTip, localeInfo.STAT_TOOLTIP_MAG_ATT)
			self.MATT_IMG.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideToolTip)

			self.MDEF_IMG.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowToolTip, localeInfo.STAT_TOOLTIP_MAG_DEF)
			self.MDEF_IMG.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideToolTip)

			self.ER_IMG.SAFE_SetStringEvent("MOUSE_OVER_IN", self.__ShowToolTip, localeInfo.STAT_TOOLTIP_REACTION)
			self.ER_IMG.SAFE_SetStringEvent("MOUSE_OVER_OUT", self.__HideToolTip)

		global SHOW_ONLY_ACTIVE_SKILL
		global HIDE_SUPPORT_SKILL_POINT
		if SHOW_ONLY_ACTIVE_SKILL or HIDE_SUPPORT_SKILL_POINT:
			self.GetChild("Support_Skill_Point_Label").Hide()

		self.soloEmotionSlot = self.GetChild("SoloEmotionSlot")
		self.dualEmotionSlot = self.GetChild("DualEmotionSlot")
		self.__SetEmotionSlot()

		if app.ENABLE_QUEST_RENEWAL:
			self.questScrollBar = self.GetChild("Quest_ScrollBar")
			self.questPageBoardWnd = self.GetChild("quest_object_board_window")
			self.questCategoryGroup = QuestCategoryGroup(self.questPageBoardWnd, self.questScrollBar)
		else:
			self.questShowingStartIndex = 0
			self.questScrollBar = self.GetChild("Quest_ScrollBar")
			self.questScrollBar.SetScrollEvent(ui.__mem_func__(self.OnQuestScroll))
			self.questSlot = self.GetChild("Quest_Slot")
			for i in xrange(quest.QUEST_MAX_NUM):
				self.questSlot.HideSlotBaseImage(i)
				self.questSlot.SetCoverButton(i,\
					"d:/ymir work/ui/game/quest/slot_button_01.sub",\
					"d:/ymir work/ui/game/quest/slot_button_02.sub",\
					"d:/ymir work/ui/game/quest/slot_button_03.sub",\
					"d:/ymir work/ui/game/quest/slot_button_03.sub", True)

			self.questNameList = []
			self.questLastTimeList = []
			self.questLastCountList = []
			for i in xrange(quest.QUEST_MAX_NUM):
				self.questNameList.append(self.GetChild("Quest_Name_0" + str(i)))
				self.questLastTimeList.append(self.GetChild("Quest_LastTime_0" + str(i)))
				self.questLastCountList.append(self.GetChild("Quest_LastCount_0" + str(i)))

		self.MainBoard = self.GetChild("board")
		self.ExpandBtn = ui.MakeButton(self.MainBoard, 240, 120, "", "d:/ymir work/ui/game/belt_inventory/", "btn_minimize_normal.tga", "btn_minimize_over.tga", "btn_minimize_down.tga")
		self.ExpandBtn.SetEvent(ui.__mem_func__(self.__ClickExpandButton))
		self.MinimizeBtn = ui.MakeButton(self.MainBoard, 240, 120, "", "d:/ymir work/ui/game/belt_inventory/", "btn_expand_normal.tga", "btn_expand_over.tga", "btn_expand_down.tga")
		self.MinimizeBtn.SetEvent(ui.__mem_func__(self.__ClickMinimizeButton))

	nextState = ("STATUS", "SKILL", "EMOTICON", "QUEST")
	def OnMouseWheel(self, delta):
		try:
			current_index = self.nextState.index(self.state)
		except ValueError:
			current_index = 0

		if delta < 0:
			next_index = min(current_index + 1, len(self.nextState)-1)
			next_element = self.nextState[next_index]
			self.__OnClickTabButton(next_element)
		else:
			prev_index = max(current_index - 1, 0)
			prev_element = self.nextState[prev_index]
			self.__OnClickTabButton(prev_element)

		return True

	def __InitCharacterDetailsUIButton(self):
		self.ExpandBtn.Show()
		self.MinimizeBtn.Hide()

	def __ClickExpandButton(self):
		#print "__ClickExpandButton"

		if not self.chDetailsWnd:
			self.chDetailsWnd = uiCharacterDetails.CharacterDetailsUI(self)
			self.chDetailsWnd.Show()
		else:
			self.chDetailsWnd.Show()

		self.ExpandBtn.Hide()
		self.MinimizeBtn.Show()

	def __ClickMinimizeButton(self):
		#print "__ClickMinimizeButton"

		self.chDetailsWnd.Hide()
		self.MinimizeBtn.Hide()
		self.ExpandBtn.Show()

	def OnMoveWindow(self, x, y):
		#print "OnMoveWindow x %s y %s" % (x, y)
		if self.chDetailsWnd:
			self.chDetailsWnd.AdjustPosition(x, y)

	def __SetSkillSlotEvent(self):
		for skillPageValue in self.skillPageDict.itervalues():
			skillPageValue.SetSlotStyle(wndMgr.SLOT_STYLE_NONE)
			skillPageValue.SetSelectItemSlotEvent(ui.__mem_func__(self.SelectSkill))
			skillPageValue.SetSelectEmptySlotEvent(ui.__mem_func__(self.SelectEmptySlot))
			skillPageValue.SetUnselectItemSlotEvent(ui.__mem_func__(self.ClickSkillSlot))
			skillPageValue.SetUseSlotEvent(ui.__mem_func__(self.ClickSkillSlot))
			skillPageValue.SetOverInItemEvent(ui.__mem_func__(self.OverInItem))
			skillPageValue.SetOverOutItemEvent(ui.__mem_func__(self.OverOutItem))
			skillPageValue.SetPressedSlotButtonEvent(ui.__mem_func__(self.OnPressedSlotButton))
			skillPageValue.AppendSlotButton("d:/ymir work/ui/game/windows/btn_plus_up.sub",\
											"d:/ymir work/ui/game/windows/btn_plus_over.sub",\
											"d:/ymir work/ui/game/windows/btn_plus_down.sub")

	def __SetEmotionSlot(self):

		self.emotionToolTip = uiToolTip.ToolTip()

		for slot in (self.soloEmotionSlot, self.dualEmotionSlot):
			slot.SetSlotStyle(wndMgr.SLOT_STYLE_NONE)
			slot.SetSelectItemSlotEvent(ui.__mem_func__(self.__SelectEmotion))
			slot.SetUnselectItemSlotEvent(ui.__mem_func__(self.__ClickEmotionSlot))
			slot.SetUseSlotEvent(ui.__mem_func__(self.__ClickEmotionSlot))
			slot.SetOverInItemEvent(ui.__mem_func__(self.__OverInEmotion))
			slot.SetOverOutItemEvent(ui.__mem_func__(self.__OverOutEmotion))
			slot.AppendSlotButton("d:/ymir work/ui/game/windows/btn_plus_up.sub",\
											"d:/ymir work/ui/game/windows/btn_plus_over.sub",\
											"d:/ymir work/ui/game/windows/btn_plus_down.sub")

		for slotIdx, datadict in emotion.EMOTION_DICT.items():
			emotionIdx = slotIdx

			slot = self.soloEmotionSlot
			if slotIdx > 50:
				slot = self.dualEmotionSlot

			slot.SetEmotionSlot(slotIdx, emotionIdx)
			slot.SetCoverButton(slotIdx)

	def __SelectEmotion(self, slotIndex):
		if not slotIndex in emotion.EMOTION_DICT:
			return

		if app.IsPressed(app.DIK_LCONTROL):
			# FIX: Added 0 for window_type requirement
			player.RequestAddToEmptyLocalQuickSlot(0, player.SLOT_TYPE_EMOTION, slotIndex)
			return

		# FIX: Added 0 for window_type requirement
		mouseModule.mouseController.AttachObject(self, player.SLOT_TYPE_EMOTION, slotIndex, slotIndex, 0)
		if getattr(app, "ENABLE_OPENGL", 0):
			self.Close()

	def __ClickEmotionSlot(self, slotIndex):
		print "click emotion"
		if not slotIndex in emotion.EMOTION_DICT:
			return

		print "check acting"
		if player.IsActingEmotion():
			return

		command = emotion.EMOTION_DICT[slotIndex]["command"]
		print "command", command

		if slotIndex > 50:
			vid = player.GetTargetVID()

			if 0 == vid or vid == player.GetMainCharacterIndex() or chr.IsNPC(vid) or chr.IsEnemy(vid):
				import chat
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.EMOTION_CHOOSE_ONE)
				return

			command += " " + chr.GetNameByVID(vid)

		print "send_command", command
		net.SendChatPacket(command)

	def ActEmotion(self, emotionIndex):
		self.__ClickEmotionSlot(emotionIndex)

	def __OverInEmotion(self, slotIndex):
		if self.emotionToolTip:

			if not slotIndex in emotion.EMOTION_DICT:
				return

			self.emotionToolTip.ClearToolTip()
			self.emotionToolTip.SetTitle(emotion.EMOTION_DICT[slotIndex]["name"])
			self.emotionToolTip.AlignHorizonalCenter()
			self.emotionToolTip.ShowToolTip()

	def __OverOutEmotion(self):
		if self.emotionToolTip:
			self.emotionToolTip.HideToolTip()

	def __BindEvent(self):
		for i in xrange(len(self.skillGroupButton)):
			self.skillGroupButton[i].SetEvent(lambda arg=i: self.__SelectSkillGroup(arg))

		if not app.ENABLE_QUEST_RENEWAL:
			self.RefreshQuest()
		self.__HideJobToolTip()

		tab_tooltips = {
			"STATUS"	: " «·Ê÷⁄ ",
			"SKILL"		: " «·„Â«—«  ",
			"EMOTICON"	: " «·√Õ«”Ì” ",
			"QUEST"		: " «·„Â«„ ",
		}

		for (tabKey, tabButton) in self.tabButtonDict.items():
			tabButton.SetEvent(ui.__mem_func__(self.__OnClickTabButton), tabKey)
			
			# Bind the thin board tooltip to each tab using the dictionary above
			tabButton.ShowToolTip = lambda arg=tab_tooltips.get(tabKey, ""): self.__ShowToolTip(arg)
			tabButton.HideToolTip = ui.__mem_func__(self.__HideToolTip)

		if ENABLE_CONQUEROR_UI:
			for (tabKey, tabButton) in self.tabSungmaButtonDict.items():
				tabButton.SetEvent(ui.__mem_func__(self.__OnClickTabSungmaButton), tabKey)
				if tabKey == "BASE":
					tabButton.ShowToolTip = lambda arg=" „” ÊÏ ": self.__ShowToolTip(arg)
					tabButton.HideToolTip = ui.__mem_func__(self.__HideToolTip)
				elif tabKey == "SUNGMA":
					tabButton.ShowToolTip = lambda arg=" „” ÊÏ «·»ÿ· ": self.__ShowToolTip(arg)
					tabButton.HideToolTip = ui.__mem_func__(self.__HideToolTip)

			if self.relicButton:
				self.relicButton.ShowToolTip = lambda arg=" ⁄·«Ê… «·√À— «·ﬁœÌ„ ": self.__ShowToolTip(arg)
				self.relicButton.HideToolTip = ui.__mem_func__(self.__HideToolTip)
				self.relicButton.SetEvent(ui.__mem_func__(self.__OnClickRelicButton))

			for (statusPlusKey, statusPlusButton) in self.statusConquerorPlusButtonDict.items():
				statusPlusButton.SAFE_SetEvent(self.__OnClickConquerorStatusPlusButton, statusPlusKey)
				statusPlusButton.ShowToolTip = lambda arg=statusPlusKey: self.__OverInStatButton(arg)
				statusPlusButton.HideToolTip = lambda arg=statusPlusKey: self.__OverOutStatButton()

		for (statusPlusKey, statusPlusButton) in self.statusPlusButtonDict.items():
			statusPlusButton.SAFE_SetEvent(self.__OnClickStatusPlusButton, statusPlusKey)
			statusPlusButton.SetShowToolTipEvent(ui.__mem_func__(self.__OverInStatButton), statusPlusKey)
			statusPlusButton.SetHideToolTipEvent(ui.__mem_func__(self.__OverOutStatButton), statusPlusKey)

		for (statusMinusKey, statusMinusButton) in self.statusMinusButtonDict.items():
			statusMinusButton.SAFE_SetEvent(self.__OnClickStatusMinusButton, statusMinusKey)
			statusMinusButton.SetShowToolTipEvent(ui.__mem_func__(self.__OverInStatMinusButton), statusMinusKey)
			statusMinusButton.SetHideToolTipEvent(ui.__mem_func__(self.__OverOutStatMinusButton), statusMinusKey)

		for titleBarValue in self.titleBarDict.itervalues():
			titleBarValue.SetCloseEvent(ui.__mem_func__(self.Close))
		if not app.ENABLE_QUEST_RENEWAL:
			self.questSlot.SetSelectItemSlotEvent(ui.__mem_func__(self.__SelectQuest))

	def __LoadWindow(self):
		if self.isLoaded == 1:
			return

		self.isLoaded = 1

		try:
			if localeInfo.IsARABIC():
				self.__LoadScript("UIScript/characterwindownewae.py")
			else:
				self.__LoadScript("UIScript/characterwindownew.py")

			if not app.ENABLE_CONQUEROR_LEVEL:
				self.GetChild("passive_expanded_btn").Hide()
				self.GetChild("change_base_button").Hide()
				self.GetChild("change_conqueror_button").Hide()
				# self.GetChild("Skill_Board").Hide()
				# self.GetChild("Skill_Board_expanded").Hide()
				try:
					self.GetChild("change_relic_button").Hide()
				except:
					pass
			self.__BindObject()
			self.__BindEvent()
		except:
			import exception
			exception.Abort("CharacterWindow.__LoadWindow")

		self.SetState("STATUS")
		if ENABLE_CONQUEROR_UI:
			self.SetSubState("BASE")

	def Destroy(self):
		self.Hide()
		if getattr(self, "mobileHeroStage", None):
			self.mobileHeroStage.Destroy()
			self.mobileHeroStage = None
		if getattr(self, "mobileCharOverlay", None):
			self.mobileCharOverlay.Hide()
			self.mobileCharOverlay = None
		if getattr(constInfo, "_g_wndCharacter", None) is not None:
			constInfo._g_wndCharacter = None
		self.OnRender = None
		if getattr(self, "_scaleEndChild", None):
			self._scaleEndChild.OnRender = None
			self._scaleEndChild.Hide()
			self._scaleEndChild = None
		self._mobileScaleHooked = False
		if self.chDetailsWnd:
			self.chDetailsWnd.OnRender = None
			if getattr(self.chDetailsWnd, "_scaleEndChild", None):
				self.chDetailsWnd._scaleEndChild.OnRender = None
				self.chDetailsWnd._scaleEndChild.Hide()
				self.chDetailsWnd._scaleEndChild = None
		self.ClearDictionary()

		self.__Initialize()

	def Close(self):
		if 0 != self.toolTipSkill:
			self.toolTipSkill.Hide()
		if self.chDetailsWnd and self.chDetailsWnd.IsShow():
			self.chDetailsWnd.Hide()
		if getattr(app, "ENABLE_OPENGL", 0) and self.IsShow() and getattr(self, "mobileCharOverlay", None):
			if not getattr(self, "mobileCharClosing", False):
				self.__HideMobileActionSpheres()
				self.mobileStatConfirmActive = False
				self.__SetStatModalWidgetsVisible(False)
				self.mobileCharClosing = True
				self.mobileCharStartVal = getattr(self, "mobileCharProgress", 1.0)
				self.mobileCharTarget = 0.0
				self.mobileCharAnimStart = app.GetTime()
				return
		self.Hide()

	def SetSkillToolTip(self, toolTipSkill):
		self.toolTipSkill = toolTipSkill

	if ENABLE_CONQUEROR_UI:
		def __OnClickConquerorStatusPlusButton(self, statusKey):
			try:
				statusConquerorPlusCommand=self.statusConquerorPlusCommandDict[statusKey]
				net.SendChatPacket(statusConquerorPlusCommand)
			except KeyError, msg:
				dbg.TraceError("CharacterWindow.__OnClickStatusPlusButton KeyError: %s", msg)

	def __OnClickStatusPlusButton(self, statusKey):
		try:
			statusPlusCommand=self.statusPlusCommandDict[statusKey]
			net.SendChatPacket(statusPlusCommand)
		except KeyError, msg:
			dbg.TraceError("CharacterWindow.__OnClickStatusPlusButton KeyError: %s", msg)

	def __OnClickStatusMinusButton(self, statusKey):
		try:
			statusMinusCommand=self.statusMinusCommandDict[statusKey]
			net.SendChatPacket(statusMinusCommand)
		except KeyError, msg:
			dbg.TraceError("CharacterWindow.__OnClickStatusMinusButton KeyError: %s", msg)


	def __OnClickTabButton(self, stateKey):
		self.SetState(stateKey)

	if ENABLE_CONQUEROR_UI:
		def __OnClickTabSungmaButton(self, stateKey):
			self.SetSubState(stateKey)

	def __OnClickRelicButton(self):
			import chat
			chat.AppendChat(chat.CHAT_TYPE_INFO, " ⁄·«Ê… «·√À— ﬁœÌ„ €Ì— „›⁄·… ·œÌﬂ. ")
			if self.relicButton:
				self.relicButton.SetUp()

	def SetState(self, stateKey):

		self.state = stateKey

		if getattr(app, "ENABLE_OPENGL", 0) and getattr(self, "mobileCharOverlay", None):
			self.__SyncMobileCharTabVisibility()
			if stateKey != "DETAILS":
				for (tabKey, tabButton) in self.tabButtonDict.items():
					if stateKey != tabKey:
						tabButton.SetUp()
			return

		for (tabKey, tabButton) in self.tabButtonDict.items():
			if stateKey!=tabKey:
				tabButton.SetUp()

		for tabValue in self.tabDict.itervalues():
			tabValue.Hide()

		for pageValue in self.pageDict.itervalues():
			pageValue.Hide()

		for titleBarValue in self.titleBarDict.itervalues():
			titleBarValue.Hide()

		self.titleBarDict[stateKey].Show()
		self.tabDict[stateKey].Show()
		self.pageDict[stateKey].Show()


	def GetState(self):
		return self.state

	if ENABLE_CONQUEROR_UI:
		def SetSubState(self, stateSubKey):

			self.substate = stateSubKey

			for (tabKey, tabButton) in self.tabSungmaButtonDict.items():
				if stateSubKey!=tabKey:
					tabButton.SetUp()

			for pageValue in self.SungmaPageDict.itervalues():
				pageValue.Hide()

			self.__RefreshStatusPlusButtonList()
			self.SungmaPageDict[stateSubKey].Show()


		def GetSubState(self):
			return self.substate

	def __GetTotalAtkText(self):
		minAtk = player.GetStatus(player.ATT_MIN)
		maxAtk = player.GetStatus(player.ATT_MAX)
		atkBonus = player.GetStatus(player.ATT_BONUS)
		attackerBonus = player.GetStatus(player.ATTACKER_BONUS)

		atkBonusElements = 0
		if app.ELEMENT_SPELL_WORLDARD:
			atkBonusElements = player.GetStatus(player.ATT_ELEMENTS) * 1

		totalMin = minAtk + atkBonus + attackerBonus
		totalMax = maxAtk + atkBonus + attackerBonus

		if app.ENABLE_CONQUEROR_LEVEL:
			import constInfo
			req_str = getattr(constInfo, "SUNGMA_REQ_STR", 0)
			# If the map has a requirement and the player doesn't meet it, cut UI attack in half
			if req_str > 0 and player.GetStatus(player.SUNGMA_STR) < req_str:
				totalMin = int(totalMin / 2)
				totalMax = int(totalMax / 2)

		if minAtk == maxAtk:
			return "%d" % totalMin
		else:
			return "%d-%d" % (totalMin, totalMax)

	def __GetTotalMagAtkText(self):
		minMagAtk=player.GetStatus(player.MAG_ATT)+player.GetStatus(player.MIN_MAGIC_WEP)
		maxMagAtk=player.GetStatus(player.MAG_ATT)+player.GetStatus(player.MAX_MAGIC_WEP)

		if app.ENABLE_CONQUEROR_LEVEL:
			import constInfo
			req_str = getattr(constInfo, "SUNGMA_REQ_STR", 0)
			# If the map has a requirement and the player doesn't meet it, cut UI magic attack in half
			if req_str > 0 and player.GetStatus(player.SUNGMA_STR) < req_str:
				minMagAtk = int(minMagAtk / 2)
				maxMagAtk = int(maxMagAtk / 2)

		if minMagAtk==maxMagAtk:
			return "%d" % (minMagAtk)
		else:
			return "%d-%d" % (minMagAtk, maxMagAtk)

	def __GetTotalDefText(self):
		defValue=player.GetStatus(player.DEF_GRADE)
		if constInfo.ADD_DEF_BONUS_ENABLE:
			defValue+=player.GetStatus(player.DEF_BONUS)
		return "%d" % (defValue)

	def RefreshStatus(self):
		if self.isLoaded==0:
			return

		try:
			if app.ENABLE_CONQUEROR_LEVEL:
				if player.GetStatus(player.CONQUEROR_LEVEL) >= 1:
					self.GetChild("Level_Value").SetText(str(player.GetStatus(player.CONQUEROR_LEVEL)))
					self.GetChild("Exp_Value").SetText(str(unsigned32(player.GetConquerorEXP())))
					self.GetChild("RestExp_Value").SetText(str(unsigned32(player.GetStatus(player.CONQUEROR_NEXT_EXP)) - unsigned32(player.GetStatus(player.CONQUEROR_EXP))))
				else:
					self.GetChild("Level_Value").SetText(str(player.GetStatus(player.LEVEL)))
					self.GetChild("Exp_Value").SetText(str(unsigned32(player.GetEXP())))
					self.GetChild("RestExp_Value").SetText(str(unsigned32(player.GetStatus(player.NEXT_EXP)) - unsigned32(player.GetStatus(player.EXP))))
			else:
				self.GetChild("Level_Value").SetText(str(player.GetStatus(player.LEVEL)))
				self.GetChild("Exp_Value").SetText(str(unsigned32(player.GetEXP())))
				self.GetChild("RestExp_Value").SetText(str(unsigned32(player.GetStatus(player.NEXT_EXP)) - unsigned32(player.GetStatus(player.EXP))))
			self.GetChild("HP_Value").SetText(str(player.GetStatus(player.HP)) + '/' + str(player.GetStatus(player.MAX_HP)))
			self.GetChild("SP_Value").SetText(str(player.GetStatus(player.SP)) + '/' + str(player.GetStatus(player.MAX_SP)))

			self.GetChild("STR_Value").SetText(str(player.GetStatus(player.ST)))
			self.GetChild("DEX_Value").SetText(str(player.GetStatus(player.DX)))
			self.GetChild("HTH_Value").SetText(str(player.GetStatus(player.HT)))
			self.GetChild("INT_Value").SetText(str(player.GetStatus(player.IQ)))
			if not app.ENABLE_CONQUEROR_LEVEL:
				self.GetChild("sungma_str_value").SetText(str("0"))
				self.GetChild("sungma_hp_value").SetText(str("0"))
				self.GetChild("sungma_move_value").SetText(str("0"))
				self.GetChild("sungma_immune_value").SetText(str("0"))

			self.GetChild("ATT_Value").SetText(self.__GetTotalAtkText())
			self.GetChild("DEF_Value").SetText(self.__GetTotalDefText())

			self.GetChild("MATT_Value").SetText(self.__GetTotalMagAtkText())
			#self.GetChild("MATT_Value").SetText(str(player.GetStatus(player.MAG_ATT)))

			self.GetChild("MDEF_Value").SetText(str(player.GetStatus(player.MAG_DEF)))
			self.GetChild("ASPD_Value").SetText(str(player.GetStatus(player.ATT_SPEED)))
			self.GetChild("MSPD_Value").SetText(str(player.GetStatus(player.MOVING_SPEED)))
			self.GetChild("CSPD_Value").SetText(str(player.GetStatus(player.CASTING_SPEED)))
			self.GetChild("ER_Value").SetText(str(player.GetStatus(player.EVADE_RATE)))

			self.GetChild("sungma_str_value").SetText(str(player.GetStatus(player.SUNGMA_STR)))
			self.GetChild("sungma_hp_value").SetText(str(player.GetStatus(player.SUNGMA_HP)))
			self.GetChild("sungma_move_value").SetText(str(player.GetStatus(player.SUNGMA_MOVE)))
			self.GetChild("sungma_immune_value").SetText(str(player.GetStatus(player.SUNGMA_INMUNE)))

		except:
			#import exception
			#exception.Abort("CharacterWindow.RefreshStatus.BindObject")
			## ??? ?? ??
			pass

		self.__RefreshStatusPlusButtonList()
		self.__RefreshStatusMinusButtonList()
		self.RefreshAlignment()

		if self.refreshToolTip:
			self.refreshToolTip()

		if self.chDetailsWnd and self.chDetailsWnd.IsShow():
			self.chDetailsWnd.RefreshLabel()

	def __RefreshStatusPlusButtonList(self):
		if self.isLoaded==0:
			return
		if app.ENABLE_CONQUEROR_LEVEL:
			if self.GetSubState() == "SUNGMA":
				statusPlusPoint=player.GetStatus(player.CONQUEROR_POINT)
			else:
				statusPlusPoint=player.GetStatus(player.STAT)
		else:
			statusPlusPoint=player.GetStatus(player.STAT)

		if statusPlusPoint>0:
			self.statusPlusValue.SetText(str(statusPlusPoint))
			self.statusPlusLabel.Show()
			
			# Check which tab is open and display the correct set of buttons
			if self.GetSubState() == "SUNGMA":
				self.ShowConquerorStatusPlusButtonList()
				self.HideStatusPlusButtonList()
			else:
				self.ShowStatusPlusButtonList()
				self.HideConquerorStatusPlusButtonList()
		else:
			self.statusPlusValue.SetText(str(0))
			self.statusPlusLabel.Hide()
			
			# Always hide both button types when points reach 0
			self.HideStatusPlusButtonList()
			self.HideConquerorStatusPlusButtonList()

	def __RefreshStatusMinusButtonList(self):
		if self.isLoaded==0:
			return

		statusMinusPoint=self.__GetStatMinusPoint()

		if statusMinusPoint>0:
			self.__ShowStatusMinusButtonList()
		else:
			self.__HideStatusMinusButtonList()

	def RefreshAlignment(self):
		point, grade = player.GetAlignmentData()

		import colorInfo
		COLOR_DICT = {	0 : colorInfo.TITLE_RGB_GOOD_4,
						1 : colorInfo.TITLE_RGB_GOOD_3,
						2 : colorInfo.TITLE_RGB_GOOD_2,
						3 : colorInfo.TITLE_RGB_GOOD_1,
						4 : colorInfo.TITLE_RGB_NORMAL,
						5 : colorInfo.TITLE_RGB_EVIL_1,
						6 : colorInfo.TITLE_RGB_EVIL_2,
						7 : colorInfo.TITLE_RGB_EVIL_3,
						8 : colorInfo.TITLE_RGB_EVIL_4, }
		colorList = COLOR_DICT.get(grade, colorInfo.TITLE_RGB_NORMAL)
		gradeColor = ui.GenerateColor(colorList[0], colorList[1], colorList[2])

		self.toolTipAlignment.ClearToolTip()
		# FIX: Force reset the width for the alignment tooltip
		if hasattr(self.toolTipAlignment, "defToolTipWidth"):
			self.toolTipAlignment.toolTipWidth = self.toolTipAlignment.defToolTipWidth
		else:
			self.toolTipAlignment.toolTipWidth = 130
			
		self.toolTipAlignment.AutoAppendTextLine(localeInfo.TITLE_NAME_LIST[grade], gradeColor)
		self.toolTipAlignment.AutoAppendTextLine(localeInfo.ALIGNMENT_NAME + str(point))
		self.toolTipAlignment.AlignHorizonalCenter()

	def __ShowStatusMinusButtonList(self):
		for (stateMinusKey, statusMinusButton) in self.statusMinusButtonDict.items():
			statusMinusButton.Show()

	def __HideStatusMinusButtonList(self):
		for (stateMinusKey, statusMinusButton) in self.statusMinusButtonDict.items():
			statusMinusButton.Hide()

	def ShowStatusPlusButtonList(self):
		for (statePlusKey, statusPlusButton) in self.statusPlusButtonDict.items():
			statusPlusButton.Show()

	def HideStatusPlusButtonList(self):
		for (statePlusKey, statusPlusButton) in self.statusPlusButtonDict.items():
			statusPlusButton.Hide()

	if ENABLE_CONQUEROR_UI:
		def ShowConquerorStatusPlusButtonList(self):
			for (statePlusKey, statusPlusButton) in self.statusConquerorPlusButtonDict.items():
				statusPlusButton.Show()

		def HideConquerorStatusPlusButtonList(self):
			for (statePlusKey, statusPlusButton) in self.statusConquerorPlusButtonDict.items():
				statusPlusButton.Hide()

	def SelectSkill(self, skillSlotIndex):

		mouseController = mouseModule.mouseController

		if FALSE == mouseController.isAttached():

			srcSlotIndex = self.__RealSkillSlotToSourceSlot(skillSlotIndex)
			selectedSkillIndex = player.GetSkillIndex(srcSlotIndex)

			if skill.CanUseSkill(selectedSkillIndex):

				if app.IsPressed(app.DIK_LCONTROL):
					# FIX: Added 0 for window_type requirement
					player.RequestAddToEmptyLocalQuickSlot(0, player.SLOT_TYPE_SKILL, srcSlotIndex)
					return

				# FIX: Added 0 for window_type requirement
				mouseController.AttachObject(self, player.SLOT_TYPE_SKILL, srcSlotIndex, selectedSkillIndex, 0)
				if getattr(app, "ENABLE_OPENGL", 0):
					self.Close()

		else:

			mouseController.DeattachObject()

	def SelectEmptySlot(self, SlotIndex):
		mouseModule.mouseController.DeattachObject()

	## ToolTip
	def OverInItem(self, slotNumber):

		if mouseModule.mouseController.isAttached():
			return

		if 0 == self.toolTipSkill:
			return

		srcSlotIndex = self.__RealSkillSlotToSourceSlot(slotNumber)
		skillIndex = player.GetSkillIndex(srcSlotIndex)
		skillLevel = player.GetSkillLevel(srcSlotIndex)
		skillGrade = player.GetSkillGrade(srcSlotIndex)
		skillType = skill.GetSkillType(skillIndex)

		## ACTIVE
		if skill.SKILL_TYPE_ACTIVE == skillType:
			overInSkillGrade = self.__GetSkillGradeFromSlot(slotNumber)

			if overInSkillGrade == skill.SKILL_GRADE_COUNT-1 and skillGrade == skill.SKILL_GRADE_COUNT:
				self.toolTipSkill.SetSkillNew(srcSlotIndex, skillIndex, skillGrade, skillLevel)
			elif overInSkillGrade == skillGrade:
				self.toolTipSkill.SetSkillNew(srcSlotIndex, skillIndex, overInSkillGrade, skillLevel)
			else:
				self.toolTipSkill.SetSkillOnlyName(srcSlotIndex, skillIndex, overInSkillGrade)

		else:
			self.toolTipSkill.SetSkillNew(srcSlotIndex, skillIndex, skillGrade, skillLevel)

	def OverOutItem(self):
		if 0 != self.toolTipSkill:
			self.toolTipSkill.HideToolTip()

	## Quest
	if not app.ENABLE_QUEST_RENEWAL:
		## Quest
		def __SelectQuest(self, slotIndex):
			questIndex = quest.GetQuestIndex(self.questShowingStartIndex+slotIndex)

			import event
			event.QuestButtonClick(-2147483648 + questIndex)

	if app.ENABLE_QUEST_RENEWAL:
		def RefreshQuest(self, quest_type, quest_index):
			if not self.isLoaded or not self.questCategoryGroup:
				return

			try:
				(quest_type, is_confirmed, quest_name, quest_icon, quest_counter_name, quest_counter_value) = quest.GetQuestData(quest_index)
				(last_clock_name, last_clock_time) = quest.GetQuestLastTime(quest_index)

				if self.questCategoryGroup:
					self.questCategoryGroup.ReplaceQuest(quest_type, quest_index, is_confirmed, [quest_name, [last_clock_name, last_clock_time], [quest_counter_name, quest_counter_value]])
			except TypeError:
				return

		def DeleteQuest(self, quest_type, quest_index):
			self.questCategoryGroup.DeleteQuest(quest_type, quest_index)

		def OpenQuestCategory(self, quest_type, close_all):
			self.questCategoryGroup.OpenCategory(quest_type, close_all)
	else:
		def RefreshQuest(self):
			if self.isLoaded == 0:
				return

			questCount = quest.GetQuestCount()
			questRange = range(quest.QUEST_MAX_NUM)

			if questCount > quest.QUEST_MAX_NUM:
				self.questScrollBar.Show()
			else:
				self.questScrollBar.Hide()

			for i in questRange[:questCount]:
				(questName, questIcon, questCounterName, questCounterValue) = quest.GetQuestData(self.questShowingStartIndex + i)

				self.questNameList[i].SetText(questName)
				self.questNameList[i].Show()
				self.questLastCountList[i].Show()
				self.questLastTimeList[i].Show()

				if len(questCounterName) > 0:
					self.questLastCountList[i].SetText("%s : %d" % (questCounterName, questCounterValue))
				else:
					self.questLastCountList[i].SetText("")

				## Icon
				self.questSlot.SetSlot(i, i, 1, 1, questIcon)

			for i in questRange[questCount:]:
				self.questNameList[i].Hide()
				self.questLastTimeList[i].Hide()
				self.questLastCountList[i].Hide()
				self.questSlot.ClearSlot(i)
				self.questSlot.HideSlotBaseImage(i)

			self.__UpdateQuestClock()

		def __UpdateQuestClock(self):
			if "QUEST" == self.state:
				# QUEST_LIMIT_COUNT_BUG_FIX
				for i in xrange(min(quest.GetQuestCount(), quest.QUEST_MAX_NUM)):
				# END_OF_QUEST_LIMIT_COUNT_BUG_FIX
					(lastName, lastTime) = quest.GetQuestLastTime(i)

					clockText = localeInfo.QUEST_UNLIMITED_TIME
					if len(lastName) > 0:
						if lastTime <= 0:
							clockText = localeInfo.QUEST_TIMEOVER
						else:
							questLastMinute = lastTime / 60
							questLastSecond = lastTime % 60

							clockText = lastName + " : "

							if questLastMinute > 0:
								clockText += str(questLastMinute) + localeInfo.QUEST_MIN
								if questLastSecond > 0:
									clockText += " "

							if questLastSecond > 0:
								clockText += str(questLastSecond) + localeInfo.QUEST_SEC

					self.questLastTimeList[i].SetText(clockText)

	def __GetStatMinusPoint(self):
		POINT_STAT_RESET_COUNT = 112
		return player.GetStatus(POINT_STAT_RESET_COUNT)

	def __OverInStatMinusButton(self, stat):
		try:
			self.__ShowStatToolTip(self.STAT_MINUS_DESCRIPTION[stat] % self.__GetStatMinusPoint())
		except KeyError:
			pass

		self.refreshToolTip = lambda arg=stat: self.__OverInStatMinusButton(arg)

	def __OverOutStatMinusButton(self):
		self.__HideStatToolTip()
		self.refreshToolTip = 0

	def __OverInStatButton(self, stat):
		try:
			self.__ShowStatToolTip(self.STAT_DESCRIPTION[stat])
		except KeyError:
			pass

	def __OverOutStatButton(self):
		self.__HideStatToolTip()

	def __ShowStatToolTip(self, statDesc):
		self.toolTip.ClearToolTip()
		# FIX: Force reset the width to prevent the tooltip from permanently expanding
		if hasattr(self.toolTip, "defToolTipWidth"):
			self.toolTip.toolTipWidth = self.toolTip.defToolTipWidth
		else:
			self.toolTip.toolTipWidth = 190
			
		self.toolTip.AppendTextLine(statDesc)
		self.toolTip.Show()

	def __HideStatToolTip(self):
		self.toolTip.Hide()

	def OnPressEscapeKey(self):
		self.Close()
		return TRUE

	def OnUpdate(self):
		if not app.ENABLE_QUEST_RENEWAL:
			self.__UpdateQuestClock()
		if getattr(app, "ENABLE_OPENGL", 0) and getattr(self, "mobileHeroStage", None):
			self.mobileHeroStage.Update()
		if getattr(app, "ENABLE_OPENGL", 0) and getattr(self, "mobileCharClosing", False):
			elapsed = app.GetTime() - getattr(self, "mobileCharAnimStart", 0.0)
			if elapsed >= max(0.05, self.MOBILE_CHAR_ANIM_DURATION):
				self.mobileCharClosing = False
				self.mobileCharProgress = 0.0
				self.Hide()

	## Skill Process
	def __RefreshSkillPage(self, name, slotCount):
		global SHOW_LIMIT_SUPPORT_SKILL_LIST

		skillPage = self.skillPageDict[name]

		startSlotIndex = skillPage.GetStartIndex()
		if "ACTIVE" == name:
			if self.PAGE_HORSE == self.curSelectedSkillGroup:
				startSlotIndex += slotCount

		getSkillType=skill.GetSkillType
		getSkillIndex=player.GetSkillIndex
		getSkillGrade=player.GetSkillGrade
		getSkillLevel=player.GetSkillLevel
		getSkillLevelUpPoint=skill.GetSkillLevelUpPoint
		getSkillMaxLevel=skill.GetSkillMaxLevel
		for i in xrange(slotCount+1):

			slotIndex = i + startSlotIndex
			skillIndex = getSkillIndex(slotIndex)

			for j in xrange(skill.SKILL_GRADE_COUNT):
				skillPage.ClearSlot(self.__GetRealSkillSlot(j, i))

			if 0 == skillIndex:
				continue

			skillGrade = getSkillGrade(slotIndex)
			skillLevel = getSkillLevel(slotIndex)
			skillType = getSkillType(skillIndex)

			## ?? ?? ?? ??
			if player.SKILL_INDEX_RIDING == skillIndex:
				if 1 == skillGrade:
					skillLevel += 19
				elif 2 == skillGrade:
					skillLevel += 29
				elif 3 == skillGrade:
					skillLevel = 40

				skillPage.SetSkillSlotNew(slotIndex, skillIndex, max(skillLevel-1, 0), skillLevel)
				skillPage.SetSlotCount(slotIndex, skillLevel)

			## ACTIVE
			elif skill.SKILL_TYPE_ACTIVE == skillType:
				for j in xrange(skill.SKILL_GRADE_COUNT):
					realSlotIndex = self.__GetRealSkillSlot(j, slotIndex)
					skillPage.SetSkillSlotNew(realSlotIndex, skillIndex, j, skillLevel)
					skillPage.SetCoverButton(realSlotIndex)

					if (skillGrade == skill.SKILL_GRADE_COUNT) and j == (skill.SKILL_GRADE_COUNT-1):
						skillPage.SetSlotCountNew(realSlotIndex, skillGrade, skillLevel)
					elif (not self.__CanUseSkillNow()) or (skillGrade != j):
						skillPage.SetSlotCount(realSlotIndex, 0)
						skillPage.DisableCoverButton(realSlotIndex)
					else:
						skillPage.SetSlotCountNew(realSlotIndex, skillGrade, skillLevel)

			## ??
			else:
				if not SHOW_LIMIT_SUPPORT_SKILL_LIST or skillIndex in SHOW_LIMIT_SUPPORT_SKILL_LIST:
					realSlotIndex = self.__GetETCSkillRealSlotIndex(slotIndex)
					skillPage.SetSkillSlot(realSlotIndex, skillIndex, skillLevel)
					skillPage.SetSlotCountNew(realSlotIndex, skillGrade, skillLevel)

					if skill.CanUseSkill(skillIndex):
						skillPage.SetCoverButton(realSlotIndex)

			skillPage.RefreshSlot()


	def RefreshSkill(self):

		if self.isLoaded==0:
			return

		if self.__IsChangedHorseRidingSkillLevel():
			self.RefreshCharacter()
			return


		global SHOW_ONLY_ACTIVE_SKILL
		if SHOW_ONLY_ACTIVE_SKILL:
			self.__RefreshSkillPage("ACTIVE", self.ACTIVE_PAGE_SLOT_COUNT)
		else:
			self.__RefreshSkillPage("ACTIVE", self.ACTIVE_PAGE_SLOT_COUNT)
			self.__RefreshSkillPage("SUPPORT", self.SUPPORT_PAGE_SLOT_COUNT)

		self.RefreshSkillPlusButtonList()
		if getattr(app, "ENABLE_OPENGL", 0) and getattr(self, "mobileSkillSlotWnd", None) and self.mobileSkillSlotWnd.IsShow():
			sw = wndMgr.GetScreenWidth()
			drawerW = max(480, int(sw * self.MOBILE_CHAR_DRAWER_WIDTH_RATIO))
			sidebarW = max(135, int(drawerW * self.MOBILE_CHAR_SIDEBAR_RATIO))
			self.__RebuildMobileSkillSlots(drawerW - sidebarW - 28)

	def CanShowPlusButton(self, skillIndex, skillLevel, curStatPoint):

		## ??? ???
		if 0 == skillIndex:
			return FALSE

		## ??? ??? ?????
		if not skill.CanLevelUpSkill(skillIndex, skillLevel):
			return FALSE

		return TRUE

	def __RefreshSkillPlusButton(self, name):
		global HIDE_SUPPORT_SKILL_POINT
		if HIDE_SUPPORT_SKILL_POINT and "SUPPORT" == name:
			return

		slotWindow = self.skillPageDict[name]
		slotWindow.HideAllSlotButton()

		slotStatType = self.skillPageStatDict[name]
		if 0 == slotStatType:
			return

		statPoint = player.GetStatus(slotStatType)
		startSlotIndex = slotWindow.GetStartIndex()
		if "HORSE" == name:
			startSlotIndex += self.ACTIVE_PAGE_SLOT_COUNT

		if statPoint > 0:
			for i in xrange(self.PAGE_SLOT_COUNT):
				slotIndex = i + startSlotIndex
				skillIndex = player.GetSkillIndex(slotIndex)
				skillGrade = player.GetSkillGrade(slotIndex)
				skillLevel = player.GetSkillLevel(slotIndex)

				if skillIndex == 0:
					continue
				if skillGrade != 0:
					continue

				if name == "HORSE":
					if player.GetStatus(player.LEVEL) >= skill.GetSkillLevelLimit(skillIndex):
						if skillLevel < 20:
							slotWindow.ShowSlotButton(self.__GetETCSkillRealSlotIndex(slotIndex))

				else:
					if "SUPPORT" == name:
						if not SHOW_LIMIT_SUPPORT_SKILL_LIST or skillIndex in SHOW_LIMIT_SUPPORT_SKILL_LIST:
							if self.CanShowPlusButton(skillIndex, skillLevel, statPoint):
								slotWindow.ShowSlotButton(slotIndex)
					else:
						# FIXED: Prevents phantom + buttons from spawning for hidden Lycan skills
						# that exceed the physical slot limit in the UI layout.
						if i >= self.ACTIVE_PAGE_SLOT_COUNT:
							continue

						if self.CanShowPlusButton(skillIndex, skillLevel, statPoint):
							slotWindow.ShowSlotButton(slotIndex)


	def RefreshSkillPlusButtonList(self):

		if self.isLoaded==0:
			return

		self.RefreshSkillPlusPointLabel()

		if not self.__CanUseSkillNow():
			return

		try:
			if self.PAGE_HORSE == self.curSelectedSkillGroup:
				self.__RefreshSkillPlusButton("HORSE")
			else:
				self.__RefreshSkillPlusButton("ACTIVE")

			self.__RefreshSkillPlusButton("SUPPORT")

		except:
			import exception
			exception.Abort("CharacterWindow.RefreshSkillPlusButtonList.BindObject")

	def RefreshSkillPlusPointLabel(self):
		if self.isLoaded==0:
			return

		if self.PAGE_HORSE == self.curSelectedSkillGroup:
			activeStatPoint = player.GetStatus(player.SKILL_HORSE)
			self.activeSkillPointValue.SetText(str(activeStatPoint))

		else:
			activeStatPoint = player.GetStatus(player.SKILL_ACTIVE)
			self.activeSkillPointValue.SetText(str(activeStatPoint))

		supportStatPoint = max(0, player.GetStatus(player.SKILL_SUPPORT))
		self.supportSkillPointValue.SetText(str(supportStatPoint))

	## Skill Level Up Button
	def OnPressedSlotButton(self, slotNumber):
		srcSlotIndex = self.__RealSkillSlotToSourceSlot(slotNumber)

		skillIndex = player.GetSkillIndex(srcSlotIndex)
		curLevel = player.GetSkillLevel(srcSlotIndex)
		maxLevel = skill.GetSkillMaxLevel(skillIndex)

		net.SendChatPacket("/skillup " + str(skillIndex))

	## Use Skill
	def ClickSkillSlot(self, slotIndex):

		srcSlotIndex = self.__RealSkillSlotToSourceSlot(slotIndex)
		skillIndex = player.GetSkillIndex(srcSlotIndex)
		skillType = skill.GetSkillType(skillIndex)

		if not self.__CanUseSkillNow():
			if skill.SKILL_TYPE_ACTIVE == skillType:
				return

		for slotWindow in self.skillPageDict.values():
			if slotWindow.HasSlot(slotIndex):
				if skill.CanUseSkill(skillIndex):
					player.ClickSkillSlot(srcSlotIndex)
					return

		mouseModule.mouseController.DeattachObject()

	def OnUseSkill(self, slotIndex, coolTime):

		skillIndex = player.GetSkillIndex(slotIndex)
		skillType = skill.GetSkillType(skillIndex)

		## ACTIVE
		if skill.SKILL_TYPE_ACTIVE == skillType:
			skillGrade = player.GetSkillGrade(slotIndex)
			slotIndex = self.__GetRealSkillSlot(skillGrade, slotIndex)
		## ETC
		else:
			slotIndex = self.__GetETCSkillRealSlotIndex(slotIndex)

		for slotWindow in self.skillPageDict.values():
			if slotWindow.HasSlot(slotIndex):
				slotWindow.SetSlotCoolTime(slotIndex, coolTime)
				return

	def OnActivateSkill(self, slotIndex):

		skillGrade = player.GetSkillGrade(slotIndex)
		slotIndex = self.__GetRealSkillSlot(skillGrade, slotIndex)

		for slotWindow in self.skillPageDict.values():
			if slotWindow.HasSlot(slotIndex):
				slotWindow.ActivateSlot(slotIndex)
				return

	def OnDeactivateSkill(self, slotIndex):

		skillGrade = player.GetSkillGrade(slotIndex)
		slotIndex = self.__GetRealSkillSlot(skillGrade, slotIndex)

		for slotWindow in self.skillPageDict.values():
			if slotWindow.HasSlot(slotIndex):
				slotWindow.DeactivateSlot(slotIndex)
				return

	def __ShowJobToolTip(self):
		self.toolTipJob.ShowToolTip()

	def __HideJobToolTip(self):
		self.toolTipJob.HideToolTip()

	def __SetJobText(self, mainJob, subJob):
		if player.GetStatus(player.LEVEL)<5:
			subJob=0

		if 949 == app.GetDefaultCodePage():
			self.toolTipJob.ClearToolTip()

			try:
				jobInfoTitle=localeInfo.JOBINFO_TITLE[mainJob][subJob]
				jobInfoData=localeInfo.JOBINFO_DATA_LIST[mainJob][subJob]
			except IndexError:
				print "uiCharacter.CharacterWindow.__SetJobText(mainJob=%d, subJob=%d)" % (mainJob, subJob)
				return

			self.toolTipJob.AutoAppendTextLine(jobInfoTitle)
			self.toolTipJob.AppendSpace(5)

			for jobInfoDataLine in jobInfoData:
				self.toolTipJob.AutoAppendTextLine(jobInfoDataLine)

			self.toolTipJob.AlignHorizonalCenter()

	def __ShowAlignmentToolTip(self):
		self.toolTipAlignment.ShowToolTip()

	def __HideAlignmentToolTip(self):
		self.toolTipAlignment.HideToolTip()

	if ENABLE_CONQUEROR_UI:

		def __ShowToolTip(self, tooltip_text):
			self.toolTipConquerorInfoButton.ClearToolTip()
			# FIX: Force reset the width so AutoAppendTextLine wraps correctly
			if hasattr(self.toolTipConquerorInfoButton, "defToolTipWidth"):
				self.toolTipConquerorInfoButton.toolTipWidth = self.toolTipConquerorInfoButton.defToolTipWidth
			else:
				self.toolTipConquerorInfoButton.toolTipWidth = 190
				
			self.toolTipConquerorInfoButton.AutoAppendTextLine(tooltip_text)
			self.toolTipConquerorInfoButton.AlignHorizonalCenter()
			self.toolTipConquerorInfoButton.ShowToolTip()

		def __HideToolTip(self):
			self.toolTipConquerorInfoButton.HideToolTip()

	def RefreshCharacter(self):

		if self.isLoaded==0:
			return

		## Name
		try:
			characterName = player.GetName()
			guildName = player.GetGuildName()
			self.characterNameValue.SetText(characterName)
			self.guildNameValue.SetText(guildName)
			if not guildName:
				if localeInfo.IsARABIC():
					self.characterNameSlot.SetPosition(190, 34)
				else:
					self.characterNameSlot.SetPosition(109, 34)

				self.guildNameSlot.Hide()
			else:
				if localeInfo.IsJAPAN():
					self.characterNameSlot.SetPosition(143, 34)
				else:
					self.characterNameSlot.SetPosition(153, 34)
				self.guildNameSlot.Show()
		except:
			import exception
			exception.Abort("CharacterWindow.RefreshCharacter.BindObject")

		race = net.GetMainActorRace()
		group = net.GetMainActorSkillGroup()
		empire = net.GetMainActorEmpire()

		## Job Text
		job = chr.RaceToJob(race)
		self.__SetJobText(job, group)

		## FaceImage
		try:
			faceImageName = FACE_IMAGE_DICT[race]

			try:
				self.faceImage.LoadImage(faceImageName)
			except:
				print "CharacterWindow.RefreshCharacter(race=%d, faceImageName=%s)" % (race, faceImageName)
				self.faceImage.Hide()

		except KeyError:
			self.faceImage.Hide()

		## GroupName
		self.__SetSkillGroupName(race, group)

		## Skill
		if 0 == group:
			self.__SelectSkillGroup(0)

		else:
			self.__SetSkillSlotData(race, group, empire)

			if self.__CanUseHorseSkill():
				self.__SelectSkillGroup(0)

	def __SetSkillGroupName(self, race, group):

		job = chr.RaceToJob(race)

		if not self.SKILL_GROUP_NAME_DICT.has_key(job):
			return

		nameList = self.SKILL_GROUP_NAME_DICT[job]

		if 0 == group:
			self.skillGroupButton1.SetText(nameList[1])
			self.skillGroupButton2.SetText(nameList[2])
			self.skillGroupButton1.Show()
			self.skillGroupButton2.Show()
			self.activeSkillGroupName.Hide()
			if app.ENABLE_WOLFMAN_CHARACTER and playerSettingModule.RACE_WOLFMAN_M == race:
				self.skillGroupButton2.Hide()
		else:

			if self.__CanUseHorseSkill():
				self.activeSkillGroupName.Hide()
				self.skillGroupButton1.SetText(nameList.get(group, "Noname"))
				self.skillGroupButton2.SetText(localeInfo.SKILL_GROUP_HORSE)
				self.skillGroupButton1.Show()
				self.skillGroupButton2.Show()

			else:
				self.activeSkillGroupName.SetText(nameList.get(group, "Noname"))
				self.activeSkillGroupName.Show()
				self.skillGroupButton1.Hide()
				self.skillGroupButton2.Hide()

	def __SetSkillSlotData(self, race, group, empire=0):

		## SkillIndex
		playerSettingModule.RegisterSkill(race, group, empire)

		## Event
		self.__SetSkillSlotEvent()

		## Refresh
		self.RefreshSkill()

	def __SelectSkillGroup(self, index):
		for btn in self.skillGroupButton:
			btn.SetUp()
		self.skillGroupButton[index].Down()

		if self.__CanUseHorseSkill():
			if 0 == index:
				index = net.GetMainActorSkillGroup()-1
			elif 1 == index:
				index = self.PAGE_HORSE

		self.curSelectedSkillGroup = index
		self.__SetSkillSlotData(net.GetMainActorRace(), index+1, net.GetMainActorEmpire())

	def __CanUseSkillNow(self):
		if 0 == net.GetMainActorSkillGroup():
			return FALSE

		return TRUE

	def __CanUseHorseSkill(self):

		slotIndex = player.GetSkillSlotIndex(player.SKILL_INDEX_RIDING)

		if not slotIndex:
			return FALSE

		grade = player.GetSkillGrade(slotIndex)
		level = player.GetSkillLevel(slotIndex)
		if level < 0:
			level *= -1
		if grade >= 1 and level >= 1:
			return TRUE

		return FALSE

	def __IsChangedHorseRidingSkillLevel(self):
		ret = FALSE

		if -1 == self.canUseHorseSkill:
			self.canUseHorseSkill = self.__CanUseHorseSkill()

		if self.canUseHorseSkill != self.__CanUseHorseSkill():
			ret = TRUE

		self.canUseHorseSkill = self.__CanUseHorseSkill()
		return ret

	def __GetRealSkillSlot(self, skillGrade, skillSlot):
		return skillSlot + min(skill.SKILL_GRADE_COUNT-1, skillGrade)*skill.SKILL_GRADE_STEP_COUNT

	def __GetETCSkillRealSlotIndex(self, skillSlot):
		if skillSlot > 100:
			return skillSlot
		return skillSlot % self.ACTIVE_PAGE_SLOT_COUNT

	def __RealSkillSlotToSourceSlot(self, realSkillSlot):
		if realSkillSlot > 100:
			return realSkillSlot
		if self.PAGE_HORSE == self.curSelectedSkillGroup:
			return realSkillSlot + self.ACTIVE_PAGE_SLOT_COUNT
		return realSkillSlot % skill.SKILL_GRADE_STEP_COUNT

	def __GetSkillGradeFromSlot(self, skillSlot):
		return int(skillSlot / skill.SKILL_GRADE_STEP_COUNT)

	def SelectSkillGroup(self, index):
		self.__SelectSkillGroup(index)

	if not app.ENABLE_QUEST_RENEWAL:
		def OnQuestScroll(self):
			questCount = quest.GetQuestCount()
			scrollLineCount = max(0, questCount - quest.QUEST_MAX_NUM)
			startIndex = int(scrollLineCount * self.questScrollBar.GetPos())

			if startIndex != self.questShowingStartIndex:
				self.questShowingStartIndex = startIndex
				self.RefreshQuest()