import ui
import net
import item
import skill
import snd
import localeInfo
import wndMgr
import player
import constInfo
import mouseModule
import uiScriptLocale
import app
import chr

MOUSE_SETTINGS = [0, 0]

def InitMouseButtonSettings(left, right):
	global MOUSE_SETTINGS
	MOUSE_SETTINGS = [left, right]

def SetMouseButtonSetting(dir, event):
	global MOUSE_SETTINGS
	MOUSE_SETTINGS[dir] = event

def GetMouseButtonSettings():
	global MOUSE_SETTINGS
	return MOUSE_SETTINGS

def SaveMouseButtonSettings():
	global MOUSE_SETTINGS
	old_open("mouse.cfg", "w").write("%s\t%s" % tuple(MOUSE_SETTINGS))

def LoadMouseButtonSettings():
	global MOUSE_SETTINGS
	tokens = old_open("mouse.cfg", "r").read().split()

	if len(tokens) != 2:
		raise RuntimeError, "MOUSE_SETTINGS_FILE_ERROR"

	MOUSE_SETTINGS[0] = int(tokens[0])
	MOUSE_SETTINGS[1] = int(tokens[1])

def unsigned32(n):
	return n & 0xFFFFFFFFL


if getattr(app, "ENABLE_OPENGL", 0):
	import math, os, cPickle, grp
	try:
		import mobileInput
	except ImportError:
		mobileInput = None

	DEFAULT_MOBILE_UI_CFG = {
		"joyShow": 1,
		"joyScale": 1.20,
		"joyAlpha": 0.40,
		"actionShow": 1,
		"actionScale": 1.0,
		"actionAlpha": 0.40,
		"topBarScale": 1.0,
		"topBarAlpha": 0.95,
		"hudScale": 1.0,
		"hudAlpha": 0.98,
		"invenScale": 1.65,
		"charScale": 1.40,
		"sysScale": 1.40,
		"chatWidth": 420,
		"chatHeight": 176,
		"chatAlpha": 0.0,
		"chatX": -1,
		"chatY": -1,
		"classicHud": 0,
		"tutorialStep": 0,
		"tutorialDone": 0,
		"emailBound": 0,
		"boundEmail": "",
		"emailWarnSkipped": 0,
		"customButtons": {}, # key -> {"rx": float, "ry": float, "scale": float}
	}

	# Movement stick. 1 = floating: nothing is drawn until the finger presses and drags on free ground in
	# the left part of the screen, then the stick comes up under the finger; a short tap there is still a
	# tap on the ground. 0 = the fixed stick as before. Needs the client that has
	# mobileInput.SetJoystickFloating; an older client keeps the fixed stick by itself.
	MOBILE_FLOATING_STICK = 1
	MOBILE_FLOATING_STICK_ZONE = 0.45		# share of the screen width, counted from the left edge

	# The classic look as an option for players. 0 = not offered: the switch is hidden in the options and
	# everybody gets the new look; a choice saved earlier stays in the config file. 1 = offered again,
	# saved choices apply again. Nothing of the classic code is removed.
	MOBILE_CLASSIC_OPTION_ENABLED = 0
	constInfo.MOBILE_CLASSIC_OPTION_ENABLED = MOBILE_CLASSIC_OPTION_ENABLED

	def _ClassicHudOf(cfg):
		if not MOBILE_CLASSIC_OPTION_ENABLED:
			return False
		return bool(cfg.get("classicHud", 0))

	def IsMobileClassicMode():
		cfg = LoadMobileUIConfig()
		return _ClassicHudOf(cfg)
	constInfo.IsMobileClassicMode = IsMobileClassicMode

	def _GetMobileCfgFilePath():
		charName = player.GetName() if hasattr(player, "GetName") else ""
		if charName:
			# Use ASCII hex slug so Arabic Windows-1256 names never fail fopen() on Android/iOS UTF-8 filesystems
			hexSlug = "".join(["%02x" % (ord(c) & 0xFF) for c in str(charName)])
			return "UserData/mobile_ui_%s.cfg" % hexSlug
		return "UserData/mobile_ui.cfg"

	def LoadMobileUIConfig():
		curChar = player.GetName() if hasattr(player, "GetName") else ""
		hasExistingDict = (hasattr(constInfo, "MOBILE_UI_CFG") and isinstance(constInfo.MOBILE_UI_CFG, dict))
		prevChar = getattr(constInfo, "_MOBILE_UI_CFG_CHAR", None)

		if not hasExistingDict or (curChar and prevChar != curChar):
			cfg = DEFAULT_MOBILE_UI_CFG.copy()
			cfg["customButtons"] = {}
			cfg["_defaultsV14Applied"] = True
			try:
				openFunc = getattr(__builtins__, "old_open", open) if isinstance(__builtins__, dict) else getattr(__builtins__, "old_open", open)
			except:
				openFunc = open
			charPath = _GetMobileCfgFilePath()
			hasCharSpecificFile = bool(curChar and charPath != "UserData/mobile_ui.cfg" and os.path.exists(charPath))
			candPaths = ["UserData/mobile_ui.cfg"]
			if charPath != "UserData/mobile_ui.cfg":
				candPaths.insert(0, charPath)
			loadedFromFile = False
			for path in candPaths:
				try:
					if os.path.exists(path):
						f = openFunc(path, "rb")
						loaded = cPickle.load(f)
						f.close()
						if isinstance(loaded, dict):
							cfg.update(loaded)
							if path == "UserData/mobile_ui.cfg" and curChar and not hasCharSpecificFile:
								cfg["tutorialStep"] = 0
								cfg["tutorialDone"] = 0
							loadedFromFile = True
							if not cfg.get("_defaultsV14Applied", False):
								cfg["joyScale"] = 1.20
								cfg["joyAlpha"] = 0.40
								cfg["actionScale"] = 1.0
								cfg["actionAlpha"] = 0.40
								cfg["topBarScale"] = 1.0
								cfg["topBarAlpha"] = 0.95
								cfg["hudScale"] = 1.0
								cfg["hudAlpha"] = 0.98
								cfg["invenScale"] = 1.65
								cfg["charScale"] = 1.40
								cfg["_defaultsV14Applied"] = True
								try:
									fOut = openFunc(path, "wb")
									cPickle.dump(cfg, fOut, protocol=2)
									fOut.close()
								except:
									pass
							if not isinstance(cfg.get("customButtons"), dict):
								cfg["customButtons"] = {}
							break
				except:
					pass
			constInfo.MOBILE_UI_CFG = cfg
			constInfo._MOBILE_UI_CFG_CHAR = curChar
			if not loadedFromFile or (curChar and not hasCharSpecificFile):
				SaveMobileUIConfig()
		return constInfo.MOBILE_UI_CFG

	def SaveMobileUIConfig():
		# Save the active in-memory constInfo.MOBILE_UI_CFG directly without reloading from disk first!
		if hasattr(constInfo, "MOBILE_UI_CFG") and isinstance(constInfo.MOBILE_UI_CFG, dict):
			cfg = constInfo.MOBILE_UI_CFG
		else:
			cfg = LoadMobileUIConfig()
		curChar = player.GetName() if hasattr(player, "GetName") else ""
		if curChar:
			constInfo._MOBILE_UI_CFG_CHAR = curChar
		try:
			if not os.path.exists("UserData"):
				os.makedirs("UserData")
		except:
			pass
		try:
			openFunc = getattr(__builtins__, "old_open", open) if isinstance(__builtins__, dict) else getattr(__builtins__, "old_open", open)
		except:
			openFunc = open
		for path in ("UserData/mobile_ui.cfg", _GetMobileCfgFilePath()):
			try:
				f = openFunc(path, "wb")
				cPickle.dump(cfg, f, protocol=2)
				f.close()
			except:
				pass

	def ApplyGlobalMobileUIConfig():
		cfg = LoadMobileUIConfig()
		isClassic = _ClassicHudOf(cfg)
		try:
			import uiMobileSkin
			uiMobileSkin.Install()
		except Exception:
			pass
		mc = getattr(constInfo, "MOBILE_CONTROLS_INSTANCE", None)
		if mc:
			if getattr(mc, "taskBar", None) and hasattr(mc.taskBar, "ApplyMobileClassicMode"):
				mc.taskBar.ApplyMobileClassicMode(isClassic)
			mc.ApplyConfig(cfg)
		interface = constInfo.GetInterfaceInstance() if hasattr(constInfo, "GetInterfaceInstance") else None
		if interface:
			if getattr(interface, "wndEnergyBar", None) and hasattr(interface.wndEnergyBar, "ApplyMobileClassicMode"):
				interface.wndEnergyBar.ApplyMobileClassicMode(isClassic)
			if getattr(interface, "wndMiniMap", None) and hasattr(interface.wndMiniMap, "ApplyMobileClassicMode"):
				interface.wndMiniMap.ApplyMobileClassicMode(isClassic)
			if hasattr(interface, "wndChat") and interface.wndChat and hasattr(interface.wndChat, "ApplyMobileChatConfig"):
				interface.wndChat.ApplyMobileChatConfig(cfg)
		gInst = constInfo.GetGameInstance() if hasattr(constInfo, "GetGameInstance") else None
		affShower = getattr(gInst, "affectShower", None) if gInst else None
		if affShower and hasattr(affShower, "_AffectShower__ArrangeImageList"):
			affShower._AffectShower__ArrangeImageList()
		inven = getattr(constInfo, "wndInventory", None)
		if inven:
			if hasattr(inven, "ApplyMobileInventoryScale"):
				inven.ApplyMobileInventoryScale(cfg.get("invenScale", 1.65))
			if getattr(inven, "wndExpandedMoneyBar", None):
				if isClassic and inven.IsShow():
					inven.wndExpandedMoneyBar.Show()
				elif not isClassic:
					inven.wndExpandedMoneyBar.Hide()

	def OpenMobileButtonLayoutEditor():
		if hasattr(constInfo, "MOBILE_CONTROLS_INSTANCE") and constInfo.MOBILE_CONTROLS_INSTANCE:
			constInfo.MOBILE_CONTROLS_INSTANCE.SetEditLayoutMode(True)

	def SaveMobileChatPos(x, y):
		cfg = LoadMobileUIConfig()
		cfg["chatX"] = int(x)
		cfg["chatY"] = int(y)
		SaveMobileUIConfig()

	def OnMobileChatDragged(x, y, wndName="ChatWindow"):
		chatWnd = getattr(constInfo, "_g_mobileChatWnd", None)
		if not chatWnd:
			itf = constInfo.GetInterfaceInstance() if hasattr(constInfo, "GetInterfaceInstance") else None
			chatWnd = getattr(itf, "wndChat", None) if itf else None
		if chatWnd:
			if wndName == "MobileChatCatcher":
				gx, gy = chatWnd.GetGlobalPosition()
				SaveMobileChatPos(int(gx), int(gy))
				return
			chatWnd._allowCustomPosOverride = True
			chatWnd.SetPosition(int(x), int(y))
			chatWnd.OnMoveWindow(int(x), int(y))
			chatWnd._allowCustomPosOverride = False
			SaveMobileChatPos(int(x), int(y))
		else:
			SaveMobileChatPos(int(x), int(y))

	def CheckAutoCloseMobileChat(mx, my):
		itf = constInfo.GetInterfaceInstance() if hasattr(constInfo, "GetInterfaceInstance") else None
		chatWnd = getattr(itf, "wndChat", None) if itf else getattr(constInfo, "_g_mobileChatWnd", None)
		if not chatWnd or not chatWnd.IsEditMode():
			return

		rawX, rawY = mx, my
		if mobileInput and hasattr(mobileInput, "GetCameraTouchState"):
			try:
				res = mobileInput.GetCameraTouchState()
				if len(res) >= 11 and res[9] > 0 and res[10] > 0:
					rawX, rawY = res[9], res[10]
			except:
				pass

		for subName in ("wndChatSettingOption", "wndTabManager"):
			subWnd = getattr(chatWnd, subName, None)
			if subWnd and subWnd.IsShow():
				sx, sy = subWnd.GetGlobalPosition()
				for px, py in ((rawX, rawY), (mx, my)):
					if sx - 8 <= px <= sx + subWnd.GetWidth() + 8 and sy - 8 <= py <= sy + subWnd.GetHeight() + 8:
						return
		if itf and hasattr(itf, "whisperDialogDict"):
			for wDlg in itf.whisperDialogDict.values():
				if wDlg and wDlg.IsShow():
					wx, wy = wDlg.GetGlobalPosition()
					for px, py in ((rawX, rawY), (mx, my)):
						if wx - 8 <= px <= wx + wDlg.GetWidth() + 8 and wy - 8 <= py <= wy + wDlg.GetHeight() + 8:
							return

		if IsMobileClassicMode():
			# In Classic Mode, check if the tap landed inside the open ChatWindow, its sizing/tab bar, or the TaskBar ChatButton
			if mx >= 0 and my >= 0:
				return
			cx, cy = chatWnd.GetGlobalPosition()
			cw = chatWnd.GetWidth()
			topY = cy - 170
			if getattr(chatWnd, "btnChatSizing", None) and chatWnd.btnChatSizing.IsShow():
				topY = min(topY, chatWnd.btnChatSizing.GetGlobalPosition()[1] - 8)
			if (cx - 10) <= rawX <= (cx + cw + 10) and topY <= rawY <= (cy + 34):
				return
			chatWnd._lastAutoCloseTime = app.GetTime()
			chatWnd.CloseChat()
			return

		if mx >= 0 and my >= 0:
			drawerRatio = getattr(chatWnd, "MOBILE_DRAWER_WIDTH_RATIO", 0.50)
			drawerW = int(wndMgr.GetScreenWidth() * drawerRatio)
			if mx <= drawerW + 8:
				return
		chatWnd._lastAutoCloseTime = app.GetTime()
		chatWnd.CloseChat()

	def _MobileUpdateSavedLocalPassword(accName, newPwd):
		# writes a changed password into the saved accounts of this device
		if not accName or not newPwd:
			return
		try:
			openFunc = getattr(__builtins__, "old_open", open) if isinstance(__builtins__, dict) else getattr(__builtins__, "old_open", open)
		except:
			openFunc = open
		for path in ("mobile_accounts.inf", "mark/mobile_accounts.inf"):
			try:
				if not os.path.exists(path):
					continue
				f = openFunc(path, "r")
				lines = f.readlines()
				f.close()
				newLines = []
				changed = False
				for ln in lines:
					parts = ln.rstrip("\r\n").split("\t")
					if len(parts) == 3 and parts[1].lower() == accName.lower():
						newLines.append("%s\t%s\t%s\n" % (parts[0], parts[1], newPwd))
						changed = True
					else:
						newLines.append(ln)
				if changed:
					fw = openFunc(path, "w")
					fw.writelines(newLines)
					fw.close()
			except:
				pass

	def OnMobileAccountResult(kind, ok):
		# The server's answer to a request of the account window (server command "MobileAccountResult").
		# The device only remembers a new e-mail or password after the server has stored it: a refused
		# password change used to overwrite the saved password, which locked the player out.
		try:
			kind = str(kind)
			ok = int(ok)
		except:
			return
		if kind == "email":
			pending = getattr(constInfo, "_g_mobilePendingEmailBind", None)
			constInfo._g_mobilePendingEmailBind = None
			if ok and pending:
				cfg = LoadMobileUIConfig()
				cfg["emailBound"] = 1
				cfg["boundEmail"] = pending
				cfg["emailWarnSkipped"] = 1
				SaveMobileUIConfig()
		elif kind == "pwd":
			pending = getattr(constInfo, "_g_mobilePendingPwdChange", None)
			constInfo._g_mobilePendingPwdChange = None
			if ok and pending:
				_MobileUpdateSavedLocalPassword(pending[0], pending[1])
	constInfo.OnMobileAccountResult = OnMobileAccountResult

	def _MobileIsSafeNewPassword(text):
		# the same rule as the server (see introLogin._IsSafeNewPassword)
		text = str(text)
		if len(text) < 5 or len(text) > 16:
			return False
		for ch in text:
			code = ord(ch)
			if code < 33 or code > 126 or ch in "'\"\\`$":
				return False
		return True

	class MobileEmailBindModal(ui.Window):
		DLG_W = 440
		DLG_H = 310

		def __init__(self):
			ui.Window.__init__(self, "TOP_MOST")
			self.SetWindowName("MobileHUDFixed")
			self.AddFlag("ltr")
			self.AddFlag("float")
			sw, sh = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
			self.SetSize(sw, sh)
			self.SetPosition(0, 0)
			self.activeTab = 0 # 0 = Bind Email & Security PIN, 1 = Change Password

			self.titleTxt = self.__MakeText("≈œ«—… ÊÕ„«Ì… «·Õ”«» - World Online", 0xFFFFE082)
			self.tab0Txt = self.__MakeText("«·»—Ìœ Ê«·√„«‰", 0xFFFFFFFF)
			self.tab1Txt = self.__MakeText("ﬂ·„… «·„—Ê—", 0xFFD6CEC2)
			self.tab2Txt = self.__MakeText("Õ–› «·Õ”«»", 0xFFFF9E9E)
			self.delConfirmCode = "4829"
			self.accInfoTxt = self.__MakeText("", 0xFF80D8FF)
			self.hintTxt = self.__MakeText("", 0xFFD6CEC2)

			self.f1ValTxt = self.__MakeText("", 0xFFFFFFFF)
			self.f1PlaceTxt = self.__MakeText("", 0xFF787C85)
			self.f2ValTxt = self.__MakeText("", 0xFFFFFFFF)
			self.f2PlaceTxt = self.__MakeText("", 0xFF787C85)
			self.f3ValTxt = self.__MakeText("", 0xFFFFFFFF)
			self.f3PlaceTxt = self.__MakeText("", 0xFF787C85)

			self.btnSaveTxt = self.__MakeText("Õ›Ÿ «· €ÌÌ—« ", 0xFFE8F5E9)
			self.btnSkipTxt = self.__MakeText("≈€·«ﬁ /  ŒÿÌ", 0xFFFFD6D6)

			self.edit1 = self.__MakeHiddenEdit(64)
			self.edit2 = self.__MakeHiddenEdit(16)
			self.edit3 = self.__MakeHiddenEdit(16)
			self.Hide()

		def __del__(self):
			ui.Window.__del__(self)

		def __MakeHiddenEdit(self, maxLen):
			ed = ui.EditLine()
			ed.SetParent(self)
			ed.AddFlag("ltr")
			ed.SetMax(maxLen)
			ed.SetSize(396, 34)
			ed.SetPackedFontColor(0x00000000)
			ed.OnRender = lambda : None
			ed.SetReturnEvent(ui.__mem_func__(self.__OnSubmitCurrentTab))
			ed.SetEscapeEvent(ui.__mem_func__(self.CloseModal))
			ed.Show()
			return ed

		def __MakeText(self, txt, col):
			t = ui.TextLine()
			t.SetParent(self)
			t.AddFlag("ltr")
			t.AddFlag("not_pick")
			t.SetHorizontalAlignCenter()
			t.SetVerticalAlignCenter()
			t.SetOutline()
			t.SetPackedFontColor(col)
			t.SetText(txt)
			t.Show()
			return t

		def __SetTxtGlobal(self, t, gx, gy):
			px, py = self.GetGlobalPosition()
			lx, ly = int(gx - px), int(gy - py)
			t.SetPosition(lx, ly)
			curGx, _ = t.GetGlobalPosition()
			if abs(curGx - int(gx)) > 2:
				t.SetPosition(lx + (int(gx) - curGx), ly)

		def __GetBoxRect(self):
			sw, sh = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
			bx = (sw - self.DLG_W) / 2
			by = max(36, (sh - self.DLG_H) / 2 - 10)
			return bx, by, self.DLG_W, self.DLG_H

		def __SwitchTab(self, tabIdx):
			self.activeTab = int(tabIdx)
			for ed in (self.edit1, self.edit2, self.edit3):
				if ed and ed.IsFocus():
					ed.KillFocus()
				if ed:
					ed.SetText("")
			if mobileInput and hasattr(mobileInput, "ShowKeyboard"):
				try:
					mobileInput.ShowKeyboard(0)
				except:
					pass
			cfg = LoadMobileUIConfig()
			if self.activeTab == 0:
				savedMail = str(cfg.get("boundEmail", "") or "")
				if savedMail:
					self.edit1.SetText(savedMail)
				self.edit2.SetText("")
			elif self.activeTab == 2:
				self.delConfirmCode = str(app.GetRandom(1000, 9999))

		def OpenModal(self, defaultTab=0):
			sw, sh = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
			self.SetSize(sw, sh)
			self.SetPosition(0, 0)
			accName = str(getattr(constInfo, "ACCOUNT_NAME", "") or player.GetName() or "")
			self.accInfoTxt.SetText("«”„ «·„” Œœ„ «·Œ«’ »Õ”«»ﬂ: %s" % (accName if accName else "„Õ›ÊŸ ⁄·Ï ÃÂ«“ﬂ"))
			self.__SwitchTab(defaultTab)
			self.Show()
			self.SetTop()

		def CloseModal(self):
			for ed in (self.edit1, self.edit2, self.edit3):
				if ed and ed.IsFocus():
					ed.KillFocus()
			if mobileInput and hasattr(mobileInput, "ShowKeyboard"):
				try:
					mobileInput.ShowKeyboard(0)
				except:
					pass
			self.Hide()

		def __OpenInGamePinPad(self, targetEd, maxLen, promptStr):
			for ed in (self.edit1, self.edit2, self.edit3):
				if ed and ed.IsFocus():
					ed.KillFocus()
			if mobileInput and hasattr(mobileInput, "ShowKeyboard"):
				try:
					mobileInput.ShowKeyboard(0)
				except:
					pass
			if not getattr(self, "_pinPadModal", None):
				from intrologin import MobilePinKeypadModal
				self._pinPadModal = MobilePinKeypadModal(self)
			curVal = targetEd.GetText() if targetEd else ""
			def _OnConfirmPin(val):
				if targetEd:
					targetEd.SetText(str(val))
			self._pinPadModal.OpenForPin(curVal, _OnConfirmPin, maxLen, promptStr)

		def __FocusEdit(self, targetEd):
			if self.activeTab == 0 and targetEd is self.edit2:
				self.__OpenInGamePinPad(self.edit2, 7, "«Œ — ﬂÊœ «·√„«‰ ÊÕ–› «·‘Œ’Ì… (7 √—ﬁ«„)")
				return
			if self.activeTab == 2 and targetEd is self.edit1:
				self.__OpenInGamePinPad(self.edit1, 4, "«ﬂ » —„“ «· √ﬂÌœ (%s) ·Õ–› «·Õ”«»" % getattr(self, "delConfirmCode", "4829"))
				return
			if getattr(self, "_pinPadModal", None) and self._pinPadModal.IsShow():
				self._pinPadModal.Hide()
			for ed in (self.edit1, self.edit2, self.edit3):
				if ed and ed is not targetEd and ed.IsFocus():
					ed.KillFocus()
			if targetEd and not targetEd.IsFocus():
				targetEd.SetFocus()
			if mobileInput and hasattr(mobileInput, "ShowKeyboard"):
				try:
					mobileInput.ShowKeyboard(1)
				except:
					pass

		def __UpdateSavedLocalPassword(self, accName, newPwd):
			if not accName or not newPwd:
				return
			try:
				openFunc = getattr(__builtins__, "old_open", open) if isinstance(__builtins__, dict) else getattr(__builtins__, "old_open", open)
			except:
				openFunc = open
			for path in ("mobile_accounts.inf", "mark/mobile_accounts.inf"):
				try:
					if not os.path.exists(path):
						continue
					f = openFunc(path, "r")
					lines = f.readlines()
					f.close()
					newLines = []
					changed = False
					for ln in lines:
						parts = ln.rstrip("\r\n").split("\t")
						if len(parts) == 3 and parts[1].lower() == accName.lower():
							newLines.append("%s\t%s\t%s\n" % (parts[0], parts[1], newPwd))
							changed = True
						else:
							newLines.append(ln)
					if changed:
						fw = openFunc(path, "w")
						fw.writelines(newLines)
						fw.close()
				except:
					pass

		def __RemoveDeletedAccountFromLocalFile(self, accName):
			if not accName:
				return
			try:
				openFunc = getattr(__builtins__, "old_open", open) if isinstance(__builtins__, dict) else getattr(__builtins__, "old_open", open)
			except:
				openFunc = open
			for path in ("mobile_accounts.inf", "mark/mobile_accounts.inf"):
				try:
					if not os.path.exists(path):
						continue
					f = openFunc(path, "r")
					lines = f.readlines()
					f.close()
					newLines = []
					for ln in lines:
						parts = ln.rstrip("\r\n").split("\t")
						if len(parts) == 3 and parts[1].lower() == accName.lower():
							continue
						newLines.append(ln)
					fw = openFunc(path, "w")
					fw.writelines(newLines)
					fw.close()
				except:
					pass

		def __OnSubmitCurrentTab(self):
			import chat
			cfg = LoadMobileUIConfig()
			if self.activeTab == 0:
				rawEmail = (self.edit1.GetText() if self.edit1 else "").strip()
				rawPin = (self.edit2.GetText() if self.edit2 else "").strip()
				rawCurPwd = (self.edit3.GetText() if self.edit3 else "").strip()

				if len(rawEmail) < 7 or len(rawEmail) > 64 or "@" not in rawEmail or "." not in rawEmail.split("@")[-1]:
					chat.AppendChat(chat.CHAT_TYPE_INFO, "Ì—ÃÏ ≈œŒ«· »—Ìœ ≈·ﬂ —Ê‰Ì ’ÕÌÕ („À«·: name@gmail.com).")
					return
				if rawPin and (len(rawPin) != 7 or not rawPin.isdigit() or rawPin == "0000000"):
					chat.AppendChat(chat.CHAT_TYPE_INFO, "ﬂÊœ «·Õ–› Ê«·√„«‰ ÌÃ» √‰ Ì ﬂÊ‰ „‰ 7 √—ﬁ«„ ›ﬁÿ.")
					return

				pinArg = rawPin if len(rawPin) == 7 else "-"
				if rawCurPwd:
					net.SendChatPacket("/set_account_email %s %s %s" % (rawEmail, pinArg, rawCurPwd))
				else:
					net.SendChatPacket("/set_account_email %s %s" % (rawEmail, pinArg))

				# The e-mail is remembered as bound when the server confirms it (OnMobileAccountResult).
				# The reminder is switched off now, so the player is not asked a second time.
				constInfo._g_mobilePendingEmailBind = rawEmail
				cfg["emailWarnSkipped"] = 1
				SaveMobileUIConfig()
				try:
					snd.PlaySound("sound/ui/loginok.wav")
				except:
					pass
				self.CloseModal()
			elif self.activeTab == 1:
				oldPwd = (self.edit1.GetText() if self.edit1 else "").strip()
				newPwd = (self.edit2.GetText() if self.edit2 else "").strip()
				repPwd = (self.edit3.GetText() if self.edit3 else "").strip()

				if len(oldPwd) < 5 or len(oldPwd) > 16:
					chat.AppendChat(chat.CHAT_TYPE_INFO, "Ì—ÃÏ ≈œŒ«· ﬂ·„… «·„—Ê— «·Õ«·Ì… »‘ﬂ· ’ÕÌÕ.")
					return
				if len(newPwd) < 5 or len(newPwd) > 16:
					chat.AppendChat(chat.CHAT_TYPE_INFO, "ﬂ·„… «·„—Ê— «·ÃœÌœ… ÌÃ» √‰   ﬂÊ‰ „‰ 5 ≈·Ï 16 Õ—›« √Ê —ﬁ„«.")
					return
				if newPwd != repPwd:
					chat.AppendChat(chat.CHAT_TYPE_INFO, "ﬂ·„… «·„—Ê— «·ÃœÌœ… Ê √ﬂÌœÂ« €Ì— „ ÿ«»ﬁÌ‰.")
					return
				if not _MobileIsSafeNewPassword(newPwd):
					chat.AppendChat(chat.CHAT_TYPE_INFO, "ﬂ·„… «·„—Ê— «·ÃœÌœ…: Õ—Ê› Ê√—ﬁ«„ ≈‰Ã·Ì“Ì… »œÊ‰ „”«›«  √Ê «·—„Ê“ ' \" \\ ` $")
					return

				# the saved password of this device changes when the server confirms (OnMobileAccountResult)
				accName = str(getattr(constInfo, "ACCOUNT_NAME", "") or "")
				constInfo._g_mobilePendingPwdChange = (accName, newPwd) if accName else None
				net.SendChatPacket("/change_account_password %s %s" % (oldPwd, newPwd))
				try:
					snd.PlaySound("sound/ui/loginok.wav")
				except:
					pass
				self.CloseModal()
			else:
				typedCode = (self.edit1.GetText() if self.edit1 else "").strip()
				if typedCode != getattr(self, "delConfirmCode", ""):
					chat.AppendChat(chat.CHAT_TYPE_INFO, "—„“  √ﬂÌœ «·Õ–› €Ì— ’ÕÌÕ° Ì—ÃÏ ﬂ «»… «·—„“ (%s) ·· √ﬂÌœ." % getattr(self, "delConfirmCode", ""))
					return
				# The saved login stays on the device: the account is only scheduled for deletion, and the
				# login screen needs the saved name and password to offer "cancel the deletion".
				net.SendChatPacket("/request_account_delete CONFIRM")
				self.CloseModal()

		def __OnSkipOrClose(self):
			cfg = LoadMobileUIConfig()
			cfg["emailWarnSkipped"] = 1
			SaveMobileUIConfig()
			try:
				snd.PlaySound("sound/ui/click.wav")
			except:
				pass
			self.CloseModal()

		def OnMouseLeftButtonDown(self):
			return True

		def OnMouseLeftButtonUp(self):
			mx, my = wndMgr.GetMousePosition()
			bx, by, bw, bh = self.__GetBoxRect()
			if not (bx <= mx <= bx + bw and by <= my <= by + bh):
				self.CloseModal()
				return True

			rx, ry = mx - bx, my - by
			# Top 3 Tabs (y = 38..68)
			if 36 <= ry <= 70:
				if 22 <= rx <= 148 and self.activeTab != 0:
					self.__SwitchTab(0)
					return True
				elif 156 <= rx <= 284 and self.activeTab != 1:
					self.__SwitchTab(1)
					return True
				elif 292 <= rx <= (bw - 22) and self.activeTab != 2:
					self.__SwitchTab(2)
					return True

			# Input boxes
			if 22 <= rx <= (bw - 22):
				if 116 <= ry <= 152:
					self.__FocusEdit(self.edit1)
					return True
				elif self.activeTab != 2 and 158 <= ry <= 194:
					self.__FocusEdit(self.edit2)
					return True
				elif self.activeTab != 2 and 200 <= ry <= 236:
					self.__FocusEdit(self.edit3)
					return True

			# Bottom buttons (y = 252..294)
			if 250 <= ry <= 296:
				if 22 <= rx <= 214:
					self.__OnSubmitCurrentTab()
					return True
				elif 226 <= rx <= (bw - 22):
					self.__OnSkipOrClose()
					return True
			return True

		def __RenderInputBox(self, bx, by, yOff, editObj, valTxt, placeTxt, placeholderStr, isSecret=False):
			inX, inY, inW, inH = bx + 22, by + yOff, self.DLG_W - 44, 34
			editObj.SetPosition(inX, inY)
			isFoc = bool(editObj and editObj.IsFocus())
			grp.SetColor(0xF51A1D24 if isFoc else 0xEE14161C)
			grp.RenderBar(inX, inY, inW, inH)
			grp.SetColor(0xFFD6A34A if isFoc else 0xFF3D352B)
			grp.RenderBox(inX, inY, inW, inH)

			rawVal = editObj.GetText() if editObj else ""
			if rawVal:
				placeTxt.Hide()
				valTxt.SetText(("*" * len(rawVal)) if isSecret else rawVal)
				valTxt.Show()
				self.__SetTxtGlobal(valTxt, inX + inW / 2, inY + inH / 2)
			else:
				valTxt.Hide()
				placeTxt.SetText(placeholderStr)
				placeTxt.Show()
				self.__SetTxtGlobal(placeTxt, inX + inW / 2, inY + inH / 2)

		def OnRender(self):
			if not self.IsShow():
				return
			try:
				if mobileInput:
					mobileInput.EndWindowScale()
			except:
				pass
			sw, sh = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
			bx, by, bw, bh = self.__GetBoxRect()

			grp.SetColor(0x78000000)
			grp.RenderBar(0, 0, sw, sh)

			grp.SetColor(0xF212100E)
			grp.RenderBar(bx, by, bw, bh)
			grp.SetColor(0xFFD6A34A)
			grp.RenderBox(bx, by, bw, bh)
			grp.SetColor(0xFF2E271E)
			grp.RenderBox(bx + 2, by + 2, bw - 4, bh - 4)

			self.__SetTxtGlobal(self.titleTxt, bx + bw / 2, by + 18)

			# 3 Tabs: [«·»—Ìœ Ê«·√„«‰] | [ﬂ·„… «·„—Ê—] | [Õ–› «·Õ”«»]
			t0Col = 0xFF5C4722 if self.activeTab == 0 else 0xFF1A1714
			t1Col = 0xFF5C4722 if self.activeTab == 1 else 0xFF1A1714
			t2Col = 0xFF5A1C22 if self.activeTab == 2 else 0xFF1A1714
			grp.SetColor(t0Col); grp.RenderBar(bx + 22, by + 38, 126, 30)
			grp.SetColor(0xFFD6A34A if self.activeTab == 0 else 0xFF3A3228); grp.RenderBox(bx + 22, by + 38, 126, 30)
			grp.SetColor(t1Col); grp.RenderBar(bx + 157, by + 38, 126, 30)
			grp.SetColor(0xFFD6A34A if self.activeTab == 1 else 0xFF3A3228); grp.RenderBox(bx + 157, by + 38, 126, 30)
			grp.SetColor(t2Col); grp.RenderBar(bx + 292, by + 38, 126, 30)
			grp.SetColor(0xFFFF6B6B if self.activeTab == 2 else 0xFF3A3228); grp.RenderBox(bx + 292, by + 38, 126, 30)
			self.__SetTxtGlobal(self.tab0Txt, bx + 22 + 63, by + 53)
			self.__SetTxtGlobal(self.tab1Txt, bx + 157 + 63, by + 53)
			self.__SetTxtGlobal(self.tab2Txt, bx + 292 + 63, by + 53)

			self.__SetTxtGlobal(self.accInfoTxt, bx + bw / 2, by + 80)

			if self.activeTab == 0:
				self.btnSaveTxt.SetText("Õ›Ÿ «· €ÌÌ—« ")
				self.hintTxt.SetText("«Õ›Ÿ »—Ìœﬂ ÊﬂÊœ «·Õ–› (7 √—ﬁ«„) ·«” ⁄«œ… Õ”«»ﬂ ⁄‰œ ‰”Ì«‰ «·»Ì«‰« :")
				self.__SetTxtGlobal(self.hintTxt, bx + bw / 2, by + 100)
				self.__RenderInputBox(bx, by, 116, self.edit1, self.f1ValTxt, self.f1PlaceTxt, "«·»—Ìœ «·≈·ﬂ —Ê‰Ì (example@gmail.com)", False)
				self.__RenderInputBox(bx, by, 158, self.edit2, self.f2ValTxt, self.f2PlaceTxt, "ﬂÊœ «·Õ–› Ê«·√„«‰ (7 √—ﬁ«„ Œ«’… »ﬂ)", False)
				self.__RenderInputBox(bx, by, 200, self.edit3, self.f3ValTxt, self.f3PlaceTxt, "ﬂ·„… «·„—Ê— «·Õ«·Ì… („ÿ·Ê»… ›ﬁÿ ⁄‰œ  €ÌÌ— »—Ìœ „— »ÿ ”«»ﬁ«)", True)
			elif self.activeTab == 1:
				self.btnSaveTxt.SetText("Õ›Ÿ «· €ÌÌ—« ")
				self.hintTxt.SetText("√œŒ· ﬂ·„… «·„—Ê— «·Õ«·Ì… Êﬂ·„… «·„—Ê— «·ÃœÌœ… (5-16 Õ—›« √Ê —ﬁ„«):")
				self.__SetTxtGlobal(self.hintTxt, bx + bw / 2, by + 100)
				self.__RenderInputBox(bx, by, 116, self.edit1, self.f1ValTxt, self.f1PlaceTxt, "ﬂ·„… «·„—Ê— «·Õ«·Ì…", True)
				self.__RenderInputBox(bx, by, 158, self.edit2, self.f2ValTxt, self.f2PlaceTxt, "ﬂ·„… «·„—Ê— «·ÃœÌœ… (5-16)", True)
				self.__RenderInputBox(bx, by, 200, self.edit3, self.f3ValTxt, self.f3PlaceTxt, " √ﬂÌœ ﬂ·„… «·„—Ê— «·ÃœÌœ…", True)
			else:
				self.btnSaveTxt.SetText(" √ﬂÌœ Õ–› «·Õ”«» ‰Â«∆Ì«")
				self.hintTxt.SetText("”Ì „ ÃœÊ·… Õ–› «·Õ”«» ÊÃ„Ì⁄ »Ì«‰« Â ‰Â«∆Ì«. «ﬂ » «·—„“ (%s) ·· √ﬂÌœ:" % getattr(self, "delConfirmCode", "4829"))
				self.__SetTxtGlobal(self.hintTxt, bx + bw / 2, by + 100)
				self.__RenderInputBox(bx, by, 116, self.edit1, self.f1ValTxt, self.f1PlaceTxt, "«ﬂ » —„“ «· √ﬂÌœ (%s) Â‰« ·Õ–› «·Õ”«»" % getattr(self, "delConfirmCode", "4829"), False)
				self.f2ValTxt.Hide(); self.f2PlaceTxt.Hide(); self.edit2.SetPosition(-5000, -5000)
				self.f3ValTxt.Hide(); self.f3PlaceTxt.Hide(); self.edit3.SetPosition(-5000, -5000)

			# Save / Delete Confirm button
			grp.SetColor(0xFF5A1C22 if self.activeTab == 2 else 0xFF1E3B24); grp.RenderBar(bx + 22, by + 252, 192, 38)
			grp.SetColor(0xFFFF6B6B if self.activeTab == 2 else 0xFF56B86A); grp.RenderBox(bx + 22, by + 252, 192, 38)
			self.__SetTxtGlobal(self.btnSaveTxt, bx + 22 + 96, by + 271)

			# Close / Skip button
			grp.SetColor(0xFF321619); grp.RenderBar(bx + 226, by + 252, 192, 38)
			grp.SetColor(0xFF9E4242); grp.RenderBox(bx + 226, by + 252, 192, 38)
			self.__SetTxtGlobal(self.btnSkipTxt, bx + 226 + 96, by + 271)

	def OpenMobileEmailBindModal():
		dlg = getattr(constInfo, "_g_mobileEmailModal", None)
		if dlg is None:
			dlg = MobileEmailBindModal()
			constInfo._g_mobileEmailModal = dlg
		dlg.OpenModal()

	constInfo.OpenMobileEmailBindModal = OpenMobileEmailBindModal
	constInfo.LoadMobileUIConfig = LoadMobileUIConfig
	constInfo.SaveMobileUIConfig = SaveMobileUIConfig
	constInfo.ApplyGlobalMobileUIConfig = ApplyGlobalMobileUIConfig
	constInfo.OpenMobileButtonLayoutEditor = OpenMobileButtonLayoutEditor
	constInfo.SaveMobileChatPos = SaveMobileChatPos
	constInfo.OnMobileChatDragged = OnMobileChatDragged
	constInfo.CheckAutoCloseMobileChat = CheckAutoCloseMobileChat

	def DismissMobileTooltipsOnTap(mx, my):
		itf = constInfo.GetInterfaceInstance() if hasattr(constInfo, "GetInterfaceInstance") else None
		g = constInfo.GetGameInstance() if hasattr(constInfo, "GetGameInstance") else None

		# Grab true physical screen touch coordinates in case (mx, my) was mapped through a scaled window (e.g. Inventory 1.65x)
		rawX, rawY = mx, my
		if mx >= 0 and my >= 0 and mobileInput and hasattr(mobileInput, "GetCameraTouchState"):
			try:
				res = mobileInput.GetCameraTouchState()
				if len(res) >= 11 and res[9] > 0 and res[10] > 0:
					rawX, rawY = res[9], res[10]
			except:
				pass

		# 1. Hide AffectShower tooltip on first tap anywhere outside the affect icons
		aff = getattr(g, "affectShower", None) if g else None
		if aff:
			ttAff = getattr(aff, "toolTip", None)
			if ttAff and ttAff.IsShow():
				if mx < 0 or my < 0 or not aff.IsIn():
					try:
						ttAff.HideToolTip()
					except:
						ttAff.Hide()
			for img in getattr(aff, "affectImageDict", {}).values():
				if hasattr(img, "toolTip") and img.toolTip and img.toolTip.IsShow():
					if mx < 0 or my < 0 or not img.IsIn():
						img.toolTip.HideToolTip()

		# 2. Hide MiniMap hover tooltips when tapping elsewhere
		mm = getattr(itf, "wndMiniMap", None) if itf else None
		if mm:
			for tName in ("sungmaheeTooltip", "tooptipMailBox", "tooltipMailBoxGM", "tooltipInfo"):
				tObj = getattr(mm, tName, None)
				if tObj and tObj.IsShow():
					if mx < 0 or my < 0 or not mm.IsIn():
						tObj.Hide()

		# 3. Hide ALL active ToolTip / ItemToolTip instances (Inventory, SpecialStorage, IkarusShop, Safebox, etc.)
		#    unless the tap landed directly on the tooltip's action buttons!
		def _IsTapOnTooltipButtons(tt):
			if mx < 0 or my < 0:
				return False
			extBar = getattr(tt, "_mobileExternalActionBar", None)
			if extBar and extBar.IsShow():
				bx, by = extBar.GetGlobalPosition()
				bw, bh = extBar.GetWidth(), extBar.GetHeight()
				for px, py in ((rawX, rawY), (mx, my)):
					if (bx - 6) <= px <= (bx + bw + 6) and (by - 6) <= py <= (by + bh + 6):
						return True
			if getattr(tt, "mobileInvenContext", None) is not None:
				tx, ty = tt.GetGlobalPosition()
				tw, th = tt.GetWidth(), tt.GetHeight()
				for px, py in ((rawX, rawY), (mx, my)):
					if (tx - 6) <= px <= (tx + tw + 6) and (ty + th - 52) <= py <= (ty + th + 6):
						return True
			return False

		checkedTooltips = set()
		ttItem = getattr(itf, "tooltipItem", None) if itf else None
		if ttItem and ttItem.IsShow():
			checkedTooltips.add(id(ttItem))
			if not _IsTapOnTooltipButtons(ttItem):
				ttItem.HideToolTip()

		try:
			import __builtin__
			aliveRefs = []
			for r in getattr(__builtin__, "_g_mobileToolTipList", []):
				tt = r()
				if tt is not None:
					aliveRefs.append(r)
					if id(tt) not in checkedTooltips and tt.IsShow():
						checkedTooltips.add(id(tt))
						if not _IsTapOnTooltipButtons(tt):
							try:
								tt.HideToolTip()
							except:
								tt.Hide()
			__builtin__._g_mobileToolTipList = aliveRefs
		except:
			pass

		# 4. If a Skill, Emoticon, or QuickSlot is attached to mouseController and the player taps anywhere outside the 8 QuickSlots:
		#    - For SLOT_TYPE_QUICK_SLOT: delete/throw away the quickslot!
		#    - For SLOT_TYPE_SKILL / SLOT_TYPE_EMOTION: cancel attachment cleanly!
		if mouseModule.mouseController.isAttached():
			attType = mouseModule.mouseController.GetAttachedType()
			if attType in (player.SLOT_TYPE_SKILL, player.SLOT_TYPE_EMOTION, player.SLOT_TYPE_QUICK_SLOT):
				mcInst = getattr(constInfo, "MOBILE_CONTROLS_INSTANCE", None)
				tappedOnSlot = False
				if mcInst and mx >= 0 and my >= 0:
					for node in getattr(mcInst, "slotNodes", []):
						sx, sy = node.GetGlobalPosition()
						sw = node.GetWidth()
						if sx - 6 <= mx <= sx + sw + 6 and sy - 6 <= my <= sy + sw + 6:
							tappedOnSlot = True
							break
				if not tappedOnSlot:
					if attType == player.SLOT_TYPE_QUICK_SLOT:
						attachedGlobalSlot = mouseModule.mouseController.GetAttachedSlotNumber()
						player.RequestDeleteGlobalQuickSlot(attachedGlobalSlot)
						mouseModule.mouseController.DeattachObject()
						if mcInst:
							mcInst.detachTargetSlot = -1
							mcInst.RefreshQuickSlot()
					else:
						mouseModule.mouseController.DeattachObject()

	constInfo.DismissMobileTooltipsOnTap = DismissMobileTooltipsOnTap

	def _SetImageAlpha(img, alpha):
		if not img:
			return
		a = max(0.0, min(1.0, float(alpha)))
		try:
			wndMgr.SetDiffuseColor(img.hWnd, 1.0, 1.0, 1.0, a)
		except:
			try:
				img.SetAlpha(a)
			except:
				pass

	def _SetWidgetGlobalPos(widget, targetGx, targetGy):
		if not widget:
			return
		widget.SetPosition(0, 0)
		gx0, gy0 = widget.GetGlobalPosition()
		dx = int(targetGx - gx0)
		dy = int(targetGy - gy0)
		widget.SetPosition(dx, dy)
		if abs(widget.GetGlobalPosition()[0] - targetGx) > 2:
			widget.SetPosition(-dx, dy)

	class MobileHoldButton(ui.Window):
		def __init__(self, size, upTex, downTex, onPressCallback, onReleaseCallback=None, customKey=None, layer="UI_BOTTOM"):
			ui.Window.__init__(self, layer)
			self.SetWindowName("MobileHUDFixed")
			self.customKey = customKey
			self.baseSize = size
			self.curSize = size
			self.curScale = 1.0
			self.indivScale = 1.0
			self.curAlpha = 1.0
			self.SetSize(size, size)
			self.onPressCallback = onPressCallback
			self.onReleaseCallback = onReleaseCallback
			self.isPressed = False
			self.editMode = False
			self.isSelectedInEdit = False
			self.isDraggingInEdit = False
			self.dragOffsetX = 0
			self.dragOffsetY = 0
			self.onEditSelectCallback = None
			self.onEditMoveCallback = None

			self.imgUp = ui.ExpandedImageBox()
			self.imgUp.SetParent(self)
			self.imgUp.AddFlag("not_pick")
			try:
				self.imgUp.LoadImage(upTex)
			except:
				pass
			self.natUpW = max(1, self.imgUp.GetWidth())
			self.natUpH = max(1, self.imgUp.GetHeight())
			self.imgUp.SetPosition(0, 0)
			self.imgUp.Show()

			self.imgDown = ui.ExpandedImageBox()
			self.imgDown.SetParent(self)
			self.imgDown.AddFlag("not_pick")
			try:
				self.imgDown.LoadImage(downTex)
			except:
				pass
			self.natDnW = max(1, self.imgDown.GetWidth())
			self.natDnH = max(1, self.imgDown.GetHeight())
			self.imgDown.SetPosition(0, 0)
			self.imgDown.Hide()

			self.__UpdateImageScale()

		def __del__(self):
			ui.Window.__del__(self)

		def __UpdateImageScale(self):
			totalScale = self.curScale * self.indivScale
			self.curSize = max(24, int(self.baseSize * totalScale + 0.5) & ~1)
			self.SetSize(self.curSize, self.curSize)
			wUp = max(1, getattr(self, "natUpW", self.baseSize))
			hUp = max(1, getattr(self, "natUpH", self.baseSize))
			self.imgUp.SetSize(wUp, hUp)
			self.imgUp.SetScale(float(self.curSize) / float(wUp), float(self.curSize) / float(hUp))
			wDn = max(1, getattr(self, "natDnW", self.baseSize))
			hDn = max(1, getattr(self, "natDnH", self.baseSize))
			self.imgDown.SetSize(wDn, hDn)
			self.imgDown.SetScale(float(self.curSize) / float(wDn), float(self.curSize) / float(hDn))
			_SetImageAlpha(self.imgUp, self.curAlpha)
			_SetImageAlpha(self.imgDown, min(1.0, self.curAlpha + 0.15))

		def SetScaleAndAlpha(self, scale, alpha, indivScale=None):
			self.curScale = max(0.4, min(2.0, float(scale)))
			if indivScale is not None:
				self.indivScale = max(0.5, min(1.8, float(indivScale)))
			self.curAlpha = max(0.0, min(1.0, float(alpha)))
			self.__UpdateImageScale()

		def SetTextures(self, upTex, downTex):
			try:
				self.imgUp.LoadImage(upTex)
				self.natUpW = max(1, self.imgUp.GetWidth())
				self.natUpH = max(1, self.imgUp.GetHeight())
				self.imgDown.LoadImage(downTex)
				self.natDnW = max(1, self.imgDown.GetWidth())
				self.natDnH = max(1, self.imgDown.GetHeight())
			except:
				pass
			self.__UpdateImageScale()

		def OnMouseLeftButtonDown(self):
			if self.editMode:
				if self.onEditSelectCallback and not self.onEditSelectCallback(self):
					return True
				self.isDraggingInEdit = True
				mx, my = wndMgr.GetMousePosition()
				gx, gy = self.GetGlobalPosition()
				self.dragOffsetX = mx - gx
				self.dragOffsetY = my - gy
				return True
			self.isPressed = True
			self.imgUp.Hide()
			self.imgDown.Show()
			if self.onPressCallback:
				self.onPressCallback()
			return True

		def OnMouseLeftButtonUp(self):
			if self.editMode:
				self.isDraggingInEdit = False
				if self.onEditMoveCallback:
					self.onEditMoveCallback(self)
				return True
			if self.isPressed:
				self.isPressed = False
				self.imgDown.Hide()
				self.imgUp.Show()
				if self.onReleaseCallback:
					self.onReleaseCallback()
			return True

		def ForceRelease(self):
			self.isDraggingInEdit = False
			if self.isPressed:
				self.isPressed = False
				self.imgDown.Hide()
				self.imgUp.Show()
				if self.onReleaseCallback:
					self.onReleaseCallback()

		def OnRender(self):
			if self.editMode:
				gx, gy = self.GetGlobalPosition()
				grp.SetColor(0xFFFFD700 if self.isSelectedInEdit else 0x8800E5FF)
				grp.RenderBox(gx, gy, self.curSize, self.curSize)
				if self.isSelectedInEdit:
					grp.RenderBox(gx + 1, gy + 1, self.curSize - 2, self.curSize - 2)

	def _RoyalHudTex(name, fallback):
		# New look: the HUD pictures drawn in the royal style (data012/mobileui/hud/). The classic option
		# and a missing file give the old picture.
		try:
			if hasattr(constInfo, "IsMobileClassicMode") and constInfo.IsMobileClassicMode():
				return fallback
			path = "mobileui/hud/%s.tga" % name
			if app.IsExistFile(path):
				return path
		except:
			pass
		return fallback

	class MobileTopMenuBar(object):
		"""Top-Right Corner Bar (No Collapse Button) Ordered Right-to-Left:
		1. uisystem (Settings Gear) -> 2. inventory -> 3. special inventory -> 4. uicharacter -> 5. uiikarus -> 6. alchemy -> 7. quick access
		"""
		BASE_BTN_SIZE = 56
		BASE_BTN_STEP = 50
		RIGHT_SAFE_MARGIN = 8
		TOP_MARGIN = 2

		def __init__(self, taskBar):
			self.taskBar = taskBar
			self.barScale = 1.0
			self.barAlpha = 0.95
			self.buttons = []
			self.__BuildBar()

		def __BuildBar(self):
			# 1. uisystem (Settings Gear)
			self.btnSys = MobileHoldButton(
				self.BASE_BTN_SIZE, _RoyalHudTex("top_sys_norm", "mark/m_top_sys_norm_v4.tga"), _RoyalHudTex("top_sys_down", "mark/m_top_sys_down_v4.tga"),
				ui.__mem_func__(self.__OnClickSystem)
			)
			self.btnSys.Show()

			# 2. inventory
			self.btnInven = MobileHoldButton(
				self.BASE_BTN_SIZE, _RoyalHudTex("top_inven_norm", "mark/m_top_inven_norm_v4.tga"), _RoyalHudTex("top_inven_down", "mark/m_top_inven_down_v4.tga"),
				ui.__mem_func__(self.__OnClickInventory)
			)
			self.btnInven.Show()

			# 3. special inventory
			self.btnSpecInven = MobileHoldButton(
				self.BASE_BTN_SIZE, _RoyalHudTex("top_spec_norm", "mark/m_top_spec_norm_v4.tga"), _RoyalHudTex("top_spec_down", "mark/m_top_spec_down_v4.tga"),
				ui.__mem_func__(self.__OnClickSpecialStorage)
			)
			self.btnSpecInven.Show()

			# 4. uicharacter
			self.btnChar = MobileHoldButton(
				self.BASE_BTN_SIZE, _RoyalHudTex("top_char_norm", "mark/m_top_char_norm_v4.tga"), _RoyalHudTex("top_char_down", "mark/m_top_char_down_v4.tga"),
				ui.__mem_func__(self.__OnClickCharacter)
			)
			self.btnChar.Show()

			# 5. community (Friends / Guild Messenger)
			self.btnComm = MobileHoldButton(
				self.BASE_BTN_SIZE, _RoyalHudTex("top_comm_norm", "mark/m_top_comm_norm_v4.tga"), _RoyalHudTex("top_comm_down", "mark/m_top_comm_down_v4.tga"),
				ui.__mem_func__(self.__OnClickMessenger)
			)
			self.btnComm.Show()

			# 6. uiikarus (Market Stall)
			self.btnShop = MobileHoldButton(
				self.BASE_BTN_SIZE, _RoyalHudTex("top_shop_norm", "mark/m_top_shop_norm_v4.tga"), _RoyalHudTex("top_shop_down", "mark/m_top_shop_down_v4.tga"),
				ui.__mem_func__(self.__OnClickOfflineShop)
			)
			self.btnShop.Show()

			# 7. alchemy (Dragon Soul)
			self.btnDS = MobileHoldButton(
				self.BASE_BTN_SIZE, _RoyalHudTex("top_ds_norm", "mark/m_top_ds_norm_v4.tga"), _RoyalHudTex("top_ds_down", "mark/m_top_ds_down_v4.tga"),
				ui.__mem_func__(self.__OnClickDragonSoul)
			)
			self.btnDS.Show()

			# 8. quick access (Systems Visual Drawer)
			utilNormTex = "mark/m_top_util_norm_v4.tga" if os.path.exists("mark/m_top_util_norm_v4.tga") else "mark/m_top_auto_norm_v4.tga"
			utilDownTex = "mark/m_top_util_down_v4.tga" if os.path.exists("mark/m_top_util_down_v4.tga") else "mark/m_top_auto_down_v4.tga"
			self.btnUtil = MobileHoldButton(
				self.BASE_BTN_SIZE, _RoyalHudTex("top_util_norm", utilNormTex), _RoyalHudTex("top_util_down", utilDownTex),
				ui.__mem_func__(self.__OnClickUtilityDrawer)
			)
			self.btnUtil.Show()

			# 9. events: opens the events panel that slides in from the right (uimobileevents.py).
			# A small light on the button shows that an event is active.
			self.btnEvents = None
			self.eventsBadge = None
			try:
				import uiMobileEvents
				self.btnEvents = MobileHoldButton(
					self.BASE_BTN_SIZE, _RoyalHudTex("top_events_norm", uiMobileEvents.BUTTON_NORMAL), _RoyalHudTex("top_events_down", uiMobileEvents.BUTTON_DOWN),
					None, ui.__mem_func__(self.__OnClickEvents)
				)
				self.btnEvents.Show()
				self.eventsBadge = uiMobileEvents.ActiveBadge(self.btnEvents)
			except Exception as e:
				self.btnEvents = None
				self.eventsBadge = None
				import dbg
				dbg.TraceError("uiTaskBar: events button not made: %s" % str(e))

			# 10. party match and 11. combat zone: their own buttons here instead of the small ones under
			# the minimap (uiminimap.py hides those in the new look)
			self.btnPartyMatch = None
			self.btnCombatZone = None
			try:
				if getattr(app, "ENABLE_PARTY_MATCH", 0):
					self.btnPartyMatch = MobileHoldButton(
						self.BASE_BTN_SIZE, "mobileui/topbar/btn_party_norm.tga", "mobileui/topbar/btn_party_down.tga",
						None, ui.__mem_func__(self.__OnClickPartyMatch)
					)
					self.btnPartyMatch.Show()
				if hasattr(net, "SendCombatZoneRequestActionPacket"):
					self.btnCombatZone = MobileHoldButton(
						self.BASE_BTN_SIZE, "mobileui/topbar/btn_combat_norm.tga", "mobileui/topbar/btn_combat_down.tga",
						None, ui.__mem_func__(self.__OnClickCombatZone)
					)
					self.btnCombatZone.Show()
			except Exception as e:
				import dbg
				dbg.TraceError("uiTaskBar: party match / combat zone buttons not made: %s" % str(e))

			# Ordered from first (rightmost corner) to left:
			self.buttons = [
				self.btnSys,
				self.btnInven,
				self.btnSpecInven,
				self.btnChar,
				self.btnComm,
				self.btnShop,
				self.btnDS,
				self.btnUtil,
			]
			if self.btnPartyMatch:
				self.buttons.append(self.btnPartyMatch)
			if self.btnCombatZone:
				self.buttons.append(self.btnCombatZone)
			# the events button is the last one of the row
			if self.btnEvents:
				self.buttons.append(self.btnEvents)
			self.collapsibleButtons = []

		def ApplyScaleAndAlpha(self, scale, alpha):
			self.barScale = max(0.5, min(1.5, float(scale)))
			self.barAlpha = max(0.0, min(1.0, float(alpha)))
			for b in self.buttons:
				b.SetScaleAndAlpha(self.barScale, self.barAlpha)
			self.UpdateLayout(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())

		def UpdateLayout(self, sw, sh):
			btnSize = max(44, int(self.BASE_BTN_SIZE * self.barScale))
			btnStep = max(38, int(self.BASE_BTN_STEP * self.barScale))
			topY = self.TOP_MARGIN
			curX = sw - btnSize - self.RIGHT_SAFE_MARGIN
			for b in self.buttons:
				b.SetPosition(curX, topY)
				b.Show()
				curX -= btnStep
			if getattr(self, "eventsBadge", None):
				self.eventsBadge.SetPosition(btnSize - 18, 4)

		def __OnClickPartyMatch(self):
			interface = constInfo.GetInterfaceInstance()
			if interface and hasattr(interface, "TogglePartyMatchWindow"):
				try:
					interface.TogglePartyMatchWindow()
				except Exception as e:
					import dbg
					dbg.TraceError("uiTaskBar: party match: %s" % str(e))

		def __OnClickCombatZone(self):
			try:
				net.SendCombatZoneRequestActionPacket(net.COMBAT_ZONE_ACTION_OPEN_RANKING, net.COMBAT_ZONE_EMPTY_DATA)
			except Exception as e:
				import dbg
				dbg.TraceError("uiTaskBar: combat zone: %s" % str(e))

		def __OnClickEvents(self):
			# on release, so the same touch does not also land on the panel that opens
			try:
				import uiMobileEvents
				uiMobileEvents.Toggle()
			except Exception as e:
				import dbg
				dbg.TraceError("uiTaskBar: events panel: %s" % str(e))

		def __OnClickUtilityDrawer(self):
			if hasattr(self.taskBar, "wndUtilityMenu") and self.taskBar.wndUtilityMenu:
				self.taskBar.wndUtilityMenu.Hide()
			mc = getattr(self.taskBar, "mobileControls", None) or getattr(constInfo, "MOBILE_CONTROLS_INSTANCE", None)
			if mc and getattr(mc, "utilityDrawer", None):
				mc.utilityDrawer.Toggle()

		def __OnClickDragonSoul(self):
			interface = constInfo.GetInterfaceInstance()
			if interface:
				interface.ToggleDragonSoulWindow()

		def __OnClickOfflineShop(self):
			interface = constInfo.GetInterfaceInstance()
			if interface:
				interface.ToggleIkashopBusinessBoard()

		def __OnClickSpecialStorage(self):
			interface = constInfo.GetInterfaceInstance()
			if interface:
				interface.ToggleSpecialStorageWindow()

		def __OnClickInventory(self):
			self.taskBar.ToggleBothInventories()

		def __OnClickCharacter(self):
			interface = constInfo.GetInterfaceInstance()
			if interface:
				interface.ToggleCharacterWindowStatusPage()

		def __OnClickMessenger(self):
			interface = constInfo.GetInterfaceInstance()
			if interface:
				interface.ToggleMessenger()

		def __OnClickSystem(self):
			interface = constInfo.GetInterfaceInstance()
			if interface:
				interface.ToggleSystemDialog()

		def ReleaseAll(self):
			for b in self.buttons:
				if b.isPressed:
					b.ForceRelease()

		def Hide(self):
			for b in self.buttons:
				b.ForceRelease()
				b.Hide()

		def Destroy(self):
			self.Hide()
			self.buttons = []
			self.collapsibleButtons = []
			self.taskBar = None
			self.eventsBadge = None
			self.btnEvents = None
			self.btnPartyMatch = None
			self.btnCombatZone = None
			try:
				import uiMobileEvents
				uiMobileEvents.Destroy()
			except:
				pass

	class MobileUtilityDrawer(ui.Window):
		"""Pure-Visual Right-Side Slide-Out Quick Access Drawer in uicharacter's exact warm dark-brown & gold palette.
		No text descriptions, no '‰Ÿ«„/Œœ„« ' clutter, and Anti-EXP completely hidden on mobile.
		"""
		ANIM_DURATION = 0.22
		TILE_SIZE = 88
		ICON_SIZE = 74
		TILE_GAP = 14
		COLS = 3

		def __init__(self, taskBar):
			from _weakref import proxy
			ui.Window.__init__(self, "TOP_MOST")
			self.SetWindowName("MobileUtilityDrawer")
			self.AddFlag("ltr")
			self.taskBar = proxy(taskBar)
			self.progress = 0.0
			self.targetProgress = 0.0
			self.startProgress = 0.0
			self.animStartTime = 0.0
			self.isClosing = False
			self.pressedCardIdx = -1
			self.cards = []
			self.cardIcons = []

			self.closeIconImg = ui.ExpandedImageBox()
			self.closeIconImg.SetParent(self)
			self.closeIconImg.AddFlag("ltr")
			self.closeIconImg.AddFlag("not_pick")
			if os.path.exists("mark/m_tt_close_norm.tga"):
				try:
					self.closeIconImg.LoadImage("mark/m_tt_close_norm.tga")
				except:
					pass
			self.closeIconImg.Show()

			self.__BuildVisualTiles()
			self.Hide()

		def __del__(self):
			ui.Window.__del__(self)

		def __BuildVisualTiles(self):
			# Pure visual 3x3 tiles (Alchemy & Anti-EXP excluded on mobile)
			rawSystems = [
				{"id": "AUTOHUNT",     "iconIdx": 0,  "fallback": "02", "enabled": True, "cb": self.__OnTapAutoHunt},
				{"id": "SWITCHBOT",    "iconIdx": 1,  "fallback": "08", "enabled": True, "cb": self.__OnTapSwitchbot},
				{"id": "SHOPSEARCH",   "iconIdx": 3,  "fallback": "35", "enabled": True, "cb": self.__OnTapShopSearch},
				{"id": "WONEXCHANGE",  "iconIdx": 4,  "fallback": "49", "enabled": True, "cb": self.__OnTapWonExchange},
				{"id": "SPECSTORAGE",  "iconIdx": 5,  "fallback": "18", "enabled": True, "cb": self.__OnTapSpecialStorage},
				{"id": "SAFEBOX",      "iconIdx": 6,  "fallback": "17", "enabled": True, "cb": self.__OnTapSafebox},
				{"id": "PET",          "iconIdx": 7,  "fallback": "05", "enabled": True, "cb": self.__OnTapPet},
				{"id": "PICKFILTER",   "iconIdx": 8,  "fallback": "37", "enabled": bool(getattr(app, "__BL_PICK_FILTER__", False)), "cb": self.__OnTapPickFilter},
				{"id": "RENDERTARGET", "iconIdx": 10, "fallback": "09", "enabled": bool(getattr(app, "ENABLE_RENDER_TARGET", False)), "cb": self.__OnTapRenderTarget},
			]

			self.cards = [c for c in rawSystems if c["enabled"]]
			self.cardIcons = []

			for c in self.cards:
				ic = ui.ExpandedImageBox()
				ic.SetParent(self)
				ic.AddFlag("ltr")
				ic.AddFlag("not_pick")
				customTex = "mark/m_util_icon_%d.tga" % c["iconIdx"]
				loaded = False
				royalTex = _RoyalHudTex("util_%d" % c["iconIdx"], "")
				if royalTex:
					try:
						ic.LoadImage(royalTex)
						loaded = True
					except:
						loaded = False
				if not loaded and os.path.exists(customTex):
					try:
						ic.LoadImage(customTex)
						loaded = True
					except:
						loaded = False
				if not loaded:
					try:
						ic.LoadImage("d:/ymir work/ui/button/Normal/%s_normal.png" % c["fallback"])
						loaded = True
					except:
						pass
				iw = max(1, ic.GetWidth())
				ih = max(1, ic.GetHeight())
				ic.SetSize(iw, ih)
				ic.SetScale(float(self.ICON_SIZE) / float(iw), float(self.ICON_SIZE) / float(ih))
				ic.Show()
				self.cardIcons.append(ic)

		def IsOpen(self):
			return self.IsShow() and not self.isClosing

		def Toggle(self):
			if self.IsOpen():
				self.Close()
			else:
				self.Open()

		def Open(self):
			sw, sh = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
			self.SetSize(sw, sh)
			self.SetPosition(0, 0)
			self.isClosing = False
			self.pressedCardIdx = -1
			self.startProgress = self.progress if self.IsShow() else 0.0
			self.targetProgress = 1.0
			self.animStartTime = app.GetTime()
			self.Show()
			self.SetTop()

		def Close(self):
			if not self.IsShow() or self.isClosing:
				return
			self.isClosing = True
			self.pressedCardIdx = -1
			self.startProgress = self.progress
			self.targetProgress = 0.0
			self.animStartTime = app.GetTime()

		def __GetMetrics(self):
			sw = wndMgr.GetScreenWidth()
			sh = wndMgr.GetScreenHeight()
			padX = 22
			cols = self.COLS
			totalRows = (len(self.cards) + cols - 1) / cols
			gridW = cols * self.TILE_SIZE + (cols - 1) * self.TILE_GAP
			gridH = totalRows * self.TILE_SIZE + max(0, totalRows - 1) * self.TILE_GAP
			drawerW = gridW + padX * 2
			drawerX = int(sw - drawerW * self.progress)
			topY = max(54, (sh - gridH) / 2 + 12)
			return {
				"sw": sw, "sh": sh,
				"drawerW": drawerW, "drawerX": drawerX,
				"padX": padX, "topY": topY,
				"gridW": gridW, "gridH": gridH,
			}

		def __GetTileRect(self, idx, m):
			col = idx % self.COLS
			row = idx / self.COLS
			# RTL-friendly column order (right-to-left)
			rtlCol = (self.COLS - 1) - col
			tx = m["drawerX"] + m["padX"] + rtlCol * (self.TILE_SIZE + self.TILE_GAP)
			ty = m["topY"] + row * (self.TILE_SIZE + self.TILE_GAP)
			return tx, ty, self.TILE_SIZE, self.TILE_SIZE

		def OnMouseLeftButtonDown(self):
			mx, my = wndMgr.GetMousePosition()
			m = self.__GetMetrics()
			self.pressedCardIdx = -1
			if mx < m["drawerX"]:
				return True
			for idx in xrange(len(self.cards)):
				tx, ty, tw, th = self.__GetTileRect(idx, m)
				if tx <= mx <= tx + tw and ty <= my <= ty + th:
					self.pressedCardIdx = idx
					break
			return True

		def OnMouseLeftButtonUp(self):
			mx, my = wndMgr.GetMousePosition()
			m = self.__GetMetrics()
			prevPressed = self.pressedCardIdx
			self.pressedCardIdx = -1

			if mx < m["drawerX"]:
				self.Close()
				return True

			# Top-left visual Close [X] button
			if (m["drawerX"] + 14) <= mx <= (m["drawerX"] + 54) and 12 <= my <= 52:
				self.Close()
				return True

			for idx, c in enumerate(self.cards):
				tx, ty, tw, th = self.__GetTileRect(idx, m)
				if tx <= mx <= tx + tw and ty <= my <= ty + th:
					if prevPressed == idx or prevPressed == -1:
						try:
							snd.PlaySound("sound/ui/click.wav")
						except:
							pass
						c["cb"]()
					return True
			return True

		def __OnTapAutoHunt(self):
			self.Close()
			if self.taskBar:
				self.taskBar._TaskBar__OnClickAutoHunt()

		def __OnTapSwitchbot(self):
			self.Close()
			if self.taskBar:
				self.taskBar._TaskBar__OnClickSwitchbot()

		def __OnTapDragonSoul(self):
			self.Close()
			if self.taskBar:
				self.taskBar._TaskBar__OnClickDragonSoul()

		def __OnTapShopSearch(self):
			self.Close()
			if self.taskBar:
				self.taskBar._TaskBar__OnClickIkarusSearch()

		def __OnTapWonExchange(self):
			self.Close()
			if self.taskBar:
				self.taskBar._TaskBar__OnClickWonExchange()

		def __OnTapSpecialStorage(self):
			self.Close()
			if self.taskBar:
				self.taskBar._TaskBar__OnClickSpecialStorage()

		def __OnTapSafebox(self):
			self.Close()
			if self.taskBar:
				self.taskBar._TaskBar__OnClickSafebox()

		def __OnTapPet(self):
			self.Close()
			if self.taskBar:
				self.taskBar._TaskBar__OnClickPetMenu()

		def __OnTapPickFilter(self):
			self.Close()
			if self.taskBar:
				self.taskBar._TaskBar__OnClickPickUpFilter()

		def __OnTapRenderTarget(self):
			self.Close()
			if self.taskBar:
				self.taskBar._TaskBar__OnClickRenderTarget()

		def OnRender(self):
			if not self.IsShow():
				return
			try:
				if mobileInput:
					mobileInput.EndWindowScale()
			except:
				pass

			now = app.GetTime()
			elapsed = now - self.animStartTime
			dur = max(0.05, self.ANIM_DURATION)
			t = min(1.0, max(0.0, elapsed / dur))
			easeOut = 1.0 - ((1.0 - t) ** 3)
			self.progress = self.startProgress + (self.targetProgress - self.startProgress) * easeOut

			if self.isClosing and t >= 0.999:
				self.isClosing = False
				self.progress = 0.0
				self.Hide()
				return

			m = self.__GetMetrics()
			sw, sh = m["sw"], m["sh"]
			dx, dw = m["drawerX"], m["drawerW"]

			# 1. Darkened Backdrop
			grp.SetColor(grp.GenerateColor(0.0, 0.0, 0.0, 0.55 * self.progress))
			grp.RenderBar(0, 0, sw, sh)

			# 2. Warm Dark-Brown Slide-Out Drawer Panel (100% matching uicharacter.py palette!)
			grp.SetColor(0xD812100E)
			grp.RenderBar(dx, 0, dw, sh)

			# Left Antique Bronze-Gold Vertical Edge Bevel (matching uicharacter.py)
			grp.SetColor(0xFF4A3F2F)
			grp.RenderBar(dx, 0, 1, sh)
			grp.SetColor(0xFFD6A34A)
			grp.RenderBar(dx + 1, 0, 1, sh)
			grp.SetColor(0xFF2B2620)
			grp.RenderBar(dx + 2, 0, 1, sh)

			# Top-left visual Close [X] Icon Button
			self.closeIconImg.SetPosition(dx + 16, 14)

			# 3. Render Pure Visual Icon Tiles
			for idx in xrange(len(self.cards)):
				tx, ty, tw, th = self.__GetTileRect(idx, m)
				isPressed = (self.pressedCardIdx == idx)

				# Sculpted Dark-Brown Socket Tile (matching uicharacter's 0xFF181512 & 0xFF3A3227 / 0xFFD6A34A)
				grp.SetColor(0xFF2B2419 if isPressed else 0xFF181512)
				grp.RenderBar(tx, ty, tw, th)

				# Subtle top glass sheen inside tile
				grp.SetColor(0x16FFE8C2)
				grp.RenderBar(tx + 2, ty + 2, tw - 4, 20)

				grp.SetColor(0xFFD6A34A if isPressed else 0xFF463D2E)
				grp.RenderBox(tx, ty, tw, th)
				grp.SetColor(0xFF0E0C0A)
				grp.RenderBox(tx + 1, ty + 1, tw - 2, th - 2)

				# Corner gold-bronze pin accents
				grp.SetColor(0xFFD6A34A)
				grp.RenderBar(tx + 3, ty + 3, 4, 1)
				grp.RenderBar(tx + 3, ty + 3, 1, 4)
				grp.RenderBar(tx + tw - 7, ty + 3, 4, 1)
				grp.RenderBar(tx + tw - 4, ty + 3, 1, 4)

				# Center the 74x74 Full-Color Illustrated Medallion inside the 88x88 tile
				ic = self.cardIcons[idx]
				icOff = (tw - self.ICON_SIZE) / 2
				ic.SetPosition(tx + icOff, ty + icOff)

	class MobileQuickSlotNode(ui.Window):
		def __init__(self, localSlotIdx, labelText, onSelectEmpty, onSelectItem, onUnselectItem, onLongPressSlot=None):
			ui.Window.__init__(self, "UI_BOTTOM")
			self.SetWindowName("MobileHUDFixed")
			self.customKey = "slot_%d" % localSlotIdx
			self.localSlotIdx = localSlotIdx
			self.baseSize = 76
			self.curSize = 76
			self.curScale = 1.0
			self.indivScale = 1.0
			self.curAlpha = 0.90
			self.SetSize(76, 76)

			self.onSelectEmpty = onSelectEmpty
			self.onSelectItem = onSelectItem
			self.onUnselectItem = onUnselectItem
			self.onLongPressSlot = onLongPressSlot

			self.editMode = False
			self.isSelectedInEdit = False
			self.isDraggingInEdit = False
			self.dragOffsetX = 0
			self.dragOffsetY = 0
			self.onEditSelectCallback = None
			self.onEditMoveCallback = None

			self.holdStartTime = 0.0
			self.longPressTriggered = False

			self.bgRing = ui.ExpandedImageBox()
			self.bgRing.SetParent(self)
			self.bgRing.AddFlag("not_pick")
			try:
				self.bgRing.LoadImage("mark/m_slot_norm_v3.tga")
			except:
				try:
					self.bgRing.LoadImage("mark/m_slot_norm_v2.tga")
				except:
					pass
			self.natRingW = max(1, self.bgRing.GetWidth())
			self.natRingH = max(1, self.bgRing.GetHeight())
			self.bgRing.SetPosition(0, 0)
			self.bgRing.Show()

			from _weakref import proxy
			nodeProxy = proxy(self)

			# Pre-slot render hook: scales the 32x32 skill/item icon up by 1.44x (46x46) so it fills the entire circular sphere!
			class _PreSlotScaleHook(ui.Window):
				def __init__(self, parent):
					ui.Window.__init__(self)
					self.SetParent(parent)
					self.AddFlag("not_pick")
					self.SetSize(1, 1)
					self.Show()
				def OnRender(self):
					if mobileInput and nodeProxy:
						gx, gy = nodeProxy.GetGlobalPosition()
						sz = nodeProxy.curSize
						# Scale 32x32 icon around the exact center of the sphere node to (sz * 0.64)
						iconSc = max(1.0, (float(sz) * 0.64) / 32.0)
						mobileInput.BeginWindowScale(int(gx + sz / 2), int(gy + sz / 2), iconSc)

			class _PostSlotScaleHook(ui.Window):
				def __init__(self, parent):
					ui.Window.__init__(self)
					self.SetParent(parent)
					self.AddFlag("not_pick")
					self.SetSize(1, 1)
					self.Show()
				def OnRender(self):
					if mobileInput:
						mobileInput.EndWindowScale()

			self._preSlotScale = _PreSlotScaleHook(self)

			self.slotWnd = ui.SlotWindow()
			self.slotWnd.SetParent(self)
			self.slotWnd.SetSize(32, 32)
			self.slotWnd.SetPosition(20, 20)
			self.slotWnd.SetSlotStyle(wndMgr.SLOT_STYLE_NONE)
			self.slotWnd.AppendSlot(localSlotIdx, 0, 0, 32, 32)
			self.slotWnd.SetSelectEmptySlotEvent(ui.__mem_func__(self.__OnSlotEmptyClick))
			self.slotWnd.SetSelectItemSlotEvent(ui.__mem_func__(self.__OnSlotItemClick))
			self.slotWnd.SetUnselectItemSlotEvent(ui.__mem_func__(self.__OnSlotItemUnselect))
			self.slotWnd.OnMouseLeftButtonUp = ui.__mem_func__(self.__OnSlotWndMouseUp)
			self.slotWnd.Show()

			self._postSlotScale = _PostSlotScaleHook(self)

			# 3D Glass Sphere Dome + Thin Champagne-Bronze Bezel ON TOP of slotWnd
			self.fgBezel = ui.ExpandedImageBox()
			self.fgBezel.SetParent(self)
			self.fgBezel.AddFlag("not_pick")
			self.hasBezelTex = False
			if os.path.exists("mark/m_slot_bezel_v6.tga"):
				try:
					self.fgBezel.LoadImage("mark/m_slot_bezel_v6.tga")
					self.hasBezelTex = True
				except:
					self.hasBezelTex = False
			self.natBezelW = max(1, self.fgBezel.GetWidth())
			self.natBezelH = max(1, self.fgBezel.GetHeight())
			self.fgBezel.SetPosition(0, 0)
			if self.hasBezelTex:
				self.fgBezel.Show()
			else:
				self.fgBezel.Hide()

			# Royale2 Top-Crest Skill Grade Badge (M1..M10, G1..G10, P)
			self.gradeLabel = ui.TextLine()
			self.gradeLabel.SetParent(self)
			self.gradeLabel.AddFlag("not_pick")
			self.gradeLabel.SetPosition(36, 0)
			self.gradeLabel.SetHorizontalAlignCenter()
			self.gradeLabel.SetOutline()
			self.gradeLabel.SetPackedFontColor(0xFFFFE082)
			self.gradeLabel.SetText("")
			self.gradeLabel.Hide()

			self.keyLabel = ui.TextLine()
			self.keyLabel.SetParent(self)
			self.keyLabel.AddFlag("not_pick")
			self.keyLabel.SetPosition(36, 52)
			self.keyLabel.SetHorizontalAlignCenter()
			self.keyLabel.SetOutline()
			self.keyLabel.SetPackedFontColor(0xFFD6CFCE)
			self.keyLabel.SetText(labelText)
			self.keyLabel.Hide()

		def __del__(self):
			ui.Window.__del__(self)

		def __OnSlotWndMouseUp(self):
			if self.editMode:
				return self.OnMouseLeftButtonUp()
			return ui.SlotWindow.OnMouseLeftButtonUp(self.slotWnd)

		def __OnSlotEmptyClick(self, slotIndex):
			if self.editMode:
				self.OnMouseLeftButtonDown()
				return
			if self.onSelectEmpty:
				self.onSelectEmpty(slotIndex)

		def __OnSlotItemClick(self, slotIndex):
			if self.editMode:
				self.OnMouseLeftButtonDown()
				return
			self.holdStartTime = app.GetTime()
			self.longPressTriggered = False
			if self.onSelectItem:
				self.onSelectItem(slotIndex)

		def __OnSlotItemUnselect(self, slotIndex):
			if self.editMode:
				return
			self.holdStartTime = 0.0
			if self.onUnselectItem:
				self.onUnselectItem(slotIndex)

		def SetScaleAndAlpha(self, scale, alpha, indivScale=None):
			self.curScale = max(0.4, min(2.0, float(scale)))
			if indivScale is not None:
				self.indivScale = max(0.5, min(1.8, float(indivScale)))
			self.curAlpha = max(0.0, min(1.0, float(alpha)))
			totalScale = self.curScale * self.indivScale
			self.curSize = max(44, int(self.baseSize * totalScale + 0.5) & ~1)
			self.SetSize(self.curSize, self.curSize)
			w = max(1, getattr(self, "natRingW", 72))
			h = max(1, getattr(self, "natRingH", 72))
			self.bgRing.SetSize(w, h)
			self.bgRing.SetScale(float(self.curSize) / float(w), float(self.curSize) / float(h))
			_SetImageAlpha(self.bgRing, self.curAlpha)
			slotOffset = max(6, (self.curSize - 32) / 2)
			self.slotWnd.SetPosition(slotOffset, slotOffset)
			if getattr(self, "fgBezel", None) and getattr(self, "hasBezelTex", False):
				bw = max(1, getattr(self, "natBezelW", 144))
				bh = max(1, getattr(self, "natBezelH", 144))
				self.fgBezel.SetPosition(0, 0)
				self.fgBezel.SetSize(bw, bh)
				self.fgBezel.SetScale(float(self.curSize) / float(bw), float(self.curSize) / float(bh))
				_SetImageAlpha(self.fgBezel, min(1.0, self.curAlpha + 0.08))
			if getattr(self, "gradeLabel", None):
				self.gradeLabel.SetPosition(self.curSize / 2, 0)
			self.keyLabel.SetPosition(self.curSize / 2, self.curSize - 18)

		def OnMouseLeftButtonDown(self):
			if self.editMode:
				if self.onEditSelectCallback and not self.onEditSelectCallback(self):
					return True
				self.isDraggingInEdit = True
				mx, my = wndMgr.GetMousePosition()
				gx, gy = self.GetGlobalPosition()
				self.dragOffsetX = mx - gx
				self.dragOffsetY = my - gy
				return True
			self.holdStartTime = app.GetTime()
			self.longPressTriggered = False
			return True

		def OnMouseLeftButtonUp(self):
			if self.editMode:
				self.isDraggingInEdit = False
				if self.onEditMoveCallback:
					self.onEditMoveCallback(self)
				return True
			wasLongPress = self.longPressTriggered
			self.holdStartTime = 0.0
			self.longPressTriggered = False
			(Type, _) = player.GetLocalQuickSlot(self.localSlotIdx)
			if Type == player.SLOT_TYPE_NONE:
				if self.onSelectEmpty:
					self.onSelectEmpty(self.localSlotIdx)
			elif not wasLongPress and self.onUnselectItem:
				self.onUnselectItem(self.localSlotIdx)
			return True

		def CheckLongPress(self, isRectHeld):
			if self.editMode:
				self.holdStartTime = 0.0
				return
			if not isRectHeld:
				self.holdStartTime = 0.0
				self.longPressTriggered = False
				return
			(Type, Position) = player.GetLocalQuickSlot(self.localSlotIdx)
			if Type == player.SLOT_TYPE_NONE:
				self.holdStartTime = 0.0
				return
			if self.holdStartTime <= 0.0:
				self.holdStartTime = app.GetTime()
			elif not self.longPressTriggered and (app.GetTime() - self.holdStartTime) >= 2.00:
				self.longPressTriggered = True
				if self.onLongPressSlot:
					self.onLongPressSlot(self.localSlotIdx)

		def __IsPotionVnum(self, vnum):
			if vnum <= 0:
				return False
			if constInfo.IS_AUTO_POTION(vnum):
				return True
			if vnum in (70038, 70057, 76007, 71151, 72004, 72005, 72006):
				return True
			if (27001 <= vnum <= 27212) or (27863 <= vnum <= 27883) or (50801 <= vnum <= 50826) or (71027 <= vnum <= 71030) or (71044 <= vnum <= 71045):
				return True
			try:
				if hasattr(item, "CanAddToQuickSlotItem") and item.CanAddToQuickSlotItem(vnum):
					return True
				item.SelectItem(vnum)
				itType = item.GetItemType()
				itSub = item.GetItemSubType()
				if "⁄»«¡…" in item.GetItemName():
					return True
				if itType == getattr(item, "ITEM_TYPE_BLEND", -1):
					return True
				if itType == item.ITEM_TYPE_USE and itSub in (item.USE_POTION, item.USE_POTION_NODELAY, getattr(item, "USE_SPECIAL", -1)):
					return True
			except:
				pass
			return False

		def __CanAttachedGoToQuickSlot(self):
			if not mouseModule.mouseController.isAttached():
				return False
			attType = mouseModule.mouseController.GetAttachedType()
			if attType in (player.SLOT_TYPE_SKILL, player.SLOT_TYPE_EMOTION, player.SLOT_TYPE_QUICK_SLOT):
				return True
			if attType == player.SLOT_TYPE_INVENTORY:
				vnum = mouseModule.mouseController.GetAttachedItemIndex()
				return self.__IsPotionVnum(vnum)
			return False

		def OnRender(self):
			if self.editMode:
				if not self.keyLabel.IsShow():
					self.keyLabel.Show()
				gx, gy = self.GetGlobalPosition()
				grp.SetColor(0xFFFFD700 if self.isSelectedInEdit else 0x8800E5FF)
				grp.RenderBox(gx, gy, self.curSize, self.curSize)
				if self.isSelectedInEdit:
					grp.RenderBox(gx + 1, gy + 1, self.curSize - 2, self.curSize - 2)
			else:
				if self.keyLabel.IsShow():
					self.keyLabel.Hide()
			if not self.editMode and self.__CanAttachedGoToQuickSlot():
				# Force 100% visibility + pulsing golden highlight ring ONLY when the attached object is eligible for QuickSlots!
				_SetImageAlpha(self.bgRing, 1.0)
				gx, gy = self.GetGlobalPosition()
				pulse = 0.55 + 0.45 * math.sin(app.GetTime() * 8.0)
				grp.SetColor(grp.GenerateColor(1.0, 0.84, 0.20, pulse))
				grp.RenderBox(gx + 2, gy + 2, self.curSize - 4, self.curSize - 4)
				grp.RenderBox(gx + 3, gy + 3, self.curSize - 6, self.curSize - 6)
			else:
				_SetImageAlpha(self.bgRing, self.curAlpha)
				(slotType, _) = player.GetLocalQuickSlot(self.localSlotIdx)
				if slotType == player.SLOT_TYPE_NONE:
					gx, gy = self.GetGlobalPosition()
					cx = gx + self.curSize / 2
					cy = gy + self.curSize / 2 - 2
					grp.SetColor(grp.GenerateColor(0.85, 0.78, 0.65, self.curAlpha * 0.75))
					grp.RenderBar(cx - 5, cy, 11, 2)
					grp.RenderBar(cx, cy - 5, 2, 11)
				elif self.holdStartTime > 0.0 and not self.longPressTriggered:
					elapsed = app.GetTime() - self.holdStartTime
					if elapsed > 0.35:
						pct = min(1.0, (elapsed - 0.35) / 1.65)
						gx, gy = self.GetGlobalPosition()
						barW = int(self.curSize * pct)
						grp.SetColor(0xDDFFD700)
						grp.RenderBar(gx, gy - 5, barW, 4)


	MOBILE_FACE_IMAGE_DICT = {
		0 : "icon/face/warrior_m.tga",
		1 : "icon/face/assassin_w.tga",
		2 : "icon/face/sura_m.tga",
		3 : "icon/face/shaman_w.tga",
		4 : "icon/face/warrior_w.tga",
		5 : "icon/face/assassin_m.tga",
		6 : "icon/face/sura_w.tga",
		7 : "icon/face/shaman_m.tga",
		8 : "icon/face/wolfman_m.tga",
	}

	class MobileStatusHUD(ui.Window):
		"""Sculpted RPG Portrait + 8-Frame Animated 3D Glossy HP/SP/Energy Gauge Stack + Bottom-Left 4 EXP Spheres."""
		BASE_BAR_WIDTH = 171

		def __init__(self, taskBar):
			ui.Window.__init__(self, "UI_BOTTOM")
			self.SetWindowName("MobileHUDFixed")
			self.AddFlag("ltr")
			self.taskBar = taskBar
			self.lastRace = -1
			self.hudScale = 1.0
			self.hudAlpha = 0.95
			self.barMaxWidth = self.BASE_BAR_WIDTH
			self.curHpRatio = 1.0
			self.dispHpRatio = 1.0
			self.curHpRecRatio = 0.0
			self.curSpRatio = 1.0
			self.dispSpRatio = 1.0
			self.curSpRecRatio = 0.0
			self.curEnRatio = 0.0
			self.dispEnRatio = 0.0
			self.animFrameIdx = 0
			self.lastAnimTime = 0.0
			self.lastInterpTime = 0.0
			self.faceNatW = 48
			self.faceNatH = 48
			self.SetPosition(10, 6)
			self.SetSize(242, 68)
			self.__BuildHUD()
			self.__BuildBottomLeftExpSpheres()
			self.__BuildFloatingPickupFeed()
			self.Show()

		def __del__(self):
			ui.Window.__del__(self)

		def __SafeLoadImage(self, imgBox, path):
			try:
				imgBox.LoadImage(path)
				return True
			except:
				return False

		def __BuildHUD(self):
			self.plateImg = ui.ExpandedImageBox()
			self.plateImg.SetParent(self)
			self.plateImg.AddFlag("ltr")
			self.plateImg.SetPosition(36, 16)
			if not self.__SafeLoadImage(self.plateImg, "mark/m_hud_plate_v4.tga"):
				self.__SafeLoadImage(self.plateImg, "mark/m_hud_plate_v3.tga")
			self.plateImg.OnMouseLeftButtonDown = ui.__mem_func__(self.__OnClickBars)
			self.plateImg.Show()

			self.hpRecBar = ui.Bar()
			self.hpRecBar.SetParent(self)
			self.hpRecBar.AddFlag("ltr")
			self.hpRecBar.AddFlag("not_pick")
			self.hpRecBar.SetPosition(58, 20)
			self.hpRecBar.SetSize(0, 13)
			self.hpRecBar.SetColor(0x88FF8A80)
			self.hpRecBar.Hide()

			# Dedicated container for animated bar frames so AddFlag("float") + SetTop() reorders frame 0 above frame 7 at loop end without covering portraitRing!
			self.barsLayer = ui.Window()
			self.barsLayer.SetParent(self)
			self.barsLayer.AddFlag("ltr")
			self.barsLayer.AddFlag("not_pick")
			self.barsLayer.SetPosition(0, 0)
			self.barsLayer.SetSize(360, 110)
			self.barsLayer.Show()

			self.hpWaveFrames = []
			self.spWaveFrames = []
			self.enWaveFrames = []
			for fIdx in xrange(8):
				hpImg = ui.ExpandedImageBox()
				hpImg.SetParent(self.barsLayer)
				hpImg.AddFlag("ltr")
				hpImg.AddFlag("not_pick")
				hpImg.AddFlag("float")
				hpImg.SetPosition(58, 20)
				if not self.__SafeLoadImage(hpImg, "mark/m_hud_hp_v4_%d.tga" % fIdx):
					self.__SafeLoadImage(hpImg, "mark/m_hud_hp_fill_v2.tga")
				if fIdx == 0:
					hpImg.Show()
				else:
					hpImg.Hide()
				self.hpWaveFrames.append(hpImg)

				spImg = ui.ExpandedImageBox()
				spImg.SetParent(self.barsLayer)
				spImg.AddFlag("ltr")
				spImg.AddFlag("not_pick")
				spImg.AddFlag("float")
				spImg.SetPosition(58, 35)
				if not self.__SafeLoadImage(spImg, "mark/m_hud_sp_v4_%d.tga" % fIdx):
					self.__SafeLoadImage(spImg, "mark/m_hud_sp_fill_v2.tga")
				if fIdx == 0:
					spImg.Show()
				else:
					spImg.Hide()
				self.spWaveFrames.append(spImg)

				enImg = ui.ExpandedImageBox()
				enImg.SetParent(self.barsLayer)
				enImg.AddFlag("ltr")
				enImg.AddFlag("not_pick")
				enImg.AddFlag("float")
				enImg.SetPosition(58, 48)
				if not self.__SafeLoadImage(enImg, "mark/m_hud_en_v4_%d.tga" % fIdx):
					self.__SafeLoadImage(enImg, "mark/m_hud_en_fill_v2.tga")
				if fIdx == 0:
					enImg.Show()
				else:
					enImg.Hide()
				self.enWaveFrames.append(enImg)

			self.hpFill = self.hpWaveFrames[0]

			self.spRecBar = ui.Bar()
			self.spRecBar.SetParent(self)
			self.spRecBar.AddFlag("ltr")
			self.spRecBar.AddFlag("not_pick")
			self.spRecBar.SetPosition(58, 35)
			self.spRecBar.SetSize(0, 11)
			self.spRecBar.SetColor(0x8880D8FF)
			self.spRecBar.Hide()

			self.spFill = self.spWaveFrames[0]
			self.energyFill = self.enWaveFrames[0]

			self.hpTagText = None
			self.spTagText = None
			self.stTagText = None
			self.hpPctText = ui.TextLine()
			self.hpPctText.SetParent(self)
			self.hpPctText.AddFlag("not_pick")
			self.hpPctText.Hide()

			self.portraitBg = ui.ExpandedImageBox()
			self.portraitBg.SetParent(self)
			self.portraitBg.AddFlag("ltr")
			self.portraitBg.SetPosition(0, 0)
			self.__SafeLoadImage(self.portraitBg, "mark/m_portrait_bg.tga")
			self.portraitBg.OnMouseLeftButtonUp = ui.__mem_func__(self.__OnClickPortrait)
			self.portraitBg.Show()

			self.faceImg = ui.ExpandedImageBox()
			self.faceImg.SetParent(self)
			self.faceImg.AddFlag("ltr")
			self.faceImg.AddFlag("not_pick")
			self.faceImg.SetPosition(8, 8)
			self.faceImg.Hide()

			self.portraitRing = ui.ExpandedImageBox()
			self.portraitRing.SetParent(self)
			self.portraitRing.AddFlag("ltr")
			self.portraitRing.AddFlag("not_pick")
			self.portraitRing.SetPosition(0, 0)
			self.__SafeLoadImage(self.portraitRing, "mark/m_portrait_ring.tga")
			self.portraitRing.Show()

			self.lvlBg = ui.Bar()
			self.lvlBg.SetParent(self)
			self.lvlBg.AddFlag("ltr")
			self.lvlBg.AddFlag("not_pick")
			self.lvlBg.SetPosition(18, 48)
			self.lvlBg.SetSize(28, 14)
			self.lvlBg.SetColor(0xE60B0F17)
			self.lvlBg.Show()

			self.lvlBorder = ui.Bar()
			self.lvlBorder.SetParent(self)
			self.lvlBorder.AddFlag("ltr")
			self.lvlBorder.AddFlag("not_pick")
			self.lvlBorder.SetPosition(18, 48)
			self.lvlBorder.SetSize(28, 1)
			self.lvlBorder.SetColor(0xFF948E84)
			self.lvlBorder.Show()

			self.lvlText = ui.TextLine()
			self.lvlText.SetParent(self.lvlBg)
			self.lvlText.AddFlag("ltr")
			self.lvlText.AddFlag("not_pick")
			self.lvlText.SetPosition(14, 0)
			self.lvlText.SetHorizontalAlignCenter()
			self.lvlText.SetOutline()
			self.lvlText.SetPackedFontColor(0xFFE8E2D8)
			self.lvlText.SetText("1")
			self.lvlText.Show()

			self.nameText = ui.TextLine()
			self.nameText.SetParent(self)
			self.nameText.AddFlag("ltr")
			self.nameText.AddFlag("not_pick")
			self.nameText.SetPosition(58 + self.barMaxWidth / 2, 0)
			self.nameText.SetHorizontalAlignCenter()
			self.nameText.SetOutline()
			self.nameText.SetPackedFontColor(0xFFE8E2D8)
			self.nameText.SetText("")
			self.nameText.Show()

			self.testingBadge = None

			self.energyToolTip = self.taskBar.TextToolTip()
			self.energyToolTip.Hide()
			self.energyShowUntil = 0.0
			self.curHPTextStr = ""
			self.curSPTextStr = ""
			self.curEnergyTextStr = ""

		def __BuildBottomLeftExpSpheres(self):
			from _weakref import proxy
			hudProxy = proxy(self)

			class _BottomLeftExpAndCurrencyBar(ui.Window):
				def __init__(self):
					ui.Window.__init__(self, "UI_BOTTOM")
					self.SetWindowName("MobileHUDFixed")
					self.AddFlag("ltr")
				def OnMouseLeftButtonDown(self):
					if hudProxy:
						return hudProxy._OnTapBottomLeftBar()
					return True
				def OnMouseOverIn(self):
					if hudProxy:
						hudProxy._MobileStatusHUD__OnClickExpSpheres()
				def OnMouseOverOut(self):
					if hudProxy:
						hudProxy._MobileStatusHUD__OnOutExpSpheres()
				def OnRender(self):
					if hudProxy:
						hudProxy._RenderBottomLeftCurrencyPill()

			self.expBox = _BottomLeftExpAndCurrencyBar()
			self.expBox.SetSize(440, 30)
			self.expBox.SetPosition(48, wndMgr.GetScreenHeight() - 36)
			self.expBox.Show()

			self.expEmptySpheres = []
			self.expFullSpheres = []
			for i in xrange(4):
				ox = i * 30
				bgOrb = ui.ExpandedImageBox()
				bgOrb.SetParent(self.expBox)
				bgOrb.AddFlag("ltr")
				bgOrb.AddFlag("not_pick")
				bgOrb.SetPosition(ox, 1)
				self.__SafeLoadImage(bgOrb, "mark/m_exp_orb_empty_v3.tga")
				bgOrb.Show()
				self.expEmptySpheres.append(bgOrb)

				fgOrb = ui.ExpandedImageBox()
				fgOrb.SetParent(self.expBox)
				fgOrb.AddFlag("ltr")
				fgOrb.AddFlag("not_pick")
				fgOrb.SetPosition(ox, 1)
				self.__SafeLoadImage(fgOrb, "mark/m_exp_orb_full_v3.tga")
				fgOrb.Hide()
				self.expFullSpheres.append(fgOrb)

			# EXP Percentage Text hidden per user preference
			self.expInlinePctText = ui.TextLine()
			self.expInlinePctText.SetParent(self.expBox)
			self.expInlinePctText.AddFlag("ltr")
			self.expInlinePctText.AddFlag("not_pick")
			self.expInlinePctText.Hide()
			self._spiritStarSourceWnd = None

			# Native Currency Icons & Labels inside the Pill Bar beside EXP%
			self.currGemIcon = ui.ExpandedImageBox()
			self.currGemIcon.SetParent(self.expBox)
			self.currGemIcon.AddFlag("ltr")
			self.currGemIcon.AddFlag("not_pick")
			if not self.__SafeLoadImage(self.currGemIcon, "d:/ymir work/ui/gemshop/gemshop_gemicon.sub"):
				self.__SafeLoadImage(self.currGemIcon, "mark/m_exp_orb_conq_v3.tga")
			self.currGemIcon.Show()

			self.currGemText = ui.TextLine()
			self.currGemText.SetParent(self.expBox)
			self.currGemText.AddFlag("ltr")
			self.currGemText.AddFlag("not_pick")
			self.currGemText.SetHorizontalAlignCenter()
			self.currGemText.SetVerticalAlignCenter()
			self.currGemText.SetOutline()
			self.currGemText.SetPackedFontColor(0xFF80D8FF)
			self.currGemText.SetText("0")
			self.currGemText.Show()

			self.currWonIcon = ui.ExpandedImageBox()
			self.currWonIcon.SetParent(self.expBox)
			self.currWonIcon.AddFlag("ltr")
			self.currWonIcon.AddFlag("not_pick")
			if not self.__SafeLoadImage(self.currWonIcon, "d:/ymir work/ui/game/windows/cheque_icon.sub"):
				self.__SafeLoadImage(self.currWonIcon, "mark/m_exp_orb_conq_v3.tga")
			self.currWonIcon.Show()

			self.currWonText = ui.TextLine()
			self.currWonText.SetParent(self.expBox)
			self.currWonText.AddFlag("ltr")
			self.currWonText.AddFlag("not_pick")
			self.currWonText.SetHorizontalAlignCenter()
			self.currWonText.SetVerticalAlignCenter()
			self.currWonText.SetOutline()
			self.currWonText.SetPackedFontColor(0xFFE6DFD3)
			self.currWonText.SetText("0")
			self.currWonText.Show()

			self.currYangIcon = ui.ExpandedImageBox()
			self.currYangIcon.SetParent(self.expBox)
			self.currYangIcon.AddFlag("ltr")
			self.currYangIcon.AddFlag("not_pick")
			if not self.__SafeLoadImage(self.currYangIcon, "d:/ymir work/ui/game/windows/money_icon.sub"):
				if not self.__SafeLoadImage(self.currYangIcon, "icon/item/money.tga"):
					self.__SafeLoadImage(self.currYangIcon, "mark/m_exp_orb_full_v3.tga")
			self.currYangIcon.Show()

			self.currYangText = ui.TextLine()
			self.currYangText.SetParent(self.expBox)
			self.currYangText.AddFlag("ltr")
			self.currYangText.AddFlag("not_pick")
			self.currYangText.SetHorizontalAlignCenter()
			self.currYangText.SetVerticalAlignCenter()
			self.currYangText.SetOutline()
			self.currYangText.SetPackedFontColor(0xFFF2DFAC)
			self.currYangText.SetText("0")
			self.currYangText.Show()

			self.expToolTip = self.taskBar.TextToolTip()
			self.expToolTip.Hide()
			self.expShowUntil = 0.0
			self.isConqExpLoaded = False

		def __SetExpBoxChildTextPos(self, textLine, localX, localY):
			if not textLine or not getattr(self, "expBox", None):
				return
			bx, _ = self.expBox.GetGlobalPosition()
			tx = int(localX)
			textLine.SetPosition(tx, int(localY))
			gx, _ = textLine.GetGlobalPosition()
			if abs((gx - bx) - tx) > 2:
				textLine.SetPosition(int(2 * tx - (gx - bx)), int(localY))

		def __RelocateTopRightSpiritStarToBottomLeft(self, targetGlobalX, targetGlobalY):
			"""Finds the Spirit Star («·‰Ã„ —ÊÕÌ) widget in the top-right corner of the minimap and moves it inline with the bottom-left currencies."""
			sw = wndMgr.GetScreenWidth()
			w = getattr(self, "_spiritStarSourceWnd", None)
			if not w:
				gInst = constInfo.GetGameInstance() if hasattr(constInfo, "GetGameInstance") else None
				itf = constInfo.GetInterfaceInstance() if hasattr(constInfo, "GetInterfaceInstance") else None
				mm = getattr(itf, "wndMiniMap", None) if itf else None
				containers = [gInst, itf, mm]
				for c in containers:
					if not c or not hasattr(c, "__dict__"):
						continue
					for k, obj in c.__dict__.items():
						if not isinstance(obj, ui.Window) or not obj.IsShow():
							continue
						if obj is mm or obj is getattr(mm, "OpenWindow", None) or obj is getattr(itf, "wndMiniGame", None):
							continue
						if getattr(obj, "GetWindowName", lambda: "")() in ("MobileHUDFixed", "TaskBar", "MiniMap"):
							continue
						gx, gy = obj.GetGlobalPosition()
						gw, gh = obj.GetWidth(), obj.GetHeight()
						if gx >= sw - 115 and gy <= 52 and 10 <= gw <= 110 and 10 <= gh <= 65:
							self._spiritStarSourceWnd = obj
							w = obj
							break
					if w:
						break
			if w and w.IsShow():
				gx, gy = w.GetGlobalPosition()
				if abs(gx - targetGlobalX) > 2 or abs(gy - targetGlobalY) > 2:
					_SetWidgetGlobalPos(w, targetGlobalX, targetGlobalY)

		def _OnTapBottomLeftBar(self):
			mx, my = wndMgr.GetMousePosition()
			bx, by = self.expBox.GetGlobalPosition()
			relX = mx - bx
			orbEnd = int(122 * self.hudScale)
			if relX <= orbEnd + 6:
				return self.__OnClickExpSpheres()
			inven = getattr(constInfo, "wndInventory", None)
			itf = constInfo.GetInterfaceInstance() if hasattr(constInfo, "GetInterfaceInstance") else None
			pillX = orbEnd + 10
			if (pillX + 54) <= relX <= (pillX + 114):
				if app.ENABLE_WON_EXCHANGE_WINDOW and itf and hasattr(itf, "ToggleWonExchangeWindow"):
					itf.ToggleWonExchangeWindow()
				elif inven and hasattr(inven, "OpenPickMoneyDialog"):
					inven.OpenPickMoneyDialog(1)
			elif relX > (pillX + 114):
				if inven and hasattr(inven, "OpenPickMoneyDialog"):
					inven.OpenPickMoneyDialog(0)
			return True

		def _RenderBottomLeftCurrencyPill(self):
			if not getattr(self, "expBox", None):
				return
			bx, by = self.expBox.GetGlobalPosition()
			bh = self.expBox.GetHeight()
			orbEnd = int(122 * self.hudScale)
			cy = bh / 2

			if getattr(self, "expInlinePctText", None) and self.expInlinePctText.IsShow():
				self.expInlinePctText.Hide()

			# Update live Gem (Gaya), Won (Cheque), and Yang values (100% Transparent Background!)
			yang = player.GetElk()
			yangStr = localeInfo.NumberToString(yang) if hasattr(localeInfo, "NumberToString") else (localeInfo.NumberToMoneyString(yang).split(" ")[0] if hasattr(localeInfo, "NumberToMoneyString") else str(yang))
			won = player.GetCheque() if (app.ENABLE_CHEQUE_SYSTEM and hasattr(player, "GetCheque")) else 0
			gem = player.GetGem() if (app.ENABLE_GEM_SYSTEM and hasattr(player, "GetGem")) else 0

			self.currGemText.SetText(str(gem))
			self.currWonText.SetText(str(won))
			self.currYangText.SetText(str(yangStr))

			yangW, _ = self.currYangText.GetTextSize()
			pillX = orbEnd + 10
			pillH = 22
			pillY = max(2, (bh - pillH) / 2)
			iconY = pillY + 3

			# Gaya / Gem slot
			self.currGemIcon.SetPosition(pillX + 4, iconY)
			self.__SetExpBoxChildTextPos(self.currGemText, pillX + 32, cy)
			# Won / Cheque slot
			self.currWonIcon.SetPosition(pillX + 54, iconY)
			self.__SetExpBoxChildTextPos(self.currWonText, pillX + 84, cy)
			# Yang slot
			self.currYangIcon.SetPosition(pillX + 110, iconY)
			self.__SetExpBoxChildTextPos(self.currYangText, pillX + 132 + yangW / 2, cy)

			# Relocate Spirit Star («·‰Ã„ —ÊÕÌ) from top-right corner of minimap to right beside Yang!
			starGlobalX = bx + pillX + 146 + yangW
			starGlobalY = by + max(0, (bh - 28) / 2)
			self.__RelocateTopRightSpiritStarToBottomLeft(starGlobalX, starGlobalY)

		def __BuildFloatingPickupFeed(self):
			class _MobilePickupRewardFeed(ui.Window):
				MAX_ROWS = 4
				ROW_H = 32
				DURATION = 2.6

				def __init__(self):
					ui.Window.__init__(self, "TOP_MOST")
					self.SetWindowName("MobileHUDFixed")
					self.AddFlag("ltr")
					self.AddFlag("not_pick")
					self.SetSize(280, self.MAX_ROWS * self.ROW_H + 16)
					self.entries = []
					self.rowIcons = []
					self.rowTexts = []

					for _ in xrange(self.MAX_ROWS):
						ic = ui.ExpandedImageBox()
						ic.SetParent(self)
						ic.AddFlag("ltr")
						ic.AddFlag("not_pick")
						ic.Hide()
						self.rowIcons.append(ic)

						tl = ui.TextLine()
						tl.SetParent(self)
						tl.AddFlag("ltr")
						tl.AddFlag("not_pick")
						tl.SetHorizontalAlignCenter()
						tl.SetVerticalAlignCenter()
						tl.SetOutline()
						tl.Hide()
						self.rowTexts.append(tl)

					self.UpdateScreenPos()
					self.Show()

				def __del__(self):
					ui.Window.__del__(self)

				def UpdateScreenPos(self):
					sw = wndMgr.GetScreenWidth()
					sh = wndMgr.GetScreenHeight()
					self.SetPosition(int(sw * 0.54), int(sh * 0.51))

				def __LoadEntryIcon(self, ic, kind, iconPath):
					tag = "%s:%s" % (kind, iconPath)
					if getattr(ic, "_loadedTag", "") == tag:
						return
					ic._loadedTag = tag
					ic.SetScale(1.0, 1.0)
					loaded = False
					if kind == "EXP":
						# Native EXP affect icon from uiaffectshower.py
						for p in ("d:/ymir work/ui/skill/common/affect/exp_bonus.sub", "d:/ymir work/ui/skill/common/affect/EXP_Bonus_p_on.sub", "mark/m_exp_orb_conq_v3.tga"):
							try:
								ic.LoadImage(p)
								loaded = True
								break
							except:
								pass
					elif kind == "YANG":
						# Native Yang icon
						for p in ("icon/item/money.tga", "d:/ymir work/ui/game/windows/money_icon.sub", "d:/ymir work/ui/skill/common/affect/gold_bonus.sub"):
							try:
								ic.LoadImage(p)
								loaded = True
								break
							except:
								pass
					else:
						if iconPath:
							try:
								ic.LoadImage(iconPath)
								loaded = True
							except:
								pass
					if loaded:
						iw = max(1, ic.GetWidth())
						ih = max(1, ic.GetHeight())
						targetPx = 22.0 if kind in ("EXP", "YANG") else 24.0
						sc = min(targetPx / float(iw), targetPx / float(ih))
						ic._baseScale = sc
						ic.SetScale(sc, sc)

				def PushReward(self, kind, key, amount, name="", iconPath=""):
					if amount <= 0:
						return
					now = app.GetTime()
					for ent in self.entries:
						if ent["kind"] == kind and ent["key"] == key and (now - ent["spawnTime"]) < 1.25:
							ent["val"] += amount
							ent["time"] = now
							ent["popTime"] = now
							return

					if len(self.entries) >= self.MAX_ROWS:
						self.entries.pop(0)
					newIdx = len(self.entries)
					targetY = float(newIdx * self.ROW_H)
					self.entries.append({
						"kind": kind,
						"key": key,
						"val": amount,
						"name": name,
						"iconPath": iconPath,
						"time": now,
						"spawnTime": now,
						"popTime": now,
						"curY": targetY + 18.0,
					})

				def OnUpdateFeed(self):
					if not self.entries:
						return
					now = app.GetTime()
					keep = [ent for ent in self.entries if (now - ent["time"]) < self.DURATION]
					if len(keep) != len(self.entries):
						self.entries = keep
						for i in xrange(len(self.entries), self.MAX_ROWS):
							self.rowIcons[i].Hide()
							self.rowTexts[i].Hide()
					if not self.entries:
						return

					gx, gy = self.GetGlobalPosition()
					for i in xrange(self.MAX_ROWS):
						ic = self.rowIcons[i]
						tl = self.rowTexts[i]
						if i >= len(self.entries):
							ic.Hide()
							tl.Hide()
							continue

						ent = self.entries[i]
						age = now - ent["time"]
						spawnAge = now - ent["spawnTime"]
						popAge = now - ent["popTime"]

						# Smooth 60-FPS vertical row gliding & upward fade-out drift
						targetY = float(i * self.ROW_H)
						if age > (self.DURATION - 0.50):
							driftT = (age - (self.DURATION - 0.50)) / 0.50
							targetY -= driftT * 10.0
						ent["curY"] += (targetY - ent["curY"]) * 0.24
						ry = int(ent["curY"] + 0.5)

						# Fade-in (0.14s) and Fade-out (last 0.50s)
						if spawnAge < 0.14:
							alpha = max(0.1, spawnAge / 0.14)
						elif age > (self.DURATION - 0.50):
							alpha = max(0.0, (self.DURATION - age) / 0.50)
						else:
							alpha = 1.0

						if ent["kind"] == "ITEM":
							lbl = ("%s x%d" % (ent["name"], ent["val"])) if ent["val"] > 1 else ent["name"]
							r, g, b = 1.0, 1.0, 1.0
						elif ent["kind"] == "EXP":
							lbl = "%d EXP" % ent["val"]
							r, g, b = 0.85, 0.94, 1.0
						else:
							lbl = localeInfo.NumberToString(ent["val"]) if hasattr(localeInfo, "NumberToString") else (localeInfo.NumberToMoneyString(ent["val"]).split(" ")[0] if hasattr(localeInfo, "NumberToMoneyString") else str(ent["val"]))
							r, g, b = 0.96, 0.82, 0.35

						tl.SetPackedFontColor(grp.GenerateColor(r, g, b, alpha))
						tl.SetText(lbl)
						tw, _ = tl.GetTextSize()
						targetX = 34 + tw / 2
						tl.SetPosition(targetX, ry + 14)
						actualLocalX = tl.GetGlobalPosition()[0] - gx
						if abs(actualLocalX - targetX) > 2:
							tl.SetPosition(int(2 * targetX - actualLocalX), ry + 14)
						tl.Show()

						self.__LoadEntryIcon(ic, ent["kind"], ent["iconPath"])
						baseSc = getattr(ic, "_baseScale", 0.75)
						popBoost = (1.0 + 0.16 * (1.0 - popAge / 0.16)) if popAge < 0.16 else 1.0
						sc = baseSc * popBoost
						ic.SetScale(sc, sc)
						_SetImageAlpha(ic, alpha)
						iw = max(1, ic.GetWidth())
						ih = max(1, ic.GetHeight())
						ic.SetPosition(int(14 - (iw * sc) / 2), int(ry + 14 - (ih * sc) / 2))
						ic.Show()

			self.pickupFeed = _MobilePickupRewardFeed()
			self._feedInitTime = app.GetTime()
			self._lastFeedMoney = -1
			self._lastFeedExp = -1
			self._lastFeedLv = -1
			self._lastFeedItems = None

		def __PollFloatingPickupRewards(self):
			feed = getattr(self, "pickupFeed", None)
			if not feed:
				return
			feed.OnUpdateFeed()
			now = app.GetTime()
			isWarm = (now - getattr(self, "_feedInitTime", 0.0)) > 2.0

			# 1. Poll Yang Gain
			curMoney = player.GetElk()
			if self._lastFeedMoney >= 0 and isWarm and curMoney > self._lastFeedMoney:
				feed.PushReward("YANG", "YANG", curMoney - self._lastFeedMoney, "", "")
			self._lastFeedMoney = curMoney

			# 2. Poll EXP Gain
			curLv = player.GetStatus(player.CONQUEROR_LEVEL) if (app.ENABLE_CONQUEROR_LEVEL and player.GetStatus(player.CONQUEROR_LEVEL) >= 1) else player.GetStatus(player.LEVEL)
			curExp = unsigned32(player.GetStatus(player.CONQUEROR_EXP if (app.ENABLE_CONQUEROR_LEVEL and player.GetStatus(player.CONQUEROR_LEVEL) >= 1) else player.EXP))
			if self._lastFeedLv == curLv and self._lastFeedExp >= 0 and isWarm and curExp > self._lastFeedExp:
				feed.PushReward("EXP", "EXP", curExp - self._lastFeedExp, "", "")
			self._lastFeedLv = curLv
			self._lastFeedExp = curExp

			# 3. Poll Item Pickups
			if now - getattr(self, "_lastItemPollTime", 0.0) < 0.25:
				return
			self._lastItemPollTime = now

			totals = {}
			totalInvenSlots = player.INVENTORY_PAGE_SIZE * player.INVENTORY_PAGE_COUNT
			for s in xrange(totalInvenSlots):
				v = player.GetItemIndex(s)
				if v > 0:
					totals[v] = totals.get(v, 0) + max(1, player.GetItemCount(s))
			for eqSlot in xrange(player.EQUIPMENT_SLOT_START, player.EQUIPMENT_SLOT_START + 30):
				v = player.GetItemIndex(eqSlot)
				if v > 0:
					totals[v] = totals.get(v, 0) + max(1, player.GetItemCount(eqSlot))
			if app.ENABLE_SPECIAL_STORAGE:
				specTotal = player.SPECIAL_PAGE_SIZE * 4
				for wType in (player.UPGRADE_INVENTORY, player.BOOK_INVENTORY, player.STONE_INVENTORY, player.CHEST_INVENTORY):
					for s in xrange(specTotal):
						v = player.GetItemIndex(wType, s)
						if v > 0:
							totals[v] = totals.get(v, 0) + max(1, player.GetItemCount(wType, s))

			if self._lastFeedItems is not None and isWarm:
				for vnum, newCnt in totals.items():
					oldCnt = self._lastFeedItems.get(vnum, 0)
					if newCnt > oldCnt:
						try:
							item.SelectItem(vnum)
							iName = item.GetItemName()
							iIcon = item.GetIconImageFileName()
						except:
							iName = ""
							iIcon = ""
						if iName:
							feed.PushReward("ITEM", vnum, newCnt - oldCnt, iName, iIcon)
			self._lastFeedItems = totals

		def __ApplyBarFillGeometry(self):
			s = self.hudScale
			barX = int(58 * s)
			hpY = int(20 * s)
			spY = int(35 * s)
			enY = int(48 * s)
			hpH = max(4, int(13 * s))
			spH = max(3, int(11 * s))
			hpW = 171
			spW = 171
			enW = 171

			hpR = self.dispHpRatio
			spR = self.dispSpRatio
			enR = self.dispEnRatio

			for hpWgt in (self.hpFill, getattr(self, "hpFillNext", None)):
				if hpWgt:
					hpWgt.SetPosition(barX, hpY)
					hpWgt.SetSize(hpW, 13)
					hpWgt.SetScale(max(0.001, hpR) * s, s)
					if hpR <= 0.002:
						hpWgt.Hide()
					else:
						hpWgt.Show()

			if self.curHpRecRatio > hpR + 0.005:
				self.hpRecBar.SetPosition(barX, hpY)
				self.hpRecBar.SetSize(int(hpW * s * self.curHpRecRatio), hpH)
				self.hpRecBar.Show()
			else:
				self.hpRecBar.Hide()

			for spWgt in (self.spFill, getattr(self, "spFillNext", None)):
				if spWgt:
					spWgt.SetPosition(barX, spY)
					spWgt.SetSize(spW, 11)
					spWgt.SetScale(max(0.001, spR) * s, s)
					if spR <= 0.002:
						spWgt.Hide()
					else:
						spWgt.Show()

			if self.curSpRecRatio > spR + 0.005:
				self.spRecBar.SetPosition(barX, spY)
				self.spRecBar.SetSize(int(spW * s * self.curSpRecRatio), spH)
				self.spRecBar.Show()
			else:
				self.spRecBar.Hide()

			for enWgt in (self.energyFill, getattr(self, "energyFillNext", None)):
				if enWgt:
					enWgt.SetPosition(barX, enY)
					enWgt.SetSize(enW, 8)
					enWgt.SetScale(max(0.001, enR) * s, s)
					if enR <= 0.002:
						enWgt.Hide()
					else:
						enWgt.Show()

			if getattr(self, "hpTagText", None):
				self.hpTagText.SetPosition(barX + int(4 * s), hpY - 1)
				self.hpPctText.SetText("%d%%" % int(round(self.curHpRatio * 100.0)))
				self.hpPctText.SetPosition(barX + int(hpW * s * 0.52), hpY - 1)
				self.spTagText.SetPosition(barX + int(4 * s), spY - 2)
				self.stTagText.SetPosition(barX + int(4 * s), enY - 4)

		def ApplyScaleAndAlpha(self, scale, alpha):
			self.hudScale = max(0.65, min(1.45, float(scale)))
			self.hudAlpha = max(0.0, min(1.0, float(alpha)))
			s = self.hudScale
			a = self.hudAlpha

			pSize = int(64 * s)
			fSize = int(48 * s)
			fOff = int(8 * s)

			self.portraitBg.SetSize(64, 64)
			self.portraitBg.SetScale(s, s)
			_SetImageAlpha(self.portraitBg, a)

			self.portraitRing.SetSize(64, 64)
			self.portraitRing.SetScale(s, s)
			_SetImageAlpha(self.portraitRing, a)

			self.faceImg.SetPosition(fOff, fOff)
			self.faceImg.SetSize(self.faceNatW, self.faceNatH)
			self.faceImg.SetScale(float(fSize) / float(max(1, self.faceNatW)), float(fSize) / float(max(1, self.faceNatH)))
			_SetImageAlpha(self.faceImg, a)

			self.lvlBg.SetPosition(int(18 * s), int(48 * s))
			self.lvlBorder.SetPosition(int(18 * s), int(48 * s))

			plateX = int(36 * s)
			plateY = int(16 * s)
			self.plateImg.SetPosition(plateX, plateY)
			self.plateImg.SetSize(196, 44)
			self.plateImg.SetScale(s, s)
			_SetImageAlpha(self.plateImg, a)
			for fIdx in xrange(len(getattr(self, "hpWaveFrames", []))):
				_SetImageAlpha(self.hpWaveFrames[fIdx], a)
				_SetImageAlpha(self.spWaveFrames[fIdx], a)
				_SetImageAlpha(self.enWaveFrames[fIdx], a)

			self.barMaxWidth = int(self.BASE_BAR_WIDTH * s)
			self.nameText.SetPosition(int(58 * s) + self.barMaxWidth / 2, max(0, int(16 * s) - 15))
			self.__ApplyBarFillGeometry()
			hudW = plateX + int(196 * s) + 8
			self.SetSize(hudW, max(64, pSize + 6))
			if getattr(self, "testingBadge", None):
				self.testingBadge.SetPosition(10 + hudW + 6, 6 + int(16 * s))

			orbStep = int(30 * s)
			for i in xrange(4):
				ox = i * orbStep
				self.expEmptySpheres[i].SetPosition(ox, 1)
				self.expEmptySpheres[i].SetSize(28, 28)
				self.expEmptySpheres[i].SetScale(s, s)
				_SetImageAlpha(self.expEmptySpheres[i], a)
				self.expFullSpheres[i].SetPosition(ox, 1)
				self.expFullSpheres[i].SetSize(28, 28)
				self.expFullSpheres[i].SetScale(s, s)
				_SetImageAlpha(self.expFullSpheres[i], a)
			self.expBox.SetSize(orbStep * 4 + 290, max(28, int(30 * s)))
			self.UpdateBottomLeftLayout(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
			self.RefreshAll()

		def UpdateBottomLeftLayout(self, sw, sh):
			if hasattr(self, "expBox") and self.expBox:
				# Shifted right (x = 48) to clear rounded iPhone screen edges / safe area
				self.expBox.SetPosition(48, sh - max(34, self.expBox.GetHeight() + 6))

		def __OnClickPortrait(self):
			interface = constInfo.GetInterfaceInstance()
			if interface:
				interface.ToggleCharacterWindowStatusPage()
			return True

		def __OnClickBars(self):
			self.RefreshEnergy()
			self.energyShowUntil = app.GetTime() + 3.0
			if self.energyToolTip:
				info = "%s  |  %s" % (self.curHPTextStr, self.curSPTextStr)
				if self.curEnergyTextStr:
					info = info + "  |  " + self.curEnergyTextStr
				self.energyToolTip.SetText(info)
				self.energyToolTip.Show()
			return True

		def __OnClickExpSpheres(self):
			self.expShowUntil = app.GetTime() + 3.0
			if self.expToolTip:
				self.expToolTip.Show()
			return True

		def __OnOutExpSpheres(self):
			if self.expToolTip:
				self.expToolTip.Hide()

		def RefreshPortraitAndIdentity(self):
			name = player.GetName()
			if name:
				self.nameText.SetText(name)

			race = net.GetMainActorRace()
			if race != self.lastRace:
				self.lastRace = race
				facePath = MOBILE_FACE_IMAGE_DICT.get(race, "icon/face/warrior_m.tga")
				try:
					self.faceImg.LoadImage(facePath)
					self.faceNatW = max(1, self.faceImg.GetWidth())
					self.faceNatH = max(1, self.faceImg.GetHeight())
					fSize = 48.0 * self.hudScale
					self.faceImg.SetSize(self.faceNatW, self.faceNatH)
					self.faceImg.SetScale(fSize / float(self.faceNatW), fSize / float(self.faceNatH))
					self.faceImg.Show()
				except:
					self.faceImg.Hide()

			conqLv = player.GetStatus(player.CONQUEROR_LEVEL) if app.ENABLE_CONQUEROR_LEVEL else 0
			if conqLv >= 1:
				self.lvlText.SetPackedFontColor(0xFF6ED2FF)
				self.lvlText.SetText("%d" % conqLv)
			else:
				lv = player.GetStatus(player.LEVEL)
				self.lvlText.SetPackedFontColor(0xFFE8E2D8)
				self.lvlText.SetText("%d" % max(1, lv))

		def UpdateHP(self, curHP, recoveryHP, maxHP):
			curHP = max(0, min(curHP, maxHP))
			if maxHP > 0:
				newRatio = max(0.0, min(1.0, float(curHP) / float(maxHP)))
				if newRatio < self.dispHpRatio:
					self.curHpRecRatio = max(self.curHpRecRatio, self.dispHpRatio)
				self.curHpRatio = newRatio
				self.curHPTextStr = "%s: %d/%d" % (localeInfo.TASKBAR_HP, curHP, maxHP)
				if recoveryHP > 0:
					destHP = min(maxHP, curHP + recoveryHP)
					self.curHpRecRatio = max(self.curHpRecRatio, max(0.0, min(1.0, float(destHP) / float(maxHP))))
				self.__ApplyBarFillGeometry()

		def UpdateSP(self, curSP, recoverySP, maxSP):
			curSP = max(0, min(curSP, maxSP))
			if maxSP > 0:
				newRatio = max(0.0, min(1.0, float(curSP) / float(maxSP)))
				if newRatio < self.dispSpRatio:
					self.curSpRecRatio = max(self.curSpRecRatio, self.dispSpRatio)
				self.curSpRatio = newRatio
				self.curSPTextStr = "%s: %d/%d" % (localeInfo.TASKBAR_SP, curSP, maxSP)
				if recoverySP > 0:
					destSP = min(maxSP, curSP + recoverySP)
					self.curSpRecRatio = max(self.curSpRecRatio, max(0.0, min(1.0, float(destSP) / float(maxSP))))
				self.__ApplyBarFillGeometry()

		def UpdateEXP(self, curEXP, nextEXP, isConqueror=False):
			curEXP = max(0, min(curEXP, nextEXP))
			nextEXP = max(0, nextEXP)

			if isConqueror != self.isConqExpLoaded:
				self.isConqExpLoaded = isConqueror
				tex = "mark/m_exp_orb_conq_v3.tga" if isConqueror else "mark/m_exp_orb_full_v3.tga"
				for fgOrb in self.expFullSpheres:
					self.__SafeLoadImage(fgOrb, tex)
					fgOrb.SetSize(28, 28)
					fgOrb.SetScale(self.hudScale, self.hudScale)

			quarterPoint = nextEXP / 4
			fullCount = 0
			if quarterPoint != 0:
				fullCount = min(4, curEXP / quarterPoint)

			for i in xrange(4):
				self.expFullSpheres[i].Hide()

			for i in xrange(fullCount):
				self.expFullSpheres[i].SetRenderingRect(0.0, 0.0, 0.0, 0.0)
				self.expFullSpheres[i].Show()

			if quarterPoint != 0 and fullCount < 4:
				pct = float(curEXP % quarterPoint) / float(quarterPoint) - 1.0
				self.expFullSpheres[fullCount].SetRenderingRect(0.0, pct, 0.0, 0.0)
				self.expFullSpheres[fullCount].Show()

			pctVal = (float(curEXP) / max(1.0, float(nextEXP))) * 100.0
			if getattr(self, "expInlinePctText", None):
				self.expInlinePctText.SetText("%.2f%%" % pctVal)
			if self.expToolTip:
				self.expToolTip.SetText("%s : %.2f%%" % (localeInfo.TASKBAR_EXP, pctVal))

		def RefreshEnergy(self):
			curST = player.GetStatus(player.STAMINA)
			maxST = player.GetStatus(player.MAX_STAMINA)
			leftTime = max(0, player.GetStatus(player.ENERGY_END_TIME) - app.GetGlobalTimeStamp()) if app.ENABLE_ENERGY_SYSTEM else 0
			if leftTime > 0:
				pointEnergy = player.GetStatus(player.ENERGY)
				self.curEnRatio = max(0.0, min(1.0, float(leftTime) / 7200.0))
				try:
					self.curEnergyTextStr = "%s" % (localeInfo.TOOLTIP_ENERGY(pointEnergy))
				except:
					self.curEnergyTextStr = "Energy: +%d (%d%%)" % (pointEnergy, int(self.curEnRatio * 100.0))
			elif maxST > 0:
				self.curEnRatio = max(0.0, min(1.0, float(curST) / float(maxST)))
				self.curEnergyTextStr = "%s: %d/%d" % (getattr(localeInfo, "TASKBAR_ST", "ST"), curST, maxST)
			else:
				self.curEnRatio = 1.0
				self.curEnergyTextStr = ""
			self.__ApplyBarFillGeometry()

		def RefreshAll(self):
			self.RefreshPortraitAndIdentity()
			curHP = player.GetStatus(player.HP)
			maxHP = player.GetStatus(player.MAX_HP)
			recHP = player.GetStatus(player.HP_RECOVERY)
			self.UpdateHP(curHP, recHP, maxHP)

			curSP = player.GetStatus(player.SP)
			maxSP = player.GetStatus(player.MAX_SP)
			recSP = player.GetStatus(player.SP_RECOVERY)
			self.UpdateSP(curSP, recSP, maxSP)

			isConq = False
			if app.ENABLE_CONQUEROR_LEVEL and player.GetStatus(player.CONQUEROR_LEVEL) >= 1:
				isConq = True
				curEXP = unsigned32(player.GetStatus(player.CONQUEROR_EXP))
				nextEXP = unsigned32(player.GetStatus(player.CONQUEROR_NEXT_EXP))
			else:
				curEXP = unsigned32(player.GetStatus(player.EXP))
				nextEXP = unsigned32(player.GetStatus(player.NEXT_EXP))
			self.UpdateEXP(curEXP, nextEXP, isConq)
			self.RefreshEnergy()

		def OnUpdate(self):
			now = app.GetTime()
			dt = min(0.1, max(0.001, now - self.lastInterpTime)) if self.lastInterpTime > 0.0 else 0.016
			self.lastInterpTime = now

			# 1. Smoothly animate HP/SP/Energy bar ratios and trailing damage/recovery bars
			needGeom = False
			speed = min(1.0, dt * 10.0)
			trailSpeed = min(1.0, dt * 3.5)

			if abs(self.dispHpRatio - self.curHpRatio) > 0.001:
				self.dispHpRatio += (self.curHpRatio - self.dispHpRatio) * speed
				needGeom = True
			else:
				self.dispHpRatio = self.curHpRatio

			if self.curHpRecRatio > self.dispHpRatio + 0.002 and player.GetStatus(player.HP_RECOVERY) <= 0:
				self.curHpRecRatio = max(self.dispHpRatio, self.curHpRecRatio - dt * 0.45 * (1.0 + trailSpeed))
				needGeom = True

			if abs(self.dispSpRatio - self.curSpRatio) > 0.001:
				self.dispSpRatio += (self.curSpRatio - self.dispSpRatio) * speed
				needGeom = True
			else:
				self.dispSpRatio = self.curSpRatio

			if self.curSpRecRatio > self.dispSpRatio + 0.002 and player.GetStatus(player.SP_RECOVERY) <= 0:
				self.curSpRecRatio = max(self.dispSpRatio, self.curSpRecRatio - dt * 0.45 * (1.0 + trailSpeed))
				needGeom = True

			if abs(self.dispEnRatio - self.curEnRatio) > 0.001:
				self.dispEnRatio += (self.curEnRatio - self.dispEnRatio) * speed
				needGeom = True
			else:
				self.dispEnRatio = self.curEnRatio

			# 2. True 60-FPS Sub-Frame Cross-Faded Silk-Liquid Wave Animation (zero 2-FPS stutter!)
			if getattr(self, "hpWaveFrames", None) and len(self.hpWaveFrames) == 8:
				WAVE_PERIOD = 1.60
				exactFrame = ((now % WAVE_PERIOD) / WAVE_PERIOD) * 8.0
				idxA = int(exactFrame) & 7
				idxB = (idxA + 1) & 7
				frac = exactFrame - int(exactFrame)

				if idxA != self.animFrameIdx:
					self.animFrameIdx = idxA
					for fIdx in xrange(8):
						if fIdx != idxA and fIdx != idxB:
							self.hpWaveFrames[fIdx].Hide()
							self.spWaveFrames[fIdx].Hide()
							self.enWaveFrames[fIdx].Hide()
					self.hpFill = self.hpWaveFrames[idxA]
					self.spFill = self.spWaveFrames[idxA]
					self.energyFill = self.enWaveFrames[idxA]
					self.hpFillNext = self.hpWaveFrames[idxB]
					self.spFillNext = self.spWaveFrames[idxB]
					self.energyFillNext = self.enWaveFrames[idxB]
					try:
						self.hpFillNext.SetTop()
						self.spFillNext.SetTop()
						self.energyFillNext.SetTop()
					except:
						pass

				_SetImageAlpha(self.hpFill, self.hudAlpha)
				_SetImageAlpha(self.spFill, self.hudAlpha)
				_SetImageAlpha(self.energyFill, self.hudAlpha)
				blendAlpha = self.hudAlpha * frac
				_SetImageAlpha(getattr(self, "hpFillNext", None), blendAlpha)
				_SetImageAlpha(getattr(self, "spFillNext", None), blendAlpha)
				_SetImageAlpha(getattr(self, "energyFillNext", None), blendAlpha)
				needGeom = True

			if needGeom:
				self.__ApplyBarFillGeometry()

			self.__PollFloatingPickupRewards()
			if not self.nameText.GetText() and player.GetName():
				self.RefreshAll()
			if self.energyToolTip and self.energyToolTip.IsShow():
				if now > self.energyShowUntil:
					self.energyToolTip.Hide()
			if self.expToolTip and self.expToolTip.IsShow():
				if now > self.expShowUntil and not self.expBox.IsIn():
					self.expToolTip.Hide()

	class MobileTutorialWindow(ui.Window):
		"""Compact Left-Docked Mobile Tutorial (Below HP Status HUD)."""
		STEP_OPEN_INVEN     = 1
		STEP_OPEN_CHEST     = 2
		STEP_EQUIP_STARTER  = 3
		STEP_KILL_AND_LOOT  = 4
		STEP_RIDE_HORSE     = 5
		STEP_MEET_GUARD     = 6
		STEP_SECOND_QUEST   = 7
		STEP_HERO_WEAPON    = 8
		STEP_USE_CAPE       = 9
		STEP_LV5_SKILLS     = 10
		STEP_LV10_ENCHANT   = 11
		STEP_LV20_EMAIL     = 12
		TOTAL_STEPS         = 12

		BEGINNER_CHEST_VNUMS = set([50187, 50212, 50213, 50214])
		STARTER_ARMOR_VNUMS  = set([11206, 11406, 11606, 11806, 21006])
		STARTER_HELM_VNUMS   = set([12206, 12346, 12486, 12626, 21506])
		BRAVERY_CAPE_VNUMS   = set([70038, 70057, 76007, 71151, 72004, 72005, 72006])

		LV10_CHEST_VNUM      = 50188 # ’‰œÊﬁ  ·„Ì– 2
		GREEN_ADD_VNUM       = 76024 # ﬁÊ… Œ÷—«¡
		GREEN_CHANGE_VNUM    = 76023 # ”Õ— √Œ÷—

		# Compact Two-Class Comparison for Level 5 (Lycan job=4 excluded as it has 1 class)
		CLASS_CHOICE_INFO = {
			0: ("Ã”œÌ: ÂÃÊ„ Ê”—⁄… (Â«·… «·”Ì›)",       "–Â‰Ì: œ›«⁄ ’·» ÊÀ»«  (Ã”„ ﬁÊÌ)"),
			1: ("Œ‰Ã—: «€ Ì«· ﬁ—Ì» (ﬂ„Ì‰ ÊœÊ«„…)",     "ﬁÊ”: ”Â«„ »⁄Ìœ… «·„œÏ (”Â„ ‰«—)"),
			2: ("”·«Õ: ÂÃÊ„ Ê«„ ’«’ (‘›—… „”ÕÊ—…)",   "”Õ— √”Êœ: Õ„«Ì… Ê÷—— ”Õ—Ì (‘»Õ ‰«—)"),
			3: (" ‰Ì‰: ÷—— ‰«—Ì Ê»›«  (“∆Ì—  ‰Ì‰)",   "‘›«¡: ’Ê«⁄ﬁ »—ﬁ Ê⁄·«Ã (≈” œ⁄«¡ «·»—ﬁ)"),
		}

		# Per-Job Recommended Status Point Upgrade (ONLY triggered if player spent 0 status points at Lv 5!)
		# Warrior -> STR, Ninja -> DEX, Sura -> INT, Shaman -> INT, Lycan -> INT
		JOB_STAT_GUIDE = {
			0: ("STR", "«·ﬁÊ…",    2), # Warrior -> STR (row 2 in status list: HTH=0, INT=1, STR=2, DEX=3)
			1: ("DEX", "«·„‰«Ê—…", 3), # Ninja   -> DEX (row 3)
			2: ("INT", "«·–ﬂ«¡",   1), # Sura    -> INT (row 1)
			3: ("INT", "«·–ﬂ«¡",   1), # Shaman  -> INT (row 1)
			4: ("INT", "«·–ﬂ«¡",   1), # Lycan   -> INT (row 1)
		}

		# Exact Skill Vnums, Slot Offsets (0..5), & Arabic Names from skilldesc.txt
		# Format: (className, primaryVnum, primarySlotOffset, primaryName, secVnum, secSlotOffset, secName, needMonsterTarget)
		CLASS_SKILL_UPGRADE_GUIDE = {
			(0, 1): ("„Õ«—» Ã”œÌ",    4,   3, "Â«·… «·”Ì›",        2,   1, "œÊ«„… «·”Ì›",   False),
			(0, 2): ("„Õ«—» –Â‰Ì",    19,  3, "Ã”„ ﬁÊÌ",           17,  1, "÷—» „»—Õ",      False),
			(1, 1): ("‰Ì‰Ã« Œ‰Ã—",    31,  0, "ﬂ„Ì‰",              33,  2, "œÊ«„… «·Œ‰Ã—",  True),
			(1, 2): ("‰Ì‰Ã« ﬁÊ”",     48,  2, "”Â„ ‰«—",           50,  4, "”Â„ ”«„",       True),
			(2, 1): ("”Ê—« ”·«Õ",     63,  2, "‘›—… „”ÕÊ—…",       65,  4, "œ—⁄ „”ÕÊ—",     False),
			(2, 2): ("”Ê—« ”Õ— √”Êœ", 78,  2, "‘»Õ ‰«—",           79,  3, "Õ„«Ì… Ÿ·«„Ì…",  False),
			(3, 1): ("‘«„«‰  ‰Ì‰",    93,  2, "“∆Ì—  ‰Ì‰",         96,  5, "„”«⁄œ… «· ‰Ì‰", True),
			(3, 2): ("‘«„«‰ ‘›«¡",    107, 1, "≈” œ⁄«¡ «·»—ﬁ",     106, 0, "—„Ì… «·»—ﬁ",    True),
			(4, 1): ("·Ìﬂ«‰— €—Ì“…",  174, 4, "—ÊÕ «·–∆» «·ﬂ—“Ì",  170, 0, " „“Ìﬁ",         False),
			(4, 2): ("·Ìﬂ«‰— €—Ì“…",  174, 4, "—ÊÕ «·–∆» «·ﬂ—“Ì",  170, 0, " „“Ìﬁ",         False),
		}

		def __init__(self, controls):
			from _weakref import proxy
			ui.Window.__init__(self, "TOP_MOST")
			self.SetWindowName("MobileHUDFixed")
			self.AddFlag("ltr")
			self.AddFlag("not_pick")
			self.AddFlag("float")
			self.controls = proxy(controls)

			self.__EnsureHandTapUseIconTGA()

			self.active = False
			self.step = 0
			self.isSecondSessionOrMore = False
			self.canSkipNow = False
			self.lastPollTime = 0.0
			self.stepEnterTime = 0.0

			self.lootCompleted = False
			self.monsterCutsceneTriggered = False
			self.mountButtonTapped = False
			self.missionLetterClicked = False
			self.cityGuardTargeted = False
			self.secondQuestDialogSeen = False
			self.capeInitialCount = -1
			self.lv5StatCheckDone = False
			self.lv5NeedsStatTutorial = False
			self.lv5TrainingQuestClicked = False
			self.lv5SkillUpgraded = False
			self.showClassComparisonCard = False
			self.lv10ChestOpenedTime = 0.0
			self.lv10Initial76023Count = -1

			self.pillVisible = True
			self.curPillX = -1.0
			self.curPillY = -1.0
			self.spotRect = None
			self.spotCallout = ""
			self.secondaryRect = None
			self.secondaryCallout = ""
			self.dragFromRect = None
			self.dragToRect = None
			self.dragItemVnum = 0
			self.drawFootsteps = False

			sw, sh = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
			self.SetPosition(0, 0)
			self.SetSize(sw, sh)

			self.dragGhostIcon = ui.ExpandedImageBox()
			self.dragGhostIcon.SetParent(self)
			self.dragGhostIcon.AddFlag("ltr")
			self.dragGhostIcon.AddFlag("not_pick")
			self.dragGhostIcon._loadedVnum = 0
			self.dragGhostIcon._scaledW = 32
			self.dragGhostIcon._scaledH = 32
			self.dragGhostIcon.Hide()

			self.stepIcon = ui.ExpandedImageBox()
			self.stepIcon.SetParent(self)
			self.stepIcon.AddFlag("ltr")
			self.stepIcon.AddFlag("not_pick")
			self.stepIcon._loadedTex = ""
			self.stepIcon._drawW = 28
			self.stepIcon._drawH = 28
			self.stepIcon.Hide()

			self.keywordText = self.__MakeText("", 0xFFFFE082)
			self.subActionText = self.__MakeText("", 0xFFF5F2EB)
			self.calloutText = self.__MakeText("", 0xFFFFE082)
			self.secCalloutText = self.__MakeText("", 0xFF80D8FF)
			self.guardDistText = self.__MakeText("", 0xFFFFD700)

			self.class1DescText = self.__MakeText("", 0xFFFFE082)
			self.class2DescText = self.__MakeText("", 0xFF80D8FF)
			self.class1DescText.Hide()
			self.class2DescText.Hide()

			class _SkipPillBtn(ui.Window):
				def __init__(self, tutOwner):
					ui.Window.__init__(self, "TOP_MOST")
					self.SetWindowName("MobileHUDFixed")
					self.AddFlag("ltr")
					self.AddFlag("float")
					self.tutOwner = proxy(tutOwner)
				def OnMouseLeftButtonUp(self):
					if self.tutOwner:
						self.tutOwner.CompleteAndClose()
					return True
				def OnRender(self):
					if self.tutOwner:
						self.tutOwner._RenderSkipBtn()

			self.skipBtn = _SkipPillBtn(self)
			self.skipBtn.SetSize(64, 22)
			self.skipBtn.Hide()
			self.skipBtnText = self.__MakeText(" ŒÿÌ", 0xFFFF9E9E, self.skipBtn)

			self.Hide()

		def __del__(self):
			ui.Window.__del__(self)

		def __EnsureHandTapUseIconTGA(self):
			flagPath = "mark/tt_use_hand_v3.flag"
			if os.path.exists(flagPath):
				return
			try:
				import struct
				openFunc = getattr(__builtins__, "old_open", open) if isinstance(__builtins__, dict) else getattr(__builtins__, "old_open", open)
				def _DistSeg(px, py, x1, y1, x2, y2):
					vx, vy = x2 - x1, y2 - y1
					wx, wy = px - x1, py - y1
					c1 = vx * wx + vy * wy
					if c1 <= 0.0: return math.hypot(px - x1, py - y1)
					c2 = vx * vx + vy * vy
					if c2 <= c1: return math.hypot(px - x2, py - y2)
					b = c1 / c2
					return math.hypot(px - (x1 + b * vx), py - (y1 + b * vy))
				def _Smooth(e0, e1, x):
					t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
					return t * t * (3.0 - 2.0 * t)

				size = 36
				half = 18.0
				hdr = struct.pack("<BBBHHBHHHHBB", 0, 0, 2, 0, 0, 0, 0, 0, size, size, 32, 0x28)
				for path, isPressed in (("mark/m_tt_use_norm.tga", False), ("mark/m_tt_use_down.tga", True)):
					rows = []
					for y in xrange(size):
						py = (y + 0.5) - half
						rowBytes = bytearray(size * 4)
						for x in xrange(size):
							px = (x + 0.5) - half
							edgeD = min(x, size - 1 - x, y, size - 1 - y)
							r = 92.0 if isPressed else 24.0
							g = 42.0 if isPressed else 23.0
							b = 18.0 if isPressed else 22.0
							a = 242
							if edgeD == 0:
								r, g, b, a = 34.0, 32.0, 30.0, 240
							elif edgeD == 1:
								r = 185.0 if isPressed else 146.0
								g = 178.0 if isPressed else 140.0
								b = 166.0 if isPressed else 130.0
								a = 255
							ic = 0.0
							tapRingD = abs(math.hypot(px, py + 4.5) - 5.2)
							if py < -2.0 and tapRingD < 1.35:
								ic = max(ic, (1.0 - _Smooth(0.45, 1.35, tapRingD)) * 0.92)
							dFinger = _DistSeg(px, py, 0.0, -4.5, 0.0, 3.5) - 1.75
							dPalm   = math.hypot(px * 0.85, (py - 5.5) * 1.05) - 4.4
							dThumb  = _DistSeg(px, py, -2.5, 4.5, -6.0, 1.5) - 1.45
							dKnuck  = _DistSeg(px, py, 0.0, 2.2, 4.2, 3.2) - 1.65
							hDist   = min(dFinger, dPalm, dThumb, dKnuck)
							if hDist < 0.7:
								ic = max(ic, 1.0 - _Smooth(-0.4, 0.7, hDist))
							if ic > 0.0:
								ir = 255.0 if isPressed else 245.0
								ig = 225.0 if isPressed else 235.0
								ib = 140.0 if isPressed else 200.0
								r = r * (1.0 - ic) + ir * ic
								g = g * (1.0 - ic) + ig * ic
								b = b * (1.0 - ic) + ib * ic
							i = x * 4
							rowBytes[i + 0] = int(max(0, min(255, b + 0.5)))
							rowBytes[i + 1] = int(max(0, min(255, g + 0.5)))
							rowBytes[i + 2] = int(max(0, min(255, r + 0.5)))
							rowBytes[i + 3] = a
						rows.append(str(rowBytes))
					f = openFunc(path, "wb")
					f.write(hdr)
					f.write("".join(rows))
					f.close()
				fFlag = openFunc(flagPath, "wb")
				fFlag.close()
			except:
				pass

		def __MakeText(self, text, color, parentWnd=None):
			t = ui.TextLine()
			t.SetParent(parentWnd if parentWnd else self)
			t.AddFlag("ltr")
			t.AddFlag("not_pick")
			t.SetHorizontalAlignCenter()
			t.SetVerticalAlignCenter()
			t.SetOutline()
			t.SetPackedFontColor(color)
			t.SetText(text)
			t.Show()
			return t

		def __SetTextGlobalPos(self, textLine, parentWnd, targetGx, targetGy):
			if not textLine or not parentWnd:
				return
			px, py = parentWnd.GetGlobalPosition()
			lx = int(targetGx - px)
			ly = int(targetGy - py)
			textLine.SetPosition(lx, ly)
			gx, _ = textLine.GetGlobalPosition()
			if abs(gx - int(targetGx)) > 2:
				textLine.SetPosition(lx + (int(targetGx) - gx), ly)

		def __SetStepIcon(self, texPath):
			if not texPath:
				self.stepIcon.Hide()
				return
			if getattr(self.stepIcon, "_loadedTex", "") != texPath:
				try:
					self.stepIcon.LoadImage(texPath)
					self.stepIcon._loadedTex = texPath
					iw = max(1, self.stepIcon.GetWidth())
					ih = max(1, self.stepIcon.GetHeight())
					self.stepIcon.SetSize(iw, ih)
					if ih > iw * 1.35:
						scY = min(1.0, 30.0 / float(ih))
						scX = min(1.1, max(scY, 22.0 / float(iw)))
					else:
						sc = min(1.1, 28.0 / float(max(iw, ih)))
						scX, scY = sc, sc
					self.stepIcon.SetScale(scX, scY)
					self.stepIcon._drawW = int(iw * scX + 0.5)
					self.stepIcon._drawH = int(ih * scY + 0.5)
				except:
					self.stepIcon.Hide()
					return
			self.stepIcon.Show()

		def __LoadAndIncrementDeviceSession(self, charName):
			metaPath = "UserData/mobile_tutorial_meta.cfg"
			data = {"sessions": 0, "lastChar": "", "completedOnce": 0}
			try:
				openFunc = getattr(__builtins__, "old_open", open) if isinstance(__builtins__, dict) else getattr(__builtins__, "old_open", open)
			except:
				openFunc = open
			try:
				if os.path.exists(metaPath):
					f = openFunc(metaPath, "rb")
					loaded = cPickle.load(f)
					f.close()
					if isinstance(loaded, dict):
						data.update(loaded)
			except:
				pass

			data["sessions"] = int(data.get("sessions", 0)) + 1
			data["lastChar"] = str(charName)
			try:
				if not os.path.exists("UserData"):
					os.makedirs("UserData")
				f = openFunc(metaPath, "wb")
				cPickle.dump(data, f, protocol=2)
				f.close()
			except:
				pass
			return (int(data.get("sessions", 1)) >= 2) or (int(data.get("completedOnce", 0)) > 0)

		def __MarkDeviceCompletedOnce(self):
			metaPath = "UserData/mobile_tutorial_meta.cfg"
			try:
				openFunc = getattr(__builtins__, "old_open", open) if isinstance(__builtins__, dict) else getattr(__builtins__, "old_open", open)
			except:
				openFunc = open
			data = {"sessions": 1, "completedOnce": 1}
			try:
				if os.path.exists(metaPath):
					f = openFunc(metaPath, "rb")
					loaded = cPickle.load(f)
					f.close()
					if isinstance(loaded, dict):
						data.update(loaded)
				data["completedOnce"] = 1
				f = openFunc(metaPath, "wb")
				cPickle.dump(data, f, protocol=2)
				f.close()
			except:
				pass

		def CheckAndStartOnLogin(self):
			charName = player.GetName() if hasattr(player, "GetName") else ""
			if not charName:
				return
			if getattr(self, "_boundCharName", None) != charName:
				self._boundCharName = charName
				self.active = False

			if self.active:
				return

			lv = player.GetStatus(player.LEVEL)
			if lv <= 0:
				return

			cfg = LoadMobileUIConfig()
			chestSlot, _ = self.__FindBeginnerChestSlot()

			if lv == 1 and chestSlot >= 0:
				cfg["tutorialDone"] = 0
				if int(cfg.get("tutorialStep", 0)) > self.STEP_OPEN_CHEST or int(cfg.get("tutorialStep", 0)) <= 0:
					cfg["tutorialStep"] = self.STEP_OPEN_INVEN
				SaveMobileUIConfig()

			if int(cfg.get("tutorialDone", 0)) != 0:
				if lv >= 20 and int(cfg.get("emailBound", 0)) == 0 and int(cfg.get("emailWarnSkipped", 0)) == 0:
					self.isSecondSessionOrMore = True
					self.StartAtStep(self.STEP_LV20_EMAIL)
				return

			savedStep = int(cfg.get("tutorialStep", 0))
			if savedStep <= 0:
				if lv != 1:
					return
				savedStep = self.STEP_OPEN_INVEN
			elif lv == 1 and savedStep >= self.STEP_SECOND_QUEST:
				savedStep = self.STEP_OPEN_INVEN

			self.isSecondSessionOrMore = self.__LoadAndIncrementDeviceSession(charName)
			self.StartAtStep(savedStep)

		def StartAtStep(self, stepIdx):
			self.active = True
			self.lootCompleted = False
			self.monsterCutsceneTriggered = False
			self.mountButtonTapped = False
			self.missionLetterClicked = False
			self.cityGuardTargeted = False
			self.secondQuestDialogSeen = False
			self.capeInitialCount = -1
			self.lv5StatCheckDone = False
			self.lv5NeedsStatTutorial = False
			self.lv5TrainingQuestClicked = False
			self.lv5SkillUpgraded = False
			self.showClassComparisonCard = False
			self.lv10ChestOpenedTime = 0.0
			self.lv10Initial76023Count = -1
			self.__SetStep(stepIdx)
			sw, sh = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
			self.SetSize(sw, sh)
			self.SetPosition(0, 0)
			self.Show()
			self.SetTop()

		def __SetCpp3DFootsteps(self, enable, vnum=20354):
			self.drawFootsteps = bool(enable)
			if mobileInput and hasattr(mobileInput, "SetTutorialGuideTarget"):
				try:
					mobileInput.SetTutorialGuideTarget(1 if enable else 0, int(vnum))
				except:
					pass

		def CompleteAndClose(self):
			self.active = False
			self.spotRect = None
			self.secondaryRect = None
			self.showClassComparisonCard = False
			self.__SetCpp3DFootsteps(False)
			self.__MarkDeviceCompletedOnce()
			cfg = LoadMobileUIConfig()
			if self.step == self.STEP_LV20_EMAIL:
				cfg["emailWarnSkipped"] = 1
			cfg["tutorialDone"] = 1
			cfg["tutorialStep"] = 0
			SaveMobileUIConfig()
			if self.skipBtn:
				self.skipBtn.Hide()
			self.Hide()

		def __SetStep(self, newStep):
			self.step = int(newStep)
			self.stepEnterTime = app.GetTime()
			self.spotRect = None
			self.spotCallout = ""
			self.secondaryRect = None
			self.secondaryCallout = ""
			self.showClassComparisonCard = False
			self.__SetCpp3DFootsteps(False)
			self.canSkipNow = bool(self.isSecondSessionOrMore and self.step >= self.STEP_KILL_AND_LOOT)
			cfg = LoadMobileUIConfig()
			cfg["tutorialStep"] = self.step
			SaveMobileUIConfig()
			try:
				snd.PlaySound("sound/ui/click.wav")
			except:
				pass

		# -----------------------------------------------------------------
		# Item, Skill, Status & Window Coordinate Helpers
		# -----------------------------------------------------------------
		def __FindInvenSlotByPredicate(self, predFunc):
			totalSlots = player.INVENTORY_PAGE_SIZE * player.INVENTORY_PAGE_COUNT
			for slot in xrange(totalSlots):
				vnum = player.GetItemIndex(slot)
				if vnum > 0 and predFunc(vnum, slot):
					return slot, vnum
			return -1, 0

		def __FindBeginnerChestSlot(self):
			slot, vnum = self.__FindInvenSlotByPredicate(lambda v, s: v in self.BEGINNER_CHEST_VNUMS)
			if slot >= 0:
				return slot, vnum
			hasWep, _, _, _ = self.__GetEquippedGearState()
			wepSlot, _ = self.__FindInvenSlotByPredicate(self.__IsWeaponVnum)
			if not hasWep and wepSlot < 0:
				def _IsAnyBox(v, s):
					if 50187 <= v <= 50196 and v != self.LV10_CHEST_VNUM:
						return True
					try:
						item.SelectItem(v)
						return item.GetItemType() in (item.ITEM_TYPE_GIFTBOX, getattr(item, "ITEM_TYPE_TREASURE_BOX", 20)) and v != self.LV10_CHEST_VNUM
					except:
						return False
				return self.__FindInvenSlotByPredicate(_IsAnyBox)
			return -1, 0

		EQUIP_SLOT_LOCAL_RECTS = {
			"WEAPON": (3,   3,  32, 64), # WEAR_WEAPON (+4)
			"BODY":   (39, 37,  32, 64), # WEAR_BODY (+0)
			"HEAD":   (39,  2,  32, 32), # WEAR_HEAD (+1)
			"SHIELD": (75, 35,  32, 32), # WEAR_SHIELD (+10)
			"FOOTS":  (39, 143, 32, 32), # WEAR_FOOTS (+2)
			"WRIST":  (75, 67,  32, 32), # WEAR_WRIST (+3)
			"NECK":   (114, 67, 32, 32), # WEAR_NECK (+5)
			"EAR":    (114, 35, 32, 32), # WEAR_EAR (+6)
		}

		def __IsWeaponVnum(self, vnum, slot=0):
			if vnum <= 0:
				return False
			try:
				item.SelectItem(vnum)
				return item.GetItemType() == item.ITEM_TYPE_WEAPON
			except:
				return False

		def __IsYoungHeroWeaponEquipped(self):
			baseEq = getattr(player, "EQUIPMENT_SLOT_START", 90)
			try:
				v = player.GetItemIndex(baseEq + 4)
				if 21900 <= v <= 21979:
					return True
			except:
				pass
			return False

		def __GetEquippedGearState(self):
			baseEq = getattr(player, "EQUIPMENT_SLOT_START", 90)
			hasWep  = (player.GetItemIndex(baseEq + 4) > 0)
			hasBody = (player.GetItemIndex(baseEq + 0) > 0)
			hasHelm = (player.GetItemIndex(baseEq + 1) > 0)
			hasShld = (player.GetItemIndex(baseEq + 10) > 0)
			return hasWep, hasBody, hasHelm, hasShld

		def __FindNextStarterGearToEquip(self):
			baseEq = getattr(player, "EQUIPMENT_SLOT_START", 90)
			hasWep, hasBody, hasHelm, hasShld = self.__GetEquippedGearState()

			if not hasWep:
				slot, vnum = self.__FindInvenSlotByPredicate(self.__IsWeaponVnum)
				if slot >= 0:
					return slot, vnum, "«”Õ» «·”·«Õ <<", "WEAPON", "Œ«‰… «·”·«Õ"

			if not hasBody:
				slot, vnum = self.__FindInvenSlotByPredicate(lambda v, s: v in self.STARTER_ARMOR_VNUMS)
				if slot < 0:
					def _IsBody(v, s):
						try:
							item.SelectItem(v)
							return item.GetItemType() == item.ITEM_TYPE_ARMOR and item.GetItemSubType() == item.ARMOR_BODY
						except:
							return False
					slot, vnum = self.__FindInvenSlotByPredicate(_IsBody)
				if slot >= 0:
					return slot, vnum, "«”Õ» «·œ—⁄ <<", "BODY", "Œ«‰… «·œ—⁄"

			if not hasHelm:
				slot, vnum = self.__FindInvenSlotByPredicate(lambda v, s: v in self.STARTER_HELM_VNUMS)
				if slot < 0:
					def _IsHelm(v, s):
						try:
							item.SelectItem(v)
							return item.GetItemType() == item.ITEM_TYPE_ARMOR and item.GetItemSubType() == item.ARMOR_HEAD
						except:
							return False
					slot, vnum = self.__FindInvenSlotByPredicate(_IsHelm)
				if slot >= 0:
					return slot, vnum, "«”Õ» «·ŒÊ–… <<", "HEAD", "Œ«‰… «·ŒÊ–…"

			if not hasShld:
				def _IsShield(v, s):
					try:
						item.SelectItem(v)
						return item.GetItemType() == item.ITEM_TYPE_ARMOR and item.GetItemSubType() == item.ARMOR_SHIELD
					except:
						return False
				slot, vnum = self.__FindInvenSlotByPredicate(_IsShield)
				if slot >= 0:
					return slot, vnum, "«”Õ» «· —” <<", "SHIELD", "Œ«‰… «· —”"

			extraArmorChecks = (
				(baseEq + 2, getattr(item, "ARMOR_FOOTS", 4), "«”Õ» «·Õ–«¡ <<",  "FOOTS", "Œ«‰… «·Õ–«¡"),
				(baseEq + 3, getattr(item, "ARMOR_WRIST", 3), "«”Õ» «·”Ê«— <<",  "WRIST", "Œ«‰… «·”Ê«—"),
				(baseEq + 5, getattr(item, "ARMOR_NECK",  5), "«”Õ» «·ﬁ·«œ… <<", "NECK",  "Œ«‰… «·ﬁ·«œ…"),
				(baseEq + 6, getattr(item, "ARMOR_EAR",   6), "«”Õ» «·Õ·ﬁ <<",   "EAR",   "Œ«‰… «·Õ·ﬁ"),
			)
			for eqIdx, subType, lbl, eqKey, eqCallout in extraArmorChecks:
				if player.GetItemIndex(eqIdx) <= 0:
					def _MatchSub(v, s, st=subType):
						try:
							item.SelectItem(v)
							return item.GetItemType() == item.ITEM_TYPE_ARMOR and item.GetItemSubType() == st
						except:
							return False
					slot, vnum = self.__FindInvenSlotByPredicate(_MatchSub)
					if slot >= 0:
						return slot, vnum, lbl, eqKey, eqCallout

			return -1, 0, "", "", ""

		def __CanMyJobEquipVnum(self, vnum):
			if vnum <= 0:
				return False
			try:
				item.SelectItem(vnum)
				race = net.GetMainActorRace() if hasattr(net, "GetMainActorRace") else player.GetRace()
				job = chr.RaceToJob(race) if hasattr(chr, "RaceToJob") else 0
				antiDict = {
					0: item.ITEM_ANTIFLAG_WARRIOR,
					1: item.ITEM_ANTIFLAG_ASSASSIN,
					2: item.ITEM_ANTIFLAG_SURA,
					3: item.ITEM_ANTIFLAG_SHAMAN,
				}
				if hasattr(item, "ITEM_ANTIFLAG_WOLFMAN"):
					antiDict[4] = item.ITEM_ANTIFLAG_WOLFMAN
				if job in antiDict and item.IsAntiFlag(antiDict[job]):
					return False
				return True
			except:
				return True

		def __FindPlayerArmorForGreenEnchant(self):
			baseEq = getattr(player, "EQUIPMENT_SLOT_START", 90)
			eqVnum = player.GetItemIndex(baseEq + 0)
			if eqVnum > 0:
				return baseEq + 0, eqVnum, self.__GetTargetEquipSlotRect("BODY", eqVnum), True

			bestSlot = -1
			bestVnum = 0
			bestScore = -1
			totalSlots = player.INVENTORY_PAGE_SIZE * player.INVENTORY_PAGE_COUNT
			for s in xrange(totalSlots):
				v = player.GetItemIndex(s)
				if v <= 0:
					continue
				try:
					item.SelectItem(v)
					if item.GetItemType() != item.ITEM_TYPE_ARMOR or item.GetItemSubType() != item.ARMOR_BODY:
						continue
					if not self.__CanMyJobEquipVnum(v):
						continue
					score = (1000 if v in self.STARTER_ARMOR_VNUMS else 0) + (v % 10) * 20
					for aIdx in xrange(4):
						if player.GetItemAttribute(s, aIdx)[0] != 0:
							score += 100
					if score > bestScore:
						bestScore = score
						bestSlot = s
						bestVnum = v
				except:
					pass

			if bestSlot >= 0:
				return bestSlot, bestVnum, self.__GetScaledInvenSlotRect(bestSlot), False
			return -1, 0, None, False

		def __GetTargetEquipSlotRect(self, equipKey, itemVnum=0):
			inven = getattr(constInfo, "wndInventory", None)
			if not inven or not inven.IsShow():
				return None
			eqWnd = getattr(inven, "wndMobileEquip", None)
			if not eqWnd or not eqWnd.IsShow():
				return None
			sc = float(getattr(inven, "_mobileRenderScale", 1.65))
			ex, ey = eqWnd.GetGlobalPosition()
			relX, relY, relW, relH = self.EQUIP_SLOT_LOCAL_RECTS.get(equipKey, (39, 37, 32, 64))
			if equipKey == "WEAPON" and itemVnum > 0:
				try:
					item.SelectItem(itemVnum)
					_, iH = item.GetItemSize()
					relH = 32 * max(1, min(3, int(iH)))
				except:
					pass
			sx = ex + int((10 + relX) * sc)
			sy = ey + int((10 + relY) * sc)
			sw = int(relW * sc)
			sh = int(relH * sc)
			return (sx, sy, sw, sh)

		def __GetOpenTooltipUseButtonRect(self):
			itf = constInfo.GetInterfaceInstance() if hasattr(constInfo, "GetInterfaceInstance") else None
			tt = getattr(itf, "tooltipItem", None) if itf else None
			if not tt or not tt.IsShow():
				return None
			for ch in getattr(tt, "childrenList", []):
				if isinstance(ch, ui.Button) and ch.IsShow():
					bx, by = ch.GetGlobalPosition()
					return (bx, by, max(32, ch.GetWidth()), max(32, ch.GetHeight()))
			extBar = getattr(tt, "_mobileExternalActionBar", None)
			if extBar and extBar.IsShow():
				bx, by = extBar.GetGlobalPosition()
				return (bx + 4, by + 2, 40, 40)
			iconBtns = getattr(tt, "_mobileIconBtns", None)
			if iconBtns and len(iconBtns) > 0 and iconBtns[0].IsShow():
				bx, by = iconBtns[0].GetGlobalPosition()
				return (bx, by, iconBtns[0].GetWidth(), iconBtns[0].GetHeight())
			return None

		def __GetScaledInvenSlotRect(self, globalSlot):
			inven = getattr(constInfo, "wndInventory", None)
			if not inven or not inven.IsShow() or globalSlot < 0:
				return None
			sc = float(getattr(inven, "_mobileRenderScale", 1.65))
			ix, iy = inven.GetGlobalPosition()
			pageSize = player.INVENTORY_PAGE_SIZE
			targetPage = globalSlot / pageSize
			curPage = inven.GetInventoryPageIndex()

			if targetPage != curPage and targetPage < len(getattr(inven, "inventoryTab", [])):
				tabStep = 31 if len(inven.inventoryTab) <= 5 else (155 / len(inven.inventoryTab))
				tx = ix + int((10 + targetPage * tabStep) * sc)
				ty = iy + int(33 * sc)
				return (tx, ty, int(30 * sc), int(20 * sc))

			vnum = player.GetItemIndex(globalSlot)
			slotW, slotH = 1, 1
			if vnum > 0:
				try:
					item.SelectItem(vnum)
					slotW, slotH = item.GetItemSize()
					slotW = max(1, int(slotW))
					slotH = max(1, int(slotH))
				except:
					slotW, slotH = 1, 1

			localSlot = globalSlot % pageSize
			col = localSlot % 5
			row = localSlot / 5
			sx = ix + int((8 + col * 32) * sc)
			sy = iy + int((56 + row * 32) * sc)
			wPx = int(32 * slotW * sc)
			hPx = int(32 * slotH * sc)
			return (sx, sy, wPx, hPx)

		def __GetInvenCloseBtnRect(self):
			inven = getattr(constInfo, "wndInventory", None)
			if not inven or not inven.IsShow():
				return None
			sc = float(getattr(inven, "_mobileRenderScale", 1.65))
			ix, iy = inven.GetGlobalPosition()
			try:
				title = inven.GetChild2("TitleBar") if hasattr(inven, "GetChild2") else None
				btn = getattr(title, "btnClose", None) if title else None
				if btn and getattr(title, "imgRoyal", None) and btn.IsShow():
					bx, by = btn.GetGlobalPosition()
					return (ix + int((bx - ix) * sc), iy + int((by - iy) * sc), int(btn.GetWidth() * sc), int(btn.GetHeight() * sc))
			except:
				pass
			return (ix + int(8 * sc), iy + int(4 * sc), int(24 * sc), int(24 * sc))

		def __GetInvenButtonRect(self):
			if hasattr(constInfo, "IsMobileClassicMode") and constInfo.IsMobileClassicMode():
				tb = getattr(self.controls, "taskBar", None)
				if tb and hasattr(tb, "toggleButtonDict"):
					btn = tb.toggleButtonDict.get(tb.BUTTON_INVENTORY)
					if btn and btn.IsShow():
						gx, gy = btn.GetGlobalPosition()
						return (gx, gy, btn.GetWidth(), btn.GetHeight())
			topBar = getattr(self.controls, "topMenuBar", None)
			if topBar and getattr(topBar, "btnInven", None) and topBar.btnInven.IsShow():
				b = topBar.btnInven
				gx, gy = b.GetGlobalPosition()
				return (gx, gy, b.GetWidth(), b.GetHeight())
			return None

		def __GetCharButtonRect(self):
			if hasattr(constInfo, "IsMobileClassicMode") and constInfo.IsMobileClassicMode():
				tb = getattr(self.controls, "taskBar", None)
				if tb and hasattr(tb, "toggleButtonDict"):
					btn = tb.toggleButtonDict.get(tb.BUTTON_CHARACTER)
					if btn and btn.IsShow():
						gx, gy = btn.GetGlobalPosition()
						return (gx, gy, btn.GetWidth(), btn.GetHeight())
			topBar = getattr(self.controls, "topMenuBar", None)
			if topBar and getattr(topBar, "btnChar", None) and topBar.btnChar.IsShow():
				b = topBar.btnChar
				gx, gy = b.GetGlobalPosition()
				return (gx, gy, b.GetWidth(), b.GetHeight())
			return None

		def __GetQuestOpenButtonRect(self):
			wndChar = getattr(constInfo, "_g_wndCharacter", None)
			if wndChar and wndChar.IsShow():
				return (12, 132 + 3 * 42, 114, 36)
			if hasattr(constInfo, "IsMobileClassicMode") and constInfo.IsMobileClassicMode():
				tb = getattr(self.controls, "taskBar", None)
				if tb and hasattr(tb, "toggleButtonDict"):
					btn = tb.toggleButtonDict.get(tb.BUTTON_CHARACTER)
					if btn and btn.IsShow():
						gx, gy = btn.GetGlobalPosition()
						return (gx, gy, btn.GetWidth(), btn.GetHeight())
			btnQ = getattr(self.controls, "btnQuestQuick", None)
			if btnQ and btnQ.IsShow():
				gx, gy = btnQ.GetGlobalPosition()
				return (gx, gy, btnQ.GetWidth(), btnQ.GetHeight())
			return None

		def __IsQuestCurtainActive(self):
			import sys
			for modName in ("uiQuest", "uiquest"):
				qMod = sys.modules.get(modName)
				if qMod and hasattr(qMod, "QuestDialog"):
					qc = getattr(qMod.QuestDialog, "QuestCurtain", None)
					if qc:
						if getattr(qc, "isCurtainOpen", False) or getattr(qc, "CurtainMode", 0) != 0:
							return True
						if float(getattr(qc, "fcurtain_height", 0.0)) > 4.0:
							return True
			qDlg = getattr(constInfo, "_g_activeQuestDialog", None)
			if qDlg and hasattr(qDlg, "IsShow") and qDlg.IsShow():
				return True
			itf = constInfo.GetInterfaceInstance() if hasattr(constInfo, "GetInterfaceInstance") else None
			if itf:
				for attr in ("wndQuestWindow", "wndQuestWindowNew"):
					qw = getattr(itf, attr, None)
					if not qw:
						continue
					if isinstance(qw, dict):
						for w in qw.values():
							if w and hasattr(w, "IsShow") and w.IsShow():
								return True
					elif isinstance(qw, (list, tuple)):
						for w in qw:
							if w and hasattr(w, "IsShow") and w.IsShow():
								return True
					elif hasattr(qw, "IsShow") and qw.IsShow():
						return True
			return False

		def __IsBraveryCapeVnum(self, vnum, slot=0):
			if vnum <= 0:
				return False
			if vnum in self.BRAVERY_CAPE_VNUMS:
				return True
			try:
				item.SelectItem(vnum)
				iName = item.GetItemName()
				if "⁄»«¡…" in iName or "‘Ã«⁄…" in iName:
					return True
			except:
				pass
			return False

		def __FindCapeInQuickSlots(self):
			for slotIdx in xrange(8):
				qType, qPos = player.GetLocalQuickSlot(slotIdx)
				if qType == player.SLOT_TYPE_INVENTORY:
					vnum = player.GetItemIndex(qPos)
					if self.__IsBraveryCapeVnum(vnum):
						return slotIdx, qPos, vnum
			return -1, -1, 0

		def __FindSkillInQuickSlots(self, targetSkillVnum):
			for slotIdx in xrange(8):
				qType, qPos = player.GetLocalQuickSlot(slotIdx)
				if qType == player.SLOT_TYPE_SKILL:
					sIdx = player.GetSkillIndex(qPos)
					if sIdx == targetSkillVnum:
						return slotIdx, qPos
			return -1, -1

		def __GetQuickSlotNodeRect(self, localSlotIdx):
			nodes = getattr(self.controls, "slotNodes", [])
			if 0 <= localSlotIdx < len(nodes):
				node = nodes[localSlotIdx]
				if node and node.IsShow():
					gx, gy = node.GetGlobalPosition()
					gw = node.GetWidth()
					return (gx, gy, gw, gw)
			return None

		def __GetFirstAvailableQuickSlotIndex(self, preferRightSide=False):
			if preferRightSide:
				# Prefer rightmost QuickSlots (3, 2, 7, 6) so the slot is furthest to the right of the Inventory window
				for i in (3, 2, 7, 6, 1, 5, 0, 4):
					qType, _ = player.GetLocalQuickSlot(i)
					if qType == player.SLOT_TYPE_NONE:
						return i
			for i in xrange(8):
				qType, _ = player.GetLocalQuickSlot(i)
				if qType == player.SLOT_TYPE_NONE:
					return i
			return 3 if preferRightSide else 0

		def __ShiftInventoryLeftToUncoverQuickSlots(self):
			"""Moves the open Inventory & Equipment windows to the left so all 8 right-side QuickSlots are 100% uncovered."""
			inven = getattr(constInfo, "wndInventory", None)
			if not inven or not inven.IsShow():
				return
			sw = wndMgr.GetScreenWidth()
			sc = float(getattr(inven, "_mobileRenderScale", 1.65))
			scaledInvenW = int(inven.GetWidth() * sc)
			ix, iy = inven.GetGlobalPosition()
			maxSafeInvenX = max(180, sw - 345 - scaledInvenW)
			if ix > maxSafeInvenX + 6:
				inven.SetPosition(maxSafeInvenX, iy)
				if hasattr(inven, "OnMoveWindow"):
					inven.OnMoveWindow(maxSafeInvenX, iy)

		def __GetCharCloseBtnRect(self):
			wndChar = getattr(constInfo, "_g_wndCharacter", None)
			sw = wndMgr.GetScreenWidth()
			sh = wndMgr.GetScreenHeight()
			drawerW = max(480, int(sw * getattr(wndChar, "MOBILE_CHAR_DRAWER_WIDTH_RATIO", 0.56))) if wndChar else int(sw * 0.56)
			sidebarW = max(135, int(drawerW * getattr(wndChar, "MOBILE_CHAR_SIDEBAR_RATIO", 0.27))) if wndChar else 190
			return (12, sh - 48, max(114, sidebarW - 24), 34)

		def __EnsureCleanMobileStatModal(self, wndChar):
			"""Replaces the cluttered multi-number/multi-color stat confirmation popup in uicharacter with a clean, minimalist card."""
			if not wndChar:
				return
			if not getattr(self, "_cleanStatModal", None):
				from _weakref import proxy
				tutProxy = proxy(self)

				class _CleanMobileStatModal(ui.Window):
					DLG_W = 304
					DLG_H = 148
					STAT_INFO = {
						"HTH": ("«·ÕÌÊÌ…", "ht", getattr(player, "HT", getattr(player, "HTH", 13))),
						"INT": ("«·–ﬂ«¡",  "iq", getattr(player, "IQ", 15)),
						"STR": ("«·ﬁÊ…",   "st", getattr(player, "ST", 12)),
						"DEX": ("«·„‰«Ê—…", "dx", getattr(player, "DX", 14)),
					}

					def __init__(self):
						ui.Window.__init__(self, "TOP_MOST")
						self.SetWindowName("MobileHUDFixed")
						self.AddFlag("ltr")
						self.AddFlag("float")
						self.statKey = "STR"
						self.addCount = 1
						self.maxPoints = 1

						self.titleTxt = tutProxy._MobileTutorialWindow__MakeText("", 0xFFFFE082, self)
						self.countTxt = tutProxy._MobileTutorialWindow__MakeText("+1", 0xFFFFFFFF, self)
						self.btnMinusTxt = tutProxy._MobileTutorialWindow__MakeText("-", 0xFFE8E2D8, self)
						self.btnPlusTxt  = tutProxy._MobileTutorialWindow__MakeText("+", 0xFFE8E2D8, self)
						self.btnAllTxt   = tutProxy._MobileTutorialWindow__MakeText("«·ﬂ·", 0xFFFFE082, self)
						self.btnOkTxt    = tutProxy._MobileTutorialWindow__MakeText(" √ﬂÌœ", 0xFFE8F5E9, self)
						self.btnCanTxt   = tutProxy._MobileTutorialWindow__MakeText("≈·€«¡", 0xFFD6CEC2, self)
						self.Hide()

					def OpenForStat(self, statKey):
						rem = player.GetStatus(player.STAT) if hasattr(player, "STAT") else 0
						if rem <= 0:
							return
						self.statKey = statKey if statKey in self.STAT_INFO else "STR"
						self.maxPoints = max(1, int(rem))
						# Default to all available points (up to 90 cap) so the player can confirm in 1 tap!
						arName, _, statEnum = self.STAT_INFO[self.statKey]
						curVal = player.GetStatus(statEnum)
						maxAdd = max(1, min(self.maxPoints, max(1, 90 - curVal)))
						self.addCount = maxAdd
						self.titleTxt.SetText(" ÿÊÌ— %s" % arName)
						self.countTxt.SetText("+%d" % self.addCount)
						sw, sh = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
						self.SetSize(sw, sh)
						self.SetPosition(0, 0)
						self.Show()
						self.SetTop()

					def __GetBoxRect(self):
						sw, sh = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
						wc = getattr(constInfo, "_g_wndCharacter", None)
						drawerW = max(480, int(sw * getattr(wc, "MOBILE_CHAR_DRAWER_WIDTH_RATIO", 0.56))) if wc else int(sw * 0.56)
						sidebarW = max(135, int(drawerW * getattr(wc, "MOBILE_CHAR_SIDEBAR_RATIO", 0.27))) if wc else 190
						cx = sidebarW + (drawerW - sidebarW - self.DLG_W) / 2
						cy = max(70, (sh - self.DLG_H) / 2 - 20)
						return cx, cy, self.DLG_W, self.DLG_H

					def __ClearNativeCharStatModal(self):
						wc = getattr(constInfo, "_g_wndCharacter", None)
						if not wc or not hasattr(wc, "__dict__"):
							return
						for k in list(wc.__dict__.keys()):
							kl = k.lower()
							if ("stat" in kl or "status" in kl) and ("modal" in kl or "confirm" in kl or "popup" in kl or "pending" in kl or "dlg" in kl):
								val = wc.__dict__.get(k)
								if isinstance(val, (bool, int)):
									wc.__dict__[k] = False if isinstance(val, bool) else 0
								elif val is not None and not isinstance(val, ui.Window):
									wc.__dict__[k] = None
								elif isinstance(val, ui.Window) and val.IsShow():
									val.Hide()

					def __ApplyStatPoints(self):
						_, cmdArg, _ = self.STAT_INFO.get(self.statKey, ("«·ﬁÊ…", "st", player.ST))
						cnt = max(1, int(self.addCount))
						wc = getattr(constInfo, "_g_wndCharacter", None)
						sentBulk = False
						if wc:
							for mFunc in wc.__class__.__dict__.values():
								code = getattr(mFunc, "func_code", None)
								if not code:
									continue
								for c in getattr(code, "co_consts", ()):
									if isinstance(c, str) and "/stat" in c and "%d" in c:
										try:
											net.SendChatPacket(c % (cmdArg, cnt))
											sentBulk = True
											break
										except:
											pass
								if sentBulk:
									break
						if not sentBulk:
							cmdDict = getattr(wc, "statusPlusCommandDict", None) if wc else None
							baseCmd = cmdDict.get(self.statKey) if isinstance(cmdDict, dict) else ("/stat %s" % cmdArg)
							for _ in xrange(cnt):
								net.SendChatPacket(baseCmd)

					def OnMouseLeftButtonDown(self):
						return True

					def OnMouseLeftButtonUp(self):
						mx, my = wndMgr.GetMousePosition()
						bx, by, bw, bh = self.__GetBoxRect()
						if not (bx <= mx <= bx + bw and by <= my <= by + bh):
							self.__ClearNativeCharStatModal()
							self.Hide()
							return True

						rx, ry = mx - bx, my - by
						# Stepper row (y = 50..86)
						if 46 <= ry <= 88:
							if 24 <= rx <= 68: # [-]
								self.addCount = max(1, self.addCount - 1)
								self.countTxt.SetText("+%d" % self.addCount)
								return True
							elif 166 <= rx <= 210: # [+]
								self.addCount = min(self.maxPoints, self.addCount + 1)
								self.countTxt.SetText("+%d" % self.addCount)
								return True
							elif 220 <= rx <= 280: # [«·ﬂ·]
								self.addCount = self.maxPoints
								self.countTxt.SetText("+%d" % self.addCount)
								return True

						# Bottom buttons (y = 100..136)
						if 98 <= ry <= 140:
							if 20 <= rx <= 146: # [ √ﬂÌœ]
								self.__ApplyStatPoints()
								self.__ClearNativeCharStatModal()
								self.Hide()
								try:
									snd.PlaySound("sound/ui/click.wav")
								except:
									pass
								return True
							elif 158 <= rx <= 284: # [≈·€«¡]
								self.__ClearNativeCharStatModal()
								self.Hide()
								return True
						return True

					def OnRender(self):
						if not self.IsShow():
							return
						try:
							if mobileInput:
								mobileInput.EndWindowScale()
						except:
							pass
						self.__ClearNativeCharStatModal()
						sw, sh = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
						bx, by, bw, bh = self.__GetBoxRect()

						# Soft backdrop
						grp.SetColor(0x66000000)
						grp.RenderBar(0, 0, sw, sh)

						# Clean Dark-Brown & Gold Card
						grp.SetColor(0xF214110E)
						grp.RenderBar(bx, by, bw, bh)
						grp.SetColor(0xFFD6A34A)
						grp.RenderBox(bx, by, bw, bh)
						grp.SetColor(0xFF2E271E)
						grp.RenderBox(bx + 2, by + 2, bw - 4, bh - 4)

						tutProxy._MobileTutorialWindow__SetTextGlobalPos(self.titleTxt, self, bx + bw / 2, by + 22)

						# [-] button
						grp.SetColor(0xFF241F1A); grp.RenderBar(bx + 26, by + 52, 40, 32)
						grp.SetColor(0xFF6E5A3A); grp.RenderBox(bx + 26, by + 52, 40, 32)
						tutProxy._MobileTutorialWindow__SetTextGlobalPos(self.btnMinusTxt, self, bx + 46, by + 68)

						# Center count display
						grp.SetColor(0xFF100E0C); grp.RenderBar(bx + 72, by + 52, 88, 32)
						grp.SetColor(0xFF8C734B); grp.RenderBox(bx + 72, by + 52, 88, 32)
						tutProxy._MobileTutorialWindow__SetTextGlobalPos(self.countTxt, self, bx + 116, by + 68)

						# [+] button
						grp.SetColor(0xFF241F1A); grp.RenderBar(bx + 166, by + 52, 40, 32)
						grp.SetColor(0xFF6E5A3A); grp.RenderBox(bx + 166, by + 52, 40, 32)
						tutProxy._MobileTutorialWindow__SetTextGlobalPos(self.btnPlusTxt, self, bx + 186, by + 68)

						# [«·ﬂ·] button
						grp.SetColor(0xFF3A2D18); grp.RenderBar(bx + 216, by + 52, 62, 32)
						grp.SetColor(0xFFD6A34A); grp.RenderBox(bx + 216, by + 52, 62, 32)
						tutProxy._MobileTutorialWindow__SetTextGlobalPos(self.btnAllTxt, self, bx + 247, by + 68)

						# [ √ﬂÌœ] button
						grp.SetColor(0xFF1E3B24); grp.RenderBar(bx + 22, by + 100, 122, 34)
						grp.SetColor(0xFF56B86A); grp.RenderBox(bx + 22, by + 100, 122, 34)
						tutProxy._MobileTutorialWindow__SetTextGlobalPos(self.btnOkTxt, self, bx + 83, by + 117)

						# [≈·€«¡] button
						grp.SetColor(0xFF26211C); grp.RenderBar(bx + 160, by + 100, 122, 34)
						grp.SetColor(0xFF5C4E3C); grp.RenderBox(bx + 160, by + 100, 122, 34)
						tutProxy._MobileTutorialWindow__SetTextGlobalPos(self.btnCanTxt, self, bx + 221, by + 117)

				self._cleanStatModal = _CleanMobileStatModal()

			# Hook wndChar so tapping any of the 4 green [+] buttons opens _CleanMobileStatModal instead of the old complicated popup!
			if not getattr(wndChar, "_mobileCleanStatHooked", False):
				wndChar._mobileCleanStatHooked = True
				origDown = getattr(wndChar, "OnMouseLeftButtonDown", None)
				origUp   = getattr(wndChar, "OnMouseLeftButtonUp", None)
				statOrder = ("HTH", "INT", "STR", "DEX")
				statArNames = ("«·ÕÌÊÌ…", "«·–ﬂ«¡", "«·ﬁÊ…", "«·„‰«Ê—…")

				def _FindTappedStatKey():
					if not wndChar.IsShow() or wndChar.GetState() != "STATUS":
						return None
					if (player.GetStatus(player.STAT) if hasattr(player, "STAT") else 0) <= 0:
						return None
					mx, my = wndMgr.GetMousePosition()
					sw = wndMgr.GetScreenWidth()
					drawerW = max(480, int(sw * getattr(wndChar, "MOBILE_CHAR_DRAWER_WIDTH_RATIO", 0.56)))
					sidebarW = max(135, int(drawerW * getattr(wndChar, "MOBILE_CHAR_SIDEBAR_RATIO", 0.27)))
					if not (sidebarW + 10 <= mx <= sidebarW + 64):
						return None
					for idx, sKey in enumerate(statOrder):
						r = self.__GetMobileCharStatusPlusRect(sKey, statArNames[idx], idx)
						if r and (r[1] - 6 <= my <= r[1] + r[3] + 6):
							return sKey
					return None

				def _HookedDown(*a, **kw):
					sKey = _FindTappedStatKey()
					if sKey:
						wndChar._pendingCleanStatKey = sKey
						return True
					wndChar._pendingCleanStatKey = None
					if origDown:
						return origDown(*a, **kw)
					return True

				def _HookedUp(*a, **kw):
					pendKey = getattr(wndChar, "_pendingCleanStatKey", None)
					wndChar._pendingCleanStatKey = None
					if pendKey:
						self._cleanStatModal.OpenForStat(pendKey)
						return True
					if origUp:
						return origUp(*a, **kw)
					return True

				wndChar.OnMouseLeftButtonDown = _HookedDown
				wndChar.OnMouseLeftButtonUp = _HookedUp

				plusDict = getattr(wndChar, "statusPlusButtonDict", None)
				if isinstance(plusDict, dict):
					for sKey, btn in plusDict.items():
						if btn:
							btn.SetEvent(lambda k=sKey: self._cleanStatModal.OpenForStat(k))

		def __IsStatUpgradeModalOpen(self, wndChar):
			if getattr(self, "_cleanStatModal", None) and self._cleanStatModal.IsShow():
				return True
			if not wndChar or not wndChar.IsShow() or not hasattr(wndChar, "__dict__"):
				return False
			for k, val in wndChar.__dict__.items():
				kl = k.lower()
				if ("stat" in kl or "status" in kl) and ("modal" in kl or "confirm" in kl or "popup" in kl or "pending" in kl or "dlg" in kl):
					if isinstance(val, bool) and val:
						return True
					if isinstance(val, int) and val > 0:
						return True
					if isinstance(val, str) and len(val) > 0:
						return True
					if isinstance(val, ui.Window) and val.IsShow():
						return True
			return False

		def __GetAssignDialogCardRect(self, wantTab, matchPred):
			dlg = getattr(self.controls, "assignSlotDialog", None)
			if not dlg or not dlg.IsShow():
				return None
			if getattr(dlg, "activeTab", 1) != wantTab:
				dlg.activeTab = wantTab
				dlg.scrollPos = 0.0
				try:
					dlg._AssignCircleModal__CollectEntries()
					dlg._AssignCircleModal__RefreshVisibleCards()
				except:
					pass

			entries = getattr(dlg, "entries", [])
			targetIdx = -1
			for idx, ent in enumerate(entries):
				if matchPred(ent):
					targetIdx = idx
					break
			if targetIdx < 0:
				return None

			totalRows = (len(entries) + 1) / 2
			maxStartRow = max(0, totalRows - 3)
			startIdx = int(round(getattr(dlg, "scrollPos", 0.0) * maxStartRow)) * 2
			if targetIdx < startIdx or targetIdx >= startIdx + 6:
				if maxStartRow > 0:
					targetRow = targetIdx / 2
					dlg.scrollPos = max(0.0, min(1.0, float(targetRow) / float(maxStartRow)))
					try:
						dlg._AssignCircleModal__RefreshVisibleCards()
					except:
						pass
					startIdx = int(round(dlg.scrollPos * maxStartRow)) * 2

			visCardIdx = targetIdx - startIdx
			if 0 <= visCardIdx < 6:
				sw, sh = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
				dx = (sw - dlg.DLG_W) / 2
				dy = (sh - dlg.DLG_H) / 2
				cx = dx + 20 + (visCardIdx % 2) * 298
				cy = dy + 114 + (visCardIdx / 2) * 78
				return (cx, cy, 290, 70)
			return None

		def __IsLv2WildDogQuestAlreadyAccepted(self):
			try:
				import quest
				qCount = quest.GetQuestCount() if hasattr(quest, "GetQuestCount") else 0
				for i in xrange(qCount):
					res = quest.GetQuestData(i)
					if res and len(res) >= 4:
						cName = res[2]
						if cName and len(str(cName)) > 0:
							return True
			except:
				pass
			if self.__IsYoungHeroWeaponEquipped():
				return True
			heroSlot, _ = self.__FindInvenSlotByPredicate(lambda v, s: 21900 <= v <= 21979)
			if heroSlot >= 0:
				return True
			return False

		def __FindAndSpotlightQuestRow(self, mode="MAIN"):
			wndChar = getattr(constInfo, "_g_wndCharacter", None)
			if not wndChar or not wndChar.IsShow() or wndChar.GetState() != "QUEST":
				return None, False

			catGroup = getattr(wndChar, "questCategoryGroup", None)
			catDict = getattr(catGroup, "quest_category_dict", {}) if catGroup else {}
			targetQuestIdx = -1
			targetCatType = -1
			isConfirmed = False

			for qType, catObj in catDict.items():
				qDict = getattr(catObj, "quest_dict", {}) if catObj else {}
				for qIdx, qObj in qDict.items():
					qName = ""
					if getattr(qObj, "desc_list", None) and len(qObj.desc_list) > 0:
						qName = getattr(qObj.desc_list[0], "quest_text", "") or qObj.desc_list[0].contents_textline.GetText()
					isHeroQ = ("”·«Õ" in qName or "«·√»ÿ«·" in qName or "«·‘»«‰" in qName or "‘»Û«‰" in qName)
					isTrainQ = (" œ—Ì»" in qName or "«· œ—Ì»" in qName or "„Â«—" in qName)
					if mode == "HERO" and isHeroQ:
						targetQuestIdx = qIdx
						targetCatType = qType
						isConfirmed = qObj.IsConfirmed()
						break
					elif mode == "TRAINING" and isTrainQ:
						targetQuestIdx = qIdx
						targetCatType = qType
						isConfirmed = qObj.IsConfirmed()
						break
					elif mode == "MAIN" and not isHeroQ and not isTrainQ and qName:
						targetQuestIdx = qIdx
						targetCatType = qType
						isConfirmed = qObj.IsConfirmed()
						break
				if targetQuestIdx >= 0:
					break

			if targetQuestIdx < 0:
				return None, False

			if hasattr(wndChar, "mobileQuestCatOpen"):
				wndChar.mobileQuestCatOpen[targetCatType] = True

			try:
				rows = wndChar._CharacterWindow__BuildMobileQuestDisplayRows()
			except:
				rows = []

			sw = wndMgr.GetScreenWidth()
			drawerW = max(480, int(sw * getattr(wndChar, "MOBILE_CHAR_DRAWER_WIDTH_RATIO", 0.56)))
			sidebarW = max(135, int(drawerW * getattr(wndChar, "MOBILE_CHAR_SIDEBAR_RATIO", 0.27)))
			padX = sidebarW + 14
			rowW = (drawerW - sidebarW - 28) - 14

			# The quest list follows the finger (uimobilescroll.py): its rows sit at a scroll offset in
			# pixels. Bring the row into view (not while the finger moves the list) and point at it.
			scroll = None
			try:
				scroll = wndChar._CharacterWindow__MobileListScroll("QUEST")
				(viewTop, viewBottom, rowStep) = wndChar._CharacterWindow__MobileListView("QUEST", wndMgr.GetScreenHeight())
			except:
				scroll = None
			if scroll is not None:
				for rPos, rData in enumerate(rows):
					if rData.get("type") == "QUEST" and rData.get("quest_index") == targetQuestIdx:
						top = rPos * rowStep
						viewH = viewBottom - viewTop
						offset = scroll.Offset()
						if not scroll.IsTouched() and (top < offset or top + 32 > offset + viewH):
							maxOffset = max(0, len(rows) * rowStep - viewH)
							want = max(0, min(maxOffset, top - (viewH - 32) / 2))
							scroll.offset = float(want)
							scroll.velocity = 0.0
							offset = int(want)
						return (padX + 8, viewTop + top - offset, rowW - 8, 32), isConfirmed
				return None, isConfirmed

			# older character window: rows by a scroll fraction
			visCount = getattr(wndChar, "MOBILE_QUEST_ROW_COUNT", 12)
			maxStart = max(0, len(rows) - visCount)
			startIdx = int(round(getattr(wndChar, "mobileQuestScrollPos", 0.0) * maxStart))

			for rPos, rData in enumerate(rows):
				if rData.get("type") == "QUEST" and rData.get("quest_index") == targetQuestIdx:
					if rPos < startIdx or rPos >= startIdx + visCount:
						if maxStart > 0:
							wndChar.mobileQuestScrollPos = max(0.0, min(1.0, float(rPos) / float(maxStart)))
							startIdx = int(round(wndChar.mobileQuestScrollPos * maxStart))
					visIdx = rPos - startIdx
					if 0 <= visIdx < visCount:
						ry = 54 + visIdx * 36
						return (padX + 8, ry, rowW - 8, 32), isConfirmed
			return None, isConfirmed

		def __QuestRowTappedInStep(self):
			# A quest row of the character window was tapped since this step began. uicharacter.py
			# records every quest it opens from the list, so this does not depend on the quest letter
			# or its curtain being seen.
			last = getattr(constInfo, "_g_mobileLastQuestClick", None)
			if not last:
				return False
			try:
				return float(last[1]) >= float(self.stepEnterTime)
			except:
				return False

		def __StickSpotRect(self, jHalf):
			# Fixed stick: the stick itself. Floating stick: the place where the thumb rests in the left
			# part of the screen; nothing is pointed at while the player is already steering.
			c = self.controls
			if getattr(c, "joyFloating", False):
				try:
					if mobileInput and mobileInput.GetJoystickState()[0]:
						return None
				except:
					pass
			return (c.joyCenterX - jHalf, c.joyCenterY - jHalf, jHalf * 2, jHalf * 2)

		def __StickSpotCallout(self, text):
			if getattr(self.controls, "joyFloating", False):
				return "«÷€ÿ Ê«”Õ» ·· Õ—ﬂ"
			return text

		def __GetHiddenEquipToggleRect(self):
			# The equipment window can be hidden with the button under the bag (uiinventory.py). While
			# it is hidden, that button is where the player has to tap before equipping.
			inven = getattr(constInfo, "wndInventory", None)
			if not inven or not inven.IsShow():
				return None
			btn = getattr(inven, "_royalEquipBtn", None)
			eqWnd = getattr(inven, "wndMobileEquip", None)
			if not btn or not eqWnd or eqWnd.IsShow() or not btn.IsShow():
				return None
			sc = float(getattr(inven, "_mobileRenderScale", 1.65))
			ix, iy = inven.GetGlobalPosition()
			bx, by = btn.GetGlobalPosition()
			return (ix + int((bx - ix) * sc), iy + int((by - iy) * sc), int(btn.GetWidth() * sc), int(btn.GetHeight() * sc))

		def __ShowEquipToggleSpot(self, rect):
			self.dragFromRect = None
			self.dragToRect = None
			self.dragItemVnum = 0
			self.keywordText.SetText("«› Õ ‰«›–… «·„⁄œ« ")
			self.subActionText.SetText("«÷€ÿ “— «·„⁄œ«  √”›· «·ÕﬁÌ»…")
			self.spotRect = rect
			self.spotCallout = "«·„⁄œ« "
			self.secondaryRect = None
			self.secondaryCallout = ""

		def __GetTeacherVnumForJob(self, job):
			empire = net.GetEmpireID() if hasattr(net, "GetEmpireID") else 1
			if job == 4:
				if empire == 1: return 20400
				elif empire == 2: return 20401
				return 20402
			baseVnum = 20300 if empire == 1 else (20320 if empire == 2 else 20340)
			return baseVnum + max(0, min(3, job)) * 2

		def __GetMobileCharStatusPlusRect(self, statKey, statArName, rowIdx):
			"""Finds the exact green '[+]' upgrade button on the LEFT edge of the status row (calibrated to 237Untitled.png & 240Untitled.png)."""
			wndChar = getattr(constInfo, "_g_wndCharacter", None)
			if not wndChar or not wndChar.IsShow() or wndChar.GetState() != "STATUS":
				return None

			sw = wndMgr.GetScreenWidth()
			drawerW = max(480, int(sw * getattr(wndChar, "MOBILE_CHAR_DRAWER_WIDTH_RATIO", 0.56)))
			sidebarW = max(135, int(drawerW * getattr(wndChar, "MOBILE_CHAR_SIDEBAR_RATIO", 0.27)))
			btnX = sidebarW + 20

			# Match the Y position of the row's Arabic TextLine ("«·ÕÌÊÌ…", "«·–ﬂ«¡", "«·ﬁÊ…", "«·„‰«Ê—…") and anchor X to the green [+] button on the left!
			if hasattr(wndChar, "__dict__"):
				for val in wndChar.__dict__.values():
					if isinstance(val, (list, tuple)):
						for itemW in val:
							if isinstance(itemW, ui.TextLine) and itemW.IsShow():
								txt = (itemW.GetText() or "").strip()
								if txt == statArName or statArName in txt:
									_, ty = itemW.GetGlobalPosition()
									if 40 <= ty <= 340:
										return (btnX, ty - 5, 28, 26)

			# Fallback single-column 4-row vertical stack (HTH=0, INT=1, STR=2, DEX=3)
			return (btnX, 82 + rowIdx * 33, 28, 26)

		def __GetActiveSkillSlotState(self, primaryVnum, defaultPriOffset, secVnum, defaultSecOffset):
			"""Scans active skill slots (1..6 and 21..26) for the exact slot, 0..5 icon offset, and current level."""
			priLocalIdx = defaultPriOffset
			priGlobalSlot = 1 + defaultPriOffset
			secLocalIdx = defaultSecOffset
			priLv = 0
			otherUnlockedCount = 0
			totalPointsSpent = 0

			for baseSlot in (1, 21):
				for offset in xrange(6):
					sSlot = baseSlot + offset
					sIdx = player.GetSkillIndex(sSlot)
					if sIdx <= 0:
						continue
					sGrade = player.GetSkillGrade(sSlot)
					sLevel = player.GetSkillLevel(sSlot)
					effLv = (sGrade * 20 + sLevel) if sGrade > 0 else sLevel
					totalPointsSpent += effLv

					if sIdx == primaryVnum:
						priLocalIdx = offset
						priGlobalSlot = sSlot
						priLv = effLv
					else:
						if sIdx == secVnum:
							secLocalIdx = offset
						if effLv >= 1:
							otherUnlockedCount += 1

			return priLocalIdx, priGlobalSlot, secLocalIdx, priLv, otherUnlockedCount, totalPointsSpent

		def __GetMobileCharSkillIconAndPopupRect(self, targetSkillVnum, localSkillIdx, wantQuickSlotBtn=False):
			"""Returns (spotRect, isPopupBtnOpenForThisSkill) calibrated to the exact 38x38 5-column skill grid in 238Untitled.png & 239Untitled.png."""
			wndChar = getattr(constInfo, "_g_wndCharacter", None)
			if not wndChar or not wndChar.IsShow() or wndChar.GetState() != "SKILL":
				return None, False

			sw = wndMgr.GetScreenWidth()
			drawerW = max(480, int(sw * getattr(wndChar, "MOBILE_CHAR_DRAWER_WIDTH_RATIO", 0.56)))
			sidebarW = max(135, int(drawerW * getattr(wndChar, "MOBILE_CHAR_SIDEBAR_RATIO", 0.27)))

			# Exact 38x38 5-column active skill icon grid calibrated from 238Untitled.png & 239Untitled.png:
			# Col 0 starts at sidebarW + 20 with step dx = 96px; Row 0 starts at y = 74 with step dy = 48px
			col = localSkillIdx % 5
			row = localSkillIdx / 5
			iconX = sidebarW + 20 + col * 96
			iconY = 74 + row * 48
			iconRect = (iconX, iconY, 38, 38)
			iconCenterX = iconX + 19

			# Check if wndChar has the floating skill action popup (" ÿÊÌ—" on left / "··Œ«‰…" on right) open on THIS skill
			for selAttr in ("mobileSelectedSkillSlot", "selectedSkillSlot", "_mobilePopupSkillSlot", "mobilePopupSlot"):
				selVal = getattr(wndChar, selAttr, -1)
				if isinstance(selVal, int) and selVal >= 0:
					if (selVal == localSkillIdx) or ((selVal - 1) % 20 == localSkillIdx) or (player.GetSkillIndex(selVal) == targetSkillVnum):
						popX = max(sidebarW + 10, min(drawerW - 154, iconCenterX - 72))
						popY = iconY + 42
						if wantQuickSlotBtn:
							return (popX + 76, popY + 6, 62, 52), True
						else:
							return (popX + 6, popY + 6, 62, 52), True

			return iconRect, False

		# -----------------------------------------------------------------
		# Main State Machine
		# -----------------------------------------------------------------
		def OnUpdateTutorial(self):
			if not self.active:
				self.CheckAndStartOnLogin()
				return

			self.SetTop()
			now = app.GetTime()
			if now - self.lastPollTime < 0.06:
				return
			self.lastPollTime = now

			inven = getattr(constInfo, "wndInventory", None)
			invenOpen = bool(inven and inven.IsShow())
			itf = constInfo.GetInterfaceInstance() if hasattr(constInfo, "GetInterfaceInstance") else None
			wndChar = getattr(constInfo, "_g_wndCharacter", None) or (getattr(itf, "wndCharacter", None) if itf else None)
			if wndChar:
				constInfo._g_wndCharacter = wndChar
				try:
					self.__EnsureCleanMobileStatModal(wndChar)
				except:
					pass
			charOpen = bool(wndChar and wndChar.IsShow())
			if getattr(self, "_cleanStatModal", None) and self._cleanStatModal.IsShow():
				if not charOpen or wndChar.GetState() != "STATUS":
					self._cleanStatModal.Hide()
				else:
					self._cleanStatModal.SetTop()
			questOrCurtainOpen = self.__IsQuestCurtainActive()

			self.dragFromRect = None
			self.dragToRect = None
			self.dragItemVnum = 0
			self.showClassComparisonCard = False

			if questOrCurtainOpen:
				self.pillVisible = False
				self.__SetCpp3DFootsteps(False)
				self.guardDistText.Hide()
				if self.skipBtn and self.skipBtn.IsShow():
					self.skipBtn.Hide()
				if self.step == self.STEP_MEET_GUARD:
					self.missionLetterClicked = True
				elif self.step == self.STEP_SECOND_QUEST and (now - self.stepEnterTime) > 0.25:
					self.secondQuestDialogSeen = True
				elif self.step == self.STEP_LV5_SKILLS:
					self.lv5TrainingQuestClicked = True
				self.spotRect = None
				self.spotCallout = ""
				self.secondaryRect = None
				self.secondaryCallout = ""
				return

			self.pillVisible = True
			if self.skipBtn:
				if self.canSkipNow:
					if not self.skipBtn.IsShow():
						self.skipBtn.Show()
					self.skipBtn.SetTop()
				elif self.skipBtn.IsShow():
					self.skipBtn.Hide()

			# -------------------------------------------------------------
			# STEP 1: Open Inventory
			# -------------------------------------------------------------
			if self.step == self.STEP_OPEN_INVEN:
				if invenOpen:
					self.__SetStep(self.STEP_OPEN_CHEST)
					return
				self.__SetStepIcon("mark/m_top_inven_norm_v4.tga")
				self.keywordText.SetText("«› Õ «·ÕﬁÌ»…")
				self.subActionText.SetText("«÷€ÿ √ÌﬁÊ‰… «·ÕﬁÌ»… »«·√⁄·Ï")
				self.spotRect = self.__GetInvenButtonRect()
				self.spotCallout = "«·ÕﬁÌ»…"
				self.secondaryRect = None

			# -------------------------------------------------------------
			# STEP 2: Open Beginner Chest (50187 / 50212 / 50213)
			# -------------------------------------------------------------
			elif self.step == self.STEP_OPEN_CHEST:
				chestSlot, chestVnum = self.__FindBeginnerChestSlot()
				if chestSlot < 0:
					if not hasattr(self, "_chestOpenedTime") or self._chestOpenedTime <= 0.0:
						self._chestOpenedTime = now
					if (now - self._chestOpenedTime) >= 0.45:
						self._chestOpenedTime = 0.0
						self.__SetStep(self.STEP_EQUIP_STARTER)
					return
				self._chestOpenedTime = 0.0

				try:
					item.SelectItem(chestVnum)
					self.__SetStepIcon(item.GetIconImageFileName())
				except:
					self.__SetStepIcon("mark/m_tt_chest_norm.tga")

				if not invenOpen:
					self.keywordText.SetText("’‰œÊﬁ «·»œ«Ì…")
					self.subActionText.SetText("«› Õ «·ÕﬁÌ»… ·› Õ «·’‰œÊﬁ")
					self.spotRect = self.__GetInvenButtonRect()
					self.spotCallout = "«·ÕﬁÌ»…"
					self.secondaryRect = None
				else:
					ttUseRect = self.__GetOpenTooltipUseButtonRect()
					if ttUseRect:
						self.__SetStepIcon("mark/m_tt_use_norm.tga")
						self.keywordText.SetText("«› Õ «·’‰œÊﬁ")
						self.subActionText.SetText("«÷€ÿ “— «·«” Œœ«„ «·„Õœœ")
						self.spotRect = ttUseRect
						self.spotCallout = "› Õ «·’‰œÊﬁ"
						self.secondaryRect = self.__GetScaledInvenSlotRect(chestSlot)
						self.secondaryCallout = ""
					else:
						self.keywordText.SetText("’‰œÊﬁ «·»œ«Ì…")
						self.subActionText.SetText("«÷€ÿ ⁄·Ï «·’‰œÊﬁ «·„Õœœ")
						self.spotRect = self.__GetScaledInvenSlotRect(chestSlot)
						self.spotCallout = "«÷€ÿ Â‰«"
						self.secondaryRect = None

			# -------------------------------------------------------------
			# STEP 3: Equip Starter Weapon, Armor, Helmet & Shield
			# -------------------------------------------------------------
			elif self.step == self.STEP_EQUIP_STARTER:
				hasWep, hasBody, hasHelm, _ = self.__GetEquippedGearState()
				nextSlot, nextVnum, itemCallout, eqKey, eqCallout = self.__FindNextStarterGearToEquip()

				if nextSlot < 0 and hasWep and (now - self.stepEnterTime) > 0.5:
					self.monsterCutsceneTriggered = False
					self.__SetStep(self.STEP_KILL_AND_LOOT)
					return

				if nextVnum > 0:
					try:
						item.SelectItem(nextVnum)
						self.__SetStepIcon(item.GetIconImageFileName())
					except:
						self.__SetStepIcon("mark/m_tt_use_norm.tga")
				else:
					self.__SetStepIcon("mark/m_tt_use_norm.tga")

				if not invenOpen:
					self.keywordText.SetText(" ÃÂÌ“ «·⁄ «œ")
					self.subActionText.SetText("«› Õ «·ÕﬁÌ»… ·«— œ«¡ ⁄ «œﬂ")
					self.spotRect = self.__GetInvenButtonRect()
					self.spotCallout = "«·ÕﬁÌ»…"
					self.secondaryRect = None
				else:
					bagRect = self.__GetScaledInvenSlotRect(nextSlot) if nextSlot >= 0 else None
					eqSlotRect = self.__GetTargetEquipSlotRect(eqKey, nextVnum) if eqKey else None
					isHoldingItem = bool(mouseModule.mouseController.isAttached() and mouseModule.mouseController.GetAttachedType() == player.SLOT_TYPE_INVENTORY)

					self.dragFromRect = bagRect
					self.dragToRect = eqSlotRect
					self.dragItemVnum = nextVnum

					if isHoldingItem and eqSlotRect:
						self.keywordText.SetText("√›·  ›Ì %s" % (eqCallout or "«·⁄ «œ"))
						self.subActionText.SetText("÷⁄ «·ﬁÿ⁄… ›Ì «·Œ«‰… «·„Õœœ…")
						self.spotRect = eqSlotRect
						self.spotCallout = "√›·  Â‰«"
						self.secondaryRect = bagRect
						self.secondaryCallout = ""
					else:
						self.keywordText.SetText("«— œˆ: %s" % (eqCallout or "«·⁄ «œ"))
						self.subActionText.SetText("«”Õ» «·ﬁÿ⁄… ≈·Ï ‰«›–… «·⁄ «œ")
						self.spotRect = bagRect
						self.spotCallout = itemCallout or "«”Õ» <<"
						self.secondaryRect = eqSlotRect
						self.secondaryCallout = eqCallout or "«·⁄ «œ"

					eqToggleRect = self.__GetHiddenEquipToggleRect() if (eqKey and not isHoldingItem) else None
					if eqToggleRect:
						self.__ShowEquipToggleSpot(eqToggleRect)

			# -------------------------------------------------------------
			# STEP 4: 3s Monster Close-Up Scene + 3D Footsteps to Monsters + Level Up to Lv 2 + Loot
			# -------------------------------------------------------------
			elif self.step == self.STEP_KILL_AND_LOOT:
				curExp = unsigned32(player.GetStatus(player.EXP))
				nextExp = max(1, unsigned32(player.GetStatus(player.NEXT_EXP)))
				curLv = player.GetStatus(player.LEVEL)

				if invenOpen:
					self.__SetCpp3DFootsteps(False)
					self.__SetStepIcon("mark/m_tt_close_norm.tga")
					self.keywordText.SetText("√€·ﬁ «·ÕﬁÌ»…")
					self.subActionText.SetText("«÷€ÿ (X) ·—ƒÌ… «·ÊÕÊ‘ Ê«·ﬁ «·")
					self.spotRect = self.__GetInvenCloseBtnRect()
					self.spotCallout = "≈€·«ﬁ"
					self.secondaryRect = None
					return

				if not self.monsterCutsceneTriggered and curLv < 2:
					self.monsterCutsceneTriggered = True
					self.__SetCpp3DFootsteps(True, 101)
					if mobileInput and hasattr(mobileInput, "StartMonsterPreviewScene"):
						try:
							mobileInput.StartMonsterPreviewScene(101, 3.2)
						except:
							pass

				isCutsceneRunning = False
				if mobileInput and hasattr(mobileInput, "IsMonsterPreviewSceneActive"):
					try:
						isCutsceneRunning = bool(mobileInput.IsMonsterPreviewSceneActive())
					except:
						isCutsceneRunning = False

				if curLv < 2:
					nearEnemyVid = 0
					if mobileInput and hasattr(mobileInput, "FindNearestEnemyVID"):
						try:
							nearEnemyVid = mobileInput.FindNearestEnemyVID(1200.0, 0)
						except:
							nearEnemyVid = 0

					self.__SetCpp3DFootsteps(nearEnemyVid == 0, 101)

					expPct = min(99, int((float(curExp) / float(nextExp)) * 100.0))
					self.__SetStepIcon("mark/m_btn_auto_norm_v6.tga")
					self.keywordText.SetText(" ﬁœ„ ··„” ÊÏ 2 (%d%%)" % expPct)
					if isCutsceneRunning:
						self.subActionText.SetText("Â–Â ÂÌ «·ÊÕÊ‘! « »⁄ «·„”«— Êﬁ« ·Â«")
						self.spotRect = None
						self.secondaryRect = None
						return

					if nearEnemyVid == 0:
						self.subActionText.SetText("« »⁄ «·„”«— «·–Â»Ì ‰ÕÊ «·ÊÕÊ‘")
						jScale = getattr(self.controls, "joyScale", 1.2)
						jHalf = int(74 * jScale)
						self.spotRect = self.__StickSpotRect(jHalf)
						self.spotCallout = self.__StickSpotCallout(" ﬁœ„ ··ÊÕÊ‘")
						self.secondaryRect = None
					else:
						self.subActionText.SetText("Õœœ ÊÕ‘« ÊÂ«Ã„ »“— «·”Ì›")
						if getattr(self.controls, "btnAttack", None) and self.controls.btnAttack.IsShow():
							ax, ay = self.controls.btnAttack.GetGlobalPosition()
							aw = self.controls.btnAttack.GetWidth()
							self.spotRect = (ax, ay, aw, aw)
							self.spotCallout = "«·ÂÃÊ„"
						if getattr(self.controls, "btnTargetLock", None) and self.controls.btnTargetLock.IsShow():
							tx, ty = self.controls.btnTargetLock.GetGlobalPosition()
							tw = self.controls.btnTargetLock.GetWidth()
							self.secondaryRect = (tx, ty, tw, tw)
							self.secondaryCallout = " ÕœÌœ ÊÕ‘"
				else:
					self.__SetCpp3DFootsteps(False)
					if getattr(self.controls, "isLootHeld", False) or (getattr(self.controls, "btnLoot", None) and self.controls.btnLoot.isPressed):
						self.lootCompleted = True
					if self.lootCompleted:
						self.__SetStep(self.STEP_RIDE_HORSE)
						return
					self.__SetStepIcon("mark/m_btn_loot_norm_v3.tga")
					self.keywordText.SetText("«· ﬁ«ÿ «·€‰«∆„")
					self.subActionText.SetText("«÷€ÿ “— «·Ìœ ·«· ﬁ«ÿ «·√œÊ« ")
					if getattr(self.controls, "btnLoot", None) and self.controls.btnLoot.IsShow():
						lx, ly = self.controls.btnLoot.GetGlobalPosition()
						lw = self.controls.btnLoot.GetWidth()
						self.spotRect = (lx, ly, lw, lw)
						self.spotCallout = "«· ﬁ«ÿ"
					self.secondaryRect = None

			# -------------------------------------------------------------
			# STEP 5: Ride Horse / Mount Button
			# -------------------------------------------------------------
			elif self.step == self.STEP_RIDE_HORSE:
				if player.IsMountingHorse() or (getattr(self.controls, "btnMount", None) and self.controls.btnMount.isPressed):
					self.mountButtonTapped = True
				if self.mountButtonTapped:
					self.__SetStep(self.STEP_MEET_GUARD)
					return

				self.__SetStepIcon("mark/m_btn_mount_norm_v3.tga")
				self.keywordText.SetText("—ﬂÊ» «·Õ’«‰")
				self.subActionText.SetText("«÷€ÿ “— «·Õ’«‰ ·· ‰ﬁ· »”—⁄…")
				if getattr(self.controls, "btnMount", None) and self.controls.btnMount.IsShow():
					mx, my = self.controls.btnMount.GetGlobalPosition()
					mw = self.controls.btnMount.GetWidth()
					self.spotRect = (mx, my, mw, mw)
					self.spotCallout = "«·Õ’«‰"
				self.secondaryRect = None

			# -------------------------------------------------------------
			# STEP 6: First Mission & 3D Golden Footsteps to City Guard (20354)
			# -------------------------------------------------------------
			elif self.step == self.STEP_MEET_GUARD:
				self.__SetStepIcon("mark/m_btn_quest_norm_v6.tga")

				tVid = player.GetTargetVID() if hasattr(player, "GetTargetVID") else 0
				if tVid > 0 and chr.HasInstance(tVid) and chr.IsNPC(tVid):
					vnum = getattr(chr, "GetVirtualNumber", lambda v: 0)(tVid) or getattr(chr, "GetRace", lambda v: 0)(tVid)
					npcName = chr.GetNameByVID(tVid) if hasattr(chr, "GetNameByVID") else ""
					if vnum == 20354 or "Õ«—”" in npcName:
						self.cityGuardTargeted = True
						self.missionLetterClicked = True

				if self.cityGuardTargeted and not questOrCurtainOpen:
					self.__SetCpp3DFootsteps(False)
					self.guardDistText.Hide()
					self.secondQuestDialogSeen = False
					if hasattr(player, "SetTarget"):
						try:
							player.SetTarget(0)
						except:
							pass
					self.__SetStep(self.STEP_SECOND_QUEST)
					return

				if not self.missionLetterClicked and self.__QuestRowTappedInStep():
					self.missionLetterClicked = True

				if not self.missionLetterClicked:
					self.__SetCpp3DFootsteps(False)
					self.guardDistText.Hide()
					if invenOpen:
						self.keywordText.SetText("«·„Â„… «·√Ê·Ï")
						self.subActionText.SetText("√€·ﬁ «·ÕﬁÌ»… ·› Õ «·„Â«„")
						self.spotRect = self.__GetInvenCloseBtnRect()
						self.spotCallout = "≈€·«ﬁ"
					elif charOpen and wndChar.GetState() == "QUEST":
						qRect, _ = self.__FindAndSpotlightQuestRow("MAIN")
						if not qRect:
							self.missionLetterClicked = True
						else:
							if mobileInput and hasattr(mobileInput, "IsRectTouchHeld") and mobileInput.IsRectTouchHeld(qRect[0], qRect[1], qRect[2], qRect[3]):
								self.missionLetterClicked = True
							self.keywordText.SetText(" ›⁄Ì· «·„Â„… «·√Ê·Ï")
							self.subActionText.SetText("«÷€ÿ ⁄·Ï („—Õ»« »ﬂ ›Ì „« Ì‰2)")
							self.spotRect = qRect
							self.spotCallout = "«÷€ÿ Â‰«"
					elif charOpen:
						self.keywordText.SetText("ﬁ”„ «·„Â«„")
						self.subActionText.SetText("«÷€ÿ  »ÊÌ» («·„Â«„) »«·Ì”«—")
						self.spotRect = (12, 132 + 3 * 42, 114, 36)
						self.spotCallout = "«·„Â«„"
					else:
						self.keywordText.SetText("”Ã· «·„Â«„")
						self.subActionText.SetText("«÷€ÿ “— «·„Â«„ »«·Ì”«—")
						self.spotRect = self.__GetQuestOpenButtonRect()
						self.spotCallout = "«·„Â«„"
				else:
					if charOpen:
						self.__SetCpp3DFootsteps(False)
						self.guardDistText.Hide()
						self.keywordText.SetText("ﬁ«»· Õ«—” «·„œÌ‰…")
						self.subActionText.SetText("√€·ﬁ «·‰«›–… Ê« »⁄ «·„”«—")
						self.spotRect = self.__GetCharCloseBtnRect()
						self.spotCallout = "≈€·«ﬁ"
						self.secondaryRect = None
					else:
						self.__SetCpp3DFootsteps(True, 20354)
						distSuffix = ""
						if mobileInput and hasattr(mobileInput, "GetTutorialGuideInfo"):
							try:
								hasT, _, _, distM, _, _, _ = mobileInput.GetTutorialGuideInfo()
								if hasT and distM > 0:
									distSuffix = " (%d„)" % int(distM)
							except:
								pass
						self.keywordText.SetText("ﬁ«»· «·Õ«—”%s" % distSuffix)
						self.subActionText.SetText("« »⁄ «·„”«— «·–Â»Ì ··Õ«—”")
						jScale = getattr(self.controls, "joyScale", 1.2)
						jHalf = int(74 * jScale)
						self.spotRect = self.__StickSpotRect(jHalf)
						self.spotCallout = self.__StickSpotCallout("«· Õ—ﬂ")
						self.secondaryRect = None

			# -------------------------------------------------------------
			# STEP 7: Accept 2nd Quest („Â„… ’Ìœ «·ﬂ·«» «·»—Ì…) from City Guard (20354)
			# -------------------------------------------------------------
			elif self.step == self.STEP_SECOND_QUEST:
				self.__SetStepIcon("mark/m_btn_quest_norm_v6.tga")

				if (self.secondQuestDialogSeen or self.__IsLv2WildDogQuestAlreadyAccepted()) and not questOrCurtainOpen:
					self.__SetCpp3DFootsteps(False)
					self.guardDistText.Hide()
					self.__SetStep(self.STEP_HERO_WEAPON)
					return

				if invenOpen:
					self.__SetCpp3DFootsteps(False)
					self.guardDistText.Hide()
					self.keywordText.SetText("„Â„… «·„” ÊÏ 2")
					self.subActionText.SetText("√€·ﬁ «·ÕﬁÌ»… Ê ÕœÀ ··Õ«—”")
					self.spotRect = self.__GetInvenCloseBtnRect()
					self.spotCallout = "≈€·«ﬁ"
					self.secondaryRect = None
				elif charOpen:
					self.__SetCpp3DFootsteps(False)
					self.guardDistText.Hide()
					self.keywordText.SetText("„Â„… «·„” ÊÏ 2")
					self.subActionText.SetText("√€·ﬁ «·‰«›–… Ê«÷€ÿ ⁄·Ï «·Õ«—”")
					self.spotRect = self.__GetCharCloseBtnRect()
					self.spotCallout = "≈€·«ﬁ"
					self.secondaryRect = None
				else:
					self.__SetCpp3DFootsteps(True, 20354)
					sw, sh = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
					hasT, _, _, distM, gsx, gsy, _ = (0, 0.0, 0.0, 0, -1, -1, 0)
					if mobileInput and hasattr(mobileInput, "GetTutorialGuideInfo"):
						try:
							hasT, _, _, distM, gsx, gsy, _ = mobileInput.GetTutorialGuideInfo()
						except:
							pass

					self.keywordText.SetText("«” ·„ «·„Â„… 2")
					self.subActionText.SetText("«÷€ÿ ⁄·Ï Õ«—” «·„œÌ‰…")

					if hasT and distM <= 18 and 60 <= gsx <= sw - 60 and 70 <= gsy <= sh - 60:
						self.spotRect = (gsx - 42, gsy - 20, 84, 96)
						self.spotCallout = "Õ«—” «·„œÌ‰…"
						self.secondaryRect = None
					else:
						jScale = getattr(self.controls, "joyScale", 1.2)
						jHalf = int(74 * jScale)
						self.spotRect = self.__StickSpotRect(jHalf)
						self.spotCallout = self.__StickSpotCallout(" ﬁœ„ ··Õ«—”")
						self.secondaryRect = None

			# -------------------------------------------------------------
			# STEP 8: Claim Young Hero Weapon & Equip It
			# -------------------------------------------------------------
			elif self.step == self.STEP_HERO_WEAPON:
				self.__SetCpp3DFootsteps(False)
				self.guardDistText.Hide()

				if self.__IsYoungHeroWeaponEquipped():
					self.capeCutsceneTriggered = False
					self.__SetStep(self.STEP_USE_CAPE)
					return

				heroSlot, heroVnum = self.__FindInvenSlotByPredicate(lambda v, s: 21900 <= v <= 21979)

				if heroSlot < 0:
					self.__SetStepIcon("mark/m_btn_quest_norm_v6.tga")
					if charOpen and wndChar.GetState() == "QUEST":
						qRect, _ = self.__FindAndSpotlightQuestRow("HERO")
						if qRect:
							self.keywordText.SetText("”·«Õ «·√»ÿ«·")
							self.subActionText.SetText("«÷€ÿ (”·«Õ «·√»ÿ«· «·‘»«‰)")
							self.spotRect = qRect
							self.spotCallout = "«” ·«„ «·”·«Õ"
							self.secondaryRect = None
						elif (now - self.stepEnterTime) > 2.0:
							self.capeCutsceneTriggered = False
							self.__SetStep(self.STEP_USE_CAPE)
							return
					elif invenOpen:
						self.keywordText.SetText("”·«Õ «·√»ÿ«·")
						self.subActionText.SetText("√€·ﬁ «·ÕﬁÌ»… Ê«› Õ «·„Â«„")
						self.spotRect = self.__GetInvenCloseBtnRect()
						self.spotCallout = "≈€·«ﬁ"
					else:
						self.keywordText.SetText("”·«Õ «·√»ÿ«·")
						self.subActionText.SetText("«÷€ÿ “— «·„Â«„ ·«” ·«„ ”·«Õﬂ")
						self.spotRect = self.__GetQuestOpenButtonRect()
						self.spotCallout = "«·„Â«„"
				else:
					try:
						item.SelectItem(heroVnum)
						self.__SetStepIcon(item.GetIconImageFileName())
					except:
						self.__SetStepIcon("mark/m_tt_use_norm.tga")

					if charOpen:
						self.keywordText.SetText("«— œˆ ”·«Õ «·√»ÿ«·")
						self.subActionText.SetText("√€·ﬁ «·‰«›–… Ê«› Õ «·ÕﬁÌ»…")
						self.spotRect = self.__GetCharCloseBtnRect()
						self.spotCallout = "≈€·«ﬁ"
					elif not invenOpen:
						self.keywordText.SetText("«— œˆ ”·«Õ «·√»ÿ«·")
						self.subActionText.SetText("«› Õ «·ÕﬁÌ»… ·«— œ«¡ «·”·«Õ")
						self.spotRect = self.__GetInvenButtonRect()
						self.spotCallout = "«·ÕﬁÌ»…"
					else:
						bagRect = self.__GetScaledInvenSlotRect(heroSlot)
						eqSlotRect = self.__GetTargetEquipSlotRect("WEAPON", heroVnum)
						isHoldingHero = bool(mouseModule.mouseController.isAttached() and mouseModule.mouseController.GetAttachedType() == player.SLOT_TYPE_INVENTORY)

						self.dragFromRect = bagRect
						self.dragToRect = eqSlotRect
						self.dragItemVnum = heroVnum

						if isHoldingHero and eqSlotRect:
							self.keywordText.SetText("÷⁄ «·”·«Õ »«·⁄ «œ")
							self.subActionText.SetText("√›·  «·”·«Õ ›Ì Œ«‰… «·”·«Õ")
							self.spotRect = eqSlotRect
							self.spotCallout = "√›·  Â‰«"
							self.secondaryRect = bagRect
							self.secondaryCallout = ""
						else:
							self.keywordText.SetText("«— œˆ ”·«Õ «·√»ÿ«·")
							self.subActionText.SetText("«”Õ» «·”·«Õ ≈·Ï ‰«›–… «·⁄ «œ")
							self.spotRect = bagRect
							self.spotCallout = "«”Õ» «·”·«Õ <<"
							self.secondaryRect = eqSlotRect
							self.secondaryCallout = "Œ«‰… «·”·«Õ"

						eqToggleRect = self.__GetHiddenEquipToggleRect() if not isHoldingHero else None
						if eqToggleRect:
							self.__ShowEquipToggleSpot(eqToggleRect)

			# -------------------------------------------------------------
			# STEP 9: Put Bravery Capes in QuickSlot (Auto-Move Inventory Left) -> Go Near Monsters (No Footsteps + 3s Close-Up Scene) -> Use Cape
			# -------------------------------------------------------------
			elif self.step == self.STEP_USE_CAPE:
				self.__SetCpp3DFootsteps(False)
				self.guardDistText.Hide()
				capeQsIdx, capeInvenPos, capeQsVnum = self.__FindCapeInQuickSlots()

				if capeQsIdx < 0:
					bagCapeSlot, bagCapeVnum = self.__FindInvenSlotByPredicate(self.__IsBraveryCapeVnum)
					if bagCapeSlot < 0:
						if (now - self.stepEnterTime) > 1.5:
							self.__SetStep(self.STEP_LV5_SKILLS)
						return

					try:
						item.SelectItem(bagCapeVnum)
						self.__SetStepIcon(item.GetIconImageFileName())
					except:
						self.__SetStepIcon("mark/m_top_inven_norm_v4.tga")

					targetQsIdx = self.__GetFirstAvailableQuickSlotIndex(preferRightSide=True)
					qsRect = self.__GetQuickSlotNodeRect(targetQsIdx)
					assignDlg = getattr(self.controls, "assignSlotDialog", None)

					if assignDlg and assignDlg.IsShow():
						self.keywordText.SetText("⁄»«¡… «·‘Ã«⁄…")
						self.subActionText.SetText("«Œ — «·⁄»«¡… „‰ «·ﬁ«∆„…")
						self.spotRect = self.__GetAssignDialogCardRect(1, lambda ent: self.__IsBraveryCapeVnum(ent.get("id", 0)))
						self.spotCallout = "«Œ — «·⁄»«¡…"
						self.secondaryRect = None
					elif invenOpen:
						# Auto-shift Inventory to the left first so the player can clearly see the QuickSlots on the right!
						self.__ShiftInventoryLeftToUncoverQuickSlots()
						bagRect = self.__GetScaledInvenSlotRect(bagCapeSlot)
						isHoldingCape = bool(mouseModule.mouseController.isAttached() and mouseModule.mouseController.GetAttachedType() == player.SLOT_TYPE_INVENTORY)
						self.dragFromRect = bagRect
						self.dragToRect = qsRect
						self.dragItemVnum = bagCapeVnum

						if isHoldingCape and qsRect:
							self.keywordText.SetText("√›·  ›Ì «·Œ«‰…")
							self.subActionText.SetText("÷⁄ «·⁄»«¡… »«·Œ«‰… «·”—Ì⁄…")
							self.spotRect = qsRect
							self.spotCallout = "√›·  Â‰«"
							self.secondaryRect = bagRect
							self.secondaryCallout = ""
						else:
							self.keywordText.SetText("⁄»«¡… «·‘Ã«⁄…")
							self.subActionText.SetText("«”Õ» «·⁄»«¡… ··Œ«‰… «·”—Ì⁄…")
							self.spotRect = bagRect
							self.spotCallout = "«”Õ» ··Œ«‰… <<"
							self.secondaryRect = qsRect
							self.secondaryCallout = "Œ«‰… ”—Ì⁄…"
					else:
						self.keywordText.SetText("⁄»«¡… «·‘Ã«⁄…")
						self.subActionText.SetText("«÷€ÿ (+) · ⁄ÌÌ‰ «·⁄»«¡…")
						self.spotRect = qsRect
						self.spotCallout = " ⁄ÌÌ‰ «·⁄»«¡…"
						self.secondaryRect = self.__GetInvenButtonRect()
						self.secondaryCallout = "«·ÕﬁÌ»…"
				else:
					try:
						item.SelectItem(capeQsVnum)
						self.__SetStepIcon(item.GetIconImageFileName())
					except:
						self.__SetStepIcon("mark/m_btn_auto_norm_v6.tga")

					curCapeCnt = player.GetItemCount(capeInvenPos)
					if self.capeInitialCount < 0 or curCapeCnt > self.capeInitialCount:
						self.capeInitialCount = curCapeCnt

					if invenOpen:
						self.keywordText.SetText("√€·ﬁ «·ÕﬁÌ»…")
						self.subActionText.SetText("«÷€ÿ (X) ·· ÊÃÂ ··ÊÕÊ‘")
						self.spotRect = self.__GetInvenCloseBtnRect()
						self.spotCallout = "≈€·«ﬁ"
						self.secondaryRect = None
						return

					qsRect = self.__GetQuickSlotNodeRect(capeQsIdx)
					nearEnemyVid = 0
					if mobileInput and hasattr(mobileInput, "FindNearestEnemyVID"):
						try:
							nearEnemyVid = mobileInput.FindNearestEnemyVID(1400.0, 0)
						except:
							nearEnemyVid = 0

					isNearMonsters = bool(nearEnemyVid > 0)

					# Trigger the 3-second close-up camera scene on the monsters once as soon as the player gets close to them!
					if isNearMonsters and not getattr(self, "capeCutsceneTriggered", False):
						self.capeCutsceneTriggered = True
						if mobileInput and hasattr(mobileInput, "StartMonsterPreviewScene"):
							try:
								mobileInput.StartMonsterPreviewScene(101, 3.0)
							except:
								pass

					isCutsceneRunning = False
					if mobileInput and hasattr(mobileInput, "IsMonsterPreviewSceneActive"):
						try:
							isCutsceneRunning = bool(mobileInput.IsMonsterPreviewSceneActive())
						except:
							isCutsceneRunning = False

					if curCapeCnt < self.capeInitialCount:
						if isNearMonsters:
							self.__SetStep(self.STEP_LV5_SKILLS)
							return
						self.capeInitialCount = curCapeCnt

					if isNearMonsters and not isCutsceneRunning and qsRect and mobileInput and hasattr(mobileInput, "IsRectTouchHeld"):
						if mobileInput.IsRectTouchHeld(qsRect[0], qsRect[1], qsRect[2], qsRect[3]):
							self.__SetStep(self.STEP_LV5_SKILLS)
							return

					if isCutsceneRunning:
						self.keywordText.SetText("„‰ÿﬁ… «·ÊÕÊ‘")
						self.subActionText.SetText("«” ⁄œ · ›⁄Ì· ⁄»«¡… «·‘Ã«⁄…!")
						self.spotRect = None
						self.secondaryRect = None
					elif not isNearMonsters:
						self.keywordText.SetText("«ﬁ —» „‰ «·ÊÕÊ‘")
						self.subActionText.SetText(" Õ—ﬂ ‰ÕÊ „Ã„Ê⁄… ÊÕÊ‘ · Ã—»… «·⁄»«¡…")
						jScale = getattr(self.controls, "joyScale", 1.2)
						jHalf = int(74 * jScale)
						self.spotRect = self.__StickSpotRect(jHalf)
						self.spotCallout = self.__StickSpotCallout("«· Õ—ﬂ")
						self.secondaryRect = qsRect
						self.secondaryCallout = "«·⁄»«¡…"
					else:
						self.keywordText.SetText("›⁄¯· ⁄»«¡… «·‘Ã«⁄…")
						self.subActionText.SetText("«÷€ÿ «·⁄»«¡… ·Ã–» «·ÊÕÊ‘")
						self.spotRect = qsRect
						self.spotCallout = "«” Œœ„ «·⁄»«¡…"
						self.secondaryRect = None

			# -------------------------------------------------------------
			# STEP 10: Hidden Until Lv 5 -> (Optional: Status Points if Unspent) -> Choose Class -> Upgrade Skill -> Add to QuickSlot -> Dismount -> Try Skill
			# -------------------------------------------------------------
			elif self.step == self.STEP_LV5_SKILLS:
				curLv = player.GetStatus(player.LEVEL)
				if curLv >= 10:
					self.__SetStep(self.STEP_LV10_ENCHANT)
					return

				if curLv < 5:
					self.pillVisible = False
					self.spotRect = None
					self.spotCallout = ""
					self.secondaryRect = None
					self.secondaryCallout = ""
					self.__SetCpp3DFootsteps(False)
					self.guardDistText.Hide()
					if self.skipBtn and self.skipBtn.IsShow():
						self.skipBtn.Hide()
					return

				race = net.GetMainActorRace() if hasattr(net, "GetMainActorRace") else player.GetRace()
				job = chr.RaceToJob(race) if hasattr(chr, "RaceToJob") else 0
				skillGroup = net.GetMainActorSkillGroup() if hasattr(net, "GetMainActorSkillGroup") else 0

				remStatPts = player.GetStatus(player.STAT) if hasattr(player, "STAT") else 0
				if not self.lv5StatCheckDone:
					self.lv5StatCheckDone = True
					self.lv5NeedsStatTutorial = (remStatPts >= 12)
				if remStatPts <= 0:
					self.lv5NeedsStatTutorial = False

				# Phase 10-Stat: Guide player to spend status points ONLY IF they didn't spend any at Level 5
				if self.lv5NeedsStatTutorial and remStatPts > 0:
					self.__SetCpp3DFootsteps(False)
					self.guardDistText.Hide()
					# Hide tutorial spotlight & pill while the confirmation modal is open!
					if self.__IsStatUpgradeModalOpen(wndChar):
						self.pillVisible = False
						self.spotRect = None
						self.spotCallout = ""
						self.secondaryRect = None
						self.secondaryCallout = ""
						if self.skipBtn and self.skipBtn.IsShow():
							self.skipBtn.Hide()
						return

					self.__SetStepIcon("mark/m_top_char_norm_v4.tga")
					statKey, statArName, statRowIdx = self.JOB_STAT_GUIDE.get(job, ("STR", "«·ﬁÊ…", 2))

					if not charOpen:
						self.keywordText.SetText("ÿÊ¯— ‰ﬁ«ÿ «·Ê÷⁄ (%s)" % statArName)
						self.subActionText.SetText("«› Õ «·‘Œ’Ì… · Ê“Ì⁄ ‰ﬁ«ÿﬂ")
						self.spotRect = self.__GetCharButtonRect()
						self.spotCallout = "«·‘Œ’Ì…"
						self.secondaryRect = None
					elif wndChar.GetState() != "STATUS":
						self.keywordText.SetText("ﬁ”„ «·‘Œ’Ì… (%s)" % statArName)
						self.subActionText.SetText("«› Õ  »ÊÌ» «·‘Œ’Ì… · Ê“Ì⁄ «·‰ﬁ«ÿ")
						self.spotRect = (12, 132 + 0 * 42, 114, 36)
						self.spotCallout = "«·‘Œ’Ì…"
						self.secondaryRect = None
					else:
						self.keywordText.SetText("«—›⁄: %s („ »ﬁÌ %d)" % (statArName, remStatPts))
						self.subActionText.SetText("«÷€ÿ (+) ·—›⁄ (%s) ·‘Œ’Ì ﬂ" % statArName)
						self.spotRect = self.__GetMobileCharStatusPlusRect(statKey, statArName, statRowIdx)
						self.spotCallout = "+ %s" % statArName
						self.secondaryRect = None
					return

				# Phase 10A: Choose Class from Skill Teachers
				if skillGroup == 0:
					self.__SetStepIcon("mark/m_btn_quest_norm_v6.tga")
					teacherVnum = self.__GetTeacherVnumForJob(job)

					if not self.lv5TrainingQuestClicked and self.__QuestRowTappedInStep():
						self.lv5TrainingQuestClicked = True

					if not self.lv5TrainingQuestClicked:
						self.__SetCpp3DFootsteps(False)
						self.guardDistText.Hide()
						if charOpen and wndChar.GetState() == "QUEST":
							qRect, _ = self.__FindAndSpotlightQuestRow("TRAINING")
							if not qRect:
								self.lv5TrainingQuestClicked = True
							else:
								if mobileInput and hasattr(mobileInput, "IsRectTouchHeld") and mobileInput.IsRectTouchHeld(qRect[0], qRect[1], qRect[2], qRect[3]):
									self.lv5TrainingQuestClicked = True
								self.keywordText.SetText(" œ—Ì» «·„Â«—« ")
								self.subActionText.SetText("«÷€ÿ „Â„… («· œ—Ì»)")
								self.spotRect = qRect
								self.spotCallout = "«· œ—Ì»"
								self.secondaryRect = None
						elif charOpen:
							self.keywordText.SetText("ﬁ”„ «·„Â«„")
							self.subActionText.SetText("«÷€ÿ  »ÊÌ» («·„Â«„) »«·Ì”«—")
							self.spotRect = (12, 132 + 3 * 42, 114, 36)
							self.spotCallout = "«·„Â«„"
							self.secondaryRect = None
						else:
							self.keywordText.SetText("„Â«—«  «·„” ÊÏ 5")
							self.subActionText.SetText("«› Õ «·„Â«„ · ›⁄Ì· «· œ—Ì»")
							self.spotRect = self.__GetQuestOpenButtonRect()
							self.spotCallout = "«·„Â«„"
							self.secondaryRect = None
					else:
						if charOpen:
							self.__SetCpp3DFootsteps(False)
							self.guardDistText.Hide()
							self.keywordText.SetText("„œ—»Ê «·„Â«—« ")
							self.subActionText.SetText("√€·ﬁ «·‰«›–… Ê« »⁄ «·„”«—")
							self.spotRect = (12, wndMgr.GetScreenHeight() - 48, 114, 34)
							self.spotCallout = "≈€·«ﬁ"
							self.secondaryRect = None
						else:
							self.__SetCpp3DFootsteps(True, teacherVnum)
							self.spotRect = None
							self.spotCallout = ""
							self.secondaryRect = None
							self.secondaryCallout = ""

							if job == 4:
								self.showClassComparisonCard = False
								self.keywordText.SetText("„œ—» «·€—Ì“…")
								self.subActionText.SetText("« »⁄ «·„”«— · ›⁄Ì· „Â«—« ﬂ")
							else:
								self.showClassComparisonCard = True
								c1Str, c2Str = self.CLASS_CHOICE_INFO.get(job, self.CLASS_CHOICE_INFO[0])
								self.class1DescText.SetText(c1Str)
								self.class2DescText.SetText(c2Str)
								self.keywordText.SetText("«Œ —  Œ’’ „Â«—« ﬂ")
								self.subActionText.SetText("« »⁄ «·„”«— Ê ÕœÀ ··„œ—»")

				# Phase 10B / 10C / 10D: Class Chosen -> Upgrade Primary Skill -> Add to QuickSlot -> Dismount -> Try Skill
				else:
					self.showClassComparisonCard = False
					guideTuple = self.CLASS_SKILL_UPGRADE_GUIDE.get((job, skillGroup)) or self.CLASS_SKILL_UPGRADE_GUIDE.get((job, 1)) or self.CLASS_SKILL_UPGRADE_GUIDE[(0, 1)]
					clsName, priVnum, defPriOff, priName, secVnum, defSecOff, secName, needEnemyTarget = guideTuple

					try:
						livePriName = skill.GetSkillName(priVnum)
						if livePriName:
							priName = livePriName
						liveSecName = skill.GetSkillName(secVnum)
						if liveSecName:
							secName = liveSecName
					except:
						pass

					priLocalIdx, priGlobalSlot, secLocalIdx, priLv, otherUnlockedCount, totalPointsSpent = self.__GetActiveSkillSlotState(priVnum, defPriOff, secVnum, defSecOff)
					remSkillPts = player.GetStatus(player.SKILL_ACTIVE) if hasattr(player, "SKILL_ACTIVE") else 0

					if (priLv >= 2 and otherUnlockedCount >= 1) or (priLv >= 1 and remSkillPts <= 0) or totalPointsSpent >= 4:
						self.lv5SkillUpgraded = True

					# Phase 10B: Upgrade Primary Skill + 1 Point in Secondary Skill
					if not self.lv5SkillUpgraded:
						self.__SetCpp3DFootsteps(False)
						self.guardDistText.Hide()
						self.__SetStepIcon("mark/m_top_char_norm_v4.tga")
						if not charOpen:
							self.keywordText.SetText("ÿÊ¯—: %s" % priName)
							self.subActionText.SetText("«› Õ «·‘Œ’Ì… · ÿÊÌ— „Â«— ﬂ")
							self.spotRect = self.__GetCharButtonRect()
							self.spotCallout = "«·‘Œ’Ì…"
							self.secondaryRect = None
						elif wndChar.GetState() != "SKILL":
							self.keywordText.SetText("ﬁ”„ «·„Â«—« ")
							self.subActionText.SetText("«› Õ  »ÊÌ» «·„Â«—« ")
							self.spotRect = (12, 132 + 1 * 42, 114, 36)
							self.spotCallout = "«·„Â«—« "
							self.secondaryRect = None
						else:
							if priLv >= 1 and otherUnlockedCount == 0 and remSkillPts > 0:
								rectSec, isPopSec = self.__GetMobileCharSkillIconAndPopupRect(secVnum, secLocalIdx, False)
								self.keywordText.SetText("‰ﬁÿ… ›Ì: %s" % secName)
								self.subActionText.SetText("«÷€ÿ ( ÿÊÌ— +)" if isPopSec else "«÷€ÿ √ÌﬁÊ‰… (%s)" % secName)
								self.spotRect = rectSec
								self.spotCallout = " ÿÊÌ— +" if isPopSec else secName
								self.secondaryRect = None
							else:
								rectPri, isPopPri = self.__GetMobileCharSkillIconAndPopupRect(priVnum, priLocalIdx, False)
								self.keywordText.SetText("ÿÊ¯—: %s" % priName)
								self.subActionText.SetText("«÷€ÿ ( ÿÊÌ— +)" if isPopPri else "«÷€ÿ √ÌﬁÊ‰… (%s)" % priName)
								self.spotRect = rectPri
								self.spotCallout = " ÿÊÌ— +" if isPopPri else priName
								self.secondaryRect = None
						return

					# Phase 10C: Add Upgraded Primary Skill to a QuickSlot (either via '··Œ«‰…' popup button in SKILL tab or '+' QuickSlot)
					skillQsIdx, skillQsPos = self.__FindSkillInQuickSlots(priVnum)
					if skillQsIdx < 0:
						self.__SetCpp3DFootsteps(False)
						self.guardDistText.Hide()
						self.__SetStepIcon("mark/m_top_char_norm_v4.tga")
						if charOpen and wndChar.GetState() == "SKILL":
							rectQsBtn, isPopOpen = self.__GetMobileCharSkillIconAndPopupRect(priVnum, priLocalIdx, True)
							self.keywordText.SetText("√÷› ··Œ«‰…: %s" % priName)
							self.subActionText.SetText("«÷€ÿ (··Œ«‰…)" if isPopOpen else "«÷€ÿ (%s) À„ (··Œ«‰…)" % priName)
							self.spotRect = rectQsBtn
							self.spotCallout = "··Œ«‰…" if isPopOpen else priName
							self.secondaryRect = None
							return
						elif charOpen:
							self.keywordText.SetText("√€·ﬁ «·‰«›–…")
							self.subActionText.SetText("· ⁄ÌÌ‰ (%s) »«·Œ«‰… «·”—Ì⁄…" % priName)
							self.spotRect = (12, wndMgr.GetScreenHeight() - 48, 114, 34)
							self.spotCallout = "≈€·«ﬁ"
							self.secondaryRect = None
							return

						assignDlg = getattr(self.controls, "assignSlotDialog", None)
						targetQsIdx = self.__GetFirstAvailableQuickSlotIndex()
						qsRect = self.__GetQuickSlotNodeRect(targetQsIdx)

						if assignDlg and assignDlg.IsShow():
							self.keywordText.SetText("«Œ —: %s" % priName)
							self.subActionText.SetText("«÷€ÿ «·„Â«—… ·≈÷«› Â« ··Œ«‰…")
							self.spotRect = self.__GetAssignDialogCardRect(0, lambda ent: ent.get("kind") == "SKILL" and ent.get("id") == priVnum)
							self.spotCallout = priName
							self.secondaryRect = None
						else:
							self.keywordText.SetText("√÷›: %s" % priName)
							self.subActionText.SetText("«÷€ÿ (+) · ⁄ÌÌ‰ „Â«— ﬂ")
							self.spotRect = qsRect
							self.spotCallout = "≈÷«›… „Â«—…"
							self.secondaryRect = None
						return

					# Phase 10D: Dismount Horse (Must Be Under Horse!) & Try the Active Skill (with Monster Target if required!)
					if charOpen:
						self.__SetCpp3DFootsteps(False)
						self.guardDistText.Hide()
						self.keywordText.SetText("√€·ﬁ «·‰«›–…")
						self.subActionText.SetText("· Ã—»… „Â«—… (%s)" % priName)
						self.spotRect = (12, wndMgr.GetScreenHeight() - 48, 114, 34)
						self.spotCallout = "≈€·«ﬁ"
						self.secondaryRect = None
						return

					if player.IsMountingHorse():
						self.__SetCpp3DFootsteps(False)
						self.guardDistText.Hide()
						self.__SetStepIcon("mark/m_btn_mount_norm_v3.tga")
						self.keywordText.SetText("«‰“· „‰ «·Õ’«‰ √Ê·«")
						self.subActionText.SetText("·« Ì„ﬂ‰  ›⁄Ì· «·„Â«—… ›Êﬁ «·Õ’«‰")
						if getattr(self.controls, "btnMount", None) and self.controls.btnMount.IsShow():
							mx, my = self.controls.btnMount.GetGlobalPosition()
							mw = self.controls.btnMount.GetWidth()
							self.spotRect = (mx, my, mw, mw)
							self.spotCallout = "‰“Ê· „‰ «·Õ’«‰"
						self.secondaryRect = None
						return

					isCool = bool(player.IsSkillCoolTime(skillQsPos)) if hasattr(player, "IsSkillCoolTime") else False
					isAct  = bool(player.IsSkillActive(skillQsPos)) if hasattr(player, "IsSkillActive") else False
					if isCool or isAct:
						self.__SetCpp3DFootsteps(False)
						self.guardDistText.Hide()
						self.__SetStep(self.STEP_LV10_ENCHANT)
						return

					qsRect = self.__GetQuickSlotNodeRect(skillQsIdx)

					# If the skill requires a monster target (e.g. ﬂ„Ì‰, ”Â„ ‰«—, “∆Ì—  ‰Ì‰, ≈” œ⁄«¡ «·»—ﬁ), guide player to a monster first!
					if needEnemyTarget:
						nearEnemyVid = 0
						if mobileInput and hasattr(mobileInput, "FindNearestEnemyVID"):
							try:
								nearEnemyVid = mobileInput.FindNearestEnemyVID(1400.0, 0)
							except:
								nearEnemyVid = 0

						if nearEnemyVid <= 0:
							self.__SetCpp3DFootsteps(True, 101)
							self.__SetStepIcon("mark/m_btn_auto_norm_v6.tga")
							self.keywordText.SetText("«ﬁ —» „‰ ÊÕ‘ · Ã—»… (%s)" % priName)
							self.subActionText.SetText("« »⁄ «·„”«— ··ÊÕÊ‘ · ‰›Ì– «·„Â«—…")
							jScale = getattr(self.controls, "joyScale", 1.2)
							jHalf = int(74 * jScale)
							self.spotRect = self.__StickSpotRect(jHalf)
							self.spotCallout = self.__StickSpotCallout(" ﬁœ„ ··ÊÕÊ‘")
							self.secondaryRect = qsRect
							self.secondaryCallout = priName
							return

						self.__SetCpp3DFootsteps(False)
						self.guardDistText.Hide()
						tVid = player.GetTargetVID() if hasattr(player, "GetTargetVID") else 0
						if tVid <= 0 or not chr.HasInstance(tVid) or not chr.IsEnemy(tVid):
							try:
								player.SetTarget(nearEnemyVid)
							except:
								pass

						self.__SetStepIcon("mark/m_btn_auto_norm_v6.tga")
						self.keywordText.SetText("«” Œœ„ (%s) ⁄·Ï «·ÊÕ‘" % priName)
						self.subActionText.SetText("«÷€ÿ Œ«‰… «·„Â«—… ·„Â«Ã„… «·ÊÕ‘")
						self.spotRect = qsRect
						self.spotCallout = "›⁄¯·: %s" % priName
						if getattr(self.controls, "btnTargetLock", None) and self.controls.btnTargetLock.IsShow():
							tx, ty = self.controls.btnTargetLock.GetGlobalPosition()
							tw = self.controls.btnTargetLock.GetWidth()
							self.secondaryRect = (tx, ty, tw, tw)
							self.secondaryCallout = " ÕœÌœ ÊÕ‘"
						else:
							self.secondaryRect = None
						return

					# Self-buff / toggle skill (no monster target required)
					self.__SetCpp3DFootsteps(False)
					self.guardDistText.Hide()
					if qsRect and mobileInput and hasattr(mobileInput, "IsRectTouchHeld"):
						if mobileInput.IsRectTouchHeld(qsRect[0], qsRect[1], qsRect[2], qsRect[3]):
							self.__SetStep(self.STEP_LV10_ENCHANT)
							return

					self.__SetStepIcon("mark/m_btn_auto_norm_v6.tga")
					self.keywordText.SetText("Ã—¯» „Â«— ﬂ: %s" % priName)
					self.subActionText.SetText("«÷€ÿ Œ«‰… «·„Â«—… · ›⁄Ì·Â«")
					self.spotRect = qsRect
					self.spotCallout = "›⁄¯·: %s" % priName
					self.secondaryRect = None

			# -------------------------------------------------------------
			# STEP 11 (FINAL): Hidden Until Lv 10 -> Open 50188 -> Unequip Worn Armor -> Consume All 76024 -> Use 76023 Once
			# -------------------------------------------------------------
			elif self.step == self.STEP_LV10_ENCHANT:
				self.__SetCpp3DFootsteps(False)
				self.guardDistText.Hide()
				curLv = player.GetStatus(player.LEVEL)

				if curLv < 10:
					self.pillVisible = False
					self.spotRect = None
					self.spotCallout = ""
					self.secondaryRect = None
					self.secondaryCallout = ""
					if self.skipBtn and self.skipBtn.IsShow():
						self.skipBtn.Hide()
					return

				box10Slot, _ = self.__FindInvenSlotByPredicate(lambda v, s: v == self.LV10_CHEST_VNUM)
				if box10Slot >= 0:
					self.lv10ChestOpenedTime = 0.0
					try:
						item.SelectItem(self.LV10_CHEST_VNUM)
						self.__SetStepIcon(item.GetIconImageFileName())
					except:
						self.__SetStepIcon("mark/m_tt_chest_norm.tga")

					if not invenOpen:
						self.keywordText.SetText("’‰œÊﬁ  ·„Ì– 2")
						self.subActionText.SetText("«› Õ «·ÕﬁÌ»… ·› Õ ’‰œÊﬁ „10")
						self.spotRect = self.__GetInvenButtonRect()
						self.spotCallout = "«·ÕﬁÌ»…"
						self.secondaryRect = None
					else:
						ttUseRect = self.__GetOpenTooltipUseButtonRect()
						if ttUseRect:
							self.__SetStepIcon("mark/m_tt_use_norm.tga")
							self.keywordText.SetText("«› Õ ’‰œÊﬁ  ·„Ì– 2")
							self.subActionText.SetText("«÷€ÿ “— «·«” Œœ«„ «·„Õœœ")
							self.spotRect = ttUseRect
							self.spotCallout = "› Õ «·’‰œÊﬁ"
							self.secondaryRect = self.__GetScaledInvenSlotRect(box10Slot)
							self.secondaryCallout = ""
						else:
							self.keywordText.SetText("’‰œÊﬁ  ·„Ì– 2")
							self.subActionText.SetText("«÷€ÿ ⁄·Ï «·’‰œÊﬁ «·„Õœœ")
							self.spotRect = self.__GetScaledInvenSlotRect(box10Slot)
							self.spotCallout = "’‰œÊﬁ  ·„Ì– 2"
							self.secondaryRect = None
					return

				if self.lv10ChestOpenedTime <= 0.0:
					self.lv10ChestOpenedTime = now
				if (now - self.lv10ChestOpenedTime) < 0.45:
					return

				armorSlot, armorVnum, armorRect, isArmorEquipped = self.__FindPlayerArmorForGreenEnchant()
				addSlot, _ = self.__FindInvenSlotByPredicate(lambda v, s: v == self.GREEN_ADD_VNUM)
				chgSlot, _ = self.__FindInvenSlotByPredicate(lambda v, s: v == self.GREEN_CHANGE_VNUM)

				if isArmorEquipped and (addSlot >= 0 or chgSlot >= 0):
					try:
						item.SelectItem(armorVnum)
						self.__SetStepIcon(item.GetIconImageFileName())
					except:
						self.__SetStepIcon("mark/m_tt_use_norm.tga")

					if not invenOpen:
						self.keywordText.SetText("”Õ— «·œ—⁄ «·√Œ÷—")
						self.subActionText.SetText("«› Õ «·ÕﬁÌ»… ·”Õ— œ—⁄ﬂ")
						self.spotRect = self.__GetInvenButtonRect()
						self.spotCallout = "«·ÕﬁÌ»…"
						self.secondaryRect = None
					else:
						ttUseRect = self.__GetOpenTooltipUseButtonRect()
						if ttUseRect:
							self.__SetStepIcon("mark/m_tt_use_norm.tga")
							self.keywordText.SetText("«Œ·⁄ «·œ—⁄ ·”Õ—Â")
							self.subActionText.SetText("«÷€ÿ “— «·«” Œœ«„ ·Œ·⁄ «·œ—⁄")
							self.spotRect = ttUseRect
							self.spotCallout = "Œ·⁄ «·œ—⁄"
							self.secondaryRect = armorRect
							self.secondaryCallout = ""
						else:
							self.keywordText.SetText("«Œ·⁄ œ—⁄ﬂ ·”Õ—Â")
							self.subActionText.SetText("«÷€ÿ ⁄·Ï œ—⁄ﬂ «·Õ«·Ì ·Œ·⁄Â")
							self.spotRect = armorRect
							self.spotCallout = "œ—⁄ﬂ «·Õ«·Ì"
							self.secondaryRect = None
							if not armorRect:
								eqToggleRect = self.__GetHiddenEquipToggleRect()
								if eqToggleRect:
									self.__ShowEquipToggleSpot(eqToggleRect)
					return

				if addSlot >= 0:
					self.lv10Initial76023Count = player.GetItemCountByVnum(self.GREEN_CHANGE_VNUM) if hasattr(player, "GetItemCountByVnum") else (player.GetItemCount(chgSlot) if chgSlot >= 0 else 0)
					remAddCnt = player.GetItemCountByVnum(self.GREEN_ADD_VNUM) if hasattr(player, "GetItemCountByVnum") else player.GetItemCount(addSlot)

					try:
						item.SelectItem(self.GREEN_ADD_VNUM)
						self.__SetStepIcon(item.GetIconImageFileName())
					except:
						self.__SetStepIcon("mark/m_tt_use_norm.tga")

					if not invenOpen:
						self.keywordText.SetText("ﬁÊ… Œ÷—«¡ („ »ﬁÌ %d)" % max(1, remAddCnt))
						self.subActionText.SetText("«› Õ «·ÕﬁÌ»… ·≈÷«›… «·„„Ì“« ")
						self.spotRect = self.__GetInvenButtonRect()
						self.spotCallout = "«·ÕﬁÌ»…"
						self.secondaryRect = None
					else:
						addRect = self.__GetScaledInvenSlotRect(addSlot)
						isHoldingAdd = bool(mouseModule.mouseController.isAttached() and mouseModule.mouseController.GetAttachedType() == player.SLOT_TYPE_INVENTORY and mouseModule.mouseController.GetAttachedItemIndex() == self.GREEN_ADD_VNUM)

						self.dragFromRect = addRect
						self.dragToRect = armorRect
						self.dragItemVnum = self.GREEN_ADD_VNUM

						if isHoldingAdd and armorRect:
							self.keywordText.SetText("√›·  ›Êﬁ «·œ—⁄ (%d)" % max(1, remAddCnt))
							self.subActionText.SetText("√›·  (ﬁÊ… Œ÷—«¡) ›Êﬁ œ—⁄ﬂ")
							self.spotRect = armorRect
							self.spotCallout = "√›·  ›Êﬁ «·œ—⁄"
							self.secondaryRect = addRect
							self.secondaryCallout = ""
						else:
							self.keywordText.SetText("ﬁÊ… Œ÷—«¡ („ »ﬁÌ %d)" % max(1, remAddCnt))
							self.subActionText.SetText("«”Õ» ﬂ· (ﬁÊ… Œ÷—«¡) ·œ—⁄ﬂ")
							self.spotRect = addRect
							self.spotCallout = "«”Õ» ··œ—⁄ <<"
							self.secondaryRect = armorRect
							self.secondaryCallout = "œ—⁄ﬂ"
					return

				curChgCnt = player.GetItemCountByVnum(self.GREEN_CHANGE_VNUM) if hasattr(player, "GetItemCountByVnum") else (player.GetItemCount(chgSlot) if chgSlot >= 0 else 0)
				if self.lv10Initial76023Count < 0:
					self.lv10Initial76023Count = curChgCnt

				if chgSlot < 0 or curChgCnt <= 0 or (self.lv10Initial76023Count > 0 and curChgCnt < self.lv10Initial76023Count):
					cfg = LoadMobileUIConfig()
					if int(cfg.get("emailBound", 0)) == 0 and int(cfg.get("emailWarnSkipped", 0)) == 0:
						self.__SetStep(self.STEP_LV20_EMAIL)
					else:
						self.CompleteAndClose()
					return

				try:
					item.SelectItem(self.GREEN_CHANGE_VNUM)
					self.__SetStepIcon(item.GetIconImageFileName())
				except:
					self.__SetStepIcon("mark/m_tt_use_norm.tga")

				if not invenOpen:
					self.keywordText.SetText("”Õ— √Œ÷— ( €ÌÌ— «·„„Ì“« )")
					self.subActionText.SetText("«› Õ «·ÕﬁÌ»… ·”Õ— œ—⁄ﬂ")
					self.spotRect = self.__GetInvenButtonRect()
					self.spotCallout = "«·ÕﬁÌ»…"
					self.secondaryRect = None
				else:
					chgRect = self.__GetScaledInvenSlotRect(chgSlot)
					isHoldingChg = bool(mouseModule.mouseController.isAttached() and mouseModule.mouseController.GetAttachedType() == player.SLOT_TYPE_INVENTORY and mouseModule.mouseController.GetAttachedItemIndex() == self.GREEN_CHANGE_VNUM)

					self.dragFromRect = chgRect
					self.dragToRect = armorRect
					self.dragItemVnum = self.GREEN_CHANGE_VNUM

					if isHoldingChg and armorRect:
						self.keywordText.SetText("√›·  (”Õ— √Œ÷—) ··œ—⁄")
						self.subActionText.SetText("√›· Â ›Êﬁ œ—⁄ﬂ · €ÌÌ— „„Ì“« Â")
						self.spotRect = armorRect
						self.spotCallout = "√›·  ›Êﬁ «·œ—⁄"
						self.secondaryRect = chgRect
						self.secondaryCallout = ""
					else:
						self.keywordText.SetText("«” Œœ„ (”Õ— √Œ÷—) „—…")
						self.subActionText.SetText("«”Õ» (”Õ— √Œ÷—) ›Êﬁ œ—⁄ﬂ")
						self.spotRect = chgRect
						self.spotCallout = "«”Õ» ”Õ— √Œ÷— <<"
						self.secondaryRect = armorRect
						self.secondaryCallout = "œ—⁄ﬂ"

			# -------------------------------------------------------------
			# STEP 12: Hidden Until Lv 20 -> Skippable Account Email Protection Warning
			# -------------------------------------------------------------
			elif self.step == self.STEP_LV20_EMAIL:
				self.__SetCpp3DFootsteps(False)
				self.guardDistText.Hide()
				cfg = LoadMobileUIConfig()
				if int(cfg.get("emailBound", 0)) != 0 or int(cfg.get("emailWarnSkipped", 0)) != 0:
					self.CompleteAndClose()
					return

				curLv = player.GetStatus(player.LEVEL)
				if curLv < 20:
					self.pillVisible = False
					self.spotRect = None
					self.spotCallout = ""
					self.secondaryRect = None
					self.secondaryCallout = ""
					if self.skipBtn and self.skipBtn.IsShow():
						self.skipBtn.Hide()
					return

				self.canSkipNow = True
				if self.skipBtn and not self.skipBtn.IsShow():
					self.skipBtn.Show()
					self.skipBtn.SetTop()

				self.__SetStepIcon("mark/m_top_sys_norm_v4.tga")
				self.keywordText.SetText("Õ„«Ì… Õ”«»ﬂ („20)")
				self.subActionText.SetText("«—»ÿ »—Ìœﬂ «·≈·ﬂ —Ê‰Ì „‰ «·≈⁄œ«œ«  √Ê  Œÿ¯Û")
				self.spotRect = self.__GetInvenButtonRect()
				if getattr(self.controls, "topMenuBar", None) and getattr(self.controls.topMenuBar, "btnSys", None) and self.controls.topMenuBar.btnSys.IsShow():
					bSys = self.controls.topMenuBar.btnSys
					gx, gy = bSys.GetGlobalPosition()
					self.spotRect = (gx, gy, bSys.GetWidth(), bSys.GetHeight())
				self.spotCallout = "—»ÿ «·»—Ìœ"
				self.secondaryRect = None

		# -----------------------------------------------------------------
		# Rendering (Compact Left-Docked Pill Below HP Status HUD)
		# -----------------------------------------------------------------
		def _RenderSkipBtn(self):
			if not self.skipBtn.IsShow():
				return
			try:
				if mobileInput:
					mobileInput.EndWindowScale()
			except:
				pass
			sx, sy = self.skipBtn.GetGlobalPosition()
			sw, sh = self.skipBtn.GetWidth(), self.skipBtn.GetHeight()
			grp.SetColor(0x99321414)
			grp.RenderBar(sx, sy, sw, sh)
			grp.SetColor(0xCCE55353)
			grp.RenderBox(sx, sy, sw, sh)
			self.__SetTextGlobalPos(self.skipBtnText, self.skipBtn, sx + sw / 2, sy + sh / 2)

		def __DrawBouncingArrow(self, tx, ty, tw, th, pulse):
			sw, sh = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
			bounce = int(math.sin(app.GetTime() * 7.5) * 6.0)
			cx = tx + tw / 2
			cy = ty + th / 2

			grp.SetColor(grp.GenerateColor(1.0, 0.86, 0.22, 0.88 + 0.12 * pulse))
			if ty > 110:
				tipY = ty - 6 + bounce
				for i in xrange(12):
					grp.RenderBar(cx - i, tipY - i, i * 2 + 1, 1)
				grp.RenderBar(cx - 3, tipY - 22, 7, 10)
			elif ty + th < sh - 110:
				tipY = ty + th + 6 - bounce
				for i in xrange(12):
					grp.RenderBar(cx - i, tipY + i, i * 2 + 1, 1)
				grp.RenderBar(cx - 3, tipY + 12, 7, 10)
			else:
				tipX = tx - 6 + bounce
				for i in xrange(12):
					grp.RenderBar(tipX - i, cy - i, 1, i * 2 + 1)
				grp.RenderBar(tipX - 22, cy - 3, 10, 7)

		def __RenderCalloutTag(self, rect, textStr, textWidget, borderCol, bgCol, sw, sh):
			if not rect or not textStr:
				textWidget.Hide()
				return
			tx, ty, tw, th = rect
			textWidget.SetText(textStr)
			textWidget.Show()
			twText, _ = textWidget.GetTextSize()
			tagW = max(72, twText + 18)
			tagH = 22
			tagX = max(8, min(sw - tagW - 8, tx + (tw - tagW) / 2))
			if ty > 110:
				tagY = max(52, ty - tagH - 30)
			else:
				tagY = min(sh - tagH - 8, ty + th + 28)

			grp.SetColor(bgCol)
			grp.RenderBar(tagX, tagY, tagW, tagH)
			grp.SetColor(borderCol)
			grp.RenderBox(tagX, tagY, tagW, tagH)
			self.__SetTextGlobalPos(textWidget, self, tagX + tagW / 2, tagY + tagH / 2)

		def __UpdateAndRenderDragItemGhost(self):
			if (not self.pillVisible or not self.dragFromRect or not self.dragToRect or
				self.dragItemVnum <= 0 or mouseModule.mouseController.isAttached()):
				if self.dragGhostIcon.IsShow():
					self.dragGhostIcon.Hide()
				return

			inven = getattr(constInfo, "wndInventory", None)
			sc = float(getattr(inven, "_mobileRenderScale", 1.65)) if inven else 1.65

			if getattr(self.dragGhostIcon, "_loadedVnum", 0) != self.dragItemVnum:
				try:
					item.SelectItem(self.dragItemVnum)
					self.dragGhostIcon.LoadImage(item.GetIconImageFileName())
					self.dragGhostIcon._loadedVnum = self.dragItemVnum
					iw = max(1, self.dragGhostIcon.GetWidth())
					ih = max(1, self.dragGhostIcon.GetHeight())
					self.dragGhostIcon.SetSize(iw, ih)
					self.dragGhostIcon.SetScale(sc, sc)
					self.dragGhostIcon._scaledW = int(iw * sc)
					self.dragGhostIcon._scaledH = int(ih * sc)
				except:
					self.dragGhostIcon.Hide()
					return

			sx1 = self.dragFromRect[0] + self.dragFromRect[2] / 2
			sy1 = self.dragFromRect[1] + self.dragFromRect[3] / 2
			sx2 = self.dragToRect[0] + self.dragToRect[2] / 2
			sy2 = self.dragToRect[1] + self.dragToRect[3] / 2

			dragT = (app.GetTime() * 0.72) % 1.0
			easeT = 1.0 - ((1.0 - dragT) ** 3)
			gx = int(sx1 + (sx2 - sx1) * easeT)
			gy = int(sy1 + (sy2 - sy1) * easeT)

			if dragT < 0.12:
				gAlpha = (dragT / 0.12) * 0.85
			elif dragT > 0.82:
				gAlpha = ((1.0 - dragT) / 0.18) * 0.85
			else:
				gAlpha = 0.85

			grp.SetColor(grp.GenerateColor(0.35, 0.88, 1.0, 0.32))
			grp.RenderLine(sx1, sy1, sx2 - sx1, sy2 - sy1)

			gw = getattr(self.dragGhostIcon, "_scaledW", 32)
			gh = getattr(self.dragGhostIcon, "_scaledH", 32)
			self.dragGhostIcon.SetPosition(gx - gw / 2, gy - gh / 2)
			_SetImageAlpha(self.dragGhostIcon, gAlpha)
			if not self.dragGhostIcon.IsShow():
				self.dragGhostIcon.Show()

		def __RectOverlapArea(self, r1, r2):
			if not r1 or not r2:
				return 0
			x1 = max(r1[0], r2[0])
			y1 = max(r1[1], r2[1])
			x2 = min(r1[0] + r1[2], r2[0] + r2[2])
			y2 = min(r1[1] + r1[3], r2[1] + r2[3])
			if x2 <= x1 or y2 <= y1:
				return 0
			return (x2 - x1) * (y2 - y1)

		def __ComputeSmartPillPosition(self, pillW, pillH, sw, sh):
			obstacles = []
			if self.spotRect:
				obstacles.append((self.spotRect[0] - 10, self.spotRect[1] - 24, self.spotRect[2] + 20, self.spotRect[3] + 48))

			inven = getattr(constInfo, "wndInventory", None)
			if inven and inven.IsShow():
				sc = float(getattr(inven, "_mobileRenderScale", 1.65))
				ix, iy = inven.GetGlobalPosition()
				obstacles.append((ix - 6, iy - 6, int(inven.GetWidth() * sc) + 12, int(inven.GetHeight() * sc) + 12))
				eqWnd = getattr(inven, "wndMobileEquip", None)
				if eqWnd and eqWnd.IsShow():
					ex, ey = eqWnd.GetGlobalPosition()
					obstacles.append((ex - 6, ey - 6, int(eqWnd.GetWidth() * sc) + 12, int(eqWnd.GetHeight() * sc) + 12))

			itf = constInfo.GetInterfaceInstance() if hasattr(constInfo, "GetInterfaceInstance") else None
			tt = getattr(itf, "tooltipItem", None) if itf else None
			if tt and tt.IsShow():
				tx, ty = tt.GetGlobalPosition()
				obstacles.append((tx - 6, ty - 6, tt.GetWidth() + 12, tt.GetHeight() + 12))

			wndChar = getattr(constInfo, "_g_wndCharacter", None)
			if wndChar and wndChar.IsShow():
				drawerW = max(480, int(sw * getattr(wndChar, "MOBILE_CHAR_DRAWER_WIDTH_RATIO", 0.56)))
				obstacles.append((0, 0, drawerW + 6, sh))

			assignDlg = getattr(self.controls, "assignSlotDialog", None)
			if assignDlg and assignDlg.IsShow():
				obstacles.append(((sw - assignDlg.DLG_W) / 2 - 6, (sh - assignDlg.DLG_H) / 2 - 6, assignDlg.DLG_W + 12, assignDlg.DLG_H + 12))

			candidates = [
				(10, 74),
				(10, 118),
				(max(10, sw - pillW - 156), 56),
				((sw - pillW) / 2, 10),
				(10, sh - pillH - 46),
			]

			bestX, bestY = candidates[0]
			bestScore = 999999999
			for idx, (cx, cy) in enumerate(candidates):
				candRect = (cx, cy, pillW + (68 if self.canSkipNow else 0), pillH)
				overlap = 0
				for obs in obstacles:
					overlap += self.__RectOverlapArea(candRect, obs)
				score = overlap * 100 + idx * 25
				if score < bestScore:
					bestScore = score
					bestX, bestY = cx, cy
					if overlap == 0:
						break

			if self.curPillX < 0.0 or self.curPillY < 0.0:
				self.curPillX = float(bestX)
				self.curPillY = float(bestY)
			else:
				self.curPillX += (float(bestX) - self.curPillX) * 0.25
				self.curPillY += (float(bestY) - self.curPillY) * 0.25
			return int(self.curPillX + 0.5), int(self.curPillY + 0.5)

		def OnRender(self):
			if not self.active:
				return
			try:
				if mobileInput:
					mobileInput.EndWindowScale()
			except:
				pass

			if self.__IsQuestCurtainActive() or not self.pillVisible:
				self.stepIcon.Hide()
				self.keywordText.Hide()
				self.subActionText.Hide()
				self.calloutText.Hide()
				self.secCalloutText.Hide()
				self.guardDistText.Hide()
				self.class1DescText.Hide()
				self.class2DescText.Hide()
				if self.dragGhostIcon.IsShow():
					self.dragGhostIcon.Hide()
				if self.skipBtn and self.skipBtn.IsShow():
					self.skipBtn.Hide()
				return

			sw, sh = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
			pulse = 0.5 + 0.5 * math.sin(app.GetTime() * 6.5)
			self.guardDistText.Hide()

			if self.drawFootsteps and mobileInput and hasattr(mobileInput, "GetTutorialGuideInfo"):
				try:
					hasT, _, _, distM, gsx, gsy, _ = mobileInput.GetTutorialGuideInfo()
					if hasT and distM > 1 and 40 <= gsx <= sw - 40 and 56 <= gsy <= sh - 40:
						tagW, tagH = 148, 24
						tagX = max(10, min(sw - tagW - 10, gsx - tagW / 2))
						tagY = max(56, min(sh - tagH - 10, gsy - 30))
						grp.SetColor(0x880D1017)
						grp.RenderBar(tagX, tagY, tagW, tagH)
						grp.SetColor(0xBBFFD768)
						grp.RenderBox(tagX, tagY, tagW, tagH)
						if self.step in (self.STEP_KILL_AND_LOOT, self.STEP_USE_CAPE):
							lblPrefix = "«·ÊÕÊ‘"
						elif self.step == self.STEP_LV5_SKILLS:
							lblPrefix = "«·„œ—»Ê‰" if (net.GetMainActorSkillGroup() == 0) else "«·ÊÕÊ‘"
						else:
							lblPrefix = "«·Õ«—”"
						self.guardDistText.SetText("%s (%d„)" % (lblPrefix, int(distM)))
						self.guardDistText.Show()
						self.__SetTextGlobalPos(self.guardDistText, self, tagX + tagW / 2, tagY + tagH / 2)
				except:
					pass

			# 1. Compact Left-Docked Translucent Card Below HP Status HUD (248x46)
			pillW = 248
			pillH = 46
			pillX, pillY = self.__ComputeSmartPillPosition(pillW, pillH, sw, sh)

			grp.SetColor(0x5E0A0D14)
			grp.RenderBar(pillX, pillY, pillW, pillH)
			grp.SetColor(0x99E6B85C)
			grp.RenderBar(pillX, pillY, pillW, 1)
			grp.RenderBar(pillX, pillY + pillH - 1, pillW, 1)
			grp.SetColor(0x44D6A34A)
			grp.RenderBar(pillX, pillY + 1, 1, pillH - 2)
			grp.RenderBar(pillX + pillW - 1, pillY + 1, 1, pillH - 2)

			icBoxX = pillX + 6
			icBoxY = pillY + 6
			icBoxSz = 34
			grp.SetColor(0x6610141D)
			grp.RenderBar(icBoxX, icBoxY, icBoxSz, icBoxSz)
			grp.SetColor(0x88E6B85C)
			grp.RenderBox(icBoxX, icBoxY, icBoxSz, icBoxSz)
			if self.stepIcon.IsShow():
				dw = getattr(self.stepIcon, "_drawW", 28)
				dh = getattr(self.stepIcon, "_drawH", 28)
				self.stepIcon.SetPosition(icBoxX + (icBoxSz - dw) / 2, icBoxY + (icBoxSz - dh) / 2)

			self.keywordText.Show()
			self.subActionText.Show()
			textCenterX = pillX + 44 + (pillW - 48) / 2
			self.__SetTextGlobalPos(self.keywordText, self, textCenterX, pillY + 15)
			self.__SetTextGlobalPos(self.subActionText, self, textCenterX, pillY + 32)

			if self.canSkipNow and self.skipBtn:
				skipX = pillX + pillW + 4
				if skipX + 64 > sw - 6:
					skipX = max(6, pillX - 68)
				self.skipBtn.SetPosition(skipX, pillY + (pillH - 22) / 2)

			# 1B. Compact Level 5 Two-Class Summary Card (268x44 directly below the compact pill)
			if self.showClassComparisonCard:
				cardW = 268
				cardH = 44
				cardX = pillX
				cardY = pillY + pillH + 4

				grp.SetColor(0x660B0E16)
				grp.RenderBar(cardX, cardY, cardW, cardH)
				grp.SetColor(0x88D6A34A)
				grp.RenderBox(cardX, cardY, cardW, cardH)

				self.class1DescText.Show()
				self.class2DescText.Show()
				cxMid = cardX + cardW / 2
				self.__SetTextGlobalPos(self.class1DescText, self, cxMid, cardY + 13)
				self.__SetTextGlobalPos(self.class2DescText, self, cxMid, cardY + 31)
			else:
				self.class1DescText.Hide()
				self.class2DescText.Hide()

			# 2. Secondary Hint Frame & Callout Tag
			if self.secondaryRect:
				rx2, ry2, rw2, rh2 = self.secondaryRect
				grp.SetColor(grp.GenerateColor(0.27, 0.82, 0.98, 0.55 + 0.35 * pulse))
				grp.RenderBox(rx2 - 2, ry2 - 2, rw2 + 4, rh2 + 4)
				grp.RenderBox(rx2 - 3, ry2 - 3, rw2 + 6, rh2 + 6)
				self.__RenderCalloutTag(self.secondaryRect, self.secondaryCallout, self.secCalloutText, 0xCC44ACCF, 0x880D1822, sw, sh)
			else:
				self.secCalloutText.Hide()

			# 3. Animated Item Icon Ghost
			self.__UpdateAndRenderDragItemGhost()

			# 4. Primary Pulsing Spotlight Frame, Corner Brackets, Arrow & Callout Tag
			if self.spotRect:
				tx, ty, tw, th = self.spotRect
				pad = int(3 + pulse * 4)
				bx, by, bw, bh = tx - pad, ty - pad, tw + pad * 2, th + pad * 2

				grp.SetColor(grp.GenerateColor(1.0, 0.84, 0.20, 0.16 * pulse))
				grp.RenderBar(bx, by, bw, bh)
				grp.SetColor(grp.GenerateColor(1.0, 0.88, 0.25, 0.78 + 0.22 * pulse))
				grp.RenderBox(bx, by, bw, bh)
				grp.RenderBox(bx - 1, by - 1, bw + 2, bh + 2)

				grp.SetColor(0xFFFFFFFF)
				cLen = min(10, max(4, bw / 3), max(4, bh / 3))
				grp.RenderBar(bx - 2, by - 2, cLen, 2)
				grp.RenderBar(bx - 2, by - 2, 2, cLen)
				grp.RenderBar(bx + bw - cLen + 2, by - 2, cLen, 2)
				grp.RenderBar(bx + bw, by - 2, 2, cLen)
				grp.RenderBar(bx - 2, by + bh, cLen, 2)
				grp.RenderBar(bx - 2, by + bh - cLen + 2, 2, cLen)
				grp.RenderBar(bx + bw - cLen + 2, by + bh, cLen, 2)
				grp.RenderBar(bx + bw, by + bh - cLen + 2, 2, cLen)

				self.__DrawBouncingArrow(tx, ty, tw, th, pulse)
				self.__RenderCalloutTag(self.spotRect, self.spotCallout, self.calloutText, 0xCCFFD768, 0x88101218, sw, sh)
			else:
				self.calloutText.Hide()

	class MobileControlsWindow(object):
		def __init__(self, taskBar):
			self.taskBar = taskBar
			constInfo.MOBILE_CONTROLS_INSTANCE = self
			self.screenWidth = 0
			self.screenHeight = 0
			self.joyShow = True
			self.joyScale = 1.0
			self.joyAlpha = 0.85
			self.actionShow = True
			self.actionScale = 1.0
			self.actionAlpha = 0.90
			self.joyCenterX = 148
			self.joyCenterY = 562
			self.joyRadius = 60
			self.joyFloating = False		# floating stick: drawn only while it is held, where it is held
			self.joyDrawX = 148
			self.joyDrawY = 562
			self.isLootHeld = False
			self.lastLootTime = 0.0
			self.editLayoutMode = False
			self.selectedEditWidget = None
			self.editToolbar = None
			self.detachPopup = None
			self.detachTargetSlot = -1
			self.assignSlotDialog = None
			self.miniMapFixed = False
			self.slotNodes = []
			self.customizableWidgets = {}
			self.topMenuBar = MobileTopMenuBar(taskBar)
			self.statusHUD = MobileStatusHUD(taskBar)
			self.utilityDrawer = MobileUtilityDrawer(taskBar)
			self.tutorialWnd = MobileTutorialWindow(self)
			self.emoteBarPopup = None
			self.touchFxOverlay = None
			self.__BuildControls()
			self.__BuildQuickEmotePopupBar()
			self.__BuildTouchAndJoystickEffects()
			self.__BuildEditToolbar()
			self.__BuildDetachPopup()
			self.__BuildAssignSlotDialog()
			self.ApplyConfig(LoadMobileUIConfig())

		def __LoadRingTex(self, v3Path, v2Path):
			if os.path.exists(v3Path):
				return v3Path
			return v2Path

		def __BuildControls(self):
			self.joyBase = ui.ExpandedImageBox("UI_BOTTOM")
			self.joyBase.AddFlag("not_pick")
			try:
				self.joyBase.LoadImage("mark/m_joy_bg_v2.tga")
			except:
				pass
			self.joyBase.Show()

			self.joyKnob = ui.ExpandedImageBox("UI_BOTTOM")
			self.joyKnob.AddFlag("not_pick")
			try:
				self.joyKnob.LoadImage("mark/m_joy_knob_norm_v2.tga")
			except:
				pass
			self.joyKnob.Show()

			self.joyKnobActive = ui.ExpandedImageBox("UI_BOTTOM")
			self.joyKnobActive.AddFlag("not_pick")
			try:
				self.joyKnobActive.LoadImage("mark/m_joy_knob_down_v2.tga")
			except:
				pass
			self.joyKnobActive.Hide()

			self.btnChatToggle = MobileHoldButton(
				52,
				self.__LoadRingTex("mark/m_btn_chat_norm_v3.tga", "mark/m_btn_chat_norm.tga"),
				self.__LoadRingTex("mark/m_btn_chat_down_v3.tga", "mark/m_btn_chat_down.tga"),
				ui.__mem_func__(self.__OnClickChatToggle),
				None,
				"btn_chat"
			)
			self.btnChatToggle.Show()

			self.btnEmote = MobileHoldButton(
				52,
				self.__LoadRingTex("mark/m_btn_emote_norm_v6.tga", "mark/m_btn_chat_norm_v3.tga"),
				self.__LoadRingTex("mark/m_btn_emote_down_v6.tga", "mark/m_btn_chat_down_v3.tga"),
				ui.__mem_func__(self.__OnClickEmoteToggle),
				None,
				"btn_emote"
			)
			self.btnEmote.Show()

			self.btnAutoCombat = MobileHoldButton(
				52,
				self.__LoadRingTex("mark/m_btn_auto_norm_v6.tga", "mark/m_btn_lock_norm_v3.tga"),
				self.__LoadRingTex("mark/m_btn_auto_down_v6.tga", "mark/m_btn_lock_down_v3.tga"),
				ui.__mem_func__(self.__OnClickAutoCombat),
				None,
				"btn_auto"
			)
			self.btnAutoCombat.Show()

			self.btnQuestQuick = MobileHoldButton(
				52,
				self.__LoadRingTex("mark/m_btn_quest_norm_v6.tga", "mark/m_btn_page_norm_v3.tga"),
				self.__LoadRingTex("mark/m_btn_quest_down_v6.tga", "mark/m_btn_page_down_v3.tga"),
				ui.__mem_func__(self.__OnClickQuestQuick),
				None,
				"btn_quest"
			)
			self.btnQuestQuick.Show()

			atkNormTex = "mark/m_atk_norm_v5.tga" if os.path.exists("mark/m_atk_norm_v5.tga") else self.__LoadRingTex("mark/m_atk_norm_v3.tga", "mark/m_atk_norm_v2.tga")
			atkDownTex = "mark/m_atk_down_v5.tga" if os.path.exists("mark/m_atk_down_v5.tga") else self.__LoadRingTex("mark/m_atk_down_v3.tga", "mark/m_atk_down_v2.tga")
			self.btnAttack = MobileHoldButton(
				154,
				atkNormTex,
				atkDownTex,
				ui.__mem_func__(self.__OnPressAttack),
				ui.__mem_func__(self.__OnReleaseAttack),
				"btn_attack"
			)
			self.btnAttack.Show()

			# Dynamic Equipped Weapon Image inside Attack Button (Empty slot when no weapon is equipped)
			self.atkWeaponImg = ui.ExpandedImageBox()
			self.atkWeaponImg.SetParent(self.btnAttack)
			self.atkWeaponImg.AddFlag("not_pick")
			self.atkWeaponImg.AddFlag("ltr")
			self.atkWeaponImg.Hide()
			self._lastAtkWeaponVnum = -1
			self._lastAtkBtnSize = -1
			self._appliedConfigCharName = None

			self.btnTargetLock = MobileHoldButton(
				68,
				self.__LoadRingTex("mark/m_btn_lock_norm_v3.tga", "mark/m_btn_lock_norm.tga"),
				self.__LoadRingTex("mark/m_btn_lock_down_v3.tga", "mark/m_btn_lock_down.tga"),
				ui.__mem_func__(self.__OnClickTargetLock),
				None,
				"btn_lock"
			)
			self.btnTargetLock.Show()

			self.btnLoot = MobileHoldButton(
				68,
				self.__LoadRingTex("mark/m_btn_loot_norm_v3.tga", "mark/m_btn_loot_norm.tga"),
				self.__LoadRingTex("mark/m_btn_loot_down_v3.tga", "mark/m_btn_loot_down.tga"),
				ui.__mem_func__(self.__OnPressLoot),
				ui.__mem_func__(self.__OnReleaseLoot),
				"btn_loot"
			)
			self.btnLoot.Show()

			self.btnPageFlip = MobileHoldButton(
				68,
				self.__LoadRingTex("mark/m_btn_page_norm_v3.tga", "mark/m_btn_page_norm.tga"),
				self.__LoadRingTex("mark/m_btn_page_down_v3.tga", "mark/m_btn_page_down.tga"),
				ui.__mem_func__(self.__OnClickPageFlip),
				None,
				"btn_page"
			)
			self.btnPageFlip.Show()

			self.pageText = ui.TextLine()
			self.pageText.SetParent(self.btnPageFlip)
			self.pageText.AddFlag("not_pick")
			self.pageText.SetPosition(34, 26)
			self.pageText.SetHorizontalAlignCenter()
			self.pageText.SetOutline()
			self.pageText.SetPackedFontColor(0xFFE8E2D8)
			self.pageText.SetText("1")
			self.pageText.Show()

			self.btnMount = MobileHoldButton(
				68,
				self.__LoadRingTex("mark/m_btn_mount_norm_v3.tga", "mark/m_btn_mount_norm.tga"),
				self.__LoadRingTex("mark/m_btn_mount_down_v3.tga", "mark/m_btn_mount_down.tga"),
				ui.__mem_func__(self.__OnClickMount),
				None,
				"btn_mount"
			)
			self.btnMount.Show()

			labels = ["1", "2", "3", "4", "F1", "F2", "F3", "F4"]
			self.slotNodes = []
			for i in xrange(8):
				node = MobileQuickSlotNode(
					i,
					labels[i],
					ui.__mem_func__(self.__OnSelectEmptySlot),
					ui.__mem_func__(self.__OnSelectItemSlot),
					ui.__mem_func__(self.__OnUnselectItemSlot),
					ui.__mem_func__(self.__OnLongPressQuickSlot)
				)
				node.Show()
				self.slotNodes.append(node)

			self.customizableWidgets = {
				"btn_attack": self.btnAttack,
				"btn_lock": self.btnTargetLock,
				"btn_loot": self.btnLoot,
				"btn_page": self.btnPageFlip,
				"btn_mount": self.btnMount,
				"btn_chat": self.btnChatToggle,
				"btn_emote": self.btnEmote,
				"btn_auto": self.btnAutoCombat,
				"btn_quest": self.btnQuestQuick,
			}
			for i, node in enumerate(self.slotNodes):
				self.customizableWidgets["slot_%d" % i] = node

			for w in self.customizableWidgets.values():
				w.onEditSelectCallback = ui.__mem_func__(self.__OnSelectWidgetInEditMode)
				w.onEditMoveCallback = ui.__mem_func__(self.__OnFinishDragWidgetInEditMode)

		def __MakeSimpleBarBtn(self, parent, x, y, w, h, text, color, cb):
			btn = ui.Window()
			btn.SetParent(parent)
			btn.SetPosition(x, y)
			btn.SetSize(w, h)
			bg = ui.Bar()
			bg.SetParent(btn)
			bg.AddFlag("not_pick")
			bg.SetSize(w, h)
			bg.SetColor(color)
			bg.Show()
			lbl = ui.TextLine()
			lbl.SetParent(btn)
			lbl.AddFlag("not_pick")
			lbl.SetPosition(w / 2, (h - 14) / 2)
			lbl.SetHorizontalAlignCenter()
			lbl.SetOutline()
			lbl.SetText(text)
			lbl.Show()
			btn.bg = bg
			btn.lbl = lbl
			btn.OnMouseLeftButtonDown = lambda: (cb() or True)
			btn.Show()
			return btn

		def __BuildQuickEmotePopupBar(self):
			from _weakref import proxy
			ownerProxy = proxy(self)

			class _QuickEmoteBar(ui.Window):
				CELL_STEP = 44
				MAX_EMOTES = 8

				def __init__(self):
					ui.Window.__init__(self, "TOP_MOST")
					self.SetWindowName("MobileHUDFixed")
					self.AddFlag("ltr")
					self.emoteIds = []
					try:
						import emotion
						self.emoteIds = sorted([k for k in emotion.EMOTION_DICT.keys() if k <= 50])[:self.MAX_EMOTES]
					except:
						self.emoteIds = range(1, 9)
					count = max(1, len(self.emoteIds))
					self.SetSize(count * self.CELL_STEP + 14, 52)

					self.slotWnd = ui.SlotWindow()
					self.slotWnd.SetParent(self)
					self.slotWnd.AddFlag("ltr")
					self.slotWnd.SetPosition(7, 10)
					self.slotWnd.SetSize(count * self.CELL_STEP, 32)
					self.slotWnd.SetSlotStyle(wndMgr.SLOT_STYLE_NONE)
					self.slotWnd.SetSelectItemSlotEvent(ui.__mem_func__(self.__OnTapEmote))
					self.slotWnd.SetUnselectItemSlotEvent(ui.__mem_func__(self.__OnTapEmote))
					self.slotWnd.SetUseSlotEvent(ui.__mem_func__(self.__OnTapEmote))

					self.bezels = []
					for idx, emId in enumerate(self.emoteIds):
						sx = idx * self.CELL_STEP + 4
						self.slotWnd.AppendSlot(emId, sx, 0, 32, 32)
						self.slotWnd.SetEmotionSlot(emId, emId)
						self.slotWnd.SetCoverButton(emId)

						bz = ui.ExpandedImageBox()
						bz.SetParent(self)
						bz.AddFlag("ltr")
						bz.AddFlag("not_pick")
						bezelTex = "mark/m_slot_bezel_v6.tga" if os.path.exists("mark/m_slot_bezel_v6.tga") else "mark/m_slot_norm_v3.tga"
						try:
							bz.LoadImage(bezelTex)
						except:
							pass
						bw, bh = max(1, bz.GetWidth()), max(1, bz.GetHeight())
						bz.SetSize(bw, bh)
						bz.SetScale(44.0 / float(bw), 44.0 / float(bh))
						bz.SetPosition(7 + sx - 6, 4)
						bz.Show()
						self.bezels.append(bz)

					self.slotWnd.RefreshSlot()
					self.slotWnd.Show()
					self.Hide()

				def __OnTapEmote(self, emId):
					self.Hide()
					try:
						import emotion
						if emId in emotion.EMOTION_DICT and not player.IsActingEmotion():
							net.SendChatPacket(emotion.EMOTION_DICT[emId]["command"])
					except:
						pass

				def OnRender(self):
					gx, gy = self.GetGlobalPosition()
					gw, gh = self.GetWidth(), self.GetHeight()
					grp.SetColor(0xE6140E0C)
					grp.RenderBar(gx, gy, gw, gh)
					grp.SetColor(0xFFD6A34A)
					grp.RenderBox(gx, gy, gw, gh)
					grp.SetColor(0xFF4A3822)
					grp.RenderBox(gx + 2, gy + 2, gw - 4, gh - 4)

			self.emoteBarPopup = _QuickEmoteBar()

		def __BuildTouchAndJoystickEffects(self):
			from _weakref import proxy
			ownerProxy = proxy(self)

			class _MobileTouchAndJoyFX(ui.Window):
				POOL_SIZE = 6
				DURATION = 0.34

				def __init__(self):
					ui.Window.__init__(self, "TOP_MOST")
					self.SetWindowName("MobileHUDFixed")
					self.AddFlag("not_pick")
					self.AddFlag("ltr")
					self.SetPosition(0, 0)
					self.SetSize(1, 1)
					self.ripples = []
					self.wasTouchDown = False
					self.lastTouchX = -1000
					self.lastTouchY = -1000

					# Pre-allocated translucent white touch orb images (mark/m_touch_orb_v7.tga)
					self.orbPool = []
					self.hasOrbTex = os.path.exists("mark/m_touch_orb_v7.tga")
					for _ in xrange(self.POOL_SIZE):
						img = ui.ExpandedImageBox()
						img.SetParent(self)
						img.AddFlag("ltr")
						img.AddFlag("not_pick")
						if self.hasOrbTex:
							try:
								img.LoadImage("mark/m_touch_orb_v7.tga")
							except:
								pass
						img.Hide()
						self.orbPool.append(img)

					# Live soft white touch indicator following active touch finger (like 199Untitled_2.png)
					self.liveTouchOrb = ui.ExpandedImageBox()
					self.liveTouchOrb.SetParent(self)
					self.liveTouchOrb.AddFlag("ltr")
					self.liveTouchOrb.AddFlag("not_pick")
					if self.hasOrbTex:
						try:
							self.liveTouchOrb.LoadImage("mark/m_touch_orb_v7.tga")
						except:
							pass
					self.liveTouchOrb.Hide()
					self.Show()

				def SpawnRipple(self, x, y):
					if x <= 4 or y <= 4:
						return
					now = app.GetTime()
					if self.ripples and (now - self.ripples[-1]["t0"]) < 0.06:
						if abs(self.ripples[-1]["x"] - x) < 22 and abs(self.ripples[-1]["y"] - y) < 22:
							return
					if len(self.ripples) >= self.POOL_SIZE:
						self.ripples.pop(0)
					self.ripples.append({"x": int(x), "y": int(y), "t0": now})

				def __DrawArcPoly(self, cx, cy, radius, centerAngle, halfSpan, segments, color):
					grp.SetColor(color)
					startA = centerAngle - halfSpan
					step = (2.0 * halfSpan) / float(max(1, segments))
					prevX = int(cx + math.cos(startA) * radius + 0.5)
					prevY = int(cy + math.sin(startA) * radius + 0.5)
					for i in xrange(1, segments + 1):
						ang = startA + i * step
						nx = int(cx + math.cos(ang) * radius + 0.5)
						ny = int(cy + math.sin(ang) * radius + 0.5)
						grp.RenderLine(prevX, prevY, nx - prevX, ny - prevY)
						prevX, prevY = nx, ny

				def OnRender(self):
					if not ownerProxy:
						return
					try:
						if mobileInput:
							mobileInput.EndWindowScale()
					except:
						pass
					now = app.GetTime()

					# 1. Detect UI touches AND 3D World Camera Stretch / Pinch-to-Zoom gestures using TRUE physical screen coordinates!
					mx, my = wndMgr.GetMousePosition()
					rawX, rawY = mx, my
					isUiDown = bool(mobileInput and mobileInput.IsUiTouchDown())
					worldCount, draggingCam, wx0, wy0, wx1, wy1, wsx0, wsy0, pinchSpan = (0, 0, -1, -1, -1, -1, -1, -1, -1.0)
					if mobileInput and hasattr(mobileInput, "GetCameraTouchState"):
						try:
							res = mobileInput.GetCameraTouchState()
							if len(res) >= 11:
								worldCount, draggingCam, wx0, wy0, wx1, wy1, wsx0, wsy0, pinchSpan, rawX, rawY = res[:11]
							else:
								worldCount, draggingCam, wx0, wy0, wx1, wy1, wsx0, wsy0, pinchSpan = res[:9]
						except:
							pass

					isAnyTouch = isUiDown or (worldCount > 0)
					activeX = wx0 if (worldCount > 0 and wx0 > 0) else (rawX if rawX > 0 else mx)
					activeY = wy0 if (worldCount > 0 and wy0 > 0) else (rawY if rawY > 0 else my)

					try:
						import __builtin__
						mc = getattr(mouseModule, "mouseController", None)
						if mc and mc.isAttached():
							attType = int(mc.GetAttachedType())
							vnum = int(mc.GetAttachedItemIndex())
							cnt = int(mc.GetAttachedItemCount())
							if vnum > 0 and attType not in (player.SLOT_TYPE_SKILL, player.SLOT_TYPE_EMOTION, player.SLOT_TYPE_QUICK_SLOT):
								gImg = getattr(__builtin__, "_g_mobileGhostImg", None)
								if gImg is None:
									gImg = ui.ExpandedImageBox("TOP_MOST")
									gImg.AddFlag("not_pick")
									gImg.AddFlag("float")
									gImg._lastVnum = -1
									cntTxt = ui.TextLine()
									cntTxt.SetParent(gImg)
									cntTxt.AddFlag("not_pick")
									cntTxt.SetOutline()
									gImg.cntTxt = cntTxt
									__builtin__._g_mobileGhostImg = gImg
								if getattr(gImg, "_lastVnum", -1) != vnum:
									item.SelectItem(vnum)
									gImg.LoadImage(item.GetIconImageFileName())
									gImg._lastVnum = vnum
								gw = max(32, gImg.GetWidth())
								gh = max(32, gImg.GetHeight())
								gImg.SetPosition(int(activeX - gw / 2), int(activeY - gh / 2))
								if cnt > 1:
									gImg.cntTxt.SetText(str(cnt))
									gImg.cntTxt.SetPosition(gw - 14, gh - 14)
									gImg.cntTxt.Show()
								else:
									gImg.cntTxt.Hide()
								if not gImg.IsShow():
									gImg.Show()
								gImg.SetTop()
							elif getattr(__builtin__, "_g_mobileGhostImg", None) and __builtin__._g_mobileGhostImg.IsShow():
								__builtin__._g_mobileGhostImg.Hide()
						elif getattr(__builtin__, "_g_mobileGhostImg", None) and __builtin__._g_mobileGhostImg.IsShow():
							__builtin__._g_mobileGhostImg.Hide()
					except:
						pass
					ownerProxy._UpdateQuickSlotDetachedGhost(activeX, activeY, isAnyTouch)

					if activeX > 0 and activeY > 0:
						stepThresh = 42 if draggingCam else 68
						if (isAnyTouch and not self.wasTouchDown) or (abs(activeX - self.lastTouchX) + abs(activeY - self.lastTouchY) > stepThresh and isAnyTouch):
							self.SpawnRipple(activeX, activeY)
							if worldCount >= 2 and wx1 > 0 and wy1 > 0:
								self.SpawnRipple(wx1, wy1)
						self.lastTouchX, self.lastTouchY = activeX, activeY
					self.wasTouchDown = isAnyTouch

					if isAnyTouch and activeX > 0 and activeY > 0 and self.hasOrbTex:
						sc = 0.50 if draggingCam else 0.44
						halfSz = int(48.0 * sc)
						self.liveTouchOrb.SetScale(sc, sc)
						_SetImageAlpha(self.liveTouchOrb, 0.78 if draggingCam else 0.72)
						self.liveTouchOrb.SetPosition(int(activeX - halfSz), int(activeY - halfSz))
						self.liveTouchOrb.Show()
					else:
						self.liveTouchOrb.Hide()

					# 1B. Camera View Stretch & Two-Finger Pinch-Zoom Translucent White Animation
					if worldCount >= 2 and wx0 > 0 and wy0 > 0 and wx1 > 0 and wy1 > 0:
						midX = (wx0 + wx1) / 2
						midY = (wy0 + wy1) / 2
						span = max(24.0, min(320.0, math.hypot(wx1 - wx0, wy1 - wy0)))
						ringR = span * 0.34
						colZoom1 = grp.GenerateColor(1.0, 1.0, 1.0, 0.68)
						colZoom2 = grp.GenerateColor(0.92, 0.96, 1.0, 0.38)
						self.__DrawArcPoly(midX, midY, ringR, 0.0, math.pi, 24, colZoom1)
						self.__DrawArcPoly(midX, midY, ringR * 0.65, 0.0, math.pi, 18, colZoom2)
						self.__DrawArcPoly(wx1, wy1, 18.0, 0.0, math.pi, 16, colZoom1)
						grp.SetColor(colZoom2)
						grp.RenderLine(wx0, wy0, wx1 - wx0, wy1 - wy0)
					elif worldCount == 1 and draggingCam and wx0 > 0 and wy0 > 0 and wsx0 > 0 and wsy0 > 0:
						# Elastic translucent white camera-stretch arc & vector trail while rotating/stretching view
						dxCam = float(wx0 - wsx0)
						dyCam = float(wy0 - wsy0)
						distCam = math.hypot(dxCam, dyCam)
						if distCam > 12.0:
							angCam = math.atan2(dyCam, dxCam)
							stretchAlpha = min(0.72, distCam / 180.0)
							colStretch = grp.GenerateColor(1.0, 1.0, 1.0, stretchAlpha)
							self.__DrawArcPoly(wx0, wy0, 26.0, angCam, 0.95, 14, colStretch)
							self.__DrawArcPoly(wx0, wy0, 32.0, angCam, 0.65, 12, grp.GenerateColor(1.0, 1.0, 1.0, stretchAlpha * 0.6))

					# 2. Active Joystick Directional Pearl-White Rim Arc (matching 199Untitled_2.png)
					if mobileInput and ownerProxy.joyShow and ownerProxy.joyBase.IsShow():
						isActive, nx, ny, rawDx, rawDy = mobileInput.GetJoystickState()
						if isActive:
							cx = getattr(ownerProxy, "joyDrawX", ownerProxy.joyCenterX)
							cy = getattr(ownerProxy, "joyDrawY", ownerProxy.joyCenterY)
							dist = math.hypot(rawDx, rawDy)
							maxR = float(max(20, ownerProxy.joyRadius))
							mag = min(1.0, dist / maxR)
							if mag > 0.15:
								ang = math.atan2(rawDy, rawDx)
								rimR = 71.5 * ownerProxy.joyScale
								col1 = grp.GenerateColor(1.0, 1.0, 1.0, 0.78 * mag)
								col2 = grp.GenerateColor(0.92, 0.82, 0.62, 0.55 * mag)
								self.__DrawArcPoly(cx, cy, rimR, ang, 0.55, 14, col1)
								self.__DrawArcPoly(cx, cy, rimR - 1.5, ang, 0.42, 12, col2)

					# 3. Animate expanding translucent white touch ripples
					alive = []
					for rp in self.ripples:
						if (now - rp["t0"]) < self.DURATION:
							alive.append(rp)
					self.ripples = alive

					for idx in xrange(self.POOL_SIZE):
						img = self.orbPool[idx]
						if idx >= len(self.ripples) or not self.hasOrbTex:
							img.Hide()
							continue
						rp = self.ripples[idx]
						p = (now - rp["t0"]) / self.DURATION
						ease = 1.0 - ((1.0 - p) ** 2)
						sc = 0.34 + ease * 0.64
						alpha = (1.0 - p) * 0.82
						halfSz = int(48.0 * sc)
						img.SetScale(sc, sc)
						_SetImageAlpha(img, alpha)
						img.SetPosition(int(rp["x"] - halfSz), int(rp["y"] - halfSz))
						img.Show()

			self.touchFxOverlay = _MobileTouchAndJoyFX()

		def __BuildEditToolbar(self):
			bar = ui.ThinBoard("TOP_MOST")
			bar.SetWindowName("MobileHUDFixed")
			bar.SetSize(460, 42)
			bar.SetPosition((wndMgr.GetScreenWidth() - 460) / 2, 54)
			bar.Hide()

			title = ui.TextLine()
			title.SetParent(bar)
			title.AddFlag("not_pick")
			title.SetPosition(395, 13)
			title.SetHorizontalAlignCenter()
			title.SetOutline()
			title.SetPackedFontColor(0xFFFFE082)
			title.SetText("«”Õ» √Ì “— · Õ—ÌﬂÂ")
			title.Show()
			bar.title = title

			bar.btnPlus  = self.__MakeSimpleBarBtn(bar, 278, 8, 52, 26, "+  ﬂ»Ì—", 0xD01E3A5F, ui.__mem_func__(self.__OnEditScaleUp))
			bar.btnMinus = self.__MakeSimpleBarBtn(bar, 220, 8, 52, 26, "-  ’€Ì—", 0xD01E3A5F, ui.__mem_func__(self.__OnEditScaleDown))
			bar.btnClear = self.__MakeSimpleBarBtn(bar, 146, 8, 68, 26, " ›—Ì€ Œ«‰…", 0xD05A1E1E, ui.__mem_func__(self.__OnEditClearSelectedSlot))
			bar.btnReset = self.__MakeSimpleBarBtn(bar, 80,  8, 60, 26, "≈› —«÷Ì", 0xD03A3A3A, ui.__mem_func__(self.__OnEditResetLayout))
			bar.btnSave  = self.__MakeSimpleBarBtn(bar, 10,  8, 64, 26, "Õ›Ÿ", 0xD01B5E20, lambda: self.SetEditLayoutMode(False))
			self.editToolbar = bar

		def __BuildDetachPopup(self):
			self.detachPopup = None
			# Floating QuickSlot Detached Ghost (follows finger when holding a QuickSlot >= 2.0s)
			ghost = ui.Window("TOP_MOST")
			ghost.SetWindowName("MobileHUDFixed")
			ghost.AddFlag("not_pick")
			ghost.AddFlag("float")
			ghost.SetSize(32, 32)

			slotWnd = ui.SlotWindow()
			slotWnd.SetParent(ghost)
			slotWnd.AddFlag("not_pick")
			slotWnd.SetPosition(0, 0)
			slotWnd.SetSize(32, 32)
			slotWnd.SetSlotStyle(wndMgr.SLOT_STYLE_NONE)
			slotWnd.AppendSlot(0, 0, 0, 32, 32)
			slotWnd.Show()
			ghost.slotWnd = slotWnd

			ghost.Hide()
			self.quickSlotGhostWnd = ghost
			self._qsDetachTouchWasDown = False
			self._qsDetachOriginX = 0
			self._qsDetachOriginY = 0

		def __BuildAssignSlotDialog(self):
			from _weakref import proxy
			ownerProxy = proxy(self)

			class _AssignCircleModal(ui.Window):
				CARD_COUNT = 6
				DLG_W = 636
				DLG_H = 420

				def __init__(self):
					ui.Window.__init__(self, "TOP_MOST")
					self.SetWindowName("MobileHUDFixed")
					self.AddFlag("ltr")
					self.targetLocalSlot = 0
					self.activeTab = 1 # 0 = Skills, 1 = Items
					self.entries = []
					self.scrollPos = 0.0
					self.isDraggingScroll = False
					self._pressedInside = False

					self.titleTxt = self.__MakeTxt(" ⁄ÌÌ‰ «·Œ«‰… «·”—Ì⁄…", 0xFFF2ECE1, False)
					self.subTxt = self.__MakeTxt("«Œ — „Â«—… √Ê √œ«… ﬁ«»·… ··«” Œœ«„ ·Â–Â «·Œ«‰….", 0xFF9E9689, False)
					self.tabSkillsTxt = self.__MakeTxt("«·„Â«—« ", 0xFFFFFFFF, True)
					self.tabItemsTxt = self.__MakeTxt("«·√œÊ« ", 0xFFFFFFFF, True)
					self.emptyHintTxt = self.__MakeTxt("·«  ÊÃœ ⁄‰«’— „ «Õ… ›Ì Â–« «·ﬁ”„.", 0xFF9E9689, True)
					self.cancelTxt = self.__MakeTxt("≈·€«¡", 0xFFF2ECE1, True)

					self.cardRings = []
					self.cardNames = []
					self.cardSubs = []
					self.cardBadges = []

					# 1. Create cardRings FIRST so they render BEHIND iconSlotWnd (prevents dark ring from dimming icons!)
					for i in xrange(self.CARD_COUNT):
						ring = ui.ExpandedImageBox()
						ring.SetParent(self)
						ring.AddFlag("ltr")
						ring.AddFlag("not_pick")
						try:
							ring.LoadImage("mark/m_slot_norm_v3.tga")
						except:
							pass
						rw, rh = max(1, ring.GetWidth()), max(1, ring.GetHeight())
						ring.SetSize(rw, rh)
						ring.SetScale(50.0 / float(rw), 50.0 / float(rh))
						ring.Hide()
						self.cardRings.append(ring)

					# 2. Create iconSlotWnd AFTER cardRings so icons render 100% bright on top
					self.iconSlotWnd = ui.SlotWindow()
					self.iconSlotWnd.SetParent(self)
					self.iconSlotWnd.AddFlag("ltr")
					self.iconSlotWnd.AddFlag("not_pick")
					self.iconSlotWnd.SetSlotStyle(wndMgr.SLOT_STYLE_NONE)
					self.iconSlotWnd.SetPosition(0, 0)
					self.iconSlotWnd.SetSize(self.DLG_W, self.DLG_H)
					for i in xrange(self.CARD_COUNT):
						col, row = i % 2, i / 2
						cx, cy = 20 + col * 298, 114 + row * 78
						self.iconSlotWnd.AppendSlot(i, cx + 21, cy + 20, 32, 32)
					self.iconSlotWnd.Show()

					# 3. Create text & count badges LAST so badges sit on top of icon bottom edge
					for i in xrange(self.CARD_COUNT):
						self.cardNames.append(self.__MakeTxt("", 0xFFF2ECE1, False))
						self.cardSubs.append(self.__MakeTxt("", 0xFF948C7E, False))
						self.cardBadges.append(self.__MakeTxt("", 0xFFFFFFFF, True))

					self.Hide()

				def __del__(self):
					ui.Window.__del__(self)

				def __MakeTxt(self, text, color, center=True):
					t = ui.TextLine()
					t.SetParent(self)
					t.AddFlag("ltr")
					t.AddFlag("not_pick")
					t.SetPackedFontColor(color)
					t.SetOutline()
					t.SetHorizontalAlignCenter()
					t.SetVerticalAlignCenter()
					t._isLeftAligned = not bool(center)
					t.SetText(text)
					t.Show()
					return t

				def __SetTxtPos(self, t, x, y):
					targetX = int(x)
					if getattr(t, "_isLeftAligned", False):
						tw, _ = t.GetTextSize()
						targetX += tw / 2
					t.SetPosition(targetX, int(y))
					gx, _ = t.GetGlobalPosition()
					dx, _ = self.GetGlobalPosition()
					if abs((gx - dx) - targetX) > 2:
						t.SetPosition(int(2 * targetX - (gx - dx)), int(y))

				def OpenForSlot(self, localSlotIdx):
					self.targetLocalSlot = localSlotIdx
					self._pressedInside = False
					self.isDraggingScroll = False
					sw, sh = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
					self.SetSize(sw, sh)
					self.SetPosition(0, 0)
					self.scrollPos = 0.0
					self.__CollectEntries()
					if not self.entries and self.activeTab == 1:
						self.activeTab = 0
						self.__CollectEntries()
					elif not self.entries and self.activeTab == 0:
						self.activeTab = 1
						self.__CollectEntries()
					self.__RefreshVisibleCards()
					self.Show()
					self.SetTop()

				def __CollectEntries(self):
					self.entries = []
					if self.activeTab == 0:
						for sSlot in range(1, 22) + range(101, 119):
							sIdx = player.GetSkillIndex(sSlot)
							if sIdx <= 0 or not skill.CanUseSkill(sIdx):
								continue
							sGrade = player.GetSkillGrade(sSlot)
							sLevel = player.GetSkillLevel(sSlot)
							if sLevel <= 0 and sGrade <= 0:
								continue
							sName = skill.GetSkillName(sIdx, min(3, max(0, sGrade)))
							badge = str(sLevel)
							if sGrade == 1: badge = "M%d" % sLevel
							elif sGrade == 2: badge = "G%d" % sLevel
							elif sGrade >= 3: badge = "P"
							self.entries.append({
								"kind": "SKILL", "slot": sSlot, "id": sIdx,
								"grade": sGrade, "level": sLevel,
								"name": sName, "sub": "„Â«—…", "badge": badge,
							})
						try:
							import emotion
							for emIdx in sorted(emotion.EMOTION_DICT.keys()):
								self.entries.append({
									"kind": "EMOTE", "slot": emIdx, "id": emIdx,
									"grade": 0, "level": 0,
									"name": emotion.EMOTION_DICT[emIdx]["name"],
									"sub": "Õ—ﬂ…  ⁄»Ì—Ì…", "badge": "",
								})
						except:
							pass
					else:
						totalSlots = player.INVENTORY_PAGE_SIZE * player.INVENTORY_PAGE_COUNT
						for iSlot in xrange(totalSlots):
							vnum = player.GetItemIndex(iSlot)
							if vnum <= 0:
								continue
							cnt = player.GetItemCount(iSlot)
							canAdd = False
							try:
								if hasattr(item, "CanAddToQuickSlotItem"):
									canAdd = bool(item.CanAddToQuickSlotItem(vnum))
								else:
									item.SelectItem(vnum)
									canAdd = item.GetItemType() in (item.ITEM_TYPE_USE, item.ITEM_TYPE_QUEST)
							except:
								canAdd = False
							if not canAdd:
								continue
							item.SelectItem(vnum)
							self.entries.append({
								"kind": "ITEM", "slot": iSlot, "id": vnum, "count": cnt,
								"name": item.GetItemName(), "sub": "√œ«…", "badge": str(cnt),
							})

				def __GetDialogRect(self):
					sw, sh = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
					return (sw - self.DLG_W) / 2, (sh - self.DLG_H) / 2, self.DLG_W, self.DLG_H

				def __RefreshVisibleCards(self):
					dx, dy, dw, dh = self.__GetDialogRect()
					self.iconSlotWnd.SetPosition(dx, dy)
					totalRows = (len(self.entries) + 1) / 2
					maxStartRow = max(0, totalRows - 3)
					startIdx = int(round(self.scrollPos * maxStartRow)) * 2

					for i in xrange(self.CARD_COUNT):
						self.iconSlotWnd.ClearSlot(i)
						eIdx = startIdx + i
						col, row = i % 2, i / 2
						cx, cy = 20 + col * 298, 114 + row * 78
						if eIdx >= len(self.entries):
							self.cardRings[i].Hide()
							self.cardNames[i].Hide()
							self.cardSubs[i].Hide()
							self.cardBadges[i].Hide()
							continue

						ent = self.entries[eIdx]
						self.cardRings[i].SetPosition(dx + cx + 12, dy + cy + 11)
						self.cardRings[i].Show()
						self.iconSlotWnd.EnableSlot(i)
						if ent["kind"] == "SKILL":
							self.iconSlotWnd.SetSkillSlotNew(i, ent["id"], min(3, ent["grade"]), ent["level"])
						elif ent["kind"] == "EMOTE":
							self.iconSlotWnd.SetEmotionSlot(i, ent["id"])
						else:
							self.iconSlotWnd.SetItemSlot(i, ent["id"], 0)

						self.cardNames[i].SetText(ent["name"])
						self.cardNames[i].Show()
						self.__SetTxtPos(self.cardNames[i], dx + cx + 74, dy + cy + 26)
						self.cardSubs[i].SetText(ent["sub"])
						self.cardSubs[i].Show()
						self.__SetTxtPos(self.cardSubs[i], dx + cx + 74, dy + cy + 46)
						if ent["badge"]:
							self.cardBadges[i].SetText(ent["badge"])
							self.cardBadges[i].Show()
							self.__SetTxtPos(self.cardBadges[i], dx + cx + 37, dy + cy + 54)
						else:
							self.cardBadges[i].Hide()

					self.iconSlotWnd.RefreshSlot()

				def OnMouseWheel(self, nLen):
					totalRows = (len(self.entries) + 1) / 2
					if totalRows <= 3:
						return True
					step = 1.0 / float(max(1, totalRows - 3))
					self.scrollPos = max(0.0, min(1.0, self.scrollPos + (-step if nLen > 0 else step)))
					self.__RefreshVisibleCards()
					return True

				def OnMouseLeftButtonDown(self):
					self._pressedInside = True
					mx, my = wndMgr.GetMousePosition()
					dx, dy, dw, dh = self.__GetDialogRect()
					if (dx + dw - 24) <= mx <= (dx + dw) and (dy + 114) <= my <= (dy + 344):
						self.isDraggingScroll = True
						self.scrollPos = max(0.0, min(1.0, float(my - (dy + 114)) / 220.0))
						self.__RefreshVisibleCards()
					return True

				def OnMouseLeftButtonUp(self):
					if not getattr(self, "_pressedInside", False):
						return True
					self._pressedInside = False
					if self.isDraggingScroll:
						self.isDraggingScroll = False
						return True

					mx, my = wndMgr.GetMousePosition()
					dx, dy, dw, dh = self.__GetDialogRect()
					if not (dx <= mx <= dx + dw and dy <= my <= dy + dh):
						self.Hide()
						return True

					relX, relY = mx - dx, my - dy
					if 64 <= relY <= 102:
						if 20 <= relX <= 312 and self.activeTab != 0:
							self.activeTab = 0
							self.scrollPos = 0.0
							self.__CollectEntries()
							self.__RefreshVisibleCards()
							return True
						elif 324 <= relX <= 616 and self.activeTab != 1:
							self.activeTab = 1
							self.scrollPos = 0.0
							self.__CollectEntries()
							self.__RefreshVisibleCards()
							return True

					totalRows = (len(self.entries) + 1) / 2
					maxStartRow = max(0, totalRows - 3)
					startIdx = int(round(self.scrollPos * maxStartRow)) * 2
					for i in xrange(self.CARD_COUNT):
						eIdx = startIdx + i
						if eIdx >= len(self.entries):
							break
						cx, cy = 20 + (i % 2) * 298, 114 + (i / 2) * 78
						if cx <= relX <= cx + 290 and cy <= relY <= cy + 70:
							ent = self.entries[eIdx]
							if ent["kind"] == "SKILL":
								player.RequestAddLocalQuickSlot(self.targetLocalSlot, player.SLOT_TYPE_SKILL, ent["slot"])
							elif ent["kind"] == "EMOTE":
								player.RequestAddLocalQuickSlot(self.targetLocalSlot, player.SLOT_TYPE_EMOTION, ent["slot"])
							else:
								player.RequestAddLocalQuickSlot(self.targetLocalSlot, player.SLOT_TYPE_INVENTORY, ent["slot"])
							self.Hide()
							try:
								snd.PlaySound("sound/ui/pick.wav")
							except:
								pass
							if ownerProxy:
								ownerProxy.RefreshQuickSlot()
							return True

					if (dw - 196) <= relX <= (dw - 20) and (dh - 50) <= relY <= (dh - 12):
						self.Hide()
						return True
					return True

				def OnRender(self):
					try:
						if mobileInput:
							mobileInput.EndWindowScale()
					except:
						pass
					sw, sh = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
					dx, dy, dw, dh = self.__GetDialogRect()

					if self.isDraggingScroll:
						if mobileInput and not mobileInput.IsUiTouchDown():
							self.isDraggingScroll = False
						else:
							_, my = wndMgr.GetMousePosition()
							self.scrollPos = max(0.0, min(1.0, float(my - (dy + 114)) / 220.0))
							self.__RefreshVisibleCards()

					grp.SetColor(0x88000000); grp.RenderBar(0, 0, sw, sh)
					grp.SetColor(0xD814110E); grp.RenderBar(dx, dy, dw, dh)
					grp.SetColor(0xFF6E5A3A); grp.RenderBox(dx, dy, dw, dh)
					grp.SetColor(0xFF2A231B); grp.RenderBox(dx + 2, dy + 2, dw - 4, dh - 4)

					self.__SetTxtPos(self.titleTxt, dx + 22, dy + 22)
					self.__SetTxtPos(self.subTxt, dx + 22, dy + 44)

					tY, tW, tH = dy + 64, 292, 36
					if self.activeTab == 0:
						grp.SetColor(0xFF5C4722); grp.RenderBar(dx + 20, tY, tW, tH)
						grp.SetColor(0xFFF2B84B); grp.RenderBar(dx + 20, tY + tH - 3, tW, 3)
						grp.SetColor(0xFFC89D48); grp.RenderBox(dx + 20, tY, tW, tH)
						self.tabSkillsTxt.SetPackedFontColor(0xFFFFFFFF)
					else:
						grp.SetColor(0xFF1A1714); grp.RenderBar(dx + 20, tY, tW, tH)
						grp.SetColor(0xFF3A3228); grp.RenderBox(dx + 20, tY, tW, tH)
						self.tabSkillsTxt.SetPackedFontColor(0xFFB5B0A8)
					self.__SetTxtPos(self.tabSkillsTxt, dx + 20 + tW / 2, tY + tH / 2)

					if self.activeTab == 1:
						grp.SetColor(0xFF5C4722); grp.RenderBar(dx + 324, tY, tW, tH)
						grp.SetColor(0xFFF2B84B); grp.RenderBar(dx + 324, tY + tH - 3, tW, 3)
						grp.SetColor(0xFFC89D48); grp.RenderBox(dx + 324, tY, tW, tH)
						self.tabItemsTxt.SetPackedFontColor(0xFFFFFFFF)
					else:
						grp.SetColor(0xFF1A1714); grp.RenderBar(dx + 324, tY, tW, tH)
						grp.SetColor(0xFF3A3228); grp.RenderBox(dx + 324, tY, tW, tH)
						self.tabItemsTxt.SetPackedFontColor(0xFFB5B0A8)
					self.__SetTxtPos(self.tabItemsTxt, dx + 324 + tW / 2, tY + tH / 2)

					grp.SetColor(0xFF2E271E); grp.RenderBox(dx + 14, dy + 108, dw - 28, 244)
					totalRows = (len(self.entries) + 1) / 2
					maxStartRow = max(0, totalRows - 3)
					startIdx = int(round(self.scrollPos * maxStartRow)) * 2

					if not self.entries:
						self.emptyHintTxt.Show()
						self.__SetTxtPos(self.emptyHintTxt, dx + dw / 2, dy + 230)
					else:
						self.emptyHintTxt.Hide()

					for i in xrange(self.CARD_COUNT):
						eIdx = startIdx + i
						if eIdx >= len(self.entries):
							continue
						cx = dx + 20 + (i % 2) * 298
						cy = dy + 114 + (i / 2) * 78
						grp.SetColor(0xE6221E19); grp.RenderBar(cx, cy, 290, 70)
						grp.SetColor(0xFF4A3F31); grp.RenderBox(cx, cy, 290, 70)
						if self.entries[eIdx]["badge"]:
							grp.SetColor(0xFF12100E); grp.RenderBar(cx + 25, cy + 47, 24, 14)
							grp.SetColor(0xFF7A6848); grp.RenderBox(cx + 25, cy + 47, 24, 14)

					if totalRows > 3:
						sbX, sbY, sbH = dx + dw - 10, dy + 114, 230
						grp.SetColor(0xFF0C0A08); grp.RenderBar(sbX, sbY, 4, sbH)
						thumbY = sbY + int((sbH - 28) * self.scrollPos)
						grp.SetColor(0xFFD6A34A); grp.RenderBar(sbX - 1, thumbY, 6, 28)

					cX, cY = dx + dw - 196, dy + dh - 50
					grp.SetColor(0xFF1E1B17); grp.RenderBar(cX, cY, 176, 38)
					grp.SetColor(0xFF4A3F31); grp.RenderBox(cX, cY, 176, 38)
					self.__SetTxtPos(self.cancelTxt, cX + 88, cY + 19)

			self.assignSlotDialog = _AssignCircleModal()

		def __OnLongPressQuickSlot(self, localSlotIdx):
			if localSlotIdx < 0 or localSlotIdx >= len(self.slotNodes):
				return
			(Type, Position) = player.GetLocalQuickSlot(localSlotIdx)
			if Type == player.SLOT_TYPE_NONE:
				return
			self.detachTargetSlot = localSlotIdx
			globalSlot = player.LocalQuickSlotIndexToGlobalQuickSlotIndex(localSlotIdx)
			# Pass 0 as itemIndex so _UpdateMobileAttachedGhost never mistakes globalSlot for an item Vnum!
			mouseModule.mouseController.AttachObject(self.taskBar, player.SLOT_TYPE_QUICK_SLOT, globalSlot, 0)
			try:
				snd.PlaySound("sound/ui/pick.wav")
			except:
				pass

			node = self.slotNodes[localSlotIdx]
			nx, ny = node.GetGlobalPosition()
			nw = node.GetWidth()
			self._qsDetachOriginX = nx + nw / 2
			self._qsDetachOriginY = ny + nw / 2
			self._qsDetachTouchWasDown = True

			gw = getattr(self, "quickSlotGhostWnd", None)
			if gw and getattr(gw, "slotWnd", None):
				sw = gw.slotWnd
				sw.ClearSlot(0)
				if Type == player.SLOT_TYPE_INVENTORY:
					itemIdx = player.GetItemIndex(Position)
					if itemIdx > 0:
						sw.SetItemSlot(0, itemIdx, 0)
				elif Type == player.SLOT_TYPE_SKILL:
					sIdx = player.GetSkillIndex(Position)
					if sIdx > 0:
						sGrade = player.GetSkillGrade(Position)
						sLevel = player.GetSkillLevel(Position)
						sw.SetSkillSlotNew(0, sIdx, sGrade, sLevel)
				elif Type == player.SLOT_TYPE_EMOTION:
					sw.SetEmotionSlot(0, Position)
				sw.RefreshSlot()
				gw.SetPosition(self._qsDetachOriginX - 16, self._qsDetachOriginY - 16)
				gw.Show()
				gw.SetTop()

		def _UpdateQuickSlotDetachedGhost(self, rx, ry, isTouchDown):
			gw = getattr(self, "quickSlotGhostWnd", None)
			if not gw:
				return
			if not mouseModule.mouseController.isAttached() or mouseModule.mouseController.GetAttachedType() != player.SLOT_TYPE_QUICK_SLOT:
				if gw.IsShow():
					gw.Hide()
				self.detachTargetSlot = -1
				return

			if rx > 0 and ry > 0:
				gw.SetPosition(int(rx - 16), int(ry - 16))
				if not gw.IsShow():
					gw.Show()
				gw.SetTop()

			# If the finger was held from the 2.0s detach and then released:
			if self._qsDetachTouchWasDown and not isTouchDown:
				self._qsDetachTouchWasDown = False
				distFromOrigin = math.hypot(rx - self._qsDetachOriginX, ry - self._qsDetachOriginY)
				if distFromOrigin > 38.0:
					# Check if released onto one of the 8 QuickSlots to move/swap it
					targetSlot = -1
					for idx, node in enumerate(self.slotNodes):
						sx, sy = node.GetGlobalPosition()
						sw = node.GetWidth()
						if (sx - 6) <= rx <= (sx + sw + 6) and (sy - 6) <= ry <= (sy + sw + 6):
							targetSlot = idx
							break
					if targetSlot >= 0:
						self.taskBar.AddQuickSlot(targetSlot)
					else:
						# Released outside all 8 QuickSlots -> Throw it away!
						attachedGlobalSlot = mouseModule.mouseController.GetAttachedSlotNumber()
						player.RequestDeleteGlobalQuickSlot(attachedGlobalSlot)
						mouseModule.mouseController.DeattachObject()
						self.RefreshQuickSlot()
					self.detachTargetSlot = -1
					gw.Hide()

		def __OnConfirmDetachSlot(self):
			pass

		def __OnCancelDetachSlot(self):
			pass

		def SetEditLayoutMode(self, enable):
			self.editLayoutMode = bool(enable)
			self.selectedEditWidget = None
			for w in self.customizableWidgets.values():
				w.editMode = self.editLayoutMode
				w.isSelectedInEdit = False
				w.isDraggingInEdit = False
			if self.editToolbar:
				if self.editLayoutMode:
					sw = wndMgr.GetScreenWidth()
					self.editToolbar.SetPosition((sw - self.editToolbar.GetWidth()) / 2, 54)
					self.editToolbar.title.SetText("«”Õ» √Ì “— · Õ—ÌﬂÂ")
					self.editToolbar.Show()
					self.editToolbar.SetTop()
				else:
					self.editToolbar.Hide()
					SaveMobileUIConfig()

		def __OnSelectWidgetInEditMode(self, widget):
			# If a slot/button is ALREADY being dragged by a finger, block any second simultaneous touch from hijacking the drag!
			if self.selectedEditWidget and self.selectedEditWidget is not widget and self.selectedEditWidget.isDraggingInEdit:
				return False
			self.selectedEditWidget = widget
			for w in self.customizableWidgets.values():
				w.isSelectedInEdit = (w is widget)
			if self.editToolbar and widget:
				pct = int(round(widget.indivScale * 100.0))
				self.editToolbar.title.SetText("«·ÕÃ„: %d%%" % pct)
			return True

		def __OnFinishDragWidgetInEditMode(self, widget):
			if not widget or not widget.customKey:
				return
			sw = max(1, wndMgr.GetScreenWidth())
			sh = max(1, wndMgr.GetScreenHeight())
			gx, gy = widget.GetGlobalPosition()
			cfg = LoadMobileUIConfig()
			cdict = cfg.setdefault("customButtons", {})
			entry = cdict.get(widget.customKey, {})
			entry["rx"] = round(float(gx) / float(sw), 4)
			entry["ry"] = round(float(gy) / float(sh), 4)
			entry["scale"] = round(float(widget.indivScale), 2)
			cdict[widget.customKey] = entry
			SaveMobileUIConfig()

		def __OnEditScaleUp(self):
			w = self.selectedEditWidget
			if not w:
				return
			newSc = min(1.80, round(w.indivScale + 0.10, 2))
			w.SetScaleAndAlpha(self.actionScale, self.actionAlpha, newSc)
			if w is self.btnPageFlip:
				self.pageText.SetPosition(self.btnPageFlip.GetWidth() / 2, max(8, self.btnPageFlip.GetHeight() / 2 - 8))
			self.__OnSelectWidgetInEditMode(w)
			self.__OnFinishDragWidgetInEditMode(w)

		def __OnEditScaleDown(self):
			w = self.selectedEditWidget
			if not w:
				return
			newSc = max(0.50, round(w.indivScale - 0.10, 2))
			w.SetScaleAndAlpha(self.actionScale, self.actionAlpha, newSc)
			if w is self.btnPageFlip:
				self.pageText.SetPosition(self.btnPageFlip.GetWidth() / 2, max(8, self.btnPageFlip.GetHeight() / 2 - 8))
			self.__OnSelectWidgetInEditMode(w)
			self.__OnFinishDragWidgetInEditMode(w)

		def __OnEditClearSelectedSlot(self):
			w = self.selectedEditWidget
			if w and hasattr(w, "localSlotIdx"):
				globalSlot = player.LocalQuickSlotIndexToGlobalQuickSlotIndex(w.localSlotIdx)
				player.RequestDeleteGlobalQuickSlot(globalSlot)
				self.RefreshQuickSlot()

		def __OnEditResetLayout(self):
			cfg = LoadMobileUIConfig()
			cfg["customButtons"] = {}
			for w in self.customizableWidgets.values():
				w.SetScaleAndAlpha(self.actionScale, self.actionAlpha, 1.0)
			self.UpdateLayout(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
			SaveMobileUIConfig()

		def ApplyConfig(self, cfg):
			if not isinstance(cfg, dict):
				return
			self.joyShow = bool(cfg.get("joyShow", 1))
			self.joyScale = max(0.5, min(1.5, float(cfg.get("joyScale", 1.0))))
			self.joyAlpha = max(0.0, min(1.0, float(cfg.get("joyAlpha", 0.85))))
			self.actionShow = bool(cfg.get("actionShow", 1))
			self.actionScale = max(0.5, min(1.5, float(cfg.get("actionScale", 1.0))))
			self.actionAlpha = max(0.0, min(1.0, float(cfg.get("actionAlpha", 0.90))))

			self.joyBase.SetSize(160, 160)
			self.joyBase.SetScale(self.joyScale, self.joyScale)
			_SetImageAlpha(self.joyBase, self.joyAlpha)
			self.joyKnob.SetSize(76, 76)
			self.joyKnob.SetScale(self.joyScale, self.joyScale)
			_SetImageAlpha(self.joyKnob, self.joyAlpha)
			self.joyKnobActive.SetSize(76, 76)
			self.joyKnobActive.SetScale(self.joyScale, self.joyScale)
			_SetImageAlpha(self.joyKnobActive, min(1.0, self.joyAlpha + 0.15))

			if not self.joyShow or self.joyAlpha <= 0.01:
				self.joyBase.Hide()
				self.joyKnob.Hide()
				self.joyKnobActive.Hide()
			elif not getattr(self, "joyFloating", False):
				self.joyBase.Show()
				self.joyKnob.Show()

			cdict = cfg.get("customButtons", {}) if isinstance(cfg.get("customButtons"), dict) else {}
			showAction = (self.actionShow and self.actionAlpha > 0.01)

			self.isClassicHud = _ClassicHudOf(cfg)
			leftColKeys = ("btn_chat", "btn_emote", "btn_auto", "btn_quest")

			for key, w in self.customizableWidgets.items():
				indivSc = float(cdict.get(key, {}).get("scale", 1.0))
				btnAlpha = 1.0 if key == "btn_chat" else self.actionAlpha
				w.SetScaleAndAlpha(self.actionScale, btnAlpha, indivSc)
				if self.isClassicHud and key in leftColKeys:
					w.Hide()
				elif showAction or key == "btn_chat":
					w.Show()
				else:
					w.Hide()

			self._lastAtkBtnSize = -1
			self.__RefreshAttackButtonWeapon()

			self.pageText.SetPosition(self.btnPageFlip.GetWidth() / 2, max(8, self.btnPageFlip.GetHeight() / 2 - 8))

			if self.topMenuBar:
				self.topMenuBar.ApplyScaleAndAlpha(cfg.get("topBarScale", 1.0), cfg.get("topBarAlpha", 0.92))
				if self.isClassicHud:
					self.topMenuBar.Hide()
			if self.statusHUD:
				self.statusHUD.ApplyScaleAndAlpha(cfg.get("hudScale", 1.0), cfg.get("hudAlpha", 0.95))
				if self.isClassicHud:
					self.statusHUD.Hide()
					if getattr(self.statusHUD, "expBox", None):
						self.statusHUD.expBox.Hide()

			self.UpdateLayout(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())

		def UpdateLayout(self, sw, sh):
			if sw <= 0 or sh <= 0:
				return
			self.screenWidth = sw
			self.screenHeight = sh

			if self.topMenuBar:
				self.topMenuBar.UpdateLayout(sw, sh)

			if self.statusHUD:
				self.statusHUD.UpdateBottomLeftLayout(sw, sh)

			jScale = self.joyScale
			self.joyRadius = int(60 * jScale)
			joyHalfBase = int(80 * jScale)
			joyHalfKnob = int(38 * jScale)
			self.joyCenterX = max(95, int(148 * jScale))
			self.joyCenterY = sh - max(95, int(138 * jScale))

			# Royale2 Left-Edge Action Column ó Emote button placed high above the joystick so its popup bar never touches the joystick!
			leftColX = 14
			colStepY = max(54, int(56 * self.actionScale))
			colBottomY = sh - max(108, int(116 * self.actionScale))
			self.btnAutoCombat.SetPosition(leftColX, colBottomY)
			self.btnChatToggle.SetPosition(leftColX, colBottomY - colStepY)
			self.btnEmote.SetPosition(leftColX, colBottomY - colStepY * 2)
			self.btnQuestQuick.SetPosition(leftColX, colBottomY - colStepY * 3)

			self.joyCenterX = max(168, leftColX + self.btnEmote.GetWidth() + joyHalfBase + 26)
			self.joyCenterY = sh - max(98, int(124 * jScale))

			if getattr(self, "emoteBarPopup", None):
				ex, ey = self.btnEmote.GetGlobalPosition()
				safeEmoteY = min(ey, self.joyCenterY - joyHalfBase - 58)
				self.emoteBarPopup.SetPosition(ex + self.btnEmote.GetWidth() + 10, max(72, safeEmoteY))

			classicLiftY = 36 if getattr(self, "isClassicHud", False) else 0
			self.joyCenterX = max(125, int(138 * jScale)) if getattr(self, "isClassicHud", False) else max(165, leftColX + self.btnEmote.GetWidth() + joyHalfBase + 22)
			self.joyCenterY = sh - max(98, int(124 * jScale)) - classicLiftY

			# Also move closed ChatWindow higher above left column when using default (non-dragged) chat position
			cfg = LoadMobileUIConfig()
			if int(cfg.get("chatX", -1)) < 0 and int(cfg.get("chatY", -1)) < 0:
				itf = constInfo.GetInterfaceInstance() if hasattr(constInfo, "GetInterfaceInstance") else None
				chatWnd = getattr(itf, "wndChat", None) if itf else getattr(constInfo, "_g_mobileChatWnd", None)
				if chatWnd and not chatWnd.IsEditMode():
					targetChatY = max(64, colBottomY - colStepY * 3 - 24)
					chatWnd._allowCustomPosOverride = True
					chatWnd.SetPosition(14, targetChatY)
					chatWnd._allowCustomPosOverride = False

			self.joyBase.SetPosition(self.joyCenterX - joyHalfBase, self.joyCenterY - joyHalfBase)
			self.joyKnob.SetPosition(self.joyCenterX - joyHalfKnob, self.joyCenterY - joyHalfKnob)
			self.joyKnobActive.SetPosition(self.joyCenterX - joyHalfKnob, self.joyCenterY - joyHalfKnob)

			if mobileInput:
				mobileInput.SetJoystickZone(self.joyCenterX, self.joyCenterY, int(86 * jScale))

			# floating stick: the client is told the zone; the pictures stay hidden until the stick is held
			self.joyFloating = False
			self.joyDrawX = self.joyCenterX
			self.joyDrawY = self.joyCenterY
			if mobileInput and hasattr(mobileInput, "SetJoystickFloating") and hasattr(mobileInput, "GetJoystickCenter"):
				try:
					if MOBILE_FLOATING_STICK:
						mobileInput.SetJoystickFloating(1, int(sw * MOBILE_FLOATING_STICK_ZONE), 0)
						self.joyFloating = True
					else:
						mobileInput.SetJoystickFloating(0, 0, 0)
				except:
					self.joyFloating = False
			if self.joyFloating:
				self.joyBase.Hide()
				self.joyKnob.Hide()
				self.joyKnobActive.Hide()

			# Larger, Non-Overlapping Right-Side Combat Cluster Layout
			aScale = self.actionScale
			atkHalf = self.btnAttack.GetWidth() / 2
			subW = self.btnTargetLock.GetWidth()

			atkCx = sw - int(152 * aScale)
			atkCy = sh - int(136 * aScale) - (36 if getattr(self, "isClassicHud", False) else 0)
			self.btnAttack.SetPosition(atkCx - atkHalf, atkCy - atkHalf)
			self.btnTargetLock.SetPosition(sw - subW - 8, atkCy + int(10 * aScale))
			self.btnLoot.SetPosition(sw - subW - 8, atkCy - int(70 * aScale))
			self.btnPageFlip.SetPosition(atkCx - int(190 * aScale), atkCy + int(14 * aScale))

			innerRadius = 128.0 * aScale
			innerAnglesDeg = [194.0, 224.0, 254.0, 284.0]
			for i in xrange(4):
				rad = math.radians(innerAnglesDeg[i])
				slotHalf = self.slotNodes[i].GetWidth() / 2
				sx = int(atkCx + math.cos(rad) * innerRadius) - slotHalf
				sy = int(atkCy + math.sin(rad) * innerRadius) - slotHalf
				self.slotNodes[i].SetPosition(sx, sy)

			outerRadius = 206.0 * aScale
			outerAnglesDeg = [192.0, 214.0, 236.0, 258.0, 280.0]
			mRad = math.radians(outerAnglesDeg[0])
			mHalf = self.btnMount.GetWidth() / 2
			self.btnMount.SetPosition(int(atkCx + math.cos(mRad) * outerRadius) - mHalf, int(atkCy + math.sin(mRad) * outerRadius) - mHalf)

			for i in xrange(4):
				rad = math.radians(outerAnglesDeg[i + 1])
				slotHalf = self.slotNodes[4 + i].GetWidth() / 2
				sx = int(atkCx + math.cos(rad) * outerRadius) - slotHalf
				sy = int(atkCy + math.sin(rad) * outerRadius) - slotHalf
				self.slotNodes[4 + i].SetPosition(sx, sy)

			# Apply saved per-character custom button positions
			cfg = LoadMobileUIConfig()
			cdict = cfg.get("customButtons", {}) if isinstance(cfg.get("customButtons"), dict) else {}
			for key, w in self.customizableWidgets.items():
				entry = cdict.get(key)
				if isinstance(entry, dict) and "rx" in entry and "ry" in entry:
					cx = max(0, min(sw - w.GetWidth(), int(float(entry["rx"]) * sw)))
					cy = max(0, min(sh - w.GetHeight(), int(float(entry["ry"]) * sh)))
					w.SetPosition(cx, cy)

		def __SyncMobileMiniMapLayout(self):
			itf = constInfo.GetInterfaceInstance() if hasattr(constInfo, "GetInterfaceInstance") else None
			isClassic = getattr(self, "isClassicHud", False)
			mg = getattr(itf, "wndMiniGame", None) if itf else None
			if mg and mg.IsShow():
				sw = wndMgr.GetScreenWidth()
				targetMgX = sw - 236
				targetMgY = 6 if isClassic else 54
				mgx, mgy = mg.GetGlobalPosition()
				if abs(mgy - targetMgY) > 2 or abs(mgx - targetMgX) > 4:
					_SetWidgetGlobalPos(mg, targetMgX, targetMgY)
				try:
					subMg = mg.GetChild("mini_game_window")
					if subMg:
						sgx, sgy = subMg.GetGlobalPosition()
						if abs(sgy - targetMgY) > 2 or abs(sgx - targetMgX) > 4:
							_SetWidgetGlobalPos(subMg, targetMgX, targetMgY)
				except:
					pass
			if isClassic:
				return
			if False:
				targetMgX = 0
				targetMgY = 54
				mgx, mgy = mg.GetGlobalPosition()
				if abs(mgy - targetMgY) > 2 or abs(mgx - targetMgX) > 4:
					_SetWidgetGlobalPos(mg, targetMgX, targetMgY)
				try:
					subMg = mg.GetChild("mini_game_window")
					if subMg:
						sgx, sgy = subMg.GetGlobalPosition()
						if abs(sgy - targetMgY) > 2 or abs(sgx - targetMgX) > 4:
							_SetWidgetGlobalPos(subMg, targetMgX, targetMgY)
				except:
					pass

			mm = getattr(itf, "wndMiniMap", None) if itf else None
			if not mm or not hasattr(mm, "ElementDictionary"):
				return
			ed = mm.ElementDictionary
			openWnd = ed.get("OpenWindow")
			if not openWnd:
				return

			# 1. Always hide the empty black socket image ("eventslot") on phones
			evSlot = ed.get("eventslot")
			if evSlot and evSlot.IsShow():
				evSlot.Hide()

			# 2. Arrange the 4 circular utility buttons neatly below PositionInfo (y = 180)
			# so BattleButton never covers ScaleUpButton (+) on the minimap
			ox, oy = openWnd.GetGlobalPosition()
			if ox > 0:
				rowY = oy + 180
				rowBtns = [
					ed.get("MailBoxButton"),
					ed.get("PartyMatchButton"),
					ed.get("eventInfo"),
					ed.get("BattleButton"),
				]
				xs = [ox + 2, ox + 36, ox + 70, ox + 104]
				for idx, btn in enumerate(rowBtns):
					if btn:
						bx, by = btn.GetGlobalPosition()
						if abs(bx - xs[idx]) > 2 or abs(by - rowY) > 2:
							_SetWidgetGlobalPos(btn, xs[idx], rowY)

				# 3. Lock PartyMatchEffect & MailBoxEffect to their buttons' exact coordinates
				pmBtn = ed.get("PartyMatchButton")
				pmEff = ed.get("PartyMatchEffect")
				if pmBtn and pmEff:
					px, py = pmBtn.GetGlobalPosition()
					ex, ey = pmEff.GetGlobalPosition()
					if abs(px - ex) > 1 or abs(py - ey) > 1:
						_SetWidgetGlobalPos(pmEff, px, py)

				mbBtn = ed.get("MailBoxButton")
				mbEff = ed.get("MailBoxEffect")
				if mbBtn and mbEff:
					mx, my = mbBtn.GetGlobalPosition()
					ex, ey = mbEff.GetGlobalPosition()
					if abs(mx - ex) > 1 or abs(my - ey) > 1:
						_SetWidgetGlobalPos(mbEff, mx, my)

		def __GetEquippedWeaponVnum(self):
			# Check main equipment weapon slot (EQUIPMENT_SLOT_START + 4 is WEAR_WEAPON)
			slotsToCheck = []
			if hasattr(player, "EQUIPMENT_SLOT_START"):
				slotsToCheck.append(player.EQUIPMENT_SLOT_START + 4)
			if hasattr(item, "EQUIPMENT_WEAPON"):
				slotsToCheck.append(item.EQUIPMENT_WEAPON)
			slotsToCheck.append(4)
			for eqSlot in slotsToCheck:
				try:
					vnum = player.GetItemIndex(eqSlot)
					if vnum > 0:
						return vnum
				except:
					pass
			return 0

		def __RefreshAttackButtonWeapon(self):
			if not getattr(self, "btnAttack", None) or not getattr(self, "atkWeaponImg", None):
				return
			vnum = self.__GetEquippedWeaponVnum()
			btnSz = self.btnAttack.GetWidth()
			if vnum != self._lastAtkWeaponVnum or btnSz != self._lastAtkBtnSize:
				self._lastAtkWeaponVnum = vnum
				self._lastAtkBtnSize = btnSz
				if vnum <= 0:
					self.atkWeaponImg.Hide()
				else:
					try:
						item.SelectItem(vnum)
						iconPath = item.GetIconImageFileName()
						self.atkWeaponImg.LoadImage(iconPath)
						iw = max(1, self.atkWeaponImg.GetWidth())
						ih = max(1, self.atkWeaponImg.GetHeight())
						self.atkWeaponImg.SetSize(iw, ih)
						# Fit any 32x32, 32x64, or 32x96 weapon proportionally inside the circular attack button
						diag = max(1.0, math.hypot(float(iw), float(ih)))
						sc = (float(btnSz) * 0.72) / diag
						self.atkWeaponImg.SetScale(sc, sc)
						posX = int((float(btnSz) - float(iw) * sc) * 0.5 + 0.5)
						posY = int((float(btnSz) - float(ih) * sc) * 0.5 + 0.5)
						self.atkWeaponImg.SetPosition(posX, posY)
						self.atkWeaponImg.Show()
					except:
						self.atkWeaponImg.Hide()
			if self.atkWeaponImg.IsShow():
				_SetImageAlpha(self.atkWeaponImg, min(1.0, self.actionAlpha + 0.15))

		def __HideMobileLevelUpAndHelpGameButtons(self):
			"""Permanently hides the floating PC STATUS (—›⁄ «·„” ÊÏ / “Ì«œ… «·„” ÊÏ), SKILL (“Ì«œ… «·„Â«—…), and HELP (?) buttons on mobile."""
			itf = constInfo.GetInterfaceInstance() if hasattr(constInfo, "GetInterfaceInstance") else None
			gb = getattr(itf, "wndGameButton", None) if itf else None
			if gb:
				bDict = getattr(gb, "gameButtonDict", None)
				if isinstance(bDict, dict):
					for k in ("STATUS", "SKILL", "HELP"):
						btn = bDict.get(k)
						if btn:
							if btn.IsShow():
								btn.Hide()
							if not getattr(btn, "_mobileLockedHidden", False):
								btn._mobileLockedHidden = True
								btn.SetPosition(-5000, -5000)
								btn.Show = lambda *a: None
			gInst = constInfo.GetGameInstance() if hasattr(constInfo, "GetGameInstance") else None
			if gInst:
				for attr in ("btnHelp", "helpButton"):
					hb = getattr(gInst, attr, None)
					if hb and hasattr(hb, "IsShow") and hb.IsShow():
						hb.Hide()

		def OnUpdate(self):
			# Re-apply mobile UI config as soon as the character name is loaded on world entry so defaults always execute on 1st launch
			curCharName = player.GetName() if hasattr(player, "GetName") else ""
			if curCharName and getattr(self, "_appliedConfigCharName", None) != curCharName:
				self._appliedConfigCharName = curCharName
				ApplyGlobalMobileUIConfig()

			sw = wndMgr.GetScreenWidth()
			sh = wndMgr.GetScreenHeight()
			if sw != self.screenWidth or sh != self.screenHeight:
				self.UpdateLayout(sw, sh)

			self.__RefreshAttackButtonWeapon()
			self.__SyncMobileMiniMapLayout()
			self.__HideMobileLevelUpAndHelpGameButtons()
			if getattr(self, "tutorialWnd", None):
				self.tutorialWnd.OnUpdateTutorial()

			if not mobileInput:
				return

			itf = constInfo.GetInterfaceInstance() if hasattr(constInfo, "GetInterfaceInstance") else None
			gInst = constInfo.GetGameInstance() if hasattr(constInfo, "GetGameInstance") else None
			affShower = getattr(gInst, "affectShower", None) if gInst else None
			wndChar = getattr(constInfo, "_g_wndCharacter", None)
			charDrawerOpen = bool(wndChar and wndChar.IsShow())
			sysDlg = getattr(itf, "dlgSystem", None) if itf else None
			optDlg = getattr(sysDlg, "gameOptionDlg", None) if sysDlg else None
			optDrawerOpen = bool(optDlg and optDlg.IsShow())
			chatDrawerOpen = bool(itf and getattr(itf, "wndChat", None) and itf.wndChat.IsEditMode())
			utilDrawerOpen = bool(getattr(self, "utilityDrawer", None) and self.utilityDrawer.IsShow())
			if chatDrawerOpen or charDrawerOpen or optDrawerOpen or utilDrawerOpen:
				if self.statusHUD and self.statusHUD.IsShow():
					self.statusHUD.Hide()
					if getattr(self.statusHUD, "testingBadge", None):
						self.statusHUD.testingBadge.Hide()
					if getattr(self.statusHUD, "expBox", None):
						self.statusHUD.expBox.Hide()
				if affShower and affShower.IsShow():
					affShower.Hide()
				for lb in (self.btnChatToggle, self.btnEmote, self.btnAutoCombat, self.btnQuestQuick):
					if lb and lb.IsShow():
						lb.ForceRelease()
						lb.Hide()
				if getattr(self, "emoteBarPopup", None) and self.emoteBarPopup.IsShow():
					self.emoteBarPopup.Hide()
				self.joyBase.Hide()
				self.joyKnob.Hide()
				self.joyKnobActive.Hide()
				return
			else:
				isClassic = getattr(self, "isClassicHud", False)
				if isClassic:
					if self.statusHUD and self.statusHUD.IsShow():
						self.statusHUD.Hide()
					if self.statusHUD and getattr(self.statusHUD, "expBox", None) and self.statusHUD.expBox.IsShow():
						self.statusHUD.expBox.Hide()
					if self.topMenuBar and self.topMenuBar.btnSys.IsShow():
						self.topMenuBar.Hide()
					for lb in (self.btnChatToggle, self.btnEmote, self.btnAutoCombat, self.btnQuestQuick):
						if lb and lb.IsShow():
							lb.Hide()
				else:
					if self.statusHUD and not self.statusHUD.IsShow():
						self.statusHUD.Show()
						if getattr(self.statusHUD, "testingBadge", None):
							self.statusHUD.testingBadge.Show()
						if getattr(self.statusHUD, "expBox", None):
							self.statusHUD.expBox.Show()
					if not self.btnChatToggle.IsShow():
						self.btnChatToggle.Show()
					if self.actionShow and self.actionAlpha > 0.01:
						for lb in (self.btnEmote, self.btnAutoCombat, self.btnQuestQuick):
							if lb and not lb.IsShow():
								lb.Show()
					if self.topMenuBar and not self.topMenuBar.btnSys.IsShow():
						self.topMenuBar.UpdateLayout(sw, sh)
				if affShower and not affShower.IsShow():
					affShower.Show()
				if self.joyShow and self.joyAlpha > 0.01 and not self.joyBase.IsShow() and not self.joyFloating:
					self.joyBase.Show()

			if self.statusHUD:
				self.statusHUD.OnUpdate()

			if self.editLayoutMode:
				if mobileInput and not mobileInput.IsUiTouchDown():
					for w in self.customizableWidgets.values():
						if w.isDraggingInEdit:
							w.isDraggingInEdit = False
							self.__OnFinishDragWidgetInEditMode(w)
					return
				w = self.selectedEditWidget
				if w and w.isDraggingInEdit:
					mx, my = wndMgr.GetMousePosition()
					nx = max(0, min(sw - w.GetWidth(), mx - w.dragOffsetX))
					ny = max(0, min(sh - w.GetHeight(), my - w.dragOffsetY))
					w.SetPosition(nx, ny)
				return

			joyHalfKnob = int(38 * self.joyScale)
			isActive, nx, ny, rawDx, rawDy = mobileInput.GetJoystickState()
			# where the stick is drawn: its fixed place, or (floating) where the finger went down
			drawX, drawY = self.joyCenterX, self.joyCenterY
			if self.joyFloating and isActive:
				try:
					center = mobileInput.GetJoystickCenter()
					drawX, drawY = int(center[0]), int(center[1])
				except:
					pass
			self.joyDrawX = drawX
			self.joyDrawY = drawY
			if not self.joyShow or self.joyAlpha <= 0.01:
				self.joyBase.Hide()
				self.joyKnob.Hide()
				self.joyKnobActive.Hide()
			elif self.joyFloating and not isActive:
				self.joyBase.Hide()
				self.joyKnob.Hide()
				self.joyKnobActive.Hide()
			elif isActive:
				dist = math.hypot(rawDx, rawDy)
				if dist > self.joyRadius and dist > 0.001:
					visDx = (rawDx / dist) * self.joyRadius
					visDy = (rawDy / dist) * self.joyRadius
				else:
					visDx = rawDx
					visDy = rawDy

				if self.joyFloating:
					joyHalfBaseNow = int(80 * self.joyScale)
					self.joyBase.SetPosition(drawX - joyHalfBaseNow, drawY - joyHalfBaseNow)
					if not self.joyBase.IsShow():
						self.joyBase.Show()
				self.joyKnobActive.SetPosition(int(drawX - joyHalfKnob + visDx), int(drawY - joyHalfKnob + visDy))
				self.joyKnobActive.Show()
				self.joyKnob.Hide()
			else:
				self.joyKnobActive.Hide()
				self.joyKnob.SetPosition(self.joyCenterX - joyHalfKnob, self.joyCenterY - joyHalfKnob)
				self.joyKnob.Show()

			if hasattr(mobileInput, "IsRectTouchHeld"):
				if self.actionShow and self.actionAlpha > 0.01:
					ax, ay = self.btnAttack.GetGlobalPosition()
					aw = self.btnAttack.GetWidth()
					atkHeld = (mobileInput.IsRectTouchHeld(ax, ay, aw, aw) != 0)
					if atkHeld and not self.btnAttack.isPressed:
						self.btnAttack.OnMouseLeftButtonDown()
					elif not atkHeld and self.btnAttack.isPressed:
						self.btnAttack.ForceRelease()
					elif atkHeld and self.btnAttack.isPressed:
						player.SetAttackKeyState(True)

					lx, ly = self.btnLoot.GetGlobalPosition()
					lw = self.btnLoot.GetWidth()
					lootHeld = (mobileInput.IsRectTouchHeld(lx, ly, lw, lw) != 0)
					if lootHeld and not self.btnLoot.isPressed:
						self.btnLoot.OnMouseLeftButtonDown()
					elif not lootHeld and self.btnLoot.isPressed:
						self.btnLoot.ForceRelease()

					for node in self.slotNodes:
						sx, sy = node.GetGlobalPosition()
						swNode = node.GetWidth()
						sHeld = (mobileInput.IsRectTouchHeld(sx, sy, swNode, swNode) != 0)
						node.CheckLongPress(sHeld)

				for b in (self.btnTargetLock, self.btnPageFlip, self.btnMount, self.btnChatToggle, self.btnEmote, self.btnAutoCombat, self.btnQuestQuick):
					if b and b.isPressed:
						bx, by = b.GetGlobalPosition()
						if not mobileInput.IsRectTouchHeld(bx, by, b.GetWidth(), b.GetHeight()):
							b.ForceRelease()

				if self.topMenuBar:
					for b in self.topMenuBar.buttons:
						if b.isPressed:
							bx, by = b.GetGlobalPosition()
							if not mobileInput.IsRectTouchHeld(bx, by, b.GetWidth(), b.GetHeight()):
								b.ForceRelease()
			elif not mobileInput.IsUiTouchDown():
				for b in (self.btnAttack, self.btnLoot, self.btnTargetLock, self.btnPageFlip, self.btnMount, self.btnChatToggle, self.btnEmote, self.btnAutoCombat, self.btnQuestQuick):
					if b and b.isPressed:
						b.ForceRelease()
				for node in self.slotNodes:
					node.CheckLongPress(False)
				if self.topMenuBar:
					self.topMenuBar.ReleaseAll()

			if self.isLootHeld:
				now = app.GetTime()
				if now - self.lastLootTime >= 0.18:
					self.lastLootTime = now
					player.PickCloseItem()

		def __OnPressAttack(self):
			player.SetAttackKeyState(True)

		def __OnReleaseAttack(self):
			player.SetAttackKeyState(False)

		def __OnPressLoot(self):
			self.isLootHeld = True
			self.lastLootTime = app.GetTime()
			player.PickCloseItem()

		def __OnReleaseLoot(self):
			self.isLootHeld = False

		def __OnClickTargetLock(self):
			if not mobileInput:
				return
			vid = mobileInput.FindNearestEnemyVID(2500.0, 1)
			if vid > 0 and chr.HasInstance(vid):
				player.SetTarget(vid)

		def __OnClickPageFlip(self):
			nextPage = (player.GetQuickPage() + 1) % 4
			player.SetQuickPage(nextPage)
			self.pageText.SetText(str(nextPage + 1))

		def __OnClickMount(self):
			if player.IsMountingHorse():
				net.SendChatPacket("/unmount")
			else:
				net.SendChatPacket("/ride")

		def __OnClickChatToggle(self):
			if getattr(self, "emoteBarPopup", None) and self.emoteBarPopup.IsShow():
				self.emoteBarPopup.Hide()
			interface = constInfo.GetInterfaceInstance()
			if interface and hasattr(interface, "wndChat") and interface.wndChat:
				if interface.wndChat.IsEditMode():
					interface.wndChat.CloseChat()
				else:
					interface.wndChat.OpenChat()

		def __OnClickEmoteToggle(self):
			if getattr(self, "emoteBarPopup", None):
				if self.emoteBarPopup.IsShow():
					self.emoteBarPopup.Hide()
				else:
					ex, ey = self.btnEmote.GetGlobalPosition()
					joyHalfBase = int(80 * self.joyScale)
					safeEmoteY = min(ey, self.joyCenterY - joyHalfBase - 58)
					self.emoteBarPopup.SetPosition(ex + self.btnEmote.GetWidth() + 10, max(72, safeEmoteY))
					self.emoteBarPopup.Show()
					self.emoteBarPopup.SetTop()

		def __OnClickAutoCombat(self):
			interface = constInfo.GetInterfaceInstance()
			if interface and hasattr(interface, "OpenAutohuntWindow"):
				interface.OpenAutohuntWindow()

		def __OnClickQuestQuick(self):
			interface = constInfo.GetInterfaceInstance()
			try:
				if interface and hasattr(interface, "ToggleCharacterWindow"):
					interface.ToggleCharacterWindow("QUEST")
					return
			except:
				pass
			wndChar = getattr(constInfo, "_g_wndCharacter", None)
			if wndChar:
				if wndChar.IsShow() and wndChar.GetState() == "QUEST":
					wndChar.Close()
				else:
					wndChar.Show()
					wndChar.SetState("QUEST")
			elif interface and hasattr(interface, "ToggleCharacterWindowStatusPage"):
				interface.ToggleCharacterWindowStatusPage()

		def __OnSelectEmptySlot(self, slotIndex):
			if mouseModule.mouseController.isAttached():
				self.taskBar.AddQuickSlot(slotIndex)
				if self.detachPopup:
					self.detachPopup.Hide()
			elif self.assignSlotDialog:
				self.assignSlotDialog.OpenForSlot(slotIndex)

		def __OnSelectItemSlot(self, slotIndex):
			if mouseModule.mouseController.isAttached():
				self.taskBar.AddQuickSlot(slotIndex)
				if self.detachPopup:
					self.detachPopup.Hide()
			else:
				player.RequestUseLocalQuickSlot(slotIndex)

		def __OnUnselectItemSlot(self, slotIndex):
			if mouseModule.mouseController.isAttached():
				mouseModule.mouseController.DeattachObject()
				if self.detachPopup:
					self.detachPopup.Hide()
			else:
				player.RequestUseLocalQuickSlot(slotIndex)

		def RefreshQuickSlot(self):
			pageNum = player.GetQuickPage()
			self.pageText.SetText(str(pageNum + 1))

			for slotIndex in xrange(8):
				if slotIndex >= len(self.slotNodes):
					break
				node = self.slotNodes[slotIndex]
				slotWnd = node.slotWnd
				gLbl = getattr(node, "gradeLabel", None)
				(Type, Position) = player.GetLocalQuickSlot(slotIndex)

				if player.SLOT_TYPE_NONE == Type:
					slotWnd.ClearSlot(slotIndex)
					slotWnd.RefreshSlot()
					if gLbl:
						gLbl.Hide()
					continue

				if player.SLOT_TYPE_INVENTORY == Type:
					itemIndex = player.GetItemIndex(Position)
					itemCount = player.GetItemCount(Position)
					if itemCount <= 1:
						itemCount = 0

					if constInfo.IS_AUTO_POTION(itemIndex):
						metinSocket = [player.GetItemMetinSocket(Position, j) for j in xrange(player.METIN_SOCKET_MAX_NUM)]
						if 0 != int(metinSocket[0]):
							slotWnd.ActivateSlot(slotIndex)
						else:
							slotWnd.DeactivateSlot(slotIndex)

					slotWnd.SetItemSlot(slotIndex, itemIndex, 0)
					if gLbl:
						if itemCount > 1:
							gLbl.SetPackedFontColor(0xFFE8E2D8)
							gLbl.SetText(str(itemCount))
							gLbl.Show()
						else:
							gLbl.Hide()

				elif player.SLOT_TYPE_SKILL == Type:
					skillIndex = player.GetSkillIndex(Position)
					if 0 == skillIndex:
						slotWnd.ClearSlot(slotIndex)
						slotWnd.RefreshSlot()
						if gLbl:
							gLbl.Hide()
						continue

					skillType = skill.GetSkillType(skillIndex)
					if skill.SKILL_TYPE_GUILD == skillType:
						import guild
						skillGrade = 0
						skillLevel = guild.GetSkillLevel(Position)
					else:
						skillGrade = player.GetSkillGrade(Position)
						skillLevel = player.GetSkillLevel(Position)

					slotWnd.SetSkillSlotNew(slotIndex, skillIndex, skillGrade, skillLevel)
					slotWnd.SetSlotCount(slotIndex, 0)
					slotWnd.SetCoverButton(slotIndex)

					if gLbl:
						if skillGrade >= 3:
							gLbl.SetPackedFontColor(0xFFFF8A80)
							gLbl.SetText("P")
							gLbl.Show()
						elif skillGrade == 2:
							gLbl.SetPackedFontColor(0xFFFFD740)
							gLbl.SetText("G%d" % max(1, skillLevel))
							gLbl.Show()
						elif skillGrade == 1:
							gLbl.SetPackedFontColor(0xFFFFE082)
							gLbl.SetText("M%d" % max(1, skillLevel))
							gLbl.Show()
						elif skillLevel > 0:
							gLbl.SetPackedFontColor(0xFFD6CEC2)
							gLbl.SetText(str(skillLevel))
							gLbl.Show()
						else:
							gLbl.Hide()

					if player.IsSkillCoolTime(Position):
						(coolTime, elapsedTime) = player.GetSkillCoolTime(Position)
						slotWnd.SetSlotCoolTime(slotIndex, coolTime, elapsedTime)

					if player.IsSkillActive(Position):
						slotWnd.ActivateSlot(slotIndex)

				elif player.SLOT_TYPE_EMOTION == Type:
					slotWnd.SetEmotionSlot(slotIndex, Position)
					slotWnd.SetCoverButton(slotIndex)
					slotWnd.SetSlotCount(slotIndex, 0)
					if gLbl:
						gLbl.Hide()

				slotWnd.RefreshSlot()

		def OnUseSkill(self, usedSlotIndex, coolTime):
			for slotIndex in xrange(8):
				(Type, Position) = player.GetLocalQuickSlot(slotIndex)
				if Type == player.SLOT_TYPE_SKILL and usedSlotIndex == Position:
					self.slotNodes[slotIndex].slotWnd.SetSlotCoolTime(slotIndex, coolTime)
					return

		def OnActivateSkill(self, usedSlotIndex):
			for slotIndex in xrange(8):
				(Type, Position) = player.GetLocalQuickSlot(slotIndex)
				if Type == player.SLOT_TYPE_SKILL and usedSlotIndex == Position:
					self.slotNodes[slotIndex].slotWnd.ActivateSlot(slotIndex)
					return

		def OnDeactivateSkill(self, usedSlotIndex):
			for slotIndex in xrange(8):
				(Type, Position) = player.GetLocalQuickSlot(slotIndex)
				if Type == player.SLOT_TYPE_SKILL and usedSlotIndex == Position:
					self.slotNodes[slotIndex].slotWnd.DeactivateSlot(slotIndex)
					return

		def Hide(self):
			self.SetEditLayoutMode(False)
			if getattr(self, "tutorialWnd", None):
				if getattr(self.tutorialWnd, "skipBtn", None):
					self.tutorialWnd.skipBtn.Hide()
				self.tutorialWnd.Hide()
			if getattr(self, "utilityDrawer", None):
				self.utilityDrawer.Hide()
			if getattr(self, "quickSlotGhostWnd", None):
				self.quickSlotGhostWnd.Hide()
			if getattr(self, "assignSlotDialog", None):
				self.assignSlotDialog.Hide()
			if getattr(self, "emoteBarPopup", None):
				self.emoteBarPopup.Hide()
			if getattr(self, "touchFxOverlay", None):
				self.touchFxOverlay.Hide()
			for b in (self.btnAttack, self.btnLoot, self.btnTargetLock, self.btnPageFlip, self.btnMount, self.btnChatToggle, self.btnEmote, self.btnAutoCombat, self.btnQuestQuick):
				if b:
					b.ForceRelease()
					b.Hide()
			if self.topMenuBar:
				self.topMenuBar.Hide()
			self.joyBase.Hide()
			self.joyKnob.Hide()
			self.joyKnobActive.Hide()
			for node in self.slotNodes:
				node.Hide()

			if self.statusHUD:
				if getattr(self.statusHUD, "testingBadge", None):
					self.statusHUD.testingBadge.Hide()
				if getattr(self.statusHUD, "pickupFeed", None):
					self.statusHUD.pickupFeed.Hide()
				if getattr(self.statusHUD, "expBox", None):
					self.statusHUD.expBox.Hide()
				if getattr(self.statusHUD, "expToolTip", None):
					self.statusHUD.expToolTip.Hide()
				self.statusHUD.Hide()

		def Destroy(self):
			constInfo.MOBILE_CONTROLS_INSTANCE = None
			self.Hide()
			if getattr(self, "tutorialWnd", None):
				if getattr(self.tutorialWnd, "skipBtn", None):
					self.tutorialWnd.skipBtn.Hide()
					self.tutorialWnd.skipBtn = None
				self.tutorialWnd.Hide()
				self.tutorialWnd = None
			if getattr(self, "utilityDrawer", None):
				self.utilityDrawer.Hide()
				self.utilityDrawer = None
			if getattr(self, "emoteBarPopup", None):
				self.emoteBarPopup.Hide()
				self.emoteBarPopup = None
			if getattr(self, "touchFxOverlay", None):
				self.touchFxOverlay.Hide()
				self.touchFxOverlay = None
			if self.editToolbar:
				self.editToolbar.Hide()
				self.editToolbar = None
			if self.detachPopup:
				self.detachPopup.Hide()
				self.detachPopup = None
			if self.topMenuBar:
				self.topMenuBar.Destroy()
				self.topMenuBar = None
			if self.statusHUD:
				if getattr(self.statusHUD, "testingBadge", None):
					self.statusHUD.testingBadge.Hide()
					self.statusHUD.testingBadge = None
				if getattr(self.statusHUD, "energyToolTip", None):
					self.statusHUD.energyToolTip.Hide()
					self.statusHUD.energyToolTip = None
				if getattr(self.statusHUD, "expToolTip", None):
					self.statusHUD.expToolTip.Hide()
					self.statusHUD.expToolTip = None
				if getattr(self.statusHUD, "expBox", None):
					self.statusHUD.expBox.Hide()
					self.statusHUD.expBox = None
				self.statusHUD = None
			self.customizableWidgets = {}
			self.slotNodes = []
			self.joyBase = None
			self.joyKnob = None
			self.joyKnobActive = None
			self.btnAttack = None
			self.btnTargetLock = None
			self.btnLoot = None
			self.btnPageFlip = None
			self.btnMount = None
			self.btnChatToggle = None
			self.btnEmote = None
			self.btnAutoCombat = None
			self.btnQuestQuick = None
			self.taskBar = None

if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR:
	class ExpandedMoneyTaskBar(ui.ScriptWindow):

		def __init__(self):
			ui.Window.__init__(self)

			self.wndMoney = None
			self.wndMoneySlot = None
			self.wndMoneyIcon = None

			if app.ENABLE_CHEQUE_SYSTEM:
				self.wndCheque = None
				self.wndChequeSlot = None
				self.wndChequeIcon = None
			if app.ENABLE_GEM_SYSTEM:
				self.wndGem = None
				self.wndGemSlot = None
				self.wndGemIcon = None

		def BindInterfaceClass(self, interface):
			self.interface = interface
		
			if app.ENABLE_WON_EXCHANGE_WINDOW and self.interface:
				if self.wndChequeSlot:
					self.wndChequeSlot.SetEvent(ui.__mem_func__(self.interface.ToggleWonExchangeWindow))

		def __del__(self):
			ui.Window.__del__(self)

		def Destroy(self):
			self.wndMoney = None
			self.wndMoneySlot = None
			self.wndMoneyIcon = None
			if app.ENABLE_CHEQUE_SYSTEM:
				self.wndCheque = None
				self.wndChequeSlot = None
				self.wndChequeIcon = None
			if app.ENABLE_GEM_SYSTEM:
				self.wndGem = None
				self.wndGemSlot = None
				self.wndGemIcon = None

		def LoadWindow(self):
			try:
				pyScrLoader = ui.PythonScriptLoader()
				pyScrLoader.LoadScriptFile(self, "UIScript/ExpandedMoneyTaskbar.py")

				self.wndMoney = self.GetChild("Money")
				self.wndMoneyIcon = self.GetChild("Money_Icon")
				self.wndMoneySlot = self.GetChild("Money_Slot")

				if app.ENABLE_CHEQUE_SYSTEM:
					self.wndCheque = self.GetChild("Cheque")
					self.wndChequeIcon = self.GetChild("Cheque_Icon")
					self.wndChequeSlot = self.GetChild("Cheque_Slot")

				if app.ENABLE_GEM_SYSTEM:
					self.wndGem = self.GetChild("Gem")
					self.wndGemIcon = self.GetChild("Gem_Icon")
					self.wndGemSlot = self.GetChild("Gem_Slot")

			except:
				import exception
				exception.Abort("ExpandedMoneyTaskBar.LoadWindow.LoadObject")

		def GetMoneySlot(self):
				if self.wndMoneySlot:
					return self.wndMoneySlot
				else:
					return None
		def GetMoney(self):
				if self.wndMoney:
					return self.wndMoney
				else:
					return None
		def GetMoneyIcon(self):
				if self.wndMoneyIcon:
					return self.wndMoneyIcon
				else:
					return None

		if app.ENABLE_CHEQUE_SYSTEM:
			def GetCheque(self):
				if self.wndCheque:
					return self.wndCheque
				else:
					return None
			def GetChequeSlot(self):
				if self.wndChequeSlot:
					return self.wndChequeSlot
				else:
					return None
			def GetChequeIcon(self):
				if self.wndChequeIcon:
					return self.wndChequeIcon
				else:
					return None

		if app.ENABLE_GEM_SYSTEM:
			def GetGem(self):
				if self.wndGem:
					return self.wndGem
				else:
					return None
			def GetGemSlot(self):
				if self.wndGemSlot:
					return self.wndGemSlot
				else:
					return None
			def GetGemIcon(self):
				if self.wndGemIcon:
					return self.wndGemIcon
				else:
					return None

##		def SetTop(self):
##			super(ExpandedTaskBar, self).SetTop()
##			for button in self.toggleButtonDict.values():
##				button.SetTop()

		def Show(self):
			if getattr(app, "ENABLE_OPENGL", 0) and not (hasattr(constInfo, "IsMobileClassicMode") and constInfo.IsMobileClassicMode()):
				self.Hide()
				return
			self.SetTop()
			ui.ScriptWindow.Show(self)

		def Close(self):
			self.Hide()

		def OnPressEscapeKey(self):
			self.Close()
			return True
#-------------------ExpandedMoneyTaskBar End------------------------------
#-------------------Giftbox Begin------------------------------

class GiftBox(ui.ScriptWindow):
	def __init__(self):
		ui.ScriptWindow.__init__(self)

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def LoadWindow(self):
		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, uiScriptLocale.LOCALE_UISCRIPT_PATH + "giftbox.py")
		except:
			import exception
			exception.Abort("GiftBox.LoadWindow.LoadObject")

		self.giftBoxIcon = self.GetChild("GiftBox_Icon")
		self.giftBoxToolTip = self.GetChild("GiftBox_ToolTip")

	@ui.WindowDestroy
	def Destroy(self):
		self.giftBoxIcon = 0
		self.giftBoxToolTip = 0

#-------------------Giftbox End------------------------------

class EnergyBar(ui.ScriptWindow):
	class TextToolTip(ui.ThinBoard):
		def __init__(self):
			ui.ThinBoard.__init__(self, "TOP_MOST")
			self.SetWindowName("EnergyBar")
			self.AddFlag("not_pick")
			
			textLine = ui.TextLine()
			textLine.SetParent(self)
			textLine.SetHorizontalAlignCenter()
			textLine.SetOutline()
			textLine.Show()
			self.textLine = textLine
			self.Hide()

		def __del__(self):
			ui.ThinBoard.__del__(self)

		def SetText(self, text):
			self.textLine.SetText(text)
			w, h = self.textLine.GetTextSize()
			self.SetSize(w + 30, h + 20) 
			self.textLine.SetPosition(self.GetWidth() / 2, 10)

		def OnUpdate(self):
			(mouseX, mouseY) = wndMgr.GetMousePosition()
			x = mouseX - (self.GetWidth() / 2)
			y = mouseY - self.GetHeight() - 10
			
			w = self.GetWidth()
			screenWidth = wndMgr.GetScreenWidth()
			
			if x < 0:
				x = 0
			elif x + w > screenWidth:
				x = screenWidth - w
				
			self.SetPosition(x, y)

	def __init__(self):
		#print "NEW TASKBAR  ----------------------------------------------------------------------------"
		ui.ScriptWindow.__init__(self)
		self.tooltipEnergy = self.TextToolTip()
		self.tooltipEnergy.Show()

	def __del__(self):
		#print "---------------------------------------------------------------------------- DELETE TASKBAR"
		ui.ScriptWindow.__del__(self)

	def LoadWindow(self):
		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, uiScriptLocale.LOCALE_UISCRIPT_PATH + "EnergyBar.py")
		except:
			import exception
			exception.Abort("EnergyBar.LoadWindow.LoadObject")

		self.energyEmpty = self.GetChild("EnergyGauge_Empty")
		self.energyHungry = self.GetChild("EnergyGauge_Hungry")
		self.energyFull = self.GetChild("EnergyGauge_Full")

		self.energyGaugeBoard = self.GetChild("EnergyGauge_Board")
		self.energyGaugeToolTip = self.GetChild("EnergyGauge_ToolTip")
		if getattr(app, "ENABLE_OPENGL", 0):
			self._origPos = self.GetLocalPosition()
			self._origSize = (self.GetWidth(), self.GetHeight())
			self.ApplyMobileClassicMode(hasattr(constInfo, "IsMobileClassicMode") and constInfo.IsMobileClassicMode())

	def ApplyMobileClassicMode(self, isClassic):
		if not getattr(app, "ENABLE_OPENGL", 0):
			return
		if isClassic:
			ox, oy = getattr(self, "_origPos", (0, wndMgr.GetScreenHeight() - 37))
			ow, oh = getattr(self, "_origSize", (self.GetWidth(), self.GetHeight()))
			self.SetSize(ow, oh)
			self.SetPosition(ox, oy)
			for childWnd in self.ElementDictionary.values():
				try:
					childWnd.Show()
				except:
					pass
			self.RefreshStatus()
		else:
			for childWnd in self.ElementDictionary.values():
				try:
					childWnd.Hide()
				except:
					pass
			self.SetSize(0, 0)
			self.SetPosition(-5000, -5000)
			if self.tooltipEnergy:
				self.tooltipEnergy.Hide()

	@ui.WindowDestroy
	def Destroy(self):
		self.energyEmpty = None
		self.energyHungry = None
		self.energyFull = None
		self.energyGaugeBoard = 0
		self.energyGaugeToolTip = 0
		self.tooltipEnergy = 0

	## Gauge
	def RefreshStatus(self):
		pointEnergy = player.GetStatus (player.ENERGY)
		leftTimeEnergy = player.GetStatus (player.ENERGY_END_TIME) - app.GetGlobalTimeStamp()
		self.SetEnergy (pointEnergy, leftTimeEnergy, 7200)

	def SetEnergy (self, point, leftTime, maxTime):
		leftTime = max (leftTime, 0)
		maxTime = max (maxTime, 0)

		self.energyEmpty.Hide()
		self.energyHungry.Hide()
		self.energyFull.Hide()

		if leftTime == 0:
			self.energyEmpty.Show()
		elif ((leftTime * 100) / maxTime) < 15:
			self.energyHungry.Show()
		else:
			self.energyFull.Show()

		self.tooltipEnergy.SetText("%s" % (localeInfo.TOOLTIP_ENERGY(point)))

	def OnUpdate(self):
		if getattr(app, "ENABLE_OPENGL", 0) and not (hasattr(constInfo, "IsMobileClassicMode") and constInfo.IsMobileClassicMode()):
			return
		if True == self.energyGaugeToolTip.IsIn():
			self.RefreshStatus()
			self.tooltipEnergy.Show()
		else:
			self.tooltipEnergy.Hide()

class ExpandedTaskBar(ui.ScriptWindow):
	BUTTON_DRAGON_SOUL = 0
	BUTTON_PET_GUI = 1
	def __init__(self):
		ui.Window.__init__(self)
		self.SetWindowName("ExpandedTaskBar")

	def LoadWindow(self):
		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, uiScriptLocale.LOCALE_UISCRIPT_PATH + "ExpandedTaskBar.py")
		except:
			import exception
			exception.Abort("ExpandedTaskBar.LoadWindow.LoadObject")

		self.expandedTaskBarBoard = self.GetChild("ExpanedTaskBar_Board")

		self.toggleButtonDict = {}
		self.toggleButtonDict[ExpandedTaskBar.BUTTON_DRAGON_SOUL] = self.GetChild("DragonSoulButton")
		self.toggleButtonDict[ExpandedTaskBar.BUTTON_DRAGON_SOUL].SetParent(self)
		self.toggleButtonDict[ExpandedTaskBar.BUTTON_PET_GUI] = self.GetChild("PetGuiButton")
		self.toggleButtonDict[ExpandedTaskBar.BUTTON_PET_GUI].SetParent(self)

	def SetTop(self):
		super(ExpandedTaskBar, self).SetTop()
		for button in self.toggleButtonDict.values():
			button.SetTop()

	def Show(self):
		ui.ScriptWindow.Show(self)

	def Close(self):
		self.Hide()

	def SetToolTipText(self, eButton, text):
		self.toggleButtonDict[eButton].SetToolTipText(text)

	def SetToggleButtonEvent(self, eButton, kEventFunc):
		self.toggleButtonDict[eButton].SetEvent(kEventFunc)

	def OnPressEscapeKey(self):
		self.Close()
		return True

class TaskBar(ui.ScriptWindow):

	BUTTON_CHARACTER = 0
	BUTTON_INVENTORY = 1
	BUTTON_MESSENGER = 2
	BUTTON_SYSTEM = 3
	BUTTON_CHAT = 4
	BUTTON_EXPAND = 4
	IS_EXPANDED = False
	#BUTTON_SEARCH = 6
	if app.ENABLE_ANTI_EXP:
		BUTTON_ANTI_EXP = 5
	if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR:
		BUTTON_EXPAND_MONEY = 6
	BUTTON_SHOP = 7
	#BUTTON_SPECIAL_STORAGE = 9
	MOUSE_BUTTON_LEFT = 0
	MOUSE_BUTTON_RIGHT = 1
	NONE = 255

	EVENT_MOVE = 0
	EVENT_ATTACK = 1
	EVENT_MOVE_AND_ATTACK = 2
	EVENT_CAMERA = 3
	EVENT_SKILL = 4
	EVENT_AUTO = 5

	GAUGE_WIDTH = 95
	GAUGE_HEIGHT = 13

	QUICKPAGE_NUMBER_FILENAME = [
		"d:/ymir work/ui/game/taskbar/1.sub",
		"d:/ymir work/ui/game/taskbar/2.sub",
		"d:/ymir work/ui/game/taskbar/3.sub",
		"d:/ymir work/ui/game/taskbar/4.sub",
	]

	#gift icon show and hide
	def ShowGift(self):
		self.wndGiftBox.Show()

	def HideGift(self):
		self.wndGiftBox.Hide()

	class TextToolTip(ui.ThinBoard):
		def __init__(self):
			ui.ThinBoard.__init__(self, "TOP_MOST")
			self.AddFlag("not_pick")
			
			textLine = ui.TextLine()
			textLine.SetParent(self)
			textLine.SetHorizontalAlignCenter()
			textLine.SetOutline()
			textLine.Show()
			self.textLine = textLine
			self.Hide()

		def __del__(self):
			ui.ThinBoard.__del__(self)

		def SetText(self, text):
			self.textLine.SetText(text)
			w, h = self.textLine.GetTextSize()
			self.SetSize(w + 30, h + 20) 
			self.textLine.SetPosition(self.GetWidth() / 2, 10)

		def OnUpdate(self):
			(mouseX, mouseY) = wndMgr.GetMousePosition()
			x = mouseX - (self.GetWidth() / 2)
			y = mouseY - self.GetHeight() - 10
			
			w = self.GetWidth()
			screenWidth = wndMgr.GetScreenWidth()
			
			if x < 0:
				x = 0
			elif x + w > screenWidth:
				x = screenWidth - w
				
			self.SetPosition(x, y)

	class SkillButton(ui.SlotWindow):

		def __init__(self):
			ui.SlotWindow.__init__(self)
			self.tooltipSkill = None
			self.event = 0
			self.arg = 0

			self.slotIndex = 0
			self.skillIndex = 0

			slotIndex = 0
			wndMgr.SetSlotBaseImage(self.hWnd, "d:/ymir work/ui/public/slot_base.sub", 1.0, 1.0, 1.0, 1.0)
			wndMgr.AppendSlot(self.hWnd, slotIndex, 0, 0, 32, 32)
			self.SetCoverButton(slotIndex,	"d:/ymir work/ui/public/slot_cover_button_01.sub",\
											"d:/ymir work/ui/public/slot_cover_button_02.sub",\
											"d:/ymir work/ui/public/slot_cover_button_03.sub",\
											"d:/ymir work/ui/public/slot_cover_button_04.sub", True, False)
			self.SetSize(32, 32)

		def __del__(self):
			ui.SlotWindow.__del__(self)

		@ui.WindowDestroy
		def Destroy(self):
			if self.tooltipSkill:
				self.tooltipSkill.HideToolTip()

		def RefreshSkill(self):
			if 0 != self.slotIndex:
				self.SetSkill(self.slotIndex)

		def SetSkillToolTip(self, tooltip):
			self.tooltipSkill = tooltip

		def SetSkill(self, skillSlotNumber):
			slotNumber = 0
			skillIndex = player.GetSkillIndex(skillSlotNumber)
			skillGrade = player.GetSkillGrade(skillSlotNumber)
			skillLevel = player.GetSkillLevel(skillSlotNumber)
			skillType = skill.GetSkillType(skillIndex)

			self.skillIndex = skillIndex
			if 0 == self.skillIndex:
				self.ClearSlot(slotNumber)
				return

			self.slotIndex = skillSlotNumber

			self.SetSkillSlotNew(slotNumber, skillIndex, skillGrade, skillLevel)
			self.SetSlotCountNew(slotNumber, skillGrade, skillLevel)

			if player.IsSkillCoolTime(skillSlotNumber):
				(coolTime, elapsedTime) = player.GetSkillCoolTime(skillSlotNumber)
				self.SetSlotCoolTime(slotNumber, coolTime, elapsedTime)

			if player.IsSkillActive(skillSlotNumber):
				self.ActivateSlot(slotNumber)

		def SetSkillEvent(self, event, arg=0):
			self.event = event
			self.arg = arg

		def GetSkillIndex(self):
			return self.skillIndex

		def GetSlotIndex(self):
			return self.slotIndex

		def Activate(self, coolTime):
			self.SetSlotCoolTime(0, coolTime)

			if skill.IsToggleSkill(self.skillIndex):
				self.ActivateSlot(0)

		def Deactivate(self):
			if skill.IsToggleSkill(self.skillIndex):
				self.DeactivateSlot(0)

		def OnOverInItem(self, dummy):
			self.tooltipSkill.SetSkill(self.skillIndex)

		def OnOverOutItem(self):
			self.tooltipSkill.HideToolTip()

		def OnSelectItemSlot(self, dummy):
			if 0 != self.event:
				if 0 != self.arg:
					self.event(self.arg)
				else:
					self.event()

	def __init__(self):
		#print "NEW TASKBAR  ----------------------------------------------------------------------------"

		ui.ScriptWindow.__init__(self, "TOP_MOST")

		self.quickPageNumImageBox = None
		self.tooltipItem = 0
		self.tooltipSkill = 0
		self.mouseModeButtonList = [ ui.ScriptWindow("TOP_MOST"), ui.ScriptWindow("TOP_MOST") ]

		self.tooltipHP = self.TextToolTip()
		self.tooltipHP.Hide()
		self.tooltipSP = self.TextToolTip()
		self.tooltipSP.Hide()
		self.tooltipST = self.TextToolTip()
		self.tooltipST.Hide()
		self.tooltipEXP = self.TextToolTip()
		self.tooltipEXP.Hide()

		self.buttonToolTip = self.TextToolTip()
		self.buttonToolTip.Hide()

		self.skillCategoryNameList = [ "ACTIVE_1", "ACTIVE_2", "ACTIVE_3" ]
		self.skillPageStartSlotIndexDict = {
			"ACTIVE_1" : 1,
			"ACTIVE_2" : 21,
			"ACTIVE_3" : 41,
		}

		self.selectSkillButtonList = []

		self.lastUpdateQuickSlot = 0
		if getattr(app, "ENABLE_OPENGL", 0):
			self.mobileControls = None
		self.SetWindowName("TaskBar")

	def __del__(self):
		#print "---------------------------------------------------------------------------- DELETE TASKBAR"
		ui.ScriptWindow.__del__(self)

	def LoadWindow(self):
		try:
			pyScrLoader = ui.PythonScriptLoader()

			if constInfo.IN_GAME_SHOP_ENABLE:
				pyScrLoader.LoadScriptFile(self, uiScriptLocale.LOCALE_UISCRIPT_PATH + "TaskBar.py")
			else:
				pyScrLoader.LoadScriptFile(self, "UIScript/TaskBar.py")
			pyScrLoader.LoadScriptFile(self.mouseModeButtonList[self.MOUSE_BUTTON_LEFT], "UIScript/MouseButtonWindow.py")
			pyScrLoader.LoadScriptFile(self.mouseModeButtonList[self.MOUSE_BUTTON_RIGHT], "UIScript/RightMouseButtonWindow.py")
		except:
			import exception
			exception.Abort("TaskBar.LoadWindow.LoadObject")

		self.quickslot = []
		self.quickslot.append(self.GetChild("quick_slot_1"))
		self.quickslot.append(self.GetChild("quick_slot_2"))
		for slot in self.quickslot:
			slot.SetSlotStyle(wndMgr.SLOT_STYLE_NONE)
			slot.SetSelectEmptySlotEvent(ui.__mem_func__(self.SelectEmptyQuickSlot))
			slot.SetSelectItemSlotEvent(ui.__mem_func__(self.SelectItemQuickSlot))
			slot.SetUnselectItemSlotEvent(ui.__mem_func__(self.UnselectItemQuickSlot))
			slot.SetOverInItemEvent(ui.__mem_func__(self.OverInItem))
			slot.SetOverOutItemEvent(ui.__mem_func__(self.OverOutItem))

		toggleButtonDict = {}
		toggleButtonDict[TaskBar.BUTTON_SHOP]=self.GetChild("OffButton")
		#toggleButtonDict[TaskBar.BUTTON_SEARCH]=self.GetChild("SearchButton")
		toggleButtonDict[TaskBar.BUTTON_CHARACTER]=self.GetChild("CharacterButton")
		toggleButtonDict[TaskBar.BUTTON_INVENTORY]=self.GetChild("InventoryButton")
		#if app.ENABLE_SPECIAL_STORAGE:
		#	toggleButtonDict[TaskBar.BUTTON_SPECIAL_STORAGE]=self.GetChild("SpecialStorageButton")
		toggleButtonDict[TaskBar.BUTTON_MESSENGER]=self.GetChild("MessengerButton")
		toggleButtonDict[TaskBar.BUTTON_SYSTEM]=self.GetChild("SystemButton")
		if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR:
			toggleButtonDict[TaskBar.BUTTON_EXPAND_MONEY]=self.GetChild("ExpandMoneyButton")
		if app.ENABLE_ANTI_EXP:
			try:
				self.GetChild("AntiexpButton").Hide()
			except:
				pass

		try:
			toggleButtonDict[TaskBar.BUTTON_CHAT]=self.GetChild("ChatButton")
		except:
			toggleButtonDict[TaskBar.BUTTON_EXPAND]=self.GetChild("ExpandButton")
			# TaskBar.IS_EXPANDED = True

		for key, btn in toggleButtonDict.items():
			if btn and getattr(btn, "ToolTipText", None):
				text = btn.ToolTipText.GetText()
				
				# Destroy the default floating text
				btn.ToolTipText.Hide()
				btn.ToolTipText = None
				
				# Assign the text to our new ThinBoard tooltip on hover
				btn.SetShowToolTipEvent(ui.__mem_func__(self.OverInButton), text)
				btn.SetHideToolTipEvent(ui.__mem_func__(self.OverOutButton))

		if localeInfo.IsARABIC():
			systemButton = toggleButtonDict[TaskBar.BUTTON_SYSTEM]
			if systemButton.ToolTipText:
				tx, ty = systemButton.ToolTipText.GetLocalPosition()
				tw = systemButton.ToolTipText.GetWidth()
				systemButton.ToolTipText.SetPosition(-tw/2, ty)


		expGauge = []
		expGauge.append(self.GetChild("EXPGauge_01"))
		expGauge.append(self.GetChild("EXPGauge_02"))
		expGauge.append(self.GetChild("EXPGauge_03"))
		expGauge.append(self.GetChild("EXPGauge_04"))

		for exp in expGauge:
			exp.SetSize(0, 0)


		if app.ENABLE_CONQUEROR_LEVEL:
			expConquerorGauge = []
			expConquerorGauge.append(self.GetChild("NewExpGauge_01"))
			expConquerorGauge.append(self.GetChild("NewExpGauge_02"))
			expConquerorGauge.append(self.GetChild("NewExpGauge_03"))
			expConquerorGauge.append(self.GetChild("NewExpGauge_04"))
			
			for expConqueror in expConquerorGauge:
				expConqueror.SetSize(0, 0)

		self.quickPageNumImageBox=self.GetChild("QuickPageNumber")

		self.GetChild("QuickPageUpButton").SetEvent(ui.__mem_func__(self.__OnClickQuickPageUpButton))
		self.GetChild("QuickPageDownButton").SetEvent(ui.__mem_func__(self.__OnClickQuickPageDownButton))

		mouseLeftButtonModeButton = self.GetChild("LeftMouseButton")
		mouseRightButtonModeButton = self.GetChild("RightMouseButton")
		mouseLeftButtonModeButton.SetEvent(ui.__mem_func__(self.ToggleLeftMouseButtonModeWindow))
		mouseRightButtonModeButton.SetEvent(ui.__mem_func__(self.ToggleRightMouseButtonModeWindow))
		self.curMouseModeButton = [ mouseLeftButtonModeButton, mouseRightButtonModeButton ]

		(xLocalRight, yLocalRight) = mouseRightButtonModeButton.GetLocalPosition()
		self.curSkillButton = self.SkillButton()
		self.curSkillButton.SetParent(self)
		self.curSkillButton.SetPosition(xLocalRight, 3)
		self.curSkillButton.SetSkillEvent(ui.__mem_func__(self.ToggleRightMouseButtonModeWindow))
		self.curSkillButton.Hide()

		(xLeft, yLeft) = mouseLeftButtonModeButton.GetGlobalPosition()
		(xRight, yRight) = mouseRightButtonModeButton.GetGlobalPosition()
		leftModeButtonList = self.mouseModeButtonList[self.MOUSE_BUTTON_LEFT]
		leftModeButtonList.SetPosition(xLeft, yLeft - leftModeButtonList.GetHeight()-5)
		rightModeButtonList = self.mouseModeButtonList[self.MOUSE_BUTTON_RIGHT]
		rightModeButtonList.SetPosition(xRight - rightModeButtonList.GetWidth() + 32, yRight - rightModeButtonList.GetHeight()-5)
		rightModeButtonList.GetChild("button_skill").SetEvent(lambda adir=self.MOUSE_BUTTON_RIGHT, aevent=self.EVENT_SKILL: self.SelectMouseButtonEvent(adir, aevent))
		rightModeButtonList.GetChild("button_skill").Hide()

		mouseImage = ui.ImageBox("TOP_MOST")
		mouseImage.AddFlag("float")
		mouseImage.LoadImage("d:/ymir work/ui/game/taskbar/mouse_button_camera_01.sub")
		mouseImage.SetPosition(xRight, wndMgr.GetScreenHeight() - 34)
		mouseImage.Hide()
		self.mouseImage = mouseImage

		dir = self.MOUSE_BUTTON_LEFT
		wnd = self.mouseModeButtonList[dir]
		wnd.GetChild("button_move_and_attack").SetEvent(lambda adir=dir, aevent=self.EVENT_MOVE_AND_ATTACK: self.SelectMouseButtonEvent(adir, aevent))
		wnd.GetChild("button_auto_attack").SetEvent(lambda adir=dir, aevent=self.EVENT_AUTO: self.SelectMouseButtonEvent(adir, aevent))
		wnd.GetChild("button_camera").SetEvent(lambda adir=dir, aevent=self.EVENT_CAMERA: self.SelectMouseButtonEvent(adir, aevent))

		dir = self.MOUSE_BUTTON_RIGHT
		wnd = self.mouseModeButtonList[dir]
		wnd.GetChild("button_move_and_attack").SetEvent(lambda adir=dir, aevent=self.EVENT_MOVE_AND_ATTACK: self.SelectMouseButtonEvent(adir, aevent))
		wnd.GetChild("button_camera").SetEvent(lambda adir=dir, aevent=self.EVENT_CAMERA: self.SelectMouseButtonEvent(adir, aevent))

		self.toggleButtonDict = toggleButtonDict
		self.expGauge = expGauge
		if app.ENABLE_CONQUEROR_LEVEL:
			self.expConquerorGauge = expConquerorGauge
		if constInfo.IN_GAME_SHOP_ENABLE:
			self.rampageGauge1  = self.GetChild("RampageGauge")
			self.rampageGauge1.OnMouseOverIn = ui.__mem_func__(self.__RampageGauge_OverIn)
			self.rampageGauge2 = self.GetChild("RampageGauge2")
			self.rampageGauge2.OnMouseOverOut = ui.__mem_func__(self.__RampageGauge_OverOut)
			self.rampageGauge2.OnMouseLeftButtonUp = ui.__mem_func__(self.__RampageGauge_Click)
			print "[DEBUG]: constInfo.IN_GAME_SHOP_ENABLE / self.rampageGauge1",constInfo.IN_GAME_SHOP_ENABLE, self.rampageGauge1
			self.__RampageGauge_OverOut()

		self.hpGauge = self.GetChild("HPGauge")
		self.mpGauge = self.GetChild("SPGauge")
		self.stGauge = self.GetChild("STGauge")
		self.hpRecoveryGaugeBar = self.GetChild("HPRecoveryGaugeBar")
		self.spRecoveryGaugeBar = self.GetChild("SPRecoveryGaugeBar")

		self.hpGaugeBoard=self.GetChild("HPGauge_Board")
		self.mpGaugeBoard=self.GetChild("SPGauge_Board")
		self.stGaugeBoard=self.GetChild("STGauge_Board")
		self.expGaugeBoard=self.GetChild("EXP_Gauge_Board")

#giftbox object
		wndGiftBox = GiftBox()
		wndGiftBox.LoadWindow()
		self.wndGiftBox = wndGiftBox

		self.__CreateUtilityMenu()
		self._offBtnAnchor = None
		self._offBtnOffset = (0, 0)
		offBtn = self.toggleButtonDict.get(TaskBar.BUTTON_SHOP)
		if offBtn:
			offGx, offGy = offBtn.GetGlobalPosition()
			bestAnchor = None
			bestDist = 999999
			for k, candBtn in self.toggleButtonDict.items():
				if k == TaskBar.BUTTON_SHOP or not candBtn:
					continue
				cgx, cgy = candBtn.GetGlobalPosition()
				dist = abs(offGx - cgx)
				if dist < bestDist:
					bestDist = dist
					bestAnchor = candBtn
			if bestAnchor:
				agx, agy = bestAnchor.GetGlobalPosition()
				self._offBtnAnchor = bestAnchor
				self._offBtnOffset = (offGx - agx, offGy - agy)
		self.__LoadMouseSettings()
		if getattr(app, "ENABLE_OPENGL", 0):
			self._origTaskBarSize = (self.GetWidth(), self.GetHeight())
			self._origTaskBarPos = (0, wndMgr.GetScreenHeight() - 37)

			# Native Quick Access Toggle Button on the TaskBar (since middle ChatButton opens Chat on mobile!)
			btnQA = ui.Button()
			btnQA.SetParent(self)
			btnQA.SetUpVisual("d:/ymir work/ui/game/taskbar/expand_button_01.sub")
			btnQA.SetOverVisual("d:/ymir work/ui/game/taskbar/expand_button_02.sub")
			btnQA.SetDownVisual("d:/ymir work/ui/game/taskbar/expand_button_03.sub")
			btnQA.SetEvent(ui.__mem_func__(self.ToggleUtilityMenu))
			btnQA.Hide()
			self.btnClassicQuickAccess = btnQA

			self.mobileControls = MobileControlsWindow(self)
			self.ApplyMobileClassicMode(hasattr(constInfo, "IsMobileClassicMode") and constInfo.IsMobileClassicMode())

		self.RefreshStatus()
		self.RefreshQuickSlot()

	def ApplyMobileClassicMode(self, isClassic):
		if not getattr(app, "ENABLE_OPENGL", 0):
			return
		sw, sh = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
		if isClassic:
			ow, oh = getattr(self, "_origTaskBarSize", (sw, 37))
			self.SetSize(sw, max(37, oh))
			self.SetPosition(0, sh - 37)
			for k, childWnd in self.ElementDictionary.items():
				if k == "AntiexpButton":
					continue
				try:
					childWnd.Show()
				except:
					pass
			if getattr(self, "curSkillButton", None) and not self.curSkillButton.GetSkillIndex():
				self.curSkillButton.Hide()
			ui.ScriptWindow.Show(self)
			chatBtn = self.toggleButtonDict.get(self.BUTTON_CHAT) or self.toggleButtonDict.get(self.BUTTON_EXPAND)
			if chatBtn:
				chatBtn.SetEvent(ui.__mem_func__(self.__OnMobileClassicChatButton))
			if getattr(self, "btnClassicQuickAccess", None):
				if chatBtn:
					cx, cy = chatBtn.GetLocalPosition()
					self.btnClassicQuickAccess.SetPosition(cx - 36, cy)
				else:
					self.btnClassicQuickAccess.SetPosition(sw / 2 - 80, 3)
				self.btnClassicQuickAccess.Show()
				self.btnClassicQuickAccess.SetTop()
			self.RefreshStatus()
			self.RefreshQuickSlot()
		else:
			if hasattr(self, "wndUtilityMenu") and self.wndUtilityMenu:
				self.wndUtilityMenu.Hide()
			if getattr(self, "btnClassicQuickAccess", None):
				self.btnClassicQuickAccess.Hide()
			for childWnd in self.ElementDictionary.values():
				try:
					childWnd.Hide()
				except:
					pass
			self.SetSize(0, 0)
			self.SetPosition(-5000, -5000)

	def __CreateUtilityMenu(self):
		self.wndUtilityMenu = ui.Window("TOP_MOST")
		self.wndUtilityMenu.SetSize(374, 32) # Increased width for 11 buttons
		self.wndUtilityMenu.Hide()
		
		self.utilityButtons = []

		def CreateButton(icon_num, tooltip, event_func, x_pos):
			btn = ui.Button()
			btn.SetParent(self.wndUtilityMenu)
			btn.SetUpVisual("d:/ymir work/ui/button/Normal/%s_normal.png" % icon_num)
			btn.SetOverVisual("d:/ymir work/ui/button/Hover/%s_hover.png" % icon_num)
			btn.SetDownVisual("d:/ymir work/ui/button/Down/%s_down.png" % icon_num)
			btn.SetPosition(x_pos, 0)
			btn.SetToolTipText(tooltip)
			if getattr(btn, "ToolTipText", None):
				btn.ToolTipText.AddFlag("not_pick")
			btn.SetEvent(event_func)
			btn.Show()
			self.utilityButtons.append(btn)
			return btn

		# 1. Auto Hunt (02)
		self.btnAutoHunt = CreateButton("02", "’Ìœ  ·ﬁ«∆Ì [CTRL+K]", ui.__mem_func__(self.__OnClickAutoHunt), 0)
		# 2. Switchbot (08)
		self.btnSwitchbot = CreateButton("08", "„»œ· ”Õ— [F6]", ui.__mem_func__(self.__OnClickSwitchbot), 34)
		# 3. Dragon Soul (22)
		self.btnDragonSoul = CreateButton("22", "ÕÃ— «· ‰Ì‰ [O]", ui.__mem_func__(self.__OnClickDragonSoul), 68)
		# 4. Ikarus Shop Search (35)
		self.btnIkarusSearch = CreateButton("35", "»ÕÀ ⁄‰ √œ«… [F8]", ui.__mem_func__(self.__OnClickIkarusSearch), 102)
		# 5. Won Exchange (49)
		self.btnWonExchange = CreateButton("49", " »œÌ· «·ÊÊ‰/Ì«‰€", ui.__mem_func__(self.__OnClickWonExchange), 136)
		# 6. Special Storage (18)
		self.btnSpecialStorage = CreateButton("18", "„„ ·ﬂ«  ≈÷«›Ì… [K]", ui.__mem_func__(self.__OnClickSpecialStorage), 170)
		# 7. Safebox (17)
		self.btnSafebox = CreateButton("17", "„Œ“‰ «·»‰Êœ", ui.__mem_func__(self.__OnClickSafebox), 204)
		# 8. Pet Menu (05)
		self.btnPetMenu = CreateButton("05", "—›Ìﬁ [P]", ui.__mem_func__(self.__OnClickPetMenu), 238)
		# 9. PickUp Filter (37)
		if app.__BL_PICK_FILTER__:
			self.btnPickUpFilter = CreateButton("37", "€‰Ì„… [F7]", ui.__mem_func__(self.__OnClickPickUpFilter), 272)
		# 10. Anti-Exp Toggle (10)
		if app.ENABLE_ANTI_EXP:
			self.btnAntiExp = CreateButton("10", "„‰⁄ «·Œ»—…", ui.__mem_func__(self.__OnClickAntiExp), 306)
			self.btnAntiExp.isActive = False
			
		# 11. Render Target Preview (33)
		if getattr(app, "ENABLE_RENDER_TARGET", False):
			self.btnRenderTarget = CreateButton("09", "„⁄«Ì‰… [F12]", ui.__mem_func__(self.__OnClickRenderTarget), 340)

	def __OnClickRenderTarget(self):
		interface = constInfo.GetInterfaceInstance()
		if interface:
			interface.OpenRenderTargetWindow(0, 0) # Opens default empty view
		self.wndUtilityMenu.Hide()

	def ToggleUtilityMenu(self):
		if self.wndUtilityMenu.IsShow():
			self.wndUtilityMenu.Hide()
		else:
			btn = getattr(self, "btnClassicQuickAccess", None) if (getattr(app, "ENABLE_OPENGL", 0) and hasattr(constInfo, "IsMobileClassicMode") and constInfo.IsMobileClassicMode()) else None
			if not btn:
				btn = self.toggleButtonDict.get(self.BUTTON_EXPAND)
			if not btn:
				btn = self.toggleButtonDict.get(self.BUTTON_CHAT)
			if btn:
				x, y = btn.GetGlobalPosition()
				sw = wndMgr.GetScreenWidth()
				mw = self.wndUtilityMenu.GetWidth()
				px = max(4, min(sw - mw - 4, x - 171))
				py = max(4, y - self.wndUtilityMenu.GetHeight() - 2)
				self.wndUtilityMenu.SetPosition(px, py)
			self.wndUtilityMenu.SetTop()
			self.wndUtilityMenu.Show()

	def __OnMobileClassicChatButton(self):
		interface = constInfo.GetInterfaceInstance() if hasattr(constInfo, "GetInterfaceInstance") else None
		if interface and getattr(interface, "wndChat", None):
			if interface.wndChat.IsEditMode():
				interface.wndChat.CloseChat()
			elif (app.GetTime() - getattr(interface.wndChat, "_lastAutoCloseTime", 0.0)) > 0.25:
				interface.wndChat.OpenChat()

	def __OnClickAutoHunt(self):
		interface = constInfo.GetInterfaceInstance()
		if interface:
			interface.OpenAutohuntWindow()
		self.wndUtilityMenu.Hide()

	def __OnClickSwitchbot(self):
		interface = constInfo.GetInterfaceInstance()
		if interface:
			interface.ToggleSwitchbotWindow()
		self.wndUtilityMenu.Hide()

	def __OnClickDragonSoul(self):
		interface = constInfo.GetInterfaceInstance()
		if interface:
			interface.ToggleDragonSoulWindow()
		self.wndUtilityMenu.Hide()

	def __OnClickIkarusSearch(self):
		interface = constInfo.GetInterfaceInstance()
		if interface:
			interface.ToggleIkashopSearchShopBoard()
		self.wndUtilityMenu.Hide()

	def __OnClickWonExchange(self):
		interface = constInfo.GetInterfaceInstance()
		if interface:
			interface.ToggleWonExchangeWindow()
		self.wndUtilityMenu.Hide()

	def __OnClickSpecialStorage(self):
		interface = constInfo.GetInterfaceInstance()
		if interface:
			interface.ToggleSpecialStorageWindow()
		self.wndUtilityMenu.Hide()

	def __OnClickSafebox(self):
		interface = constInfo.GetInterfaceInstance()
		if interface:
			interface.AskSafeboxPassword()
		self.wndUtilityMenu.Hide()

	def __OnClickPetMenu(self):
		import net
		# The /gift packet is mapped server-side to open the Pet GUI
		net.SendChatPacket("/gift")
		self.wndUtilityMenu.Hide()

	def __OnClickPickUpFilter(self):
		interface = constInfo.GetInterfaceInstance()
		if interface:
			if hasattr(interface, "wndPickUpFilter") and getattr(interface, "wndPickUpFilter", None):
				if interface.wndPickUpFilter.IsShow():
					interface.wndPickUpFilter.Close()
				else:
					interface.wndPickUpFilter.Open()
			elif hasattr(interface, "TogglePickUpWindow"):
				interface.TogglePickUpWindow()
			else:
				interface.OpenPickUpWindow()
		self.wndUtilityMenu.Hide()

	def __OnClickAntiExp(self):
		if hasattr(self, "btnAntiExp") and self.btnAntiExp:
			# Predict the server's response instantly to prevent flicker
			current_state = getattr(self.btnAntiExp, "isActive", False)
			if current_state:
				self.btnAntiExp.SetUpVisual("d:/ymir work/ui/button/Normal/10_normal.png")
				self.btnAntiExp.SetOverVisual("d:/ymir work/ui/button/Hover/10_hover.png")
				self.btnAntiExp.isActive = False
			else:
				self.btnAntiExp.SetUpVisual("d:/ymir work/ui/button/Down/10_down.png")
				self.btnAntiExp.SetOverVisual("d:/ymir work/ui/button/Down/10_down.png")
				self.btnAntiExp.isActive = True
			
			self.btnAntiExp.lastClickTime = app.GetGlobalTime()
		
		# Send request to server
		net.SendChatPacket("/anti_exp")

	def __RampageGauge_OverIn(self):
		print "rampage_over_in"
		self.rampageGauge2.Show()
		self.rampageGauge1.Hide()

	def __RampageGauge_OverOut(self):
		print "rampage_over_out"
		self.rampageGauge2.Hide()
		self.rampageGauge1.Show()

	def __RampageGauge_Click(self):
		print "rampage_up"
		if app.ENABLE_ITEMSHOP:
			interface = constInfo.GetInterfaceInstance()
			if interface != None:
				interface.OpenItemShopWindow()
		else:
			net.SendChatPacket("/in_game_mall")

	def __LoadMouseSettings(self):
		try:
			LoadMouseButtonSettings()
			(mouseLeftButtonEvent, mouseRightButtonEvent) = GetMouseButtonSettings()
			if not self.__IsInSafeMouseButtonSettingRange(mouseLeftButtonEvent) or not self.__IsInSafeMouseButtonSettingRange(mouseRightButtonEvent):
					raise RuntimeError, "INVALID_MOUSE_BUTTON_SETTINGS"
		except:
			InitMouseButtonSettings(self.EVENT_MOVE_AND_ATTACK, self.EVENT_CAMERA)
			(mouseLeftButtonEvent, mouseRightButtonEvent) = GetMouseButtonSettings()

		try:
			self.SelectMouseButtonEvent(self.MOUSE_BUTTON_LEFT,	mouseLeftButtonEvent)
			self.SelectMouseButtonEvent(self.MOUSE_BUTTON_RIGHT,	mouseRightButtonEvent)
		except:
			InitMouseButtonSettings(self.EVENT_MOVE_AND_ATTACK, self.EVENT_CAMERA)
			(mouseLeftButtonEvent, mouseRightButtonEvent) = GetMouseButtonSettings()

			self.SelectMouseButtonEvent(self.MOUSE_BUTTON_LEFT,	mouseLeftButtonEvent)
			self.SelectMouseButtonEvent(self.MOUSE_BUTTON_RIGHT,	mouseRightButtonEvent)



	def __IsInSafeMouseButtonSettingRange(self, arg):
		return arg >= self.EVENT_MOVE and arg <= self.EVENT_AUTO

	@ui.WindowDestroy
	def Destroy(self):
		SaveMouseButtonSettings()

		self.ClearDictionary()
		if self.mouseModeButtonList:
			self.mouseModeButtonList[0].ClearDictionary()
			self.mouseModeButtonList[1].ClearDictionary()
		self.mouseModeButtonList = 0
		self.curMouseModeButton = 0
		self.curSkillButton = 0
		self.selectSkillButtonList = 0

		if getattr(app, "ENABLE_OPENGL", 0) and getattr(self, "mobileControls", None):
			self.mobileControls.Destroy()
			self.mobileControls = None

		self.expGauge = None
		if app.ENABLE_CONQUEROR_LEVEL:
			self.expConquerorGauge = None
		self.hpGauge = None
		self.mpGauge = None
		self.stGauge = None
		self.hpRecoveryGaugeBar = None
		self.spRecoveryGaugeBar = None

		self.tooltipItem = 0
		self.tooltipSkill = 0
		self.quickslot = 0
		self.toggleButtonDict = 0

		self.hpGaugeBoard = 0
		self.mpGaugeBoard = 0
		self.stGaugeBoard = 0

		self.expGaugeBoard = 0

		self.tooltipHP = 0
		self.tooltipSP = 0
		self.tooltipST = 0
		self.tooltipEXP = 0

		self.mouseImage = None

	def __OnClickQuickPageUpButton(self):
		player.SetQuickPage(player.GetQuickPage()-1)

	def __OnClickQuickPageDownButton(self):
		player.SetQuickPage(player.GetQuickPage()+1)

	def SetToggleButtonEvent(self, eButton, kEventFunc):
		if not self.toggleButtonDict.has_key(eButton):
			return

		if eButton == self.BUTTON_CHAT:
			if getattr(app, "ENABLE_OPENGL", 0):
				self.toggleButtonDict[eButton].SetEvent(ui.__mem_func__(self.__OnMobileClassicChatButton))
			else:
				self.toggleButtonDict[eButton].SetEvent(ui.__mem_func__(self.ToggleUtilityMenu))
		elif eButton == self.BUTTON_INVENTORY:
			self.original_inventory_event = kEventFunc
			self.toggleButtonDict[eButton].SetEvent(ui.__mem_func__(self.ToggleBothInventories))
		else:
			self.toggleButtonDict[eButton].SetEvent(kEventFunc)


	def ToggleBothInventories(self):
		if hasattr(self, 'original_inventory_event') and self.original_inventory_event:
			self.original_inventory_event()

		if not getattr(app, "ENABLE_OPENGL", 0) or (hasattr(constInfo, "IsMobileClassicMode") and constInfo.IsMobileClassicMode()):
			interface = constInfo.GetInterfaceInstance()
			if interface:
				interface.ToggleSpecialStorageWindow()

	def SetItemToolTip(self, tooltipItem):
		self.tooltipItem = tooltipItem

	def SetSkillToolTip(self, tooltipSkill):
		self.tooltipSkill = tooltipSkill
		self.curSkillButton.SetSkillToolTip(self.tooltipSkill)

	## Mouse Image
## Mouse Image
	def ShowMouseImage(self):
		if self.curMouseModeButton and self.mouseImage:
			(xRight, yRight) = self.curMouseModeButton[self.MOUSE_BUTTON_RIGHT].GetGlobalPosition()
			self.mouseImage.SetPosition(xRight, wndMgr.GetScreenHeight() - 34)
		self.mouseImage.SetTop()
		self.mouseImage.Show()

	def HideMouseImage(self):
		player.SetQuickCameraMode(False)
		self.mouseImage.Hide()

	## Gauge
	def RefreshStatus(self):
		curHP = player.GetStatus(player.HP)
		maxHP = player.GetStatus(player.MAX_HP)
		curSP = player.GetStatus(player.SP)
		maxSP = player.GetStatus(player.MAX_SP)
		if app.ENABLE_CONQUEROR_LEVEL:
			if player.GetStatus(player.CONQUEROR_LEVEL) >= 1:
				curEXP = unsigned32(player.GetStatus(player.CONQUEROR_EXP))
				nextEXP = unsigned32(player.GetStatus(player.CONQUEROR_NEXT_EXP))
			else:
				curEXP = unsigned32(player.GetStatus(player.EXP))
				nextEXP = unsigned32(player.GetStatus(player.NEXT_EXP))			
		else:
			curEXP = unsigned32(player.GetStatus(player.EXP))
			nextEXP = unsigned32(player.GetStatus(player.NEXT_EXP))
		recoveryHP = player.GetStatus(player.HP_RECOVERY)
		recoverySP = player.GetStatus(player.SP_RECOVERY)

		self.RefreshStamina()
		if getattr(app, "ENABLE_OPENGL", 0) and getattr(self, "mobileControls", None) and getattr(self.mobileControls, "statusHUD", None):
			self.mobileControls.statusHUD.RefreshAll()
		self.SetHP(curHP, recoveryHP, maxHP)
		self.SetSP(curSP, recoverySP, maxSP)
		if app.ENABLE_CONQUEROR_LEVEL:
			if player.GetStatus(player.CONQUEROR_LEVEL) >= 1:
				self.SetConquerorExperience(curEXP, nextEXP)
			else:
				self.SetExperience(curEXP, nextEXP)
		else:
			self.SetExperience(curEXP, nextEXP)

	def RefreshStamina(self):
		curST = player.GetStatus(player.STAMINA)
		maxST = player.GetStatus(player.MAX_STAMINA)
		self.SetST(curST, maxST)

	def RefreshSkill(self):
		self.curSkillButton.RefreshSkill()
		for button in self.selectSkillButtonList:
			button.RefreshSkill()

	def SetHP(self, curPoint, recoveryPoint, maxPoint):
		curPoint = min(curPoint, maxPoint)
		if maxPoint > 0:
			self.hpGauge.SetPercentage(curPoint, maxPoint)
			self.tooltipHP.SetText("%s : %d / %d" % (localeInfo.TASKBAR_HP, curPoint, maxPoint))

			if 0 == recoveryPoint:
				self.hpRecoveryGaugeBar.Hide()
			else:
				destPoint = min(maxPoint, curPoint + recoveryPoint)
				newWidth = int(self.GAUGE_WIDTH * (float(destPoint) / float(maxPoint)))
				self.hpRecoveryGaugeBar.SetSize(newWidth, self.GAUGE_HEIGHT)
				self.hpRecoveryGaugeBar.Show()

	def SetSP(self, curPoint, recoveryPoint, maxPoint):
		curPoint = min(curPoint, maxPoint)
		if maxPoint > 0:
			self.mpGauge.SetPercentage(curPoint, maxPoint)
			self.tooltipSP.SetText("%s : %d / %d" % (localeInfo.TASKBAR_SP, curPoint, maxPoint))

			if 0 == recoveryPoint:
				self.spRecoveryGaugeBar.Hide()
			else:
				destPoint = min(maxPoint, curPoint + recoveryPoint)
				newWidth = int(self.GAUGE_WIDTH * (float(destPoint) / float(maxPoint)))
				self.spRecoveryGaugeBar.SetSize(newWidth, self.GAUGE_HEIGHT)
				self.spRecoveryGaugeBar.Show()

	def SetST(self, curPoint, maxPoint):
		curPoint = min(curPoint, maxPoint)
		if maxPoint > 0:
			self.stGauge.SetPercentage(curPoint, maxPoint)
			self.tooltipST.SetText("%s : %d / %d" % (localeInfo.TASKBAR_ST, curPoint, maxPoint))

	def SetExperience(self, curPoint, maxPoint):
		if app.ENABLE_CONQUEROR_LEVEL:
			for i in xrange(4):
				self.expConquerorGauge[i].Hide()
		curPoint = min(curPoint, maxPoint)
		curPoint = max(curPoint, 0)
		maxPoint = max(maxPoint, 0)

		quarterPoint = maxPoint / 4
		FullCount = 0

		if 0 != quarterPoint:
			FullCount = min(4, curPoint / quarterPoint)

		for i in xrange(4):
			self.expGauge[i].Hide()

		for i in xrange(FullCount):
			self.expGauge[i].SetRenderingRect(0.0, 0.0, 0.0, 0.0)
			self.expGauge[i].Show()

		if 0 != quarterPoint:
			if FullCount < 4:
				Percentage = float(curPoint % quarterPoint) / quarterPoint - 1.0
				self.expGauge[FullCount].SetRenderingRect(0.0, Percentage, 0.0, 0.0)
				self.expGauge[FullCount].Show()

		#####
		self.tooltipEXP.SetText("%s : %.2f%%" % (localeInfo.TASKBAR_EXP, float(curPoint) / max(1, float(maxPoint)) * 100))

	if app.ENABLE_CONQUEROR_LEVEL:
		def SetConquerorExperience(self, curPoint, maxPoint):
		
			for i in xrange(4):
				self.expGauge[i].Hide()

			curPoint = min(curPoint, maxPoint)
			curPoint = max(curPoint, 0)
			maxPoint = max(maxPoint, 0)

			quarterPoint = maxPoint / 4
			FullCount = 0

			if 0 != quarterPoint:
				FullCount = min(4, curPoint / quarterPoint)

			for i in xrange(4):
				self.expConquerorGauge[i].Hide()

			for i in xrange(FullCount):
				self.expConquerorGauge[i].SetRenderingRect(0.0, 0.0, 0.0, 0.0)
				self.expConquerorGauge[i].Show()

			if 0 != quarterPoint:
				if FullCount < 4:
					Percentage = float(curPoint % quarterPoint) / quarterPoint - 1.0
					self.expConquerorGauge[FullCount].SetRenderingRect(0.0, Percentage, 0.0, 0.0)
					self.expConquerorGauge[FullCount].Show()

			#####
			self.tooltipEXP.SetText("%s : %.2f%%" % (localeInfo.TASKBAR_EXP, float(curPoint) / max(1, float(maxPoint)) * 100))

	## QuickSlot
	def RefreshQuickSlot(self):

		pageNum = player.GetQuickPage()

		try:
			self.quickPageNumImageBox.LoadImage(TaskBar.QUICKPAGE_NUMBER_FILENAME[pageNum])
		except:
			pass

		startNumber = 0
		for slot in self.quickslot:

			for i in xrange(4):

				slotNumber = i+startNumber

				(Type, Position) = player.GetLocalQuickSlot(slotNumber)

				if player.SLOT_TYPE_NONE == Type:
					slot.ClearSlot(slotNumber)
					continue

				if player.SLOT_TYPE_INVENTORY == Type:

					itemIndex = player.GetItemIndex(Position)
					itemCount = player.GetItemCount(Position)
					if itemCount <= 1:
						itemCount = 0

					if constInfo.IS_AUTO_POTION(itemIndex):
						metinSocket = [player.GetItemMetinSocket(Position, j) for j in xrange(player.METIN_SOCKET_MAX_NUM)]

						if 0 != int(metinSocket[0]):
							slot.ActivateSlot(slotNumber)
						else:
							slot.DeactivateSlot(slotNumber)

					slot.SetItemSlot(slotNumber, itemIndex, itemCount)

				elif player.SLOT_TYPE_SKILL == Type:

					skillIndex = player.GetSkillIndex(Position)
					if 0 == skillIndex:
						slot.ClearSlot(slotNumber)
						continue

					skillType = skill.GetSkillType(skillIndex)
					if skill.SKILL_TYPE_GUILD == skillType:
						import guild
						skillGrade = 0
						skillLevel = guild.GetSkillLevel(Position)

					else:
						skillGrade = player.GetSkillGrade(Position)
						skillLevel = player.GetSkillLevel(Position)

					slot.SetSkillSlotNew(slotNumber, skillIndex, skillGrade, skillLevel)
					slot.SetSlotCountNew(slotNumber, skillGrade, skillLevel)
					slot.SetCoverButton(slotNumber)

					if player.IsSkillCoolTime(Position):
						(coolTime, elapsedTime) = player.GetSkillCoolTime(Position)
						slot.SetSlotCoolTime(slotNumber, coolTime, elapsedTime)

					if player.IsSkillActive(Position):
						slot.ActivateSlot(slotNumber)

				elif player.SLOT_TYPE_EMOTION == Type:

					emotionIndex = Position
					slot.SetEmotionSlot(slotNumber, emotionIndex)
					slot.SetCoverButton(slotNumber)
					slot.SetSlotCount(slotNumber, 0)

			slot.RefreshSlot()
			startNumber += 4
		if getattr(app, "ENABLE_OPENGL", 0) and getattr(self, "mobileControls", None):
			self.mobileControls.RefreshQuickSlot()

	def canAddQuickSlot(self, Type, slotNumber):

		if player.SLOT_TYPE_INVENTORY == Type:

			itemIndex = player.GetItemIndex(slotNumber)
			return item.CanAddToQuickSlotItem(itemIndex)

		return True

	def AddQuickSlot(self, localSlotIndex):
		AttachedSlotType = mouseModule.mouseController.GetAttachedType()
		AttachedSlotNumber = mouseModule.mouseController.GetAttachedSlotNumber()
		AttachedItemIndex = mouseModule.mouseController.GetAttachedItemIndex()

		if player.SLOT_TYPE_QUICK_SLOT == AttachedSlotType:
			player.RequestMoveGlobalQuickSlotToLocalQuickSlot(AttachedSlotNumber, localSlotIndex)

		elif player.SLOT_TYPE_EMOTION == AttachedSlotType:

			player.RequestAddLocalQuickSlot(localSlotIndex, AttachedSlotType, AttachedItemIndex)

		elif True == self.canAddQuickSlot(AttachedSlotType, AttachedSlotNumber):

			## Online Code
			player.RequestAddLocalQuickSlot(localSlotIndex, AttachedSlotType, AttachedSlotNumber)

		mouseModule.mouseController.DeattachObject()
		self.RefreshQuickSlot()

	def SelectEmptyQuickSlot(self, slotIndex):

		if True == mouseModule.mouseController.isAttached():
			self.AddQuickSlot(slotIndex)

	def SelectItemQuickSlot(self, localQuickSlotIndex):

		if True == mouseModule.mouseController.isAttached():
			self.AddQuickSlot(localQuickSlotIndex)

		else:
			globalQuickSlotIndex=player.LocalQuickSlotIndexToGlobalQuickSlotIndex(localQuickSlotIndex)
			mouseModule.mouseController.AttachObject(self, player.SLOT_TYPE_QUICK_SLOT, globalQuickSlotIndex, globalQuickSlotIndex)

	def UnselectItemQuickSlot(self, localSlotIndex):

		if False == mouseModule.mouseController.isAttached():
			player.RequestUseLocalQuickSlot(localSlotIndex)
			return

		elif mouseModule.mouseController.isAttached():
			mouseModule.mouseController.DeattachObject()
			return


	if app.ENABLE_ANTI_EXP:
		def UpdateAntiExpButtonState(self):
			if hasattr(self, "btnAntiExp") and self.btnAntiExp:
				# Wait 500ms after clicking before letting the server override our prediction
				if app.GetGlobalTime() - getattr(self.btnAntiExp, "lastClickTime", 0) < 500:
					return

				is_active = player.CheckAffect(chr.NEW_AFFECT_EXP_CURSE, 0)
				
				# Manually swap the images to force the DOWN state without buggy toggle mechanics
				if is_active:
					if not getattr(self.btnAntiExp, "isActive", False):
						self.btnAntiExp.SetUpVisual("d:/ymir work/ui/button/Down/10_down.png")
						self.btnAntiExp.SetOverVisual("d:/ymir work/ui/button/Down/10_down.png")
						self.btnAntiExp.isActive = True
				else:
					if getattr(self.btnAntiExp, "isActive", True):
						self.btnAntiExp.SetUpVisual("d:/ymir work/ui/button/Normal/10_normal.png")
						self.btnAntiExp.SetOverVisual("d:/ymir work/ui/button/Hover/10_hover.png")
						self.btnAntiExp.isActive = False

	def OnUseSkill(self, usedSlotIndex, coolTime):
		if getattr(app, "ENABLE_OPENGL", 0) and getattr(self, "mobileControls", None):
			self.mobileControls.OnUseSkill(usedSlotIndex, coolTime)

		QUICK_SLOT_SLOT_COUNT = 4
		slotIndex = 0

		## Current Skill Button
		if usedSlotIndex == self.curSkillButton.GetSlotIndex():
			self.curSkillButton.Activate(coolTime)

		## Quick Slot
		for slotWindow in self.quickslot:

			for i in xrange(QUICK_SLOT_SLOT_COUNT):

				(Type, Position) = player.GetLocalQuickSlot(slotIndex)

				if Type == player.SLOT_TYPE_SKILL:
					if usedSlotIndex == Position:
						slotWindow.SetSlotCoolTime(slotIndex, coolTime)
						return

				slotIndex += 1

	def OnActivateSkill(self, usedSlotIndex):
		if getattr(app, "ENABLE_OPENGL", 0) and getattr(self, "mobileControls", None):
			self.mobileControls.OnActivateSkill(usedSlotIndex)

		slotIndex = 0

		## Current Skill Button
		if usedSlotIndex == self.curSkillButton.GetSlotIndex():
			self.curSkillButton.Deactivate()

		## Quick Slot
		for slotWindow in self.quickslot:

			for i in xrange(4):

				(Type, Position) = player.GetLocalQuickSlot(slotIndex)

				if Type == player.SLOT_TYPE_SKILL:
					if usedSlotIndex == Position:
						slotWindow.ActivateSlot(slotIndex)
						return

				slotIndex += 1

	def OnDeactivateSkill(self, usedSlotIndex):
		if getattr(app, "ENABLE_OPENGL", 0) and getattr(self, "mobileControls", None):
			self.mobileControls.OnDeactivateSkill(usedSlotIndex)

		slotIndex = 0

		## Current Skill Button
		if usedSlotIndex == self.curSkillButton.GetSlotIndex():
			self.curSkillButton.Deactivate()

		## Quick Slot
		for slotWindow in self.quickslot:

			for i in xrange(4):

				(Type, Position) = player.GetLocalQuickSlot(slotIndex)

				if Type == player.SLOT_TYPE_SKILL:
					if usedSlotIndex == Position:
						slotWindow.DeactivateSlot(slotIndex)
						return

				slotIndex += 1

	## ToolTip
	def OverInItem(self, slotNumber):
		if mouseModule.mouseController.isAttached():
			return

		(Type, Position) = player.GetLocalQuickSlot(slotNumber)

		if player.SLOT_TYPE_INVENTORY == Type:
			self.tooltipItem.SetInventoryItem(Position)
			self.tooltipSkill.HideToolTip()

		elif player.SLOT_TYPE_SKILL == Type:

			skillIndex = player.GetSkillIndex(Position)
			skillType = skill.GetSkillType(skillIndex)

			if skill.SKILL_TYPE_GUILD == skillType:
				import guild
				skillGrade = 0
				skillLevel = guild.GetSkillLevel(Position)

			else:
				skillGrade = player.GetSkillGrade(Position)
				skillLevel = player.GetSkillLevel(Position)

			self.tooltipSkill.SetSkillNew(Position, skillIndex, skillGrade, skillLevel)
			self.tooltipItem.HideToolTip()

	def OverOutItem(self):
		if 0 != self.tooltipItem:
			self.tooltipItem.HideToolTip()
		if 0 != self.tooltipSkill:
			self.tooltipSkill.HideToolTip()

	def OnUpdate(self):
		if app.GetGlobalTime() - self.lastUpdateQuickSlot > 500:
			self.lastUpdateQuickSlot = app.GetGlobalTime()
			self.RefreshQuickSlot()

		if getattr(app, "ENABLE_OPENGL", 0) and getattr(self, "mobileControls", None):
			self.mobileControls.OnUpdate()

		if True == self.hpGaugeBoard.IsIn():
			self.tooltipHP.Show()
		else:
			self.tooltipHP.Hide()

		if True == self.mpGaugeBoard.IsIn():
			self.tooltipSP.Show()
		else:
			self.tooltipSP.Hide()

		if True == self.stGaugeBoard.IsIn():
			self.tooltipST.Show()
		else:
			self.tooltipST.Hide()

		if True == self.expGaugeBoard.IsIn():
			self.tooltipEXP.Show()
		else:
			self.tooltipEXP.Hide()

		if app.ENABLE_ANTI_EXP:
			self.UpdateAntiExpButtonState()

		self.__SyncOffButtonPosition()

	## Skill
## Skill
	def ToggleLeftMouseButtonModeWindow(self):

		wndMouseButtonMode = self.mouseModeButtonList[self.MOUSE_BUTTON_LEFT]

		if True == wndMouseButtonMode.IsShow():

			wndMouseButtonMode.Hide()

		else:
			if self.curMouseModeButton:
				(xLeft, yLeft) = self.curMouseModeButton[self.MOUSE_BUTTON_LEFT].GetGlobalPosition()
				wndMouseButtonMode.SetPosition(xLeft, yLeft - wndMouseButtonMode.GetHeight() - 5)
			wndMouseButtonMode.Show()

	def ToggleRightMouseButtonModeWindow(self):

		wndMouseButtonMode = self.mouseModeButtonList[self.MOUSE_BUTTON_RIGHT]

		if True == wndMouseButtonMode.IsShow():

			wndMouseButtonMode.Hide()
			self.CloseSelectSkill()

		else:
			if self.curMouseModeButton:
				(xRight, yRight) = self.curMouseModeButton[self.MOUSE_BUTTON_RIGHT].GetGlobalPosition()
				wndMouseButtonMode.SetPosition(xRight - wndMouseButtonMode.GetWidth() + 32, yRight - wndMouseButtonMode.GetHeight() - 5)
			wndMouseButtonMode.Show()
			self.OpenSelectSkill()

	def OpenSelectSkill(self):

		PAGE_SLOT_COUNT = 6

		(xSkillButton, y) = self.curSkillButton.GetGlobalPosition()
		y -= (37 + 32 + 1)

		for key in self.skillCategoryNameList:

			appendCount = 0
			startNumber = self.skillPageStartSlotIndexDict[key]
			x = xSkillButton

			getSkillIndex=player.GetSkillIndex
			getSkillLevel=player.GetSkillLevel
			for i in xrange(PAGE_SLOT_COUNT):

				skillIndex = getSkillIndex(startNumber+i)
				skillLevel = getSkillLevel(startNumber+i)

				if 0 == skillIndex:
					continue
				if 0 == skillLevel:
					continue
				if skill.IsStandingSkill(skillIndex):
					continue

				skillButton = self.SkillButton()
				skillButton.SetSkill(startNumber+i)
				skillButton.SetPosition(x, y)
				skillButton.SetSkillEvent(ui.__mem_func__(self.CloseSelectSkill), startNumber+i+1)
				skillButton.SetSkillToolTip(self.tooltipSkill)
				skillButton.SetTop()
				skillButton.Show()
				self.selectSkillButtonList.append(skillButton)

				appendCount += 1
				x -= 32

			if appendCount > 0:
				y -= 32

	def CloseSelectSkill(self, slotIndex=-1):

		self.mouseModeButtonList[self.MOUSE_BUTTON_RIGHT].Hide()
		for button in self.selectSkillButtonList:
			button.Destroy()

		self.selectSkillButtonList = []

		if -1 != slotIndex:
			self.curSkillButton.Show()
			self.curMouseModeButton[self.MOUSE_BUTTON_RIGHT].Hide()
			player.SetMouseFunc(player.MBT_RIGHT, player.MBF_SKILL)
			player.ChangeCurrentSkillNumberOnly(slotIndex-1)
		else:
			self.curSkillButton.Hide()
			self.curMouseModeButton[self.MOUSE_BUTTON_RIGHT].Show()

	def SelectMouseButtonEvent(self, dir, event):
		SetMouseButtonSetting(dir, event)

		self.CloseSelectSkill()
		self.mouseModeButtonList[dir].Hide()

		btn = 0
		type = self.NONE
		func = self.NONE
		tooltip_text = ""

		if self.MOUSE_BUTTON_LEFT == dir:
			type = player.MBT_LEFT

		elif self.MOUSE_BUTTON_RIGHT == dir:
			type = player.MBT_RIGHT

		if self.EVENT_MOVE == event:
			btn = self.mouseModeButtonList[dir].GetChild("button_move")
			func = player.MBF_MOVE
			tooltip_text = localeInfo.TASKBAR_MOVE
		elif self.EVENT_ATTACK == event:
			btn = self.mouseModeButtonList[dir].GetChild("button_attack")
			func = player.MBF_ATTACK
			tooltip_text = localeInfo.TASKBAR_ATTACK
		elif self.EVENT_AUTO == event:
			btn = self.mouseModeButtonList[dir].GetChild("button_auto_attack")
			func = player.MBF_AUTO
			tooltip_text = localeInfo.TASKBAR_AUTO
		elif self.EVENT_MOVE_AND_ATTACK == event:
			btn = self.mouseModeButtonList[dir].GetChild("button_move_and_attack")
			func = player.MBF_SMART
			tooltip_text = localeInfo.TASKBAR_ATTACK
		elif self.EVENT_CAMERA == event:
			btn = self.mouseModeButtonList[dir].GetChild("button_camera")
			func = player.MBF_CAMERA
			tooltip_text = localeInfo.TASKBAR_CAMERA
		elif self.EVENT_SKILL == event:
			btn = self.mouseModeButtonList[dir].GetChild("button_skill")
			func = player.MBF_SKILL
			tooltip_text = localeInfo.TASKBAR_SKILL

		if 0 != btn:
			self.curMouseModeButton[dir].SetToolTipText(tooltip_text, 0, -18)
			self.curMouseModeButton[dir].SetUpVisual(btn.GetUpVisualFileName())
			self.curMouseModeButton[dir].SetOverVisual(btn.GetOverVisualFileName())
			self.curMouseModeButton[dir].SetDownVisual(btn.GetDownVisualFileName())
			self.curMouseModeButton[dir].Show()

		player.SetMouseFunc(type, func)

	def OnChangeCurrentSkill(self, skillSlotNumber):
		self.curSkillButton.SetSkill(skillSlotNumber)
		self.curSkillButton.Show()
		self.curMouseModeButton[self.MOUSE_BUTTON_RIGHT].Hide()

	def OverInButton(self, text):
		if self.buttonToolTip:
			self.buttonToolTip.SetText(text)
			self.buttonToolTip.Show()

	def OverOutButton(self):
		if self.buttonToolTip:
			self.buttonToolTip.Hide()

	def __SyncOffButtonPosition(self):
		if getattr(app, "ENABLE_OPENGL", 0):
			return
		if not getattr(self, "_offBtnAnchor", None) or not self.toggleButtonDict:
			return
		offBtn = self.toggleButtonDict.get(TaskBar.BUTTON_SHOP)
		if not offBtn:
			return
		agx, agy = self._offBtnAnchor.GetGlobalPosition()
		dx, dy = self._offBtnOffset
		targetGx = agx + dx
		targetGy = agy + dy
		curGx, curGy = offBtn.GetGlobalPosition()
		if curGx != targetGx or curGy != targetGy:
			lx, ly = offBtn.GetLocalPosition()
			shiftX = targetGx - curGx
			shiftY = targetGy - curGy
			offBtn.SetPosition(lx + shiftX, ly + shiftY)
			if offBtn.GetGlobalPosition()[0] != targetGx:
				offBtn.SetPosition(lx - shiftX, ly + shiftY)

	def OnMoveWindow(self, x, y):
		self.__SyncOffButtonPosition()

		if self.curMouseModeButton:
			(xLocalRight, yLocalRight) = self.curMouseModeButton[self.MOUSE_BUTTON_RIGHT].GetLocalPosition()
			if self.curSkillButton:
				self.curSkillButton.SetPosition(xLocalRight, 3)

			(xLeft, yLeft) = self.curMouseModeButton[self.MOUSE_BUTTON_LEFT].GetGlobalPosition()
			(xRight, yRight) = self.curMouseModeButton[self.MOUSE_BUTTON_RIGHT].GetGlobalPosition()

			if self.mouseModeButtonList:
				leftWnd = self.mouseModeButtonList[self.MOUSE_BUTTON_LEFT]
				rightWnd = self.mouseModeButtonList[self.MOUSE_BUTTON_RIGHT]
				leftWnd.SetPosition(xLeft, yLeft - leftWnd.GetHeight() - 5)
				rightWnd.SetPosition(xRight - rightWnd.GetWidth() + 32, yRight - rightWnd.GetHeight() - 5)

			if self.mouseImage:
				self.mouseImage.SetPosition(xRight, wndMgr.GetScreenHeight() - 34)

		if hasattr(self, "wndUtilityMenu") and self.wndUtilityMenu and self.wndUtilityMenu.IsShow():
			btn = self.toggleButtonDict.get(self.BUTTON_EXPAND)
			if not btn:
				btn = self.toggleButtonDict.get(self.BUTTON_CHAT)
			if btn:
				bx, by = btn.GetGlobalPosition()
				self.wndUtilityMenu.SetPosition(bx - 171, by - self.wndUtilityMenu.GetHeight() - 2)