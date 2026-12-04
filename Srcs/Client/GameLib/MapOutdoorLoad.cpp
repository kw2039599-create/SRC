#include "StdAfx.h"
#include "MapOutdoor.h"
#include "AreaTerrain.h"
#include "AreaLoaderThread.h"
#include "../eterLib/ResourceManager.h"
#include "../EterPack/EterPackManager.h"

//CAreaLoaderThread CMapOutdoor::ms_AreaLoaderThread;

#if defined(__BL_ENVIRONMENT_EFFECT_OPTION__)
bool CMapOutdoor::LoadSetting(bool bSnowTexture)
{
	std::string strFileName = GetMapDataDirectory() + "\\Setting.txt";

	CTokenVectorMap stTokenVectorMap;

	if (!LoadMultipleTextData(strFileName.c_str(), stTokenVectorMap))
	{
		TraceError("MapOutdoor::LoadSetting(c_szFileName=%s) - LoadMultipleTextData", strFileName.c_str());
		return false;
	}

	if (stTokenVectorMap.end() == stTokenVectorMap.find("textureset"))
	{
		TraceError("MapOutdoor::LoadSetting(c_szFileName=%s) - FIND 'textureset' - FAILED", strFileName.c_str());
		return false;
	}

	if (stTokenVectorMap.end() != stTokenVectorMap.find("terrainvisible"))
	{
		m_bSettingTerrainVisible = (bool)(atoi(stTokenVectorMap["terrainvisible"][0].c_str()) != 0);
	}
	else
	{
		m_bSettingTerrainVisible = true;
	}

	std::string strTextureSet;
	TTokenVector& rkVec_strToken = stTokenVectorMap["textureset"];
	if (!rkVec_strToken.empty())
	{
		strTextureSet = rkVec_strToken[0];
	}

	m_fTerrainTexCoordBase = 1.0f / (float)(CTerrainImpl::PATCH_XSIZE * CTerrainImpl::CELLSCALE);

	std::string stTextureSetFileName = strTextureSet;

	if (0 != stTextureSetFileName.find_first_of("textureset", 0))
	{
		if (bSnowTexture)
			stTextureSetFileName = "textureset\\snow\\snow_" + strTextureSet;
		else
			stTextureSetFileName = "textureset\\" + strTextureSet;
	}
	else
	{
		if (bSnowTexture)
			stTextureSetFileName = "textureset\\snow\\snow_" + stTextureSetFileName.substr(11);
	}

	if (!m_TextureSet.Load(stTextureSetFileName.c_str(), m_fTerrainTexCoordBase))
	{
		TraceError("MapOutdoor::LoadSetting(c_szFileName=%s) - LOAD TEXTURE SET(%s) ERROR", strFileName.c_str(), stTextureSetFileName.c_str());
		return false;
	}

	CTerrain::SetTextureSet(&m_TextureSet);
	return true;
}
#endif

bool CMapOutdoor::Load(float x, float y, float z)
{
	Destroy();

	CEterPackManager& rkPackMgr=CEterPackManager::Instance();
	{
		static std::string s_strOldPathName="";

		std::string c_rstrNewPathName=GetName()+"\\cache";

		s_strOldPathName=c_rstrNewPathName;
	}

	std::string strFileName = GetMapDataDirectory() + "\\Setting.txt";

	if (!LoadSetting(strFileName.c_str()))
		TraceError("CMapOutdoor::Load : LoadSetting(%s) Failed", strFileName.c_str());

#ifdef WORLD_EDITOR // @fixme015
	if (!LoadMonsterAreaInfo())
		TraceError("CMapOutdoor::Load - LoadMonsterAreaInfo ERROR");
#endif

	CreateTerrainPatchProxyList();
	BuildQuadTree();
	LoadWaterTexture();
	CreateCharacterShadowTexture();

	m_lOldReadX = -1;

	CSpeedTreeForestDirectX8::Instance().SetRenderingDevice(ms_lpd3dDevice);

	Update(x, y, z);

	__HeightCache_Init();

	// LOCAL_ENVIRONMENT_DATA
	std::string local_envDataName = GetMapDataDirectory() + "\\" + m_settings_envDataName;
	if (rkPackMgr.isExist(local_envDataName.c_str()))
	{
		m_envDataName = local_envDataName;
	}
	else
	{
		const std::string& c_rstrEnvironmentRoot = YMIR_STR("d:/world online/environment/");
		const std::string& c_rstrMapName = GetName();
		m_envDataName = c_rstrEnvironmentRoot + m_settings_envDataName;

		if (0 == m_envDataName.compare(c_rstrEnvironmentRoot))
		{
			const std::string& strAppendName = c_rstrMapName.substr(c_rstrMapName.size() - 2, 2);
			m_envDataName = c_rstrEnvironmentRoot + strAppendName + ".msenv";
		}
	}
	// LOCAL_ENVIRONMENT_DATA_END
	return true;
}

std::string& CMapOutdoor::GetEnvironmentDataName()
{
	return m_envDataName;
}

bool CMapOutdoor::isTerrainLoaded(WORD wX, WORD wY)
{
	for (DWORD i = 0; i < m_TerrainVector.size(); ++i)
	{
		CTerrain * pTerrain = m_TerrainVector[i];
		WORD usCoordX, usCoordY;
		pTerrain->GetCoordinate(&usCoordX, &usCoordY);

		if (usCoordX == wX && usCoordY == wY)
			return true;
	}
	return false;
}

bool CMapOutdoor::isAreaLoaded(WORD wX, WORD wY)
{
	for (DWORD i = 0; i < m_AreaVector.size(); ++i)
	{
		CArea * pArea = m_AreaVector[i];
		WORD usCoordX, usCoordY;
		pArea->GetCoordinate(&usCoordX, &usCoordY);

		if (usCoordX == wX && usCoordY == wY)
			return true;
	}
	return false;
}

void CMapOutdoor::AssignTerrainPtr()
{
	OnPreAssignTerrainPtr();

	short sReferenceCoordMinX, sReferenceCoordMaxX, sReferenceCoordMinY, sReferenceCoordMaxY;
	sReferenceCoordMinX = max(m_CurCoordinate.m_sTerrainCoordX - LOAD_SIZE_WIDTH, 0);
	sReferenceCoordMaxX = min(m_CurCoordinate.m_sTerrainCoordX + LOAD_SIZE_WIDTH, m_sTerrainCountX - 1);
	sReferenceCoordMinY = max(m_CurCoordinate.m_sTerrainCoordY - LOAD_SIZE_WIDTH, 0);
	sReferenceCoordMaxY = min(m_CurCoordinate.m_sTerrainCoordY + LOAD_SIZE_WIDTH, m_sTerrainCountY - 1);

	DWORD i;
	for (i = 0; i < AROUND_AREA_NUM; ++i)
	{
		m_pArea[i] = NULL;
		m_pTerrain[i] = NULL;
	}

	for (i = 0; i < m_TerrainVector.size(); ++i)
	{
		CTerrain * pTerrain = m_TerrainVector[i];
		WORD usCoordX, usCoordY;
		pTerrain->GetCoordinate(&usCoordX, &usCoordY);

		if (usCoordX >= sReferenceCoordMinX &&
			usCoordX <= sReferenceCoordMaxX &&
			usCoordY >= sReferenceCoordMinY &&
			usCoordY <= sReferenceCoordMaxY)
		{
			m_pTerrain[(usCoordY - m_CurCoordinate.m_sTerrainCoordY + LOAD_SIZE_WIDTH) * 3 +
				(usCoordX - m_CurCoordinate.m_sTerrainCoordX + LOAD_SIZE_WIDTH) ] = pTerrain;
		}
	}

	for (i = 0; i < m_AreaVector.size(); ++i)
	{
		CArea * pArea = m_AreaVector[i];
		WORD usCoordX, usCoordY;
		pArea->GetCoordinate(&usCoordX, &usCoordY);

		if (usCoordX >= sReferenceCoordMinX &&
			usCoordX <= sReferenceCoordMaxX &&
			usCoordY >= sReferenceCoordMinY &&
			usCoordY <= sReferenceCoordMaxY)
		{
			m_pArea[(usCoordY - m_CurCoordinate.m_sTerrainCoordY + LOAD_SIZE_WIDTH) * 3 +
				(usCoordX - m_CurCoordinate.m_sTerrainCoordX + LOAD_SIZE_WIDTH) ] = pArea;
		}
	}
}

bool CMapOutdoor::LoadArea(WORD wAreaCoordX, WORD wAreaCoordY, WORD wCellCoordX, WORD wCellCoordY)
{
	if (isAreaLoaded(wAreaCoordX, wAreaCoordY))
		return true;
#ifdef _DEBUG
	DWORD dwStartTime = ELTimer_GetMSec();
#endif
	unsigned long ulID = (unsigned long) (wAreaCoordX) * 1000L + (unsigned long) (wAreaCoordY);
	char szAreaPathName[64+1];
	_snprintf(szAreaPathName, sizeof(szAreaPathName), "%s\\%06u\\", GetMapDataDirectory().c_str(), ulID);

	CArea * pArea = CArea::New();
	pArea->SetMapOutDoor(this);
#ifdef _DEBUG
	Tracef("CMapOutdoor::LoadArea1 %d\n", ELTimer_GetMSec() - dwStartTime);
	dwStartTime = ELTimer_GetMSec();
#endif

	pArea->SetCoordinate(wAreaCoordX, wAreaCoordY);
	if ( !pArea->Load(szAreaPathName) )
		TraceError(" CMapOutdoor::LoadArea(%d, %d) LoadShadowMap ERROR", wAreaCoordX, wAreaCoordY);

#ifdef _DEBUG
	Tracef("CMapOutdoor::LoadArea2 %d\n", ELTimer_GetMSec() - dwStartTime);
	dwStartTime = ELTimer_GetMSec();
#endif

	m_AreaVector.push_back(pArea);

	pArea->EnablePortal(m_bEnablePortal);
#ifdef _DEBUG
	Tracef("CMapOutdoor::LoadArea3 %d\n", ELTimer_GetMSec() - dwStartTime);
#endif

	return true;
}

bool CMapOutdoor::LoadTerrain(WORD wTerrainCoordX, WORD wTerrainCoordY, WORD wCellCoordX, WORD wCellCoordY)
{
	if (isTerrainLoaded(wTerrainCoordX, wTerrainCoordY))
		return true;

	//////////////////////////////////////////////////////////////////////////
	DWORD dwStartTime = ELTimer_GetMSec();

	unsigned long ulID = (unsigned long) (wTerrainCoordX) * 1000L + (unsigned long) (wTerrainCoordY);
	char filename[256];
	sprintf(filename, "%s\\%06u\\AreaProperty.txt", GetMapDataDirectory().c_str(), ulID);

	CTokenVectorMap stTokenVectorMap;

	if (!LoadMultipleTextData(filename, stTokenVectorMap))
	{
		TraceError("CMapOutdoor::LoadTerrain AreaProperty Read Error\n");
		return false;
	}

	if (stTokenVectorMap.end() == stTokenVectorMap.find("scripttype"))
	{
		TraceError("CMapOutdoor::LoadTerrain AreaProperty FileFormat Error 1\n");
		return false;
	}

	if (stTokenVectorMap.end() == stTokenVectorMap.find("areaname"))
	{
		TraceError("CMapOutdoor::LoadTerrain AreaProperty FileFormat Error 2\n");
		return false;
	}

	const std::string & c_rstrType = stTokenVectorMap["scripttype"][0];
	const std::string & c_rstrAreaName = stTokenVectorMap["areaname"][0];

	if (c_rstrType != "AreaProperty")
	{
		TraceError("CMapOutdoor::LoadTerrain AreaProperty FileFormat Error 3\n");
		return false;
	}

	CTerrain * pTerrain = CTerrain::New();

	pTerrain->Clear();
	pTerrain->SetMapOutDoor(this);

	pTerrain->SetCoordinate(wTerrainCoordX, wTerrainCoordY);

	pTerrain->CopySettingFromGlobalSetting();

	char szRawHeightFieldname[64+1];
	char szWaterMapName[64+1];
	char szAttrMapName[64+1];
	char szShadowTexName[64+1];
	char szShadowMapName[64+1];
	char szMiniMapTexName[64+1];
	char szSplatName[64+1];

	_snprintf(szRawHeightFieldname, sizeof(szRawHeightFieldname), "%s\\%06u\\height.raw", GetMapDataDirectory().c_str(), ulID);
	_snprintf(szSplatName, sizeof(szSplatName), "%s\\%06u\\tile.raw", GetMapDataDirectory().c_str(), ulID);
	_snprintf(szAttrMapName, sizeof(szAttrMapName), "%s\\%06u\\attr.atr", GetMapDataDirectory().c_str(), ulID);
	_snprintf(szWaterMapName, sizeof(szWaterMapName), "%s\\%06u\\water.wtr", GetMapDataDirectory().c_str(), ulID);
	_snprintf(szShadowTexName, sizeof(szShadowTexName), "%s\\%06u\\shadowmap.dds", GetMapDataDirectory().c_str(), ulID);
	_snprintf(szShadowMapName, sizeof(szShadowMapName), "%s\\%06u\\shadowmap.raw", GetMapDataDirectory().c_str(), ulID);
	_snprintf(szMiniMapTexName, sizeof(szMiniMapTexName), "%s\\%06u\\minimap.dds", GetMapDataDirectory().c_str(), ulID);

	if(!pTerrain->LoadWaterMap(szWaterMapName))
		TraceError(" CMapOutdoor::LoadTerrain(%d, %d) LoadWaterMap ERROR", wTerrainCoordX, wTerrainCoordY);

	if (!pTerrain->LoadHeightMap(szRawHeightFieldname))
		TraceError(" CMapOutdoor::LoadTerrain(%d, %d) LoadHeightMap ERROR", wTerrainCoordX, wTerrainCoordY);

	if (!pTerrain->LoadAttrMap(szAttrMapName))
		TraceError(" CMapOutdoor::LoadTerrain(%d, %d) LoadAttrMap ERROR", wTerrainCoordX, wTerrainCoordY);

	if (!pTerrain->RAW_LoadTileMap(szSplatName))
		TraceError(" CMapOutdoor::LoadTerrain(%d, %d) RAW_LoadTileMap ERROR", wTerrainCoordX, wTerrainCoordY);

	pTerrain->LoadShadowTexture(szShadowTexName);

	if (!pTerrain->LoadShadowMap(szShadowMapName))
		TraceError(" CMapOutdoor::LoadTerrain(%d, %d) LoadShadowMap ERROR", wTerrainCoordX, wTerrainCoordY);

	pTerrain->LoadMiniMapTexture(szMiniMapTexName);
	pTerrain->SetName(c_rstrAreaName.c_str());
	pTerrain->CalculateTerrainPatch();

	pTerrain->SetReady();

	Tracef("CMapOutdoor::LoadTerrain %d\n", ELTimer_GetMSec() - dwStartTime);

	m_TerrainVector.push_back(pTerrain);

	return true;
}

bool CMapOutdoor::LoadSetting(const char * c_szFileName)
{
	CTokenVectorMap stTokenVectorMap;

	if (!LoadMultipleTextData(c_szFileName, stTokenVectorMap))
	{
		TraceError("MapOutdoor::LoadSetting(c_szFileName=%s) - LoadMultipleTextData", c_szFileName);
		return false;
	}

	if (stTokenVectorMap.end() == stTokenVectorMap.find("scripttype"))
	{
		TraceError("MapOutdoor::LoadSetting(c_szFileName=%s) - FIND 'scripttype' - FAILED", c_szFileName);
		return false;
	}

	if (stTokenVectorMap.end() == stTokenVectorMap.find("viewradius"))
	{
		TraceError("MapOutdoor::LoadSetting(c_szFileName=%s) - FIND 'viewradius' - FAILED", c_szFileName);
		return false;
	}

	if (stTokenVectorMap.end() == stTokenVectorMap.find("cellscale"))
	{
		TraceError("MapOutdoor::LoadSetting(c_szFileName=%s) - FIND 'cellscale' - FAILED", c_szFileName);
		return false;
	}

	if (stTokenVectorMap.end() == stTokenVectorMap.find("heightscale"))
	{
		TraceError("MapOutdoor::LoadSetting(c_szFileName=%s) - FIND 'heightscale' - FAILED", c_szFileName);
		return false;
	}

	if (stTokenVectorMap.end() == stTokenVectorMap.find("mapsize"))
	{
		TraceError("MapOutdoor::LoadSetting(c_szFileName=%s) - FIND 'mapsize' - FAILED", c_szFileName);
		return false;
	}

	if (stTokenVectorMap.end() == stTokenVectorMap.find("textureset"))
	{
		TraceError("MapOutdoor::LoadSetting(c_szFileName=%s) - FIND 'textureset' - FAILED", c_szFileName);
		return false;
	}

	if (stTokenVectorMap.end() != stTokenVectorMap.find("terrainvisible"))
	{
		m_bSettingTerrainVisible = (bool) (atoi(stTokenVectorMap["terrainvisible"][0].c_str()) != 0);
	}
	else
	{
		m_bSettingTerrainVisible = true;
	}

	const std::string & c_rstrType = stTokenVectorMap["scripttype"][0];
	const std::string & c_rstrViewRadius = stTokenVectorMap["viewradius"][0];
	//const std::string & c_rstrCellScale = stTokenVectorMap["cellscale"][0];
	const std::string & c_rstrHeightScale = stTokenVectorMap["heightscale"][0];
	const std::string & c_rstrMapSizeX = stTokenVectorMap["mapsize"][0];
	const std::string & c_rstrMapSizeY = stTokenVectorMap["mapsize"][1];

	std::string strTextureSet;
	TTokenVector & rkVec_strToken = stTokenVectorMap["textureset"];
	if (!rkVec_strToken.empty())
	{
		strTextureSet = rkVec_strToken[0];
	}

	if (c_rstrType != "MapSetting")
	{
		TraceError("MapOutdoor::LoadSetting(c_szFileName=%s) - Resourse Type ERROR", c_szFileName);
		return false;
	}

	m_lViewRadius = atol(c_rstrViewRadius.c_str());

#ifdef WORLD_EDITOR
	m_lViewRadius <<= 1;
#endif

	if (0L >= m_lViewRadius)
	{
		TraceError("MapOutdoor::LoadSetting(c_szFileName=%s) - VIEWRADIUS IS NOT GREATER THAN 0", c_szFileName);
		return false;
	}

	m_fHeightScale = atof(c_rstrHeightScale.c_str());

	SetTerrainCount(atoi(c_rstrMapSizeX.c_str()), atoi(c_rstrMapSizeY.c_str()));

	m_fTerrainTexCoordBase = 1.0f / (float) (CTerrainImpl::PATCH_XSIZE * CTerrainImpl::CELLSCALE);

	if (stTokenVectorMap.end() != stTokenVectorMap.find("baseposition"))
	{
		const std::string & c_rstrMapBaseX = stTokenVectorMap["baseposition"][0];
		const std::string & c_rstrMapBaseY = stTokenVectorMap["baseposition"][1];
		SetBaseXY((DWORD)atol(c_rstrMapBaseX.c_str()), (DWORD)atol(c_rstrMapBaseY.c_str()));
	}

	std::string stTextureSetFileName = strTextureSet;

	if (0 != stTextureSetFileName.find_first_of("textureset", 0))
		stTextureSetFileName = "textureset\\"+strTextureSet;

 	if (!m_TextureSet.Load(stTextureSetFileName.c_str(), m_fTerrainTexCoordBase))
	{
#ifdef WORLD_EDITOR
		LogBoxf("TextureSet not successfully applied to [%s].\nTexture not found [%s].", c_szFileName, stTextureSetFileName.c_str());
#else
		TraceError("MapOutdoor::LoadSetting(c_szFileName=%s) - LOAD TEXTURE SET(%s) ERROR", c_szFileName, stTextureSetFileName.c_str());
		return false;
#endif
	}

	CTerrain::SetTextureSet(&m_TextureSet);

	if (stTokenVectorMap.end() != stTokenVectorMap.find("environment"))
	{
		const CTokenVector & c_rEnvironmentVector = stTokenVectorMap["environment"];
		if (!c_rEnvironmentVector.empty())
			m_settings_envDataName = c_rEnvironmentVector[0];
		else
			TraceError("CMapOutdoor::LoadSetting(c_szFileName=%s) - Failed to load environment data\n", c_szFileName);
	}

	m_fWaterTexCoordBase = 1.0f / (float)(CTerrainImpl::CELLSCALE * 4);

	D3DXMatrixScaling(&m_matSplatAlpha,
		+m_fTerrainTexCoordBase * 2.0f * (float)(CTerrainImpl::PATCH_XSIZE) / (float)(CTerrainImpl::SPLATALPHA_RAW_XSIZE-2),
		-m_fTerrainTexCoordBase * 2.0f * (float)(CTerrainImpl::PATCH_YSIZE) / (float)(CTerrainImpl::SPLATALPHA_RAW_XSIZE-2),
		0.0f);
	m_matSplatAlpha._41 = m_fTerrainTexCoordBase * 4.6f;
	m_matSplatAlpha._42 = m_fTerrainTexCoordBase * 4.6f;

	D3DXMatrixScaling(&m_matStaticShadow,
		+m_fTerrainTexCoordBase * ((float) CTerrainImpl::PATCH_XSIZE / CTerrainImpl::XSIZE),
		-m_fTerrainTexCoordBase * ((float) CTerrainImpl::PATCH_YSIZE / CTerrainImpl::XSIZE),
		0.0f);
	m_matStaticShadow._41 = 0.0f;
	m_matStaticShadow._42 = 0.0f;

	D3DXMatrixScaling(&m_matDynamicShadowScale, 1.0f / 2550.0f, -1.0f / 2550.0f, 1.0f);
	m_matDynamicShadowScale._41 = 0.5f;
	m_matDynamicShadowScale._42 = 0.5f;

	// Transform
	D3DXMatrixScaling(&m_matBuildingTransparent, 1.0f / ((float)ms_iWidth), -1.0f / ((float)ms_iHeight), 1.0f);
	m_matBuildingTransparent._41 = 0.5f;
	m_matBuildingTransparent._42 = 0.5f;
	return true;
}

bool CMapOutdoor::LoadMonsterAreaInfo()
{
	RemoveAllMonsterAreaInfo();

	char c_szFileName[256];
	sprintf(c_szFileName, "%s\\regen.txt", GetMapDataDirectory().c_str());

	LPCVOID pModelData;
	CMappedFile File;

	if (!CEterPackManager::Instance().Get(File, c_szFileName, &pModelData))
	{
		//TraceError(" CMapOutdoorAccessor::LoadMonsterAreaInfo Load File %s ERROR", c_szFileName);
		return false;
	}

	CMemoryTextFileLoader textFileLoader;
	CTokenVector stTokenVector;

	textFileLoader.Bind(File.Size(), pModelData);

	for (DWORD i = 0; i < textFileLoader.GetLineCount(); ++i)
	{
		if (!textFileLoader.SplitLine(i, &stTokenVector))
			continue;

		stl_lowers(stTokenVector[0]);

		// Start or End
		if (0 == stTokenVector[0].compare("m") || 0 == stTokenVector[0].compare("g"))
		{
			if (stTokenVector.size() < 11)
			{
				TraceError("CMapOutdoorAccessor::LoadMonsterAreaInfo Get MonsterInfo File Format ERROR! continue....");
				continue;
			}

			CMonsterAreaInfo::EMonsterAreaInfoType eMonsterAreaInfoType;
			if (0 == stTokenVector[0].compare("m"))
			{
				eMonsterAreaInfoType = CMonsterAreaInfo::MONSTERAREAINFOTYPE_MONSTER;
			}
			else if (0 == stTokenVector[0].compare("g"))
			{
				eMonsterAreaInfoType = CMonsterAreaInfo::MONSTERAREAINFOTYPE_GROUP;
			}
			else
			{
				TraceError("CMapOutdoorAccessor::LoadMonsterAreaInfo Get MonsterInfo Data ERROR! continue....");
				continue;
			}

			const std::string & c_rstrOriginX	= stTokenVector[1].c_str();
			const std::string & c_rstrOriginY	= stTokenVector[2].c_str();
			const std::string & c_rstrSizeX		= stTokenVector[3].c_str();
			const std::string & c_rstrSizeY		= stTokenVector[4].c_str();
			const std::string & c_rstrZ			= stTokenVector[5].c_str();
			const std::string & c_rstrDir		= stTokenVector[6].c_str();
			const std::string & c_rstrTime		= stTokenVector[7].c_str();
			const std::string & c_rstrPercent	= stTokenVector[8].c_str();
			const std::string & c_rstrCount		= stTokenVector[9].c_str();
			const std::string & c_rstrVID		= stTokenVector[10].c_str();

			long lOriginX, lOriginY, lSizeX, lSizeY, lZ, lTime, lPercent;
			CMonsterAreaInfo::EMonsterDir eMonsterDir;
			DWORD dwMonsterCount;
			DWORD dwMonsterVID;

			lOriginX		= atol(c_rstrOriginX.c_str());
			lOriginY		= atol(c_rstrOriginY.c_str());
			lSizeX			= atol(c_rstrSizeX.c_str());
			lSizeY			= atol(c_rstrSizeY.c_str());
			lZ				= atol(c_rstrZ.c_str());
			eMonsterDir		= (CMonsterAreaInfo::EMonsterDir) atoi(c_rstrDir.c_str());
			lTime			= atol(c_rstrTime.c_str());
			lPercent		= atol(c_rstrPercent.c_str());
			dwMonsterCount	= (DWORD) atoi(c_rstrCount.c_str());
			dwMonsterVID	= (DWORD) atoi(c_rstrVID.c_str());

//			lOriginX -= m_dwBaseX / 100;
//			lOriginY -= m_dwBaseY / 100;

			CMonsterAreaInfo * pMonsterAreaInfo = AddMonsterAreaInfo(lOriginX, lOriginY, lSizeX, lSizeY);
			pMonsterAreaInfo->SetMonsterAreaInfoType(eMonsterAreaInfoType);
			if (CMonsterAreaInfo::MONSTERAREAINFOTYPE_MONSTER == eMonsterAreaInfoType)
				pMonsterAreaInfo->SetMonsterVID(dwMonsterVID);
			else if (CMonsterAreaInfo::MONSTERAREAINFOTYPE_GROUP == eMonsterAreaInfoType)
				pMonsterAreaInfo->SetMonsterGroupID(dwMonsterVID);
			pMonsterAreaInfo->SetMonsterCount(dwMonsterCount);
			pMonsterAreaInfo->SetMonsterDirection(eMonsterDir);
		}
	}

	return true;
}
#ifdef __ANDROID__
#include <algorithm>
// ---------------------------------------------------------------------------------------------
// Mobile snow cover (see MapOutdoor.h). Mobile only; the PC build compiles none of this.
// ---------------------------------------------------------------------------------------------
static bool MobileSnowIsGameSnowSet(const char * c_szFileName)
{
	// the game's own snow option swapped the whole set already: nothing to mix in
	std::string strName = c_szFileName ? c_szFileName : "";
	for (size_t i = 0; i < strName.size(); ++i)
	{
		char c = strName[i];
		if (c == '/')
			c = '\\';
		else if (c >= 'A' && c <= 'Z')
			c = (char)(c - 'A' + 'a');
		strName[i] = c;
	}
	return strName.find("snow\\snow_") != std::string::npos;
}

bool CMapOutdoor::CMobileSnowTextureSet::Begin(const char * c_szFileName, float fTerrainTexCoordBase)
{
	Reset();

	CTokenVectorMap stTokenVectorMap;
	if (!LoadMultipleTextData(c_szFileName, stTokenVectorMap))
		return false;

	CTokenVectorMap::iterator itCount = stTokenVectorMap.find("texturecount");
	if (stTokenVectorMap.end() == itCount || itCount->second.empty())
		return false;

	const long lCount = atol(itCount->second[0].c_str());
	if (lCount <= 0 || lCount > 255)
		return false;

	Create();
	m_Textures.resize(lCount + 1);
	m_fTexCoordBase = fTerrainTexCoordBase;

	char szTextureName[32 + 1];
	for (long i = 0; i < lCount; ++i)
	{
		_snprintf(szTextureName, sizeof(szTextureName), "texture%03ld", i + 1);

		CTokenVectorMap::iterator it = stTokenVectorMap.find(szTextureName);
		if (stTokenVectorMap.end() == it || it->second.size() < 8)
			continue;

		const CTokenVector & c_rkVec = it->second;
		SPending kPending;
		kPending.dwIndex = (DWORD)(i + 1);
		kPending.strFileName = c_rkVec[0];
		kPending.fUScale = (float)atof(c_rkVec[1].c_str());
		kPending.fVScale = (float)atof(c_rkVec[2].c_str());
		kPending.fUOffset = (float)atof(c_rkVec[3].c_str());
		kPending.fVOffset = (float)atof(c_rkVec[4].c_str());
		kPending.bSplat = 0 != atoi(c_rkVec[5].c_str());
		kPending.usBegin = static_cast<unsigned short>(atoi(c_rkVec[6].c_str()));
		kPending.usEnd = static_cast<unsigned short>(atoi(c_rkVec[7].c_str()));
		if (kPending.strFileName.empty())
			continue;
		m_kVec_kPending.push_back(kPending);
	}

	m_stFileName.assign(c_szFileName);
	return true;
}

bool CMapOutdoor::CMobileSnowTextureSet::Step(int iMaxNewFiles, LPDIRECT3DTEXTURE8 * ppNewTexture)
{
	// same as CTextureSet::SetTexture, but spread over many frames so loading never stalls the game:
	// reading and decoding a picture file is the slow part, entries that reuse a picture cost nothing
	while (m_uNext < m_kVec_kPending.size())
	{
		const SPending & c_rkPending = m_kVec_kPending[m_uNext];

		const bool bNewFile = (std::find(m_kVec_strLoadedFile.begin(), m_kVec_strLoadedFile.end(), c_rkPending.strFileName) == m_kVec_strLoadedFile.end());
		if (bNewFile)
		{
			if (iMaxNewFiles <= 0)
				break;
			--iMaxNewFiles;
			m_kVec_strLoadedFile.push_back(c_rkPending.strFileName);
		}
		++m_uNext;

		if (c_rkPending.dwIndex >= m_Textures.size())
			continue;

		CResource * pResource = CResourceManager::Instance().GetResourcePointer(c_rkPending.strFileName.c_str());
		if (!pResource || !pResource->IsType(CGraphicImage::Type()))
			continue;

		TTerrainTexture & tex = m_Textures[c_rkPending.dwIndex];
		tex.stFilename = c_rkPending.strFileName;
		tex.UScale = c_rkPending.fUScale;
		tex.VScale = c_rkPending.fVScale;
		tex.UOffset = c_rkPending.fUOffset;
		tex.VOffset = c_rkPending.fVOffset;
		tex.bSplat = c_rkPending.bSplat;
		tex.Begin = c_rkPending.usBegin;
		tex.End = c_rkPending.usEnd;
		tex.ImageInstance.SetImagePointer(static_cast<CGraphicImage *>(pResource));
		CGraphicTexture * pTexture = tex.ImageInstance.GetTexturePointer();
		tex.pd3dTexture = pTexture ? pTexture->GetD3DTexture() : NULL;
		if (bNewFile && ppNewTexture)
			*ppNewTexture = tex.pd3dTexture;

		D3DXMatrixScaling(&tex.m_matTransform, m_fTexCoordBase * tex.UScale, -m_fTexCoordBase * tex.VScale, 0.0f);
		tex.m_matTransform._41 = tex.UOffset;
		tex.m_matTransform._42 = -tex.VOffset;
	}
	return IsLoaded();
}

void CMapOutdoor::CMobileSnowTextureSet::Reset()
{
	Clear();
	m_kVec_kPending.clear();
	m_kVec_strLoadedFile.clear();
	m_uNext = 0;
	m_stFileName.clear();
}

LPDIRECT3DTEXTURE8 CMapOutdoor::CMobileSnowTextureSet::GetSnowD3DTexture(DWORD dwIndex)
{
	if (dwIndex == 0 || dwIndex >= m_Textures.size())
		return NULL;
	// asked every draw (not cached): stays right if the texture is re-created after the app resumes
	CGraphicTexture * pTexture = m_Textures[dwIndex].ImageInstance.GetTexturePointer();
	return pTexture ? pTexture->GetD3DTexture() : NULL;
}

const TTerrainTexture * CMapOutdoor::CMobileSnowTextureSet::GetSnowTexture(DWORD dwIndex)
{
	if (dwIndex == 0 || dwIndex >= m_Textures.size())
		return NULL;
	return &m_Textures[dwIndex];
}

void CMapOutdoor::__MobileSnowReset()
{
	m_kMobileSnowSet.Reset();
	m_iMobileSnowState = MOBILE_SNOW_NONE;
	m_strMobileSnowBaseSet.clear();
	m_fMobileSnowDrawCover = 0.0f;
	m_dwMobileSnowIdleSince = 0;
	m_iMobileSnowLoadWait = 0;
	m_pMobileSnowWarmTexture = NULL;
}

bool CMapOutdoor::__MobileSnowGetSetFileName(std::string & rstrFileName)
{
	// the same file the game's snow option loads (LoadSetting(true))
	std::string strFileName = GetMapDataDirectory() + "\\Setting.txt";

	CTokenVectorMap stTokenVectorMap;
	if (!LoadMultipleTextData(strFileName.c_str(), stTokenVectorMap))
		return false;

	CTokenVectorMap::iterator it = stTokenVectorMap.find("textureset");
	if (stTokenVectorMap.end() == it || it->second.empty())
		return false;

	const std::string strTextureSet = it->second[0];
	if (strTextureSet.empty())
		return false;

	if (0 != strTextureSet.find_first_of("textureset", 0))
		rstrFileName = "textureset\\snow\\snow_" + strTextureSet;
	else if (strTextureSet.size() > 11)
		rstrFileName = "textureset\\snow\\snow_" + strTextureSet.substr(11);
	else
		return false;
	return true;
}

void CMapOutdoor::MobileSetSnowCover(float fCover, bool bWanted)
{
	if (!(fCover > 0.0f))		// also catches NaN
		fCover = 0.0f;
	if (fCover > 1.0f)
		fCover = 1.0f;
	if (fCover > 0.0f)
		bWanted = true;

	m_fMobileSnowDrawCover = 0.0f;

	const char * c_szBaseSet = m_TextureSet.GetFileName();
	if (!c_szBaseSet)
		c_szBaseSet = "";

	// another map (or the game's snow option) replaced the normal set: start over
	if (m_iMobileSnowState != MOBILE_SNOW_NONE && m_strMobileSnowBaseSet != c_szBaseSet)
		__MobileSnowReset();

	if (!bWanted)
	{
		// keep the set for a while (snow often comes back), then give the memory back
		if (m_iMobileSnowState == MOBILE_SNOW_LOADING || m_iMobileSnowState == MOBILE_SNOW_READY)
		{
			const DWORD dwNow = ELTimer_GetMSec();
			if (m_dwMobileSnowIdleSince == 0)
				m_dwMobileSnowIdleSince = dwNow ? dwNow : 1;
			else if (dwNow - m_dwMobileSnowIdleSince > 60000)
				__MobileSnowReset();
		}
		return;
	}
	m_dwMobileSnowIdleSince = 0;

	if (m_iMobileSnowState == MOBILE_SNOW_NONE)
	{
		m_strMobileSnowBaseSet = c_szBaseSet;
		m_iMobileSnowState = MOBILE_SNOW_UNAVAILABLE;	// until everything below worked

		if (!*c_szBaseSet || MobileSnowIsGameSnowSet(c_szBaseSet))
			return;

		std::string strSnowSet;
		if (!__MobileSnowGetSetFileName(strSnowSet) || !m_kMobileSnowSet.Begin(strSnowSet.c_str(), m_fTerrainTexCoordBase))
		{
			m_kMobileSnowSet.Reset();
			return;
		}
		if (m_kMobileSnowSet.GetTextureCount() != m_TextureSet.GetTextureCount())
		{
			// the snow set does not match this map's textures one to one: leave the ground alone
			TraceError("CMapOutdoor::MobileSetSnowCover - %s has %u textures, %s has %u", strSnowSet.c_str(),
				(unsigned)m_kMobileSnowSet.GetTextureCount(), c_szBaseSet, (unsigned)m_TextureSet.GetTextureCount());
			m_kMobileSnowSet.Reset();
			return;
		}
		m_iMobileSnowState = MOBILE_SNOW_LOADING;
	}

	if (m_iMobileSnowState == MOBILE_SNOW_LOADING)
	{
		// one new picture file every 6th frame; it is sent to the GPU after this frame's terrain
		// (__MobileSnowEndTerrain), so neither the loading nor the first use costs a long frame
		if (m_iMobileSnowLoadWait > 0)
		{
			--m_iMobileSnowLoadWait;
			return;
		}
		if (m_pMobileSnowWarmTexture)
			return;		// the last one is still waiting for the GPU
		m_iMobileSnowLoadWait = 5;
		if (m_kMobileSnowSet.Step(1, &m_pMobileSnowWarmTexture))
			m_iMobileSnowState = MOBILE_SNOW_READY;
		return;		// the cover shows from the next frame on
	}

	if (m_iMobileSnowState == MOBILE_SNOW_READY)
		m_fMobileSnowDrawCover = fCover;
}
#endif

