"""Repackage the exact published, attested v1.6.4 archive without rebuilding."""
import hashlib
import io
import sys
import zipfile
from pathlib import Path

SOURCE_SHA = "c500f4bd45a3b789485b7549ae233026e56bb42dca8162f26b6bc6fefccd887b"
BINS = {"Portable": "ClickGlass.exe", "Setup": "ClickGlass-Setup.exe"}
LICENSES = (
    "LICENSE", "THIRD-PARTY-LICENSES.txt", "THIRD-PARTY-NOTICES.md",
    "frontend/assets/OFL.txt", "frontend/assets/Vazirmatn-OFL.txt",
    "third-party/mpl-source/cssparser-0.38.0.crate",
    "third-party/mpl-source/cssparser-macros-0.7.1.crate",
    "third-party/mpl-source/dtoa-short-0.3.5.crate",
    "third-party/mpl-source/option-ext-0.2.0.crate",
    "third-party/mpl-source/selectors-0.41.0.crate",
    "third-party/WebView2-SDK-1.0.3800.47/LICENSE.txt",
    "third-party/WebView2-SDK-1.0.3800.47/NOTICE.txt",
    "third-party/WebView2-SDK-1.0.3800.47/SOURCE.md",
)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def guide(exe, setup):
    en = ("Run the installer and follow its instructions. Open ClickGlass after setup."
          if setup else "Run the executable directly; no installation is needed.")
    fa = ("فایل نصاب را اجرا کن و مراحل نصب را ادامه بده. بعد از نصب، کلیک‌گلس را باز کن."
          if setup else "فایل اجرایی را باز کن؛ نیازی به نصب نیست.")
    return f"""ClickGlass 1.6.4 | Start Here

1. Extract the entire ZIP.
2. {exe}: {en}
3. Follow the in-app tour. Try Test Lab first.
   F6 starts/stops; F8 stops immediately.
Requires Windows 10/11 x64 and Microsoft Edge WebView2 Runtime:
https://developer.microsoft.com/microsoft-edge/webview2/
Unsigned executable: Windows SmartScreen may warn. Do not disable security protections.
Official downloads and SHA-256: https://github.com/KanekiDevPro/ClickGlass/releases/tag/v1.6.4
Keep the Licenses folder with the package.

کلیک‌گلس ۱.۶.۴ | راهنمای شروع

۱. فایل ZIP را کامل استخراج کن.
۲. {exe}
{fa}
۳. آموزش داخل برنامه را دنبال کن و اول آزمایشگاه را امتحان کن.
F6: شروع یا توقف | F8: توقف فوری
پیش‌نیاز: ویندوز ۱۰ یا ۱۱ نسخهٔ x64 و WebView2 Runtime.
فایل هنوز امضای معتبر ویندوز ندارد و ممکن است SmartScreen هشدار بدهد.
محافظت امنیتی ویندوز را غیرفعال نکن.
لینک انتشار رسمی و هش فایل‌ها در بالا آمده است.
پوشهٔ Licenses را همراه بسته نگه دار.
""".replace("\n", "\r\n").encode("utf-8-sig")

def package(source, out):
    raw = source.read_bytes()
    if sha(raw) != SOURCE_SHA:
        raise ValueError("Source ZIP does not match the published v1.6.4 SHA-256")
    with zipfile.ZipFile(io.BytesIO(raw)) as original:
        if original.testzip() is not None or len(original.namelist()) != len(set(original.namelist())):
            raise ValueError("Invalid original ZIP")
        expected = set(BINS.values()) | set(LICENSES) | {"README.md", "README.fa.md", "RELEASE-NOTES.md", "TEST-REPORT.md", "SHA256.txt"}
        if set(original.namelist()) != expected:
            raise ValueError("Unexpected original ZIP members")
        bins = {n: original.read(n) for n in BINS.values()}
        checks = "".join(f"{sha(data)}  {name}\n" for name, data in bins.items())
        if original.read("SHA256.txt").decode("ascii") != checks or any(not b.startswith(b"MZ") for b in bins.values()):
            raise ValueError("Original executable verification failed")
        licenses = {"Licenses/" + n: original.read(n) for n in LICENSES}
    out.mkdir(parents=True, exist_ok=False)
    sums = []
    for label, exe in BINS.items():
        p = out / f"ClickGlass-v1.6.4-{label}-Windows-x64.zip"
        members = {exe: bins[exe], "Start Here.txt": guide(exe, label == "Setup"), **licenses}
        with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED, compresslevel=7) as z:
            for name, data in members.items():
                z.writestr(name, data)
        with zipfile.ZipFile(p) as z:
            if z.testzip() is not None or set(z.namelist()) != set(members) or any(z.read(n) != b for n, b in members.items()):
                raise ValueError(f"Output ZIP verification failed: {p.name}")
        sums.append(f"{sha(p.read_bytes())}  {p.name}\n")
    (out / "SHA256SUMS-packages.txt").write_text("".join(sums), encoding="ascii", newline="\n")
    print("".join(sums), end="")

if __name__ == "__main__":
    package(*(Path(x) for x in sys.argv[1:]))
