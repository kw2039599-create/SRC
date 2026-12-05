#include "StdAfx.h"
#include "GrpMobilePerf.h"
#include "GrpMobilePostFX.h"

// Mobile performance governor: adaptive resolution and power saver. See GrpMobilePerf.h.
//
// How "the graphics chip is the limit" is told apart from "the processor is the limit":
// for every frame the wall time between two frames is compared with the processor time the render thread
// really used in that time (CLOCK_THREAD_CPUTIME_ID). Waiting for the graphics chip (a full buffer queue,
// a blocking swap) is not processor time. So a slow frame whose thread was busy less than ~72% of the time
// was waiting for the graphics chip, and a smaller picture helps; a slow frame whose thread was busy all
// the time is processor work (scripts, animation, draw submission) and a smaller picture would only cost
// quality, so the resolution is left alone. Every step down is then checked: if the frames did not get at
// least 5% faster, the step is taken back and not tried again for 30 seconds.
//
// Spikes do not count: each decision uses the median of half a second of frames, and two slow half-seconds
// in a row are needed. Frames longer than 250 ms (loading, coming back from the background) are skipped.

#if defined(ENABLE_OPENGL) && defined(ANDROID)

#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <algorithm>

#if defined(MOBILE_PERF_TEST)
#define PERF_LOG(...) do { fprintf(stdout, __VA_ARGS__); fprintf(stdout, "\n"); } while (0)
#elif defined(__ANDROID__) && !defined(__APPLE__)
#include <android/log.h>
#define PERF_LOG(...) do { __android_log_print(ANDROID_LOG_INFO, "WorldOnline", __VA_ARGS__); TraceError(__VA_ARGS__); } while (0)
#else
#define PERF_LOG(...) do { fprintf(stdout, __VA_ARGS__); fprintf(stdout, "\n"); TraceError(__VA_ARGS__); } while (0)
#endif

// EterGrnLib/LODController.cpp: characters further than this from the player animate at 30 updates per
// second (0 = off)
extern "C" float g_fMobileAniLodDistance;

#if defined(MOBILE_PERF_TEST)
int64_t MobilePerfTest_NowNs();
int64_t MobilePerfTest_CpuNs();
#endif

namespace
{
	// ---- tuning --------------------------------------------------------------------------------------
	const int c_iActiveFps = 60;
	const int c_iIdleFps = 30;
	const int64_t c_iIdleDelayMs = 6000;			// no touch for this long: 30 fps
	const int64_t c_iIdleDelayWarmMs = 3000;		// ... when the phone is warm

	// resolution steps of the adaptive system (multiplied with the player's render scale)
	const float c_afLevelScale[] = { 1.0f, 0.92f, 0.85f, 0.78f, 0.72f, 0.66f };
	const int c_iLevelCount = (int)(sizeof(c_afLevelScale) / sizeof(c_afLevelScale[0]));

	const float c_fSlowFrameMs = 20.4f;			// median frame slower than this: below ~49 fps
	const float c_fStepTargetMs = 18.5f;			// a step down aims here (54 fps), so the game does not hover at 49
	const int c_iMaxStepsAtOnce = 3;
	const float c_fProbationSlowMs = 19.2f;		// after going back up the game must hold 52 fps, or the step is taken back
	const float c_fFastFrameMs = 17.8f;			// 56 fps or better: room to go back up
	const float c_fGpuWaitBusy = 0.72f;			// thread on the processor less than this share of the frame
	const int64_t c_iWindowMs = 500;
	const int c_iMinWindowFrames = 12;
	const int64_t c_iWindowMaxAgeMs = 1500;		// a window that never filled is thrown away
	const int64_t c_iSettleMs = 1500;			// after a step: the frames are not judged for this long
	const int64_t c_iFpsChangeSettleMs = 700;	// after a 30 <-> 60 fps change
	const float c_fMinGain = 0.05f;				// a step down must make the frames at least 5% faster
	const int64_t c_iNoGainBlockMs = 30000;		// doubles after every try without gain, up to 4 minutes
	const int64_t c_iNoGainBlockMaxMs = 240000;
	const int c_iFastWindowsForUp = 8;			// 4 s with room to spare before going back up a step
	const int64_t c_iUpBackoffMinMs = 8000;
	const int64_t c_iUpBackoffMaxMs = 120000;
	const int64_t c_iProbationMs = 3000;
	const int64_t c_iMaxFrameNs = 250LL * 1000000LL;
	const int64_t c_iStatsEveryMs = 60000;

	const float c_fAniLodDistance = 1000.0f;		// 10 m
	const float c_fAniLodDistanceWarm = 600.0f;	// 6 m

	struct SSample
	{
		float fMs;
		float fBusy;
	};

	struct SState
	{
		bool bStarted = false;

		// frame timing
		int64_t iPrevNs = 0;
		int64_t iPrevCpuNs = -1;
		bool bWorldThisFrame = false;

		// input
		int64_t iLastInputMs = 0;
		bool bTouchHeld = false;

		// thermal
		int iThermalStatus = 0;
		float fHeadroom = -1.0f;

		// frame rate
		int iTargetFps = c_iActiveFps;
		int64_t iFpsChangedMs = 0;
		int64_t iNowMs = 0;

		// adaptive resolution
		SSample akWindow[160];
		int iWindowCount = 0;
		int64_t iWindowStartMs = 0;
		int iLevel = 0;
		int64_t iSettleUntilMs = 0;
		int64_t iDownBlockedUntilMs = 0;
		int64_t iUpAllowedAtMs = 0;
		int64_t iProbationUntilMs = 0;
		int64_t iUpBackoffMs = c_iUpBackoffMinMs;
		int iSlowWindows = 0;
		int iFastWindows = 0;
		bool bVerifyDown = false;
		float fMsBeforeDown = 0.0f;
		int iLevelBeforeDown = 0;
		int64_t iNoGainBlockMs = c_iNoGainBlockMs;

		// numbers for the log line
		int64_t iStatStartMs = 0;
		int iStatFrames = 0;
		int iStatIdleFrames = 0;
		double dStatWallMs = 0.0;
		double dStatCpuMs = 0.0;
		int iStatDown = 0;
		int iStatUp = 0;
	};

	SState s;

	int64_t NowNs()
	{
#if defined(MOBILE_PERF_TEST)
		return MobilePerfTest_NowNs();
#else
		struct timespec ts;
		clock_gettime(CLOCK_MONOTONIC, &ts);
		return (int64_t)ts.tv_sec * 1000000000LL + (int64_t)ts.tv_nsec;
#endif
	}

	int64_t ThreadCpuNs()
	{
#if defined(MOBILE_PERF_TEST)
		return MobilePerfTest_CpuNs();
#else
		struct timespec ts;
		if (clock_gettime(CLOCK_THREAD_CPUTIME_ID, &ts) != 0)
			return -1;
		return (int64_t)ts.tv_sec * 1000000000LL + (int64_t)ts.tv_nsec;
#endif
	}

	bool IsAdaptiveOn()
	{
		return MobilePostFX_GetOption(MOBILE_POSTFX_ADAPTIVE_RES) > 0.5f;
	}

	bool IsSaverOn()
	{
		return MobilePostFX_GetOption(MOBILE_POSTFX_POWER_SAVER) > 0.5f;
	}

	// 0 = cool, 1 = warm (Android "moderate" / headroom 0.85+), 2 = hot ("severe" or worse / headroom 0.95+)
	int HeatLevel()
	{
		if (s.iThermalStatus >= 3 || s.fHeadroom >= 0.95f)
			return 2;
		if (s.iThermalStatus >= 2 || s.fHeadroom >= 0.85f)
			return 1;
		return 0;
	}

	float Median(float* pfValues, int iCount)
	{
		std::nth_element(pfValues, pfValues + iCount / 2, pfValues + iCount);
		return pfValues[iCount / 2];
	}

	void ResetWindow()
	{
		s.iWindowCount = 0;
		s.iWindowStartMs = 0;
	}

	void SetLevel(int iLevel, const char* c_szReason)
	{
		if (iLevel < 0)
			iLevel = 0;
		if (iLevel > c_iLevelCount - 1)
			iLevel = c_iLevelCount - 1;
		if (iLevel == s.iLevel)
			return;

		if (iLevel > s.iLevel)
			++s.iStatDown;
		else
			++s.iStatUp;

		s.iLevel = iLevel;
		s.iSettleUntilMs = s.iNowMs + c_iSettleMs;
		s.iSlowWindows = 0;
		s.iFastWindows = 0;
		ResetWindow();
		PERF_LOG("MobilePerf: resolution step %d (%d%% of the render scale) - %s", iLevel, (int)(c_afLevelScale[iLevel] * 100.0f + 0.5f), c_szReason);
	}

	void Evaluate()
	{
		float afMs[160];
		float afBusy[160];
		const int iCount = s.iWindowCount;
		for (int i = 0; i < iCount; ++i)
		{
			afMs[i] = s.akWindow[i].fMs;
			afBusy[i] = s.akWindow[i].fBusy;
		}
		ResetWindow();

		const float fMedMs = Median(afMs, iCount);
		const float fMedBusy = Median(afBusy, iCount);
		const bool bSlow = (fMedMs > c_fSlowFrameMs);
		const bool bFast = (fMedMs < c_fFastFrameMs);
		const bool bGpuWait = (fMedBusy < c_fGpuWaitBusy);

		// 1. a step down was just taken: did it help?
		if (s.bVerifyDown)
		{
			s.bVerifyDown = false;
			if (fMedMs > s.fMsBeforeDown * (1.0f - c_fMinGain))
			{
				// the smaller picture did not make the frames faster: something else limits this phone here
				s.iDownBlockedUntilMs = s.iNowMs + s.iNoGainBlockMs;
				s.iNoGainBlockMs = std::min(c_iNoGainBlockMaxMs, s.iNoGainBlockMs * 2);
				SetLevel(s.iLevelBeforeDown, "no gain, taken back");
				return;
			}
			s.iNoGainBlockMs = c_iNoGainBlockMs;
		}

		// 2. a step up was just taken: is it still fast enough?
		if (s.iProbationUntilMs)
		{
			if (fMedMs > c_fProbationSlowMs)
			{
				s.iProbationUntilMs = 0;
				s.iUpBackoffMs = std::min(c_iUpBackoffMaxMs, s.iUpBackoffMs * 2);
				s.iUpAllowedAtMs = s.iNowMs + s.iUpBackoffMs;
				SetLevel(s.iLevel + 1, "too slow after going up");
				return;
			}
			if (s.iNowMs >= s.iProbationUntilMs)
			{
				s.iProbationUntilMs = 0;
				s.iUpBackoffMs = std::max(c_iUpBackoffMinMs, s.iUpBackoffMs / 2);
			}
		}

		s.iSlowWindows = bSlow ? s.iSlowWindows + 1 : 0;
		s.iFastWindows = bFast ? s.iFastWindows + 1 : 0;

		// 3. below ~49 fps for a full second, waiting for the graphics chip: as many steps smaller as the
		//    pixel count says are needed to reach ~54 fps (graphics work grows with the number of pixels)
		if (s.iSlowWindows >= 2 && bGpuWait && s.iLevel < c_iLevelCount - 1 && s.iNowMs >= s.iDownBlockedUntilMs)
		{
			int iSteps = 1;
			const float fNow = c_afLevelScale[s.iLevel];
			while (iSteps < c_iMaxStepsAtOnce && s.iLevel + iSteps < c_iLevelCount - 1)
			{
				const float fNext = c_afLevelScale[s.iLevel + iSteps] / fNow;
				if (fMedMs * fNext * fNext <= c_fStepTargetMs)
					break;
				++iSteps;
			}
			s.fMsBeforeDown = fMedMs;
			s.iLevelBeforeDown = s.iLevel;
			s.bVerifyDown = true;
			SetLevel(s.iLevel + iSteps, "below 49 fps, waiting for the graphics chip");
			return;
		}

		// 4. 4 s at 56+ fps: one step back up, on probation
		if (s.iFastWindows >= c_iFastWindowsForUp && s.iLevel > 0 && s.iNowMs >= s.iUpAllowedAtMs && !s.iProbationUntilMs)
		{
			s.iProbationUntilMs = s.iNowMs + c_iSettleMs + c_iProbationMs;
			SetLevel(s.iLevel - 1, "headroom, going back up");
		}
	}

	int ComputeTargetFps()
	{
		if (!IsSaverOn() || s.bTouchHeld)
			return c_iActiveFps;
		const int64_t iDelay = HeatLevel() ? c_iIdleDelayWarmMs : c_iIdleDelayMs;
		if (s.iNowMs - s.iLastInputMs < iDelay)
			return c_iActiveFps;
		return c_iIdleFps;
	}

	void WriteStats()
	{
		if (s.iNowMs - s.iStatStartMs < c_iStatsEveryMs)
			return;
		if (s.iStatFrames > 0 && s.dStatWallMs > 1.0)
		{
			const double dSeconds = s.dStatWallMs / 1000.0;
			PERF_LOG("MobilePerf: %.1f fps, render thread %.0f%% busy, idle %d%% of the time, resolution step %d, heat %d, steps down %d / up %d (adaptive %s, saver %s)",
				(double)s.iStatFrames / dSeconds,
				100.0 * s.dStatCpuMs / s.dStatWallMs,
				(int)(100.0 * (double)s.iStatIdleFrames / (double)s.iStatFrames + 0.5),
				s.iLevel, HeatLevel(), s.iStatDown, s.iStatUp,
				IsAdaptiveOn() ? "on" : "off", IsSaverOn() ? "on" : "off");
		}
		s.iStatStartMs = s.iNowMs;
		s.iStatFrames = 0;
		s.iStatIdleFrames = 0;
		s.dStatWallMs = 0.0;
		s.dStatCpuMs = 0.0;
		s.iStatDown = 0;
		s.iStatUp = 0;
	}
}

// LODController.cpp defines g_fMobileAniLodDistance on mobile; the test harness defines its own.

void MobilePerf_FrameBegin()
{
	const int64_t iNow = NowNs();
	const int64_t iCpu = ThreadCpuNs();
	s.iNowMs = iNow / 1000000LL;

	if (!s.bStarted)
	{
		s.bStarted = true;
		s.iLastInputMs = s.iNowMs;
		s.iStatStartMs = s.iNowMs;
		s.iFpsChangedMs = s.iNowMs;
	}
	else
	{
		const int64_t iDt = iNow - s.iPrevNs;
		const int64_t iDc = (iCpu >= 0 && s.iPrevCpuNs >= 0) ? (iCpu - s.iPrevCpuNs) : -1;

		if (iDt > 0 && iDt < c_iMaxFrameNs)
		{
			++s.iStatFrames;
			if (s.iTargetFps < c_iActiveFps)
				++s.iStatIdleFrames;
			s.dStatWallMs += (double)iDt / 1000000.0;
			if (iDc >= 0)
				s.dStatCpuMs += (double)iDc / 1000000.0;
		}

		const bool bAdaptive = IsAdaptiveOn();
		if (iDt <= 0 || iDt >= c_iMaxFrameNs)
		{
			// loading, a long hitch or the app coming back: start the measurement again
			ResetWindow();
			s.iSlowWindows = 0;
			s.iFastWindows = 0;
		}
		else if (bAdaptive && s.bWorldThisFrame && iDc >= 0 && s.iTargetFps >= c_iActiveFps &&
			s.iNowMs >= s.iSettleUntilMs && s.iNowMs >= s.iFpsChangedMs + c_iFpsChangeSettleMs)
		{
			if (s.iWindowCount == 0)
				s.iWindowStartMs = s.iNowMs;
			if (s.iWindowCount < (int)(sizeof(s.akWindow) / sizeof(s.akWindow[0])))
			{
				SSample& rkSample = s.akWindow[s.iWindowCount++];
				rkSample.fMs = (float)((double)iDt / 1000000.0);
				float fBusy = (float)((double)iDc / (double)iDt);
				rkSample.fBusy = (fBusy > 1.0f) ? 1.0f : fBusy;
			}
		}

		if (!bAdaptive)
		{
			if (s.iLevel != 0 || s.bVerifyDown || s.iProbationUntilMs)
			{
				s.bVerifyDown = false;
				s.iProbationUntilMs = 0;
				SetLevel(0, "adaptive resolution switched off");
			}
			ResetWindow();
		}
		else if (s.iWindowCount > 0)
		{
			const int64_t iAge = s.iNowMs - s.iWindowStartMs;
			if (iAge >= c_iWindowMs && s.iWindowCount >= c_iMinWindowFrames)
				Evaluate();
			else if (iAge > c_iWindowMaxAgeMs)
				ResetWindow();
		}
	}

	s.iPrevNs = iNow;
	s.iPrevCpuNs = iCpu;
	s.bWorldThisFrame = false;

	// characters far from the player animate at 30 updates per second while the power saver is on
	if (IsSaverOn())
		g_fMobileAniLodDistance = HeatLevel() ? c_fAniLodDistanceWarm : c_fAniLodDistance;
	else
		g_fMobileAniLodDistance = 0.0f;

	WriteStats();
}

void MobilePerf_MarkWorldFrame()
{
	s.bWorldThisFrame = true;
}

void MobilePerf_NotifyTouch()
{
	s.iLastInputMs = NowNs() / 1000000LL;
}

void MobilePerf_SetTouchHeld(bool bHeld)
{
	s.bTouchHeld = bHeld;
	if (bHeld)
		s.iLastInputMs = s.iNowMs;
}

void MobilePerf_SetThermal(int iStatus, float fHeadroom)
{
	const int iOldHeat = HeatLevel();
	s.iThermalStatus = (iStatus < 0) ? 0 : iStatus;
	s.fHeadroom = (fHeadroom == fHeadroom) ? fHeadroom : -1.0f;	// NaN = not known
	const int iNewHeat = HeatLevel();
	if (iNewHeat != iOldHeat)
		PERF_LOG("MobilePerf: phone heat %d -> %d (thermal status %d, headroom %.2f)", iOldHeat, iNewHeat, s.iThermalStatus, s.fHeadroom);
}

int MobilePerf_GetTargetFps()
{
	// asked by the Java / iOS layer right before the next frame, after this frame's input was read
	if (!s.bStarted)
		return c_iActiveFps;
	s.iNowMs = NowNs() / 1000000LL;
	const int iFps = ComputeTargetFps();
	if (iFps != s.iTargetFps)
	{
		s.iTargetFps = iFps;
		s.iFpsChangedMs = s.iNowMs;
	}
	return iFps;
}

int MobilePerf_GetLevel()
{
	int iLevel = IsAdaptiveOn() ? s.iLevel : 0;
	if (IsSaverOn())
		iLevel = std::max(iLevel, HeatLevel());	// warm: one step lower, hot: two steps lower
	if (iLevel > c_iLevelCount - 1)
		iLevel = c_iLevelCount - 1;
	return iLevel;
}

float MobilePerf_GetSceneScaleFactor()
{
	return c_afLevelScale[MobilePerf_GetLevel()];
}

float MobilePerf_GetSharpenBoost()
{
	// a little more sharpening for each step: +0.08 at the first, +0.34 at the last
	return 1.0f - c_afLevelScale[MobilePerf_GetLevel()];
}

#endif
