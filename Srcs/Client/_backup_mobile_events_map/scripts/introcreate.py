import chr, grp, app, net, snd, wndMgr, event, systemSetting, localeInfo, background, constInfo
import ui, networkModule, math, musicInfo, playerSettingModule, uiScriptLocale, uiToolTip
from introSelect import (
	MobileCardPanel, MobileFlatButton, MobileStatGaugeBar,
	EnsureMobileIntroMapLoaded, LoadGameDataOnce, FACE_IMAGE_DICT, DrawCornerCrosshairs,
	DrawDiamondDivider, DrawStatVectorIcon, MobileSelectLayout, _PaintText
)

MAN, WOMAN = 0, 1
GENDER_LIST = (MAN, WOMAN)
SHAPE0, SHAPE1 = 0, 1
PAGE_COUNT = 2
IS_MOBILE = bool(getattr(app, "ENABLE_OPENGL", 0))
try:
	import mobileInput
except:
	mobileInput = None

uiMobileIntro = None
if IS_MOBILE:
	# Mobile only: the look of the character screens and the character's place on the map
	# (uimobileintro.py); what is drawn with grp below takes the colours of the chosen colour
	# preset (uimobiletheme.py). The PC window is not touched by any of this.
	import uiMobileTheme
	import uiMobileIntro
	grp = uiMobileTheme.GRP

def MobileCreateLayout(sw, sh, classCount):
	# where everything of the mobile creation screen is (drawing and touches use the same numbers);
	# the panels and the two bottom buttons are where the selection screen has them
	base = MobileSelectLayout(sw, sh, max(1, classCount))
	(leftX, top, panelW, panelH) = base["left"]
	(rightX, top, panelW, panelH) = base["right"]
	gap = 8
	shapeY = top + panelH - 46
	genderY = shapeY - 42
	listH = genderY - 24 - (top + 12)
	cardH = max(46, min(70, (listH - gap * (classCount - 1)) / max(1, classCount)))
	tall = panelH >= 520
	nameW = 224
	nameH = 36
	nameY = top + 110
	statStep = 34 if tall else 28
	statY = nameY + nameH + 24
	pathY = statY + 4 * statStep + 36
	skillH = 36 if tall else 27
	skillStep = skillH + 6
	return {
		"left" : (leftX, top, panelW, panelH),
		"right" : (rightX, top, panelW, panelH),
		"cardH" : cardH,
		"cardStep" : cardH + gap,
		"genderY" : genderY,
		"shapeY" : shapeY,
		"nameBox" : (rightX + panelW - 14 - nameW, nameY, nameW, nameH),
		"statY" : statY,
		"statStep" : statStep,
		"pathY" : pathY,
		"skillY" : pathY + 40,
		"skillH" : skillH,
		"skillStep" : skillStep,
		"primary" : base["primary"],
		"exit" : base["exit"],
	}

USE_WOLFMAN_CHARACTER = app.ENABLE_WOLFMAN_CHARACTER and not app.DISABLE_WOLFMAN_ON_CREATE
SLOT_COUNT = (5, 4) if USE_WOLFMAN_CHARACTER else (4, 4)
BASE_CHR_ID = 3

def GetRealIDnSlot(page, slot):
	realIdx = 0
	for i in xrange(len(SLOT_COUNT)):
		if i >= page: break
		realIdx += SLOT_COUNT[i]
	return realIdx + slot

class MobileSkillButton(MobileFlatButton):
	def __init__(self, parent, x, y, w, h, text, event=None):
		MobileFlatButton.__init__(self, parent, x, y, w, h, text, event, "SECONDARY")
		self.iconImg = None
	def SetIcon(self, iconPath):
		if not iconPath:
			if self.iconImg: self.iconImg.Hide()
			return
		try:
			if not self.iconImg:
				self.iconImg = ui.ImageBox()
				self.iconImg.SetParent(self)
				self.iconImg.AddFlag("not_pick")
			self.iconImg.SetPosition(4, max(2, (self.GetHeight() - 32) / 2))
			self.iconImg.LoadImage(iconPath)
			self.iconImg.Show()
			self.textLine.SetPosition((self.GetWidth() + 24) / 2, self.GetHeight() / 2 - 1)
		except:
			if self.iconImg: self.iconImg.Hide()

class MobileTouchInputBox(ui.Window):
	def __init__(self, parent, x, y, w, h, onTapCallback):
		ui.Window.__init__(self)
		self.SetParent(parent); self.AddFlag("ltr"); self.SetPosition(x, y); self.SetSize(w, h)
		self.onTapCallback, self.isFocused = onTapCallback, False
		self.Show()
	def __del__(self): ui.Window.__del__(self)
	def SetFocusedState(self, f): self.isFocused = bool(f)
	def OnMouseLeftButtonDown(self):
		if self.onTapCallback: self.onTapCallback()
		return True
	def OnRender(self):
		x, y = self.GetGlobalPosition(); w, h = self.GetWidth(), self.GetHeight()
		if uiMobileIntro:
			uiMobileIntro.InputBox(x, y, w, h, self.isFocused)
			return
		grp.SetColor(0xFF14110E if not self.isFocused else 0xFF1C1712); grp.RenderBar(x, y, w, h)
		grp.SetColor(0xFFE5B85C if self.isFocused else 0xFF4A4133); grp.RenderBox(x, y, w, h)

class CreateCharacterWindow(ui.Window):
	SLOT_ROTATION = [[135.0, 207.0, 279.0, 351.0, 63.0], [135.0, 225.0, 315.0, 45.0]] if USE_WOLFMAN_CHARACTER else [[135.0, 225.0, 315.0, 45.0], [135.0, 225.0, 315.0, 45.0]]
	CREATE_STAT_POINT = 0
	STAT_CON, STAT_INT, STAT_STR, STAT_DEX = 0, 1, 2, 3
	STAT_DESCRIPTION = { STAT_CON : localeInfo.STAT_TOOLTIP_CON, STAT_INT : localeInfo.STAT_TOOLTIP_INT, STAT_STR : localeInfo.STAT_TOOLTIP_STR, STAT_DEX : localeInfo.STAT_TOOLTIP_DEX }

	START_STAT = (
		[ 4, 3, 6, 3 ], [ 3, 3, 4, 6 ], [ 3, 5, 5, 3 ], [ 4, 6, 3, 3 ],
		[ 4, 3, 6, 3 ], [ 3, 3, 4, 6 ], [ 3, 5, 5, 3 ], [ 4, 6, 3, 3 ],
	)
	if USE_WOLFMAN_CHARACTER:
		tmpStartStat = list(START_STAT)
		tmpStartStat.insert(GetRealIDnSlot(MAN, 4), [ 6, 2, 2, 6 ])
		START_STAT = tuple(tmpStartStat)

	DESCRIPTION_FILE_NAME = (uiScriptLocale.JOBDESC_WARRIOR_PATH, uiScriptLocale.JOBDESC_ASSASSIN_PATH, uiScriptLocale.JOBDESC_SURA_PATH, uiScriptLocale.JOBDESC_SHAMAN_PATH) + ((uiScriptLocale.JOBDESC_WOLFMAN_PATH,) if USE_WOLFMAN_CHARACTER else ())
	JOB_TITLE_AR = { 0 : "«·„Õ«—»", 1 : "«·‰Ì‰Ã«", 2 : "«·”Ê—«", 3 : "«·‘«„«‰", 4 : "«··Ìﬂ«‰—" }
	JOB_ROLE_AR = {
		0 : "ﬁ «· ﬁ—Ì» / œ›«⁄ ÊÂÃÊ„",
		1 : "Œ›… / «€ Ì«· ÊﬁÊ”",
		2 : "”Ì› ”Õ—Ì / ”Õ— √”Êœ",
		3 : "œ⁄„ «· ‰Ì‰ / ‘›«¡ Ê»—ﬁ",
		4 : "„Œ«·» €—Ì“Ì… / ÂÃÊ„ ‘—”",
	}

	CLASS_SKILL_SHOWCASE = {
		0 : { "paths" : ["ﬁ «· Ã”œÌ", "ﬁ «· –Â‰Ì"], "weapons" : [149, 3139], "skills" : [
			[(1, "ﬁÿ⁄ À·«ÀÌ", "d:/ymir work/ui/skill/warrior/samyeon_03.sub"), (2, "œÊ«„… «·”Ì›", "d:/ymir work/ui/skill/warrior/palbang_03.sub"), (3, "‰‘Ê… «·Õ—»", "d:/ymir work/ui/skill/warrior/jeongwi_03.sub"), (4, "Â«·… «·”Ì›", "d:/ymir work/ui/skill/warrior/geomgyeong_03.sub"), (5, "ÿ‰Ì‰", "d:/ymir work/ui/skill/warrior/tanhwan_03.sub"), (6, "≈—«œ… «·ÕÌ«…", "d:/ymir work/ui/skill/warrior/gihyeol_03.sub")],
			[(16, "«Œ —«ﬁ", "d:/ymir work/ui/skill/warrior/gigongcham_03.sub"), (17, "÷—»… „»—Õ…", "d:/ymir work/ui/skill/warrior/gyeoksan_03.sub"), (18, "„Â—Ê·", "d:/ymir work/ui/skill/warrior/daejin_03.sub"), (19, "Ã”„ ﬁÊÌ", "d:/ymir work/ui/skill/warrior/cheongeun_03.sub"), (20, "÷—»… «·”Ì›", "d:/ymir work/ui/skill/warrior/geompung_03.sub"), (21, "œ«∆—… «·”Ì›", "d:/ymir work/ui/skill/warrior/noegeom_03.sub")]
		]},
		1 : { "paths" : ["ﬁ «· «·Œ‰Ã—", "ﬁ «· «·ﬁÊ”"], "weapons" : [1109, 2149], "skills" : [
			[(1, "ﬂ„Ì‰", "d:/ymir work/ui/skill/assassin/amseup_03.sub"), (2, "ÂÃÊ„ »—ﬁÌ", "d:/ymir work/ui/skill/assassin/gungsin_03.sub"), (3, "œÊ«„… Œ‰Ã—", "d:/ymir work/ui/skill/assassin/charyun_03.sub"), (4, " „ÊÌÂ", "d:/ymir work/ui/skill/assassin/eunhyeong_03.sub"), (5, "€Ì„… ”«„…", "d:/ymir work/ui/skill/assassin/sangong_03.sub"), (6, "”„ Œ›Ì", "d:/ymir work/ui/skill/assassin/seomjeon_03.sub")],
			[(16, "—„Ì… „ﬂ——…", "d:/ymir work/ui/skill/assassin/yeonsa_03.sub"), (17, "Ê«»· «·”Â«„", "d:/ymir work/ui/skill/assassin/gwangyeok_03.sub"), (18, "”Â„ ‰«—Ì", "d:/ymir work/ui/skill/assassin/hwajo_03.sub"), (19, "Œ›… «·Õ—ﬂ…", "d:/ymir work/ui/skill/assassin/gyeonggong_03.sub"), (20, "”Â„ ”«„", "d:/ymir work/ui/skill/assassin/dokgungi_03.sub"), (21, "÷—»… „ ›Ã—…", "d:/ymir work/ui/skill/assassin/??_03.sub")]
		]},
		2 : { "paths" : ["”·«Õ ”Õ—Ì", "”Õ— √”Êœ"], "weapons" : [149, 159], "skills" : [
			[(1, "÷—»… ≈’»⁄", "d:/ymir work/ui/skill/sura/swaeryeong_03.sub"), (2, "≈⁄’«— «· ‰Ì‰", "d:/ymir work/ui/skill/sura/yonggwang_03.sub"), (3, "‘›—… „”ÕÊ—…", "d:/ymir work/ui/skill/sura/gwigeom_03.sub"), (4, "ŒÊ›", "d:/ymir work/ui/skill/sura/gongpo_03.sub"), (5, "œ—⁄ „”ÕÊ—", "d:/ymir work/ui/skill/sura/jumagap_03.sub"), (6, "≈»ÿ«· «·”Õ—", "d:/ymir work/ui/skill/sura/pabeop_03.sub")],
			[(16, "÷—»… „Ÿ·„…", "d:/ymir work/ui/skill/sura/amseok_03.sub"), (17, "÷—»… ·Â»", "d:/ymir work/ui/skill/sura/hwayeom_03.sub"), (18, "‘»Õ «·‰«—", "d:/ymir work/ui/skill/sura/muyeong_03.sub"), (19, "Õ„«Ì… Ÿ·«„Ì…", "d:/ymir work/ui/skill/sura/heuksin_03.sub"), (20, "÷—»… ‘»Õ", "d:/ymir work/ui/skill/sura/tusok_03.sub"), (21, "ÕÃ— Ÿ·«„Ì", "d:/ymir work/ui/skill/sura/mahwan_03.sub")]
		]},
		3 : { "paths" : ["ﬁÊ… «· ‰Ì‰", "«·‘›«¡"], "weapons" : [7149, 5109], "skills" : [
			[(1, "ÿ·”„ ÿ«∆—", "d:/ymir work/ui/skill/shaman/bipabu_03.sub"), (2, "—„«Ì… «· ‰Ì‰", "d:/ymir work/ui/skill/shaman/yongpa_03.sub"), (3, "“∆Ì— «· ‰Ì‰", "d:/ymir work/ui/skill/shaman/paeryong_03.sub"), (4, "»—ﬂ…", "d:/ymir work/ui/skill/shaman/hosin_03.sub"), (5, "⁄ﬂ”", "d:/ymir work/ui/skill/shaman/boho_03.sub"), (6, "„”«⁄œ… «· ‰Ì‰", "d:/ymir work/ui/skill/shaman/gicheon_03.sub")],
			[(16, "—„Ì… «·»—ﬁ", "d:/ymir work/ui/skill/shaman/noejeon_03.sub"), (17, "«” œ⁄«¡ «·»—ﬁ", "d:/ymir work/ui/skill/shaman/byeorak_03.sub"), (18, "„Œ·» «·»—ﬁ", "d:/ymir work/ui/skill/shaman/pokroe_03.sub"), (19, "‘›«¡", "d:/ymir work/ui/skill/shaman/jeungryeok_03.sub"), (20, "Œ›…", "d:/ymir work/ui/skill/shaman/kwaesok_03.sub"), (21, "ÂÃÊ„+", "d:/ymir work/ui/skill/shaman/jeungpok_03.sub")]
		]},
		4 : { "paths" : ["€—Ì“… «··Ìﬂ«‰—"], "weapons" : [6009], "skills" : [
			[(1, " „“Ìﬁ", "d:/ymir work/ui/skill/wolfman/chayol_03.sub"), (2, "‰›” «·–∆»", "d:/ymir work/ui/skill/wolfman/salpoong_03.sub"), (3, "ﬁ›“… «·–∆»", "d:/ymir work/ui/skill/wolfman/gungsin_03.sub"), (4, "„Œ·» «·–∆»", "d:/ymir work/ui/skill/wolfman/palbang_03.sub"), (5, "—ÊÕ «·–∆» «·ﬁ—„“Ì…", "d:/ymir work/ui/skill/wolfman/jeoksal_03.sub"), (6, "—ÊÕ «·–∆» «·‰Ì·Ì…", "d:/ymir work/ui/skill/wolfman/cheongsal_03.sub")]
		]},
	}

	class DescriptionBox(ui.Window):
		def __init__(self): ui.Window.__init__(self); self.descIndex = 0
		def __del__(self): ui.Window.__del__(self)
		def SetIndex(self, index): self.descIndex = index
		def OnRender(self):
			if not IS_MOBILE: event.RenderEventSet(self.descIndex)

	class CharacterRenderer(ui.Window):
		def __init__(self, owner=None):
			ui.Window.__init__(self)
			self.owner = owner
		def __del__(self):
			ui.Window.__del__(self)
		def OnRender(self):
			if IS_MOBILE and getattr(constInfo, "MOBILE_INTRO_MAP_READY", False) and self.owner and getattr(self.owner, "mobileStage", None):
				# The shown character stands on the map (OnUpdate puts it there and aims the
				# camera): the game draws it with the world.
				app.RenderGame()
				grp.PopState()
				grp.SetInterfaceRenderState()
				return
			if IS_MOBILE and getattr(constInfo, "MOBILE_INTRO_MAP_READY", False):
				if self.owner:
					for cid in self.owner.instanceIDs:
						if chr.HasInstance(cid): chr.SelectInstance(cid); chr.Hide()
				env = constInfo.MOBILE_INTRO_ENV
				app.SetCamera(env['dis'], env['pit'], env['rot'], env['height'])
				app.RenderGame()
				grp.PopState()
				grp.SetInterfaceRenderState()
				if self.owner and self.owner.slot >= 0:
					activeCid = self.owner._CreateCharacterWindow__GetSlotChrID(self.owner.gender, self.owner.slot)
					if chr.HasInstance(activeCid):
						chr.SelectInstance(activeCid); chr.Show()

			grp.ClearDepthBuffer()
			grp.SetGameRenderState()
			grp.PushState()
			grp.SetOmniLight()

			screenWidth = float(max(1, wndMgr.GetScreenWidth()))
			screenHeight = float(max(1, wndMgr.GetScreenHeight()))
			if IS_MOBILE:
				grp.SetViewport(0.0, 0.0, 1.0, 1.0)
				grp.SetPositionCamera(0.0, 0.0, 95.0, 1500.0, 8.0, 180.0)
				# Use zNear = 100.0 (instead of 1000.0) so forward-lunging skills never cross the near clip plane
				grp.SetPerspective(10.0, screenWidth / screenHeight, 100.0, 5000.0)
				if self.owner and self.owner.slot >= 0:
					activeCid = self.owner._CreateCharacterWindow__GetSlotChrID(self.owner.gender, self.owner.slot)
					if chr.HasInstance(activeCid):
						chr.SelectInstance(activeCid)
						chr.SetPixelPosition(0, 0, 30)
						chr.SetRotation(0.0)
			else:
				newScreenWidth, newScreenHeight = float(screenWidth - 270.0), screenHeight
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
		net.SetPhaseWindow(net.PHASE_WINDOW_CREATE, self)
		self.stream = stream
		self.activeSkillPath = 0
		self.activePedestalPos = (0.0, 50.0)
		self.mobileHudOverlay = None
		self.mobileLeftCard = self.mobileRightCard = self.mobileJobTitle = self.mobileNameBox = None
		self.mobilePathBtns = []
		self.mobileSkillBtns = []
		self.mobileWidgets = []
		self.slotRaceDict = {}
		self.mobileStage = None			# mobile: the character's place on the map (uimobileintro.py)
		self.mSkillTitleTxt = None

	def __del__(self):
		net.SetPhaseWindow(net.PHASE_WINDOW_CREATE, 0)
		ui.Window.__del__(self)

	def __MobileShowKeyboard(self, show):
		if IS_MOBILE and mobileInput:
			try: mobileInput.ShowKeyboard(1 if show else 0)
			except: pass

	def __MobileFocusName(self):
		if self.editCharacterName:
			self.editCharacterName.SetFocus()
			if self.mobileNameBox: self.mobileNameBox.SetFocusedState(True)
			self.__MobileShowKeyboard(True)

	def __ResetCharacterEquipment(self, page, slot):
		if page < 0 or slot < 0: return
		chr_id = self.__GetSlotChrID(page, slot)
		if not chr.HasInstance(chr_id): return
		race = self.slotRaceDict.get((page, slot), None)
		shape = self.shapeList[page][slot]
		chr.SelectInstance(chr_id)
		if race is not None: chr.SetRace(race)
		chr.SetArmor(shape)
		chr.SetHair(0)
		chr.SetWeapon(0)
		chr.Refresh()
		chr.SetMotionMode(chr.MOTION_MODE_GENERAL)
		chr.SetLoopMotion(chr.MOTION_INTRO_WAIT)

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

	def __SetupMobileCreateUI(self):
		from _weakref import proxy
		ownerProxy = proxy(self)
		self.mobileWidgets = []
		scrW, scrH = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
		self.SetSize(scrW, scrH)
		self.dlgBoard.SetSize(scrW, scrH)
		for k, v in self.dlgBoard.ElementDictionary.items():
			if k == "character_name_value": continue
			try: v.Hide()
			except: pass
		for ch in getattr(self.dlgBoard, "Children", []):
			if ch is self.editCharacterName: continue
			try: ch.Hide()
			except: pass

		self.chrRenderer.SetParent(self.dlgBoard)
		self.chrRenderer.SetPosition(0, 0)
		self.chrRenderer.SetSize(scrW, scrH)
		self.chrRenderer.Show()

		class _CreateHudCanvas(ui.Window):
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
					return ownerProxy._OnTapMobileCreateCanvas()
				return True
			def OnRender(self):
				if ownerProxy:
					ownerProxy._RenderMobileCreateCanvas()

		ov = _CreateHudCanvas()
		self.mobileHudOverlay = ov
		self.mobileWidgets.append(ov)
		boardParent = self.dlgBoard

		def MakeTxt(text, color, center=False):
			t = ui.TextLine()
			t.SetParent(boardParent)
			t.AddFlag("ltr")
			t.AddFlag("not_pick")
			_PaintText(t, color)
			t.SetOutline()
			t.SetHorizontalAlignCenter()
			t.SetVerticalAlignCenter()
			t._isLeftAligned = not bool(center)
			t.SetText(text)
			t.Show()
			self.mobileWidgets.append(t)
			return t

		self.mTopTitleTxt = MakeTxt("≈‰‘«¡ ‘Œ’Ì… ÃœÌœ…", 0xFFF2ECE1, False)

		maxClasses = 5 if USE_WOLFMAN_CHARACTER else 4
		self.mClassFaces = []
		self.mClassNames = []
		self.mClassRoles = []
		for cIdx in xrange(maxClasses):
			fImg = ui.ExpandedImageBox()
			fImg.SetParent(boardParent)
			fImg.AddFlag("ltr")
			fImg.AddFlag("not_pick")
			fImg.Hide()
			self.mClassFaces.append(fImg)
			self.mobileWidgets.append(fImg)
			self.mClassNames.append(MakeTxt(self.JOB_TITLE_AR.get(cIdx, ""), 0xFFFFFFFF, False))
			self.mClassRoles.append(MakeTxt(self.JOB_ROLE_AR.get(cIdx, ""), 0xFF9E9689, False))

		L = MobileCreateLayout(scrW, scrH, maxClasses)
		(leftX, leftY, leftW, leftH) = L["left"]
		(rightX, rightY, rightW, rightH) = L["right"]
		gBtnW = (leftW - 30) / 2
		self.genderButtonList = [
			MobileFlatButton(boardParent, leftX + 10, L["genderY"], gBtnW, 34, "–ﬂ—", lambda: self.__SelectGender(MAN), "SECONDARY"),
			MobileFlatButton(boardParent, leftX + 20 + gBtnW, L["genderY"], gBtnW, 34, "√‰ÀÏ", lambda: self.__SelectGender(WOMAN), "SECONDARY"),
		]
		self.shapeButtonList = [
			MobileFlatButton(boardParent, leftX + 10, L["shapeY"], gBtnW, 34, "„ŸÂ— 1", lambda: self.__SelectShape(SHAPE0), "SECONDARY"),
			MobileFlatButton(boardParent, leftX + 20 + gBtnW, L["shapeY"], gBtnW, 34, "„ŸÂ— 2", lambda: self.__SelectShape(SHAPE1), "SECONDARY"),
		]
		self.mobileWidgets.extend(self.genderButtonList + self.shapeButtonList)

		self.mRightFace = ui.ExpandedImageBox()
		self.mRightFace.SetParent(boardParent)
		self.mRightFace.AddFlag("ltr")
		self.mRightFace.AddFlag("not_pick")
		self.mRightFace.Show()
		self.mobileWidgets.append(self.mRightFace)

		self.mobileJobTitle = MakeTxt("", 0xFFFFFFFF, False)
		self.mRightRoleTxt = MakeTxt("", 0xFFE5B85C, False)
		self.mNamePromptTxt = MakeTxt("«”„ «·‘Œ’Ì…:", 0xFFCEC6B5, False)
		self.mSkillTitleTxt = MakeTxt("«” ⁄—«÷ «·„Â«—« ", 0xFFE5B85C, False)

		# The name box keeps its tested size (224 wide) and the edit line its tested place in it.
		(nameX, nameY, nameW, nameH) = L["nameBox"]
		self.mobileNameBox = MobileTouchInputBox(boardParent, nameX, nameY, nameW, nameH, ui.__mem_func__(self.__MobileFocusName))
		try:
			self.editCharacterName.Hide()
		except:
			pass
		origAr = getattr(localeInfo, "IsARABIC", None)
		try:
			if origAr:
				localeInfo.IsARABIC = lambda: False
			newEdit = ui.EditLine()
			newEdit.SetParent(self.mobileNameBox)
			newEdit.AddFlag("ltr")
			newEdit.SetPosition(180, (nameH - 16) / 2)
			newEdit.SetSize(nameW - 20, 20)
			newEdit.SetMax(chr.PLAYER_NAME_MAX_LEN)
			newEdit.SetPackedFontColor(0xFFFFFFFF)
			newEdit.SetReturnEvent(ui.__mem_func__(self.CreateCharacter))
			newEdit.SetEscapeEvent(ui.__mem_func__(self.CancelCreate))
			newEdit.OnMouseLeftButtonDown = ui.__mem_func__(self.__MobileFocusName)
			newEdit.Show()
			self.editCharacterName = newEdit
		finally:
			if origAr:
				localeInfo.IsARABIC = origAr
		self.mobileWidgets.append(self.mobileNameBox)
		self.mobileWidgets.append(self.editCharacterName)

		self.mStatLabels = [
			MakeTxt("ÕÌÊÌ…", 0xFFCEC6B5, False),
			MakeTxt("–ﬂ«¡", 0xFFCEC6B5, False),
			MakeTxt("ﬁÊ…", 0xFFCEC6B5, False),
			MakeTxt("„‰«Ê—…", 0xFFCEC6B5, False),
		]
		self.statValue = [MakeTxt("0", 0xFFFFFFFF, True) for _ in xrange(4)]
		self.GaugeList = [MobileStatGaugeBar(boardParent, -500, -500, 10, 4) for _ in xrange(4)]

		pBtnW = (rightW - 34) / 2
		self.mobilePathBtns = [
			MobileFlatButton(boardParent, rightX + 12, L["pathY"], pBtnW, 32, "«·„”«— 1", lambda: self.__SelectSkillPath(0), "SECONDARY"),
			MobileFlatButton(boardParent, rightX + 22 + pBtnW, L["pathY"], pBtnW, 32, "«·„”«— 2", lambda: self.__SelectSkillPath(1), "SECONDARY"),
		]
		self.mobileWidgets.extend(self.mobilePathBtns)

		self.mobileSkillBtns = []
		sBtnW = (rightW - 34) / 2
		sBtnH = L["skillH"]
		for sIdx in xrange(6):
			b = MobileSkillButton(
				boardParent,
				rightX + 12 + (sIdx % 2) * (sBtnW + 10),
				L["skillY"] + (sIdx / 2) * L["skillStep"],
				sBtnW, sBtnH, "", lambda k=sIdx: self.__OnClickSkillShowcase(k)
			)
			self.mobileSkillBtns.append(b)
			self.mobileWidgets.append(b)
		self.mobileRightCard = ov

		(bx, by, bw, bh) = L["primary"]
		self.btnCreate = MobileFlatButton(boardParent, bx, by, bw, bh, "≈‰‘«¡", ui.__mem_func__(self.CreateCharacter), "PRIMARY")
		(ex, ey, ew, eh) = L["exit"]
		self.btnCancel = MobileFlatButton(boardParent, ex, ey, ew, eh, "—ÃÊ⁄", ui.__mem_func__(self.CancelCreate), "SECONDARY")
		self.btnLeft = MobileFlatButton(boardParent, -500, -500, 10, 10, "<", ui.__mem_func__(self.__DecreaseSlotIndex), "SECONDARY")
		self.btnRight = MobileFlatButton(boardParent, -500, -500, 10, 10, ">", ui.__mem_func__(self.__IncreaseSlotIndex), "SECONDARY")
		self.mobileWidgets.extend(self.GaugeList + [self.btnCreate, self.btnCancel, self.btnLeft, self.btnRight])

	def _OnTapMobileCreateCanvas(self):
		if self.reservingRaceIndex != -1:
			return True
		mx, my = wndMgr.GetMousePosition()
		count = SLOT_COUNT[self.gender]
		L = MobileCreateLayout(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight(), len(self.mClassFaces))
		(leftX, leftY, leftW, leftH) = L["left"]
		cx = leftX + 10
		cardW = leftW - 20
		if cx <= mx <= cx + cardW:
			for cIdx in xrange(count):
				cy = leftY + 12 + cIdx * L["cardStep"]
				if cy <= my <= cy + L["cardH"]:
					self.__SelectSlot(cIdx)
					return True
		return True

	def _RenderMobileCreateCanvas(self):
		try:
			self.__DrawMobileCreateCanvas()
		except Exception as e:
			if not getattr(self, "_mobileCanvasFailed", False):
				self._mobileCanvasFailed = True
				import dbg
				dbg.TraceError("introCreate: mobile canvas: %s" % str(e))

	def __DrawMobileCreateCanvas(self):
		# Mobile layout (uimobileintro.py draws the parts): the new character stands on the map in
		# the middle, the classes with gender and look are on the left, the name, the starting
		# stats and the skill preview on the right.
		kit = uiMobileIntro
		sw = wndMgr.GetScreenWidth()
		sh = wndMgr.GetScreenHeight()
		L = MobileCreateLayout(sw, sh, len(self.mClassFaces))
		(leftX, leftY, leftW, leftH) = L["left"]
		(rightX, rightY, rightW, rightH) = L["right"]
		kit.Vignette(sw, sh, leftX + leftW + 70, sw - rightX + 70)

		kit.ScreenTitle(leftX, 18, 220)
		self.__SetTextPos(self.mTopTitleTxt, leftX + 16, 24)

		# ---- left: the classes, then gender and look
		kit.Panel(leftX, leftY, leftW, leftH)
		cardH = L["cardH"]
		cx = leftX + 10
		cardW = leftW - 20
		face = 48 if cardH >= 60 else 40
		count = SLOT_COUNT[self.gender]
		for cIdx in xrange(len(self.mClassFaces)):
			if cIdx >= count:
				self.mClassFaces[cIdx].Hide()
				self.mClassNames[cIdx].Hide()
				self.mClassRoles[cIdx].Hide()
				continue
			cy = leftY + 12 + cIdx * L["cardStep"]
			isSel = (cIdx == self.slot)
			kit.Card(cx, cy, cardW, cardH, isSel)
			px = cx + 10
			py = cy + (cardH - face) / 2
			kit.Portrait(px, py, face, isSel)
			race = self.slotRaceDict.get((self.gender, cIdx), 0)
			self.__SetMobileFace(self.mClassFaces[cIdx], race, px + 2, py + 2, face - 4)
			self.mClassNames[cIdx].Show()
			self.__SetTextPos(self.mClassNames[cIdx], px + face + 12, cy + cardH / 2 - 10)
			self.mClassRoles[cIdx].Show()
			self.__SetTextPos(self.mClassRoles[cIdx], px + face + 12, cy + cardH / 2 + 10)
		kit.Divider(leftX + 14, L["genderY"] - 12, leftW - 28)

		# ---- right: the chosen class
		kit.Panel(rightX, rightY, rightW, rightH)
		rfX = rightX + rightW - 72
		rfY = rightY + 14
		kit.Portrait(rfX, rfY, 56, True)
		selRace = self.slotRaceDict.get((self.gender, max(0, self.slot)), 0)
		self.__SetMobileFace(self.mRightFace, selRace, rfX + 2, rfY + 2, 52)
		self.__SetTextPos(self.mobileJobTitle, rightX + 18, rightY + 26)
		self.mRightRoleTxt.SetText(self.JOB_ROLE_AR.get(max(0, self.slot), ""))
		self.__SetTextPos(self.mRightRoleTxt, rightX + 18, rightY + 48)

		kit.Divider(rightX + 14, rightY + 80, rightW - 28)
		(nameX, nameY, nameW, nameH) = L["nameBox"]
		self.__SetTextPos(self.mNamePromptTxt, rightX + 18, nameY - 14)

		statStep = L["statStep"]
		kit.Divider(rightX + 14, L["statY"] - 10, rightW - 28)
		top = max(0.01, max(self.curGauge))
		for i in xrange(4):
			sy = L["statY"] + i * statStep
			kit.Bar(rightX + 12, sy, rightW - 24, statStep - 4, 0xFF161411)
			kit.Box(rightX + 12, sy, rightW - 24, statStep - 4, 0xFF26211A)
			mid = sy + (statStep - 4) / 2
			DrawStatVectorIcon(i, rightX + 28, mid)
			self.__SetTextPos(self.mStatLabels[i], rightX + 46, mid)
			kit.GaugeBar(rightX + 112, mid - 3, rightW - 112 - 64, 6, self.curGauge[i] / top)
			self.__SetTextPos(self.statValue[i], rightX + rightW - 34, mid)

		kit.Divider(rightX + 14, L["pathY"] - 28, rightW - 28)
		self.__SetTextPos(self.mSkillTitleTxt, rightX + 18, L["pathY"] - 13)

	def __SetMobileFace(self, image, race, x, y, size):
		facePath = FACE_IMAGE_DICT.get(race, "icon/face/warrior_m.tga")
		key = (facePath, size)
		if getattr(image, "_loadedKey", None) != key:
			image._loadedKey = key
			try:
				image.LoadImage(facePath)
				fw, fh = max(1, image.GetWidth()), max(1, image.GetHeight())
				image.SetSize(fw, fh)
				image.SetScale(float(size) / float(fw), float(size) / float(fh))
			except:
				pass
		image.SetPosition(x, y)
		image.Show()

	def __SelectSkillPath(self, pathIdx):
		self.activeSkillPath = pathIdx
		self.__ResetCharacterEquipment(self.gender, self.slot)
		self.__RefreshMobileSkillShowcase()
		chr_id = self.__GetSlotChrID(self.gender, self.slot)
		if chr.HasInstance(chr_id):
			chr.SelectInstance(chr_id)
			info = self.CLASS_SKILL_SHOWCASE.get(self.slot, self.CLASS_SKILL_SHOWCASE[0])
			if info and self.activeSkillPath < len(info["weapons"]):
				chr.SetWeapon(info["weapons"][self.activeSkillPath])
				chr.SetMotionMode(chr.MOTION_MODE_GENERAL)
				chr.SetLoopMotion(chr.MOTION_INTRO_WAIT)

	def __RefreshMobileSkillShowcase(self):
		if not IS_MOBILE or not self.mobileRightCard: return
		job = self.slot if self.slot >= 0 else 0
		chr_id = self.__GetSlotChrID(self.gender, job)
		if chr.HasInstance(chr_id):
			chr.SelectInstance(chr_id)
		if self.mobileJobTitle:
			self.mobileJobTitle.SetText(self.JOB_TITLE_AR.get(job, ""))
		info = self.CLASS_SKILL_SHOWCASE.get(job, self.CLASS_SKILL_SHOWCASE[0])
		paths = info["paths"]
		if self.activeSkillPath >= len(paths): self.activeSkillPath = 0
		if len(paths) == 1:
			self.mobilePathBtns[0].SetText(paths[0]); self.mobilePathBtns[0].Down(); self.mobilePathBtns[1].Hide()
		else:
			self.mobilePathBtns[1].Show()
			for idx in xrange(2):
				self.mobilePathBtns[idx].SetText(paths[idx])
				if idx == self.activeSkillPath: self.mobilePathBtns[idx].Down()
				else: self.mobilePathBtns[idx].SetUp()
		skillList = info["skills"][self.activeSkillPath]
		for i in xrange(6):
			btn = self.mobileSkillBtns[i]
			if i < len(skillList):
				_, sName, sIcon = skillList[i]
				btn.SetText(sName); btn.SetIcon(sIcon); btn.Show()
			else:
				btn.Hide()

	def __OnClickSkillShowcase(self, btnIdx):
		if self.reservingRaceIndex != -1: return
		job = self.slot if self.slot >= 0 else 0
		chr_id = self.__GetSlotChrID(self.gender, job)
		if not chr.HasInstance(chr_id): return
		chr.SelectInstance(chr_id)
		info = self.CLASS_SKILL_SHOWCASE.get(job, self.CLASS_SKILL_SHOWCASE[0])
		if self.activeSkillPath >= len(info["skills"]):
			self.activeSkillPath = 0
		skillList = info["skills"][self.activeSkillPath]
		if btnIdx >= len(skillList): return
		if self.activeSkillPath < len(info["weapons"]):
			chr.SetWeapon(info["weapons"][self.activeSkillPath])
		chr.SetMotionMode(chr.MOTION_MODE_GENERAL)
		chr.SetLoopMotion(chr.MOTION_INTRO_WAIT)
		chr.PushOnceMotion(chr.MOTION_SKILL + 75 + skillList[btnIdx][0], 0.1)

	def Open(self):
		LoadGameDataOnce("INIT")
		if IS_MOBILE:
			EnsureMobileIntroMapLoaded()
			if uiMobileIntro and getattr(constInfo, "MOBILE_INTRO_MAP_READY", False):
				self.mobileStage = uiMobileIntro.GetStage()
		self.reservingRaceIndex = self.reservingShapeIndex = -1
		self.reservingStartTime = 0
		self.stat = [0, 0, 0, 0]
		self.gender = 0
		self.slot = -1
		self.instanceIDs = []
		self.slotRaceDict = {}
		self.shapeList = [[0, 0, 0, 0, 0], [0, 0, 0, 0]] if USE_WOLFMAN_CHARACTER else [[0, 0, 0, 0], [0, 0, 0, 0]]
		self.descIndex = 0

		dlgBoard = ui.ScriptWindow()
		pythonScriptLoader = ui.PythonScriptLoader()
		pythonScriptLoader.LoadScriptFile(dlgBoard, uiScriptLocale.LOCALE_UISCRIPT_PATH + "createcharacterwindow.py")
		getChild = dlgBoard.GetChild
		self.NameList = {
			MAN : [getChild("name_warrior"), getChild("name_assassin"), getChild("name_sura"), getChild("name_shaman")] + ([getChild("name_wolfman")] if USE_WOLFMAN_CHARACTER else []),
			WOMAN : [getChild("name_warrior"), getChild("name_assassin"), getChild("name_sura"), getChild("name_shaman")]
		}
		self.GaugeList = [getChild("hth_gauge"), getChild("int_gauge"), getChild("str_gauge"), getChild("dex_gauge")]
		self.btnCreate, self.btnCancel = getChild("create_button"), getChild("cancel_button")
		self.btnLeft, self.btnRight = getChild("left_button"), getChild("right_button")
		self.textBoard = getChild("text_board")
		self.genderButtonList = [getChild("gender_button_01"), getChild("gender_button_02")]
		self.shapeButtonList = [getChild("shape_button_01"), getChild("shape_button_02")]
		self.editCharacterName = getChild("character_name_value")
		self.statValue = [getChild("hth_value"), getChild("int_value"), getChild("str_value"), getChild("dex_value")]
		for bName in ("hth_button", "int_button", "str_button", "dex_button"):
			getChild(bName).Hide()
		self.backGround = getChild("BackGround")

		self.btnCreate.SetEvent(ui.__mem_func__(self.CreateCharacter))
		self.btnCancel.SetEvent(ui.__mem_func__(self.CancelCreate))
		self.btnLeft.SetEvent(ui.__mem_func__(self.__DecreaseSlotIndex))
		self.btnRight.SetEvent(ui.__mem_func__(self.__IncreaseSlotIndex))
		self.genderButtonList[0].SetEvent(ui.__mem_func__(self.__SelectGender), MAN)
		self.genderButtonList[1].SetEvent(ui.__mem_func__(self.__SelectGender), WOMAN)
		self.shapeButtonList[0].SetEvent(ui.__mem_func__(self.__SelectShape), SHAPE0)
		self.shapeButtonList[1].SetEvent(ui.__mem_func__(self.__SelectShape), SHAPE1)
		self.editCharacterName.SetReturnEvent(ui.__mem_func__(self.CreateCharacter))
		self.editCharacterName.SetEscapeEvent(ui.__mem_func__(self.CancelCreate))
		self.dlgBoard = dlgBoard

		self.chrRenderer = self.CharacterRenderer(self)
		self.chrRenderer.SetParent(self.backGround)
		self.chrRenderer.SetPosition(0, 0)
		self.chrRenderer.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
		self.chrRenderer.AddFlag("not_pick")
		self.chrRenderer.Show()

		if IS_MOBILE:
			self.__SetupMobileCreateUI()

		self.curRotation = [] + self.SLOT_ROTATION[self.gender]
		self.destRotation = [] + self.SLOT_ROTATION[self.gender]
		self.curNameAlpha = [0.0, 0.0, 0.0, 0.0, 0.0]
		self.destNameAlpha = [0.0, 0.0, 0.0, 0.0, 0.0]
		self.curGauge = [0.0, 0.0, 0.0, 0.0]
		self.destGauge = [0.0, 0.0, 0.0, 0.0]
		self.descriptionBox = self.DescriptionBox()
		self.descriptionBox.Show()
		self.toolTip = uiToolTip.ToolTip()
		self.toolTip.ClearToolTip()
		self.editCharacterName.SetText("")

		self.__MakeCharacter(MAN, 0, playerSettingModule.RACE_WARRIOR_M)
		self.__MakeCharacter(MAN, 1, playerSettingModule.RACE_ASSASSIN_M)
		self.__MakeCharacter(MAN, 2, playerSettingModule.RACE_SURA_M)
		self.__MakeCharacter(MAN, 3, playerSettingModule.RACE_SHAMAN_M)
		if USE_WOLFMAN_CHARACTER:
			self.__MakeCharacter(MAN, 4, playerSettingModule.RACE_WOLFMAN_M)
		self.__MakeCharacter(WOMAN, 0, playerSettingModule.RACE_WARRIOR_W)
		self.__MakeCharacter(WOMAN, 1, playerSettingModule.RACE_ASSASSIN_W)
		self.__MakeCharacter(WOMAN, 2, playerSettingModule.RACE_SURA_W)
		self.__MakeCharacter(WOMAN, 3, playerSettingModule.RACE_SHAMAN_W)

		self.EnableWindow()
		self.__SelectGender(MAN)
		self.__SelectShape(0)
		self.__SelectSlot(0)
		if not IS_MOBILE:
			app.SetCamera(500.0, 10.0, 180.0, 95.0)
		self.dlgBoard.Show()
		self.Show()
		if musicInfo.createMusic != "":
			snd.SetMusicVolume(systemSetting.GetMusicVolume())
			snd.FadeInMusic("BGM/" + musicInfo.createMusic)
		app.ShowCursor()

	def Close(self):
		if IS_MOBILE:
			self.__MobileShowKeyboard(False)
		if self.editCharacterName:
			self.editCharacterName.Enable()
		self.mClassFaces = self.mClassNames = self.mClassRoles = []
		self.mRightFace = self.mTopTitleTxt = self.mRightRoleTxt = self.mNamePromptTxt = None
		self.mSkillTitleTxt = None
		self.mStatLabels = self.statValue = self.GaugeList = []
		self.shapeButtonList = self.genderButtonList = []
		self.mobilePathBtns = self.mobileSkillBtns = self.mobileWidgets = []
		if self.mobileHudOverlay:
			self.mobileHudOverlay.OnRender = None
			self.mobileHudOverlay.Hide()
			self.mobileHudOverlay = None
		self.mobileLeftCard = self.mobileRightCard = self.mobileJobTitle = self.mobileNameBox = None
		self.btnCreate = self.btnCancel = self.btnLeft = self.btnRight = self.textBoard = self.editCharacterName = 0
		self.backGround = self.chrRenderer = None
		if self.dlgBoard:
			self.dlgBoard.Hide()
			self.dlgBoard.ClearDictionary()
			self.dlgBoard = None
		self.stream = 0
		if musicInfo.createMusic != "":
			snd.FadeOutMusic("BGM/" + musicInfo.createMusic)
		for id in self.instanceIDs:
			chr.DeleteInstance(id)
		if self.mobileStage:
			# back to the login view of the map; the camera follows the player again
			self.mobileStage.Release()
			self.mobileStage = None
		self.Hide()
		app.HideCursor()
		event.Destroy()

	def EnableWindow(self):
		self.reservingRaceIndex = self.reservingShapeIndex = -1
		self.btnCreate.Enable(); self.btnCancel.Enable(); self.btnLeft.Enable(); self.btnRight.Enable()
		if not IS_MOBILE:
			self.editCharacterName.SetFocus()
		self.editCharacterName.Enable()
		for page in xrange(PAGE_COUNT):
			for slot in xrange(SLOT_COUNT[page]):
				chr_id = self.__GetSlotChrID(page, slot)
				if chr.HasInstance(chr_id):
					chr.SelectInstance(chr_id)
					chr.SetMotionMode(chr.MOTION_MODE_GENERAL)
					chr.BlendLoopMotion(chr.MOTION_INTRO_WAIT, 0.1)

	def DisableWindow(self):
		if IS_MOBILE:
			self.__MobileShowKeyboard(False)
		self.btnCreate.Disable(); self.btnCancel.Disable(); self.btnLeft.Disable(); self.btnRight.Disable()
		self.editCharacterName.Disable()
		self.btnCreate.SetUp()

	def __GetSlotChrID(self, page, slot):
		return BASE_CHR_ID + GetRealIDnSlot(page, slot)

	def __MakeCharacter(self, page, slot, race):
		try:
			job = chr.RaceToJob(race)
			jobKeyDict = { 0: "WARRIOR", 1: "ASSASSIN", 2: "SURA", 3: "SHAMAN", 4: "WOLFMAN" }
			if job in jobKeyDict:
				LoadGameDataOnce(jobKeyDict[job])
		except:
			pass
		chr_id = self.__GetSlotChrID(page, slot)
		self.slotRaceDict[(page, slot)] = race
		chr.CreateInstance(chr_id)
		chr.SelectInstance(chr_id)
		chr.SetVirtualID(chr_id)
		self.instanceIDs.append(chr_id)
		chr.SetRace(race)
		chr.SetArmor(0)
		chr.SetHair(0)
		chr.Refresh()
		chr.SetMotionMode(chr.MOTION_MODE_GENERAL)
		chr.SetLoopMotion(chr.MOTION_INTRO_WAIT)
		chr.SetRotation(0.0)
		chr.Hide()

	def __SelectGender(self, gender):
		for button in self.genderButtonList: button.SetUp()
		self.genderButtonList[gender].Down()
		old_gender = self.gender
		if IS_MOBILE and 0 <= self.slot < SLOT_COUNT[old_gender]:
			self.__ResetCharacterEquipment(old_gender, self.slot)
		self.gender = gender
		for v1 in GENDER_LIST:
			for i in xrange(SLOT_COUNT[v1]):
				chr.SelectInstance(self.__GetSlotChrID(v1, i))
				if v1 == self.gender and (not IS_MOBILE or i == self.slot):
					chr.Show()
				else:
					chr.Hide()
		self.__ResetNameList(old_gender)
		if self.slot >= SLOT_COUNT[self.gender] or self.slot < 0:
			self.__SelectSlot(0)
			return
		self.__UpdateScene()

	def __SelectShape(self, shape):
		if self.slot < 0: return
		self.shapeList[self.gender][self.slot] = shape
		for button in self.shapeButtonList: button.SetUp()
		self.shapeButtonList[shape].Down()
		if IS_MOBILE:
			self.__ResetCharacterEquipment(self.gender, self.slot)
		else:
			chr_id = self.__GetSlotChrID(self.gender, self.slot)
			chr.SelectInstance(chr_id)
			chr.ChangeShape(shape)
			chr.SetMotionMode(chr.MOTION_MODE_GENERAL)
			chr.SetLoopMotion(chr.MOTION_INTRO_WAIT)

	def GetSlotIndex(self):
		return self.slot

	def RefreshStat(self):
		statSummary = float(self.stat[0] + self.stat[1] + self.stat[2] + self.stat[3])
		self.destGauge = (self.stat[0]/statSummary, self.stat[1]/statSummary, self.stat[2]/statSummary, self.stat[3]/statSummary)
		for i in xrange(4):
			self.statValue[i].SetText(str(self.stat[i]))

	def __ResetNameList(self, old_gender):
		for i in xrange(SLOT_COUNT[old_gender]):
			self.destNameAlpha[i] = 0.0
			self.NameList[old_gender][i].SetAlpha(0.0)

	def __UpdateScene(self):
		for i in xrange(SLOT_COUNT[self.gender]):
			self.destNameAlpha[i] = 0.0
		self.destNameAlpha[self.slot] = 1.0
		for i in xrange(SLOT_COUNT[self.gender]):
			self.destRotation[(i + self.slot) % SLOT_COUNT[self.gender]] = self.SLOT_ROTATION[self.gender][i]
		if self.IsShow():
			snd.PlaySound("sound/ui/click.wav")
		event.ClearEventSet(self.descIndex)
		self.descIndex = event.RegisterEventSet(self.DESCRIPTION_FILE_NAME[self.slot])
		if localeInfo.IsARABIC():
			event.SetEventSetWidth(self.descIndex, 170)
		chr_id = self.__GetSlotChrID(self.gender, self.slot)
		if chr.HasInstance(chr_id):
			chr.SelectInstance(chr_id)
			self.__SelectShape(self.shapeList[self.gender][self.slot])
		if IS_MOBILE:
			self.activeSkillPath = 0
			self.__RefreshMobileSkillShowcase()

	def __SelectSlot(self, slot):
		if slot < 0 or slot >= SLOT_COUNT[self.gender] or self.slot == slot:
			return
		if IS_MOBILE and 0 <= self.slot < SLOT_COUNT[self.gender]:
			self.__ResetCharacterEquipment(self.gender, self.slot)
		self.slot = slot
		self.ResetStat()
		self.__UpdateScene()

	def CreateCharacter(self):
		if -1 != self.reservingRaceIndex: return
		textName = self.editCharacterName.GetText()
		if not self.__CheckCreateCharacter(textName): return
		if musicInfo.selectMusic != "":
			snd.FadeLimitOutMusic("BGM/" + musicInfo.selectMusic, systemSetting.GetMusicVolume() * 0.05)
		self.DisableWindow()
		if IS_MOBILE:
			self.__ResetCharacterEquipment(self.gender, self.slot)
		chr_id = self.__GetSlotChrID(self.gender, self.slot)
		chr.SelectInstance(chr_id)
		self.reservingRaceIndex = chr.GetRace()
		self.reservingShapeIndex = self.shapeList[self.gender][self.slot]
		self.reservingStartTime = app.GetTime()
		for eachSlot in xrange(SLOT_COUNT[self.gender]):
			sel_id = self.__GetSlotChrID(self.gender, eachSlot)
			chr.SelectInstance(sel_id)
			chr.PushOnceMotion(chr.MOTION_INTRO_SELECTED if eachSlot == self.slot else chr.MOTION_INTRO_NOT_SELECTED)

	def CancelCreate(self):
		self.stream.SetSelectCharacterPhase()

	def __DecreaseSlotIndex(self):
		self.__SelectSlot((self.GetSlotIndex() - 1 + SLOT_COUNT[self.gender]) % SLOT_COUNT[self.gender])

	def __IncreaseSlotIndex(self):
		self.__SelectSlot((self.GetSlotIndex() + 1) % SLOT_COUNT[self.gender])

	def __CheckCreateCharacter(self, name):
		if len(name) == 0:
			self.PopupMessage(localeInfo.CREATE_INPUT_NAME, self.EnableWindow); return False
		if name.find(localeInfo.CREATE_GM_NAME) != -1:
			self.PopupMessage(localeInfo.CREATE_ERROR_GM_NAME, self.EnableWindow); return False
		if net.IsInsultIn(name):
			self.PopupMessage(localeInfo.CREATE_ERROR_INSULT_NAME, self.EnableWindow); return False
		return True

	def ResetStat(self):
		realIdx = GetRealIDnSlot(self.gender, self.slot)
		for i in xrange(4):
			self.stat[i] = self.START_STAT[realIdx][i]
		self.lastStatPoint = self.CREATE_STAT_POINT
		self.RefreshStat()

	def OnCreateSuccess(self):
		self.stream.SetSelectCharacterPhase()

	def OnCreateFailure(self, type):
		self.PopupMessage(localeInfo.CREATE_EXIST_SAME_NAME if 1 == type else localeInfo.CREATE_FAILURE, self.EnableWindow)

	def OnKeyDown(self, key):
		for i in xrange(SLOT_COUNT[self.gender]):
			if key == 2 + i: self.__SelectSlot(i)
		if 203 == key: self.__DecreaseSlotIndex()
		if 205 == key: self.__IncreaseSlotIndex()
		if 59 == key: self.__SelectGender(MAN)
		if 60 == key: self.__SelectGender(WOMAN)
		return True

	def OnUpdate(self):
		if IS_MOBILE and self.mobileNameBox and self.editCharacterName:
			self.mobileNameBox.SetFocusedState(self.editCharacterName.IsFocus())
		for page in xrange(PAGE_COUNT):
			for i in xrange(SLOT_COUNT[page]):
				chr.SelectInstance(self.__GetSlotChrID(page, i))
				if IS_MOBILE:
					if not self.mobileStage:
						chr.SetPixelPosition(0, 0, 30)
						chr.SetRotation(0.0)
				else:
					distance = 50.0
					rotRadian = self.curRotation[i] * (math.pi * 2) / 360.0
					x = distance * math.sin(rotRadian) + distance * math.cos(rotRadian)
					y = distance * math.cos(rotRadian) - distance * math.sin(rotRadian)
					chr.SetPixelPosition(int(x), int(y), 30)
					if abs(self.destRotation[i] - self.curRotation[i]) < 1.0:
						self.curRotation[i] = self.destRotation[i]
					dir = app.GetRotatingDirection(self.destRotation[i], self.curRotation[i])
					rot = app.GetDegreeDifference(self.destRotation[i], self.curRotation[i])
					if app.DEGREE_DIRECTION_RIGHT == dir: self.curRotation[i] += rot / 10.0
					elif app.DEGREE_DIRECTION_LEFT == dir: self.curRotation[i] -= rot / 10.0
					self.curRotation[i] = (self.curRotation[i] + 360.0) % 360.0

		if IS_MOBILE and getattr(constInfo, "MOBILE_INTRO_MAP_READY", False) and self.mobileStage:
			# The shown character stands on the ground of the map, the others wait out of sight;
			# the stage keeps the map and the camera centred on it.
			stage = self.mobileStage
			ready = stage.Update()
			self.__PlaceMobileStageCharacters(stage, ready)
			stage.ApplyCamera()
			app.UpdateGame()
			# again after the update: a skill that moves the character must not carry it away
			self.__PlaceMobileStageCharacters(stage, ready)
		elif IS_MOBILE and getattr(constInfo, "MOBILE_INTRO_MAP_READY", False):
			env = constInfo.MOBILE_INTRO_ENV
			app.SetCamera(env['dis'], env['pit'], env['rot'], env['height'])
			app.UpdateGame()
			# Re-pin character position after app.UpdateGame() so moving skills don't displace the actor away from (0, 0, 30)
			for page in xrange(PAGE_COUNT):
				for i in xrange(SLOT_COUNT[page]):
					cid = self.__GetSlotChrID(page, i)
					if chr.HasInstance(cid):
						chr.SelectInstance(cid)
						chr.SetPixelPosition(0, 0, 30)
						chr.SetRotation(0.0)
		else:
			chr.Update()

		if not IS_MOBILE:
			(xposEventSet, yposEventSet) = self.textBoard.GetGlobalPosition()
			event.UpdateEventSet(self.descIndex, xposEventSet + 7, -(yposEventSet + 7))
			self.descriptionBox.SetIndex(self.descIndex)

		for i in xrange(SLOT_COUNT[self.gender]):
			self.curNameAlpha[i] += (self.destNameAlpha[i] - self.curNameAlpha[i]) / 10.0
			self.NameList[self.gender][i].SetAlpha(self.curNameAlpha[i])
		for i in xrange(4):
			self.curGauge[i] += (self.destGauge[i] - self.curGauge[i]) / 10.0
			if abs(self.curGauge[i] - self.destGauge[i]) < 0.005:
				self.curGauge[i] = self.destGauge[i]
			self.GaugeList[i].SetPercentage(self.curGauge[i], 1.0)

		if -1 != self.reservingRaceIndex:
			if app.GetTime() - self.reservingStartTime >= 1.5:
				chrSlot = self.stream.GetCharacterSlot()
				textName = self.editCharacterName.GetText()
				startStat = self.START_STAT[self.reservingRaceIndex]
				net.SendCreateCharacterPacket(
					chrSlot, textName, self.reservingRaceIndex, self.reservingShapeIndex,
					self.stat[0] - startStat[0], self.stat[1] - startStat[1],
					self.stat[2] - startStat[2], self.stat[3] - startStat[3]
				)
				self.reservingRaceIndex = -1

	def __PlaceMobileStageCharacters(self, stage, ready):
		shownId = self.__GetSlotChrID(self.gender, self.slot) if self.slot >= 0 else -1
		for cid in self.instanceIDs:
			if not chr.HasInstance(cid):
				continue
			chr.SelectInstance(cid)
			if ready and cid == shownId:
				stage.PlaceShown()
			else:
				stage.Park()
		if shownId >= 0 and chr.HasInstance(shownId):
			chr.SelectInstance(shownId)

	def EmptyFunc(self): pass
	def PopupMessage(self, msg, func=0):
		if not func: func = self.EmptyFunc
		self.stream.popupWindow.Close()
		self.stream.popupWindow.Open(msg, func, localeInfo.UI_OK)
	def OnPressExitKey(self):
		self.CancelCreate()
		return True
	def OverInStatButton(self, stat):
		if self.STAT_DESCRIPTION.has_key(stat):
			self.toolTip.ClearToolTip()
			self.toolTip.AppendTextLine(self.STAT_DESCRIPTION[stat])
			self.toolTip.Show()
	def OverOutStatButton(self):
		self.toolTip.Hide()