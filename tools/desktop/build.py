"""Build Windows (.exe installer) and Linux (.deb, .tar.gz) desktop apps for the Scrolls.
usage: build.py [sid ...]"""
import gzip, json, os, shutil, subprocess, sys, tarfile, zipfile
from PIL import Image

D = '/home/claude/scrolldesk'
REPO = '/home/claude/library-of-alexandria-/scrolls'
SCROLLS = {  # id: (Name, port, blurb)
    'eastern': ('Eastern Scroll', 18521, 'offline library of the East: India, China, Japan and Korea'),
    'northern': ('Northern Scroll', 18522, 'offline library of the North: Eddas, sagas, knights and the Renaissance'),
    'crescent': ('Crescent Scroll', 18523, 'offline library of the Near East: Babylon, Persia, Arabia and Scripture'),
    'liberty': ('Liberty Scroll', 18524, 'offline library of American history in its own words'),
}
WEB = {'eastern': '/tmp/e19/eastern/eastern-scroll-1.9-web.zip', 'northern': '/tmp/n13/northern/northern-scroll-1.3-web.zip'}


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode: print(r.stdout[-2000:], r.stderr[-2000:]); raise SystemExit(f'failed: {cmd}')
    return r.stdout


def build(sid):
    name, port, blurb = SCROLLS[sid]
    ver = json.load(open(f'{REPO}/{sid}/scroll.json'))['version']
    exe = name.replace(' ', '')                 # EasternScroll
    lin = name.lower().replace(' ', '')         # easternscroll
    pkg = name.lower().replace(' ', '-')        # eastern-scroll
    W = f'{D}/work/{sid}'; shutil.rmtree(W, ignore_errors=True)
    os.makedirs(f'{W}/src/app', exist_ok=True)
    for f in ('main.go', 'gunzip.go'): shutil.copy(f'{D}/src/{f}', f'{W}/src/')
    open(f'{W}/src/go.mod', 'w').write('module scroll\n\ngo 1.22\n')
    # the Scroll's web build -> gzipped files in app/
    z = WEB.get(sid) or f'/home/claude/scrollapks/{sid}/{exe.replace("Scroll","")}'
    if sid not in WEB:
        z = next((f'/home/claude/scrollapks/{sid}/{x}' for x in os.listdir(f'/home/claude/scrollapks/{sid}') if x.endswith('-web.zip') and ver in x), None)
    n = 0
    with zipfile.ZipFile(z) as zf:
        for it in zf.infolist():
            if it.is_dir(): continue
            data = zf.read(it)
            out = f'{W}/src/app/{it.filename}'
            os.makedirs(os.path.dirname(out), exist_ok=True)
            if it.filename.endswith(('.html', '.js', '.json', '.css', '.svg', '.txt')):
                open(out + '.gz', 'wb').write(gzip.compress(data, 9, mtime=0))
            else:
                open(out, 'wb').write(data)
            n += 1
    ld = f'-s -w -X main.Name={name.replace(" ", "_")} -X main.Port={port}'
    env = dict(os.environ, CGO_ENABLED='0', GOFLAGS='-trimpath')
    run(['go', 'build', '-ldflags', ld.replace('_', ' ') if False else ld, '-o', f'{W}/{lin}'], cwd=f'{W}/src', env=dict(env, GOOS='linux', GOARCH='amd64'))
    run(['go', 'build', '-ldflags', ld + ' -H windowsgui', '-o', f'{W}/{exe}.exe'], cwd=f'{W}/src', env=dict(env, GOOS='windows', GOARCH='amd64'))
    # icons
    icon = Image.open(f'{REPO}/{sid}/icon.png').convert('RGBA')
    icon.save(f'{W}/icon.ico', sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    icon.resize((256, 256), Image.LANCZOS).save(f'{W}/icon.png')
    OUT = f'{D}/out/{sid}'; os.makedirs(OUT, exist_ok=True)
    # --- Windows installer
    nsi = f'''Unicode true
!define VERSION "{ver}"
Name "{name}"
OutFile "{OUT}/{exe}-Setup.exe"
InstallDir "$PROGRAMFILES64\\{name}"
InstallDirRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{exe}" "InstallLocation"
RequestExecutionLevel admin
SetCompressor /SOLID lzma
Icon "icon.ico"
UninstallIcon "icon.ico"
BrandingText "{name} installer"
VIProductVersion "{ver}.0.0"
VIAddVersionKey "ProductName" "{name}"
VIAddVersionKey "ProductVersion" "${{VERSION}}"
VIAddVersionKey "FileVersion" "${{VERSION}}"
VIAddVersionKey "FileDescription" "{name} installer"
VIAddVersionKey "CompanyName" "Mitchell J. Cizek"
VIAddVersionKey "LegalCopyright" "Public-domain texts; app by Mitchell J. Cizek"
Page directory
Page instfiles
UninstPage uninstConfirm
UninstPage instfiles
Section "Install"
  SetShellVarContext all
  nsExec::Exec 'taskkill /F /IM {exe}.exe'
  SetOutPath "$INSTDIR"
  File "{exe}.exe"
  File "icon.ico"
  WriteUninstaller "$INSTDIR\\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\\{name}"
  CreateShortcut "$SMPROGRAMS\\{name}\\{name}.lnk" "$INSTDIR\\{exe}.exe" "" "$INSTDIR\\icon.ico"
  CreateShortcut "$SMPROGRAMS\\{name}\\Uninstall {name}.lnk" "$INSTDIR\\Uninstall.exe"
  CreateShortcut "$DESKTOP\\{name}.lnk" "$INSTDIR\\{exe}.exe" "" "$INSTDIR\\icon.ico"
  WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{exe}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{exe}" "DisplayName" "{name}"
  WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{exe}" "DisplayVersion" "${{VERSION}}"
  WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{exe}" "Publisher" "Mitchell J. Cizek"
  WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{exe}" "URLInfoAbout" "https://plato-scroll.com/scrolls/{sid}/"
  WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{exe}" "DisplayIcon" "$INSTDIR\\icon.ico"
  WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{exe}" "UninstallString" '"$INSTDIR\\Uninstall.exe"'
  WriteRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{exe}" "NoModify" 1
  WriteRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{exe}" "NoRepair" 1
  Exec '"$INSTDIR\\{exe}.exe"'
SectionEnd
Section "Uninstall"
  SetShellVarContext all
  nsExec::Exec 'taskkill /F /IM {exe}.exe'
  Delete "$INSTDIR\\{exe}.exe"
  Delete "$INSTDIR\\icon.ico"
  Delete "$INSTDIR\\Uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\\{name}\\{name}.lnk"
  Delete "$SMPROGRAMS\\{name}\\Uninstall {name}.lnk"
  RMDir "$SMPROGRAMS\\{name}"
  Delete "$DESKTOP\\{name}.lnk"
  DeleteRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\{exe}"
SectionEnd
'''
    open(f'{W}/installer.nsi', 'w').write(nsi)
    run(['makensis', '-V2', 'installer.nsi'], cwd=W)
    # --- Linux
    readme = (f'{name} {ver} — {blurb}\n\nRun ./{lin} (or {exe}). It serves the library to your default\n'
              f'browser at http://127.0.0.1:{port} and opens it. Bookmarks, notes and reading\n'
              'positions live in that browser profile. Free, no accounts, fully offline.\n')
    T = f'{W}/tar/{pkg}'; os.makedirs(T)
    shutil.copy(f'{W}/{lin}', T); os.symlink(lin, f'{T}/{exe}'); shutil.copy(f'{W}/icon.png', T); open(f'{T}/README.txt', 'w').write(readme)
    with tarfile.open(f'{OUT}/{exe}.tar.gz', 'w:gz') as tf: tf.add(T, arcname=pkg)
    R = f'{W}/deb'
    os.makedirs(f'{R}/DEBIAN'); os.makedirs(f'{R}/opt/{pkg}'); os.makedirs(f'{R}/usr/bin'); os.makedirs(f'{R}/usr/share/applications'); os.makedirs(f'{R}/usr/share/icons/hicolor/256x256/apps')
    shutil.copy(f'{W}/{lin}', f'{R}/opt/{pkg}/'); shutil.copy(f'{W}/icon.png', f'{R}/opt/{pkg}/'); open(f'{R}/opt/{pkg}/README.txt', 'w').write(readme)
    os.symlink(f'/opt/{pkg}/{lin}', f'{R}/usr/bin/{lin}')
    shutil.copy(f'{W}/icon.png', f'{R}/usr/share/icons/hicolor/256x256/apps/{pkg}.png')
    open(f'{R}/usr/share/applications/{lin}.desktop', 'w').write(
        f'[Desktop Entry]\nType=Application\nName={name}\nComment={blurb[0].upper() + blurb[1:]}\nExec=/opt/{pkg}/{lin}\nIcon={pkg}\nCategories=Education;Literature;\nTerminal=false\n')
    open(f'{R}/DEBIAN/control', 'w').write(
        f'Package: {pkg}\nVersion: {ver}\nSection: education\nPriority: optional\nArchitecture: amd64\n'
        f'Maintainer: Mitchell J. Cizek <noreply@plato-scroll.com>\nHomepage: https://plato-scroll.com/scrolls/{sid}/\n'
        f'Description: {name} — {blurb}\n A free, fully offline reader, built on the Plato Scroll reader.\n')
    run(['dpkg-deb', '--root-owner-group', '-Zxz', '--build', R, f'{OUT}/{exe}.deb'])
    sizes = {f: os.path.getsize(f'{OUT}/{f}') // 1048576 for f in os.listdir(OUT)}
    print(sid, ver, n, 'files', sizes)


for sid in (sys.argv[1:] or SCROLLS):
    build(sid)
