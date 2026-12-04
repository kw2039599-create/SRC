#pragma once
#include <SpeedTreeRT.h>
#include "SpeedTreeWrapper.h"
#include <vector>
#include <map>

#define Forest_RenderFakeShadow (1 << -1)
#define Forest_RenderBranches (1 << 0)
#define Forest_RenderLeaves (1 << 1)
#define Forest_RenderFronds (1 << 2)
#define Forest_RenderBillboards (1 << 3)
#define Forest_RenderAll ((1 << 4) - 1)
#define Forest_RenderToShadow (1 << 5)
#define Forest_RenderToMiniMap (1 << 6)

class CSpeedTreeForest : public CSingleton<CSpeedTreeForest>
{
public:
	typedef std::shared_ptr<CSpeedTreeWrapper> SpeedTreeWrapperPtr;
	typedef std::weak_ptr<CSpeedTreeWrapper> SpeedTreeWrapperWeakPtr;
	typedef std::map<DWORD, SpeedTreeWrapperPtr> TTreeMap;

public:
	CSpeedTreeForest();
	virtual						~CSpeedTreeForest();
	void						ClearMainTree();

	BOOL GetMainTree(DWORD dwCRC, SpeedTreeWrapperPtr& ppMainTree, const char* c_pszFileName);
	SpeedTreeWrapperPtr GetMainTree(DWORD dwCRC);
	void DeleteMainTree(DWORD dwCRC);

	SpeedTreeWrapperPtr CreateInstance(float x, float y, float z, DWORD dwTreeCRC, const char* c_pszTreeName);
	void DeleteInstance(SpeedTreeWrapperPtr pTree);

	void						UpdateSystem(float fCurrentTime);
	void						Clear();
	void						SetLight(const float* afDirection, const float* afAmbient, const float* afDiffuse);
	void						SetFog(float fFogNear, float fFogFar);
	const float* GetExtents(void) const { return m_afForestExtents; }
	float						GetWindStrength(void) const { return m_fWindStrength; }
	void						SetWindStrength(float fStrength);
	void						SetupWindMatrices(float fTimeInSecs);
	virtual	void				UploadWindMatrix(unsigned int uiLocation, const float* pMatrix) const = 0;
	virtual void				Render(unsigned long ulRenderBitVector = Forest_RenderAll) = 0;
	virtual void				RenderReflection(unsigned long ulRenderBitVector = Forest_RenderAll) = 0;
	virtual void				Render2(unsigned long ulRenderBitVector) = 0;
	virtual void				Render3(unsigned long ulRenderBitVector) = 0;
	virtual bool				SetRenderingDevice(LPDIRECT3DDEVICE9 pDevice) = 0;
	virtual	void				UpdateCompundMatrix(const D3DXVECTOR3& c_rEyeVec, const D3DXMATRIX& c_rmatView, const D3DXMATRIX& c_rmatProj) = 0;
	virtual	void				UpdateCompundMatrix2(const D3DXVECTOR3& c_rEyeVec, const D3DXMATRIX& c_rmatView, const D3DXMATRIX& c_rmatProj) = 0;
protected:
	TTreeMap					m_pMainTreeMap;
	float						m_afLighting[12];
	float						m_afFog[4];
private:
	void						AdjustExtents(float x, float y, float z);
	float						m_afForestExtents[6];
	float						m_fWindStrength;
	float						m_fAccumTime;
};

// The instances of one tree type, as the render loops walk them.
// Mobile: a view on the instance array (no list copy per loop, see SpeedTreeWrapper.h). PC: unchanged.
#ifdef __ANDROID__
typedef CSpeedTreeWrapper::CMobileInstanceView TSpeedTreeInstanceList;
#define SPEEDTREE_GET_INSTANCES(pMainTree, uiCount) ((pMainTree)->MobileGetInstances(uiCount))
#else
typedef std::list<CSpeedTreeForest::SpeedTreeWrapperWeakPtr> TSpeedTreeInstanceList;
#define SPEEDTREE_GET_INSTANCES(pMainTree, uiCount) ((pMainTree)->GetInstances(uiCount))
#endif


