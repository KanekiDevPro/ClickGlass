import hashlib, json, re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def digest(data):
    return hashlib.sha256(data).hexdigest()

def package(binary, installer, output):
    version = json.loads((ROOT / 'package.json').read_text(encoding='utf-8'))['version']
    assert re.fullmatch(r'\d+\.\d+\.\d+', version), 'Expected stable version'
    output.mkdir(parents=True, exist_ok=False)
    binaries = {'ClickGlass.exe': binary.read_bytes(), 'ClickGlass-Setup.exe': installer.read_bytes()}
    for name, data in binaries.items():
        assert data[:2] == b'MZ', f'Not a Windows executable: {name}'
        (output / name).write_bytes(data)
    docs = ['README.md', 'README.fa.md', 'RELEASE-NOTES.md', 'LICENSE', 'THIRD-PARTY-LICENSES.txt', 'THIRD-PARTY-NOTICES.md', 'TEST-REPORT.md', 'frontend/assets/OFL.txt', 'frontend/assets/Vazirmatn-OFL.txt']
    docs.extend(p.relative_to(ROOT).as_posix() for p in sorted((ROOT / 'third-party').rglob('*')) if p.is_file())
    archive = output / f'ClickGlass-v{version}-Windows-x64.zip'
    checks = ''.join(f'{digest(data)}  {name}\n' for name, data in binaries.items())
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED, compresslevel=7) as z:
        for name, data in binaries.items():
            z.writestr(name, data)
        for name in docs:
            z.write(ROOT / name, name)
        z.writestr('SHA256.txt', checks)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert set(z.namelist()) == (set(binaries) | set(docs) | {'SHA256.txt'})
        assert all(digest(z.read(name)) == digest(data) for name, data in binaries.items())
        assert all(z.read(name) == (ROOT / name).read_bytes() for name in docs)
    (output / 'SHA256SUMS.txt').write_text(f'{digest(archive.read_bytes())}  {archive.name}\n', encoding='ascii')
    print((output / 'SHA256SUMS.txt').read_text())

if __name__ == '__main__':
    package(*(Path(x) for x in sys.argv[1:]))
