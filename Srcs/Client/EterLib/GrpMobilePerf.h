#pragma once

// Mobile performance governor (Android / iOS only; the PC build never calls these).
//
// Two systems, each with its own switch in the mobile options page (stored with the graphics effects in
// UserData/mobile_gfx.cfg, see GrpMobilePostFX.h):
//
// 1. Adaptive resolution (MOBILE_POSTFX_ADAPTIVE_RES): when the game world runs below ~48 fps for a full
//    second AND the frame time is spent waiting for the graphics chip (not on the processor), the 3D world
//    is drawn a step smaller and sharpened a little more, until it reaches 50+ fps again. It only ever goes
//    down when that is proven to help (a step that brings no gain is taken back and not tried again for
//    30 s) and it climbs back step by step when there is headroom, with a growing wait after a failed try.
//    The UI never changes resolution. Cost: two clock reads per frame and a 30-number median twice a second.
//
// 2. Power saver (MOBILE_POSTFX_POWER_SAVER): saves processor and graphics work where it cannot be seen.
//    - 30 fps while nobody touches the screen for 6 s (3 s when the phone is warm); the first touch brings
//      60 fps back on the next frame.
//    - Characters further than 10 m from the player animate at 30 updates per second instead of 60
//      (6 m when the phone is warm). The player, the mount and nearby fighters keep the full rate.
//    - When the phone reports heat (Android thermal status / headroom, iOS thermal state) the world is
//      drawn one or two resolution steps lower until it cools down.
//    Android 12+ also gets a performance-hint session from MainActivity.java (always on, invisible), which
//    lets the phone use lower clock speeds for the same frame rate.

void MobilePerf_FrameBegin();				// first thing of every frame (NativeLib.render)
void MobilePerf_MarkWorldFrame();			// the 3D world is drawn in this frame (MobilePostFX_BeginScene)
void MobilePerf_NotifyTouch();				// a touch or key event arrived
void MobilePerf_SetTouchHeld(bool bHeld);	// a finger is on the screen right now
void MobilePerf_SetThermal(int iStatus, float fHeadroom);

int MobilePerf_GetTargetFps();				// 60, or 30 while idle (power saver)
float MobilePerf_GetSceneScaleFactor();		// multiplier for the scene render scale (1.0 = full)
float MobilePerf_GetSharpenBoost();			// extra sharpening for the lower steps
int MobilePerf_GetLevel();					// resolution step in use (0 = none)
