// PythonBackground.h: interface for the CPythonBackground class.
//
//////////////////////////////////////////////////////////////////////

#if !defined(AFX_PYTHONBACKGROUND_H__A202CB18_9553_4CF3_8500_5D7062B55432__INCLUDED_)
#define AFX_PYTHONBACKGROUND_H__A202CB18_9553_4CF3_8500_5D7062B55432__INCLUDED_

#if _MSC_VER > 1000
#pragma once
#endif // _MSC_VER > 1000

#include "../gamelib/MapManager.h"
#include "../gamelib/TerrainDecal.h"
#include "../gamelib/SnowEnvironment.h"

class CInstanceBase;

class CPythonBackground : public CMapManager, public CSingleton<CPythonBackground>
{
public:
	enum
	{
		GRAPHICS_OFF,
		GRAPHICS_MEDIUM,
		GRAPHICS_HIGH,
		GRAPHICS_ULTRA,
		GRAPHICS_HIGH_ULTRA,
		GRAPHICS_MAX,
	};

	enum ERainLevel
	{
		RAIN_0,
		RAIN_1,
		RAIN_2,
		RAIN_3,
		RAIN_4,
	};

	enum ETreeShadow
	{
		TREE_SHADOW_on,
		TREE_SHADOW_off,
		TREE_SHADOW_high,
		TREE_SHADOW_all,
	};

	enum ETerrainShadow
	{
		TERRAIN_SHADOW_off,
		TERRAIN_SHADOW_on,
	};

	enum EShadowQuality
	{
		SHADOW_QUALITY_BAD,
		SHADOW_QUALITY_AVERAGE,
		SHADOW_QUALITY_GOOD,
		SHADOW_QUALITY_ULTRA,
	};

	enum ESpecularQuality
	{
		SPECULAR_on,
		SPECULAR_off,
	};

	enum EBloodQuality
	{
		BLOOD_on,
		BLOOD_off,
	};

	enum
	{
		SHADOW_NONE,
		SHADOW_GROUND,
		SHADOW_GROUND_AND_SOLO,
		SHADOW_ALL,
		SHADOW_ALL_HIGH,
		SHADOW_ALL_MAX,
	};

	enum
	{
		DISTANCE0,
		DISTANCE1,
		DISTANCE2,
		DISTANCE3,
		DISTANCE4,
		NUM_DISTANCE_SET
	};

	enum
	{
		DAY_MODE_LIGHT,
		DAY_MODE_DARK,
	};

	enum EGrassType
	{
		GRASS_0,
		GRASS_1,
		GRASS_2,
		GRASS_3,
	};

	typedef struct SVIEWDISTANCESET
	{
		float m_fFogStart;
		float m_fFogEnd;
		float m_fFarClip;
		D3DXVECTOR3 m_v3SkyBoxScale;
	} TVIEWDISTANCESET;

public:
	CPythonBackground();
	virtual ~CPythonBackground();

	void Initialize();

	void Destroy();
	void Create();

	void GlobalPositionToLocalPosition(LONG& rGlobalX, LONG& rGlobalY);
	void LocalPositionToGlobalPosition(LONG& rLocalX, LONG& rLocalY);

	void EnableTerrainOnlyForHeight();
	bool SetSplatLimit(int iSplatNum);
	bool SetVisiblePart(int ePart, bool isVisible);
	bool SetShadowLevel(int eLevel);

	void RefreshShadowLevel();
	void RefreshGraphicsLevel();

	bool SetGraphicsLevel(int eLevel);
	bool SetRainLevel(int eLevel);
	bool SetTreeShadow(int eLevel);
	bool SetGrassType(int eLevel);
	bool SetTerrainShadow(int eLevel);
	bool SetShadowQualityLevel(int eLevel);
	bool SetBloodLevel(int eLevel);
	bool SetSpecularLevel(int eLevel);

	void SelectViewDistanceNum(int eNum);
	void SetViewDistanceSet(int eNum, float fFarClip);
	float GetFarClip();

	DWORD GetRenderShadowTime();
	void GetDistanceSetInfo(int * peNum, float * pfStart, float * pfEnd, float * pfFarClip);

	bool GetPickingPoint(D3DXVECTOR3 * v3IntersectPt);
	bool GetPickingPointWithRay(const CRay & rRay, D3DXVECTOR3 * v3IntersectPt);
	bool GetPickingPointWithRayOnlyTerrain(const CRay & rRay, D3DXVECTOR3 * v3IntersectPt);
	BOOL GetLightDirection(D3DXVECTOR3 & rv3LightDirection);

	void Update(float fCenterX, float fCenterY, float fCenterZ);

	void CreateCharacterShadowTexture();
	void ReleaseCharacterShadowTexture();
	void Render();
	void RenderSnow();
	void RenderPCBlocker();
	void RenderCollision();
	void RenderShadow();
	void RenderCharacterShadowToTextureOriginal();
	void RenderCharacterShadowToTexture();
	void RenderCharacterShadowToTexture2();
	void RenderCharacterShadowToTexture3();
	void RenderCharacterShadowToTexture4();
	void RenderGrass();
	void RenderSky();
	void RenderCloud();
	void RenderWater();
	void RenderEffect();
	void RenderBeforeLensFlare();
	void RenderAfterLensFlare();

	bool CheckAdvancing(CInstanceBase * pInstance);

	void SetCharacterDirLight();
	void SetBackgroundDirLight();

	void GetUnderwaterCamera();
	void RenderWaterReflection();
	void RenderPuddleReflection();

#if defined(WJ_COMBAT_ZONE)
	void CreateCombatZoneTargetsLeaving(DWORD dwID, DWORD dwChrVID);
	void CreateCombatZoneTargetsLeaving(DWORD dwID, long lx, long ly);
#endif
	void ChangeToDay();
	void ChangeToNight();
	void EnableSnowEnvironment();
	void DisableSnowEnvironment();
	void SetXMaxTree(int iGrade);

	void ClearGuildArea();
	void RegisterGuildArea(int isx, int isy, int iex, int iey);

	void CreateTargetEffect(DWORD dwID, DWORD dwChrVID);
	void CreateTargetEffect2(DWORD dwID, DWORD dwChrVID);
	void CreateTargetEffect(DWORD dwID, long lx, long ly);
	void CreateTargetEffect2(DWORD dwID, long lx, long ly);
	void DeleteTargetEffect(DWORD dwID);

	void CreateSpecialEffect(DWORD dwID, float fx, float fy, float fz, const char * c_szFileName);
	void DeleteSpecialEffect(DWORD dwID);
#ifdef ENABLE_SHOP_SEARCH_SYSTEM
	void CreateSpecialShopPosEffect(DWORD dwID, float fx, float fy, float fz, const char * c_szFileName);
	void DeleteSpecialShopPosEffect();
#endif

	void Warp(DWORD dwX, DWORD dwY);

	void VisibleGuildArea();
	void DisableGuildArea();

	void RegisterDungeonMapName(const char * c_szMapName);
	TMapInfo* GlobalPositionToMapInfo(DWORD dwGlobalX, DWORD dwGlobalY);
	const char* GetWarpMapName();

#if defined(__BL_ENVIRONMENT_EFFECT_OPTION__)
public:
	bool IsBoomMap(const std::string& sMapName) const;
	bool IsSnowMap(const std::string& sMapName) const;
	int GetDayMode() const;

	void SetXMasShowEvent(bool bMode);
	bool GetXMasShowEvent() const;

	void SetNightModeOption(bool bMode);
	bool GetNightModeOption() const;
	
	void SetSnowModeOption(bool bMode);
	bool GetSnowModeOption() const;

	void SetSnowTextureModeOption(bool bMode);
	bool GetSnowTextureModeOption() const;

private:
	bool m_bXMasShowEvent;
	bool m_bNightMode;
	bool m_bSnowMode;
	bool m_bSnowTextureMode;
#endif

#ifdef __ANDROID__
	// ---- Mobile day / weather cycle (PythonBackgroundMobileWeather.cpp) ------------------------
	// The Python side (uiweathercycle.py) decides WHAT the sky should be; this part makes every
	// change slow and smooth: two environments are blended (light, fog, sky textures, sun / moon
	// position) and rain / snow come in from the distance.
public:
	enum EMobileWeatherCelestial
	{
		MOBILE_WEATHER_CELESTIAL_SUN,		// the bright spot in the sky follows the sun's path
		MOBILE_WEATHER_CELESTIAL_MOON,		// ... the moon's path
		MOBILE_WEATHER_CELESTIAL_FIXED,		// the sky keeps its own orientation
	};

	enum EMobileWeatherPrecipitation
	{
		MOBILE_WEATHER_PRECIP_NONE,
		MOBILE_WEATHER_PRECIP_RAIN,
		MOBILE_WEATHER_PRECIP_STORM,
		MOBILE_WEATHER_PRECIP_SNOW,
	};

	struct SMobileWeatherState
	{
		int iProfile;				// lighting profile, see CMapOutdoor::SMobileSkyProfile
		int iCelestial;				// EMobileWeatherCelestial
		float fPaintedAzimuth;		// where the sun / moon is painted in this sky (degrees)
		float afSkyTint[3];			// multiplies the sky texture
		float fSunVisibility;		// 0..1, light shafts strength
	};

	bool	MobileWeatherTransition(int iEnvIndex, float fSeconds, const SMobileWeatherState & c_rkState);
	void	MobileWeatherSetCelestialAzimuth(float fSunAzimuth, float fMoonAzimuth, bool bInstant);
	void	MobileWeatherSetPrecipitation(int iType, float fTarget, float fSeconds);
	void	MobileWeatherStop(float fSeconds);
	void	MobileWeatherRelease();
	void	MobileWeatherUpdate();
	bool	MobileWeatherIsActive() const { return m_bMWActive; }
	bool	MobileWeatherIsBusy() const { return m_bMWActive && (m_bMWTransition || m_bMWPending); }
	float	MobileWeatherGetSunVisibility() const { return m_fMWSunVisibility; }
	float	MobileWeatherGetPrecipitation() const { return m_fMWPrecip; }
	int		MobileWeatherGetOverrideCount() const { return m_iMWOverrides; }
	// fog weather: 0 = the game's normal fog, about 0.35 light haze, 0.65 fog, 1 = heavy fog close to the camera
	void	MobileWeatherSetFog(float fAmount, float fSeconds);
	// wind: 0.5 = calm (the game's normal value) ... 1.0 = strong wind
	void	MobileWeatherSetWind(float fStrength, float fSeconds);
	float	MobileWeatherGetFog() const { return m_bMWActive ? m_fMWFog : 0.0f; }
	void	MobileWeatherApplyFog(TEnvironmentData * pkEnv);
	bool	MobileWeatherIsAllowedHere();
	// snow on the ground: 0 = none ... 1 = fully white; goes to fTarget in fSeconds.
	// fNow >= 0 sets the current cover first (entering a map: no slow fade behind the loading screen)
	void	MobileWeatherSetSnowCover(float fTarget, float fSeconds, float fNow);
	float	MobileWeatherGetSnowCover() const { return m_fMWSnowCover; }
	// every frame, also while the sky cycle itself is not running (the snow still has to melt)
	void	MobileWeatherUpdateSnowCover();

private:
	struct SMobileWeatherLayer
	{
		TEnvironmentData kEnv;
		SMobileWeatherState kState;
	};

	void	__MWInitialize();
	void	__MWSetSkyLayer(int iLayer, const SMobileWeatherLayer & c_rkLayer);
	void	__MWStartTransition(const SMobileWeatherLayer & c_rkTarget, float fSeconds);
	void	__MWFinishTransition();
	void	__MWReleaseInternal(bool bOverridden);
	void	__MWApplyBlend(float t);
	void	__MWUpdatePrecipitation(float fElapsed);
	void	__MWStopPrecipitationNow(bool bRestoreLook);
	void	__MWUpdateAmbience();
	void	__MWUpdateFogWind(float fElapsed);
	float	__MWLayerYaw(const SMobileWeatherLayer & c_rkLayer) const;

	bool m_bMWActive;
	bool m_bMWTransition;
	bool m_bMWPending;
	bool m_bMWStopping;
	float m_fMWProgress;
	float m_fMWDuration;
	float m_fMWPendingDuration;
	int m_iMWDominant;
	SMobileWeatherLayer m_akMWLayer[2];
	SMobileWeatherLayer m_kMWPending;
	TEnvironmentData m_kMWBlend;
	DWORD m_dwMWLastTime;
	int m_iMWOverrides;
	float m_fMWSunAzimuth, m_fMWSunAzimuthTarget;
	float m_fMWMoonAzimuth, m_fMWMoonAzimuthTarget;
	float m_fMWSunVisibility;

	int m_iMWPrecipType;
	int m_iMWPrecipNextType;
	float m_fMWPrecip;
	float m_fMWPrecipTarget;
	float m_fMWPrecipRate;
	float m_fMWPrecipNextTarget;
	float m_fMWPrecipNextSeconds;
	bool m_bMWRainLook;
	bool m_bMWSnowEnabledByUs;
	int m_iMWAmbientType;		// weather whose sound loop is playing (0 = none, 1-3 precipitation, 4 = wind)
	float m_fMWFog, m_fMWFogTarget, m_fMWFogRate;
	float m_fMWWind, m_fMWWindTarget, m_fMWWindRate;
	float m_fMWSnowCover, m_fMWSnowCoverTarget, m_fMWSnowCoverRate;
	DWORD m_dwMWSnowLastTime;
	DWORD m_dwMWSnowAllowedCheck;
	bool m_bMWSnowAllowed;
#endif

protected:
	void __CreateProperty();
	bool __IsSame(std::set<int> & rleft, std::set<int> & rright);

protected:
	std::string m_strMapName;

private:
	CSnowEnvironment m_SnowEnvironment;

	int m_iDayMode;
	int m_iXMasTreeGrade;

	int m_eShadowLevel;
	int m_eGraphicsLevel;
	int m_eShadowQualityLevel;
	int m_eShadowTargetLevel;
	int m_eTerrainShadow;
	int m_eTreeShadow;
	int m_eRainLevel;
	int m_eSpecularLevel;
	int m_eBloodLevel;
	int m_eGrassType;

	int m_eViewDistanceNum;

	BOOL m_bVisibleGuildArea;

	DWORD m_dwRenderShadowTime;

	DWORD m_dwBaseX;
	DWORD m_dwBaseY;

	TVIEWDISTANCESET m_ViewDistanceSet[NUM_DISTANCE_SET];
#if defined(WJ_COMBAT_ZONE)
	std::map<DWORD, DWORD> m_kMapCombatZone_dwTargetID_dwChrID;
#endif
	std::set<int> m_kSet_iShowingPortalID;
	std::set<std::string> m_kSet_strDungeonMapName;
	std::map<DWORD, DWORD> m_kMap_dwTargetID_dwChrID;
	std::map<DWORD, DWORD> m_kMap_dwTargetID_dwChrID2;
	struct SReserveTargetEffect
	{
		int ilx;
		int ily;
	};
	std::map<DWORD, SReserveTargetEffect> m_kMap_dwID_kReserveTargetEffect;

	struct FFindWarpMapName
	{
		DWORD m_dwX, m_dwY;
		FFindWarpMapName(DWORD dwX, DWORD dwY)
		{
			m_dwX = dwX;
			m_dwY = dwY;
		}
		bool operator() (TMapInfo & rMapInfo)
		{
			if (m_dwX < rMapInfo.m_dwBaseX || m_dwX >= rMapInfo.m_dwEndX || m_dwY < rMapInfo.m_dwBaseY || m_dwY >= rMapInfo.m_dwEndY)
				return false;
			return true;
		}
	};
};

#endif // !defined(AFX_PYTHONBACKGROUND_H__A202CB18_9553_4CF3_8500_5D7062B55432__INCLUDED_)
