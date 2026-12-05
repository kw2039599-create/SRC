#pragma clang diagnostic ignored "-Wdeprecated-declarations"
#import <CommonCrypto/CommonDigest.h>
#ifdef __APPLE__
#import <Foundation/Foundation.h>
#import <UIKit/UIKit.h>
#import <GLKit/GLKit.h>
#import <OpenGLES/ES3/gl.h>
#import <CoreGraphics/CoreGraphics.h>
#import <CoreText/CoreText.h>
#import <ImageIO/ImageIO.h>
#import <AVFoundation/AVFoundation.h>
#include <vector>
#include <string>
#include <unordered_map>
#include <stdint.h>

extern "C" {
    void Java_com_worldonline_client_NativeLib_init(void* env, void* obj, void* assetManager, int width, int height);
    void Java_com_worldonline_client_NativeLib_render(void* env, void* obj);
    int Java_com_worldonline_client_NativeLib_getTargetFps(void* env, void* obj);
    void Java_com_worldonline_client_NativeLib_setThermalState(void* env, void* obj, int status, float headroom);
    void Java_com_worldonline_client_NativeLib_multiTouchEvent(void* env, void* obj, int pointerId, int action, float x, float y);
    void Java_com_worldonline_client_NativeLib_keyEvent(void* env, void* obj, int keyCode, int unicodeChar);
}

@interface WorldOnlineHiddenTextField : UITextField
@end

@implementation WorldOnlineHiddenTextField
- (void)deleteBackward {
    Java_com_worldonline_client_NativeLib_keyEvent(nullptr, nullptr, 67, 8);
    if (self.text.length < 16) {
        self.text = @"                                                                ";
    }
}
@end

static WorldOnlineHiddenTextField* s_hiddenTextField = nil;
static AVAudioPlayer* s_bgmAudioPlayer = nil;
static NSString* s_curBgmPath = nil;
static AVAudioPlayer* s_ambAudioPlayer = nil;	// weather ambience (rain / storm), plays beside the music
static NSMutableArray<AVAudioPlayer*>* s_activeSfxPlayers = nil;

extern "C" const char* IOSGetDocumentsDirectory() {
    static char s_docPath[1024] = {0};
    if (!s_docPath[0]) {
        NSArray* paths = NSSearchPathForDirectoriesInDomains(NSDocumentDirectory, NSUserDomainMask, YES);
        NSString* docDir = [paths firstObject];
        if (docDir) {
            strncpy(s_docPath, [docDir UTF8String], sizeof(s_docPath) - 1);
        } else {
            strcpy(s_docPath, ".");
        }
    }
    return s_docPath;
}

extern "C" bool IOSDecodeImageFromMemory(const void* data, unsigned int size, unsigned int* outW, unsigned int* outH, std::vector<uint32_t>& outBGRA) {
    if (!data || size < 8 || !outW || !outH) return false;
    CFDataRef cfData = CFDataCreateWithBytesNoCopy(kCFAllocatorDefault, (const UInt8*)data, (CFIndex)size, kCFAllocatorNull);
    if (!cfData) return false;

    CGImageSourceRef src = CGImageSourceCreateWithData(cfData, NULL);
    CFRelease(cfData);
    if (!src) return false;

    CGImageRef img = CGImageSourceCreateImageAtIndex(src, 0, NULL);
    CFRelease(src);
    if (!img) return false;

    size_t w = CGImageGetWidth(img);
    size_t h = CGImageGetHeight(img);
    if (w == 0 || h == 0 || w > 4096 || h > 4096) {
        CGImageRelease(img);
        return false;
    }

    *outW = (unsigned int)w;
    *outH = (unsigned int)h;
    outBGRA.resize(w * h, 0);

    CGColorSpaceRef cs = CGColorSpaceCreateDeviceRGB();
    CGContextRef ctx = CGBitmapContextCreate(
        outBGRA.data(), w, h, 8, w * 4, cs,
        kCGBitmapByteOrder32Little | kCGImageAlphaPremultipliedFirst
    );
    CGColorSpaceRelease(cs);
    if (!ctx) {
        CGImageRelease(img);
        return false;
    }

    CGContextDrawImage(ctx, CGRectMake(0, 0, w, h), img);
    CGContextRelease(ctx);
    CGImageRelease(img);

    uint32_t* pixels = outBGRA.data();
    size_t totalPixels = w * h;
    for (size_t i = 0; i < totalPixels; ++i) {
        uint32_t p = pixels[i];
        uint32_t a = (p >> 24) & 0xFF;
        if (a > 0 && a < 255) {
            uint32_t b = (p & 0xFF) * 255 / a;
            uint32_t g = ((p >> 8) & 0xFF) * 255 / a;
            uint32_t r = ((p >> 16) & 0xFF) * 255 / a;
            pixels[i] = (a << 24) | ((r > 255 ? 255 : r) << 16) | ((g > 255 ? 255 : g) << 8) | (b > 255 ? 255 : b);
        }
    }
    return true;
}

// ---------------------------------------------------------------------------
// Text rasterizer for the mobile font atlas (called from MobileRenderGlyph in
// AndroidMain.cpp). Reproduces the PC/GDI metrics:
//   * lfHeight > 0 is the cell height (ascent + descent), lfHeight < 0 the em size
//   * every glyph of a font has the same cell height and the same baseline, even
//     when CoreText falls back to another font (e.g. Arabic -> Geeza Pro).
//     The old UIKit drawAtPoint path used the fallback font's line box, which moved
//     Arabic glyphs down/up and broke [AFK] / guild-mark placement.
//   * cell width / advance follow the GDI ABC rules
// The glyph is rasterised at rasterScale (device pixels per UI pixel).
// ---------------------------------------------------------------------------
static NSMutableDictionary* s_iosFontDataCache = nil;

static CTFontRef IOSCreateGlyphFont(const char* fontPath, bool bold, bool italic, CGFloat size)
{
    const CGAffineTransform italicMatrix = CGAffineTransformMake(1.0, 0.0, 0.25, 1.0, 0.0, 0.0);

    if (fontPath && *fontPath)
    {
        if (!s_iosFontDataCache)
            s_iosFontDataCache = [NSMutableDictionary dictionary];

        NSString* key = [NSString stringWithUTF8String:fontPath];
        id cached = key ? s_iosFontDataCache[key] : nil;
        if (!cached && key)
        {
            CGDataProviderRef provider = CGDataProviderCreateWithFilename(fontPath);
            if (provider)
            {
                CGFontRef cgFont = CGFontCreateWithDataProvider(provider);
                CGDataProviderRelease(provider);
                if (cgFont)
                {
                    s_iosFontDataCache[key] = (__bridge_transfer id)cgFont;
                    cached = s_iosFontDataCache[key];
                }
            }
        }
        if (cached)
            return CTFontCreateWithGraphicsFont((__bridge CGFontRef)cached, size, italic ? &italicMatrix : NULL, NULL);
    }

    // No font file shipped: system font. Metrics are still the PC ones.
    UIFont* sys = [UIFont systemFontOfSize:size weight:(bold ? UIFontWeightBold : UIFontWeightRegular)];
    CTFontRef base = (__bridge CTFontRef)sys;
    if (italic)
        return CTFontCreateCopyWithAttributes(base, size, &italicMatrix, NULL);
    return (CTFontRef)CFRetain(base);
}

static CTLineRef IOSCreateGlyphLine(CTFontRef font, unichar ch, bool fakeBold)
{
    NSString* str = [NSString stringWithCharacters:&ch length:1];
    NSMutableDictionary* attrs = [NSMutableDictionary dictionary];
    attrs[(__bridge id)kCTFontAttributeName] = (__bridge id)font;
    attrs[(__bridge id)kCTForegroundColorAttributeName] = (__bridge id)[UIColor whiteColor].CGColor;
    if (fakeBold)
    {
        // Same effect as GDI synthetic bold when no bold font file exists.
        attrs[(__bridge id)kCTStrokeWidthAttributeName] = @(-3.0);
        attrs[(__bridge id)kCTStrokeColorAttributeName] = (__bridge id)[UIColor whiteColor].CGColor;
    }
    NSAttributedString* as = [[NSAttributedString alloc] initWithString:str attributes:attrs];
    return CTLineCreateWithAttributedString((__bridge CFAttributedStringRef)as);
}

extern "C" const char* IOSGetBundleFontsDirectory()
{
    static std::string s_dir;
    if (s_dir.empty())
    {
        NSString* res = [[NSBundle mainBundle] resourcePath];
        if (res)
            s_dir = std::string([[res stringByAppendingPathComponent:@"fonts"] UTF8String]);
    }
    return s_dir.c_str();
}

extern "C" bool IOSRenderGlyphEx(const char* fontPath, int lfHeight, int bold, int fakeBold, int italic,
                                 unsigned short ch, float rasterScale,
                                 int* outCellW, int* outCellH, int* outAdvance,
                                 int* outBmpW, int* outBmpH,
                                 unsigned char* outAlpha, int alphaStride, int maxDim)
{
    if (!outCellW || !outCellH || !outAdvance || !outBmpW || !outBmpH || !outAlpha || maxDim <= 0)
        return false;
    if (rasterScale <= 0.0f)
        rasterScale = 1.0f;

    @autoreleasepool {
        // --- font metrics (GDI lfHeight semantics) ---
        CTFontRef ref100 = IOSCreateGlyphFont(fontPath, bold != 0, false, 100.0);
        if (!ref100)
            return false;
        const CGFloat asc100 = CTFontGetAscent(ref100);
        const CGFloat desc100 = CTFontGetDescent(ref100);
        CFRelease(ref100);

        const CGFloat cellRatio = (asc100 + desc100 > 1.0) ? (asc100 + desc100) / 100.0 : 1.2;
        CGFloat em;
        int ascent, descent;
        if (lfHeight > 0)
        {
            em = (CGFloat)lfHeight / cellRatio;
            ascent = (int)lround(asc100 / 100.0 * em);
            descent = lfHeight - ascent;
        }
        else
        {
            em = (lfHeight < 0) ? (CGFloat)-lfHeight : 12.0;
            ascent = (int)lround(asc100 / 100.0 * em);
            descent = (int)lround(desc100 / 100.0 * em);
        }
        if (ascent < 1) ascent = 1;
        if (descent < 0) descent = 0;

        // --- glyph metrics at the logical (1x) size ---
        CTFontRef font1x = IOSCreateGlyphFont(fontPath, bold != 0, italic != 0, em);
        if (!font1x)
            return false;
        CTLineRef line1x = IOSCreateGlyphLine(font1x, (unichar)ch, fakeBold != 0);
        CFRelease(font1x);
        if (!line1x)
            return false;

        const double adv = CTLineGetTypographicBounds(line1x, NULL, NULL, NULL);
        const CGRect ink = CTLineGetBoundsWithOptions(line1x, kCTLineBoundsUseGlyphPathBounds);
        CFRelease(line1x);

        int cellW;
        if (CGRectIsEmpty(ink) || ink.size.width <= 0.0)
        {
            cellW = (int)ceil(adv) + 1; // whitespace
        }
        else
        {
            const double inkLeft = floor(ink.origin.x);
            const double inkRight = ceil(CGRectGetMaxX(ink));
            const double A = inkLeft;
            const double B = inkRight - inkLeft;
            const double C = adv - inkRight;
            cellW = (int)B + (A > 0.0 ? (int)ceil(A) : 0) + (C > 0.0 ? (int)ceil(C) : 0) + 1;
        }
        int cellH = ascent + descent;

        const int maxLogical = (int)((float)maxDim / rasterScale) - 1;
        if (cellW < 1) cellW = 1; else if (cellW > maxLogical) cellW = maxLogical;
        if (cellH < 1) cellH = 1; else if (cellH > maxLogical) cellH = maxLogical;

        int bmpW = (int)ceilf((float)cellW * rasterScale);
        int bmpH = (int)ceilf((float)cellH * rasterScale);
        if (bmpW > maxDim) bmpW = maxDim;
        if (bmpH > maxDim) bmpH = maxDim;

        // --- raster at device resolution with a fixed baseline ---
        CTFontRef fontHi = IOSCreateGlyphFont(fontPath, bold != 0, italic != 0, em * rasterScale);
        if (!fontHi)
            return false;
        CTLineRef lineHi = IOSCreateGlyphLine(fontHi, (unichar)ch, fakeBold != 0);
        CFRelease(fontHi);
        if (!lineHi)
            return false;

        std::vector<uint32_t> pixels((size_t)maxDim * (size_t)maxDim, 0u);
        CGColorSpaceRef cs = CGColorSpaceCreateDeviceRGB();
        CGContextRef ctx = CGBitmapContextCreate(pixels.data(), maxDim, maxDim, 8, maxDim * 4, cs,
                                                 kCGBitmapByteOrder32Little | kCGImageAlphaPremultipliedFirst);
        CGColorSpaceRelease(cs);
        if (!ctx)
        {
            CFRelease(lineHi);
            return false;
        }

        CGContextSetAllowsAntialiasing(ctx, true);
        CGContextSetShouldAntialias(ctx, true);
        CGContextSetAllowsFontSmoothing(ctx, false);
        CGContextSetShouldSmoothFonts(ctx, false);
        CGContextSetAllowsFontSubpixelPositioning(ctx, false);
        CGContextSetShouldSubpixelPositionFonts(ctx, false);
        CGContextSetTextMatrix(ctx, CGAffineTransformIdentity);

        // CG origin is bottom-left; bitmap row 0 is the top. Baseline = ascent from the cell top.
        const CGFloat baselineFromTop = (CGFloat)lroundf((float)ascent * rasterScale);
        CGContextSetTextPosition(ctx, 0.0, (CGFloat)maxDim - baselineFromTop);
        CTLineDraw(lineHi, ctx);
        CGContextRelease(ctx);
        CFRelease(lineHi);

        for (int y = 0; y < bmpH; ++y)
        {
            const uint32_t* src = pixels.data() + (size_t)y * maxDim;
            unsigned char* dst = outAlpha + (size_t)y * alphaStride;
            for (int x = 0; x < bmpW; ++x)
                dst[x] = (unsigned char)((src[x] >> 24) & 0xFF);
        }

        *outCellW = cellW;
        *outCellH = cellH;
        *outAdvance = (int)lround(adv);
        *outBmpW = bmpW;
        *outBmpH = bmpH;
        return true;
    }
}

extern "C" void IOSToggleSoftKeyboard(bool show) {
    dispatch_async(dispatch_get_main_queue(), ^{
        if (!s_hiddenTextField) return;
        if (show) {
            s_hiddenTextField.text = @"                                                                ";
            [s_hiddenTextField becomeFirstResponder];
        } else {
            [s_hiddenTextField resignFirstResponder];
        }
    });
}

extern "C" void IOSOpenURL(const char* urlStr) {
    if (!urlStr || !*urlStr) return;
    NSString* nsUrl = [NSString stringWithUTF8String:urlStr];
    if (!nsUrl) return;
    dispatch_async(dispatch_get_main_queue(), ^{
        NSURL* url = [NSURL URLWithString:nsUrl];
        if (url) {
            [[UIApplication sharedApplication] openURL:url options:@{} completionHandler:nil];
        }
    });
}

extern "C" void IOSStopMusic();

extern "C" void IOSCloseApp() {
    // Guideline 2.5.1 / 2.5.19 compliance: Do not invoke private UIApplication selectors or force-terminate on iOS
    IOSStopMusic();
}

extern "C" void IOSSetMusicVolume(float volume) {
    if (s_bgmAudioPlayer) {
        s_bgmAudioPlayer.volume = (volume < 0.0f) ? 0.0f : ((volume > 1.0f) ? 1.0f : volume);
    }
}

extern "C" void IOSStopMusic() {
    if (s_bgmAudioPlayer) {
        [s_bgmAudioPlayer stop];
        s_bgmAudioPlayer = nil;
        s_curBgmPath = nil;
    }
}

extern "C" bool IOSConfigureVoiceChatAudioSession(bool requestPerm) {
    AVAudioSession* session = [AVAudioSession sharedInstance];
    if (!session) return false;
    [session setCategory:AVAudioSessionCategoryPlayAndRecord
             withOptions:(AVAudioSessionCategoryOptionDefaultToSpeaker | AVAudioSessionCategoryOptionAllowBluetooth | AVAudioSessionCategoryOptionMixWithOthers)
                   error:nil];
    [session setActive:YES error:nil];
    if (requestPerm && [session respondsToSelector:@selector(requestRecordPermission:)]) {
        [session requestRecordPermission:^(BOOL granted) {}];
    }
    return true;
}

static NSMutableDictionary<NSString*, NSData*>* s_sfxDataCache = nil;

extern "C" void IOSPlayAudioFile3D(const char* diskPath, float volume, float pan, float rate) {
    if (!diskPath || !*diskPath || volume <= 0.001f) return;
    @autoreleasepool {
        NSString* pathStr = [NSString stringWithUTF8String:diskPath];
        if (!pathStr) return;

        if (!s_sfxDataCache) s_sfxDataCache = [[NSMutableDictionary alloc] init];
        NSData* audioData = s_sfxDataCache[pathStr];
        if (!audioData) {
            audioData = [NSData dataWithContentsOfFile:pathStr];
            if (!audioData) return;
            if (s_sfxDataCache.count > 128) [s_sfxDataCache removeAllObjects];
            s_sfxDataCache[pathStr] = audioData;
        }

        if (!s_activeSfxPlayers) s_activeSfxPlayers = [[NSMutableArray alloc] init];
        for (NSInteger i = (NSInteger)s_activeSfxPlayers.count - 1; i >= 0; --i) {
            if (!s_activeSfxPlayers[i].isPlaying) {
                [s_activeSfxPlayers removeObjectAtIndex:i];
            }
        }
        if (s_activeSfxPlayers.count >= 16) return;
        NSError* err = nil;
        AVAudioPlayer* sfx = [[AVAudioPlayer alloc] initWithData:audioData error:&err];
        if (sfx && !err) {
            sfx.volume = (volume > 1.0f) ? 1.0f : volume;
            sfx.pan = (pan < -1.0f) ? -1.0f : ((pan > 1.0f) ? 1.0f : pan);
            if (fabsf(rate - 1.0f) > 0.005f) {
                sfx.enableRate = YES;
                sfx.rate = rate;
            }
            [sfx play];
            [s_activeSfxPlayers addObject:sfx];
        }
    }
}

extern "C" void IOSPlayAudioFile(const char* diskPath, bool isLoopMusic, float volume) {
    if (!diskPath || !*diskPath) return;
    if (!isLoopMusic) {
        IOSPlayAudioFile3D(diskPath, volume, 0.0f, 1.0f);
        return;
    }
    @autoreleasepool {
        NSString* pathStr = [NSString stringWithUTF8String:diskPath];
        NSURL* url = [NSURL fileURLWithPath:pathStr];
        if (!url) return;

        if (s_bgmAudioPlayer && s_curBgmPath && [s_curBgmPath isEqualToString:pathStr]) {
            s_bgmAudioPlayer.volume = volume;
            if (!s_bgmAudioPlayer.isPlaying) [s_bgmAudioPlayer play];
            return;
        }
        IOSStopMusic();
        NSError* err = nil;
        s_bgmAudioPlayer = [[AVAudioPlayer alloc] initWithContentsOfURL:url error:&err];
        if (s_bgmAudioPlayer && !err) {
            s_bgmAudioPlayer.numberOfLoops = -1;
            s_bgmAudioPlayer.volume = volume;
            [s_bgmAudioPlayer prepareToPlay];
            [s_bgmAudioPlayer play];
            s_curBgmPath = pathStr;
        }
    }
}

// Weather ambience loop (rain / storm / snow wind) - a second looping player beside the music
extern "C" void IOSAmbientStop() {
    if (s_ambAudioPlayer) {
        [s_ambAudioPlayer stop];
        s_ambAudioPlayer = nil;
    }
}

extern "C" void IOSAmbientSetVolume(float volume) {
    if (s_ambAudioPlayer) {
        s_ambAudioPlayer.volume = (volume < 0.0f) ? 0.0f : ((volume > 1.0f) ? 1.0f : volume);
    }
}

extern "C" void IOSAmbientPlay(const char* diskPath, float volume) {
    if (!diskPath || !*diskPath) return;
    @autoreleasepool {
        NSString* pathStr = [NSString stringWithUTF8String:diskPath];
        if (!pathStr) return;
        NSURL* url = [NSURL fileURLWithPath:pathStr];
        if (!url) return;
        IOSAmbientStop();
        NSError* err = nil;
        s_ambAudioPlayer = [[AVAudioPlayer alloc] initWithContentsOfURL:url error:&err];
        if (s_ambAudioPlayer && !err) {
            s_ambAudioPlayer.numberOfLoops = -1;
            s_ambAudioPlayer.volume = (volume < 0.0f) ? 0.0f : ((volume > 1.0f) ? 1.0f : volume);
            [s_ambAudioPlayer prepareToPlay];
            [s_ambAudioPlayer play];
        } else {
            s_ambAudioPlayer = nil;
        }
    }
}

// ============================================================================
// iOS GLKViewController Hosting OpenGL ES 3.0 + Multi-Touch Forwarding
// ============================================================================

// Render size limit (same idea as MainActivity.java on Android): on screens whose
// short side is above the limit, the GL drawable is made smaller and iOS scales it
// to the screen for free. iPhones are capped at 1080, iPads at 1440.
static const int kIOSMaxRenderShortSide = 1080;
static const int kIOSMaxRenderShortSideTablet = 1440;

static CGFloat IOSLimitedContentScale()
{
    UIScreen* scr = [UIScreen mainScreen];
    const CGFloat nativeScale = scr.nativeScale;
    const CGSize px = scr.nativeBounds.size; // device pixels, portrait-fixed
    const CGFloat shortPx = MIN(px.width, px.height);
    const int maxShort = (UI_USER_INTERFACE_IDIOM() == UIUserInterfaceIdiomPad)
        ? kIOSMaxRenderShortSideTablet : kIOSMaxRenderShortSide;
    if (nativeScale <= 0.0 || shortPx <= (CGFloat)maxShort)
        return nativeScale;
    return nativeScale * ((CGFloat)maxShort / shortPx);
}

@interface WorldOnlineIOSViewController : GLKViewController <UITextFieldDelegate>
@property (strong, nonatomic) EAGLContext* context;
@end

@implementation WorldOnlineIOSViewController {
    UITouch* _touchSlots[4];
    bool _engineInitialized;
}

- (void)viewDidLoad {
    [super viewDidLoad];
    for (int i = 0; i < 4; ++i) _touchSlots[i] = nil;
    _engineInitialized = false;

    self.context = [[EAGLContext alloc] initWithAPI:kEAGLRenderingAPIOpenGLES3];
    [EAGLContext setCurrentContext:self.context];

    GLKView* view = (GLKView*)self.view;
    view.context = self.context;
    view.drawableColorFormat = GLKViewDrawableColorFormatRGBA8888;
    view.drawableDepthFormat = GLKViewDrawableDepthFormat24;
    view.drawableStencilFormat = GLKViewDrawableStencilFormat8;
    view.multipleTouchEnabled = YES;
    view.contentScaleFactor = IOSLimitedContentScale();
    view.opaque = YES;
    view.layer.opaque = YES;
    self.preferredFramesPerSecond = 60;

    s_hiddenTextField = [[WorldOnlineHiddenTextField alloc] initWithFrame:CGRectMake(-100, -100, 10, 10)];
    s_hiddenTextField.delegate = self;
    s_hiddenTextField.autocorrectionType = UITextAutocorrectionTypeNo;
    s_hiddenTextField.autocapitalizationType = UITextAutocapitalizationTypeNone;
    [self.view addSubview:s_hiddenTextField];
}

- (void)onToggleKeyboard {
    for (UIView* v in self.view.subviews) {
        if ([v isKindOfClass:[UITextField class]]) {
            if ([v isFirstResponder]) [v resignFirstResponder];
            else [v becomeFirstResponder];
            return;
        }
    }
}

- (NSString*)readTailOfFile:(NSString*)p maxBytes:(NSUInteger)m {
    NSFileManager* fm = [NSFileManager defaultManager];
    if (![fm fileExistsAtPath:p]) return @"[File does not exist]";
    NSData* d = [NSData dataWithContentsOfFile:p];
    if (!d || d.length == 0) return @"[File is empty]";
    if (d.length > m) d = [d subdataWithRange:NSMakeRange(d.length - m, m)];
    NSString* s = [[NSString alloc] initWithData:d encoding:NSUTF8StringEncoding];
    if (!s) s = [[NSString alloc] initWithData:d encoding:NSISOLatin1StringEncoding];
    return s ?: @"[Unable to decode]";
}

- (void)onShowLogs {
    NSString* docs = [NSSearchPathForDirectoriesInDomains(NSDocumentDirectory, NSUserDomainMask, YES) firstObject];
    NSString* cr = [self readTailOfFile:[docs stringByAppendingPathComponent:@"crash_report.txt"] maxBytes:8000];
    NSString* se = [self readTailOfFile:[docs stringByAppendingPathComponent:@"errlog.txt"] maxBytes:3000];
    NSString* lg = [self readTailOfFile:[docs stringByAppendingPathComponent:@"log.txt"] maxBytes:3000];
    NSString* fl = [NSString stringWithFormat:@"=== CRASH_REPORT.TXT ===\n%@\n\n=== ERRLOG.TXT ===\n%@\n\n=== LOG.TXT ===\n%@\n", cr, se, lg];
    UIAlertController* al = [UIAlertController alertControllerWithTitle:@"Diagnostic & Crash Logs" message:fl preferredStyle:UIAlertControllerStyleAlert];
    [al addAction:[UIAlertAction actionWithTitle:@"COPY LOG" style:UIAlertActionStyleDefault handler:^(UIAlertAction* a){
        [UIPasteboard generalPasteboard].string = fl;
    }]];
    [al addAction:[UIAlertAction actionWithTitle:@"CLEAR CRASH" style:UIAlertActionStyleDestructive handler:^(UIAlertAction* a){
        [[NSFileManager defaultManager] removeItemAtPath:[docs stringByAppendingPathComponent:@"crash_report.txt"] error:nil];
    }]];
    [al addAction:[UIAlertAction actionWithTitle:@"CLOSE" style:UIAlertActionStyleCancel handler:nil]];
    [self presentViewController:al animated:YES completion:nil];
}

- (void)glkView:(GLKView*)view drawInRect:(CGRect)rect {
    [EAGLContext setCurrentContext:self.context];
    if (!_engineInitialized) {
        int physW = (int)view.drawableWidth;
        int physH = (int)view.drawableHeight;
        if (physW <= 0 || physH <= 0) {
            CGFloat scale = view.contentScaleFactor;
            physW = (int)(view.bounds.size.width * scale + 0.5);
            physH = (int)(view.bounds.size.height * scale + 0.5);
        }
        // Wait until the view has rotated to landscape dimensions before initializing the engine
        if (physW > physH && physH > 0) {
            _engineInitialized = true;
            Java_com_worldonline_client_NativeLib_init(nullptr, nullptr, nullptr, physW, physH);
        }
        return;
    }
    Java_com_worldonline_client_NativeLib_render(nullptr, nullptr);

    // Power saver (EterLib/GrpMobilePerf.h): 30 fps while nobody touches the screen, 60 otherwise.
    {
        const int targetFps = Java_com_worldonline_client_NativeLib_getTargetFps(nullptr, nullptr);
        if (targetFps >= 10 && targetFps <= 120 && targetFps != (int)self.preferredFramesPerSecond)
            self.preferredFramesPerSecond = targetFps;

        // the phone's heat, every 2 s: nominal 0, fair 1, serious 3, critical 4 (Android thermal status scale)
        static NSTimeInterval s_nextThermalCheck = 0.0;
        const NSTimeInterval now = [NSProcessInfo processInfo].systemUptime;
        if (now >= s_nextThermalCheck) {
            s_nextThermalCheck = now + 2.0;
            int status = 0;
            switch ([NSProcessInfo processInfo].thermalState) {
                case NSProcessInfoThermalStateFair:     status = 1; break;
                case NSProcessInfoThermalStateSerious:  status = 3; break;
                case NSProcessInfoThermalStateCritical: status = 4; break;
                default:                                status = 0; break;
            }
            Java_com_worldonline_client_NativeLib_setThermalState(nullptr, nullptr, status, -1.0f);
        }
    }

    static int s_renderedFrames = 0;
    if (s_renderedFrames < 5) {
        ++s_renderedFrames;
        if (s_renderedFrames == 5) {
            NSString* docs = [NSSearchPathForDirectoriesInDomains(NSDocumentDirectory, NSUserDomainMask, YES) firstObject];
            [[NSFileManager defaultManager] removeItemAtPath:[docs stringByAppendingPathComponent:@"launch_guard.txt"] error:nil];
        }
    }
}

- (int)slotForTouch:(UITouch*)touch allocate:(bool)alloc {
    for (int i = 0; i < 4; ++i) {
        if (_touchSlots[i] == touch) return i;
    }
    if (alloc) {
        for (int i = 0; i < 4; ++i) {
            if (_touchSlots[i] == nil) {
                _touchSlots[i] = touch;
                return i;
            }
        }
    }
    return 0;
}

- (int)activeTouchCount {
    int c = 0;
    for (int i = 0; i < 4; ++i) if (_touchSlots[i] != nil) ++c;
    return c;
}

- (void)touchesBegan:(NSSet<UITouch*>*)touches withEvent:(UIEvent*)event {
    CGFloat scale = self.view.contentScaleFactor;
    for (UITouch* t in touches) {
        int prevCount = [self activeTouchCount];
        int pid = [self slotForTouch:t allocate:true];
        CGPoint pt = [t locationInView:self.view];
        int action = (prevCount == 0) ? 0 : 5;
        Java_com_worldonline_client_NativeLib_multiTouchEvent(nullptr, nullptr, pid, action, (float)(pt.x * scale), (float)(pt.y * scale));
    }
}

- (void)touchesMoved:(NSSet<UITouch*>*)touches withEvent:(UIEvent*)event {
    CGFloat scale = self.view.contentScaleFactor;
    for (UITouch* t in touches) {
        int pid = [self slotForTouch:t allocate:false];
        CGPoint pt = [t locationInView:self.view];
        Java_com_worldonline_client_NativeLib_multiTouchEvent(nullptr, nullptr, pid, 2, (float)(pt.x * scale), (float)(pt.y * scale));
    }
}

- (void)touchesEnded:(NSSet<UITouch*>*)touches withEvent:(UIEvent*)event {
    CGFloat scale = self.view.contentScaleFactor;
    for (UITouch* t in touches) {
        int pid = [self slotForTouch:t allocate:false];
        _touchSlots[pid] = nil;
        int remCount = [self activeTouchCount];
        CGPoint pt = [t locationInView:self.view];
        int action = (remCount == 0) ? 1 : 6;
        Java_com_worldonline_client_NativeLib_multiTouchEvent(nullptr, nullptr, pid, action, (float)(pt.x * scale), (float)(pt.y * scale));
    }
}

- (void)touchesCancelled:(NSSet<UITouch*>*)touches withEvent:(UIEvent*)event {
    for (int i = 0; i < 4; ++i) _touchSlots[i] = nil;
    Java_com_worldonline_client_NativeLib_multiTouchEvent(nullptr, nullptr, 0, 3, 0.0f, 0.0f);
}

- (BOOL)textField:(UITextField*)textField shouldChangeCharactersInRange:(NSRange)range replacementString:(NSString*)string {
    if (string.length == 0 && range.length > 0) {
        for (NSUInteger i = 0; i < range.length; ++i) {
            Java_com_worldonline_client_NativeLib_keyEvent(nullptr, nullptr, 67, 8);
        }
        if (textField.text.length < 16) {
            textField.text = @"                                                                ";
        }
        return NO;
    }
    for (NSUInteger i = 0; i < string.length; ++i) {
        unichar ch = [string characterAtIndex:i];
        Java_com_worldonline_client_NativeLib_keyEvent(nullptr, nullptr, 0, (int)ch);
    }
    return NO;
}

- (BOOL)textFieldShouldReturn:(UITextField*)textField {
    Java_com_worldonline_client_NativeLib_keyEvent(nullptr, nullptr, 66, 13);
    [textField resignFirstResponder];
    return YES;
}
@end

// ============================================================================
// Self-Contained iOS Bundle Asset Sync + Safe-Mode Crash & Syserr Inspector
// ============================================================================
static void WorldOnlineExcludeFromBackup(NSString* path) {
    if (!path) return;
    NSURL* url = [NSURL fileURLWithPath:path];
    if (url) {
        [url setResourceValue:@YES forKey:NSURLIsExcludedFromBackupKey error:nil];
    }
}

static void WorldOnlineCopyDirectoryRecursive(NSFileManager* fm, NSString* srcDir, NSString* dstDir) {
    NSDictionary* dstAttrs = [fm attributesOfItemAtPath:dstDir error:nil];
    if (dstAttrs && [dstAttrs[NSFileType] isEqualToString:NSFileTypeSymbolicLink]) {
        [fm removeItemAtPath:dstDir error:nil];
    }
    [fm createDirectoryAtPath:dstDir withIntermediateDirectories:YES attributes:nil error:nil];
    WorldOnlineExcludeFromBackup(dstDir);

    NSArray<NSString*>* children = [fm contentsOfDirectoryAtPath:srcDir error:nil];
    for (NSString* child in children) {
        if ([child hasPrefix:@"."]) continue;
        NSString* cSrc = [srcDir stringByAppendingPathComponent:child];
        NSString* cDst = [dstDir stringByAppendingPathComponent:child];
        BOOL isDir = NO;
        [fm fileExistsAtPath:cSrc isDirectory:&isDir];
        if (isDir) {
            WorldOnlineCopyDirectoryRecursive(fm, cSrc, cDst);
        } else {
            NSDictionary* cDstAttrs = [fm attributesOfItemAtPath:cDst error:nil];
            if (cDstAttrs && [cDstAttrs[NSFileType] isEqualToString:NSFileTypeSymbolicLink]) {
                [fm removeItemAtPath:cDst error:nil];
                cDstAttrs = nil;
            }
            NSDictionary* cSrcAttrs = [fm attributesOfItemAtPath:cSrc error:nil];
            if (!cDstAttrs || [cDstAttrs fileSize] != [cSrcAttrs fileSize]) {
                [fm removeItemAtPath:cDst error:nil];
                [fm copyItemAtPath:cSrc toPath:cDst error:nil];
                WorldOnlineExcludeFromBackup(cDst);
            }
        }
    }
}

static void WorldOnlineSyncBundledAssetsToDocuments() {
    NSFileManager* fm = [NSFileManager defaultManager];
    NSString* docs = [NSSearchPathForDirectoriesInDomains(NSDocumentDirectory, NSUserDomainMask, YES) firstObject];
    if (!docs) return;
    WorldOnlineExcludeFromBackup(docs);

    // 1. Ensure writable runtime directories are real directories (never symlinks)
    NSArray<NSString*>* writableDirs = @[@"UserData", @"UserData/environment", @"shop", @"temp", @"upload", @"mark", @"lib", @"pack", @"bgm"];
    for (NSString* dir in writableDirs) {
        NSString* subPath = [docs stringByAppendingPathComponent:dir];
        NSDictionary* attrs = [fm attributesOfItemAtPath:subPath error:nil];
        if (attrs && [attrs[NSFileType] isEqualToString:NSFileTypeSymbolicLink]) {
            [fm removeItemAtPath:subPath error:nil];
        }
        BOOL isDir = NO;
        if (![fm fileExistsAtPath:subPath isDirectory:&isDir] || !isDir) {
            [fm removeItemAtPath:subPath error:nil];
            [fm createDirectoryAtPath:subPath withIntermediateDirectories:YES attributes:nil error:nil];
        }
        WorldOnlineExcludeFromBackup(subPath);
    }

    NSString* bundleAssetsDir = [[[NSBundle mainBundle] resourcePath] stringByAppendingPathComponent:@"GameAssets"];
    BOOL hasBundleAssets = NO;
    if (![fm fileExistsAtPath:bundleAssetsDir isDirectory:&hasBundleAssets] || !hasBundleAssets) {
        return;
    }

    NSArray<NSString*>* items = [fm contentsOfDirectoryAtPath:bundleAssetsDir error:nil];
    for (NSString* item in items) {
        if ([item hasPrefix:@"."]) continue;
        NSString* srcPath = [bundleAssetsDir stringByAppendingPathComponent:item];
        NSString* dstPath = [docs stringByAppendingPathComponent:item];
        NSString* lowerItem = [item lowercaseString];

        // "pack": keep Documents/pack as a REAL directory and symlink each individual .MT009/.MT010 file inside it
        if ([lowerItem isEqualToString:@"pack"]) {
            NSArray<NSString*>* packFiles = [fm contentsOfDirectoryAtPath:srcPath error:nil];
            for (NSString* pf in packFiles) {
                if ([pf hasPrefix:@"."]) continue;
                NSString* pSrc = [srcPath stringByAppendingPathComponent:pf];
                NSString* pDst = [dstPath stringByAppendingPathComponent:pf];
                [fm removeItemAtPath:pDst error:nil];
                [fm createSymbolicLinkAtPath:pDst withDestinationPath:pSrc error:nil];
            }
            continue;
        }

        // "lib", "mark", "bgm": copy as real writable directories/files into Documents (~3 MB total)
        BOOL isDir = NO;
        [fm fileExistsAtPath:srcPath isDirectory:&isDir];
        if (isDir) {
            WorldOnlineCopyDirectoryRecursive(fm, srcPath, dstPath);
            continue;
        }

        // Root files (locale.cfg, mouse.cfg, speedtree_cache.bin, .txt tables): copy as real writable files
        NSDictionary* dstAttrs = [fm attributesOfItemAtPath:dstPath error:nil];
        if (dstAttrs && [dstAttrs[NSFileType] isEqualToString:NSFileTypeSymbolicLink]) {
            [fm removeItemAtPath:dstPath error:nil];
            dstAttrs = nil;
        }
        NSDictionary* srcAttrs = [fm attributesOfItemAtPath:srcPath error:nil];
        if (!dstAttrs || [dstAttrs fileSize] != [srcAttrs fileSize]) {
            [fm removeItemAtPath:dstPath error:nil];
            [fm copyItemAtPath:srcPath toPath:dstPath error:nil];
            WorldOnlineExcludeFromBackup(dstPath);
        }
    }
}

@interface WorldOnlineBootViewController : UIViewController
@property (nonatomic, strong) UILabel* statusLabel;
@end

@implementation WorldOnlineBootViewController

- (void)viewDidLoad {
    [super viewDidLoad];
    self.view.backgroundColor = [UIColor colorWithRed:0.043f green:0.059f blue:0.090f alpha:1.0f];

    self.statusLabel = [[UILabel alloc] init];
    self.statusLabel.text = @"جاري تشغيل World Online...";
    self.statusLabel.textColor = [UIColor colorWithRed:1.0f green:0.835f blue:0.31f alpha:1.0f];
    self.statusLabel.font = [UIFont boldSystemFontOfSize:16.0f];
    self.statusLabel.textAlignment = NSTextAlignmentCenter;
    self.statusLabel.translatesAutoresizingMaskIntoConstraints = NO;
    [self.view addSubview:self.statusLabel];

    [NSLayoutConstraint activateConstraints:@[
        [self.statusLabel.centerXAnchor constraintEqualToAnchor:self.view.centerXAnchor],
        [self.statusLabel.centerYAnchor constraintEqualToAnchor:self.view.centerYAnchor]
    ]];
}

- (void)viewDidAppear:(BOOL)animated {
    [super viewDidAppear:animated];
    static BOOL s_bootStarted = NO;
    if (s_bootStarted) return;
    s_bootStarted = YES;

    NSString* docs = [NSSearchPathForDirectoriesInDomains(NSDocumentDirectory, NSUserDomainMask, YES) firstObject];
    NSFileManager* fm = [NSFileManager defaultManager];
    NSString* crashPath = [docs stringByAppendingPathComponent:@"crash_report.txt"];
    NSString* guardPath = [docs stringByAppendingPathComponent:@"launch_guard.txt"];

    if ([fm fileExistsAtPath:crashPath]) {
        [fm removeItemAtPath:crashPath error:nil];
    }
    if ([fm fileExistsAtPath:guardPath]) {
        [fm removeItemAtPath:guardPath error:nil];
    }

    [self startAsyncAssetPrepareAndLaunch];
}

- (NSString*)readTailOfFile:(NSString*)p maxBytes:(NSUInteger)m {
    NSFileManager* fm = [NSFileManager defaultManager];
    if (![fm fileExistsAtPath:p]) return @"[File does not exist]";
    NSData* d = [NSData dataWithContentsOfFile:p];
    if (!d || d.length == 0) return @"[File is empty]";
    if (d.length > m) d = [d subdataWithRange:NSMakeRange(d.length - m, m)];
    NSString* s = [[NSString alloc] initWithData:d encoding:NSUTF8StringEncoding];
    if (!s) s = [[NSString alloc] initWithData:d encoding:NSISOLatin1StringEncoding];
    return s ?: @"[Unable to decode]";
}

- (void)showDiagnosticAlertWithDocs:(NSString*)docs {
    NSString* bundleAssetsDir = [[[NSBundle mainBundle] resourcePath] stringByAppendingPathComponent:@"GameAssets"];
    NSArray* bundledItems = [[NSFileManager defaultManager] contentsOfDirectoryAtPath:bundleAssetsDir error:nil];
    NSArray* packItems = [[NSFileManager defaultManager] contentsOfDirectoryAtPath:[docs stringByAppendingPathComponent:@"pack"] error:nil];
    NSArray* libItems = [[NSFileManager defaultManager] contentsOfDirectoryAtPath:[docs stringByAppendingPathComponent:@"lib"] error:nil];

    NSString* cr = [self readTailOfFile:[docs stringByAppendingPathComponent:@"crash_report.txt"] maxBytes:6000];
    NSString* se = [self readTailOfFile:[docs stringByAppendingPathComponent:@"errlog.txt"] maxBytes:4000];
    NSString* lg = [self readTailOfFile:[docs stringByAppendingPathComponent:@"log.txt"] maxBytes:3000];

    NSString* fullReport = [NSString stringWithFormat:
        @"GameAssets: %lu | pack: %lu | lib: %lu\n\n=== CRASH_REPORT.TXT ===\n%@\n\n=== ERRLOG.TXT ===\n%@\n\n=== LOG.TXT ===\n%@",
        (unsigned long)(bundledItems ? bundledItems.count : 0),
        (unsigned long)(packItems ? packItems.count : 0),
        (unsigned long)(libItems ? libItems.count : 0),
        cr, se, lg];

    UIAlertController* al = [UIAlertController alertControllerWithTitle:@"Startup Diagnostic Logs"
                                                                message:fullReport
                                                         preferredStyle:UIAlertControllerStyleAlert];
    [al addAction:[UIAlertAction actionWithTitle:@"COPY LOGS" style:UIAlertActionStyleDefault handler:^(UIAlertAction* a) {
        [UIPasteboard generalPasteboard].string = fullReport;
        [[NSFileManager defaultManager] removeItemAtPath:[docs stringByAppendingPathComponent:@"crash_report.txt"] error:nil];
        [[NSFileManager defaultManager] removeItemAtPath:[docs stringByAppendingPathComponent:@"launch_guard.txt"] error:nil];
        [self startAsyncAssetPrepareAndLaunch];
    }]];
    [al addAction:[UIAlertAction actionWithTitle:@"CLEAR & LAUNCH GAME" style:UIAlertActionStyleDestructive handler:^(UIAlertAction* a) {
        [[NSFileManager defaultManager] removeItemAtPath:[docs stringByAppendingPathComponent:@"crash_report.txt"] error:nil];
        [[NSFileManager defaultManager] removeItemAtPath:[docs stringByAppendingPathComponent:@"launch_guard.txt"] error:nil];
        [self startAsyncAssetPrepareAndLaunch];
    }]];
    [self presentViewController:al animated:YES completion:nil];
}

- (void)startAsyncAssetPrepareAndLaunch {
    dispatch_async(dispatch_get_global_queue(DISPATCH_QUEUE_PRIORITY_HIGH, 0), ^{
        WorldOnlineSyncBundledAssetsToDocuments();
        NSString* docs = [NSSearchPathForDirectoriesInDomains(NSDocumentDirectory, NSUserDomainMask, YES) firstObject];
        chdir([docs UTF8String]);
        setenv("WORLDONLINE_IOS_DOCS_DIR", [docs UTF8String], 1);
        setenv("PYTHONDONTWRITEBYTECODE", "1", 1);

        NSArray* packItems = [[NSFileManager defaultManager] contentsOfDirectoryAtPath:[docs stringByAppendingPathComponent:@"pack"] error:nil];
        dispatch_async(dispatch_get_main_queue(), ^{
            if (!packItems || packItems.count == 0) {
                [self showDiagnosticAlertWithDocs:docs];
                return;
            }
            [@"launching" writeToFile:[docs stringByAppendingPathComponent:@"launch_guard.txt"]
                           atomically:YES
                             encoding:NSUTF8StringEncoding
                                error:nil];
            UIWindow* w = [UIApplication sharedApplication].delegate.window ?: [UIApplication sharedApplication].windows.firstObject;
            w.rootViewController = [[WorldOnlineIOSViewController alloc] init];
            [w makeKeyAndVisible];
        });
    });
}

- (UIInterfaceOrientationMask)supportedInterfaceOrientations { return UIInterfaceOrientationMaskLandscape; }
- (BOOL)prefersStatusBarHidden { return YES; }
@end

@interface WorldOnlineAppDelegate : UIResponder <UIApplicationDelegate>
@property (nonatomic, strong) UIWindow* window;
@end

@implementation WorldOnlineAppDelegate
- (BOOL)application:(UIApplication*)application didFinishLaunchingWithOptions:(NSDictionary*)launchOptions {
    [UIApplication sharedApplication].idleTimerDisabled = YES;
    AVAudioSession* session = [AVAudioSession sharedInstance];
    [session setCategory:AVAudioSessionCategoryAmbient error:nil];
    [session setActive:YES error:nil];

    NSString* docs = [NSSearchPathForDirectoriesInDomains(NSDocumentDirectory, NSUserDomainMask, YES) firstObject];
    chdir([docs UTF8String]);
    setenv("WORLDONLINE_IOS_DOCS_DIR", [docs UTF8String], 1);
    setenv("PYTHONDONTWRITEBYTECODE", "1", 1);

    self.window = [[UIWindow alloc] initWithFrame:[UIScreen mainScreen].bounds];
    self.window.rootViewController = [[WorldOnlineBootViewController alloc] init];
    [self.window makeKeyAndVisible];
    return YES;
}

- (UIInterfaceOrientationMask)application:(UIApplication*)application supportedInterfaceOrientationsForWindow:(UIWindow*)window {
    return UIInterfaceOrientationMaskLandscape;
}
@end

int main(int argc, char* argv[]) {
    @autoreleasepool {
        return UIApplicationMain(argc, argv, nil, NSStringFromClass([WorldOnlineAppDelegate class]));
    }
}
#endif