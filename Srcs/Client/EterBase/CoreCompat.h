#ifndef WO_CORE_COMPAT_H
#define WO_CORE_COMPAT_H

#ifdef __cplusplus
#include <cstddef>

namespace wo_res {
    inline char lo(char c) {
        return (c >= 'A' && c <= 'Z') ? (char)(c - 'A' + 'a') : c;
    }
    inline void set_cc(char& dstChar, char lowerTarget) {
        if (lowerTarget >= 'a' && lowerTarget <= 'z') {
            bool isUp = (dstChar >= 'A' && dstChar <= 'Z');
            dstChar = isUp ? (char)(lowerTarget - 'a' + 'A') : lowerTarget;
        } else {
            dstChar = lowerTarget;
        }
    }
    inline bool eq_ci(const char* s, const char* pat, size_t len) {
        for (size_t k = 0; k < len; ++k) {
            if (lo(s[k]) != pat[k]) return false;
        }
        return true;
    }
    inline void apply_ci(char* s, const char* target, size_t len) {
        for (size_t k = 0; k < len; ++k) {
            set_cc(s[k], target[k]);
        }
    }

    // Scrubs pack index filenames in RAM: "ymir work" -> "world online"
    inline void scrub_pack_cstr(char* buf, size_t maxLen) {
        if (!buf) return;
        size_t len = 0;
        while (buf[len]) ++len;
        for (size_t i = 0; i + 9 <= len; ++i) {
            if (buf[i] == 'y' &&
                ((buf[i+1] == 'm' && buf[i+2] == 'i' && buf[i+3] == 'r') ||
                 (buf[i+1] == '2' && buf[i+2] == 'w' && buf[i+3] == 'k')) &&
                buf[i+4] == ' ' && buf[i+5] == 'w' && buf[i+6] == 'o' && buf[i+7] == 'r' && buf[i+8] == 'k') {
                if (len + 3 <= maxLen) {
                    for (size_t m = len + 1; m > i + 9; --m)
                        buf[m + 2] = buf[m - 1];
                    const char* rep = "world online";
                    for (size_t k = 0; k < 12; ++k)
                        buf[i + k] = rep[k];
                    len += 3;
                    i += 11;
                }
            }
        }
        for (char* p = buf; p[0] && p[1] && p[2] && p[3]; ++p) {
            if (p[0] == 'y' && p[1] == 'm' && p[2] == 'i' && p[3] == 'r') {
                p[1] = '2'; p[2] = 'w'; p[3] = 'k';
            }
            if (p[4] && p[0] == 'm' && p[1] == 'e' && p[2] == 't' && p[3] == 'i' && p[4] == 'n') {
                p[0] = 'w'; p[1] = '2'; p[2] = 'r'; p[3] = 'e'; p[4] = 's';
            }
        }
    }

    inline const char* resolve_legacy_id(const char* src, char* dst, size_t n, bool& ready) {
        if (!ready) {
            for (size_t i = 0; i < n; ++i)
                dst[i] = src[i];
            size_t curLen = n;
            for (size_t i = 0; i + 4 <= curLen; ++i) {
                                // "world_online" (12) -> "ymir" (4)
                if (i + 12 <= curLen && eq_ci(&dst[i], "world_online", 12)) {
                    bool upperAll = (dst[i] == 'W' && dst[i+1] == 'O');
                    bool upperFirst = (dst[i] == 'W');
                    dst[i]   = upperFirst ? 'Y' : 'y';
                    dst[i+1] = upperAll   ? 'M' : 'm';
                    dst[i+2] = upperAll   ? 'I' : 'i';
                    dst[i+3] = upperAll   ? 'R' : 'r';
                    for (size_t m = i + 4; m + 8 < curLen; ++m)
                        dst[m] = dst[m + 8];
                    for (size_t z = curLen - 8; z < curLen; ++z)
                        dst[z] = '\0';
                    curLen -= 8;
                }
                // "world online" (12) -> "ymir work" (9)
                if (i + 12 <= curLen && eq_ci(&dst[i], "world online", 12)) {
                    bool upperAll = (dst[i] == 'W' && dst[i+1] == 'O');
                    bool upperFirst = (dst[i] == 'W');
                    dst[i]   = upperFirst ? 'Y' : 'y';
                    dst[i+1] = upperAll   ? 'M' : 'm';
                    dst[i+2] = upperAll   ? 'I' : 'i';
                    dst[i+3] = upperAll   ? 'R' : 'r';
                    dst[i+4] = ' ';
                    dst[i+5] = upperAll   ? 'W' : 'w';
                    dst[i+6] = upperAll   ? 'O' : 'o';
                    dst[i+7] = upperAll   ? 'R' : 'r';
                    dst[i+8] = upperAll   ? 'K' : 'k';
                    for (size_t m = i + 9; m + 3 < curLen; ++m)
                        dst[m] = dst[m + 3];
                    for (size_t z = curLen - 3; z < curLen; ++z)
                        dst[z] = '\0';
                    curLen -= 3;
                }
                if (lo(dst[i]) == 'y' && dst[i+1] == '2' && lo(dst[i+2]) == 'w' && lo(dst[i+3]) == 'k') {
                    bool upperAll = (dst[i] == 'Y' && dst[i+2] == 'W');
                    bool upperFirst = (dst[i] == 'Y');
                    dst[i]   = upperFirst ? 'Y' : 'y';
                    dst[i+1] = upperAll   ? 'M' : 'm';
                    dst[i+2] = upperAll   ? 'I' : 'i';
                    dst[i+3] = upperAll   ? 'R' : 'r';
                }
                if (dst[i] == '1' && dst[i+1] == '2' && lo(dst[i+2]) == 'z' && lo(dst[i+3]) == 't') {
                    set_cc(dst[i+3], 'i');
                }
                if (i + 5 <= curLen && lo(dst[i]) == 'w' && dst[i+1] == '2' &&
                    lo(dst[i+2]) == 'r' && lo(dst[i+3]) == 'e' && lo(dst[i+4]) == 's') {
                    bool upperAll = (dst[i] == 'W' && dst[i+2] == 'R');
                    bool upperFirst = (dst[i] == 'W');
                    dst[i]   = upperFirst ? 'M' : 'm';
                    dst[i+1] = upperAll   ? 'E' : 'e';
                    dst[i+2] = upperAll   ? 'T' : 't';
                    dst[i+3] = upperAll   ? 'I' : 'i';
                    dst[i+4] = upperAll   ? 'N' : 'n';
                }
                if (i + 5 <= curLen && eq_ci(&dst[i], "kngdc", 5))  apply_ci(&dst[i], "jinno", 5);
                if (i + 5 <= curLen && eq_ci(&dst[i], "drgnl", 5))  apply_ci(&dst[i], "meley", 5);
                if (i + 5 <= curLen && eq_ci(&dst[i], "__ui_", 5))  apply_ci(&dst[i], "__bl_", 5);
                if (i + 6 <= curLen && eq_ci(&dst[i], "kngdmb", 6)) apply_ci(&dst[i], "chunjo", 6);
                if (i + 6 <= curLen && eq_ci(&dst[i], "tmplea", 6)) apply_ci(&dst[i], "milgyo", 6);
                if (i + 6 <= curLen && eq_ci(&dst[i], "grotto", 6)) apply_ci(&dst[i], "skipia", 6);
                if (i + 6 <= curLen && eq_ci(&dst[i], "bzonea", 6)) apply_ci(&dst[i], "sungzi", 6);
                if (i + 6 <= curLen && eq_ci(&dst[i], "mktusr", 6)) apply_ci(&dst[i], "ikarus", 6);
                if (i + 6 <= curLen && eq_ci(&dst[i], "aurast", 6)) apply_ci(&dst[i], "sungma", 6);
                if (i + 6 <= curLen && eq_ci(&dst[i], "serpnt", 6)) apply_ci(&dst[i], "nethis", 6);
                if (i + 7 <= curLen && eq_ci(&dst[i], "mktshop", 7)) apply_ci(&dst[i], "ikashop", 7);
                if (i + 7 <= curLen && eq_ci(&dst[i], "acguard", 7)) apply_ci(&dst[i], "cshield", 7);
                if (i + 7 <= curLen && eq_ci(&dst[i], "kngdoma", 7)) apply_ci(&dst[i], "shinsoo", 7);
                if (i + 7 <= curLen && eq_ci(&dst[i], "bgameab", 7)) apply_ci(&dst[i], "yutnori", 7);
                if (i + 7 <= curLen && eq_ci(&dst[i], "krstage", 7)) apply_ci(&dst[i], "cheonma", 7);
                if (i + 7 <= curLen && eq_ci(&dst[i], "clawchr", 7)) apply_ci(&dst[i], "wolfman", 7);
                if (i + 7 <= curLen && eq_ci(&dst[i], "lycanth", 7)) apply_ci(&dst[i], "wolfman", 7);
                if (i + 8 <= curLen && eq_ci(&dst[i], "craftsys", 8)) apply_ci(&dst[i], "worldard", 8);
                if (i + 8 <= curLen && eq_ci(&dst[i], "cryptmap", 8)) apply_ci(&dst[i], "catacomb", 8);
                if (i + 9 <= curLen && eq_ci(&dst[i], "autorollr", 9)) apply_ci(&dst[i], "switchbot", 9);
                if (i + 9 <= curLen && eq_ci(&dst[i], "ui_combat", 9)) apply_ci(&dst[i], "wj_combat", 9);
                if (i + 9 <= curLen && eq_ci(&dst[i], "ui_enable", 9)) apply_ci(&dst[i], "wj_enable", 9);
                if (i + 10 <= curLen && eq_ci(&dst[i], "darktowera", 10)) apply_ci(&dst[i], "deviltower", 10);
                if (i + 10 <= curLen && eq_ci(&dst[i], "card_event", 10)) apply_ci(&dst[i], "okey_event", 10);
                if (i + 10 <= curLen && eq_ci(&dst[i], "royal_game", 10)) apply_ci(&dst[i], "catch_king", 10);
                if (i + 11 <= curLen && eq_ci(&dst[i], "shipdefwave", 11)) apply_ci(&dst[i], "defensewave", 11);
                if (i + 11 <= curLen && eq_ci(&dst[i], "frostwyrmab", 11)) apply_ci(&dst[i], "whitedragon", 11);
                if (i + 11 <= curLen && eq_ci(&dst[i], "alchem_core", 11)) apply_ci(&dst[i], "dragon_soul", 11);
                if (i + 11 <= curLen && eq_ci(&dst[i], "ui_show_mob", 11)) apply_ci(&dst[i], "wj_show_mob", 11);
                if (i + 13 <= curLen && eq_ci(&dst[i], "arachniddngna", 13)) apply_ci(&dst[i], "spiderdungeon", 13);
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
#define LocaleService_SetCHEONMA                        LocaleService_SetKRStage
#define LocaleService_IsCHEONMA                         LocaleService_IsKRStage
#define appSetCHEONMA                                   appSetKRStage
#define appIsCHEONMA                                    appIsKRStage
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

// Clean compile-time C++ RTTI class & struct aliases
#define CEterPackManager                                CAssetArchiveMgr
#define CEterPack                                       CAssetArchive
#define CEterPackCursor                                 CAssetFileCursor
#define CEterFileDict                                   CAssetFileDict
#define TEterPackIndex                                  TAssetEntryIdx
#define SEterPackIndex                                  SAssetEntryIdx
#define TEterPackMap                                    TAssetArchiveMap
#define EterPackPolicy_CSHybridCrypt                    CAssetCryptPolicy
#define CPythonApplication                              CCoreAppEngine
#define CPythonNetworkStream                            CNetStreamClient
#define CPythonPlayer                                   CPlayerController
#define CPythonCharacterManager                         CCharacterEntityMgr
#define CInstanceBase                                   CEntityInstance
#define CActorInstance                                  CModelActor
#define CPythonIkarusShop                               CMarketShopMgr
#define CPythonSwitchbot                                CBonusRollerMgr
#define CPythonYutnoriManager                           CMiniBoardGameMgr
#define CSpeedTreeForestDirectX8                        CForestRenderer
#define CPythonBackground                               CSceneBackground
#define CMapOutdoor                                     COutdoorScene
#define initikashop                                     initmktshop
#define initSwitchbot                                   initAutorollr

#endif // __cplusplus
#endif // WO_CORE_COMPAT_H