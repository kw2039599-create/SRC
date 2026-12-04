##
## Interface
##
import constInfo
import systemSetting
import wndMgr
import chat
import app
import player
from _weakref import proxy
import uiTaskBar
if app.BL_67_ATTR:
	import uiAttr67Add
import uiCharacter
import uiInventory
import uiDragonSoul
import uiChat
import uiMessenger
import guild
if app.__BL_PICK_FILTER__:
	import uiPickUpFilter
if app.ENABLE_RENDER_TARGET:
	import uiRenderTarget
import ui
if app.ENABLE_OFFLINESHOP_SYSTEM:
	import uiOfflineShopBuilder
	import uiOfflineShop
	import chr
if app.ENABLE_SPECIAL_STORAGE:
	import uiSpecialStorage
	import net
if app.ENABLE_MINI_GAME:
	import uiminigame
if app.__BL_CHEST_DROP_INFO__:
	import uiChestDropInfo
if app.ENABLE_EVENT_MANAGER:
	import uiEventCalendar
if app.ENABLE_SHOP_SEARCH_SYSTEM:
	import uiPrivateShopSearch
if app.ENABLE_QUEST_RENEWAL:
	import quest
if app.__BL_OFFICIAL_LOOT_FILTER__:
	import uilootingsystem
if app.ENABLE_SWITCHBOT:
	import uiSwitchbot
if app.ENABLE_MINI_GAME_YUTNORI:
	import uiMiniGameYutNori
if app.ENABLE_PARTY_MATCH:
	import uiPartyMatch
if app.ENABLE_AURA_SYSTEM:
	import uiAura
if app.ENABLE_MESSENGER_RENEWAL:
	import uiCommunity
#import uiBonusChanger
import uiHelp
import uiWhisper
import uiPointReset
import uiShop
import uiExchange
import uiSystem
import uiRestart
import uiToolTip
import uiMiniMap
import uiParty
import uiSafebox
import uiGuild
import uiQuest
import uiPrivateShopBuilder
import uiCommon
import uiRefine
import uiEquipmentDialog
import uiGameButton
import uiTip
import uiCube
if app.ENABLE_OKEY_EVENT_SYSTEM:
	import uiCards
import miniMap
import uiminigameblacknwhite
if app.ENABLE_ITEMSHOP:
	import uiItemShopNew
if app.ENABLE_FISHING_TIMER:
	import uiFishingTimer
# ACCESSORY_REFINE_ADD_METIN_STONE
import uiSelectItem
# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE
import uiScriptLocale
import uiGameOptionNew
import event
import localeInfo
if app.BL_MAILBOX:
	import uiMailBox
	import item

if app.ENABLE_12ZI:
	import ui12zi

if app.ENABLE_ACCE_COSTUME_SYSTEM:
	import uiacce

if app.ENABLE_GAME_OPTION_ESCAPE:
	import uiEscapePopup

if app.ENABLE_MOVE_CHANNEL:
	import uiMoveChannel

if app.ENABLE_WON_EXCHANGE_WINDOW:
	import uiWonExchange
if app.ENABLE_IKASHOP_RENEWAL:
	import uiikashop

if app.ENABLE_VOICE_CHAT:
	import uiVoiceChatConfig
if app.BL_TRANSMUTATION_SYSTEM:
	import uiChangeLook
	import shop

if app.ENABLE_MELEY_LAIR_DUNGEON:
	import uidragonlairranking

if app.ENABLE_SKILLBOOK_COMB_SYSTEM:
	import uiSkillBookCombination

if app.BL_MOVE_COSTUME_ATTR:
	import uiItemCombination
if app.ENABLE_GEM_SYSTEM:
	import uiGemShop
	import uiselectitemex
import uiworldboss
import uibossreaper
import uiautohunt

IsQBHide = 0
if app.ELEMENT_SPELL_WORLDARD:
	import uielementspelladd
	import uielementchange
class Interface(object):
	CHARACTER_STATUS_TAB = 1
	CHARACTER_SKILL_TAB = 2

	def __init__(self):
		systemSetting.SetInterfaceHandler(self)
		self.windowOpenPosition = 0
		if app.WJ_ENABLE_TRADABLE_ICON:
			self.onTopWindow = player.ON_TOP_WND_NONE
		self.dlgWhisperWithoutTarget = None
		self.inputDialog = None
		self.tipBoard = None
		self.bigBoard = None
		if app.ENABLE_12ZI:
			self.missionBoard = None

		if app.ENABLE_RENDER_TARGET:
			self.wndRenderTarget = None

		if app.BL_MOVE_COSTUME_ATTR:
			self.wndItemCombination = None

		if app.ENABLE_ITEMSHOP:
			self.wndItemShop=None

		if app.ENABLE_MINI_GAME_YUTNORI:
			self.yutNoriGame = None

		if app.ENABLE_MESSENGER_RENEWAL:
			self.wndCommunity = None

		self.wndWorldBoss = None
		self.wndReaperBoss = None
		# ITEM_MALL
		self.mallPageDlg = None
		if app.ENABLE_SHOP_SEARCH_SYSTEM:
			self.wndPrivateShopSearch=None
		# END_OF_ITEM_MALL
		if app.ENABLE_OFFLINESHOP_SYSTEM:
			self.dlgOfflineShop=None
			self.dlgOfflineShopPanel=None
			self.offlineShopBuilder=None
		if app.ENABLE_CUBE_RENEWAL_WORLDARD:
			self.wndCubeRenewal = None

		self.wndWeb = None
		self.wndTaskBar = None
		self.wndCharacter = None
		self.wndInventory = None
		self.wndExpandedTaskBar = None
		self.wndDragonSoul = None
		if app.ENABLE_PARTY_MATCH:
			self.wndPartyMatchWindow = None
		self.wndDragonSoulRefine = None
		self.wndChat = None
		self.wndMessenger = None
		self.wndMiniMap = None
		self.wndGuild = None
		if app.__BL_CHEST_DROP_INFO__:
			self.wndChestDropInfo = None
		if app.__BL_OFFICIAL_LOOT_FILTER__:
			self.wndLootFilter = None
		self.wndGuildBuilding = None
		if app.ENABLE_SPECIAL_STORAGE:
			self.wndSpecialStorage = None
		if app.ENABLE_SWITCHBOT:
			self.wndSwitchbot = None
		if app.ENABLE_GEM_SYSTEM:
			self.dlgGemShop = None
		if app.ENABLE_FISHING_TIMER:
			self.fishingTimerDict = {}
		if app.ENABLE_VOICE_CHAT:
			self.wndVoiceChatConfig = None
			self.wndVoiceChatOverlay = None
		if app.__BL_PICK_FILTER__:
			self.wndPickUpFilter = None
		if app.ENABLE_SHIP_DEFENSE:
			self.uiAllianceTargetBoard = None
		self.listGMName = {}
		self.wndQuestWindow = {}
		self.wndQuestWindowNewKey = 0
		self.privateShopAdvertisementBoardDict = {}
		self.guildScoreBoardDict = {}
		self.equipmentDialogDict = {}
		if app.ENABLE_MINI_GAME:
			self.wndMiniGame = None
			self.miniGameList = []
		if app.ENABLE_OKEY_EVENT_SYSTEM:
			self.wndCards = None
		if app.ENABLE_SKILLBOOK_COMB_SYSTEM:
			self.wndSkillBookCombination = None
		if app.ENABLE_MOVE_CHANNEL:
			self.wndMoveChannel = None
		if app.ENABLE_WON_EXCHANGE_WINDOW:
			self.wndWonExchange = None
		if app.ENABLE_IKASHOP_RENEWAL:
			self.wndIkashopBusiness = None
			self.wndIkashopSearchShop = None
			if app.EXTEND_IKASHOP_ULTIMATE:
				self.wndIkashopShopSkin = None
		if app.ENABLE_GAME_OPTION_ESCAPE:
			self.wndEscapePopup = None
		if app.ENABLE_12ZI:
			self.wndBead = None
		if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR:
			self.wndExpandedMoneyTaskBar = None
		event.SetInterfaceWindow(self)
		if app.BL_MAILBOX:
			self.mail_box = None
		if app.BL_TRANSMUTATION_SYSTEM:
			self.wndChangeLook = None
	def __del__(self):
		systemSetting.DestroyInterfaceHandler()
		event.SetInterfaceWindow(None)

	################################
	## Make Windows & Dialogs
	def __MakeUICurtain(self):
		wndUICurtain = ui.Bar("TOP_MOST")
		wndUICurtain.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
		wndUICurtain.SetColor(0x77000000)
		wndUICurtain.Hide()
		self.wndUICurtain = wndUICurtain

	def __MakeMessengerWindow(self):
		from _weakref import proxy
		self.wndMessenger = uiMessenger.MessengerWindow()
		self.wndMessenger.SetWhisperButtonEvent(lambda n,i=proxy(self):i.OpenWhisperDialog(n))
		self.wndMessenger.SetGuildButtonEvent(ui.__mem_func__(self.ToggleGuildWindow))

		if app.ENABLE_MESSENGER_RENEWAL:
			self.wndCommunity = uiCommunity.CommunityWindow()
			if app.ENABLE_CHATTING_WINDOW_RENEWAL:
				self.wndCommunity.BindInterface(self)
			self.wndCommunity.SetWhisperButtonEvent(lambda n, i=proxy(self): i.OpenWhisperDialog(n))
			self.wndCommunity.SetGuildButtonEvent(ui.__mem_func__(self.ToggleGuildWindow))

	def __MakeGuildWindow(self):
		self.wndGuild = uiGuild.GuildWindow()

	def __MakeChatWindow(self):

		wndChat = uiChat.ChatWindow()

		wndChat.SetSize(wndChat.CHAT_WINDOW_WIDTH, 0)
		if getattr(app, "ENABLE_OPENGL", 0):
			wndChat.SetPosition(16, wndMgr.GetScreenHeight() - 265)
			wndChat.SetHeight(130)
			wndChat.CloseChat()
		else:
			wndChat.SetPosition(wndMgr.GetScreenWidth()/2 - wndChat.CHAT_WINDOW_WIDTH/2, wndMgr.GetScreenHeight() - wndChat.EDIT_LINE_HEIGHT - 37)
			wndChat.SetHeight(200)
		wndChat.Refresh()
		wndChat.Show()

		self.wndChat = wndChat
		if app.__AUTO_CHAT__:
			from _weakref import proxy
			uiChat.wndAutoChatWindow.SetChatInstance(proxy(self.wndChat.chatInputSet.chatLine))
		self.wndChat.BindInterface(self)
		self.wndChat.SetSendWhisperEvent(ui.__mem_func__(self.OpenWhisperDialogWithoutTarget))
		self.wndChat.SetOpenChatLogEvent(ui.__mem_func__(self.ToggleChatLogWindow))

	def __MakeTaskBar(self):
		wndTaskBar = uiTaskBar.TaskBar()
		wndTaskBar.LoadWindow()
		self.wndTaskBar = wndTaskBar
		self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_SHOP, ui.__mem_func__(self.ToggleIkashopBusinessBoard))
		#self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_SEARCH, ui.__mem_func__(self.ToggleIkashopSearchShopBoard))
		self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_CHARACTER, ui.__mem_func__(self.ToggleCharacterWindowStatusPage))
		self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_INVENTORY, ui.__mem_func__(self.ToggleInventoryWindow))
		#if app.ENABLE_SPECIAL_STORAGE:
		#	self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_SPECIAL_STORAGE, ui.__mem_func__(self.ToggleSpecialStorageWindow))
		self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_MESSENGER, ui.__mem_func__(self.ToggleMessenger))
		self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_SYSTEM, ui.__mem_func__(self.ToggleSystemDialog))
		if uiTaskBar.TaskBar.IS_EXPANDED:
			self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_EXPAND, ui.__mem_func__(self.ToggleExpandedButton))
			self.wndExpandedTaskBar = uiTaskBar.ExpandedTaskBar()
			self.wndExpandedTaskBar.LoadWindow()
			self.wndExpandedTaskBar.SetToggleButtonEvent(uiTaskBar.ExpandedTaskBar.BUTTON_DRAGON_SOUL, ui.__mem_func__(self.ToggleDragonSoulWindow))
			self.wndExpandedTaskBar.SetToggleButtonEvent(uiTaskBar.ExpandedTaskBar.BUTTON_PET_GUI, ui.__mem_func__(self.TogglePetMain))
			if app.ENABLE_PARTY_MATCH:
				self.wndExpandedTaskBar.SetToggleButtonEvent(uiTaskBar.ExpandedTaskBar.BUTTON_PARTY_MATCH_WINDOW, ui.__mem_func__(self.TogglePartyMatchWindow))

		else:
			self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_CHAT, ui.__mem_func__(self.ToggleChat))

		self.wndEnergyBar = None

		if app.ENABLE_ENERGY_SYSTEM:
			wndEnergyBar = uiTaskBar.EnergyBar()
			wndEnergyBar.LoadWindow()
			self.wndEnergyBar = wndEnergyBar
		if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR:
			self.wndTaskBar.SetToggleButtonEvent(uiTaskBar.TaskBar.BUTTON_EXPAND_MONEY, ui.__mem_func__(self.ToggleExpandedMoneyButton))
			self.wndExpandedMoneyTaskBar = uiTaskBar.ExpandedMoneyTaskBar()
			self.wndExpandedMoneyTaskBar.LoadWindow()
			if self.wndInventory:
				self.wndInventory.SetExpandedMoneyBar(self.wndExpandedMoneyTaskBar)
	def __MakeParty(self):
		wndParty = uiParty.PartyWindow()
		wndParty.SetOnPositionChangeEvent(ui.__mem_func__(self.__ArrangeQuestButton))
		wndParty.Hide()
		self.wndParty = wndParty

	def __MakeGameButtonWindow(self):
		wndGameButton = uiGameButton.GameButtonWindow()
		wndGameButton.SetTop()
		wndGameButton.Show()
		wndGameButton.SetButtonEvent("STATUS", ui.__mem_func__(self.__OnClickStatusPlusButton))
		wndGameButton.SetButtonEvent("SKILL", ui.__mem_func__(self.__OnClickSkillPlusButton))
		wndGameButton.SetButtonEvent("QUEST", ui.__mem_func__(self.__OnClickQuestButton))
		wndGameButton.SetButtonEvent("HELP", ui.__mem_func__(self.__OnClickHelpButton))
		wndGameButton.SetButtonEvent("BUILD", ui.__mem_func__(self.__OnClickBuildButton))

		self.wndGameButton = wndGameButton

	def __IsChatOpen(self):
		return True

	def __MakeWindows(self):
		wndCharacter = uiCharacter.CharacterWindow()
		wndInventory = uiInventory.InventoryWindow()
		wndInventory.BindInterfaceClass(self)
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			wndDragonSoul = uiDragonSoul.DragonSoulWindow()
			if app.BL_MAILBOX:
				wndDragonSoul.BindInterfaceClass(self)
			wndDragonSoulRefine = uiDragonSoul.DragonSoulRefineWindow()
		else:
			wndDragonSoul = None
			wndDragonSoulRefine = None
		wndMiniMap = uiMiniMap.MiniMap()
		if app.ENABLE_PARTY_MATCH:
			self.wndPartyMatchWindow = uiPartyMatch.PartyMatch()
		wndSafebox = uiSafebox.SafeboxWindow()
		if app.WJ_ENABLE_TRADABLE_ICON:
			wndSafebox.BindInterface(self)


		if app.ENABLE_SKILLBOOK_COMB_SYSTEM:
			self.wndSkillBookCombination = uiSkillBookCombination.SkillBookCombinationWindow()
		# ITEM_MALL
		wndMall = uiSafebox.MallWindow()
		self.wndMall = wndMall
		if app.BL_TRANSMUTATION_SYSTEM:
			self.wndChangeLook = uiChangeLook.ChangeLookWindow()
		# END_OF_ITEM_MALL

		wndChatLog = uiChat.ChatLogWindow()
		wndChatLog.BindInterface(self)

		if app.BL_MOVE_COSTUME_ATTR:
			wndItemCombination = uiItemCombination.ItemCombinationWindow()
			wndItemCombination.BindInterface(self)
			self.wndItemCombination = wndItemCombination

		self.wndCharacter = wndCharacter
		self.wndInventory = wndInventory
		self.wndDragonSoul = wndDragonSoul
		self.wndDragonSoulRefine = wndDragonSoulRefine
		self.wndMiniMap = wndMiniMap
		self.wndSafebox = wndSafebox
		self.wndChatLog = wndChatLog
		if app.__BL_CHEST_DROP_INFO__:
			self.wndChestDropInfo = uiChestDropInfo.ChestDropInfoWindow()
		if app.__BL_OFFICIAL_LOOT_FILTER__:
			self.wndLootFilter = uilootingsystem.LootingSystem()
		if app.ENABLE_GEM_SYSTEM:
			self.dlgGemShop = uiGemShop.GemShopWindow()
		if app.__BL_PICK_FILTER__:
			self.wndPickUpFilter = uiPickUpFilter.PickUpFilterWindow()
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.SetDragonSoulRefineWindow(self.wndDragonSoulRefine)
			self.wndDragonSoulRefine.SetInventoryWindows(self.wndInventory, self.wndDragonSoul)
			self.wndInventory.SetDragonSoulRefineWindow(self.wndDragonSoulRefine)
		if app.ENABLE_SPECIAL_STORAGE:
			self.wndSpecialStorage = uiSpecialStorage.SpecialStorageWindow()
			self.wndSpecialStorage.BindInterface(self)
		else:
			self.wndSpecialStorage = None
		if app.ENABLE_SWITCHBOT:
			self.wndSwitchbot = uiSwitchbot.SwitchbotWindow()
		if app.BL_MAILBOX:
			self.mail_box = uiMailBox.MailBox()
			self.mail_box.BindInterface(self)
			self.mail_box.SetInven(self.wndInventory)
			self.mail_box.SetDSWindow(self.wndDragonSoul)
		if app.BL_67_ATTR:
			self.wndAttr67Add = uiAttr67Add.Attr67AddWindow()
		if app.ENABLE_MOVE_CHANNEL:
			self.wndMoveChannel = uiMoveChannel.MoveChannelWindow()

		if app.ENABLE_AURA_SYSTEM:
			wndAura = uiAura.AuraWindow()
			self.wndAura = wndAura

		if app.ENABLE_WON_EXCHANGE_WINDOW:
			self.wndWonExchange = uiWonExchange.WonExchangeWindow()
			self.wndWonExchange.BindInterface(self)
		if app.ENABLE_IKASHOP_RENEWAL:
			self.wndIkashopBusiness = uiikashop.IkarusShopBusinessBoard()
			self.wndIkashopSearchShop = uiikashop.IkarusSearchShopBoard()
			if app.EXTEND_IKASHOP_PRO:
				from _weakref import proxy
				self.wndIkashopSearchShop.SetOpenWhisper(lambda name, _s = proxy(self) : _s.OpenWhisperDialog(name))
			if app.EXTEND_IKASHOP_ULTIMATE:
				self.wndIkashopShopSkin = uiikashop.IkarusShopSkinBoard()
	def __MakeDialogs(self):
		self.dlgExchange = uiExchange.ExchangeDialog()
		if app.WJ_ENABLE_TRADABLE_ICON:
			self.dlgExchange.BindInterface(self)
			self.dlgExchange.SetInven(self.wndInventory)
			self.wndInventory.BindWindow(self.dlgExchange)
		self.dlgExchange.LoadDialog()
		self.dlgExchange.SetCenterPosition()
		self.dlgExchange.Hide()

		self.dlgPointReset = uiPointReset.PointResetDialog()
		self.dlgPointReset.LoadDialog()
		self.dlgPointReset.Hide()

		self.dlgShop = uiShop.ShopDialog()
		if app.WJ_ENABLE_TRADABLE_ICON:
			self.dlgShop.BindInterface(self)
		self.dlgShop.LoadDialog()
		self.dlgShop.Hide()

		self.dlgRestart = uiRestart.RestartDialog()
		self.dlgRestart.LoadDialog()
		self.dlgRestart.Hide()

		self.dlgSystem = uiSystem.SystemDialog()
		self.dlgSystem.LoadDialog()
		self.dlgSystem.SetOpenHelpWindowEvent(ui.__mem_func__(self.OpenHelpWindow))
		if app.__BL_OFFICIAL_LOOT_FILTER__:
			self.dlgSystem.BindInterface(self)
		if app.ENABLE_GAME_OPTION_ESCAPE:
			self.dlgSystem.BindInterface(self)
		self.dlgSystem.BindInterface(self)
		self.dlgSystem.Hide()

		self.dlgPassword = uiSafebox.PasswordDialog()
		self.dlgPassword.Hide()

		self.hyperlinkItemTooltip = uiToolTip.HyperlinkItemToolTip()
		self.hyperlinkItemTooltip.Hide()

		if app.ENABLE_EVENT_MANAGER:
			self.wndEventManager = None
			self.wndEventIcon = None

		self.tooltipItem = uiToolTip.ItemToolTip()
		if app.ENABLE_DS_SET:
			self.tooltipItem.BindInterface(self)
		self.tooltipItem.Hide()

		self.tooltipSkill = uiToolTip.SkillToolTip()
		self.tooltipSkill.Hide()

		self.privateShopBuilder = uiPrivateShopBuilder.PrivateShopBuilder()
		if app.WJ_ENABLE_TRADABLE_ICON:
			self.privateShopBuilder.BindInterface(self)
			self.privateShopBuilder.SetInven(self.wndInventory)
			self.wndInventory.BindWindow(self.privateShopBuilder)
		self.privateShopBuilder.Hide()

		self.dlgRefineNew = uiRefine.RefineDialogNew()
		if app.WJ_ENABLE_TRADABLE_ICON:
			self.dlgRefineNew.SetInven(self.wndInventory)
			self.wndInventory.BindWindow(self.dlgRefineNew)
		self.dlgRefineNew.Hide()
		self.dlgMinigameBnw = uiminigameblacknwhite.BlackNWhiteGamePage()
		self.dlgMinigameBnw.Hide()
		if app.ELEMENT_SPELL_WORLDARD:
			self.dlgElementSpell = uielementspelladd.ElementsSpellAdd()
			self.dlgElementSpell.Hide()

			self.dlgElementSpellChange = uielementchange.ElementsSpellChange()
			self.dlgElementSpellChange.Hide()
		self.dlgAutohunt = uiautohunt.AutoHunt()
		self.dlgAutohunt.Hide()

	def __MakeHelpWindow(self):
		self.wndHelp = uiHelp.HelpWindow()
		self.wndHelp.LoadDialog()
		self.wndHelp.SetCloseEvent(ui.__mem_func__(self.CloseHelpWindow))
		self.wndHelp.Hide()

	def __MakeTipBoard(self):
		self.tipBoard = uiTip.TipBoard()
		self.tipBoard.Hide()

		self.bigBoard = uiTip.BigBoard()
		self.bigBoard.Hide()
		if app.ENABLE_12ZI:
			self.missionBoard = uiTip.MissionBoard()
			self.missionBoard.Hide()
	def __MakeWebWindow(self):
		if constInfo.IN_GAME_SHOP_ENABLE:
			import uiWeb
			self.wndWeb = uiWeb.WebWindow()
			self.wndWeb.LoadWindow()
			self.wndWeb.Hide()

	if app.ENABLE_MELEY_LAIR_DUNGEON:
		def __MakeMeleyRanking(self):
			self.wndMeleyRanking = uidragonlairranking.Window()
			self.wndMeleyRanking.LoadWindow()
			self.wndMeleyRanking.Hide()

	def __MakeCubeWindow(self):
		self.wndCube = uiCube.CubeWindow()
		self.wndCube.LoadWindow()
		self.wndCube.Hide()

	def __MakeCubeResultWindow(self):
		self.wndCubeResult = uiCube.CubeResultWindow()
		self.wndCubeResult.LoadWindow()
		self.wndCubeResult.Hide()

#	def __MakeChangerWindow(self):
#		self.wndChangerWindow = uiBonusChanger.ChangerWindow()
#		self.wndChangerWindow.LoadWindow()
#		self.wndChangerWindow.Hide()

	if app.ENABLE_OKEY_EVENT_SYSTEM:
		#def __MakeCardsInfoWindow(self):
		#	self.wndCardsInfo = uiCards.CardsInfoWindow()
		#	self.wndCardsInfo.LoadWindow()
		#	self.wndCardsInfo.Hide()
			
		def __MakeCardsWindow(self):
			self.wndCards = uiCards.CardsWindow()
			self.wndCards.LoadWindow()
			self.wndCards.Hide()
			
		#def __MakeCardsIconWindow(self):
		#	self.wndCardsIcon = uiCards.IngameWindow()
		#	self.wndCardsIcon.LoadWindow()
		#	self.wndCardsIcon.Hide()

	if app.ENABLE_ACCE_COSTUME_SYSTEM:
		def __MakeAcceWindow(self):
			self.wndAcceCombine = uiacce.CombineWindow()
			self.wndAcceCombine.LoadWindow()
			self.wndAcceCombine.Hide()

			self.wndAcceAbsorption = uiacce.AbsorbWindow()
			self.wndAcceAbsorption.LoadWindow()
			self.wndAcceAbsorption.Hide()

			if self.wndInventory:
				self.wndInventory.SetAcceWindow(self.wndAcceCombine, self.wndAcceAbsorption)

	if app.ENABLE_CUBE_RENEWAL_WORLDARD:
		def __MakeCubeRenewal(self):
			import uicuberenewal
			self.wndCubeRenewal = uicuberenewal.CubeRenewalWindows()
			self.wndCubeRenewal.Hide()
	# ACCESSORY_REFINE_ADD_METIN_STONE
	def __MakeItemSelectWindow(self):
		self.wndItemSelect = uiSelectItem.SelectItemWindow()
		self.wndItemSelect.Hide()
		if app.ENABLE_GEM_SYSTEM:
			self.wndItemSelectEx = uiselectitemex.SelectItemWindow()
			self.wndItemSelectEx.Hide()
	# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE

	def MakeInterface(self):

		# Mobile new look: the dark red picture skin (uimobileskin.py), off in the classic look and on PC
		if getattr(app, "ENABLE_OPENGL", 0):
			try:
				import uiMobileSkin
				uiMobileSkin.Install()
			except Exception, e:
				import dbg
				dbg.TraceError("Interface.MakeInterface: mobile skin: %s" % str(e))

		if app.ENABLE_12ZI:
			self.__MakeTipBoard()
		self.__MakeMessengerWindow()
		self.__MakeGuildWindow()
		self.__MakeChatWindow()
		self.__MakeParty()
		self.__MakeWindows()
		self.__MakeDialogs()

		self.__MakeUICurtain()
		self.__MakeTaskBar()
		self.__MakeGameButtonWindow()
		self.__MakeHelpWindow()
		if app.ENABLE_RENDER_TARGET:
			self.wndRenderTarget = uiRenderTarget.RenderTargetWindow()
			self.wndRenderTarget.Hide()
		if not app.ENABLE_12ZI:
			self.__MakeTipBoard()
		self.__MakeWebWindow()
		if app.ENABLE_MELEY_LAIR_DUNGEON:
			self.__MakeMeleyRanking()
		self.__MakeCubeWindow()
		self.__MakeCubeResultWindow()
		#self.__MakeChangerWindow()
		if app.ENABLE_OKEY_EVENT_SYSTEM:
			#self.__MakeCardsInfoWindow()
			self.__MakeCardsWindow()
			#self.__MakeCardsIconWindow()
		if app.ENABLE_ACCE_COSTUME_SYSTEM:
			self.__MakeAcceWindow()
		if app.ENABLE_CUBE_RENEWAL_WORLDARD:
			self.__MakeCubeRenewal()
		if app.ENABLE_MINI_GAME_YUTNORI:
			import uiMiniGameYutNori
			if not self.yutNoriGame:
				self.yutNoriGame = uiMiniGameYutNori.MiniGameYutnori()
		if app.ENABLE_NPC_LOCATION_HELPER:
			if self.wndMiniMap:
				self.wndMiniMap.SetNPCHelperItemToolTip(self.tooltipItem)
		if app.ENABLE_AURA_SYSTEM:
			self.wndAura.SetItemToolTip(self.tooltipItem)
		# ACCESSORY_REFINE_ADD_METIN_STONE
		self.__MakeItemSelectWindow()

		if app.ENABLE_12ZI:
			self.__Make12ziTimerWindow()
			self.__MakeBeadWindow()
			self.__Make12ziRewardWindow()
		# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE

		self.questButtonList = []
		self.floatingQuestScrollList = []
		if app.ENABLE_QUEST_RENEWAL:
			self.__MakeQuestButton()
		self.whisperButtonList = []
		self.whisperDialogDict = {}
		self.privateShopAdvertisementBoardDict = {}

		if app.ENABLE_VOICE_CHAT:
			self.wndVoiceChatConfig = uiVoiceChatConfig.VoiceChatConfig()
			self.wndVoiceChatOverlay = uiVoiceChatConfig.SpeakerQueue()

		self.wndInventory.SetItemToolTip(self.tooltipItem)
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.SetItemToolTip(self.tooltipItem)
			self.wndDragonSoulRefine.SetItemToolTip(self.tooltipItem)
		self.wndSafebox.SetItemToolTip(self.tooltipItem)
		self.wndCube.SetItemToolTip(self.tooltipItem)
		self.wndCubeResult.SetItemToolTip(self.tooltipItem)

		if app.ENABLE_SPECIAL_STORAGE:
			self.wndSpecialStorage.SetItemToolTip(self.tooltipItem)

		if app.ENABLE_SWITCHBOT:
			self.wndSwitchbot.SetItemToolTip(self.tooltipItem)

		if app.ENABLE_ACCE_COSTUME_SYSTEM:
			self.wndAcceCombine.SetItemToolTip(self.tooltipItem)
			self.wndAcceAbsorption.SetItemToolTip(self.tooltipItem)

		# ITEM_MALL
		self.wndMall.SetItemToolTip(self.tooltipItem)
		# END_OF_ITEM_MALL

		if app.ENABLE_SKILLBOOK_COMB_SYSTEM:
			self.wndSkillBookCombination.SetInven(self.wndInventory)

		self.wndCharacter.SetSkillToolTip(self.tooltipSkill)
		self.wndTaskBar.SetItemToolTip(self.tooltipItem)
		self.wndTaskBar.SetSkillToolTip(self.tooltipSkill)
		self.wndGuild.SetSkillToolTip(self.tooltipSkill)
		if app.BL_MOVE_COSTUME_ATTR:
			self.wndItemCombination.SetInven(self.wndInventory)
			self.wndItemCombination.SetItemToolTip(self.tooltipItem)
		if app.BL_TRANSMUTATION_SYSTEM:
			self.wndChangeLook.SetItemToolTip(self.tooltipItem)

		# ACCESSORY_REFINE_ADD_METIN_STONE
		self.wndItemSelect.SetItemToolTip(self.tooltipItem)
		# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE

		self.dlgShop.SetItemToolTip(self.tooltipItem)
		self.dlgExchange.SetItemToolTip(self.tooltipItem)
		self.privateShopBuilder.SetItemToolTip(self.tooltipItem)
		if app.ENABLE_GEM_SYSTEM:
			self.wndItemSelectEx.SetItemToolTip(self.tooltipItem)
			self.dlgGemShop.SetItemToolTip(self.tooltipItem)
		self.__InitWhisper()
		self.DRAGON_SOUL_IS_QUALIFIED = True if app.ENABLE_NO_DSS_QUALIFICATION else False
		if app.ENABLE_PARTY_MATCH:
			self.wndPartyMatchWindow.SetItemToolTip(self.tooltipItem)
			self.wndPartyMatchWindow.BindMiniMap(self.wndMiniMap)
			if self.wndMiniMap:
				self.wndMiniMap.BindPartyMatchEvent( self.TogglePartyMatchWindow )
		if app.ENABLE_MINI_GAME:
			self.IntegrationEventBanner()

		if app.BL_MAILBOX:
			if self.mail_box:
				self.mail_box.SetItemToolTip(self.tooltipItem)

		self.ChangeToSavedBackground()

	def MakeHyperlinkTooltip(self, hyperlink):
		tokens = hyperlink.split(":")
		if tokens and len(tokens):
			type = tokens[0]
			if "item" == type:
				self.hyperlinkItemTooltip.SetHyperlinkItem(tokens)
			elif "msg" == type:
				self.OpenWhisperDialog(str(tokens[1]))

	if app.ENABLE_12ZI:
		def __MakeBeadWindow(self):
			self.wndBead = ui12zi.BeadWindow()
			self.wndBead.Hide()

		def __Make12ziRewardWindow(self):
			self.wnd12ziReward = ui12zi.Reward12ziWindow()
			self.wnd12ziReward.SetItemToolTip(self.tooltipItem)
			self.wnd12ziReward.Hide()

		def __Make12ziTimerWindow(self):
			self.wnd12ziTimer = ui12zi.FloorLimitTimeWindow()
			self.wnd12ziTimer.Hide()
	## Make Windows & Dialogs
	################################

	def Close(self):
		if app.ENABLE_EVENT_MANAGER:
			if self.wndEventManager:
				self.wndEventManager.Hide()
				self.wndEventManager.Destroy()
				self.wndEventManager = None

			if self.wndEventIcon:
				self.wndEventIcon.Hide()
				self.wndEventIcon.Destroy()
				self.wndEventIcon = None

		if app.ENABLE_RENDER_TARGET:
			if self.wndRenderTarget:
				self.wndRenderTarget.Hide()
				self.wndRenderTarget.Destroy()
				self.wndRenderTarget = None

		if app.ENABLE_ITEMSHOP:
			if self.wndItemShop:
				self.wndItemShop.Hide()
				self.wndItemShop.Destroy()
				self.wndItemShop = None
 
		if self.dlgWhisperWithoutTarget:
			self.dlgWhisperWithoutTarget.Destroy()
			del self.dlgWhisperWithoutTarget

		if uiQuest.QuestDialog.__dict__.has_key("QuestCurtain"):
			uiQuest.QuestDialog.QuestCurtain.Close()
			del uiQuest.QuestDialog.QuestCurtain #@fixme016 it's recreated only if it's deleted from scope

		if self.wndQuestWindow:
			for key, eachQuestWindow in self.wndQuestWindow.items():
				eachQuestWindow.nextCurtainMode = -1
				eachQuestWindow.CloseSelf()
				eachQuestWindow = None
		self.wndQuestWindow = {}

		if app.ENABLE_FISHING_TIMER:
			for wnd in self.fishingTimerDict.itervalues():
				wnd.Destroy()
			self.fishingTimerDict = {}

		if self.wndWorldBoss:
			self.wndWorldBoss.Destroy()
			self.wndWorldBoss = None

		if self.wndReaperBoss:
			self.wndReaperBoss.Destroy()
			self.wndReaperBoss = None

		if self.wndChat:
			self.wndChat.Destroy()

		if self.wndTaskBar:
			self.wndTaskBar.Destroy()

		if self.wndExpandedTaskBar:
			self.wndExpandedTaskBar.Destroy()

		if self.wndEnergyBar:
			self.wndEnergyBar.Destroy()

		if self.wndCharacter:
			self.wndCharacter.Hide()
			self.wndCharacter.Destroy()

		if self.wndInventory:
			self.wndInventory.Destroy()

		if self.wndDragonSoul:
			self.wndDragonSoul.Destroy()

		if self.wndDragonSoulRefine:
			self.wndDragonSoulRefine.Destroy()

		if app.ENABLE_SPECIAL_STORAGE:
			if self.wndSpecialStorage:
				self.wndSpecialStorage.Destroy()

		if self.dlgExchange:
			self.dlgExchange.Destroy()

		if self.dlgPointReset:
			self.dlgPointReset.Destroy()

		if self.dlgShop:
			self.dlgShop.Destroy()

		if self.dlgRestart:
			self.dlgRestart.Destroy()

		if self.dlgSystem:
			self.dlgSystem.Destroy()

		if self.dlgPassword:
			self.dlgPassword.Destroy()

		if self.wndMiniMap:
			self.wndMiniMap.Destroy()

		if self.wndSafebox:
			self.wndSafebox.Destroy()

		if self.wndWeb:
			self.wndWeb.Destroy()
			self.wndWeb = None

		if self.wndMall:
			self.wndMall.Destroy()

		if self.wndParty:
			self.wndParty.Destroy()

		if self.wndHelp:
			self.wndHelp.Destroy()

		if app.ENABLE_MELEY_LAIR_DUNGEON:
			if self.wndMeleyRanking:
				self.wndMeleyRanking.Destroy()

		#if app.ENABLE_OKEY_EVENT_SYSTEM:
		#	if self.wndCardsInfo:
		#		self.wndCardsInfo.Destroy()

		if self.wndCards:
			self.wndCards.Destroy()

		#if self.wndCardsIcon:
		#	self.wndCardsIcon.Destroy()

		if self.wndCube:
			self.wndCube.Destroy()

		if app.ENABLE_ACCE_COSTUME_SYSTEM and self.wndAcceCombine:
			self.wndAcceCombine.Destroy()

		if app.ENABLE_ACCE_COSTUME_SYSTEM and self.wndAcceAbsorption:
			self.wndAcceAbsorption.Destroy()

		if app.ENABLE_MOVE_CHANNEL and self.wndMoveChannel:
			self.wndMoveChannel.Destroy()
			self.wndMoveChannel = None

		if app.ENABLE_WON_EXCHANGE_WINDOW:
			self.wndWonExchange.Destroy()
			self.wndWonExchange = None
		if app.ENABLE_IKASHOP_RENEWAL:
			if self.wndIkashopBusiness:
				self.wndIkashopBusiness.Destroy()
				self.wndIkashopBusiness = None
			if self.wndIkashopSearchShop:
				self.wndIkashopSearchShop.Destroy()
				self.wndIkashopSearchShop = None
			if app.EXTEND_IKASHOP_ULTIMATE:
				if self.wndIkashopShopSkin:
					self.wndIkashopShopSkin.Destroy()
					self.wndIkashopShopSkin = None
		if self.wndCubeResult:
			self.wndCubeResult.Destroy()

		if self.wndMessenger:
			self.wndMessenger.Destroy()

		if self.wndGuild:
			self.wndGuild.Destroy()

		if self.privateShopBuilder:
			self.privateShopBuilder.Destroy()

		#if self.wndChangerWindow:
		#	self.wndChangerWindow.Destroy()

		if app.ENABLE_SWITCHBOT:
			if self.wndSwitchbot:
				self.wndSwitchbot.Destroy()

		if self.dlgRefineNew:
			self.dlgRefineNew.Destroy()

		if self.dlgMinigameBnw:
			self.dlgMinigameBnw.Destroy()

		if self.dlgAutohunt:
			self.dlgAutohunt.Destroy()

		if self.wndGuildBuilding:
			self.wndGuildBuilding.Destroy()

		if app.BL_TRANSMUTATION_SYSTEM:
			if self.wndChangeLook:
				del self.wndChangeLook

		if app.ENABLE_VOICE_CHAT:
			if self.wndVoiceChatConfig:
				self.wndVoiceChatConfig.Hide()
				self.wndVoiceChatConfig.Destroy()
				del self.wndVoiceChatConfig

			if self.wndVoiceChatOverlay:
				self.wndVoiceChatOverlay.Hide()
				self.wndVoiceChatOverlay.Destroy()
				del self.wndVoiceChatOverlay

		if app.ENABLE_GAME_OPTION_ESCAPE:
			if self.wndEscapePopup:
				self.wndEscapePopup.Destroy()
				del self.wndEscapePopup

		if self.wndGameButton:
			self.wndGameButton.Destroy()

		if app.__BL_CHEST_DROP_INFO__:
			if self.wndChestDropInfo:
				del self.wndChestDropInfo

		if app.__BL_PICK_FILTER__:
			if self.wndPickUpFilter:
				self.wndPickUpFilter.Destroy()
				del self.wndPickUpFilter

		if app.ENABLE_AURA_SYSTEM:
			if self.wndAura:
				self.wndAura.Destroy()
			del self.wndAura

		# ITEM_MALL
		if self.mallPageDlg:
			self.mallPageDlg.Destroy()
		if app.ENABLE_GEM_SYSTEM:
			if self.dlgGemShop:
				self.dlgGemShop.Destroy()
				
			if self.wndItemSelectEx:
				self.wndItemSelectEx.Destroy()
		# END_OF_ITEM_MALL
		if app.BL_67_ATTR:
			if self.wndAttr67Add:
				del self.wndAttr67Add
		if app.ENABLE_CUBE_RENEWAL_WORLDARD:
			if self.wndCubeRenewal:
				self.wndCubeRenewal.Destroy()
				self.wndCubeRenewal.Close()
		# ACCESSORY_REFINE_ADD_METIN_STONE
		if self.wndItemSelect:
			self.wndItemSelect.Destroy()
		if app.ENABLE_PARTY_MATCH:
			if self.wndPartyMatchWindow:
				self.wndPartyMatchWindow.Destroy()
				del self.wndPartyMatchWindow
		# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE

		if app.ENABLE_SHOP_SEARCH_SYSTEM:
			if self.wndPrivateShopSearch:
				self.wndPrivateShopSearch.Hide()
				self.wndPrivateShopSearch.Destroy()
				del self.wndPrivateShopSearch
				self.wndPrivateShopSearch=0

		if app.ENABLE_SKILLBOOK_COMB_SYSTEM:
			self.wndSkillBookCombination.Destroy()
			del self.wndSkillBookCombination

		if app.ENABLE_OFFLINESHOP_SYSTEM:
			if self.dlgOfflineShop:
				self.dlgOfflineShop.Hide()
				self.dlgOfflineShop.Destroy()
				del self.dlgOfflineShop

			if self.dlgOfflineShopPanel:
				self.dlgOfflineShopPanel.Hide()
				self.dlgOfflineShopPanel.Destroy()
				del self.dlgOfflineShopPanel

			if self.offlineShopBuilder:
				self.offlineShopBuilder.Hide()
				self.offlineShopBuilder.Destroy()
				del self.offlineShopBuilder

		if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR:
			if self.wndExpandedMoneyTaskBar:
				self.wndExpandedMoneyTaskBar.Destroy()

		if app.ENABLE_12ZI:
			if self.wndBead:
				self.wndBead.Hide()
				self.wndBead.Destroy()
				del self.wndBead

			if self.wnd12ziTimer:
				self.wnd12ziTimer.Hide()
				self.wnd12ziTimer.Destroy()
				del self.wnd12ziTimer

			if self.wnd12ziReward:
				self.wnd12ziReward.Hide()
				self.wnd12ziReward.Destroy()
				del self.wnd12ziReward
		if app.ELEMENT_SPELL_WORLDARD:
			if self.dlgElementSpell:
				self.dlgElementSpell.Destroy()

			if self.dlgElementSpellChange:
				self.dlgElementSpellChange.Destroy()

			del self.dlgElementSpell
			del self.dlgElementSpellChange
		self.wndChatLog.Destroy()
		for btn in self.questButtonList:
			btn.SetEvent(0)
		for btn in self.whisperButtonList:
			btn.SetEvent(0)
		for dlg in self.whisperDialogDict.itervalues():
			dlg.Destroy()
		for brd in self.guildScoreBoardDict.itervalues():
			brd.Destroy()
		for dlg in self.equipmentDialogDict.itervalues():
			dlg.Destroy()

		# ITEM_MALL
		del self.mallPageDlg
		# END_OF_ITEM_MALL
		if app.ENABLE_FISHING_TIMER:
			del self.fishingTimerDict
		del self.wndGuild
		del self.wndMessenger
		del self.wndUICurtain
		del self.wndChat
		del self.wndTaskBar
		if self.wndExpandedTaskBar:
			del self.wndExpandedTaskBar
		if app.ENABLE_CUBE_RENEWAL_WORLDARD:
			del self.wndCubeRenewal
		del self.wndEnergyBar
		del self.wndCharacter
		del self.wndInventory
		if self.wndDragonSoul:
			del self.wndDragonSoul
		if self.wndDragonSoulRefine:
			del self.wndDragonSoulRefine
		if app.ENABLE_SPECIAL_STORAGE:
			if self.wndSpecialStorage:
				del self.wndSpecialStorage
		if app.BL_MAILBOX:
			if self.mail_box:
				self.mail_box.Destroy()
				del self.mail_box
		del self.dlgExchange
		del self.dlgPointReset
		del self.dlgShop
		del self.dlgRestart
		del self.dlgSystem
		del self.dlgPassword
		del self.hyperlinkItemTooltip
		del self.tooltipItem
		del self.tooltipSkill
		del self.wndMiniMap
		del self.wndSafebox
		del self.wndMall
		del self.wndParty
		del self.wndHelp
		if app.ENABLE_MELEY_LAIR_DUNGEON:
			del self.wndMeleyRanking
		if app.ENABLE_OKEY_EVENT_SYSTEM:
			#del self.wndCardsInfo
			del self.wndCards
			#del self.wndCardsIcon
		del self.wndCube
		del self.wndCubeResult
		del self.privateShopBuilder
		del self.inputDialog
		del self.wndChatLog
		del self.dlgRefineNew
		del self.dlgMinigameBnw
		del self.dlgAutohunt
		del self.wndGuildBuilding
		del self.wndGameButton
		del self.tipBoard
		del self.bigBoard
		del self.wndItemSelect
		if app.__BL_OFFICIAL_LOOT_FILTER__:
			if self.wndLootFilter:
				del self.wndLootFilter
		if app.ENABLE_GEM_SYSTEM:
			if self.wndItemSelectEx:
				del self.wndItemSelectEx
			if self.dlgGemShop:
				del self.dlgGemShop
		if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR:
			if self.wndExpandedMoneyTaskBar:
				del self.wndExpandedMoneyTaskBar
		if app.ENABLE_12ZI:
			del self.missionBoard
		if app.ENABLE_ACCE_COSTUME_SYSTEM:
			del self.wndAcceCombine
			del self.wndAcceAbsorption
		if app.ENABLE_MINI_GAME:
			if self.wndMiniGame:
				self.wndMiniGame.Destroy()
				del self.wndMiniGame
		if app.ENABLE_MESSENGER_RENEWAL:
			if self.wndCommunity:
				self.wndCommunity.Destroy()
				del self.wndCommunity
		#del self.wndChangerWindow
		if app.ENABLE_SWITCHBOT:
			del self.wndSwitchbot	

		self.questButtonList = []
		self.whisperButtonList = []
		self.whisperDialogDict = {}
		self.privateShopAdvertisementBoardDict = {}
		self.guildScoreBoardDict = {}
		self.equipmentDialogDict = {}
		if app.ENABLE_MINI_GAME_YUTNORI:
			if self.yutNoriGame:
				self.yutNoriGame.Destroy()
				self.yutNoriGame = None
		uiChat.DestroyChatInputSetWindow()

	## Skill
	def OnUseSkill(self, slotIndex, coolTime):
		self.wndCharacter.OnUseSkill(slotIndex, coolTime)
		self.wndTaskBar.OnUseSkill(slotIndex, coolTime)
		self.wndGuild.OnUseSkill(slotIndex, coolTime)

	def OnActivateSkill(self, slotIndex):
		self.wndCharacter.OnActivateSkill(slotIndex)
		self.wndTaskBar.OnActivateSkill(slotIndex)

	def OnDeactivateSkill(self, slotIndex):
		self.wndCharacter.OnDeactivateSkill(slotIndex)
		self.wndTaskBar.OnDeactivateSkill(slotIndex)

	def OnChangeCurrentSkill(self, skillSlotNumber):
		self.wndTaskBar.OnChangeCurrentSkill(skillSlotNumber)

	def SelectMouseButtonEvent(self, dir, event):
		self.wndTaskBar.SelectMouseButtonEvent(dir, event)

	if app.BL_67_ATTR:
		def OpenAttr67AddDlg(self):
			if self.wndAttr67Add:
				self.wndAttr67Add.Show()


	## Refresh
	## Refresh
	def RefreshAlignment(self):
		self.wndCharacter.RefreshAlignment()
		if app.ENABLE_MESSENGER_RENEWAL and self.wndCommunity:
			self.wndCommunity.RefreshAlignment()

	def RefreshStatus(self):
		self.wndTaskBar.RefreshStatus()
		self.wndCharacter.RefreshStatus()
		self.wndInventory.RefreshStatus()
		if self.wndEnergyBar:
			self.wndEnergyBar.RefreshStatus()
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.RefreshStatus()

	def RefreshStamina(self):
		self.wndTaskBar.RefreshStamina()

	def RefreshSkill(self):
		self.wndCharacter.RefreshSkill()
		self.wndTaskBar.RefreshSkill()

	def RefreshInventory(self):
		self.wndTaskBar.RefreshQuickSlot()
		self.wndInventory.RefreshItemSlot()
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.RefreshItemSlot()
		if app.ENABLE_SPECIAL_STORAGE:
			self.wndSpecialStorage.RefreshItemSlot()
		#if constInfo.IS_BONUS_CHANGER:
		#	self.UpdateBonusChanger()
		if app.BL_TRANSMUTATION_SYSTEM:
			if player.GetChangeLookWindowOpen() == 1:
				self.wndChangeLook.RefreshChangeLookWindow()
		if app.ENABLE_AURA_SYSTEM:
			if player.IsAuraRefineWindowOpen():
				if self.wndAura and self.wndAura.IsShow():
					self.wndAura.RefreshAuraWindow()

	def RefreshCharacter(self):
		self.wndCharacter.RefreshCharacter()
		self.wndTaskBar.RefreshQuickSlot()

	if not app.ENABLE_QUEST_RENEWAL:
		def RefreshQuest(self):
			self.wndCharacter.RefreshQuest()

	def RefreshSafebox(self):
		self.wndSafebox.RefreshSafebox()

	# ITEM_MALL
	def RefreshMall(self):
		self.wndMall.RefreshMall()

	def OpenItemMall(self):
		if not self.mallPageDlg:
			self.mallPageDlg = uiShop.MallPageDialog()

		self.mallPageDlg.Open()
	# END_OF_ITEM_MALL

	def RefreshMessenger(self):
		if app.ENABLE_MESSENGER_RENEWAL and self.wndCommunity:
			self.wndCommunity.RefreshMessenger()
		elif self.wndMessenger:
			self.wndMessenger.RefreshMessenger()

	def RefreshGuildInfoPage(self):
		self.wndGuild.RefreshGuildInfoPage()

	def RefreshGuildBoardPage(self):
		self.wndGuild.RefreshGuildBoardPage()

	def RefreshGuildMemberPage(self):
		self.wndGuild.RefreshGuildMemberPage()

	def RefreshGuildMemberPageGradeComboBox(self):
		self.wndGuild.RefreshGuildMemberPageGradeComboBox()

	def RefreshGuildSkillPage(self):
		self.wndGuild.RefreshGuildSkillPage()

	def RefreshGuildGradePage(self):
		self.wndGuild.RefreshGuildGradePage()

	def DeleteGuild(self):
		if app.ENABLE_MESSENGER_RENEWAL and self.wndCommunity:
			self.wndCommunity.ClearGuildMember()
		if self.wndMessenger:
			self.wndMessenger.ClearGuildMember()
		self.wndGuild.DeleteGuild()

	def OnBlockMode(self, mode):
		self.dlgSystem.OnBlockMode(mode)
		if app.ENABLE_MESSENGER_RENEWAL and self.wndCommunity:
			self.wndCommunity.OnBlockMode(mode)

	## Calling Functions
	# PointReset
	def OpenPointResetDialog(self):
		self.dlgPointReset.Show()
		self.dlgPointReset.SetTop()

	def ClosePointResetDialog(self):
		self.dlgPointReset.Close()

	# Shop
	if (app.WJ_COMBAT_ZONE):
		def OpenShopDialog(self, vid, points, curLimit, maxLimit):
			self.wndInventory.Show()
			self.wndInventory.SetTop()
			self.dlgShop.Open(vid, points, curLimit, maxLimit)
			self.dlgShop.SetTop()
	else:
		def OpenShopDialog(self, vid):
			self.wndInventory.Show()
			self.wndInventory.SetTop()
			self.dlgShop.Open(vid)
			self.dlgShop.SetTop()

	def CloseShopDialog(self):
		self.dlgShop.Close()

	def RefreshShopDialog(self):
		self.dlgShop.Refresh()

	if app.ENABLE_GEM_SYSTEM:
		def OpenGemShop(self):
			self.dlgGemShop.Open()
			
		def CloseGemShop(self):
			self.dlgGemShop.Close()
				
		def RefreshGemShop(self):
			self.dlgGemShop.RefreshGemShop()
			
		def BINARY_OpenSelectItemExWindow(self):
			self.wndItemSelectEx.Open()
	## Quest
	def OpenCharacterWindowQuestPage(self):
		self.wndCharacter.Show()
		self.wndCharacter.SetState("QUEST")

	def OpenQuestWindow(self, skin, idx):

		wnds = ()

		q = uiQuest.QuestDialog(skin, idx)
		q.SetWindowName("QuestWindow" + str(idx))
		q.Show()
		if skin:
			q.Lock()
			wnds = self.__HideWindows()

			# UNKNOWN_UPDATE
			q.AddOnDoneEvent(lambda tmp_self, args=wnds: self.__ShowWindows(args))
			# END_OF_UNKNOWN_UPDATE

		if skin:
			q.AddOnCloseEvent(q.Unlock)
		q.AddOnCloseEvent(lambda key = self.wndQuestWindowNewKey:ui.__mem_func__(self.RemoveQuestDialog)(key))
		self.wndQuestWindow[self.wndQuestWindowNewKey] = q

		self.wndQuestWindowNewKey = self.wndQuestWindowNewKey + 1

		# END_OF_UNKNOWN_UPDATE

	def RemoveQuestDialog(self, key):
		del self.wndQuestWindow[key]

	## Exchange
	def StartExchange(self):
		self.dlgExchange.OpenDialog()
		self.dlgExchange.Refresh()

	def EndExchange(self):
		self.dlgExchange.CloseDialog()

	def RefreshExchange(self):
		self.dlgExchange.Refresh()

	if app.WJ_ENABLE_TRADABLE_ICON:
		def CantTradableItemExchange(self, dstSlotIndex, srcSlotIndex):
			self.dlgExchange.CantTradableItem(dstSlotIndex, srcSlotIndex)

	## Party
	def AddPartyMember(self, pid, name):
		self.wndParty.AddPartyMember(pid, name)

		self.__ArrangeQuestButton()

	def UpdatePartyMemberInfo(self, pid):
		self.wndParty.UpdatePartyMemberInfo(pid)

	def RemovePartyMember(self, pid):
		self.wndParty.RemovePartyMember(pid)

		self.__ArrangeQuestButton()

	def LinkPartyMember(self, pid, vid):
		self.wndParty.LinkPartyMember(pid, vid)

	def UnlinkPartyMember(self, pid):
		self.wndParty.UnlinkPartyMember(pid)

	def UnlinkAllPartyMember(self):
		self.wndParty.UnlinkAllPartyMember()

	def ExitParty(self):
		self.wndParty.ExitParty()

		self.__ArrangeQuestButton()

	def PartyHealReady(self):
		self.wndParty.PartyHealReady()

	def ChangePartyParameter(self, distributionMode):
		self.wndParty.ChangePartyParameter(distributionMode)

	if app.__BL_OFFICIAL_LOOT_FILTER__:
		def OpenLootingSystemWindow(self):
			if self.wndLootFilter:
				self.wndLootFilter.Open()

		def LootingSystemProcess(self):
			if self.wndLootFilter:
				self.wndLootFilter.LootingSystemProcess()

	## Safebox
	def AskSafeboxPassword(self):
		if self.wndSafebox.IsShow():
			return

		# SAFEBOX_PASSWORD
		self.dlgPassword.SetTitle(localeInfo.PASSWORD_TITLE)
		self.dlgPassword.SetSendMessage("/safebox_password ")
		# END_OF_SAFEBOX_PASSWORD

		self.dlgPassword.ShowDialog()

	def OpenSafeboxWindow(self, size):
		self.dlgPassword.CloseDialog()
		self.wndSafebox.ShowWindow(size)

	def RefreshSafeboxMoney(self):
		self.wndSafebox.RefreshSafeboxMoney()

	def CommandCloseSafebox(self):
		self.wndSafebox.CommandCloseSafebox()

	if app.ENABLE_SKILLBOOK_COMB_SYSTEM:
		def OpenSkillbookCombinationDialog(self):
			if self.wndSkillBookCombination.IsShow():
				return

			if self.privateShopBuilder.IsShow():
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.COMB_NOTICE_NOT_OPEN)
				return

			# Open the inventory if it isn't already open
			if not self.wndInventory.IsShow():
				self.wndInventory.Show()

			# Initialize the combination UI
			self.wndSkillBookCombination.Open()
			
			# THIS line was missing: Make the window visible on the screen!
			self.wndSkillBookCombination.Show()
	# ITEM_MALL
	if app.ELEMENT_SPELL_WORLDARD:
		def ElementsSpellOpen(self,itemPos, func, cost, grade_add):
			self.dlgElementSpell.Open(itemPos, func, cost, grade_add)

		def ElementsSpellChangeOpen(self, itemPos, cost):
			self.dlgElementSpellChange.Open(itemPos, cost)

	def AskMallPassword(self):
		if self.wndMall.IsShow():
			return
		self.dlgPassword.SetTitle(localeInfo.MALL_PASSWORD_TITLE)
		self.dlgPassword.SetSendMessage("/mall_password ")
		self.dlgPassword.ShowDialog()

	def OpenMallWindow(self, size):
		self.dlgPassword.CloseDialog()
		self.wndMall.ShowWindow(size)

	def CommandCloseMall(self):
		self.wndMall.CommandCloseMall()
	# END_OF_ITEM_MALL

	## Guild
	def OnStartGuildWar(self, guildSelf, guildOpp):
		self.wndGuild.OnStartGuildWar(guildSelf, guildOpp)

		guildWarScoreBoard = uiGuild.GuildWarScoreBoard()
		guildWarScoreBoard.Open(guildSelf, guildOpp)
		guildWarScoreBoard.Show()
		self.guildScoreBoardDict[uiGuild.GetGVGKey(guildSelf, guildOpp)] = guildWarScoreBoard

	def OnEndGuildWar(self, guildSelf, guildOpp):
		self.wndGuild.OnEndGuildWar(guildSelf, guildOpp)

		key = uiGuild.GetGVGKey(guildSelf, guildOpp)

		if not self.guildScoreBoardDict.has_key(key):
			return

		self.guildScoreBoardDict[key].Destroy()
		del self.guildScoreBoardDict[key]

	# GUILDWAR_MEMBER_COUNT
	def UpdateMemberCount(self, gulidID1, memberCount1, guildID2, memberCount2):
		key = uiGuild.GetGVGKey(gulidID1, guildID2)

		if not self.guildScoreBoardDict.has_key(key):
			return

		self.guildScoreBoardDict[key].UpdateMemberCount(gulidID1, memberCount1, guildID2, memberCount2)
	# END_OF_GUILDWAR_MEMBER_COUNT

	def OnRecvGuildWarPoint(self, gainGuildID, opponentGuildID, point):
		key = uiGuild.GetGVGKey(gainGuildID, opponentGuildID)
		if not self.guildScoreBoardDict.has_key(key):
			return

		guildBoard = self.guildScoreBoardDict[key]
		guildBoard.SetScore(gainGuildID, opponentGuildID, point)

	## PK Mode
	def OnChangePKMode(self):
		self.wndCharacter.RefreshAlignment()
		self.dlgSystem.OnChangePKMode()

	## Refine
	def OpenRefineDialog(self, targetItemPos, nextGradeItemVnum, cost, prob, type):
		self.dlgRefineNew.Open(targetItemPos, nextGradeItemVnum, cost, prob, type)

	def AppendMaterialToRefineDialog(self, vnum, count):
		self.dlgRefineNew.AppendMaterial(vnum, count)

	def MinigameBnwOpen(self):
		self.dlgMinigameBnw.Open()

	def MinigameBnwStart(self):
		self.dlgMinigameBnw.Start()

	def MinigameBnwSetResult(self, result, playerPoints, enemyPoints):
		self.dlgMinigameBnw.SetResult(result, playerPoints, enemyPoints)

	def MinigameBnwRankClear(self):
		if self.dlgMinigameBnw:
			self.dlgMinigameBnw.RankingClear()

	def MinigameBnwRankAdd(self, rank, name, donations):
		if self.dlgMinigameBnw:
			self.dlgMinigameBnw.RankingAdd(rank, name, donations)

	def MinigameBnwRankMy(self, myRank, myDonations):
		if self.dlgMinigameBnw:
			self.dlgMinigameBnw.RankingSetMy(myRank, myDonations)

	def MinigameBnwRankRefresh(self):
		if self.dlgMinigameBnw:
			self.dlgMinigameBnw.RankingRefresh()

	def MinigameBnwDonateError(self):
		if self.dlgMinigameBnw:
			self.dlgMinigameBnw.OnDonateError()

	def MinigameBnwSetEnemyColor(self, color):
		if self.dlgMinigameBnw:
			self.dlgMinigameBnw.SetEnemyCardColor(color)

	def SetBnwEventStatus(self, isEnable):
		if isEnable:
			if 4 not in self.miniGameList:
				self.miniGameList.append(4)
		else:
			if 4 in self.miniGameList:
				self.miniGameList.remove(4)
		self.IntegrationEventBanner()

	def OpenAutohuntWindow(self):
		if self.dlgAutohunt.IsShow():
			self.dlgAutohunt.Hide()				
		else:
			self.dlgAutohunt.Open()

	def AutohuntRemoveSkillSlot(self, slot):
		self.dlgAutohunt.AutohuntRemoveSkillSlot(slot)

	def AutohuntRemoveItemSlot(self, slot):
		self.dlgAutohunt.AutohuntRemoveItemSlot(slot)

	if app.ENABLE_SHIP_DEFENSE:
		def SetAllianceTargetBoard(self, targetBoard):
			self.uiAllianceTargetBoard = targetBoard

	## Show & Hide
	def ShowDefaultWindows(self):
		self.wndTaskBar.Show()
		self.wndMiniMap.Show()
		self.wndMiniMap.ShowMiniMap()
		if app.ENABLE_12ZI:
			if self.wndBead:
				self.wndBead.Show()
		if self.wndEnergyBar:
			self.wndEnergyBar.Show()
		if app.ENABLE_MINI_GAME:
			if self.wndMiniGame:
				self.wndMiniGame.ShowMiniGameDialog()

	def ShowAllWindows(self):
		self.wndTaskBar.Show()
		self.wndCharacter.Show()
		self.wndInventory.Show()
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.Show()
			self.wndDragonSoulRefine.Show()
		self.wndChat.Show()
		self.wndMiniMap.Show()
		if app.ENABLE_12ZI:
			if self.wndBead:
				self.wndBead.Show()
			if self.wnd12ziTimer:
				self.wnd12ziTimer.Show()
			if self.wnd12ziReward:
				self.wnd12ziReward.Show()
		if self.wndEnergyBar:
			self.wndEnergyBar.Show()
		if self.wndExpandedTaskBar:
			self.wndExpandedTaskBar.Show()
			self.wndExpandedTaskBar.SetTop()
		if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR:
			if self.wndExpandedMoneyTaskBar:
				self.wndExpandedMoneyTaskBar.Show()
				self.wndExpandedMoneyTaskBar.SetTop()
	def HideAllWindows(self):
		if self.wndTaskBar:
			self.wndTaskBar.Hide()

		if self.wndEnergyBar:
			self.wndEnergyBar.Hide()

		if self.wndCharacter:
			self.wndCharacter.Hide()

		if self.wndInventory:
			self.wndInventory.Hide()

		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.Hide()
			self.wndDragonSoulRefine.Hide()

		if app.ENABLE_AURA_SYSTEM:
			if self.wndAura:
				self.wndAura.Hide()


		if app.ENABLE_12ZI:
			if self.wndBead:
				self.wndBead.Hide()
			if self.wnd12ziTimer:
				self.wnd12ziTimer.Hide()
			if self.wnd12ziReward:
				self.wnd12ziReward.Hide()

		if app.ENABLE_SHIP_DEFENSE:
			if self.uiAllianceTargetBoard:
				self.uiAllianceTargetBoard.Hide()

		if self.wndWorldBoss:
			self.wndWorldBoss.Hide()

		if self.wndReaperBoss:
			self.wndReaperBoss.Hide()

		if self.wndChat:
			self.wndChat.Hide()

		if self.wndMiniMap:
			self.wndMiniMap.Hide()

		if self.wndMessenger:
			self.wndMessenger.Hide()

		if self.wndGuild:
			self.wndGuild.Hide()

		if app.ENABLE_FISHING_TIMER:
			for wnd in self.fishingTimerDict.itervalues():
				wnd.Hide()

		if app.ENABLE_SKILLBOOK_COMB_SYSTEM:
			if self.wndSkillBookCombination:
				self.wndSkillBookCombination.Hide()

		if app.__BL_PICK_FILTER__:
			if self.wndPickUpFilter:
				self.wndPickUpFilter.Hide()

		if self.wndExpandedTaskBar:
			self.wndExpandedTaskBar.Hide()
		if app.ENABLE_PARTY_MATCH:
			if self.wndPartyMatchWindow:
				self.wndPartyMatchWindow.Hide()
		if app.__BL_CHEST_DROP_INFO__:
			if self.wndChestDropInfo:
				self.wndChestDropInfo.Hide()

		if app.ENABLE_MINI_GAME:
			if self.wndMiniGame:
				self.wndMiniGame.HideMiniGameDialog()

		if app.BL_MAILBOX:
			if self.mail_box:
				self.mail_box.Hide()

		if app.ENABLE_MESSENGER_RENEWAL:
			if self.wndCommunity:
				self.wndCommunity.Hide()

		if app.ENABLE_SWITCHBOT:
			if self.wndSwitchbot:
				self.wndSwitchbot.Hide()

		if app.ENABLE_MOVE_CHANNEL and self.wndMoveChannel:
			self.wndMoveChannel.Hide()

		if app.ENABLE_WON_EXCHANGE_WINDOW:
			self.wndWonExchange.Hide()
		if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR:
			if self.wndExpandedMoneyTaskBar:
				self.wndExpandedMoneyTaskBar.Hide()
	def ShowMouseImage(self):
		self.wndTaskBar.ShowMouseImage()

	def HideMouseImage(self):
		self.wndTaskBar.HideMouseImage()

	def ToggleChat(self):
		if True == self.wndChat.IsEditMode():
			self.wndChat.CloseChat()
		else:
			if self.wndWeb and self.wndWeb.IsShow():
				pass
			else:
				self.wndChat.OpenChat()

	def IsOpenChat(self):
		return self.wndChat.IsEditMode()

	def SetChatFocus(self):
		self.wndChat.SetChatFocus()

	def OpenRestartDialog(self):
		self.dlgRestart.OpenDialog()
		self.dlgRestart.SetTop()

	def CloseRestartDialog(self):
		self.dlgRestart.Close()

	def ToggleSystemDialog(self):
		if False == self.dlgSystem.IsShow():
			self.dlgSystem.OpenDialog()
			self.dlgSystem.SetTop()
		else:
			self.dlgSystem.Close()

	def OpenSystemDialog(self):
		self.dlgSystem.OpenDialog()
		self.dlgSystem.SetTop()

	def ToggleMessenger(self):
		if self.wndMessenger.IsShow():
			self.wndMessenger.Hide()
		if app.ENABLE_MESSENGER_RENEWAL:
			self.ToggleCommunity()
			return
		else:
			self.wndMessenger.SetTop()
			self.wndMessenger.Show()

	def ToggleMiniMap(self):
		if app.IsPressed(app.DIK_LSHIFT) or app.IsPressed(app.DIK_RSHIFT):
			if False == self.wndMiniMap.isShowMiniMap():
				self.wndMiniMap.ShowMiniMap()
				self.wndMiniMap.SetTop()
			else:
				self.wndMiniMap.HideMiniMap()

		else:
			self.wndMiniMap.ToggleAtlasWindow()

	def PressMKey(self):
		if app.IsPressed(app.DIK_LALT) or app.IsPressed(app.DIK_RALT):
			self.ToggleMessenger()

		else:
			self.ToggleMiniMap()

	def SetMapName(self, mapName):
		self.wndMiniMap.SetMapName(mapName)

	def MiniMapScaleUp(self):
		self.wndMiniMap.ScaleUp()

	def MiniMapScaleDown(self):
		self.wndMiniMap.ScaleDown()

	def ToggleCharacterWindow(self, state):
		if False == player.IsObserverMode():
			if False == self.wndCharacter.IsShow():
				self.OpenCharacterWindowWithState(state)
			else:
				if state == self.wndCharacter.GetState():
					self.wndCharacter.OverOutItem()
					self.wndCharacter.Hide()
				else:
					self.wndCharacter.SetState(state)

	def OpenCharacterWindowWithState(self, state):
		if False == player.IsObserverMode():
			self.wndCharacter.SetState(state)
			self.wndCharacter.Show()
			self.wndCharacter.SetTop()

	def ToggleCharacterWindowStatusPage(self):
		self.ToggleCharacterWindow("STATUS")

	if app.BL_KILL_BAR:
		def AddKillInfo(self, killer, victim, killer_race, victim_race, weapon_type):
			self.wndMiniMap.AddKillInfo(killer, victim, killer_race, victim_race, weapon_type)

	def __PressF8Key(self):
		self.interface.ToggleIkashopSearchShopBoard()

	def __PressYKey(self):
		self.interface.ToggleIkashopBusinessBoard()

	def ToggleInventoryWindow(self):
		if False == player.IsObserverMode():
			if False == self.wndInventory.IsShow():
				self.wndInventory.Show()
				self.wndInventory.SetTop()
			else:
				self.wndInventory.OverOutItem()
				self.wndInventory.Close()

	def TogglePetMain(self):
		if FALSE == player.IsObserverMode():
			if FALSE == self.wndExpandedTaskBar.IsShow():
				self.wndExpandedTaskBar.Show()
				self.wndExpandedTaskBar.SetTop()
			else:
				self.wndExpandedTaskBar.Close()
		net.SendChatPacket("/gift")

	def ToggleExpandedButton(self):
		if False == player.IsObserverMode():
			if False == self.wndExpandedTaskBar.IsShow():
				self.wndExpandedTaskBar.Show()
				self.wndExpandedTaskBar.SetTop()
			else:
				self.wndExpandedTaskBar.Close()
	if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR:
		def ToggleExpandedMoneyButton(self):
			if False == self.wndExpandedMoneyTaskBar.IsShow():
				self.wndExpandedMoneyTaskBar.Show()
				self.wndExpandedMoneyTaskBar.SetTop()
			else:
				self.wndExpandedMoneyTaskBar.Close()
	if app.BL_TRANSMUTATION_SYSTEM:
		def IsShowDlgQuestionWindow(self):
			if self.wndInventory.IsDlgQuestionShow():
				return True
			else:
				return False
		
		def CloseDlgQuestionWindow(self):
			if self.wndInventory.IsDlgQuestionShow():
				self.wndInventory.CancelDlgQuestion()

	def DragonSoulActivate(self, deck):
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.ActivateDragonSoulByExtern(deck)

	if app.ENABLE_DS_SET:
		def DragonSoulSetGrade(self, grade):
			self.wndDragonSoul.SetDSSetGrade(grade)

	def DragonSoulDeactivate(self):
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoul.DeactivateDragonSoul()

	def Highligt_Item(self, inven_type, inven_pos):
		if player.DRAGON_SOUL_INVENTORY == inven_type:
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				self.wndDragonSoul.HighlightSlot(inven_pos)

		elif app.ENABLE_HIGHLIGHT_NEW_ITEM and player.SLOT_TYPE_INVENTORY == inven_type:
			self.wndInventory.HighlightSlot(inven_pos)
			
		elif app.ENABLE_SPECIAL_STORAGE and inven_type in (player.UPGRADE_INVENTORY, player.BOOK_INVENTORY, player.STONE_INVENTORY, player.CHEST_INVENTORY):
			self.HighlightSpecialStorageItem(inven_type, inven_pos)


	def DragonSoulGiveQuilification(self):
		self.DRAGON_SOUL_IS_QUALIFIED = True
		if self.wndExpandedTaskBar:
			self.wndExpandedTaskBar.SetToolTipText(uiTaskBar.ExpandedTaskBar.BUTTON_DRAGON_SOUL, uiScriptLocale.TASKBAR_DRAGON_SOUL)

	def ToggleDragonSoulWindow(self):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if False == self.wndDragonSoul.IsShow():
					# Mobile: the window can be opened and looked at before the quest is done; activating
					# the stones is still refused there (uimobiledragonsoul.py) and by the server.
					if self.DRAGON_SOUL_IS_QUALIFIED or getattr(app, "ENABLE_OPENGL", 0):
						self.wndDragonSoul.Show()
					else:
						try:
							self.wndPopupDialog.SetText(localeInfo.DRAGON_SOUL_UNQUALIFIED)
							self.wndPopupDialog.Open()
						except:
							self.wndPopupDialog = uiCommon.PopupDialog()
							self.wndPopupDialog.SetText(localeInfo.DRAGON_SOUL_UNQUALIFIED)
							self.wndPopupDialog.Open()
				else:
					self.wndDragonSoul.Close()

	def ToggleDragonSoulWindowWithNoInfo(self):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if False == self.wndDragonSoul.IsShow():
					if self.DRAGON_SOUL_IS_QUALIFIED or getattr(app, "ENABLE_OPENGL", 0):
						self.wndDragonSoul.Show()
				else:
					self.wndDragonSoul.Close()

	if app.ENABLE_SPECIAL_STORAGE:
		def ToggleSpecialStorageWindow(self):
			if False == player.IsObserverMode():
				if False == self.wndSpecialStorage.IsShow():
					self.wndSpecialStorage.Show()
				else:
					self.wndSpecialStorage.Close()

	def FailDragonSoulRefine(self, reason, inven_type, inven_pos):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if True == self.wndDragonSoulRefine.IsShow():
					self.wndDragonSoulRefine.RefineFail(reason, inven_type, inven_pos)

	def SucceedDragonSoulRefine(self, inven_type, inven_pos):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if True == self.wndDragonSoulRefine.IsShow():
					self.wndDragonSoulRefine.RefineSucceed(inven_type, inven_pos)

	if app.ENABLE_DS_CHANGE_ATTR:
		def OpenDragonSoulRefineWindow(self, type):
			if False == player.IsObserverMode():
				if app.ENABLE_DRAGON_SOUL_SYSTEM:
					if False == self.wndDragonSoulRefine.IsShow():
						self.wndDragonSoulRefine.SetWindowType(type)
						self.wndDragonSoulRefine.Show()
						if None != self.wndDragonSoul:
							if False == self.wndDragonSoul.IsShow():
								self.wndDragonSoul.Show()
	else:
		def OpenDragonSoulRefineWindow(self):
			if False == player.IsObserverMode():
				if app.ENABLE_DRAGON_SOUL_SYSTEM:
					if False == self.wndDragonSoulRefine.IsShow():
						self.wndDragonSoulRefine.Show()
						if None != self.wndDragonSoul:
							if False == self.wndDragonSoul.IsShow():
								self.wndDragonSoul.Show()

	def CloseDragonSoulRefineWindow(self):
		if False == player.IsObserverMode():
			if app.ENABLE_DRAGON_SOUL_SYSTEM:
				if True == self.wndDragonSoulRefine.IsShow():
					self.wndDragonSoulRefine.Close()


	def ToggleGuildWindow(self):
		if not self.wndGuild.IsShow():
			if self.wndGuild.CanOpen():
				self.wndGuild.Open()
			else:
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.GUILD_YOU_DO_NOT_JOIN)
		else:
			self.wndGuild.OverOutItem()
			self.wndGuild.Hide()

	def ToggleChatLogWindow(self):
		if self.wndChatLog.IsShow():
			self.wndChatLog.Hide()
		else:
			self.wndChatLog.Show()

	if app.ENABLE_SWITCHBOT:
		def ToggleSwitchbotWindow(self):
			if self.wndSwitchbot.IsShow():
				self.wndSwitchbot.Close()
			else:
				self.wndSwitchbot.Open()
				
		def RefreshSwitchbotWindow(self):
			if self.wndSwitchbot and self.wndSwitchbot.IsShow():
				self.wndSwitchbot.RefreshSwitchbotWindow()

		def RefreshSwitchbotItem(self, slot):
			if self.wndSwitchbot and self.wndSwitchbot.IsShow():
				self.wndSwitchbot.RefreshSwitchbotItem(slot)

	def CheckGameButton(self):
		if self.wndGameButton:
			self.wndGameButton.CheckGameButton()

	def OnResizeScreen(self):
		if hasattr(self, "wndUICurtain") and self.wndUICurtain:
			self.wndUICurtain.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())

		if self.wndGameButton:
			self.wndGameButton.Hide()
			self.wndGameButton.Destroy()
			self.wndGameButton = None
		self.__MakeGameButtonWindow()
		self.CheckGameButton()

		self.__ArrangeQuestButton()
		self.__ArrangeWhisperButton()

	def __OnClickStatusPlusButton(self):
		self.ToggleCharacterWindow("STATUS")

	def __OnClickSkillPlusButton(self):
		self.ToggleCharacterWindow("SKILL")

	def __OnClickQuestButton(self):
		self.ToggleCharacterWindow("QUEST")

	def __OnClickHelpButton(self):
		player.SetPlayTime(1)
		self.CheckGameButton()
		self.OpenHelpWindow()

	def __OnClickBuildButton(self):
		self.BUILD_OpenWindow()

	def OpenHelpWindow(self):
		self.wndUICurtain.Show()
		self.wndHelp.Open()

	def CloseHelpWindow(self):
		self.wndUICurtain.Hide()
		self.wndHelp.Close()

	def OpenWebWindow(self, url):
		self.wndWeb.Open(url)

		self.wndChat.CloseChat()

	if app.ENABLE_MELEY_LAIR_DUNGEON:
		def OpenMeleyRanking(self):
			self.wndMeleyRanking.Open()

		def RankMeleyRanking(self, line, name, members, time):
			self.wndMeleyRanking.AddRank(line, name, members, time)

	# show GIFT
	def ShowGift(self):
		self.wndTaskBar.ShowGift()

	def CloseWbWindow(self):
		self.wndWeb.Close()

	if app.ENABLE_CUBE_RENEWAL_WORLDARD:
		def BINARY_CUBE_RENEWAL_OPEN(self):
			self.wndCubeRenewal.Show()

	if app.ENABLE_OKEY_EVENT_SYSTEM:
		def OpenCardsInfoWindow(self):
			pass # Handled by the unified MiniGame Dialog now
			
		def OpenCardsWindow(self, safemode):
			self.wndCards.Open(safemode)
			
		def UpdateCardsInfo(self, hand_1, hand_1_v, hand_2, hand_2_v, hand_3, hand_3_v, hand_4, hand_4_v, hand_5, hand_5_v, cards_left, points):
			self.wndCards.UpdateCardsInfo(hand_1, hand_1_v, hand_2, hand_2_v, hand_3, hand_3_v, hand_4, hand_4_v, hand_5, hand_5_v, cards_left, points)
			
		def UpdateCardsFieldInfo(self, hand_1, hand_1_v, hand_2, hand_2_v, hand_3, hand_3_v, points):
			self.wndCards.UpdateCardsFieldInfo(hand_1, hand_1_v, hand_2, hand_2_v, hand_3, hand_3_v, points)
			
		def CardsPutReward(self, hand_1, hand_1_v, hand_2, hand_2_v, hand_3, hand_3_v, points):
			self.wndCards.CardsPutReward(hand_1, hand_1_v, hand_2, hand_2_v, hand_3, hand_3_v, points)
			
		def CardsShowIcon(self):
			if 1 not in self.miniGameList:
				self.miniGameList.append(1)
				
			# Trigger the "E" banner to appear on the screen
			self.IntegrationEventBanner()

	def OpenCubeWindow(self):
		self.wndCube.Open()

		if False == self.wndInventory.IsShow():
			self.wndInventory.Show()

	def UpdateCubeInfo(self, gold, itemVnum, count):
		self.wndCube.UpdateInfo(gold, itemVnum, count)

	def CloseCubeWindow(self):
		self.wndCube.Close()

	def FailedCubeWork(self):
		self.wndCube.Refresh()

	def SucceedCubeWork(self, itemVnum, count):
		self.wndCube.Clear()

		if 0:
			self.wndCubeResult.SetPosition(*self.wndCube.GetGlobalPosition())
			self.wndCubeResult.SetCubeResultItem(itemVnum, count)
			self.wndCubeResult.Open()
			self.wndCubeResult.SetTop()

	if app.ENABLE_MOVE_CHANNEL:
		def ToggleMoveChannelWindow(self):
			if not player.IsObserverMode():
				if not self.wndMoveChannel.IsShow():
					self.wndMoveChannel.Open()
				else:
					self.wndMoveChannel.Hide()
	if app.ENABLE_IKASHOP_RENEWAL:
		def ToggleIkashopBusinessBoard(self):
			if self.wndSkillBookCombination.IsShow():
				return
			
			# --- MANAGING TRADABLE ICON ON-TOP STATE ---
			if app.WJ_ENABLE_TRADABLE_ICON:
				if not self.wndIkashopBusiness.IsShow():
					self.SetOnTopWindow(player.ON_TOP_WND_PRIVATE_SHOP)
				else:
					self.SetOnTopWindow(player.ON_TOP_WND_NONE)
				self.RefreshMarkInventoryBag()
			# -------------------------------------------

			self.wndIkashopBusiness.Toggle()

		def ToggleIkashopSearchShopBoard(self):
			self.wndIkashopSearchShop.Toggle()


	if app.ENABLE_WON_EXCHANGE_WINDOW:
		def ToggleWonExchangeWindow(self):
			if player.IsObserverMode():
				return

			if not self.wndWonExchange.IsShow():
				self.wndWonExchange.Open()
				self.wndWonExchange.SetTop()
			else:
				self.wndWonExchange.Close()

	if app.ENABLE_ACCE_COSTUME_SYSTEM:
		def ActAcce(self, iAct, bWindow):
			board = (self.wndAcceAbsorption,self.wndAcceCombine)[int(bWindow)]
			if iAct == 1:
				self.ActAcceOpen(board)
			elif iAct == 2:
				self.ActAcceClose(board)
			elif iAct == 3 or iAct == 4:
				self.ActAcceRefresh(board, iAct)

		def ActAcceOpen(self,board):
			if not board.IsOpened():
				board.Open()
			if not self.wndInventory.IsShow():
				self.wndInventory.Show()
			self.wndInventory.RefreshBagSlotWindow()

		def ActAcceClose(self,board):
			if board.IsOpened():
				board.Close()
			self.wndInventory.RefreshBagSlotWindow()

		def ActAcceRefresh(self,board,iAct):
			if board.IsOpened():
				board.Refresh(iAct)
			self.wndInventory.RefreshBagSlotWindow()

	if app.ENABLE_12ZI:
		def OpenUI12zi(self, yellowmark, greenmark, yellowreward, greenreward, goldreward):
			if self.wnd12ziReward == None:
				self.wnd12ziReward = ui12zi.Reward12ziWindow()
			self.wnd12ziReward.Open(yellowmark, greenmark, yellowreward, greenreward, goldreward)

		def Refresh12ziTimer(self, currentFloor, jumpCount, limitTime, elapseTime):
			if self.wndMiniMap:
				self.wndMiniMap.Hide()

			if self.wnd12ziTimer == None:
				self.wnd12ziTimer = ui12zi.FloorLimitTimeWindow()

			self.wnd12ziTimer.Refresh12ziTimer(currentFloor, jumpCount, limitTime, elapseTime)
			self.wnd12ziTimer.Open()

		def Show12ziJumpButton(self):
			self.wnd12ziTimer.Show12ziJumpButton()

		def Hide12ziTimer(self):
			self.wnd12ziTimer.Hide()

		def RefreshShopItemToolTip(self):
			if self.tooltipItem:
				self.tooltipItem.RefreshShopToolTip()

	def __HideWindows(self):
		hideWindows = self.wndTaskBar,\
						self.wndCharacter,\
						self.wndInventory,\
						self.wndMiniMap,\
						self.wndGuild,\
						self.wndMessenger,\
						self.wndChat,\
						self.wndParty,\
						self.wndGameButton,

		if self.wndEnergyBar:
			hideWindows += self.wndEnergyBar,

		if app.ENABLE_MINI_GAME:
			if self.wndMiniGame:
				hideWindows += self.wndMiniGame,	

		if self.wndExpandedTaskBar:
			hideWindows += self.wndExpandedTaskBar,

		if app.ENABLE_PARTY_MATCH:
			if self.wndPartyMatchWindow:
				hideWindows += self.wndPartyMatchWindow,

		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			hideWindows += self.wndDragonSoul,\
						self.wndDragonSoulRefine,

		if app.ENABLE_MESSENGER_RENEWAL:
			if self.wndCommunity:
				hideWindows += self.wndCommunity,

		if app.BL_MAILBOX:
			if self.mail_box:
				hideWindows += self.mail_box,
		if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR:
			if self.wndExpandedMoneyTaskBar:
				hideWindows += self.wndExpandedMoneyTaskBar,
		if app.ENABLE_MOVE_CHANNEL and self.wndMoveChannel:
			hideWindows += self.wndMoveChannel,
		if app.ENABLE_IKASHOP_RENEWAL:
			hideWindows += self.wndIkashopBusiness, self.wndIkashopSearchShop
			if app.EXTEND_IKASHOP_ULTIMATE:
				hideWindows += self.wndIkashopShopSkin,
		if app.ENABLE_12ZI:
			if self.wndBead:
				hideWindows += self.wndBead,
			if self.wnd12ziTimer:
				hideWindows += self.wnd12ziTimer,
			if self.wnd12ziReward:
				hideWindows += self.wnd12ziReward,
		if app.ENABLE_SWITCHBOT and self.wndSwitchbot:
			hideWindows += self.wndSwitchbot,
		hideWindows = filter(lambda x:x.IsShow(), hideWindows)
		map(lambda x:x.Hide(), hideWindows)

		self.HideAllQuestButton()
		self.HideAllWhisperButton()

		if self.wndChat.IsEditMode():
			self.wndChat.CloseChat()

		return hideWindows

	def __ShowWindows(self, wnds):
		map(lambda x:x.Show(), wnds)
		global IsQBHide
		if not IsQBHide:
			self.ShowAllQuestButton()
		else:
			self.HideAllQuestButton()

		self.ShowAllWhisperButton()

	def BINARY_OpenAtlasWindow(self):
		if self.wndMiniMap:
			self.wndMiniMap.ShowAtlas()

	def BINARY_SetObserverMode(self, flag):
		self.wndGameButton.SetObserverMode(flag)

	# ACCESSORY_REFINE_ADD_METIN_STONE
	def BINARY_OpenSelectItemWindow(self):
		self.wndItemSelect.Open()
	# END_OF_ACCESSORY_REFINE_ADD_METIN_STONE

	#####################################################################################
	### Private Shop ###

	def OpenPrivateShopInputNameDialog(self):
		#if player.IsInSafeArea():
		#	chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.CANNOT_OPEN_PRIVATE_SHOP_IN_SAFE_AREA)
		#	return
		if app.ENABLE_AURA_SYSTEM:
			if self.wndAura and self.wndAura.IsShow():
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_OPEN_OTHER_WINDOW)
				return
		inputDialog = uiCommon.InputDialog()
		inputDialog.SetTitle(localeInfo.PRIVATE_SHOP_INPUT_NAME_DIALOG_TITLE)
		inputDialog.SetMaxLength(32)
		inputDialog.SetAcceptEvent(ui.__mem_func__(self.OpenPrivateShopBuilder))
		inputDialog.SetCancelEvent(ui.__mem_func__(self.ClosePrivateShopInputNameDialog))
		inputDialog.Open()
		if app.ENABLE_SKILLBOOK_COMB_SYSTEM:
			if self.wndSkillBookCombination.IsShow():
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.COMB_NOTICE)
				return
		self.inputDialog = inputDialog

	def ClosePrivateShopInputNameDialog(self):
		self.inputDialog = None
		return True

	def OpenPrivateShopBuilder(self):
		if app.ENABLE_AURA_SYSTEM:
			if self.wndAura and self.wndAura.IsShow():
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_OPEN_OTHER_WINDOW)
				return
		if not self.inputDialog:
			return True

		if not len(self.inputDialog.GetText()):
			return True

		if app.ENABLE_SKILLBOOK_COMB_SYSTEM:
			if self.wndSkillBookCombination.IsShow():
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.COMB_NOTICE)
				return

		self.privateShopBuilder.Open(self.inputDialog.GetText())
		self.ClosePrivateShopInputNameDialog()
		return True

	def AppearPrivateShop(self, vid, text):

		board = uiPrivateShopBuilder.PrivateShopAdvertisementBoard()
		board.Open(vid, text)

		self.privateShopAdvertisementBoardDict[vid] = board

	def DisappearPrivateShop(self, vid):

		if not self.privateShopAdvertisementBoardDict.has_key(vid):
			return

		del self.privateShopAdvertisementBoardDict[vid]
		uiPrivateShopBuilder.DeleteADBoard(vid)

#	def UpdateBonusChanger(self):
#		if self.wndChangerWindow:
#			self.wndChangerWindow.OnUpdate()
	
#	def AddToBonusChange(self, item1, item2):
#		if self.wndChangerWindow:
#			self.wndChangerWindow.AddItems(item1, item2)
	#####################################################################################
	### Equipment ###

	def OpenEquipmentDialog(self, vid):
		dlg = uiEquipmentDialog.EquipmentDialog()
		dlg.SetItemToolTip(self.tooltipItem)
		dlg.SetCloseEvent(ui.__mem_func__(self.CloseEquipmentDialog))
		dlg.Open(vid)

		self.equipmentDialogDict[vid] = dlg

	if app.BL_TRANSMUTATION_SYSTEM:
		def SetEquipmentDialogItem(self, vid, slotIndex, vnum, count, dwChangeLookVnum):
			if not vid in self.equipmentDialogDict:
				return
			self.equipmentDialogDict[vid].SetEquipmentDialogItem(slotIndex, vnum, count, dwChangeLookVnum)
	else:
		def SetEquipmentDialogItem(self, vid, slotIndex, vnum, count):
			if not vid in self.equipmentDialogDict:
				return
			self.equipmentDialogDict[vid].SetEquipmentDialogItem(slotIndex, vnum, count)

	def SetEquipmentDialogSocket(self, vid, slotIndex, socketIndex, value):
		if not vid in self.equipmentDialogDict:
			return
		self.equipmentDialogDict[vid].SetEquipmentDialogSocket(slotIndex, socketIndex, value)

	def SetEquipmentDialogAttr(self, vid, slotIndex, attrIndex, type, value):
		if not vid in self.equipmentDialogDict:
			return
		self.equipmentDialogDict[vid].SetEquipmentDialogAttr(slotIndex, attrIndex, type, value)

	def CloseEquipmentDialog(self, vid):
		if not vid in self.equipmentDialogDict:
			return
		del self.equipmentDialogDict[vid]

#####################################################################################
	### Quest ###
	if app.ENABLE_QUEST_RENEWAL:
		def RefreshQuest(self, quest_type, quest_index):
			self.wndCharacter.RefreshQuest(quest_type, quest_index)
			
			quest_title = "Quest"
			try:
				quest_data = quest.GetQuestData(quest_index)
				if quest_data and quest_data[2]:
					quest_title = quest_data[2]
			except:
				pass
			
			# 1. Catch the corrupted "1" bug and force the clean Arabic title
			if quest_title.strip() == "1" or "auto_event" in quest_title:
				quest_title = " ÌÏæá ÇáÃÍÏÇË "
				
# 2. Force Category 2 to spawn its own individual blue scroll
			if quest_type == 2:
				custom_scroll_close = "d:/ymir work/ui/game/quest/questicon/scroll_close_blue.tga"
				self.BINARY_RecvQuest(quest_index, quest_title, "file", custom_scroll_close)

			# 3. Force Category 3 (Events) to spawn its own individual green scroll
			elif quest_type == 3:
				custom_scroll_close = "d:/ymir work/ui/game/quest/questicon/scroll_close_green.tga"
				self.BINARY_RecvQuest(quest_index, quest_title, "file", custom_scroll_close)

			self.__RefreshQuestButton()

		def DeleteQuest(self, quest_type, quest_index):
			self.wndCharacter.DeleteQuest(quest_type, quest_index)
			self.__RefreshQuestButton()
			self.BINARY_ClearQuest(quest_index)

		def ShowQuestButton(self):
			pass

		def __OnClickQuestLetterButton(self, btn):
			self.OpenCharacterWindowWithState("QUEST")
			if btn.type == quest.QUEST_TYPE_EVENT:
				self.wndCharacter.OpenQuestCategory(quest.QUEST_TYPE_EVENT, True)
			self.HideAllQuestButton()
			global IsQBHide
			IsQBHide = 1

		def __MakeQuestButton(self):
			btn = uiWhisper.WhisperButton()
			btn.SetUpVisual(localeInfo.GetLetterCloseImageName())
			btn.SetOverVisual(localeInfo.GetLetterOpenImageName())
			btn.SetDownVisual(localeInfo.GetLetterOpenImageName())
			btn.SetEvent(ui.__mem_func__(self.__OnClickQuestLetterButton), btn)
			btn.Hide()
			btn.type = quest.QUEST_TYPE_MAX
			btn.count = 0
			btn.is_grouped = True
			self.questButtonList.append(btn)

			btn = uiWhisper.WhisperButton()
			btn.SetUpVisual(localeInfo.GetBlueLetterImageName())
			btn.SetOverVisual(localeInfo.GetBlueLetterOpenImageName())
			btn.SetDownVisual(localeInfo.GetBlueLetterOpenImageName())
			btn.SetEvent(ui.__mem_func__(self.__OnClickQuestLetterButton), btn)
			btn.Hide()
			btn.type = quest.QUEST_TYPE_EVENT
			btn.count = 0
			btn.is_grouped = True
			self.questButtonList.append(btn)

			self.__ArrangeQuestButton()

		def __ArrangeQuestButton(self):
			screen_width = wndMgr.GetScreenWidth()
			screen_height = max(1, wndMgr.GetScreenHeight())

			# Keep X fixed on the left instead of shifting to 130 when in a party
			x = 20
			if localeInfo.IsARABIC():
				x += 15

			y = 170 * screen_height / 600
			if self.wndParty and self.wndParty.IsShow():
				partyX, partyY = self.wndParty.GetGlobalPosition()
				partyBottom = partyY + self.wndParty.GetHeight() + 30

				if hasattr(self.wndParty, "partyMenu") and self.wndParty.partyMenu and self.wndParty.partyMenu.IsShow():
					partyBottom += self.wndParty.partyMenu.GetHeight() + 5

				if partyBottom > y:
					y = partyBottom

			y_count = max(1, (screen_height - y - 160) / 63)

			count = 0
			for btn in self.questButtonList:
				if getattr(btn, 'is_grouped', False) and btn.count <= 0:
					btn.Hide()
					continue

				btn.SetPosition(x + (int(count / y_count) * 100), y + (count % y_count * 63))
				
				if getattr(btn, 'is_grouped', False):
					btn.SetToolTipText(str(btn.count), 0, 35)

				count += 1
				
				global IsQBHide
				if IsQBHide:
					btn.Hide()
				else:
					btn.Show()

	def __RefreshQuestButton(self):
			for btn in self.questButtonList:
				if getattr(btn, 'is_grouped', False):
					# 1. Kill the grouped event button (the floating "1") so it stops taking up space
					if btn.type == quest.QUEST_TYPE_EVENT:
						btn.count = 0
						btn.Hide()
					# 2. Leave the regular red collective quests alone
					else:
						try:
							btn.count = quest.GetQuestButtonNoticeCount(btn.type)
						except RuntimeError:
							btn.count = 0
			self.__ArrangeQuestButton()

	# --- NATIVE SHORTCUT SYSTEM ---
	def BINARY_ClearQuest(self, index):
		for btn in self.questButtonList:
			if not getattr(btn, 'is_grouped', False) and hasattr(btn, 'index') and btn.index == index:
				if hasattr(btn, 'ToolTipText') and btn.ToolTipText:
					btn.ToolTipText.Hide()
				btn.Hide()
				btn.Destroy()
				self.questButtonList.remove(btn)
				break
		self.__ArrangeQuestButton()

	def RecvQuest(self, index, name):
		if not app.ENABLE_QUEST_RENEWAL:
			self.BINARY_RecvQuest(index, name, "file", localeInfo.GetLetterCloseImageName())

	def BINARY_RecvQuest(self, index, name, iconType, iconName):
		for b in self.questButtonList:
			if not getattr(b, 'is_grouped', False) and hasattr(b, 'index') and b.index == index:
				return 

		btn = uiWhisper.WhisperButton()
		
		# Define default hover/click states
		buttonOverImageFileName = localeInfo.GetLetterOpenImageName()
		
		if "item" == iconType:
			import item
			item.SelectItem(int(iconName))
			buttonImageFileName = item.GetIconImageFileName()
			buttonOverImageFileName = buttonImageFileName
		else:
			buttonImageFileName = iconName
			
			# ENABLE OPEN/CLOSE MECHANICS FOR THE BLUE SCROLL
			if "scroll_close_blue" in buttonImageFileName:
				buttonOverImageFileName = "d:/ymir work/ui/game/quest/questicon/scroll_open_blue.tga"
				
			# ADD THIS FOR THE GREEN SCROLL
			elif "scroll_close_green" in buttonImageFileName:
				buttonOverImageFileName = "d:/ymir work/ui/game/quest/questicon/scroll_open_green.tga"

		# Apply the dynamic visuals
		btn.SetUpVisual(buttonImageFileName)
		btn.SetOverVisual(buttonOverImageFileName)
		btn.SetDownVisual(buttonOverImageFileName)

		if localeInfo.IsARABIC():
			padded_name = " " + name + " "
			btn.SetToolTipText(padded_name, 0, 35)
			btn.ToolTipText.SetHorizontalAlignCenter()
		else:
			btn.SetToolTipText(name, -20, 35)
			btn.ToolTipText.SetHorizontalAlignLeft()

		btn.SetEvent(ui.__mem_func__(self.__OnClickNormalQuestScroll), btn)
		btn.Show()
		
		btn.index = index
		btn.name = name
		btn.is_grouped = False 

		self.questButtonList.append(btn)
		self.__ArrangeQuestButton()

	def __OnClickNormalQuestScroll(self, btn):
		import event
		event.QuestButtonClick(btn.index)
		
		self.OpenCharacterWindowWithState("QUEST")
		if hasattr(self, 'wndCharacter'):
			self.wndCharacter.OpenQuestCategory(2, True)
			
		self.BINARY_ClearQuest(btn.index)

	def ChangeToSavedBackground(self):
		try:
			file = open("UserData/environment/{}.cfg".format(player.GetName()), "r")
			line = file.read().split(",")
			environment = int(line[0])
			file.close()

			wndGameOptionNew = uiGameOptionNew.GameOptionWindow()
			wndGameOptionNew.LoadSavedBackground(environment)
		except:
			pass

	def HideAllQuestButton(self):
		for btn in self.questButtonList:
			if hasattr(btn, 'ToolTipText') and btn.ToolTipText:
				btn.ToolTipText.Hide()
			btn.Hide()

	def ShowAllQuestButton(self):
		if app.ENABLE_QUEST_RENEWAL:
			for btn in self.questButtonList:
				if getattr(btn, 'is_grouped', False):
					if btn.count > 0:
						btn.Show()
				else:
					btn.Show()
		else:
			for btn in self.questButtonList:
				btn.Show()
	#####################################################################################
	#####################################################################################
	### Whisper ###

	def __InitWhisper(self):
		chat.InitWhisper(self)

	def OpenWhisperDialogWithoutTarget(self):
		if not self.dlgWhisperWithoutTarget:
			dlgWhisper = uiWhisper.WhisperDialog(self.MinimizeWhisperDialog, self.CloseWhisperDialog)
			dlgWhisper.BindInterface(self)
			dlgWhisper.LoadDialog()
			dlgWhisper.OpenWithoutTarget(self.RegisterTemporaryWhisperDialog)
			dlgWhisper.SetPosition(self.windowOpenPosition*30,self.windowOpenPosition*30)
			dlgWhisper.Show()
			self.dlgWhisperWithoutTarget = dlgWhisper

			self.windowOpenPosition = (self.windowOpenPosition+1) % 5

		else:
			self.dlgWhisperWithoutTarget.SetTop()
			self.dlgWhisperWithoutTarget.OpenWithoutTarget(self.RegisterTemporaryWhisperDialog)

	def RegisterTemporaryWhisperDialog(self, name):
		if not self.dlgWhisperWithoutTarget:
			return

		btn = self.__FindWhisperButton(name)
		if 0 != btn:
			self.__DestroyWhisperButton(btn)

		elif self.whisperDialogDict.has_key(name):
			oldDialog = self.whisperDialogDict[name]
			oldDialog.Destroy()
			del self.whisperDialogDict[name]

		self.whisperDialogDict[name] = self.dlgWhisperWithoutTarget
		self.dlgWhisperWithoutTarget.OpenWithTarget(name)
		self.dlgWhisperWithoutTarget = None
		self.__CheckGameMaster(name)

	def OpenWhisperDialog(self, name):
		if not self.whisperDialogDict.has_key(name):
			dlg = self.__MakeWhisperDialog(name)
			dlg.OpenWithTarget(name)
			dlg.chatLine.SetFocus()
			dlg.Show()

			self.__CheckGameMaster(name)
			btn = self.__FindWhisperButton(name)
			if 0 != btn:
				self.__DestroyWhisperButton(btn)

	def RecvWhisper(self, name):
		if not self.whisperDialogDict.has_key(name):
			btn = self.__FindWhisperButton(name)
			if 0 == btn:
				btn = self.__MakeWhisperButton(name)
				btn.Flash()

				chat.AppendChat(chat.CHAT_TYPE_NOTICE, localeInfo.RECEIVE_MESSAGE % (name))

			else:
				btn.Flash()
		elif self.IsGameMasterName(name):
			dlg = self.whisperDialogDict[name]
			dlg.SetGameMasterLook()

	def MakeWhisperButton(self, name):
		self.__MakeWhisperButton(name)

	def ShowWhisperDialog(self, btn):
		try:
			self.__MakeWhisperDialog(btn.name)
			dlgWhisper = self.whisperDialogDict[btn.name]
			dlgWhisper.OpenWithTarget(btn.name)
			dlgWhisper.Show()
			self.__CheckGameMaster(btn.name)
		except:
			import dbg
			dbg.TraceError("interface.ShowWhisperDialog - Failed to find key")

		self.__DestroyWhisperButton(btn)

	def MinimizeWhisperDialog(self, name):

		if 0 != name:
			self.__MakeWhisperButton(name)

		self.CloseWhisperDialog(name)

	def CloseWhisperDialog(self, name):

		if 0 == name:

			if self.dlgWhisperWithoutTarget:
				self.dlgWhisperWithoutTarget.Destroy()
				self.dlgWhisperWithoutTarget = None

			return

		try:
			dlgWhisper = self.whisperDialogDict[name]
			dlgWhisper.Destroy()
			del self.whisperDialogDict[name]
		except:
			import dbg
			dbg.TraceError("interface.CloseWhisperDialog - Failed to find key")

	def __ArrangeWhisperButton(self):

		screenWidth = wndMgr.GetScreenWidth()
		screenHeight = wndMgr.GetScreenHeight()

		xPos = screenWidth - 70
		yPos = 170 * screenHeight / 600
		yCount = (screenHeight - 330) / 63
		#yCount = (screenHeight - 285) / 63

		count = 0
		for button in self.whisperButtonList:

			button.SetPosition(xPos + (int(count/yCount) * -50), yPos + (count%yCount * 63))
			count += 1

	def __FindWhisperButton(self, name):
		for button in self.whisperButtonList:
			if button.name == name:
				return button

		return 0

	def __MakeWhisperDialog(self, name):
		dlgWhisper = uiWhisper.WhisperDialog(self.MinimizeWhisperDialog, self.CloseWhisperDialog)
		dlgWhisper.BindInterface(self)
		dlgWhisper.LoadDialog()
		dlgWhisper.SetPosition(self.windowOpenPosition*30,self.windowOpenPosition*30)
		self.whisperDialogDict[name] = dlgWhisper

		self.windowOpenPosition = (self.windowOpenPosition+1) % 5

		return dlgWhisper

	def __MakeWhisperButton(self, name):
		whisperButton = uiWhisper.WhisperButton()
		whisperButton.SetUpVisual("d:/ymir work/ui/game/windows/btn_mail_up.sub")
		whisperButton.SetOverVisual("d:/ymir work/ui/game/windows/btn_mail_up.sub")
		whisperButton.SetDownVisual("d:/ymir work/ui/game/windows/btn_mail_up.sub")
		if self.IsGameMasterName(name):
			whisperButton.SetToolTipTextWithColor(name, 0xffffa200)
		else:
			whisperButton.SetToolTipText(name)
		whisperButton.ToolTipText.SetHorizontalAlignCenter()
		whisperButton.SetEvent(ui.__mem_func__(self.ShowWhisperDialog), whisperButton)
		whisperButton.Show()
		whisperButton.name = name

		self.whisperButtonList.insert(0, whisperButton)
		self.__ArrangeWhisperButton()

		return whisperButton

	def __DestroyWhisperButton(self, button):
		button.SetEvent(0)
		self.whisperButtonList.remove(button)
		self.__ArrangeWhisperButton()

	def HideAllWhisperButton(self):
		for btn in self.whisperButtonList:
			btn.Hide()

	def ShowAllWhisperButton(self):
		for btn in self.whisperButtonList:
			btn.Show()

	def __CheckGameMaster(self, name):
		if not self.listGMName.has_key(name):
			return
		if self.whisperDialogDict.has_key(name):
			dlg = self.whisperDialogDict[name]
			dlg.SetGameMasterLook()

	def RegisterGameMasterName(self, name):
		if self.listGMName.has_key(name):
			return
		self.listGMName[name] = "GM"

	def IsGameMasterName(self, name):
		if self.listGMName.has_key(name):
			return True
		else:
			return False

	#####################################################################################

	#####################################################################################
	### Guild Building ###

	def BUILD_OpenWindow(self):
		self.wndGuildBuilding = uiGuild.BuildGuildBuildingWindow()
		self.wndGuildBuilding.Open()
		self.wndGuildBuilding.wnds = self.__HideWindows()
		self.wndGuildBuilding.SetCloseEvent(ui.__mem_func__(self.BUILD_CloseWindow))

	def BUILD_CloseWindow(self):
		self.__ShowWindows(self.wndGuildBuilding.wnds)
		self.wndGuildBuilding = None

	def BUILD_OnUpdate(self):
		if app.__AUTO_CHAT__:
			uiChat.UpdateAutoChat()
		if not self.wndGuildBuilding:
			return

		if self.wndGuildBuilding.IsPositioningMode():
			import background
			x, y, z = background.GetPickingPoint()
			self.wndGuildBuilding.SetBuildingPosition(x, y, z)

	def BUILD_OnMouseLeftButtonDown(self):
		if not self.wndGuildBuilding:
			return

		# GUILD_BUILDING
		if self.wndGuildBuilding.IsPositioningMode():
			self.wndGuildBuilding.SettleCurrentPosition()
			return True
		elif self.wndGuildBuilding.IsPreviewMode():
			pass
		else:
			return True
		# END_OF_GUILD_BUILDING
		return False

	def BUILD_OnMouseLeftButtonUp(self):
		if not self.wndGuildBuilding:
			return

		if not self.wndGuildBuilding.IsPreviewMode():
			return True

		return False

	def BULID_EnterGuildArea(self, areaID):
		# GUILD_BUILDING
		mainCharacterName = player.GetMainCharacterName()
		masterName = guild.GetGuildMasterName()

		if mainCharacterName != masterName:
			return

		if areaID != player.GetGuildID():
			return
		# END_OF_GUILD_BUILDING

		self.wndGameButton.ShowBuildButton()

	def BULID_ExitGuildArea(self, areaID):
		self.wndGameButton.HideBuildButton()

	if app.__BL_CHEST_DROP_INFO__:
		def OpenChestDropWindow(self, itemVnum, isMain):
			if self.wndChestDropInfo:
				self.wndChestDropInfo.Open(itemVnum, isMain)
	if app.__BL_PICK_FILTER__:
		def OpenPickUpWindow(self):
			if self.dlgSystem:
				self.dlgSystem.OpenGameOptionTab(3)

		def TogglePickUpWindow(self):
			if self.dlgSystem:
				self.dlgSystem.ToggleGameOptionTab(3)
	#####################################################################################

	if app.BL_MOVE_COSTUME_ATTR:
		def ItemCombinationDialogOpen(self):
			self.wndItemCombination.Open()
			if False == self.wndInventory.IsShow():
				self.wndInventory.Show()

	if app.ENABLE_MINI_GAME:
		if app.ENABLE_FISH_EVENT:
			def MiniGameFishUse(self, shape, useCount):
				if self.wndMiniGame:
					self.wndMiniGame.MiniGameFishUse(shape, useCount)
				
			def MiniGameFishAdd(self, pos, shape):
				if self.wndMiniGame:
					self.wndMiniGame.MiniGameFishAdd(pos, shape)
				
			def MiniGameFishReward(self, vnum):
				if self.wndMiniGame:
					self.wndMiniGame.MiniGameFishReward(vnum)
					
			def MiniGameFishCount(self, count):
				if self.wndMiniGame:
					self.wndMiniGame.MiniGameFishCount(count)

			def SetFishEventStatus(self, isEnable):
				if isEnable:
					self.miniGameList.append( 1 )
			
		def IntegrationEventBanner(self):
			if len(self.miniGameList) > 0:
				if not self.wndMiniGame:
					self.wndMiniGame = uiminigame.MiniGameWindow()
					
					if app.ENABLE_FISH_EVENT:
						if self.tooltipItem:
							if self.wndMiniGame:
								self.wndMiniGame.SetItemToolTip(self.tooltipItem)
								
						if app.WJ_ENABLE_TRADABLE_ICON:
							if self.wndMiniGame:	
								self.wndMiniGame.BindInterface(self)
								
							if self.wndInventory:
								if self.wndMiniGame:
									self.wndMiniGame.BindInventory(self.wndInventory)
				
				self.wndMiniGame.IntegrationMiniGame(True)
			else:
				if self.wndMiniGame:
					self.wndMiniGame.IntegrationMiniGame(False)

		def MarkUnusableInvenSlotMoveCostumeAttr(self, onTopWnd, index):
			return onTopWnd == player.ON_TOP_WND_ITEM_COMB and self.wndItemCombination and self.wndItemCombination.CantAttachToCombSlot(index)

	def AttachInvenItemToOtherWindowSlot(self, slotIndex):		
		if app.BL_MOVE_COSTUME_ATTR:
			if self.GetOnTopWindow() == player.ON_TOP_WND_ITEM_COMB and self.wndItemCombination and self.wndItemCombination.IsShow():
				self.wndItemCombination.AttachToCombinationSlot(player.INVENTORY, slotIndex)
				return True

		return False

	def IsEditLineFocus(self):
		if self.ChatWindow.chatLine.IsFocus():
			return 1

		if self.ChatWindow.chatToLine.IsFocus():
			return 1

		return 0

	def EmptyFunction(self):
		pass


	if app.ENABLE_PARTY_MATCH:
		def PartyMatchClear(self):
			if self.wndPartyMatchWindow:
				self.wndPartyMatchWindow.ClearList()

		def PartyMatchAdd(self, targetPID, mapIndex, name, curCount, maxCount, job, empire, level, conquerorLevel, isMyParty, isOnline, channel, desc):
			if self.wndPartyMatchWindow:
				self.wndPartyMatchWindow.AddListing(targetPID, mapIndex, name, curCount, maxCount, job, empire, level, conquerorLevel, isMyParty, isOnline, channel, desc)
				
		def PartyMatchAskJoin(self, requesterPID, name, curCount):
			if self.wndPartyMatchWindow:
				self.wndPartyMatchWindow.AskJoin(requesterPID, name, curCount)

		def PartyMatchMessage(self, msg):
			if self.wndPartyMatchWindow:
				self.wndPartyMatchWindow.OnMessage(msg)
				
		def TogglePartyMatchWindow(self):
			if False == player.IsObserverMode() and self.wndPartyMatchWindow:
				if not self.wndPartyMatchWindow.IsShow():
					self.wndPartyMatchWindow.Show()
				else:
					self.wndPartyMatchWindow.Close()

		# --- PARTY MATCH MEMBER LIST FUNCTIONS ---
		def PartyMatchMemClear(self):
			if self.wndPartyMatchWindow:
				self.wndPartyMatchWindow.ClearMembers()

		def PartyMatchMemAdd(self, name, job, level, conqLevel):
			if self.wndPartyMatchWindow:
				self.wndPartyMatchWindow.AddMember(name, job, level, conqLevel)

		def PartyMatchMemOpen(self):
			if self.wndPartyMatchWindow:
				self.wndPartyMatchWindow.OpenMembers()

	if app.ENABLE_MINI_GAME_CATCH_KING:
		def SetCatchKingEventStatus(self, isEnable):
			if isEnable:
				if 2 not in self.miniGameList:
					self.miniGameList.append(2)
			else:
				if 2 in self.miniGameList:
					self.miniGameList.remove(2)
			self.IntegrationEventBanner()

		def MiniGameCatchKingEventStart(self, bigScore):
			if self.wndMiniGame:
				self.wndMiniGame.MiniGameCatchKingEventStart(bigScore)

		def MiniGameCatchKingSetHandCard(self, cardNumber):
			if self.wndMiniGame:
				self.wndMiniGame.MiniGameCatchKingSetHandCard(cardNumber)

		def MiniGameCatchKingResultField(self, score, rowType, cardPos, cardValue, keepFieldCard, destroyHandCard, getReward, isFiveNear):
			if self.wndMiniGame:
				self.wndMiniGame.MiniGameCatchKingResultField(score, rowType, cardPos, cardValue, keepFieldCard, destroyHandCard, getReward, isFiveNear)

		def MiniGameCatchKingSetEndCard(self, cardPos, cardNumber):
			if self.wndMiniGame:
				self.wndMiniGame.MiniGameCatchKingSetEndCard(cardPos, cardNumber)

		def MiniGameCatchKingReward(self, rewardCode):
			if self.wndMiniGame:
				self.wndMiniGame.MiniGameCatchKingReward(rewardCode)


	if app.ENABLE_MINI_GAME_YUTNORI:
		def ClickYutNoriButton(self):
			if self.yutNoriGame:
				self.yutNoriGame.Open()

		def SetYutNoriEventStatus(self, isEnable):
			if isEnable:
				if 3 not in self.miniGameList:
					self.miniGameList.append(3)
			else:
				if 3 in self.miniGameList:
					self.miniGameList.remove(3)
			self.IntegrationEventBanner()

		def MiniGameYutNoriProcess(self, type, data):
			if self.yutNoriGame:
				self.yutNoriGame.YutnoriProcess(type, data)

	if app.ENABLE_FISHING_TIMER:
		def GetFishingTimer(self, vid, timeType, timeFish):
			if timeType == player.FISHING_TIMER_SUBHEADER_GC_RESET:
				if vid in self.fishingTimerDict:
					self.fishingTimerDict[vid].GetFishingTimer(vid, timeType, timeFish)
					self.fishingTimerDict[vid].Destroy()
					del self.fishingTimerDict[vid]
				return

			if vid not in self.fishingTimerDict:
				self.fishingTimerDict[vid] = uiFishingTimer.FishingTimerWindow()

			self.fishingTimerDict[vid].GetFishingTimer(vid, timeType, timeFish)

	def GetInventoryPageIndex(self):
		if self.wndInventory:
			return self.wndInventory.GetInventoryPageIndex()
		else:
			return -1

	if app.WJ_ENABLE_TRADABLE_ICON:
		def SetOnTopWindow(self, onTopWnd):
			self.onTopWindow = onTopWnd

		def GetOnTopWindow(self):
			return self.onTopWindow

		def RefreshMarkInventoryBag(self):
			self.wndInventory.RefreshMarkSlots()
			if app.ENABLE_SPECIAL_STORAGE and self.wndSpecialStorage:
				self.wndSpecialStorage.RefreshMarkSlots()
			if app.BL_MAILBOX:
				if self.wndDragonSoul and self.wndDragonSoul.IsShow():
					self.wndDragonSoul.RefreshBagSlotWindow()
	if app.ENABLE_VOICE_CHAT:
		def ToggleVoiceChatConfigWindow(self):
			if self.wndVoiceChatConfig:
				if self.wndVoiceChatConfig.IsShow():
					self.wndVoiceChatConfig.Hide()
				else:
					self.wndVoiceChatConfig.Show()
					self.wndVoiceChatConfig.SetTop()

	if app.ENABLE_HIDE_COSTUME_SYSTEM:
		def RefreshVisibleCostume(self):
			self.wndInventory.RefreshVisibleCostume()

	if app.ENABLE_OFFLINESHOP_SYSTEM:
		def OpenOfflineShopDialog(self, vid, isOwner):
			if self.wndSkillBookCombination.IsShow():
				return
			self.wndInventory.Show()
			self.wndInventory.SetTop()

			if isOwner:
				self.OpenOfflineShopPanel()
			else:
				if self.dlgOfflineShop==None:
					self.MakeOfflineShop()

				if self.dlgOfflineShop:
					self.dlgOfflineShop.Open(vid)
					self.dlgOfflineShop.SetCenterPosition()
					self.dlgOfflineShop.SetTop()

		def OpenOfflineShopPanel(self):
			if self.wndSkillBookCombination.IsShow():
				self.dlgOfflineShopPanel.CloseReal()
				return
			if self.dlgOfflineShopPanel==None:
				self.MakeOfflineShopPanel()
			self.dlgOfflineShopPanel.Open()
			self.dlgOfflineShopPanel.SetTop()
			self.dlgOfflineShopPanel.SetCenterPosition()

		#def OpenOfflineShopInputNameDialog(self):
		#	import uiOfflineShop
		#	self.inputDialog = uiOfflineShop.OfflineShopInputDialog()
		#	self.inputDialog.SetAcceptEvent(ui.__mem_func__(self.OpenOfflineShopBuilder))
		#	self.inputDialog.SetCancelEvent(ui.__mem_func__(self.CloseOfflineShopInputNameDialog))
		#	self.inputDialog.Open()
		#
		#def CloseOfflineShopInputNameDialog(self):
		#	self.inputDialog.Close()
		#	self.inputDialog = None
		#	return True

		def OpenOfflineShopBuilder(self):
			#if (not self.inputDialog):
			#	return True
			#if (not len(self.inputDialog.GetTitle())):
			#	return True
			#if (self.inputDialog.GetType() < 0 or self.inputDialog.GetType() == 0):
			#	return True
			#self.CloseOfflineShopInputNameDialog()
			if self.wndSkillBookCombination.IsShow():
				self.offlineShopBuilder.CloseReal()
				return
			if self.offlineShopBuilder==None:
				self.MakeOfflineShopBuilder()
			self.offlineShopBuilder.Open(".....")
			self.offlineShopBuilder.SetTop()

		def DisappearOfflineShop(self, vid):
			uiOfflineShopBuilder.HideADBoardWithKey(vid)

		def AppearOfflineShop(self, vid, text):
			type = 0
			if text[0].isdigit():
				type = int(text[0])
				text = text[1:]
			if uiOfflineShopBuilder.ShowADBoardWithKey(vid) == False:
				board = uiOfflineShopBuilder.OfflineShopAdvertisementBoard(type)
				board.Open(vid, text)
			else:
				uiOfflineShopBuilder.UpdateADText(vid,type,text)

		def MakeOfflineShopBuilder(self):
			self.offlineShopBuilder = uiOfflineShopBuilder.OfflineShopBuilder()
			#self.offlineShopBuilder.SetItemToolTip(self.tooltipItem)
			self.offlineShopBuilder.Hide()

		def MakeOfflineShop(self):
			self.dlgOfflineShop = uiOfflineShop.OfflineShopDialog()
			self.dlgOfflineShop.LoadDialog()
			#self.dlgOfflineShop.SetItemToolTip(self.tooltipItem)
			self.dlgOfflineShop.Hide()

		def MakeOfflineShopPanel(self):
			self.dlgOfflineShopPanel = uiOfflineShop.OfflineMyShop()
			self.dlgOfflineShopPanel.LoadWindow()
			#self.dlgOfflineShopPanel.SetItemToolTip(self.tooltipItem)

		def AppendLogOfflineShopPanel(self,name, date, itemvnum, itemcount, price):
			if self.dlgOfflineShopPanel==None:
				self.MakeOfflineShopPanel()
			self.dlgOfflineShopPanel.AppendLog(name, date, itemvnum, itemcount, price)
		
		def AppendLogOfflineShopPanelFirst(self,name, date, itemvnum, itemcount, price):
			if self.dlgOfflineShopPanel==None:
				self.MakeOfflineShopPanel()
			self.dlgOfflineShopPanel.AppendLogFirst(name, date, itemvnum, itemcount, price)

	if app.ENABLE_EVENT_MANAGER:
		def MakeEventIcon(self):
			# Mobile (new look): no floating event picture; the events button of the top bar shows them.
			if getattr(app, "ENABLE_OPENGL", 0) and not (hasattr(constInfo, "IsMobileClassicMode") and constInfo.IsMobileClassicMode()):
				return
			if self.wndEventIcon == None:
				self.wndEventIcon = uiEventCalendar.MovableImage()
				self.wndEventIcon.Show()
		def MakeEventCalendar(self):
			if self.wndEventManager == None:
				self.wndEventManager = uiEventCalendar.EventCalendarWindow()
		def OpenEventCalendar(self):
			self.MakeEventCalendar()
			if self.wndEventManager.IsShow():
				self.wndEventManager.Close()
			else:
				self.wndEventManager.Open()
		def RefreshEventStatus(self, eventID, eventStatus, eventendTime, eventEndTimeText):
			if eventendTime != 0:
				eventendTime += app.GetGlobalTimeStamp()
			uiEventCalendar.SetEventStatus(eventID, eventStatus, eventendTime, eventEndTimeText)
			self.RefreshEventManager()
		def ClearEventManager(self):
			uiEventCalendar.server_event_data.clear()
		def RefreshEventManager(self):
			if self.wndEventManager:
				self.wndEventManager.Refresh()
			if self.wndEventIcon:
				self.wndEventIcon.Refresh()
		def AppendEvent(self, dayIndex, eventID, eventIndex, startTime, endTime, empireFlag, channelFlag, value0, value1, value2, value3, startRealTime, endRealTime, isAlreadyStart):
			self.MakeEventCalendar()
			self.MakeEventIcon()
			if startRealTime != 0:
				startRealTime += app.GetGlobalTimeStamp()
			if endRealTime != 0:
				endRealTime += app.GetGlobalTimeStamp()
			uiEventCalendar.SetServerData(dayIndex, eventID, eventIndex, startTime, endTime, empireFlag, channelFlag, value0, value1, value2, value3, startRealTime, endRealTime, isAlreadyStart)

	if app.BL_MAILBOX:
		def MailBoxProcess(self, type, data):
			if not self.mail_box:
				return
				
			self.mail_box.MailBoxProcess( type, data )
			
		def MiniMapMailProcess(self, type, data):
			if not self.wndMiniMap:
				return
				
			self.wndMiniMap.MiniMapMailProcess(type, data)

		def MarkUnusableDSInvenSlotOnTopWnd(self, onTopWnd, index, window):
			if onTopWnd == player.ON_TOP_WND_MAILBOX and self.mail_box and self.mail_box.CantPostItemSlot(index, window):
				return True
				
			return False

	if app.BL_TRANSMUTATION_SYSTEM:
		## HilightSlot Change			
		def DeactivateSlot(self, slotindex, type):
			self.wndInventory.DeactivateSlot(slotindex, type)

		## HilightSlot Change		
		def ActivateSlot(self, slotindex, type):
			self.wndInventory.ActivateSlot(slotindex, type)
		
		def ChangeWindowOpen(self, type):
			if self.wndChangeLook:
				self.wndChangeLook.Open(type)

	if app.ENABLE_GAME_OPTION_ESCAPE:
		def IsEscapeQuestionPopupOpen(self):
			return self.wndEscapePopup and self.wndEscapePopup.IsEscapeQuestionPopupOpen()

		def OpenEscapeQuestionPopup(self):
			if not self.wndEscapePopup:
				self.wndEscapePopup = uiEscapePopup.EscapeManager()
			self.wndEscapePopup.OpenEscapePopup()

	if app.ENABLE_OFFLINESHOP_SYSTEM:
		def ClickOfflineShopButton(self):
			if self.interface:
				if self.interface.dlgOfflineShopPanel:
					if self.interface.dlgOfflineShopPanel.IsShow():
						self.interface.dlgOfflineShopPanel.CloseReal()
						return
				if self.interface.offlineShopBuilder:
					if self.interface.offlineShopBuilder.IsShow():
						self.interface.offlineShopBuilder.CloseReal()
						return
				net.SendOfflineShopButton()

		def ToggleClickOfflineShopButton(self):
			if self.dlgOfflineShopPanel:
				if self.dlgOfflineShopPanel.IsShow():
					self.dlgOfflineShopPanel.CloseReal()
					return
			if self.offlineShopBuilder:
				if self.offlineShopBuilder.IsShow():
					self.offlineShopBuilder.CloseReal()
					return
			net.SendOfflineShopButton()

	if app.__AUTO_CHAT__:
		def UpdateAutoChat(self, status):
			uiChat.SetStatusAutoChat(int(status))

	if app.ENABLE_SHOP_SEARCH_SYSTEM:
		def __MakePrivateShopSearchWindow(self):
			self.wndPrivateShopSearch = uiPrivateShopSearch.PrivateShopSearchDialog()
			self.wndPrivateShopSearch.LoadWindow()
			#self.wndPrivateShopSearch.Hide()

		def OpenPrivateShopSearch(self, type):
			if self.wndPrivateShopSearch == None:
				self.__MakePrivateShopSearchWindow()
				self.wndPrivateShopSearch.Open(type)
				return

			if self.wndPrivateShopSearch.IsShow():
				self.wndPrivateShopSearch.Hide()
			else:
				self.wndPrivateShopSearch.Open(type)
		def RefreshShopSearch(self):
			if self.wndPrivateShopSearch == None:
				self.__MakePrivateShopSearchWindow()
			self.wndPrivateShopSearch.RefreshMe()
			self.wndPrivateShopSearch.RefreshList()

	if app.ENABLE_SHOP_SEARCH_SYSTEM:
		def ShowShopSearch(self):
			try:
				interface = constInfo.GetInterfaceInstance()
				if interface:
					interface.OpenPrivateShopSearch(0)
			except:
				pass

	if app.ENABLE_ITEMSHOP:
		def MakeItemShopWindow(self):
			if self.wndItemShop == None:
				self.wndItemShop = uiItemShopNew.ItemShopWindow()
		def OpenItemShopWindow(self):
			self.MakeItemShopWindow()
			if self.wndItemShop.IsShow():
				self.wndItemShop.Close()
			else:
				self.wndItemShop.Open()
		def OpenItemShopMainWindow(self):
			self.MakeItemShopWindow()
			self.wndItemShop.Open()
			self.wndItemShop.LoadFirstOpening()
		def ItemShopHideLoading(self):
			self.MakeItemShopWindow()
			self.wndItemShop.Open()
			self.wndItemShop.CloseLoading()
		def ItemShopPurchasesWindow(self):
			self.MakeItemShopWindow()
			self.wndItemShop.Open()
			self.wndItemShop.OpenPurchasesWindow()
		def ItemShopUpdateItem(self, itemID, itemMaxSellingCount):
			self.MakeItemShopWindow()
			self.wndItemShop.UpdateItem(itemID, itemMaxSellingCount)
		def ItemShopSetDragonCoin(self,dragonCoin):
			self.MakeItemShopWindow()
			self.wndItemShop.SetDragonCoin(dragonCoin)
		def SetWheelItemData(self, cmd):
			self.MakeItemShopWindow()
			self.wndItemShop.SetWheelItemData(str(cmd))
		def OnSetWhell(self, giftIndex):
			self.MakeItemShopWindow()
			self.wndItemShop.OnSetWhell(int(giftIndex))
		def GetWheelGiftData(self, itemVnum, itemCount):
			self.MakeItemShopWindow()
			self.wndItemShop.GetWheelGiftData(int(itemVnum), int(itemCount))

	if app.ENABLE_12ZI:
		def SetBeadCount(self, value):
			if self.wndBead:
				self.wndBead.SetBeadCount(value)

		def NextBeadUpdateTime(self, value):
			if self.wndBead:
				self.wndBead.NextBeadUpdateTime(value)


	def HighlightSpecialStorageItem(self, inven_type, slot):
		if self.wndSpecialStorage:
			self.wndSpecialStorage.HighlightSlot(inven_type, slot)

	if app.ENABLE_MINI_GAME_YUTNORI:
		def ClickYutNoriButton(self):
			if self.yutNoriGame:
				self.yutNoriGame.Open()

		def MiniGameYutNoriProcess(self, type, data):
			if self.yutNoriGame:
				self.yutNoriGame.YutnoriProcess(type, data)

	def ToggleWorldBossWindow(self):
		if not self.wndWorldBoss:
			self.wndWorldBoss = uiworldboss.WorldBossWindow()

		if self.wndWorldBoss.IsShow():
			self.wndWorldBoss.Close()
		else:
			self.wndWorldBoss.Open()

	def UpdateWorldBossState(self, state, endTime, channel, mapIndex, bossVnum, myDamage, minDamage, rewardAvailable=0):
		if not self.wndWorldBoss:
			self.wndWorldBoss = uiworldboss.WorldBossWindow()
		self.wndWorldBoss.UpdateState(state, endTime, channel, mapIndex, bossVnum, myDamage, minDamage, rewardAvailable)

	def UpdateWorldBossDamage(self, myDamage, minDamage):
		if not self.wndWorldBoss:
			self.wndWorldBoss = uiworldboss.WorldBossWindow()
		self.wndWorldBoss.UpdateDamage(myDamage, minDamage)

	def ToggleReaperBossWindow(self):
		if not self.wndReaperBoss:
			self.wndReaperBoss = uibossreaper.ReaperBossWindow()

		if self.wndReaperBoss.IsShow():
			self.wndReaperBoss.Close()
		else:
			self.wndReaperBoss.Open()

	def UpdateReaperBossState(self, state, endTime, channel, mapIndex, bossVnum, myHits, rewardAvailable, currentDay=1, bossX=0, bossY=0):
		if not self.wndReaperBoss:
			self.wndReaperBoss = uibossreaper.ReaperBossWindow()
		self.wndReaperBoss.UpdateState(state, endTime, channel, mapIndex, bossVnum, myHits, rewardAvailable, currentDay, bossX, bossY)
	def UpdateReaperBossHits(self, myHits):
		if not self.wndReaperBoss:
			self.wndReaperBoss = uibossreaper.ReaperBossWindow()
		self.wndReaperBoss.UpdateHits(myHits)


	if app.ENABLE_RENDER_TARGET:
		def OpenRenderTargetWindow(self, renderType, vnum):
			if self.wndRenderTarget:
				self.wndRenderTarget.Open(renderType, vnum)


	if app.ENABLE_AURA_SYSTEM:
		def AuraWindowOpen(self, type):
			if self.wndAura.IsShow():
				return

			if self.inputDialog or self.privateShopBuilder.IsShow():# or shop.GetNameDialogOpen():
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.ACCE_NOT_OPEN_PRIVATE_SHOP)
				return

			if self.dlgRefineNew and self.dlgRefineNew.IsShow():
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.ACCE_NOT_OPEN_REFINE)
				return

			self.wndAura.Open(type)

			if not self.wndInventory.IsShow():
				self.wndInventory.Show()

		def AuraWindowClose(self):
			if not self.wndAura.IsShow():
				return

			self.wndAura.CloseWindow()


	if app.ENABLE_MESSENGER_RENEWAL:
		def GetMessengerHandler(self):
			if self.wndCommunity:
				return self.wndCommunity
			return self.wndMessenger

		def GetCommunityWindow(self):
			return self.wndCommunity

		def ToggleCommunity(self):
			if self.wndCommunity:
				if self.wndCommunity.IsShow():
					self.wndCommunity.Close()
				else:
					self.wndCommunity.Show()

		def __ApplyCommunityConnectionState(self, connectionState, syncServer=False):
			import community
			if syncServer and hasattr(community, "ForceSendChangeConnectionState"):
				community.ForceSendChangeConnectionState(connectionState)
			elif hasattr(community, "SetMainCharacterConnectionState"):
				community.SetMainCharacterConnectionState(connectionState)
			if self.wndCommunity:
				self.wndCommunity.ChangeMyConnectionState(connectionState, True)

		def SyncCommunityAutoHuntState(self, isAutoHunt):
			import community
			self._communityAutoHuntActive = bool(isAutoHunt)
			if isAutoHunt:
				self.__ApplyCommunityConnectionState(community.AUTO_HUNT, True)
			else:
				self.__ApplyCommunityConnectionState(community.CONNECT, True)