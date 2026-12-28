<p align="center"><img src="frontend/assets/logo.svg" width="88" alt="نشان کلیک‌گلس"></p>
<h1 align="center">کلیک‌گلس</h1>
<p align="center" dir="rtl">هر کلیک، به انتخاب تو.</p>
<p align="center"><a href="https://github.com/KanekiDevPro/ClickGlass/releases/download/v1.6.4/ClickGlass-v1.6.4-Portable-Windows-x64.zip"><strong>دانلود بدون نصب (Portable)</strong></a> · <a href="https://github.com/KanekiDevPro/ClickGlass/releases/download/v1.6.4/ClickGlass-v1.6.4-Setup-Windows-x64.zip"><strong>دانلود نصاب (Setup)</strong></a> · <a href="README.md">English</a> · <a href="LICENSE">MIT</a></p>

کلیک‌گلس برای انجام کلیک‌های تکراری در ویندوز ساخته شده است. محل، سرعت و مدت اجرا را خودت تعیین می‌کنی و هر زمان بخواهی می‌توانی آن را متوقف کنی. برنامه رابط فارسی و انگلیسی دارد و موتور آن با Rust نوشته شده است.

> **نسخهٔ پایدار ۱.۶.۴.** بستهٔ ویندوز در GitHub Actions ساخته می‌شود و اثبات منشأ و هش SHA-256 دارد. فایل اجرایی و نصب‌کننده هنوز امضای دیجیتال مورد اعتماد ویندوز ندارند؛ ممکن است هشدار امنیتی نمایش داده شود. [یادداشت انتشار](RELEASE-NOTES.md) · [گزارش تست](TEST-REPORT.md)

## برنامه در حال اجرا

[![پیش‌نمایش متحرک رابط فارسی کلیک‌گلس](docs/media/intro-fa.gif)](https://github.com/KanekiDevPro/ClickGlass/releases/download/v1.6.4-rc.1/ClickGlass-Intro-fa.mp4)

[تماشای ویدیوی کامل معرفی (MP4)](https://github.com/KanekiDevPro/ClickGlass/releases/download/v1.6.4-rc.1/ClickGlass-Intro-fa.mp4)

## امکانات

- کلیک تکی، دابل‌کلیک یا نگه‌داشتن دکمهٔ چپ، راست و وسط ماوس؛ تنظیم سرعت هدف یا فاصلهٔ زمانی کلیک‌ها.
- کلیک همراه نشانگر، روی نقطهٔ ثابت یا چند نقطه به‌ترتیب؛ امکان محدود کردن اجرا به پنجرهٔ فعالِ انتخاب‌شده.
- تعیین تعداد یا مدت اجرا، حالت پیوسته تا یک ساعت، شمارش معکوس، مکث و ادامه و توقف فوری با F8.
- پروفایل‌های آماده و ذخیره‌شده، پشتیبان‌گیری و بازیابی، تاریخچه، گزارش زنده و آموزش قدم‌به‌قدم.
- شش تم، دو حالت Clear و Tinted در Liquid Glass، پس‌زمینهٔ دلخواه، فونت‌های داخلی استعداد و وزیرمتن و اندازهٔ رابط از ۹۰ تا ۱۲۰ درصد.

## تصاویر برنامه

![میز کار فارسی کلیک‌گلس](docs/screenshots/workspace-fa.png)

| تم‌ها | پس‌زمینه‌ها |
| :--- | :--- |
| [![تنظیمات تم فارسی](docs/screenshots/themes-fa.png)](docs/screenshots/themes-fa.png) | [![تنظیمات پس‌زمینه فارسی](docs/screenshots/background-fa.png)](docs/screenshots/background-fa.png) |

## دانلود و شروع

**پیش‌نیاز:** ویندوز ۱۰ یا ۱۱ نسخهٔ x64 و [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/).

۱. یکی را انتخاب و کل ZIP را استخراج کن: [Portable](https://github.com/KanekiDevPro/ClickGlass/releases/download/v1.6.4/ClickGlass-v1.6.4-Portable-Windows-x64.zip) برای اجرای مستقیم `ClickGlass.exe` بدون نصب؛ یا [Setup](https://github.com/KanekiDevPro/ClickGlass/releases/download/v1.6.4/ClickGlass-v1.6.4-Setup-Windows-x64.zip) برای نصب با `ClickGlass-Setup.exe`. هر دو همان برنامهٔ نسخهٔ ۱.۶.۴ هستند.

۲. برای بررسی سلامت فایل، هش را با [SHA256SUMS-packages.txt](https://github.com/KanekiDevPro/ClickGlass/releases/download/v1.6.4/SHA256SUMS-packages.txt) مقایسه کن. فایل‌ها هنوز امضای معتبر ویندوز ندارند؛ محافظت امنیتی ویندوز را غیرفعال نکن.

۳. اول آزمایشگاه را امتحان کن؛ زمان‌بندی اجرا را بدون حرکت ماوس یا کلیک واقعی شبیه‌سازی می‌کند. سپس برای آزمایش واقعی، یک هدف مجاز و تعداد کمی کلیک انتخاب کن.

بررسی هش بدون نیاز به نصب GitHub CLI، در PowerShell (نام فایل را برای Setup تغییر بده):

```powershell
Get-FileHash -Algorithm SHA256 .\ClickGlass-v1.6.4-Portable-Windows-x64.zip
```

<details>
<summary>بررسی منشأ ساخت با GitHub CLI</summary>

برای بستهٔ Portable:

```powershell
gh attestation verify ClickGlass-v1.6.4-Portable-Windows-x64.zip -R KanekiDevPro/ClickGlass --signer-workflow KanekiDevPro/ClickGlass/.github/workflows/stable-packages.yml --source-ref refs/heads/release/v1.6.4-packages --deny-self-hosted-runners
```
برای Setup نام ZIP را عوض کن.

</details>

[بستهٔ کامل قدیمی](https://github.com/KanekiDevPro/ClickGlass/releases/download/v1.6.4-full-archive/ClickGlass-v1.6.4-Windows-x64.zip) و [هش آن](https://github.com/KanekiDevPro/ClickGlass/releases/download/v1.6.4-full-archive/SHA256SUMS.txt) بدون تغییر در دسترس‌اند.


| میانبر | کارکرد |
| :--- | :--- |
| F6 (قابل تغییر) | شروع یا توقف |
| F7 | ثبت نقطه در زمان انتخاب |
| F8 | توقف فوری |

تنظیمات، پروفایل‌ها، عکس‌ها و گزارش‌ها روی همان سیستم باقی می‌مانند. برای استفادهٔ عادی نیازی به دسترسی Administrator نیست. سرعت واقعی به سیستم بستگی دارد. فقط در برنامه‌هایی استفاده کن که اتوماسیون در آن‌ها مجاز است. قفل پنجره، پایش وضعیت و توقف فوری ابزارهای حفاظتی‌اند، نه تضمین مطلق ایمنی.

## ساخت از سورس

در Windows x64 به Rust stable نسخهٔ ۱.۹۴ یا جدیدتر، MSVC Build Tools، Node.js و WebView2 نیاز داری.

```powershell
npm ci
npm test
cargo test --manifest-path engine/Cargo.toml --features serde --locked
cargo build --release --locked --manifest-path src-tauri/Cargo.toml
npm run tauri build -- --bundles nsis
```

## دربارهٔ پروژه

[تغییرات](RELEASE-NOTES.md) · [گزارش آزمون](TEST-REPORT.md) · [چک‌لیست انتشار](RELEASE-CHECKLIST.md) · [گزارش باگ](https://github.com/KanekiDevPro/ClickGlass/issues) · [راهنمای امنیت](SECURITY.md) · [مجوزهای وابستگی‌ها](THIRD-PARTY-NOTICES.md)

سورس کلیک‌گلس تحت [مجوز MIT](LICENSE) منتشر شده است. فونت‌ها و سایر اجزای ثالث مجوز مستقل خودشان را دارند.
