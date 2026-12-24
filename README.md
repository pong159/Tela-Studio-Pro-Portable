# Tela Studio Pro | Minimax H3 & Ideogram 4.6 (Portable Edition v1.3.4)

**Web UI สตูดิโอ 2 ภาษา (`ภาษาไทย` / `English` 100%) แบบพกพาครบวงจร** สำหรับสร้างวิดีโอพร้อมเสียงพูด (`Ref2VA` · `FL2VA,T2V` · `Storyboard` · `Viggle Remake` · `Extend & Dub` · `Inpaint & FaceFix` · `Native C++ 2K Upscaler`) และภาพนิ่งความละเอียดสูง (`MiniMax H3-Image 16.8 MP` & `Ideogram 4.6 dev`) บน **Windows และ Linux (Ubuntu / RunPod / Vast.ai) + NVIDIA RTX** — ทำงานแบบ **Stand-alone 100%** พร้อมศูนย์ดาวน์โหลดโมเดลอัตโนมัติในตัว แม้ไม่เคยลง ComfyUI มาก่อน

**Modified by: Khumsub Reel (`@khumsubreel`)** · Core Engine: **Tela `v0.5.26`**
- 📘 **Facebook:** [https://www.facebook.com/KhumsubReel](https://www.facebook.com/KhumsubReel)
- ▶️ **YouTube:** [https://www.youtube.com/@khumsubreel](https://www.youtube.com/@khumsubreel)
- 🎬 **คลิปสอนใช้งานทีละขั้นตอน (Tutorial Playlist):** [https://www.youtube.com/watch?v=oe8kB1FmEo0&list=PLOtXxqWwc7Tk&index=22](https://www.youtube.com/watch?v=oe8kB1FmEo0&list=PLOtXxqWwc7Tk&index=22)
- 📦 **ดาวน์โหลดเวอร์ชันล่าสุด (Releases):** [https://github.com/pong159/Tela-Studio-Pro-Portable/releases/latest](https://github.com/pong159/Tela-Studio-Pro-Portable/releases/latest)

---

## 🚀 มีอะไรใหม่ในเวอร์ชัน v1.3.4 (Tela Engine v0.5.26)

- ⭐ **จัดหมวดหมู่ 14 Preset ใหม่เข้าใจง่าย พร้อมตัวกรองหมวดหมู่ & ปักหมุด `★` รายการโปรด:** แบ่งหมวดหมู่ Preset ชัดเจน (`🎭 ตัวละครพูด`, `🎬 ข้อความ/คีย์เฟรม`, `🖼️ ภาพนิ่ง`, `⭐ ปักหมุด/ของฉัน`) ค้นหาไว กดเลือกแล้วพร้อมเรนเดอร์คุณภาพสูงสุดได้ทันทีโดยไม่ต้องปรับพารามิเตอร์เพิ่ม
- 🎨 **อัปเกรดระบบแปลงพร้อมต์ไทยแยกโหมด `Ideogram 4.6` & Preset ภาพนิ่งผิวเนียน 2.5K:** ปรับชื่อปุ่มแปลงพร้อมต์ตามโมเดลที่เลือกอัตโนมัติ (`✨ แปลงไทย → Ideogram Prompt` / `H3-Image Prompt` / `H3 Prompt`) รักษาข้อความป้ายตัวอักษรในเครื่องหมาย `"..."` และคำสั่งแก้ภาพ `--snapback` ถูกต้อง 100% พร้อม Preset ภาพถ่ายผิวเนียนสมจริงระดับ 2.5K
- 🖼️ **ปรับปรุงจอแสดงผลลัพธ์ (Output Stage) & UI ให้กระชับใช้งานคล่องขึ้น:** ปุ่ม **`ขยาย` (`Zoom` 50%)** และ **`เปิดเต็มจอ` (`Fullscreen`)**, ปุ่มไอคอน **📁 โฟลเดอร์สีส้ม** เปิดโฟลเดอร์ `outputs/` ขึ้นมาทับด้านหน้าสุดทันที, ซ่อนปุ่ม `⚡ อัพสเกล ×2` บนภาพนิ่งอัตโนมัติป้องกันลายผิวเพี้ยน, แก้บักการคลิกสลับดูผลงานย้อนหลังในลิสต์ และตั้งค่าเริ่มต้น **`Seed = -1` (สุ่ม)** ทุกครั้งที่เปิดโปรแกรม
- 🎁 **ปลดล็อกฟีเจอร์ชุด Pro ฟรีถาวรสำหรับผู้ติดตามเพจ Khumsub Reel:** กดติดตามและรับรหัสปลดล็อกฟรีทางแชทอัตโนมัติ 24 ชม. ครั้งเดียวใช้ได้ถาวรตลอดชีพ (รวมโหมดคลิปลองเทคสูงสุด `120 วินาที`, `Storyboard` หลายช็อต, ต่อคลิป `--extend`, พากย์เสียงทับ `--dub`, `Inpaint / FaceFix` และ `Viggle Remake`)

- 🛡️ **ระบบป้องกัน Checkpoint ↔ LoRA อัจฉริยะ 3 ชั้น & แก้บัก `Ideogram 4.6 INT8`:** สแกนหัวไฟล์ `.safetensors` แยก LoRA ต่างค่าย (`Flux`/`Wan`/`SDXL`) อัตโนมัติ, ซิงก์โหมดทันทีเมื่อเปลี่ยน Checkpoint พร้อมปุ่มคืนค่าเดิม, ดักเตือนก่อนเรนเดอร์ครบทุกแท็บ และแก้ไขการโหลด `Ideogram 4.6 INT8` ให้ทำงานสมบูรณ์ 100%
- 🎬 **ปุ่ม `▶ วิธีใช้งาน` บนแถบบนสุด & รองรับทั้ง Windows / Linux (RunPod, Vast.ai):** คลิกเปิดเพลย์ลิสต์คลิปสอนใช้งานทีละขั้นตอนบน YouTube ได้ทันทีจากมุมบนขวา พร้อมหน้าต่างเช็คเวอร์ชั่นแบบ 2 คอลัมน์อ่านง่ายไม่ต้องเลื่อนจอ และสถานะสีเขียวชัดเจนเมื่อบันทึก HF Token / API Key แล้ว

- 👋 **หน้าต้อนรับเริ่มต้น & ศูนย์ดาวน์โหลดโมเดลอัตโนมัติในตัว:** เลือกได้ทั้งโหมดเชื่อม **ComfyUI** (เช่น `D:\my_model`) หรือ **Stand-alone 100%** แยกหมวดชัดเจนระหว่าง **โมเดลจำเป็นบังคับ (6 รายการหลัก)** และ **โมเดลทางเลือกเสริม** จัดวางเข้าโฟลเดอร์ให้เองและโหลดต่อจากจุดเดิมอัตโนมัติ (`Resume .part`) โดยไม่ต้องหาลิงก์โหลดเอง
- 🧠 **ระบบจับคู่โมเดล–LoRA อัตโนมัติ (Smart Model–LoRA Auto-Pairing):** ตรวจสอบและสลับ LoRA เร่งสปีดให้ตรงตระกูลโมเดลอัตโนมัติ (`Ref2VA` / `FL2VA`) ถอด Speed LoRA ซ้ำซ้อนเมื่อเลือกโมเดลที่มีสปีดในตัว (`FastH3`, `Viggle`, `H3-Image`, `Ideogram`) พร้อมระบบแจ้งเตือนป้องกันก่อนเรนเดอร์
- 🎨 **รองรับโมเดลภาพนิ่ง & ตัวอักษรคมกริบ `Ideogram 4.6 dev` + อัพสเกลวิดีโอ 2K แท้ (`TaoMate-RefVSR 2K`):** สลับสร้างภาพนิ่งในแท็บ `Image` ได้ทั้ง `MiniMax H3-Image (16.8 MP)` และ `Ideogram 4.6` (รองรับ `--snapback` แก้ชุด/วัตถุโดยล็อกฉากหลังเดิม 100%) พร้อมตัวอัพสเกลวิดีโอ C++ ความเร็วสูง `RelayVSR ×2/×4`, `TaoMate-RefVSR 2K` และ `SeedVR2 3B/7B`
- ⏩ **ต่อความยาวคลิป (`--extend`), พากย์เสียงทับ (`--dub`) & สลับตัวละคร (`Viggle Remake`):** ต่อฉากวิดีโอเดิมให้ยาวขึ้นแบบไร้รอยต่อ พากย์เสียงพูด/ซาวด์ใหม่ทับคลิปเดิมโดยภาพไม่เสียคุณภาพ และสลับคนในคลิปต้นแบบเสร็จไวใน 6 สเต็ป
- 👁️ **พรีวิวสด `TAEH3 Live Preview` & ปุ่มซูมผลงานเข้าใจง่าย:** เห็นโครงสร้างภาพสดแบบสเต็ปต่อสเต็ประหว่างรอเรนเดอร์ พร้อมปุ่ม **`ขยาย` (`Zoom` 50%)** และโหมด **`เปิดเต็มจอ` (`Fullscreen`)**
- 🎞️ **กำหนดความยาวคลิปลองเทคเองได้สูงสุด `120 วินาที` (`✎ กำหนดเอง`):** เลือกความยาวมาตรฐาน `3s – 15s` หรือลองเทค `20s / 30s / 45s / 60s` และระบุตัวเลขเองได้สูงสุดถึง **120 วินาที** (กิน VRAM เท่าคลิปสั้น)
- ✨ **ปุ่มสลับ `แปลงไทย → H3 Prompt` ↔ `↩ คืนพร้อมต์ไทย` & ปรับแต่ง UI เป็นมิตรกับผู้ใช้ใหม่:** ปุ่มคำแนะนำ `ⓘ` ทุกพารามิเตอร์ (ตั้งค่าซ่อนได้เมื่อใช้งานคล่อง), แถบเลื่อนปรับขนาดฟอนต์อิสระ (`75% – 150%`), ปุ่มแปลงโมเดล 4-Bit อัตโนมัติตามการ์ดจอ และอัปเดตเอ็นจิน `Tela Core v0.5.26` ล่าสุด

### จุดเด่นหลักที่รวมอยู่ในชุดครบถ้วน
- 🔄 **อัปเดตเอ็นจิน (`bin\`) และหน้าเว็บ UI (`studio\`) ในคลิกเดียว:** กด `⚙ → 🔄 เช็คเวอร์ชั่น` เพื่ออัปเดตความสามารถใหม่ได้ทันทีโดยไม่ต้องโหลดไฟล์ `.zip` ใหญ่ซ้ำ
- 👻 **รันเบื้องหลังไร้หน้าต่าง CMD สีดำ (`pythonw.exe`):** เปิดผ่าน `Start_Tela_Studio_Pro.bat` และสั่ง `⏻ ปิดโปรแกรม (คืน VRAM)` จากเมนู `⚙` บนหน้าเว็บได้ทันที
- 🔒 **จดจำทุกการตั้งค่าถาวรข้ามการอัปเดต (`%APPDATA%`):** สำรอง Google API Key (เก็บปลอดภัยในเครื่อง 100% ไม่แชร์ให้ใคร), โทนสี, ขนาดฟอนต์, เพดาน VRAM และรายการ Preset ที่จัดการไว้ ต่อให้แตกไฟล์ `.zip` ทับโฟลเดอร์เดิมก็ไม่หาย

---

## 🖥️ ตัวอย่างหน้าจอโปรแกรม (User Interface)

รองรับการสลับธีม 2 โหมดสี (**🌙 โทนมืด** / **☀️ โทนสว่าง**), ปรับขนาดฟอนต์ `75% – 150%` และสลับ **`ภาษาไทย` / `English`** ได้ทันที

### 🌙 โทนมืด (Dark Mode)
![Tela Studio Pro Dark Mode](./ui-dark.jpg)

### ☀️ โทนสว่าง (Light Mode)
![Tela Studio Pro Light Mode](./ui-light.jpg)

---

## 💻 สเปกคอมพิวเตอร์ขั้นต่ำและสเปกแนะนำ (System Requirements)

| หมวดหมู่ | ขั้นต่ำสุด — คอมตั้งโต๊ะ (Desktop) | ขั้นต่ำสุด — โน้ตบุ๊ก (Laptop)* | สเปกแนะนำ (ทำงานลื่นไหลเต็มสปีด) |
| :--- | :--- | :--- | :--- |
| **การ์ดจอ (NVIDIA RTX)** | RTX 2060 / 3050 (8 GB) *(หรือ 6 GB แบบตั้งเพดาน VRAM)* | RTX 3060 Laptop / RTX 4050 (6–8 GB) | RTX 3060 12GB / RTX 4070+ หรือ **RTX 5070 Ti / 5080 / 5090 (NVFP4)** |
| **แรมเครื่อง (System RAM)** | 16 GB *(ตั้ง Pagefile บน SSD 32–48 GB)* | 16 GB *(ตั้ง Pagefile บน SSD 32–48 GB)* | **32 GB – 64 GB** |
| **ซีพียู (CPU)** | Core i3/i5 Gen 10+ หรือ Ryzen 5 3600+ | Core i5-11400H+ หรือ Ryzen 5 5600H+ | Core i5/i7 Gen 12+ หรือ Ryzen 7 5800X+ |
| **พื้นที่เก็บข้อมูล (SSD)** | SSD ว่าง 65 GB+ *(ห้ามวางบน HDD จานหมุน)* | NVMe SSD ว่าง 65 GB+ | **NVMe M.2 SSD ว่าง 100 GB+** |
| **ระบบ & ไดรเวอร์** | Windows 10/11 หรือ Linux (64-bit) · Driver 570+ | Windows 10/11 หรือ Linux (64-bit) · Driver 570+ | **Windows 11 / Ubuntu 22.04+ · Driver 572.xx+** |

*\*โน้ตบุ๊กควรเสียบสายชาร์จไฟ (AC Adapter) ทุกครั้งขณะสั่งเรนเดอร์ · ไม่รองรับการ์ดจอ VRAM 4 GB ลงไป, ค่าย AMD / Intel Arc และเครื่อง Mac*

---

## 📥 ดาวน์โหลด (Download)

👉 **หน้า Release ล่าสุด:** [https://github.com/pong159/Tela-Studio-Pro-Portable/releases/latest](https://github.com/pong159/Tela-Studio-Pro-Portable/releases/latest)

*(ในหน้า Release มีไฟล์ `Tela_studio_pro_portable.zip` สำหรับ **Windows**, `Tela_studio_pro_linux.tar.gz` สำหรับ **Linux / Ubuntu / Cloud GPU** และไฟล์คู่มือภาษาไทย `Tela_Studio_Pro_User_Guide.pdf`)*

---

## 🛠️ วิธีติดตั้งและอัปเกรดบน Windows (ใน 3 ขั้นตอน)

1. **แตกไฟล์ (Unzip) `Tela_studio_pro_portable.zip`:**
   - **ติดตั้งใหม่ครั้งแรก:** แตกไฟล์ลงไดรฟ์ที่มีพื้นที่ว่าง เช่น `D:\Tela_studio_pro_portable`
   - **ผู้ที่มีเวอร์ชันเดิมอยู่แล้ว:** คลิกขวา **แตกไฟล์ (Unzip) ทับโฟลเดอร์เดิม `D:\Tela_studio_pro_portable` ได้เลยทันที** — โมเดลที่เคยโหลดไว้, ไฟล์ผลงาน, Preset, Google API Key และการตั้งค่าเดิมทั้งหมดจะอยู่ครบ 100% *(หลังจากนี้สามารถกดอัปเดตผ่านเมนู `⚙ → 🔄 เช็คเวอร์ชั่น` ในแอปได้เลยโดยไม่ต้องโหลดไฟล์ `.zip` ใหม่อีก)*
2. **ดับเบิลคลิก `Setup_and_Check_System.bat` (ครั้งแรกครั้งเดียว):** ตรวจสอบการ์ดจอ เชื่อมโฟลเดอร์โมเดล และสร้างไอคอนทางลัดบนหน้าจอ Desktop
3. **ดับเบิลคลิก `Start_Tela_Studio_Pro.bat`:** เลือกโหมดในหน้าต้อนรับเริ่มต้น (`มี ComfyUI` หรือ `ไม่มี ComfyUI`) แล้วกดดาวน์โหลดโมเดลที่จำเป็นในคลิกเดียว พร้อมเริ่มสร้างผลงานได้ทันที!

---

## 🐧 วิธีติดตั้งและใช้งานบน Linux / Ubuntu / RunPod / Vast.ai

**วิธีที่ 1 — คำสั่งเดียวจบ (ติดตั้ง + ดาวน์โหลด Linux Engine ตรงรุ่นไดรเวอร์ + เปิด Web UI อัตโนมัติ):**
```bash
curl -fsSL https://raw.githubusercontent.com/pong159/Tela-Studio-Pro-Portable/main/install_linux.sh | bash
```

**วิธีที่ 2 — แตกไฟล์จาก `Tela_studio_pro_linux.tar.gz` เอง:**
```bash
tar -xzf Tela_studio_pro_linux.tar.gz
cd Tela_studio_pro_portable
./Start_Tela_Studio_Pro.sh
```
- ครั้งแรกสคริปต์จะเช็กเวอร์ชัน NVIDIA Driver อัตโนมัติ (`>= 572` ดึง `cu134`, `< 572` ดึง `cu128`) และดาวน์โหลดเอ็นจิน `bin/tela` สำหรับ Linux จาก `sfumato-ai/tela` มาติดตั้งให้เองทันที
- บน **RunPod / Vast.ai** ระบบจะเปิดรับการเชื่อมต่อพอร์ต `7865` (`0.0.0.0:7865`) ให้อัตโนมัติ (หรือสั่งเองด้วย `TELA_STUDIO_HOST=0.0.0.0 ./Start_Tela_Studio_Pro.sh`) และรองรับการอัปเดต Engine + UI ในคลิกเดียวผ่านเมนู `⚙ → 🔄 เช็คเวอร์ชั่น` เหมือนบน Windows ทุกประการ

---

## 🙏 เครดิตและสิทธิ์การใช้งาน (Credits & License)

- **Web UI, Portable Studio & Auto-Downloader (MIT License):** Modified by **Khumsub Reel (`@khumsubreel`)** — [Facebook](https://www.facebook.com/KhumsubReel) · [YouTube](https://www.youtube.com/@khumsubreel)
- **Core C++/CUDA Inference Engine (`tela.exe` · Business Source License 1.1):** [sfumato-ai/tela](https://github.com/sfumato-ai/tela)
