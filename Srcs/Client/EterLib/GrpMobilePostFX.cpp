#include "StdAfx.h"
#include "GrpOpenGL.h"
#include "GrpMobilePostFX.h"
#include "GrpMobilePerf.h"

#if defined(ENABLE_OPENGL) && defined(ANDROID)

#include <math.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>

extern "C" int g_MobileScreenTargetWidth;
extern "C" int g_MobileScreenTargetHeight;

#if defined(__ANDROID__) && !defined(__APPLE__)
#include <android/log.h>
#define POSTFX_LOGI(...) __android_log_print(ANDROID_LOG_INFO, "WorldOnline", __VA_ARGS__)
#define POSTFX_LOGE(...) __android_log_print(ANDROID_LOG_ERROR, "WorldOnline", __VA_ARGS__)
#else
#define POSTFX_LOGI(...) do { fprintf(stdout, __VA_ARGS__); fprintf(stdout, "\n"); } while(0)
#define POSTFX_LOGE(...) do { fprintf(stderr, __VA_ARGS__); fprintf(stderr, "\n"); } while(0)
#endif

// ---------------------------------------------------------------------------------------------
// How it works
//
// The 3D scene is rendered into an offscreen target of the same size as the screen (colour +
// a depth texture). At the end of the scene one full screen pass copies it to the real screen
// and adds the effects. The effects themselves are computed at a quarter of the resolution
// (1/16 of the pixels) in three small passes, which keeps the cost low:
//
//   1. downsample:  rgb = bright parts of the picture (bloom source)
//                   a   = "how much sun light does this pixel let through" (sky that is close
//                         to the sun on screen; everything solid - leaves, walls - is 0)
//   2. blur A:      rgb = horizontal blur,  a = radial blur towards the sun (short)
//   3. blur B:      rgb = vertical blur,    a = radial blur towards the sun (long)
//
// Blurring the sky mask towards the sun is what makes the beams: light "leaks" between the
// leaves and around objects and is smeared away from the sun.
//
// Render scale: the scene target can be smaller than the screen (MOBILE_POSTFX_RENDER_SCALE). The
// final pass then stretches it to the screen with bilinear filtering and sharpens it with a
// contrast adaptive filter (the idea of AMD FidelityFX CAS / FSR 1 RCAS: sharpen less where the
// picture already has strong contrast, so there are no halos). The UI is drawn after the final
// pass, straight to the screen, and keeps the full resolution.
//
// Everything here uses raw OpenGL and restores every state it touches, so the D3D wrapper and
// the engine's state cache never notice it.
// ---------------------------------------------------------------------------------------------

namespace
{
	const char* c_szPostFXConfigFile = "UserData/mobile_gfx.cfg";

	const char* c_aszOptionNames[MOBILE_POSTFX_OPTION_COUNT] =
	{
		"sun_shafts",
		"bloom",
		"cinematic",
		"sun_shafts_strength",
		"bloom_strength",
		"cinematic_strength",
		"sun_haze_strength",
		"weather_cycle",
		"render_scale",
		"sharpen",
		"adaptive_resolution",
		"power_saver",
	};

	float s_afOptions[MOBILE_POSTFX_OPTION_COUNT] = { 1.0f, 1.0f, 1.0f, 1.0f, 1.0f, 1.0f, 1.0f, 1.0f, 0.85f, 0.6f, 1.0f, 1.0f };

	const float c_fMinRenderScale = 0.5f;
	const int c_iMinSceneLines = 720;		// the scaled scene never gets fewer lines than this (or than the screen has)
	const int c_iMinSceneLinesAdaptive = 540;	// ... while the adaptive resolution is holding 50 fps on a slow phone
	float s_fSunVisibility = 1.0f;
	bool s_bOptionsLoaded = false;

	// Look tuning (the *_strength options multiply these)
	const float c_fBloomThreshold = 0.78f;
	const float c_fBloomKnee = 0.14f;
	const float c_fBloomIntensity = 1.05f;
	const float c_fBloomSpread = 1.5f;			// blur step in low-res texels
	const float c_fShaftIntensity = 0.85f;
	const float c_fShaftGlowRadius = 3.0f;		// in screen heights: nothing further than this from the sun shines
	const float c_fShaftMaxRayLength = 1.0f;	// in screen heights
	const float c_fHazeDensity = 0.45f;			// how much light the haze gives compared with open sky
	const float c_fHazeStart = 600.0f;			// the haze begins this close to the camera (6 m) ...
	const float c_fHazeFull = 14000.0f;			// ... and is complete here (140 m); thin, it never hides anything
	const float c_fGradeSaturation = 0.16f;
	const float c_fGradeContrast = 0.22f;
	const float c_fGradeTone = 1.0f;
	const float c_fGradeVignette = 0.28f;

	const char* c_szVertexShader =
		"#version 300 es\n"
		"out highp vec2 vUV;\n"
		"void main() {\n"
		"  highp vec2 p = vec2(float((gl_VertexID << 1) & 2), float(gl_VertexID & 2));\n"
		"  vUV = p;\n"
		"  gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);\n"
		"}\n";

	// full resolution scene -> quarter resolution (rgb = bloom source, a = sun light mask)
	const char* c_szDownsampleShader =
		"precision highp float;\n"
		"in highp vec2 vUV;\n"
		"uniform highp sampler2D uScene;\n"
		"uniform highp sampler2D uDepth;\n"
		"uniform vec2 uTexel;\n"
		"uniform vec2 uBloomP;\n"
		"uniform vec4 uSun;\n"
		"uniform vec4 uDepthP;\n"
		"uniform float uHaze;\n"
		"out vec4 oColor;\n"
		"void main() {\n"
		"  vec2 a = vUV - uTexel;\n"
		"  vec2 b = vUV + uTexel;\n"
		"  vec3 c = texture(uScene, a).rgb + texture(uScene, vec2(b.x, a.y)).rgb\n"
		"         + texture(uScene, vec2(a.x, b.y)).rgb + texture(uScene, b).rgb;\n"
		"  c *= 0.25;\n"
		"  vec3 bloom = vec3(0.0);\n"
		"  float shaft = 0.0;\n"
		"#ifdef FX_BLOOM\n"
		"  float br = max(c.r, max(c.g, c.b));\n"
		"  float soft = clamp(br - uBloomP.x + uBloomP.y, 0.0, 2.0 * uBloomP.y);\n"
		"  soft = soft * soft / (4.0 * uBloomP.y + 0.0001);\n"
		"  bloom = c * (max(soft, br - uBloomP.x) / max(br, 0.0001));\n"
		"#endif\n"
		"#ifdef FX_SHAFTS\n"
		// the sky is drawn without depth writes, so it keeps the cleared depth (1.0)
		"  vec2 da = vUV - uTexel * 1.5;\n"
		"  vec2 db = vUV + uTexel * 1.5;\n"
		"  float d0 = texture(uDepth, da).r;\n"
		"  float d1 = texture(uDepth, vec2(db.x, da.y)).r;\n"
		"  float d2 = texture(uDepth, vec2(da.x, db.y)).r;\n"
		"  float d3 = texture(uDepth, db).r;\n"
		"  float sky = (step(0.99998, d0) + step(0.99998, d1) + step(0.99998, d2) + step(0.99998, d3)) * 0.25;\n"
		// thin sun-lit haze: starts close to the camera, grows with the distance (uDepthP turns depth into distance)
		"  float dist = uDepthP.y / ((d0 + d1 + d2 + d3) * 0.5 - 1.0 + uDepthP.x);\n"
		"  float haze = clamp((dist - uDepthP.z) * uDepthP.w, 0.0, 1.0);\n"
		"  haze = haze * (2.0 - haze) * uHaze;\n"
		// strongest at the sun, fading over a wide angle around it
		"  vec2 dv = (vUV - uSun.xy) * vec2(uSun.z, 1.0);\n"
		"  float g = clamp(1.0 - length(dv) * uSun.w, 0.0, 1.0);\n"
		"  g *= g;\n"
		"  float glow = 0.30 * g + 0.70 * g * g;\n"
		"  float luma = dot(c, vec3(0.299, 0.587, 0.114));\n"
		"  shaft = glow * mix(haze, smoothstep(0.22, 0.70, luma), sky);\n"
		"#endif\n"
		"  oColor = vec4(bloom, shaft);\n"
		"}\n";

	// quarter resolution: rgb = one direction of a separable gaussian, a = radial blur towards the sun
	const char* c_szBlurShader =
		"precision highp float;\n"
		"in highp vec2 vUV;\n"
		"uniform highp sampler2D uSrc;\n"
		"uniform vec2 uDir;\n"
		"uniform vec4 uSun;\n"
		"uniform vec3 uRay;\n"
		"out vec4 oColor;\n"
		"void main() {\n"
		"  vec3 bloom = vec3(0.0);\n"
		"  float shaft = 0.0;\n"
		"#ifdef FX_BLOOM\n"
		"  bloom = texture(uSrc, vUV).rgb * 0.227027;\n"
		"  bloom += (texture(uSrc, vUV + uDir * 1.384615).rgb + texture(uSrc, vUV - uDir * 1.384615).rgb) * 0.316216;\n"
		"  bloom += (texture(uSrc, vUV + uDir * 3.230769).rgb + texture(uSrc, vUV - uDir * 3.230769).rgb) * 0.070270;\n"
		"#endif\n"
		"#ifdef FX_SHAFTS\n"
		"  vec2 toSun = uSun.xy - vUV;\n"
		"  float len = length(toSun * vec2(uSun.z, 1.0));\n"
		"  toSun *= min(1.0, uSun.w / max(len, 0.0001));\n"
		"  vec2 stepv = toSun * uRay.x;\n"
		"  float n = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));\n"
		"  vec2 p = vUV + stepv * (n * uRay.y);\n"
		"  float acc = 0.0;\n"
		"  float w = 1.0;\n"
		"  float wsum = 0.0;\n"
		"  for (int i = 0; i < 8; ++i) {\n"
		// what is outside of the screen is unknown: let the border value fade out over a third of a screen
		"    vec2 inside = clamp(1.0 - (abs(p - 0.5) - 0.5) * 3.0, 0.0, 1.0);\n"
		"    acc += texture(uSrc, p).a * (w * inside.x * inside.y);\n"
		"    wsum += w;\n"
		"    w *= uRay.z;\n"
		"    p += stepv;\n"
		"  }\n"
		"  shaft = acc / wsum;\n"
		"#endif\n"
		"  oColor = vec4(bloom, shaft);\n"
		"}\n";

	// scene + effects -> screen
	const char* c_szCompositeShader =
		"precision highp float;\n"
		"in highp vec2 vUV;\n"
		"uniform highp sampler2D uScene;\n"
		"uniform highp sampler2D uLow;\n"
		"uniform vec4 uFx;\n"
		"uniform vec3 uSunColor;\n"
		"uniform vec3 uGrade;\n"
		"uniform vec3 uSharp;\n"
		"out vec4 oColor;\n"
		"void main() {\n"
		"  vec3 c = texture(uScene, vUV).rgb;\n"
		"#ifdef FX_UPSCALE\n"
		// bilinear upscale + contrast adaptive sharpening. The four neighbours are one SCREEN pixel away,
		// sampled bilinearly from the smaller scene: exactly the neighbours of the bilinear upscaled picture.
		"  vec3 nb = texture(uScene, vUV - vec2(0.0, uSharp.y)).rgb;\n"
		"  vec3 nd = texture(uScene, vUV - vec2(uSharp.x, 0.0)).rgb;\n"
		"  vec3 nf = texture(uScene, vUV + vec2(uSharp.x, 0.0)).rgb;\n"
		"  vec3 nh = texture(uScene, vUV + vec2(0.0, uSharp.y)).rgb;\n"
		"  vec3 mn = min(c, min(min(nb, nd), min(nf, nh)));\n"
		"  vec3 mx = max(c, max(max(nb, nd), max(nf, nh)));\n"
		"  vec3 amp = sqrt(clamp(min(mn, 1.0 - mx) / max(mx, vec3(0.0001)), 0.0, 1.0));\n"
		"  vec3 w = amp * uSharp.z;\n"
		"  c = clamp(((nb + nd + nf + nh) * w + c) / (1.0 + 4.0 * w), 0.0, 1.0);\n"
		"#endif\n"
		"#ifdef FX_LOW\n"
		"  vec4 low = texture(uLow, vUV);\n"
		"  c += low.rgb * uFx.x * (1.0 - c * 0.6);\n"
		"  c += uSunColor * (low.a * uFx.y) * (1.0 - c * 0.80);\n"
		"#endif\n"
		"#ifdef FX_GRADE\n"
		"  c = clamp(c, 0.0, 1.0);\n"
		"  float l = dot(c, vec3(0.2126, 0.7152, 0.0722));\n"
		"  c = clamp(mix(vec3(l), c, uGrade.x), 0.0, 1.0);\n"
		"  c = mix(c, c * c * (3.0 - 2.0 * c), uGrade.y);\n"
		"  c += vec3(0.020, 0.006, -0.022) * ((l - 0.45) * uGrade.z);\n"
		"  vec2 q = vUV - 0.5;\n"
		"  c *= 1.0 - dot(q, q) * uFx.z;\n"
		"#endif\n"
		// a tiny amount of noise hides colour banding in smooth gradients (sky, beams)
		"  float n = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));\n"
		"  c += (n - 0.5) * (1.0 / 255.0);\n"
		"  oColor = vec4(c, 1.0);\n"
		"}\n";

	struct SProgram
	{
		GLuint uiProgram;
		bool bTried;
		GLint iTexel, iBloomP, iSun, iDir, iRay, iFx, iSunColor, iGrade, iDepthP, iHaze, iSharp;

		SProgram() : uiProgram(0), bTried(false), iTexel(-1), iBloomP(-1), iSun(-1), iDir(-1), iRay(-1), iFx(-1), iSunColor(-1), iGrade(-1), iDepthP(-1), iHaze(-1), iSharp(-1) {}
	};

	struct SState
	{
		uint32_t dwContextGen;

		// scene target (screen size, or smaller with the render scale)
		GLuint uiSceneFbo, uiSceneColor, uiSceneDepth;
		int iWidth, iHeight;
		int iScreenWidth, iScreenHeight;	// the real screen this frame

		// quarter resolution work targets
		GLuint auiLowFbo[2], auiLowTex[2];
		int iLowWidth, iLowHeight;

		bool bTargetsFailed;
		int iFailedWidth, iFailedHeight;

		SProgram akDownsample[4];	// index: bit0 = bloom, bit1 = shafts
		SProgram akBlur[4];			// index: bit0 = bloom, bit1 = shafts
		SProgram akComposite[8];	// index: bit0 = effects texture, bit1 = colour grading, bit2 = upscale + sharpen

		bool bActive;
		GLuint uiRealFbo;

		bool bSunValid;
		float afSunUV[2];
		float afSunColor[3];
		float fSunStrength;
		float fDepthA, fDepthB;		// projection terms that turn a depth value into a distance
		float fHaze;				// haze density for this frame (0 = none)

		SState()
			: dwContextGen(0)
			, uiSceneFbo(0), uiSceneColor(0), uiSceneDepth(0)
			, iWidth(0), iHeight(0)
			, iScreenWidth(0), iScreenHeight(0)
			, iLowWidth(0), iLowHeight(0)
			, bTargetsFailed(false), iFailedWidth(0), iFailedHeight(0)
			, bActive(false), uiRealFbo(0)
			, bSunValid(false), fSunStrength(1.0f)
			, fDepthA(-1.002f), fDepthB(-100.0f), fHaze(0.0f)
		{
			auiLowFbo[0] = auiLowFbo[1] = 0;
			auiLowTex[0] = auiLowTex[1] = 0;
			afSunUV[0] = afSunUV[1] = 0.5f;
			afSunColor[0] = afSunColor[1] = afSunColor[2] = 1.0f;
		}
	};

	SState s_kState;

	// ---- options -------------------------------------------------------------------------

	float ClampOption(int iOption, float fValue)
	{
		if (!(fValue == fValue)) // NaN
			return 1.0f;

		if (iOption <= MOBILE_POSTFX_CINEMATIC || iOption == MOBILE_POSTFX_WEATHER_CYCLE ||
			iOption == MOBILE_POSTFX_ADAPTIVE_RES || iOption == MOBILE_POSTFX_POWER_SAVER)
			return (fValue >= 0.5f) ? 1.0f : 0.0f;

		if (iOption == MOBILE_POSTFX_RENDER_SCALE)
		{
			if (fValue < c_fMinRenderScale) return c_fMinRenderScale;
			if (fValue > 0.98f) return 1.0f;	// so close to 1 that only the cost would remain
			return fValue;
		}

		if (iOption == MOBILE_POSTFX_SHARPEN)
		{
			if (fValue < 0.0f) return 0.0f;
			if (fValue > 1.0f) return 1.0f;
			return fValue;
		}

		if (fValue < 0.0f) return 0.0f;
		if (fValue > 3.0f) return 3.0f;
		return fValue;
	}

	void LoadOptions()
	{
		if (s_bOptionsLoaded)
			return;
		s_bOptionsLoaded = true;

		FILE* fp = fopen(c_szPostFXConfigFile, "r");
		if (!fp)
			return;

		char szLine[128];
		while (fgets(szLine, sizeof(szLine), fp))
		{
			char szName[64];
			float fValue = 0.0f;
			if (sscanf(szLine, "%63s %f", szName, &fValue) != 2)
				continue;

			for (int i = 0; i < MOBILE_POSTFX_OPTION_COUNT; ++i)
			{
				if (strcmp(szName, c_aszOptionNames[i]) == 0)
				{
					s_afOptions[i] = ClampOption(i, fValue);
					break;
				}
			}
		}
		fclose(fp);
	}

	void SaveOptions()
	{
		mkdir("UserData", 0755);

		FILE* fp = fopen(c_szPostFXConfigFile, "w");
		if (!fp)
			return;

		for (int i = 0; i < MOBILE_POSTFX_OPTION_COUNT; ++i)
			fprintf(fp, "%s %.3f\n", c_aszOptionNames[i], s_afOptions[i]);
		fclose(fp);
	}

	// ---- GL helpers ----------------------------------------------------------------------

	GLuint CompileShader(GLenum eType, const char* c_szDefines, const char* c_szBody)
	{
		GLuint uiShader = glCreateShader(eType);
		if (!uiShader)
			return 0;

		const char* apszSources[3] = { "#version 300 es\n", c_szDefines, c_szBody };
		if (eType == GL_VERTEX_SHADER)
		{
			// the vertex shader source already carries its #version line
			apszSources[0] = "";
			apszSources[1] = "";
		}
		glShaderSource(uiShader, 3, apszSources, NULL);
		glCompileShader(uiShader);

		GLint iOk = 0;
		glGetShaderiv(uiShader, GL_COMPILE_STATUS, &iOk);
		if (!iOk)
		{
			char szLog[512];
			szLog[0] = 0;
			glGetShaderInfoLog(uiShader, sizeof(szLog), NULL, szLog);
			POSTFX_LOGE("MobilePostFX: shader compile failed: %s", szLog);
			glDeleteShader(uiShader);
			return 0;
		}
		return uiShader;
	}

	// Leaves the new program bound (the caller restores the previous one).
	bool BuildProgram(SProgram& rkProgram, const char* c_szDefines, const char* c_szFragmentBody)
	{
		if (rkProgram.bTried)
			return rkProgram.uiProgram != 0;
		rkProgram.bTried = true;

		GLuint uiVS = CompileShader(GL_VERTEX_SHADER, "", c_szVertexShader);
		GLuint uiFS = CompileShader(GL_FRAGMENT_SHADER, c_szDefines, c_szFragmentBody);
		if (!uiVS || !uiFS)
		{
			if (uiVS) glDeleteShader(uiVS);
			if (uiFS) glDeleteShader(uiFS);
			return false;
		}

		GLuint uiProgram = glCreateProgram();
		glAttachShader(uiProgram, uiVS);
		glAttachShader(uiProgram, uiFS);
		glLinkProgram(uiProgram);
		glDeleteShader(uiVS);
		glDeleteShader(uiFS);

		GLint iOk = 0;
		glGetProgramiv(uiProgram, GL_LINK_STATUS, &iOk);
		if (!iOk)
		{
			char szLog[512];
			szLog[0] = 0;
			glGetProgramInfoLog(uiProgram, sizeof(szLog), NULL, szLog);
			POSTFX_LOGE("MobilePostFX: program link failed: %s", szLog);
			glDeleteProgram(uiProgram);
			return false;
		}

		rkProgram.uiProgram = uiProgram;
		rkProgram.iTexel = glGetUniformLocation(uiProgram, "uTexel");
		rkProgram.iBloomP = glGetUniformLocation(uiProgram, "uBloomP");
		rkProgram.iSun = glGetUniformLocation(uiProgram, "uSun");
		rkProgram.iDir = glGetUniformLocation(uiProgram, "uDir");
		rkProgram.iRay = glGetUniformLocation(uiProgram, "uRay");
		rkProgram.iFx = glGetUniformLocation(uiProgram, "uFx");
		rkProgram.iSunColor = glGetUniformLocation(uiProgram, "uSunColor");
		rkProgram.iGrade = glGetUniformLocation(uiProgram, "uGrade");
		rkProgram.iDepthP = glGetUniformLocation(uiProgram, "uDepthP");
		rkProgram.iHaze = glGetUniformLocation(uiProgram, "uHaze");
		rkProgram.iSharp = glGetUniformLocation(uiProgram, "uSharp");

		// fixed texture units: 0 = scene / source, 1 = depth / effects
		glUseProgram(uiProgram);
		GLint iLoc;
		if ((iLoc = glGetUniformLocation(uiProgram, "uScene")) >= 0) glUniform1i(iLoc, 0);
		if ((iLoc = glGetUniformLocation(uiProgram, "uSrc")) >= 0) glUniform1i(iLoc, 0);
		if ((iLoc = glGetUniformLocation(uiProgram, "uDepth")) >= 0) glUniform1i(iLoc, 1);
		if ((iLoc = glGetUniformLocation(uiProgram, "uLow")) >= 0) glUniform1i(iLoc, 1);
		return true;
	}

	const char* GetEffectDefines(int iMask)
	{
		switch (iMask & 3)
		{
		case 1: return "#define FX_BLOOM\n";
		case 2: return "#define FX_SHAFTS\n";
		case 3: return "#define FX_BLOOM\n#define FX_SHAFTS\n";
		}
		return "";
	}

	const char* GetCompositeDefines(int iMask)
	{
		switch (iMask & 7)
		{
		case 1: return "#define FX_LOW\n";
		case 2: return "#define FX_GRADE\n";
		case 3: return "#define FX_LOW\n#define FX_GRADE\n";
		case 4: return "#define FX_UPSCALE\n";
		case 5: return "#define FX_UPSCALE\n#define FX_LOW\n";
		case 6: return "#define FX_UPSCALE\n#define FX_GRADE\n";
		case 7: return "#define FX_UPSCALE\n#define FX_LOW\n#define FX_GRADE\n";
		}
		return "";
	}

	void DeleteTargets()
	{
		if (s_kState.uiSceneFbo) glDeleteFramebuffers(1, &s_kState.uiSceneFbo);
		if (s_kState.uiSceneColor) glDeleteTextures(1, &s_kState.uiSceneColor);
		if (s_kState.uiSceneDepth) glDeleteTextures(1, &s_kState.uiSceneDepth);
		for (int i = 0; i < 2; ++i)
		{
			if (s_kState.auiLowFbo[i]) glDeleteFramebuffers(1, &s_kState.auiLowFbo[i]);
			if (s_kState.auiLowTex[i]) glDeleteTextures(1, &s_kState.auiLowTex[i]);
			s_kState.auiLowFbo[i] = 0;
			s_kState.auiLowTex[i] = 0;
		}
		s_kState.uiSceneFbo = 0;
		s_kState.uiSceneColor = 0;
		s_kState.uiSceneDepth = 0;
		s_kState.iWidth = 0;
		s_kState.iHeight = 0;
		s_kState.iLowWidth = 0;
		s_kState.iLowHeight = 0;
	}

	// The GL context was recreated: every object name we hold is gone already, just forget them.
	void ForgetContextObjects()
	{
		s_kState.uiSceneFbo = 0;
		s_kState.uiSceneColor = 0;
		s_kState.uiSceneDepth = 0;
		for (int i = 0; i < 2; ++i)
		{
			s_kState.auiLowFbo[i] = 0;
			s_kState.auiLowTex[i] = 0;
		}
		for (int i = 0; i < 4; ++i)
		{
			s_kState.akDownsample[i] = SProgram();
			s_kState.akBlur[i] = SProgram();
		}
		for (int i = 0; i < 8; ++i)
			s_kState.akComposite[i] = SProgram();
		s_kState.iWidth = 0;
		s_kState.iHeight = 0;
		s_kState.iLowWidth = 0;
		s_kState.iLowHeight = 0;
		s_kState.bTargetsFailed = false;
		s_kState.bActive = false;
	}

	GLuint CreateTargetTexture(GLenum eInternalFormat, int iWidth, int iHeight, GLint iFilter)
	{
		GLuint uiTexture = 0;
		glGenTextures(1, &uiTexture);
		if (!uiTexture)
			return 0;

		glBindTexture(GL_TEXTURE_2D, uiTexture);
		glTexStorage2D(GL_TEXTURE_2D, 1, eInternalFormat, iWidth, iHeight);
		glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, iFilter);
		glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, iFilter);
		glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE);
		glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
		return uiTexture;
	}

	// Creates (or resizes) the render targets. Restores the texture and framebuffer bindings it touches.
	bool EnsureTargets(int iWidth, int iHeight)
	{
		if (s_kState.uiSceneFbo && s_kState.iWidth == iWidth && s_kState.iHeight == iHeight)
			return true;

		if (s_kState.bTargetsFailed && s_kState.iFailedWidth == iWidth && s_kState.iFailedHeight == iHeight)
			return false;

		GLint iPrevFbo = 0, iPrevTexture = 0;
		glGetIntegerv(GL_FRAMEBUFFER_BINDING, &iPrevFbo);
		glGetIntegerv(GL_TEXTURE_BINDING_2D, &iPrevTexture);

		while (glGetError() != GL_NO_ERROR) {}

		DeleteTargets();

		bool bOk = true;

		s_kState.uiSceneColor = CreateTargetTexture(GL_RGBA8, iWidth, iHeight, GL_LINEAR);
		s_kState.uiSceneDepth = CreateTargetTexture(GL_DEPTH_COMPONENT24, iWidth, iHeight, GL_NEAREST);
		glGenFramebuffers(1, &s_kState.uiSceneFbo);
		if (!s_kState.uiSceneColor || !s_kState.uiSceneDepth || !s_kState.uiSceneFbo)
			bOk = false;

		if (bOk)
		{
			glBindFramebuffer(GL_FRAMEBUFFER, s_kState.uiSceneFbo);
			glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, s_kState.uiSceneColor, 0);
			glFramebufferTexture2D(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, s_kState.uiSceneDepth, 0);
			if (glCheckFramebufferStatus(GL_FRAMEBUFFER) != GL_FRAMEBUFFER_COMPLETE)
				bOk = false;
		}

		const int iLowWidth = (iWidth / 4 > 0) ? iWidth / 4 : 1;
		const int iLowHeight = (iHeight / 4 > 0) ? iHeight / 4 : 1;
		for (int i = 0; i < 2 && bOk; ++i)
		{
			s_kState.auiLowTex[i] = CreateTargetTexture(GL_RGBA8, iLowWidth, iLowHeight, GL_LINEAR);
			glGenFramebuffers(1, &s_kState.auiLowFbo[i]);
			if (!s_kState.auiLowTex[i] || !s_kState.auiLowFbo[i])
			{
				bOk = false;
				break;
			}
			glBindFramebuffer(GL_FRAMEBUFFER, s_kState.auiLowFbo[i]);
			glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, s_kState.auiLowTex[i], 0);
			if (glCheckFramebufferStatus(GL_FRAMEBUFFER) != GL_FRAMEBUFFER_COMPLETE)
				bOk = false;
		}

		if (glGetError() != GL_NO_ERROR)
			bOk = false;

		glBindFramebuffer(GL_FRAMEBUFFER, (GLuint)iPrevFbo);
		glBindTexture(GL_TEXTURE_2D, (GLuint)iPrevTexture);

		if (!bOk)
		{
			DeleteTargets();
			s_kState.bTargetsFailed = true;
			s_kState.iFailedWidth = iWidth;
			s_kState.iFailedHeight = iHeight;
			POSTFX_LOGE("MobilePostFX: could not create %dx%d render targets, effects disabled", iWidth, iHeight);
			return false;
		}

		s_kState.bTargetsFailed = false;
		s_kState.iWidth = iWidth;
		s_kState.iHeight = iHeight;
		s_kState.iLowWidth = iLowWidth;
		s_kState.iLowHeight = iLowHeight;
		POSTFX_LOGI("MobilePostFX: render targets ready (%dx%d, effects %dx%d)", iWidth, iHeight, iLowWidth, iLowHeight);
		return true;
	}

	bool IsAnyEffectEnabled()
	{
		return s_afOptions[MOBILE_POSTFX_SUN_SHAFTS] > 0.5f
			|| s_afOptions[MOBILE_POSTFX_BLOOM] > 0.5f
			|| s_afOptions[MOBILE_POSTFX_CINEMATIC] > 0.5f;
	}

	// Size of the scene target for this screen. Equal to the screen when the render scale is off.
	void GetSceneSize(int iScreenWidth, int iScreenHeight, int& riWidth, int& riHeight)
	{
		riWidth = iScreenWidth;
		riHeight = iScreenHeight;

		// the player's render scale, times the step of the adaptive resolution / power saver (GrpMobilePerf.h)
		const bool bGovernorStep = (MobilePerf_GetLevel() > 0);
		float fScale = s_afOptions[MOBILE_POSTFX_RENDER_SCALE];
		if (fScale > 1.0f)
			fScale = 1.0f;
		fScale *= MobilePerf_GetSceneScaleFactor();
		if (!(fScale < 0.98f))
			return;

		const int iShort = (iScreenWidth < iScreenHeight) ? iScreenWidth : iScreenHeight;
		int iShortScaled = (int)((float)iShort * fScale + 0.5f);
		const int iMinLines = bGovernorStep ? c_iMinSceneLinesAdaptive : c_iMinSceneLines;
		const int iFloor = (iShort < iMinLines) ? iShort : iMinLines;
		if (iShortScaled < iFloor)
			iShortScaled = iFloor;
		if (iShortScaled >= iShort - 8)
			return; // less than 1% saved: not worth the extra pass

		const float fRatio = (float)iShortScaled / (float)iShort;
		riWidth = ((int)((float)iScreenWidth * fRatio + 0.5f)) & ~1;
		riHeight = ((int)((float)iScreenHeight * fRatio + 0.5f)) & ~1;
		if (riWidth < 16 || riHeight < 16)
		{
			riWidth = iScreenWidth;
			riHeight = iScreenHeight;
		}
	}

	// From here on the wrapper treats a framebuffer of this size as the screen (0, 0 = the real screen).
	void SetEngineScreenSize(int iWidth, int iHeight)
	{
		g_MobileScreenTargetWidth = iWidth;
		g_MobileScreenTargetHeight = iHeight;
	}

	void CheckContext()
	{
		if (s_kState.dwContextGen != g_AndroidGLContextGen)
		{
			s_kState.dwContextGen = g_AndroidGLContextGen;
			ForgetContextObjects();
		}
	}

	inline void DrawFullScreen()
	{
		glDrawArrays(GL_TRIANGLES, 0, 3);
	}
}

// -------------------------------------------------------------------------------------------------

void MobilePostFX_SetOption(int iOption, float fValue)
{
	if (iOption < 0 || iOption >= MOBILE_POSTFX_OPTION_COUNT)
		return;

	LoadOptions();

	const float fNewValue = ClampOption(iOption, fValue);
	if (s_afOptions[iOption] == fNewValue)
		return;

	s_afOptions[iOption] = fNewValue;
	SaveOptions();
}

float MobilePostFX_GetOption(int iOption)
{
	if (iOption < 0 || iOption >= MOBILE_POSTFX_OPTION_COUNT)
		return 0.0f;

	LoadOptions();
	return s_afOptions[iOption];
}

void MobilePostFX_BeginScene()
{
	MobilePerf_MarkWorldFrame();	// the governor measures only frames that draw the game world
	s_kState.bActive = false;
	s_kState.bSunValid = false;

	LoadOptions();
	CheckContext();

	SetEngineScreenSize(0, 0);

	const int iScreenWidth = g_AndroidPhysWidth;
	const int iScreenHeight = g_AndroidPhysHeight;
	if (iScreenWidth < 16 || iScreenHeight < 16 || iScreenWidth > 8192 || iScreenHeight > 8192)
		return;

	int iWidth = iScreenWidth, iHeight = iScreenHeight;
	GetSceneSize(iScreenWidth, iScreenHeight, iWidth, iHeight);
	const bool bScaled = (iWidth != iScreenWidth || iHeight != iScreenHeight);

	if (!IsAnyEffectEnabled() && !bScaled)
	{
		// everything is switched off: give the memory back and render straight to the screen
		if (s_kState.uiSceneFbo)
		{
			GLint iPrevFbo = 0;
			glGetIntegerv(GL_FRAMEBUFFER_BINDING, &iPrevFbo);
			DeleteTargets();
			glBindFramebuffer(GL_FRAMEBUFFER, (GLuint)iPrevFbo);
		}
		return;
	}

	IDirect3DDevice8* pkDevice = GetCurrentGLDevice();
	if (!pkDevice || pkDevice->m_pCurrentRenderTargetTex)
		return; // only when the engine is drawing to the screen

	if (!EnsureTargets(iWidth, iHeight))
		return; // (a scaled target that cannot be made: the frame is drawn at full resolution, as before)

	GLint iScreenFbo = 0;
	glGetIntegerv(GL_FRAMEBUFFER_BINDING, &iScreenFbo);
	if ((GLuint)iScreenFbo == s_kState.uiSceneFbo)
		return; // should never happen; never treat our own target as the screen

	s_kState.uiRealFbo = (GLuint)iScreenFbo;
	s_kState.iScreenWidth = iScreenWidth;
	s_kState.iScreenHeight = iScreenHeight;

	// From here on "the screen" is our scene target. Offscreen passes that happen inside the scene
	// come back to it automatically (with a viewport of the scene target's size).
	glBindFramebuffer(GL_FRAMEBUFFER, s_kState.uiSceneFbo);
	MobileGL_SetScreenFramebuffer(s_kState.uiSceneFbo);
	SetEngineScreenSize(iWidth, iHeight);
	glViewport(0, 0, iWidth, iHeight);
	s_kState.bActive = true;
}

void MobilePostFX_SetSceneLight(const float* c_pfView, const float* c_pfProj, const float* c_pfLightDir, const float* c_pfLightColor, bool bNight, float fHazeAmount)
{
	s_kState.bSunValid = false;
	s_kState.fHaze = 0.0f;

	if (!s_kState.bActive || s_afOptions[MOBILE_POSTFX_SUN_SHAFTS] < 0.5f)
		return;
	if (!c_pfView || !c_pfProj || !c_pfLightDir)
		return;

	// direction from the camera towards the sun (the light travels the other way)
	float fx = -c_pfLightDir[0], fy = -c_pfLightDir[1], fz = -c_pfLightDir[2];
	const float fLength = sqrtf(fx * fx + fy * fy + fz * fz);
	if (!(fLength > 0.0001f) || !(fLength < 100.0f))
		return;
	fx /= fLength; fy /= fLength; fz /= fLength;

	if (fz < 0.03f)
		return; // sun at or below the horizon

	// D3D row vector convention: v' = v * M (w = 0, a direction)
	const float* v = c_pfView;
	const float* p = c_pfProj;
	const float vx = fx * v[0] + fy * v[4] + fz * v[8];
	const float vy = fx * v[1] + fy * v[5] + fz * v[9];
	const float vz = fx * v[2] + fy * v[6] + fz * v[10];

	const float cx = vx * p[0] + vy * p[4] + vz * p[8];
	const float cy = vx * p[1] + vy * p[5] + vz * p[9];
	const float cw = vx * p[3] + vy * p[7] + vz * p[11];
	if (!(cw > 0.02f))
		return; // the sun is behind the camera

	const float fU = (cx / cw) * 0.5f + 0.5f;
	const float fV = (cy / cw) * 0.5f + 0.5f;
	if (!(fU == fU) || !(fV == fV))
		return;

	// how far outside of the screen is the sun (in screen heights)? Too far -> no visible effect, skip the work
	const float fAspect = (s_kState.iHeight > 0) ? (float)s_kState.iWidth / (float)s_kState.iHeight : 1.0f;
	float fOutX = fabsf(fU - 0.5f) - 0.5f; if (fOutX < 0.0f) fOutX = 0.0f;
	float fOutY = fabsf(fV - 0.5f) - 0.5f; if (fOutY < 0.0f) fOutY = 0.0f;
	fOutX *= fAspect;
	const float fOutDistance = sqrtf(fOutX * fOutX + fOutY * fOutY);
	if (fOutDistance >= c_fShaftGlowRadius * 0.97f)
		return;

	s_kState.afSunUV[0] = fU;
	s_kState.afSunUV[1] = fV;

	// colour of the beams: the colour of the sun light, pulled towards a warm white
	float r = 1.0f, g = 1.0f, b = 1.0f;
	if (c_pfLightColor)
	{
		r = c_pfLightColor[0]; g = c_pfLightColor[1]; b = c_pfLightColor[2];
		float fMax = r; if (g > fMax) fMax = g; if (b > fMax) fMax = b;
		if (fMax > 0.05f && fMax < 100.0f) { r /= fMax; g /= fMax; b /= fMax; }
		else { r = g = b = 1.0f; }
		if (r < 0.0f) r = 0.0f;
		if (g < 0.0f) g = 0.0f;
		if (b < 0.0f) b = 0.0f;
	}
	if (bNight)
	{
		s_kState.afSunColor[0] = 0.4f * r + 0.6f * 0.70f;
		s_kState.afSunColor[1] = 0.4f * g + 0.6f * 0.80f;
		s_kState.afSunColor[2] = 0.4f * b + 0.6f * 1.00f;
		s_kState.fSunStrength = 0.6f;
	}
	else
	{
		s_kState.afSunColor[0] = 0.4f * r + 0.6f * 1.00f;
		s_kState.afSunColor[1] = 0.4f * g + 0.6f * 0.93f;
		s_kState.afSunColor[2] = 0.4f * b + 0.6f * 0.78f;
		s_kState.fSunStrength = 1.0f;
	}
	s_kState.fSunStrength *= s_fSunVisibility;

	// Sun-lit haze. Needs a normal perspective projection (to turn depth into distance); without one the
	// beams still work, only the haze is left out.
	const float fProjA = c_pfProj[10];	// zf / (zn - zf)
	const float fProjB = c_pfProj[14];	// zn * zf / (zn - zf)
	if (fHazeAmount > 0.001f && fProjA < -1.0f && fProjA > -2.0f && fProjB < -0.01f && fProjB > -100000.0f)
	{
		if (fHazeAmount > 1.0f)
			fHazeAmount = 1.0f;
		s_kState.fDepthA = fProjA;
		s_kState.fDepthB = fProjB;
		s_kState.fHaze = c_fHazeDensity * fHazeAmount * s_afOptions[MOBILE_POSTFX_SUN_HAZE_STRENGTH] * (bNight ? 0.5f : 1.0f)
			* (0.35f + 0.65f * s_fSunVisibility);
	}

	s_kState.bSunValid = true;
}

void MobilePostFX_SetSunVisibility(float fVisibility)
{
	if (!(fVisibility > 0.0f))
		fVisibility = 0.0f;
	if (fVisibility > 1.0f)
		fVisibility = 1.0f;
	s_fSunVisibility = fVisibility;
}

void MobilePostFX_EndScene()
{
	if (!s_kState.bActive)
		return;
	s_kState.bActive = false;

	const GLuint uiRealFbo = s_kState.uiRealFbo;

	IDirect3DDevice8* pkDevice = GetCurrentGLDevice();
	if (s_kState.dwContextGen != g_AndroidGLContextGen || !s_kState.uiSceneFbo
		|| !pkDevice || pkDevice->m_pCurrentRenderTargetTex)
	{
		// Something unexpected happened in the middle of the frame (context lost, an offscreen
		// target left bound). Give the screen back to the engine and skip the effects this frame.
		MobileGL_SetScreenFramebuffer(uiRealFbo);
		SetEngineScreenSize(0, 0);
		if (pkDevice && !pkDevice->m_pCurrentRenderTargetTex)
		{
			glBindFramebuffer(GL_FRAMEBUFFER, uiRealFbo);
			if (s_kState.iScreenWidth > 0 && s_kState.iScreenHeight > 0)
				glViewport(0, 0, s_kState.iScreenWidth, s_kState.iScreenHeight);
		}
		return;
	}

	const bool bUpscale = (s_kState.iWidth != s_kState.iScreenWidth || s_kState.iHeight != s_kState.iScreenHeight);

	const bool bBloom = s_afOptions[MOBILE_POSTFX_BLOOM] > 0.5f && s_afOptions[MOBILE_POSTFX_BLOOM_STRENGTH] > 0.001f;
	const bool bShafts = s_kState.bSunValid && s_afOptions[MOBILE_POSTFX_SUN_SHAFTS] > 0.5f && s_afOptions[MOBILE_POSTFX_SUN_SHAFTS_STRENGTH] > 0.001f;
	const bool bGrade = s_afOptions[MOBILE_POSTFX_CINEMATIC] > 0.5f && s_afOptions[MOBILE_POSTFX_CINEMATIC_STRENGTH] > 0.001f;

	// ---- save every GL state we are going to touch -------------------------------------------
	GLint iPrevProgram = 0, iPrevActiveTexture = GL_TEXTURE0;
	GLint aiPrevTexture[2] = { 0, 0 };
	GLint aiPrevViewport[4] = { 0, 0, 0, 0 };
	GLint aiPrevAttrib[5] = { 0, 0, 0, 0, 0 };
	GLboolean abPrevColorMask[4] = { GL_TRUE, GL_TRUE, GL_TRUE, GL_TRUE };

	glGetIntegerv(GL_CURRENT_PROGRAM, &iPrevProgram);
	glGetIntegerv(GL_ACTIVE_TEXTURE, &iPrevActiveTexture);
	glGetIntegerv(GL_VIEWPORT, aiPrevViewport);
	glGetBooleanv(GL_COLOR_WRITEMASK, abPrevColorMask);
	const GLboolean bPrevBlend = glIsEnabled(GL_BLEND);
	const GLboolean bPrevDepthTest = glIsEnabled(GL_DEPTH_TEST);
	const GLboolean bPrevScissor = glIsEnabled(GL_SCISSOR_TEST);
	const GLboolean bPrevStencil = glIsEnabled(GL_STENCIL_TEST);
	const GLboolean bPrevCull = glIsEnabled(GL_CULL_FACE);
	for (int i = 0; i < 2; ++i)
	{
		glActiveTexture(GL_TEXTURE0 + i);
		glGetIntegerv(GL_TEXTURE_BINDING_2D, &aiPrevTexture[i]);
	}
	for (int i = 0; i < 5; ++i)
	{
		glGetVertexAttribiv((GLuint)i, GL_VERTEX_ATTRIB_ARRAY_ENABLED, &aiPrevAttrib[i]);
		if (aiPrevAttrib[i])
			glDisableVertexAttribArray((GLuint)i);
	}

	glDisable(GL_BLEND);
	glDisable(GL_DEPTH_TEST);
	glDisable(GL_SCISSOR_TEST);
	glDisable(GL_STENCIL_TEST);
	glDisable(GL_CULL_FACE);
	glColorMask(GL_TRUE, GL_TRUE, GL_TRUE, GL_TRUE);

	// ---- pick / build the shaders (a failed shader simply drops its effect) -------------------
	int iEffectMask = (bBloom ? 1 : 0) | (bShafts ? 2 : 0);
	if (iEffectMask)
	{
		if (!BuildProgram(s_kState.akDownsample[iEffectMask], GetEffectDefines(iEffectMask), c_szDownsampleShader)
			|| !BuildProgram(s_kState.akBlur[iEffectMask], GetEffectDefines(iEffectMask), c_szBlurShader))
			iEffectMask = 0;
	}

	int iCompositeMask = (iEffectMask ? 1 : 0) | (bGrade ? 2 : 0) | (bUpscale ? 4 : 0);
	if (!BuildProgram(s_kState.akComposite[iCompositeMask], GetCompositeDefines(iCompositeMask), c_szCompositeShader))
	{
		// keep the upscale if at all possible (without it the picture would be a plain bilinear stretch)
		iCompositeMask = bUpscale ? 4 : 0;
		iEffectMask = 0;
		if (!BuildProgram(s_kState.akComposite[iCompositeMask], GetCompositeDefines(iCompositeMask), c_szCompositeShader))
		{
			iCompositeMask = 0;
			BuildProgram(s_kState.akComposite[0], GetCompositeDefines(0), c_szCompositeShader);
		}
	}

	// The scene target is still bound. Its depth is only needed for the light shafts: when they are
	// not drawn this frame tell the GPU it does not have to keep it (saves memory bandwidth).
	if (!(iEffectMask & 2))
	{
		static const GLenum s_aeDepthAttachment[1] = { GL_DEPTH_ATTACHMENT };
		glBindFramebuffer(GL_FRAMEBUFFER, s_kState.uiSceneFbo);
		glInvalidateFramebuffer(GL_FRAMEBUFFER, 1, s_aeDepthAttachment);
	}

	const float fAspect = (float)s_kState.iWidth / (float)s_kState.iHeight;

	// ---- quarter resolution effect passes ------------------------------------------------------
	if (iEffectMask)
	{
		glViewport(0, 0, s_kState.iLowWidth, s_kState.iLowHeight);

		// 1. downsample (+ bright pass, + sun light mask)
		{
			const SProgram& rkProgram = s_kState.akDownsample[iEffectMask];
			glBindFramebuffer(GL_FRAMEBUFFER, s_kState.auiLowFbo[0]);
			glUseProgram(rkProgram.uiProgram);
			glActiveTexture(GL_TEXTURE1);
			glBindTexture(GL_TEXTURE_2D, s_kState.uiSceneDepth);
			glActiveTexture(GL_TEXTURE0);
			glBindTexture(GL_TEXTURE_2D, s_kState.uiSceneColor);
			if (rkProgram.iTexel >= 0) glUniform2f(rkProgram.iTexel, 1.0f / (float)s_kState.iWidth, 1.0f / (float)s_kState.iHeight);
			if (rkProgram.iBloomP >= 0) glUniform2f(rkProgram.iBloomP, c_fBloomThreshold, c_fBloomKnee);
			if (rkProgram.iSun >= 0) glUniform4f(rkProgram.iSun, s_kState.afSunUV[0], s_kState.afSunUV[1], fAspect, 1.0f / c_fShaftGlowRadius);
			if (rkProgram.iDepthP >= 0) glUniform4f(rkProgram.iDepthP, s_kState.fDepthA, s_kState.fDepthB, c_fHazeStart, 1.0f / (c_fHazeFull - c_fHazeStart));
			if (rkProgram.iHaze >= 0) glUniform1f(rkProgram.iHaze, s_kState.fHaze);
			DrawFullScreen();
		}

		// 2. + 3. blur: low[0] -> low[1] -> low[0]
		const SProgram& rkBlur = s_kState.akBlur[iEffectMask];
		glUseProgram(rkBlur.uiProgram);
		glActiveTexture(GL_TEXTURE1);
		glBindTexture(GL_TEXTURE_2D, 0);
		glActiveTexture(GL_TEXTURE0);
		if (rkBlur.iSun >= 0) glUniform4f(rkBlur.iSun, s_kState.afSunUV[0], s_kState.afSunUV[1], fAspect, c_fShaftMaxRayLength);

		glBindFramebuffer(GL_FRAMEBUFFER, s_kState.auiLowFbo[1]);
		glBindTexture(GL_TEXTURE_2D, s_kState.auiLowTex[0]);
		// the low targets shrink with the render scale: keep the glow the same size on the screen
		const float fSpread = c_fBloomSpread * ((s_kState.iScreenHeight > 0) ? (float)s_kState.iHeight / (float)s_kState.iScreenHeight : 1.0f);
		if (rkBlur.iDir >= 0) glUniform2f(rkBlur.iDir, fSpread / (float)s_kState.iLowWidth, 0.0f);
		if (rkBlur.iRay >= 0) glUniform3f(rkBlur.iRay, 0.105f / 8.0f, 1.0f, 0.97f);
		DrawFullScreen();

		glBindFramebuffer(GL_FRAMEBUFFER, s_kState.auiLowFbo[0]);
		glBindTexture(GL_TEXTURE_2D, s_kState.auiLowTex[1]);
		if (rkBlur.iDir >= 0) glUniform2f(rkBlur.iDir, 0.0f, fSpread / (float)s_kState.iLowHeight);
		if (rkBlur.iRay >= 0) glUniform3f(rkBlur.iRay, 0.84f / 8.0f, 0.0f, 0.86f);
		DrawFullScreen();
	}

	// ---- final pass: scene (+ effects) -> the real screen --------------------------------------
	{
		const SProgram& rkProgram = s_kState.akComposite[iCompositeMask];

		glBindFramebuffer(GL_FRAMEBUFFER, uiRealFbo);
		glViewport(0, 0, s_kState.iScreenWidth, s_kState.iScreenHeight);

		if (rkProgram.uiProgram)
		{
			const float fBloomStrength = (iEffectMask & 1) ? s_afOptions[MOBILE_POSTFX_BLOOM_STRENGTH] : 0.0f;
			const float fShaftStrength = (iEffectMask & 2) ? s_afOptions[MOBILE_POSTFX_SUN_SHAFTS_STRENGTH] * s_kState.fSunStrength : 0.0f;
			const float fGradeStrength = s_afOptions[MOBILE_POSTFX_CINEMATIC_STRENGTH];

			glUseProgram(rkProgram.uiProgram);
			glActiveTexture(GL_TEXTURE1);
			glBindTexture(GL_TEXTURE_2D, iEffectMask ? s_kState.auiLowTex[0] : 0);
			glActiveTexture(GL_TEXTURE0);
			glBindTexture(GL_TEXTURE_2D, s_kState.uiSceneColor);
			if (rkProgram.iFx >= 0) glUniform4f(rkProgram.iFx, c_fBloomIntensity * fBloomStrength, c_fShaftIntensity * fShaftStrength, c_fGradeVignette * fGradeStrength, 0.0f);
			if (rkProgram.iSunColor >= 0) glUniform3f(rkProgram.iSunColor, s_kState.afSunColor[0], s_kState.afSunColor[1], s_kState.afSunColor[2]);
			if (rkProgram.iGrade >= 0) glUniform3f(rkProgram.iGrade, 1.0f + c_fGradeSaturation * fGradeStrength, c_fGradeContrast * fGradeStrength, c_fGradeTone * fGradeStrength);
			if (rkProgram.iSharp >= 0)
			{
				// weight of the neighbours: 0 (plain bilinear) .. -0.2 (strong, the CAS maximum; keeps the
				// divisor 1 + 4w at 0.2 or more). The default 0.6 (-0.12) gives the scaled picture the same edge
				// contrast as the full resolution picture (measured off-device).
				// the adaptive resolution sharpens its lower steps a little more
				float fSharpen = s_afOptions[MOBILE_POSTFX_SHARPEN] + MobilePerf_GetSharpenBoost();
				if (fSharpen > 1.0f)
					fSharpen = 1.0f;
				const float fPeak = -0.2f * fSharpen;
				glUniform3f(rkProgram.iSharp, 1.0f / (float)s_kState.iScreenWidth, 1.0f / (float)s_kState.iScreenHeight, (fSharpen > 0.001f) ? fPeak : 0.0f);
			}
			DrawFullScreen();
		}
		else
		{
			// no shader at all (should not happen): plain copy so the picture is never lost
			glBindFramebuffer(GL_READ_FRAMEBUFFER, s_kState.uiSceneFbo);
			glBindFramebuffer(GL_DRAW_FRAMEBUFFER, uiRealFbo);
			glBlitFramebuffer(0, 0, s_kState.iWidth, s_kState.iHeight, 0, 0, s_kState.iScreenWidth, s_kState.iScreenHeight, GL_COLOR_BUFFER_BIT, bUpscale ? GL_LINEAR : GL_NEAREST);
			glBindFramebuffer(GL_FRAMEBUFFER, uiRealFbo);
		}
	}

	// ---- give everything back exactly as it was ------------------------------------------------
	MobileGL_SetScreenFramebuffer(uiRealFbo);
	SetEngineScreenSize(0, 0);
	if (bUpscale)
	{
		// the viewport the engine had set was in scene target pixels: the UI needs it in screen pixels
		const float fSx = (float)s_kState.iScreenWidth / (float)s_kState.iWidth;
		const float fSy = (float)s_kState.iScreenHeight / (float)s_kState.iHeight;
		aiPrevViewport[0] = (GLint)((float)aiPrevViewport[0] * fSx + 0.5f);
		aiPrevViewport[1] = (GLint)((float)aiPrevViewport[1] * fSy + 0.5f);
		aiPrevViewport[2] = (GLint)((float)aiPrevViewport[2] * fSx + 0.5f);
		aiPrevViewport[3] = (GLint)((float)aiPrevViewport[3] * fSy + 0.5f);
	}

	for (int i = 1; i >= 0; --i)
	{
		glActiveTexture(GL_TEXTURE0 + i);
		glBindTexture(GL_TEXTURE_2D, (GLuint)aiPrevTexture[i]);
	}
	glActiveTexture((GLenum)iPrevActiveTexture);

	for (int i = 0; i < 5; ++i)
	{
		if (aiPrevAttrib[i])
			glEnableVertexAttribArray((GLuint)i);
	}

	glUseProgram((GLuint)iPrevProgram);
	glViewport(aiPrevViewport[0], aiPrevViewport[1], aiPrevViewport[2], aiPrevViewport[3]);
	glColorMask(abPrevColorMask[0], abPrevColorMask[1], abPrevColorMask[2], abPrevColorMask[3]);
	if (bPrevBlend) glEnable(GL_BLEND);
	if (bPrevDepthTest) glEnable(GL_DEPTH_TEST);
	if (bPrevScissor) glEnable(GL_SCISSOR_TEST);
	if (bPrevStencil) glEnable(GL_STENCIL_TEST);
	if (bPrevCull) glEnable(GL_CULL_FACE);
}

#endif // ENABLE_OPENGL && ANDROID
