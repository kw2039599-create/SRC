import chr, grp, app, math, wndMgr, snd, net, systemSetting, localeInfo, background, time
import ui, uiScriptLocale, networkModule, musicInfo, playerSettingModule
import uiCommon, uiMapNameShower, uiAffectShower, uiPlayerGauge, uiCharacter, uiTarget
import consoleModule, interfaceModule, uiTaskBar, uiInventory, constInfo, player

LEAVE_BUTTON_FOR_POTAL = False
NOT_NEED_DELETE_CODE = False
ENABLE_ENGNUM_DELETE_CODE = True
IS_MOBILE = bool(getattr(app, "ENABLE_OPENGL", 0))
SKILL_CACHE_FILE = "UserData/chr_skill_cache.inf"

FACE_IMAGE_DICT = {
	playerSettingModule.RACE_WARRIOR_M  : "icon/face/warrior_m.tga",
	playerSettingModule.RACE_WARRIOR_W  : "icon/face/warrior_w.tga",
	playerSettingModule.RACE_ASSASSIN_M : "icon/face/assassin_m.tga",
	playerSettingModule.RACE_ASSASSIN_W : "icon/face/assassin_w.tga",
	playerSettingModule.RACE_SURA_M     : "icon/face/sura_m.tga",
	playerSettingModule.RACE_SURA_W     : "icon/face/sura_w.tga",
	playerSettingModule.RACE_SHAMAN_M   : "icon/face/shaman_m.tga",
	playerSettingModule.RACE_SHAMAN_W   : "icon/face/shaman_w.tga",
}
if app.ENABLE_WOLFMAN_CHARACTER:
	FACE_IMAGE_DICT[playerSettingModule.RACE_WOLFMAN_M] = "icon/face/wolfman_m.tga"

FIXED_MOBILE_INTRO_ENV = {
	'x' : 1085800,
	'y' : 1777300,
	'dis' : 2500.0,
	'pit' : 5.0,
	'rot' : 80.0,
	'height' : 300.0,
	'snow' : 0,
}

def LoadAllCachedSkills():
	res = {}
	try:
		f = open(SKILL_CACHE_FILE, "r")
		for line in f.readlines():
			p = line.rstrip("\r\n").split("\t")
			if len(p) >= 2:
				res[p[0]] = (int(p[1]), p[2].split(",") if (len(p) >= 3 and p[2]) else [])
		f.close()
	except:
		pass
	return res

def SaveCurrentPlayerSkillsToCache():
	try:
		cName = player.GetName()
		if not cName:
			return
		sGrp = net.GetMainActorSkillGroup() if hasattr(net, "GetMainActorSkillGroup") else 0
		entries = []
		for s in (1, 2, 3, 4, 5, 6, 16, 17, 18, 19, 20, 21):
			g, l = player.GetSkillGrade(s), player.GetSkillLevel(s)
			if g > 0 or l > 0:
				entries.append("%d:%d:%d" % (s, g, l))
		cache = LoadAllCachedSkills()
		cache[cName] = (sGrp, entries)
		f = open(SKILL_CACHE_FILE, "w")
		for k, (g, lst) in cache.items():
			f.write("%s\t%d\t%s\n" % (k, g, ",".join(lst)))
		f.close()
	except:
		pass

if IS_MOBILE and hasattr(uiCharacter, "CharacterWindow") and hasattr(uiCharacter.CharacterWindow, "RefreshSkill"):
	if not getattr(uiCharacter.CharacterWindow, "_mobileSkillCacheHooked", False):
		_origRefreshSkill = uiCharacter.CharacterWindow.RefreshSkill
		def _HookedRefreshSkill(self, *a, **kw):
			r = _origRefreshSkill(self, *a, **kw)
			SaveCurrentPlayerSkillsToCache()
			return r
		uiCharacter.CharacterWindow.RefreshSkill = _HookedRefreshSkill
		uiCharacter.CharacterWindow._mobileSkillCacheHooked = True

def LoadGameDataOnce(key):
	loaded = getattr(constInfo, "_MOBILE_LOADED_GAMEDATA", None)
	if loaded is None:
		loaded = set()
		constInfo._MOBILE_LOADED_GAMEDATA = loaded
	if key not in loaded:
		playerSettingModule.LoadGameData(key)
		loaded.add(key)

def EnsureMobileIntroMapLoaded():
	if not IS_MOBILE:
		return
	try:
		if hasattr(ui, "_g_mobileKbBar") and ui._g_mobileKbBar:
			ui._g_mobileKbBar.Hide()
	except:
		pass

	# If intrologin already loaded the 3D map and it is active in CPythonBackground, reuse it directly!
	curMapName = ""
	try:
		curMapName = background.GetCurrentMapName()
	except:
		curMapName = ""

	if getattr(constInfo, "MOBILE_INTRO_MAP_READY", False) and curMapName and getattr(constInfo, "MOBILE_INTRO_ENV", None):
		env = constInfo.MOBILE_INTRO_ENV
		app.SetCamera(env['dis'], env['pit'], env['rot'], env['height'])
		background.SetViewDistanceSet(background.DISTANCE0, 7200)
		background.SelectViewDistanceNum(background.DISTANCE0)
		app.UpdateGame()
		return

	env = dict(FIXED_MOBILE_INTRO_ENV)
	constInfo.MOBILE_INTRO_ENV = env
	targetXY = (env['x'], env['y'])

	if not hasattr(constInfo, "MOBILE_SAVED_GRAPHICS"):
		constInfo.MOBILE_SAVED_GRAPHICS = (systemSetting.GetGraphicsLevel(), systemSetting.GetShadowQualityLevel(), systemSetting.GetTreeShadow())
	systemSetting.SetShadowQualityLevel(0)
	systemSetting.SetTreeShadow(0)
	systemSetting.SetGraphicsLevel(1)
	if app.ENABLE_FOV_OPTION:
		systemSetting.SetFOVLevel(30.0)

	# Destroy any stale CMapManager state first so CMapManager::LoadMap never returns false on IsMapReady()
	if curMapName:
		try:
			background.Destroy()
		except:
			pass

	app.SetCamera(env['dis'], env['pit'], env['rot'], env['height'])
	for wx, wy in ((1085800, 1777300), (890100, 24600), (890167, 24669)):
		net.Warp(wx, wy)
		try:
			if background.GetCurrentMapName():
				env['x'], env['y'] = wx, wy
				break
		except:
			pass
	background.SetViewDistanceSet(background.DISTANCE0, 7200)
	background.SelectViewDistanceNum(background.DISTANCE0)
	background.SetEnvironmentData(0)
	constInfo.MOBILE_INTRO_WARPED_XY = (env['x'], env['y'])
	constInfo.MOBILE_INTRO_LAST_WARP = app.GetTime()
	constInfo.MOBILE_INTRO_MAP_READY = True
	app.UpdateGame()

def DestroyMobileIntroMap():
	if not IS_MOBILE:
		return
	if hasattr(constInfo, "MOBILE_SAVED_GRAPHICS"):
		g, s, t = constInfo.MOBILE_SAVED_GRAPHICS
		systemSetting.SetShadowQualityLevel(s)
		systemSetting.SetTreeShadow(t)
		systemSetting.SetGraphicsLevel(g)
		del constInfo.MOBILE_SAVED_GRAPHICS
	if getattr(constInfo, "MOBILE_INTRO_MAP_READY", False):
		constInfo.MOBILE_INTRO_MAP_READY = False
		try:
			background.Destroy()
		except:
			pass

def DrawCornerCrosshairs(x, y, w, h, color=0xFF5A5243):
	grp.SetColor(color)
	for cx, cy in ((x + 3, y + 3), (x + w - 4, y + 3), (x + 3, y + h - 4), (x + w - 4, y + h - 4)):
		grp.RenderBar(cx - 2, cy, 5, 1)
		grp.RenderBar(cx, cy - 2, 1, 5)

def DrawDiamondDivider(x, y, w, lineCol=0xFF2E2920, diaCol=0xFF9C8458):
	midX = x + w / 2
	grp.SetColor(lineCol)
	grp.RenderBar(x, y, w / 2 - 8, 1)
	grp.RenderBar(midX + 8, y, w / 2 - 8, 1)
	grp.SetColor(diaCol)
	grp.RenderBox(midX - 3, y - 3, 6, 6)

def DrawStatVectorIcon(statIdx, cx, cy):
	if statIdx == 0: # HP Heart
		grp.SetColor(0xFFB5A895)
		grp.RenderBar(cx - 4, cy - 3, 4, 4)
		grp.RenderBar(cx + 1, cy - 3, 4, 4)
		grp.RenderBar(cx - 3, cy + 1, 7, 3)
		grp.RenderBar(cx - 1, cy + 4, 3, 2)
	elif statIdx == 1: # INT Tome / Book
		grp.SetColor(0xFFB5A895)
		grp.RenderBox(cx - 4, cy - 5, 9, 10)
		grp.RenderBar(cx - 2, cy - 2, 5, 1)
		grp.RenderBar(cx - 2, cy + 1, 5, 1)
	elif statIdx == 2: # STR Lightning Bolt
		grp.SetColor(0xFFB5A895)
		grp.RenderLine(cx + 2, cy - 5, -4, 5)
		grp.RenderLine(cx - 2, cy, 4, 0)
		grp.RenderLine(cx + 2, cy, -4, 5)
	else: # DEX Wing / Boot
		grp.SetColor(0xFFB5A895)
		grp.RenderBar(cx - 4, cy - 2, 8, 2)
		grp.RenderBar(cx - 2, cy + 1, 6, 2)
		grp.RenderBar(cx, cy + 4, 4, 2)

class MobileCardPanel(ui.Window):
	def __init__(self, parent, x, y, w, h):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.SetPosition(x, y)
		self.SetSize(w, h)
		self.AddFlag("not_pick")
		self.Show()
	def __del__(self):
		ui.Window.__del__(self)
	def OnRender(self):
		x, y = self.GetGlobalPosition()
		w, h = self.GetWidth(), self.GetHeight()
		grp.SetColor(0xD80E0D0B); grp.RenderBar(x, y, w, h)
		grp.SetColor(0xFF3A3328); grp.RenderBox(x, y, w, h)
		grp.SetColor(0xFF231F1A); grp.RenderBox(x + 2, y + 2, w - 4, h - 4)
		DrawCornerCrosshairs(x, y, w, h)

class MobileFlatButton(ui.Window):
	def __init__(self, parent, x, y, w, h, text, event=None, style="PRIMARY"):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.AddFlag("ltr")
		self.SetPosition(x, y)
		self.SetSize(w, h)
		self.event, self.style = event, style
		self.isOver = self.isDown = self.selected = False
		self.enable = True
		self.textLine = ui.TextLine()
		self.textLine.SetParent(self)
		self.textLine.AddFlag("ltr")
		self.textLine.SetPosition(w / 2, h / 2 - 1)
		self.textLine.SetHorizontalAlignCenter()
		self.textLine.SetVerticalAlignCenter()
		self.textLine.SetOutline()
		self.textLine.SetPackedFontColor(0xFFFFF4D8 if style != "DANGER" else 0xFFFFD8D8)
		self.textLine.SetText(text)
		self.textLine.AddFlag("not_pick")
		self.textLine.Show()
		self.Show()
	def __del__(self):
		ui.Window.__del__(self)
	def SetText(self, t): self.textLine.SetText(t)
	def SetEvent(self, func, *a): self.event = (lambda f=func, args=a: f(*args)) if func else None
	def Enable(self): self.enable = True
	def Disable(self): self.enable = self.isDown = self.isOver = False
	def SetUp(self): self.isDown = self.selected = False
	def Down(self): self.selected = True
	def OnMouseOverIn(self):
		if self.enable: self.isOver = True
	def OnMouseOverOut(self): self.isOver = self.isDown = False
	def OnMouseLeftButtonDown(self):
		if self.enable: self.isDown = True
		return True
	def OnMouseLeftButtonUp(self):
		if not self.enable: return True
		was = self.isDown; self.isDown = False
		if was and self.event:
			snd.PlaySound("sound/ui/click.wav")
			self.event()
		return True
	def OnRender(self):
		x, y = self.GetGlobalPosition()
		w, h = self.GetWidth(), self.GetHeight()
		act = self.isDown or self.selected
		if not self.enable:
			bg, rim = 0xAA12100E, 0xFF3A352D
		elif self.style == "PRIMARY":
			bg = 0xFF7A5D2B if act else 0xFF5E4720
			rim = 0xFFFFD778 if act else 0xFFE5B85C
		elif self.style == "DANGER":
			bg = 0xFF581A22 if act else 0xFF281515
			rim = 0xFFFF8888 if act else 0xFF8C4646
		else:
			bg = 0xFF332B1E if act else 0xFF1F1C18
			rim = 0xFFE5B85C if act else 0xFF4A4133
		grp.SetColor(bg); grp.RenderBar(x, y, w, h)
		grp.SetColor(rim); grp.RenderBox(x, y, w, h)
		if self.style == "PRIMARY":
			grp.SetColor(0xFFE5B85C)
			grp.RenderBox(x + 10, y + h / 2 - 2, 4, 4)
			grp.RenderBox(x + w - 14, y + h / 2 - 2, 4, 4)

class MobileStatGaugeBar(ui.Window):
	def __init__(self, parent, x, y, w, h, color=0xFFE6B84D):
		ui.Window.__init__(self)
		self.SetParent(parent); self.SetPosition(x, y); self.SetSize(w, h)
		self.ratio, self.color = 0.0, color
		self.AddFlag("not_pick"); self.Show()
	def __del__(self): ui.Window.__del__(self)
	def SetPercentage(self, c, m): self.ratio = max(0.0, min(1.0, float(c) / float(m))) if m > 0.0 else 0.0
	def OnRender(self):
		x, y = self.GetGlobalPosition(); w, h = self.GetWidth(), self.GetHeight()
		grp.SetColor(0xD80A0908); grp.RenderBar(x, y, w, h)
		fw = int((w - 2) * self.ratio)
		if fw > 0: grp.SetColor(self.color); grp.RenderBar(x + 1, y + 1, fw, h - 2)
		grp.SetColor(0xFF4A3F31); grp.RenderBox(x, y, w, h)

class MobilePinKeypadModal(ui.Window):
	"""Calculator-Style 7-Digit Character Deletion PIN Pad matching reference 17.30.11.jpeg."""
	def __init__(self, parent):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.AddFlag("ltr")
		scrW, scrH = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
		self.SetPosition(0, 0)
		self.SetSize(scrW, scrH)
		self.cardW = 340
		self.cardH = 396
		self.maxLen = 7
		self.pinValue = ""
		self.onConfirmCallback = None

		self.headerText = ui.TextLine()
		self.headerText.SetParent(self)
		self.headerText.AddFlag("ltr")
		self.headerText.AddFlag("not_pick")
		self.headerText.SetHorizontalAlignCenter()
		self.headerText.SetVerticalAlignCenter()
		self.headerText.SetOutline()
		self.headerText.SetPackedFontColor(0xFFF2EFE9)
		self.headerText.SetText("„⁄·Ê„« ")
		self.headerText.Show()

		self.promptText = ui.TextLine()
		self.promptText.SetParent(self)
		self.promptText.AddFlag("ltr")
		self.promptText.AddFlag("not_pick")
		self.promptText.SetHorizontalAlignCenter()
		self.promptText.SetVerticalAlignCenter()
		self.promptText.SetOutline()
		self.promptText.SetPackedFontColor(0xFFE6E2DA)
		self.promptText.SetText("√œŒ· ﬂÊœ Õ–› «·‘Œ’Ì… («·≈› —«÷Ì: 1234567)")
		self.promptText.Show()

		self.displayText = ui.TextLine()
		self.displayText.SetParent(self)
		self.displayText.AddFlag("ltr")
		self.displayText.AddFlag("not_pick")
		self.displayText.SetHorizontalAlignCenter()
		self.displayText.SetVerticalAlignCenter()
		self.displayText.SetOutline()
		self.displayText.SetPackedFontColor(0xFFF7EFE0)
		self.displayText.SetText("")
		self.displayText.Show()

		self.keyBtns = []
		keysLayout = [
			("1", "SECONDARY"), ("2", "SECONDARY"), ("3", "SECONDARY"),
			("4", "SECONDARY"), ("5", "SECONDARY"), ("6", "SECONDARY"),
			("7", "SECONDARY"), ("8", "SECONDARY"), ("9", "SECONDARY"),
			("C", "PRIMARY"),   ("0", "SECONDARY"), ("<-", "PRIMARY"),
		]
		for idx, (kLabel, kStyle) in enumerate(keysLayout):
			btn = MobileFlatButton(
				self, 0, 0, 52, 40, kLabel,
				lambda k=kLabel: self.__OnPressKey(k),
				kStyle
			)
			self.keyBtns.append(btn)

		self.okBtn = MobileFlatButton(
			self, 0, 0, 122, 36,
			"„Ê«›ﬁ",
			ui.__mem_func__(self.__OnConfirm),
			"PRIMARY"
		)
		self.cancelBtn = MobileFlatButton(
			self, 0, 0, 122, 36,
			"≈·€«¡",
			ui.__mem_func__(self.Close),
			"SECONDARY"
		)
		self.Hide()

	def __del__(self):
		ui.Window.__del__(self)

	def __LayoutChildren(self):
		scrW, scrH = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
		self.SetSize(scrW, scrH)
		cx = (scrW - self.cardW) / 2
		cy = (scrH - self.cardH) / 2

		self.headerText.SetPosition(cx + self.cardW - 42, cy + 22)
		self.promptText.SetPosition(cx + self.cardW / 2, cy + 62)
		self.displayText.SetPosition(cx + self.cardW / 2, cy + 103)

		btnW, btnH, gap = 52, 40, 8
		gridW = btnW * 3 + gap * 2
		startX = cx + (self.cardW - gridW) / 2
		startY = cy + 136
		for idx, btn in enumerate(self.keyBtns):
			col = idx % 3
			row = idx / 3
			btn.SetPosition(startX + col * (btnW + gap), startY + row * (btnH + gap))

		botY = cy + self.cardH - 52
		actW = 122
		self.okBtn.SetPosition(cx + (self.cardW / 2) - actW - 6, botY)
		self.cancelBtn.SetPosition(cx + (self.cardW / 2) + 6, botY)

	def OpenForDelete(self, charName, onConfirmCallback):
		self.pinValue = ""
		self.onConfirmCallback = onConfirmCallback
		if charName:
			self.promptText.SetText("Õ–› (%s) - √œŒ· «·ﬂÊœ («·≈› —«÷Ì: 1234567)" % str(charName))
		else:
			self.promptText.SetText("√œŒ· ﬂÊœ Õ–› «·‘Œ’Ì… («·≈› —«÷Ì: 1234567)")
		self.__LayoutChildren()
		self.__RefreshDisplay()
		self.Show()
		self.SetTop()

	def Close(self):
		self.Hide()

	def __RefreshDisplay(self):
		if not self.pinValue:
			self.displayText.SetPackedFontColor(0xFF787C85)
			self.displayText.SetText("")
		else:
			self.displayText.SetPackedFontColor(0xFFFFD888)
			self.displayText.SetText(" ".join(["*"] * len(self.pinValue)))

	def __OnPressKey(self, k):
		if k == "C":
			self.pinValue = ""
		elif k == "<-":
			self.pinValue = self.pinValue[:-1]
		else:
			if len(self.pinValue) < self.maxLen:
				self.pinValue += k
		self.__RefreshDisplay()

	def __OnConfirm(self):
		if not self.pinValue:
			return
		cb = self.onConfirmCallback
		val = self.pinValue
		self.Hide()
		if cb:
			cb(val)

	def OnMouseLeftButtonDown(self):
		return True

	def OnRender(self):
		scrW, scrH = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
		cx = (scrW - self.cardW) / 2
		cy = (scrH - self.cardH) / 2
		w, h = self.cardW, self.cardH
		# Dimmed backdrop
		grp.SetColor(0x78000000)
		grp.RenderBar(0, 0, scrW, scrH)
		# Outer soft shadow
		grp.SetColor(0xA0000000)
		grp.RenderBar(cx - 4, cy - 4, w + 8, h + 8)
		# Matte obsidian body
		grp.SetColor(0xF60D0E12)
		grp.RenderBar(cx, cy, w, h)
		# Header divider line
		grp.SetColor(0xFF26231D)
		grp.RenderBar(cx + 18, cy + 42, w - 36, 1)
		# Outer border
		grp.SetColor(0xFF3A3224)
		grp.RenderBox(cx, cy, w, h)
		# Golden-bordered PIN display pill box (172 x 34)
		dispW, dispH = 172, 34
		dx = cx + (w - dispW) / 2
		dy = cy + 87
		grp.SetColor(0xEE1F180F)
		grp.RenderBar(dx, dy, dispW, dispH)
		grp.SetColor(0xFF9C7230)
		grp.RenderBox(dx, dy, dispW, dispH)
		grp.SetColor(0x44FFD888)
		grp.RenderBox(dx + 1, dy + 1, dispW - 2, dispH - 2)

class SelectCharacterWindow(ui.Window):
	if app.ENABLE_PLAYER_PER_ACCOUNT5:
		SLOT_ROTATION = [135.0, 207.0, 279.0, 351.0, 63.0]
		SLOT_COUNT = 5
	else:
		SLOT_ROTATION = [135.0, 225.0, 315.0, 45.0]
		SLOT_COUNT = 4
	CHARACTER_TYPE_COUNT = 5 if app.ENABLE_WOLFMAN_CHARACTER else 4
	EMPIRE_NAME = { net.EMPIRE_A : localeInfo.EMPIRE_A, net.EMPIRE_B : localeInfo.EMPIRE_B, net.EMPIRE_C : localeInfo.EMPIRE_C }
	JOB_NAME_AR = { 0 : "„Õ«—»", 1 : "‰Ì‰Ã«", 2 : "”Ê—«", 3 : "‘«„«‰", 4 : "·Ìﬂ«‰—" }

	class CharacterRenderer(ui.Window):
		def __init__(self, owner=None):
			ui.Window.__init__(self)
			self.owner = owner
		def __del__(self):
			ui.Window.__del__(self)
		def OnRender(self):
			if IS_MOBILE and getattr(constInfo, "MOBILE_INTRO_MAP_READY", False):
				for i in xrange(SelectCharacterWindow.SLOT_COUNT):
					if chr.HasInstance(i):
						chr.SelectInstance(i); chr.Hide()
				env = constInfo.MOBILE_INTRO_ENV
				app.SetCamera(env['dis'], env['pit'], env['rot'], env['height'])
				app.RenderGame()
				grp.PopState()
				grp.SetInterfaceRenderState()
				selSlot = self.owner.slot if self.owner else 0
				if chr.HasInstance(selSlot):
					chr.SelectInstance(selSlot); chr.Show()

			grp.ClearDepthBuffer()
			grp.SetGameRenderState()
			grp.PushState()
			grp.SetOmniLight()

			screenWidth = float(max(1, wndMgr.GetScreenWidth()))
			screenHeight = float(max(1, wndMgr.GetScreenHeight()))
			if IS_MOBILE:
				grp.SetViewport(0.0, 0.0, 1.0, 1.0)
				grp.SetPositionCamera(0.0, 0.0, 95.0, 1500.0, 8.0, 180.0)
				# Use zNear = 100.0 (instead of 1000.0) so forward-moving skills never get clipped by the near plane
				grp.SetPerspective(10.0, screenWidth / screenHeight, 100.0, 5000.0)
				selSlot = self.owner.slot if self.owner else 0
				if chr.HasInstance(selSlot):
					chr.SelectInstance(selSlot)
					chr.SetPixelPosition(0, 0, 30)
					chr.SetRotation(0.0)
			else:
				newScreenWidth = float(screenWidth - 270.0)
				newScreenHeight = float(screenHeight)
				grp.SetViewport(270.0 / screenWidth, 0.0, newScreenWidth / screenWidth, newScreenHeight / screenHeight)
				app.SetCenterPosition(0.0, 0.0, 0.0)
				app.SetCamera(1550.0, 15.0, 180.0, 95.0)
				grp.SetPerspective(10.0, newScreenWidth / newScreenHeight, 1000.0, 3000.0)

			(x, y) = app.GetCursorPosition()
			grp.SetCursorPosition(x, y)
			chr.Deform()
			chr.Render()
			if IS_MOBILE:
				try:
					import effect
					effect.Render()
				except:
					pass

			grp.RestoreViewport()
			grp.PopState()
			grp.SetInterfaceRenderState()

	def __init__(self, stream):
		ui.Window.__init__(self)
		net.SetPhaseWindow(net.PHASE_WINDOW_SELECT, self)
		self.stream = stream
		self.slot = self.stream.GetCharacterSlot()
		self.openLoadingFlag = False
		self.startIndex = -1
		self.startReservingTime = 0
		self.startWaitDuration = constInfo.SELECT_CHAR_NO_DELAY
		self.flagDict = {}
		self.curRotation = list(self.SLOT_ROTATION)
		self.destRotation = list(self.SLOT_ROTATION)
		self.curNameAlpha = [0.0] * self.CHARACTER_TYPE_COUNT
		self.destNameAlpha = [0.0] * self.CHARACTER_TYPE_COUNT
		self.curGauge = [0.0, 0.0, 0.0, 0.0]
		self.destGauge = [0.0, 0.0, 0.0, 0.0]
		self.dlgBoard = 0
		self.changeNameFlag = False
		self.nameInputBoard = None
		self.sendedChangeNamePacket = False
		self.isLoad = 0
		self.mobileHudOverlay = None
		self.mobileInfoCard = None
		self.mobileJobLabel = None
		self.mobileDeletePinModal = None
		self.mobileSlotBtns = []
		self.mobileWidgets = []

	def __del__(self):
		ui.Window.__del__(self)
		net.SetPhaseWindow(net.PHASE_WINDOW_SELECT, 0)

	def Open(self):
		systemSetting.GetWidth = wndMgr.GetScreenWidth
		systemSetting.GetHeight = wndMgr.GetScreenHeight
		self.lastScreenWidth = wndMgr.GetScreenWidth()
		self.lastScreenHeight = wndMgr.GetScreenHeight()
		if IS_MOBILE:
			EnsureMobileIntroMapLoaded()
		if not self.__LoadBoardDialog(uiScriptLocale.LOCALE_UISCRIPT_PATH + "selectcharacterwindow.py"):
			return
		if not self.__LoadQuestionDialog("uiscript/questiondialog.py"):
			return
		LoadGameDataOnce("INIT")
		self.InitCharacterBoard()
		self.btnStart.Enable(); self.btnCreate.Enable(); self.btnDelete.Enable(); self.btnExit.Enable()
		self.btnLeft.Enable(); self.btnRight.Enable()
		self.dlgBoard.Show()
		self.SetWindowName("SelectCharacterWindow")
		self.Show()
		if self.slot >= 0:
			self.SelectSlot(self.slot)
		if musicInfo.selectMusic != "":
			snd.SetMusicVolume(systemSetting.GetMusicVolume())
			snd.FadeInMusic("BGM/" + musicInfo.selectMusic)
		if not IS_MOBILE:
			app.SetCenterPosition(0.0, 0.0, 0.0)
			app.SetCamera(1550.0, 15.0, 180.0, 95.0)
		self.isLoad = 1
		self.Refresh()
		if self.stream.isAutoSelect:
			self.SelectSlot(self.stream.GetCharacterSlot())
			self.StartGame()
		self.HideAllFlag()
		self.SetEmpire(net.GetEmpireID())
		app.ShowCursor()

	def Close(self):
		if musicInfo.selectMusic != "":
			snd.FadeOutMusic("BGM/" + musicInfo.selectMusic)
		self.stream.popupWindow.Close()
		self.mSlotFaces = self.mSlotNames = self.mSlotLevels = self.mSlotJobs = self.mSlotCreateTxts = []
		self.mRightFace = self.mTopTitleTxt = self.mSungmaTitleTxt = None
		self.CharacterName = self.CharacterLevel = self.PlayTime = self.GuildName = None
		self.CharacterHTH = self.CharacterINT = self.CharacterSTR = self.CharacterDEX = None
		self.labelHTH = self.labelINT = self.labelSTR = self.labelDEX = None
		self.GaugeList = self.sungmaImages = self.NameList = []
		self.btnStart = self.btnCreate = self.btnDelete = self.btnExit = self.btnLeft = self.btnRight = None
		self.mobileSlotBtns = []
		self.mobileWidgets = []
		if self.mobileDeletePinModal:
			self.mobileDeletePinModal.Hide()
			self.mobileDeletePinModal = None
		if self.mobileHudOverlay:
			self.mobileHudOverlay.OnRender = None
			self.mobileHudOverlay.Hide()
			self.mobileHudOverlay = None
		self.mobileInfoCard = self.mobileJobLabel = None
		self.empireName = self.backGround = self.chrRenderer = None
		self.flagDict = {}
		if self.dlgBoard:
			self.dlgBoard.Hide()
			self.dlgBoard.ClearDictionary()
			self.dlgBoard = None
		if self.dlgQuestion:
			self.dlgQuestion.ClearDictionary()
		self.dlgQuestion = self.dlgQuestionText = self.dlgQuestionAcceptButton = self.dlgQuestionCancelButton = None
		self.privateInputBoard = self.nameInputBoard = None
		for i in xrange(self.SLOT_COUNT):
			chr.DeleteInstance(i)
		if IS_MOBILE and (self.startIndex != -1 or self.openLoadingFlag):
			DestroyMobileIntroMap()
		self.Hide()
		self.KillFocus()
		app.HideCursor()

	def SetEmpire(self, id):
		self.empireName.SetText(self.EMPIRE_NAME.get(id, ""))
		if self.flagDict.has_key(id) and not IS_MOBILE:
			self.flagDict[id].Show()

	def HideAllFlag(self):
		for flag in self.flagDict.values():
			flag.Hide()

	def Refresh(self):
		if not self.isLoad:
			return
		firstValid = -1
		for index in xrange(self.SLOT_COUNT - 1, -1, -1):
			id = net.GetAccountCharacterSlotDataInteger(index, net.ACCOUNT_CHARACTER_SLOT_ID)
			race = net.GetAccountCharacterSlotDataInteger(index, net.ACCOUNT_CHARACTER_SLOT_RACE)
			form = net.GetAccountCharacterSlotDataInteger(index, net.ACCOUNT_CHARACTER_SLOT_FORM)
			name = net.GetAccountCharacterSlotDataString(index, net.ACCOUNT_CHARACTER_SLOT_NAME)
			hair = net.GetAccountCharacterSlotDataInteger(index, net.ACCOUNT_CHARACTER_SLOT_HAIR)
			acce = net.GetAccountCharacterSlotDataInteger(index, net.ACCOUNT_CHARACTER_SLOT_ACCE) if app.ENABLE_ACCE_COSTUME_SYSTEM else 0
			if id:
				self.MakeCharacter(index, id, name, race, form, hair, acce)
				firstValid = index
		if self.GetCharacterSlotID(self.slot) == 0 and firstValid >= 0:
			self.slot = firstValid
		self.SelectSlot(self.slot)

	def GetCharacterSlotID(self, slotIndex):
		return net.GetAccountCharacterSlotDataInteger(slotIndex, net.ACCOUNT_CHARACTER_SLOT_ID)

	def __LoadQuestionDialog(self, fileName):
		self.dlgQuestion = ui.ScriptWindow()
		pyScrLoader = ui.PythonScriptLoader()
		pyScrLoader.LoadScriptFile(self.dlgQuestion, fileName)
		GetObject = self.dlgQuestion.GetChild
		self.dlgQuestionText = GetObject("message")
		self.dlgQuestionAcceptButton = GetObject("accept")
		self.dlgQuestionCancelButton = GetObject("cancel")
		self.dlgQuestionText.SetText(localeInfo.SELECT_DO_YOU_DELETE_REALLY)
		self.dlgQuestionAcceptButton.SetEvent(ui.__mem_func__(self.RequestDeleteCharacter))
		self.dlgQuestionCancelButton.SetEvent(ui.__mem_func__(self.dlgQuestion.Hide))
		return 1

	def __SetupMobileSelectUI(self):
		from _weakref import proxy
		ownerProxy = proxy(self)
		self.mobileWidgets = []
		scrW, scrH = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
		self.SetSize(scrW, scrH)
		self.dlgBoard.SetSize(scrW, scrH)
		for k, v in self.dlgBoard.ElementDictionary.items():
			try: v.Hide()
			except: pass
		for ch in getattr(self.dlgBoard, "Children", []):
			try: ch.Hide()
			except: pass

		self.chrRenderer.SetParent(self.dlgBoard)
		self.chrRenderer.SetPosition(0, 0)
		self.chrRenderer.SetSize(scrW, scrH)
		self.chrRenderer.Show()

		class _SelectHudCanvas(ui.Window):
			def __init__(self):
				ui.Window.__init__(self)
				self.SetParent(ownerProxy.dlgBoard)
				self.AddFlag("ltr")
				self.SetPosition(0, 0)
				self.SetSize(scrW, scrH)
				self.Show()
			def __del__(self):
				ui.Window.__del__(self)
			def OnMouseLeftButtonUp(self):
				if ownerProxy:
					return ownerProxy._OnTapMobileSelectCanvas()
				return True
			def OnRender(self):
				if ownerProxy:
					ownerProxy._RenderMobileSelectCanvas()

		ov = _SelectHudCanvas()
		self.mobileHudOverlay = ov
		self.mobileWidgets.append(ov)

		# Parent all widgets directly to self.dlgBoard so ov has zero children (prevents C++ parent-before-child crash in Close)
		boardParent = self.dlgBoard

		def MakeTxt(text, color, center=False):
			t = ui.TextLine()
			t.SetParent(boardParent)
			t.AddFlag("ltr")
			t.AddFlag("not_pick")
			t.SetPackedFontColor(color)
			t.SetOutline()
			t.SetHorizontalAlignCenter()
			t.SetVerticalAlignCenter()
			t._isLeftAligned = not bool(center)
			t.SetText(text)
			t.Show()
			self.mobileWidgets.append(t)
			return t

		self.mTopTitleTxt = MakeTxt("«Œ Ì«— «·‘Œ’Ì…", 0xFFF2ECE1, False)

		self.mSlotFaces = []
		self.mSlotNames = []
		self.mSlotLevels = []
		self.mSlotJobs = []
		self.mSlotCreateTxts = []
		for _ in xrange(self.SLOT_COUNT):
			fImg = ui.ExpandedImageBox()
			fImg.SetParent(boardParent)
			fImg.AddFlag("ltr")
			fImg.AddFlag("not_pick")
			fImg.Hide()
			self.mSlotFaces.append(fImg)
			self.mobileWidgets.append(fImg)
			self.mSlotNames.append(MakeTxt("", 0xFFFFFFFF, False))
			self.mSlotLevels.append(MakeTxt("", 0xFFE5B85C, False))
			self.mSlotJobs.append(MakeTxt("", 0xFF9E9689, False))
			self.mSlotCreateTxts.append(MakeTxt("≈‰‘«¡ ‘Œ’Ì…", 0xFFE5B85C, False))

		self.mRightFace = ui.ExpandedImageBox()
		self.mRightFace.SetParent(boardParent)
		self.mRightFace.AddFlag("ltr")
		self.mRightFace.AddFlag("not_pick")
		self.mRightFace.Hide()
		self.mobileWidgets.append(self.mRightFace)

		self.CharacterName = MakeTxt("", 0xFFFFFFFF, False)
		self.mobileJobLabel = MakeTxt("", 0xFFE5B85C, False)
		self.CharacterLevel = MakeTxt("", 0xFFE6DFD3, False)
		self.GuildName = MakeTxt("", 0xFFE6DFD3, False)
		self.PlayTime = MakeTxt("", 0xFFE6DFD3, False)
		self.mSungmaTitleTxt = MakeTxt("", 0xFFCEC6B5, False)

		self.labelHTH = MakeTxt("ÕÌÊÌ…", 0xFFCEC6B5, False)
		self.labelINT = MakeTxt("–ﬂ«¡", 0xFFCEC6B5, False)
		self.labelSTR = MakeTxt("ﬁÊ…", 0xFFCEC6B5, False)
		self.labelDEX = MakeTxt("„‰«Ê—…", 0xFFCEC6B5, False)
		self.CharacterHTH = MakeTxt("0", 0xFFFFFFFF, True)
		self.CharacterINT = MakeTxt("0", 0xFFFFFFFF, True)
		self.CharacterSTR = MakeTxt("0", 0xFFFFFFFF, True)
		self.CharacterDEX = MakeTxt("0", 0xFFFFFFFF, True)
		self.sungmaImages = []
		self.GaugeList = [MobileStatGaugeBar(boardParent, -500, -500, 10, 4) for _ in xrange(4)]

		midX = scrW / 2
		botY = scrH - 48
		self.btnStart = MobileFlatButton(boardParent, midX - 118, botY, 136, 36, "«»œ√ «··⁄»", ui.__mem_func__(self.StartGame), "PRIMARY")
		self.btnCreate = MobileFlatButton(boardParent, midX - 118, botY, 136, 36, "≈‰‘«¡", ui.__mem_func__(self.CreateCharacter), "PRIMARY")
		self.btnExit = MobileFlatButton(boardParent, midX + 26, botY, 92, 36, "≈€·«ﬁ", ui.__mem_func__(self.ExitSelect), "SECONDARY")
		self.btnDelete = MobileFlatButton(boardParent, -500, -500, 10, 10, "", ui.__mem_func__(self.PopupDeleteQuestion if NOT_NEED_DELETE_CODE else self.InputPrivateCode), "DANGER")
		self.btnLeft = MobileFlatButton(boardParent, -500, -500, 10, 10, "<", ui.__mem_func__(self.DecreaseSlotIndex), "SECONDARY")
		self.btnRight = MobileFlatButton(boardParent, -500, -500, 10, 10, ">", ui.__mem_func__(self.IncreaseSlotIndex), "SECONDARY")
		self.mobileDeletePinModal = MobilePinKeypadModal(boardParent)
		self.mobileWidgets.extend(self.GaugeList + [self.btnStart, self.btnCreate, self.btnExit, self.btnDelete, self.btnLeft, self.btnRight, self.mobileDeletePinModal])

	def __SetTextPos(self, textLine, x, y):
		if not textLine:
			return
		targetX = int(x)
		if getattr(textLine, "_isLeftAligned", False):
			tw, _ = textLine.GetTextSize()
			targetX += tw / 2
		textLine.SetPosition(targetX, int(y))
		gx, _ = textLine.GetGlobalPosition()
		if abs(gx - targetX) > 2:
			textLine.SetPosition(int(2 * targetX - gx), int(y))

	def _OnTapMobileSelectCanvas(self):
		mx, my = wndMgr.GetMousePosition()
		leftX, leftY, leftW = 68, 58, 252
		if leftX <= mx <= leftX + leftW:
			cardStartY = leftY + 10
			cardStepY = 74
			for sIdx in xrange(self.SLOT_COUNT):
				cy = cardStartY + sIdx * cardStepY
				if (leftX + 8) <= mx <= (leftX + leftW - 8) and cy <= my <= cy + 68:
					cid = self.GetCharacterSlotID(sIdx)
					if cid != 0:
						delX = leftX + leftW - 44
						delY = cy + 21
						if delX <= mx <= delX + 26 and delY <= my <= delY + 26:
							self.SelectSlot(sIdx)
							if NOT_NEED_DELETE_CODE:
								self.PopupDeleteQuestion()
							else:
								self.InputPrivateCode()
							return True
						self.SelectSlot(sIdx)
					else:
						self.SelectSlot(sIdx)
						self.CreateCharacter()
					return True
		return True

	def _RenderMobileSelectCanvas(self):
		sw = wndMgr.GetScreenWidth()
		sh = wndMgr.GetScreenHeight()

		# Clean floating title in top-left (no black bar across character heads!)
		grp.SetColor(0xFFE5B85C)
		grp.RenderBox(68, 18, 5, 5)
		self.__SetTextPos(self.mTopTitleTxt, 78, 20)
		grp.SetColor(0xFFD6A34A)
		grp.RenderBar(68, 34, 115, 2)

		# 2. Left Panel: Character Slot Cards + "+ Create" Cards
		leftX, leftY = 68, 58
		leftW = 252
		leftH = sh - 126
		grp.SetColor(0xD80E0D0B); grp.RenderBar(leftX, leftY, leftW, leftH)
		grp.SetColor(0xFF3A3328); grp.RenderBox(leftX, leftY, leftW, leftH)
		grp.SetColor(0xFF231F1A); grp.RenderBox(leftX + 2, leftY + 2, leftW - 4, leftH - 4)
		DrawCornerCrosshairs(leftX, leftY, leftW, leftH)

		cardStartY = leftY + 10
		cardStepY = 74
		cardW = leftW - 16
		cardH = 68
		cx = leftX + 8

		for sIdx in xrange(self.SLOT_COUNT):
			cy = cardStartY + sIdx * cardStepY
			if cy + cardH > leftY + leftH - 6:
				self.mSlotFaces[sIdx].Hide()
				self.mSlotNames[sIdx].Hide()
				self.mSlotLevels[sIdx].Hide()
				self.mSlotJobs[sIdx].Hide()
				self.mSlotCreateTxts[sIdx].Hide()
				continue

			cid = net.GetAccountCharacterSlotDataInteger(sIdx, net.ACCOUNT_CHARACTER_SLOT_ID)
			isSel = (sIdx == self.slot)

			if cid != 0:
				self.mSlotCreateTxts[sIdx].Hide()
				# Occupied Character Card
				grp.SetColor(0xE63D2F18 if isSel else 0xCC161411)
				grp.RenderBar(cx, cy, cardW, cardH)
				grp.SetColor(0xFFE5B85C if isSel else 0xFF332C22)
				grp.RenderBox(cx, cy, cardW, cardH)
				if isSel:
					grp.SetColor(0xFFE5B85C)
					grp.RenderBox(cx + 4, cy + cardH / 2 - 2, 4, 4)

				# Portrait socket (48x48)
				px, py = cx + 12, cy + 10
				grp.SetColor(0xFF0E0C0A); grp.RenderBar(px, py, 48, 48)
				grp.SetColor(0xFF5A4E3C); grp.RenderBox(px, py, 48, 48)

				race = net.GetAccountCharacterSlotDataInteger(sIdx, net.ACCOUNT_CHARACTER_SLOT_RACE)
				facePath = FACE_IMAGE_DICT.get(race, "icon/face/warrior_m.tga")
				fImg = self.mSlotFaces[sIdx]
				if getattr(fImg, "_loadedPath", "") != facePath:
					fImg._loadedPath = facePath
					try:
						fImg.LoadImage(facePath)
						fw, fh = max(1, fImg.GetWidth()), max(1, fImg.GetHeight())
						fImg.SetSize(fw, fh)
						fImg.SetScale(44.0 / float(fw), 44.0 / float(fh))
					except:
						pass
				fImg.SetPosition(px + 2, py + 2)
				fImg.Show()

				cName = net.GetAccountCharacterSlotDataString(sIdx, net.ACCOUNT_CHARACTER_SLOT_NAME)
				cLv = net.GetAccountCharacterSlotDataInteger(sIdx, net.ACCOUNT_CHARACTER_SLOT_LEVEL)
				job = chr.RaceToJob(race)

				self.mSlotNames[sIdx].SetText(cName)
				self.mSlotNames[sIdx].Show()
				self.__SetTextPos(self.mSlotNames[sIdx], px + 60, cy + 18)

				self.mSlotLevels[sIdx].SetText("«·„” ÊÏ %d" % cLv)
				self.mSlotLevels[sIdx].Show()
				self.__SetTextPos(self.mSlotLevels[sIdx], px + 60, cy + 35)

				self.mSlotJobs[sIdx].SetText(self.JOB_NAME_AR.get(job, ""))
				self.mSlotJobs[sIdx].Show()
				self.__SetTextPos(self.mSlotJobs[sIdx], px + 60, cy + 51)

				# Trash Can Delete Button on right side of card
				delX = cx + cardW - 36
				delY = cy + 21
				grp.SetColor(0xFF28221A); grp.RenderBar(delX, delY, 26, 26)
				grp.SetColor(0xFF5A4E3C); grp.RenderBox(delX, delY, 26, 26)
				# Vector Trash Can Icon
				grp.SetColor(0xFFA69F94)
				grp.RenderBar(delX + 7, delY + 7, 12, 2)
				grp.RenderBar(delX + 11, delY + 5, 4, 2)
				grp.RenderBox(delX + 8, delY + 9, 10, 12)
				grp.RenderBar(delX + 11, delY + 12, 1, 6)
				grp.RenderBar(delX + 14, delY + 12, 1, 6)
			else:
				# Empty "+ Create" Card
				self.mSlotFaces[sIdx].Hide()
				self.mSlotNames[sIdx].Hide()
				self.mSlotLevels[sIdx].Hide()
				self.mSlotJobs[sIdx].Hide()

				grp.SetColor(0xCC161411 if not isSel else 0xD8262015)
				grp.RenderBar(cx, cy, cardW, cardH)
				grp.SetColor(0xFF2B251D if not isSel else 0xFFE5B85C)
				grp.RenderBox(cx, cy, cardW, cardH)

				px, py = cx + 12, cy + 10
				grp.SetColor(0xFF12100E); grp.RenderBar(px, py, 48, 48)
				grp.SetColor(0xFF3A3328); grp.RenderBox(px, py, 48, 48)
				grp.SetColor(0xFF8C8273)
				grp.RenderBar(px + 17, py + 23, 14, 2)
				grp.RenderBar(px + 23, py + 17, 2, 14)

				self.mSlotCreateTxts[sIdx].Show()
				self.__SetTextPos(self.mSlotCreateTxts[sIdx], px + 62, cy + 34)

		# 3. Right Panel: Selected Character Details (matching introselect-create-design.jpeg)
		selId = net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_ID)
		if selId == 0:
			self.mRightFace.Hide()
			for w in (self.CharacterName, self.mobileJobLabel, self.CharacterLevel, self.GuildName, self.PlayTime,
			          self.mSungmaTitleTxt, self.labelHTH, self.labelINT, self.labelSTR, self.labelDEX,
			          self.CharacterHTH, self.CharacterINT, self.CharacterSTR, self.CharacterDEX):
				w.Hide()
			return

		for w in (self.CharacterName, self.mobileJobLabel, self.CharacterLevel, self.GuildName, self.PlayTime,
		          self.mSungmaTitleTxt, self.labelHTH, self.labelINT, self.labelSTR, self.labelDEX,
		          self.CharacterHTH, self.CharacterINT, self.CharacterSTR, self.CharacterDEX):
			w.Show()

		rightW = 252
		rightH = sh - 126
		rightX = sw - rightW - 68
		rightY = 58
		grp.SetColor(0xD80E0D0B); grp.RenderBar(rightX, rightY, rightW, rightH)
		grp.SetColor(0xFF3A3328); grp.RenderBox(rightX, rightY, rightW, rightH)
		grp.SetColor(0xFF231F1A); grp.RenderBox(rightX + 2, rightY + 2, rightW - 4, rightH - 4)
		DrawCornerCrosshairs(rightX, rightY, rightW, rightH)

		# Top-Right Portrait (56x56)
		rfX, rfY = rightX + rightW - 70, rightY + 14
		grp.SetColor(0xFF0E0C0A); grp.RenderBar(rfX, rfY, 56, 56)
		grp.SetColor(0xFF5A4E3C); grp.RenderBox(rfX, rfY, 56, 56)
		selRace = net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_RACE)
		rFacePath = FACE_IMAGE_DICT.get(selRace, "icon/face/warrior_m.tga")
		if getattr(self.mRightFace, "_loadedPath", "") != rFacePath:
			self.mRightFace._loadedPath = rFacePath
			try:
				self.mRightFace.LoadImage(rFacePath)
				fw, fh = max(1, self.mRightFace.GetWidth()), max(1, self.mRightFace.GetHeight())
				self.mRightFace.SetSize(fw, fh)
				self.mRightFace.SetScale(52.0 / float(fw), 52.0 / float(fh))
			except:
				pass
		self.mRightFace.SetPosition(rfX + 2, rfY + 2)
		self.mRightFace.Show()

		self.__SetTextPos(self.CharacterName, rightX + 16, rightY + 22)
		self.__SetTextPos(self.mobileJobLabel, rightX + 16, rightY + 44)
		self.__SetTextPos(self.CharacterLevel, rightX + 16, rightY + 66)

		DrawDiamondDivider(rightX + 14, rightY + 90, rightW - 28)

		self.__SetTextPos(self.GuildName, rightX + 16, rightY + 112)
		self.__SetTextPos(self.PlayTime, rightX + 16, rightY + 136)

		DrawDiamondDivider(rightX + 14, rightY + 160, rightW - 28)

		# Sung Ma's Will Header Box
		smY = rightY + 174
		grp.SetColor(0xFF161411); grp.RenderBar(rightX + 12, smY, rightW - 24, 30)
		grp.SetColor(0xFF2B251D); grp.RenderBox(rightX + 12, smY, rightW - 24, 30)
		grp.SetColor(0xFF3A3328); grp.RenderBox(rightX + 18, smY + 7, 16, 16)
		self.__SetTextPos(self.mSungmaTitleTxt, rightX + 42, smY + 15)

		# 4 Stat Rows (HP, INT, STR, DEX) with Vector Icons
		statLabels = [self.labelHTH, self.labelINT, self.labelSTR, self.labelDEX]
		statValues = [self.CharacterHTH, self.CharacterINT, self.CharacterSTR, self.CharacterDEX]
		statStartY = rightY + 214
		for i in xrange(4):
			sy = statStartY + i * 32
			grp.SetColor(0xFF161411); grp.RenderBar(rightX + 12, sy, rightW - 24, 28)
			grp.SetColor(0xFF26211A); grp.RenderBox(rightX + 12, sy, rightW - 24, 28)
			DrawStatVectorIcon(i, rightX + 26, sy + 14)
			self.__SetTextPos(statLabels[i], rightX + 44, sy + 14)
			self.__SetTextPos(statValues[i], rightX + rightW - 28, sy + 14)

	def __LoadBoardDialog(self, fileName):
		self.dlgBoard = ui.ScriptWindow()
		pyScrLoader = ui.PythonScriptLoader()
		pyScrLoader.LoadScriptFile(self.dlgBoard, fileName)
		GetObject = self.dlgBoard.GetChild
		self.btnStart = GetObject("start_button")
		self.btnCreate = GetObject("create_button")
		self.btnDelete = GetObject("delete_button")
		self.btnExit = GetObject("exit_button")
		self.CharacterName = GetObject("character_name_value")
		self.CharacterLevel = GetObject("character_level_value")
		self.PlayTime = GetObject("character_play_time_value")
		self.CharacterHTH = GetObject("character_hth_value")
		self.CharacterINT = GetObject("character_int_value")
		self.CharacterSTR = GetObject("character_str_value")
		self.CharacterDEX = GetObject("character_dex_value")
		self.labelHTH = GetObject("character_hth")
		self.labelINT = GetObject("character_int")
		self.labelSTR = GetObject("character_str")
		self.labelDEX = GetObject("character_dex")
		self.sungmaImages = []
		self.GuildName = GetObject("GuildName")
		self.NameList = [GetObject("name_warrior"), GetObject("name_assassin"), GetObject("name_sura"), GetObject("name_shaman")]
		if app.ENABLE_WOLFMAN_CHARACTER:
			self.NameList.append(GetObject("name_wolfman"))
		self.GaugeList = [GetObject("gauge_hth"), GetObject("gauge_int"), GetObject("gauge_str"), GetObject("gauge_dex")]
		self.btnLeft = GetObject("left_button")
		self.btnRight = GetObject("right_button")
		self.empireName = GetObject("EmpireName")
		self.flagDict[net.EMPIRE_A] = GetObject("EmpireFlag_A")
		self.flagDict[net.EMPIRE_B] = GetObject("EmpireFlag_B")
		self.flagDict[net.EMPIRE_C] = GetObject("EmpireFlag_C")
		self.backGround = GetObject("BackGround")
		for name in self.NameList:
			name.SetAlpha(0.0)
		self.btnStart.SetEvent(ui.__mem_func__(self.StartGame))
		self.btnCreate.SetEvent(ui.__mem_func__(self.CreateCharacter))
		self.btnExit.SetEvent(ui.__mem_func__(self.ExitSelect))
		self.btnDelete.SetEvent(ui.__mem_func__(self.PopupDeleteQuestion if NOT_NEED_DELETE_CODE else self.InputPrivateCode))
		self.btnLeft.SetEvent(ui.__mem_func__(self.DecreaseSlotIndex))
		self.btnRight.SetEvent(ui.__mem_func__(self.IncreaseSlotIndex))
		self.chrRenderer = self.CharacterRenderer(self)
		self.chrRenderer.SetParent(self.backGround)
		self.chrRenderer.SetPosition(0, 0)
		self.chrRenderer.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
		self.chrRenderer.AddFlag("not_pick")
		self.chrRenderer.Show()
		if IS_MOBILE:
			self.__SetupMobileSelectUI()
		return 1

	def MakeCharacter(self, index, id, name, race, form, hair, acce=0):
		if 0 == id:
			return
		try:
			job = chr.RaceToJob(race)
			jobKeyDict = { 0: "WARRIOR", 1: "ASSASSIN", 2: "SURA", 3: "SHAMAN", 4: "WOLFMAN" }
			if job in jobKeyDict:
				LoadGameDataOnce(jobKeyDict[job])
		except:
			pass
		chr.CreateInstance(index)
		chr.SelectInstance(index)
		chr.SetVirtualID(index)
		chr.SetNameString(name)
		chr.SetRace(race)
		chr.SetArmor(form)
		chr.SetHair(hair)
		if app.ENABLE_ACCE_COSTUME_SYSTEM:
			chr.SetAcce(acce)
		chr.Refresh()
		chr.SetMotionMode(chr.MOTION_MODE_GENERAL)
		chr.SetLoopMotion(chr.MOTION_INTRO_WAIT)
		chr.SetPixelPosition(0, 0, 30)
		chr.SetRotation(0.0)
		chr.Show()

	def __PlayStartSkillOrIntroMotion(self, slotIdx):
		if not IS_MOBILE:
			chr.PushOnceMotion(chr.MOTION_INTRO_SELECTED, 0.1)
			return constInfo.SELECT_CHAR_NO_DELAY
		level = net.GetAccountCharacterSlotDataInteger(slotIdx, net.ACCOUNT_CHARACTER_SLOT_LEVEL)
		name = net.GetAccountCharacterSlotDataString(slotIdx, net.ACCOUNT_CHARACTER_SLOT_NAME)
		if level < 5:
			chr.PushOnceMotion(chr.MOTION_INTRO_SELECTED, 0.1)
			return constInfo.SELECT_CHAR_NO_DELAY
		cached = LoadAllCachedSkills().get(name)
		if cached:
			skillGroup, entries = cached
			if skillGroup == 0 or not entries:
				chr.PushOnceMotion(chr.MOTION_INTRO_SELECTED, 0.1)
				return constInfo.SELECT_CHAR_NO_DELAY
			parts = entries[app.GetRandom(0, len(entries) - 1)].split(":")
			sSlot = int(parts[0])
			sGrade = int(parts[1]) if len(parts) > 1 else 0
			chr.SetMotionMode(chr.MOTION_MODE_GENERAL)
			chr.SetLoopMotion(chr.MOTION_INTRO_WAIT)
			chr.PushOnceMotion(chr.MOTION_SKILL + min(3, max(0, sGrade)) * 25 + sSlot, 0.1)
			return max(1.8, constInfo.SELECT_CHAR_NO_DELAY)
		gradeOffset = 75 if level >= 75 else (50 if level >= 50 else (25 if level >= 30 else 0))
		chr.SetMotionMode(chr.MOTION_MODE_GENERAL)
		chr.SetLoopMotion(chr.MOTION_INTRO_WAIT)
		chr.PushOnceMotion(chr.MOTION_SKILL + gradeOffset + app.GetRandom(1, 6), 0.1)
		return max(1.8, constInfo.SELECT_CHAR_NO_DELAY)

	def StartGame(self):
		if self.sendedChangeNamePacket:
			return
		if self.changeNameFlag:
			self.OpenChangeNameDialog()
			return
		if -1 != self.startIndex:
			return
		if musicInfo.selectMusic != "":
			snd.FadeLimitOutMusic("BGM/" + musicInfo.selectMusic, systemSetting.GetMusicVolume() * 0.05)
		self.btnStart.SetUp(); self.btnCreate.SetUp(); self.btnDelete.SetUp(); self.btnExit.SetUp()
		self.btnLeft.SetUp(); self.btnRight.SetUp()
		self.btnStart.Disable(); self.btnCreate.Disable(); self.btnDelete.Disable(); self.btnExit.Disable()
		self.btnLeft.Disable(); self.btnRight.Disable()
		self.dlgQuestion.Hide()
		self.stream.SetCharacterSlot(self.slot)
		self.startIndex = self.slot
		self.startReservingTime = app.GetTime()
		self.startWaitDuration = constInfo.SELECT_CHAR_NO_DELAY
		for i in xrange(self.SLOT_COUNT):
			if not chr.HasInstance(i):
				continue
			chr.SelectInstance(i)
			if i == self.slot:
				self.startWaitDuration = self.__PlayStartSkillOrIntroMotion(i)
			else:
				chr.PushOnceMotion(chr.MOTION_INTRO_NOT_SELECTED, 0.1)

	def OpenChangeNameDialog(self):
		nameInputBoard = uiCommon.InputDialogWithDescription()
		nameInputBoard.SetTitle(localeInfo.SELECT_CHANGE_NAME_TITLE)
		nameInputBoard.SetAcceptEvent(ui.__mem_func__(self.AcceptInputName))
		nameInputBoard.SetCancelEvent(ui.__mem_func__(self.CancelInputName))
		nameInputBoard.SetMaxLength(chr.PLAYER_NAME_MAX_LEN)
		nameInputBoard.SetBoardWidth(200)
		nameInputBoard.SetDescription(localeInfo.SELECT_INPUT_CHANGING_NAME)
		nameInputBoard.Open()
		nameInputBoard.slot = self.slot
		self.nameInputBoard = nameInputBoard

	def OnChangeName(self, id, name):
		self.SelectSlot(id)
		self.sendedChangeNamePacket = False
		self.PopupMessage(localeInfo.SELECT_CHANGED_NAME)

	def AcceptInputName(self):
		changeName = self.nameInputBoard.GetText()
		if not changeName:
			return
		self.sendedChangeNamePacket = True
		net.SendChangeNamePacket(self.nameInputBoard.slot, changeName)
		return self.CancelInputName()

	def CancelInputName(self):
		self.nameInputBoard.Close()
		self.nameInputBoard = None
		return True

	def OnCreateFailure(self, type):
		self.sendedChangeNamePacket = False
		if 0 == type: self.PopupMessage(localeInfo.SELECT_CHANGE_FAILURE_STRANGE_NAME)
		elif 1 == type: self.PopupMessage(localeInfo.SELECT_CHANGE_FAILURE_ALREADY_EXIST_NAME)
		elif 100 == type: self.PopupMessage(localeInfo.SELECT_CHANGE_FAILURE_STRANGE_INDEX)

	def CreateCharacter(self):
		if 0 == self.GetCharacterSlotID(self.slot):
			self.stream.SetCharacterSlot(self.slot)
			if self.__AreAllSlotEmpty():
				self.stream.SetReselectEmpirePhase()
			else:
				self.stream.SetCreateCharacterPhase()

	def __AreAllSlotEmpty(self):
		for iSlot in xrange(self.SLOT_COUNT):
			if 0 != net.GetAccountCharacterSlotDataInteger(iSlot, net.ACCOUNT_CHARACTER_SLOT_ID):
				return 0
		return 1

	def PopupDeleteQuestion(self):
		if 0 != self.GetCharacterSlotID(self.slot):
			self.dlgQuestion.Show()
			self.dlgQuestion.SetTop()

	def RequestDeleteCharacter(self):
		self.dlgQuestion.Hide()
		if 0 == self.GetCharacterSlotID(self.slot):
			self.PopupMessage(localeInfo.SELECT_EMPTY_SLOT)
			return
		net.SendDestroyCharacterPacket(self.slot, "1234567")
		self.PopupMessage(localeInfo.SELECT_DELEING)

	def __OnConfirmMobileDeletePin(self, privateCode):
		if not privateCode:
			return
		if 0 == self.GetCharacterSlotID(self.slot):
			self.PopupMessage(localeInfo.SELECT_EMPTY_SLOT)
			return
		if len(privateCode) < 7:
			self.PopupMessage("ﬂÊœ Õ–› «·‘Œ’Ì… ÌÃ» √‰ Ì ﬂÊ‰ „‰ 7 √—ﬁ«„.")
			return
		net.SendDestroyCharacterPacket(self.slot, str(privateCode))
		self.PopupMessage(localeInfo.SELECT_DELEING)

	def InputPrivateCode(self):
		if IS_MOBILE and getattr(self, "mobileDeletePinModal", None):
			if 0 == self.GetCharacterSlotID(self.slot):
				self.PopupMessage(localeInfo.SELECT_EMPTY_SLOT)
				return
			cName = net.GetAccountCharacterSlotDataString(self.slot, net.ACCOUNT_CHARACTER_SLOT_NAME)
			self.mobileDeletePinModal.OpenForDelete(cName, self.__OnConfirmMobileDeletePin)
			return

		privateInputBoard = uiCommon.InputDialogWithDescription()
		privateInputBoard.SetTitle(localeInfo.INPUT_PRIVATE_CODE_DIALOG_TITLE)
		privateInputBoard.SetAcceptEvent(ui.__mem_func__(self.AcceptInputPrivateCode))
		privateInputBoard.SetCancelEvent(ui.__mem_func__(self.CancelInputPrivateCode))
		if not ENABLE_ENGNUM_DELETE_CODE:
			privateInputBoard.SetNumberMode()
		privateInputBoard.SetSecretMode()
		privateInputBoard.SetMaxLength(7)
		privateInputBoard.SetBoardWidth(250)
		privateInputBoard.SetDescription(localeInfo.INPUT_PRIVATE_CODE_DIALOG_DESCRIPTION)
		privateInputBoard.Open()
		self.privateInputBoard = privateInputBoard

	def AcceptInputPrivateCode(self):
		privateCode = self.privateInputBoard.GetText()
		if not privateCode:
			return
		if 0 == self.GetCharacterSlotID(self.slot):
			self.PopupMessage(localeInfo.SELECT_EMPTY_SLOT)
			return
		net.SendDestroyCharacterPacket(self.slot, privateCode)
		self.PopupMessage(localeInfo.SELECT_DELEING)
		self.CancelInputPrivateCode()
		return True

	def CancelInputPrivateCode(self):
		self.privateInputBoard = None
		return True

	def OnDeleteSuccess(self, slot):
		self.PopupMessage(localeInfo.SELECT_DELETED)
		self.DeleteCharacter(slot)

	def OnDeleteFailure(self):
		self.PopupMessage(localeInfo.SELECT_CAN_NOT_DELETE)

	def DeleteCharacter(self, index):
		chr.DeleteInstance(index)
		self.SelectSlot(self.slot)

	def ExitSelect(self):
		self.dlgQuestion.Hide()
		self.stream.SetLoginPhase()
		self.Hide()

	def GetSlotIndex(self):
		return self.slot

	def DecreaseSlotIndex(self):
		self.SelectSlot((self.GetSlotIndex() - 1 + self.SLOT_COUNT) % self.SLOT_COUNT)

	def IncreaseSlotIndex(self):
		self.SelectSlot((self.GetSlotIndex() + 1) % self.SLOT_COUNT)

	def SelectSlot(self, index):
		if index < 0 or index >= self.SLOT_COUNT:
			return
		self.slot = index
		chr.SelectInstance(self.slot)
		for i in xrange(self.CHARACTER_TYPE_COUNT):
			self.destNameAlpha[i] = 0.0
		for i in xrange(self.SLOT_COUNT):
			self.destRotation[(i + self.slot) % self.SLOT_COUNT] = self.SLOT_ROTATION[i]
		self.destGauge = [0.0, 0.0, 0.0, 0.0]

		id = net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_ID)
		if 0 != id:
			self.btnStart.Show()
			if not IS_MOBILE:
				self.btnDelete.Show()
			self.btnCreate.Hide()
			playTime = net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_PLAYTIME)
			level = net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_LEVEL)
			race = net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_RACE)
			name = net.GetAccountCharacterSlotDataString(self.slot, net.ACCOUNT_CHARACTER_SLOT_NAME)
			guildName = net.GetAccountCharacterSlotDataString(self.slot, net.ACCOUNT_CHARACTER_SLOT_GUILD_NAME)
			self.changeNameFlag = net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_CHANGE_NAME_FLAG)
			job = chr.RaceToJob(race)
			if 0 <= job < self.CHARACTER_TYPE_COUNT:
				self.destNameAlpha[job] = 1.0
			if IS_MOBILE and self.mobileJobLabel:
				self.mobileJobLabel.SetText(self.JOB_NAME_AR.get(job, ""))
			self.CharacterName.SetText(name)
			try: conquerorLevel = net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_CONQUEROR_LEVEL)
			except: conquerorLevel = 0
			if conquerorLevel > 0:
				self.CharacterLevel.SetText(("«·„” ÊÏ: »ÿ· %s" if IS_MOBILE else "»ÿ· %s") % str(conquerorLevel))
				self.CharacterLevel.SetPackedFontColor(0xFF00CCFF)
				valueHTH = net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_SUNGMA_HP)
				valueINT = net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_SUNGMA_INMUNE)
				valueSTR = net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_SUNGMA_ST)
				valueDEX = net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_SUNGMA_MOVE)
			else:
				self.CharacterLevel.SetText(("«·„” ÊÏ %s" % str(level)) if IS_MOBILE else str(level))
				self.CharacterLevel.SetPackedFontColor(0xFFE6DFD3 if IS_MOBILE else 0xFFC8C8C8)
				valueHTH = net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_HTH)
				valueINT = net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_INT)
				valueSTR = net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_STR)
				valueDEX = net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_DEX)

			if IS_MOBILE:
				self.labelHTH.SetText("ÕÌÊÌ…")
				self.labelINT.SetText("–ﬂ«¡")
				self.labelSTR.SetText("ﬁÊ…")
				self.labelDEX.SetText("„‰«Ê—…")
				days = int(playTime) / 1440
				hrs = (int(playTime) % 1440) / 60
				mins = int(playTime) % 60
				self.PlayTime.SetText("Êﬁ  «··⁄»: %dÌ %d” %dœ" % (days, hrs, mins))
			else:
				self.PlayTime.SetText(str(playTime))

			self.CharacterHTH.SetText(str(valueHTH))
			self.CharacterINT.SetText(str(valueINT))
			self.CharacterSTR.SetText(str(valueSTR))
			self.CharacterDEX.SetText(str(valueDEX))
			self.GuildName.SetText(guildName if guildName else localeInfo.SELECT_NOT_JOIN_GUILD)
			statesSummary = float(valueHTH + valueINT + valueSTR + valueDEX)
			if statesSummary > 0.0:
				self.destGauge = [float(valueHTH)/statesSummary, float(valueINT)/statesSummary, float(valueSTR)/statesSummary, float(valueDEX)/statesSummary]
		else:
			self.InitCharacterBoard()

	def InitCharacterBoard(self):
		self.btnStart.Hide(); self.btnDelete.Hide(); self.btnCreate.Show()
		if IS_MOBILE and self.mobileJobLabel:
			self.mobileJobLabel.SetText("")
		self.CharacterName.SetText("")
		self.CharacterLevel.SetText("")
		self.PlayTime.SetText("")
		self.CharacterHTH.SetText("0" if IS_MOBILE else "")
		self.CharacterINT.SetText("0" if IS_MOBILE else "")
		self.CharacterSTR.SetText("0" if IS_MOBILE else "")
		self.CharacterDEX.SetText("0" if IS_MOBILE else "")
		self.GuildName.SetText(localeInfo.SELECT_NOT_JOIN_GUILD)

	def OnIMEReturn(self):
		if 0 == net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_ID):
			self.CreateCharacter()
		else:
			self.StartGame()
		return True

	def OnPressEscapeKey(self):
		self.ExitSelect()
		return True

	def OnKeyDown(self, key):
		for i in xrange(self.SLOT_COUNT):
			if 2 + i == key: self.SelectSlot(i)
		if 203 == key: self.DecreaseSlotIndex()
		if 205 == key: self.IncreaseSlotIndex()
		return True

	def __OnResizeScreen(self):
		self.lastScreenWidth, self.lastScreenHeight = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
		if not self.isLoad or self.startIndex != -1:
			return
		if self.dlgBoard:
			self.dlgBoard.Hide(); self.dlgBoard.ClearDictionary(); self.dlgBoard = None
		if not self.__LoadBoardDialog(uiScriptLocale.LOCALE_UISCRIPT_PATH + "selectcharacterwindow.py"):
			return
		self.InitCharacterBoard()
		self.btnStart.Enable(); self.btnCreate.Enable(); self.btnDelete.Enable(); self.btnExit.Enable()
		self.btnLeft.Enable(); self.btnRight.Enable()
		self.dlgBoard.Show()
		if self.slot >= 0: self.SelectSlot(self.slot)
		self.HideAllFlag()
		self.SetEmpire(net.GetEmpireID())

	def OnUpdate(self):
		if getattr(self, "lastScreenWidth", 0) != wndMgr.GetScreenWidth() or getattr(self, "lastScreenHeight", 0) != wndMgr.GetScreenHeight():
			self.__OnResizeScreen()
		for i in xrange(4):
			self.curGauge[i] += (self.destGauge[i] - self.curGauge[i]) / 10.0
			if abs(self.curGauge[i] - self.destGauge[i]) < 0.005:
				self.curGauge[i] = self.destGauge[i]
			self.GaugeList[i].SetPercentage(self.curGauge[i], 1.0)
		for i in xrange(self.CHARACTER_TYPE_COUNT):
			self.curNameAlpha[i] += (self.destNameAlpha[i] - self.curNameAlpha[i]) / 10.0
			self.NameList[i].SetAlpha(self.curNameAlpha[i])

		for i in xrange(self.SLOT_COUNT):
			if not chr.HasInstance(i):
				continue
			chr.SelectInstance(i)
			if IS_MOBILE:
				chr.SetPixelPosition(0, 0, 30)
				chr.SetRotation(0.0)
			else:
				distance = 50.0
				rotRadian = self.curRotation[i] * (math.pi * 2) / 360.0
				x = distance * math.sin(rotRadian) + distance * math.cos(rotRadian)
				y = distance * math.cos(rotRadian) - distance * math.sin(rotRadian)
				chr.SetPixelPosition(int(x), int(y), 30)
				dir = app.GetRotatingDirection(self.destRotation[i], self.curRotation[i])
				rot = app.GetDegreeDifference(self.destRotation[i], self.curRotation[i])
				if app.DEGREE_DIRECTION_RIGHT == dir: self.curRotation[i] += rot / 10.0
				elif app.DEGREE_DIRECTION_LEFT == dir: self.curRotation[i] -= rot / 10.0
				self.curRotation[i] = (self.curRotation[i] + 360.0) % 360.0

		if IS_MOBILE and getattr(constInfo, "MOBILE_INTRO_MAP_READY", False):
			env = constInfo.MOBILE_INTRO_ENV
			app.SetCamera(env['dis'], env['pit'], env['rot'], env['height'])
			app.UpdateGame()
			# Re-pin character position after app.UpdateGame() so root-motion skills don't displace the actor away from (0, 0, 30)
			for i in xrange(self.SLOT_COUNT):
				if chr.HasInstance(i):
					chr.SelectInstance(i)
					chr.SetPixelPosition(0, 0, 30)
					chr.SetRotation(0.0)
		else:
			chr.Update()

		if -1 != self.startIndex:
			if app.GetTime() - self.startReservingTime > self.startWaitDuration:
				if not self.openLoadingFlag:
					chrSlot = self.stream.GetCharacterSlot()
					DestroyMobileIntroMap()
					net.DirectEnter(chrSlot)
					self.openLoadingFlag = True
					player.SetPlayTime(net.GetAccountCharacterSlotDataInteger(self.slot, net.ACCOUNT_CHARACTER_SLOT_PLAYTIME))
					import chat
					chat.Clear()

	def EmptyFunc(self): pass
	def PopupMessage(self, msg, func=0):
		if not func: func = self.EmptyFunc
		self.stream.popupWindow.Close()
		self.stream.popupWindow.Open(msg, func, localeInfo.UI_OK)
	def OnPressExitKey(self):
		self.ExitSelect()
		return True
	def ExitGame(self):
		app.Exit()