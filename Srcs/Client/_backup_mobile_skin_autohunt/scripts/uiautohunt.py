import ui
import wndMgr
import mouseModule
import player
import skill
import app
import item
import net
import os
import uiToolTip
import uiScriptLocale
import constInfo
import background
import chr
import chat

# Define all allowed Bravery Cape VNUMs here (Standard, Infinite, Cash, etc.)
CAPES = (
	70038, 70048, 70058, 76007, 71144, 79012, # Original Capes
	50813, 50814, 50815, 50816, 50817, 50818, 50819, 50820, # Waters
	50821, 50822, 50823, 50824, 50825, 50826, # Dews
	50830, 50831, 50832, 50833, 50834, 50835, 50836, 50837, 50838, 50839, 50840, 50841, # Elixirs
	50842, 50843, 50844, 50845, 50846, 50847, 50848, 50849, 50850, 50851, 50852, 50853, # Gold Elixirs
	71027, 71028, 71029, 71030, # Dragon Gods
	27863, 27864, 27865, 27866, 27867, 27868, 27869, 27870, 27871, 27872, 27873, 27874, 
	27875, 27876, 27877, 27878, 27879, 27880, 27881, 27882, 27883, 27884, 27885, 27886, 
	27887, 27888, 27889, 27890, 27891, 27892, # Fishes
	39010, 39011, 39012, 39013, 39017, 39018, 39019, 39020, 39024, 39025, # Blessings & Strikes
	71044, 71045 # Crit/Piercing Strikes
)

class AutoHunt(ui.ScriptWindow):
	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.isLoaded = False
		self.used_timers = [1 for j in xrange(24)]
		self.lastUpdate = 0
		self.lastCombatUpdate = 0
		
		# Initialized here so the background loop in game.py never crashes on boot
		self.slots_items = [[-1, 0] for i in xrange(24)]
		
		# States
		self.is_on = 0
		self.attack_on = 0
		self.skills_on = 0
		self.potions_on = 0
		self.focus_on = 0
		self.resurrection_on = 0
		self.revive_timer = 0
		
		self.focusEffectInstance = 0
		self.visualizer_timer = 0
		self.last_premium_state = -1 # State tracker for optimized UI updates

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def LoadWindow(self):
		if self.isLoaded == True:
			return
		self.isLoaded = True
		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, "UIScript/autowindow.py")
		except:
			import exception
			exception.Abort("autowindow.LoadDialog.LoadScript")

		try:
			GetObject = self.GetChild
			self.board = GetObject("board")
			self.Auto_Active_Skill_Slot_Table = GetObject("Auto_Active_Skill_Slot_Table")
			
			self.AutoSkillClearButton = GetObject("AutoSkillClearButton")
			self.AutoPositionClearButton = GetObject("AutoPositionClearButton")
			self.AutoAllClearButton = GetObject("AutoAllClearButton")
			
			# Main Buttons
			self.AutoSaveButton = GetObject("AutoSaveButton")
			self.AutoStartOffButton = GetObject("AutoStartOffButton")
			self.AutoStartOnButton = GetObject("AutoStartOnButton")

			# Single Toggle Buttons
			self.AutoAttackButton = GetObject("AutoAttackButton")
			self.AutoFocusButton = GetObject("AutoFocusButton")
			self.AutoPotionButton = GetObject("AutoPotionButton")
			self.AutoSkillButton = GetObject("AutoSkillButton")
			self.AutoResurrectionButton = GetObject("AutoResurrectionButton")
			
			# Focus Slider Panel
			self.FocusExpandButton = GetObject("FocusExpandButton")
			self.FocusSliderBoard = GetObject("FocusSliderBoard")
			self.RangeSlider = GetObject("Range_Slider")
			self.RangeText = GetObject("Range_Text")
			self.FocusCloseButton = GetObject("FocusCloseButton")
			
			self.RangeSlider.SetEvent(ui.__mem_func__(self.OnRangeUpdate))
			self.FocusExpandButton.SetEvent(ui.__mem_func__(self.ToggleFocusSlider))
			self.FocusCloseButton.SetEvent(ui.__mem_func__(self.ToggleFocusSlider))
			self.FocusSliderBoard.Hide() # Hidden by default
			
			self.focus_radius = 30
			self.RangeSlider.SetSliderPos(29.0 / 49.0)
			player.SetAutoHuntRadius(float(self.focus_radius))

			self.AutoToolTIpButton = GetObject("AutoToolTIpButton")
			self.editlines = []
			for i in xrange(24):
				editLine = GetObject("editline%s" % (str(i)))
				editLine.OnPressEscapeKey = ui.__mem_func__(self.Close)
				self.editlines.append(editLine)
		except:
			import exception
			exception.Abort("autowindow.LoadDialog.BindObject")
			
		self.AutoToolTIpButton.SetToolTipWindow(self.__CreateGameTypeToolTip(uiScriptLocale.AUTO_TOOLTIP_TITLE))
		self.board.SetCloseEvent(ui.__mem_func__(self.Close))

		self.Auto_Active_Skill_Slot_Table.SetSelectEmptySlotEvent(ui.__mem_func__(self.SelectSlot))
		self.Auto_Active_Skill_Slot_Table.SetSelectItemSlotEvent(ui.__mem_func__(self.SelectItemSlot))
		
		# Bindings
		self.AutoSkillClearButton.SetEvent(ui.__mem_func__(self.ClearSkillSlots))
		self.AutoPositionClearButton.SetEvent(ui.__mem_func__(self.ClearItemSlots))
		self.AutoAllClearButton.SetEvent(ui.__mem_func__(self.ClearAllSlots))
		self.AutoSaveButton.SetEvent(ui.__mem_func__(self.SaveSettings))
		
		self.AutoStartOffButton.SetEvent(ui.__mem_func__(self.SetBotState), 0)
		self.AutoStartOnButton.SetEvent(ui.__mem_func__(self.SetBotState), 1)
		
		# Standard toggle events
		self.AutoAttackButton.SetToggleUpEvent(ui.__mem_func__(self.SetAttackState), 0)
		self.AutoAttackButton.SetToggleDownEvent(ui.__mem_func__(self.SetAttackState), 1)
		
		self.AutoFocusButton.SetToggleUpEvent(ui.__mem_func__(self.SetFocusState), 0)
		self.AutoFocusButton.SetToggleDownEvent(ui.__mem_func__(self.SetFocusState), 1)

		self.AutoPotionButton.SetToggleUpEvent(ui.__mem_func__(self.SetPotionsState), 0)
		self.AutoPotionButton.SetToggleDownEvent(ui.__mem_func__(self.SetPotionsState), 1)

		self.AutoSkillButton.SetToggleUpEvent(ui.__mem_func__(self.SetSkillState), 0)
		self.AutoSkillButton.SetToggleDownEvent(ui.__mem_func__(self.SetSkillState), 1)

		self.AutoResurrectionButton.SetToggleUpEvent(ui.__mem_func__(self.SetResurrectionState), 0)
		self.AutoResurrectionButton.SetToggleDownEvent(ui.__mem_func__(self.SetResurrectionState), 1)

		self.SetCenterPosition()
		self.LoadSettings()
		self.RefreshSlots()

	def Destroy(self):
		self.ClearVisualIndicator()
		self.ClearDictionary()

	def SafeGetInt(self, text, default=0):
		if not text or not text.isdigit():
			return default
		return int(text)

	def ToggleFocusSlider(self):
		if self.FocusSliderBoard.IsShow():
			self.FocusSliderBoard.Hide()
			player.SetAutoHuntVisualizer(0)
		else:
			self.FocusSliderBoard.Show()
			self.FocusSliderBoard.SetTop()
			player.SetAutoHuntRadius(float(self.focus_radius))
			player.SetAutoHuntVisualizer(1)

	def OnRangeUpdate(self):
		pos = self.RangeSlider.GetSliderPos()
		self.focus_radius = 1 + int(pos * 49) # 1m to 50m
		self.RangeText.SetText(str(self.focus_radius) + "m")
		
		player.SetAutoHuntRadius(float(self.focus_radius))
		if self.FocusSliderBoard.IsShow():
			player.SetAutoHuntVisualizer(1)

	def __CreateGameTypeToolTip(self, title):
		toolTip = uiToolTip.ToolTip()
		toolTip.SetTitle(title)
		toolTip.AppendSpace(5)
		toolTip.AutoAppendTextLine(uiScriptLocale.AUTO_TOOLTIP_LINE1)
		toolTip.AutoAppendTextLine(uiScriptLocale.AUTO_TOOLTIP_LINE2)
		toolTip.AutoAppendTextLine(uiScriptLocale.AUTO_TOOLTIP_LINE3)
		toolTip.AutoAppendTextLine(uiScriptLocale.AUTO_TOOLTIP_LINE4)
		toolTip.AutoAppendTextLine(uiScriptLocale.AUTO_TOOLTIP_LINE5)
		toolTip.AlignHorizonalCenter()
		return toolTip

	def SelectSlot(self, slotIndex):
		if TRUE == mouseModule.mouseController.isAttached():
			self.AddSlot(slotIndex)

	def SelectItemSlot(self, slotIndex):
		if slotIndex >= 0 and slotIndex <= 11:
			srcSlotIndex = self.slots_items[slotIndex][0]
			selectedSkillIndex = player.GetSkillIndex(srcSlotIndex)
			mouseModule.mouseController.AttachObject(self, player.SLOT_TYPE_AUTOHUNT_SKILL, srcSlotIndex, selectedSkillIndex)
		else:
			srcSlotIndex = self.slots_items[slotIndex][0]
			itemIndex = player.GetItemIndex(self.slots_items[slotIndex][0])
			mouseModule.mouseController.AttachObject(self, player.SLOT_TYPE_AUTOHUNT_ITEM, srcSlotIndex, itemIndex)

	def AddSlot(self, localSlotIndex):
		AttachedSlotType = mouseModule.mouseController.GetAttachedType()
		AttachedSlotNumber = mouseModule.mouseController.GetAttachedSlotNumber()
		
		# Skills (0-11)
		if AttachedSlotType == player.SLOT_TYPE_SKILL and localSlotIndex >= 0 and localSlotIndex <= 11:
			self.AddSkillSlot(localSlotIndex, AttachedSlotNumber)

		# Potions & Capes (12-23)
		if AttachedSlotType == player.SLOT_TYPE_INVENTORY and localSlotIndex >= 12 and localSlotIndex <= 23:
			itemIndex = player.GetItemIndex(AttachedSlotNumber)
			item.SelectItem(itemIndex)
			itemType = item.GetItemType()
			itemSubType = item.GetItemSubType()
			
			is_cape = itemIndex in CAPES
			
			if (itemType == 3 and itemSubType in (0, 7, 8, 11)) or is_cape:
				if is_cape or itemSubType in (7, 8):
					time = 5 # Default 5 seconds delay for Capes and Auto-Pots
				else:
					time = 50 # Default 50% threshold for Normal Pots
					
				self.AddItemSlot(localSlotIndex, AttachedSlotNumber, time)

		mouseModule.mouseController.DeattachObject()

	def RefreshSlots(self):
		for i in xrange(12):
			skillIndex = player.GetSkillIndex(self.slots_items[i][0])
			skillGrade = player.GetSkillGrade(self.slots_items[i][0])
			skillLevel = player.GetSkillLevel(self.slots_items[i][0])
			self.Auto_Active_Skill_Slot_Table.SetSkillSlotNew(i, skillIndex, skillGrade, skillLevel)
			self.Auto_Active_Skill_Slot_Table.SetSlotCountNew(i, skillGrade, skillLevel)

		for i in xrange(12, 24):
			itemIndex = player.GetItemIndex(self.slots_items[i][0])
			if itemIndex == 0:
				self.slots_items[i][0] = -1
				self.slots_items[i][1] = 0
				self.Auto_Active_Skill_Slot_Table.ClearSlot(i)
				self.editlines[i].SetText("")
			else:
				item.SelectItem(itemIndex)
				itemType = item.GetItemType()
				itemSubType = item.GetItemSubType()
				is_cape = itemIndex in CAPES
				
				if (itemType == 3 and itemSubType in (0, 7, 8, 11)) or is_cape:
					itemCount = player.GetItemCount(self.slots_items[i][0])
					self.Auto_Active_Skill_Slot_Table.SetItemSlot(i, itemIndex, itemCount)
				else:
					self.slots_items[i][0] = -1
					self.slots_items[i][1] = 0
					self.Auto_Active_Skill_Slot_Table.ClearSlot(i)
					self.editlines[i].SetText("")

	def AddSkillSlot(self, slotIndex, skillPos, timer=-1):
		if timer == -1:
			skillNextPercentage = player.GetSkillCurrentEfficientPercentage(skillPos)
			skillIndex = player.GetSkillIndex(skillPos)
			timer = skill.GetSkillCoolTime(skillIndex, skillNextPercentage)
		for i in xrange(12):
			if self.slots_items[i][0] == skillPos:
				self.slots_items[i][0] = -1
				self.editlines[i].SetText("")
		if self.slots_items[slotIndex][0] == -1:
			self.editlines[slotIndex].SetText(str(timer))
		self.slots_items[slotIndex][0] = skillPos
		self.RefreshSlots()

	def AddItemSlot(self, slotIndex, itemPos, time):
		for i in xrange(12, 24):
			if self.slots_items[i][0] == itemPos:
				self.slots_items[i][0] = -1
				self.editlines[i].SetText("")
		if self.slots_items[slotIndex][0] == -1:
			self.editlines[slotIndex].SetText(str(time))
		self.slots_items[slotIndex][0] = itemPos
		self.RefreshSlots()

	def ClearSkillSlots(self):
		for i in xrange(12):
			self.slots_items[i][0] = -1
			self.editlines[i].SetText("")
		self.RefreshSlots()
		self.SaveSettings()

	def ClearItemSlots(self):
		for i in xrange(12, 24):
			self.slots_items[i][0] = -1
			self.editlines[i].SetText("")
		self.RefreshSlots()
		self.SaveSettings()

	def ClearAllSlots(self):
		self.ClearSkillSlots()
		self.ClearItemSlots()

	def SaveSettings(self):
		if not os.path.exists("UserData"):
			os.makedirs("UserData")
		hs = open("UserData/"+str(player.GetName()),"w")
		for i in xrange(24):
			text_val = self.editlines[i].GetText()
			if text_val == "":
				timer = -1
				value = -1
			else:
				timer = self.SafeGetInt(text_val, -1)
				value = self.slots_items[i][0]
				
			hs.write("%d\t%d\n" % (value, timer))
		hs.close()

	def LoadSettings(self):
		if os.path.exists("UserData/"+str(player.GetName())):
			playerSettings = open("UserData/"+str(player.GetName()), "r")
			playerSettingsList = playerSettings.read()
			playerSettingLine = playerSettingsList.split("\n")
			playerSettings.close()
			for i in xrange(min(24, str(playerSettingsList).count("\n"))):
				lin = str(playerSettingLine[i]).split("\t")
				if int(lin[0]) != -1:
					if i < 12:
						self.AddSkillSlot(i, int(lin[0]), int(lin[1]))
					else:
						self.AddItemSlot(i, int(lin[0]), int(lin[1]))

	def SetBotState(self, arg):
		if arg == 1:
			self.is_on = 1
		else:
			self.is_on = 0

	def SetAttackState(self, arg):
		if arg == 1:
			self.AutoAttackButton.SetText(uiScriptLocale.AUTO_ON)
			self.attack_on = 1
		else:
			self.AutoAttackButton.SetText(uiScriptLocale.AUTO_OFF)
			self.attack_on = 0
			
	def SetFocusState(self, arg):
		if arg == 1:
			self.AutoFocusButton.SetText(uiScriptLocale.AUTO_ON)
			self.focus_on = 1
			(x, y, z) = player.GetMainCharacterPosition()
			player.SetAutoHuntAnchor(x, y)
			player.SetAutoHuntRadius(float(self.focus_radius))
			player.SetAutoHuntFocusState(True)
		else:
			self.AutoFocusButton.SetText(uiScriptLocale.AUTO_OFF)
			self.focus_on = 0
			player.SetAutoHuntFocusState(False)

	def ClearVisualIndicator(self):
		pass

	def SetSkillState(self, arg):
		if arg == 1:
			if getattr(constInfo, 'autohunt_bonus', 0) != 1:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "You need the Premium Auto-Hunt affect to use Auto-Skills.")
				self.AutoSkillButton.SetUp()
				self.skills_on = 0
				return
			
			self.AutoSkillButton.SetText(uiScriptLocale.AUTO_ON)
			self.skills_on = 1
		else:
			self.AutoSkillButton.SetText(uiScriptLocale.AUTO_OFF)
			self.skills_on = 0

	def SetPotionsState(self, arg):
		if arg == 1:
			if getattr(constInfo, 'autohunt_bonus', 0) != 1:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "You need the Premium Auto-Hunt affect to use Auto-Potions & Capes.")
				self.AutoPotionButton.SetUp()
				self.potions_on = 0
				return
				
			self.AutoPotionButton.SetText(uiScriptLocale.AUTO_ON)
			self.potions_on = 1
		else:
			self.AutoPotionButton.SetText(uiScriptLocale.AUTO_OFF)
			self.potions_on = 0
			
	def SetResurrectionState(self, arg):
		if arg == 1:
			if getattr(constInfo, 'autohunt_bonus', 0) != 1:
				chat.AppendChat(chat.CHAT_TYPE_INFO, "You need the Premium Auto-Hunt affect to use Auto-Resurrection.")
				self.AutoResurrectionButton.SetUp()
				self.resurrection_on = 0
				return
				
			self.AutoResurrectionButton.SetText(uiScriptLocale.AUTO_ON)
			self.resurrection_on = 1
		else:
			self.AutoResurrectionButton.SetText(uiScriptLocale.AUTO_OFF)
			self.resurrection_on = 0

	def OnUpdateBot(self):
		if not self.isLoaded:
			return
			
		cur_time = app.GetTime()
		cur_global_time = app.GetGlobalTime()
		
		# --- DYNAMIC PREMIUM ENFORCEMENT (Optimized) ---
		current_premium_state = getattr(constInfo, 'autohunt_bonus', 0)
		has_premium = (current_premium_state == 1)
		
		if self.last_premium_state != current_premium_state:
			self.last_premium_state = current_premium_state
			
			if has_premium:
				self.AutoSkillButton.Enable()
				self.AutoPotionButton.Enable()
				self.AutoResurrectionButton.Enable()
			else:
				self.AutoSkillButton.Disable()
				self.AutoPotionButton.Disable()
				self.AutoResurrectionButton.Disable()
				
				if self.skills_on == 1:
					self.SetSkillState(0)
					self.AutoSkillButton.SetUp()
				if self.potions_on == 1:
					self.SetPotionsState(0)
					self.AutoPotionButton.SetUp()
				if self.resurrection_on == 1:
					self.SetResurrectionState(0)
					self.AutoResurrectionButton.SetUp()


		# Auto-Resurrection Logic (Paid)
		if player.GetStatus(player.HP) <= 0:
			if self.is_on == 1 and self.resurrection_on == 1 and has_premium:
				if self.revive_timer == 0:
					self.revive_timer = cur_time + 11.0 # 11 Seconds Timer
				elif cur_time > self.revive_timer:
					net.SendChatPacket("/restart_here")
					self.revive_timer = 0
			return
		else:
			self.revive_timer = 0

		# UI Refresh Loop
		if cur_global_time - self.lastUpdate > 500:
			self.lastUpdate = cur_global_time
			self.RefreshSlots()
			
		# Combat Targeting Loop
		if cur_global_time - self.lastCombatUpdate > 100:
			self.lastCombatUpdate = cur_global_time
			if self.is_on == 1 and self.attack_on == 1:
				player.UpdateAutohunt()

		if self.is_on != 1:
			return

		# Execute Skills (Paid)
		if self.skills_on == 1 and has_premium:
			is_moving = False
			if hasattr(chr, 'IsMoving'):
				is_moving = chr.IsMoving(player.GetMainCharacterIndex())

			for i in xrange(12):
				slot_pos = self.slots_items[i][0]
				if slot_pos != -1:
					delay = self.SafeGetInt(self.editlines[i].GetText(), -1)
					
					if is_moving and delay > 0:
						continue 

					if delay > 0 and cur_time >= self.used_timers[i]:
						self.used_timers[i] = cur_time + delay
						player.ClickSkillSlot(slot_pos)

		# Execute Potions & Capes (Paid)
		if self.potions_on == 1 and has_premium:
			max_hp = max(1, player.GetStatus(player.MAX_HP))
			max_sp = max(1, player.GetStatus(player.MAX_SP))
			cur_hp_pct = (float(player.GetStatus(player.HP)) / float(max_hp)) * 100
			cur_sp_pct = (float(player.GetStatus(player.SP)) / float(max_sp)) * 100

			for i in xrange(12, 24):
				slot_pos = self.slots_items[i][0]
				if slot_pos == -1:
					continue

				itemIndex = player.GetItemIndex(slot_pos)
				if itemIndex == 0:
					continue

				item.SelectItem(itemIndex)
				itemSubType = item.GetItemSubType()
				is_cape = itemIndex in CAPES
				
				threshold_or_delay = self.SafeGetInt(self.editlines[i].GetText(), 0)

				# Timed items (Capes & Auto-Pots)
				if is_cape or itemSubType in (7, 8):
					if threshold_or_delay > 0 and cur_time >= self.used_timers[i]:
						self.used_timers[i] = cur_time + threshold_or_delay
						net.SendItemUsePacket(slot_pos)
				# Threshold items (Normal Pots)
				else:
					if cur_time >= self.used_timers[i]:
						use_potion = False
						if item.GetValue(0) != 0 and cur_hp_pct < threshold_or_delay:
							use_potion = True
						elif item.GetValue(1) != 0 and cur_sp_pct < threshold_or_delay:
							use_potion = True

						if use_potion:
							self.used_timers[i] = cur_time + 0.3
							net.SendItemUsePacket(slot_pos)

	def Close(self):
		if self.isLoaded and self.FocusSliderBoard.IsShow():
			self.FocusSliderBoard.Hide()
		player.SetAutoHuntVisualizer(0)
		self.SaveSettings()
		self.Hide()

	def Open(self):
		self.LoadWindow()
		self.Show()

	def OnPressEscapeKey(self):
		self.Close()
		return True