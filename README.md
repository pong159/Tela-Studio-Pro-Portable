# Tela Studio v1.4.2 — AI Video, Thai Speech & Image Studio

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

## สเปกคอมพิวเตอร์ที่รองรับ (เช็กก่อนดาวน์โหลด)

> ⚠️ **สำคัญ — หากเครื่องสเปกต่ำกว่าขั้นต่ำ ไม่ต้องดาวน์โหลดไปลองครับ**
> โปรแกรมนี้ประมวลผล AI ในเครื่อง 100% ต้องใช้ทั้ง **VRAM การ์ดจอ** และ **RAM เครื่อง** ควบคู่กัน หากการ์ดจอถึงแต่ **RAM เครื่องไม่พอ** จะโหลดนานมาก ค้าง หรือขึ้น Error เจนไม่ออกครับ
> - ❌ **ใช้งานไม่ได้:** การ์ดจอ AMD / Intel / ออนบอร์ด, เครื่อง Mac (macOS), การ์ดจอ VRAM ต่ำกว่า 8 GB (หรือ GTX รุ่นเก่า), RAM เครื่องต่ำกว่า 16 GB และฮาร์ดดิสก์ HDD จานหมุน

| การ์ดจอ NVIDIA RTX (VRAM) | RAM เครื่องที่ต้องใช้ | โมเดลและตัวอ่านภาษาที่แนะนำ | ระดับการใช้งาน |
|---|---|---|---|
| **RTX 8 GB** *(เช่น 3060 Ti / 4060 / 5060 8GB)* | **32 GB ขึ้นไป** *(16 GB ต้องตั้ง SSD Pagefile 32–48 GB และช้ากว่า)* | `INT4` / `NVFP4` + `Plato Key 2B` *(ปิด Warm)* | ใช้งานได้ (เหมาะกับคลิปสั้น 5–10 วิ) |
| **RTX 12 GB** *(เช่น 3060 12GB / 4070 / 5070)* | **32 GB ขึ้นไป** | `INT4` / `NVFP4` + `Plato Key 2B` หรือ `Qwen3-VL 32B` | ลื่นไหล ใช้งานทั่วไปได้ดี |
| **RTX 16 GB** *(เช่น 4060 Ti 16GB / 4080 / 5070 Ti / 5080)* | **32–64 GB** *(แนะนำ 64 GB สำหรับ INT8 + 2K)* | `NVFP4` / `INT8 ตัวเต็ม` + `Qwen3-VL 32B` | แนะนำสูงสุด — พูดไทยชัด + อัพสเกล 2K สบาย |
| **RTX 24 GB+** *(เช่น 3090 / 4090 / 5090)* | **32–64 GB ขึ้นไป** | `INT8` / `BF16` + `Qwen3-VL 32B` | เต็มระบบ เร็วที่สุด |

- **พื้นที่ดิสก์:** ต้องเป็น **SSD / NVMe** เท่านั้น (ว่างอย่างน้อย **40–80 GB** สำหรับเก็บโมเดล)
- **ระบบปฏิบัติการ:** Windows 10/11 (64-bit) หรือ Linux (Ubuntu / RunPod / Vast.ai)

---

## วิธีติดตั้งและอัปเดต (Windows)
1. ดาวน์โหลด **`Tela_Studio_Pro_v1.4.2_Win64.zip`** จากหน้า [Releases ล่าสุด](https://github.com/pong159/Tela-Studio-Pro-Portable/releases/latest)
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
