#include "StdAfx.h"
#include "PythonSystem.h"
#include "PythonBackground.h"
#include "../eterlib/StateManager.h"
#include "../gamelib/MapOutDoor.h"

#if defined(__BL_FOG_FIX__)
PyObject* backgroundSetFogMode(PyObject* poSelf, PyObject* poArgs)
{
	bool bEnable;
	if (!PyTuple_GetBoolean(poArgs, 0, &bEnable))
		return Py_BadArgument();

	CPythonBackground::Instance().SetFogMode(bEnable);
	CPythonSystem::Instance().SetFogMode(bEnable);

	return Py_BuildNone();
}

PyObject* backgroundGetFogMode(PyObject* poSelf, PyObject* poArgs)
{
	return Py_BuildValue("b", CPythonBackground::Instance().GetFogMode());
}
#endif

PyObject * backgroundIsSoftwareTiling(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground& rkBG=CPythonBackground::Instance();
	return Py_BuildValue("i", rkBG.IsSoftwareTilingEnable());
}

PyObject * backgroundEnableSoftwareTiling(PyObject * poSelf, PyObject * poArgs)
{
	int nIsEnable;
	if (!PyTuple_GetInteger(poArgs, 0, &nIsEnable))
		return Py_BadArgument();

	bool isEnable=nIsEnable ? true : false;

	CPythonBackground& rkBG=CPythonBackground::Instance();
	rkBG.ReserveSoftwareTilingEnable(isEnable);

	CPythonSystem& rkSystem=CPythonSystem::Instance();
	rkSystem.SetSoftwareTiling(isEnable);
	return Py_BuildNone();
}

PyObject * backgroundEnableSnow(PyObject * poSelf, PyObject * poArgs)
{
	int nIsEnable;
	if (!PyTuple_GetInteger(poArgs, 0, &nIsEnable))
		return Py_BadArgument();

	CPythonBackground& rkBG=CPythonBackground::Instance();
#if defined(__BL_ENVIRONMENT_EFFECT_OPTION__)
	rkBG.SetXMasShowEvent(nIsEnable);

	if (nIsEnable && rkBG.IsSnowMap(rkBG.GetWarpMapName()))
	{
		if (rkBG.GetSnowModeOption())
			rkBG.EnableSnowEnvironment();
		if (rkBG.GetSnowTextureModeOption())
			rkBG.SetSnowTexture(true);
	}
	else
	{
		rkBG.DisableSnowEnvironment();
		rkBG.SetSnowTexture(false);
	}
#else
	if (nIsEnable)
		rkBG.EnableSnowEnvironment();
	else
		rkBG.DisableSnowEnvironment();
#endif

	return Py_BuildNone();
}

PyObject * backgroundLoadMap(PyObject * poSelf, PyObject * poArgs)
{
	char * pszMapPathName;

	if (!PyTuple_GetString(poArgs, 0, &pszMapPathName))
		return Py_BadArgument();

	float x, y, z;

	if (!PyTuple_GetFloat(poArgs, 1, &x))
		return Py_BadArgument();

	if (!PyTuple_GetFloat(poArgs, 2, &y))
		return Py_BadArgument();

	if (!PyTuple_GetFloat(poArgs, 3, &z))
		return Py_BadArgument();

	CPythonBackground& rkBG=CPythonBackground::Instance();
	rkBG.LoadMap(pszMapPathName, x, y, z);

	return Py_BuildNone();
}

PyObject * backgroundDestroy(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground& rkBG=CPythonBackground::Instance();
	rkBG.SetShadowLevel(CPythonBackground::SHADOW_NONE);
	rkBG.Destroy();
	return Py_BuildNone();
}

PyObject * backgroundRegisterEnvironmentData(PyObject * poSelf, PyObject * poArgs)
{
	int iIndex;
	if (!PyTuple_GetInteger(poArgs, 0, &iIndex))
		return Py_BadArgument();

	char * pszEnvironmentFileName;
	if (!PyTuple_GetString(poArgs, 1, &pszEnvironmentFileName))
		return Py_BadArgument();

	CPythonBackground& rkBG=CPythonBackground::Instance();
 	if (!rkBG.RegisterEnvironmentData(iIndex, pszEnvironmentFileName))
	{
		TraceError("background.RegisterEnvironmentData(iIndex=%d, szEnvironmentFileName=%s)", iIndex, pszEnvironmentFileName);
	}

	return Py_BuildNone();
}

#if defined(__BL_ENVIRONMENT_EFFECT_OPTION__)
PyObject* backgroundSetXMasShowEvent(PyObject* poSelf, PyObject* poArgs)
{
	bool bMode;
	if (!PyTuple_GetBoolean(poArgs, 0, &bMode))
		return Py_BuildException();

	CPythonBackground::Instance().SetXMasShowEvent(bMode);
	return Py_BuildNone();
}

PyObject* backgroundIsBoomMap(PyObject* poSelf, PyObject* poArgs)
{
	CPythonBackground& rkBG = CPythonBackground::Instance();
	return Py_BuildValue("i", rkBG.IsBoomMap(rkBG.GetWarpMapName()));
}

PyObject* backgroundSetNightModeOption(PyObject* poSelf, PyObject* poArgs)
{
	bool bMode;
	if (!PyTuple_GetBoolean(poArgs, 0, &bMode))
		return Py_BuildException();

	CPythonBackground::Instance().SetNightModeOption(bMode);
	return Py_BuildNone();
}

PyObject* backgroundSetSnowModeOption(PyObject* poSelf, PyObject* poArgs)
{
	bool bMode;
	if (!PyTuple_GetBoolean(poArgs, 0, &bMode))
		return Py_BuildException();

	CPythonBackground::Instance().SetSnowModeOption(bMode);
	return Py_BuildNone();
}

PyObject* backgroundSetSnowTextureModeOption(PyObject* poSelf, PyObject* poArgs)
{
	bool bMode;
	if (!PyTuple_GetBoolean(poArgs, 0, &bMode))
		return Py_BuildException();

	CPythonBackground::Instance().SetSnowTextureModeOption(bMode);
	return Py_BuildNone();
}

PyObject* backgroundGetDayMode(PyObject* poSelf, PyObject* poArgs)
{
	return Py_BuildValue("i", CPythonBackground::Instance().GetDayMode());
}

PyObject* backgroundChangeEnvironmentData(PyObject* poSelf, PyObject* poArgs)
{
	int iIndex;
	if (!PyTuple_GetInteger(poArgs, 0, &iIndex))
		return Py_BadArgument();

	const TEnvironmentData* c_pEnvironmenData;

	CPythonBackground& rkBG = CPythonBackground::Instance();
	if (rkBG.GetEnvironmentData(iIndex, &c_pEnvironmenData))
		rkBG.ResetEnvironmentDataPtr(c_pEnvironmenData);

	return Py_BuildNone();
}

PyObject* backgroundEnableSnowMode(PyObject* poSelf, PyObject* poArgs)
{
	bool bMode;
	if (!PyTuple_GetBoolean(poArgs, 0, &bMode))
		return Py_BuildException();

	CPythonBackground& rkBG = CPythonBackground::Instance();

	if (bMode)
		rkBG.EnableSnowEnvironment();
	else
		rkBG.DisableSnowEnvironment();

	return Py_BuildNone();
}

PyObject* backgroundEnableSnowTextureMode(PyObject* poSelf, PyObject* poArgs)
{
	CPythonBackground& rkBG = CPythonBackground::Instance();

	if (rkBG.GetSnowTextureModeOption())
		rkBG.SetSnowTexture(true);
	else
		rkBG.SetSnowTexture(false);

	return Py_BuildNone();
}
#endif

PyObject * backgroundSetEnvironmentData(PyObject * poSelf, PyObject * poArgs)
{
	int iIndex;
	if (!PyTuple_GetInteger(poArgs, 0, &iIndex))
		return Py_BadArgument();

	const TEnvironmentData * c_pEnvironmenData;

	CPythonBackground& rkBG=CPythonBackground::Instance();
#if defined(__BL_ENVIRONMENT_EFFECT_OPTION__)
	if (iIndex == CPythonBackground::DAY_MODE_DARK)
		rkBG.ChangeToNight();
	else
		rkBG.ChangeToDay();

	if (rkBG.GetEnvironmentData(iIndex, &c_pEnvironmenData) && (iIndex != CPythonBackground::DAY_MODE_DARK || (rkBG.GetNightModeOption() && rkBG.IsBoomMap(rkBG.GetWarpMapName()))))
		rkBG.ResetEnvironmentDataPtr(c_pEnvironmenData);
#else
	if (rkBG.GetEnvironmentData(iIndex, &c_pEnvironmenData))
		rkBG.ResetEnvironmentDataPtr(c_pEnvironmenData);
#endif

	return Py_BuildNone();
}

PyObject * backgroundGetCurrentMapName(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground& rkBG=CPythonBackground::Instance();
	return Py_BuildValue("s", rkBG.GetWarpMapName());
}

PyObject * backgroundGetPickingPoint(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground& rkBG=CPythonBackground::Instance();
	TPixelPosition kPPosPicked(0.0f, 0.0f, 0.0f);
	if (rkBG.GetPickingPoint(&kPPosPicked))
	{
		kPPosPicked.y=-kPPosPicked.y;
	}
	return Py_BuildValue("fff", kPPosPicked.x, kPPosPicked.y, kPPosPicked.z);
}

PyObject * backgroundBeginEnvironment(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground& rkBG=CPythonBackground::Instance();
	rkBG.BeginEnvironment();
	return Py_BuildNone();
}

PyObject * backgroundEndEnvironemt(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground& rkBG=CPythonBackground::Instance();
	rkBG.EndEnvironment();
	return Py_BuildNone();
}

PyObject * backgroundSetCharacterDirLight(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground& rkBG = CPythonBackground::Instance();
	rkBG.SetCharacterDirLight();
	return Py_BuildNone();
}

PyObject * backgroundSetBackgroundDirLight(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground& rkBG = CPythonBackground::Instance();
	rkBG.SetBackgroundDirLight();
	return Py_BuildNone();
}

PyObject * backgroundInitialize(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground& rkBG=CPythonBackground::Instance();
	rkBG.Create();
	return Py_BuildNone();
}

PyObject * backgroundUpdate(PyObject * poSelf, PyObject * poArgs)
{
	float fCameraX;
	if (!PyTuple_GetFloat(poArgs, 0, &fCameraX))
		return Py_BadArgument();

	float fCameraY;
	if (!PyTuple_GetFloat(poArgs, 1, &fCameraY))
		return Py_BadArgument();

	float fCameraZ;
	if (!PyTuple_GetFloat(poArgs, 2, &fCameraZ))
		return Py_BadArgument();

	CPythonBackground::Instance().Update(fCameraX, fCameraY, fCameraZ);
	return Py_BuildNone();
}

PyObject * backgroundRender(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground::Instance().Render();
	return Py_BuildNone();
}

PyObject * backgroundRenderPCBlocker(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground::Instance().RenderPCBlocker();
	return Py_BuildNone();
}

PyObject * backgroundRenderCollision(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground::Instance().RenderCollision();
	return Py_BuildNone();
}

PyObject * backgroundRenderSky(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground::Instance().RenderSky();
	return Py_BuildNone();
}

PyObject * backgroundRenderCloud(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground::Instance().RenderCloud();
	return Py_BuildNone();
}

PyObject * backgroundRenderWater(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground::Instance().RenderWater();
	return Py_BuildNone();
}

PyObject * backgroundRenderEffect(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground::Instance().RenderEffect();
	return Py_BuildNone();
}

PyObject * backgroundRenderBeforeLensFlare(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground::Instance().RenderBeforeLensFlare();
	return Py_BuildNone();
}

PyObject * backgroundRenderAfterLensFlare(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground::Instance().RenderAfterLensFlare();
	return Py_BuildNone();
}

PyObject * backgroundRenderCharacterShadowToTexture(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground::Instance().RenderCharacterShadowToTexture();
	return Py_BuildNone();
}

PyObject * backgroundRenderDungeon(PyObject * poSelf, PyObject * poArgs)
{
	assert(!"background.RenderDungeon() - Don't use this function - [levites]");
	return Py_BuildNone();
}

PyObject * backgroundGetHeight(PyObject * poSelf, PyObject * poArgs)
{
	float fx;
	if (!PyTuple_GetFloat(poArgs, 0, &fx))
		return Py_BadArgument();

	float fy;
	if (!PyTuple_GetFloat(poArgs, 1, &fy))
		return Py_BadArgument();

	float fz = CPythonBackground::Instance().GetHeight(fx, fy);
	return Py_BuildValue("f", fz);
}

PyObject * backgroundGetRenderedSplatNum(PyObject * poSelf, PyObject * poArgs)
{
	int iPatch;
	int iSplat;
	float fSplatRatio;

	std::vector<int> & aTextureNumVector = CPythonBackground::Instance().GetRenderedSplatNum(&iPatch, &iSplat, &fSplatRatio);

	char szOutput[MAX_PATH] = "";
	int iOutput = 0;
	for( std::vector<int>::iterator it = aTextureNumVector.begin(); it != aTextureNumVector.end(); it++ ) {
		iOutput += snprintf(szOutput + iOutput, sizeof(szOutput) - iOutput, "%d ", *it);
	}

	return Py_BuildValue("iifs", iPatch, iSplat, fSplatRatio, szOutput);
}

PyObject * backgroundGetRenderedGTINum(PyObject * poSelf, PyObject * poArgs)
{
	DWORD dwGraphicThingInstanceNum;
	DWORD dwCRCNum;

	CPythonBackground::Instance().GetRenderedGraphicThingInstanceNum(&dwGraphicThingInstanceNum, &dwCRCNum);

	return Py_BuildValue("ii", dwGraphicThingInstanceNum, dwCRCNum);
}

PyObject * backgroundGetRenderShadowTime(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground& rkBG=CPythonBackground::Instance();
	return Py_BuildValue("i", rkBG.GetRenderShadowTime());
}

PyObject * backgroundGetShadowMapcolor(PyObject * poSelf, PyObject * poArgs)
{
	float fx;
	if (!PyTuple_GetFloat(poArgs, 0, &fx))
		return Py_BadArgument();

	float fy;
	if (!PyTuple_GetFloat(poArgs, 1, &fy))
		return Py_BadArgument();

	DWORD dwColor = CPythonBackground::Instance().GetShadowMapColor(fx, fy);
	return Py_BuildValue("i", dwColor);
}

PyObject * backgroundSetShadowLevel(PyObject * poSelf, PyObject * poArgs)
{
	int iLevel;

	if (!PyTuple_GetInteger(poArgs, 0, &iLevel))
		return Py_BadArgument();

	CPythonBackground& rkBG = CPythonBackground::Instance();
	rkBG.SetShadowLevel(iLevel);
	return Py_BuildNone();
}

PyObject* backgroundSetGraphicsLevel(PyObject* poSelf, PyObject* poArgs)
{
	int iLevel;

	if (!PyTuple_GetInteger(poArgs, 0, &iLevel))
		return Py_BadArgument();

	CPythonBackground& rkBG = CPythonBackground::Instance();
	rkBG.SetGraphicsLevel(iLevel);
	return Py_BuildNone();
}

PyObject* backgroundSetShadowQualityLevel(PyObject* poSelf, PyObject* poArgs)
{
	int iLevel;
	if (!PyTuple_GetInteger(poArgs, 0, &iLevel))
		return Py_BadArgument();

	CPythonBackground& rkBG = CPythonBackground::Instance();
	rkBG.SetShadowQualityLevel(iLevel);
	return Py_BuildNone();
}

PyObject* backgroundSetSpecularLevel(PyObject* poSelf, PyObject* poArgs)
{
	int iLevel;
	if (!PyTuple_GetInteger(poArgs, 0, &iLevel))
		return Py_BadArgument();

	CPythonBackground& rkBG = CPythonBackground::Instance();
	rkBG.SetSpecularLevel(iLevel);
	return Py_BuildNone();
}

PyObject* backgroundSetBloodLevel(PyObject* poSelf, PyObject* poArgs)
{
	int iLevel;
	if (!PyTuple_GetInteger(poArgs, 0, &iLevel))
		return Py_BadArgument();

	CPythonBackground& rkBG = CPythonBackground::Instance();
	rkBG.SetBloodLevel(iLevel);
	return Py_BuildNone();
}

PyObject* backgroundSetRainLevel(PyObject* poSelf, PyObject* poArgs)
{
	int iLevel;
	if (!PyTuple_GetInteger(poArgs, 0, &iLevel))
		return Py_BadArgument();

	CPythonBackground& rkBG = CPythonBackground::Instance();
	rkBG.SetRainLevel(iLevel);
	return Py_BuildNone();
}

PyObject* backgroundSetGrassType(PyObject* poSelf, PyObject* poArgs)
{
	int iLevel;
	if (!PyTuple_GetInteger(poArgs, 0, &iLevel))
		return Py_BadArgument();

	CPythonBackground& rkBG = CPythonBackground::Instance();
	rkBG.SetGrassType(iLevel);
	return Py_BuildNone();
}

PyObject* backgroundSetTerrainShadow(PyObject* poSelf, PyObject* poArgs)
{
	int iLevel;
	if (!PyTuple_GetInteger(poArgs, 0, &iLevel))
		return Py_BadArgument();

	CPythonBackground& rkBG = CPythonBackground::Instance();
	rkBG.SetTerrainShadow(iLevel);
	return Py_BuildNone();
}

PyObject* backgroundSetTreeShadow(PyObject* poSelf, PyObject* poArgs)
{
	int iLevel;
	if (!PyTuple_GetInteger(poArgs, 0, &iLevel))
		return Py_BadArgument();

	CPythonBackground& rkBG = CPythonBackground::Instance();
	rkBG.SetTreeShadow(iLevel);
	return Py_BuildNone();
}

PyObject * backgroundSetVisiblePart(PyObject * poSelf, PyObject * poArgs)
{
	int ePart;
	if (!PyTuple_GetInteger(poArgs, 0, &ePart))
		return Py_BadArgument();

	int isVisible;
	if (!PyTuple_GetInteger(poArgs, 1, &isVisible))
		return Py_BadArgument();

	if (ePart>=CMapOutdoor::PART_NUM)
		return Py_BuildException("ePart(%d)<background.PART_NUM(%d)", ePart, CMapOutdoor::PART_NUM);

	CPythonBackground& rkBG=CPythonBackground::Instance();
	rkBG.SetVisiblePart(ePart, isVisible ? true : false);

	return Py_BuildNone();
}

PyObject * backgroundSetSpaltLimit(PyObject * poSelf, PyObject * poArgs)
{
	int iSplatNum;
	if (!PyTuple_GetInteger(poArgs, 0, &iSplatNum))
		return Py_BadArgument();

	if (iSplatNum<0)
		return Py_BuildException("background.SetSplatLimit(iSplatNum(%d)>=0)", iSplatNum);

	CPythonBackground& rkBG=CPythonBackground::Instance();
	rkBG.SetSplatLimit(iSplatNum);

	return Py_BuildNone();
}

PyObject * backgroundSelectViewDistanceNum(PyObject * poSelf, PyObject * poArgs)
{
	int iNum;

	if (!PyTuple_GetInteger(poArgs, 0, &iNum))
		return Py_BadArgument();

	CPythonBackground& rkBG=CPythonBackground::Instance();
	rkBG.SelectViewDistanceNum(iNum);

	return Py_BuildNone();
}

PyObject * backgroundSetViewDistanceSet(PyObject * poSelf, PyObject * poArgs)
{
	int iNum;
	if (!PyTuple_GetInteger(poArgs, 0, &iNum))
		return Py_BadArgument();

	float fFarClip;
	if (!PyTuple_GetFloat(poArgs, 1, &fFarClip))
		return Py_BadArgument();

	CPythonBackground& rkBG=CPythonBackground::Instance();
	rkBG.SetViewDistanceSet(iNum, fFarClip);
	return Py_BuildNone();
}

PyObject * backgroundGetFarClip(PyObject * poSelf, PyObject * poArgs)
{
	float fFarClip = CPythonBackground::Instance().GetFarClip();
	return Py_BuildValue("f", fFarClip);
}

PyObject * backgroundGetDistanceSetInfo(PyObject * poSelf, PyObject * poArgs)
{
	int iNum;
	float fStart, fEnd, fFarClip;
	CPythonBackground::Instance().GetDistanceSetInfo(&iNum, &fStart, &fEnd, &fFarClip);
	return Py_BuildValue("ifff", iNum, fStart, fEnd, fFarClip);
}

PyObject * backgroundSetBGLoading(PyObject * poSelf, PyObject * poArgs)
{
	bool bBGLoading;
	if (!PyTuple_GetBoolean(poArgs, 0, &bBGLoading))
		return Py_BadArgument();

	return Py_BuildNone();
}

PyObject * backgroundSetRenderSort(PyObject * poSelf, PyObject * poArgs)
{
	int eSort;
	if (!PyTuple_GetInteger(poArgs, 0, &eSort))
		return Py_BadArgument();

	CPythonBackground::Instance().SetTerrainRenderSort((CMapOutdoor::ETerrainRenderSort) eSort);
	return Py_BuildNone();
}

PyObject * backgroundSetTransparentTree(PyObject * poSelf, PyObject * poArgs)
{
	int bTransparent;
	if (!PyTuple_GetInteger(poArgs, 0, &bTransparent))
		return Py_BadArgument();

	CPythonBackground::Instance().SetTransparentTree(bTransparent ? true : false);
	return Py_BuildNone();
}

PyObject * backgroundGlobalPositionToLocalPosition(PyObject * poSelf, PyObject * poArgs)
{
	int iX;
	if (!PyTuple_GetInteger(poArgs, 0, &iX))
		return Py_BadArgument();

	int iY;
	if (!PyTuple_GetInteger(poArgs, 1, &iY))
		return Py_BadArgument();

	LONG lX=iX;
	LONG lY=iY;
	CPythonBackground& rkBG=CPythonBackground::Instance();
	rkBG.GlobalPositionToLocalPosition(lX, lY);

	return Py_BuildValue("ii", lX, lY);
}

PyObject * backgroundGlobalPositionToMapInfo(PyObject * poSelf, PyObject * poArgs)
{
	int iX;
	if (!PyTuple_GetInteger(poArgs, 0, &iX))
		return Py_BadArgument();

	int iY;
	if (!PyTuple_GetInteger(poArgs, 1, &iY))
		return Py_BadArgument();

	CPythonBackground& rkBG=CPythonBackground::Instance();
	CPythonBackground::TMapInfo* pkMapInfo=rkBG.GlobalPositionToMapInfo(iX, iY);

	if (pkMapInfo)
		return Py_BuildValue("sii", pkMapInfo->m_strName.c_str(), pkMapInfo->m_dwBaseX, pkMapInfo->m_dwBaseY);
	else
		return Py_BuildValue("sii", "", 0, 0);
}

PyObject * backgroundWarpTest(PyObject * poSelf, PyObject * poArgs)
{
	int iX;
	if (!PyTuple_GetInteger(poArgs, 0, &iX))
		return Py_BadArgument();

	int iY;
	if (!PyTuple_GetInteger(poArgs, 1, &iY))
		return Py_BadArgument();

	CPythonBackground::Instance().Warp((DWORD)iX * 100 , (DWORD)iY * 100);
	return Py_BuildNone();
}

PyObject * backgroundSetXMasTree(PyObject * poSelf, PyObject * poArgs)
{
	int iGrade;
	if (!PyTuple_GetInteger(poArgs, 0, &iGrade))
		return Py_BadArgument();

	CPythonBackground::Instance().SetXMaxTree(iGrade);
	return Py_BuildNone();
}

PyObject * backgroundRegisterDungeonMapName(PyObject * poSelf, PyObject * poArgs)
{
	char * szName;
	if (!PyTuple_GetString(poArgs, 0, &szName))
		return Py_BadArgument();

	CPythonBackground::Instance().RegisterDungeonMapName(szName);
	return Py_BuildNone();
}

PyObject * backgroundVisibleGuildArea(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground::Instance().VisibleGuildArea();
	return Py_BuildNone();
}

PyObject * backgroundDisableGuildArea(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground::Instance().DisableGuildArea();
	return Py_BuildNone();
}

#ifdef ENABLE_SHOP_SEARCH_SYSTEM
#include "PythonCharacterManager.h"
PyObject * backgroundCreatePrivateShopPos(PyObject * poSelf, PyObject * poArgs)
{
	int iVID;
	if (!PyTuple_GetInteger(poArgs, 0, &iVID))
		return Py_BadArgument();

	std::string g_strEffectShopPos = YMIR_STR("d:/world online/effect/etc/direction/direction_land2.mse");

	CInstanceBase * pCharacterInstance = CPythonCharacterManager::Instance().GetInstancePtr(iVID);
	if (!pCharacterInstance)
		return Py_BuildNone();

	TPixelPosition kPixelPosition;
	pCharacterInstance->NEW_GetPixelPosition(&kPixelPosition);

	CPythonBackground::Instance().CreateSpecialShopPosEffect(iVID, +kPixelPosition.x, -kPixelPosition.y, +kPixelPosition.z, g_strEffectShopPos.c_str());

	return Py_BuildNone();
}

PyObject * backgroundDeletePrivateShopPos(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground::Instance().DeleteSpecialShopPosEffect();
	return Py_BuildNone();
}
#endif

#ifdef __ANDROID__
// ---- Mobile day / weather cycle (see PythonBackgroundMobileWeather.cpp / uiweathercycle.py) ----

// MobileWeatherTransition(envIndex, seconds, profile, celestial, paintedAzimuth, tintR, tintG, tintB, sunVisibility) -> 1 / 0
PyObject * backgroundMobileWeatherTransition(PyObject * poSelf, PyObject * poArgs)
{
	int iIndex = 0, iProfile = 0, iCelestial = 0;
	float fSeconds = 0.0f, fAzimuth = 0.0f, fR = 1.0f, fG = 1.0f, fB = 1.0f, fSunVisibility = 1.0f;
	if (!PyTuple_GetInteger(poArgs, 0, &iIndex) || !PyTuple_GetFloat(poArgs, 1, &fSeconds) ||
		!PyTuple_GetInteger(poArgs, 2, &iProfile) || !PyTuple_GetInteger(poArgs, 3, &iCelestial) ||
		!PyTuple_GetFloat(poArgs, 4, &fAzimuth) || !PyTuple_GetFloat(poArgs, 5, &fR) ||
		!PyTuple_GetFloat(poArgs, 6, &fG) || !PyTuple_GetFloat(poArgs, 7, &fB) ||
		!PyTuple_GetFloat(poArgs, 8, &fSunVisibility))
		return Py_BadArgument();

	CPythonBackground::SMobileWeatherState kState;
	kState.iProfile = iProfile;
	kState.iCelestial = iCelestial;
	kState.fPaintedAzimuth = fAzimuth;
	kState.afSkyTint[0] = fR;
	kState.afSkyTint[1] = fG;
	kState.afSkyTint[2] = fB;
	kState.fSunVisibility = fSunVisibility;
	return Py_BuildValue("i", CPythonBackground::Instance().MobileWeatherTransition(iIndex, fSeconds, kState) ? 1 : 0);
}

// MobileWeatherSetCelestialAzimuth(sunAzimuth, moonAzimuth, instant)
PyObject * backgroundMobileWeatherSetCelestialAzimuth(PyObject * poSelf, PyObject * poArgs)
{
	float fSun = 0.0f, fMoon = 0.0f;
	int iInstant = 0;
	if (!PyTuple_GetFloat(poArgs, 0, &fSun) || !PyTuple_GetFloat(poArgs, 1, &fMoon) || !PyTuple_GetInteger(poArgs, 2, &iInstant))
		return Py_BadArgument();
	CPythonBackground::Instance().MobileWeatherSetCelestialAzimuth(fSun, fMoon, iInstant != 0);
	return Py_BuildNone();
}

// MobileWeatherSetPrecipitation(type, target, seconds)  type: 0 none, 1 rain, 2 storm, 3 snow
PyObject * backgroundMobileWeatherSetPrecipitation(PyObject * poSelf, PyObject * poArgs)
{
	int iType = 0;
	float fTarget = 0.0f, fSeconds = 0.0f;
	if (!PyTuple_GetInteger(poArgs, 0, &iType) || !PyTuple_GetFloat(poArgs, 1, &fTarget) || !PyTuple_GetFloat(poArgs, 2, &fSeconds))
		return Py_BadArgument();
	CPythonBackground::Instance().MobileWeatherSetPrecipitation(iType, fTarget, fSeconds);
	return Py_BuildNone();
}

// MobileWeatherSetFog(amount, seconds)  amount: 0 normal, 0.35 light haze, 0.65 fog, 1 heavy fog
PyObject * backgroundMobileWeatherSetFog(PyObject * poSelf, PyObject * poArgs)
{
	float fAmount = 0.0f, fSeconds = 0.0f;
	if (!PyTuple_GetFloat(poArgs, 0, &fAmount) || !PyTuple_GetFloat(poArgs, 1, &fSeconds))
		return Py_BadArgument();
	CPythonBackground::Instance().MobileWeatherSetFog(fAmount, fSeconds);
	return Py_BuildNone();
}

// MobileWeatherSetWind(strength, seconds)  strength: 0.5 calm ... 1.0 strong wind
PyObject * backgroundMobileWeatherSetWind(PyObject * poSelf, PyObject * poArgs)
{
	float fStrength = 0.5f, fSeconds = 0.0f;
	if (!PyTuple_GetFloat(poArgs, 0, &fStrength) || !PyTuple_GetFloat(poArgs, 1, &fSeconds))
		return Py_BadArgument();
	CPythonBackground::Instance().MobileWeatherSetWind(fStrength, fSeconds);
	return Py_BuildNone();
}

// MobileWeatherSetSnowCover(target, seconds[, now])  snow on the ground 0..1; now >= 0 sets it at once first
PyObject * backgroundMobileWeatherSetSnowCover(PyObject * poSelf, PyObject * poArgs)
{
	float fTarget = 0.0f, fSeconds = 0.0f, fNow = -1.0f;
	if (!PyTuple_GetFloat(poArgs, 0, &fTarget) || !PyTuple_GetFloat(poArgs, 1, &fSeconds))
		return Py_BadArgument();
	if (PyTuple_Size(poArgs) > 2 && !PyTuple_GetFloat(poArgs, 2, &fNow))
		return Py_BadArgument();
	CPythonBackground::Instance().MobileWeatherSetSnowCover(fTarget, fSeconds, fNow);
	return Py_BuildNone();
}

// MobileWeatherGetSnowCover() -> current snow cover 0..1
PyObject * backgroundMobileWeatherGetSnowCover(PyObject * poSelf, PyObject * poArgs)
{
	return Py_BuildValue("f", CPythonBackground::Instance().MobileWeatherGetSnowCover());
}

// MobileWeatherStop(seconds): fade back to the map's own sky, then hand over
PyObject * backgroundMobileWeatherStop(PyObject * poSelf, PyObject * poArgs)
{
	float fSeconds = 0.0f;
	if (!PyTuple_GetFloat(poArgs, 0, &fSeconds))
		return Py_BadArgument();
	CPythonBackground::Instance().MobileWeatherStop(fSeconds);
	return Py_BuildNone();
}

PyObject * backgroundMobileWeatherRelease(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground::Instance().MobileWeatherRelease();
	return Py_BuildNone();
}

// MobileWeatherGetInfo() -> (active, busy, allowedHere, overrideCount, precipitation)
PyObject * backgroundMobileWeatherGetInfo(PyObject * poSelf, PyObject * poArgs)
{
	CPythonBackground & rkBG = CPythonBackground::Instance();
	return Py_BuildValue("(iiiif)",
		rkBG.MobileWeatherIsActive() ? 1 : 0,
		rkBG.MobileWeatherIsBusy() ? 1 : 0,
		rkBG.MobileWeatherIsAllowedHere() ? 1 : 0,
		rkBG.MobileWeatherGetOverrideCount(),
		rkBG.MobileWeatherGetPrecipitation());
}

// MobileGetGroundInfo(x, y) -> (loaded, height, attr)
// x, y: local map coordinates like a character's pixel position. loaded is 0 while the terrain under
// the point is not in memory (height and attr are 0 then). attr is the terrain attribute byte
// (1 = blocked, 2 = water). The mobile character screens use it to find a free, dry and flat place
// to put the shown character on the map (uimobileintro.py).
PyObject * backgroundMobileGetGroundInfo(PyObject * poSelf, PyObject * poArgs)
{
	float fx;
	if (!PyTuple_GetFloat(poArgs, 0, &fx))
		return Py_BadArgument();

	float fy;
	if (!PyTuple_GetFloat(poArgs, 1, &fy))
		return Py_BadArgument();

	int iLoaded = 0;
	int iAttr = 0;
	float fz = 0.0f;

	CPythonBackground & rkBG = CPythonBackground::Instance();
	if (rkBG.IsMapOutdoor() && rkBG.IsMapReady() && fx >= 0.0f && fy >= 0.0f)
	{
		BYTE byAttr = 0;
		if (rkBG.GetMapOutdoorRef().GetAttr(fx, fy, &byAttr))
		{
			iLoaded = 1;
			iAttr = byAttr;
			fz = rkBG.GetHeight(fx, fy);
		}
	}
	return Py_BuildValue("(ifi)", iLoaded, fz, iAttr);
}
#endif

void initBackground()
{
	static PyMethodDef s_methods[] =
	{
#ifdef __ANDROID__
		{ "MobileWeatherTransition",			backgroundMobileWeatherTransition,			METH_VARARGS },
		{ "MobileWeatherSetCelestialAzimuth",	backgroundMobileWeatherSetCelestialAzimuth,	METH_VARARGS },
		{ "MobileWeatherSetFog",				backgroundMobileWeatherSetFog,				METH_VARARGS },
		{ "MobileWeatherSetWind",				backgroundMobileWeatherSetWind,				METH_VARARGS },
		{ "MobileWeatherSetSnowCover",			backgroundMobileWeatherSetSnowCover,		METH_VARARGS },
		{ "MobileWeatherGetSnowCover",			backgroundMobileWeatherGetSnowCover,		METH_VARARGS },
		{ "MobileWeatherSetPrecipitation",		backgroundMobileWeatherSetPrecipitation,	METH_VARARGS },
		{ "MobileWeatherStop",					backgroundMobileWeatherStop,				METH_VARARGS },
		{ "MobileWeatherRelease",				backgroundMobileWeatherRelease,				METH_VARARGS },
		{ "MobileWeatherGetInfo",				backgroundMobileWeatherGetInfo,				METH_VARARGS },
		{ "MobileGetGroundInfo",				backgroundMobileGetGroundInfo,				METH_VARARGS },
#endif
		{ "IsSoftwareTiling",					backgroundIsSoftwareTiling,					METH_VARARGS },
		{ "EnableSoftwareTiling",				backgroundEnableSoftwareTiling,				METH_VARARGS },
		{ "EnableSnow",							backgroundEnableSnow,						METH_VARARGS },
		{ "GlobalPositionToLocalPosition",		backgroundGlobalPositionToLocalPosition,	METH_VARARGS },
		{ "GlobalPositionToMapInfo",			backgroundGlobalPositionToMapInfo,			METH_VARARGS },
		{ "GetRenderShadowTime",				backgroundGetRenderShadowTime,				METH_VARARGS },
		{ "LoadMap",							backgroundLoadMap,							METH_VARARGS },
		{ "Destroy",							backgroundDestroy,							METH_VARARGS },
		{ "RegisterEnvironmentData",			backgroundRegisterEnvironmentData,			METH_VARARGS },
		{ "SetEnvironmentData",					backgroundSetEnvironmentData,				METH_VARARGS },
		{ "GetCurrentMapName",					backgroundGetCurrentMapName,				METH_VARARGS },
		{ "GetPickingPoint",					backgroundGetPickingPoint,					METH_VARARGS },

		{ "BeginEnvironment",					backgroundBeginEnvironment,					METH_VARARGS },
		{ "EndEnvironment",						backgroundEndEnvironemt,					METH_VARARGS },
		{ "SetCharacterDirLight",				backgroundSetCharacterDirLight,				METH_VARARGS },
		{ "SetBackgroundDirLight",				backgroundSetBackgroundDirLight,			METH_VARARGS },

		{ "Initialize",							backgroundInitialize,						METH_VARARGS },
		{ "Update",								backgroundUpdate,							METH_VARARGS },
		{ "Render",								backgroundRender,							METH_VARARGS },
		{ "RenderPCBlocker",					backgroundRenderPCBlocker,					METH_VARARGS },
		{ "RenderCollision",					backgroundRenderCollision,					METH_VARARGS },
		{ "RenderSky",							backgroundRenderSky,						METH_VARARGS },
		{ "RenderCloud",						backgroundRenderCloud,						METH_VARARGS },
		{ "RenderWater",						backgroundRenderWater,						METH_VARARGS },
		{ "RenderEffect",						backgroundRenderEffect,						METH_VARARGS },
		{ "RenderBeforeLensFlare",				backgroundRenderBeforeLensFlare,			METH_VARARGS },
		{ "RenderAfterLensFlare",				backgroundRenderAfterLensFlare,				METH_VARARGS },
		{ "RenderCharacterShadowToTexture",		backgroundRenderCharacterShadowToTexture,	METH_VARARGS },
		{ "RenderDungeon",						backgroundRenderDungeon,					METH_VARARGS },
		{ "GetHeight",							backgroundGetHeight,						METH_VARARGS },
#if defined(__BL_ENVIRONMENT_EFFECT_OPTION__)
		{ "SetXMasShowEvent",					backgroundSetXMasShowEvent,					METH_VARARGS },
		{ "IsBoomMap",							backgroundIsBoomMap,						METH_VARARGS },
		{ "SetNightModeOption",					backgroundSetNightModeOption,				METH_VARARGS },
		{ "SetSnowModeOption",					backgroundSetSnowModeOption,				METH_VARARGS },
		{ "SetSnowTextureModeOption",			backgroundSetSnowTextureModeOption,			METH_VARARGS },
		{ "GetDayMode",							backgroundGetDayMode,						METH_VARARGS },
		{ "ChangeEnvironmentData",				backgroundChangeEnvironmentData,			METH_VARARGS },
		{ "EnableSnowMode",						backgroundEnableSnowMode,					METH_VARARGS },
		{ "EnableSnowTextureMode",				backgroundEnableSnowTextureMode,			METH_VARARGS },
#endif
		{ "SetShadowLevel",						backgroundSetShadowLevel,					METH_VARARGS },
		{ "SetShadowQualityLevel",			    backgroundSetShadowQualityLevel,			METH_VARARGS },
		{ "SetTerrainShadow",					backgroundSetTerrainShadow,					METH_VARARGS },
		{ "SetTreeShadow",						backgroundSetTreeShadow,					METH_VARARGS },
		{ "SetRainLevel",						backgroundSetRainLevel,						METH_VARARGS },
		{ "SetGrassType",						backgroundSetGrassType,						METH_VARARGS },
		{ "SetSpecularLevel",					backgroundSetSpecularLevel,					METH_VARARGS },
		{ "SetBloodLevel",						backgroundSetBloodLevel,				    METH_VARARGS },
		{ "SetGraphicsLevel",					backgroundSetGraphicsLevel,					METH_VARARGS },
#if defined(__BL_FOG_FIX__)
		{ "SetFogMode",							backgroundSetFogMode,						METH_VARARGS },
		{ "GetFogMode",							backgroundGetFogMode,						METH_VARARGS },
#endif

		{ "SetVisiblePart",						backgroundSetVisiblePart,					METH_VARARGS },
		{ "GetShadowMapColor",					backgroundGetShadowMapcolor,				METH_VARARGS },
		{ "SetSplatLimit",						backgroundSetSpaltLimit,					METH_VARARGS },
		{ "GetRenderedSplatNum",				backgroundGetRenderedSplatNum,				METH_VARARGS },
		{ "GetRenderedGraphicThingInstanceNum",	backgroundGetRenderedGTINum,				METH_VARARGS },
		{ "SelectViewDistanceNum",				backgroundSelectViewDistanceNum,			METH_VARARGS },
		{ "SetViewDistanceSet",					backgroundSetViewDistanceSet,				METH_VARARGS },
		{ "GetFarClip",							backgroundGetFarClip,						METH_VARARGS },
		{ "GetDistanceSetInfo",					backgroundGetDistanceSetInfo,				METH_VARARGS },
		{ "SetBGLoading",						backgroundSetBGLoading,						METH_VARARGS },
		{ "SetRenderSort",						backgroundSetRenderSort,					METH_VARARGS },
		{ "SetTransparentTree",					backgroundSetTransparentTree,				METH_VARARGS },
		{ "SetXMasTree",						backgroundSetXMasTree,						METH_VARARGS },
		{ "RegisterDungeonMapName",				backgroundRegisterDungeonMapName,			METH_VARARGS },

		{ "VisibleGuildArea",					backgroundVisibleGuildArea,					METH_VARARGS },
		{ "DisableGuildArea",					backgroundDisableGuildArea,					METH_VARARGS },

		{ "WarpTest",							backgroundWarpTest,							METH_VARARGS },

#ifdef ENABLE_SHOP_SEARCH_SYSTEM
		{ "CreatePrivateShopPos", backgroundCreatePrivateShopPos, METH_VARARGS },
		{ "DeletePrivateShopPos", backgroundDeletePrivateShopPos, METH_VARARGS },
#endif

		{ NULL, NULL, NULL },
	};

	PyObject * poModule = Py_InitModule("background", s_methods);

	PyModule_AddIntConstant(poModule, "PART_SKY",				CMapOutdoor::PART_SKY);
	PyModule_AddIntConstant(poModule, "PART_TREE",				CMapOutdoor::PART_TREE);
	PyModule_AddIntConstant(poModule, "PART_CLOUD",				CMapOutdoor::PART_CLOUD);
	PyModule_AddIntConstant(poModule, "PART_WATER",				CMapOutdoor::PART_WATER);
	PyModule_AddIntConstant(poModule, "PART_OBJECT",			CMapOutdoor::PART_OBJECT);
	PyModule_AddIntConstant(poModule, "PART_TERRAIN",			CMapOutdoor::PART_TERRAIN);

	PyModule_AddIntConstant(poModule, "SKY_RENDER_MODE_DEFAULT",			CSkyObject::SKY_RENDER_MODE_DEFAULT);
	PyModule_AddIntConstant(poModule, "SKY_RENDER_MODE_DIFFUSE",			CSkyObject::SKY_RENDER_MODE_DIFFUSE);
	PyModule_AddIntConstant(poModule, "SKY_RENDER_MODE_TEXTURE",			CSkyObject::SKY_RENDER_MODE_TEXTURE);
	PyModule_AddIntConstant(poModule, "SKY_RENDER_MODE_MODULATE",			CSkyObject::SKY_RENDER_MODE_MODULATE);
	PyModule_AddIntConstant(poModule, "SKY_RENDER_MODE_MODULATE2X",			CSkyObject::SKY_RENDER_MODE_MODULATE2X);
	PyModule_AddIntConstant(poModule, "SKY_RENDER_MODE_MODULATE4X",			CSkyObject::SKY_RENDER_MODE_MODULATE4X);

	PyModule_AddIntConstant(poModule, "SHADOW_NONE", CPythonBackground::SHADOW_NONE);
	PyModule_AddIntConstant(poModule, "SHADOW_GROUND", CPythonBackground::SHADOW_GROUND);
	PyModule_AddIntConstant(poModule, "SHADOW_GROUND_AND_SOLO", CPythonBackground::SHADOW_GROUND_AND_SOLO);
	PyModule_AddIntConstant(poModule, "SHADOW_ALL", CPythonBackground::SHADOW_ALL);
	PyModule_AddIntConstant(poModule, "SHADOW_ALL_HIGH", CPythonBackground::SHADOW_ALL_HIGH);
	PyModule_AddIntConstant(poModule, "SHADOW_ALL_MAX", CPythonBackground::SHADOW_ALL_MAX);

	PyModule_AddIntConstant(poModule, "DISTANCE0", CPythonBackground::DISTANCE0);
	PyModule_AddIntConstant(poModule, "DISTANCE1", CPythonBackground::DISTANCE1);
	PyModule_AddIntConstant(poModule, "DISTANCE2", CPythonBackground::DISTANCE2);
	PyModule_AddIntConstant(poModule, "DISTANCE3", CPythonBackground::DISTANCE3);
	PyModule_AddIntConstant(poModule, "DISTANCE4", CPythonBackground::DISTANCE4);

	PyModule_AddIntConstant(poModule, "DISTANCE_SORT", CMapOutdoor::DISTANCE_SORT);
	PyModule_AddIntConstant(poModule, "TEXTURE_SORT", CMapOutdoor::TEXTURE_SORT);

	PyModule_AddIntConstant(poModule, "GRAPHICS_OFF", CPythonBackground::GRAPHICS_OFF);
	PyModule_AddIntConstant(poModule, "GRAPHICS_MEDIUM", CPythonBackground::GRAPHICS_MEDIUM);
	PyModule_AddIntConstant(poModule, "GRAPHICS_HIGH", CPythonBackground::GRAPHICS_HIGH);
	PyModule_AddIntConstant(poModule, "GRAPHICS_ULTRA", CPythonBackground::GRAPHICS_ULTRA);
	PyModule_AddIntConstant(poModule, "SHADOW_QUALITY_BAD", CPythonBackground::SHADOW_QUALITY_BAD);
	PyModule_AddIntConstant(poModule, "SHADOW_QUALITY_AVERAGE", CPythonBackground::SHADOW_QUALITY_AVERAGE);
	PyModule_AddIntConstant(poModule, "SHADOW_QUALITY_GOOD", CPythonBackground::SHADOW_QUALITY_GOOD);
	PyModule_AddIntConstant(poModule, "SHADOW_QUALITY_ULTRA", CPythonBackground::SHADOW_QUALITY_ULTRA);
	PyModule_AddIntConstant(poModule, "TERRAIN_SHADOW_on", CPythonBackground::TERRAIN_SHADOW_on);
	PyModule_AddIntConstant(poModule, "TERRAIN_SHADOW_off", CPythonBackground::TERRAIN_SHADOW_off);
	PyModule_AddIntConstant(poModule, "TREE_SHADOW_on", CPythonBackground::TREE_SHADOW_on);
	PyModule_AddIntConstant(poModule, "TREE_SHADOW_off", CPythonBackground::TREE_SHADOW_off);
	PyModule_AddIntConstant(poModule, "TREE_SHADOW_high", CPythonBackground::TREE_SHADOW_high);
	PyModule_AddIntConstant(poModule, "TREE_SHADOW_all", CPythonBackground::TREE_SHADOW_all);
	PyModule_AddIntConstant(poModule, "RAIN_0", CPythonBackground::RAIN_0);
	PyModule_AddIntConstant(poModule, "RAIN_1", CPythonBackground::RAIN_1);
	PyModule_AddIntConstant(poModule, "RAIN_2", CPythonBackground::RAIN_2);
	PyModule_AddIntConstant(poModule, "RAIN_3", CPythonBackground::RAIN_3);
	PyModule_AddIntConstant(poModule, "GRASS_0", CPythonBackground::GRASS_0);
	PyModule_AddIntConstant(poModule, "GRASS_1", CPythonBackground::GRASS_1);
	PyModule_AddIntConstant(poModule, "GRASS_2", CPythonBackground::GRASS_2);
	PyModule_AddIntConstant(poModule, "GRASS_3", CPythonBackground::GRASS_3);
	PyModule_AddIntConstant(poModule, "SPECULAR_off", CPythonBackground::SPECULAR_off);
	PyModule_AddIntConstant(poModule, "SPECULAR_on", CPythonBackground::SPECULAR_on);
	PyModule_AddIntConstant(poModule, "BLOOD_off", CPythonBackground::BLOOD_off);
	PyModule_AddIntConstant(poModule, "BLOOD_on", CPythonBackground::BLOOD_on);
}

