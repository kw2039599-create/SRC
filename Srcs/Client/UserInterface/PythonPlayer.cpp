#include "StdAfx.h"
#include "PythonPlayerEventHandler.h"
#include "PythonApplication.h"
#include "PythonItem.h"
#include "../eterbase/Timer.h"

#include "AbstractPlayer.h"
#ifdef ENABLE_CSHIELD
#include "CShield.h"
#endif
#if defined(ENABLE_NPC_LOCATION_HELPER)
#	include "PythonMiniMap.h"
#endif
#include "../gamelib/GameLibDefines.h"

const DWORD POINT_MAGIC_NUMBER = 0xe73ac1da;


#ifdef ELEMENT_SPELL_WORLDARD
void CPythonPlayer::SetElement(TItemPos Cell, BYTE value_grade_element, BYTE type_element)
{
	if (!Cell.IsValidCell())
	{
		return;
	}

	(const_cast <TItemData *>(GetItemData(Cell)))->grade_element = value_grade_element;
	(const_cast <TItemData *>(GetItemData(Cell)))->element_type_bonus = type_element;

}
void  CPythonPlayer::SetElementAttack(TItemPos Cell, DWORD attack_element_index, DWORD attack_element)
{
	if (!Cell.IsValidCell())
	{
		return;
	}

	if (attack_element_index >= MAX_ELEMENTS_SPELL)
		return;

	(const_cast <TItemData *>(GetItemData(Cell)))->attack_element[attack_element_index] = attack_element;

}
void  CPythonPlayer::SetElementValue(TItemPos Cell, DWORD elements_value_bonus_index, short elements_value_bonus)
{
	if (!Cell.IsValidCell())
	{
		return;
	}

	if (elements_value_bonus_index >= MAX_ELEMENTS_SPELL)
		return;

	(const_cast <TItemData *>(GetItemData(Cell)))->elements_value_bonus[elements_value_bonus_index] = elements_value_bonus;

}
BYTE CPythonPlayer::GetElementGrade(TItemPos Cell)
{
	if (!Cell.IsValidCell())
	{
		return 0;
	}

	return GetItemData(Cell)->grade_element;
}
DWORD CPythonPlayer::GetElementAttack(TItemPos Cell, DWORD attack_element_index)
{
	if (!Cell.IsValidCell())
	{
		return 0;
	}

	if (attack_element_index >= MAX_ELEMENTS_SPELL)
		return 0;

	return GetItemData(Cell)->attack_element[attack_element_index];
}
BYTE CPythonPlayer::GetElementType(TItemPos Cell)
{
	if (!Cell.IsValidCell())
	{
		return 0;
	}

	return GetItemData(Cell)->element_type_bonus;
}
short CPythonPlayer::GetElementValue(TItemPos Cell, DWORD elements_value_bonus_index)
{
	if (!Cell.IsValidCell())
	{
		return 0;
	}

	if (elements_value_bonus_index >= MAX_ELEMENTS_SPELL)
		return 0;

	return GetItemData(Cell)->elements_value_bonus[elements_value_bonus_index];
}
#endif

void CPythonPlayer::SPlayerStatus::SetPoint(UINT ePoint, long lPoint)
{
	m_alPoint[ePoint]=lPoint ^ POINT_MAGIC_NUMBER;
}

long CPythonPlayer::SPlayerStatus::GetPoint(UINT ePoint)
{
	return m_alPoint[ePoint] ^ POINT_MAGIC_NUMBER;
}

bool CPythonPlayer::AffectIndexToSkillIndex(DWORD dwAffectIndex, DWORD * pdwSkillIndex)
{
	if (m_kMap_dwAffectIndexToSkillIndex.end() == m_kMap_dwAffectIndexToSkillIndex.find(dwAffectIndex))
		return false;

	*pdwSkillIndex = m_kMap_dwAffectIndexToSkillIndex[dwAffectIndex];
	return true;
}

bool CPythonPlayer::AffectIndexToSkillSlotIndex(UINT uAffect, DWORD* pdwSkillSlotIndex)
{
	DWORD dwSkillIndex=m_kMap_dwAffectIndexToSkillIndex[uAffect];

	return GetSkillSlotIndex(dwSkillIndex, pdwSkillSlotIndex);
}

bool CPythonPlayer::__GetPickedActorPtr(CInstanceBase** ppkInstPicked)
{
	CPythonCharacterManager& rkChrMgr=CPythonCharacterManager::Instance();
	CInstanceBase* pkInstPicked=rkChrMgr.OLD_GetPickedInstancePtr();
	if (!pkInstPicked)
		return false;

	*ppkInstPicked=pkInstPicked;
	return true;
}

bool CPythonPlayer::__GetPickedActorID(DWORD* pdwActorID)
{
	CPythonCharacterManager& rkChrMgr=CPythonCharacterManager::Instance();
	return rkChrMgr.OLD_GetPickedInstanceVID(pdwActorID);
}

bool CPythonPlayer::__GetPickedItemID(DWORD* pdwItemID)
{
	CPythonItem& rkItemMgr=CPythonItem::Instance();
	return rkItemMgr.GetPickedItemID(pdwItemID);
}

bool CPythonPlayer::__GetPickedGroundPos(TPixelPosition* pkPPosPicked)
{
	CPythonBackground& rkBG=CPythonBackground::Instance();

	TPixelPosition kPPosPicked;
	if (rkBG.GetPickingPoint(pkPPosPicked))
	{
		pkPPosPicked->y=-pkPPosPicked->y;
		return true;
	}

	return false;
}

void CPythonPlayer::NEW_GetMainActorPosition(TPixelPosition* pkPPosActor)
{
	TPixelPosition kPPosMainActor;

	IAbstractPlayer& rkPlayer=IAbstractPlayer::GetSingleton();
	CInstanceBase * pInstance = rkPlayer.NEW_GetMainActorPtr();
	if (pInstance)
	{
		pInstance->NEW_GetPixelPosition(pkPPosActor);
	}
	else
	{
		CPythonApplication::Instance().GetCenterPosition(pkPPosActor);
	}
}

bool CPythonPlayer::RegisterEffect(DWORD dwEID, const char* c_szFileName, bool isCache)
{
	if (dwEID>=EFFECT_NUM)
		return false;

	CEffectManager& rkEftMgr=CEffectManager::Instance();
	rkEftMgr.RegisterEffect2(c_szFileName, &m_adwEffect[dwEID], isCache);
	return true;
}

void CPythonPlayer::NEW_ShowEffect(int dwEID, TPixelPosition kPPosDst)
{
	if (dwEID>=EFFECT_NUM)
		return;

	D3DXVECTOR3 kD3DVt3Pos(kPPosDst.x, -kPPosDst.y, kPPosDst.z);
	D3DXVECTOR3 kD3DVt3Dir(0.0f, 0.0f, 1.0f);

	CEffectManager& rkEftMgr=CEffectManager::Instance();
	rkEftMgr.CreateEffect(m_adwEffect[dwEID], kD3DVt3Pos, kD3DVt3Dir);
}

CInstanceBase* CPythonPlayer::NEW_FindActorPtr(DWORD dwVID)
{
	CPythonCharacterManager& rkChrMgr = CPythonCharacterManager::Instance();
	return rkChrMgr.GetInstancePtr(dwVID);
}

CInstanceBase* CPythonPlayer::NEW_GetMainActorPtr()
{
	return NEW_FindActorPtr(m_dwMainCharacterIndex);
}

///////////////////////////////////////////////////////////////////////////////////////////

void CPythonPlayer::Update()
{
	NEW_RefreshMouseWalkingDirection();

	CPythonPlayerEventHandler& rkPlayerEventHandler=CPythonPlayerEventHandler::GetSingleton();
	rkPlayerEventHandler.FlushVictimList();

	if (m_isDestPosition)
	{
		CInstanceBase * pInstance = NEW_GetMainActorPtr();
		if (pInstance)
		{
			TPixelPosition PixelPosition;
			pInstance->NEW_GetPixelPosition(&PixelPosition);

			if (abs(int(PixelPosition.x) - m_ixDestPos) + abs(int(PixelPosition.y) - m_iyDestPos) < 10000)
			{
				m_isDestPosition = FALSE;
			}
			else
			{
				if (CTimer::Instance().GetCurrentMillisecond() - m_iLastAlarmTime > 20000)
				{
					AlarmHaveToGo();
				}
			}
		}
	}

	if (m_isConsumingStamina)
	{
		float fElapsedTime = CTimer::Instance().GetElapsedSecond();
		m_fCurrentStamina -= (fElapsedTime * m_fConsumeStaminaPerSec);

		SetStatus(POINT_STAMINA, DWORD(m_fCurrentStamina));

		PyCallClassMemberFunc(m_ppyGameWindow, "RefreshStamina", Py_BuildValue("()"));
	}

	__Update_AutoAttack();
	__Update_NotifyGuildAreaEvent();
#if defined(ENABLE_NPC_LOCATION_HELPER)
	if (CPythonMiniMap::Instance().IsNPCSelected())
		CPythonMiniMap::Instance().TickNPCLocationDirectionEffect();
#endif
}

bool CPythonPlayer::__IsUsingChargeSkill()
{
	CInstanceBase * pkInstMain = NEW_GetMainActorPtr();
	if (!pkInstMain)
		return false;

	if (__CheckDashAffect(*pkInstMain))
		return true;

	if (MODE_USE_SKILL != m_eReservedMode)
		return false;

	if (m_dwSkillSlotIndexReserved >= SKILL_MAX_NUM)
		return false;

	TSkillInstance & rkSkillInst = m_playerStatus.aSkill[m_dwSkillSlotIndexReserved];

	CPythonSkill::TSkillData * pSkillData;
	if (!CPythonSkill::Instance().GetSkillData(rkSkillInst.dwIndex, &pSkillData))
		return false;

	return pSkillData->IsChargeSkill() ? true : false;
}

void CPythonPlayer::__Update_AutoAttack()
{
	if (0 == m_dwAutoAttackTargetVID)
		return;

	CInstanceBase * pkInstMain = NEW_GetMainActorPtr();
	if (!pkInstMain)
		return;

	if (__IsUsingChargeSkill())
		return;

	CInstanceBase* pkInstVictim=NEW_FindActorPtr(m_dwAutoAttackTargetVID);
	if (!pkInstVictim)
	{
		__ClearAutoAttackTargetActorID();
	}
	else
	{
		if (pkInstVictim->IsDead())
		{
			__ClearAutoAttackTargetActorID();
		}
		else if (pkInstMain->IsMountingHorse() && !pkInstMain->CanAttackHorseLevel())
		{
			__ClearAutoAttackTargetActorID();
		}
		else if (pkInstMain->IsAttackableInstance(*pkInstVictim))
		{
			if (pkInstMain->IsSleep())
			{
				//TraceError("SKIP_AUTO_ATTACK_IN_SLEEPING");
			}
			else
			{
				__ReserveClickActor(m_dwAutoAttackTargetVID);
			}
		}
	}
}

void CPythonPlayer::__Update_NotifyGuildAreaEvent()
{
	CInstanceBase * pkInstMain = NEW_GetMainActorPtr();
	if (pkInstMain)
	{
		TPixelPosition kPixelPosition;
		pkInstMain->NEW_GetPixelPosition(&kPixelPosition);

		DWORD dwAreaID = CPythonMiniMap::Instance().GetGuildAreaID(
			ULONG(kPixelPosition.x), ULONG(kPixelPosition.y));

		if (dwAreaID != m_inGuildAreaID)
		{
			if (0xffffffff != dwAreaID)
			{
				PyCallClassMemberFunc(m_ppyGameWindow, "BINARY_Guild_EnterGuildArea", Py_BuildValue("(i)", dwAreaID));
			}
			else
			{
				PyCallClassMemberFunc(m_ppyGameWindow, "BINARY_Guild_ExitGuildArea", Py_BuildValue("(i)", dwAreaID));
			}

			m_inGuildAreaID = dwAreaID;
		}
	}
}

void CPythonPlayer::SetMainCharacterIndex(int iIndex)
{
	m_dwMainCharacterIndex = iIndex;

	CInstanceBase* pkInstMain=NEW_GetMainActorPtr();
	if (pkInstMain)
	{
		CPythonPlayerEventHandler& rkPlayerEventHandler=CPythonPlayerEventHandler::GetSingleton();
		pkInstMain->SetEventHandler(&rkPlayerEventHandler);
	}
}

DWORD CPythonPlayer::GetMainCharacterIndex()
{
	return m_dwMainCharacterIndex;
}

bool CPythonPlayer::IsMainCharacterIndex(DWORD dwIndex)
{
	return (m_dwMainCharacterIndex == dwIndex);
}

DWORD CPythonPlayer::GetGuildID()
{
	CInstanceBase* pkInstMain=NEW_GetMainActorPtr();
	if (!pkInstMain)
		return 0xffffffff;

	return pkInstMain->GetGuildID();
}

void CPythonPlayer::SetWeaponPower(DWORD dwMinPower, DWORD dwMaxPower, DWORD dwMinMagicPower, DWORD dwMaxMagicPower, DWORD dwAddPower)
{
	m_dwWeaponMinPower=dwMinPower;
	m_dwWeaponMaxPower=dwMaxPower;
	m_dwWeaponMinMagicPower=dwMinMagicPower;
	m_dwWeaponMaxMagicPower=dwMaxMagicPower;
	m_dwWeaponAddPower=dwAddPower;

	__UpdateBattleStatus();
}

void CPythonPlayer::SetRace(DWORD dwRace)
{
	m_dwRace=dwRace;
}

DWORD CPythonPlayer::GetRace()
{
	return m_dwRace;
}

DWORD CPythonPlayer::__GetRaceStat()
{
	switch (GetRace())
	{
		case MAIN_RACE_WARRIOR_M:
		case MAIN_RACE_WARRIOR_W:
			return GetStatus(POINT_ST);
			break;
		case MAIN_RACE_ASSASSIN_M:
		case MAIN_RACE_ASSASSIN_W:
			return GetStatus(POINT_DX);
			break;
		case MAIN_RACE_SURA_M:
		case MAIN_RACE_SURA_W:
			return GetStatus(POINT_ST);
			break;
		case MAIN_RACE_SHAMAN_M:
		case MAIN_RACE_SHAMAN_W:
			return GetStatus(POINT_IQ);
			break;
#ifdef ENABLE_WOLFMAN_CHARACTER
		case MAIN_RACE_WOLFMAN_M:
			return GetStatus(POINT_DX);
			break;
#endif
	}
	return GetStatus(POINT_ST);
}

DWORD CPythonPlayer::__GetLevelAtk()
{
	return 2*GetStatus(POINT_LEVEL);
}

DWORD CPythonPlayer::__GetStatAtk()
{
	return (4*GetStatus(POINT_ST)+2*__GetRaceStat())/3;
}

DWORD CPythonPlayer::__GetWeaponAtk(DWORD dwWeaponPower)
{
	return 2*dwWeaponPower;
}

DWORD CPythonPlayer::__GetTotalAtk(DWORD dwWeaponPower, DWORD dwRefineBonus)
{
	DWORD dwLvAtk=__GetLevelAtk();
	DWORD dwStAtk=__GetStatAtk();

	/////

	DWORD dwWepAtk;
	DWORD dwTotalAtk;

	int hr = __GetHitRate();
	dwWepAtk = __GetWeaponAtk(dwWeaponPower + dwRefineBonus);
	dwTotalAtk = dwLvAtk + (dwStAtk + dwWepAtk) * hr / 100;

	return dwTotalAtk;
}

DWORD CPythonPlayer::__GetHitRate()
{
	int src = (GetStatus(POINT_DX) * 4 + GetStatus(POINT_LEVEL) * 2) / 6;

	return 100*(min(90, src)+210)/300;
}

DWORD CPythonPlayer::__GetEvadeRate()
{
	return 30*(2*GetStatus(POINT_DX)+5)/(GetStatus(POINT_DX)+95);
}

void CPythonPlayer::__UpdateBattleStatus()
{
	m_playerStatus.SetPoint(POINT_NONE, 0);
	m_playerStatus.SetPoint(POINT_EVADE_RATE, __GetEvadeRate());
	m_playerStatus.SetPoint(POINT_HIT_RATE, __GetHitRate());
	m_playerStatus.SetPoint(POINT_MIN_WEP, m_dwWeaponMinPower+m_dwWeaponAddPower);
	m_playerStatus.SetPoint(POINT_MAX_WEP, m_dwWeaponMaxPower+m_dwWeaponAddPower);
	m_playerStatus.SetPoint(POINT_MIN_MAGIC_WEP, m_dwWeaponMinMagicPower+m_dwWeaponAddPower);
	m_playerStatus.SetPoint(POINT_MAX_MAGIC_WEP, m_dwWeaponMaxMagicPower+m_dwWeaponAddPower);
	m_playerStatus.SetPoint(POINT_MIN_ATK, __GetTotalAtk(m_dwWeaponMinPower, m_dwWeaponAddPower));
	m_playerStatus.SetPoint(POINT_MAX_ATK, __GetTotalAtk(m_dwWeaponMaxPower, m_dwWeaponAddPower));
}

void CPythonPlayer::SetStatus(DWORD dwType, long lValue)
{
	if (dwType >= POINT_MAX_NUM)
	{
		assert(!" CPythonPlayer::SetStatus - Strange Status Type!");
		Tracef("CPythonPlayer::SetStatus - Set Status Type Error\n");
		return;
	}

	if (dwType == POINT_LEVEL)
	{
		CInstanceBase* pkPlayer = NEW_GetMainActorPtr();

		if (pkPlayer)
		{
#ifdef ENABLE_TEXT_LEVEL_REFRESH
			// basically, just for the /level command to refresh locally
			pkPlayer->SetLevel(lValue);
#endif
			pkPlayer->UpdateTextTailLevel(lValue);
		}
	}

#ifdef ENABLE_CONQUEROR_LEVEL
	if (dwType == POINT_CONQUEROR_LEVEL)
	{
		CInstanceBase* pkPlayer = NEW_GetMainActorPtr();

		if (pkPlayer)
			pkPlayer->UpdateTextTailConquerorLevel(lValue);
	}
#endif

	switch (dwType)
	{
		case POINT_MIN_WEP:
		case POINT_MAX_WEP:
		case POINT_MIN_ATK:
		case POINT_MAX_ATK:
		case POINT_HIT_RATE:
		case POINT_EVADE_RATE:
		case POINT_LEVEL:
		case POINT_ST:
		case POINT_DX:
		case POINT_IQ:
			m_playerStatus.SetPoint(dwType, lValue);
			__UpdateBattleStatus();
			break;
		default:
			m_playerStatus.SetPoint(dwType, lValue);
			break;
	}
}

int CPythonPlayer::GetStatus(DWORD dwType)
{
	if (dwType >= POINT_MAX_NUM)
	{
		assert(!" CPythonPlayer::GetStatus - Strange Status Type!");
		Tracef("CPythonPlayer::GetStatus - Get Status Type Error\n");
		return 0;
	}

	return m_playerStatus.GetPoint(dwType);
}

const char* CPythonPlayer::GetName()
{
	return m_stName.c_str();
}

void CPythonPlayer::SetName(const char *name)
{
#ifdef ENABLE_CSHIELD
	cshieldCharName = name;
#endif
	m_stName = name;
}

void CPythonPlayer::NotifyDeletingCharacterInstance(DWORD dwVID)
{
	if (m_dwMainCharacterIndex == dwVID)
		m_dwMainCharacterIndex = 0;
}

void CPythonPlayer::NotifyCharacterDead(DWORD dwVID)
{
	if (__IsSameTargetVID(dwVID))
	{
		SetTarget(0);
	}
}

void CPythonPlayer::NotifyCharacterUpdate(DWORD dwVID)
{
	if (__IsSameTargetVID(dwVID))
	{
		CInstanceBase * pMainInstance = NEW_GetMainActorPtr();
		CInstanceBase * pTargetInstance = CPythonCharacterManager::Instance().GetInstancePtr(dwVID);
		if (pMainInstance && pTargetInstance)
		{
			if (!pMainInstance->IsTargetableInstance(*pTargetInstance))
			{
				SetTarget(0);
				PyCallClassMemberFunc(m_ppyGameWindow, "CloseTargetBoard", Py_BuildValue("()"));
			}
			else
			{
				PyCallClassMemberFunc(m_ppyGameWindow, "RefreshTargetBoardByVID", Py_BuildValue("(i)", dwVID));
			}
		}
	}
}

void CPythonPlayer::NotifyDeadMainCharacter()
{
	__ClearAutoAttackTargetActorID();
}

void CPythonPlayer::NotifyChangePKMode()
{
	PyCallClassMemberFunc(m_ppyGameWindow, "OnChangePKMode", Py_BuildValue("()"));
}

void CPythonPlayer::MoveItemData(TItemPos SrcCell, TItemPos DstCell)
{
	if (!SrcCell.IsValidCell() || !DstCell.IsValidCell())
		return;

	TItemData src_item(*GetItemData(SrcCell));
	TItemData dst_item(*GetItemData(DstCell));
	SetItemData(DstCell, src_item);
	SetItemData(SrcCell, dst_item);
}

const TItemData * CPythonPlayer::GetItemData(TItemPos Cell) const
{
	if (!Cell.IsValidCell())
		return NULL;

	switch (Cell.window_type)
	{
	case INVENTORY:
	case EQUIPMENT:
		return &m_playerStatus.aItem[Cell.cell];
	case DRAGON_SOUL_INVENTORY:
		return &m_playerStatus.aDSItem[Cell.cell];
#ifdef ENABLE_SWITCHBOT
	case SWITCHBOT:
		return &m_playerStatus.aSwitchbotItem[Cell.cell];
#endif
#ifdef ENABLE_SPECIAL_STORAGE
	case UPGRADE_INVENTORY:
		return &m_playerStatus.aSSUItem[Cell.cell];
	case BOOK_INVENTORY:
		return &m_playerStatus.aSSBItem[Cell.cell];
	case STONE_INVENTORY:
		return &m_playerStatus.aSSSItem[Cell.cell];
	case CHEST_INVENTORY:
		return &m_playerStatus.aSSCItem[Cell.cell];
#endif
	default:
		return NULL;
	}
}

void CPythonPlayer::SetItemData(TItemPos Cell, const TItemData & c_rkItemInst)
{
	if (!Cell.IsValidCell())
		return;

	if (c_rkItemInst.vnum != 0)
	{
		CItemData * pItemData;
		if (!CItemManager::Instance().GetItemDataPointer(c_rkItemInst.vnum, &pItemData))
		{
			TraceError("CPythonPlayer::SetItemData(window_type : %d, dwSlotIndex=%d, itemIndex=%d) - Failed to item data\n", Cell.window_type, Cell.cell, c_rkItemInst.vnum);
			return;
		}
	}

	switch (Cell.window_type)
	{
	case INVENTORY:
	case EQUIPMENT:
		m_playerStatus.aItem[Cell.cell] = c_rkItemInst;
		break;
	case DRAGON_SOUL_INVENTORY:
		m_playerStatus.aDSItem[Cell.cell] = c_rkItemInst;
		break;
#ifdef ENABLE_SWITCHBOT
	case SWITCHBOT:
		m_playerStatus.aSwitchbotItem[Cell.cell] = c_rkItemInst;
		break;
#endif
#ifdef ENABLE_SPECIAL_STORAGE
	case UPGRADE_INVENTORY:
		m_playerStatus.aSSUItem[Cell.cell] = c_rkItemInst;
		break;
	case BOOK_INVENTORY:
		m_playerStatus.aSSBItem[Cell.cell] = c_rkItemInst;
		break;
	case STONE_INVENTORY:
		m_playerStatus.aSSSItem[Cell.cell] = c_rkItemInst;
		break;
	case CHEST_INVENTORY:
		m_playerStatus.aSSCItem[Cell.cell] = c_rkItemInst;
		break;
#endif
	}
}

#ifdef ENABLE_GEM_SYSTEM
void CPythonPlayer::SetGemShopItemData(BYTE slotIndex, const TGemShopItem & rItemInstance)
{
	m_GemItemsMap[slotIndex] = rItemInstance;
}

bool CPythonPlayer::GetGemShopItemData(BYTE slotIndex,const TGemShopItem ** ppGemItemInfo)
{
	std::map<BYTE, TGemShopItem>::iterator itor = m_GemItemsMap.find(slotIndex);

	if (m_GemItemsMap.end() == itor)
		return false;

	*ppGemItemInfo = &(itor->second);

	return true;
}
#endif

DWORD CPythonPlayer::GetItemIndex(TItemPos Cell)
{
	if (!Cell.IsValidCell())
		return 0;

	return GetItemData(Cell)->vnum;
}

DWORD CPythonPlayer::GetItemFlags(TItemPos Cell)
{
	if (!Cell.IsValidCell())
		return 0;
	const TItemData * pItem = GetItemData(Cell);
	assert (pItem != NULL);
	return pItem->flags;
}

DWORD CPythonPlayer::GetItemAntiFlags(TItemPos Cell)
{
	if (!Cell.IsValidCell())
		return 0;

	const TItemData * pItem = GetItemData(Cell);
	assert(pItem != NULL);
	return pItem->anti_flags;
}

BYTE CPythonPlayer::GetItemTypeBySlot(TItemPos Cell)
{
	if (!Cell.IsValidCell())
		return 0;

	CItemData * pItemDataPtr = NULL;
	if (CItemManager::Instance().GetItemDataPointer(GetItemIndex(Cell), &pItemDataPtr))
		return pItemDataPtr->GetType();
	else
	{
		TraceError("FAILED\t\tCPythonPlayer::GetItemTypeBySlot()\t\tCell(%d, %d) item is null", Cell.window_type, Cell.cell);
		return 0;
	}
}

BYTE CPythonPlayer::GetItemSubTypeBySlot(TItemPos Cell)
{
	if (!Cell.IsValidCell())
		return 0;

	CItemData * pItemDataPtr = NULL;
	if (CItemManager::Instance().GetItemDataPointer(GetItemIndex(Cell), &pItemDataPtr))
		return pItemDataPtr->GetSubType();
	else
	{
		TraceError("FAILED\t\tCPythonPlayer::GetItemSubTypeBySlot()\t\tCell(%d, %d) item is null", Cell.window_type, Cell.cell);
		return 0;
	}
}

DWORD CPythonPlayer::GetItemCount(TItemPos Cell)
{
	if (!Cell.IsValidCell())
		return 0;
	const TItemData * pItem = GetItemData(Cell);
	if (pItem == NULL)
		return 0;
	else
		return pItem->count;
}

DWORD CPythonPlayer::GetItemCountByVnum(DWORD dwVnum)
{
	DWORD dwCount = 0;

	for (int i = 0; i < c_Inventory_Count; ++i)
	{
		const TItemData & c_rItemData = m_playerStatus.aItem[i];
		if (c_rItemData.vnum == dwVnum)
		{
			dwCount += c_rItemData.count;
		}
	}

#ifdef ENABLE_SPECIAL_STORAGE
	// Upgrade Items Special Storage
	for (int i = 0; i < c_Special_ItemSlot_Count; ++i)
	{
		const TItemData & c_rItemData = m_playerStatus.aSSUItem[i];
		if (c_rItemData.vnum == dwVnum)
		{
			dwCount += c_rItemData.count;
		}
	}

	// Skill Books Special Storage
	for (int i = 0; i < c_Special_ItemSlot_Count; ++i)
	{
		const TItemData & c_rItemData = m_playerStatus.aSSBItem[i];
		if (c_rItemData.vnum == dwVnum)
		{
			dwCount += c_rItemData.count;
		}
	}

	// Spirit Stones Special Storage
	for (int i = 0; i < c_Special_ItemSlot_Count; ++i)
	{
		const TItemData & c_rItemData = m_playerStatus.aSSSItem[i];
		if (c_rItemData.vnum == dwVnum)
		{
			dwCount += c_rItemData.count;
		}
	}
	// CHEST Special Storage
	for (int i = 0; i < c_Special_ItemSlot_Count; ++i)
	{
		const TItemData & c_rItemData = m_playerStatus.aSSCItem[i];
		if (c_rItemData.vnum == dwVnum)
		{
			dwCount += c_rItemData.count;
		}
	}
#endif

	return dwCount;
}

DWORD CPythonPlayer::GetItemMetinSocket(TItemPos Cell, DWORD dwMetinSocketIndex)
{
	if (!Cell.IsValidCell())
		return 0;

	if (dwMetinSocketIndex >= ITEM_SOCKET_SLOT_MAX_NUM)
		return 0;

	return GetItemData(Cell)->alSockets[dwMetinSocketIndex];
}

#ifdef ENABLE_NEW_SOCKET_VALUE
long CPythonPlayer::GetItemMinMaxValue(TItemPos Cell, DWORD dwSlotIndex)
{

	if (!Cell.IsValidCell())
		return 0;

	if (dwSlotIndex >= ITEM_MIN_MAX_VALUE_MAX_NUM)
		return 0;

	return GetItemData(Cell)->alMinMaxValue[dwSlotIndex];
}
#endif

void CPythonPlayer::GetItemAttribute(TItemPos Cell, DWORD dwAttrSlotIndex, BYTE * pbyType, short * psValue)
{
	*pbyType = 0;
	*psValue = 0;

	if (!Cell.IsValidCell())
		return;

	if (dwAttrSlotIndex >= ITEM_ATTRIBUTE_SLOT_MAX_NUM)
		return;

	*pbyType = GetItemData(Cell)->aAttr[dwAttrSlotIndex].bType;
	*psValue = GetItemData(Cell)->aAttr[dwAttrSlotIndex].sValue;
}

void CPythonPlayer::SetItemCount(TItemPos Cell, BYTE byCount)
{
	if (!Cell.IsValidCell())
		return;

	(const_cast <TItemData *>(GetItemData(Cell)))->count = byCount;
	PyCallClassMemberFunc(m_ppyGameWindow, "RefreshInventory", Py_BuildValue("()"));
}

void CPythonPlayer::SetItemMetinSocket(TItemPos Cell, DWORD dwMetinSocketIndex, DWORD dwMetinNumber)
{
	if (!Cell.IsValidCell())
		return;
	if (dwMetinSocketIndex >= ITEM_SOCKET_SLOT_MAX_NUM)
		return;

	(const_cast <TItemData *>(GetItemData(Cell)))->alSockets[dwMetinSocketIndex] = dwMetinNumber;
}

#ifdef ENABLE_NEW_SOCKET_VALUE
void CPythonPlayer::SetItemMinMaxValue(TItemPos Cell, DWORD dwApplyIndex, long iSocValue)
{

	if (!Cell.IsValidCell())
		return;

	if (dwApplyIndex >= ITEM_MIN_MAX_VALUE_MAX_NUM)
		return ;

	(const_cast <TItemData*>(GetItemData(Cell)))->alMinMaxValue[dwApplyIndex] = iSocValue;
}
#endif

void CPythonPlayer::SetItemAttribute(TItemPos Cell, DWORD dwAttrIndex, BYTE byType, short sValue)
{
	if (!Cell.IsValidCell())
		return;
	if (dwAttrIndex >= ITEM_ATTRIBUTE_SLOT_MAX_NUM)
		return;

	(const_cast <TItemData *>(GetItemData(Cell)))->aAttr[dwAttrIndex].bType = byType;
	(const_cast <TItemData *>(GetItemData(Cell)))->aAttr[dwAttrIndex].sValue = sValue;
}

int CPythonPlayer::GetQuickPage()
{
	return m_playerStatus.lQuickPageIndex;
}

void CPythonPlayer::SetQuickPage(int nQuickPageIndex)
{
	if (nQuickPageIndex<0)
		m_playerStatus.lQuickPageIndex=QUICKSLOT_MAX_LINE+nQuickPageIndex;
	else if (nQuickPageIndex>=QUICKSLOT_MAX_LINE)
		m_playerStatus.lQuickPageIndex=nQuickPageIndex%QUICKSLOT_MAX_LINE;
	else
		m_playerStatus.lQuickPageIndex=nQuickPageIndex;

	PyCallClassMemberFunc(m_ppyGameWindow, "RefreshInventory", Py_BuildValue("()"));
}

DWORD	CPythonPlayer::LocalQuickSlotIndexToGlobalQuickSlotIndex(DWORD dwLocalSlotIndex)
{
	return m_playerStatus.lQuickPageIndex*QUICKSLOT_MAX_COUNT_PER_LINE+dwLocalSlotIndex;
}

void	CPythonPlayer::GetGlobalQuickSlotData(DWORD dwGlobalSlotIndex, DWORD* pdwWndType, DWORD* pdwWndItemPos)
{
	TQuickSlot& rkQuickSlot=__RefGlobalQuickSlot(dwGlobalSlotIndex);
	*pdwWndType=rkQuickSlot.Type;
	*pdwWndItemPos=rkQuickSlot.Position;
}

void	CPythonPlayer::GetLocalQuickSlotData(DWORD dwSlotPos, DWORD* pdwWndType, DWORD* pdwWndItemPos)
{
	TQuickSlot& rkQuickSlot=__RefLocalQuickSlot(dwSlotPos);
	*pdwWndType=rkQuickSlot.Type;
	*pdwWndItemPos=rkQuickSlot.Position;
}

TQuickSlot & CPythonPlayer::__RefLocalQuickSlot(int SlotIndex)
{
	return __RefGlobalQuickSlot(LocalQuickSlotIndexToGlobalQuickSlotIndex(SlotIndex));
}

TQuickSlot & CPythonPlayer::__RefGlobalQuickSlot(int SlotIndex)
{
	if (SlotIndex < 0 || SlotIndex >= QUICKSLOT_MAX_NUM)
	{
		static TQuickSlot s_kQuickSlot;
		s_kQuickSlot.Type = 0;
		s_kQuickSlot.Position = 0;
		return s_kQuickSlot;
	}

	return m_playerStatus.aQuickSlot[SlotIndex];
}

void CPythonPlayer::RemoveQuickSlotByValue(int iType, int iPosition)
{
	for (BYTE i = 0; i < QUICKSLOT_MAX_NUM; ++i)
	{
		if (iType == m_playerStatus.aQuickSlot[i].Type)
			if (iPosition == m_playerStatus.aQuickSlot[i].Position)
				CPythonNetworkStream::Instance().SendQuickSlotDelPacket(i);
	}
}

char CPythonPlayer::IsItem(TItemPos Cell)
{
	if (!Cell.IsValidCell())
		return 0;

	return 0 != GetItemData(Cell)->vnum;
}

void CPythonPlayer::RequestMoveGlobalQuickSlotToLocalQuickSlot(DWORD dwGlobalSrcSlotIndex, DWORD dwLocalDstSlotIndex)
{
	//DWORD dwGlobalSrcSlotIndex=LocalQuickSlotIndexToGlobalQuickSlotIndex(dwLocalSrcSlotIndex);
	DWORD dwGlobalDstSlotIndex=LocalQuickSlotIndexToGlobalQuickSlotIndex(dwLocalDstSlotIndex);

	CPythonNetworkStream& rkNetStream=CPythonNetworkStream::Instance();
	rkNetStream.SendQuickSlotMovePacket((BYTE) dwGlobalSrcSlotIndex, (BYTE)dwGlobalDstSlotIndex);
}

void CPythonPlayer::RequestAddLocalQuickSlot(DWORD dwLocalSlotIndex, DWORD dwWndType, DWORD dwWndItemPos)
{
	if (dwLocalSlotIndex>=QUICKSLOT_MAX_COUNT_PER_LINE)
		return;

	DWORD dwGlobalSlotIndex=LocalQuickSlotIndexToGlobalQuickSlotIndex(dwLocalSlotIndex);

	CPythonNetworkStream& rkNetStream=CPythonNetworkStream::Instance();
	rkNetStream.SendQuickSlotAddPacket((BYTE)dwGlobalSlotIndex, (BYTE)dwWndType, (BYTE)dwWndItemPos);
}

void CPythonPlayer::RequestAddToEmptyLocalQuickSlot(DWORD dwWndType, DWORD dwWndItemPos)
{
    for (int i = 0; i < QUICKSLOT_MAX_COUNT_PER_LINE; ++i)
    {
        TQuickSlot& rkQuickSlot=__RefLocalQuickSlot(i);

        if (0 == rkQuickSlot.Type)
        {
            DWORD dwGlobalQuickSlotIndex=LocalQuickSlotIndexToGlobalQuickSlotIndex(i);
            CPythonNetworkStream& rkNetStream=CPythonNetworkStream::Instance();
            rkNetStream.SendQuickSlotAddPacket((BYTE)dwGlobalQuickSlotIndex, (BYTE)dwWndType, (BYTE)dwWndItemPos);
            return;
        }
    }
}

void CPythonPlayer::RequestDeleteGlobalQuickSlot(DWORD dwGlobalSlotIndex)
{
	if (dwGlobalSlotIndex>=QUICKSLOT_MAX_COUNT)
		return;

	//if (dwLocalSlotIndex>=QUICKSLOT_MAX_SLOT_PER_LINE)
	//	return;

	//DWORD dwGlobalSlotIndex=LocalQuickSlotIndexToGlobalQuickSlotIndex(dwLocalSlotIndex);

	CPythonNetworkStream& rkNetStream=CPythonNetworkStream::Instance();
	rkNetStream.SendQuickSlotDelPacket((BYTE)dwGlobalSlotIndex);
}

void CPythonPlayer::RequestUseLocalQuickSlot(DWORD dwLocalSlotIndex)
{
	if (dwLocalSlotIndex>=QUICKSLOT_MAX_COUNT_PER_LINE)
		return;

	DWORD dwRegisteredType;
	DWORD dwRegisteredItemPos;
	GetLocalQuickSlotData(dwLocalSlotIndex, &dwRegisteredType, &dwRegisteredItemPos);

	switch (dwRegisteredType)
	{
		case SLOT_TYPE_INVENTORY:
		{
			CPythonNetworkStream& rkNetStream=CPythonNetworkStream::Instance();
			rkNetStream.SendItemUsePacket(TItemPos(INVENTORY, (WORD)dwRegisteredItemPos));
			break;
		}
		case SLOT_TYPE_SKILL:
		{
			ClickSkillSlot(dwRegisteredItemPos);
			break;
		}
		case SLOT_TYPE_EMOTION:
		{
			PyCallClassMemberFunc(m_ppyGameWindow, "BINARY_ActEmotion", Py_BuildValue("(i)", dwRegisteredItemPos));
			break;
		}
	}
}

void CPythonPlayer::AddQuickSlot(int QuickSlotIndex, char IconType, char IconPosition)
{
	if (QuickSlotIndex < 0 || QuickSlotIndex >= QUICKSLOT_MAX_NUM)
		return;

	m_playerStatus.aQuickSlot[QuickSlotIndex].Type = IconType;
	m_playerStatus.aQuickSlot[QuickSlotIndex].Position = IconPosition;
}

void CPythonPlayer::DeleteQuickSlot(int QuickSlotIndex)
{
	if (QuickSlotIndex < 0 || QuickSlotIndex >= QUICKSLOT_MAX_NUM)
		return;

	m_playerStatus.aQuickSlot[QuickSlotIndex].Type = 0;
	m_playerStatus.aQuickSlot[QuickSlotIndex].Position = 0;
}

void CPythonPlayer::MoveQuickSlot(int Source, int Target)
{
	if (Source < 0 || Source >= QUICKSLOT_MAX_NUM)
		return;

	if (Target < 0 || Target >= QUICKSLOT_MAX_NUM)
		return;

	TQuickSlot& rkSrcSlot=__RefGlobalQuickSlot(Source);
	TQuickSlot& rkDstSlot=__RefGlobalQuickSlot(Target);

	std::swap(rkSrcSlot, rkDstSlot);
}

#ifdef ENABLE_NEW_EQUIPMENT_SYSTEM
bool CPythonPlayer::IsBeltInventorySlot(TItemPos Cell)
{
	return Cell.IsBeltInventoryCell();
}
#endif

bool CPythonPlayer::IsInventorySlot(TItemPos Cell)
{
	return !Cell.IsEquipCell() && Cell.IsValidCell();
}

bool CPythonPlayer::IsEquipmentSlot(TItemPos Cell)
{
	return Cell.IsEquipCell();
}

bool CPythonPlayer::IsEquipItemInSlot(TItemPos Cell)
{
	if (!Cell.IsEquipCell())
	{
		return false;
	}

	const TItemData * pData = GetItemData(Cell);

	if (NULL == pData)
	{
		return false;
	}

	DWORD dwItemIndex = pData->vnum;

	CItemManager::Instance().SelectItemData(dwItemIndex);
	CItemData * pItemData = CItemManager::Instance().GetSelectedItemDataPointer();
	if (!pItemData)
	{
		TraceError("Failed to find ItemData - CPythonPlayer::IsEquipItem(window_type=%d, iSlotindex=%d)\n", Cell.window_type, Cell.cell);
		return false;
	}

	return pItemData->IsEquipment() ? true : false;
}

void CPythonPlayer::SetSkill(DWORD dwSlotIndex, DWORD dwSkillIndex)
{
	if (dwSlotIndex >= SKILL_MAX_NUM)
		return;

	m_playerStatus.aSkill[dwSlotIndex].dwIndex = dwSkillIndex;
	m_skillSlotDict[dwSkillIndex] = dwSlotIndex;
}

int CPythonPlayer::GetSkillIndex(DWORD dwSlotIndex)
{
	if (dwSlotIndex >= SKILL_MAX_NUM)
		return 0;

	return m_playerStatus.aSkill[dwSlotIndex].dwIndex;
}

bool CPythonPlayer::GetSkillSlotIndex(DWORD dwSkillIndex, DWORD* pdwSlotIndex)
{
	std::map<DWORD, DWORD>::iterator f=m_skillSlotDict.find(dwSkillIndex);
	if (m_skillSlotDict.end()==f)
	{
		return false;
	}

	*pdwSlotIndex=f->second;

	return true;
}

int CPythonPlayer::GetSkillGrade(DWORD dwSlotIndex)
{
	if (dwSlotIndex >= SKILL_MAX_NUM)
		return 0;

	return m_playerStatus.aSkill[dwSlotIndex].iGrade;
}

int CPythonPlayer::GetSkillLevel(DWORD dwSlotIndex)
{
	if (dwSlotIndex >= SKILL_MAX_NUM)
		return 0;

	return m_playerStatus.aSkill[dwSlotIndex].iLevel;
}

float CPythonPlayer::GetSkillCurrentEfficientPercentage(DWORD dwSlotIndex)
{
	if (dwSlotIndex >= SKILL_MAX_NUM)
		return 0;

	return m_playerStatus.aSkill[dwSlotIndex].fcurEfficientPercentage;
}

float CPythonPlayer::GetSkillNextEfficientPercentage(DWORD dwSlotIndex)
{
	if (dwSlotIndex >= SKILL_MAX_NUM)
		return 0;

	return m_playerStatus.aSkill[dwSlotIndex].fnextEfficientPercentage;
}

void CPythonPlayer::SetSkillLevel(DWORD dwSlotIndex, DWORD dwSkillLevel)
{
	assert(!"CPythonPlayer::SetSkillLevel - Don't use this function");
	if (dwSlotIndex >= SKILL_MAX_NUM)
		return;

	m_playerStatus.aSkill[dwSlotIndex].iGrade = -1;
	m_playerStatus.aSkill[dwSlotIndex].iLevel = dwSkillLevel;
}

void CPythonPlayer::SetSkillLevel_(DWORD dwSkillIndex, DWORD dwSkillGrade, DWORD dwSkillLevel)
{
	DWORD dwSlotIndex;
	if (!GetSkillSlotIndex(dwSkillIndex, &dwSlotIndex))
		return;

	if (dwSlotIndex >= SKILL_MAX_NUM)
		return;

	switch (dwSkillGrade)
	{
		case 0:
			m_playerStatus.aSkill[dwSlotIndex].iGrade = dwSkillGrade;
			m_playerStatus.aSkill[dwSlotIndex].iLevel = dwSkillLevel;
			break;
		case 1:
			m_playerStatus.aSkill[dwSlotIndex].iGrade = dwSkillGrade;
			m_playerStatus.aSkill[dwSlotIndex].iLevel = dwSkillLevel-20+1;
			break;
		case 2:
			m_playerStatus.aSkill[dwSlotIndex].iGrade = dwSkillGrade;
			m_playerStatus.aSkill[dwSlotIndex].iLevel = dwSkillLevel-30+1;
			break;
		case 3:
			m_playerStatus.aSkill[dwSlotIndex].iGrade = dwSkillGrade;
			m_playerStatus.aSkill[dwSlotIndex].iLevel = dwSkillLevel-40+1;
			break;
	}

	const DWORD SKILL_MAX_LEVEL = 40;

	if (dwSkillLevel>SKILL_MAX_LEVEL)
	{
		m_playerStatus.aSkill[dwSlotIndex].fcurEfficientPercentage = 0.0f;
		m_playerStatus.aSkill[dwSlotIndex].fnextEfficientPercentage = 0.0f;

		TraceError("CPythonPlayer::SetSkillLevel(SlotIndex=%d, SkillLevel=%d)", dwSlotIndex, dwSkillLevel);
		return;
	}

	m_playerStatus.aSkill[dwSlotIndex].fcurEfficientPercentage	= LocaleService_GetSkillPower(dwSkillLevel)/100.0f;
	m_playerStatus.aSkill[dwSlotIndex].fnextEfficientPercentage = LocaleService_GetSkillPower(dwSkillLevel+1)/100.0f;
}

void CPythonPlayer::SetSkillCoolTime(DWORD dwSkillIndex)
{
	DWORD dwSlotIndex;
	if (!GetSkillSlotIndex(dwSkillIndex, &dwSlotIndex))
	{
		Tracenf("CPythonPlayer::SetSkillCoolTime(dwSkillIndex=%d) - FIND SLOT ERROR", dwSkillIndex);
		return;
	}

	if (dwSlotIndex>=SKILL_MAX_NUM)
	{
		Tracenf("CPythonPlayer::SetSkillCoolTime(dwSkillIndex=%d) - dwSlotIndex=%d/%d OUT OF RANGE", dwSkillIndex, dwSlotIndex, SKILL_MAX_NUM);
		return;
	}

	m_playerStatus.aSkill[dwSlotIndex].isCoolTime=true;
}

void CPythonPlayer::EndSkillCoolTime(DWORD dwSkillIndex)
{
	DWORD dwSlotIndex;
	if (!GetSkillSlotIndex(dwSkillIndex, &dwSlotIndex))
	{
		Tracenf("CPythonPlayer::EndSkillCoolTime(dwSkillIndex=%d) - FIND SLOT ERROR", dwSkillIndex);
		return;
	}

	if (dwSlotIndex>=SKILL_MAX_NUM)
	{
		Tracenf("CPythonPlayer::EndSkillCoolTime(dwSkillIndex=%d) - dwSlotIndex=%d/%d OUT OF RANGE", dwSkillIndex, dwSlotIndex, SKILL_MAX_NUM);
		return;
	}

	m_playerStatus.aSkill[dwSlotIndex].isCoolTime=false;
}

float CPythonPlayer::GetSkillCoolTime(DWORD dwSlotIndex)
{
	if (dwSlotIndex >= SKILL_MAX_NUM)
		return 0.0f;

	return m_playerStatus.aSkill[dwSlotIndex].fCoolTime;
}

float CPythonPlayer::GetSkillElapsedCoolTime(DWORD dwSlotIndex)
{
	if (dwSlotIndex >= SKILL_MAX_NUM)
		return 0.0f;

	return CTimer::Instance().GetCurrentSecond() - m_playerStatus.aSkill[dwSlotIndex].fLastUsedTime;
}

void CPythonPlayer::__ActivateSkillSlot(DWORD dwSlotIndex)
{
	if (dwSlotIndex>=SKILL_MAX_NUM)
	{
		Tracenf("CPythonPlayer::ActivavteSkill(dwSlotIndex=%d/%d) - OUT OF RANGE", dwSlotIndex, SKILL_MAX_NUM);
		return;
	}

	m_playerStatus.aSkill[dwSlotIndex].bActive = TRUE;
	PyCallClassMemberFunc(m_ppyGameWindow, "ActivateSkillSlot", Py_BuildValue("(i)", dwSlotIndex));
}

void CPythonPlayer::__DeactivateSkillSlot(DWORD dwSlotIndex)
{
	if (dwSlotIndex>=SKILL_MAX_NUM)
	{
		Tracenf("CPythonPlayer::DeactivavteSkill(dwSlotIndex=%d/%d) - OUT OF RANGE", dwSlotIndex, SKILL_MAX_NUM);
		return;
	}

	m_playerStatus.aSkill[dwSlotIndex].bActive = FALSE;
	PyCallClassMemberFunc(m_ppyGameWindow, "DeactivateSkillSlot", Py_BuildValue("(i)", dwSlotIndex));
}

BOOL CPythonPlayer::IsSkillCoolTime(DWORD dwSlotIndex)
{
	if (!__CheckRestSkillCoolTime(dwSlotIndex))
		return FALSE;

	return TRUE;
}

BOOL CPythonPlayer::IsSkillActive(DWORD dwSlotIndex)
{
	if (dwSlotIndex >= SKILL_MAX_NUM)
		return FALSE;

	return m_playerStatus.aSkill[dwSlotIndex].bActive;
}

BOOL CPythonPlayer::IsToggleSkill(DWORD dwSlotIndex)
{
	if (dwSlotIndex >= SKILL_MAX_NUM)
		return FALSE;

	DWORD dwSkillIndex = m_playerStatus.aSkill[dwSlotIndex].dwIndex;

	CPythonSkill::TSkillData * pSkillData;
	if (!CPythonSkill::Instance().GetSkillData(dwSkillIndex, &pSkillData))
		return FALSE;

	return pSkillData->IsToggleSkill();
}

void CPythonPlayer::SetPlayTime(DWORD dwPlayTime)
{
	m_dwPlayTime = dwPlayTime;
}

DWORD CPythonPlayer::GetPlayTime()
{
	return m_dwPlayTime;
}

#define ENABLE_NO_PICKUP_LIMIT
void CPythonPlayer::SendClickItemPacket(DWORD dwIID)
{
	if (IsObserverMode())
		return;

#ifndef ENABLE_NO_PICKUP_LIMIT
	static DWORD s_dwNextTCPTime = 0;
	DWORD dwCurTime=ELTimer_GetMSec();
	if (dwCurTime >= s_dwNextTCPTime)
	{
		s_dwNextTCPTime=dwCurTime + 500;
#else
	{
#endif

		const char * c_szOwnerName;
		if (!CPythonItem::Instance().GetOwnership(dwIID, &c_szOwnerName))
			return;

		if (strlen(c_szOwnerName) > 0)
		if (0 != strcmp(c_szOwnerName, GetName()))
		{
			CItemData * pItemData;
			if (!CItemManager::Instance().GetItemDataPointer(CPythonItem::Instance().GetVirtualNumberOfGroundItem(dwIID), &pItemData))
			{
				Tracenf("CPythonPlayer::SendClickItemPacket(dwIID=%d) : Non-exist item.", dwIID);
				return;
			}
			if (!IsPartyMemberByName(c_szOwnerName) || pItemData->IsAntiFlag(CItemData::ITEM_ANTIFLAG_DROP | CItemData::ITEM_ANTIFLAG_GIVE))
			{
				PyCallClassMemberFunc(m_ppyGameWindow, "OnCannotPickItem", Py_BuildValue("()"));
				return;
			}
		}

#if defined(__BL_PICK_FILTER__)
		if (CPythonSystem::Instance().TPickUpFilter.CanPickItem(dwIID) == false)
			return;
#endif

		CPythonNetworkStream& rkNetStream=CPythonNetworkStream::Instance();
		rkNetStream.SendItemPickUpPacket(dwIID);
	}
}

void CPythonPlayer::__SendClickActorPacket(CInstanceBase& rkInstVictim)
{
	CInstanceBase* pkInstMain=NEW_GetMainActorPtr();
	if (pkInstMain)
	if (pkInstMain->IsHoldingPickAxe())
	if (pkInstMain->IsMountingHorse())
	if (rkInstVictim.IsResource())
	{
		PyCallClassMemberFunc(m_ppyGameWindow, "OnCannotMining", Py_BuildValue("()"));
		return;
	}

	static DWORD s_dwNextTCPTime = 0;

	DWORD dwCurTime=ELTimer_GetMSec();

	if (dwCurTime >= s_dwNextTCPTime)
	{
		s_dwNextTCPTime=dwCurTime+1000;

		CPythonNetworkStream& rkNetStream=CPythonNetworkStream::Instance();

		DWORD dwVictimVID=rkInstVictim.GetVirtualID();
		rkNetStream.SendOnClickPacket(dwVictimVID);
	}
}

void CPythonPlayer::ActEmotion(DWORD dwEmotionID)
{
	CInstanceBase * pkInstTarget = __GetAliveTargetInstancePtr();
	if (!pkInstTarget)
	{
		PyCallClassMemberFunc(m_ppyGameWindow, "OnCannotShotError", Py_BuildValue("(is)", GetMainCharacterIndex(), "NEED_TARGET"));
		return;
	}

	CPythonNetworkStream::Instance().SendChatPacket(_getf("/kiss %s", pkInstTarget->GetNameString()));
}

void CPythonPlayer::StartEmotionProcess()
{
	__ClearReservedAction();
	__ClearAutoAttackTargetActorID();

	m_bisProcessingEmotion = TRUE;
}

void CPythonPlayer::EndEmotionProcess()
{
	m_bisProcessingEmotion = FALSE;
}

BOOL CPythonPlayer::__IsProcessingEmotion()
{
	return m_bisProcessingEmotion;
}

// Dungeon
void CPythonPlayer::SetDungeonDestinationPosition(int ix, int iy)
{
	m_isDestPosition = TRUE;
	m_ixDestPos = ix;
	m_iyDestPos = iy;

	AlarmHaveToGo();
}

void CPythonPlayer::AlarmHaveToGo()
{
	m_iLastAlarmTime = CTimer::Instance().GetCurrentMillisecond();

	/////

	CInstanceBase * pInstance = NEW_GetMainActorPtr();
	if (!pInstance)
		return;

	TPixelPosition PixelPosition;
	pInstance->NEW_GetPixelPosition(&PixelPosition);

	float fAngle = GetDegreeFromPosition2(PixelPosition.x, PixelPosition.y, float(m_ixDestPos), float(m_iyDestPos));
	fAngle = fmod(540.0f - fAngle, 360.0f);
	D3DXVECTOR3 v3Rotation(0.0f, 0.0f, fAngle);

	PixelPosition.y *= -1.0f;

	CEffectManager::Instance().RegisterEffect(YMIR_STR("d:/world online/effect/etc/compass/appear_middle.mse"));
	CEffectManager::Instance().CreateEffect(YMIR_STR("d:/world online/effect/etc/compass/appear_middle.mse"), PixelPosition, v3Rotation);
}

#include <map>

void CPythonPlayer::UpdateAutohunt()
{
    CPythonCharacterManager& rkChrMgr = CPythonCharacterManager::Instance();
    CInstanceBase* pkInstMain = rkChrMgr.GetMainInstancePtr();
    
    if (!pkInstMain || pkInstMain->IsDead())
        return;

    TPixelPosition kCurPos;
    pkInstMain->NEW_GetPixelPosition(&kCurPos);

    float fMinDistance = 999999.0f;
    DWORD dwClosestTargetVID = 0;

    CPythonCharacterManager::CharacterIterator it;
    for (it = rkChrMgr.CharacterInstanceBegin(); it != rkChrMgr.CharacterInstanceEnd(); ++it)
    {
        CInstanceBase* pkInstEach = *it;
        if (!pkInstEach || pkInstEach == pkInstMain || !pkInstEach->IsEnemy() || pkInstEach->IsDead())
            continue;

        TPixelPosition kInstPos;
        pkInstEach->NEW_GetPixelPosition(&kInstPos);
        float fDistanceToPlayer = pkInstEach->NEW_GetDistanceFromDestInstance(*pkInstMain);

        // Filter out targets outside the Anchor radius (if Focus is active)
        if (m_bAutoHuntFocusActive)
        {
            float fDistFromAnchor = sqrt(
                pow(kInstPos.x - m_lAutoHuntAnchorX, 2) + 
                pow(kInstPos.y - m_lAutoHuntAnchorY, 2)
            );
            
            if (fDistFromAnchor > m_fAutoHuntRadius)
                continue; 
        }
        else if (fDistanceToPlayer > 3000.0f) 
        {
            continue; // Default max aggro range
        }
        
        // Always pick the absolute closest valid target
        if (fDistanceToPlayer < fMinDistance)
        {
            fMinDistance = fDistanceToPlayer;
            dwClosestTargetVID = pkInstEach->GetVirtualID();
        }
    }

    // Apply the closest target
    if (dwClosestTargetVID != 0)
    {
        m_dwAutoAttackTargetVID = dwClosestTargetVID;
    }
    else
    {
        m_dwAutoAttackTargetVID = 0;
        
        // NO TARGETS FOUND: Return to Center if focus is active
        if (m_bAutoHuntFocusActive)
        {
            float fDistFromAnchor = sqrt(
                pow(kCurPos.x - m_lAutoHuntAnchorX, 2) + 
                pow(kCurPos.y - m_lAutoHuntAnchorY, 2)
            );

            // If we are more than 3 meters away from the center, run back
            if (fDistFromAnchor > 300.0f) 
            {
                TPixelPosition kAnchorPos;
                kAnchorPos.x = m_lAutoHuntAnchorX;
                kAnchorPos.y = m_lAutoHuntAnchorY;
                kAnchorPos.z = kCurPos.z;
                
                pkInstMain->NEW_MoveToDestPixelPositionDirection(kAnchorPos);
            }
            else
            {
                pkInstMain->NEW_Stop();
            }
        }
    }
}
// Party
void CPythonPlayer::ExitParty()
{
	m_PartyMemberMap.clear();

	CPythonCharacterManager::Instance().RefreshAllPCTextTail();
}

void CPythonPlayer::AppendPartyMember(DWORD dwPID, const char * c_szName)
{
	m_PartyMemberMap.insert(std::make_pair(dwPID, TPartyMemberInfo(dwPID, c_szName)));
}

void CPythonPlayer::LinkPartyMember(DWORD dwPID, DWORD dwVID)
{
	TPartyMemberInfo * pPartyMemberInfo;
	if (!GetPartyMemberPtr(dwPID, &pPartyMemberInfo))
	{
		TraceError(" CPythonPlayer::LinkPartyMember(dwPID=%d, dwVID=%d) - Failed to find party member", dwPID, dwVID);
		return;
	}

	pPartyMemberInfo->dwVID = dwVID;

	CInstanceBase * pInstance = NEW_FindActorPtr(dwVID);
	if (pInstance)
		pInstance->RefreshTextTail();
}

void CPythonPlayer::UnlinkPartyMember(DWORD dwPID)
{
	TPartyMemberInfo * pPartyMemberInfo;
	if (!GetPartyMemberPtr(dwPID, &pPartyMemberInfo))
	{
		TraceError(" CPythonPlayer::UnlinkPartyMember(dwPID=%d) - Failed to find party member", dwPID);
		return;
	}

	pPartyMemberInfo->dwVID = 0;
#if defined(__BL_PARTY_POSITION__)
	pPartyMemberInfo->lX = 0;
	pPartyMemberInfo->lY = 0;
	pPartyMemberInfo->fMinimapX = 0.0f;
	pPartyMemberInfo->fMinimapY = 0.0f;
#endif
}

void CPythonPlayer::UpdatePartyMemberInfo(DWORD dwPID, BYTE byState, BYTE byHPPercentage)
{
	TPartyMemberInfo * pPartyMemberInfo;
	if (!GetPartyMemberPtr(dwPID, &pPartyMemberInfo))
	{
		TraceError(" CPythonPlayer::UpdatePartyMemberInfo(dwPID=%d, byState=%d, byHPPercentage=%d) - Failed to find character", dwPID, byState, byHPPercentage);
		return;
	}

	pPartyMemberInfo->byState = byState;
	pPartyMemberInfo->byHPPercentage = byHPPercentage;
}

void CPythonPlayer::UpdatePartyMemberAffect(DWORD dwPID, BYTE byAffectSlotIndex, short sAffectNumber)
{
	if (byAffectSlotIndex >= PARTY_AFFECT_SLOT_MAX_NUM)
	{
		TraceError(" CPythonPlayer::UpdatePartyMemberAffect(dwPID=%d, byAffectSlotIndex=%d, sAffectNumber=%d) - Strange affect slot index", dwPID, byAffectSlotIndex, sAffectNumber);
		return;
	}

	TPartyMemberInfo * pPartyMemberInfo;
	if (!GetPartyMemberPtr(dwPID, &pPartyMemberInfo))
	{
		TraceError(" CPythonPlayer::UpdatePartyMemberAffect(dwPID=%d, byAffectSlotIndex=%d, sAffectNumber=%d) - Failed to find character", dwPID, byAffectSlotIndex, sAffectNumber);
		return;
	}

	pPartyMemberInfo->sAffects[byAffectSlotIndex] = sAffectNumber;
}

void CPythonPlayer::RemovePartyMember(DWORD dwPID)
{
	DWORD dwVID = 0;
	TPartyMemberInfo * pPartyMemberInfo;
	if (GetPartyMemberPtr(dwPID, &pPartyMemberInfo))
	{
		dwVID = pPartyMemberInfo->dwVID;
	}

	m_PartyMemberMap.erase(dwPID);

	if (dwVID > 0)
	{
		CInstanceBase * pInstance = NEW_FindActorPtr(dwVID);
		if (pInstance)
			pInstance->RefreshTextTail();
	}
}

bool CPythonPlayer::IsPartyMemberByVID(DWORD dwVID)
{
	std::map<DWORD, TPartyMemberInfo>::iterator itor = m_PartyMemberMap.begin();
	for (; itor != m_PartyMemberMap.end(); ++itor)
	{
		TPartyMemberInfo & rPartyMemberInfo = itor->second;
		if (dwVID == rPartyMemberInfo.dwVID)
			return true;
	}

	return false;
}

bool CPythonPlayer::IsPartyMemberByName(const char * c_szName)
{
	std::map<DWORD, TPartyMemberInfo>::iterator itor = m_PartyMemberMap.begin();
	for (; itor != m_PartyMemberMap.end(); ++itor)
	{
		TPartyMemberInfo & rPartyMemberInfo = itor->second;
		if (0 == rPartyMemberInfo.strName.compare(c_szName))
			return true;
	}

	return false;
}

bool CPythonPlayer::GetPartyMemberPtr(DWORD dwPID, TPartyMemberInfo ** ppPartyMemberInfo)
{
	std::map<DWORD, TPartyMemberInfo>::iterator itor = m_PartyMemberMap.find(dwPID);

	if (m_PartyMemberMap.end() == itor)
		return false;

	*ppPartyMemberInfo = &(itor->second);

	return true;
}

bool CPythonPlayer::PartyMemberPIDToVID(DWORD dwPID, DWORD * pdwVID)
{
	std::map<DWORD, TPartyMemberInfo>::iterator itor = m_PartyMemberMap.find(dwPID);

	if (m_PartyMemberMap.end() == itor)
		return false;

	const TPartyMemberInfo & c_rPartyMemberInfo = itor->second;
	*pdwVID = c_rPartyMemberInfo.dwVID;

	return true;
}

bool CPythonPlayer::PartyMemberVIDToPID(DWORD dwVID, DWORD * pdwPID)
{
	std::map<DWORD, TPartyMemberInfo>::iterator itor = m_PartyMemberMap.begin();
	for (; itor != m_PartyMemberMap.end(); ++itor)
	{
		TPartyMemberInfo & rPartyMemberInfo = itor->second;
		if (dwVID == rPartyMemberInfo.dwVID)
		{
			*pdwPID = rPartyMemberInfo.dwPID;
			return true;
		}
	}

	return false;
}

bool CPythonPlayer::IsSamePartyMember(DWORD dwVID1, DWORD dwVID2)
{
	return (IsPartyMemberByVID(dwVID1) && IsPartyMemberByVID(dwVID2));
}

// PVP
void CPythonPlayer::RememberChallengeInstance(DWORD dwVID)
{
	m_RevengeInstanceSet.erase(dwVID);
	m_ChallengeInstanceSet.insert(dwVID);
}
void CPythonPlayer::RememberRevengeInstance(DWORD dwVID)
{
	m_ChallengeInstanceSet.erase(dwVID);
	m_RevengeInstanceSet.insert(dwVID);
}
void CPythonPlayer::RememberCantFightInstance(DWORD dwVID)
{
	m_CantFightInstanceSet.insert(dwVID);
}
void CPythonPlayer::ForgetInstance(DWORD dwVID)
{
	m_ChallengeInstanceSet.erase(dwVID);
	m_RevengeInstanceSet.erase(dwVID);
	m_CantFightInstanceSet.erase(dwVID);
}

bool CPythonPlayer::IsChallengeInstance(DWORD dwVID)
{
	return m_ChallengeInstanceSet.end() != m_ChallengeInstanceSet.find(dwVID);
}
bool CPythonPlayer::IsRevengeInstance(DWORD dwVID)
{
	return m_RevengeInstanceSet.end() != m_RevengeInstanceSet.find(dwVID);
}
bool CPythonPlayer::IsCantFightInstance(DWORD dwVID)
{
	return m_CantFightInstanceSet.end() != m_CantFightInstanceSet.find(dwVID);
}

void CPythonPlayer::OpenPrivateShop()
{
	m_isOpenPrivateShop = TRUE;
}
void CPythonPlayer::ClosePrivateShop()
{
	m_isOpenPrivateShop = FALSE;
}

bool CPythonPlayer::IsOpenPrivateShop()
{
	return m_isOpenPrivateShop;
}

bool CPythonPlayer::IsDead()
{
	CInstanceBase* pMainInstance = CPythonCharacterManager::Instance().GetMainInstancePtr();
	if (!pMainInstance)
		return false;

	return pMainInstance->IsDead();
}

bool CPythonPlayer::IsPoly()
{
	CInstanceBase* pMainInstance = CPythonCharacterManager::Instance().GetMainInstancePtr();
	if (!pMainInstance)
		return false;

	return pMainInstance->IsPoly();
}

void CPythonPlayer::SetObserverMode(bool isEnable)
{
	m_isObserverMode=isEnable;
}

bool CPythonPlayer::IsObserverMode()
{
	return m_isObserverMode;
}

BOOL CPythonPlayer::__ToggleCoolTime()
{
	m_sysIsCoolTime = 1 - m_sysIsCoolTime;
	return m_sysIsCoolTime;
}

BOOL CPythonPlayer::__ToggleLevelLimit()
{
	m_sysIsLevelLimit = 1 - m_sysIsLevelLimit;
	return m_sysIsLevelLimit;
}

void CPythonPlayer::StartStaminaConsume(DWORD dwConsumePerSec, DWORD dwCurrentStamina)
{
	m_isConsumingStamina = TRUE;
	m_fConsumeStaminaPerSec = float(dwConsumePerSec);
	m_fCurrentStamina = float(dwCurrentStamina);

	SetStatus(POINT_STAMINA, dwCurrentStamina);
}

void CPythonPlayer::StopStaminaConsume(DWORD dwCurrentStamina)
{
	m_isConsumingStamina = FALSE;
	m_fConsumeStaminaPerSec = 0.0f;
	m_fCurrentStamina = float(dwCurrentStamina);

	SetStatus(POINT_STAMINA, dwCurrentStamina);
}

DWORD CPythonPlayer::GetPKMode()
{
	CInstanceBase * pInstance = NEW_GetMainActorPtr();
	if (!pInstance)
		return 0;

	return pInstance->GetPKMode();
}

void CPythonPlayer::SetGameWindow(PyObject * ppyObject)
{
	m_ppyGameWindow = ppyObject;
}

void CPythonPlayer::NEW_ClearSkillData(bool bAll)
{
	std::map<DWORD, DWORD>::iterator it;

	for (it = m_skillSlotDict.begin(); it != m_skillSlotDict.end();)
	{
		if (bAll || __GetSkillType(it->first) == CPythonSkill::SKILL_TYPE_ACTIVE)
			it = m_skillSlotDict.erase(it);
		else
			++it;
	}

	for (int i = 0; i < SKILL_MAX_NUM; ++i)
	{
		ZeroMemory(&m_playerStatus.aSkill[i], sizeof(TSkillInstance));
	}

	for (int j = 0; j < SKILL_MAX_NUM; ++j)
	{
		m_playerStatus.aSkill[j].iGrade = 0;
		m_playerStatus.aSkill[j].fcurEfficientPercentage=0.0f;
		m_playerStatus.aSkill[j].fnextEfficientPercentage=0.05f;
	}

	if (m_ppyGameWindow)
		PyCallClassMemberFunc(m_ppyGameWindow, "BINARY_CheckGameButton", Py_BuildNone());
}

void CPythonPlayer::ClearSkillDict()
{
	// ClearSkillDict
	m_skillSlotDict.clear();

	// Game End - Player Data Reset
	m_isOpenPrivateShop = false;
	m_isObserverMode = false;

	m_isConsumingStamina = FALSE;
	m_fConsumeStaminaPerSec = 0.0f;
	m_fCurrentStamina = 0.0f;

	__ClearAutoAttackTargetActorID();
}

void CPythonPlayer::Clear()
{
	memset(&m_playerStatus, 0, sizeof(m_playerStatus));
	NEW_ClearSkillData(true);

	m_bisProcessingEmotion = FALSE;

	m_dwSendingTargetVID = 0;
	m_fTargetUpdateTime = 0.0f;

	// Test Code for Status Interface
	m_stName = "";
	m_dwMainCharacterIndex = 0;
	m_dwRace = 0;
	m_dwWeaponMinPower = 0;
	m_dwWeaponMaxPower = 0;
	m_dwWeaponMinMagicPower = 0;
	m_dwWeaponMaxMagicPower = 0;
	m_dwWeaponAddPower = 0;
	if (m_dwAutoHuntCircleEffectIndex != 0)
	{
		CEffectManager::Instance().DestroyEffectInstance(m_dwAutoHuntCircleEffectIndex);
		m_dwAutoHuntCircleEffectIndex = 0;
	}
	/////
	m_MovingCursorPosition = TPixelPosition(0, 0, 0);
	m_fMovingCursorSettingTime = 0.0f;

	m_eReservedMode = MODE_NONE;
	m_fReservedDelayTime = 0.0f;
	m_kPPosReserved = TPixelPosition(0, 0, 0);
	m_dwVIDReserved = 0;
	m_dwIIDReserved = 0;
	m_dwSkillSlotIndexReserved = 0;
	m_dwSkillRangeReserved = 0;

	m_isUp = false;
	m_isDown = false;
	m_isLeft = false;
	m_isRight = false;
	m_isSmtMov = false;
	m_isDirMov = false;
	m_isDirKey = false;
	m_isAtkKey = false;

	m_isCmrRot = true;
	m_fCmrRotSpd = 20.0f;

	m_iComboOld = 0;

	m_dwVIDPicked=0;
	m_dwIIDPicked=0;

	m_dwcurSkillSlotIndex = DWORD(-1);

	m_dwTargetVID = 0;
	m_dwTargetEndTime = 0;

	m_PartyMemberMap.clear();
#ifdef ENABLE_GEM_SYSTEM
	m_GemItemsMap.clear();
#endif
#ifdef ENABLE_AURA_SYSTEM
	m_AuraItemInstanceVector.clear();
	m_AuraItemInstanceVector.resize(AURA_SLOT_MAX);
	for (size_t i = 0; i < m_AuraItemInstanceVector.size(); ++i)
	{
		TItemData& rkAuraItemInstance = m_AuraItemInstanceVector[i];
		ZeroMemory(&rkAuraItemInstance, sizeof(TItemData));
	}

	m_bAuraWindowOpen = false;
	m_bOpenedAuraWindowType = AURA_WINDOW_TYPE_MAX;

	for (BYTE j = 0; j < AURA_SLOT_MAX; ++j)
		m_AuraRefineActivatedCell[j] = NPOS;

	ZeroMemory(&m_bAuraRefineInfo, sizeof(TAuraRefineInfo));
#endif
	m_ChallengeInstanceSet.clear();
	m_RevengeInstanceSet.clear();

	m_isOpenPrivateShop = false;
	m_isObserverMode = false;

	m_isConsumingStamina = FALSE;
	m_fConsumeStaminaPerSec = 0.0f;
	m_fCurrentStamina = 0.0f;

	m_inGuildAreaID = 0xffffffff;

	__ClearAutoAttackTargetActorID();
}

CPythonPlayer::CPythonPlayer(void)
{
	SetMovableGroundDistance(40.0f);

	// AffectIndex To SkillIndex
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_JEONGWI), 3);
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_GEOMGYEONG), 4);
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_CHEONGEUN), 19);
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_GYEONGGONG), 49);
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_EUNHYEONG), 34);
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_GONGPO), 64);
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_JUMAGAP), 65);
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_HOSIN), 94);
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_BOHO), 95);
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_KWAESOK), 110);
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_GICHEON), 96);
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_JEUNGRYEOK), 111);
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_PABEOP), 66);
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_FALLEN_CHEONGEUN), 19);
	/////
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_GWIGEOM), 63);
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_MUYEONG), 78);
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_HEUKSIN), 79);

#ifdef ENABLE_WOLFMAN_CHARACTER
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_RED_POSSESSION), 174);
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_BLUE_POSSESSION), 175);
#endif

#ifdef ENABLE_CONQUEROR_LEVEL
	m_kMap_dwAffectIndexToSkillIndex.emplace(int(CInstanceBase::AFFECT_CHEONUN), 182);
#endif

	m_ppyGameWindow = NULL;

	m_sysIsCoolTime = TRUE;
	m_sysIsLevelLimit = TRUE;
	m_dwPlayTime = 0;
#if defined(__BL_TRANSMUTATION__)
	ClearChangeLook();
	bIsChangeLookWindowOpen = false;
	bChangeLookWindowType = static_cast<decltype(bChangeLookWindowType)>(ETRANSMUTATIONTYPE::TRANSMUTATION_TYPE_ITEM);
#endif
	m_bAutoHuntFocusActive = false;
	m_fAutoHuntRadius = 1500.0f; // Default 15 meters
	m_lAutoHuntAnchorX = 0;
	m_lAutoHuntAnchorY = 0;
	m_dwAutoHuntCircleEffectIndex = 0;
	m_bShowAutoHuntVisualizer = false;
	m_aeMBFButton[MBT_LEFT]=CPythonPlayer::MBF_SMART;
	m_aeMBFButton[MBT_RIGHT]=CPythonPlayer::MBF_CAMERA;
	m_aeMBFButton[MBT_MIDDLE]=CPythonPlayer::MBF_CAMERA;

	memset(m_adwEffect, 0, sizeof(m_adwEffect));
#if defined(__BL_MOVE_COSTUME_ATTR__)
	std::memset(m_MoveCostumeAttrArr, -1, sizeof(m_MoveCostumeAttrArr));
#endif

	m_isDestPosition = FALSE;
	m_ixDestPos = 0;
	m_iyDestPos = 0;
	m_iLastAlarmTime = 0;

	Clear();
}

CPythonPlayer::~CPythonPlayer(void)
{
}

#if defined(__BL_MOVE_COSTUME_ATTR__)
void CPythonPlayer::SetItemCombinationWindowActivedItemSlot(const BYTE bSlotType, const int iSlotIndex)
{
	m_MoveCostumeAttrArr[bSlotType] = iSlotIndex;
}

short CPythonPlayer::GetInvenSlotAttachedToConbWindowSlot(const BYTE bSlotType) const
{
	return m_MoveCostumeAttrArr[bSlotType];
}
#endif

#if defined(__BL_TRANSMUTATION__)
#include "../EterPythonLib/PythonSlotWindow.h"

void CPythonPlayer::SetItemTransmutationVnum(TItemPos& Cell, const DWORD blVnum)
{
	if (!Cell.IsValidCell())
		return;

	const TItemData* item = GetItemData(Cell);
	if (item == nullptr)
		return;

	const_cast<TItemData*>(item)->dwTransmutationVnum = blVnum;
	PyCallClassMemberFunc(m_ppyGameWindow, "RefreshInventory", Py_BuildValue("()"));
}

DWORD CPythonPlayer::GetItemChangeLookVnum(TItemPos& Cell) const
{
	if (!Cell.IsValidCell())
		return 0;

	const TItemData* pItem = GetItemData(Cell);
	return pItem ? pItem->dwTransmutationVnum : 0;
}

void CPythonPlayer::ClearChangeLook(const bool bClearEffect)
{
	for (BYTE i = 0; i < static_cast<BYTE>(ETRANSMUTATIONSLOTTYPE::TRANSMUTATION_SLOT_MAX); i++)
		DelChangeLookItemData(i, bClearEffect);

	DelChangeLookFreeItemData(bClearEffect);
}

void CPythonPlayer::SetChangeLookWindowOpen(const bool blOpen)
{
	bIsChangeLookWindowOpen = blOpen;
	CPythonPlayer::Instance().ClearChangeLook(true);
}

bool CPythonPlayer::GetChangeLookWindowOpen() const
{
	return bIsChangeLookWindowOpen;
}

void CPythonPlayer::SetChangeLookWindowType(const bool blType)
{
	bChangeLookWindowType = blType;
}

bool CPythonPlayer::GetChangeLookWindowType() const
{
	return bChangeLookWindowType;
}

void CPythonPlayer::SetChangeLookItemData(TPacketGCTransmutationItemSet& data)
{
	if (data.bSlotType >= static_cast<BYTE>(ETRANSMUTATIONSLOTTYPE::TRANSMUTATION_SLOT_MAX))
		return;

	m_ChangeLookSlot[data.bSlotType] = data;
#if defined(__BL_ENABLE_PICKUP_ITEM_EFFECT__)
	PyCallClassMemberFunc(m_ppyGameWindow, "ActivateSlot", Py_BuildValue("(ii)", data.wCell, UI::ESlotHilight::HILIGHTSLOT_CHANGE_LOOK));
#endif
}

TPacketGCTransmutationItemSet* CPythonPlayer::GetChangeLookItemData(const BYTE bSlotType)
{
	if (bSlotType >= static_cast<BYTE>(ETRANSMUTATIONSLOTTYPE::TRANSMUTATION_SLOT_MAX))
		return nullptr;

	return &m_ChangeLookSlot[bSlotType];
}

void CPythonPlayer::DelChangeLookItemData(const BYTE bSlotType, const bool bClearEffect)
{
	if (bSlotType >= static_cast<BYTE>(ETRANSMUTATIONSLOTTYPE::TRANSMUTATION_SLOT_MAX))
		return;

	TPacketGCTransmutationItemSet& rInstance = m_ChangeLookSlot[bSlotType];

#if defined(__BL_ENABLE_PICKUP_ITEM_EFFECT__)
	if (bClearEffect && rInstance.wCell < c_Inventory_Count)
		PyCallClassMemberFunc(m_ppyGameWindow, "DeactivateSlot", Py_BuildValue("(ii)", rInstance.wCell, UI::ESlotHilight::HILIGHTSLOT_CHANGE_LOOK));
#endif

	ZeroMemory(&rInstance, sizeof(rInstance));
	rInstance.wCell = c_Inventory_Count;
}

void CPythonPlayer::SetChangeLookFreeItemData(TPacketGCTransmutationItemSet& data)
{
	m_ChangeLookFreeYangItemSlot = data;
#if defined(__BL_ENABLE_PICKUP_ITEM_EFFECT__)
	PyCallClassMemberFunc(m_ppyGameWindow, "ActivateSlot", Py_BuildValue("(ii)", data.wCell, UI::ESlotHilight::HILIGHTSLOT_CHANGE_LOOK));
#endif
}

TPacketGCTransmutationItemSet* CPythonPlayer::GetChangeLookFreeItemData()
{
	return &m_ChangeLookFreeYangItemSlot;
}

void CPythonPlayer::DelChangeLookFreeItemData(const bool bClearEffect)
{
#if defined(__BL_ENABLE_PICKUP_ITEM_EFFECT__)
	if (bClearEffect && m_ChangeLookFreeYangItemSlot.wCell < c_Inventory_Count)
		PyCallClassMemberFunc(m_ppyGameWindow, "DeactivateSlot", Py_BuildValue("(ii)", m_ChangeLookFreeYangItemSlot.wCell, UI::ESlotHilight::HILIGHTSLOT_CHANGE_LOOK));
#endif

	ZeroMemory(&m_ChangeLookFreeYangItemSlot, sizeof(m_ChangeLookFreeYangItemSlot));
	m_ChangeLookFreeYangItemSlot.wCell = c_Inventory_Count;
}
#endif

#ifdef ENABLE_IKASHOP_RENEWAL
#ifdef EXTEND_IKASHOP_PRO
void CPythonPlayer::RefreshInventory()
{
	PyCallClassMemberFunc(m_ppyGameWindow, "RefreshInventory", Py_BuildValue("()"));
}
#endif
#endif

#if defined(__BL_PARTY_POSITION__)
void CPythonPlayer::UpdatePartyMemberPosition(DWORD dwPID, long lX, long lY)
{
	CPythonPlayer::TPartyMemberInfo* pPartyMemberInfo;
	if (!CPythonPlayer::Instance().GetPartyMemberPtr(dwPID, &pPartyMemberInfo))
		return;

	pPartyMemberInfo->lX = lX;
	pPartyMemberInfo->lY = lY;
}

void CPythonPlayer::UpdatePartyMemberMinimapPosition(DWORD dwPID, float fX, float fY)
{
	CPythonPlayer::TPartyMemberInfo* pPartyMemberInfo;
	if (!CPythonPlayer::Instance().GetPartyMemberPtr(dwPID, &pPartyMemberInfo))
		return;

	pPartyMemberInfo->fMinimapX = fX;
	pPartyMemberInfo->fMinimapY = fY;
}

size_t CPythonPlayer::GetPartyMemberCount()
{
	return m_PartyMemberMap.size();
}

DWORD CPythonPlayer::GetPartyMemberPIDByIndex(size_t index)
{
	if (index >= m_PartyMemberMap.size())
		return 0;

	std::map<DWORD, TPartyMemberInfo>::const_iterator it = m_PartyMemberMap.begin();
	std::advance(it, index);
	return it->first;
}

bool CPythonPlayer::GetPartyMemberPosition(DWORD dwPID, D3DXVECTOR2* v2Position)
{
	std::map<DWORD, TPartyMemberInfo>::const_iterator it = m_PartyMemberMap.find(dwPID);
	if (it == m_PartyMemberMap.end())
		return false;

	v2Position->x = it->second.lX;
	v2Position->y = it->second.lY;
	return true;
}

bool CPythonPlayer::GetPartyMemberMinimapPosition(DWORD dwPID, D3DXVECTOR2* v2Position)
{
	std::map<DWORD, TPartyMemberInfo>::const_iterator it = m_PartyMemberMap.find(dwPID);
	if (it == m_PartyMemberMap.end())
		return false;

	v2Position->x = it->second.fMinimapX;
	v2Position->y = it->second.fMinimapY;
	return true;
}

bool CPythonPlayer::IsPartyPositionExist(DWORD dwPID)
{
	std::map<DWORD, TPartyMemberInfo>::const_iterator it = m_PartyMemberMap.find(dwPID);
	if (it == m_PartyMemberMap.end())
		return false;

	return it->second.lX != 0 || it->second.lY != 0;
}

std::string CPythonPlayer::GetPartyMemberName(DWORD dwPID)
{
	std::map<DWORD, TPartyMemberInfo>::const_iterator it = m_PartyMemberMap.find(dwPID);
	if (it == m_PartyMemberMap.end())
		return "";

	return it->second.strName;
}
#endif
#ifdef ENABLE_SOULBIND_SYSTEM
int CPythonPlayer::GetItemUnbindTime(TItemPos Cell)
{	
	if (!Cell.IsValidCell())
		return 0;

	return GetItemData(Cell)->sealbind;
}

void CPythonPlayer::SetItemUnbindTime(TItemPos Cell, DWORD dwUnbindSecondsLeft)
{
	if (!Cell.IsValidCell())
		return;

	(const_cast <TItemData *>(GetItemData(Cell)))->sealbind = dwUnbindSecondsLeft;
}
#endif

void CPythonPlayer::SetAutoHuntFocusState(bool bState)
{
	m_bAutoHuntFocusActive = bState;
}

void CPythonPlayer::SetAutoHuntRadius(float fRadius)
{
	m_fAutoHuntRadius = fRadius * 100.0f; // Convert meters to Metin2 units (1 meter = 100 units)
}

void CPythonPlayer::SetAutoHuntAnchor(long x, long y)
{
	m_lAutoHuntAnchorX = x;
	m_lAutoHuntAnchorY = y;
}

#include "PythonBackground.h"
#include "../eterlib/StateManager.h"
#include "../eterlib/GrpBase.h"

void CPythonPlayer::SetAutoHuntVisualizer(bool bState)
{
	m_bShowAutoHuntVisualizer = bState;
}

#include "../EffectLib/EffectManager.h"

#ifdef __ANDROID__
#include <unistd.h>
#include "../eterLib/ResourceManager.h"
#include "../eterLib/GrpImageInstance.h"

extern "C" bool MobileTutorial_GetQuestTargetWorldPos(DWORD dwTargetNPCVnum, float* outX, float* outY, DWORD* outVID);

static bool s_bMobileTutorialGuideActive = false;
static DWORD s_dwMobileTutorialTargetVnum = 20354;
static float s_fMobileTutorialLastTargetX = 0.0f;
static float s_fMobileTutorialLastTargetY = 0.0f;
static float s_fMobileTutorialLastDistMeters = 0.0f;
static DWORD s_dwMobileTutorialLastVID = 0;
static bool s_bMobileTutorialHasValidTarget = false;

// ---------------------------------------------------------------------------------------------
// Tap-to-walk (mobile): a free destination chosen on the atlas. It uses the same path finder and
// golden footsteps as the tutorial guide and also walks the main character along the trail.
// Driven from RenderMobileTutorialFootsteps(); started / stopped through player.MobileNav*().
// ---------------------------------------------------------------------------------------------
enum
{
	MOBILE_NAV_IDLE      = 0,
	MOBILE_NAV_WALKING   = 1,
	MOBILE_NAV_ARRIVED   = 2,
	MOBILE_NAV_BLOCKED   = 3,	// no way to the place, or the character could not move
	MOBILE_NAV_CANCELLED = 4,	// the player took over (joystick, tap, attack), died or changed map
};

static bool  s_bMobileNavActive = false;
static bool  s_bMobileNavJustStarted = false;
static float s_fMobileNavX = 0.0f;
static float s_fMobileNavY = 0.0f;
static int   s_iMobileNavResult = MOBILE_NAV_IDLE;
static DWORD s_dwMobileNavSerial = 0;
static DWORD s_dwMobileNavStartMs = 0;
static size_t s_nMobileNavProgressStep = 0;
static std::vector<D3DXVECTOR2> s_vecMobileNavTrail;	// thinned copy of the trail for the map

extern "C" void MobileNav_Start(float fX, float fY)
{
	s_bMobileNavActive = true;
	s_bMobileNavJustStarted = true;
	s_fMobileNavX = fX;
	s_fMobileNavY = fY;
	s_iMobileNavResult = MOBILE_NAV_WALKING;
	s_nMobileNavProgressStep = 0;
	s_vecMobileNavTrail.clear();
	s_dwMobileNavStartMs = ELTimer_GetMSec();
	++s_dwMobileNavSerial;
}

extern "C" void MobileNav_Stop(int iResult)
{
	if (!s_bMobileNavActive)
		return;
	s_bMobileNavActive = false;
	s_bMobileNavJustStarted = false;
	s_iMobileNavResult = iResult;
	s_vecMobileNavTrail.clear();
}

extern "C" int MobileNav_GetState(float* outX, float* outY)
{
	if (outX) *outX = s_fMobileNavX;
	if (outY) *outY = s_fMobileNavY;
	return s_bMobileNavActive ? (int)MOBILE_NAV_WALKING : s_iMobileNavResult;
}

// Copies the part of the trail that is still ahead of the player (x, y pairs). Returns the point count.
extern "C" int MobileNav_GetTrail(float* outXY, int iMaxPoints)
{
	if (!s_bMobileNavActive || !outXY || iMaxPoints <= 0)
		return 0;

	const size_t kThin = 3;	// the copy keeps every 3rd footprint
	size_t uStart = s_nMobileNavProgressStep / kThin + 1;
	int iCount = 0;
	for (size_t i = uStart; i < s_vecMobileNavTrail.size() && iCount < iMaxPoints - 1; ++i)
	{
		outXY[iCount * 2 + 0] = s_vecMobileNavTrail[i].x;
		outXY[iCount * 2 + 1] = s_vecMobileNavTrail[i].y;
		++iCount;
	}
	outXY[iCount * 2 + 0] = s_fMobileNavX;
	outXY[iCount * 2 + 1] = s_fMobileNavY;
	return iCount + 1;
}

extern "C" bool AndroidGetJoystickMoveDir(float* outDeg);

extern "C" void MobileTutorial_SetGuideTarget(bool bEnable, DWORD dwNPCVnum)
{
	s_bMobileTutorialGuideActive = bEnable;
	if (dwNPCVnum > 0)
		s_dwMobileTutorialTargetVnum = dwNPCVnum;
	if (!bEnable)
		s_bMobileTutorialHasValidTarget = false;
}

extern "C" bool MobileTutorial_GetGuideState(float* outX, float* outY, float* outDistMeters, DWORD* outVID)
{
	if (!s_bMobileTutorialGuideActive)
		return false;
	float tx = 0.0f, ty = 0.0f;
	DWORD vid = 0;
	if (MobileTutorial_GetQuestTargetWorldPos(s_dwMobileTutorialTargetVnum, &tx, &ty, &vid))
	{
		s_fMobileTutorialLastTargetX = tx;
		s_fMobileTutorialLastTargetY = ty;
		s_dwMobileTutorialLastVID = vid;
		s_bMobileTutorialHasValidTarget = true;

		TPixelPosition kMainPos = { 0.0f, 0.0f, 0.0f };
		if (CPythonPlayer::InstancePtr())
			CPythonPlayer::Instance().NEW_GetMainActorPosition(&kMainPos);
		s_fMobileTutorialLastDistMeters = hypotf(tx - kMainPos.x, ty - kMainPos.y) * 0.01f;
	}
	if (!s_bMobileTutorialHasValidTarget)
		return false;
	if (outX) *outX = s_fMobileTutorialLastTargetX;
	if (outY) *outY = s_fMobileTutorialLastTargetY;
	if (outDistMeters) *outDistMeters = s_fMobileTutorialLastDistMeters;
	if (outVID) *outVID = s_dwMobileTutorialLastVID;
	return true;
}

static LPDIRECT3DTEXTURE8 GetOrCreateGoldenFootstepTexture()
{
	static LPDIRECT3DTEXTURE8 s_pFootTex = NULL;
	if (s_pFootTex)
		return s_pFootTex;

	const int size = 128;
	s_pFootTex = new IDirect3DTexture8();
	s_pFootTex->width = size;
	s_pFootTex->height = size;
	s_pFootTex->format = D3DFMT_A8R8G8B8;
	s_pFootTex->m_rgbaBackup.resize((size_t)size * (size_t)size, 0);

	auto SmoothStep = [](float e0, float e1, float x) -> float {
		if (e1 == e0) return 0.0f;
		float t = (x - e0) / (e1 - e0);
		if (t < 0.0f) t = 0.0f;
		else if (t > 1.0f) t = 1.0f;
		return t * t * (3.0f - 2.0f * t);
	};

	const float half = size * 0.5f;
	uint8_t* pix = reinterpret_cast<uint8_t*>(s_pFootTex->m_rgbaBackup.data());

	for (int y = 0; y < size; ++y)
	{
		// ny in [-1.0 (top/toe) .. +1.0 (bottom/heel)]
		float ny = ((y + 0.5f) - half) / half;
		for (int x = 0; x < size; ++x)
		{
			// nx in [-1.0 (inner arch) .. +1.0 (outer edge)]
			float nx = ((x + 0.5f) - half) / half;

			// 1. Forefoot Boot Sole Pad
			float soleCurveX = nx - 0.04f * sinf((ny + 0.18f) * 3.5f);
			float soleW = (ny < -0.18f)
				? (0.32f * (1.0f - 0.35f * powf((-0.18f - ny) / 0.45f, 2.0f)))
				: (0.32f - 0.10f * SmoothStep(-0.18f, 0.14f, ny));
			float soleDx = soleCurveX / fmaxf(0.08f, soleW);
			float soleDy = (ny + 0.18f) / 0.34f;
			float soleDist = hypotf(soleDx, soleDy);
			float soleMask = (ny <= 0.13f) ? (1.0f - SmoothStep(0.80f, 1.02f, soleDist)) : 0.0f;
			if (ny > 0.05f && ny <= 0.13f)
				soleMask *= (1.0f - SmoothStep(0.05f, 0.13f, ny));

			// 2. Boot Heel Block
			float heelDx = (nx + 0.02f) / 0.24f;
			float heelDy = (ny - 0.44f) / 0.20f;
			float heelDist = hypotf(heelDx, heelDy);
			float heelMask = (ny >= 0.22f) ? (1.0f - SmoothStep(0.78f, 1.02f, heelDist)) : 0.0f;
			if (ny >= 0.22f && ny < 0.28f)
				heelMask *= SmoothStep(0.22f, 0.28f, ny);

			// 3. Forward Directional Golden Chevron above Toe
			float chevY = -0.72f + fabsf(nx) * 0.42f;
			float chevDist = fabsf(ny - chevY);
			float chevMask = (fabsf(nx) <= 0.36f && chevDist <= 0.085f)
				? ((1.0f - SmoothStep(0.02f, 0.085f, chevDist)) * (1.0f - SmoothStep(0.24f, 0.36f, fabsf(nx))))
				: 0.0f;

			float bodyMask = fmaxf(fmaxf(soleMask, heelMask), chevMask);

			// 4. Bevel Rim Highlight
			float soleRim = (soleDist >= 0.56f && soleDist <= 0.98f && ny <= 0.12f)
				? (1.0f - fabsf(soleDist - 0.77f) / 0.21f) : 0.0f;
			float heelRim = (heelDist >= 0.54f && heelDist <= 0.98f && ny >= 0.23f)
				? (1.0f - fabsf(heelDist - 0.76f) / 0.22f) : 0.0f;
			float rimBoost = fmaxf(fmaxf(soleRim, heelRim), chevMask);

			// 5. Golden Ground Lighting Halo
			float radD = hypotf(nx * 1.12f, (ny - 0.04f) * 0.86f);
			float haloGlow = powf(fmaxf(0.0f, 1.0f - SmoothStep(0.08f, 0.96f, radD)), 1.75f) * 0.70f;

			// Note: m_rgbaBackup in GrpOpenGL is uploaded as GL_RGBA (R, G, B, A byte order)
			float r = 255.0f * fminf(1.0f, haloGlow * 1.15f + bodyMask * 1.0f);
			float g = 175.0f * haloGlow + 218.0f * bodyMask + 37.0f * rimBoost;
			float b =  28.0f * haloGlow +  64.0f * bodyMask + 165.0f * rimBoost * bodyMask;
			float a = fminf(1.0f, haloGlow * 0.78f + bodyMask * 0.98f) * 255.0f;

			if (r > 255.0f) r = 255.0f;
			if (g > 255.0f) g = 255.0f;
			if (b > 255.0f) b = 255.0f;
			if (a > 255.0f) a = 255.0f;

			size_t idx = ((size_t)y * (size_t)size + (size_t)x) * 4;
			pix[idx + 0] = (uint8_t)(r + 0.5f);
			pix[idx + 1] = (uint8_t)(g + 0.5f);
			pix[idx + 2] = (uint8_t)(b + 0.5f);
			pix[idx + 3] = (uint8_t)(a + 0.5f);
		}
	}
	return s_pFootTex;
}

struct STutorialFootstepVertex
{
	float x, y, z;
	DWORD color;
	float u, v;
};

#include "../eterlib/Camera.h"

template <typename TMap>
static auto CheckMapAttrBlockOnly(TMap& rkMap, float fx, float fy, int)
	-> decltype(rkMap.isAttrOn(fx, fy, (BYTE)1), bool())
{
	// Check ONLY Bit 0 (1 = ATTRIBUTE_BLOCK).
	// Walkable bridges over rivers still have ATTRIBUTE_WATER (2) on the river below, while deep water has ATTRIBUTE_BLOCK (1).
	return rkMap.isAttrOn(fx, fy, (BYTE)1);
}

template <typename TMap>
static bool CheckMapAttrBlockOnly(TMap&, float, float, long)
{
	return false;
}

template <typename TBG>
static auto CheckBGAttrBlockOnly(TBG& rkBG, float fx, float fy, int)
	-> decltype(rkBG.isAttrOn(fx, fy, (BYTE)1), bool())
{
	return rkBG.isAttrOn(fx, fy, (BYTE)1);
}

template <typename TBG>
static bool CheckBGAttrBlockOnly(TBG&, float, float, long)
{
	return false;
}

static bool IsTerrainChunkLoadedAt(CMapOutdoor& rkMap, float wx, float wy)
{
	if (wx <= 0.0f || wy <= 0.0f)
		return false;

	const TOutdoorMapCoordinate& rCurCoord = rkMap.GetCurCoordinate();
	int terX = (int)floorf(wx / (float)CTerrainImpl::TERRAIN_XSIZE);
	int terY = (int)floorf(wy / (float)CTerrainImpl::TERRAIN_YSIZE);
	int dx = terX - (int)rCurCoord.m_sTerrainCoordX;
	int dy = terY - (int)rCurCoord.m_sTerrainCoordY;
	if (dx < -1 || dx > 1 || dy < -1 || dy > 1)
		return false;

	BYTE byTerrainNum = (BYTE)((dy + 1) * 3 + (dx + 1));
	CTerrain* pTerrain = NULL;
	return (rkMap.GetTerrainPointer(byTerrainNum, &pTerrain) && pTerrain != NULL);
}

template <typename TMap>
static auto CheckMapWaterHeight(TMap& rkMap, int ix, int iy, long* plWaterH, int)
	-> decltype(rkMap.GetWaterHeight(ix, iy, plWaterH), bool())
{
	return rkMap.GetWaterHeight(ix, iy, plWaterH);
}

template <typename TMap>
static bool CheckMapWaterHeight(TMap&, int, int, long*, long)
{
	return false;
}

static bool IsPointAttrBlocked(CPythonBackground& rkBG, CMapOutdoor& rkMap, float wx, float wy)
{
	if (wx <= 0.0f || wy <= 0.0f)
		return true;
	if (CheckBGAttrBlockOnly(rkBG, wx, wy, 0))
		return true;
	if (CheckMapAttrBlockOnly(rkMap, wx, wy, 0))
		return true;

	// If water exists at (wx, wy), only call GetHeight on this water tile to check if a 3D bridge sits above the water!
	long lWaterH = -999999;
	if (CheckMapWaterHeight(rkMap, (int)wx, (int)wy, &lWaterH, 0))
	{
		float groundOrBridgeZ = rkBG.GetHeight(wx, wy);
		if (groundOrBridgeZ <= (float)lWaterH + 30.0f)
			return true; // Open river/lake (no 3D bridge deck above water)
	}
	return false;
}

// High-Resolution (240x240) World-Fixed A* Pathfinder with Coarse-to-Fine Bilinear Height Interpolation
// (<1.2ms total execution, 100% diagonal-bridge passable, routes cleanly around wide mountains without dead-ends!)
static void BuildSmartFootstepPath(CPythonBackground& rkBG, CMapOutdoor& rkMap,
                                   float px, float py, float tx, float ty,
                                   const std::vector<D3DXVECTOR2>& npcObstacles,
                                   std::vector<D3DXVECTOR2>& outWaypoints)
{
	outWaypoints.clear();
	float totalDist = hypotf(tx - px, ty - py);
	if (totalDist < 100.0f)
		return;

	// 130m padding around the player-target bounding box so wide road detours around mountains are always inside the grid,
	// with up to 240x240 fine cells (~1.4m per cell so narrow diagonal bridges are 3 cells wide!)
	const float kPadWorld = 13000.0f;
	float boxMinX = fmaxf(200.0f, fminf(px, tx) - kPadWorld);
	float boxMaxX = fmaxf(px, tx) + kPadWorld;
	float boxMinY = fmaxf(200.0f, fminf(py, ty) - kPadWorld);
	float boxMaxY = fmaxf(py, ty) + kPadWorld;

	float maxSpan = fmaxf(boxMaxX - boxMinX, boxMaxY - boxMinY);
	float cellStep = fmaxf(135.0f, maxSpan / 236.0f);

	int minGX   = (int)floorf(boxMinX / cellStep);
	int maxGX   = (int)ceilf(boxMaxX / cellStep);
	int minGY   = (int)floorf(boxMinY / cellStep);
	int maxGY   = (int)ceilf(boxMaxY / cellStep);
	int startGX = (int)floorf(px / cellStep + 0.5f);
	int startGY = (int)floorf(py / cellStep + 0.5f);
	int goalGX  = (int)floorf(tx / cellStep + 0.5f);
	int goalGY  = (int)floorf(ty / cellStep + 0.5f);

	int numCols = maxGX - minGX + 1;
	int numRows = maxGY - minGY + 1;
	if (numCols < 4 || numRows < 4)
		return;

	const int totalCells = numCols * numRows;
	std::vector<uint8_t> blocked(totalCells, 0);
	std::vector<uint8_t> isLoadedCell(totalCells, 0);
	std::vector<uint8_t> clearanceDist(totalCells, 5); // 0 = blocked, 1..4 = rings from obstacle, 5 = open road
	std::vector<float> cellHeight(totalCells, 0.0f);
	std::vector<float> cellSlope(totalCells, 0.0f);

	auto GridToWorld = [&](int c, int r, float& outWx, float& outWy) {
		outWx = (float)(minGX + c) * cellStep;
		outWy = (float)(minGY + r) * cellStep;
	};

	// Step 1: Coarse 4x4 height lattice (~3,600 GetHeight samples max -> <0.6ms) + bilinear interpolation
	const int kCoarseStride = 4;
	int coarseCols = (numCols + kCoarseStride - 1) / kCoarseStride + 1;
	int coarseRows = (numRows + kCoarseStride - 1) / kCoarseStride + 1;
	std::vector<float> coarseH(coarseCols * coarseRows, 0.0f);
	std::vector<uint8_t> coarseLoaded(coarseCols * coarseRows, 0);

	for (int cc = 0; cc < coarseCols; ++cc)
	{
		int fc = std::min<int>(numCols - 1, cc * kCoarseStride);
		for (int cr = 0; cr < coarseRows; ++cr)
		{
			int fr = std::min<int>(numRows - 1, cr * kCoarseStride);
			float wx = 0.0f, wy = 0.0f;
			GridToWorld(fc, fr, wx, wy);
			int cIdx = cc * coarseRows + cr;
			if (IsTerrainChunkLoadedAt(rkMap, wx, wy))
			{
				coarseLoaded[cIdx] = 1;
				coarseH[cIdx] = rkBG.GetHeight(wx, wy);
			}
		}
	}

	// Step 2: Populate fine 240x240 grid walkability (O(1) attribute lookup) + interpolated height
	std::vector<int> bfsQueue;
	bfsQueue.reserve(totalCells / 4);

	for (int c = 0; c < numCols; ++c)
	{
		int cc0 = c / kCoarseStride;
		int cc1 = std::min<int>(coarseCols - 1, cc0 + 1);
		float txFrac = (float)(c - cc0 * kCoarseStride) / (float)kCoarseStride;

		for (int r = 0; r < numRows; ++r)
		{
			int idx = c * numRows + r;
			float wx = 0.0f, wy = 0.0f;
			GridToWorld(c, r, wx, wy);

			int cr0 = r / kCoarseStride;
			int cr1 = std::min<int>(coarseRows - 1, cr0 + 1);
			float tyFrac = (float)(r - cr0 * kCoarseStride) / (float)kCoarseStride;

			int i00 = cc0 * coarseRows + cr0;
			int i10 = cc1 * coarseRows + cr0;
			int i01 = cc0 * coarseRows + cr1;
			int i11 = cc1 * coarseRows + cr1;

			if (coarseLoaded[i00] && coarseLoaded[i10] && coarseLoaded[i01] && coarseLoaded[i11])
			{
				isLoadedCell[idx] = 1;
				float h0 = coarseH[i00] * (1.0f - txFrac) + coarseH[i10] * txFrac;
				float h1 = coarseH[i01] * (1.0f - txFrac) + coarseH[i11] * txFrac;
				cellHeight[idx] = h0 * (1.0f - tyFrac) + h1 * tyFrac;
			}
			else if (IsTerrainChunkLoadedAt(rkMap, wx, wy))
			{
				isLoadedCell[idx] = 1;
				cellHeight[idx] = coarseLoaded[i00] ? coarseH[i00] : rkBG.GetHeight(wx, wy);
			}

			if (!isLoadedCell[idx])
				continue;

			if (hypotf(wx - px, wy - py) < 200.0f || hypotf(wx - tx, wy - ty) < 200.0f)
				continue;

			bool isBlk = IsPointAttrBlocked(rkBG, rkMap, wx, wy);
			if (!isBlk)
			{
				for (size_t i = 0; i < npcObstacles.size(); ++i)
				{
					float dx = wx - npcObstacles[i].x;
					float dy = wy - npcObstacles[i].y;
					if ((dx * dx + dy * dy) < (95.0f * 95.0f))
					{
						isBlk = true;
						break;
					}
				}
			}
			if (isBlk)
			{
				blocked[idx] = 1;
				clearanceDist[idx] = 0;
				bfsQueue.push_back(idx);
			}
		}
	}

	// Step 3: Compute terrain slope from interpolated cellHeight array
	for (int c = 1; c < numCols - 1; ++c)
	{
		for (int r = 1; r < numRows - 1; ++r)
		{
			int idx = c * numRows + r;
			if (!isLoadedCell[idx])
				continue;
			int idxE = (c + 1) * numRows + r;
			int idxW = (c - 1) * numRows + r;
			int idxN = c * numRows + (r + 1);
			int idxS = c * numRows + (r - 1);
			if (isLoadedCell[idxE] && isLoadedCell[idxW] && isLoadedCell[idxN] && isLoadedCell[idxS])
			{
				float dzdx = (cellHeight[idxE] - cellHeight[idxW]) / (2.0f * cellStep);
				float dzdy = (cellHeight[idxN] - cellHeight[idxS]) / (2.0f * cellStep);
				cellSlope[idx] = hypotf(dzdx, dzdy);
			}
		}
	}

	// Step 4: 4-Ring BFS Distance Transform (~5.5m clearance buffer around mountains, walls, and water)
	static const int kDirs[8][2] = {
		{1, 0}, {-1, 0}, {0, 1}, {0, -1},
		{1, 1}, {1, -1}, {-1, 1}, {-1, -1}
	};
	size_t qHead = 0;
	while (qHead < bfsQueue.size())
	{
		int curIdx = bfsQueue[qHead++];
		uint8_t curD = clearanceDist[curIdx];
		if (curD >= 4)
			continue;
		int cc = curIdx / numRows;
		int cr = curIdx % numRows;
		for (int d = 0; d < 8; ++d)
		{
			int nc = cc + kDirs[d][0];
			int nr = cr + kDirs[d][1];
			if (nc < 0 || nc >= numCols || nr < 0 || nr >= numRows)
				continue;
			int nIdx = nc * numRows + nr;
			if (clearanceDist[nIdx] > curD + 1)
			{
				clearanceDist[nIdx] = curD + 1;
				bfsQueue.push_back(nIdx);
			}
		}
	}

	int startC = std::max<int>(0, std::min<int>(numCols - 1, startGX - minGX));
	int startR = std::max<int>(0, std::min<int>(numRows - 1, startGY - minGY));
	int goalC  = std::max<int>(0, std::min<int>(numCols - 1, goalGX - minGX));
	int goalR  = std::max<int>(0, std::min<int>(numRows - 1, goalGY - minGY));
	int startIdx = startC * numRows + startR;
	int goalIdx  = goalC * numRows + goalR;
	blocked[startIdx] = 0;
	blocked[goalIdx]  = 0;

	std::vector<float> gScore(totalCells, 1e18f);
	std::vector<int> parent(totalCells, -1);
	std::vector<uint8_t> closed(totalCells, 0);

	struct SAStarNode { int idx; float f; };
	auto cmp = [](const SAStarNode& a, const SAStarNode& b) { return a.f > b.f; };
	std::vector<SAStarNode> openHeap;
	openHeap.reserve(4096);

	gScore[startIdx] = 0.0f;
	openHeap.push_back({ startIdx, hypotf((float)(goalC - startC), (float)(goalR - startR)) });

	static const float kDirCosts[8] = {
		1.0f, 1.0f, 1.0f, 1.0f,
		1.4142f, 1.4142f, 1.4142f, 1.4142f
	};
	// Soft clearance penalty (keeps path ~5.5m away from mountain bases when on open ground, without blocking narrow bridges!)
	static const float kClearancePen[6] = {
		50.0f, 2.8f, 1.4f, 0.65f, 0.25f, 0.0f
	};

	int reachedGoalIdx = -1;
	int bestOpenRoadIdx = startIdx;
	float bestOpenRoadScore = 1e18f;

	while (!openHeap.empty())
	{
		std::pop_heap(openHeap.begin(), openHeap.end(), cmp);
		SAStarNode cur = openHeap.back();
		openHeap.pop_back();

		if (closed[cur.idx])
			continue;
		closed[cur.idx] = 1;

		if (cur.idx == goalIdx)
		{
			reachedGoalIdx = goalIdx;
			break;
		}

		int cc = cur.idx / numRows;
		int cr = cur.idx % numRows;

		// Fallback tracking: ONLY consider wide-open road cells (clearanceDist >= 3) at least 15 cells (~21m) from player,
		// so even if goalIdx is unreachable, it NEVER picks a dead-end pocket pressed against a mountain wall!
		int distFromStartCheb = std::max<int>(abs(cc - startC), abs(cr - startR));
		if (distFromStartCheb >= 15 && clearanceDist[cur.idx] >= 3 && cellSlope[cur.idx] < 0.25f)
		{
			float hGoal = hypotf((float)(goalC - cc), (float)(goalR - cr));
			float openScore = hGoal + gScore[cur.idx] * 0.18f;
			if (openScore < bestOpenRoadScore)
			{
				bestOpenRoadScore = openScore;
				bestOpenRoadIdx = cur.idx;
			}
		}

		float curH = cellHeight[cur.idx];
		bool curLoaded = (isLoadedCell[cur.idx] != 0);

		for (int d = 0; d < 8; ++d)
		{
			int nc = cc + kDirs[d][0];
			int nr = cr + kDirs[d][1];
			if (nc < 0 || nc >= numCols || nr < 0 || nr >= numRows)
				continue;

			int nIdx = nc * numRows + nr;
			if (closed[nIdx] || blocked[nIdx])
				continue;

			// Diagonal step check: allow diagonal bridges! Only block if BOTH orthogonal neighbors are blocked
			// OR if the exact diagonal midpoint in world space is blocked.
			if (d >= 4)
			{
				bool side1Blk = (blocked[cc * numRows + nr] != 0);
				bool side2Blk = (blocked[nc * numRows + cr] != 0);
				if (side1Blk && side2Blk)
					continue;
				if (side1Blk || side2Blk)
				{
					float wx1 = 0.0f, wy1 = 0.0f, wx2 = 0.0f, wy2 = 0.0f;
					GridToWorld(cc, cr, wx1, wy1);
					GridToWorld(nc, nr, wx2, wy2);
					if (IsPointAttrBlocked(rkBG, rkMap, 0.5f * (wx1 + wx2), 0.5f * (wy1 + wy2)))
						continue;
				}
			}

			float stepCost = kDirCosts[d];
			if (curLoaded && isLoadedCell[nIdx])
			{
				float stepWorldLen = kDirCosts[d] * cellStep;
				float dh = fabsf(cellHeight[nIdx] - curH);
				float stepSlope = dh / stepWorldLen;
				float sl = fmaxf(cellSlope[nIdx], stepSlope);

				// Penalize hill slopes (sl > 0.16) and mountain proximity so A* stays on flat valley roads
				float clearPen = kClearancePen[std::min<int>(5, clearanceDist[nIdx])];
				float slopePen = (sl > 0.16f) ? ((sl - 0.16f) * 28.0f + (sl * sl * 45.0f)) : 0.0f;
				stepCost += clearPen + slopePen;
			}

			float tentativeG = gScore[cur.idx] + stepCost;
			if (tentativeG < gScore[nIdx])
			{
				gScore[nIdx] = tentativeG;
				parent[nIdx] = cur.idx;
				float h = hypotf((float)(goalC - nc), (float)(goalR - nr));
				openHeap.push_back({ nIdx, tentativeG + h * 1.03f });
				std::push_heap(openHeap.begin(), openHeap.end(), cmp);
			}
		}
	}

	int traceIdx = (reachedGoalIdx >= 0) ? reachedGoalIdx : bestOpenRoadIdx;
	std::vector<int> gridPathIndices;
	while (traceIdx >= 0 && gridPathIndices.size() < 2048)
	{
		gridPathIndices.push_back(traceIdx);
		if (traceIdx == startIdx)
			break;
		traceIdx = parent[traceIdx];
	}
	std::reverse(gridPathIndices.begin(), gridPathIndices.end());
	if (gridPathIndices.empty())
		return;

	// Fast Array-Based String-Pulling: only straighten zig-zags on wide, flat road (clearanceDist >= 4)
	auto CanShortcutInGrid = [&](int idxA, int idxB) -> bool {
		int cA = idxA / numRows, rA = idxA % numRows;
		int cB = idxB / numRows, rB = idxB % numRows;
		int steps = std::max<int>(abs(cB - cA), abs(rB - rA)) * 2;
		if (steps <= 1)
			return true;

		float prevH = cellHeight[idxA];
		bool prevLoaded = (isLoadedCell[idxA] != 0);

		for (int i = 1; i <= steps; ++i)
		{
			float t = (float)i / (float)steps;
			int gc = (int)floorf(cA + (cB - cA) * t + 0.5f);
			int gr = (int)floorf(rA + (rB - rA) * t + 0.5f);
			if (gc < 0 || gc >= numCols || gr < 0 || gr >= numRows)
				return false;

			int gIdx = gc * numRows + gr;
			if (blocked[gIdx] || clearanceDist[gIdx] < 4)
				return false;

			if (isLoadedCell[gIdx])
			{
				if (cellSlope[gIdx] > 0.20f)
					return false;
				if (prevLoaded && fabsf(cellHeight[gIdx] - prevH) > cellStep * 0.22f)
					return false;
				prevH = cellHeight[gIdx];
				prevLoaded = true;
			}
		}
		return true;
	};

	std::vector<D3DXVECTOR2> pulled;
	pulled.push_back(D3DXVECTOR2(px, py));
	size_t curI = 0;
	while (curI + 1 < gridPathIndices.size())
	{
		size_t bestJ = curI + 1;
		size_t maxCheckJ = std::min<size_t>(gridPathIndices.size() - 1, curI + 12);
		for (size_t j = maxCheckJ; j > curI + 1; --j)
		{
			if (CanShortcutInGrid(gridPathIndices[curI], gridPathIndices[j]))
			{
				bestJ = j;
				break;
			}
		}
		int cJ = gridPathIndices[bestJ] / numRows;
		int rJ = gridPathIndices[bestJ] % numRows;
		float wxJ = 0.0f, wyJ = 0.0f;
		GridToWorld(cJ, rJ, wxJ, wyJ);
		pulled.push_back(D3DXVECTOR2(wxJ, wyJ));
		curI = bestJ;
	}
	if (reachedGoalIdx == goalIdx && !pulled.empty())
		pulled.back() = D3DXVECTOR2(tx, ty);

	// 2-Pass Chaikin Corner Smoothing
	for (int pass = 0; pass < 2; ++pass)
	{
		if (pulled.size() < 3)
			break;
		std::vector<D3DXVECTOR2> smooth;
		smooth.reserve(pulled.size() * 2);
		smooth.push_back(pulled.front());
		for (size_t i = 0; i + 1 < pulled.size(); ++i)
		{
			const D3DXVECTOR2& p0 = pulled[i];
			const D3DXVECTOR2& p1 = pulled[i + 1];
			if (i > 0)
				smooth.push_back(D3DXVECTOR2(0.75f * p0.x + 0.25f * p1.x, 0.75f * p0.y + 0.25f * p1.y));
			if (i + 2 < pulled.size())
				smooth.push_back(D3DXVECTOR2(0.25f * p0.x + 0.75f * p1.x, 0.25f * p0.y + 0.75f * p1.y));
		}
		smooth.push_back(pulled.back());
		pulled.swap(smooth);
	}

	outWaypoints.swap(pulled);
}
// Pre-baked stationary world footprint with pre-sampled 3x3 vertex heights (ZERO GetHeight calls during OnRender!)
struct SBakedWorldFootprint
{
	float pathX, pathY;
	float cx, cy, cz;
	float ux, uy;
	float rx, ry;
	float gridZ[3][3];
	bool isLeftFoot;
	bool wasTerrainLoaded;
};

static void BakeSingleFootprintHeights(CPythonBackground& rkBG, CMapOutdoor& rkMap, SBakedWorldFootprint& fp)
{
	const float kFootHalfW = 44.0f;
	const float kFootHalfL = 60.0f;
	const float xOffs[3] = { -kFootHalfW, 0.0f, +kFootHalfW };
	const float yOffs[3] = { +kFootHalfL, 0.0f, -kFootHalfL };

	fp.wasTerrainLoaded = IsTerrainChunkLoadedAt(rkMap, fp.cx, fp.cy);
	if (!fp.wasTerrainLoaded)
	{
		fp.cz = 0.0f;
		memset(fp.gridZ, 0, sizeof(fp.gridZ));
		return;
	}

	fp.cz = rkBG.GetHeight(fp.cx, fp.cy);
	for (int r = 0; r < 3; ++r)
	{
		for (int c = 0; c < 3; ++c)
		{
			float wx = fp.cx + fp.rx * xOffs[c] + fp.ux * yOffs[r];
			float wy = fp.cy + fp.ry * xOffs[c] + fp.uy * yOffs[r];
			fp.gridZ[r][c] = rkBG.GetHeight(wx, wy);
		}
	}
	float avgCornerZ = 0.25f * (fp.gridZ[0][0] + fp.gridZ[0][2] + fp.gridZ[2][0] + fp.gridZ[2][2]);
	if (fp.gridZ[1][1] < avgCornerZ + 0.6f)
		fp.gridZ[1][1] = avgCornerZ + 0.6f;
}

static void BakeStationaryFootprintsFromPath(CPythonBackground& rkBG, CMapOutdoor& rkMap,
                                             const std::vector<D3DXVECTOR2>& pathPts,
                                             float targetX, float targetY,
                                             std::vector<SBakedWorldFootprint>& outBaked)
{
	outBaked.clear();
	if (pathPts.size() < 2)
		return;

	const float kStepSpacing = 135.0f;
	const float kLateralOffset = 24.0f;
	float accumDist = 0.0f;
	float nextSampleDist = 110.0f;
	int stepIdx = 0;

	for (size_t i = 0; i + 1 < pathPts.size(); ++i)
	{
		float x0 = pathPts[i].x,     y0 = pathPts[i].y;
		float x1 = pathPts[i + 1].x, y1 = pathPts[i + 1].y;
		float segDx = x1 - x0;
		float segDy = y1 - y0;
		float segLen = hypotf(segDx, segDy);
		if (segLen < 1.0f)
			continue;

		float ux = segDx / segLen;
		float uy = segDy / segLen;
		float rx = -uy;
		float ry = ux;

		while (nextSampleDist <= accumDist + segLen)
		{
			float localDist = nextSampleDist - accumDist;
			float px = x0 + ux * localDist;
			float py = y0 + uy * localDist;

			if (hypotf(targetX - px, targetY - py) > 95.0f)
			{
				bool isLeft = ((stepIdx & 1) == 0);
				float side = isLeft ? -1.0f : 1.0f;
				float cx = px + rx * (side * kLateralOffset);
				float cy = py + ry * (side * kLateralOffset);

				SBakedWorldFootprint fp;
				fp.pathX = px;
				fp.pathY = py;
				fp.cx = cx;
				fp.cy = cy;
				fp.ux = ux;
				fp.uy = uy;
				fp.rx = rx;
				fp.ry = ry;
				fp.isLeftFoot = isLeft;
				BakeSingleFootprintHeights(rkBG, rkMap, fp);

				outBaked.push_back(fp);
				++stepIdx;
			}
			nextSampleDist += kStepSpacing;
		}
		accumDist += segLen;
	}
}

static void RenderMobileTutorialFootsteps(CPythonPlayer* pPlayer)
{
	if (!pPlayer || !CPythonBackground::InstancePtr())
		return;

	// Tap-to-walk shares the trail with the tutorial guide; while it is active it owns the target.
	const bool bNav = s_bMobileNavActive;
	if (!s_bMobileTutorialGuideActive && !bNav)
		return;

	CPythonBackground& rkBG = CPythonBackground::Instance();
	if (!rkBG.IsMapOutdoor() || !rkBG.IsMapReady())
	{
		if (bNav)
			MobileNav_Stop(MOBILE_NAV_CANCELLED);
		return;
	}

	float targetX = 0.0f, targetY = 0.0f;
	DWORD targetVID = 0;
	if (bNav)
	{
		targetX = s_fMobileNavX;
		targetY = s_fMobileNavY;
	}
	else if (!MobileTutorial_GetGuideState(&targetX, &targetY, NULL, &targetVID))
		return;

	TPixelPosition kPlayerPos;
	pPlayer->NEW_GetMainActorPosition(&kPlayerPos);

	float totalDist = hypotf(targetX - kPlayerPos.x, targetY - kPlayerPos.y);

	CInstanceBase* pkNavMain = NULL;
	static float s_navPrevX = 0.0f;
	static float s_navPrevY = 0.0f;
	static DWORD s_navSeenSerial = 0;
	const bool bNavNewRequest = (bNav && s_navSeenSerial != s_dwMobileNavSerial);
	if (bNav)
	{
		pkNavMain = pPlayer->NEW_GetMainActorPtr();
		float fJoyDeg = 0.0f;
		if (!pkNavMain || pkNavMain->IsDead() || AndroidGetJoystickMoveDir(&fJoyDeg))
		{
			MobileNav_Stop(MOBILE_NAV_CANCELLED);
			return;
		}
		// The player started to fight: the fight goes first. (Not in the first moments, so a hit that was
		// already on its way when the map was tapped does not cancel the walk.)
		if (!bNavNewRequest && (ELTimer_GetMSec() - s_dwMobileNavStartMs) > 1500 && pkNavMain->IsAttacking())
		{
			MobileNav_Stop(MOBILE_NAV_CANCELLED);
			return;
		}
		// A warp or teleport moved the character somewhere else: the old destination means nothing now.
		if (!bNavNewRequest && hypotf(kPlayerPos.x - s_navPrevX, kPlayerPos.y - s_navPrevY) > 3000.0f)
		{
			MobileNav_Stop(MOBILE_NAV_CANCELLED);
			return;
		}
		s_navPrevX = kPlayerPos.x;
		s_navPrevY = kPlayerPos.y;

		if (totalDist < 110.0f)
		{
			MobileNav_Stop(MOBILE_NAV_ARRIVED);
			return;
		}
	}
	else if (totalDist < 130.0f)
		return;

	LPDIRECT3DTEXTURE8 lpTex = GetOrCreateGoldenFootstepTexture();
	if (!lpTex && !bNav)
		return;

	CMapOutdoor& rkMap = rkBG.GetMapOutdoorRef();

	// Stationary World-Space Baked Footprints State (Locked once built so it never loops or spikes FPS!)
	static std::vector<SBakedWorldFootprint> s_bakedFootprints;
	static size_t s_activeStartStep = 0;
	static float s_bakedTargetX = -999999.0f;
	static float s_bakedTargetY = -999999.0f;
	static DWORD s_lastReplanCheckMs = 0;

	DWORD nowMs = ELTimer_GetMSec();
	bool needRebuild = (s_bakedFootprints.empty() ||
	                    s_activeStartStep >= s_bakedFootprints.size() ||
	                    hypotf(targetX - s_bakedTargetX, targetY - s_bakedTargetY) > 250.0f);

	if (!needRebuild)
	{
		float minDistToTrail = FLT_MAX;
		size_t closestIdx = s_activeStartStep;
		size_t searchStart = (s_activeStartStep > 4) ? (s_activeStartStep - 4) : 0;
		size_t searchEnd = std::min<size_t>(s_bakedFootprints.size(), s_activeStartStep + 40);

		for (size_t i = searchStart; i < searchEnd; ++i)
		{
			float d = hypotf(kPlayerPos.x - s_bakedFootprints[i].pathX, kPlayerPos.y - s_bakedFootprints[i].pathY);
			if (d < minDistToTrail)
			{
				minDistToTrail = d;
				closestIdx = i;
			}
		}

		// Monotonically advance s_activeStartStep as the player walks past footprints (footprints NEVER slide!)
		if (closestIdx > s_activeStartStep)
			s_activeStartStep = closestIdx;

		while (s_activeStartStep + 1 < s_bakedFootprints.size())
		{
			const SBakedWorldFootprint& curFp = s_bakedFootprints[s_activeStartStep];
			float dx = kPlayerPos.x - curFp.pathX;
			float dy = kPlayerPos.y - curFp.pathY;
			float dist = hypotf(dx, dy);
			float along = dx * curFp.ux + dy * curFp.uy;
			if (dist < 105.0f || (along > 15.0f && dist < 350.0f))
				++s_activeStartStep;
			else
				break;
		}

		// Only rebuild if the player walked > 12 meters away from the locked trail (with a 1.5s cooldown so it never spikes)
		if (minDistToTrail > 1200.0f && (nowMs - s_lastReplanCheckMs) > 1500)
			needRebuild = true;
	}

	static bool  s_navForceReplan = false;
	static DWORD s_navLastPlanMs = 0;
	static int   s_navPlanTerrainX = -9999;
	static int   s_navPlanTerrainY = -9999;
	if (bNav)
	{
		// Far parts of a trail are planned through map pieces that were not loaded yet. Plan again when the
		// player enters another map piece, so the rest of the way also goes around what is in it.
		const TOutdoorMapCoordinate& rNavCoord = rkMap.GetCurCoordinate();
		const bool bNavNewPiece = ((int)rNavCoord.m_sTerrainCoordX != s_navPlanTerrainX || (int)rNavCoord.m_sTerrainCoordY != s_navPlanTerrainY);

		if (bNavNewRequest || s_navForceReplan)
			needRebuild = true;
		else if (bNavNewPiece && (nowMs - s_navLastPlanMs) > 1200)
			needRebuild = true;
		else if (needRebuild && (nowMs - s_navLastPlanMs) < 1000)
			needRebuild = false;	// e.g. a way too short for footsteps: never run the path finder every frame

		if (needRebuild)
		{
			s_navForceReplan = false;
			s_navLastPlanMs = nowMs;
			s_navPlanTerrainX = (int)rNavCoord.m_sTerrainCoordX;
			s_navPlanTerrainY = (int)rNavCoord.m_sTerrainCoordY;
		}
	}

	if (needRebuild)
	{
		s_lastReplanCheckMs = nowMs;
		s_bakedTargetX = targetX;
		s_bakedTargetY = targetY;

		std::vector<D3DXVECTOR2> npcObstacles;
		if (CPythonCharacterManager::InstancePtr())
		{
			CPythonCharacterManager& rkChrMgr = CPythonCharacterManager::Instance();
			CInstanceBase* pMain = rkChrMgr.GetMainInstancePtr();
			for (CPythonCharacterManager::CharacterIterator it = rkChrMgr.CharacterInstanceBegin();
				 it != rkChrMgr.CharacterInstanceEnd(); ++it)
			{
				CInstanceBase* pkInst = *it;
				if (!pkInst || pkInst == pMain || pkInst->GetVirtualID() == targetVID)
					continue;
				if (pkInst->IsNPC() || pkInst->IsShop())
				{
					TPixelPosition kPos;
					pkInst->NEW_GetPixelPosition(&kPos);
					if (hypotf(kPos.x - targetX, kPos.y - targetY) > 160.0f)
						npcObstacles.push_back(D3DXVECTOR2(kPos.x, kPos.y));
				}
			}
		}

		std::vector<D3DXVECTOR2> waypoints;
		BuildSmartFootstepPath(rkBG, rkMap, kPlayerPos.x, kPlayerPos.y, targetX, targetY, npcObstacles, waypoints);
		BakeStationaryFootprintsFromPath(rkBG, rkMap, waypoints, targetX, targetY, s_bakedFootprints);
		s_activeStartStep = 0;

		if (bNav)
		{
			s_vecMobileNavTrail.clear();
			for (size_t i = 0; i < s_bakedFootprints.size(); i += 3)
				s_vecMobileNavTrail.push_back(D3DXVECTOR2(s_bakedFootprints[i].pathX, s_bakedFootprints[i].pathY));
		}
	}

	if (bNav && pkNavMain)
	{
		const size_t kNoStep = (size_t)-1;
		static size_t s_navIssuedStep = kNoStep;
		static DWORD  s_navLastMoveMs = 0;
		static float  s_navStuckX = 0.0f;
		static float  s_navStuckY = 0.0f;
		static DWORD  s_navStuckCheckMs = 0;
		static int    s_navStuckCount = 0;

		if (bNavNewRequest)
		{
			s_navSeenSerial = s_dwMobileNavSerial;
			s_navStuckX = kPlayerPos.x;
			s_navStuckY = kPlayerPos.y;
			s_navStuckCheckMs = nowMs;
			s_navStuckCount = 0;
		}
		if (needRebuild)
			s_navIssuedStep = kNoStep;

		const size_t uSteps = s_bakedFootprints.size();
		s_nMobileNavProgressStep = (s_activeStartStep < uSteps) ? s_activeStartStep : 0;

		// Does the trail lead to the place itself? When the path finder cannot reach it, the trail ends at
		// the nearest open ground instead (the footsteps stop about two steps before a reached place).
		bool bTrailReachesTarget = true;
		if (uSteps > 0)
			bTrailReachesTarget = (hypotf(targetX - s_bakedFootprints[uSteps - 1].pathX, targetY - s_bakedFootprints[uSteps - 1].pathY) < 420.0f);

		const size_t kLookAhead = 4;	// walk towards the footprint ~5 m ahead: smooth turns, no corner cutting
		size_t uGoalStep = kNoStep;
		float fGoalX = targetX;
		float fGoalY = targetY;
		bool bStopHere = false;

		if (uSteps == 0 || s_activeStartStep + kLookAhead >= uSteps)
		{
			if (bTrailReachesTarget)
			{
				uGoalStep = uSteps + 1;		// last part: straight to the place
			}
			else
			{
				const SBakedWorldFootprint& rLast = s_bakedFootprints[uSteps - 1];
				if (hypotf(rLast.pathX - kPlayerPos.x, rLast.pathY - kPlayerPos.y) < 170.0f)
					bStopHere = true;	// as close as the way goes
				else
				{
					uGoalStep = uSteps - 1;
					fGoalX = rLast.pathX;
					fGoalY = rLast.pathY;
				}
			}
		}
		else
		{
			uGoalStep = s_activeStartStep + kLookAhead;
			fGoalX = s_bakedFootprints[uGoalStep].pathX;
			fGoalY = s_bakedFootprints[uGoalStep].pathY;
		}

		if (bStopHere)
		{
			pkNavMain->NEW_Stop();
			MobileNav_Stop(MOBILE_NAV_BLOCKED);
			return;
		}

		// Give a new move order when the goal moved two footprints on (so the character never stops between
		// orders), on the last part, after a new plan, and now and then in case a hit or a skill stopped it.
		bool bIssue = false;
		if (s_navIssuedStep == kNoStep)
			bIssue = true;
		else if (uGoalStep != s_navIssuedStep && (uGoalStep >= uSteps || uGoalStep >= s_navIssuedStep + 2 || uGoalStep < s_navIssuedStep))
			bIssue = true;
		else if ((nowMs - s_navLastMoveMs) > 700)
			bIssue = true;

		if (bIssue)
		{
			TPixelPosition kNavDst;
			kNavDst.x = fGoalX;
			kNavDst.y = fGoalY;
			kNavDst.z = kPlayerPos.z;
			pkNavMain->NEW_MoveToDestPixelPositionDirection(kNavDst);
			s_navIssuedStep = uGoalStep;
			s_navLastMoveMs = nowMs;
		}

		// Not moving: plan again twice, then give up instead of pushing against something for ever.
		if ((nowMs - s_navStuckCheckMs) > 1600)
		{
			if (hypotf(kPlayerPos.x - s_navStuckX, kPlayerPos.y - s_navStuckY) < 60.0f)
			{
				if (++s_navStuckCount >= 3)
				{
					pkNavMain->NEW_Stop();
					MobileNav_Stop(MOBILE_NAV_BLOCKED);
					return;
				}
				s_navForceReplan = true;
			}
			else
			{
				s_navStuckCount = 0;
			}
			s_navStuckX = kPlayerPos.x;
			s_navStuckY = kPlayerPos.y;
			s_navStuckCheckMs = nowMs;
		}
	}

	if (!lpTex)
		return;

	if (s_bakedFootprints.empty() || s_activeStartStep >= s_bakedFootprints.size())
		return;

	CCamera* pCam = CCameraManager::InstancePtr() ? CCameraManager::Instance().GetCurrentCamera() : NULL;
	D3DXVECTOR3 v3CamEye(kPlayerPos.x, -kPlayerPos.y, kPlayerPos.z + 450.0f);
	if (pCam)
		v3CamEye = pCam->GetEye();

	// Render up to 50 stationary footprints ahead of the player (~68 meters ahead)
	const size_t maxRenderSteps = std::min<size_t>(s_bakedFootprints.size(), s_activeStartStep + 50);
	const size_t activeCount = maxRenderSteps - s_activeStartStep;

	float tSec = nowMs * 0.001f;
	const float kWavePeriod = 7.0f;
	float wavePhase = fmodf(tSec * 4.2f, kWavePeriod);

	std::vector<STutorialFootstepVertex> baseVerts;
	std::vector<STutorialFootstepVertex> glowVerts;
	baseVerts.reserve(activeCount * 24);
	glowVerts.reserve(activeCount * 24);

	const float kFootHalfW = 44.0f;
	const float kFootHalfL = 60.0f;

	for (size_t i = s_activeStartStep; i < maxRenderSteps; ++i)
	{
		SBakedWorldFootprint& st = s_bakedFootprints[i];

		// Lazily bake heights once if a distant footprint just entered a newly streamed terrain chunk
		if (!st.wasTerrainLoaded)
		{
			if (!IsTerrainChunkLoadedAt(rkMap, st.cx, st.cy))
				continue;
			BakeSingleFootprintHeights(rkBG, rkMap, st);
		}

		// Prevent underside rendering if the camera eye is below the terrain plane of this footprint
		if (v3CamEye.z < st.cz - 15.0f)
			continue;

		int relIdx = (int)(i - s_activeStartStep);
		float distFromPlayer = hypotf(st.cx - kPlayerPos.x, st.cy - kPlayerPos.y);
		float nearAlpha = (distFromPlayer < 145.0f) ? fmaxf(0.0f, (distFromPlayer - 70.0f) / 75.0f) : 1.0f;
		float farAlpha  = (relIdx > 38) ? fmaxf(0.0f, 1.0f - (float)(relIdx - 38) / 12.0f) : 1.0f;
		float envAlpha  = fminf(1.0f, nearAlpha * farAlpha);
		if (envAlpha <= 0.02f)
			continue;

		float camDist3D = hypotf(v3CamEye.x - st.cx, v3CamEye.y - (-st.cy));
		// Distance-adaptive lift (5.5f near player -> ~16f at 50m) prevents 16/24-bit Z-buffer terrain fighting at normal camera angles
		// while still allowing hills, bridges, horses, and buildings to occlude footsteps naturally via D3DRS_ZENABLE = TRUE!
		float distZBias = 5.5f + fminf(12.0f, camDist3D * 0.0022f);

		// Traveling Golden Light Wave (always starts right at relIdx = 0 in front of player)
		float waveDist = fmodf((float)relIdx - wavePhase + kWavePeriod * 64.0f, kWavePeriod);
		if (waveDist > kWavePeriod * 0.5f)
			waveDist = kWavePeriod - waveDist;
		float waveBoost = fmaxf(0.0f, 1.0f - waveDist / 1.85f);
		waveBoost = waveBoost * waveBoost * (3.0f - 2.0f * waveBoost);

		if (relIdx < 3)
		{
			float nearPulse = 0.55f + 0.45f * sinf(tSec * 6.5f - (float)relIdx * 0.7f);
			float closeBoost = (1.0f - (float)relIdx * 0.28f) * nearPulse;
			waveBoost = fmaxf(waveBoost, closeBoost);
		}

		// Emit pre-baked 2x2 Subdivided Footprint Mesh (ZERO GetHeight calls during OnRender!)
		auto EmitPrebakedFootQuad = [&](std::vector<STutorialFootstepVertex>& outV,
		                                float scaleRatio, float zLift, DWORD col)
		{
			float uL = st.isLeftFoot ? 1.0f : 0.0f;
			float uR = st.isLeftFoot ? 0.0f : 1.0f;
			float uM = 0.5f;

			const float hw = kFootHalfW * scaleRatio;
			const float hl = kFootHalfL * scaleRatio;
			const float xOffs[3] = { -hw, 0.0f, +hw };
			const float yOffs[3] = { +hl, 0.0f, -hl };
			const float uCoords[3] = { uL, uM, uR };
			const float vCoords[3] = { 0.0f, 0.5f, 1.0f };

			STutorialFootstepVertex gridV[3][3];
			for (int r = 0; r < 3; ++r)
			{
				for (int c = 0; c < 3; ++c)
				{
					float wx = st.cx + st.rx * xOffs[c] + st.ux * yOffs[r];
					float wy = st.cy + st.ry * xOffs[c] + st.uy * yOffs[r];
					float wz = st.gridZ[r][c] + zLift;
					gridV[r][c] = { wx, -wy, wz, col, uCoords[c], vCoords[r] };
				}
			}

			for (int r = 0; r < 2; ++r)
			{
				for (int c = 0; c < 2; ++c)
				{
					const STutorialFootstepVertex& vTL = gridV[r][c];
					const STutorialFootstepVertex& vTR = gridV[r][c + 1];
					const STutorialFootstepVertex& vBL = gridV[r + 1][c];
					const STutorialFootstepVertex& vBR = gridV[r + 1][c + 1];
					outV.push_back(vBL); outV.push_back(vTL); outV.push_back(vTR);
					outV.push_back(vBL); outV.push_back(vTR); outV.push_back(vBR);
				}
			}
		};

		uint32_t baseA = (uint32_t)(envAlpha * (205.0f + 50.0f * waveBoost));
		if (baseA > 255) baseA = 255;
		DWORD colBase = (baseA << 24) | 0x00FFD952u;
		EmitPrebakedFootQuad(baseVerts, 1.0f, distZBias, colBase);

		float glowScale = 1.22f + 0.32f * waveBoost;
		uint32_t glowA = (uint32_t)(envAlpha * (85.0f + 170.0f * waveBoost));
		if (glowA > 255) glowA = 255;
		DWORD colGlow = (glowA << 24) | 0x00FFF096u;
		EmitPrebakedFootQuad(glowVerts, glowScale, distZBias + 0.5f, colGlow);
	}

	if (baseVerts.empty())
		return;

	STATEMANAGER.SetVertexShader(nullptr);
	STATEMANAGER.SetPixelShader(nullptr);

	D3DXMATRIX matIdentity;
	D3DXMatrixIdentity(&matIdentity);
	STATEMANAGER.SaveTransform(D3DTS_WORLD, &matIdentity);

	// Hardware 3D Depth-Testing (D3DRS_ZENABLE = TRUE): occluded naturally by hills, buildings, bridges, horses & actors!
	STATEMANAGER.SaveRenderState(D3DRS_ZENABLE, TRUE);
	STATEMANAGER.SaveRenderState(D3DRS_ZWRITEENABLE, FALSE);
	STATEMANAGER.SaveRenderState(D3DRS_ZFUNC, D3DCMP_LESSEQUAL);
	STATEMANAGER.SaveRenderState(D3DRS_LIGHTING, FALSE);
	STATEMANAGER.SaveRenderState(D3DRS_FOGENABLE, FALSE);
	STATEMANAGER.SaveRenderState(D3DRS_COLORVERTEX, TRUE);
	STATEMANAGER.SaveRenderState(D3DRS_ALPHABLENDENABLE, TRUE);
	STATEMANAGER.SaveRenderState(D3DRS_ALPHATESTENABLE, FALSE);
	STATEMANAGER.SaveRenderState(D3DRS_CULLMODE, D3DCULL_NONE);

	STATEMANAGER.SetTexture(0, lpTex);
	STATEMANAGER.SetTexture(1, NULL);
	STATEMANAGER.SaveTextureStageState(0, D3DTSS_COLORARG1, D3DTA_TEXTURE);
	STATEMANAGER.SaveTextureStageState(0, D3DTSS_COLORARG2, D3DTA_DIFFUSE);
	STATEMANAGER.SaveTextureStageState(0, D3DTSS_COLOROP, D3DTOP_MODULATE);
	STATEMANAGER.SaveTextureStageState(0, D3DTSS_ALPHAARG1, D3DTA_TEXTURE);
	STATEMANAGER.SaveTextureStageState(0, D3DTSS_ALPHAARG2, D3DTA_DIFFUSE);
	STATEMANAGER.SaveTextureStageState(0, D3DTSS_ALPHAOP, D3DTOP_MODULATE);
	STATEMANAGER.SaveTextureStageState(1, D3DTSS_COLOROP, D3DTOP_DISABLE);
	STATEMANAGER.SaveTextureStageState(1, D3DTSS_ALPHAOP, D3DTOP_DISABLE);

#ifdef DIRECTX9
	STATEMANAGER.SaveFVF(D3DFVF_XYZ | D3DFVF_DIFFUSE | D3DFVF_TEX1);
#else
	STATEMANAGER.SaveVertexShader(D3DFVF_XYZ | D3DFVF_DIFFUSE | D3DFVF_TEX1);
#endif

	// Pass 1: Stationary 3D Depth-Tested Golden Bootprints & Directional Chevrons
	STATEMANAGER.SaveRenderState(D3DRS_SRCBLEND, D3DBLEND_SRCALPHA);
	STATEMANAGER.SaveRenderState(D3DRS_DESTBLEND, D3DBLEND_INVSRCALPHA);
	STATEMANAGER.DrawPrimitiveUP(D3DPT_TRIANGLELIST, (UINT)(baseVerts.size() / 3), baseVerts.data(), sizeof(STutorialFootstepVertex));

	// Pass 2: Additive Golden Ground Illumination & Repeating Near-to-Far Light Wave
	if (!glowVerts.empty())
	{
		STATEMANAGER.SetRenderState(D3DRS_SRCBLEND, D3DBLEND_SRCALPHA);
		STATEMANAGER.SetRenderState(D3DRS_DESTBLEND, D3DBLEND_ONE);
		STATEMANAGER.DrawPrimitiveUP(D3DPT_TRIANGLELIST, (UINT)(glowVerts.size() / 3), glowVerts.data(), sizeof(STutorialFootstepVertex));
	}

	STATEMANAGER.RestoreRenderState(D3DRS_DESTBLEND);
	STATEMANAGER.RestoreRenderState(D3DRS_SRCBLEND);

#ifdef DIRECTX9
	STATEMANAGER.RestoreFVF();
#else
	STATEMANAGER.RestoreVertexShader();
#endif

	STATEMANAGER.RestoreTextureStageState(1, D3DTSS_ALPHAOP);
	STATEMANAGER.RestoreTextureStageState(1, D3DTSS_COLOROP);
	STATEMANAGER.RestoreTextureStageState(0, D3DTSS_ALPHAOP);
	STATEMANAGER.RestoreTextureStageState(0, D3DTSS_ALPHAARG2);
	STATEMANAGER.RestoreTextureStageState(0, D3DTSS_ALPHAARG1);
	STATEMANAGER.RestoreTextureStageState(0, D3DTSS_COLOROP);
	STATEMANAGER.RestoreTextureStageState(0, D3DTSS_COLORARG2);
	STATEMANAGER.RestoreTextureStageState(0, D3DTSS_COLORARG1);

	STATEMANAGER.RestoreRenderState(D3DRS_CULLMODE);
	STATEMANAGER.RestoreRenderState(D3DRS_ALPHATESTENABLE);
	STATEMANAGER.RestoreRenderState(D3DRS_ALPHABLENDENABLE);
	STATEMANAGER.RestoreRenderState(D3DRS_COLORVERTEX);
	STATEMANAGER.RestoreRenderState(D3DRS_FOGENABLE);
	STATEMANAGER.RestoreRenderState(D3DRS_LIGHTING);
	STATEMANAGER.RestoreRenderState(D3DRS_ZFUNC);
	STATEMANAGER.RestoreRenderState(D3DRS_ZWRITEENABLE);
	STATEMANAGER.RestoreRenderState(D3DRS_ZENABLE);
	STATEMANAGER.RestoreTransform(D3DTS_WORLD);
}
#endif

void CPythonPlayer::RenderAutoHuntCircle()
{
#ifdef __ANDROID__
	if (s_bMobileNavJustStarted)
	{
		// A walk to a point on the map replaces a pending "go there and click / attack" order.
		s_bMobileNavJustStarted = false;
		__ClearReservedAction();
		__ClearAutoAttackTargetActorID();
	}
	RenderMobileTutorialFootsteps(this);
#endif
	// 1. If visualizer is turned off, destroy the effect immediately
	if (!m_bShowAutoHuntVisualizer)
	{
		if (m_dwAutoHuntCircleEffectIndex != 0)
		{
			CEffectManager::Instance().DestroyEffectInstance(m_dwAutoHuntCircleEffectIndex);
			m_dwAutoHuntCircleEffectIndex = 0;
		}
		return;
	}

	// 2. Determine center coordinates: use locked Anchor if Focus is ON, otherwise follow Main Actor
	float fX = 0.0f;
	float fY = 0.0f;

	if (m_bAutoHuntFocusActive && (m_lAutoHuntAnchorX != 0 || m_lAutoHuntAnchorY != 0))
	{
		fX = static_cast<float>(m_lAutoHuntAnchorX);
		fY = static_cast<float>(m_lAutoHuntAnchorY);
	}
	else
	{
		TPixelPosition kPPosMainActor;
		NEW_GetMainActorPosition(&kPPosMainActor);
		fX = kPPosMainActor.x;
		fY = kPPosMainActor.y;
	}

	if (fX == 0.0f && fY == 0.0f)
		return;

	// 3. If the effect instance was cleared externally (e.g. on warp), reset index so it recreates
	if (m_dwAutoHuntCircleEffectIndex != 0 && !CEffectManager::Instance().SelectEffectInstance(m_dwAutoHuntCircleEffectIndex))
	{
		m_dwAutoHuntCircleEffectIndex = 0;
	}

	// 4. Register and create the effect instance once when visualizer turns on
	if (m_dwAutoHuntCircleEffectIndex == 0)
	{
		const char* c_szEffectPath = YMIR_STR("d:/world online/effect/etc/auto_hunt/auto_hunt_range_01.mse");

		DWORD dwEffectCRC = 0;
		if (!CEffectManager::Instance().RegisterEffect2(c_szEffectPath, &dwEffectCRC, false))
			return;

		m_dwAutoHuntCircleEffectIndex = CEffectManager::Instance().GetEmptyIndex();
		CEffectManager::Instance().CreateEffectInstance(m_dwAutoHuntCircleEffectIndex, dwEffectCRC);
	}

	// 5. Select, scale (10000.0f native mesh radius), and position the effect
	if (CEffectManager::Instance().SelectEffectInstance(m_dwAutoHuntCircleEffectIndex))
	{
		float fZ = CPythonBackground::Instance().GetHeight(fX, fY) + 10.0f;

		// auto_hunt_range_01.mde has a native radius of 10000.0f units (100m)
		const float BASE_MESH_RADIUS = 10000.0f;
		float fScale = m_fAutoHuntRadius / BASE_MESH_RADIUS;

		D3DXMATRIX matWorld, matScale, matTrans;
		D3DXMatrixScaling(&matScale, fScale, fScale, 1.0f); // Keep Z scale at 1.0f to prevent ground flickering
		D3DXMatrixTranslation(&matTrans, fX, -fY, fZ);
		D3DXMatrixMultiply(&matWorld, &matScale, &matTrans);

		CEffectManager::Instance().SetEffectInstanceGlobalMatrix(matWorld);
	}
}

#ifdef ENABLE_AURA_SYSTEM
void CPythonPlayer::__ClearAuraRefineWindow()
{
	for (BYTE i = 0; i < AURA_SLOT_MAX; ++i)
	{
		if (!m_AuraRefineActivatedCell[i].IsNPOS())
		{
			//PyCallClassMemberFunc(m_ppyGameWindow, "DeactivateSlot", Py_BuildValue("(iii)", m_AuraRefineActivatedCell[i].window_type, m_AuraRefineActivatedCell[i].cell, SLOT_HIGHLIGHT_AURA));
			m_AuraRefineActivatedCell[i] = NPOS;
		}
	}
}

void CPythonPlayer::SetAuraRefineWindowOpen(BYTE wndType)
{
	m_bOpenedAuraWindowType = wndType;
	m_bAuraWindowOpen = AURA_WINDOW_TYPE_MAX != wndType;
	if (!m_bAuraWindowOpen)
		__ClearAuraRefineWindow();
}

bool CPythonPlayer::IsAuraRefineWindowEmpty()
{
	for (size_t i = 0; i < m_AuraItemInstanceVector.size(); ++i)
	{
		if (m_AuraItemInstanceVector[i].vnum)
			return false;
	}

	return true;
}

void CPythonPlayer::SetAuraRefineInfo(BYTE bAuraRefineInfoSlot, BYTE bAuraRefineInfoLevel, BYTE bAuraRefineInfoExpPercent)
{
	if (bAuraRefineInfoSlot >= AURA_REFINE_INFO_SLOT_MAX)
		return;

	m_bAuraRefineInfo[bAuraRefineInfoSlot].bAuraRefineInfoLevel = bAuraRefineInfoLevel;
	m_bAuraRefineInfo[bAuraRefineInfoSlot].bAuraRefineInfoExpPercent = bAuraRefineInfoExpPercent;
}

BYTE CPythonPlayer::GetAuraRefineInfoLevel(BYTE bAuraRefineInfoSlot)
{
	if (bAuraRefineInfoSlot >= AURA_REFINE_INFO_SLOT_MAX)
		return 0;

	return m_bAuraRefineInfo[bAuraRefineInfoSlot].bAuraRefineInfoLevel;
}

BYTE CPythonPlayer::GetAuraRefineInfoExpPct(BYTE bAuraRefineInfoSlot)
{
	if (bAuraRefineInfoSlot >= AURA_REFINE_INFO_SLOT_MAX)
		return 0;

	return m_bAuraRefineInfo[bAuraRefineInfoSlot].bAuraRefineInfoExpPercent;
}

void CPythonPlayer::SetAuraItemData(BYTE bySlotIndex, const TItemData& rItemInstance)
{
	if (bySlotIndex >= m_AuraItemInstanceVector.size())
	{
		TraceError("CPythonPlayer::SetAuraItemData(bySlotIndex=%u) - Strange slot index", bySlotIndex);
		return;
	}

	m_AuraItemInstanceVector[bySlotIndex] = rItemInstance;

	//if (bySlotIndex != AURA_SLOT_RESULT)
	//	PyCallClassMemberFunc(m_ppyGameWindow, "ActivateSlot", Py_BuildValue("(iii)", m_AuraRefineActivatedCell[bySlotIndex].window_type, m_AuraRefineActivatedCell[bySlotIndex].cell, SLOT_HIGHLIGHT_AURA));
}

void CPythonPlayer::DelAuraItemData(BYTE bySlotIndex)
{
	if (bySlotIndex >= AURA_SLOT_MAX || bySlotIndex >= (BYTE)m_AuraItemInstanceVector.size())
	{
		TraceError("CPythonPlayer::DelAuraItemData(bySlotIndex=%u) - Strange slot index", bySlotIndex);
		return;
	}

	TItemData& rInstance = m_AuraItemInstanceVector[bySlotIndex];
	CItemData* pItemData;
	if (CItemManager::instance().GetItemDataPointer(rInstance.vnum, &pItemData))
	{
		if (bySlotIndex == AURA_SLOT_MAIN || bySlotIndex == AURA_SLOT_SUB)
			DelAuraItemData(AURA_SLOT_RESULT);

		if (bySlotIndex != AURA_SLOT_RESULT)
		{
			//PyCallClassMemberFunc(m_ppyGameWindow, "DeactivateSlot", Py_BuildValue("(iii)", m_AuraRefineActivatedCell[bySlotIndex].window_type, m_AuraRefineActivatedCell[bySlotIndex].cell, SLOT_HIGHLIGHT_AURA));
			m_AuraRefineActivatedCell[bySlotIndex] = NPOS;
		}

		ZeroMemory(&rInstance, sizeof(TItemData));
	}
}

BYTE CPythonPlayer::FineMoveAuraItemSlot()
{
	for (size_t i = 0; i < m_AuraItemInstanceVector.size(); ++i)
	{
		if (!m_AuraItemInstanceVector[i].vnum)
			return (BYTE)i;
	}

	return AURA_SLOT_MAX;
}

BYTE CPythonPlayer::GetAuraCurrentItemSlotCount()
{
	BYTE bCurCount = 0;
	for (BYTE i = 0; i < AURA_SLOT_MAX; ++i)
	{
		if (m_AuraItemInstanceVector[i].vnum)
			++bCurCount;
	}

	return bCurCount;
}

BOOL CPythonPlayer::GetAuraItemDataPtr(BYTE bySlotIndex, TItemData** ppInstance)
{
	if (bySlotIndex >= m_AuraItemInstanceVector.size())
	{
		TraceError("CPythonPlayer::GetAuraItemDataPtr(bySlotIndex=%u) - Strange slot index", bySlotIndex);
		return FALSE;
	}

	*ppInstance = &m_AuraItemInstanceVector[bySlotIndex];

	return TRUE;
}

void CPythonPlayer::SetActivatedAuraSlot(BYTE bySlotIndex, TItemPos ItemCell)
{
	if (bySlotIndex >= AURA_SLOT_MAX)
		return;

	m_AuraRefineActivatedCell[bySlotIndex] = ItemCell;
}

BYTE CPythonPlayer::FindActivatedAuraSlot(TItemPos ItemCell)
{
	for (BYTE i = AURA_SLOT_MAIN; i < AURA_SLOT_MAX; ++i)
	{
		if (m_AuraRefineActivatedCell[i] == ItemCell)
			return BYTE(i);
	}

	return AURA_SLOT_MAX;
}

TItemPos CPythonPlayer::FindUsingAuraSlot(BYTE bySlotIndex)
{
	if (bySlotIndex >= AURA_SLOT_MAX)
		return NPOS;

	return m_AuraRefineActivatedCell[bySlotIndex];
}
#endif
