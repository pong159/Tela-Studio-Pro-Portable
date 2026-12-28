# Tela Studio Pro | Minimax H3 & Ideogram 4.6 (Portable Edition v1.4.1)

> **📢 ใช้งานฟรีตลอดไป & พัฒนาปรับปรุงต่อเนื่อง (Free Forever):**
> **Tela Studio Pro** เปิดให้ใช้งาน**ฟรีตลอดชีพ ไม่มีค่าใช้จ่ายรายเดือน และไม่ติดลายน้ำ** พร้อม**ค่อยๆ พัฒนาปรับปรุงเสถียรภาพ แก้ไขปัญหา และอัปเดตเวอร์ชันอย่างต่อเนื่อง** (ปัจจุบัน **`v1.4.1`**) — สามารถกดรับอัปเดตเวอร์ชันล่าสุดได้ทันทีในคลิกเดียวผ่านเมนู **`⚙ → 🔄 เช็คเวอร์ชั่น`** ในโปรแกรม

> **🚀 New Project — Coming Soon:**
> รอพบกับ **โปรเจกต์สตูดิโอ AI โฉมใหม่** จาก **Khumsub Reel** เร็วๆ นี้! กดติดตามข่าววันเปิดตัวก่อนใครได้ที่ [Facebook: Khumsub Reel](https://www.facebook.com/KhumsubReel) และ [YouTube: @khumsubreel](https://www.youtube.com/@khumsubreel)

**Web UI สตูดิโอ 2 ภาษา (`ภาษาไทย` / `English` 100%) แบบพกพาครบวงจร** สำหรับสร้างวิดีโอพร้อมเสียงพูด (`Ref2VA` · `FL2VA,T2V` · `Storyboard` · `ปั่นคลิป Batch` · `Viggle Remake & Edit` · `Extend & Dub` · `Inpaint & FaceFix` · `Native C++ 2K Upscaler`) และภาพนิ่งความละเอียดสูง (`MiniMax H3-Image 16.8 MP` & `Ideogram 4.6 dev`) บน **Windows และ Linux (Ubuntu / RunPod / Vast.ai) + NVIDIA RTX** — ทำงานแบบ **Stand-alone 100%** พร้อมศูนย์ดาวน์โหลดโมเดลอัตโนมัติในตัว แม้ไม่เคยลง ComfyUI มาก่อน

**Modified by: Khumsub Reel (`@khumsubreel`)** · Core Engine: **Tela `v0.6.1`**
- 📘 **Facebook:** [https://www.facebook.com/KhumsubReel](https://www.facebook.com/KhumsubReel)
- ▶️ **YouTube:** [https://www.youtube.com/@khumsubreel](https://www.youtube.com/@khumsubreel)
- 🎬 **คลิปสอนใช้งานทีละขั้นตอน (Tutorial Playlist):** [https://youtube.com/playlist?list=PLOtXxqWwc7Tk&si=LstnubrocQrHhU01](https://youtube.com/playlist?list=PLOtXxqWwc7Tk&si=LstnubrocQrHhU01)
- 📦 **ดาวน์โหลดเวอร์ชันล่าสุด (Releases):** [https://github.com/pong159/Tela-Studio-Pro-Portable/releases/latest](https://github.com/pong159/Tela-Studio-Pro-Portable/releases/latest)

---

## 🚀 มีอะไรใหม่ในเวอร์ชัน v1.4.1 (Tela Engine v0.6.1)

- 🗣️ **แก้ต้นตอเสียงพูดภาษาไทยเพี้ยน/ตกคำ 100% (Qwen2 BPE Tokenizer Fix):** คัดกรองโทเค็นสระ/วรรณยุกต์ไทยที่ไม่ได้เทรน 1,667 รายการออกจาก `assets/qwen2-tokenizer/merges.txt` พร้อมล้างแคชพร้อมต์เก่า (`.blob`) และป้องกันไฟล์ถูกทับหลังอัปเดตเอ็นจินอัตโนมัติ ทำให้ตัวละครออกเสียงภาษาไทยชัดครบทุกคำ
- 🧠 **จับคู่ LoRA + พารามิเตอร์อัตโนมัติให้โมเดล INT8 ยอดนิยม:** รองรับสูตรจับคู่อัตโนมัติสำหรับ `Singularity Ref2VA (v1.3 / v3)`, `Official MiniMax-H3 Ref2VA`, `DenoMix Ref2VA` และ `FastH3 8-Step` พร้อมใช้ค่า `CFG 1.0` ที่เสถียรไม่เกิด Error
- ⚡ **เปิดหน้าแรก Landing Page ทันทีแบบ 0 VRAM (Pre-Server Gatekeeper):** ดับเบิลคลิก `Start_Tela_Studio_Pro.bat` เพื่อเปิดหน้าแรกในเบราว์เซอร์ทันทีโดยยังไม่สตาร์ตเซิร์ฟเวอร์หรือจอง RAM/VRAM จนกว่าจะกดปุ่ม `🚀 เข้าสู่สตูดิโอ`
- 🎛️ **เกลา UI ให้กระชับใช้งานง่ายขึ้น:** ปุ่มแปลงโมเดล 4-Bit อัตโนมัติเลือก `NVFP4` / `INT4` ตามรุ่นการ์ดจอในปุ่มเดียว, สุ่ม Seed เริ่มต้น 10 หลัก และตัดเมนูซับซ้อนที่ไม่จำเป็นออก

## 🚀 มีอะไรใหม่ในเวอร์ชัน v1.4.0 (Tela Engine v0.6.1)

- 🔌 **รองรับ AI คิดและแปลงพร้อมต์หลายค่าย (Multi-Provider AI):** เลือกสลับได้ระหว่าง **Google Gemini ★**, **NVIDIA Build API (ฟรี)**, **OpenRouter** และ **Ollama (Local ฟรี 100% ไม่ง้อเน็ต)** รองรับการส่งภาพอ้างอิงแบบ Vision เพื่อเขียนพร้อมต์แม่นยำ พร้อมดึงรายชื่อโมเดลและทดสอบเชื่อมต่อได้ทันที
- 🎭 **ป้องกันบั๊กโหมดสลับตัวละคร (`Viggle Remake`):** บล็อกการเผลอรันด้วยโมเดล H3 ปกติหรือ `viggle-remake-edit` ที่ไม่ตรงโหมด, ตรวจบังคับไฟล์คลิปท่าทาง + ภาพตัวละคร, ใช้ความละเอียด `0.38mp` มาตรฐาน, ไม่ส่ง `--shift` ทับ `--knots` และอัปเกรดปุ่มสร้าง Prompt เป็นโครงสร้าง 6 หัวข้อ `[video editing + character replacement]` (พร้อม Vision ส่องรูปตัวละคร)
- 🔄 **แก้บั๊กสลับชุดโมเดล (`NVFP4` ↔ `INT8` ↔ `INT4` / `INT4 + Plato`):** เช็คไฟล์แยกตามฟอร์แมตที่เลือกจริง ไม่เหมารวม `✓ มีแล้ว` ข้ามฟอร์แมต ซิงก์ช่องโมเดลหลักและความแม่นยำให้อัตโนมัติ และไม่ขึ้นป้าย `ขาดไฟล์` กวนใจเมื่อมีโมเดลพร้อมใช้แล้วอย่างน้อย 1 ชุด
- 🎙️ **ปรับปรุงความชัดเสียงพูดภาษาไทย:** ส่งตาราง `--knots` ของ Pika อัตโนมัติให้โมเดลที่มี `PikaFlex` ฝังในตัว (เช่น `10Eros_..._PikaFlex_0.85`) และล็อกค่า `💎 Qwen3-VL 32B เต็มพิกัด` ไม่ให้เด้งกลับเป็น Plato Key เมื่อเปลี่ยน Preset มาตรฐาน
- 🛡️ **ระบบ Retry อัตโนมัติ + 3 ลิงก์สำรองเวลาอัปเดต UI:** สลับดาวน์โหลดข้าม `raw.githubusercontent.com` → `github.com` → `cdn.jsdelivr.net` อัตโนมัติเมื่อ GitHub เกิด `HTTP 503` ชั่วคราว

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

## ❓ คำถามที่พบบ่อย (Q&A — ทั่วไป & เทคนิคพื้นฐาน)

### คำถามทั่วไป
- **Tela Studio Pro ฟรีจริงไหม จะเก็บเงินทีหลังหรือเปล่า?**
  ฟรีตลอดไป 100% ครับ เปิดให้ใช้งานได้ฟรีตลอดชีพ ไม่จำกัดรอบและไม่ติดลายน้ำ
- **โปรแกรมนี้ยังมีการพัฒนาและอัปเดตต่อไหม หากเจอ Error จะมีคนแก้ให้หรือเปล่า?**
  ยังพัฒนาปรับปรุงและดูแลต่อเนื่องครับ เราจะค่อยๆ อัปเดตแก้ไขบั๊ก ปรับจูนความเสถียร และขยับเวอร์ชันอัปเดต (เช่น `v1.4.1`, `v1.4.2`, ...) ไปเรื่อยๆ โดยกดรับอัปเดตล่าสุดได้จากเมนู `⚙ → 🔄 เช็คเวอร์ชั่น` ในโปรแกรมทันที
- **ต้องลง ComfyUI ก่อนไหม?**
  ไม่จำเป็นครับ ทำงานแบบ Stand-alone 100% (หรือหากมีโฟลเดอร์ `models` ของ ComfyUI อยู่แล้วก็เชื่อมใช้ร่วมกันได้ไม่ต้องโหลดซ้ำ)
- **ใช้บนการ์ดจอ AMD / Intel Arc หรือเครื่อง Mac ได้ไหม?**
  ยังไม่รองรับครับ ต้องใช้การ์ดจอ **NVIDIA RTX (VRAM 6–8 GB ขึ้นไป)** บน Windows 10/11 หรือ Linux (หรือเช่า Cloud GPU เช่น RunPod / Vast.ai)

### เทคนิค & แก้ปัญหาเบื้องต้น
- **การ์ดจอ VRAM 6–8 GB หรือ RAM 16 GB ตั้งค่ายังไงไม่ให้ค้าง / Error แรมเต็ม?**
  ใช้ชุดโมเดล **4-Bit INT4 + Plato Key 2B** (4.3 GB), ตั้งเพดาน VRAM ในตั้งค่าเป็น `6gb` หรือ `75%`, วางโฟลเดอร์บน **SSD/NVMe** เท่านั้น และตั้ง Pagefile บน SSD ไว้ `32–48 GB`
- **ตั้งคลิปลองเทค 30–60 วินาที ทำไมคลิปวนลูปฉากแรกซ้ำๆ?**
  ให้ใส่เครื่องหมาย `||` คั่นเหตุการณ์ทุกๆ 12–15 วินาที (เช่น คลิป 60 วิ แบ่ง 4 ช่วง) หรือใช้โหมด **🎬 หลายช็อต (Storyboard)**
- **ไม่มี Google Gemini API Key หรือโควต้าฟรีเต็ม (429) ทำยังไง?**
  สลับไปใช้ **NVIDIA Build (ฟรี)**, **OpenRouter**, หรือ **Ollama (ออฟไลน์ฟรี 100%)** ได้ในเมนู `⚙ ตั้งค่า → ผู้ให้บริการ AI`
- **อัปเดตแพตช์แก้บั๊กแล้ว โมเดล / คีย์ API / Preset จะหายไหม?**
  ไม่หาย 100% ครับ ระบบอัปเดตเฉพาะไฟล์แพตช์ และสำรองการตั้งค่าทั้งหมดไว้ใน `%APPDATA%\TelaStudioPro`
- **เจอ Error หรือบั๊ก แจ้งได้ที่ไหน?**
  กดปุ่ม **📋 คัดลอกรายละเอียดเพื่อแจ้งปัญหา** ในหน้าต่าง **🩺 ตรวจสุขภาพเครื่อง** แล้วส่งมาทางเพจ [Facebook: Khumsub Reel](https://www.facebook.com/KhumsubReel) หรือเปิด Issue บน GitHub ได้เลย

---

## 🙏 เครดิตและสิทธิ์การใช้งาน (Credits & License)

- **Web UI, Portable Studio & Auto-Downloader (MIT License):** Modified by **Khumsub Reel (`@khumsubreel`)** — [Facebook](https://www.facebook.com/KhumsubReel) · [YouTube](https://www.youtube.com/@khumsubreel)
- **Core C++/CUDA Inference Engine (`tela.exe` · Business Source License 1.1):** [sfumato-ai/tela](https://github.com/sfumato-ai/tela)
