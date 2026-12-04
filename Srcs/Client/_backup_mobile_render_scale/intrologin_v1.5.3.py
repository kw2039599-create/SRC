import dbg
import app
import net
import ui
import ime
import snd
import wndMgr
import musicInfo
import serverInfo
import systemSetting
import ServerStateChecker
import localeInfo
import constInfo
import uiCommon
import time
import serverCommandParser
import uiScriptLocale
import background
import grp
import os
from intrologin_theme import (MobileCardPanel, MobileHeaderBanner, MobileFlatButton,
	MobileTouchInputBox, MobileRememberCheckBox, MobileTopIconBtn,
	MobileSocialButton, MobileBottomDatePill, MobileChannelRow)
INTERACTIVE_LOGIN = 1
IS_MOBILE = bool(getattr(app, "ENABLE_OPENGL", 0))
MOBILE_REGISTER = bool(IS_MOBILE and getattr(app, "MOBILE_REGISTER", 1))

# Mobile: what this file draws with grp, and the texts painted with _PaintText(), take the colours of
# the chosen colour preset (uimobiletheme.py). PC keeps the plain grp module.
uiMobileTheme = None
if IS_MOBILE:
	try:
		import uiMobileTheme
		grp = uiMobileTheme.GRP
	except:
		uiMobileTheme = None

def _PaintText(textLine, color):
	if uiMobileTheme:
		uiMobileTheme.Paint(textLine, color)
	else:
		textLine.SetPackedFontColor(color)
if IS_MOBILE:
	try:
		import mobileInput
	except:
		mobileInput = None
else:
	mobileInput = None

DISCORD_INVITE_URL = "https://discord.gg/xChpb4wRBm"
PRIVACY_POLICY_URL = "https://pub-9d9b6f14e1f345c98cb2d231a3471077.r2.dev/privacy.html"
PATCH_NOTES_DATE = "2026/12/04"
PATCH_NOTES_VERSIONS = [
	{
		"ver": "v1.5.3",
		"date": "2026/12/04",
		"title": "√œ«¡ √›÷· ⁄·Ï iPhone Ê iPad",
		"summary": [
			"√ÃÂ“… iPhone Ê iPad –«  «·‘«‘«  ›«∆ﬁ… «·œﬁ…  —”„ «··⁄»… »Õœ √ﬁ’Ï 1080 (Ê 1440 ··‹ iPad)°",
			"Ê ﬂ»¯—Â« «·‘«‘… ‰›”Â«° ·Õ—«—… √ﬁ· Ê»ÿ«—Ì… √ÿÊ·.",
		],
		"sections": [
			("«·√œ«¡", [
				"ï iPhone Pro Max: ⁄œœ ‰ﬁ«ÿ √ﬁ· »‰ÕÊ 30% ›Ì ﬂ· ≈ÿ«—.",
				"ï iPad Pro: ⁄œœ ‰ﬁ«ÿ √ﬁ· »‰ÕÊ 50% „⁄ »ﬁ«¡ «·’Ê—… Õ«œ….",
				"ï «··„” Ì»ﬁÏ ›Ì ‰›” «·„ﬂ«‰  „«„«.",
			]),
		],
	},
	{
		"ver": "v1.5.2",
		"date": "2026/12/04",
		"title": "√œ«¡ √›÷· ⁄·Ï «·‘«‘«  ⁄«·Ì… «·œﬁ…",
		"summary": [
			"«·ÂÊ« › –«  «·‘«‘«  ›«∆ﬁ… «·œﬁ…  —”„ «··⁄»… »œﬁ… 1080 Ê ﬂ»¯—Â« «·‘«‘… ‰›”Â«°",
			"·Õ—«—… √ﬁ· Ê»ÿ«—Ì… √ÿÊ· œÊ‰ ›—ﬁ „·ÕÊŸ ›Ì «·’Ê—….",
		],
		"sections": [
			("«·√œ«¡", [
				"ï «·ÂÊ« › »œﬁ… √⁄·Ï „‰ 1080: ⁄œœ ‰ﬁ«ÿ √ﬁ· »‰ÕÊ 44% ›Ì ﬂ· ≈ÿ«—.",
				"ï «·√ÃÂ“… «··ÊÕÌ…: Õœ √⁄·Ï (1440) · »ﬁÏ «·’Ê—… Õ«œ… ⁄·Ï «·‘«‘«  «·ﬂ»Ì—….",
				"ï ÂÊ« › 1080 Ê„« œÊ‰Â«: ·«  €ÌÌ—.",
			]),
		],
	},
	{
		"ver": "v1.5.1",
		"date": "2026/12/04",
		"title": "Ê÷ÊÕ √ﬂ»— ⁄‰œ Õ–› «·Õ”«»",
		"summary": [
			"‰«›–… Õ–› «·Õ”«»  Ê÷Õ «·¬‰ √‰ «·Õ–› Ì „ Œ·«· 7 √Ì«„°",
			"Ê√‰  ”ÃÌ· «·œŒÊ· ﬁ»·Â« Ì·€Ì «·ÿ·» ÊÌ⁄Ìœ Õ”«»ﬂ.",
		],
		"sections": [
			("«·Õ”«»", [
				"ï ÌıÕ–› «·Õ”«» Ê»Ì«‰« Â ‰Â«∆Ì« Œ·«· 7 √Ì«„ „‰ «·ÿ·».",
				"ï Ì„ﬂ‰ﬂ ≈·€«¡ «·ÿ·» » ”ÃÌ· «·œŒÊ· Ê √ﬂÌœ «·«” ⁄«œ… ﬁ»· –·ﬂ.",
				"ï  Õ”Ì‰  Ê·Ìœ «·Õ”«»«  «· ·ﬁ«∆Ì… · ﬂÊ‰ ›—Ìœ… œ«∆„«.",
			]),
		],
	},
	{
		"ver": "v1.5.0",
		"date": "2026/12/04",
		"title": "«” ⁄«œ… «·Õ”«» Ê—«»ÿ Discord «·ÃœÌœ",
		"summary": [
			"Õ„«Ì… √ﬁÊÏ ·«” ⁄«œ… «·Õ”«» „⁄ —”«·… Ê«÷Õ… ⁄‰œ «·ÕŸ— «·„ƒﬁ °",
			"Ê—«»ÿ Discord «·ÃœÌœ ··œ⁄„ „ÊÃÊœ ›Ì ‘«‘… «·œŒÊ·.",
		],
		"sections": [
			("«·Õ”«»", [
				"ï »⁄œ 5 „Õ«Ê·«  Œ«ÿ∆… ·«” ⁄«œ… «·Õ”«»  ‰ Ÿ— 15 œﬁÌﬁ… À„  Õ«Ê· „Ãœœ«.",
				"ï ≈‰ ·„   –ﬂ— »Ì«‰« ﬂ «› Õ  –ﬂ—… œ⁄„ ›Ì Discord.",
			]),
			("Discord", [
				"ï “— Discord ›Ì ‘«‘… «·œŒÊ· Ì› Õ Œ«œ„‰« «·ÃœÌœ.",
			]),
		],
	},
	{
		"ver": "v1.4.9",
		"date": "2026/12/04",
		"title": " Õﬂ„ ÃœÌœ »«·Õ—ﬂ… ÊÕ„«Ì… √ﬁÊÏ ··Õ”«»",
		"summary": [
			"⁄’« «·Õ—ﬂ… √’»Õ   ŸÂ—  Õ  ≈’»⁄ﬂ √Ì‰„« ÷€ÿ  Ì”«— «·‘«‘…°",
			"Ê«·—”Ê„«  «·⁄«·Ì… √’»Õ  «·≈⁄œ«œ «·«› —«÷Ì° „⁄  Õ”Ì‰«  ·√„«‰ «·Õ”«».",
		],
		"sections": [
			("«·Õ—ﬂ…", [
				"ï «÷€ÿ Ê«”Õ» ›Ì √Ì „ﬂ«‰ Ì”«— «·‘«‘… · ŸÂ— ⁄’« «·Õ—ﬂ…  Õ  ≈’»⁄ﬂ.",
				"ï «·‰ﬁ—… «·”—Ì⁄… ⁄·Ï «·√—÷ „« “«·   Õ—ﬂ ‘Œ’Ì ﬂ ≈·Ï «·„ﬂ«‰.",
				"ï  œÊÌ— «·ﬂ«„Ì—« „‰ «·ÃÂ… «·Ì„‰Ï „‰ «·‘«‘….",
			]),
			("«·—”Ê„« ", [
				"ï «·—”Ê„«  «·⁄«·Ì… ÂÌ «·≈⁄œ«œ «·«› —«÷Ì ÊÌ„ﬂ‰  €ÌÌ—Â« „‰ «·ŒÌ«—« .",
			]),
			("«·Õ”«»", [
				"ï  €ÌÌ— «·»—Ìœ √Ê ﬂÊœ «·√„«‰ Ì ÿ·» ﬂ·„… «·„—Ê— «·Õ«·Ì….",
				"ï ﬂ·„… «·„—Ê— «·„Õ›ÊŸ… ⁄·Ï ÃÂ«“ﬂ   €Ì— ›ﬁÿ »⁄œ  √ﬂÌœ «·Œ«œ„.",
				"ï ÿ·» Õ–› «·Õ”«» Ì»ﬁÌ »Ì«‰« Â „Õ›ÊŸ… ·  „ﬂ‰ „‰ ≈·€«¡ «·ÿ·».",
			]),
			("≈’·«Õ« ", [
				"ï —”«∆· «· ‰»ÌÂ ›Ì ‘«‘… «·œŒÊ·  ŸÂ— ›Êﬁ «·‰Ê«›–.",
			]),
		],
	},
	{
		"ver": "v1.4.8",
		"date": "2026/12/04",
		"title": "√“—«— √Âœ√ ÊŒ—Ìÿ… „’€¯—… ÃœÌœ…",
		"summary": [
			"√“—«— «·‘—Ìÿ «·⁄·ÊÌ Ê«·Ê’Ê· «·”—Ì⁄ »—„Ê“ »Ì÷«¡ Â«œ∆… »œÊ‰ √·Ê«‰ „‘  …°",
			"Ê≈ÿ«— ÃœÌœ ··Œ—Ìÿ… «·„’€¯—… Ê«·ÿﬁ” »Ã«‰»Â« „»«‘—….",
		],
		"sections": [
			("«·√“—«—", [
				"ï —„Ê“ »Ì÷«¡ Ê«÷Õ… ⁄·Ï Œ·›Ì… œ«ﬂ‰… Â«œ∆….",
				"ï “— «·√Õœ«À √’»Õ ¬Œ— “— ›Ì «·‘—Ìÿ «·⁄·ÊÌ.",
			]),
			("«·Œ—Ìÿ… «·„’€¯—…", [
				"ï ≈ÿ«— ÃœÌœ „⁄ ⁄·«„… «·‘„«· Ê√“—«—  ﬂ»Ì— Ê ’€Ì— ÃœÌœ… Ê·ÊÕ… ··≈Õœ«ÀÌ« .",
				"ï «·”«⁄… Ê«·ÿﬁ” »Ã«‰» «·Œ—Ìÿ… „»«‘—….",
			]),
			("„ Ã— «·»‰Êœ", [
				"ï “— „⁄«Ì‰… ··»‰Êœ «· Ì Ì„ﬂ‰  Ã—» Â« ⁄·Ï ‘Œ’Ì ﬂ.",
			]),
		],
	},
	{
		"ver": "v1.4.7",
		"date": "2026/12/04",
		"title": "√“—«— «·Ê«ÃÂ… «·ÃœÌœ…",
		"summary": [
			"√“—«— «·‘—Ìÿ «·⁄·ÊÌ Ê’›Õ… «·Ê’Ê· «·”—Ì⁄ „—”Ê„… „‰ ÃœÌœ »ÿ«»⁄ «··⁄»… «·ﬂ·«”ÌﬂÌ°",
			"Ê«·‰Ê«›– √’»Õ  √ﬂÀ— ‘›«›Ì… ﬁ·Ì·«.",
		],
		"sections": [
			("«·√“—«—", [
				"ï √“—«— œ«∆—Ì… »≈ÿ«— „⁄œ‰Ì ÊÊÃÂ ﬁ—„“Ì Ê—„Ê“ Ê«÷Õ… ›Ì «·‘—Ìÿ «·⁄·ÊÌ.",
				"ï —„Ê“ ÃœÌœ… À„«‰Ì… «·√÷·«⁄ ›Ì ’›Õ… «·Ê’Ê· «·”—Ì⁄.",
			]),
			("«·‰Ê«›–", [
				"ï Œ·›Ì… «·‰Ê«›– √ﬂÀ— ‘›«›Ì… ﬁ·Ì·« · —Ï «··⁄»… „‰ Œ·›Â«.",
			]),
			("«·’Ìœ «· ·ﬁ«∆Ì", [
				"ï »œÊ‰ «·’Ìœ «· ·ﬁ«∆Ì «·„„Ì“  ŸÂ— Œ«‰«  «·„Â«—«  Ê«·Ã—⁄«  „ﬁ›·… „⁄ ‘—Õ ÿ—Ìﬁ… › ÕÂ«.",
			]),
		],
	},
	{
		"ver": "v1.4.6",
		"date": "2026/12/04",
		"title": "„ Ã— «·»‰Êœ «·ÃœÌœ ··ÃÊ«·",
		"summary": [
			"’›Õ… „ Ã— ÃœÌœ… ‘›«›… ›Êﬁ «··⁄»…: »ÿ«ﬁ«  ﬂ»Ì—… »’Ê—… «·»‰œ ÊÊ’›Â Ê”⁄—Â°",
			"Ê ’‰Ì›«  Ê»ÕÀ Ê”Õ» »«·≈’»⁄.",
		],
		"sections": [
			("«·„ Ã—", [
				"ï »ÿ«ﬁ«  Ê«÷Õ… ·ﬂ· »‰œ: «·’Ê—…° «·«”„° «·Ê’›° «·”⁄— Ê«·Œ’„.",
				"ï «· ’‰Ì›«  ›Ì ⁄„Êœ Ã«‰»Ì Ê«· ’‰Ì›«  «·›—⁄Ì… ﬂ√“—«— ›Ì «·√⁄·Ï.",
				"ï »ÕÀ »«·«”„ ›Ì ﬂ· «·»‰Êœ° Ê’›Õ… ··⁄—Ê÷° Ê”Ã· ·„‘ —Ì« ﬂ.",
				"ï «÷€ÿ ⁄·Ï «·»‰œ ·ﬁ—«¡… Ê’›Â ﬂ«„·« Ê«Œ Ì«— «·ﬂ„Ì… À„ «·‘—«¡.",
			]),
			(" ‰»ÌÂ", [
				"ï «·„ Ã— Ì Õﬁﬁ „‰ —’Ìœﬂ ﬁ»· «·‘—«¡ ÊÌ⁄—÷ «·≈Ã„«·Ì »Ê÷ÊÕ.",
			]),
		],
	},
	{
		"ver": "v1.4.5",
		"date": "2026/12/04",
		"title": "“— «·≈€·«ﬁ Ê‰«›–… «·„⁄œ« ",
		"summary": [
			"“— «·≈€·«ﬁ «·ﬂ»Ì— Ÿ«Â— «·¬‰ ›⁄·« ›Êﬁ ‘—Ìÿ «·⁄‰Ê«‰°",
			"Ê‰«›–… «·„⁄œ«  „€·ﬁ… ›Ì «·»œ«Ì… Ê »ﬁÏ „› ÊÕ… ≈–« › Õ Â«.",
		],
		"sections": [
			("«·‰Ê«›–", [
				"ï ≈’·«Õ ‰Â«∆Ì: “— «·≈€·«ﬁ Ìı—”„ ›Êﬁ ‘—Ìÿ «·⁄‰Ê«‰ ›Ì ﬂ· «·‰Ê«›–.",
			]),
			("«·ÕﬁÌ»…", [
				"ï ‰«›–… «·„⁄œ«  „€·ﬁ… ⁄‰œ › Õ «·ÕﬁÌ»… ·√Ê· „—….",
				"ï «› ÕÂ« »“— «·„⁄œ«  √”›· «·ÕﬁÌ»… Ê” »ﬁÏ „› ÊÕ… ›Ì «·„—«  «· «·Ì….",
			]),
		],
	},
	{
		"ver": "v1.4.4",
		"date": "2026/12/04",
		"title": "≈’·«Õ«  “— «·≈€·«ﬁ Ê«·œ·Ì·",
		"summary": [
			"“— «·≈€·«ﬁ «·ﬂ»Ì— ÌŸÂ— «·¬‰ ›Êﬁ ‘—Ìÿ «·⁄‰Ê«‰ ›Ì ﬂ· «·‰Ê«›–°",
			"Ê«·œ·Ì· Ì ⁄—¯› ⁄·Ï › Õ «·„Â„… „‰ ﬁ«∆„… «·„Â«„.",
		],
		"sections": [
			("«·‰Ê«›–", [
				"ï ≈’·«Õ: “— «·≈€·«ﬁ ﬂ«‰ Ì⁄„· ·ﬂ‰Â „Œ›Ì Œ·› ‘—Ìÿ «·⁄‰Ê«‰.",
			]),
			("«·œ·Ì·", [
				"ï › Õ «·„Â„… „‰ ﬁ«∆„… «·„Â«„ ÌıÕ ”» ›Ê—« ›Ì ŒÿÊ… «·—”«·… «·√Ê·Ï Ê„Â„… «· œ—Ì».",
				"ï «·œ·Ì· Ì„—¯— ﬁ«∆„… «·„Â«„ Õ Ï  ŸÂ— «·„Â„… «·„ÿ·Ê»… ÊÌ‘Ì— ≈·ÌÂ« »œﬁ….",
				"ï ≈–« ﬂ«‰  ‰«›–… «·„⁄œ«  „Œ›Ì…° Ì‘Ì— «·œ·Ì· ≈·Ï “— «·„⁄œ«  √Ê·«.",
			]),
			("ﬁ«∆„… «·„Â«„", [
				"ï ·„”… „⁄ Õ—ﬂ… »”Ìÿ… ··≈’»⁄  › Õ «·„Â„… Ê·«  ı⁄œ¯ ”Õ»«.",
			]),
		],
	},
	{
		"ver": "v1.4.3",
		"date": "2026/12/04",
		"title": "«·ÕﬁÌ»…: √“—«— ÃœÌœ… Ê—„Ê“ «·„⁄œ« ",
		"summary": [
			"‘—Ìÿ ⁄‰Ê«‰ ﬁ—„“Ì »⁄—÷ «·‰«›–… Ê“— ≈€·«ﬁ √ﬂ»—° Ê’› √“—«— ÃœÌœ √”›· «·ÕﬁÌ»…°",
			"Ê—„“ ›Ì ﬂ· Œ«‰… „⁄œ«  ÌÊ÷¯Õ «·ﬁÿ⁄… «·„‰«”»… ·Â«.",
		],
		"sections": [
			("«·ÕﬁÌ»…", [
				"ï “— «· — Ì» «‰ ﬁ· ≈·Ï √”›· «·ÕﬁÌ»… » ’„Ì„ ÃœÌœ.",
				"ï “— ÃœÌœ »Ã«‰»Â ·≈ŸÂ«— ‰«›–… «·„⁄œ«  √Ê ≈Œ›«∆Â«.",
			]),
			("«·„⁄œ« ", [
				"ï —„“ »«Â  ›Ì ﬂ· Œ«‰… ›«—€…: ”Ì›° œ—⁄° ŒÊ–…° Õ–«¡ Ê€Ì—Â«.",
			]),
			("«·‰Ê«›–", [
				"ï ‘—Ìÿ «·⁄‰Ê«‰ Ì€„ﬁ ‰ÕÊ «·ÿ—›Ì‰° Ê“— «·≈€·«ﬁ ’«— √ﬂ»— ›Ì ﬂ· «·‰Ê«›–.",
			]),
		],
	},
	{
		"ver": "v1.4.2",
		"date": "2026/12/04",
		"title": " ’„Ì„ „·ﬂÌ ÃœÌœ ··Ê«ÃÂ…",
		"summary": [
			"≈⁄«œ… —”„ ﬂ«„·… ·’Ê— «·Ê«ÃÂ… »ÿ«»⁄ „·ﬂÌ: ≈ÿ«—«  —„«œÌ… œ«ﬂ‰…° ‘—Ìÿ ⁄‰Ê«‰ ﬁ—„“Ì",
			"ÊŒ«‰«  „—»⁄… Ê«÷Õ…. «·Ê÷⁄ «·ﬂ·«”ÌﬂÌ Ì⁄Ìœ «·‘ﬂ· «·ﬁœÌ„.",
		],
		"sections": [
			("«·ÕﬁÌ»… Ê«·„⁄œ« ", [
				"ï Œ«‰«  „—»⁄… œ«ﬂ‰… Ê«÷Õ… »œ· «·Œ«‰«  «·ﬁœÌ„….",
				"ï Œ·›Ì… ÃœÌœ… ·‰«›–… «·„⁄œ«  „⁄ Œ«‰… Ê«÷Õ… ·ﬂ· ﬁÿ⁄….",
				"ï  »ÊÌ»«  —„«œÌ… ÃœÌœ…: «· »ÊÌ» «·„Œ «— √› Õ ·Ê‰«.",
			]),
			("«·‰Ê«›– Ê«·√“—«—", [
				"ï ≈ÿ«— œ«ﬂ‰ ÃœÌœ ·ﬂ· «·‰Ê«›– »Œÿ —„«œÌ —›Ì⁄.",
				"ï √“—«— —„«œÌ… ÃœÌœ… »À·«À Õ«·«  Ê«÷Õ….",
			]),
			("„ Ã— ≈Ìﬂ«—Ê”", [
				"ï ≈ÿ«— «·„ Ã— Ê‘—Ìÿ «·⁄‰Ê«‰ Ê«·Œ«‰«  »‰›” «· ’„Ì„ «·„·ﬂÌ.",
			]),
		],
	},
	{
		"ver": "v1.4.1",
		"date": "2026/12/04",
		"title": "Ê«ÃÂ… √Õ„— œ«ﬂ‰ Ê«·’Ìœ «· ·ﬁ«∆Ì",
		"summary": [
			" ’„Ì„ √Õ„— œ«ﬂ‰ „ÊÕ¯œ ·≈ÿ«—«  «·‰Ê«›– Ê«·√“—«— Ê«·Œ«‰« ° Ê’›Õ«  ÃœÌœ… ··’Ìœ",
			"«· ·ﬁ«∆Ì ÊﬁÊ«∆„ «·«” À‰«¡ Ê«·ÕŸ—. «·Ê÷⁄ «·ﬂ·«”ÌﬂÌ Ì⁄Ìœ «·‘ﬂ· «·ﬁœÌ„.",
		],
		"sections": [
			("«·Ê«ÃÂ…", [
				"ï ≈ÿ«—«  «·‰Ê«›– Ê«·√“—«— Ê«· »ÊÌ»«  Ê«·Œ«‰«  » ’„Ì„ √Õ„— œ«ﬂ‰ „ÊÕ¯œ.",
				"ï “—¯«‰ ÃœÌœ«‰ √⁄·Ï «·‘«‘…: «·»ÕÀ ⁄‰ „Ã„Ê⁄… Ê„‰ÿﬁ… «·ﬁ «·.",
				"ï ≈“«·… «·√“—«— «·’€Ì—…  Õ  «·Œ—Ìÿ… «·„’€¯—… Ê’Ê—… «·›⁄«·Ì«  «·⁄«∆„….",
			]),
			("«·’Ìœ «· ·ﬁ«∆Ì", [
				"ï ’›Õ… ÃœÌœ…: “—  ‘€Ì· ﬂ»Ì— Ê„› «Õ Ê«÷Õ ·ﬂ· ŒÌ«—.",
				"ï «÷€ÿ Œ«‰… ›«—€… Ê«Œ — «·„Â«—… √Ê «·Ã—⁄… „»«‘—… »œ· «·”Õ».",
				"ï  ⁄œÌ·  ÊﬁÌ  ﬂ· Œ«‰… »“—¯Ì - Ê +° Ê≈ŸÂ«— ‰ÿ«ﬁ «·»ﬁ«¡ ›Ì «·„ﬂ«‰ ⁄·Ï «·√—÷.",
			]),
			("›· — «·«· ﬁ«ÿ", [
				"ï ﬁÊ«∆„ «·«” À‰«¡ Ê«·ÕŸ— »’›Õ… ﬂ»Ì—…: «ﬁ —«Õ«  »«·÷€ÿ Ê“— Õ–› ﬂ»Ì— ·ﬂ· »‰œ.",
			]),
			("≈’·«Õ« ", [
				"ï ·ÊÕ… «·›⁄«·Ì«   ⁄—÷ ’Ê—… ﬂ· ›⁄«·Ì… ÊﬁÌ„ Â« („À· ‰”»… «·Œ»—…).",
				"ï ⁄«œ  Œ·›Ì… ‘«‘… «·œŒÊ· ≈·Ï —√” «· ‰Ì‰ ﬂ„« ﬂ«‰ .",
				"ï «·÷€ÿ ⁄·Ï «·Ì«‰€ √Ê «·‘Ìﬂ ›Ì «·ÕﬁÌ»… ·„ Ì⁄œ Ì› Õ ‰«›–… („ÊÃÊœ… ›Ì «·Ê’Ê· «·”—Ì⁄).",
			]),
		],
	},
	{
		"ver": "v1.4.0",
		"date": "2026/12/04",
		"title": "«·›⁄«·Ì«  Ê«·Œ—Ìÿ… ÊﬂÌ„Ì«¡ ÕÃ— «· ‰Ì‰",
		"summary": [
			"·ÊÕ… ›⁄«·Ì«  ÃœÌœ…° Œ—Ìÿ… ﬂ»Ì—… »÷€ÿ… „ÿÊ¯·…° Ê«·„‘Ì «· ·ﬁ«∆Ì ≈·Ï √Ì ‰ﬁÿ…°",
			"„⁄  ’„Ì„ ÃœÌœ ·‰«›–… ﬂÌ„Ì«¡ ÕÃ— «· ‰Ì‰.",
		],
		"sections": [
			("«·›⁄«·Ì« ", [
				"ï “— ÃœÌœ √⁄·Ï «·‘«‘… Ì› Õ ·ÊÕ… „‰“·ﬁ…: «·›⁄«·Ì«  «·‰‘ÿ… ÊÃœÊ· «·ÌÊ„ Ê«·√·⁄«».",
				"ï ÷Ê¡ ’€Ì— ⁄·Ï «·“— ⁄‰œ ÊÃÊœ ›⁄«·Ì… ‰‘ÿ….",
			]),
			("«·Œ—Ìÿ…", [
				"ï «÷€ÿ „ÿÊ¯·« ⁄·Ï «·Œ—Ìÿ… «·„’€¯—… ·⁄—÷ Œ—Ìÿ… «·„‰ÿﬁ… ﬂ»Ì—…° Ê«—›⁄ ≈’»⁄ﬂ ·≈Œ›«∆Â«.",
				"ï «÷€ÿ ⁄·Ï √Ì ‰ﬁÿ… ›Ì «·Œ—Ìÿ… ·Ì„‘Ì »ÿ·ﬂ ≈·ÌÂ«  ·ﬁ«∆Ì« „ Ã‰»« «·⁄Ê«∆ﬁ.",
				"ï ¬À«— √ﬁœ«„ –Â»Ì…  —”„ ·ﬂ «·ÿ—Ìﬁ Õ Ï «·Ê’Ê·.",
			]),
			("ﬂÌ„Ì«¡ ÕÃ— «· ‰Ì‰", [
				"ï ‰«›–… ⁄—Ì÷… ÃœÌœ…: «·√ÕÃ«— «·”»⁄… ÕÊ· «·‘⁄«—° Ê«·ÕﬁÌ»… » »ÊÌ»«  «·√‰Ê«⁄ Ê«·œ—Ã« .",
				"ï Ì„ﬂ‰ › Õ «·‰«›–… Ê«” ⁄—«÷Â« ﬁ»· ≈ „«„ «·„Â„….",
			]),
			("≈’·«Õ« ", [
				"ï ≈’·«Õ ⁄œ„ ŸÂÊ— «·‘Œ’Ì… ›Ì ‘«‘… ≈‰‘«¡ «·‘Œ’Ì….",
				"ï «··Ê‰ «·–Â»Ì ÂÊ «·«› —«÷Ì „‰ ÃœÌœ° Ê«·√“—ﬁ Ê«·“„—œÌ √’»Õ« √€„ﬁ.",
				"ï ”Ã· «· ÕœÌÀ«  Ìı ’›Õ «·¬‰ »«·”Õ».",
			]),
		],
	},
	{
		"ver": "v1.3.9",
		"date": "2026/12/03",
		"title": "‘«‘«  «·œŒÊ· Ê«·‘Œ’Ì«  Ê√·Ê«‰ «·Ê«ÃÂ…",
		"summary": [
			"‘«‘«  «Œ Ì«— Ê≈‰‘«¡ «·‘Œ’Ì… » ’„Ì„ ÃœÌœ° Ê»ÿ·ﬂ Ìﬁ› «·¬‰ œ«Œ· ⁄«·„ «··⁄»…°",
			"„⁄ À·«À… √·Ê«‰ ··Ê«ÃÂ…  Œ «— „‰Â« „« Ì‰«”»ﬂ.",
		],
		"sections": [
			("‘«‘«  «·‘Œ’Ì« ", [
				"ï «·‘Œ’Ì…  ﬁ› ⁄·Ï √—÷ «·Œ—Ìÿ… œ«Œ· ⁄«·„ «··⁄»….",
				"ï  ’„Ì„ ÃœÌœ ·»ÿ«ﬁ«  «·‘Œ’Ì«  Ê«·›∆«  „⁄ √“—«— √ﬂ»— ··„”.",
				"ï Œ·›Ì… ‘«‘… «·œŒÊ·   €Ì— ⁄‘Ê«∆Ì« „⁄ ﬂ·  ‘€Ì· ··⁄»….",
			]),
			("«·Ê«ÃÂ…", [
				"ï À·«À… √·Ê«‰ ··Ê«ÃÂ…: –Â»Ì° √“—ﬁ œ«ﬂ‰° “„—œÌ œ«ﬂ‰ („‰ ≈⁄œ«œ«  Ê«ÃÂ… «·ÃÊ«·).",
				"ï ≈’·«Õ ⁄œ„ ŸÂÊ— «·‰’ «·„ﬂ Ê» ›Ì Œ«‰ Ì «”„ «·„” Œœ„ Êﬂ·„… «·„—Ê—.",
			]),
			("«·ﬁÊ«⁄œ Ê«·Œ’Ê’Ì…", [
				"ï ﬁÊ«⁄œ «··⁄»…  ı⁄—÷ ﬂ«„·… ··ﬁ—«¡… ﬁ»· ≈‰‘«¡ √Ê· Õ”«» ⁄·Ï «·ÃÂ«“.",
			]),
		],
	},
	{
		"ver": "v1.3.8",
		"date": "2026/12/02",
		"title": " ÕœÌÀ ⁄«·„ √Ê‰·«Ì‰ - ‰Ÿ«„ «·Õ”«»«  Ê«·Õ„«Ì…",
		"summary": [
			" „  Õ”Ì‰  Ã—»… «·œŒÊ· Ê≈‰‘«¡ «·Õ”«»«  ⁄·Ï «·ÂÊ« › «·–ﬂÌ…° „⁄ ≈÷«›…",
			"‰Ÿ«„ Õ„«Ì… «·Õ”«» »«·»—Ìœ «·≈·ﬂ —Ê‰Ì Ê·ÊÕ… ≈œŒ«· ﬂÊœ «·√„«‰ «·—ﬁ„Ì….",
		],
		"sections": [
			("«·Õ”«»«  Ê«·√„«‰", [
				"ï ≈‰‘«¡ Õ”«»  ·ﬁ«∆Ì: ⁄‰œ  Õ„Ì· «··⁄»… ·√Ê· „—… Ì „  ÃÂÌ“ Õ”«»ﬂ ÊÕ›ŸÂ  ·ﬁ«∆Ì«.",
				"ï ·ÊÕ… ﬂÊœ «·√„«‰ (PIN): ≈÷«›… ·ÊÕ… √—ﬁ«„  ›«⁄·Ì… ·≈œŒ«· ﬂÊœ «·Õ–› Ê«·√„«‰ »”ÂÊ·….",
				"ï «” ⁄«œ… «·Õ”«»: ≈„ﬂ«‰Ì… «” —Ã«⁄ «”„ «·„” Œœ„ √Ê  ⁄ÌÌ‰ ﬂ·„… „—Ê— ÃœÌœ… „‰ ‘«‘… «·œŒÊ·.",
				"ï ≈œ«—… «·Õ”«»: ≈÷«›… ﬁ”„ Œ«’ ›Ì «·≈⁄œ«œ«  ·—»ÿ «·»—Ìœ «·≈·ﬂ —Ê‰Ì √Ê ÃœÊ·… Õ–› «·Õ”«».",
			]),
			("Ê«ÃÂ… «·„” Œœ„ Ê«·√œ«¡", [
				"ï  ÕœÌÀ ‰«›–… ”Ã· «· ÕœÌÀ«  Ê‰Ê«›– «·« ’«· »«·Œ«œ„ » ’„Ì„ ÕœÌÀ „ ‰«”ﬁ.",
				"ï  Õ”Ì‰ «” Ã«»… «··„” ÊÀ»«  «·≈ÿ«—«  √À‰«¡ «· ‰ﬁ· »Ì‰ «·ﬁ‰Ê« .",
			]),
		],
	},
	{
		"ver": "v1.3.7",
		"date": "2026/11/29",
		"title": "’›Õ«  «·≈⁄œ«œ«  «·ÃœÌœ…",
		"summary": [
			"≈⁄«œ…  ’„Ì„ ﬂ«„·… ·‰«›–… «·≈⁄œ«œ«  ⁄·Ï «·ÂÊ« ›: ’›Õ«  Ê«”⁄… Ê√“—«— ﬂ»Ì—…",
			"»œ· «·‰«›–… «·’€Ì—… «·ﬁœÌ„….",
		],
		"sections": [
			("«·≈⁄œ«œ« ", [
				"ï ﬂ·  »ÊÌ» √’»Õ ’›Õ… ﬂ«„·… »»ÿ«ﬁ«  Ê«÷Õ… ·ﬂ· ﬁ”„.",
				"ï √“—«— «Œ Ì«— Ê√‘—ÿ…  „—Ì— ﬂ»Ì—…  ‰«”» «·≈’»⁄.",
				"ï  ’›Õ «·’›Õ«  »«·”Õ» „⁄ Õ—ﬂ… «‰”Ì«»Ì….",
				"ï ›· — «·«· ﬁ«ÿ Ê≈⁄œ«œ«  Ê«ÃÂ… «·ÃÊ«· »«· ’„Ì„ «·ÃœÌœ ‰›”Â.",
			]),
		],
	},
	{
		"ver": "v1.3.6",
		"date": "2026/11/26",
		"title": "‰«›–… «·‘Œ’Ì… Ê„‰’… «·»ÿ·",
		"summary": [
			"„‰’… À·«ÀÌ… «·√»⁄«œ  ⁄—÷ »ÿ·ﬂ »⁄ «œÂ «·Õ«·Ì œ«Œ· ‰«›–… «·‘Œ’Ì….",
		],
		"sections": [
			("‰«›–… «·‘Œ’Ì…", [
				"ï «”Õ» · œÊÌ— «·»ÿ·° „⁄ √“—«— ··ÂÃÊ„ Ê«” ⁄—«÷ «·„Â«—«  Ê«· ﬁ—Ì».",
				"ï «·»ÿ· Ì” ⁄—÷ ÷—»« Â Ê„Â«—« Â  ·ﬁ«∆Ì«.",
				"ï ﬁÊ«∆„ «·„Â«„ Ê ›«’Ì· «·‘Œ’Ì…  ı ’›Õ »«·”Õ».",
			]),
		],
	},
	{
		"ver": "v1.3.5",
		"date": "2026/11/22",
		"title": "«·À·Ã Ì€ÿÌ «·√—÷",
		"summary": [
			"⁄‰œ  ”«ﬁÿ «·À·Ã   ﬂÊ‰ »ﬁ⁄ À·ÃÌ… ⁄·Ï «·√—÷ Ê ﬂ»—  œ—ÌÃÌ«°",
			"À„  –Ê» ‘Ì∆« ›‘Ì∆« »⁄œ  Êﬁ›Â.",
		],
		"sections": [
			("«·ÿﬁ”", [
				"ï «·À·Ã Ì —«ﬂ„ ⁄·Ï «·√—÷ ⁄·Ï ‘ﬂ· »ﬁ⁄ ÿ»Ì⁄Ì… ÊÌ–Ê» „⁄ «·Êﬁ .",
				"ï «·„ÿ— Ì–Ì» «·À·Ã √”—⁄° Ê«·Œ—«∆ÿ «·’Õ—«ÊÌ… ·« Ì’·Â« «·À·Ã.",
			]),
		],
	},
	{
		"ver": "v1.3.4",
		"date": "2026/11/19",
		"title": "œÊ—… «··Ì· Ê«·‰Â«— Ê«·ÿﬁ”",
		"summary": [
			"⁄«·„ «··⁄»… Ì €Ì— «·¬‰  ·ﬁ«∆Ì« »Ì‰ «·›Ã— Ê«·‰Â«— Ê«·€—Ê» Ê«··Ì·°",
			"„⁄ ÿﬁ” „ ‰Ê⁄: ’ÕÊ Ê€ÌÊ„ Ê„ÿ— Ê⁄Ê«’› Ê÷»«» ÊÀ·ÊÃ.",
		],
		"sections": [
			("«·Êﬁ  Ê«·ÿﬁ”", [
				"ï ”„«¡ „ €Ì—… „⁄ «‰ ﬁ«·«  ‰«⁄„… »Ì‰ √Êﬁ«  «·ÌÊ„.",
				"ï ”«⁄… ’€Ì—… »Ã«‰» «·Œ—Ìÿ… «·„’€—…  ⁄—÷ «·Êﬁ  ÊÕ«·… «·ÿﬁ”.",
				"ï Ì„ﬂ‰ﬂ  €ÌÌ— ÿÊ· «·ÌÊ„ „‰ 10 ≈·Ï 60 œﬁÌﬁ… „‰ «·≈⁄œ«œ« .",
			]),
		],
	},
	{
		"ver": "v1.3.3",
		"date": "2026/11/16",
		"title": " ÕœÌÀ ⁄«·„ √Ê‰·«Ì‰ - ≈ÿ·«ﬁ ‰”Œ… «·ÂÊ« › «·–ﬂÌ…",
		"summary": [
			"≈ÿ·«ﬁ «·‰”Œ… «·—”„Ì… ··ÂÊ« › «·–ﬂÌ… (Android & iOS) „⁄ œ⁄„ ﬂ«„·",
			"·√“—«— «· Õﬂ„ «·„Œ’’…° «·œ—œ‘… «·’Ê Ì…° Ê«·„ Ã— «·√Ê›·«Ì‰.",
		],
		"sections": [
			("«·ÂÊ« › «·–ﬂÌ… Ê«· Õﬂ„", [
				"ï ≈÷«›… ⁄’«  Õﬂ„ (Joystick) »‹ 360 œ—Ã… „⁄ ﬂ«„Ì—« ”Ì‰„«∆Ì… Ê ﬁ—Ì» »≈’»⁄Ì‰.",
				"ï ≈„ﬂ«‰Ì…  Œ’Ì’ „Ê«ﬁ⁄ Ê√ÕÃ«„ Ê‘›«›Ì… Ã„Ì⁄ √“—«— «·ﬁ «· Ê«·„Â«—« .",
				"ï ≈÷«›… ŒÌ«— «· »œÌ· «·›Ê—Ì »Ì‰ «·Ê«ÃÂ… «·ÕœÌÀ… Ê«·‰„ÿ «·ﬂ·«”ÌﬂÌ.",
			]),
		],
	},
	{
		"ver": "v1.3.2",
		"date": "2026/11/11",
		"title": "„ƒÀ—«  »’—Ì… ÃœÌœ…",
		"summary": [
			"À·«À… „ƒÀ—«  »’—Ì… ÃœÌœ… ··ÂÊ« ›° Ì„ﬂ‰  ‘€Ì· ﬂ· „‰Â« √Ê ≈Ìﬁ«›Â „‰ «·≈⁄œ«œ« .",
		],
		"sections": [
			("«·—”Ê„Ì« ", [
				"ï √‘⁄… «·‘„” ⁄»— «·√‘Ã«— Ê«·„»«‰Ì.",
				"ï  ÊÂÃ «·≈÷«¡… ÕÊ· «·√÷Ê«¡ Ê«·„ƒÀ—« .",
				"ï √·Ê«‰ ”Ì‰„«∆Ì… ··’Ê—….",
			]),
		],
	},
	{
		"ver": "v1.3.1",
		"date": "2026/11/06",
		"title": " Õ”Ì‰«  «·√œ«¡",
		"summary": [
			" Õ”Ì‰«  ⁄·Ï ÿ—Ìﬁ… —”„ «·Ÿ·«· Ê«·√‘Ã«— · Œ›Ì› «·Õ„· ›Ì «·„‰«ÿﬁ «·„“œÕ„….",
		],
		"sections": [
			("«·√œ«¡", [
				"ï «·Ÿ·«·  ı—”„ ›ﬁÿ ·„« Ì„ﬂ‰ √‰ ÌŸÂ— Ÿ·Â ⁄·Ï «·‘«‘….",
				"ï  Œ›Ì› ⁄„· «·„⁄«·Ã ⁄‰œ —”„ «·€«»«  Ê«·√‘Ã«—.",
			]),
		],
	},
	{
		"ver": "v1.3.0",
		"date": "2026/10/23",
		"title": " ÕœÌÀ «·—”Ê„Ì«  Ê«·ÿﬁ” «·œÌ‰«„ÌﬂÌ",
		"summary": [
			" Õ”Ì‰«  ‘«„·… ⁄·Ï «·≈÷«¡… Ê«‰⁄ﬂ«”«  «·„Ì«Â Ê«·ÿﬁ” «·œÌ‰«„ÌﬂÌ",
			"„⁄ —›⁄ ﬂ›«¡… «” Â·«ﬂ «·„⁄«·Ã Ê«·»ÿ«ﬁ… «·—”Ê„Ì….",
		],
		"sections": [
			("«·—”Ê„Ì«  Ê«·»Ì∆…", [
				"ï ≈÷«›… «‰⁄ﬂ«”«  «·„Ì«Â «·Ê«ﬁ⁄Ì… ÊŒÌ«—«  «·„ÿ— «·Œ›Ì› Ê«·€“Ì—.",
				"ï ≈÷«›… ≈„ﬂ«‰Ì… «· Õﬂ„ »ÕÃ„ «·‰Ê«›– Ê„Ã«· «·—ƒÌ… (FOV) „‰ «·≈⁄œ«œ« .",
			]),
		],
	},
]
PRIVACY_POLICY_LINES = [
	"”Ì«”… «·Œ’Ê’Ì… Ê‘—Êÿ «·«” Œœ«„ - World Online",
	"1. »Ì«‰«  «·Õ”«»: Ì „ «” Œœ«„ «”„ «·„” Œœ„ Êﬂ·„… «·„—Ê— · ”ÃÌ·",
	"   «·œŒÊ· Ê √„Ì‰ Õ”«»ﬂ ›ﬁÿ° Ê ıÕ›Ÿ „Õ·Ì« ⁄·Ï ÃÂ«“ﬂ ⁄‰œ «Œ Ì«—ﬂ.",
	"2. ≈–‰ «·„Ìﬂ—Ê›Ê‰ (RECORD_AUDIO): Ìı” Œœ„ «·„Ìﬂ—Ê›Ê‰ Õ’—Ì« ·»À",
	"   «·„Õ«œÀ… «·’Ê Ì… «·›Ê—Ì… œ«Œ· «··⁄»… ⁄‰œ  ›⁄Ì·Â«° Ê·« Ì „",
	"    ”ÃÌ· √Ê  Œ“Ì‰ √Ì „ﬁ«ÿ⁄ ’Ê Ì… ⁄·Ï ŒÊ«œ„‰«.",
	"3. «·« ’«· Ê«· ÕœÌÀ« : Ì ’· «· ÿ»Ìﬁ »Œ«œ„ «· ÕœÌÀ · Õ„Ì· „·›« ",
	"   «··⁄»… «·√”«”Ì… »⁄œ „Ê«›ﬁ ﬂ° Ê· ‘€Ì· «··⁄» «·Ã„«⁄Ì ⁄»— «·≈‰ —‰ .",
	"4. Õ„«Ì… «·»Ì«‰«  ÊÕ–› «·Õ”«»: Ã„Ì⁄ «·« ’«·«  „‘›—…° ÊÌ„ﬂ‰ﬂ ÿ·»",
	"   Õ–› Õ”«»ﬂ Ê»Ì«‰« ﬂ ‰Â«∆Ì« „‰ œ«Œ· ≈⁄œ«œ«  «··⁄»… ›Ì √Ì Êﬁ .",
]

def _SafeOpenFile(path, mode):
	try:
		return old_open(path, mode)
	except:
		return open(path, mode)

def _IsSafeNewPassword(text):
	# the same rule as the server: 5..16 printable ASCII characters without space, quotes, backslash,
	# backtick and '$' (those do not survive a chat command line or an SQL string unchanged)
	text = str(text)
	if len(text) < 5 or len(text) > 16:
		return False
	for ch in text:
		code = ord(ch)
		if code < 33 or code > 126 or ch in "'\"\\`$":
			return False
	return True

def _MobileFNV1aHex8(text):
	h = 0x811c9dc5L
	for ch in str(text).lower().strip():
		if ch in (" ", "\t", "\r", "\n"):
			continue
		h = ((h ^ (ord(ch) & 0xFF)) * 0x01000193L) & 0xFFFFFFFFL
	return "%08x" % h

_fallbackRandom = []

def _FallbackRandom():
	# Only used when the system random source (os.urandom) is not available. Seeded from the clock in
	# microseconds, the process id, object addresses and the game timer, so two starts of the game never
	# give the same names. app.GetRandom alone could repeat its sequence after every start.
	if not _fallbackRandom:
		import random
		seed = long(time.time() * 1000000)
		try:
			seed ^= long(os.getpid()) << 20
		except:
			pass
		seed ^= long(id(object())) << 7
		try:
			seed ^= long(app.GetTime() * 1000)
			seed ^= long(app.GetRandom(0, 0x7FFFFFFF)) << 32
		except:
			pass
		_fallbackRandom.append(random.Random(seed))
		try:
			dbg.TraceError("introLogin: os.urandom not available, clock-seeded random used")
		except:
			pass
	return _fallbackRandom[0]

def _CryptoRandInt(minVal, maxVal):
	span = int(maxVal) - int(minVal) + 1
	if span <= 1:
		return int(minVal)
	try:
		raw = os.urandom(4)
		val = (ord(raw[0]) << 24) | (ord(raw[1]) << 16) | (ord(raw[2]) << 8) | ord(raw[3])
		return int(minVal) + int((val & 0x7FFFFFFFL) % span)
	except:
		return _FallbackRandom().randint(int(minVal), int(maxVal))

def _CryptoRandStr(charset, length):
	out = []
	cLen = len(charset)
	for _ in xrange(length):
		out.append(charset[_CryptoRandInt(0, cLen - 1)])
	return "".join(out)

LOGIN_DELAY_SEC = 0.0
SKIP_LOGIN_PHASE = False
SKIP_LOGIN_PHASE_SUPPORT_CHANNEL = False
FULL_BACK_IMAGE = False

VIRTUAL_KEYBOARD_NUM_KEYS = 46
VIRTUAL_KEYBOARD_RAND_KEY = True

def Suffle(src):
	if VIRTUAL_KEYBOARD_RAND_KEY:
		items = [item for item in src]
		itemCount = len(items)
		for oldPos in xrange(itemCount):
			newPos = app.GetRandom(0, itemCount-1)
			items[newPos], items[oldPos] = items[oldPos], items[newPos]
		return "".join(items)
	else:
		return src

def IsFullBackImage():
	global FULL_BACK_IMAGE
	return FULL_BACK_IMAGE

def IsLoginDelay():
	global LOGIN_DELAY_SEC
	return LOGIN_DELAY_SEC > 0.0

def GetLoginDelay():
	global LOGIN_DELAY_SEC
	return LOGIN_DELAY_SEC

app.SetGuildMarkPath("test")



class MobileCynkIntroSplash(ui.Window):
	class _ScaleEndHook(ui.Window):
		def __init__(self, parent):
			ui.Window.__init__(self)
			self.SetParent(parent)
			self.SetPosition(0, 0)
			self.SetSize(1, 1)
			self.AddFlag("not_pick")
			self.Show()
		def __del__(self):
			ui.Window.__del__(self)
		def OnRender(self):
			if mobileInput and hasattr(mobileInput, "EndWindowScale"):
				try:
					mobileInput.EndWindowScale()
				except:
					pass

	def __init__(self, parent):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.AddFlag("ltr")
		# "float" makes the SetTop() calls below work, so a window made after the splash cannot be
		# drawn over its black page
		self.AddFlag("float")
		scrW, scrH = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
		self.SetPosition(0, 0)
		self.SetSize(scrW, scrH)

		self.animStartTime = 0.0
		self.isFinished = False

		baseFnt = getattr(localeInfo, "UI_DEF_FONT", "Tahoma:12").split(":")[0]

		# Child 1: Plain White Text "WORLD ONLINE" (rendered by C++ while BeginWindowScale is active)
		self.titleText = ui.TextLine()
		self.titleText.SetParent(self)
		self.titleText.AddFlag("ltr")
		self.titleText.AddFlag("not_pick")
		try:
			self.titleText.SetFontName(baseFnt + ":32b")
		except:
			pass
		self.titleText.SetHorizontalAlignCenter()
		self.titleText.SetVerticalAlignCenter()
		self.titleText.SetPackedFontColor(0xFFFFFFFF)
		self.titleText.SetText("WORLD ONLINE")
		self.__PositionCenteredText(self.titleText, scrW / 2, scrH / 2)
		self.titleText.Show()

		# Child 2: Restores normal UI view matrix right after C++ renders self.titleText
		self.scaleEndHook = self._ScaleEndHook(self)
		self.parentLoginWnd = parent
		self.panelsRevealed = False
		self.__SetParentPanelsVisible(False)

		self.Show()
		self.SetTop()

	def __del__(self):
		self.parentLoginWnd = None
		self.scaleEndHook = None
		self.titleText = None
		ui.Window.__del__(self)

	def __SetParentPanelsVisible(self, visible):
		p = getattr(self, "parentLoginWnd", None)
		if not p:
			return
		for attr in ("mobileLoginCardBg", "mobileChannelPopup", "mobileHeaderBanner",
		             "mobilePrivacyBtn", "mobileNotesBtn", "mobileExitBtn", "mobileDiscordBtn", "mobileBottomPill"):
			w = getattr(p, attr, None)
			if w:
				if visible:
					w.Show()
				else:
					w.Hide()
		if visible:
			self.SetTop()

	def __PositionCenteredText(self, textLine, targetX, targetY):
		textLine.SetPosition(int(targetX), int(targetY))
		gx, _ = textLine.GetGlobalPosition()
		if abs(gx - int(targetX)) > 2:
			textLine.SetPosition(int(2 * targetX - gx), int(targetY))

	def OnMouseLeftButtonUp(self):
		if self.animStartTime > 0.0 and (time.time() - self.animStartTime) > 0.6:
			self.Finish()
		return True

	def Finish(self):
		if self.isFinished:
			return
		self.isFinished = True
		if not self.panelsRevealed:
			self.panelsRevealed = True
			self.__SetParentPanelsVisible(True)
		if mobileInput and hasattr(mobileInput, "EndWindowScale"):
			try:
				mobileInput.EndWindowScale()
			except:
				pass
		if self.titleText:
			self.titleText.Hide()
		if self.scaleEndHook:
			self.scaleEndHook.Hide()
		self.Hide()

	def OnRender(self):
		if self.isFinished:
			return

		scrW, scrH = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
		if self.GetWidth() != scrW or self.GetHeight() != scrH:
			self.SetSize(scrW, scrH)
		cx, cy = scrW / 2, scrH / 2
		self.__PositionCenteredText(self.titleText, cx, cy)

		# Start timer on the very first rendered frame (after LoadMap has already finished)
		if self.animStartTime <= 0.0:
			self.animStartTime = time.time()

		t = time.time() - self.animStartTime
		totalDur = 2.35
		if t >= totalDur:
			self.Finish()
			return

		# Stage 1 (0.00s -> 0.70s): Plain white text fades in & settles at center
		if t < 0.70:
			p = max(0.0, t / 0.70)
			ease = 1.0 - pow(1.0 - p, 3)
			scale = 0.72 + 0.28 * ease
			txtAlpha = int(255.0 * ease)
			bgAlpha = 255
		# Stage 2 (0.70s -> 1.15s): Brief clean hold
		elif t < 1.15:
			p = (t - 0.70) / 0.45
			scale = 1.00 + 0.12 * p
			txtAlpha = 255
			bgAlpha = 255
		# Stage 3 (1.15s -> 2.35s): Zoom straight into the white text until it becomes the full page
		else:
			if not self.panelsRevealed:
				self.panelsRevealed = True
				self.__SetParentPanelsVisible(True)
			p = min(1.0, (t - 1.15) / 1.20)
			# Exponential zoom-in from 1.12x up to 28.0x (fills the entire screen)
			zoomCurve = p * p * p
			scale = 1.12 + 26.88 * zoomCurve
			txtAlpha = int(255.0 * max(0.0, 1.0 - pow(p, 1.8)))
			bgAlpha = int(255.0 * max(0.0, 1.0 - pow(p, 1.35)))

		if bgAlpha > 0:
			grp.SetColor(((bgAlpha & 0xFF) << 24) | 0x000000)
			grp.RenderBar(0, 0, scrW, scrH)

		if txtAlpha > 4:
			self.titleText.SetPackedFontColor(((txtAlpha & 0xFF) << 24) | 0xFFFFFF)
			self.titleText.Show()
			if mobileInput and hasattr(mobileInput, "BeginWindowScale"):
				try:
					mobileInput.BeginWindowScale(cx, cy, float(scale))
				except:
					pass
		else:
			self.titleText.Hide()


class MobileConnectingModal(ui.Window):
	"""Sleek HARBI2-style Info / Connecting Notification Card matching reference image (1).jpeg."""
	def __init__(self, parent):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.AddFlag("ltr")
		# "float": only then SetTop() in Open() moves this card behind all its siblings in the draw
		# order. Without it the card was drawn under every window made after it (register window,
		# privacy page, rules page), so a notice such as "wrong captcha" appeared behind them.
		self.AddFlag("float")
		scrW, scrH = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
		self.SetPosition(0, 0)
		self.SetSize(scrW, scrH)
		self.cardW = 430
		self.cardH = 196
		self.callback = None
		self.isCancelable = True

		self.headerText = ui.TextLine()
		self.headerText.SetParent(self)
		self.headerText.AddFlag("ltr")
		self.headerText.AddFlag("not_pick")
		self.headerText.SetHorizontalAlignCenter()
		self.headerText.SetVerticalAlignCenter()
		self.headerText.SetOutline()
		_PaintText(self.headerText, 0xFFF2EFE9)
		self.headerText.SetText("„⁄·Ê„« ")
		self.headerText.Show()

		self.msgText = ui.TextLine()
		self.msgText.SetParent(self)
		self.msgText.AddFlag("ltr")
		self.msgText.AddFlag("not_pick")
		self.msgText.SetHorizontalAlignCenter()
		self.msgText.SetVerticalAlignCenter()
		self.msgText.SetOutline()
		_PaintText(self.msgText, 0xFFE6E2DA)
		self.msgText.SetText("")
		self.msgText.Show()

		# second line: a message may hold one "\n" (for example a text and the Discord link under it)
		self.msgText2 = ui.TextLine()
		self.msgText2.SetParent(self)
		self.msgText2.AddFlag("ltr")
		self.msgText2.AddFlag("not_pick")
		self.msgText2.SetHorizontalAlignCenter()
		self.msgText2.SetVerticalAlignCenter()
		self.msgText2.SetOutline()
		_PaintText(self.msgText2, 0xFFE6E2DA)
		self.msgText2.SetText("")
		self.msgText2.Hide()

		self.actionBtn = MobileFlatButton(
			self, 0, 0, 124, 34,
			"≈·€«¡",
			ui.__mem_func__(self.__OnClickAction),
			"SECONDARY"
		)
		self.Hide()

	def __del__(self):
		ui.Window.__del__(self)

	def Open(self, msg, callback=None, btnText=""):
		scrW, scrH = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
		self.SetSize(scrW, scrH)
		self.SetPosition(0, 0)
		self.callback = callback
		msgLines = str(msg).split("\n", 1)
		self.msgText.SetText(msgLines[0])
		if len(msgLines) > 1 and msgLines[1].strip():
			self.msgText2.SetText(msgLines[1])
			self.msgText2.Show()
		else:
			self.msgText2.SetText("")
			self.msgText2.Hide()
		if btnText:
			self.actionBtn.SetText(str(btnText))
			self.actionBtn.Show()
		else:
			self.actionBtn.SetText("≈·€«¡")
			self.actionBtn.Show()
		# the card grows with its longest line (a link can be wider than the usual 430 px)
		widest = 0
		for line in (self.msgText, self.msgText2):
			if line.IsShow():
				try:
					widest = max(widest, int(line.GetTextSize()[0]))
				except:
					pass
		self.cardW = max(430, min(scrW - 40, widest + 48))
		cx = (scrW - self.cardW) / 2
		cy = (scrH - self.cardH) / 2
		self.headerText.SetPosition(cx + self.cardW - 42, cy + 22)
		if self.msgText2.IsShow():
			self.msgText.SetPosition(cx + self.cardW / 2, cy + 74)
			self.msgText2.SetPosition(cx + self.cardW / 2, cy + 100)
		else:
			self.msgText.SetPosition(cx + self.cardW / 2, cy + 84)
		self.actionBtn.SetPosition(cx + (self.cardW - 124) / 2, cy + self.cardH - 50)
		self.Show()
		self.SetTop()

	def Close(self):
		self.Hide()

	def __OnClickAction(self):
		cb = self.callback
		self.Hide()
		if cb:
			cb()

	def OnMouseLeftButtonDown(self):
		return True

	def OnRender(self):
		scrW, scrH = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
		cx = (scrW - self.cardW) / 2
		cy = (scrH - self.cardH) / 2
		# Soft full-screen dim backdrop
		grp.SetColor(0x78000000)
		grp.RenderBar(0, 0, scrW, scrH)
		# Outer shadow
		grp.SetColor(0xA0000000)
		grp.RenderBar(cx - 4, cy - 4, self.cardW + 8, self.cardH + 8)
		# Matte obsidian card body
		grp.SetColor(0xF40D0E12)
		grp.RenderBar(cx, cy, self.cardW, self.cardH)
		# Top header divider line
		grp.SetColor(0xFF26231D)
		grp.RenderBar(cx + 18, cy + 44, self.cardW - 36, 1)
		# Subtle bronze-grey outer border
		grp.SetColor(0xFF3A3224)
		grp.RenderBox(cx, cy, self.cardW, self.cardH)
		grp.SetColor(0x88000000)
		grp.RenderBox(cx + 1, cy + 1, self.cardW - 2, self.cardH - 2)


class _PatchVersionCard(MobileFlatButton):
	"""A version card of the update notes. It tells the window when a finger goes down or up on it,
	so the version list can be dragged by its cards; after a drag the lift is not a tap."""

	def __init__(self, owner, x, y, w, h, event, style):
		MobileFlatButton.__init__(self, owner, x, y, w, h, "", event, style)
		self.onListDown = ui.__mem_func__(owner.OnCardDown)
		self.onListUp = ui.__mem_func__(owner.OnCardUp)

	def __del__(self):
		MobileFlatButton.__del__(self)

	def OnMouseLeftButtonDown(self):
		MobileFlatButton.OnMouseLeftButtonDown(self)
		try:
			if self.onListDown:
				self.onListDown()
		except:
			pass
		return True

	def OnMouseLeftButtonUp(self):
		wasDrag = False
		try:
			if self.onListUp:
				wasDrag = self.onListUp()
		except:
			wasDrag = False
		if wasDrag:
			self.isDown = False
			return True
		return MobileFlatButton.OnMouseLeftButtonUp(self)


class MobileSplitPatchNotesModal(ui.Window):
	"""Two-Column Split Update Notes Window matching reference image 17.30.11 (2).jpeg."""
	MAX_BODY_LINES = 13
	BODY_LINE_STEP = 23
	VISIBLE_CARDS = 5		# version cards that fit in the left column
	CARD_STEP = 62

	def __init__(self, parent):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.AddFlag("ltr")
		self.w = 740
		self.h = 430
		scrW, scrH = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
		self.SetSize(self.w, self.h)
		self.SetPosition((scrW - self.w) / 2, (scrH - self.h) / 2)

		self.selectedVerIdx = 0
		self.scrollPos = 0.0
		self.flatContentRows = []

		# Finger scrolling: the version list moves card by card, the text line by line.
		self.listScroll = None
		self.bodyScroll = None
		self.listTouch = False
		self.bodyTouch = False
		self.listStep = 0
		try:
			import uiMobileScroll
			self.listScroll = uiMobileScroll.TouchScroll()
			self.bodyScroll = uiMobileScroll.TouchScroll()
		except:
			self.listScroll = None
			self.bodyScroll = None

		# Top Header Title & Close Button
		self.topTitle = ui.TextLine()
		self.topTitle.SetParent(self)
		self.topTitle.AddFlag("ltr")
		self.topTitle.AddFlag("not_pick")
		self.topTitle.SetPosition(110, 22)
		self.topTitle.SetHorizontalAlignCenter()
		self.topTitle.SetVerticalAlignCenter()
		self.topTitle.SetOutline()
		_PaintText(self.topTitle, 0xFFF4F1EA)
		self.topTitle.SetText("”Ã· «· ÕœÌÀ«  - UPDATE NOTES")
		self.topTitle.Show()

		self.closeBtn = MobileFlatButton(
			self, self.w - 102, 8, 86, 30,
			"≈€·«ﬁ",
			ui.__mem_func__(self.Hide),
			"PRIMARY"
		)

		self.verHeader = ui.TextLine()
		self.verHeader.SetParent(self)
		self.verHeader.AddFlag("ltr")
		self.verHeader.AddFlag("not_pick")
		self.verHeader.SetPosition(105, 64)
		self.verHeader.SetHorizontalAlignCenter()
		self.verHeader.SetVerticalAlignCenter()
		self.verHeader.SetOutline()
		_PaintText(self.verHeader, 0xFFE6E2DA)
		self.verHeader.SetText("«·≈’œ«—«  - VERSIONS")
		self.verHeader.Show()

		# Left Sidebar Version Cards
		self.verCardBtns = []
		self.verDateLines = []
		for idx, vData in enumerate(PATCH_NOTES_VERSIONS):
			cy = 92 + idx * 62
			btn = _PatchVersionCard(
				self, 16, cy, 178, 54,
				lambda i=idx: self.__SelectVersion(i),
				"PRIMARY" if idx == 0 else "SECONDARY"
			)
			btn.textLine.SetPosition(0, -10)
			btn.SetText(vData["ver"])
			self.verCardBtns.append(btn)

			dtLine = ui.TextLine()
			dtLine.SetParent(btn)
			dtLine.AddFlag("ltr")
			dtLine.AddFlag("not_pick")
			dtLine.SetPosition(89, 36)
			dtLine.SetHorizontalAlignCenter()
			dtLine.SetVerticalAlignCenter()
			dtLine.SetOutline()
			_PaintText(dtLine, 0xFFB5B0A6)
			dtLine.SetText(vData["date"])
			dtLine.Show()
			self.verDateLines.append(dtLine)

		# Right Content Pane Header & Body Lines
		self.rightMainTitle = ui.TextLine()
		self.rightMainTitle.SetParent(self)
		self.rightMainTitle.AddFlag("ltr")
		self.rightMainTitle.AddFlag("not_pick")
		self.rightMainTitle.SetPosition(226 + 245, 64)
		self.rightMainTitle.SetHorizontalAlignCenter()
		self.rightMainTitle.SetVerticalAlignCenter()
		self.rightMainTitle.SetOutline()
		_PaintText(self.rightMainTitle, 0xFFF7F4EE)
		self.rightMainTitle.Show()

		self.rightSubVer = ui.TextLine()
		self.rightSubVer.SetParent(self)
		self.rightSubVer.AddFlag("ltr")
		self.rightSubVer.AddFlag("not_pick")
		self.rightSubVer.SetPosition(226 + 245, 86)
		self.rightSubVer.SetHorizontalAlignCenter()
		self.rightSubVer.SetVerticalAlignCenter()
		self.rightSubVer.SetOutline()
		_PaintText(self.rightSubVer, 0xFF9E9A91)
		self.rightSubVer.Show()

		self.bodyLines = []
		for i in xrange(self.MAX_BODY_LINES):
			tl = ui.TextLine()
			tl.SetParent(self)
			tl.AddFlag("ltr")
			tl.AddFlag("not_pick")
			tl.SetPosition(226 + 245, 118 + i * 23)
			tl.SetHorizontalAlignCenter()
			tl.SetVerticalAlignCenter()
			tl.SetOutline()
			tl.Show()
			self.bodyLines.append(tl)

		self.__LayoutCards()
		self.__SelectVersion(0)
		self.Hide()

	def __del__(self):
		ui.Window.__del__(self)

	def __LayoutCards(self):
		# only the cards that fit are shown; the others wait hidden until the list is moved
		for idx, btn in enumerate(self.verCardBtns):
			pos = idx - self.listStep
			if 0 <= pos < self.VISIBLE_CARDS:
				btn.SetPosition(16, 92 + pos * self.CARD_STEP)
				btn.Show()
			else:
				btn.isDown = False
				btn.Hide()

	def OnCardDown(self):
		if self.listScroll:
			self.listScroll.Down(wndMgr.GetMousePosition()[1])
			self.listTouch = True

	def OnCardUp(self):
		# True when the finger dragged the list (then the card under it is not chosen)
		wasDrag = False
		if self.listTouch:
			self.listTouch = False
			if self.listScroll:
				wasDrag = self.listScroll.Up()
		return wasDrag

	def __UpdateScroll(self):
		if not self.listScroll or not self.bodyScroll:
			return
		mouseY = wndMgr.GetMousePosition()[1]

		# a lift that never arrived (the finger left the screen at its edge): end the drag
		if (self.listTouch or self.bodyTouch) and mobileInput and hasattr(mobileInput, "IsUiTouchDown"):
			try:
				if not mobileInput.IsUiTouchDown():
					self.listTouch = False
					self.bodyTouch = False
			except:
				pass

		self.listScroll.SetRange(len(self.verCardBtns) * self.CARD_STEP, self.VISIBLE_CARDS * self.CARD_STEP)
		self.listScroll.Update(mouseY, self.listTouch)
		if self.listScroll.IsDragging():
			for btn in self.verCardBtns:
				btn.isDown = False
		step = int(round(self.listScroll.offset / float(self.CARD_STEP)))
		if step != self.listStep:
			self.listStep = step
			self.__LayoutCards()

		rows = len(self.flatContentRows)
		maxStart = max(0, rows - self.MAX_BODY_LINES)
		self.bodyScroll.SetRange(rows * self.BODY_LINE_STEP, self.MAX_BODY_LINES * self.BODY_LINE_STEP)
		self.bodyScroll.Update(mouseY, self.bodyTouch)
		fraction = self.bodyScroll.Fraction()
		if fraction != self.scrollPos:
			oldStart = int(round(self.scrollPos * maxStart))
			self.scrollPos = fraction
			if int(round(fraction * maxStart)) != oldStart:
				self.__RefreshBodyLines()

	def __SelectVersion(self, idx):
		if idx < 0 or idx >= len(PATCH_NOTES_VERSIONS):
			return
		self.selectedVerIdx = idx
		self.scrollPos = 0.0
		if self.bodyScroll:
			self.bodyScroll.Reset()
			self.bodyTouch = False
		for i, btn in enumerate(self.verCardBtns):
			btn.style = "PRIMARY" if i == idx else "SECONDARY"

		vData = PATCH_NOTES_VERSIONS[idx]
		self.rightMainTitle.SetText(vData["title"])
		self.rightSubVer.SetText("%s   |   %s" % (vData["ver"], vData["date"]))

		self.flatContentRows = []
		for sLine in vData.get("summary", []):
			self.flatContentRows.append(("SUMMARY", sLine))
		for secTitle, bullets in vData.get("sections", []):
			self.flatContentRows.append(("HEADER", secTitle))
			for bLine in bullets:
				self.flatContentRows.append(("BULLET", bLine))
		self.__RefreshBodyLines()

	def __RefreshBodyLines(self):
		maxStart = max(0, len(self.flatContentRows) - self.MAX_BODY_LINES)
		startIdx = int(round(self.scrollPos * maxStart))
		for i in xrange(self.MAX_BODY_LINES):
			rIdx = startIdx + i
			tl = self.bodyLines[i]
			if rIdx >= len(self.flatContentRows):
				tl.SetText("")
				tl.Hide()
				continue
			rType, rText = self.flatContentRows[rIdx]
			if rType == "SUMMARY":
				_PaintText(tl, 0xFFD6CFC2)
			elif rType == "HEADER":
				_PaintText(tl, 0xFFFFD888)
			else:
				_PaintText(tl, 0xFFEAE6DF)
			tl.SetText(rText)
			tl.Show()

	def OnMouseWheel(self, nLen):
		maxStart = max(0, len(self.flatContentRows) - self.MAX_BODY_LINES)
		if maxStart <= 0:
			return True
		step = 1.0 / float(maxStart)
		self.scrollPos = max(0.0, min(1.0, self.scrollPos + (-step if nLen > 0 else step)))
		if self.bodyScroll:
			self.bodyScroll.SetRange(len(self.flatContentRows) * self.BODY_LINE_STEP, self.MAX_BODY_LINES * self.BODY_LINE_STEP)
			self.bodyScroll.SetFraction(self.scrollPos)
		self.__RefreshBodyLines()
		return True

	def OnMouseLeftButtonDown(self):
		# a finger on the left column drags the version list, on the text it drags the text
		(mouseX, mouseY) = wndMgr.GetMousePosition()
		(x, y) = self.GetGlobalPosition()
		if mouseX - x < 210:
			if mouseY - y >= 84:
				self.OnCardDown()
		elif self.bodyScroll and mouseY - y >= 104:
			self.bodyScroll.Down(mouseY)
			self.bodyTouch = True
		return True

	def OnMouseLeftButtonUp(self):
		self.OnCardUp()
		if self.bodyTouch:
			self.bodyTouch = False
			if self.bodyScroll:
				self.bodyScroll.Up()
		return True

	def OnRender(self):
		try:
			self.__UpdateScroll()
		except:
			pass
		x, y = self.GetGlobalPosition()
		w, h = self.GetWidth(), self.GetHeight()
		# Outer soft shadow
		grp.SetColor(0xA0000000)
		grp.RenderBar(x - 4, y - 4, w + 8, h + 8)
		# Main obsidian card
		grp.SetColor(0xF60C0E12)
		grp.RenderBar(x, y, w, h)
		# Top header strip
		grp.SetColor(0xFA08090C)
		grp.RenderBar(x + 1, y + 1, w - 2, 44)
		grp.SetColor(0xFF28231B)
		grp.RenderBar(x + 1, y + 45, w - 2, 1)
		# Left versions column divider
		grp.SetColor(0xFF22201B)
		grp.RenderBar(x + 210, y + 46, 1, h - 47)
		grp.RenderBar(x + 16, y + 82, 178, 1)
		# Right pane header underline
		grp.RenderBar(x + 226, y + 102, w - 246, 1)

		# Highlighted golden vertical accent bar next to summary lines
		maxStart = max(0, len(self.flatContentRows) - self.MAX_BODY_LINES)
		startIdx = int(round(self.scrollPos * maxStart))
		for i in xrange(self.MAX_BODY_LINES):
			rIdx = startIdx + i
			if rIdx < len(self.flatContentRows):
				rType, _ = self.flatContentRows[rIdx]
				ry = y + 108 + i * 23
				if rType == "SUMMARY":
					grp.SetColor(0x18D4AC63)
					grp.RenderBar(x + 226, ry, w - 252, 22)
					grp.SetColor(0xFFD4AC63)
					grp.RenderBar(x + 226, ry + 2, 3, 18)
				elif rType == "HEADER":
					grp.SetColor(0xFF26221B)
					grp.RenderBar(x + 226, ry + 20, w - 252, 1)

		# Right scrollbar track if content overflows
		if maxStart > 0:
			sbX = x + w - 14
			sbY = y + 110
			sbH = h - 126
			grp.SetColor(0xFF16181E)
			grp.RenderBar(sbX, sbY, 5, sbH)
			thumbH = max(28, int(sbH * float(self.MAX_BODY_LINES) / float(len(self.flatContentRows))))
			thumbY = sbY + int((sbH - thumbH) * self.scrollPos)
			grp.SetColor(0xFF8C744C)
			grp.RenderBar(sbX, thumbY, 5, thumbH)

		# Version list: a thin position mark when there are more versions than fit
		verCount = len(self.verCardBtns)
		if verCount > self.VISIBLE_CARDS:
			trackX = x + 200
			trackY = y + 92
			trackH = self.VISIBLE_CARDS * self.CARD_STEP - 8
			grp.SetColor(0xFF16181E)
			grp.RenderBar(trackX, trackY, 3, trackH)
			thumbH = max(24, int(trackH * float(self.VISIBLE_CARDS) / float(verCount)))
			thumbY = trackY + int((trackH - thumbH) * float(self.listStep) / float(verCount - self.VISIBLE_CARDS))
			grp.SetColor(0xFF8C744C)
			grp.RenderBar(trackX, thumbY, 3, thumbH)

		# Outer bronze-gold frame
		grp.SetColor(0xFF4A3B22)
		grp.RenderBox(x, y, w, h)
		grp.SetColor(0x88000000)
		grp.RenderBox(x + 1, y + 1, w - 2, h - 2)


class ConnectingDialog(ui.ScriptWindow):

	def __init__(self):
		ui.ScriptWindow.__init__(self)
		self.__LoadDialog()
		self.eventTimeOver = lambda *arg: None
		self.eventExit = lambda *arg: None

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def __LoadDialog(self):
		try:
			PythonScriptLoader = ui.PythonScriptLoader()
			PythonScriptLoader.LoadScriptFile(self, "UIScript/ConnectingDialog.py")
			self.board = self.GetChild("board")
			self.message = self.GetChild("message")
			self.countdownMessage = self.GetChild("countdown_message")
		except:
			import exception
			exception.Abort("ConnectingDialog.LoadDialog.BindObject")

	def Open(self, waitTime):
		curTime = time.clock()
		self.endTime = curTime + waitTime
		self.Lock()
		self.SetCenterPosition()
		self.SetTop()
		self.Show()

	def Close(self):
		self.Unlock()
		self.Hide()

	@ui.WindowDestroy
	def Destroy(self):
		self.Hide()
		self.ClearDictionary()

	def SetText(self, text):
		self.message.SetText(text)

	def SetCountDownMessage(self, waitTime):
		self.countdownMessage.SetText("%.0f%s" % (waitTime, localeInfo.SECOND))

	def SAFE_SetTimeOverEvent(self, event):
		self.eventTimeOver = ui.__mem_func__(event)

	def SAFE_SetExitEvent(self, event):
		self.eventExit = ui.__mem_func__(event)

	def OnUpdate(self):
		lastTime = max(0, self.endTime - time.clock())
		if 0 == lastTime:
			self.Close()
			self.eventTimeOver()
		else:
			self.SetCountDownMessage(self.endTime - time.clock())

	def OnPressExitKey(self):
		return True


class LoginWindow(ui.ScriptWindow):

	IS_TEST = net.IsTest()

	class UIModeSettingBox(ui.Window):
		class MouseReflector(ui.Window):
			def __init__(self, parent):
				ui.Window.__init__(self)
				self.SetParent(parent)
				self.AddFlag("not_pick")
				self.isDown = False

			def __del__(self):
				ui.Window.__del__(self)

			def Down(self):
				self.isDown = True

			def Up(self):
				self.isDown = False

			def OnRender(self):
				if self.isDown:
					grp.SetColor(ui.WHITE_COLOR)
				else:
					grp.SetColor(ui.HALF_WHITE_COLOR)
				x, y = self.GetGlobalPosition()
				grp.RenderBar(x + 2, y + 2, self.GetWidth() - 4, self.GetHeight() - 4)

		def __init__(self, parent, x, y, text, event, isChecked=False):
			ui.Window.__init__(self)
			self.SetParent(parent)
			self.SetPosition(x, y)
			self.event = event
			self.check = bool(isChecked)
			self.enable = True

			self.checkBoxImg = ui.ImageBox()
			self.checkBoxImg.SetParent(self)
			self.checkBoxImg.AddFlag("not_pick")
			self.checkBoxImg.SetPosition(0, 0)
			self.checkBoxImg.LoadImage("d:/ymir work/ui/chat/chattingoption_check_box_off.sub")
			self.checkBoxImg.Show()

			self.checkReflector = self.MouseReflector(self.checkBoxImg)
			self.checkReflector.SetSize(self.checkBoxImg.GetWidth(), self.checkBoxImg.GetHeight())
			self.checkReflector.UpdateRect()

			self.checkMark = ui.MakeImageBox(self.checkBoxImg, "d:/ymir work/ui/public/check_image.sub", 0, 0)
			self.checkMark.AddFlag("not_pick")
			self.checkMark.SetWindowHorizontalAlignCenter()
			self.checkMark.SetWindowVerticalAlignCenter()
			if self.check:
				self.checkMark.Show()
			else:
				self.checkMark.Hide()

			self.bgImg = ui.ImageBox()
			self.bgImg.SetParent(self)
			self.bgImg.AddFlag("not_pick")
			self.bgImg.SetPosition(self.checkBoxImg.GetWidth() + 4, 1)
			self.bgImg.LoadImage("d:/ymir work/ui/chat/chattingoption_sub_large_bg.sub")
			self.bgImg.Show()

			self.bgReflector = self.MouseReflector(self.bgImg)
			self.bgReflector.SetSize(self.bgImg.GetWidth(), self.bgImg.GetHeight())
			self.bgReflector.UpdateRect()

			self.textLine = ui.TextLine()
			self.textLine.SetParent(self)
			self.textLine.SetPosition(0, 0)
			self.textLine.SetWindowHorizontalAlignCenter()
			self.textLine.SetWindowVerticalAlignCenter()
			self.textLine.SetHorizontalAlignCenter()
			self.textLine.SetVerticalAlignCenter()
			self.textLine.SetText(text)
			self.textLine.AddFlag("not_pick")
			self.textLine.Show()

			totalWidth = self.checkBoxImg.GetWidth() + 4 + self.bgImg.GetWidth()
			totalHeight = max(self.checkBoxImg.GetHeight(), self.bgImg.GetHeight() + 1)
			self.SetSize(totalWidth, totalHeight)
			self.Show()

		def __del__(self):
			ui.Window.__del__(self)

		def GetCheck(self):
			return self.check

		def SetCheck(self, flag):
			self.check = bool(flag)
			if self.check:
				self.checkMark.Show()
			else:
				self.checkMark.Hide()

		def Down(self):
			self.SetCheck(True)

		def SetUp(self):
			self.SetCheck(False)

		def SetText(self, text):
			self.textLine.SetText(text)

		def SetToolTipText(self, text):
			pass

		def OnMouseOverIn(self):
			if not self.enable:
				return
			self.checkReflector.Show()
			self.bgReflector.Show()

		def OnMouseOverOut(self):
			if not self.enable:
				return
			self.checkReflector.Hide()
			self.bgReflector.Hide()

		def OnMouseLeftButtonDown(self):
			if not self.enable:
				return
			self.checkReflector.Down()
			self.bgReflector.Down()

		def OnMouseLeftButtonUp(self):
			if not self.enable:
				return
			self.checkReflector.Up()
			self.bgReflector.Up()
			if self.event:
				self.event()

	def __init__(self, stream):
		ui.ScriptWindow.__init__(self)
		net.SetPhaseWindow(net.PHASE_WINDOW_LOGIN, self)
		net.SetAccountConnectorHandler(self)

		self.lastLoginTime = 0
		self.inputDialog = None
		self.connectingDialog = None
		self.stream = stream
		self.isNowCountDown = False
		self.isStartError = False

		self.xServerBoard = 0
		self.yServerBoard = 0
		self.loadingImage = None

		self.virtualKeyboard = None
		self.virtualKeyboardMode = "ALPHABET"
		self.virtualKeyboardIsUpper = False
		self.timeOutMsg = False
		self.timeOutOk = False

		self._mobileKeyboardOpen = False
		self._prevTouchHeld = False
		self._touchStartedOutsideInput = False
		self.mobileHeaderBanner = None
		self.mobileIdBox = None
		self.mobilePwdBox = None
		self.mobileLoginCardBg = None
		self.mobileChannelRow = None
		self.mobileChangeChannelBtn = None
		self.mobileRememberCheck = None
		self.mobileSavedAccBtn = None
		self.mobileLoginBtn = None
		self.mobileExitBtn = None
		self.mobileNotesBtn = None
		self.mobilePrivacyBtn = None
		self.mobileDiscordBtn = None
		self.mobileBottomPill = None
		self.mobilePatchNotesModal = None
		self.mobilePatchLines = []
		self.mobilePinKeypadModal = None
		self.mobileConnectingModal = None
		self.mobilePrivacyModal = None
		self.mobilePrivacyLines = []
		self.mobileRulesGate = None		# the rules page (uimobilerules.py)
		self.mobileChannelPopup = None
		self.mobileChannelBtns = []
		self.mobileCloseSabBtn = None
		self.mobileServerOkBtn = None
		self.mobileServerCloseBtn = None
		self.mobileTopInputBar = None
		self.mobileTopInputText = None
		self.sab_priority_slot = 0
		self.mobileOpenRegBtn = None
		self.mobileRegisterModal = None
		self.mobileRegIdEdit = None
		self.mobileRegPwdEdit = None
		self.mobileRegPinEdit = None
		self.mobileRegCapEdit = None
		self.mobileRegIdBox = None
		self.mobileRegPwdBox = None
		self.mobileRegPinBox = None
		self.mobileRegCapBox = None
		self.mobileRegCapText = None
		self.mobileForgotBtn = None
		self.mobileRegCapCode = ""
		self.mobilePendingRegData = None
		self.mobileFirstLaunchAutoRegPending = False
		self.mobileIsAutoRegAttempt = False
		self.mobileAutoRegRetryCount = 0
		self.mobileRegModalMode = 0 # 0 = Register, 1 = Forgot Password, 2 = Forgot Username
		self.mobileRegEmailEdit = None
		self.mobileRegEmailBox = None
		self.mobileRecovEmailHash8 = ""
		self.mobileRecovPasswd = ""
		self.mobileRecovUserBuf = ""

	def __del__(self):
		net.ClearPhaseWindow(net.PHASE_WINDOW_LOGIN, self)
		net.SetAccountConnectorHandler(0)
		ui.ScriptWindow.__del__(self)

	def __GetMobileThreePanelCoords(self):
		scrW = wndMgr.GetScreenWidth()
		scrH = wndMgr.GetScreenHeight()
		sabW = 316 if constInfo.ENABLE_SAVE_ACCOUNT else 0
		cardW = 360
		cardH = 310 if MOBILE_REGISTER else 276
		chanW = 216
		gap = 14
		totalW = (sabW + gap if sabW > 0 else 0) + cardW + gap + chanW
		startX = max(10, (scrW - totalW) / 2)
		sabX = startX
		cardX = startX + (sabW + gap if sabW > 0 else 0)
		chanX = cardX + cardW + gap
		cardY = 48 if getattr(self, "_mobileKeyboardOpen", False) else max(92, (scrH - cardH) / 2 + 16)
		return scrW, scrH, sabX, sabW, cardX, cardY, cardW, cardH, chanX, chanW

	def __UpdateMobileCardVerticalPos(self):
		if not IS_MOBILE or not getattr(self, "mobileLoginCardBg", None):
			return
		scrW, scrH, sabX, sabW, cardX, cardY, cardW, cardH, chanX, chanW = self.__GetMobileThreePanelCoords()
		self.mobileLoginCardBg.SetPosition(cardX, cardY)
		if getattr(self, "mobileHeaderBanner", None):
			self.mobileHeaderBanner.SetPosition((scrW - 440) / 2, max(12, cardY - 68))
		if getattr(self, "mobileChannelPopup", None):
			self.mobileChannelPopup.SetPosition(chanX, cardY)
		if constInfo.ENABLE_SAVE_ACCOUNT and getattr(self, "saveAccountBoard", None):
			self.saveAccountBoard.SetPosition(sabX, cardY)

	def __MobileShowKeyboard(self, show):
		if not IS_MOBILE or not mobileInput:
			return
		try:
			mobileInput.ShowKeyboard(1 if show else 0)
		except:
			pass

	def __MobileFocusID(self):
		if not self.idEditLine:
			return
		if not self.idEditLine.IsFocus():
			self.idEditLine.SetFocus()
		if getattr(self, "mobileIdBox", None):
			self.mobileIdBox.SetFocusedState(True)
		if getattr(self, "mobilePwdBox", None):
			self.mobilePwdBox.SetFocusedState(False)
		self.__MobileShowKeyboard(True)

	def __MobileFocusPWD(self):
		if not self.pwdEditLine:
			return
		if not self.pwdEditLine.IsFocus():
			self.pwdEditLine.SetFocus()
		if getattr(self, "mobileIdBox", None):
			self.mobileIdBox.SetFocusedState(False)
		if getattr(self, "mobilePwdBox", None):
			self.mobilePwdBox.SetFocusedState(True)
		self.__MobileShowKeyboard(True)

	def __MobileDismissKeyboard(self):
		self.KillInputFocus()
		for boxAttr in ("mobileIdBox", "mobilePwdBox", "mobileRegIdBox", "mobileRegEmailBox", "mobileRegPwdBox", "mobileRegPinBox", "mobileRegCapBox"):
			box = getattr(self, boxAttr, None)
			if box:
				box.SetFocusedState(False)
		self.__MobileShowKeyboard(False)

	def __MobileFocusRegField(self, editAttr, boxAttr):
		if not MOBILE_REGISTER:
			return
		editObj = getattr(self, editAttr, None)
		if not editObj:
			return
		self.KillInputFocus()
		editObj.SetFocus()
		for bName in ("mobileIdBox", "mobilePwdBox", "mobileRegIdBox", "mobileRegEmailBox", "mobileRegPwdBox", "mobileRegPinBox", "mobileRegCapBox"):
			bObj = getattr(self, bName, None)
			if bObj:
				bObj.SetFocusedState(bName == boxAttr)
		self.__MobileShowKeyboard(True)

	def __RefreshMobileRegCaptcha(self):
		if not MOBILE_REGISTER:
			return
		codeDigits = [str(app.GetRandom(0, 9)) for _ in xrange(5)]
		self.mobileRegCapCode = "".join(codeDigits)
		if getattr(self, "mobileRegCapText", None):
			self.mobileRegCapText.SetText(" ".join(codeDigits))
		if getattr(self, "mobileRegCapEdit", None):
			self.mobileRegCapEdit.SetText("")
		if getattr(self, "mobileRegCapBox", None):
			self.mobileRegCapBox.SetFocusedState(False)

	def __HasAnySavedMobileAccount(self):
		if not constInfo.ENABLE_SAVE_ACCOUNT:
			return False
		for idx in xrange(16):
			if self.SAB_GetAccountData(idx):
				return True
		return False

	def __MarkFirstLaunchAutoRegDone(self):
		try:
			if not os.path.exists("UserData"):
				os.makedirs("UserData")
			f = _SafeOpenFile("UserData/mobile_first_autoreg.flag", "w")
			f.write("1")
			f.close()
		except:
			pass

	def __GetMobileRulesGate(self):
		gate = getattr(self, "mobileRulesGate", None)
		if gate is None:
			import uiMobileRules
			gate = uiMobileRules.RulesGate(self)
			self.mobileRulesGate = gate
		return gate

	def __MobileRequireRules(self, onAccepted):
		# Calls onAccepted at once when the rules were accepted on this device before; otherwise the
		# rules page opens (full text to read and scroll) and onAccepted runs when the player has
		# accepted. Declining closes the page and nothing is created.
		try:
			import uiMobileRules
			if uiMobileRules.IsAccepted():
				onAccepted()
				return
			self.__MobileDismissKeyboard()
			for m in (getattr(self, "saveAccountBoard", None), getattr(self, "mobilePatchNotesModal", None),
			          getattr(self, "mobilePrivacyModal", None), getattr(self, "mobileRegisterModal", None)):
				if m:
					m.Hide()
			self.__GetMobileRulesGate().OpenForAccept(onAccepted)
		except Exception as e:
			# the rules page must never lock a player out of the game
			dbg.TraceError("introLogin: rules page failed: %s" % str(e))
			onAccepted()

	def __StartFirstLaunchAutoRegister(self):
		if not MOBILE_REGISTER:
			return
		self.mobileFirstLaunchAutoRegPending = False
		self.mobileIsAutoRegAttempt = True

		# Cryptographically random username & 10-character alphanumeric password via os.urandom
		autoUser = "wo" + _CryptoRandStr("0123456789", 7)
		autoPwd = _CryptoRandStr("abcdefghjkmnpqrstuvwxyz23456789", 10)
		autoPin = str(_CryptoRandInt(2000000, 9899999))

		self.mobilePendingRegData = (autoUser, autoPwd)
		regPacketLogin = "@r@%s:%s" % (autoUser, autoPin)

		if constInfo.SEQUENCE_PACKET_ENABLE:
			net.SetPacketSequenceMode()
		self.PopupDisplayMessage("Ã«—Ì  ÃÂÌ“ Õ”«»ﬂ «·ÃœÌœ Ê«·œŒÊ·  ·ﬁ«∆Ì«...")
		self.stream.SetLoginInfo(regPacketLogin, autoPwd)
		self.stream.Connect()

	def __SetMobileRegModalMode(self, mode):
		self.__MobileDismissKeyboard()
		self.mobileRegModalMode = int(mode)
		self.__RefreshMobileRegCaptcha()

		# Show recovery tabs ONLY when in Forgot Account mode (mode 1 or 2); hide them in Create Account (mode 0)!
		isRecoveryMode = (self.mobileRegModalMode in (1, 2))
		for idx, tabBtn in enumerate(getattr(self, "mobileRegTabBtns", [])):
			if isRecoveryMode:
				tabBtn.style = "PRIMARY" if (idx + 1) == self.mobileRegModalMode else "SECONDARY"
				tabBtn.Show()
			else:
				tabBtn.Hide()

		if self.mobileRegModalMode == 0: # Dedicated Create New Account Window
			self.mobileRegisterModal.SetHeaderText("≈‰‘«¡ Õ”«» ÃœÌœ")
			self.mobileRegIdBox.placeholder.SetText("«”„ «·„” Œœ„ (5-16 Õ—› √Ê —ﬁ„ ≈‰Ã·Ì“Ì)")
			self.mobileRegIdBox.SetPosition(16, 52)
			self.mobileRegIdBox.Show()
			self.mobileRegEmailBox.Hide()
			self.mobileRegPwdBox.placeholder.SetText("ﬂ·„… «·„—Ê— (5-16 Õ—› √Ê —ﬁ„)")
			self.mobileRegPwdBox.SetPosition(16, 96)
			self.mobileRegPinBox.placeholder.SetText("ﬂÊœ «·√„«‰ ÊÕ–› «·‘Œ’Ì… (7 √—ﬁ«„ Œ«’… »ﬂ)")
			self.mobileRegPinBox.SetPosition(16, 140)
			self.mobileRegPinBox.Show()
			if not self.mobileRegPinEdit.GetText():
				self.mobileRegPinEdit.SetText(str(_CryptoRandInt(2100000, 9899999)))
			capY = 184
			self.mobileQuickGenRegBtn.SetText("≈‰‘«¡ Õ”«» ⁄‘Ê«∆Ì ”—Ì⁄ Ê«·œŒÊ· »÷€ÿ… Ê«Õœ…")
			self.mobileQuickGenRegBtn.SetPosition(16, 232)
			self.mobileQuickGenRegBtn.Show()
			self.mobileSubmitRegBtn.SetText(" √ﬂÌœ Ê≈‰‘«¡ «·Õ”«» Ê«·œŒÊ·")
			self.mobileSubmitRegBtn.SetPosition(16, 274)
			self.mobileRegisterModal.SetSize(440, 328)
		elif self.mobileRegModalMode == 1: # Forgot Password Tab
			self.mobileRegisterModal.SetHeaderText("«” ⁄«œ… «·Õ”«» -  ⁄ÌÌ‰ ﬂ·„… „—Ê— ÃœÌœ…")
			self.mobileRegIdBox.placeholder.SetText("«”„ «·„” Œœ„ «·Œ«’ »Õ”«»ﬂ")
			self.mobileRegIdBox.SetPosition(16, 86)
			self.mobileRegIdBox.Show()
			self.mobileRegEmailBox.placeholder.SetText("«·»—Ìœ «·≈·ﬂ —Ê‰Ì «·„— »ÿ »«·Õ”«»")
			self.mobileRegEmailBox.SetPosition(16, 128)
			self.mobileRegEmailBox.Show()
			self.mobileRegPinBox.placeholder.SetText("ﬂÊœ «·√„«‰ ÊÕ–› «·‘Œ’Ì… (7 √—ﬁ«„)")
			self.mobileRegPinBox.SetPosition(16, 170)
			self.mobileRegPinBox.Show()
			self.mobileRegPwdBox.placeholder.SetText("ﬂ·„… «·„—Ê— «·ÃœÌœ… (5-16 Õ—› √Ê —ﬁ„)")
			self.mobileRegPwdBox.SetPosition(16, 212)
			capY = 254
			self.mobileQuickGenRegBtn.Hide()
			self.mobileSubmitRegBtn.SetText(" ⁄ÌÌ‰ ﬂ·„… «·„—Ê— «·ÃœÌœ… Ê«·œŒÊ·")
			self.mobileSubmitRegBtn.SetPosition(16, 298)
			self.mobileRegisterModal.SetSize(440, 352)
		else: # Forgot Username Tab
			self.mobileRegisterModal.SetHeaderText("«” ⁄«œ… «·Õ”«» - «” —Ã«⁄ «”„ «·„” Œœ„")
			self.mobileRegIdBox.Hide()
			self.mobileRegEmailBox.placeholder.SetText("«·»—Ìœ «·≈·ﬂ —Ê‰Ì «·„— »ÿ »«·Õ”«»")
			self.mobileRegEmailBox.SetPosition(16, 86)
			self.mobileRegEmailBox.Show()
			self.mobileRegPwdBox.placeholder.SetText("ﬂ·„… «·„—Ê— «·Õ«·Ì… ··Õ”«»")
			self.mobileRegPwdBox.SetPosition(16, 128)
			self.mobileRegPinBox.Hide()
			capY = 172
			self.mobileQuickGenRegBtn.Hide()
			self.mobileSubmitRegBtn.SetText("»ÕÀ Ê«” —Ã«⁄ «”„ «·„” Œœ„")
			self.mobileSubmitRegBtn.SetPosition(16, 220)
			self.mobileRegisterModal.SetSize(440, 274)

		scrW, scrH = wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight()
		self.mobileRegisterModal.SetPosition((scrW - self.mobileRegisterModal.GetWidth()) / 2, (scrH - self.mobileRegisterModal.GetHeight()) / 2)
		self.mobileRegCapBadge.SetPosition(16, capY)
		self.mobileRegCapRefreshBtn.SetPosition(158, capY)
		self.mobileRegCapBox.SetPosition(228, capY)
		for bName in ("mobileRegIdBox", "mobileRegEmailBox", "mobileRegPwdBox", "mobileRegPinBox", "mobileRegCapBox"):
			bObj = getattr(self, bName, None)
			if bObj:
				bObj.SetFocusedState(False)

	def __OpenMobileCreateAccountModal(self):
		self.__MobileDismissKeyboard()
		if not MOBILE_REGISTER or not getattr(self, "mobileRegisterModal", None):
			return
		if self.mobileRegisterModal.IsShow() and getattr(self, "mobileRegModalMode", 0) == 0:
			self.mobileRegisterModal.Hide()
			return
		# a new account: the rules must have been accepted on this device first
		self.__MobileRequireRules(ui.__mem_func__(self.__ShowMobileCreateAccountModal))

	def __ShowMobileCreateAccountModal(self):
		if not MOBILE_REGISTER or not getattr(self, "mobileRegisterModal", None):
			return
		for m in (getattr(self, "saveAccountBoard", None), getattr(self, "mobilePatchNotesModal", None), getattr(self, "mobilePrivacyModal", None)):
			if m:
				m.Hide()
		self.__SetMobileRegModalMode(0)
		self.mobileRegisterModal.Show()
		self.mobileRegisterModal.SetTop()

	def __OpenMobileForgotAccountModal(self):
		self.__MobileDismissKeyboard()
		if not MOBILE_REGISTER or not getattr(self, "mobileRegisterModal", None):
			return
		if self.mobileRegisterModal.IsShow() and getattr(self, "mobileRegModalMode", 0) in (1, 2):
			self.mobileRegisterModal.Hide()
			return
		for m in (getattr(self, "saveAccountBoard", None), getattr(self, "mobilePatchNotesModal", None), getattr(self, "mobilePrivacyModal", None)):
			if m:
				m.Hide()
		self.mobileRegPinEdit.SetText("")
		self.__SetMobileRegModalMode(1)
		self.mobileRegisterModal.Show()
		self.mobileRegisterModal.SetTop()

	def __ToggleMobileRegisterModal(self, defaultMode=0):
		if defaultMode == 0:
			self.__OpenMobileCreateAccountModal()
		else:
			self.__OpenMobileForgotAccountModal()

	def __OnClickMobileQuickFillRegister(self):
		self.__MobileDismissKeyboard()
		if not MOBILE_REGISTER:
			return
		if getattr(self, "mobileRegisterModal", None):
			self.mobileRegisterModal.Hide()
		self.mobileAutoRegRetryCount = 0
		self.__StartFirstLaunchAutoRegister()

	def __OnClickSubmitMobileRegister(self):
		self.__MobileDismissKeyboard()
		if not MOBILE_REGISTER:
			return
		# a request typed by the player is never the automatic first account (a failed automatic attempt
		# used to leave this set, and "name already taken" then created a random account instead)
		self.mobileIsAutoRegAttempt = False
		mode = getattr(self, "mobileRegModalMode", 0)
		rawUser = (self.mobileRegIdEdit.GetText() if self.mobileRegIdEdit else "").strip().lower()
		rawEmail = (self.mobileRegEmailEdit.GetText() if self.mobileRegEmailEdit else "").strip().lower()
		rawPwd = (self.mobileRegPwdEdit.GetText() if self.mobileRegPwdEdit else "").strip()
		rawPin = (self.mobileRegPinEdit.GetText() if self.mobileRegPinEdit else "").strip()
		rawCap = (self.mobileRegCapEdit.GetText() if self.mobileRegCapEdit else "").strip()

		if rawCap != getattr(self, "mobileRegCapCode", ""):
			self.__RefreshMobileRegCaptcha()
			self.PopupNotifyMessage("—„“ «· Õﬁﬁ (CAPTCHA) €Ì— ’ÕÌÕ° Õ«Ê· „—… √Œ—Ï.")
			return

		if mode in (0, 1) and not _IsSafeNewPassword(rawPwd):
			self.PopupNotifyMessage("ﬂ·„… «·„—Ê—: „‰ 5 ≈·Ï 16 Õ—›« √Ê —ﬁ„« ≈‰Ã·Ì“Ì«° »œÊ‰ „”«›«  √Ê «·—„Ê“ ' \" \\ ` $")
			return

		if mode == 0: # Create Account
			if len(rawUser) < 5 or len(rawUser) > 16 or not rawUser.isalnum():
				self.PopupNotifyMessage("«”„ «·„” Œœ„ ÌÃ» √‰ Ì ﬂÊ‰ „‰ 5 ≈·Ï 16 Õ—›« √Ê —ﬁ„« »«··€… «·≈‰Ã·Ì“Ì… ›ﬁÿ.")
				return
			if len(rawPwd) < 5 or len(rawPwd) > 16:
				self.PopupNotifyMessage("ﬂ·„… «·„—Ê— ÌÃ» √‰   ﬂÊ‰ „‰ 5 ≈·Ï 16 Õ—›« √Ê —ﬁ„«.")
				return
			if len(rawPin) != 7 or not rawPin.isdigit():
				self.PopupNotifyMessage("ﬂÊœ Õ–› «·‘Œ’Ì… ÌÃ» √‰ Ì ﬂÊ‰ „‰ 7 √—ﬁ«„ ›ﬁÿ.")
				return
			self.mobilePendingRegData = (rawUser, rawPwd)
			packetLogin = "@r@%s:%s" % (rawUser, rawPin)
			waitMsg = "Ã«—Ì ≈‰‘«¡ «·Õ”«»..."
		elif mode == 1: # Forgot Password
			if len(rawUser) < 5 or len(rawUser) > 16 or not rawUser.isalnum():
				self.PopupNotifyMessage("Ì—ÃÏ ≈œŒ«· «”„ «·„” Œœ„ «·Œ«’ »Õ”«»ﬂ »‘ﬂ· ’ÕÌÕ.")
				return
			if len(rawEmail) < 7 or "@" not in rawEmail or "." not in rawEmail.split("@")[-1]:
				self.PopupNotifyMessage("Ì—ÃÏ ≈œŒ«· «·»—Ìœ «·≈·ﬂ —Ê‰Ì «·„— »ÿ »«·Õ”«».")
				return
			if len(rawPin) != 7 or not rawPin.isdigit():
				self.PopupNotifyMessage("Ì—ÃÏ ≈œŒ«· ﬂÊœ «·Õ–› Ê«·√„«‰ (7 √—ﬁ«„) «·Œ«’ »«·Õ”«».")
				return
			if len(rawPwd) < 5 or len(rawPwd) > 16:
				self.PopupNotifyMessage("ﬂ·„… «·„—Ê— «·ÃœÌœ… ÌÃ» √‰   ﬂÊ‰ „‰ 5 ≈·Ï 16 Õ—›« √Ê —ﬁ„«.")
				return
			hash6 = _MobileFNV1aHex8("%s:%s" % (rawEmail, rawPin))[:6]
			self.mobilePendingRegData = (rawUser, rawPwd)
			packetLogin = "@p@%s:%s" % (rawUser, hash6)
			waitMsg = "Ã«—Ì «· Õﬁﬁ Ê ÕœÌÀ ﬂ·„… «·„—Ê—..."
		else: # Forgot Username
			if len(rawEmail) < 7 or "@" not in rawEmail or "." not in rawEmail.split("@")[-1]:
				self.PopupNotifyMessage("Ì—ÃÏ ≈œŒ«· «·»—Ìœ «·≈·ﬂ —Ê‰Ì «·„— »ÿ »«·Õ”«».")
				return
			if len(rawPwd) < 5 or len(rawPwd) > 16:
				self.PopupNotifyMessage("Ì—ÃÏ ≈œŒ«· ﬂ·„… «·„—Ê— «·Œ«’… »«·Õ”«».")
				return
			self.mobileRecovEmailHash8 = _MobileFNV1aHex8(rawEmail)
			self.mobileRecovPasswd = rawPwd
			self.mobileRecovUserBuf = ""
			packetLogin = "@u@0:%s" % self.mobileRecovEmailHash8
			waitMsg = "Ã«—Ì «·»ÕÀ Ê«” —Ã«⁄ «”„ «·„” Œœ„..."

		if constInfo.SEQUENCE_PACKET_ENABLE:
			net.SetPacketSequenceMode()
		self.PopupDisplayMessage(waitMsg)
		self.stream.SetLoginInfo(packetLogin, rawPwd)
		self.stream.Connect()

	def __OnClickMobileDiscord(self):
		self.__MobileDismissKeyboard()
		opened = False
		if mobileInput and hasattr(mobileInput, "OpenURL"):
			try:
				mobileInput.OpenURL(DISCORD_INVITE_URL)
				opened = True
			except:
				pass
		if not opened:
			try:
				os.system('am start -a android.intent.action.VIEW -d "%s"' % DISCORD_INVITE_URL)
				opened = True
			except:
				pass
		if not opened:
			self.PopupNotifyMessage("Discord: %s" % DISCORD_INVITE_URL)

	def __ToggleMobilePatchNotes(self):
		self.__MobileDismissKeyboard()
		if not getattr(self, "mobilePatchNotesModal", None):
			return
		if self.mobilePatchNotesModal.IsShow():
			self.mobilePatchNotesModal.Hide()
		else:
			if constInfo.ENABLE_SAVE_ACCOUNT and getattr(self, "saveAccountBoard", None):
				self.saveAccountBoard.Hide()
			if getattr(self, "mobilePrivacyModal", None):
				self.mobilePrivacyModal.Hide()
			self.mobilePatchNotesModal.Show()
			self.mobilePatchNotesModal.SetTop()

	def __ToggleMobilePrivacyPolicy(self):
		self.__MobileDismissKeyboard()
		# the full rules and privacy summary to read (uimobilerules.py); the small summary box
		# below stays as the fallback
		try:
			for m in (getattr(self, "saveAccountBoard", None), getattr(self, "mobilePatchNotesModal", None),
			          getattr(self, "mobilePrivacyModal", None), getattr(self, "mobileRegisterModal", None)):
				if m:
					m.Hide()
			self.__GetMobileRulesGate().OpenForReading(ui.__mem_func__(self.__OnClickOpenPrivacyWeb))
			return
		except Exception as e:
			dbg.TraceError("introLogin: rules page failed, summary box used: %s" % str(e))
		if not getattr(self, "mobilePrivacyModal", None):
			return
		if self.mobilePrivacyModal.IsShow():
			self.mobilePrivacyModal.Hide()
		else:
			if constInfo.ENABLE_SAVE_ACCOUNT and getattr(self, "saveAccountBoard", None):
				self.saveAccountBoard.Hide()
			if getattr(self, "mobilePatchNotesModal", None):
				self.mobilePatchNotesModal.Hide()
			self.mobilePrivacyModal.Show()
			self.mobilePrivacyModal.SetTop()

	def __OnClickOpenPrivacyWeb(self):
		self.__MobileDismissKeyboard()
		if mobileInput and hasattr(mobileInput, "OpenURL"):
			try:
				mobileInput.OpenURL(PRIVACY_POLICY_URL)
				return
			except:
				pass
		try:
			os.system('am start -a android.intent.action.VIEW -d "%s"' % PRIVACY_POLICY_URL)
		except:
			pass

	def __ToggleMobileSavedAccounts(self):
		self.__MobileDismissKeyboard()
		if not constInfo.ENABLE_SAVE_ACCOUNT or not getattr(self, "saveAccountBoard", None):
			return
		if self.saveAccountBoard.IsShow():
			self.saveAccountBoard.Hide()
		else:
			if getattr(self, "mobilePatchNotesModal", None):
				self.mobilePatchNotesModal.Hide()
			if getattr(self, "mobilePrivacyModal", None):
				self.mobilePrivacyModal.Hide()
			self.SAB_BtnRearrange()
			self.saveAccountBoard.Show()
			self.saveAccountBoard.SetTop()

	def __OnToggleRememberAccount(self, isChecked):
		if isChecked and constInfo.ENABLE_SAVE_ACCOUNT:
			idTxt = self.idEditLine.GetText() if self.idEditLine else ""
			pwdTxt = self.pwdEditLine.GetText() if self.pwdEditLine else ""
			if idTxt and pwdTxt:
				self.__AutoSaveCurrentAccount(idTxt, pwdTxt)

	def __AutoSaveCurrentAccount(self, idTxt, pwdTxt):
		if not constInfo.ENABLE_SAVE_ACCOUNT or not idTxt or not pwdTxt:
			return
		targetSlot = -1
		for idx in xrange(16):
			slotData = self.SAB_GetAccountData(idx)
			if slotData and slotData[0] == idTxt:
				targetSlot = idx
				break
		if targetSlot < 0:
			for idx in xrange(16):
				if not self.SAB_GetAccountData(idx):
					targetSlot = idx
					if idx >= self.sab_unlocked_slots:
						self.sab_unlocked_slots = min(16, ((idx // 2) + 1) * 2)
						self.__SaveSABSlotLimit()
					break
		if targetSlot >= 0:
			self.SAB_SetAccountData(targetSlot, (idTxt, pwdTxt))
			self.SAB_SaveAccountData()
			self.SAB_BtnRearrange()

	def __UpdateSavedAccountsButtonCount(self):
		if not IS_MOBILE or not getattr(self, "mobileSavedAccBtn", None):
			return
		cnt = 0
		if constInfo.ENABLE_SAVE_ACCOUNT:
			for idx in xrange(16):
				if self.SAB_GetAccountData(idx):
					cnt += 1
		self.mobileSavedAccBtn.SetText("«·Õ”«»«  «·„Õ›ÊŸ…   %d >" % cnt)

	def __HideMobileBackgroundImages(self):
		if not IS_MOBILE:
			return
		for bgName in ("bg1", "bg2", "BG1", "BG2", "BackGround", "background", "login4"):
			try:
				bgObj = self.GetChild2(bgName)
				if bgObj:
					bgObj.Hide()
			except:
				pass
		for ch in getattr(self, "Children", []):
			if isinstance(ch, (ui.ImageBox, ui.ExpandedImageBox)):
				try:
					ch.Hide()
				except:
					pass

	def __ApplyMobileAutoFillAccount(self):
		if not IS_MOBILE or not constInfo.ENABLE_SAVE_ACCOUNT:
			return
		if not self.idEditLine or not self.pwdEditLine:
			return
		prioSlot = getattr(self, "sab_priority_slot", 0)
		accData = self.SAB_GetAccountData(prioSlot)
		if not accData:
			for idx in xrange(16):
				cand = self.SAB_GetAccountData(idx)
				if cand:
					self.sab_priority_slot = idx
					self.__SaveSABPriority()
					accData = cand
					break
		if accData:
			self.idEditLine.SetText(str(accData[0]))
			self.pwdEditLine.SetText(str(accData[1]))
			if getattr(self, "mobileIdBox", None):
				self.mobileIdBox.SetFocusedState(self.idEditLine.IsFocus())
			if getattr(self, "mobilePwdBox", None):
				self.mobilePwdBox.SetFocusedState(self.pwdEditLine.IsFocus())

	def __GetMobileActiveServerID(self):
		regionID = self.__GetRegionID()
		serverID = self.__GetServerID()
		try:
			if serverInfo.REGION_DICT[regionID].has_key(serverID):
				return serverID
			return sorted(serverInfo.REGION_DICT[regionID].keys())[0]
		except:
			return 1

	def __ApplyMobileChannelConnection(self, channelID):
		regionID = self.__GetRegionID()
		serverID = self.__GetMobileActiveServerID()
		try:
			channelDict = serverInfo.REGION_DICT[regionID][serverID]["channel"]
		except:
			return

		if not channelDict.has_key(channelID):
			channelID = sorted(channelDict.keys())[0]

		if channelDict[channelID].get("state", "") == serverInfo.STATE_DICT.get(3, "FULL"):
			self.PopupNotifyMessage(localeInfo.CHANNEL_NOTIFY_FULL)
			return

		self.mobileSelectedChannelID = channelID
		try:
			self.channelList.SelectItem(self.__ChannelIDToChannelIndex(channelID))
		except:
			pass

		try:
			serverName = serverInfo.REGION_DICT[regionID][serverID]["name"]
			channelName = channelDict[channelID]["name"]
		except:
			serverName = localeInfo.CHANNEL_EMPTY_SERVER
			channelName = localeInfo.CHANNEL_NORMAL % channelID

		self.__SetServerInfo("%s, %s " % (serverName, channelName))

		try:
			ip = channelDict[channelID]["ip"]
			tcp_port = channelDict[channelID]["tcp_port"]
		except:
			return

		try:
			account_ip = serverInfo.REGION_AUTH_SERVER_DICT[regionID][serverID]["ip"]
			account_port = serverInfo.REGION_AUTH_SERVER_DICT[regionID][serverID]["port"]
		except:
			account_ip = 0
			account_port = 0

		try:
			markKey = regionID * 1000 + serverID * 10
			markAddrValue = serverInfo.MARKADDR_DICT[markKey]
			net.SetMarkServer(markAddrValue["ip"], markAddrValue["tcp_port"])
			app.SetGuildMarkPath(markAddrValue["mark"])
			app.SetGuildSymbolPath(markAddrValue["symbol_path"])
		except:
			pass

		self.stream.SetConnectInfo(ip, tcp_port, account_ip, account_port)

		try:
			f = _SafeOpenFile("channel.inf", "w")
			f.write("%d %d %d" % (serverID, channelID, regionID))
			f.close()
		except:
			pass

		self.__RefreshMobileChannelPopupButtons()

	def __InitMobileDefaultChannel(self):
		self.__RefreshServerList()
		loadRegionID, loadServerID, loadChannelID = self.__LoadChannelInfo()
		serverIndex = self.__ServerIDToServerIndex(loadRegionID, loadServerID)
		if serverIndex < 0:
			serverIndex = 0
		self.serverList.SelectItem(serverIndex)
		self.__RequestServerStateList()
		self.__RefreshServerStateList()

		regionID = self.__GetRegionID()
		serverID = self.__GetMobileActiveServerID()
		channelID = loadChannelID if loadChannelID > 0 else 1
		try:
			channelDict = serverInfo.REGION_DICT[regionID][serverID]["channel"]
			chKeys = sorted(channelDict.keys())
			if constInfo.ENABLE_RANDOM_CHANNEL_SEL and len(chKeys) > 0:
				channelID = chKeys[app.GetRandom(0, len(chKeys) - 1)]
			elif not channelDict.has_key(channelID) and len(chKeys) > 0:
				channelID = chKeys[0]
		except:
			channelID = 1

		self.__ApplyMobileChannelConnection(channelID)

	def __RefreshMobileChannelPopupButtons(self):
		if not IS_MOBILE or not getattr(self, "mobileChannelPopup", None):
			return
		regionID = self.__GetRegionID()
		serverID = self.__GetMobileActiveServerID()
		try:
			channelDict = serverInfo.REGION_DICT[regionID][serverID]["channel"]
		except:
			return

		chKeys = sorted(channelDict.keys())
		curChannelID = getattr(self, "mobileSelectedChannelID", 0)
		if curChannelID <= 0 or not channelDict.has_key(curChannelID):
			curChannelID = self.__GetChannelID()
			if curChannelID <= 0 and len(chKeys) > 0:
				curChannelID = chKeys[0]
			self.mobileSelectedChannelID = curChannelID

		scrW, scrH, sabX, sabW, cardX, cardY, cardW, cardH, chanX, chanW = self.__GetMobileThreePanelCoords()
		popH = max(cardH, 54 + len(chKeys) * 44 + 12)
		self.mobileChannelPopup.SetSize(chanW, popH)
		self.mobileChannelPopup.SetPosition(chanX, cardY)

		if len(getattr(self, "mobileChannelBtns", [])) != len(chKeys):
			for oldBtn in getattr(self, "mobileChannelBtns", []):
				oldBtn.Hide()
			self.mobileChannelBtns = []
			for idx, chID in enumerate(chKeys):
				btn = MobileFlatButton(
					self.mobileChannelPopup, 14, 48 + idx * 44, chanW - 28, 36,
					"",
					lambda c=chID: self.__OnSelectMobileChannel(c),
					"DARK_ARROW"
				)
				self.mobileChannelBtns.append(btn)

		noneState = getattr(serverInfo, "STATE_NONE", "...")
		for idx, chID in enumerate(chKeys):
			chData = channelDict[chID]
			chName = chData.get("name", "CH %d" % chID)
			chState = chData.get("state", "")
			btn = self.mobileChannelBtns[idx]
			btn.style = "PRIMARY" if chID == curChannelID else "DARK_ARROW"
			if chState and chState != noneState and chState != "...":
				btn.SetText("%s  (%s)" % (chName, chState))
			else:
				btn.SetText(chName)
			btn.Show()

	def __OnSelectMobileChannel(self, channelID):
		self.__MobileDismissKeyboard()
		self.__ApplyMobileChannelConnection(channelID)

	def Open(self):
		if not os.path.exists("UserData"):
			try:
				os.makedirs("UserData")
			except:
				pass
		if not os.path.exists("UserData/environment"):
			try:
				os.makedirs("UserData/environment")
			except:
				pass
		ServerStateChecker.Create(self)

		# phones: a new installation starts with the high graphics preset (once; see uimobilelook.py)
		if IS_MOBILE:
			try:
				import uiMobileLook
				uiMobileLook.ApplyDefaultGraphicsOnce()
			except Exception as e:
				dbg.TraceError("introLogin: default graphics not applied: %s" % str(e))

		self.loginFailureMsgDict={
			"DEL_REQ"	: "Â–« «·Õ”«» „ÃœÊ· ··Õ–› «·‰Â«∆Ì Œ·«· 7 √Ì«„ »‰«¡ ⁄·Ï ÿ·»ﬂ.",
			"REGEXIST"	: "«”„ «·„” Œœ„ „”Ã· „”»ﬁ«° Ì—ÃÏ «Œ Ì«— «”„ ¬Œ—.",
			"REG_IP"	: "·ﬁœ Ê’·  ··Õœ «·√ﬁ’Ï ·≈‰‘«¡ «·Õ”«»«  «·ÌÊ„° Õ«Ê· ·«Õﬁ«.",
			"REG_BAD"	: "»Ì«‰«  «· ”ÃÌ· €Ì— ’«·Õ… («” Œœ„ 5-16 Õ—›« √Ê —ﬁ„« ≈‰Ã·Ì“Ì«).",
			"REG_ERR"	: " ⁄–— ≈‰‘«¡ «·Õ”«» Õ«·Ì«° Ì—ÃÏ «·„Õ«Ê·… »⁄œ ﬁ·Ì·.",
			"RST_WAIT"	: "„Õ«Ê·«  ﬂÀÌ—… Œ«ÿ∆…° «‰ Ÿ— 15 œﬁÌﬁ… À„ Õ«Ê· „—… √Œ—Ï.\n≈‰ ·„   –ﬂ— »Ì«‰« ﬂ «› Õ  –ﬂ—… ›Ì Discord: " + DISCORD_INVITE_URL,
			"RST_BAD"	: "«·»Ì«‰«  «·„œŒ·… €Ì— ’«·Õ….",
			"RST_NOML"	: "Â–« «·Õ”«» €Ì— „— »ÿ »»—Ìœ ≈·ﬂ —Ê‰Ì.\n«› Õ  –ﬂ—… ›Ì Discord: " + DISCORD_INVITE_URL,
			"RST_FAIL"	: "«·»Ì«‰«  €Ì— „ÿ«»ﬁ…:  √ﬂœ „‰ «”„ «·„” Œœ„ Ê«·»—Ìœ ÊﬂÊœ «·√„«‰ (7 √—ﬁ«„)° Ê√‰ «·Õ”«» „— »ÿ »»—Ìœ ≈·ﬂ —Ê‰Ì.",
			"USR_NONE"	: "·„ Ì „ «·⁄ÀÊ— ⁄·Ï Õ”«» „— »ÿ »Â–« «·»—Ìœ «·≈·ﬂ —Ê‰Ì Êﬂ·„… «·„—Ê—.",
			"ALREADY"	: localeInfo.LOGIN_FAILURE_ALREAY,
			"NOID"		: localeInfo.LOGIN_FAILURE_NOT_EXIST_ID,
			"WRONGPWD"	: localeInfo.LOGIN_FAILURE_WRONG_PASSWORD,
			"FULL"		: localeInfo.LOGIN_FAILURE_TOO_MANY_USER,
			"SHUTDOWN"	: localeInfo.LOGIN_FAILURE_SHUTDOWN,
			"REPAIR"	: localeInfo.LOGIN_FAILURE_REPAIR_ID,
			"BLOCK"		: localeInfo.LOGIN_FAILURE_BLOCK_ID,
			"WRONGMAT"	: localeInfo.LOGIN_FAILURE_WRONG_MATRIX_CARD_NUMBER,
			"QUIT"		: localeInfo.LOGIN_FAILURE_WRONG_MATRIX_CARD_NUMBER_TRIPLE,
			"BESAMEKEY"	: localeInfo.LOGIN_FAILURE_BE_SAME_KEY,
			"NOTAVAIL"	: localeInfo.LOGIN_FAILURE_NOT_AVAIL,
			"NOBILL"	: localeInfo.LOGIN_FAILURE_NOBILL,
			"BLKLOGIN"	: localeInfo.LOGIN_FAILURE_BLOCK_LOGIN,
			"WEBBLK"	: localeInfo.LOGIN_FAILURE_WEB_BLOCK,
			"BADSCLID"	: localeInfo.LOGIN_FAILURE_WRONG_SOCIALID,
			"AGELIMIT"	: localeInfo.LOGIN_FAILURE_SHUTDOWN_TIME,
		}

		self.loginFailureFuncDict = {
			"WRONGPWD"	: self.__DisconnectAndInputPassword,
			"QUIT"		: app.Exit,
		}

		if app.ENABLE_CSHIELD:
			self.loginFailureMsgDict["CSHIELD"] = localeInfo.LOGIN_FAILURE_WRONG_CSHIELD_VERSION
			self.loginFailureFuncDict["CSHIELD"] = app.Exit
			self.loginFailureMsgDict["CS_HWID"] = localeInfo.LOGIN_FAILURE_CSHIELD_HWID
			
		systemSetting.GetWidth = wndMgr.GetScreenWidth
		systemSetting.GetHeight = wndMgr.GetScreenHeight

		self.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
		self.SetWindowName("LoginWindow")

		self.isClassicMode = False
		if not IS_MOBILE:
			try:
				import _winreg
				_tmpKey = _winreg.OpenKey(_winreg.HKEY_CURRENT_USER, "SOFTWARE\\M2World_Unique\\Settings", 0, _winreg.KEY_READ)
				val, _ = _winreg.QueryValueEx(_tmpKey, "ClassicLogin")
				_winreg.CloseKey(_tmpKey)
				if str(val) == "1":
					self.isClassicMode = True
			except Exception:
				pass

		if self.isClassicMode and not IS_MOBILE:
			try:
				self.classicBg = ui.ExpandedImageBox()
				self.classicBg.SetParent(self)
				self.classicBg.LoadImage("locale/ae/ui/login.jpg")
				screen_w = wndMgr.GetScreenWidth()
				screen_h = wndMgr.GetScreenHeight()
				img_w = float(self.classicBg.GetWidth())
				img_h = float(self.classicBg.GetHeight())
				if img_w > 0 and img_h > 0:
					self.classicBg.SetScale(screen_w / img_w, screen_h / img_h)
				self.classicBg.SetSize(screen_w, screen_h)
				self.classicBg.Show()
			except Exception as e:
				dbg.TraceError("Classic Mode BG Error: %s" % e)

		if not self.__LoadScript(uiScriptLocale.LOCALE_UISCRIPT_PATH + "LoginWindow.py"):
			dbg.TraceError("LoginWindow.Open - __LoadScript Error")
			return

		self.__LoadLoginInfo("loginInfo.xml")

		if self.isClassicMode or IS_MOBILE:
			try:
				if self.GetChild2("bg1"): self.GetChild2("bg1").Hide()
			except:
				pass
			try:
				if self.GetChild2("bg2"): self.GetChild2("bg2").Hide()
			except:
				pass
			self.__HideMobileBackgroundImages()

		if app.loggined:
			self.loginFailureFuncDict = {
				"WRONGPWD"	: app.Exit,
				"WRONGMAT"	: app.Exit,
				"QUIT"		: app.Exit,
			}

		snd.SetSoundVolume(systemSetting.GetSoundVolume())
		if self.isClassicMode and not IS_MOBILE:
			snd.SetMusicVolume(systemSetting.GetMusicVolume())
			snd.FadeInMusic("BGM/login_window.mp3")
		else:
			if musicInfo.loginMusic != "":
				snd.SetMusicVolume(systemSetting.GetMusicVolume())
				snd.FadeInMusic("BGM/"+musicInfo.loginMusic)

		snd.SetSoundVolume(systemSetting.GetSoundVolume())
		ime.AddExceptKey(91)
		ime.AddExceptKey(93)
		self.Show()

		if INTERACTIVE_LOGIN == 1 and not self.isClassicMode:
			self.LoadMap()

		global SKIP_LOGIN_PHASE
		if SKIP_LOGIN_PHASE:
			if self.isStartError:
				self.connectBoard.Hide()
				self.loginBoard.Hide()
				if constInfo.ENABLE_SAVE_ACCOUNT:
					self.saveAccountBoard.Hide()
				self.serverBoard.Hide()
				self.PopupNotifyMessage(localeInfo.LOGIN_CONNECT_FAILURE, self.__ExitGame)
				return

			if self.loginInfo:
				self.serverBoard.Hide()
			else:
				self.__RefreshServerList()
				self.__OpenServerBoard()
		else:
			if IS_MOBILE:
				if not self.stream.GetConnectAddr():
					self.__InitMobileDefaultChannel()
				self.__OpenLoginBoard()
				self.__HideMobileBackgroundImages()
			else:
				connectingIP = self.stream.GetConnectAddr()
				if connectingIP:
					if app.USE_OPENID and not app.OPENID_TEST:
						self.__RefreshServerList()
						self.__OpenServerBoard()
					else:
						self.__OpenLoginBoard()
						if IsFullBackImage() and not IS_MOBILE:
							self.GetChild("bg1").Hide()
							self.GetChild("bg2").Show()
				else:
					self.__RefreshServerList()
					self.__OpenServerBoard()

		if IS_MOBILE and not getattr(constInfo, "CYNK_INTRO_PLAYED", False):
			constInfo.CYNK_INTRO_PLAYED = True
			self.mobileCynkSplash = MobileCynkIntroSplash(self)

		app.ShowCursor()

		try:
			app.ShowGameWindow()
			app.HideSplash()
		except:
			pass
		if not IS_MOBILE:
			try:
				val = constInfo.GetWinRegKeyValue("SOFTWARE\\M2World_Unique\\Settings", "ClassicLogin")
				if val == "1":
					self.classicModeBtn.Down()
					self.__SetClassicMode()
			except:
				pass

	def LoadMap(self):
		if not hasattr(constInfo, "MOBILE_SAVED_GRAPHICS"):
			self.savedGraphicsLevel = systemSetting.GetGraphicsLevel()
			self.savedShadowQuality = systemSetting.GetShadowQualityLevel()
			self.savedTreeShadow = systemSetting.GetTreeShadow()
			constInfo.MOBILE_SAVED_GRAPHICS = (self.savedGraphicsLevel, self.savedShadowQuality, self.savedTreeShadow)

		systemSetting.SetShadowQualityLevel(0 if IS_MOBILE else 3)
		systemSetting.SetTreeShadow(0 if IS_MOBILE else 3)
		systemSetting.SetGraphicsLevel(1 if IS_MOBILE else 3)
		if app.ENABLE_FOV_OPTION:
			systemSetting.SetFOVLevel(30.0)

		# The view of the 3D background comes from one table for PC and mobile (introviewpoint.py).
		# PC: always the first view of the table - the same coordinates and camera as before.
		# Mobile: one of the table at random on every start of the game.
		try:
			import introViewpoint
			pc_env = introViewpoint.Pick()
		except Exception as e:
			introViewpoint = None
			dbg.TraceError("introLogin: view table not loaded, first view used: %s" % str(e))
			pc_env = {'x' : 1085800, 'y': 1777300, 'dis' : 2500.0, 'pit' : 5.0, 'rot' : 80.0, 'height' : 300.0, 'snow' : 0 }
		constInfo.MOBILE_INTRO_ENV_LIST = [pc_env]

		if IS_MOBILE and getattr(constInfo, "MOBILE_INTRO_MAP_READY", False) and getattr(constInfo, "MOBILE_INTRO_WARPED_XY", None) == (pc_env['x'], pc_env['y']):
			constInfo.MOBILE_INTRO_ENV = dict(pc_env)
			app.SetCamera(pc_env['dis'], pc_env['pit'], pc_env['rot'], pc_env['height'])
			app.UpdateGame()
			try:
				self.GetChild("bg2").Hide()
			except:
				pass
			return

		map_random = dict(pc_env)
		app.SetCamera(map_random['dis'], map_random['pit'], map_random['rot'], map_random['height'])
		net.Warp(map_random['x'], map_random['y'])
		if IS_MOBILE and introViewpoint and map_random.get('index', 0) != 0:
			loadedMapName = ""
			try:
				loadedMapName = background.GetCurrentMapName()
			except:
				loadedMapName = ""
			if not loadedMapName:
				# the map of the chosen view is not in this client: the first view instead
				map_random = introViewpoint.UseDefault()
				app.SetCamera(map_random['dis'], map_random['pit'], map_random['rot'], map_random['height'])
				net.Warp(map_random['x'], map_random['y'])
		background.SetViewDistanceSet(background.DISTANCE0, 7200 if IS_MOBILE else 25600)
		background.SelectViewDistanceNum(background.DISTANCE0)
		background.SetEnvironmentData(0)

		if IS_MOBILE:
			constInfo.MOBILE_INTRO_WARPED_XY = (map_random['x'], map_random['y'])
			constInfo.MOBILE_INTRO_ENV = map_random
			constInfo.MOBILE_INTRO_LAST_WARP = app.GetTime()
			constInfo.MOBILE_INTRO_MAP_READY = True
			app.UpdateGame()

		try:
			self.GetChild("bg2").Hide()
		except:
			pass

	def OnRender(self):
		if INTERACTIVE_LOGIN == 1 and not getattr(self, 'isClassicMode', False):
			if IS_MOBILE and getattr(constInfo, "MOBILE_INTRO_MAP_READY", False):
				env = constInfo.MOBILE_INTRO_ENV
				app.SetCamera(env['dis'], env['pit'], env['rot'], env['height'])
				app.RenderGame()
				grp.PopState()
				grp.SetInterfaceRenderState()
			elif not IS_MOBILE:
				app.RenderGame()
				grp.PopState()
				grp.SetInterfaceRenderState()

	def Close(self):
		if IS_MOBILE:
			self.__MobileDismissKeyboard()

		if self.connectingDialog:
			self.connectingDialog.Close()
		self.connectingDialog = None
		if hasattr(self, 'questionDialog') and self.questionDialog:
			self.questionDialog.Close()
		self.questionDialog = None
		ServerStateChecker.Initialize(self)

		if musicInfo.loginMusic != "" and musicInfo.selectMusic != "":
			snd.FadeOutMusic("BGM/"+musicInfo.loginMusic)

		self.idEditLine.SetTabEvent(0)
		self.idEditLine.SetReturnEvent(0)
		self.pwdEditLine.SetReturnEvent(0)
		self.pwdEditLine.SetTabEvent(0)

		self.connectBoard = None
		self.loginBoard = None
		if constInfo.ENABLE_SAVE_ACCOUNT:
			self.saveAccountBoard = None
		self.idEditLine = None
		self.pwdEditLine = None
		self.inputDialog = None
		self.connectingDialog = None
		self.loadingImage = None

		self.serverBoard = None
		self.serverList = None
		self.channelList = None

		if IS_MOBILE:
			self.mobileCynkSplash = None
			self.mobileHeaderBanner = None
			self.mobileIdBox = None
			self.mobilePwdBox = None
			self.mobileLoginCardBg = None
			self.mobileChannelRow = None
			self.mobileChangeChannelBtn = None
			self.mobileRememberCheck = None
			self.mobileSavedAccBtn = None
			self.mobileLoginBtn = None
			self.mobileExitBtn = None
			self.mobileNotesBtn = None
			self.mobilePrivacyBtn = None
			self.mobileDiscordBtn = None
			self.mobileBottomPill = None
			self.mobilePatchNotesModal = None
			self.mobilePatchLines = []
			self.mobilePinKeypadModal = None
			self.mobileConnectingModal = None
			self.mobilePrivacyModal = None
			self.mobilePrivacyLines = []
			if getattr(self, "mobileRulesGate", None):
				self.mobileRulesGate.Destroy()
			self.mobileRulesGate = None
			self.mobileCloseSabBtn = None
			self.mobileServerOkBtn = None
			self.mobileServerCloseBtn = None
			self.mobileTopInputBar = None
			self.mobileTopInputText = None
			self.mobileOpenRegBtn = None
			self.mobileRegisterModal = None
			self.mobileRegIdEdit = None
			self.mobileRegPwdEdit = None
			self.mobileRegPinEdit = None
			self.mobileRegCapEdit = None
			self.mobileRegIdBox = None
			self.mobileRegPwdBox = None
			self.mobileRegPinBox = None
			self.mobileRegCapBox = None
			self.mobileRegCapText = None
			self.mobilePendingRegData = None

		self.VIRTUAL_KEY_ALPHABET_LOWERS = None
		self.VIRTUAL_KEY_ALPHABET_UPPERS = None
		self.VIRTUAL_KEY_SYMBOLS = None
		self.VIRTUAL_KEY_NUMBERS = None

		if self.virtualKeyboard:
			for keyIndex in xrange(0, VIRTUAL_KEYBOARD_NUM_KEYS+1):
				key = self.GetChild2("key_%d" % keyIndex)
				if key:
					key.SetEvent(None)
			self.GetChild("key_space").SetEvent(None)
			self.GetChild("key_backspace").SetEvent(None)
			self.GetChild("key_enter").SetEvent(None)
			self.GetChild("key_shift").SetToggleDownEvent(None)
			self.GetChild("key_shift").SetToggleUpEvent(None)
			self.GetChild("key_at").SetToggleDownEvent(None)
			self.GetChild("key_at").SetToggleUpEvent(None)
			self.virtualKeyboard = None

		self.KillFocus()
		self.Hide()
		self.stream.popupWindow.Close()
		self.loginFailureFuncDict = None
		ime.ClearExceptKey()
		app.HideCursor()
		if not IS_MOBILE:
			self.__RestoreSavedGraphics()
			if INTERACTIVE_LOGIN == 1 and not getattr(self, 'isClassicMode', False):
				background.Destroy()

	def __SaveChannelInfo(self):
		try:
			file=_SafeOpenFile("channel.inf", "w")
			file.write("%d %d %d" % (self.__GetServerID(), self.__GetChannelID(), self.__GetRegionID()))
			file.close()
		except:
			pass

	def __LoadChannelInfo(self):
		try:
			file=_SafeOpenFile("channel.inf", "r")
			lines=file.readlines()
			file.close()
			if len(lines)>0:
				tokens=lines[0].split()
				selServerID=int(tokens[0])
				selChannelID=int(tokens[1])
				if len(tokens) == 3:
					regionID = int(tokens[2])
				return regionID, selServerID, selChannelID
		except:
			return -1, -1, -1

	def __ExitGame(self):
		self.__RestoreSavedGraphics()
		if IS_MOBILE and mobileInput and hasattr(mobileInput, "CloseApp"):
			try:
				mobileInput.CloseApp()
				return
			except:
				pass
		app.Exit()

	def SetIDEditLineFocus(self):
		if self.idEditLine != None:
			if IS_MOBILE:
				self.__MobileFocusID()
			else:
				self.idEditLine.SetFocus()

	def SetPasswordEditLineFocus(self):
		if constInfo.ENABLE_CLEAN_DATA_IF_FAIL_LOGIN:
			if self.idEditLine != None:
				self.idEditLine.SetText("")
				if IS_MOBILE:
					self.__MobileFocusID()
				else:
					self.idEditLine.SetFocus()
			if self.pwdEditLine != None:
				self.pwdEditLine.SetText("")
		else:
			if self.pwdEditLine != None:
				if IS_MOBILE:
					self.__MobileFocusPWD()
				else:
					self.pwdEditLine.SetFocus()

	def __RestoreSavedGraphics(self):
		if hasattr(self, "savedGraphicsLevel"):
			systemSetting.SetShadowQualityLevel(self.savedShadowQuality)
			systemSetting.SetTreeShadow(self.savedTreeShadow)
			systemSetting.SetGraphicsLevel(self.savedGraphicsLevel)
			del self.savedGraphicsLevel

	def OnEndCountDown(self):
		self.isNowCountDown = False
		self.timeOutMsg = False
		self.OnConnectFailure()

	def OnConnectFailure(self):
		if self.isNowCountDown:
			return
		snd.PlaySound("sound/ui/loginfail.wav")
		if self.connectingDialog:
			self.connectingDialog.Close()
		self.connectingDialog = None

		if app.loggined:
			self.PopupNotifyMessage(localeInfo.LOGIN_CONNECT_FAILURE, self.__ExitGame)
		elif self.timeOutMsg:
			self.PopupNotifyMessage(localeInfo.LOGIN_FAILURE_TIMEOUT, self.SetPasswordEditLineFocus)
		else:
			self.PopupNotifyMessage(localeInfo.LOGIN_CONNECT_FAILURE, self.SetPasswordEditLineFocus)

	def OnHandShake(self):
		if not IsLoginDelay():
			snd.PlaySound("sound/ui/loginok.wav")
			constInfo.ACCOUNT_NAME = str(self.idEditLine.GetText())
			self.PopupDisplayMessage(localeInfo.LOGIN_CONNECT_SUCCESS)

	def OnLoginStart(self):
		if not IsLoginDelay():
			self.PopupDisplayMessage(localeInfo.LOGIN_PROCESSING)

	def __OnConfirmUnlockDeletedAccount(self, user, pwd):
		if hasattr(self, "questionDialog") and self.questionDialog:
			self.questionDialog.Close()
			self.questionDialog = None
		self.mobilePendingRegData = (user, pwd)
		if constInfo.SEQUENCE_PACKET_ENABLE:
			net.SetPacketSequenceMode()
		self.PopupDisplayMessage("Ã«—Ì ≈·€«¡ ÿ·» «·Õ–› Ê«” ⁄«œ… Õ”«»ﬂ...")
		self.stream.SetLoginInfo("@k@%s" % user, pwd)
		self.stream.Connect()

	def __OnCancelUnlockDeletedAccount(self):
		if hasattr(self, "questionDialog") and self.questionDialog:
			self.questionDialog.Close()
			self.questionDialog = None

	def OnLoginFailure(self, error):
		if self.connectingDialog:
			self.connectingDialog.Close()
		self.connectingDialog = None
		if getattr(self, "mobileConnectingModal", None):
			self.mobileConnectingModal.Close()

		if MOBILE_REGISTER and error == "REGEXIST" and getattr(self, "mobileIsAutoRegAttempt", False):
			net.Disconnect()
			if getattr(self, "mobileAutoRegRetryCount", 0) < 3:
				self.mobileAutoRegRetryCount = getattr(self, "mobileAutoRegRetryCount", 0) + 1
				self.__StartFirstLaunchAutoRegister()
				return
			self.mobileIsAutoRegAttempt = False

		if MOBILE_REGISTER and error and (error.startswith("+") or error.startswith("=")):
			net.Disconnect()
			self.mobileRecovUserBuf = getattr(self, "mobileRecovUserBuf", "") + error[1:]
			if error.startswith("+"):
				nextChunk = len(self.mobileRecovUserBuf) // 7
				if nextChunk <= 9 and getattr(self, "mobileRecovEmailHash8", ""):
					if constInfo.SEQUENCE_PACKET_ENABLE:
						net.SetPacketSequenceMode()
					self.stream.SetLoginInfo("@u@%d:%s" % (nextChunk, self.mobileRecovEmailHash8), getattr(self, "mobileRecovPasswd", ""))
					self.stream.Connect()
					return
			recoveredRaw = self.mobileRecovUserBuf
			recoveredPwd = getattr(self, "mobileRecovPasswd", "")
			self.mobileRecovUserBuf = ""
			if getattr(self, "mobileRegisterModal", None):
				self.mobileRegisterModal.Hide()
			userList = [u.strip() for u in recoveredRaw.split(",") if u.strip()]
			if userList:
				firstUser = userList[0]
				constInfo.ACCOUNT_NAME = str(firstUser)
				if self.idEditLine:
					self.idEditLine.SetText(firstUser)
				if self.pwdEditLine and recoveredPwd:
					self.pwdEditLine.SetText(recoveredPwd)
				if getattr(self, "mobileIdBox", None):
					self.mobileIdBox.SetFocusedState(False)
				if getattr(self, "mobilePwdBox", None):
					self.mobilePwdBox.SetFocusedState(False)
				if recoveredPwd:
					for uName in userList:
						self.__AutoSaveCurrentAccount(uName, recoveredPwd)
				snd.PlaySound("sound/ui/loginok.wav")
				self.PopupNotifyMessage(" „ «” —Ã«⁄ ÊÕ›Ÿ «·Õ”«»«  «·„— »ÿ… »»—Ìœﬂ: %s" % " , ".join(userList))
				return

		if MOBILE_REGISTER and error == "DEL_REQ":
			net.Disconnect()
			curId = (self.idEditLine.GetText() if self.idEditLine else "").strip().lower()
			curPwd = (self.pwdEditLine.GetText() if self.pwdEditLine else "").strip()
			if curId and curPwd:
				self.questionDialog = uiCommon.QuestionDialog()
				self.questionDialog.SetText("Â–« «·Õ”«» „ÃœÊ· ··Õ–›. Â·  —€» ›Ì ≈·€«¡ «·Õ–› Ê«” ⁄«œ… Õ”«»ﬂ «·¬‰ø")
				self.questionDialog.SetAcceptEvent(lambda u=curId, p=curPwd: self.__OnConfirmUnlockDeletedAccount(u, p))
				self.questionDialog.SetCancelEvent(ui.__mem_func__(self.__OnCancelUnlockDeletedAccount))
				self.questionDialog.Open()
				return

		if MOBILE_REGISTER and error in ("REG_OK", "RST_OK"):
			net.Disconnect()
			self.mobileIsAutoRegAttempt = False
			self.__MarkFirstLaunchAutoRegDone()
			regData = getattr(self, "mobilePendingRegData", None)
			self.mobilePendingRegData = None
			if getattr(self, "mobileRegisterModal", None):
				self.mobileRegisterModal.Hide()
			if regData:
				newId, newPwd = regData[0], regData[1]
				constInfo.ACCOUNT_NAME = str(newId)
				if self.idEditLine:
					self.idEditLine.SetText(newId)
				if self.pwdEditLine:
					self.pwdEditLine.SetText(newPwd)
				if getattr(self, "mobileIdBox", None):
					self.mobileIdBox.SetFocusedState(False)
				if getattr(self, "mobilePwdBox", None):
					self.mobilePwdBox.SetFocusedState(False)
				self.__AutoSaveCurrentAccount(newId, newPwd)
				snd.PlaySound("sound/ui/loginok.wav")
				self.Connect(newId, newPwd)
				return
		if MOBILE_REGISTER and error in ("REGEXIST", "REG_IP", "REG_BAD", "REG_ERR", "RST_WAIT", "RST_BAD", "RST_NOML", "RST_FAIL", "USR_NONE", "DEL_REQ"):
			net.Disconnect()
			self.mobilePendingRegData = None

		try:
			loginFailureMsg = self.loginFailureMsgDict[error]
		except KeyError:
			loginFailureMsg = localeInfo.LOGIN_FAILURE_UNKNOWN + error

		loginFailureFunc = self.loginFailureFuncDict.get(error, self.SetPasswordEditLineFocus)
		if app.loggined:
			self.PopupNotifyMessage(loginFailureMsg, self.__ExitGame)
		else:
			self.PopupNotifyMessage(loginFailureMsg, loginFailureFunc)
		snd.PlaySound("sound/ui/loginfail.wav")

	def __DisconnectAndInputID(self):
		if self.connectingDialog:
			self.connectingDialog.Close()
		self.connectingDialog = None
		self.SetIDEditLineFocus()
		net.Disconnect()

	def __DisconnectAndInputPassword(self):
		if self.connectingDialog:
			self.connectingDialog.Close()
		self.connectingDialog = None
		self.SetPasswordEditLineFocus()
		net.Disconnect()

	if constInfo.ENABLE_SAVE_ACCOUNT:
		def SAB_LoadAccountData(self):
			if IS_MOBILE:
				for path in ("mobile_accounts.inf", "mark/mobile_accounts.inf"):
					try:
						f = _SafeOpenFile(path, "r")
						lines = f.readlines()
						f.close()
						for line in lines:
							parts = line.rstrip("\r\n").split("\t")
							if len(parts) == 3:
								sIdx = int(parts[0])
								if 0 <= sIdx < 16 and parts[1] and parts[2]:
									self.SAB_SetAccountData(sIdx, (parts[1], parts[2]))
						return
					except:
						pass
				return

			if constInfo.SAB.storeType == constInfo.SAB.ST_CACHE:
				return
			for idx in xrange(16):
				if constInfo.SAB.storeType == constInfo.SAB.ST_REGISTRY:
					id = constInfo.GetWinRegKeyValue(constInfo.SAB.regPath, constInfo.SAB.regName % (idx, constInfo.SAB.regValueId))
					pwd = constInfo.GetWinRegKeyValue(constInfo.SAB.regPath, constInfo.SAB.regName % (idx, constInfo.SAB.regValuePwd))
					if id and pwd:
						self.SAB_SetAccountData(idx, (id, pwd))
				elif constInfo.SAB.storeType == constInfo.SAB.ST_FILE:
					(id, pwd) = constInfo.GetJsonSABData(idx)
					if id and pwd:
						self.SAB_SetAccountData(idx, (id, pwd))

		def SAB_SaveAccountData(self):
			if IS_MOBILE:
				for path in ("mobile_accounts.inf", "mark/mobile_accounts.inf"):
					try:
						f = _SafeOpenFile(path, "w")
						for idx in xrange(16):
							_tSlot = self.SAB_GetAccountData(idx)
							if _tSlot:
								(id, pwd) = _tSlot
								f.write("%d\t%s\t%s\n" % (idx, str(id), str(pwd)))
						f.close()
						break
					except:
						pass
				return

			if constInfo.SAB.storeType == constInfo.SAB.ST_CACHE:
				return
			for idx in xrange(16):
				if constInfo.SAB.storeType == constInfo.SAB.ST_REGISTRY:
					_tSlot = self.SAB_GetAccountData(idx)
					if _tSlot:
						(id, pwd) = _tSlot
						constInfo.SetWinRegKeyValue(constInfo.SAB.regPath, constInfo.SAB.regName % (idx, constInfo.SAB.regValueId), id)
						constInfo.SetWinRegKeyValue(constInfo.SAB.regPath, constInfo.SAB.regName % (idx, constInfo.SAB.regValuePwd), pwd)
					else:
						constInfo.DelWinRegKeyValue(constInfo.SAB.regPath, constInfo.SAB.regName % (idx, constInfo.SAB.regValueId))
						constInfo.DelWinRegKeyValue(constInfo.SAB.regPath, constInfo.SAB.regName % (idx, constInfo.SAB.regValuePwd))
				elif constInfo.SAB.storeType == constInfo.SAB.ST_FILE:
					_tSlot = self.SAB_GetAccountData(idx)
					if _tSlot:
						constInfo.SetJsonSABData(idx, _tSlot)
					else:
						constInfo.DelJsonSABData(idx)

		def SAB_DelAccountData(self, slot):
			if constInfo.SAB.accData.get(slot):
				del constInfo.SAB.accData[slot]

		def SAB_GetAccountData(self, slot):
			return constInfo.SAB.accData.get(slot)

		def SAB_SetAccountData(self, slot, data):
			constInfo.SAB.accData[slot] = data

		def __LoadSABPriority(self):
			self.sab_priority_slot = 0
			if IS_MOBILE:
				for path in ("mobile_sab_priority.inf", "mark/mobile_sab_priority.inf"):
					try:
						f = _SafeOpenFile(path, "r")
						val = f.read().strip()
						f.close()
						if val:
							self.sab_priority_slot = max(0, min(15, int(val)))
							return
					except:
						pass

		def __SaveSABPriority(self):
			if IS_MOBILE:
				for path in ("mobile_sab_priority.inf", "mark/mobile_sab_priority.inf"):
					try:
						f = _SafeOpenFile(path, "w")
						f.write(str(getattr(self, "sab_priority_slot", 0)))
						f.close()
						break
					except:
						pass

		def SAB_Click_Priority(self, slot):
			if slot < 0 or slot >= 16:
				return
			_tSlot = self.SAB_GetAccountData(slot)
			if not _tSlot:
				return
			self.sab_priority_slot = slot
			self.__SaveSABPriority()
			(id, pwd) = _tSlot
			if self.idEditLine and self.pwdEditLine:
				self.idEditLine.SetText(str(id))
				self.pwdEditLine.SetText(str(pwd))
				if getattr(self, "mobileIdBox", None):
					self.mobileIdBox.SetFocusedState(self.idEditLine.IsFocus())
				if getattr(self, "mobilePwdBox", None):
					self.mobilePwdBox.SetFocusedState(self.pwdEditLine.IsFocus())
			self.SAB_BtnRearrange()

		def __LoadSABSlotLimit(self):
			self.__LoadSABPriority()
			self.sab_unlocked_slots = 4 if IS_MOBILE else 2
			if IS_MOBILE:
				for path in ("mobile_sab_limit.inf", "mark/mobile_sab_limit.inf"):
					try:
						f = _SafeOpenFile(path, "r")
						val = f.read().strip()
						f.close()
						if val:
							self.sab_unlocked_slots = max(4, int(val))
							return
					except:
						pass
				return

			if constInfo.SAB.storeType == constInfo.SAB.ST_REGISTRY:
				saved_limit = constInfo.GetWinRegKeyValue(constInfo.SAB.regPath, "UnlockedSlots")
				if saved_limit:
					self.sab_unlocked_slots = int(saved_limit)
			elif constInfo.SAB.storeType == constInfo.SAB.ST_FILE:
				try:
					if os.path.exists("UserData/sab_limit.txt"):
						with open("UserData/sab_limit.txt", "r") as f:
							self.sab_unlocked_slots = int(f.read())
				except:
					pass

		def __SaveSABSlotLimit(self):
			if IS_MOBILE:
				for path in ("mobile_sab_limit.inf", "mark/mobile_sab_limit.inf"):
					try:
						f = _SafeOpenFile(path, "w")
						f.write(str(self.sab_unlocked_slots))
						f.close()
						break
					except:
						pass
				return

			if constInfo.SAB.storeType == constInfo.SAB.ST_REGISTRY:
				constInfo.SetWinRegKeyValue(constInfo.SAB.regPath, "UnlockedSlots", str(self.sab_unlocked_slots))
			elif constInfo.SAB.storeType == constInfo.SAB.ST_FILE:
				try:
					if not os.path.exists("UserData"):
						os.makedirs("UserData")
					with open("UserData/sab_limit.txt", "w") as f:
						f.write(str(self.sab_unlocked_slots))
				except:
					pass

		def SAB_Click_AddSlot(self):
			if self.sab_unlocked_slots < 16:
				self.sab_unlocked_slots += 2
				self.__SaveSABSlotLimit()
				self.SAB_BtnRearrange()

		def SAB_Click_RemoveSlot(self):
			if self.sab_unlocked_slots > 2:
				self.sab_unlocked_slots -= 2
				self.__SaveSABSlotLimit()
				self.SAB_BtnRearrange()

		def SAB_BtnRearrange(self):
			GetObject = self.GetChild
			btnNameSave = constInfo.SAB.btnName["Save"]
			btnNameAccess = constInfo.SAB.btnName["Access"]
			btnNameRemove = constInfo.SAB.btnName["Remove"]
			
			if IS_MOBILE and not self.SAB_GetAccountData(getattr(self, "sab_priority_slot", 0)):
				for idx in xrange(16):
					if self.SAB_GetAccountData(idx):
						self.sab_priority_slot = idx
						self.__SaveSABPriority()
						break

			for idx in xrange(16):
				btnObjSave = GetObject(btnNameSave % idx)
				btnObjAccess = GetObject(btnNameAccess % idx)
				btnObjRemove = GetObject(btnNameRemove % idx)
				btnObjPrio = self.GetChild2("SabPrioBtn_%d" % idx) if IS_MOBILE else None
				
				if idx >= self.sab_unlocked_slots:
					if btnObjSave: btnObjSave.Hide()
					if btnObjAccess: btnObjAccess.Hide()
					if btnObjRemove: btnObjRemove.Hide()
					if btnObjPrio: btnObjPrio.Hide()
					continue

				_tSlot = self.SAB_GetAccountData(idx)
				if _tSlot:
					(id, pwd) = _tSlot
					if btnObjSave: btnObjSave.Hide()
					if btnObjAccess:
						btnObjAccess.Show()
						btnObjAccess.SetText(id)
						if idx < 12:
							tooltip_text = "„⁄—› ID: %s - «Œ ’«— »œ¡ F%d" % (id, idx + 1)
						else:
							tooltip_text = "„⁄—› ID: %s" % id
						btnObjAccess.SetToolTipText(tooltip_text)
						if btnObjAccess.ToolTipText:
							btnObjAccess.ToolTipText.SetPackedFontColor(0xff66FFFF)
					if btnObjRemove: btnObjRemove.Show()
					if btnObjPrio:
						isPrio = (idx == getattr(self, "sab_priority_slot", 0))
						btnObjPrio.style = "PRIMARY" if isPrio else "DARK_ARROW"
						btnObjPrio.SetText("*" if isPrio else "-")
						btnObjPrio.Show()
				else:
					if btnObjSave: btnObjSave.Show()
					if btnObjAccess:
						btnObjAccess.Hide()
						btnObjAccess.SetToolTipText("")
					if btnObjRemove: btnObjRemove.Hide()
					if btnObjPrio: btnObjPrio.Hide()

			screen_width = wndMgr.GetScreenWidth()
			screen_height = wndMgr.GetScreenHeight()
			rows = (self.sab_unlocked_slots + 1) / 2

			if IS_MOBILE:
				scrW, scrH, sabX, sabW, cardX, cardY, cardW, cardH, chanX, chanW = self.__GetMobileThreePanelCoords()
				board_width = sabW
				board_height = max(cardH, 50 + (rows * 42) + 48)
				board_x = sabX
				board_y = cardY if board_height <= cardH else max(20, (scrH - board_height) / 2)

				if self.saveAccountBoard:
					self.saveAccountBoard.SetSize(board_width, board_height)
					self.saveAccountBoard.SetPosition(board_x, board_y)

				if self.sab_unlocked_slots < 16:
					self.addSlotBtn.Show()
				else:
					self.addSlotBtn.Hide()

				if self.sab_unlocked_slots > 2:
					self.removeSlotBtn.Show()
				else:
					self.removeSlotBtn.Hide()

				if getattr(self, "mobileCloseSabBtn", None):
					self.mobileCloseSabBtn.SetPosition(board_width - 34, 6)

				btn_y = board_height - 42
				if self.sab_unlocked_slots > 2 and self.sab_unlocked_slots < 16:
					self.addSlotBtn.SetPosition((board_width / 2) + 6, btn_y)
					self.removeSlotBtn.SetPosition((board_width / 2) - 116, btn_y)
				elif self.sab_unlocked_slots < 16:
					self.addSlotBtn.SetPosition((board_width - 110) / 2, btn_y)
				elif self.sab_unlocked_slots > 2:
					self.removeSlotBtn.SetPosition((board_width - 110) / 2, btn_y)

				self.__UpdateSavedAccountsButtonCount()
				return

			board_width = 340
			board_height = 40 + (rows * 30) + 30
			if self.sab_unlocked_slots > 4:
				board_x = 80
				board_y = (screen_height / 2) - (board_height / 2) - 10
			else:
				board_x = (screen_width - board_width) / 2
				board_y = (screen_height / 2) - board_height - 60
			
			if self.saveAccountBoard:
				self.saveAccountBoard.SetSize(board_width, board_height)
				self.saveAccountBoard.SetPosition(board_x, board_y)

			if self.sab_unlocked_slots < 16:
				self.addSlotBtn.Show()
			else:
				self.addSlotBtn.Hide()

			if self.sab_unlocked_slots > 2:
				self.removeSlotBtn.Show()
			else:
				self.removeSlotBtn.Hide()

			btn_y = board_height - 30
			if self.sab_unlocked_slots > 2 and self.sab_unlocked_slots < 16:
				self.addSlotBtn.SetPosition((board_width / 2) + 5, btn_y)
				self.removeSlotBtn.SetPosition((board_width / 2) - 70, btn_y)
			elif self.sab_unlocked_slots < 16:
				self.addSlotBtn.SetPosition((board_width / 2) - 32, btn_y)

		def SAB_Click_Save(self, slot):
			if slot >= 16: return
			if IS_MOBILE:
				self.__MobileDismissKeyboard()
			try:
				id = self.idEditLine.GetText()
				pwd = self.pwdEditLine.GetText()
				if len(id)==0:
					self.PopupNotifyMessage(localeInfo.LOGIN_INPUT_ID, self.SetIDEditLineFocus)
					return
				if len(pwd)==0:
					self.PopupNotifyMessage(localeInfo.LOGIN_INPUT_PASSWORD, self.SetPasswordEditLineFocus)
					return
			except:
				return
			self.SAB_SetAccountData(slot, (id,pwd))
			if IS_MOBILE:
				self.sab_priority_slot = slot
				self.__SaveSABPriority()
			self.SAB_SaveAccountData()
			self.SAB_BtnRearrange()

		def SAB_Click_Access(self, slot):
			if slot >= 16: return
			if IS_MOBILE:
				self.__MobileDismissKeyboard()
				self.SAB_Click_Priority(slot)
				return
			_tSlot = self.SAB_GetAccountData(slot)
			if _tSlot:
				(id, pwd) = _tSlot
				self.idEditLine.SetText(id)
				self.pwdEditLine.SetText(pwd)
				self.__OnClickSelectServerButton()
				self.__OnClickLoginButton()

		def SAB_Click_Remove(self, slot):
			if slot >= 16: return
			if IS_MOBILE:
				self.__MobileDismissKeyboard()
			self.targetRemoveSlot = slot
			import uiCommon
			self.questionDialog = uiCommon.QuestionDialog()
			self.questionDialog.SetText("Â· √‰  „ √ﬂœ „‰ Õ–› »Ì«‰«  Â–« «·Õ”«»ø")
			self.questionDialog.SetAcceptEvent(ui.__mem_func__(self.SAB_Accept_Remove))
			self.questionDialog.SetCancelEvent(ui.__mem_func__(self.SAB_Cancel_Remove))
			self.questionDialog.Open()

		def SAB_Accept_Remove(self):
			slot = getattr(self, 'targetRemoveSlot', -1)
			if slot >= 0 and slot < 16:
				self.SAB_DelAccountData(slot)
				self.SAB_SaveAccountData()
				self.SAB_BtnRearrange()
				if IS_MOBILE:
					self.__ApplyMobileAutoFillAccount()
			if self.questionDialog:
				self.questionDialog.Close()
				self.questionDialog = None

		def SAB_Cancel_Remove(self):
			if self.questionDialog:
				self.questionDialog.Close()
				self.questionDialog = None

		def __CreateSaveAccountBoard(self):
			self.__LoadSABSlotLimit()
			self.SAB_LoadAccountData()
			
			GetObject = self.GetChild
			SetObject = self.InsertChild
			BOARD_WIDTH = 316 if IS_MOBILE else 340
			
			try:
				_tmpName = "SaveAccountBoard"
				if IS_MOBILE:
					_tmpObj = MobileCardPanel(self, 0, 0, BOARD_WIDTH, 276, 38, "«·Õ”«»«  «·„Õ›ÊŸ… (* = «·√Ê·ÊÌ…)")
					_tmpObj.Hide()
				else:
					_tmpObj = ui.ThinBoard()
					_tmpObj.SetParent(self)
					_tmpObj.Show()
				SetObject(_tmpName, _tmpObj)
				self.saveAccountBoard = _tmpObj
			except:
				pass

			if IS_MOBILE:
				self.mobileCloseSabBtn = MobileFlatButton(
					self.saveAccountBoard, BOARD_WIDTH - 34, 6, 26, 26,
					"X",
					ui.__mem_func__(self.__ToggleMobileSavedAccounts),
					"DANGER"
				)
			else:
				try:
					_tmpName = "SaveAccountTitle"
					SetObject(_tmpName, ui.TextLine())
					_tmpObj = GetObject(_tmpName)
					_tmpObj.SetParent(self.saveAccountBoard)
					_tmpObj.SetHorizontalAlignCenter()
					_tmpObj.SetPackedFontColor(0xfff8d090)
					_tmpObj.SetOutline()
					_tmpObj.SetText("«·Õ”«»«  «·„Õ›ÊŸ…")
					_tmpObj.SetPosition(BOARD_WIDTH / 2, 10)
					_tmpObj.Show()
				except:
					pass

			SPACE_X = 148 if IS_MOBILE else 160
			SPACE_Y = 42 if IS_MOBILE else 30
			COLUMNS = 2
			MAX_SLOTS = 16
			
			btnNameSave = constInfo.SAB.btnName["Save"]
			btnNameAccess = constInfo.SAB.btnName["Access"]
			btnNameRemove = constInfo.SAB.btnName["Remove"]
			
			for idx in xrange(MAX_SLOTS):
				col = idx % COLUMNS
				row = idx / COLUMNS
				base_x = (12 if IS_MOBILE else 10) + (col * SPACE_X)
				base_y = (48 if IS_MOBILE else 35) + (row * SPACE_Y)

				if IS_MOBILE:
					try:
						_tmpName = btnNameSave % (idx)
						btnSave = MobileFlatButton(self.saveAccountBoard, base_x, base_y, 140, 34, "Õ›Ÿ «·Õ”«» +", lambda s=idx: self.SAB_Click_Save(s), "SECONDARY")
						btnSave.Hide()
						SetObject(_tmpName, btnSave)
					except:
						pass

					try:
						_tmpName = "SabPrioBtn_%d" % (idx)
						btnPrio = MobileFlatButton(self.saveAccountBoard, base_x, base_y, 26, 34, "-", lambda s=idx: self.SAB_Click_Priority(s), "DARK_ARROW")
						btnPrio.Hide()
						SetObject(_tmpName, btnPrio)
					except:
						pass

					try:
						_tmpName = btnNameAccess % (idx)
						btnAcc = MobileFlatButton(self.saveAccountBoard, base_x + 29, base_y, 80, 34, "", lambda s=idx: self.SAB_Click_Access(s), "PRIMARY")
						btnAcc.Hide()
						SetObject(_tmpName, btnAcc)
					except:
						pass

					try:
						_tmpName = btnNameRemove % (idx)
						btnRem = MobileFlatButton(self.saveAccountBoard, base_x + 112, base_y, 28, 34, "X", lambda s=idx: self.SAB_Click_Remove(s), "DANGER")
						btnRem.Hide()
						SetObject(_tmpName, btnRem)
					except:
						pass
					continue

				try:
					_tmpName = btnNameSave % (idx)
					SetObject(_tmpName, ui.Button())
					_tmpObj = GetObject(_tmpName)
					_tmpObj.SetParent(self.saveAccountBoard)
					_tmpObj.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
					_tmpObj.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
					_tmpObj.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
					_tmpObj.SetText("Õ›Ÿ «·Õ”«»")
					_tmpObj.SAFE_SetEvent(self.SAB_Click_Save, idx)
					_tmpObj.SetPosition(base_x, base_y)
					_tmpObj.Hide()
				except:
					pass
				
				try:
					_tmpName = btnNameAccess % (idx)
					SetObject(_tmpName, ui.Button())
					_tmpObj = GetObject(_tmpName)
					_tmpObj.SetParent(self.saveAccountBoard)
					_tmpObj.SetUpVisual("d:/ymir work/ui/public/large_button_01.sub")
					_tmpObj.SetOverVisual("d:/ymir work/ui/public/large_button_02.sub")
					_tmpObj.SetDownVisual("d:/ymir work/ui/public/large_button_03.sub")
					_tmpObj.SetText("")
					_tmpObj.SAFE_SetEvent(self.SAB_Click_Access, idx)
					_tmpObj.SetPosition(base_x, base_y)
					_tmpObj.Hide()
				except:
					pass
				
				try:
					_tmpName = btnNameRemove % (idx)
					SetObject(_tmpName, ui.Button())
					_tmpObj = GetObject(_tmpName)
					_tmpObj.SetParent(self.saveAccountBoard)
					_tmpObj.SetUpVisual("d:/ymir work/ui/public/canclebutton01.sub")
					_tmpObj.SetOverVisual("d:/ymir work/ui/public/canclebutton02.sub")
					_tmpObj.SetDownVisual("d:/ymir work/ui/public/canclebutton03.sub")
					_tmpObj.SAFE_SetEvent(self.SAB_Click_Remove, idx)
					_tmpObj.SetPosition(base_x + 90, base_y + 2)
					_tmpObj.Hide()
				except:
					pass

			if IS_MOBILE:
				try:
					self.addSlotBtn = MobileFlatButton(self.saveAccountBoard, 0, 0, 120, 34, "≈÷«›… +", self.SAB_Click_AddSlot, "SECONDARY")
					self.addSlotBtn.Hide()
					SetObject("SabAddSlotBtn", self.addSlotBtn)
				except:
					pass
				try:
					self.removeSlotBtn = MobileFlatButton(self.saveAccountBoard, 0, 0, 120, 34, "≈“«·… -", self.SAB_Click_RemoveSlot, "DANGER")
					self.removeSlotBtn.Hide()
					SetObject("SabRemoveSlotBtn", self.removeSlotBtn)
				except:
					pass
			else:
				try:
					_tmpName = "SabAddSlotBtn"
					SetObject(_tmpName, ui.Button())
					self.addSlotBtn = GetObject(_tmpName)
					self.addSlotBtn.SetParent(self.saveAccountBoard)
					self.addSlotBtn.SetUpVisual("d:/ymir work/ui/public/middle_button_01.sub")
					self.addSlotBtn.SetOverVisual("d:/ymir work/ui/public/middle_button_02.sub")
					self.addSlotBtn.SetDownVisual("d:/ymir work/ui/public/middle_button_03.sub")
					self.addSlotBtn.SetText("≈÷«›… +")
					self.addSlotBtn.SAFE_SetEvent(self.SAB_Click_AddSlot)
					self.addSlotBtn.Hide()
				except:
					pass

				try:
					_tmpName = "SabRemoveSlotBtn"
					SetObject(_tmpName, ui.Button())
					self.removeSlotBtn = GetObject(_tmpName)
					self.removeSlotBtn.SetParent(self.saveAccountBoard)
					self.removeSlotBtn.SetUpVisual("d:/ymir work/ui/public/middle_button_01.sub")
					self.removeSlotBtn.SetOverVisual("d:/ymir work/ui/public/middle_button_02.sub")
					self.removeSlotBtn.SetDownVisual("d:/ymir work/ui/public/middle_button_03.sub")
					self.removeSlotBtn.SetText("≈“«·… -")
					self.removeSlotBtn.SAFE_SetEvent(self.SAB_Click_RemoveSlot)
					self.removeSlotBtn.Hide()
				except:
					pass

			self.SAB_BtnRearrange()

	def __SetupMobileLoginLayout(self):
		if not IS_MOBILE or not self.loginBoard:
			return

		scrW, scrH, sabX, sabW, cardX, cardY, cardW, cardH, chanX, chanW = self.__GetMobileThreePanelCoords()

		if not getattr(self, "mobileLoginCardBg", None):
			if not self.stream.GetConnectAddr():
				self.__InitMobileDefaultChannel()
			self.origLoginBoard = self.loginBoard
			for k, v in self.ElementDictionary.items():
				if k in ("SaveAccountBoard", "SaveAccountTitle", "ID_EditLine", "Password_EditLine", "ConnectName"):
					continue
				if k.startswith("Sab") or k.startswith("SAB_"):
					continue
				try:
					if v:
						v.Hide()
				except:
					pass
			try:
				self.origLoginBoard.Hide()
				if self.connectBoard:
					self.connectBoard.Hide()
				if self.serverBoard:
					self.serverBoard.Hide()
			except:
				pass



			# 2. Main HARBI2 Center Login Card
			self.mobileLoginCardBg = MobileCardPanel(
				self, cardX, cardY, cardW, cardH, 38, " ”ÃÌ· «·œŒÊ·"
			)
			self.loginBoard = self.mobileLoginCardBg

			# Row 1: Channel Status Bar (Green "„ ’·" | Active Server & Channel Name)
			innerW = cardW - 32
			self.mobileChannelRow = MobileChannelRow(self.mobileLoginCardBg, 16, 50, innerW, 34)
			self.serverInfo.Hide()
			self.mobileChannelRow.SetServerText(self.serverInfo.GetText())

			# Row 2: Username Input Box
			self.mobileIdBox = MobileTouchInputBox(
				self.mobileLoginCardBg, 16, 94, innerW, 38,
				"«”„ «·„” Œœ„",
				ui.__mem_func__(self.__MobileFocusID),
				self.idEditLine,
				False
			)
			self.idEditLine.SetParent(self.mobileIdBox)
			self.idEditLine.AddFlag("ltr")
			self.idEditLine.SetPosition(0, 0)
			self.idEditLine.SetSize(innerW, 38)
			self.idEditLine.SetPackedFontColor(0x00000000)
			self.idEditLine.OnRender = lambda : None
			self.idEditLine.OnMouseLeftButtonDown = ui.__mem_func__(self.__MobileFocusID)
			self.idEditLine.Show()

			# Row 3: Password Input Box
			self.mobilePwdBox = MobileTouchInputBox(
				self.mobileLoginCardBg, 16, 140, innerW, 38,
				"ﬂ·„… «·„—Ê—",
				ui.__mem_func__(self.__MobileFocusPWD),
				self.pwdEditLine,
				True
			)
			self.pwdEditLine.SetParent(self.mobilePwdBox)
			self.pwdEditLine.AddFlag("ltr")
			self.pwdEditLine.SetPosition(0, 0)
			self.pwdEditLine.SetSize(innerW, 38)
			self.pwdEditLine.SetPackedFontColor(0x00000000)
			self.pwdEditLine.OnRender = lambda : None
			self.pwdEditLine.OnMouseLeftButtonDown = ui.__mem_func__(self.__MobileFocusPWD)
			self.pwdEditLine.Show()

			# Row 4: Remember Account Checkbox (Left) + Saved Accounts Button (Beside it on Right)
			self.mobileRememberCheck = MobileRememberCheckBox(
				self.mobileLoginCardBg, 16, 186, 156, 30,
				"Õ›Ÿ «·Õ”«»  ·ﬁ«∆Ì«", True,
				ui.__mem_func__(self.__OnToggleRememberAccount)
			)

			self.mobileSavedAccBtn = MobileFlatButton(
				self.mobileLoginCardBg, 180, 186, innerW - 164, 30,
				"«·Õ”«»«  «·„Õ›ÊŸ…   0 >",
				ui.__mem_func__(self.__ToggleMobileSavedAccounts),
				"DARK_ARROW"
			)

			# Row 5 & Row 6: Connect + Create Account (Row 5) and Dedicated Forgot Account Button (Row 6)
			if MOBILE_REGISTER:
				loginBtnW = (innerW - 10) - 126
				self.mobileLoginBtn = MobileFlatButton(
					self.mobileLoginCardBg, 16, 222, loginBtnW, 38,
					" ”ÃÌ· «·œŒÊ·",
					ui.__mem_func__(self.__OnClickLoginButton),
					"PRIMARY"
				)
				self.mobileOpenRegBtn = MobileFlatButton(
					self.mobileLoginCardBg, 16 + loginBtnW + 10, 222, 126, 38,
					"Õ”«» ÃœÌœ +",
					ui.__mem_func__(self.__OpenMobileCreateAccountModal),
					"CHANNEL_BTN"
				)
				self.mobileForgotBtn = MobileFlatButton(
					self.mobileLoginCardBg, 16, 266, innerW, 30,
					"‰”Ì  ﬂ·„… «·„—Ê— √Ê «”„ «·„” Œœ„ø",
					ui.__mem_func__(self.__OpenMobileForgotAccountModal),
					"DARK_ARROW"
				)
			else:
				self.mobileLoginBtn = MobileFlatButton(
					self.mobileLoginCardBg, 16, 224, innerW, 40,
					" ”ÃÌ· «·œŒÊ·",
					ui.__mem_func__(self.__OnClickLoginButton),
					"PRIMARY"
				)

			# 3. Right-Side Channel Panel (Permanently beside Login Card)
			self.mobileChannelPopup = MobileCardPanel(
				self, chanX, cardY, chanW, cardH, 38, "«·ﬁ‰Ê« "
			)
			self.mobileChannelPopup.Show()
			self.__RefreshMobileChannelPopupButtons()

			# 4. Left-Side Saved Accounts Panel (Positioned beside Login Card, toggled via button)
			if constInfo.ENABLE_SAVE_ACCOUNT and getattr(self, "saveAccountBoard", None):
				self.saveAccountBoard.SetParent(self)
				self.saveAccountBoard.SetPosition(sabX, cardY)
				self.SAB_BtnRearrange()
				self.saveAccountBoard.Hide()
			self.__UpdateSavedAccountsButtonCount()

			# 5. Top-Left Discord Button & Top-Right Circular Icon Buttons
			self.mobileDiscordBtn = MobileSocialButton(
				self, 28, 18, "Discord",
				ui.__mem_func__(self.__OnClickMobileDiscord)
			)
			self.mobilePrivacyBtn = MobileTopIconBtn(
				self, scrW - 210, 16, "PRIVACY", "«·Œ’Ê’Ì…",
				ui.__mem_func__(self.__ToggleMobilePrivacyPolicy)
			)
			self.mobileNotesBtn = MobileTopIconBtn(
				self, scrW - 142, 16, "NOTES", "«· ÕœÌÀ« ",
				ui.__mem_func__(self.__ToggleMobilePatchNotes)
			)
			self.mobileExitBtn = MobileTopIconBtn(
				self, scrW - 74, 16, "EXIT",
				localeInfo.UI_CLOSE if hasattr(localeInfo, "UI_CLOSE") else "Œ—ÊÃ",
				ui.__mem_func__(self.__OnClickExitButton)
			)

			# 6. Bottom-Left Date / Enjoy Pill
			self.mobileBottomPill = MobileBottomDatePill(
				self, 28, scrH - 48, PATCH_NOTES_DATE, " ÕœÌÀ",
				ui.__mem_func__(self.__ToggleMobilePatchNotes)
			)

			# 7. Two-Column Split Update Notes Modal + Info Connecting Modal
			self.mobilePatchNotesModal = MobileSplitPatchNotesModal(self)
			self.mobileConnectingModal = MobileConnectingModal(self)

			# 7B. In-Game Privacy Policy Popup Modal
			ppW = 540
			ppH = 340
			self.mobilePrivacyModal = MobileCardPanel(
				self, (scrW - ppW) / 2, (scrH - ppH) / 2, ppW, ppH, 38, "”Ì«”… «·Œ’Ê’Ì… - Privacy Policy"
			)
			self.mobileClosePrivacyBtn = MobileFlatButton(
				self.mobilePrivacyModal, ppW - 34, 6, 26, 26,
				"X",
				ui.__mem_func__(self.__ToggleMobilePrivacyPolicy),
				"DANGER"
			)
			self.mobilePrivacyLines = []
			for idx, lineTxt in enumerate(PRIVACY_POLICY_LINES):
				tl = ui.TextLine()
				tl.SetParent(self.mobilePrivacyModal)
				tl.SetPosition(ppW / 2, 56 + idx * 23)
				tl.SetHorizontalAlignCenter()
				tl.SetVerticalAlignCenter()
				tl.SetOutline()
				_PaintText(tl, 0xFFFFD888 if idx == 0 else 0xFFEAEAEA)
				tl.SetText(lineTxt)
				tl.AddFlag("not_pick")
				tl.Show()
				self.mobilePrivacyLines.append(tl)
			self.mobileOpenPrivacyWebBtn = MobileFlatButton(
				self.mobilePrivacyModal, 24, ppH - 46, 230, 34,
				"› Õ —«»ÿ «·”Ì«”… ›Ì «·„ ’›Õ",
				ui.__mem_func__(self.__OnClickOpenPrivacyWeb),
				"SECONDARY"
			)
			self.mobileAcceptPrivacyBtn = MobileFlatButton(
				self.mobilePrivacyModal, ppW - 210, ppH - 46, 186, 34,
				"„Ê«›ﬁ / ≈€·«ﬁ",
				ui.__mem_func__(self.__ToggleMobilePrivacyPolicy),
				"PRIMARY"
			)
			self.mobilePrivacyModal.Hide()

			# 7C. In-Game 3-Tab Registration & Account Recovery Modal (#ifdef MOBILE_REGISTER)
			if MOBILE_REGISTER:
				rmW = 440
				rmH = 354
				self.mobileRegisterModal = MobileCardPanel(
					self, (scrW - rmW) / 2, (scrH - rmH) / 2, rmW, rmH, 38, "≈‰‘«¡ Õ”«» ÃœÌœ"
				)
				self.mobileCloseRegBtn = MobileFlatButton(
					self.mobileRegisterModal, rmW - 34, 6, 26, 26,
					"X",
					lambda : self.__ToggleMobileRegisterModal(0),
					"DANGER"
				)
				rmInnerW = rmW - 32

				# Top 2 Recovery Tabs (Only shown when opened via "‰”Ì  ﬂ·„… «·„—Ê— √Ê «”„ «·„” Œœ„ø"):
				tabW = (rmInnerW - 8) / 2
				self.mobileRegTabBtns = [
					MobileFlatButton(self.mobileRegisterModal, 16, 46, tabW, 30, "‰”Ì  ﬂ·„… «·„—Ê—", lambda : self.__SetMobileRegModalMode(1), "PRIMARY"),
					MobileFlatButton(self.mobileRegisterModal, 16 + tabW + 8, 46, tabW, 30, "‰”Ì  «”„ «·„” Œœ„", lambda : self.__SetMobileRegModalMode(2), "SECONDARY"),
				]

				# 1) Username
				self.mobileRegIdEdit = ui.EditLine()
				self.mobileRegIdBox = MobileTouchInputBox(
					self.mobileRegisterModal, 16, 86, rmInnerW, 34,
					"«”„ «·„” Œœ„ (5-16 Õ—› √Ê —ﬁ„ ≈‰Ã·Ì“Ì)",
					lambda : self.__MobileFocusRegField("mobileRegIdEdit", "mobileRegIdBox"),
					self.mobileRegIdEdit,
					False
				)
				self.mobileRegIdEdit.SetParent(self.mobileRegIdBox)
				self.mobileRegIdEdit.AddFlag("ltr")
				self.mobileRegIdEdit.SetPosition(0, 0)
				self.mobileRegIdEdit.SetSize(rmInnerW, 34)
				self.mobileRegIdEdit.SetMax(16)
				self.mobileRegIdEdit.SetPackedFontColor(0x00000000)
				self.mobileRegIdEdit.OnRender = lambda : None
				self.mobileRegIdEdit.OnMouseLeftButtonDown = lambda : self.__MobileFocusRegField("mobileRegIdEdit", "mobileRegIdBox")
				self.mobileRegIdEdit.SetReturnEvent(lambda : self.__MobileFocusRegField("mobileRegPwdEdit", "mobileRegPwdBox"))
				self.mobileRegIdEdit.Show()

				# 1B) Email (Used in Forgot Password & Forgot Username tabs)
				self.mobileRegEmailEdit = ui.EditLine()
				self.mobileRegEmailBox = MobileTouchInputBox(
					self.mobileRegisterModal, 16, 128, rmInnerW, 34,
					"«·»—Ìœ «·≈·ﬂ —Ê‰Ì «·„— »ÿ »«·Õ”«»",
					lambda : self.__MobileFocusRegField("mobileRegEmailEdit", "mobileRegEmailBox"),
					self.mobileRegEmailEdit,
					False
				)
				self.mobileRegEmailEdit.SetParent(self.mobileRegEmailBox)
				self.mobileRegEmailEdit.AddFlag("ltr")
				self.mobileRegEmailEdit.SetPosition(0, 0)
				self.mobileRegEmailEdit.SetSize(rmInnerW, 34)
				self.mobileRegEmailEdit.SetMax(64)
				self.mobileRegEmailEdit.SetPackedFontColor(0x00000000)
				self.mobileRegEmailEdit.OnRender = lambda : None
				self.mobileRegEmailEdit.OnMouseLeftButtonDown = lambda : self.__MobileFocusRegField("mobileRegEmailEdit", "mobileRegEmailBox")
				self.mobileRegEmailEdit.SetReturnEvent(lambda : self.__MobileFocusRegField("mobileRegPwdEdit", "mobileRegPwdBox"))
				self.mobileRegEmailEdit.Show()
				self.mobileRegEmailBox.Hide()

				# 2) Password
				self.mobileRegPwdEdit = ui.EditLine()
				self.mobileRegPwdBox = MobileTouchInputBox(
					self.mobileRegisterModal, 16, 128, rmInnerW, 34,
					"ﬂ·„… «·„—Ê— (5-16 Õ—› √Ê —ﬁ„)",
					lambda : self.__MobileFocusRegField("mobileRegPwdEdit", "mobileRegPwdBox"),
					self.mobileRegPwdEdit,
					False
				)
				self.mobileRegPwdEdit.SetParent(self.mobileRegPwdBox)
				self.mobileRegPwdEdit.AddFlag("ltr")
				self.mobileRegPwdEdit.SetPosition(0, 0)
				self.mobileRegPwdEdit.SetSize(rmInnerW, 34)
				self.mobileRegPwdEdit.SetMax(16)
				self.mobileRegPwdEdit.SetPackedFontColor(0x00000000)
				self.mobileRegPwdEdit.OnRender = lambda : None
				self.mobileRegPwdEdit.OnMouseLeftButtonDown = lambda : self.__MobileFocusRegField("mobileRegPwdEdit", "mobileRegPwdBox")
				self.mobileRegPwdEdit.SetReturnEvent(lambda : self.__MobileFocusRegField("mobileRegPinEdit", "mobileRegPinBox"))
				self.mobileRegPwdEdit.Show()

				# 3) 7-Digit Character Deletion / Security PIN
				self.mobileRegPinEdit = ui.EditLine()
				self.mobileRegPinBox = MobileTouchInputBox(
					self.mobileRegisterModal, 16, 170, rmInnerW, 34,
					"ﬂÊœ Õ–› «·‘Œ’Ì… (7 √—ﬁ«„)",
					lambda : self.__MobileFocusRegField("mobileRegPinEdit", "mobileRegPinBox"),
					self.mobileRegPinEdit,
					False
				)
				self.mobileRegPinEdit.SetParent(self.mobileRegPinBox)
				self.mobileRegPinEdit.AddFlag("ltr")
				self.mobileRegPinEdit.SetPosition(0, 0)
				self.mobileRegPinEdit.SetSize(rmInnerW, 34)
				self.mobileRegPinEdit.SetMax(7)
				self.mobileRegPinEdit.SetNumberMode()
				self.mobileRegPinEdit.SetText("1234567")
				self.mobileRegPinEdit.SetPackedFontColor(0x00000000)
				self.mobileRegPinEdit.OnRender = lambda : None
				self.mobileRegPinEdit.OnMouseLeftButtonDown = lambda : self.__MobileFocusRegField("mobileRegPinEdit", "mobileRegPinBox")
				self.mobileRegPinEdit.SetReturnEvent(lambda : self.__MobileFocusRegField("mobileRegCapEdit", "mobileRegCapBox"))
				self.mobileRegPinEdit.Show()
				self.mobileRegPinBox.SetFocusedState(False)

				# 4) In-Game Visual CAPTCHA Display + Refresh Button + 5-Digit Input
				self.mobileRegCapBadge = MobileCardPanel(self.mobileRegisterModal, 16, 212, 136, 34, 0, "")
				self.mobileRegCapText = ui.TextLine()
				self.mobileRegCapText.SetParent(self.mobileRegCapBadge)
				self.mobileRegCapText.SetPosition(68, 16)
				self.mobileRegCapText.SetHorizontalAlignCenter()
				self.mobileRegCapText.SetVerticalAlignCenter()
				self.mobileRegCapText.SetOutline()
				_PaintText(self.mobileRegCapText, 0xFFFFB400)
				self.mobileRegCapText.AddFlag("not_pick")
				self.mobileRegCapText.Show()

				self.mobileRegCapRefreshBtn = MobileFlatButton(
					self.mobileRegisterModal, 158, 212, 62, 34,
					" ÕœÌÀ",
					ui.__mem_func__(self.__RefreshMobileRegCaptcha),
					"SECONDARY"
				)

				capInputW = rmInnerW - 212
				self.mobileRegCapEdit = ui.EditLine()
				self.mobileRegCapBox = MobileTouchInputBox(
					self.mobileRegisterModal, 228, 212, capInputW, 34,
					"—„“ «· Õﬁﬁ (5 √—ﬁ«„)",
					lambda : self.__MobileFocusRegField("mobileRegCapEdit", "mobileRegCapBox"),
					self.mobileRegCapEdit,
					False
				)
				self.mobileRegCapEdit.SetParent(self.mobileRegCapBox)
				self.mobileRegCapEdit.AddFlag("ltr")
				self.mobileRegCapEdit.SetPosition(0, 0)
				self.mobileRegCapEdit.SetSize(capInputW, 34)
				self.mobileRegCapEdit.SetMax(5)
				self.mobileRegCapEdit.SetNumberMode()
				self.mobileRegCapEdit.SetPackedFontColor(0x00000000)
				self.mobileRegCapEdit.OnRender = lambda : None
				self.mobileRegCapEdit.OnMouseLeftButtonDown = lambda : self.__MobileFocusRegField("mobileRegCapEdit", "mobileRegCapBox")
				self.mobileRegCapEdit.SetReturnEvent(ui.__mem_func__(self.__OnClickSubmitMobileRegister))
				self.mobileRegCapEdit.Show()

				# 5) 1-Tap Quick Random Generator & Submit Buttons
				self.mobileQuickGenRegBtn = MobileFlatButton(
					self.mobileRegisterModal, 16, 256, rmInnerW, 34,
					"≈‰‘«¡ Õ”«» ⁄‘Ê«∆Ì ”—Ì⁄ Ê«·œŒÊ· »÷€ÿ… Ê«Õœ…",
					ui.__mem_func__(self.__OnClickMobileQuickFillRegister),
					"SECONDARY"
				)
				self.mobileSubmitRegBtn = MobileFlatButton(
					self.mobileRegisterModal, 16, 298, rmInnerW, 40,
					" √ﬂÌœ Ê≈‰‘«¡ «·Õ”«» Ê«·œŒÊ·",
					ui.__mem_func__(self.__OnClickSubmitMobileRegister),
					"PRIMARY"
				)
				self.__RefreshMobileRegCaptcha()
				self.mobileRegisterModal.Hide()

			# Auto-fill priority saved account credentials on startup (or schedule 1st-download auto-account creation)
			self.__ApplyMobileAutoFillAccount()
			if MOBILE_REGISTER and not self.__HasAnySavedMobileAccount() and not os.path.exists("UserData/mobile_first_autoreg.flag"):
				self.mobileFirstLaunchAutoRegPending = True
				self.mobileAutoRegRetryCount = 0
			self.__HideMobileBackgroundImages()

			# 8. Top Live Input Preview Bar
			self.mobileTopInputBar = MobileCardPanel(self, (scrW - 440) / 2, 6, 440, 34, 0, "")
			self.mobileTopInputBar.AddFlag("not_pick")
			self.mobileTopInputText = ui.TextLine()
			self.mobileTopInputText.SetParent(self.mobileTopInputBar)
			self.mobileTopInputText.SetPosition(220, 16)
			self.mobileTopInputText.SetHorizontalAlignCenter()
			self.mobileTopInputText.SetVerticalAlignCenter()
			self.mobileTopInputText.SetOutline()
			_PaintText(self.mobileTopInputText, 0xFFD4AC63)
			self.mobileTopInputText.AddFlag("not_pick")
			self.mobileTopInputText.Show()
			self.mobileTopInputBar.Hide()
		else:
			self.mobileLoginCardBg.SetPosition(cardX, cardY)
			if getattr(self, "mobileChannelPopup", None):
				self.__RefreshMobileChannelPopupButtons()
			if getattr(self, "mobileHeaderBanner", None):
				self.mobileHeaderBanner.SetPosition((scrW - 440) / 2, max(12, cardY - 68))
			if getattr(self, "mobilePrivacyBtn", None):
				self.mobilePrivacyBtn.SetPosition(scrW - 210, 16)
			if getattr(self, "mobileNotesBtn", None):
				self.mobileNotesBtn.SetPosition(scrW - 142, 16)
			if getattr(self, "mobileExitBtn", None):
				self.mobileExitBtn.SetPosition(scrW - 74, 16)
			if getattr(self, "mobileDiscordBtn", None):
				self.mobileDiscordBtn.SetPosition(28, 18)
			if getattr(self, "mobileBottomPill", None):
				self.mobileBottomPill.SetPosition(28, scrH - 48)
			if getattr(self, "mobilePatchNotesModal", None):
				self.mobilePatchNotesModal.SetPosition((scrW - self.mobilePatchNotesModal.GetWidth()) / 2, (scrH - self.mobilePatchNotesModal.GetHeight()) / 2)
			if getattr(self, "mobilePrivacyModal", None):
				self.mobilePrivacyModal.SetPosition((scrW - 540) / 2, (scrH - 340) / 2)
			if getattr(self, "mobileTopInputBar", None):
				self.mobileTopInputBar.SetPosition((scrW - 440) / 2, 6)

		if self.serverBoard and not getattr(self, "mobileServerOkBtn", None):
			self.serverSelectButton.Hide()
			self.serverExitButton.Hide()
			sbW = self.serverBoard.GetWidth()
			sbH = self.serverBoard.GetHeight()
			self.mobileServerCloseBtn = MobileFlatButton(
				self.serverBoard, 20, sbH - 48, (sbW / 2) - 28, 38,
				localeInfo.UI_CLOSE if hasattr(localeInfo, "UI_CLOSE") else "≈€·«ﬁ",
				ui.__mem_func__(self.__OnClickExitServerButton),
				"DANGER"
			)
			self.mobileServerOkBtn = MobileFlatButton(
				self.serverBoard, (sbW / 2) + 8, sbH - 48, (sbW / 2) - 28, 38,
				localeInfo.UI_OK if hasattr(localeInfo, "UI_OK") else "„Ê«›ﬁ",
				ui.__mem_func__(self.__OnClickSelectServerButton),
				"PRIMARY"
			)

	def __LoadScript(self, fileName):
		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, fileName)
		except:
			import exception
			exception.Abort("LoginWindow.__LoadScript.LoadObject")
		try:
			GetObject=self.GetChild
			self.serverBoard			= GetObject("ServerBoard")
			self.serverList				= GetObject("ServerList")
			self.channelList			= GetObject("ChannelList")
			self.serverSelectButton		= GetObject("ServerSelectButton")
			self.serverExitButton		= GetObject("ServerExitButton")
			self.connectBoard			= GetObject("ConnectBoard")
			self.loginBoard				= GetObject("LoginBoard")
			self.idEditLine				= GetObject("ID_EditLine")
			self.pwdEditLine			= GetObject("Password_EditLine")
			self.serverInfo				= GetObject("ConnectName")
			self.selectConnectButton	= GetObject("SelectConnectButton")
			self.loginButton			= GetObject("LoginButton")
			self.loginExitButton		= GetObject("LoginExitButton")

			if constInfo.ENABLE_SAVE_ACCOUNT:
				self.__CreateSaveAccountBoard()

			self.virtualKeyboard		= self.GetChild2("VirtualKeyboard")

			if self.virtualKeyboard:
				if IS_MOBILE:
					self.virtualKeyboard.Hide()
				else:
					self.VIRTUAL_KEY_ALPHABET_UPPERS = Suffle(localeInfo.VIRTUAL_KEY_ALPHABET_UPPERS)
					self.VIRTUAL_KEY_ALPHABET_LOWERS = "".join([localeInfo.VIRTUAL_KEY_ALPHABET_LOWERS[localeInfo.VIRTUAL_KEY_ALPHABET_UPPERS.index(e)] for e in self.VIRTUAL_KEY_ALPHABET_UPPERS])
					if localeInfo.IsBRAZIL():
						self.VIRTUAL_KEY_SYMBOLS_BR = Suffle(localeInfo.VIRTUAL_KEY_SYMBOLS_BR)
					else:
						self.VIRTUAL_KEY_SYMBOLS = Suffle(localeInfo.VIRTUAL_KEY_SYMBOLS)
					self.VIRTUAL_KEY_NUMBERS = Suffle(localeInfo.VIRTUAL_KEY_NUMBERS)
					self.__VirtualKeyboard_SetAlphabetMode()

					self.GetChild("key_space").SetEvent(lambda : self.__VirtualKeyboard_PressKey(' '))
					self.GetChild("key_backspace").SetEvent(lambda : self.__VirtualKeyboard_PressBackspace())
					self.GetChild("key_enter").SetEvent(lambda : self.__VirtualKeyboard_PressReturn())
					self.GetChild("key_shift").SetToggleDownEvent(lambda : self.__VirtualKeyboard_SetUpperMode())
					self.GetChild("key_shift").SetToggleUpEvent(lambda : self.__VirtualKeyboard_SetLowerMode())
					self.GetChild("key_at").SetToggleDownEvent(lambda : self.__VirtualKeyboard_SetSymbolMode())
					self.GetChild("key_at").SetToggleUpEvent(lambda : self.__VirtualKeyboard_SetAlphabetMode())

		except:
			import exception
			exception.Abort("LoginWindow.__LoadScript.BindObject")

		if self.IS_TEST:
			self.selectConnectButton.Hide()
		else:
			self.selectConnectButton.SetEvent(ui.__mem_func__(self.__OnClickSelectConnectButton))

		self.serverBoard.OnKeyUp = ui.__mem_func__(self.__ServerBoard_OnKeyUp)
		self.xServerBoard, self.yServerBoard = self.serverBoard.GetLocalPosition()

		self.serverSelectButton.SetEvent(ui.__mem_func__(self.__OnClickSelectServerButton))
		self.serverExitButton.SetEvent(ui.__mem_func__(self.__OnClickExitButton))

		self.loginButton.SetEvent(ui.__mem_func__(self.__OnClickLoginButton))
		self.loginExitButton.SetEvent(ui.__mem_func__(self.__OnClickExitButton))

		self.serverList.SetEvent(ui.__mem_func__(self.__OnSelectServer))

		if IS_MOBILE:
			self.idEditLine.SetReturnEvent(ui.__mem_func__(self.__MobileFocusPWD))
			self.idEditLine.SetTabEvent(ui.__mem_func__(self.__MobileFocusPWD))
			self.pwdEditLine.SetReturnEvent(ui.__mem_func__(self.__OnClickLoginButton))
			self.pwdEditLine.SetTabEvent(ui.__mem_func__(self.__MobileFocusID))
			self.__SetupMobileLoginLayout()
		else:
			self.idEditLine.SetReturnEvent(ui.__mem_func__(self.pwdEditLine.SetFocus))
			self.idEditLine.SetTabEvent(ui.__mem_func__(self.pwdEditLine.SetFocus))
			self.pwdEditLine.SetReturnEvent(ui.__mem_func__(self.__OnClickLoginButton))
			self.pwdEditLine.SetTabEvent(ui.__mem_func__(self.idEditLine.SetFocus))

			try:
				modeText = "„‰ŸÊ— «··⁄»…" if getattr(self, 'isClassicMode', False) else "ﬂ·«”Ìﬂ"
				self.classicModeBtn = self.UIModeSettingBox(
					self,
					20,
					wndMgr.GetScreenHeight() - 40,
					modeText,
					ui.__mem_func__(self.__OnClickClassicModeToggle),
					getattr(self, 'isClassicMode', False)
				)
			except Exception:
				pass

			try:
				self.mainLogo = self.GetChild("login4")
				if self.mainLogo:
					if getattr(self, 'isClassicMode', False):
						self.mainLogo.Hide()
					else:
						self.mainLogo.Show()
			except:
				pass

			if IsFullBackImage() and not getattr(self, 'isClassicMode', False):
				self.GetChild("bg1").Show()
				self.GetChild("bg2").Hide()
			
		return 1

	def __VirtualKeyboard_SetKeys(self, keyCodes):
		uiDefFontBackup = localeInfo.UI_DEF_FONT
		localeInfo.UI_DEF_FONT = localeInfo.UI_DEF_FONT_LARGE

		keyIndex = 1
		for keyCode in keyCodes:
			key = self.GetChild2("key_%d" % keyIndex)
			if key:
				key.SetEvent(lambda x=keyCode: self.__VirtualKeyboard_PressKey(x))
				key.SetText(keyCode)
				key.ButtonText.SetFontColor(0, 0, 0)
				keyIndex += 1

		for keyIndex in xrange(keyIndex, VIRTUAL_KEYBOARD_NUM_KEYS+1):
			key = self.GetChild2("key_%d" % keyIndex)
			if key:
				key.SetEvent(lambda x=' ': self.__VirtualKeyboard_PressKey(x))
				key.SetText(' ')

		localeInfo.UI_DEF_FONT = uiDefFontBackup

	def __VirtualKeyboard_PressKey(self, code):
		ime.PasteString(code)

	def __VirtualKeyboard_PressBackspace(self):
		ime.PasteBackspace()

	def __VirtualKeyboard_PressReturn(self):
		ime.PasteReturn()

	def __VirtualKeyboard_SetUpperMode(self):
		self.virtualKeyboardIsUpper = True
		if self.virtualKeyboardMode == "ALPHABET":
			self.__VirtualKeyboard_SetKeys(self.VIRTUAL_KEY_ALPHABET_UPPERS)
		elif self.virtualKeyboardMode == "NUMBER":
			if localeInfo.IsBRAZIL():
				self.__VirtualKeyboard_SetKeys(self.VIRTUAL_KEY_SYMBOLS_BR)
			else:
				self.__VirtualKeyboard_SetKeys(self.VIRTUAL_KEY_SYMBOLS)
		else:
			self.__VirtualKeyboard_SetKeys(self.VIRTUAL_KEY_NUMBERS)

	def __VirtualKeyboard_SetLowerMode(self):
		self.virtualKeyboardIsUpper = False
		if self.virtualKeyboardMode == "ALPHABET":
			self.__VirtualKeyboard_SetKeys(self.VIRTUAL_KEY_ALPHABET_LOWERS)
		elif self.virtualKeyboardMode == "NUMBER":
			self.__VirtualKeyboard_SetKeys(self.VIRTUAL_KEY_NUMBERS)
		else:
			if localeInfo.IsBRAZIL():
				self.__VirtualKeyboard_SetKeys(self.VIRTUAL_KEY_SYMBOLS_BR)
			else:
				self.__VirtualKeyboard_SetKeys(self.VIRTUAL_KEY_SYMBOLS)

	def __VirtualKeyboard_SetAlphabetMode(self):
		self.virtualKeyboardIsUpper = False
		self.virtualKeyboardMode = "ALPHABET"
		self.__VirtualKeyboard_SetKeys(self.VIRTUAL_KEY_ALPHABET_LOWERS)

	def __VirtualKeyboard_SetNumberMode(self):
		self.virtualKeyboardIsUpper = False
		self.virtualKeyboardMode = "NUMBER"
		self.__VirtualKeyboard_SetKeys(self.VIRTUAL_KEY_NUMBERS)

	def __VirtualKeyboard_SetSymbolMode(self):
		self.virtualKeyboardIsUpper = False
		self.virtualKeyboardMode = "SYMBOL"
		if localeInfo.IsBRAZIL():
			self.__VirtualKeyboard_SetKeys(self.VIRTUAL_KEY_SYMBOLS_BR)
		else:
			self.__VirtualKeyboard_SetKeys(self.VIRTUAL_KEY_SYMBOLS)

	def Connect(self, id, pwd):
		if IS_MOBILE:
			self.__MobileDismissKeyboard()
			if getattr(self, "mobileRememberCheck", None) and self.mobileRememberCheck.GetCheck():
				self.__AutoSaveCurrentAccount(id, pwd)
		if constInfo.SEQUENCE_PACKET_ENABLE:
			net.SetPacketSequenceMode()

		if IsLoginDelay():
			loginDelay = GetLoginDelay()
			self.connectingDialog = ConnectingDialog()
			self.connectingDialog.Open(loginDelay)
			self.connectingDialog.SAFE_SetTimeOverEvent(self.OnEndCountDown)
			self.connectingDialog.SAFE_SetExitEvent(self.OnPressExitKey)
			self.isNowCountDown = True
		elif IS_MOBILE and getattr(self, "mobileConnectingModal", None):
			self.stream.popupWindow.Close()
			self.mobileConnectingModal.Open(localeInfo.LOGIN_CONNETING, self.__DisconnectAndInputPassword, localeInfo.UI_CANCEL)
		else:
			self.stream.popupWindow.Close()
			self.stream.popupWindow.Open(localeInfo.LOGIN_CONNETING, self.SetPasswordEditLineFocus, localeInfo.UI_CANCEL)

		self.stream.SetLoginInfo(id, pwd)
		self.stream.Connect()

	def __OnClickExitButton(self):
		if IS_MOBILE:
			self.__MobileDismissKeyboard()
			self.__ExitGame()
			return
		self.stream.SetPhaseWindow(0)

	def __SetServerInfo(self, name):
		net.SetServerInfo(name.strip())
		self.serverInfo.SetText(name)
		if IS_MOBILE and getattr(self, "mobileChannelRow", None):
			self.mobileChannelRow.SetServerText(name.strip())

	def __LoadLoginInfo(self, loginInfoFileName):
		def getValue(element, name, default):
			if [] != element.getElementsByTagName(name):
				return element.getElementsByTagName(name).item(0).firstChild.nodeValue
			else:
				return default

		self.id = None
		self.pwd = None
		self.loginnedServer = None
		self.loginnedChannel = None
		app.loggined = False
		self.loginInfo = True

		from xml.dom.minidom import parse
		try:
			f = _SafeOpenFile(loginInfoFileName, "r")
			dom = parse(f)
		except:
			return
		serverLst = dom.getElementsByTagName("server")
		if [] != dom.getElementsByTagName("logininfo"):
			logininfo = dom.getElementsByTagName("logininfo")[0]
		else:
			return

		try:
			server_name = logininfo.getAttribute("name")
			channel_idx = int(logininfo.getAttribute("channel_idx"))
		except:
			return

		try:
			matched = False
			for k, v in serverInfo.REGION_DICT[0].iteritems():
				if v["name"] == server_name:
					account_addr = serverInfo.REGION_AUTH_SERVER_DICT[0][k]["ip"]
					account_port = serverInfo.REGION_AUTH_SERVER_DICT[0][k]["port"]
					channel_info = v["channel"][channel_idx]
					channel_name = channel_info["name"]
					addr = channel_info["ip"]
					port = channel_info["tcp_port"]
					net.SetMarkServer(addr, port)
					self.stream.SetConnectInfo(addr, port, account_addr, account_port)
					matched = True
					break
			if False == matched:
				return
		except:
			return

		self.__SetServerInfo("%s, %s " % (server_name, channel_name))
		id = getValue(logininfo, "id", "")
		pwd = getValue(logininfo, "pwd", "")
		self.idEditLine.SetText(id)
		self.pwdEditLine.SetText(pwd)
		slot = getValue(logininfo, "slot", "0")
		locale = getValue(logininfo, "locale", "")
		locale_dir = getValue(logininfo, "locale_dir", "")
		is_auto_login = int(getValue(logininfo, "auto_login", "0"))

		self.stream.SetCharacterSlot(int(slot))
		self.stream.isAutoLogin=is_auto_login
		self.stream.isAutoSelect=is_auto_login

		if locale and locale_dir:
			app.ForceSetLocale(locale, locale_dir)

		if 0 != is_auto_login:
			self.Connect(id, pwd)

	def PopupDisplayMessage(self, msg):
		self.stream.popupWindow.Close()
		if IS_MOBILE and getattr(self, "mobileConnectingModal", None):
			self.mobileConnectingModal.Open(msg, self.__DisconnectAndInputPassword, localeInfo.UI_CANCEL)
			return
		self.stream.popupWindow.Open(msg)

	def PopupNotifyMessage(self, msg, func=0):
		if not func:
			func=self.EmptyFunc
		self.stream.popupWindow.Close()
		if IS_MOBILE and getattr(self, "mobileConnectingModal", None):
			self.mobileConnectingModal.Open(msg, func, localeInfo.UI_OK)
			return
		self.stream.popupWindow.Open(msg, func, localeInfo.UI_OK)

	def __OnCloseInputDialog(self):
		if self.inputDialog:
			self.inputDialog.Close()
		self.inputDialog = None
		return True

	def OnPressExitKey(self):
		self.stream.popupWindow.Close()
		self.stream.SetPhaseWindow(0)
		return True

	def OnExit(self):
		self.stream.popupWindow.Close()
		self.stream.popupWindow.Open(localeInfo.LOGIN_FAILURE_WRONG_MATRIX_CARD_NUMBER_TRIPLE, app.Exit, localeInfo.UI_OK)

	def OnMoveWindow(self, x, y):
		screen_w = wndMgr.GetScreenWidth()
		screen_h = wndMgr.GetScreenHeight()

		if getattr(self, "classicBg", None):
			img_w = float(self.classicBg.GetWidth())
			img_h = float(self.classicBg.GetHeight())
			if img_w > 0 and img_h > 0:
				self.classicBg.SetScale(screen_w / img_w, screen_h / img_h)
			self.classicBg.SetSize(screen_w, screen_h)

		if getattr(self, "classicModeBtn", None):
			self.classicModeBtn.SetPosition(20, screen_h - 40)

		if IS_MOBILE:
			self.__SetupMobileLoginLayout()

		if self.serverBoard:
			self.xServerBoard, self.yServerBoard = self.serverBoard.GetLocalPosition()

		if constInfo.ENABLE_SAVE_ACCOUNT and getattr(self, "saveAccountBoard", None):
			self.SAB_BtnRearrange()

	def OnUpdate(self):
		ServerStateChecker.Update()
		if INTERACTIVE_LOGIN == 1 and not getattr(self, 'isClassicMode', False):
			app.UpdateGame()

		if MOBILE_REGISTER and getattr(self, "mobileFirstLaunchAutoRegPending", False):
			splash = getattr(self, "mobileCynkSplash", None)
			if not splash or getattr(splash, "isFinished", True):
				self.mobileFirstLaunchAutoRegPending = False
				# the full rules first; the account is made when the player has accepted them
				self.__MobileRequireRules(ui.__mem_func__(self.__StartFirstLaunchAutoRegister))

		if IS_MOBILE and self.loginBoard and self.loginBoard.IsShow():
			if getattr(self, "mobileIdBox", None) and self.idEditLine:
				self.mobileIdBox.SetFocusedState(self.idEditLine.IsFocus())
			if getattr(self, "mobilePwdBox", None) and self.pwdEditLine:
				self.mobilePwdBox.SetFocusedState(self.pwdEditLine.IsFocus())
			if MOBILE_REGISTER and getattr(self, "mobileRegisterModal", None) and self.mobileRegisterModal.IsShow():
				for edAttr, bxAttr in (
					("mobileRegIdEdit", "mobileRegIdBox"),
					("mobileRegEmailEdit", "mobileRegEmailBox"),
					("mobileRegPwdEdit", "mobileRegPwdBox"),
					("mobileRegPinEdit", "mobileRegPinBox"),
					("mobileRegCapEdit", "mobileRegCapBox"),
				):
					edObj = getattr(self, edAttr, None)
					bxObj = getattr(self, bxAttr, None)
					if edObj and bxObj:
						bxObj.SetFocusedState(edObj.IsFocus())

	def EmptyFunc(self):
		pass

	def __OnClickClassicModeToggle(self):
		self.isClassicMode = not getattr(self, 'isClassicMode', False)
		new_val = "1" if self.isClassicMode else "0"

		if getattr(self, "classicModeBtn", None):
			self.classicModeBtn.SetCheck(self.isClassicMode)
			if self.isClassicMode:
				self.classicModeBtn.SetText("ﬂ·«”Ìﬂ")
			else:
				self.classicModeBtn.SetText("„‰ŸÊ— «··⁄»…")

		try:
			import _winreg
			_winreg.CreateKey(_winreg.HKEY_CURRENT_USER, "SOFTWARE\\M2World_Unique\\Settings")
			_tmpKey = _winreg.OpenKey(_winreg.HKEY_CURRENT_USER, "SOFTWARE\\M2World_Unique\\Settings", 0, _winreg.KEY_WRITE)
			_winreg.SetValueEx(_tmpKey, "ClassicLogin", 0, _winreg.REG_SZ, new_val)
			_winreg.CloseKey(_tmpKey)
		except Exception:
			pass

		self.PopupNotifyMessage("ÌÃ» ≈⁄«œ…  ‘€Ì· «··⁄»… · ÿ»Ìﬁ «· €ÌÌ—« .", self.__ExitGame)

	def __ServerBoard_OnKeyUp(self, key):
		if self.serverBoard.IsShow():
			if app.DIK_RETURN==key:
				self.__OnClickSelectServerButton()
		return True

	def __GetRegionID(self):
		return 0

	def __GetServerID(self):
		return self.serverList.GetSelectedItem()

	def __GetChannelID(self):
		return self.channelList.GetSelectedItem()

	def __ServerIDToServerIndex(self, regionID, targetServerID):
		try:
			regionDict = serverInfo.REGION_DICT[regionID]
		except KeyError:
			return -1

		retServerIndex = 0
		for eachServerID, regionDataDict in regionDict.items():
			if eachServerID == targetServerID:
				return retServerIndex
			retServerIndex += 1
		return -1

	def __ChannelIDToChannelIndex(self, channelID):
		return channelID - 1

	def __OpenServerBoard(self):
		if IS_MOBILE:
			self.__MobileDismissKeyboard()

		loadRegionID, loadServerID, loadChannelID = self.__LoadChannelInfo()
		serverIndex = self.__ServerIDToServerIndex(loadRegionID, loadServerID)
		channelIndex = self.__ChannelIDToChannelIndex(loadChannelID)

		self.serverList.SelectItem(serverIndex)

		if constInfo.ENABLE_RANDOM_CHANNEL_SEL:
			self.channelList.SelectItem(app.GetRandom(0, self.channelList.GetItemCount()))
		else:
			if channelIndex >= 0:
				self.channelList.SelectItem(channelIndex)

		self.serverBoard.SetPosition(self.xServerBoard, self.yServerBoard)
		self.serverBoard.Show()
		self.connectBoard.Hide()
		self.loginBoard.Hide()
		if IS_MOBILE:
			for w in (self.mobileHeaderBanner, self.mobilePrivacyBtn, self.mobileNotesBtn, self.mobileExitBtn,
			          self.mobileDiscordBtn, self.mobileBottomPill, self.mobilePatchNotesModal, self.mobilePrivacyModal):
				if w:
					w.Hide()
		if constInfo.ENABLE_SAVE_ACCOUNT and self.saveAccountBoard:
			self.saveAccountBoard.Hide()

		self.KillInputFocus()

		if self.virtualKeyboard:
			self.virtualKeyboard.Hide()

		if app.loggined and not SKIP_LOGIN_PHASE_SUPPORT_CHANNEL:
			self.serverList.SelectItem(self.loginnedServer-1)
			self.channelList.SelectItem(self.loginnedChannel-1)
			self.__OnClickSelectServerButton()

	def KillInputFocus(self):
		for ed in (self.idEditLine, self.pwdEditLine,
		           getattr(self, "mobileRegIdEdit", None),
		           getattr(self, "mobileRegEmailEdit", None),
		           getattr(self, "mobileRegPwdEdit", None),
		           getattr(self, "mobileRegPinEdit", None),
		           getattr(self, "mobileRegCapEdit", None)):
			if ed and ed.IsFocus():
				ed.KillFocus()

	def __OpenLoginBoard(self):
		self.serverExitButton.SetEvent(ui.__mem_func__(self.__OnClickExitServerButton))
		self.serverExitButton.SetText(localeInfo.UI_CLOSE)
		self.serverBoard.Hide()

		if self.virtualKeyboard and not IS_MOBILE:
			self.virtualKeyboard.Show()

		if app.loggined:
			self.Connect(self.id, self.pwd)
			self.connectBoard.Hide()
			self.loginBoard.Hide()
			if constInfo.ENABLE_SAVE_ACCOUNT:
				self.saveAccountBoard.Hide()
		elif not self.stream.isAutoLogin:
			if not IS_MOBILE:
				self.connectBoard.Show()
			self.loginBoard.Show()
			if IS_MOBILE:
				for w in (self.mobileHeaderBanner, self.mobilePrivacyBtn, self.mobileNotesBtn, self.mobileExitBtn,
				          self.mobileDiscordBtn, self.mobileBottomPill, self.mobileChannelPopup):
					if w:
						w.Show()
				self.__RefreshMobileChannelPopupButtons()
				if constInfo.ENABLE_SAVE_ACCOUNT and self.saveAccountBoard:
					self.saveAccountBoard.Hide()
			elif constInfo.ENABLE_SAVE_ACCOUNT:
				self.saveAccountBoard.Show()

		if self.idEditLine == None:
			self.idEditLine.SetText("")
		if self.pwdEditLine == None:
			self.pwdEditLine.SetText("")

		if IS_MOBILE:
			self.__MobileDismissKeyboard()
			self.__UpdateSavedAccountsButtonCount()
		else:
			self.idEditLine.SetFocus()

		global SKIP_LOGIN_PHASE
		if SKIP_LOGIN_PHASE:
			if not self.loginInfo:
				self.connectBoard.Hide()

	def __OnSelectRegionGroup(self):
		self.__RefreshServerList()

	def __OnSelectSettlementArea(self):
		regionID = self.__GetRegionID()
		serverID = self.serverListOnRegionBoard.GetSelectedItem()
		serverIndex = self.__ServerIDToServerIndex(regionID, serverID)
		self.serverList.SelectItem(serverIndex)
		self.__OnSelectServer()

	def __RefreshServerList(self):
		regionID = self.__GetRegionID()
		if not serverInfo.REGION_DICT.has_key(regionID):
			return

		self.serverList.ClearItem()
		regionDict = serverInfo.REGION_DICT[regionID]
		visible_index = 1
		for id, regionDataDict in regionDict.items():
			name = regionDataDict.get("name", "noname")
			try:
				server_id = serverInfo.SERVER_ID_DICT[id]
			except:
				server_id = visible_index
			self.serverList.InsertItem(id, "  %02d. %s" % (int(server_id), name))
			visible_index += 1

	def __OnSelectServer(self):
		self.__OnCloseInputDialog()
		self.__RequestServerStateList()
		self.__RefreshServerStateList()

	def __RequestServerStateList(self):
		regionID = self.__GetRegionID()
		serverID = self.__GetServerID()
		try:
			channelDict = serverInfo.REGION_DICT[regionID][serverID]["channel"]
		except:
			return

		ServerStateChecker.Initialize()
		for id, channelDataDict in channelDict.items():
			key=channelDataDict["key"]
			ip=channelDataDict["ip"]
			udp_port=channelDataDict["udp_port"]
			ServerStateChecker.AddChannel(key, ip, udp_port)
		ServerStateChecker.Request()

	def __RefreshServerStateList(self):
		regionID = self.__GetRegionID()
		serverID = self.__GetServerID()
		bakChannelID = self.channelList.GetSelectedItem()
		self.channelList.ClearItem()
		try:
			channelDict = serverInfo.REGION_DICT[regionID][serverID]["channel"]
		except:
			return

		for channelID, channelDataDict in channelDict.items():
			channelName = channelDataDict["name"]
			channelState = channelDataDict["state"]
			self.channelList.InsertItem(channelID, " %s %s" % (channelName, channelState))
		self.channelList.SelectItem(bakChannelID-1)

	def __GetChannelName(self, regionID, selServerID, selChannelID):
		try:
			return serverInfo.REGION_DICT[regionID][selServerID]["channel"][selChannelID]["name"]
		except KeyError:
			if 9==selChannelID:
				return localeInfo.CHANNEL_PVP
			else:
				return localeInfo.CHANNEL_NORMAL % (selChannelID)

	def NotifyChannelState(self, addrKey, state):
		try:
			stateName=serverInfo.STATE_DICT[state]
		except:
			stateName=serverInfo.STATE_NONE

		regionID=int(addrKey/1000)
		serverID=int(addrKey/10) % 100
		channelID=addrKey%10
		try:
			serverInfo.REGION_DICT[regionID][serverID]["channel"][channelID]["state"] = stateName
			self.__RefreshServerStateList()
			if IS_MOBILE:
				self.__RefreshMobileChannelPopupButtons()
		except:
			import exception
			exception.Abort(localeInfo.CHANNEL_NOT_FIND_INFO)

	def __OnClickExitServerButton(self):
		self.__OpenLoginBoard()
		if IsFullBackImage() and not IS_MOBILE:
			self.GetChild("bg1").Hide()
			self.GetChild("bg2").Show()

	def __OnClickSelectRegionButton(self):
		regionID = self.__GetRegionID()
		serverID = self.__GetServerID()
		if (not serverInfo.REGION_DICT.has_key(regionID)):
			self.PopupNotifyMessage(localeInfo.CHANNEL_SELECT_REGION)
			return
		if (not serverInfo.REGION_DICT[regionID].has_key(serverID)):
			self.PopupNotifyMessage(localeInfo.CHANNEL_SELECT_SERVER)
			return

		self.__SaveChannelInfo()
		self.serverExitButton.SetEvent(ui.__mem_func__(self.__OnClickExitServerButton))
		self.serverExitButton.SetText(localeInfo.UI_CLOSE)
		self.__RefreshServerList()
		self.__OpenServerBoard()

	def __OnClickSelectServerButton(self):
		if IsFullBackImage() and not IS_MOBILE:
			self.GetChild("bg1").Hide()
			self.GetChild("bg2").Show()

		regionID = self.__GetRegionID()
		serverID = self.__GetServerID()
		channelID = self.__GetChannelID()

		if (not serverInfo.REGION_DICT.has_key(regionID)):
			self.PopupNotifyMessage(localeInfo.CHANNEL_SELECT_REGION)
			return
		if (not serverInfo.REGION_DICT[regionID].has_key(serverID)):
			self.PopupNotifyMessage(localeInfo.CHANNEL_SELECT_SERVER)
			return

		try:
			channelDict = serverInfo.REGION_DICT[regionID][serverID]["channel"]
		except KeyError:
			return

		try:
			state = channelDict[channelID]["state"]
		except KeyError:
			self.PopupNotifyMessage(localeInfo.CHANNEL_SELECT_CHANNEL)
			return

		if state == serverInfo.STATE_DICT[3]:
			self.PopupNotifyMessage(localeInfo.CHANNEL_NOTIFY_FULL)
			return

		self.__SaveChannelInfo()

		try:
			serverName = serverInfo.REGION_DICT[regionID][serverID]["name"]
			channelName = serverInfo.REGION_DICT[regionID][serverID]["channel"][channelID]["name"]
			addrKey = serverInfo.REGION_DICT[regionID][serverID]["channel"][channelID]["key"]
		except:
			serverName = localeInfo.CHANNEL_EMPTY_SERVER
			channelName = localeInfo.CHANNEL_NORMAL % channelID

		self.__SetServerInfo("%s, %s " % (serverName, channelName))

		try:
			ip = serverInfo.REGION_DICT[regionID][serverID]["channel"][channelID]["ip"]
			tcp_port = serverInfo.REGION_DICT[regionID][serverID]["channel"][channelID]["tcp_port"]
		except:
			import exception
			exception.Abort("LoginWindow.__OnClickSelectServerButton")

		try:
			account_ip = serverInfo.REGION_AUTH_SERVER_DICT[regionID][serverID]["ip"]
			account_port = serverInfo.REGION_AUTH_SERVER_DICT[regionID][serverID]["port"]
		except:
			account_ip = 0
			account_port = 0

		try:
			markKey = regionID*1000 + serverID*10
			markAddrValue=serverInfo.MARKADDR_DICT[markKey]
			net.SetMarkServer(markAddrValue["ip"], markAddrValue["tcp_port"])
			app.SetGuildMarkPath(markAddrValue["mark"])
			app.SetGuildSymbolPath(markAddrValue["symbol_path"])
		except:
			import exception
			exception.Abort("LoginWindow.__OnClickSelectServerButton")

		self.stream.SetConnectInfo(ip, tcp_port, account_ip, account_port)
		self.__OpenLoginBoard()

	def __OnClickSelectConnectButton(self):
		if IS_MOBILE:
			self.__MobileDismissKeyboard()
		if IsFullBackImage() and not IS_MOBILE:
			self.GetChild("bg1").Show()
			self.GetChild("bg2").Hide()
		self.__RefreshServerList()
		self.__OpenServerBoard()

	def __OnClickLoginButton(self):
		if IS_MOBILE:
			self.__MobileDismissKeyboard()
		id = self.idEditLine.GetText()
		pwd = self.pwdEditLine.GetText()
		if len(id)==0:
			self.PopupNotifyMessage(localeInfo.LOGIN_INPUT_ID, self.SetIDEditLineFocus)
			return
		if len(pwd)==0:
			self.PopupNotifyMessage(localeInfo.LOGIN_INPUT_PASSWORD, self.SetPasswordEditLineFocus)
			return
		self.Connect(id, pwd)

	def OnKeyDown(self, key):
		if constInfo.ENABLE_SAVE_ACCOUNT:
			F_KEYS = [
				getattr(app, "DIK_F1", 59),
				getattr(app, "DIK_F2", 60),
				getattr(app, "DIK_F3", 61),
				getattr(app, "DIK_F4", 62),
				getattr(app, "DIK_F5", 63),
				getattr(app, "DIK_F6", 64),
				getattr(app, "DIK_F7", 65),
				getattr(app, "DIK_F8", 66),
				getattr(app, "DIK_F9", 67),
				getattr(app, "DIK_F10", 68),
				getattr(app, "DIK_F11", 87),
				getattr(app, "DIK_F12", 88)
			]
			for idx, f_key in enumerate(F_KEYS):
				if key == f_key:
					if idx < self.sab_unlocked_slots and self.SAB_GetAccountData(idx):
						self.SAB_Click_Access(idx)
					return True
		return True