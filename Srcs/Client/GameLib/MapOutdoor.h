#pragma once

#include "../eterLib/SkyBox.h"
#include "../eterLib/LensFlare.h"
#include "../eterLib/ScreenFilter.h"

#include "../PRTerrainLib/TerrainType.h"
#include "../PRTerrainLib/TextureSet.h"
#include "../UserInterface/Locale_inc.h"
#include "../SpeedTreeLib/SpeedTreeForestDirectX8.h"

#include "MapBase.h"
#include "Area.h"
#include "AreaTerrain.h"
#include "AreaLoaderThread.h"

#include "MonsterAreaInfo.h"
#include "../SpeedTreeLib/SpeedTreeForest.h"

#define LOAD_SIZE_WIDTH				1

#define AROUND_AREA_NUM				1+(LOAD_SIZE_WIDTH*2)*(LOAD_SIZE_WIDTH*2)*2
#define MAX_PREPARE_SIZE			9
#define MAX_MAPSIZE					256		// 0 ~ 255, cellsize 200 = 64km

#define TERRAINPATCH_LODMAX		3

typedef struct SOutdoorMapCoordinate
{
	short m_sTerrainCoordX;
	short m_sTerrainCoordY;
} TOutdoorMapCoordinate;

typedef std::map<const std::string, TOutdoorMapCoordinate> TOutdoorMapCoordinateMap;

class CTerrainPatchProxy;
class CTerrainQuadtreeNode;

// Define a simple quad for the grass blade
struct GrassVertex
{
	float x, y, z;
	float u, v;
	static const DWORD FVF = D3DFVF_XYZ | D3DFVF_TEX1;
};

class CMapOutdoor : public CMapBase
{
	public:
		enum
		{
			VIEW_NONE = 0,
			VIEW_PART,
			VIEW_ALL,
		};

		enum EPart
		{
			PART_TERRAIN,
			PART_OBJECT,
			PART_CLOUD,
			PART_WATER,
			PART_TREE,
			PART_SKY,
			PART_NUM,
		};

		enum ETerrainRenderSort
		{
			DISTANCE_SORT,
			TEXTURE_SORT,
		};

	public:
		CMapOutdoor();
		virtual ~CMapOutdoor();

		virtual void	OnBeginEnvironment();

	protected:
		bool			Initialize();
		void			InitializeFog();

		virtual bool	Destroy();
		virtual void	OnSetEnvironmentDataPtr();
		virtual void	OnResetEnvironmentDataPtr();

		virtual void	OnRender();

		virtual void	OnPreAssignTerrainPtr() {};

	public:
		void			SetInverseViewAndDynamicShaodwMatrices();
		virtual bool	Load(float x, float y, float z);
		virtual float	GetHeight(float x, float y);
		virtual float	GetCacheHeight(float x, float y);

		virtual bool	Update(float fX, float fY, float fZ);
		virtual void	UpdateAroundAmbience(float fX, float fY, float fZ);

	public:
		void			Clear();

		void			SetVisiblePart(int ePart, bool isVisible);
		void			SetSplatLimit(int iSplatNum);
		std::vector<int> &	GetRenderedSplatNum(int * piPatch, int * piSplat, float * pfSplatRatio);
		CArea::TCRCWithNumberVector & GetRenderedGraphicThingInstanceNum(DWORD * pdwGraphicThingInstanceNum, DWORD * pdwCRCNum);

		bool			LoadSetting(const char * c_szFileName);
#if defined(__BL_ENVIRONMENT_EFFECT_OPTION__)
		bool			LoadSetting(bool bSnowTexture);
#endif

		void			ApplyLight(DWORD dwVersion, const D3DLIGHT8& c_rkLight);
		void			SetEnvironmentScreenFilter();
		void			SetEnvironmentSkyBox();
		void			SetEnvironmentLensFlare();

#ifdef __ANDROID__
		// ---- Mobile day / weather cycle (driven by CPythonBackground::MobileWeather*) ----
		CSkyBox &		MobileGetSkyBox() { return m_SkyBox; }
		// makes the blended environment current WITHOUT reloading the sky textures
		void			MobileWeatherBind(const TEnvironmentData * c_pkEnvironmentData);
		void			MobileWeatherUnbind();
		void			MobileWeatherInitLensFlare(const TEnvironmentData & c_rkSource);
		void			MobileWeatherSetLensFlare(bool bEnable, bool bMainFlare, float fMaxBrightness, const D3DXCOLOR & c_rkColor);

		// lighting profile blend used by SkyUtil() while the cycle runs
		// profile: 0 = from the sky face name (like SkyUtil), 1 = night, 2 = rain, 3 = storm, 4 = plain day
		struct SMobileSkyProfile
		{
			bool bActive;
			std::string astrFace[2];
			int aiProfile[2];
			float fBlend;
		};
		static SMobileSkyProfile ms_kMobileSkyProfile;

	protected:
		void			__MobileApplySkyProfileBlend();
	public:

		// ---- Mobile snow cover: snow appears on the ground in patches that grow while it snows and
		// shrink again while it melts (like the rain puddles) ----
		// The map's snow texture set (textureset/snow/snow_<set>.txt, the one the game's snow option
		// switches to) is loaded beside the normal set, one picture every few frames. The terrain shader
		// (GrpOpenGL.cpp, snow programs) mixes each ground texture with its snow texture through a
		// world-space mask. No extra draw calls; one more texture read per ground pixel while snow lies.
		// fCover 0..1 (what is drawn), bWanted: snow is (or will soon be) needed, keep / load the set.
		void			MobileSetSnowCover(float fCover, bool bWanted);
		float			MobileGetSnowCover() const { return m_fMobileSnowDrawCover; }

	protected:
		class CMobileSnowTextureSet : public CTextureSet
		{
			public:
				CMobileSnowTextureSet() : m_uNext(0), m_fTexCoordBase(1.0f) {}
				bool	Begin(const char * c_szFileName, float fTerrainTexCoordBase);
				// loads the next entries; at most iMaxNewFiles picture files that were not loaded yet
				// (entries that reuse a picture are free). True when every texture is loaded.
				bool	Step(int iMaxNewFiles, LPDIRECT3DTEXTURE8 * ppNewTexture);
				void	Reset();
				bool	IsLoaded() const { return m_uNext >= m_kVec_kPending.size(); }
				LPDIRECT3DTEXTURE8 GetSnowD3DTexture(DWORD dwIndex);
				const TTerrainTexture * GetSnowTexture(DWORD dwIndex);

			private:
				struct SPending
				{
					DWORD dwIndex;
					std::string strFileName;
					float fUScale, fVScale, fUOffset, fVOffset;
					bool bSplat;
					unsigned short usBegin, usEnd;
				};
				std::vector<SPending> m_kVec_kPending;
				std::vector<std::string> m_kVec_strLoadedFile;
				size_t m_uNext;
				float m_fTexCoordBase;
		};

		enum EMobileSnowState
		{
			MOBILE_SNOW_NONE,		// nothing loaded
			MOBILE_SNOW_LOADING,
			MOBILE_SNOW_READY,
			MOBILE_SNOW_UNAVAILABLE,	// this map has no usable snow set (or the game's snow option is on)
		};

		void			__MobileSnowReset();
		bool			__MobileSnowGetSetFileName(std::string & rstrFileName);
		bool			__MobileSnowIsActive() const { return m_fMobileSnowDrawCover > 0.002f; }
		// draws one splat (its textures are already set) with the snow patches mixed in.
		// bShaderTerrain: the terrain pixel shader is active (else the fixed-function path)
		void			__MobileSnowDrawSplat(DWORD dwTexIndex, bool bShaderTerrain, D3DPRIMITIVETYPE ePrimitiveType, WORD wPrimitiveCount);
		// after the terrain: back to the normal shader programs, and one freshly loaded snow picture
		// is sent to the GPU (so its first use does not cost a long frame)
		void			__MobileSnowEndTerrain();

		CMobileSnowTextureSet	m_kMobileSnowSet;
		int				m_iMobileSnowState;
		std::string		m_strMobileSnowBaseSet;		// normal texture set the snow set was made for
		float			m_fMobileSnowDrawCover;		// cover used by this frame's terrain (0 when not ready)
		DWORD			m_dwMobileSnowIdleSince;	// not wanted since (ms), the set is freed after a while
		int				m_iMobileSnowLoadWait;		// frames until the next picture may be loaded
		LPDIRECT3DTEXTURE8	m_pMobileSnowWarmTexture;	// loaded this frame, not yet sent to the GPU
	public:
#endif

		void			CreateCharacterShadowTexture();
		void			RenderGrass();
		void			RenderGrassShadow();
		void			ReleaseCharacterShadowTexture();
		void			ReleaseCharacterShadowTextureOriginal();
		void			ReleaseReflectionTexture();
		void			MapTextureReflection();
		void			SetShadowTextureSize(WORD size);

		void			LoadDepthTerrainTexture(const char* textureName, IDirect3DTexture9** texture);
		void			SnapShadowSpaceMatrix(D3DXMATRIX& mat, float spaceSize);
		void			SkyUtil();

		bool			BeginRenderCharacterShadowToTexture();
		bool			BeginRenderCharacterShadowToTexture2();
		bool			BeginRenderCharacterShadowToTexture3();
		bool			BeginRenderCharacterShadowToTexture4();
		void			EndRenderCharacterShadowToTexture();
		void			EndRenderCharacterShadowToTexture2();
		void			EndRenderCharacterShadowToTexture3();
		void			EndRenderCharacterShadowToTexture4();
		void			CreateCharacterShadowTextureOriginal();
		bool			BeginRenderCharacterShadowToTextureOriginal();
		void			EndRenderCharacterShadowToTextureOriginal();
		bool			recreate = false;

		void			RenderWater();
		void			SetWaterReflectionRenderTarget();
		void			SetPuddleReflectionRenderTarget();
		bool			IsWaterVisible();
		void			RenderMarkedArea();
		void			RecurseRenderAttr(CTerrainQuadtreeNode *Node, bool bCullEnable=TRUE);
		void			DrawPatchAttr(long patchnum);
		void			ClearGuildArea();
		void			RegisterGuildArea(int isx, int isy, int iex, int iey);

		void			VisibleMarkedArea();
		void			DisableMarkedArea();

		void			UpdateSky();
		void			RenderCollision();
		void			RenderSky();
		void			RenderCloud();
		void			RenderBeforeLensFlare();
		void			RenderAfterLensFlare();
		void			RenderScreenFiltering();

		void			SetWireframe(bool bWireFrame);
		bool			IsWireframe();

		bool			GetPickingPointWithRay(const CRay & rRay, D3DXVECTOR3 * v3IntersectPt);
		bool			GetPickingPointWithRayOnlyTerrain(const CRay & rRay, D3DXVECTOR3 * v3IntersectPt);
		bool			GetPickingPoint(D3DXVECTOR3 * v3IntersectPt);
		void			GetTerrainCount(short * psTerrainCountX, short * psTerrainCountY)
		{
			*psTerrainCountX = m_sTerrainCountX;
			*psTerrainCountY = m_sTerrainCountY;
		}

		bool			SetTerrainCount(short sTerrainCountX, short sTerrainCountY);

		// Shadow
		void			SetDrawShadow(bool bDrawShadow);
		void			SetDrawCharacterShadow(bool bDrawChrShadow);

		DWORD			GetShadowMapColor(float fx, float fy);

	protected:
		bool			__PickTerrainHeight(float& fPos, const D3DXVECTOR3& v3Start, const D3DXVECTOR3& v3End, float fStep, float fRayRange, float fLimitRange, D3DXVECTOR3* pv3Pick);

		virtual void	__ClearGarvage();
		virtual void	__UpdateGarvage();

		virtual bool	LoadTerrain(WORD wTerrainCoordX, WORD wTerrainCoordY, WORD wCellCoordX, WORD wCellCoordY);
		virtual bool	LoadArea(WORD wAreaCoordX, WORD wAreaCoordY, WORD wCellCoordX, WORD wCellCoordY);
		virtual void	UpdateAreaList(long lCenterX, long lCenterY);
		bool			isTerrainLoaded(WORD wX, WORD wY);
		bool			isAreaLoaded(WORD wX, WORD wY);

		void			AssignTerrainPtr();

		void			SaveAlphaFogOperation();
		void			RestoreAlphaFogOperation();

		//////////////////////////////////////////////////////////////////////////
		// New
		//////////////////////////////////////////////////////////////////////////
		void			GetHeightMap(const BYTE & c_rucTerrainNum, WORD ** pwHeightMap);
		void			GetNormalMap(const BYTE & c_rucTerrainNum, char ** pucNormalMap);

		// Water
		void			GetWaterMap(const BYTE & c_rucTerrainNum, BYTE ** pucWaterMap);
		void			GetWaterHeight(BYTE byTerrainNum, BYTE byWaterNum, long * plWaterHeight);

	//////////////////////////////////////////////////////////////////////////
	// Terrain
	//////////////////////////////////////////////////////////////////////////
	protected:
		CTerrain *					m_pTerrain[AROUND_AREA_NUM];	// Terrain
		CTerrainPatchProxy *		m_pTerrainPatchProxyList;

		long						m_lViewRadius;
		float						m_fHeightScale;

		short						m_sTerrainCountX, m_sTerrainCountY;

		TOutdoorMapCoordinate		m_CurCoordinate;

		long						m_lCurCoordStartX, m_lCurCoordStartY;
		TOutdoorMapCoordinate		m_PrevCoordinate;
		TOutdoorMapCoordinateMap	m_EntryPointMap;

		WORD						m_wPatchCount;

		//////////////////////////////////////////////////////////////////////////
		// Index Buffer
#ifdef	WORLD_EDITOR
		WORD *						m_pwIndices;		/* temp Index buffer */

		CGraphicIndexBuffer			m_IndexBuffer;
		WORD						m_wNumIndices;
#else
		WORD *						m_pwaIndices[TERRAINPATCH_LODMAX];

		CGraphicIndexBuffer			m_IndexBuffer[TERRAINPATCH_LODMAX];
		WORD						m_wNumIndices[TERRAINPATCH_LODMAX];
#endif
		virtual void	DestroyTerrain();

		void			CreateTerrainPatchProxyList();
		void			DestroyTerrainPatchProxyList();

		void			UpdateTerrain(float fX, float fY);

		void			ConvertTerrainToTnL(long lx, long ly);

		void			AssignPatch(long lPatchNum, long lx0, long ly0, long lx1, long ly1);

		//////////////////////////////////////////////////////////////////////////
		// Index Buffer
		void			ADDLvl1TL(WORD * pIndices, WORD & rwCount, const WORD & c_rwCurCount, const BYTE & c_rucNumLineWarp);
		void			ADDLvl1T(WORD * pIndices, WORD & rwCount, const WORD & c_rwCurCount,  const BYTE & c_rucNumLineWarp);
		void			ADDLvl1TR(WORD * pIndices, WORD & rwCount, const WORD & c_rwCurCount, const BYTE & c_rucNumLineWarp);
		void			ADDLvl1L(WORD * pIndices, WORD & rwCount, const WORD & c_rwCurCount, const BYTE & c_rucNumLineWarp);
		void			ADDLvl1R(WORD * pIndices, WORD & rwCount, const WORD & c_rwCurCount, const BYTE & c_rucNumLineWarp);
		void			ADDLvl1BL(WORD * pIndices, WORD & rwCount, const WORD & c_rwCurCount, const BYTE & c_rucNumLineWarp);
		void			ADDLvl1B(WORD * pIndices, WORD & rwCount, const WORD & c_rwCurCount, const BYTE & c_rucNumLineWarp);
		void			ADDLvl1BR(WORD * pIndices, WORD & rwCount, const WORD & c_rwCurCount, const BYTE & c_rucNumLineWarp);
		void			ADDLvl1M(WORD * pIndices, WORD & rwCount, const WORD & c_rwCurCount, const BYTE & c_rucNumLineWarp);
		void			ADDLvl2TL(WORD * pIndices, WORD & rwCount, const WORD & c_rwCurCount, const BYTE & c_rucNumLineWarp);
		void			ADDLvl2T(WORD * pIndices, WORD & rwCount, const WORD & c_rwCurCount, const BYTE & c_rucNumLineWarp);
		void			ADDLvl2TR(WORD * pIndices, WORD & rwCount, const WORD & c_rwCurCount, const BYTE & c_rucNumLineWarp);
		void			ADDLvl2L(WORD * pIndices, WORD & rwCount, const WORD & c_rwCurCount, const BYTE & c_rucNumLineWarp);
		void			ADDLvl2R(WORD * pIndices, WORD & rwCount, const WORD & c_rwCurCount, const BYTE & c_rucNumLineWarp);
		void			ADDLvl2BL(WORD * pIndices, WORD & rwCount, const WORD & c_rwCurCount, const BYTE & c_rucNumLineWarp);
		void			ADDLvl2B(WORD * pIndices, WORD & rwCount, const WORD & c_rwCurCount, const BYTE & c_rucNumLineWarp);
		void			ADDLvl2BR(WORD * pIndices, WORD & rwCount, const WORD & c_rwCurCount, const BYTE & c_rucNumLineWarp);
		void			ADDLvl2M(WORD * pIndices, WORD & rwCount, const WORD & c_rwCurCount, const BYTE & c_rucNumLineWarp);

	public:
		BOOL			GetTerrainPointer(BYTE c_ucTerrainNum, CTerrain ** ppTerrain);
		float			GetTerrainHeight(float fx, float fy);
		bool			GetWaterHeight(int iX, int iY, long * plWaterHeight);
		bool			GetNormal(int ix, int iy, D3DXVECTOR3 * pv3Normal);

		void			RenderTerrain();
		void			RenderTerrainReflect();

		const long		GetViewRadius()			{ return m_lViewRadius;		}
		const float		GetHeightScale()		{ return m_fHeightScale;	}

		const TOutdoorMapCoordinate & GetEntryPoint(const std::string & c_rstrEntryPointName) const;
		void SetEntryPoint(const std::string & c_rstrEntryPointName, const TOutdoorMapCoordinate & c_rOutdoorMapCoordinate);
		const TOutdoorMapCoordinate & GetCurCoordinate() { return m_CurCoordinate; }
		const TOutdoorMapCoordinate & GetPrevCoordinate() { return m_PrevCoordinate; }

		IDirect3DVertexBuffer9*		m_pGrassVertexBuffer;
		IDirect3DIndexBuffer9*		m_pGrassIndexBuffer;
		IDirect3DVertexBuffer9*		m_pGrassInstanceBuffer;

	//////////////////////////////////////////////////////////////////////////
	// Area
	//////////////////////////////////////////////////////////////////////////
	protected:
		CArea *			m_pArea[AROUND_AREA_NUM];		// Data

		virtual void	DestroyArea();

		void			__UpdateArea(D3DXVECTOR3& v3Player);
#ifdef WORLD_EDITOR
		void			__NEW_WorldEditor_UpdateArea();
#endif
		void			__Game_UpdateArea(D3DXVECTOR3& v3Player);

		void			__BuildDynamicSphereInstanceVector();

		void			__CollectShadowReceiver(D3DXVECTOR3& v3Target, D3DXVECTOR3& v3Light);
		void			__CollectCollisionPCBlocker(D3DXVECTOR3& v3Eye, D3DXVECTOR3& v3Target, float fDistance);
		void			__CollectCollisionShadowReceiver(D3DXVECTOR3& v3Target, D3DXVECTOR3& v3Light);
		void			__UpdateAroundAreaList();
		bool			__IsInShadowReceiverList(CGraphicObjectInstance* pkObjInstTest);
		bool			__IsInPCBlockerList(CGraphicObjectInstance* pkObjInstTest);

		void			ConvertToMapCoords(float fx, float fy, int *iCellX, int *iCellY, BYTE * pucSubCellX, BYTE * pucSubCellY, WORD * pwTerrainNumX, WORD * pwTerrainNumY);

	public:
		BOOL			GetAreaPointer(const BYTE c_ucAreaNum, CArea ** ppArea);
		void			RenderArea(bool bRenderAmbience = true);
		void			RenderAreaOriginal(bool bRenderAmbience = true);
		void			RenderArea2();
		void			RenderBlendArea();
		void			RenderDungeon();
		void			RenderEffect();
		void			RenderPCBlocker();
		void			RenderTree();

	public:
		//////////////////////////////////////////////////////////////////////////
		// For Grass
		//////////////////////////////////////////////////////////////////////////
		float		GetHeight(float* pPos);
		bool		GetBrushColor(float fX, float fY, float* pLowColor, float* pHighColor);
		bool		isAttrOn(float fX, float fY, BYTE byAttr);
		bool		isPuddleOn(float fX, float fY, BYTE byAttr);
		bool		GetAttr(float fX, float fY, BYTE * pbyAttr);
		bool		isAttrOn(int iX, int iY, BYTE byAttr);
		bool		isPuddleOn();
		bool		GetAttr(int iX, int iY, BYTE * pbyAttr);

		void		SetMaterialDiffuse(float fr, float fg, float fb);
		void		SetMaterialAmbient(float fr, float fg, float fb);
		void		SetTerrainMaterial(const PR_MATERIAL * pMaterial);

		bool		GetTerrainNum(float fx, float fy, BYTE * pbyTerrainNum);
		bool		GetTerrainNumFromCoord(WORD wCoordX, WORD wCoordY, BYTE * pbyTerrainNum);

	protected:
		//////////////////////////////////////////////////////////////////////////
		// New
		//////////////////////////////////////////////////////////////////////////
		long					m_lCenterX, m_lCenterY;
		long					m_lOldReadX, m_lOldReadY;	/* Last center */

		//////////////////////////////////////////////////////////////////////////
		// Octree
		//////////////////////////////////////////////////////////////////////////
		CTerrainQuadtreeNode * 	m_pRootNode;

		void					BuildQuadTree();
		CTerrainQuadtreeNode *	AllocQuadTreeNode(long x0, long y0, long x1, long y1);
		void					SubDivideNode(CTerrainQuadtreeNode * Node);
		void					UpdateQuadTreeHeights(CTerrainQuadtreeNode *Node);

		void					FreeQuadTree();

		struct TPatchDrawStruct
		{
			float fDistance;
			BYTE byTerrainNum;
			long lPatchNum;
			CTerrainPatchProxy * pTerrainPatchProxy;

			bool operator<( const TPatchDrawStruct & rhs) const
			{
				return fDistance < rhs.fDistance;
			}
		};

	public:
		typedef std::vector<BYTE> TTerrainNumVector;
		struct FSortPatchDrawStructWithTerrainNum
		{
			static TTerrainNumVector m_TerrainNumVector;
			FSortPatchDrawStructWithTerrainNum()
			{
				m_TerrainNumVector.clear();
			}

			bool operator () (const TPatchDrawStruct & lhs, const TPatchDrawStruct & rhs)
			{
				DWORD lhsTerrainNumOrder = 0, rhsTerrainNumOrder = 0;
				bool blhsOrderFound = false;
				bool brhsOrderFound = false;

				TTerrainNumVector::iterator lhsIterator = std::find(m_TerrainNumVector.begin(), m_TerrainNumVector.end(), lhs.byTerrainNum);
				TTerrainNumVector::iterator rhsIterator = std::find(m_TerrainNumVector.begin(), m_TerrainNumVector.end(), rhs.byTerrainNum);

				if (lhsIterator != m_TerrainNumVector.end())
				{
					blhsOrderFound = true;
					lhsTerrainNumOrder = lhsIterator - m_TerrainNumVector.begin();
				}
				if (rhsIterator != m_TerrainNumVector.end())
				{
					brhsOrderFound = true;
					rhsTerrainNumOrder = rhsIterator - m_TerrainNumVector.begin();
				}
				if (!brhsOrderFound)
				{
					m_TerrainNumVector.push_back(rhs.byTerrainNum);
					rhsTerrainNumOrder = m_TerrainNumVector.size() -1;
				}
				if (!blhsOrderFound)
				{
					lhsIterator = std::find(m_TerrainNumVector.begin(), m_TerrainNumVector.end(), lhs.byTerrainNum);
					if (lhsIterator != m_TerrainNumVector.end())
					{
						blhsOrderFound = true;
						lhsTerrainNumOrder = lhsIterator - m_TerrainNumVector.begin();
					}
					if (!blhsOrderFound)
					{
						m_TerrainNumVector.push_back(lhs.byTerrainNum);
						lhsTerrainNumOrder = m_TerrainNumVector.size() -1;
					}
				}

				return lhsTerrainNumOrder < rhsTerrainNumOrder;
			}
		};

	protected:

		std::vector<std::pair<float, long> > m_PatchVector;
		std::vector<TPatchDrawStruct> m_PatchDrawStructVector;

		void					SetPatchDrawVector();

		void					NEW_DrawWireFrame(CTerrainPatchProxy * pTerrainPatchProxy, WORD wPrimitiveCount, D3DPRIMITIVETYPE ePrimitiveType);

		void					DrawWireFrame(long patchnum, WORD wPrimitiveCount, D3DPRIMITIVETYPE ePrimitiveType);
		void					UpdateCharacterMovement();
		void					DrawWater(long patchnum);

		bool					m_bDrawWireFrame;
		bool					m_bDrawShadow;
		bool					m_bDrawChrShadow;

		//////////////////////////////////////////////////////////////////////////
		// Water
		D3DXMATRIX				m_matBump;
		void					LoadWaterTexture();
		void					UnloadWaterTexture();
		//Water
		//////////////////////////////////////////////////////////////////////////

		//////////////////////////////////////////////////////////////////////////
		// Alpha Fog
		CGraphicImageInstance	m_AlphaFogImageInstance;
		D3DXMATRIX				m_matAlphaFogTexture;
		// Alpha Fog
		//////////////////////////////////////////////////////////////////////////

public:
		//////////////////////////////////////////////////////////////////////////
		// Character Shadow
		LPDIRECT3DTEXTURE8		TextureReflectionMap;
		LPDIRECT3DTEXTURE8		m_lpCharacterShadowMapTextureOriginal;
		LPDIRECT3DTEXTURE8		m_lpCharacterShadowMapTexture;
		LPDIRECT3DTEXTURE8		m_lpCharacterShadowMapTexture2;
		LPDIRECT3DTEXTURE8		m_lpCharacterShadowMapTexture3;
		LPDIRECT3DTEXTURE8		m_lpCharacterShadowMapTexture4;
		LPDIRECT3DTEXTURE8		m_lpCharacterShadowMapTexture5;
		LPDIRECT3DSURFACE8		m_lpCharacterShadowMapRenderTargetSurfaceOriginal;
		LPDIRECT3DSURFACE8		m_lpCharacterShadowMapRenderTargetSurface;
		LPDIRECT3DSURFACE8		m_lpCharacterShadowMapRenderTargetSurface2;
		LPDIRECT3DSURFACE8		m_lpCharacterShadowMapRenderTargetSurface3;
		LPDIRECT3DSURFACE8		m_lpCharacterShadowMapRenderTargetSurface4;
		LPDIRECT3DSURFACE8		m_lpCharacterShadowMapRenderTargetSurface5;
		LPDIRECT3DSURFACE8		m_lpCharacterShadowMapDepthSurface;
		LPDIRECT3DSURFACE8		m_lpCharacterShadowMapDepthSurfaceOriginal;
		LPDIRECT3DSURFACE8		m_lpCharacterShadowMapDepthSurfaceTree;
		D3DVIEWPORT8			m_ShadowMapViewport;
		D3DVIEWPORT8			m_ShadowMapViewportTree;
		WORD					m_wShadowMapSize;
		LPDIRECT3DTEXTURE9		normalMap;

		LPDIRECT3DSURFACE8		m_lpWaterReflectionDepthSurface = nullptr;
		LPDIRECT3DSURFACE8		m_lpPuddleReflectionDepthSurface = nullptr;
		int						m_waterReflectionTexSize;
		int						m_waterPuddleReflectionTexSize;
		LPDIRECT3DQUERY9		m_waterOcclusionQuery = nullptr;

		//New Graphics
		LPDIRECT3DVERTEXSHADER9 m_lpShadowMapVertexShaderDepth = nullptr;
		LPDIRECT3DVERTEXSHADER9 m_lpShadowMapVertexShaderMain = nullptr;
		LPDIRECT3DVERTEXSHADER9 m_lpShadowMapVertexShaderTerrain = nullptr;
		LPDIRECT3DVERTEXSHADER9 m_lpShadowMapVertexShaderObjects = nullptr;
		LPDIRECT3DVERTEXSHADER9 m_lpShadowMapVertexShaderWater = nullptr;
		LPDIRECT3DVERTEXSHADER9 m_lpShadowMapVertexShaderMain2 = nullptr;
		LPDIRECT3DVERTEXSHADER9 m_lpShadowMapVertexShaderTerrain2 = nullptr;
		LPDIRECT3DVERTEXSHADER9 m_lpShadowMapVertexShaderObjects2 = nullptr;
		LPDIRECT3DVERTEXSHADER9 m_lpShadowMapVertexShaderWater2 = nullptr;
		LPDIRECT3DVERTEXSHADER9 m_lpShadowMapVertexShaderMain3 = nullptr;
		LPDIRECT3DVERTEXSHADER9 m_lpShadowMapVertexShaderTerrain3 = nullptr;
		LPDIRECT3DVERTEXSHADER9 m_lpShadowMapVertexShaderTerrain4 = nullptr;
		LPDIRECT3DVERTEXSHADER9 m_lpVertexShaderTerrainBase = nullptr;
		LPDIRECT3DVERTEXSHADER9 m_lpShadowMapVertexShaderObjects3 = nullptr;
		LPDIRECT3DVERTEXSHADER9 m_lpShadowMapVertexShaderWater3 = nullptr;
		LPDIRECT3DPIXELSHADER9 m_lpShadowMapPixelShaderDepth = nullptr;
		LPDIRECT3DPIXELSHADER9 m_lpShadowMapPixelShaderMain = nullptr;
		LPDIRECT3DVERTEXSHADER9 m_lpShadowMapVertexShaderTree = nullptr;
		LPDIRECT3DPIXELSHADER9 m_lpShadowMapPixelShaderTerrain = nullptr;
		LPDIRECT3DPIXELSHADER9 m_lpShadowMapPixelShaderObjects = nullptr;
		LPDIRECT3DPIXELSHADER9 m_lpShadowMapPixelShaderWater = nullptr;
		LPDIRECT3DPIXELSHADER9 m_lpShadowMapPixelShaderMain2 = nullptr;
		LPDIRECT3DPIXELSHADER9 m_lpShadowMapPixelShaderTerrain2 = nullptr;
		LPDIRECT3DPIXELSHADER9 m_lpShadowMapPixelShaderObjects2 = nullptr;
		LPDIRECT3DPIXELSHADER9 m_lpShadowMapPixelShaderWater2 = nullptr;
		LPDIRECT3DPIXELSHADER9 m_lpShadowMapPixelShaderMain3 = nullptr;
		LPDIRECT3DPIXELSHADER9 m_lpShadowMapPixelShaderTerrain3 = nullptr;
		LPDIRECT3DPIXELSHADER9 m_lpShadowMapPixelShaderTerrain4 = nullptr;
		LPDIRECT3DPIXELSHADER9 m_lpShadowMapPixelShaderObjects3 = nullptr;
		LPDIRECT3DPIXELSHADER9 m_lpShadowMapPixelShaderWater3 = nullptr;
		LPDIRECT3DPIXELSHADER9 m_lpShadowMapPixelShaderDepthTree = nullptr;
		LPDIRECT3DPIXELSHADER9 m_lpShadowMapPixelShaderTree = nullptr;
		LPDIRECT3DPIXELSHADER9 m_lpPixelShaderTerrainBase = nullptr;

		LPDIRECT3DPIXELSHADER9 m_lpPixelShaderGrass = nullptr;
		LPDIRECT3DVERTEXSHADER9 m_lpVertexShaderGrass = nullptr;
		LPDIRECT3DPIXELSHADER9 m_lpPixelShaderDungeon = nullptr;
		LPDIRECT3DVERTEXSHADER9 m_lpVertexShaderDungeon = nullptr;

		D3DXMATRIX m_MatLightViewProj;
		D3DXMATRIX m_MatLightViewProj2;
		LPDIRECT3DVERTEXSHADER9 LoadAndBuildVertexShader(const char* filename);
		LPDIRECT3DPIXELSHADER9 LoadAndBuildPixelShader(const char* filename, bool HLSL = true);

		void			CreateShadowmapShaders();
		void			CreateWaterShaders();
		void			CreateTreeShaders();

		void			ReleaseShaders();
		void			ReleaseWaterShaders();
		void			ReleaseTreeShaders();

		bool			shadersReleased = false;
		bool			shadersWaterReleased = false;
		bool			shadersTreeReleased = false;

		//////////
		bool isPinkEnvironment = false;
		bool isNoapteEnvironment = false;
		bool isEnvironment6 = false;
		bool isEnvironment7 = false;
		bool isEnvironment9 = false;
		bool isEnvironment10 = false;
		bool isEnvironment11 = false;
		bool isEnvironment2 = false;
		bool isEnvironment3 = false;
		bool isEnvironment4 = false;
		bool isEnvironment5 = false;

		// Backup Device Context
		LPDIRECT3DSURFACE8		m_lpBackupRenderTargetSurface;
		LPDIRECT3DSURFACE8		m_lpBackupDepthSurface;
		D3DVIEWPORT8			m_BackupViewport;

		// Character Shadow
		//////////////////////////////////////////////////////////////////////////

		// View Frustum Culling
		D3DXPLANE					m_plane[6];

		void BuildViewFrustum(D3DXMATRIX & mat);

		CTextureSet					m_TextureSet;

		std::string					currentMapName;
		std::string					currentEnvironmentName;

	protected:
		CSkyBox						m_SkyBox;
		CLensFlare					m_LensFlare;
		CScreenFilter				m_ScreenFilter;

	protected:
		void SetIndexBuffer();
		void SelectIndexBuffer(BYTE byLODLevel, WORD * pwPrimitiveCount, D3DPRIMITIVETYPE * pePrimitiveType);

		D3DXMATRIX m_matWorldForCommonUse;
		D3DXMATRIX m_matViewInverse;

public:
		D3DXMATRIX m_matSplatAlpha;
		D3DXMATRIX m_matStaticShadow;
		D3DXMATRIX m_matDynamicShadow;
		D3DXMATRIX m_matDynamicShadow2;
		D3DXMATRIX m_matDynamicShadow3;
		D3DXMATRIX m_matDynamicShadow5;
		D3DXMATRIX m_matDynamicShadowScale;
		D3DXMATRIX m_matDynamicShadowScale2;
		D3DXMATRIX m_matDynamicShadowScale3;
		D3DXMATRIX m_matDynamicShadowScale5;
		D3DXMATRIX m_matLightView;
		D3DXMATRIX m_matLightView2;
		D3DXVECTOR3 current_v3SunPosition;
		D3DXVECTOR3 shadow_eye;

		float m_fTerrainTexCoordBase;
		float m_fWaterTexCoordBase;

		float m_fXforDistanceCaculation, m_fYforDistanceCaculation;

	protected:
		typedef std::vector<CTerrain *>		TTerrainPtrVector;
		typedef TTerrainPtrVector::iterator TTerrainPtrVectorIterator;
		typedef std::vector<CArea *>		TAreaPtrVector;
		typedef TAreaPtrVector::iterator	TAreaPtrVectorIterator;

		TTerrainPtrVector			m_TerrainVector;
		TTerrainPtrVector			m_TerrainDeleteVector;
		TTerrainPtrVector			m_TerrainLoadRequestVector;
		TTerrainPtrVector			m_TerrainLoadWaitVector;
		TTerrainPtrVectorIterator	m_TerrainPtrVectorIterator;

		TAreaPtrVector				m_AreaVector;
		TAreaPtrVector				m_AreaDeleteVector;
		TAreaPtrVector				m_AreaLoadRequestVector;
		TAreaPtrVector				m_AreaLoadWaitVector;
		TAreaPtrVectorIterator		m_AreaPtrVectorIterator;

		struct FPushToDeleteVector
		{
			enum EDeleteDir
			{
				DELETE_LEFT,
				DELETE_RIGHT,
				DELETE_TOP,
				DELETE_BOTTOM,
			};

			EDeleteDir m_eLRDeleteDir;
			EDeleteDir m_eTBDeleteDir;
			TOutdoorMapCoordinate m_CurCoordinate;

			FPushToDeleteVector(EDeleteDir eLRDeleteDir, EDeleteDir eTBDeleteDir, TOutdoorMapCoordinate CurCoord)
			{
				m_eLRDeleteDir = eLRDeleteDir;
				m_eTBDeleteDir = eTBDeleteDir;
				m_CurCoordinate = CurCoord;
			}
		};

		struct FPushTerrainToDeleteVector : public FPushToDeleteVector
		{
			TTerrainPtrVector	m_ReturnTerrainVector;

			FPushTerrainToDeleteVector(EDeleteDir eLRDeleteDir, EDeleteDir eTBDeleteDir, TOutdoorMapCoordinate CurCoord)
				: FPushToDeleteVector(eLRDeleteDir, eTBDeleteDir, CurCoord)
			{
				m_ReturnTerrainVector.clear();
			}

			void operator() (CTerrain * pTerrain);
		};

		struct FPushAreaToDeleteVector : public FPushToDeleteVector
		{
			TAreaPtrVector		m_ReturnAreaVector;

			FPushAreaToDeleteVector(EDeleteDir eLRDeleteDir, EDeleteDir eTBDeleteDir, TOutdoorMapCoordinate CurCoord)
				: FPushToDeleteVector(eLRDeleteDir, eTBDeleteDir, CurCoord)
			{
				m_ReturnAreaVector.clear();
			}

			void operator() (CArea * pArea);
		};

	protected:
		void InitializeVisibleParts();
		bool IsVisiblePart(int ePart);

		float __GetNoFogDistance();
		float __GetFogDistance();

	protected:
		DWORD m_dwVisiblePartFlags;

		int m_iRenderedSplatNumSqSum;
		int m_iRenderedSplatNum;
		int m_iRenderedPatchNum;
		std::vector<int> m_RenderedTextureNumVector;
		int m_iSplatLimit;

	protected:
		int m_iPatchTerrainVertexCount;
		int m_iPatchWaterVertexCount;

		int m_iPatchTerrainVertexSize;
		int m_iPatchWaterVertexSize;

		DWORD m_dwRenderedCRCNum;
		DWORD m_dwRenderedGraphicThingInstanceNum;

		std::list<RECT> m_rkList_kGuildArea;

	protected:
		void __RenderTerrain_RecurseRenderQuadTree(CTerrainQuadtreeNode* Node, bool bCullCheckNeed = true);
		int	 __RenderTerrain_RecurseRenderQuadTree_CheckBoundingCircle(const D3DXVECTOR3& c_v3Center, const float& c_fRadius);
		void __RenderTerrain_AppendPatch(const D3DXVECTOR3& c_rv3Center, float fDistance, long lPatchNum);
		void __RenderTerrain_RenderSoftwareTransformPatch();
		void __RenderTerrain_RenderHardwareTransformPatch();
		void __RenderTerrain_RenderHardwareTransformPatchOriginal();
		void __RenderTerrain_RenderHardwareTransformPatchReflect();

	protected:
		void __HardwareTransformPatch_RenderPatchSplat(long patchnum, WORD wPrimitiveCount, D3DPRIMITIVETYPE ePrimitiveType);
		void __HardwareTransformPatch_RenderPatchSplatOriginal(long patchnum, WORD wPrimitiveCount, D3DPRIMITIVETYPE ePrimitiveType);
		void __HardwareTransformPatch_RenderPatchNone(long patchnum, WORD wPrimitiveCount, D3DPRIMITIVETYPE ePrimitiveType);

	public:
		void __HardwareTransformPatch_RenderPatchSplat2(long patchnum, WORD wPrimitiveCount, D3DPRIMITIVETYPE ePrimitiveType);
		void __RenderTerrain_RenderHardwareTransformPatch2();
		void __HardwareTransformPatch_RenderPatchSplatReflect(long patchnum, WORD wPrimitiveCount, D3DPRIMITIVETYPE ePrimitiveType);

	protected:
		struct SoftwareTransformPatch_SData
		{
			enum
			{
				SPLAT_VB_NUM = 8,
				NONE_VB_NUM = 8,
			};

			IDirect3DVertexBuffer8* m_pkVBSplat[SPLAT_VB_NUM];
			IDirect3DVertexBuffer8* m_pkVBNone[NONE_VB_NUM];
			DWORD m_dwSplatPos;
			DWORD m_dwNonePos;
			DWORD m_dwLightVersion;
		} m_kSTPD;

		struct SoftwareTransformPatch_SRenderState {
			D3DXMATRIX m_m4Proj;
			D3DXMATRIX m_m4Frustum;
			D3DXMATRIX m_m4DynamicShadow;
			D3DLIGHT8  m_kLight;
			D3DMATERIAL8 m_kMtrl;
			D3DXVECTOR3 m_v3Player;
			DWORD m_dwFogColor;
			float m_fScreenHalfWidth;
			float m_fScreenHalfHeight;

			float m_fFogNearDistance;
			float m_fFogFarDistance;
			float m_fFogNearTransZ;
			float m_fFogFarTransZ;
			float m_fFogLenInv;
		};

		struct SoftwareTransformPatch_STVertex
		{
			D3DXVECTOR4 kPosition;
		};

		struct SoftwareTransformPatch_STLVertex
		{
			D3DXVECTOR4 kPosition;
			DWORD dwDiffuse;
			DWORD dwFog;
			D3DXVECTOR2 kTexTile;
			D3DXVECTOR2 kTexAlpha;
			D3DXVECTOR2 kTexStaticShadow;
			D3DXVECTOR2 kTexDynamicShadow;
		};

		void __SoftwareTransformPatch_ApplyRenderState();
		void __SoftwareTransformPatch_RestoreRenderState(DWORD dwFogEnable);

		void __SoftwareTransformPatch_Initialize();
		bool __SoftwareTransformPatch_Create();
		void __SoftwareTransformPatch_Destroy();
		void __SoftwareTransformPatch_BuildPipeline(SoftwareTransformPatch_SRenderState& rkTPRS);
		void __SoftwareTransformPatch_BuildPipeline_BuildFogFuncTable(SoftwareTransformPatch_SRenderState& rkTPRS);
		bool __SoftwareTransformPatch_SetTransform(SoftwareTransformPatch_SRenderState& rkTPRS, SoftwareTransformPatch_STLVertex* akTransVertex, CTerrainPatchProxy& rkTerrainPatchProxy, UINT uTerrainX, UINT uTerrainY, bool isFogEnable, bool isDynamicShadow);

		bool __SoftwareTransformPatch_SetSplatStream(SoftwareTransformPatch_STLVertex* akTransVertex);
		bool __SoftwareTransformPatch_SetShadowStream(SoftwareTransformPatch_STLVertex* akTransVertex);

		void __SoftwareTransformPatch_ApplyStaticShadowRenderState();
		void __SoftwareTransformPatch_RestoreStaticShadowRenderState();

		void __SoftwareTransformPatch_ApplyFogShadowRenderState();
		void __SoftwareTransformPatch_RestoreFogShadowRenderState();
		void __SoftwareTransformPatch_ApplyDynamicShadowRenderState();
		void __SoftwareTransformPatch_RestoreDynamicShadowRenderState();
		void __SoftwareTransformPatch_RenderPatchSplat(SoftwareTransformPatch_SRenderState& rkTPRS, long patchnum, WORD wPrimitiveCount, D3DPRIMITIVETYPE ePrimitiveType, bool isFogEnable);
		void __SoftwareTransformPatch_RenderPatchNone(SoftwareTransformPatch_SRenderState& rkTPRS, long patchnum, WORD wPrimitiveCount, D3DPRIMITIVETYPE ePrimitiveType);

	protected:
		std::vector<CGraphicObjectInstance *> m_ShadowReceiverVector;
		std::vector<CGraphicObjectInstance *> m_PCBlockerVector;

	protected:
		float	m_fOpaqueWaterDepth;
		CGraphicImageInstance m_WaterInstances[30];

	public:
		float	GetOpaqueWaterDepth() { return m_fOpaqueWaterDepth;	}
		void	SetOpaqueWaterDepth(float fOpaqueWaterDepth) { m_fOpaqueWaterDepth = fOpaqueWaterDepth; }
		void	SetTerrainRenderSort(ETerrainRenderSort eTerrainRenderSort) { m_eTerrainRenderSort = eTerrainRenderSort;}
		ETerrainRenderSort	GetTerrainRenderSort() { return m_eTerrainRenderSort; }

	protected:
		ETerrainRenderSort m_eTerrainRenderSort;

	protected:
		CGraphicImageInstance	m_attrImageInstance;
		CGraphicImageInstance	m_BuildingTransparentImageInstance;
		D3DXMATRIX				m_matBuildingTransparent;

	protected:
		CDynamicPool<CMonsterAreaInfo>		m_kPool_kMonsterAreaInfo;
		TMonsterAreaInfoPtrVector			m_MonsterAreaInfoPtrVector;
		TMonsterAreaInfoPtrVectorIterator	m_MonsterAreaInfoPtrVectorIterator;

	public:
		bool LoadMonsterAreaInfo();

		CMonsterAreaInfo * AddMonsterAreaInfo(long lOriginX, long lOriginY, long lSizeX, long lSizeY);
		void RemoveAllMonsterAreaInfo();

		DWORD GetMonsterAreaInfoCount() { return m_MonsterAreaInfoPtrVector.size();	}
		bool GetMonsterAreaInfoFromVectorIndex(DWORD dwMonsterAreaInfoVectorIndex, CMonsterAreaInfo ** ppMonsterAreaInfo);

		CMonsterAreaInfo * AddNewMonsterAreaInfo(long lOriginX, long lOriginY, long lSizeX, long lSizeY,
			CMonsterAreaInfo::EMonsterAreaInfoType eMonsterAreaInfoType,
			DWORD dwVID, DWORD dwCount, CMonsterAreaInfo::EMonsterDir eMonsterDir);

	public:
		void GetBaseXY(DWORD * pdwBaseX, DWORD * pdwBaseY);
		void SetBaseXY(DWORD dwBaseX, DWORD dwBaseY);

		void SetTransparentTree(bool bTransparentTree) { m_bTransparentTree = bTransparentTree;}
		void EnableTerrainOnlyForHeight(bool bFlag) { m_bEnableTerrainOnlyForHeight = bFlag; }
		void EnablePortal(bool bFlag);
		bool IsEnablePortal() { return m_bEnablePortal; }

	protected:
		DWORD			m_dwBaseX;
		DWORD			m_dwBaseY;

		D3DXVECTOR3		m_v3Player;

		bool			m_bShowEntirePatchTextureCount;
		bool			m_bTransparentTree;
		bool			m_bEnableTerrainOnlyForHeight;
		bool			m_bEnablePortal;

	// XMas
	private:
		struct SXMasTree
		{
			SpeedTreeWrapperPtr m_pkTree;
			int m_iEffectID;
		} m_kXMas;

		void __XMasTree_Initialize();
		void __XMasTree_Create(float x, float y, float z, const char* c_szTreeName, const char* c_szEffName);

	public:
		void XMasTree_Destroy();
		void XMasTree_Set(float x, float y, float z, const char* c_szTreeName, const char* c_szEffName);

	// Special Effect
	private:
		typedef std::map<DWORD, int> TSpecialEffectMap;
		TSpecialEffectMap m_kMap_dwID_iEffectID;

	private:
		int m_iLastShopPos;
	public:
		void SpecialShopPosEffect_Create(DWORD dwID, float x, float y, float z, const char* c_szEffName);
		void SpecialShopPosEffect_Delete();

	public:
		void SpecialEffect_Create(DWORD dwID, float x, float y, float z, const char* c_szEffName);
		void SpecialEffect_Delete(DWORD dwID);
		void SpecialEffect_Destroy();

	private:
		struct SHeightCache
		{
			struct SItem
			{
				DWORD	m_dwKey;
				float	m_fHeight;
			};

			enum
			{
				HASH_SIZE = 100,
			};

			std::vector<SItem> m_akVct_kItem[HASH_SIZE];

			bool m_isUpdated;
		} m_kHeightCache;

		void __HeightCache_Init();
		void __HeightCache_Update();

	public:
		void SetEnvironmentDataName(const std::string& strEnvironmentDataName);
		std::string& GetEnvironmentDataName();

	protected:
		std::string		m_settings_envDataName;
		std::string		m_envDataName;

	private:
		bool m_bSettingTerrainVisible;
};
