# Tela Studio v1.4.1 — AI Video, Thai Speech & Image Studio

สตูดิโอสร้างวิดีโอพร้อมเสียงพูดภาษาไทยและภาพนิ่ง AI (**MiniMax-H3 & Ideogram 4.6**) รันบนการ์ดจอ NVIDIA RTX ในเครื่องตัวเองแบบ **Stand-alone 100%** ฟรีตลอดชีพ ไม่มีลายน้ำ ไม่จำกัดรอบ

- 🌐 **หน้าเว็บไซต์ & Q&A:** https://pong159.github.io/Tela-Studio-Pro-Portable/
- 📦 **ดาวน์โหลดเวอร์ชันล่าสุด (Windows / Linux / คู่มือ PDF):** https://github.com/pong159/Tela-Studio-Pro-Portable/releases/latest
- ▶️ **คลิปสอนใช้งาน YouTube:** https://youtube.com/playlist?list=PLOtXxqWwc7Tk&si=LstnubrocQrHhU01
- 📘 **ติดตามข่าวสาร / แจ้งปัญหา:** https://www.facebook.com/KhumsubReel

---

![Tela Studio Light Mode](./ui-light.jpg)

## จุดเด่นหลัก
- **พูดภาษาไทยชัด & ปากตรงคำ:** รองรับเสียงพูดไทยในตัว (`Qwen3-VL 32B` + ตัวแก้ไข Tokenizer ภาษาไทยอัตโนมัติ) และตัวเลือกกำหนดจำนวนช็อต `1–5 ช็อต`
- **ครบจบในโปรแกรมเดียว:** วิดีโอตัวละครพูดได้ (`Ref2VA`), วิดีโอจากข้อความ/คีย์เฟรม (`T2V/FL2VA`), สลับตัวละคร (`Viggle Remake`), ภาพนิ่งตัวอักษรคมชัด (`Ideogram 4.6`) และอัพสเกล **2K** (`RelayVSR` / `TaoMate-RefVSR`)
- **Stand-alone 100% หรือเชื่อม ComfyUI:** มีศูนย์ดาวน์โหลดโมเดลในตัว และรองรับการเชื่อมใช้โฟลเดอร์ `ComfyUI\models` ร่วมกันได้ทันที
- **ตัวช่วยแปลงพร้อมต์ไทยเป็น H3:** รองรับ Gemini, NVIDIA Build API (ฟรี), OpenRouter, Ollama (ออฟไลน์) และ Offline Builder ในตัว
- **ทำงานออฟไลน์ & ฟรีตลอดชีพ:** ไฟล์ผลงานเก็บในเครื่อง 100% ไม่มีลายน้ำ

---

## สเปกคอมพิวเตอร์ที่รองรับ
| รายการ | ขั้นต่ำ | แนะนำ |
|---|---|---|
| **การ์ดจอ (GPU)** | NVIDIA RTX (VRAM 6–8 GB ขึ้นไป) | RTX 30/40/50 Series (VRAM 12–16 GB+) |
| **RAM เครื่อง** | 16 GB *(แนะนำตั้ง Pagefile 32 GB)* | 32 GB ขึ้นไป |
| **พื้นที่ดิสก์** | SSD / NVMe ว่าง 40 GB+ | SSD / NVMe ว่าง 80 GB+ |
| **ระบบปฏิบัติการ** | Windows 10/11 (64-bit) หรือ Linux | Windows 11 / Ubuntu / RunPod |

*(ยังไม่รองรับการ์ดจอ AMD, Intel Arc หรือ macOS)*

---

## วิธีติดตั้งและอัปเดต (Windows)
1. ดาวน์โหลด **`Tela_Studio_Pro_v1.4.1_Win64.zip`** จากหน้า [Releases ล่าสุด](https://github.com/pong159/Tela-Studio-Pro-Portable/releases/latest)
2. แตกไฟล์ลงไดรฟ์ตรงๆ เช่น `D:\Tela_studio_pro_portable` *(หลีกเลี่ยงโฟลเดอร์ชื่อภาษาไทยหรือ OneDrive)*
   - **กรณีอัปเดตจากเวอร์ชันเดิม:** ปิดโปรแกรมเดิมให้สนิทก่อน แล้วแตกไฟล์ `.zip` **ทับโฟลเดอร์เดิม** ได้เลย (โฟลเดอร์ `models/`, `outputs/`, API Key และ Preset เดิมไม่หาย)
3. ดับเบิลคลิก **`Start_Tela_Studio_Pro.bat`** เพื่อเปิดใช้งาน (หาก Windows SmartScreen เตือน ให้กด `More info → Run anyway`)

### สำหรับ Linux / Ubuntu / RunPod / Vast.ai
```bash
curl -fsSL https://raw.githubusercontent.com/pong159/Tela-Studio-Pro-Portable/main/install_linux.sh | bash
```

---

## เครดิตและสิทธิ์การใช้งาน
- พัฒนาและปรับแต่งโดย **Khumsub Reel (`@khumsubreel`)** — ดูรายละเอียดสิทธิ์การใช้งานได้ที่ [LICENSE](./LICENSE)
- ขับเคลื่อนด้วย **Tela Core Engine** โดย Sfumato AI (BSL 1.1)
