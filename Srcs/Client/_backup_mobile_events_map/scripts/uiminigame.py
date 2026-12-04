import ui
import uiScriptLocale
import wndMgr
import player
import localeInfo
import net
import app
import constInfo

# 1. Import both mini-games
if app.ENABLE_FISH_EVENT:
	import uiMiniGameFishEvent

if app.ENABLE_MINI_GAME_CATCH_KING:
	import uiMiniGameCatchKing

if app.ENABLE_MINI_GAME_YUTNORI:
	import uiMiniGameYutNori

import uiCards

class MiniGameDialog(ui.ScriptWindow):
	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.isLoaded = 0
		
		self.board = None
		self.closeButton = None
		self.buttonDict	= {}
		
		self.__LoadWindow()
		
	def __del__(self):
		ui.ScriptWindow.__del__(self)
		self.Destroy()
		
	def Destroy(self):
		self.isLoaded = 0
		self.board = None
		self.closeButton = None
		self.buttonDict	= {}
		
	def Show(self):
		self.__LoadWindow()
		ui.ScriptWindow.Show(self)
		        
	def Close(self):
		self.Hide()
		
	def OnPressEscapeKey(self):
		self.Close()
		return True
		
	def __LoadWindow(self):
		if self.isLoaded == 1:
			return
		self.isLoaded = 1
		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, "UIScript/MiniGameDialog.py")
		except:
			import exception
			exception.Abort("MiniGameDialog.LoadWindow.LoadObject")
			
		try:
			self.board = self.GetChild("board")
			self.closeButton = self.GetChild("close_button")
			self.closeButton.SetEvent(ui.__mem_func__(self.Close))
		except:
			import exception
			exception.Abort("MiniGameDialog.LoadWindow.BindObject")
		
		self.Hide()
		
	def AppendButton(self, name, func):
		if self.buttonDict.has_key(name):
			return
	
		button = ui.Button()
		button.SetParent(self.board)
		button.SetPosition(10, (10 * (len(self.buttonDict) + 1)) + len(self.buttonDict) * 25)
		button.SetUpVisual("d:/ymir work/ui/public/XLarge_Button_01.sub")
		button.SetOverVisual("d:/ymir work/ui/public/XLarge_Button_02.sub")
		button.SetDownVisual("d:/ymir work/ui/public/XLarge_Button_03.sub")
		
		if name:
			button.SetText(name)
		if func: 
			button.SetEvent(ui.__mem_func__(func))
			
		button.Show()
		self.buttonDict[name] = button
		
	def DeleteButton(self, name):
		if not self.buttonDict.has_key(name):
			return
		self.buttonDict[name].Hide()
		del self.buttonDict[name]
		
	def DeleteAllButton(self):
		for button in self.buttonDict.values():
			button.Hide()
			del button
		self.buttonDict.clear()
				
	def RefreshDialog(self):
		self.board.SetSize(200, (25 * (len(self.buttonDict) + 1)) + (10 * ((len(self.buttonDict) + 1) + 1)))
		self.SetSize(200, (25 * (len(self.buttonDict) + 1)) + (10 * ((len(self.buttonDict) + 1) + 1)))
		self.closeButton.SetPosition( 10+180, (10 * (len(self.buttonDict) + 1)) + len(self.buttonDict) * 25 )


class MiniGameWindow(ui.ScriptWindow):
	def __init__(self):
		self.isLoaded = 0
		self.miniGameDialog = None
		
		if app.ENABLE_FISH_EVENT:
			self.fishGame = None
			self.tooltipItem = None
			self.wndInterface = None
			self.wndInventory = None
		
		# 2. Add Rumi Game Reference
		self.rumiGame = None
		self.yutnoriGame = None

		self.eventOverview = None
		self.currentActiveEvent = None
		ui.ScriptWindow.__init__(self)
		self.__LoadWindow()
		
	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def __AdjustMobileBannerPos(self):
		if getattr(app, "ENABLE_OPENGL", 0):
			sw = wndMgr.GetScreenWidth()
			targetX = sw - 236
			targetY = 54
			_SetPos = lambda w, x, y: w.SetPosition(x, y)
			self.SetPosition(targetX, targetY)
			gx, gy = self.GetGlobalPosition()
			if abs(gx - targetX) > 4:
				self.SetPosition(2 * targetX - gx, targetY)
			try:
				mgWnd = self.GetChild("mini_game_window")
				if mgWnd:
					mgWnd.SetPosition(0, 0)
					mgx, mgy = mgWnd.GetGlobalPosition()
					if mgy < 40:
						mgWnd.SetPosition(mgWnd.GetLocalPosition()[0], targetY - gy)
			except:
				pass

	def Show(self):
		self.__LoadWindow()
		self.__AdjustMobileBannerPos()
		ui.ScriptWindow.Show(self)
		        
	def Close(self):
		self.Hide()
		
	def Hide(self):
		if self.miniGameDialog:
			self.miniGameDialog.Hide()

		if self.eventOverview:
			self.eventOverview.Hide()
		wndMgr.Hide(self.hWnd)
		
	def Destroy(self):
		self.isLoaded = 0

		if self.miniGameDialog:
			self.miniGameDialog.Destroy()
			self.miniGameDialog = None		

		if app.ENABLE_FISH_EVENT:
			if self.fishGame:
				self.fishGame.Destroy()
				self.fishGame = None
			self.tooltipItem = None
			self.wndInterface = None
			self.wndInventory = None

		# 3. Destroy Rumi Game Instance
		if self.rumiGame:
			self.rumiGame.Destroy()
			self.rumiGame = None

		if self.yutnoriGame:
			self.yutnoriGame.Destroy()
			self.yutnoriGame = None

		if self.eventOverview:
			self.eventOverview.Destroy()
			self.eventOverview = None
	def __LoadWindow(self):
		if self.isLoaded == 1:
			return
		self.isLoaded = 1
		
		try:
			self.__LoadScript("UIScript/MiniGameWindow.py")
		except:
			import exception
			exception.Abort("MiniGameWindow.LoadWindow.LoadObject")
			
		try:
			self.eventBannerButton = ui.Button()
			self.eventBannerButton.SetParent(self.GetChild("mini_game_window"))
			self.eventBannerButton.SetPosition(0, 0)
			self.eventBannerButton.SetUpVisual("d:/ymir work/ui/minigame/banner.sub")
			self.eventBannerButton.SetOverVisual("d:/ymir work/ui/minigame/banner.sub")
			self.eventBannerButton.SetDownVisual("d:/ymir work/ui/minigame/banner.sub")
			self.eventBannerButton.SetEvent(ui.__mem_func__(self.__ClickIntegrationEventBannerButton))
			self.eventBannerButton.Hide()
		except:
			import exception
			exception.Abort("MiniGameWindow.LoadWindow.EventBannerButton.BindObject")
		
		try:
			self.miniGameDialog = MiniGameDialog()
			self.miniGameDialog.Hide()
		except:
			import exception
			exception.Abort("MiniGameWindow.LoadWindow.MiniGameDialog")
			
		try:
			# Force hide the hardcoded layout image so it doesn't ghost on the screen
			self.GetChild("minigame_rumi_button").Hide()
		except:
			pass
			
		# Do NOT call self.Show() here so the banner remains completely hidden by default!
				
		self.Show()
		
	def __LoadScript(self, fileName):
		pyScrLoader = ui.PythonScriptLoader()
		pyScrLoader.LoadScriptFile(self, fileName)

	def __ClickIntegrationEventBannerButton(self):
		if self.currentActiveEvent and self.currentActiveEvent != "NONE":
			if not self.eventOverview:
				import uiEventOverview
				self.eventOverview = uiEventOverview.EventOverviewWindow()
				if hasattr(self, "tooltipItem"):
					self.eventOverview.SetItemToolTip(self.tooltipItem)
			
			if self.eventOverview.IsShow():
				self.eventOverview.Close()
			else:
				self.eventOverview.Open(self.currentActiveEvent)
		else:
			if not self.miniGameDialog:
				return
			if self.miniGameDialog.IsShow():
				self.miniGameDialog.Close()
			else:           
				self.miniGameDialog.Show()

	def SetActiveEvent(self, event_key):
		self.currentActiveEvent = event_key
		self.__AdjustMobileBannerPos()

		if self.eventBannerButton:
			self.eventBannerButton.Show()
			
	def BuildMiniGameDialog(self):
		if not self.miniGameDialog:
			return
		
		self.miniGameDialog.DeleteAllButton()
		if app.ENABLE_EVENT_MANAGER:
			calendar_btn_name = getattr(uiScriptLocale, "BANNER_EVENT_CALENDAR_BUTTON", "ÌÏæá ÇáÃÍÏÇË")
			self.miniGameDialog.AppendButton(calendar_btn_name, self.__ClickEventCalendarButton)

		if app.ENABLE_FISH_EVENT:
			if not self.fishGame:
				self.fishGame = uiMiniGameFishEvent.MiniGameFish()
				if self.tooltipItem:
					self.fishGame.SetItemToolTip(self.tooltipItem)
				if self.wndInterface:
					self.fishGame.BindInterface(self.wndInterface)
				if self.wndInventory:
					self.fishGame.BindInventory(self.wndInventory)
			self.miniGameDialog.AppendButton(uiScriptLocale.BANNER_FISH_BUTTON, self.__ClickFishEventButton)
		if app.ENABLE_OKEY_EVENT_SYSTEM:
			if not self.rumiGame:
				self.rumiGame = uiCards.CardsInfoWindow()
			rumi_btn_name = getattr(uiScriptLocale, "BANNER_OKEY_BUTTON", "ÍÏË ÇáÃæßí")
			self.miniGameDialog.AppendButton(rumi_btn_name, self.__ClickRumiEventButton)

		if app.ENABLE_MINI_GAME_CATCH_KING:
			catchking_btn_name = getattr(uiScriptLocale, "BANNER_CATCHKING_BUTTON", "ÇáÞÈÖ Úáì Çáãáß")
			self.miniGameDialog.AppendButton(catchking_btn_name, self.__ClickCatchKingEventButton)

		if app.ENABLE_MINI_GAME_YUTNORI:
			if not self.yutnoriGame:
				self.yutnoriGame = uiMiniGameYutNori.MiniGameYutnori()
			
			yutnori_btn_name = getattr(uiScriptLocale, "BANNER_YUTNORI_BUTTON", "íæÊäæÑí")
			self.miniGameDialog.AppendButton(yutnori_btn_name, self.__ClickYutnoriEventButton)

		bnw_btn_name = getattr(uiScriptLocale, "BANNER_BNW_BUTTON", "ãÓÇÈÞÉ ÇáÚÑÇÝíä")
		self.miniGameDialog.AppendButton(bnw_btn_name, self.__ClickBnwEventButton)

		reaper_btn_name = getattr(uiScriptLocale, "BANNER_BOSS_REAPER_BUTTON", "ÕíÏ ÇáÃÓíÇÏ")
		self.miniGameDialog.AppendButton(reaper_btn_name, self.__ClickBossReaperButton)

		wb_btn_name = getattr(uiScriptLocale, "BANNER_WORLD_BOSS_BUTTON", "ÒÚíã ÇáÚÇáã")
		self.miniGameDialog.AppendButton(wb_btn_name, self.__ClickWorldBossButton)


		self.miniGameDialog.RefreshDialog()

	def IntegrationMiniGame(self, enable):
		if enable:
			self.eventBannerButton.Show()
			self.Show()
		else:
			self.eventBannerButton.Hide()
			self.Hide()
				
		if self.miniGameDialog:
			if not enable:
				self.miniGameDialog.DeleteAllButton()
				self.miniGameDialog.Hide()
			else:
				self.BuildMiniGameDialog()

	def __ClickRumiEventButton(self):
		if self.miniGameDialog:
			self.miniGameDialog.Close()
		if self.rumiGame:
			self.rumiGame.Open()

	def __ClickEventCalendarButton(self):
		if self.miniGameDialog:
			self.miniGameDialog.Close()
		import constInfo
		interface = constInfo.GetInterfaceInstance()
		if interface:
			interface.OpenEventCalendar()

	def __ClickWorldBossButton(self):
		if self.miniGameDialog:
			self.miniGameDialog.Close()
		interface = constInfo.GetInterfaceInstance()
		if interface:
			interface.ToggleWorldBossWindow()

	def __ClickBossReaperButton(self):
		if self.miniGameDialog:
			self.miniGameDialog.Close()
		interface = constInfo.GetInterfaceInstance()
		if interface:
			interface.ToggleReaperBossWindow()

	def __ClickBnwEventButton(self):
		if self.miniGameDialog:
			self.miniGameDialog.Close()
		interface = constInfo.GetInterfaceInstance()
		if interface:
			interface.MinigameBnwOpen()

	if app.ENABLE_FISH_EVENT:
		def MiniGameFishUse(self, shape, useCount):			
			if self.fishGame:
				self.fishGame.MiniGameFishUse(shape, useCount)
				
		def MiniGameFishAdd(self, pos, shape):			
			if self.fishGame:
				self.fishGame.MiniGameFishAdd(pos, shape)
				
		def MiniGameFishReward(self, vnum):			
			if self.fishGame:
				self.fishGame.MiniGameFishReward(vnum)
				
		def MiniGameFishCount(self, count):			
			if self.fishGame:
				self.fishGame.MiniGameFishCount(count)
			
		def __ClickFishEventButton(self):
			if self.miniGameDialog:
				self.miniGameDialog.Close()
			if self.fishGame:
				self.fishGame.Open()
				
		def SetItemToolTip(self, tooltip):
			self.tooltipItem = tooltip
			
		def BindInterface(self, interface):
			self.wndInterface = interface
			
		def BindInventory(self, inventory):
			self.wndInventory = inventory
			
	if app.ENABLE_MINI_GAME_CATCH_KING:
		def __ClickCatchKingEventButton(self):
			if self.miniGameDialog:
				self.miniGameDialog.Close()

			if not hasattr(self, "catch_king_game") or not self.catch_king_game:
				import uiMiniGameCatchKing
				self.catch_king_game = uiMiniGameCatchKing.MiniGameCatchKing()

			self.catch_king_game.Open()

		def MiniGameCatchKingEventStart(self, bigScore):
			if hasattr(self, "catch_king_game") and self.catch_king_game:
				self.catch_king_game.GameStart(bigScore)

		def MiniGameCatchKingSetHandCard(self, cardNumber):
			if hasattr(self, "catch_king_game") and self.catch_king_game:
				self.catch_king_game.CatchKingSetHandCard(cardNumber)

		def MiniGameCatchKingResultField(self, score, rowType, cardPos, cardValue, keepFieldCard, destroyHandCard, getReward, isFiveNear):
			if hasattr(self, "catch_king_game") and self.catch_king_game:
				self.catch_king_game.CatchKingResultField(score, rowType, cardPos, cardValue, keepFieldCard, destroyHandCard, getReward, isFiveNear)

		def MiniGameCatchKingSetEndCard(self, cardPos, cardNumber):
			if hasattr(self, "catch_king_game") and self.catch_king_game:
				self.catch_king_game.CatchKingSetEndCard(cardPos, cardNumber)

		def MiniGameCatchKingReward(self, rewardCode):
			if hasattr(self, "catch_king_game") and self.catch_king_game:
				self.catch_king_game.CatchKingReward(rewardCode)

		def OpenCatchKingUI(self):
			self.__ClickCatchKingEventButton()

	def HideMiniGameDialog(self):
		if self.eventBannerButton:
			if self.eventBannerButton.IsShow():
				self.eventBannerButton.Hide()
		
		if self.miniGameDialog:
			if self.miniGameDialog.IsShow():
				self.miniGameDialog.Hide()
			
	def ShowMiniGameDialog(self):
		if self.eventBannerButton:
			self.eventBannerButton.Show()

	if app.ENABLE_MINI_GAME_YUTNORI:
		def __ClickYutnoriEventButton(self):
			if self.miniGameDialog:
				self.miniGameDialog.Close()
			if self.yutnoriGame:
				self.yutnoriGame.Open()

		def MiniGameYutnoriProcess(self, type, data):
			if self.yutnoriGame:
				self.yutnoriGame.YutnoriProcess(type, data)