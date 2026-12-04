// Mobile day / weather cycle - the smooth part.
//
// uiweathercycle.py decides which sky (environment) and which weather the game should have; this
// file makes every change slow and natural instead of the instant switch of the option buttons:
//
//  - two environments are blended: light colours, fog colour, material, light direction, and the
//    two skies are cross-faded (CSkyBox mobile layers);
//  - the painted sun / moon of each sky is turned to the place the sun / moon has at this time of
//    day, and the light (shadows, light shafts, lens flare) comes from that place;
//  - rain and snow start far away and come closer, and leave the same way.
//
// The blend works on private copies of the environments, so a map change or an option button can
// replace the environment at any time: the cycle notices it and steps aside.
//
// Mobile only (Android / iOS). The PC build does not compile anything from this file.

#include "StdAfx.h"
#include "PythonBackground.h"
#include "PythonSystem.h"
#include "../gamelib/MapOutDoor.h"
#include "../eterlib/StateManager.h"
#include "../eterBase/Timer.h"
#include "../SpeedTreeLib/SpeedTreeForestDirectX8.h"
#include "../milesLib/SoundManager.h"

#ifdef __ANDROID__

#include <math.h>

// weather ambience loop (AndroidMain.cpp): a second looping player beside the field music
extern "C" bool MobileAmbientLoopPlay(const char* c_szCandidates, float fVolume);
extern "C" void MobileAmbientLoopSetVolume(float fVolume);
extern "C" void MobileAmbientLoopStop();

namespace
{
	const float c_fMWPi = 3.14159265358979f;
	const float c_fMWCalmWind = 0.5f;		// the game's normal wind strength
	const int c_iMWAmbientWind = 4;			// sound loop of the windy weather (after the 3 precipitation types)

	inline float MWApproach(float fValue, float fTarget, float fStep)
	{
		if (fValue < fTarget)
			return (fValue + fStep < fTarget) ? fValue + fStep : fTarget;
		if (fValue > fTarget)
			return (fValue - fStep > fTarget) ? fValue - fStep : fTarget;
		return fValue;
	}

	// rain / snow: distance at which the weather front starts (and to which it leaves)
	const float c_fMWFrontStartDistance = 9500.0f;

	inline bool MWIsFinite(float f)
	{
		return f == f && f < 1e30f && f > -1e30f;
	}

	inline float MWClamp01(float f)
	{
		if (!(f > 0.0f)) return 0.0f;
		if (f > 1.0f) return 1.0f;
		return f;
	}

	inline float MWSmooth(float t)
	{
		t = MWClamp01(t);
		return t * t * (3.0f - 2.0f * t);
	}

	inline float MWLerp(float a, float b, float t)
	{
		return a + (b - a) * t;
	}

	inline float MWWrapDegree(float f)
	{
		if (!MWIsFinite(f))
			return 0.0f;
		f = fmodf(f, 360.0f);
		if (f > 180.0f) f -= 360.0f;
		if (f < -180.0f) f += 360.0f;
		return f;
	}

	template <typename TColorType>
	inline void MWLerpColor(TColorType & o, const TColorType & a, const TColorType & b, float t)
	{
		o.r = MWLerp(a.r, b.r, t);
		o.g = MWLerp(a.g, b.g, t);
		o.b = MWLerp(a.b, b.b, t);
		o.a = MWLerp(a.a, b.a, t);
	}

	inline D3DXVECTOR3 MWRotateZ(const D3DXVECTOR3 & v, float fRadian)
	{
		const float c = cosf(fRadian);
		const float s = sinf(fRadian);
		return D3DXVECTOR3(v.x * c - v.y * s, v.x * s + v.y * c, v.z);
	}

	// azimuth (degrees) of the place a light comes from; 0 = towards -y, +90 = towards +x
	inline float MWLightAzimuth(const D3DXVECTOR3 & c_rv3LightDirection)
	{
		const float x = -c_rv3LightDirection.x;
		const float y = -c_rv3LightDirection.y;
		if (x * x + y * y < 1e-6f)
			return 0.0f;
		return atan2f(x, -y) * 180.0f / c_fMWPi;
	}

	// 3 colours (zenith / horizon / ground) out of a gradient sky, for the simple gradient layer
	void MWGetGradientColors(const TEnvironmentData & c_rkEnv, TColor & rkZenith, TColor & rkHorizon, TColor & rkGround)
	{
		const std::vector<TGradientColor> & c_rkVec = c_rkEnv.SkyBoxGradientColorVector;
		if (c_rkVec.empty())
		{
			rkZenith = TColor(c_rkEnv.FogColor.r * 0.7f, c_rkEnv.FogColor.g * 0.8f, c_rkEnv.FogColor.b, 1.0f);
			rkHorizon = TColor(c_rkEnv.FogColor.r, c_rkEnv.FogColor.g, c_rkEnv.FogColor.b, 1.0f);
			rkGround = rkHorizon;
			return;
		}

		size_t uUpper = c_rkEnv.bySkyBoxGradientLevelUpper;
		if (uUpper < 1) uUpper = 1;
		if (uUpper > c_rkVec.size()) uUpper = c_rkVec.size();

		rkZenith = c_rkVec.front().m_FirstColor;
		rkHorizon = c_rkVec[uUpper - 1].m_SecondColor;
		rkGround = c_rkVec.back().m_SecondColor;
		rkZenith.a = rkHorizon.a = rkGround.a = 1.0f;
	}
}

void CPythonBackground::__MWInitialize()
{
	m_bMWActive = false;
	m_bMWTransition = false;
	m_bMWPending = false;
	m_bMWStopping = false;
	m_fMWProgress = 0.0f;
	m_fMWDuration = 1.0f;
	m_fMWPendingDuration = 0.0f;
	m_iMWDominant = 0;
	m_dwMWLastTime = 0;
	m_iMWOverrides = 0;
	m_fMWSunAzimuth = m_fMWSunAzimuthTarget = 0.0f;
	m_fMWMoonAzimuth = m_fMWMoonAzimuthTarget = 0.0f;
	m_fMWSunVisibility = 1.0f;

	m_iMWPrecipType = MOBILE_WEATHER_PRECIP_NONE;
	m_iMWPrecipNextType = MOBILE_WEATHER_PRECIP_NONE;
	m_fMWPrecip = 0.0f;
	m_fMWPrecipTarget = 0.0f;
	m_fMWPrecipRate = 0.0f;
	m_fMWPrecipNextTarget = 0.0f;
	m_fMWPrecipNextSeconds = 0.0f;
	m_bMWRainLook = false;
	m_bMWSnowEnabledByUs = false;
	m_iMWAmbientType = MOBILE_WEATHER_PRECIP_NONE;
	m_fMWFog = m_fMWFogTarget = 0.0f;
	m_fMWFogRate = 1.0f;
	m_fMWWind = m_fMWWindTarget = c_fMWCalmWind;
	m_fMWWindRate = 1.0f;
	m_fMWSnowCover = m_fMWSnowCoverTarget = 0.0f;
	m_fMWSnowCoverRate = 1.0f;
	m_dwMWSnowLastTime = 0;
	m_dwMWSnowAllowedCheck = 0;
	m_bMWSnowAllowed = false;
}

bool CPythonBackground::MobileWeatherIsAllowedHere()
{
	if (!IsMapReady())
		return false;
	if (Frustum::Instance().isIndoor)
		return false;
	if (m_kSet_strDungeonMapName.end() != m_kSet_strDungeonMapName.find(m_strMapName))
		return false;
#if defined(__BL_ENVIRONMENT_EFFECT_OPTION__)
	if (!IsBoomMap(m_strMapName))
		return false;
#endif
	return true;
}

float CPythonBackground::__MWLayerYaw(const SMobileWeatherLayer & c_rkLayer) const
{
	float fTarget;
	switch (c_rkLayer.kState.iCelestial)
	{
		case MOBILE_WEATHER_CELESTIAL_SUN:
			fTarget = m_fMWSunAzimuth;
			break;
		case MOBILE_WEATHER_CELESTIAL_MOON:
			fTarget = m_fMWMoonAzimuth;
			break;
		default:
			return 0.0f;
	}
	return MWWrapDegree(fTarget - c_rkLayer.kState.fPaintedAzimuth) * c_fMWPi / 180.0f;
}

void CPythonBackground::__MWSetSkyLayer(int iLayer, const SMobileWeatherLayer & c_rkLayer)
{
	CMapOutdoor & rkMap = GetMapOutdoorRef();
	CSkyBox & rkSky = rkMap.MobileGetSkyBox();

	const TEnvironmentData & c_rkEnv = c_rkLayer.kEnv;
	TColor kZenith, kHorizon, kGround;
	MWGetGradientColors(c_rkEnv, kZenith, kHorizon, kGround);

	bool bTextureMode = (c_rkEnv.bSkyBoxTextureRenderMode == TRUE);
	if (bTextureMode)
	{
		bool bAnyFace = false;
		for (int i = 0; i < 6; ++i)
			bAnyFace = bAnyFace || !c_rkEnv.strSkyBoxFaceFileName[i].empty();
		bTextureMode = bAnyFace;
	}

	rkSky.MobileSetLayer(iLayer, c_rkEnv.strSkyBoxFaceFileName, bTextureMode, kZenith, kHorizon, kGround);
}

bool CPythonBackground::MobileWeatherTransition(int iEnvIndex, float fSeconds, const SMobileWeatherState & c_rkState)
{
	if (!IsMapReady())
		return false;

	const TEnvironmentData * c_pkTarget = NULL;
	if (!GetEnvironmentData(iEnvIndex, &c_pkTarget) || !c_pkTarget)
		return false;

	SMobileWeatherLayer kTarget;
	kTarget.kEnv = *c_pkTarget;
	kTarget.kState = c_rkState;
	if (!MWIsFinite(kTarget.kState.fPaintedAzimuth))
		kTarget.kState.fPaintedAzimuth = 0.0f;
	else if (fabsf(kTarget.kState.fPaintedAzimuth) > 720.0f)
	{
		// "unknown" (e.g. the map's own sky): take it from the sky's own light direction
		kTarget.kState.fPaintedAzimuth = MWLightAzimuth(kTarget.kEnv.DirLights[ENV_DIRLIGHT_BACKGROUND].Direction);
	}
	if (kTarget.kState.iCelestial < MOBILE_WEATHER_CELESTIAL_SUN || kTarget.kState.iCelestial > MOBILE_WEATHER_CELESTIAL_FIXED)
		kTarget.kState.iCelestial = MOBILE_WEATHER_CELESTIAL_FIXED;
	kTarget.kState.fSunVisibility = MWClamp01(kTarget.kState.fSunVisibility);
	for (int i = 0; i < 3; ++i)
	{
		if (!MWIsFinite(kTarget.kState.afSkyTint[i]) || kTarget.kState.afSkyTint[i] < 0.0f)
			kTarget.kState.afSkyTint[i] = 1.0f;
		if (kTarget.kState.afSkyTint[i] > 2.0f)
			kTarget.kState.afSkyTint[i] = 2.0f;
	}

	if (!MWIsFinite(fSeconds) || fSeconds < 0.0f)
		fSeconds = 0.0f;
	if (fSeconds > 600.0f)
		fSeconds = 600.0f;

	CMapOutdoor & rkMap = GetMapOutdoorRef();
	CSkyBox & rkSky = rkMap.MobileGetSkyBox();

	m_bMWStopping = false;

	if (!m_bMWActive)
	{
		m_bMWActive = true;
		m_bMWTransition = false;
		m_bMWPending = false;
		m_fMWProgress = 0.0f;
		m_dwMWLastTime = CTimer::Instance().GetCurrentMillisecond();

		if (fSeconds <= 0.0f || !mc_pcurEnvironmentData)
		{
			// jump (log in, teleport): no fade, the sky is ready at once
			m_akMWLayer[0] = kTarget;
			m_iMWDominant = 0;
			m_kMWBlend = kTarget.kEnv;
			mc_pcurEnvironmentData = &m_kMWBlend;
			rkMap.MobileWeatherBind(&m_kMWBlend);
			__MWSetSkyLayer(0, m_akMWLayer[0]);
			rkSky.MobileClearLayer(1);
			for (int i = 0; i < 12 && !rkSky.MobileLoadStep(); ++i) {}
			rkSky.SetSkyBoxScale(m_akMWLayer[0].kEnv.v3SkyBoxScale);
			rkMap.MobileWeatherInitLensFlare(m_akMWLayer[0].kEnv);
		}
		else
		{
			// fade from whatever is shown now (kept in its own orientation)
			SMobileWeatherLayer kCurrent;
			kCurrent.kEnv = *mc_pcurEnvironmentData;
			kCurrent.kState.iProfile = 0;
			kCurrent.kState.iCelestial = MOBILE_WEATHER_CELESTIAL_FIXED;
			kCurrent.kState.fPaintedAzimuth = 0.0f;
			kCurrent.kState.afSkyTint[0] = kCurrent.kState.afSkyTint[1] = kCurrent.kState.afSkyTint[2] = 1.0f;
			kCurrent.kState.fSunVisibility = 1.0f;

			m_akMWLayer[0] = kCurrent;
			m_iMWDominant = 0;
			m_kMWBlend = kCurrent.kEnv;
			mc_pcurEnvironmentData = &m_kMWBlend;
			rkMap.MobileWeatherBind(&m_kMWBlend);
			__MWSetSkyLayer(0, m_akMWLayer[0]);
			rkSky.MobileClearLayer(1);
			for (int i = 0; i < 12 && !rkSky.MobileLoadStep(); ++i) {}	// already in memory: cheap
			rkSky.SetSkyBoxScale(m_akMWLayer[0].kEnv.v3SkyBoxScale);

			__MWStartTransition(kTarget, fSeconds);
		}

		__MWApplyBlend(0.0f);
		return true;
	}

	if (m_bMWTransition)
	{
		// one change at a time: keep the newest wish and start it when the current one is done
		m_kMWPending = kTarget;
		m_fMWPendingDuration = fSeconds;
		m_bMWPending = true;
		return true;
	}

	if (fSeconds <= 0.0f)
	{
		m_akMWLayer[0] = kTarget;
		m_iMWDominant = 0;
		m_kMWBlend = kTarget.kEnv;
		__MWSetSkyLayer(0, m_akMWLayer[0]);
		rkSky.MobileClearLayer(1);
		for (int i = 0; i < 12 && !rkSky.MobileLoadStep(); ++i) {}
		rkSky.SetSkyBoxScale(m_akMWLayer[0].kEnv.v3SkyBoxScale);
		rkMap.MobileWeatherInitLensFlare(m_akMWLayer[0].kEnv);
		__MWApplyBlend(0.0f);
		return true;
	}

	__MWStartTransition(kTarget, fSeconds);
	return true;
}

void CPythonBackground::__MWStartTransition(const SMobileWeatherLayer & c_rkTarget, float fSeconds)
{
	m_akMWLayer[1] = c_rkTarget;
	m_fMWProgress = 0.0f;
	m_fMWDuration = (fSeconds > 0.05f) ? fSeconds : 0.05f;
	m_bMWTransition = true;

	__MWSetSkyLayer(1, m_akMWLayer[1]);	// its textures load one per frame in MobileWeatherUpdate

	CMapOutdoor & rkMap = GetMapOutdoorRef();
	if (m_akMWLayer[1].kEnv.bLensFlareEnable && !m_akMWLayer[0].kEnv.bLensFlareEnable)
		rkMap.MobileWeatherInitLensFlare(m_akMWLayer[1].kEnv);
}

void CPythonBackground::__MWFinishTransition()
{
	CMapOutdoor & rkMap = GetMapOutdoorRef();
	CSkyBox & rkSky = rkMap.MobileGetSkyBox();

	m_akMWLayer[0] = m_akMWLayer[1];
	m_bMWTransition = false;
	m_fMWProgress = 0.0f;
	rkSky.MobileSwapLayers();
	rkSky.SetSkyBoxScale(m_akMWLayer[0].kEnv.v3SkyBoxScale);

	if (m_iMWDominant != 0)
	{
		// the static (non-blended) part of the environment now comes from the new layer 0
		m_iMWDominant = 0;
	}
	__MWApplyBlend(0.0f);

	if (m_bMWStopping)
	{
		// back on the map's own environment: hand everything back to the normal path
		m_bMWStopping = false;
		const TEnvironmentData * c_pkDefault = NULL;
		__MWReleaseInternal(false);
		if (GetEnvironmentData(0, &c_pkDefault) && c_pkDefault)
			ResetEnvironmentDataPtr(c_pkDefault);
		return;
	}

	if (m_bMWPending)
	{
		m_bMWPending = false;
		__MWStartTransition(m_kMWPending, m_fMWPendingDuration);
	}
}

void CPythonBackground::MobileWeatherSetCelestialAzimuth(float fSunAzimuth, float fMoonAzimuth, bool bInstant)
{
	if (!MWIsFinite(fSunAzimuth) || !MWIsFinite(fMoonAzimuth))
		return;

	m_fMWSunAzimuthTarget = MWWrapDegree(fSunAzimuth);
	m_fMWMoonAzimuthTarget = MWWrapDegree(fMoonAzimuth);
	if (bInstant || !m_bMWActive)
	{
		m_fMWSunAzimuth = m_fMWSunAzimuthTarget;
		m_fMWMoonAzimuth = m_fMWMoonAzimuthTarget;
	}
}

void CPythonBackground::MobileWeatherSetPrecipitation(int iType, float fTarget, float fSeconds)
{
	if (iType < MOBILE_WEATHER_PRECIP_NONE || iType > MOBILE_WEATHER_PRECIP_SNOW)
		iType = MOBILE_WEATHER_PRECIP_NONE;
	fTarget = (iType == MOBILE_WEATHER_PRECIP_NONE) ? 0.0f : MWClamp01(fTarget);
	if (!MWIsFinite(fSeconds) || fSeconds < 0.0f)
		fSeconds = 0.0f;

	if (!m_bMWActive)
		return;

	if (iType == MOBILE_WEATHER_PRECIP_NONE)
	{
		m_iMWPrecipNextType = MOBILE_WEATHER_PRECIP_NONE;
		m_fMWPrecipTarget = 0.0f;
		m_fMWPrecipRate = (fSeconds > 0.05f) ? 1.0f / fSeconds : 1000.0f;
		return;
	}

	if (m_iMWPrecipType != MOBILE_WEATHER_PRECIP_NONE && m_iMWPrecipType != iType && m_fMWPrecip > 0.0f)
	{
		// different kind of weather: the current one leaves first, then the new one comes
		m_iMWPrecipNextType = iType;
		m_fMWPrecipNextTarget = fTarget;
		m_fMWPrecipNextSeconds = fSeconds;
		m_fMWPrecipTarget = 0.0f;
		if (m_fMWPrecipRate < 0.02f)
			m_fMWPrecipRate = 1.0f / 45.0f;
		return;
	}

	m_iMWPrecipType = iType;
	m_iMWPrecipNextType = MOBILE_WEATHER_PRECIP_NONE;
	m_fMWPrecipTarget = fTarget;
	m_fMWPrecipRate = (fSeconds > 0.05f) ? 1.0f / fSeconds : 1000.0f;
}

void CPythonBackground::__MWStopPrecipitationNow(bool bRestoreLook)
{
	g_kMobileWeatherParticles.iType = 0;
	g_kMobileWeatherParticles.fIntensity = 0.0f;
	g_kMobileWeatherParticles.fMinDistance = 0.0f;
	g_kMobileWeatherParticles.fSpawnCarry = 0.0f;

	if (bRestoreLook)
	{
		CPythonSystem & rkSystem = CPythonSystem::Instance();
		const bool bUserRain = rkSystem.GetRainModeOption();
#if defined(__BL_ENVIRONMENT_EFFECT_OPTION__)
		const bool bUserSnow = GetSnowModeOption() && rkSystem.GetSnowModeOption();
#else
		const bool bUserSnow = false;
#endif
		if (m_bMWRainLook && !bUserRain)
		{
			Frustum::Instance().selectRainFrustun = 0;
			Frustum::Instance().windSpeed = 0.5f;
			CSpeedTreeForestDirectX8::Instance().SetWindStrength(0.5f);
		}
		if (m_bMWSnowEnabledByUs && !bUserRain && !bUserSnow)
			m_SnowEnvironment.Disable();
	}

	m_bMWRainLook = false;
	m_bMWSnowEnabledByUs = false;
	if (m_iMWAmbientType != MOBILE_WEATHER_PRECIP_NONE)
	{
		MobileAmbientLoopStop();
		m_iMWAmbientType = MOBILE_WEATHER_PRECIP_NONE;
	}
	m_iMWPrecipType = MOBILE_WEATHER_PRECIP_NONE;
	m_iMWPrecipNextType = MOBILE_WEATHER_PRECIP_NONE;
	m_fMWPrecip = 0.0f;
	m_fMWPrecipTarget = 0.0f;
}

void CPythonBackground::__MWUpdatePrecipitation(float fElapsed)
{
	if (m_iMWPrecipType == MOBILE_WEATHER_PRECIP_NONE && m_fMWPrecip <= 0.0f)
		return;

	// move towards the target
	const float fStep = m_fMWPrecipRate * fElapsed;
	if (m_fMWPrecip < m_fMWPrecipTarget)
		m_fMWPrecip = (m_fMWPrecip + fStep < m_fMWPrecipTarget) ? m_fMWPrecip + fStep : m_fMWPrecipTarget;
	else if (m_fMWPrecip > m_fMWPrecipTarget)
		m_fMWPrecip = (m_fMWPrecip - fStep > m_fMWPrecipTarget) ? m_fMWPrecip - fStep : m_fMWPrecipTarget;

	const bool bRain = (m_iMWPrecipType == MOBILE_WEATHER_PRECIP_RAIN || m_iMWPrecipType == MOBILE_WEATHER_PRECIP_STORM);
	const int iRainFrustum = (m_iMWPrecipType == MOBILE_WEATHER_PRECIP_STORM) ? 25 : 8;

	if (m_fMWPrecip <= 0.0f && m_fMWPrecipTarget <= 0.0f)
	{
		// weather has left
		const int iNextType = m_iMWPrecipNextType;
		const float fNextTarget = m_fMWPrecipNextTarget;
		const float fNextSeconds = m_fMWPrecipNextSeconds;
		__MWStopPrecipitationNow(true);
		if (iNextType != MOBILE_WEATHER_PRECIP_NONE)
			MobileWeatherSetPrecipitation(iNextType, fNextTarget, fNextSeconds);
		return;
	}

	if (m_iMWPrecipType == MOBILE_WEATHER_PRECIP_NONE)
		return;

	if (!m_SnowEnvironment.IsEnabled())
	{
		m_SnowEnvironment.Enable();
		m_bMWSnowEnabledByUs = true;
	}

	// the visible front: far away at low intensity, at the player at full intensity
	const float fFront = 1.0f - MWSmooth(m_fMWPrecip / ((m_fMWPrecipTarget > 0.05f) ? m_fMWPrecipTarget : 1.0f));
	g_kMobileWeatherParticles.iType = bRain ? 1 : 2;
	g_kMobileWeatherParticles.iRainFrustum = iRainFrustum;
	g_kMobileWeatherParticles.fIntensity = m_fMWPrecip;
	g_kMobileWeatherParticles.fMinDistance = c_fMWFrontStartDistance * MWClamp01(fFront);

	// wet ground, stronger wind and thunder once the rain has reached the player
	if (bRain)
	{
		if (!m_bMWRainLook && m_fMWPrecip >= 0.5f)
		{
			m_bMWRainLook = true;
			const float fWind = (iRainFrustum == 25) ? 0.95f : 0.6f;
			Frustum::Instance().selectRainFrustun = iRainFrustum;
			Frustum::Instance().windSpeed = fWind;
			CSpeedTreeForestDirectX8::Instance().SetWindStrength(fWind);
		}
		else if (m_bMWRainLook && m_fMWPrecip < 0.35f)
		{
			m_bMWRainLook = false;
			Frustum::Instance().selectRainFrustun = 0;
			Frustum::Instance().windSpeed = 0.5f;
			CSpeedTreeForestDirectX8::Instance().SetWindStrength(0.5f);
		}
	}
}

void CPythonBackground::MobileWeatherSetFog(float fAmount, float fSeconds)
{
	if (!MWIsFinite(fAmount) || !MWIsFinite(fSeconds))
		return;
	m_fMWFogTarget = MWClamp01(fAmount);
	m_fMWFogRate = (fSeconds > 0.05f) ? 1.0f / fSeconds : 1000.0f;
}

void CPythonBackground::MobileWeatherSetWind(float fStrength, float fSeconds)
{
	if (!MWIsFinite(fStrength) || !MWIsFinite(fSeconds))
		return;
	if (fStrength < c_fMWCalmWind)
		fStrength = c_fMWCalmWind;
	if (fStrength > 1.0f)
		fStrength = 1.0f;
	m_fMWWindTarget = fStrength;
	m_fMWWindRate = (fSeconds > 0.05f) ? 0.5f / fSeconds : 1000.0f;	// calm -> strong in fSeconds
}

void CPythonBackground::MobileWeatherApplyFog(TEnvironmentData * pkEnv)
{
	// called every frame right after the game has written its own fog distances
	if (!m_bMWActive || !pkEnv || m_fMWFog <= 0.001f)
		return;

	// even-looking steps: 0.35 -> ends about 220 m away, 0.65 -> 120 m, 1.0 -> 60 m and starts 3 m from the camera
	const float a = MWClamp01(m_fMWFog);
	const float fNear = 2000.0f * powf(300.0f / 2000.0f, a);
	const float fFar = 45000.0f * powf(6000.0f / 45000.0f, a);

	pkEnv->bFogEnable = TRUE;
	if (fNear < pkEnv->m_fFogNearDistance)
		pkEnv->m_fFogNearDistance = fNear;
	if (fFar < pkEnv->m_fFogFarDistance)
		pkEnv->m_fFogFarDistance = fFar;
}

void CPythonBackground::MobileWeatherSetSnowCover(float fTarget, float fSeconds, float fNow)
{
	if (!MWIsFinite(fTarget) || !MWIsFinite(fSeconds) || !MWIsFinite(fNow))
		return;
	if (fNow >= 0.0f)
		m_fMWSnowCover = MWClamp01(fNow);
	m_fMWSnowCoverTarget = MWClamp01(fTarget);
	const float fDistance = fabsf(m_fMWSnowCoverTarget - m_fMWSnowCover);
	m_fMWSnowCoverRate = (fSeconds > 0.05f) ? fDistance / fSeconds : 1000.0f;
	if (m_fMWSnowCoverRate < 0.0001f)
		m_fMWSnowCoverRate = 0.0001f;
	m_dwMWSnowAllowedCheck = 0;		// look at the map again right away
}

void CPythonBackground::MobileWeatherUpdateSnowCover()
{
	const DWORD dwNow = CTimer::Instance().GetCurrentMillisecond();
	float fElapsed = (m_dwMWSnowLastTime != 0 && dwNow >= m_dwMWSnowLastTime) ? (float)(dwNow - m_dwMWSnowLastTime) * 0.001f : 0.0f;
	m_dwMWSnowLastTime = dwNow;
	if (fElapsed > 600.0f)
		fElapsed = 600.0f;	// the cover is slow: after a long pause (app in the background) it just catches up

	m_fMWSnowCover = MWApproach(m_fMWSnowCover, m_fMWSnowCoverTarget, m_fMWSnowCoverRate * fElapsed);

	if (!IsMapReady())
		return;

	bool bWanted = (m_fMWSnowCoverTarget > 0.0f || m_fMWSnowCover > 0.0f);
	if (bWanted)
	{
		// dungeons / indoor maps never get snow on the floor (checked once a second, not every frame)
		if (m_dwMWSnowAllowedCheck == 0 || dwNow - m_dwMWSnowAllowedCheck > 1000)
		{
			m_dwMWSnowAllowedCheck = dwNow ? dwNow : 1;
			m_bMWSnowAllowed = MobileWeatherIsAllowedHere();
		}
		if (!m_bMWSnowAllowed)
			bWanted = false;
	}

	GetMapOutdoorRef().MobileSetSnowCover(bWanted ? m_fMWSnowCover : 0.0f, bWanted);
}

void CPythonBackground::__MWUpdateFogWind(float fElapsed)
{
	m_fMWFog = MWApproach(m_fMWFog, m_fMWFogTarget, m_fMWFogRate * fElapsed);
	m_fMWWind = MWApproach(m_fMWWind, m_fMWWindTarget, m_fMWWindRate * fElapsed);

	// the trees get the stronger of the weather wind and the wind the rain brings
	float fWind = m_fMWWind;
	if (m_bMWRainLook)
	{
		const float fRainWind = (m_iMWPrecipType == MOBILE_WEATHER_PRECIP_STORM) ? 0.95f : 0.6f;
		if (fRainWind > fWind)
			fWind = fRainWind;
	}
	if (CPythonSystem::Instance().GetRainModeOption())
		return;		// the player's rain option sets the wind itself

	// in small steps, so the trees are not updated every frame during a slow change
	const float fDiff = fabsf(Frustum::Instance().windSpeed - fWind);
	if (fDiff > 0.02f || (fDiff > 0.002f && m_fMWWind == m_fMWWindTarget))
	{
		Frustum::Instance().windSpeed = fWind;
		CSpeedTreeForestDirectX8::Instance().SetWindStrength(fWind);
	}
}

void CPythonBackground::__MWUpdateAmbience()
{
	// the sound grows as the weather comes closer and fades as it leaves; it follows the sound
	// effects volume (not the music volume) and plays beside the field music
	const char* c_szFiles = NULL;
	float fLoudness = 0.0f;
	int iWant = m_iMWPrecipType;
	switch (m_iMWPrecipType)
	{
		case MOBILE_WEATHER_PRECIP_RAIN:
			c_szFiles = "data/sound/rain_light.mp3;sound/rain_light.mp3;data/sound/rain.mp3;sound/rain.mp3";
			fLoudness = 0.8f * MWSmooth(MWClamp01(m_fMWPrecip / 0.75f));
			break;
		case MOBILE_WEATHER_PRECIP_STORM:
			c_szFiles = "data/sound/rain.mp3;sound/rain.mp3;data/sound/rain_light.mp3;sound/rain_light.mp3";
			fLoudness = 1.0f * MWSmooth(MWClamp01(m_fMWPrecip / 0.75f));
			break;
		case MOBILE_WEATHER_PRECIP_SNOW:
			c_szFiles = "data/sound/blizzard.mp3;sound/blizzard.mp3";
			fLoudness = 0.3f * MWSmooth(MWClamp01(m_fMWPrecip / 0.75f));
			break;
		default:
			// no rain or snow: the wind itself can be heard once it is strong
			if (m_fMWWind > 0.68f)
			{
				iWant = c_iMWAmbientWind;
				c_szFiles = "data/sound/blizzard.mp3;sound/blizzard.mp3";
				fLoudness = 0.45f * MWSmooth(MWClamp01((m_fMWWind - 0.65f) / 0.3f));
			}
			break;
	}

	const float fVolume = c_szFiles ? MWClamp01(CSoundManager::Instance().GetSoundVolume() * fLoudness) : 0.0f;

	if (m_iMWAmbientType != iWant && m_iMWAmbientType != MOBILE_WEATHER_PRECIP_NONE)
	{
		MobileAmbientLoopStop();
		m_iMWAmbientType = MOBILE_WEATHER_PRECIP_NONE;
	}

	if (m_iMWAmbientType == MOBILE_WEATHER_PRECIP_NONE)
	{
		// start only when it can be heard (hysteresis with the stop below)
		if (c_szFiles && fVolume > 0.01f)
		{
			if (MobileAmbientLoopPlay(c_szFiles, fVolume))
				m_iMWAmbientType = iWant;
		}
		return;
	}

	if (fVolume < 0.003f)
	{
		MobileAmbientLoopStop();
		m_iMWAmbientType = MOBILE_WEATHER_PRECIP_NONE;
		return;
	}
	MobileAmbientLoopSetVolume(fVolume);
}

void CPythonBackground::__MWApplyBlend(float t)
{
	const SMobileWeatherLayer & a = m_akMWLayer[0];
	const SMobileWeatherLayer & b = m_bMWTransition ? m_akMWLayer[1] : m_akMWLayer[0];
	if (!m_bMWTransition)
		t = 0.0f;

	const TEnvironmentData & ea = a.kEnv;
	const TEnvironmentData & eb = b.kEnv;
	TEnvironmentData & o = m_kMWBlend;

	// the non-numeric part (sky names, flare files, ...) comes from the layer that dominates
	const int iDominant = (m_bMWTransition && t >= 0.5f) ? 1 : 0;
	if (iDominant != m_iMWDominant)
	{
		m_iMWDominant = iDominant;
		o = (iDominant == 1) ? eb : ea;
	}

	// lights: colours blend, the direction is each layer's own light turned with its sky
	const float fYawA = __MWLayerYaw(a);
	const float fYawB = __MWLayerYaw(b);
	D3DXVECTOR3 v3DirA = MWRotateZ(ea.DirLights[ENV_DIRLIGHT_BACKGROUND].Direction, fYawA);
	D3DXVECTOR3 v3DirB = MWRotateZ(eb.DirLights[ENV_DIRLIGHT_BACKGROUND].Direction, fYawB);
	D3DXVECTOR3 v3Dir = v3DirA + (v3DirB - v3DirA) * t;
	float fLen = sqrtf(v3Dir.x * v3Dir.x + v3Dir.y * v3Dir.y + v3Dir.z * v3Dir.z);
	if (!(fLen > 0.05f))
	{
		v3Dir = (t < 0.5f) ? v3DirA : v3DirB;
		fLen = sqrtf(v3Dir.x * v3Dir.x + v3Dir.y * v3Dir.y + v3Dir.z * v3Dir.z);
	}
	if (fLen > 1e-4f && MWIsFinite(fLen))
		v3Dir /= fLen;
	else
		v3Dir = D3DXVECTOR3(0.3f, 0.6f, -0.74f);
	if (v3Dir.z > -0.08f)
	{
		// the light must come from above (shadows, terrain lighting)
		v3Dir.z = -0.08f;
		const float fN = sqrtf(v3Dir.x * v3Dir.x + v3Dir.y * v3Dir.y + v3Dir.z * v3Dir.z);
		v3Dir /= fN;
	}

	for (int i = 0; i < ENV_DIRLIGHT_NUM; ++i)
	{
		o.bDirLightsEnable[i] = ea.bDirLightsEnable[i] || eb.bDirLightsEnable[i];
		MWLerpColor(o.DirLights[i].Diffuse, ea.DirLights[i].Diffuse, eb.DirLights[i].Diffuse, t);
		MWLerpColor(o.DirLights[i].Ambient, ea.DirLights[i].Ambient, eb.DirLights[i].Ambient, t);
		MWLerpColor(o.DirLights[i].Specular, ea.DirLights[i].Specular, eb.DirLights[i].Specular, t);
		o.DirLights[i].Direction = v3Dir;
	}

	MWLerpColor(o.Material.Diffuse, ea.Material.Diffuse, eb.Material.Diffuse, t);
	MWLerpColor(o.Material.Ambient, ea.Material.Ambient, eb.Material.Ambient, t);
	MWLerpColor(o.Material.Specular, ea.Material.Specular, eb.Material.Specular, t);
	MWLerpColor(o.Material.Emissive, ea.Material.Emissive, eb.Material.Emissive, t);
	o.Material.Power = MWLerp(ea.Material.Power, eb.Material.Power, t);

	o.bFogEnable = ea.bFogEnable || eb.bFogEnable;
	o.m_fFogNearDistance = MWLerp(ea.m_fFogNearDistance, eb.m_fFogNearDistance, t);
	o.m_fFogFarDistance = MWLerp(ea.m_fFogFarDistance, eb.m_fFogFarDistance, t);
	MWLerpColor(o.FogColor, ea.FogColor, eb.FogColor, t);

	o.fWindStrength = MWLerp(ea.fWindStrength, eb.fWindStrength, t);
	o.fWindRandom = MWLerp(ea.fWindRandom, eb.fWindRandom, t);

	// sky layers
	CMapOutdoor & rkMap = GetMapOutdoorRef();
	CSkyBox & rkSky = rkMap.MobileGetSkyBox();
	const float wA = 1.0f - t;
	const float wB = t;
	rkSky.MobileSetLayerView(0, m_bMWTransition ? wA : 1.0f, fYawA, TColor(a.kState.afSkyTint[0], a.kState.afSkyTint[1], a.kState.afSkyTint[2], 1.0f));
	if (m_bMWTransition)
		rkSky.MobileSetLayerView(1, wB, fYawB, TColor(b.kState.afSkyTint[0], b.kState.afSkyTint[1], b.kState.afSkyTint[2], 1.0f));

	// the map's own clouds belong to the map's own sky
	const float fCloudA = ea.strCloudTextureFileName.empty() ? 0.0f : 1.0f;
	const float fCloudB = eb.strCloudTextureFileName.empty() ? 0.0f : 1.0f;
	rkSky.MobileSetCloudAlpha(m_bMWTransition ? fCloudA * wA + fCloudB * wB : fCloudA);

	// lens flare fades with the sky that has it
	const float fFlareA = ea.bLensFlareEnable ? wA : 0.0f;
	const float fFlareB = (m_bMWTransition && eb.bLensFlareEnable) ? wB : 0.0f;
	const float fFlare = m_bMWTransition ? fFlareA + fFlareB : (ea.bLensFlareEnable ? 1.0f : 0.0f);
	if (fFlare > 0.01f)
	{
		const TEnvironmentData & ef = (fFlareB > fFlareA) ? eb : ea;
		rkMap.MobileWeatherSetLensFlare(true, ef.bMainFlareEnable == 1, ef.fLensFlareMaxBrightness * fFlare, ef.LensFlareBrightnessColor);
	}
	else
		rkMap.MobileWeatherSetLensFlare(false, false, 0.0f, ea.LensFlareBrightnessColor);

	// lighting profile used by SkyUtil
	CMapOutdoor::SMobileSkyProfile & rkProfile = CMapOutdoor::ms_kMobileSkyProfile;
	rkProfile.bActive = true;
	if (rkProfile.astrFace[0] != ea.strSkyBoxFaceFileName[0])
		rkProfile.astrFace[0] = ea.strSkyBoxFaceFileName[0];
	if (rkProfile.astrFace[1] != eb.strSkyBoxFaceFileName[0])
		rkProfile.astrFace[1] = eb.strSkyBoxFaceFileName[0];
	rkProfile.aiProfile[0] = a.kState.iProfile;
	rkProfile.aiProfile[1] = b.kState.iProfile;
	rkProfile.fBlend = t;

	m_fMWSunVisibility = MWLerp(a.kState.fSunVisibility, b.kState.fSunVisibility, t);
}

void CPythonBackground::MobileWeatherUpdate()
{
	if (!m_bMWActive)
		return;

	const DWORD dwNow = CTimer::Instance().GetCurrentMillisecond();
	float fElapsed = (m_dwMWLastTime != 0 && dwNow >= m_dwMWLastTime) ? (float)(dwNow - m_dwMWLastTime) * 0.001f : 0.0f;
	m_dwMWLastTime = dwNow;
	if (fElapsed > 0.25f)
		fElapsed = 0.25f;	// a hitch must not skip half a transition

	if (!IsMapReady() || mc_pcurEnvironmentData != &m_kMWBlend)
	{
		// somebody else chose an environment (map change, option button, server event)
		++m_iMWOverrides;
		__MWReleaseInternal(true);
		return;
	}

	CMapOutdoor & rkMap = GetMapOutdoorRef();
	CSkyBox & rkSky = rkMap.MobileGetSkyBox();
	rkSky.MobileLoadStep();

	// sun / moon move slowly towards where Python says they are
	const float fFollow = (fElapsed * 0.6f < 1.0f) ? fElapsed * 0.6f : 1.0f;
	m_fMWSunAzimuth = MWWrapDegree(m_fMWSunAzimuth + MWWrapDegree(m_fMWSunAzimuthTarget - m_fMWSunAzimuth) * fFollow);
	m_fMWMoonAzimuth = MWWrapDegree(m_fMWMoonAzimuth + MWWrapDegree(m_fMWMoonAzimuthTarget - m_fMWMoonAzimuth) * fFollow);

	if (m_bMWTransition && rkSky.MobileIsLayerReady(1))
	{
		m_fMWProgress += fElapsed / m_fMWDuration;
		if (m_fMWProgress >= 1.0f)
		{
			__MWFinishTransition();
			if (!m_bMWActive)
				return;
		}
	}

	__MWApplyBlend(m_bMWTransition ? MWSmooth(m_fMWProgress) : 0.0f);
	__MWUpdatePrecipitation(fElapsed);
	__MWUpdateFogWind(fElapsed);
	__MWUpdateAmbience();
}

void CPythonBackground::MobileWeatherStop(float fSeconds)
{
	if (!m_bMWActive)
		return;

	MobileWeatherSetPrecipitation(MOBILE_WEATHER_PRECIP_NONE, 0.0f, (fSeconds > 1.0f) ? fSeconds * 0.6f : fSeconds);

	SMobileWeatherState kState;
	kState.iProfile = 0;
	kState.iCelestial = MOBILE_WEATHER_CELESTIAL_FIXED;
	kState.fPaintedAzimuth = 0.0f;
	kState.afSkyTint[0] = kState.afSkyTint[1] = kState.afSkyTint[2] = 1.0f;
	kState.fSunVisibility = 1.0f;

	const TEnvironmentData * c_pkDefault = NULL;
	if (fSeconds <= 0.0f || !GetEnvironmentData(0, &c_pkDefault) || !c_pkDefault)
	{
		MobileWeatherRelease();
		return;
	}

	m_bMWPending = false;
	if (m_bMWTransition)
	{
		// queue it behind the running fade
		m_kMWPending.kEnv = *c_pkDefault;
		m_kMWPending.kState = kState;
		m_fMWPendingDuration = fSeconds;
		m_bMWPending = true;
	}
	else
	{
		SMobileWeatherLayer kTarget;
		kTarget.kEnv = *c_pkDefault;
		kTarget.kState = kState;
		__MWStartTransition(kTarget, fSeconds);
	}
	m_bMWStopping = true;
}

void CPythonBackground::__MWReleaseInternal(bool bOverridden)
{
	if (!m_bMWActive)
		return;

	m_bMWActive = false;
	m_bMWTransition = false;
	m_bMWPending = false;
	m_bMWStopping = false;

	// the particles stop being driven; the look (wet ground, wind) goes back only when nobody else
	// (the player's rain / snow option) has taken over
	__MWStopPrecipitationNow(true);
	m_fMWSunVisibility = 1.0f;

	// fog and wind of the weather go with it (the wind only when the player's rain option does not hold it)
	if (m_fMWWind > c_fMWCalmWind + 0.01f && !CPythonSystem::Instance().GetRainModeOption())
	{
		Frustum::Instance().windSpeed = c_fMWCalmWind;
		CSpeedTreeForestDirectX8::Instance().SetWindStrength(c_fMWCalmWind);
	}
	m_fMWFog = m_fMWFogTarget = 0.0f;
	m_fMWWind = m_fMWWindTarget = c_fMWCalmWind;

	if (IsMapReady())
	{
		CMapOutdoor & rkMap = GetMapOutdoorRef();
		rkMap.MobileWeatherUnbind();
		if (!bOverridden && mc_pcurEnvironmentData == &m_kMWBlend)
			rkMap.SetEnvironmentLensFlare();
	}
	CMapOutdoor::ms_kMobileSkyProfile.bActive = false;
}

void CPythonBackground::MobileWeatherRelease()
{
	if (!m_bMWActive)
		return;

	const bool bWeAreCurrent = (mc_pcurEnvironmentData == &m_kMWBlend);
	__MWReleaseInternal(false);

	// never leave the blend copy as the current environment once the cycle is off
	if (bWeAreCurrent && IsMapReady())
	{
		const TEnvironmentData * c_pkDefault = NULL;
		if (GetEnvironmentData(0, &c_pkDefault) && c_pkDefault)
			ResetEnvironmentDataPtr(c_pkDefault);
	}
}

#endif // __ANDROID__
