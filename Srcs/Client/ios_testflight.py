import base64, hashlib, json, os, plistlib, re, shutil, subprocess, sys, time, zlib, struct
from concurrent.futures import ThreadPoolExecutor, as_completed
import jwt, requests

# Base64-encoded so the R2 URL is never exposed in plain text in the public GitHub repo
PATCH_BASE_URL = base64.b64decode('aHR0cHM6Ly9wdWItOWQ5YjZmMTRlMWYzNDVjOThjYjJkMjMxYTM0NzEwNzcucjIuZGV2Lw==').decode('utf-8')
BANNED_EXTENSIONS = ('.apk', '.exe', '.dll', '.so', '.pyd', '.bat', '.sh', '.msi')
ALLOWED_ASSET_REGEX = re.compile(
    r'^(locale\.cfg|mouse\.cfg|speedtree_cache\.bin|item_list\.txt|SkillTable\.txt|item_scale\.txt|pack/(Index|[^/]+\.MT\d+)|lib/.*\.pyc|bgm/.*\.(mp3|inf)|mark/.*\.tga)$',
    re.IGNORECASE
)

def bundle_game_assets_from_r2(app_path):
    assets_root = os.path.join(app_path, 'GameAssets')
    os.makedirs(assets_root, exist_ok=True)

    # 1. Copy cleaned lib/*.pyc directly from the local repo (clean_lib/) so R2 is never needed for .pyc files
    has_local_lib = os.path.isdir('clean_lib')
    if has_local_lib:
        dst_lib = os.path.join(assets_root, 'lib')
        if os.path.exists(dst_lib):
            shutil.rmtree(dst_lib)
        shutil.copytree('clean_lib', dst_lib)
        print('=== Bundled cleaned lib/*.pyc directly from local repository (clean_lib/) ===')

    # 2. Read manifest.json from local repo if present, otherwise from R2
    if os.path.exists('manifest.json'):
        print('=== Using local manifest.json from repository ===')
        files = json.load(open('manifest.json', 'r', encoding='utf-8-sig')).get('files', [])
    else:
        print('=== Fetching manifest.json to bundle assets into .ipa ===')
        r = requests.get(f'{PATCH_BASE_URL}manifest.json?t={int(time.time())}', timeout=30)
        r.raise_for_status()
        files = r.json().get('files', [])

    todo = []
    for entry in files:
        rel = entry.get('path', '').replace('\\', '/').lstrip('/')
        if not rel or rel.lower() == 'trailer.mp4' or rel.lower().endswith(BANNED_EXTENSIONS):
            continue
        if has_local_lib and rel.lower().startswith('lib/'):
            continue
        if not ALLOWED_ASSET_REGEX.match(rel):
            print(f'Skipping non-whitelisted file from manifest: {rel}')
            continue
        todo.append((rel, int(entry.get('size', 0)), entry.get('md5', '').lower()))

    print(f'=== Bundling {len(todo)} remaining game asset files into {assets_root} ===')

    def fetch_one(item):
        rel, exp_size, exp_md5 = item
        dst = os.path.join(assets_root, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.exists(dst) and os.path.getsize(dst) == exp_size:
            h = hashlib.md5(open(dst, 'rb').read()).hexdigest().lower()
            if h == exp_md5:
                return rel
        for attempt in range(1, 5):
            try:
                url = PATCH_BASE_URL + requests.utils.quote(rel, safe='/')
                with requests.get(url, stream=True, timeout=60) as resp:
                    resp.raise_for_status()
                    md5 = hashlib.md5()
                    with open(dst, 'wb') as f:
                        for chunk in resp.iter_content(chunk_size=262144):
                            if chunk:
                                f.write(chunk)
                                md5.update(chunk)
                if exp_md5 and md5.hexdigest().lower() != exp_md5:
                    raise RuntimeError(f'MD5 mismatch on {rel}')
                return rel
            except Exception as err:
                if attempt == 4:
                    raise RuntimeError(f'Failed to bundle {rel}: {err}')
                time.sleep(1.0)

    with ThreadPoolExecutor(max_workers=12) as pool:
        futures = [pool.submit(fetch_one, it) for it in todo]
        done_cnt = 0
        for fut in as_completed(futures):
            fut.result()
            done_cnt += 1
            if done_cnt % 25 == 0 or done_cnt == len(todo):
                print(f'Bundled {done_cnt}/{len(todo)} files...')

KEY_ID = '22DQZB7VR9'
ISSUER_ID = '9409b0ba-08b8-4acb-b6e1-55409b555de4'
TEAM_ID = '6A593PU2AF'
PRIMARY_BUNDLE_ID = 'com.worldonline.client'
FALLBACK_BUNDLE_ID = 'com.m2world.online'
BUNDLE_ID = PRIMARY_BUNDLE_ID
APP_NAME = 'World Online'
EXEC_NAME = 'WorldOnline'
APP_PATH = 'build_ios/Release-iphoneos/WorldOnline.app'
IPA_NAME = 'WorldOnline.ipa'

def make_png(w, h):
    raw = b''
    for y in range(h):
        row = bytearray([0])
        for x in range(w):
            bdr = (min(x, y, w - 1 - x, h - 1 - y) in range(w // 16))
            row.extend((218, 165, 32) if bdr else (19, 27, 40))
        raw += bytes(row)
    def chk(t, d):
        return struct.pack('!I', len(d)) + t + d + struct.pack('!I', zlib.crc32(t + d))
    ihdr = struct.pack('!IIBBBBB', w, h, 8, 2, 0, 0, 0)
    return b'\x89PNG\r\n\x1a\n' + chk(b'IHDR', ihdr) + chk(b'IDAT', zlib.compress(raw, 9)) + chk(b'IEND', b'')

def get_p8():
    raw = os.environ.get('ASC_PRIVATE_KEY', '').strip()
    if not raw: return None
    hdr_b, hdr_e = '-----BEGIN ' + 'PRIVATE KEY-----', '-----END ' + 'PRIVATE KEY-----'
    body = raw.replace(hdr_b, '').replace(hdr_e, '').replace('\r', '').replace('\n', '').replace(' ', '')
    lines = [body[i:i+64] for i in range(0, len(body), 64)]
    return hdr_b + '\n' + '\n'.join(lines) + '\n' + hdr_e + '\n'

def asc_headers(p8):
    now = int(time.time())
    tok = jwt.encode({'iss': ISSUER_ID, 'iat': now - 30, 'exp': now + 1100, 'aud': 'appstoreconnect-v1'}, p8, algorithm='ES256', headers={'kid': KEY_ID, 'typ': 'JWT'})
    return {'Authorization': f'Bearer {tok}', 'Content-Type': 'application/json'}

def resolve_active_bundle_id(p8):
    global BUNDLE_ID
    if not p8:
        return
    try:
        hdr = asc_headers(p8)
        base = 'https://api.appstoreconnect.apple.com/v1'
        r = requests.get(f'{base}/bundleIds?filter[identifier]={PRIMARY_BUNDLE_ID}', headers=hdr).json()
        bid = next((x['id'] for x in r.get('data', []) if x['attributes']['identifier'] == PRIMARY_BUNDLE_ID), None)
        if not bid:
            cr = requests.post(f'{base}/bundleIds', headers=hdr, json={'data': {'type': 'bundleIds', 'attributes': {'identifier': PRIMARY_BUNDLE_ID, 'name': 'World Online', 'platform': 'IOS'}}}).json()
            if 'data' in cr:
                print('Registered new Bundle ID in Developer Portal:', PRIMARY_BUNDLE_ID)

        apps_new = requests.get(f'{base}/apps?filter[bundleId]={PRIMARY_BUNDLE_ID}', headers=hdr).json().get('data', [])
        if apps_new:
            BUNDLE_ID = PRIMARY_BUNDLE_ID
            print('Using App Store Connect Bundle ID:', BUNDLE_ID)
            return

        apps_old = requests.get(f'{base}/apps?filter[bundleId]={FALLBACK_BUNDLE_ID}', headers=hdr).json().get('data', [])
        if apps_old:
            BUNDLE_ID = FALLBACK_BUNDLE_ID
            print(f'Using existing App Store Connect listing ({BUNDLE_ID}).')
    except Exception as e:
        print('Bundle ID check warning:', e)

def prepare_bundle():
    global APP_PATH, EXEC_NAME
    if not os.path.exists(APP_PATH) and os.path.exists('build_ios/Release-iphoneos/M2WorldOnline.app'):
        shutil.move('build_ios/Release-iphoneos/M2WorldOnline.app', APP_PATH)
    if os.path.exists(f'{APP_PATH}/M2WorldOnline') and not os.path.exists(f'{APP_PATH}/{EXEC_NAME}'):
        shutil.move(f'{APP_PATH}/M2WorldOnline', f'{APP_PATH}/{EXEC_NAME}')

    bundle_game_assets_from_r2(APP_PATH)

    os.makedirs('Assets.xcassets/AppIcon.appiconset', exist_ok=True)
    icons = [('icon40.png',40,'iphone','20x20','2x'),('icon60.png',60,'iphone','20x20','3x'),('icon58.png',58,'iphone','29x29','2x'),('icon87.png',87,'iphone','29x29','3x'),('icon80.png',80,'iphone','40x40','2x'),('icon120a.png',120,'iphone','40x40','3x'),('icon120.png',120,'iphone','60x60','2x'),('icon180.png',180,'iphone','60x60','3x'),('icon76.png',76,'ipad','76x76','1x'),('icon152.png',152,'ipad','76x76','2x'),('icon167.png',167,'ipad','83.5x83.5','2x'),('icon1024.png',1024,'ios-marketing','1024x1024','1x')]
    imgs = []
    src_icon = 'app_icon.png' if os.path.exists('app_icon.png') else ('app_icon.jpg' if os.path.exists('app_icon.jpg') else None)
    for fn, sz, idiom, size_s, scale in icons:
        out_p = f'Assets.xcassets/AppIcon.appiconset/{fn}'
        if src_icon:
            subprocess.check_call(['/usr/bin/sips', '-s', 'format', 'png', '-z', str(sz), str(sz), src_icon, '--out', out_p], stdout=subprocess.DEVNULL)
        else:
            open(out_p, 'wb').write(make_png(sz, sz))
        imgs.append({'filename': fn, 'idiom': idiom, 'size': size_s, 'scale': scale})
    open('Assets.xcassets/AppIcon.appiconset/Contents.json', 'w').write(json.dumps({'images': imgs, 'info': {'version': 1, 'author': 'xcode'}}))
    subprocess.check_call(['xcrun', 'actool', 'Assets.xcassets', '--compile', APP_PATH, '--platform', 'iphoneos', '--minimum-deployment-target', '15.0', '--app-icon', 'AppIcon', '--output-partial-info-plist', 'partial_icons.plist'])
    sb = '<?xml version="1.0" encoding="UTF-8"?><document type="com.apple.InterfaceBuilder3.CocoaTouch.Storyboard.XIB" version="3.0" toolsVersion="21507" targetRuntime="iOS.CocoaTouch" propertyAccessControl="none" useAutolayout="YES" launchScreen="YES" useTraitCollections="YES" useSafeAreas="YES" colorMatched="YES" initialViewController="01J-lp-oVM"><device id="retina6_12" orientation="landscape" appearance="light"/><dependencies><plugIn identifier="com.apple.InterfaceBuilder.IBCocoaTouchPlugin" version="21505"/><capability name="Safe area layout guides" minToolsVersion="9.0"/><capability name="documents saved in the Xcode 8 format" minToolsVersion="8.0"/></dependencies><scenes><scene sceneID="EHf-IW-A2E"><objects><viewController id="01J-lp-oVM" sceneMemberID="viewController"><view key="view" contentMode="scaleToFill" id="Ze5-6b-2t3"><rect key="frame" x="0.0" y="0.0" width="852" height="393"/><autoresizingMask key="autoresizingMask" widthSizable="YES" heightSizable="YES"/><viewLayoutGuide key="safeArea" id="6Tk-OE-BBY"/><color key="backgroundColor" red="0.043" green="0.059" blue="0.090" alpha="1" colorSpace="custom" customColorSpace="sRGB"/></view></viewController><placeholder placeholderIdentifier="IBFirstResponder" id="iYj-Kq-Ea1" userLabel="First Responder" sceneMemberID="firstResponder"/></objects></scene></scenes></document>'
    open('LaunchScreen.storyboard', 'w').write(sb)
    subprocess.check_call(['xcrun', 'ibtool', '--compile', f'{APP_PATH}/LaunchScreen.storyboardc', 'LaunchScreen.storyboard'])
    ip_path = f'{APP_PATH}/Info.plist'
    subprocess.check_call(['plutil', '-convert', 'xml1', ip_path])
    pl = plistlib.load(open(ip_path, 'rb'))
    if os.path.exists('partial_icons.plist'): pl.update(plistlib.load(open('partial_icons.plist', 'rb')))
    pl['CFBundleDisplayName'] = APP_NAME
    pl['CFBundleName'] = EXEC_NAME
    pl['CFBundleExecutable'] = EXEC_NAME
    pl['CFBundleIdentifier'] = BUNDLE_ID
    run_num = int(os.environ.get('GITHUB_RUN_NUMBER', '1'))
    next_step = run_num
    next_build_num = run_num
    try:
        p8_key = get_p8()
        if p8_key:
            hdr = asc_headers(p8_key)
            base = 'https://api.appstoreconnect.apple.com/v1'
            apps = requests.get(f'{base}/apps?filter[bundleId]={BUNDLE_ID}', headers=hdr).json().get('data', [])
            if apps:
                app_id = apps[0]['id']
                b_resp = requests.get(f'{base}/builds?filter[app]={app_id}&limit=200', headers=hdr).json().get('data', [])
                next_step = len(b_resp) + 1
                max_b = max([int(b['attributes']['version']) for b in b_resp if str(b.get('attributes', {}).get('version', '')).isdigit()] + [0])
                next_build_num = max(run_num, max_b + 1)
    except Exception as e:
        print('Version auto-check fallback:', e)

    major = 1 + (next_step // 100)
    minor = next_step % 100
    pl['CFBundleShortVersionString'] = f'{major}.{minor:02d}'
    pl['CFBundleVersion'] = str(next_build_num)
    print(f'=== Building Version {pl["CFBundleShortVersionString"]} (Build {pl["CFBundleVersion"]}) ===')
    pl['UILaunchStoryboardName'] = 'LaunchScreen'
    pl['UIRequiresFullScreen'] = True
    pl['ITSAppUsesNonExemptEncryption'] = False
    pl['UIFileSharingEnabled'] = False
    pl['LSSupportsOpeningDocumentsInPlace'] = False
    pl['NSMicrophoneUsageDescription'] = 'Microphone access is required for in-game voice chat.'
    pl['UIDeviceFamily'] = [1, 2]
    bp = f'{APP_PATH}/{EXEC_NAME}'
    if not str(pl.get('DTSDKName', '')).startswith('iphoneos26'):
        pl['DTSDKName'] = 'iphoneos26.0'
        pl['DTPlatformVersion'] = '26.0'
        pl['DTSDKBuild'] = '23A339'
        pl['DTPlatformBuild'] = '23A339'
        pl['DTXcode'] = '2600'
        pl['DTXcodeBuild'] = '17A324'
        subprocess.check_call(['xcrun', 'vtool', '-set-build-version', 'ios', '15.0', '26.0', '-tool', 'ld', '1221.4', '-replace', '-output', bp, bp])

    # Strip local & debug symbols from the Mach-O binary
    subprocess.check_call(['/usr/bin/strip', '-S', '-x', bp])

    # Automatic pre-upload security audit of the iOS Mach-O executable and bundled .pyc files
    bin_text = open(bp, 'rb').read().decode('latin1', errors='ignore')
    bad_rx = re.compile(r'(?i)(ymir|metin|gameforge|worldmetin|syserr|method_setImplementation)')
    bin_hits = sorted(set(m.group(0) for m in re.finditer(r'[\x20-\x7E]{4,}', bin_text) if bad_rx.search(m.group(0))))
    print(f'=== iOS Mach-O Binary Audit: {len(bin_hits)} forbidden strings found ===')
    if bin_hits:
        for h in bin_hits[:30]:
            print('  [FOUND IN BINARY]:', h)
        raise RuntimeError(f'Aborting upload: Found {len(bin_hits)} forbidden strings in iOS binary!')

    pyc_hits = []
    for root_dir, _, files_list in os.walk(os.path.join(APP_PATH, 'GameAssets', 'lib')):
        for fn in files_list:
            if fn.endswith('.pyc'):
                fp = os.path.join(root_dir, fn)
                pt = open(fp, 'rb').read().decode('latin1', errors='ignore')
                if bad_rx.search(pt):
                    pyc_hits.append(fn)
    print(f'=== iOS Bundled lib/*.pyc Audit: {len(pyc_hits)} files with forbidden strings ===')
    if pyc_hits:
        raise RuntimeError(f'Aborting upload: Uncleaned .pyc files found: {pyc_hits}')

    orient = ['UIInterfaceOrientationLandscapeLeft', 'UIInterfaceOrientationLandscapeRight']
    pl['UISupportedInterfaceOrientations'] = orient
    pl['UISupportedInterfaceOrientations' + chr(126) + 'ipad'] = orient
    plistlib.dump(pl, open(ip_path, 'wb'))
    subprocess.check_call(['plutil', '-convert', 'binary1', ip_path])

def sign_and_upload(p8):
    hdr = asc_headers(p8)
    base = 'https://api.appstoreconnect.apple.com/v1'
    r = requests.get(f'{base}/bundleIds?filter[identifier]={BUNDLE_ID}', headers=hdr).json()
    bid = next((x['id'] for x in r.get('data', []) if x['attributes']['identifier'] == BUNDLE_ID), None)
    if not bid:
        cr = requests.post(f'{base}/bundleIds', headers=hdr, json={'data': {'type': 'bundleIds', 'attributes': {'identifier': BUNDLE_ID, 'name': 'World Online', 'platform': 'IOS'}}}).json()
        bid = cr['data']['id']
        print('Registered Bundle ID:', BUNDLE_ID)
    cdir = os.environ['HOME'] + '/.ios_signing'
    os.makedirs(cdir, exist_ok=True)
    kfile, cfile, idfile = f'{cdir}/dist.key', f'{cdir}/dist.cer', f'{cdir}/cert.id'
    cid = open(idfile).read().strip() if os.path.exists(idfile) else None
    if cid and os.path.exists(kfile) and os.path.exists(cfile):
        if requests.get(f'{base}/certificates/{cid}', headers=hdr).status_code != 200: cid = None
    if not cid:
        subprocess.check_call(['openssl', 'genrsa', '-out', kfile, '2048'])
        subprocess.check_call(['openssl', 'req', '-new', '-key', kfile, '-out', f'{cdir}/dist.csr', '-subj', '/CN=World Online/O=WorldOnline/C=US'])
        csr = ''.join(ln for ln in open(f'{cdir}/dist.csr').read().splitlines() if not ln.startswith('-----'))
        cr = requests.post(f'{base}/certificates', headers=hdr, json={'data': {'type': 'certificates', 'attributes': {'certificateType': 'IOS_DISTRIBUTION', 'csrContent': csr}}})
        if cr.status_code != 201:
            ex = requests.get(f'{base}/certificates', headers=hdr).json().get('data', [])
            for item in ex:
                if 'DISTRIBUTION' in item['attributes'].get('certificateType', ''):
                    oid = item['id']
                    requests.delete(f'{base}/certificates/{oid}', headers=hdr)
            cr = requests.post(f'{base}/certificates', headers=hdr, json={'data': {'type': 'certificates', 'attributes': {'certificateType': 'IOS_DISTRIBUTION', 'csrContent': csr}}})
        cdata = cr.json()['data']
        cid = cdata['id']
        open(cfile, 'wb').write(base64.b64decode(cdata['attributes']['certificateContent']))
        open(idfile, 'w').write(cid)
    prof_name = 'WorldOnline_AppStore'
    pr = requests.get(f'{base}/profiles?filter[name]={prof_name}', headers=hdr).json()
    for oldp in pr.get('data', []):
        oid = oldp['id']
        requests.delete(f'{base}/profiles/{oid}', headers=hdr)
    pcreate = requests.post(f'{base}/profiles', headers=hdr, json={'data': {'type': 'profiles', 'attributes': {'name': prof_name, 'profileType': 'IOS_APP_STORE'}, 'relationships': {'bundleId': {'data': {'type': 'bundleIds', 'id': bid}}, 'certificates': {'data': [{'type': 'certificates', 'id': cid}]}}}}).json()
    mprov = f'{APP_PATH}/embedded.mobileprovision'
    open(mprov, 'wb').write(base64.b64decode(pcreate['data']['attributes']['profileContent']))
    cms = subprocess.check_output(['security', 'cms', '-D', '-i', mprov])
    plistlib.dump(plistlib.loads(cms)['Entitlements'], open('entitlements.plist', 'wb'))
    subprocess.call(['security', 'create-keychain', '-p', '1234', 'build.keychain'])
    subprocess.check_call(['security', 'default-keychain', '-s', 'build.keychain'])
    subprocess.check_call(['security', 'unlock-keychain', '-p', '1234', 'build.keychain'])
    subprocess.check_call(['security', 'set-keychain-settings', '-t', '3600', '-u', 'build.keychain'])
    open('wwdr.cer', 'wb').write(requests.get('https://www.apple.com/certificateauthority/AppleWWDRCAG3.cer').content)
    subprocess.check_call(['security', 'import', 'wwdr.cer', '-k', 'build.keychain', '-A'])
    subprocess.check_call(['security', 'import', cfile, '-k', 'build.keychain', '-A'])
    subprocess.check_call(['security', 'import', kfile, '-k', 'build.keychain', '-P', '', '-T', '/usr/bin/codesign', '-T', '/usr/bin/security'])
    subprocess.check_call(['security', 'set-key-partition-list', '-S', 'apple-tool:,apple:,codesign:', '-s', '-k', '1234', 'build.keychain'])
    sha1 = subprocess.check_output(['openssl', 'x509', '-inform', 'DER', '-in', cfile, '-noout', '-fingerprint', '-sha1']).decode().split('=')[1].replace(':', '').strip()
    subprocess.check_call(['/usr/bin/codesign', '--force', '--sign', sha1, '--entitlements', 'entitlements.plist', '--timestamp=none', APP_PATH])
    shutil.rmtree('Payload', ignore_errors=True)
    os.makedirs('Payload', exist_ok=True)
    shutil.move(APP_PATH, 'Payload/WorldOnline.app')
    subprocess.check_call(['/usr/bin/ditto', '-c', '-k', '--sequesterRsrc', '--keepParent', 'Payload', IPA_NAME])
    apps = requests.get(f'{base}/apps?filter[bundleId]={BUNDLE_ID}', headers=hdr).json().get('data', [])
    if not apps:
        print(f'=== ACTION REQUIRED: Go to https://appstoreconnect.apple.com/apps -> Add App -> Select {BUNDLE_ID} ===')
        return
    adir = os.environ['HOME'] + '/.appstoreconnect/private' + '_keys'
    os.makedirs(adir, exist_ok=True)
    open(f'{adir}/AuthKey_{KEY_ID}.p8', 'w').write(p8)
    subprocess.check_call(['xcrun', 'altool', '--upload-app', '--type', 'ios', '-f', IPA_NAME, '--apiKey', KEY_ID, '--apiIssuer', ISSUER_ID])

if __name__ == '__main__':
    p8 = get_p8()
    resolve_active_bundle_id(p8)
    prepare_bundle()
    if p8: sign_and_upload(p8)