# Tela Studio Pro | Minimax H3 (Portable Edition v1.1.0)

> **Web UI สตูดิโอ 2 ภาษา (🇹🇭 ไทย / 🇬🇧 English 100%) แบบพกพาครบวงจร** สำหรับสร้างวิดีโอพร้อมเสียงพูด (`Ref2VA` · `FL2VA,T2V` · `Storyboard` · `Inpaint & FaceFix` · `Native C++ Upscaler`) และภาพนิ่งความละเอียดสูง `16.8 MP` บน Windows + NVIDIA RTX — **ทำงานแบบ Stand-alone 100% ได้ทันทีแม้ไม่เคยลง ComfyUI หรือ Python**  
> **Modified by: Khumsub Reel (`@khumsubreel`)**

[![Download Latest Release](https://img.shields.io/badge/⬇_ดาวน์โหลด_v1.1.0-Tela__studio__pro__portable__v1.1.0.zip-2563eb?style=for-the-badge)](https://github.com/pong159/Tela-Studio-Pro-Portable/releases/latest)
[![Releases Page](https://img.shields.io/badge/📦_หน้า_Releases_&_คู่มือ_PDF-GitHub_Releases-0f766e?style=for-the-badge)](https://github.com/pong159/Tela-Studio-Pro-Portable/releases)

---

## 🚀 มีอะไรใหม่ในเวอร์ชัน `v1.1.0` (What's New)

- **📦 Stand-alone 100% (`python_embeded` ในตัว):** แนบ Python 3.12 มาให้ในชุดเดียว เปิดรันได้ทันทีแม้เครื่องไม่เคยติดตั้ง ComfyUI หรือ Python มาก่อน *(หรือใครมี ComfyUI / เก็บโมเดลแยกไดรฟ์ เช่น `D:\ssd_model` ก็เชื่อมแชร์โฟลเดอร์โมเดลได้ทันทีไม่ต้องโหลดซ้ำ)*
- **🧠 ระบบแปลงพร้อมต์สลับอัตโนมัติ (Hybrid Prompt Compiler):** กดปุ่ม `✨ แปลงไทย → H3 Prompt` ใช้งานได้ทันทีโดย**ไม่บังคับใส่ API Key**
  - **Online (มี Google API Key + ต่อเน็ต):** ใช้สมอง **Gemini AI** อ่านสกิล `h3-prompt-writing` แปลเนื้อเรื่องซับซ้อน ส่องดูรูปภาพอ้างอิงจริง และแต่งบทพูดแบ่ง 3–5 ช็อต (พร้อมสลับรุ่น Gemini 3.x / 2.5 Flash สำรองอัตโนมัติเมื่อรุ่นหลักคนใช้แน่น)
  - **Offline อัตโนมัติ (ไม่ใส่คีย์ / เน็ตหลุด / โควตาเต็ม):** สลับมาใช้ **`Offline H3 Builder`** ในตัวโปรแกรมทันทีโดยไม่ขึ้น Error บล็อก จัดโครงสร้าง H3 ทั้ง 6 โหมด ผูก `<Subject 1..N>` / `<Picture 1..N>` / `<Audio 1..N>` และหุ้มบทพูดไทย `<d>[TH] ...</d>` ให้อัตโนมัติ
- **🌐 รองรับ 2 ภาษาเต็มรูปแบบ:** สลับหน้าจอ `🇹🇭 ภาษาไทย` หรือ `🇬🇧 English (100%)` ได้ในคลิกเดียวที่เมนู `⚙ ตั้งค่าระบบ`
- **🌿 3 โหมดสีพร้อมจำค่าอัตโนมัติ:** `🌙 มืด (Dark)` · `🌿 สบายตา (Comfort — โทน Neutral Studio Graphite แบบ Kling / Meta)` · `☀️ สว่าง (Light)`
- **⚡ รองรับฟีเจอร์ Tela Core `v0.5.19` ครบชุด:**
  - **Native C++ Upscaler (`--upscaler`):** ขยายความคมชัดวิดีโอและภาพนิ่ง `×2 / ×4` ด้วย `RelayVSR` (~3–5 วินาที) หรือ `SeedVR2` จบในตัวโดยไม่ต้องพึ่ง ComfyUI
  - **เมนู `⚙ → เช็คเวอร์ชั่น`:** เช็กและอัปเดต `Tela Core Engine` เป็นเวอร์ชันใหม่ได้ในคลิกเดียว พร้อมสรุปรายการอัปเดตย่อ
  - **ระบบยืนยันก่อนแปลงโมเดล 4-Bit:** ป้องกันการเผลอกดแปลงโมเดล `NVFP4 / INT4` โดยไม่ตั้งใจ และปรับปรุงคู่มือ PDF `v1.1.0` ใหม่ให้อ่านโปร่งสบายตา

---

## 🖥️ ตัวอย่างหน้าจอโปรแกรม (User Interface)

รองรับการสลับธีม **3 โหมดสี (`🌙 มืด` · `🌿 สบายตา` · `☀️ สว่าง`)** และสลับภาษา **ไทย / English**

### 🌙 โทนมืด (Dark Mode)
![Tela Studio Pro - Dark Mode](./ui-dark.jpg)

### ☀️ โทนสว่าง (Light Mode)
![Tela Studio Pro - Light Mode](./ui-light.jpg)

---

## 📥 ดาวน์โหลด (Download)

👉 **ไปที่หน้า Release เพื่อดาวน์โหลดไฟล์พกพา (`.zip`) และคู่มือ PDF ฉบับล่าสุด (`v1.1.0`):**  
🔗 **https://github.com/pong159/Tela-Studio-Pro-Portable/releases/latest**

*(ในหน้า Release มีไฟล์ `Tela_studio_pro_portable_v1.1.0.zip` และคู่มือภาษาไทย `คู่มือการติดตั้งและใช้งาน_Tela_Studio_Pro_v1.1.0.pdf` พร้อมลิงก์ดาวน์โหลดโมเดลครบทุกตัว)*

---

## ✨ ความสามารถเด่นทั้งหมด (Key Features)

- **3 แท็บโหมดสร้างผลงานหลัก:**
  - `✨ Ref2VA` — สร้างวิดีโอพร้อมเสียงพูดภาษาไทย/หลายภาษา อ้างอิงใบหน้า/ชุด/ฉาก `<Picture 1..N>`, ท่าทาง `<Video 1..N>` และโคลนน้ำเสียงพูด `<Audio 1..N>` หรือ `RefMod`
  - `🎞️ FL2VA,T2V` — สร้างวิดีโอจากข้อความล้วน (`T2V`), กำหนดเฟรมเปิด-ปิด (`I2VA / FL2VA`) และทำคลิปวนลูปเนียน (`Seamless Loop`)
  - `🖼️ Image` — สร้างภาพนิ่งความละเอียดสูงพิเศษ `16.8 MP` พร้อม `Ostris 2D Image VAE`
- **🔥 Warm Engine (`tela serve`) & พรีวิวด่วน `pi-H3 DWD`:** ค้างโมเดลในหน่วยความจำ ลดเวลาโหลดซ้ำ 15–40 วินาที/รอบ และพรีวิวองค์ประกอบภาพ+เสียงใน 2–4 สเต็ป
- **🎞️ คลิปลองเทคยาว `20s – 60s` & `🎬 หลายช็อต (Storyboard)`:** สร้างวิดีโอยาวต่อเนื่องโดยกิน VRAM เท่าคลิปสั้น พร้อมตัวคั่นจังหวะ `||`
- **🖌️ แก้เฉพาะจุด Inpaint, วาดมาสก์บนจอ & ซ่อมใบหน้า (`--facefix`):** ครอปเฉพาะจุดหรือใบหน้าระยะไกลมาซ่อมให้คมชัดเร็วขึ้น 3–7× พร้อมคงเสียงพูดเดิม
- **📥 ฝัง Dual Metadata & ComfyUI JSON Workflow ในไฟล์ `.mp4` / `.png` อัตโนมัติ:** ลากไฟล์ผลลัพธ์โยนกลับเข้า **Tela Studio Pro** เพื่อดึงการตั้งค่าทั้งหมดกลับมา หรือโยนเข้าหน้า **ComfyUI Canvas** เพื่อกางโหนดได้ทันที
- **⚡ แปลงโมเดล `4-Bit (NVFP4 / INT4)` ในคลิกเดียว:** แปลงโมเดล `INT8` เป็น `NVFP4` (เฉพาะ RTX 50) หรือ `INT4` (RTX 30 / 40 / 50) เร่งสปีด ~1.5–2× และประหยัด VRAM

---

## 🛠️ วิธีติดตั้งและใช้งานใน 3 ขั้นตอน

1. **แตกไฟล์ `.zip` ลงไดรฟ์ใดก็ได้:** เช่น `D:\Tela_studio_pro_portable`
   - *กรณีมี ComfyUI อยู่แล้ว:* วางไว้ไดรฟ์เดียวกัน (หรือชี้พาธไปโฟลเดอร์เก็บโมเดล เช่น `D:\my_model` ใน `⚙ ตั้งค่าระบบ`) เพื่อแชร์โมเดลอัตโนมัติโดยไม่ต้องโหลดซ้ำ
   - *กรณี Stand-alone (ไม่มี ComfyUI):* นำไฟล์โมเดลไปวางในโฟลเดอร์ย่อยของ `Tela_studio_pro_portable\models\` (`vae`, `text_encoders`, `diffusion_models`, `loras`) ได้โดยตรง
2. **ดับเบิลคลิก `Setup_and_Check_System.bat` (ครั้งแรกครั้งเดียว):** ตรวจสอบการ์ดจอ NVIDIA RTX เชื่อมโฟลเดอร์โมเดล เช็กรายการไฟล์โมเดลที่จำเป็น และ สร้างทางลัดบนหน้าจอ Desktop (ถ้าต้องการสร้าง)
3. **ดับเบิลคลิก `Start_Tela_Studio_Pro.bat`:** เปิดใช้งานสตูดิโอได้ทันที *(ดูตารางลิงก์ดาวน์โหลดโมเดลและวิธีใช้งานทุกปุ่มอย่างละเอียดได้ในไฟล์ `คู่มือการติดตั้งและใช้งาน_Tela_Studio_Pro_v1.1.0.pdf`)*

---

## 🙏 เครดิต (Credits)
- **Modified & Bilingual Studio Web UI:** FB: Khumsub Reel (`@khumsubreel`)
- **Core C++/CUDA Inference Engine (`tela.exe`):** [sfumato-ai/tela](https://github.com/sfumato-ai/tela)
