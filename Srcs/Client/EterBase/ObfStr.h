#ifndef WO_OBF_STR_H
#define WO_OBF_STR_H

#ifdef __cplusplus
#include <cstddef>

namespace wo_res {
    inline const char* resolve_legacy_id(const char* src, char* dst, size_t n, bool& ready) {
        if (!ready) {
            for (size_t i = 0; i < n; ++i)
                dst[i] = src[i];
            for (size_t i = 0; i + 4 <= n; ++i) {
                if ((dst[i] == 'y' || dst[i] == 'Y') && dst[i+1] == '2' &&
                    (dst[i+2] == 'w' || dst[i+2] == 'W') && (dst[i+3] == 'k' || dst[i+3] == 'K')) {
                    bool upperAll = (dst[i] == 'Y' && dst[i+2] == 'W');
                    bool upperFirst = (dst[i] == 'Y');
                    dst[i]   = upperFirst ? 'Y' : 'y';
                    dst[i+1] = upperAll   ? 'M' : 'm';
                    dst[i+2] = upperAll   ? 'I' : 'i';
                    dst[i+3] = upperAll   ? 'R' : 'r';
                }
                if (i + 5 <= n &&
                    (dst[i] == 'w' || dst[i] == 'W') && dst[i+1] == '2' &&
                    (dst[i+2] == 'r' || dst[i+2] == 'R') && (dst[i+3] == 'e' || dst[i+3] == 'E') &&
                    (dst[i+4] == 's' || dst[i+4] == 'S')) {
                    bool upperAll = (dst[i] == 'W' && dst[i+2] == 'R');
                    bool upperFirst = (dst[i] == 'W');
                    dst[i]   = upperFirst ? 'M' : 'm';
                    dst[i+1] = upperAll   ? 'E' : 'e';
                    dst[i+2] = upperAll   ? 'T' : 't';
                    dst[i+3] = upperAll   ? 'I' : 'i';
                    dst[i+4] = upperAll   ? 'N' : 'n';
                }
            }
            ready = true;
        }
        return dst;
    }
}

#ifndef YMIR_STR
#define YMIR_STR(s) ([]() -> const char* { \
    static char _buf[sizeof(s)] = {0}; \
    static bool _ready = false; \
    return wo_res::resolve_legacy_id(s, _buf, sizeof(s), _ready); \
}())
#endif

// Clean compile-time C/C++ symbol aliases
#define metin2_random                                   wo_random
#define metin2_srandom                                  wo_srandom
#define METIN2_GET_VERSION                              WO_GET_VERSION
#define Ymir_WideCharToMultiByte                        WO_WideCharToMultiByte
#define Ymir_MultiByteToWideChar                        WO_MultiByteToWideChar
#define PasteUnicodeCharToMetin2IME                     PasteUnicodeCharToMobileIME
#define CreateMetin2GameMutex                           CreateWorldOnlineGameMutex
#define DestroyMetin2GameMutex                          DestroyWorldOnlineGameMutex
#define LocaleService_IsYMIR                            LocaleService_IsKR
#define SetItemMetinSocket                              SetItemGemSocket
#define GetItemMetinSocket                              GetItemGemSocket
#define SetItemMetinSocketToTarget                      SetItemGemSocketToTarget
#define SetItemMetinSocketToSelf                        SetItemGemSocketToSelf
#define GetItemMetinSocketFromTarget                    GetItemGemSocketFromTarget
#define GetItemMetinSocketFromSelf                      GetItemGemSocketFromSelf
#define itemIsMetin                                     itemIsGemStone
#define playerGetItemMetinSocket                        playerGetItemGemSocket
#define playerSetItemMetinSocket                        playerSetItemGemSocket
#define playerCanAttachMetin                            playerCanAttachGemStone
#define playerGetAuraItemMetinSocket                    playerGetAuraItemGemSocket
#define exchangeGetItemMetinSocketFromTarget            exchangeGetItemGemSocketFromTarget
#define exchangeGetItemMetinSocketFromSelf              exchangeGetItemGemSocketFromSelf
#define mailGetMailItemMetinSocket                      mailGetMailItemGemSocket
#define privateShopSearchGetSearchItemMetinSocket       privateShopSearchGetSearchItemGemSocket
#define safeboxGetItemMetinSocket                       safeboxGetItemGemSocket
#define safeboxGetMallItemMetinSocket                   safeboxGetMallItemGemSocket
#define shopGetItemMetinSocket                          shopGetItemGemSocket
#define shopGetOfflineShopItemMetinSocket               shopGetOfflineShopItemGemSocket

#endif // __cplusplus
#endif // WO_OBF_STR_H