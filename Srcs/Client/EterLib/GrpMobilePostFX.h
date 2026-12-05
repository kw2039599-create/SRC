#pragma once

// Mobile-only (Android / iOS, OpenGL ES 3) scene post-processing:
//   - sun light shafts ("god rays")
//   - bloom (glow around bright lights and effects)
//   - cinematic colour grading
//
// The PC build never compiles the implementation (GrpMobilePostFX.cpp is empty there).
//
// Frame flow (see CPythonApplication::RenderGame):
//   MobilePostFX_BeginScene();        // after the offscreen shadow / reflection passes
//   ... clear, set camera ...
//   MobilePostFX_SetSceneLight(...);  // where the sun is for this camera
//   ... render the 3D scene ...
//   MobilePostFX_EndScene();          // before the UI is drawn
//
// When every effect is switched off and the render scale is 1.0, or if anything fails to initialise,
// the calls do nothing and the game renders straight to the screen exactly as before.

enum EMobilePostFXOption
{
	MOBILE_POSTFX_SUN_SHAFTS = 0,			// 0 / 1
	MOBILE_POSTFX_BLOOM = 1,				// 0 / 1
	MOBILE_POSTFX_CINEMATIC = 2,			// 0 / 1
	MOBILE_POSTFX_SUN_SHAFTS_STRENGTH = 3,	// 0.0 .. 3.0 (1.0 = default look)
	MOBILE_POSTFX_BLOOM_STRENGTH = 4,		// 0.0 .. 3.0
	MOBILE_POSTFX_CINEMATIC_STRENGTH = 5,	// 0.0 .. 3.0
	MOBILE_POSTFX_SUN_HAZE_STRENGTH = 6,	// 0.0 .. 3.0 - thin sun-lit haze that carries the beams (part of the sun shafts)
	MOBILE_POSTFX_WEATHER_CYCLE = 7,		// 0 / 1 - automatic day / weather cycle (stored here, used by uiweathercycle.py)
	MOBILE_POSTFX_RENDER_SCALE = 8,			// 0.5 .. 1.0 - the 3D world is drawn at this fraction of the screen
											// resolution and sharpened back up; the UI always stays at full resolution.
											// 1.0 = off. Default 0.85. Never goes below 720 lines.
	MOBILE_POSTFX_SHARPEN = 9,				// 0.0 .. 1.0 - how much the upscaled world is sharpened (default 0.6 = same edge contrast as full resolution)
	MOBILE_POSTFX_ADAPTIVE_RES = 10,		// 0 / 1 - adaptive resolution: draws the world smaller when below ~48 fps (GrpMobilePerf.h)
	MOBILE_POSTFX_POWER_SAVER = 11,			// 0 / 1 - power saver: idle 30 fps, far animations at 30, heat steps (GrpMobilePerf.h)
	MOBILE_POSTFX_OPTION_COUNT
};

// Options are stored in "UserData/mobile_gfx.cfg" (plain text) and default to ON (render scale 0.85, sharpen 0.6).
void MobilePostFX_SetOption(int iOption, float fValue);
float MobilePostFX_GetOption(int iOption);

void MobilePostFX_BeginScene();

// c_pfView / c_pfProj: the 4x4 view and projection matrices of the scene camera (D3D layout, 16 floats).
// c_pfLightDir:        direction the sun light travels (xyz), e.g. the environment's directional light.
// c_pfLightColor:      rgb colour of that light.
// fHazeAmount:         0..1, how much sun-lit haze the map can carry (0 indoors / in dark maps).
void MobilePostFX_SetSceneLight(const float* c_pfView, const float* c_pfProj, const float* c_pfLightDir, const float* c_pfLightColor, bool bNight, float fHazeAmount);

// 0..1: how much of the sun gets through the clouds (day / weather cycle); scales the light shafts.
// Call before MobilePostFX_SetSceneLight. 1 = clear sky (default).
void MobilePostFX_SetSunVisibility(float fVisibility);

void MobilePostFX_EndScene();
