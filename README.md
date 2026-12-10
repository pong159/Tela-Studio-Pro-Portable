# Tela Studio Pro | Minimax H3 (Portable Edition)

> **Web UI ภาษาไทยแบบครบวงจร** สำหรับสร้างวิดีโอพร้อมเสียงพูด (Ref2VA / FL2VA / Storyboard / Inpaint & FaceFix) และภาพนิ่งความละเอียดสูง 16.8 MP บน Windows + NVIDIA RTX — **Modified by: Khumsub Reel (@khumsubreel)**

[![Download Latest Release](https://img.shields.io/badge/⬇_ดาวน์โหลดเวอร์ชันล่าสุด-Tela_studio_pro_portable.zip-2563eb?style=for-the-badge)](https://github.com/pong159/Tela-Studio-Pro-Portable/releases/latest)
[![Releases Page](https://img.shields.io/badge/📦_หน้า_Releases_ทั้งหมด-GitHub_Releases-0f766e?style=for-the-badge)](https://github.com/pong159/Tela-Studio-Pro-Portable/releases)

---

## ตัวอย่างหน้าจอโปรแกรม (User Interface)

รองรับการสลับธีม **โทนมืด (Dark Mode)** และ **โทนสว่าง (Light Mode)** ได้ทันทีจากปุ่มมุมบนขวา

### 🌙 โทนมืด (Dark Mode)
![Tela Studio Pro - Dark Mode](./ui-dark.jpg)

### ☀️ โทนสว่าง (Light Mode)
![Tela Studio Pro - Light Mode](./ui-light.jpg)

---

## ดาวน์โหลด (Download)

👉 **ไปที่หน้า Release เพื่อดาวน์โหลดไฟล์พกพา (`.zip`) และคู่มือ PDF:**  
🔗 **https://github.com/pong159/Tela-Studio-Pro-Portable/releases/latest**

*(ในหน้า Release มีไฟล์ `Tela_studio_pro_portable.zip` และคู่มือภาษาไทย `คู่มือการติดตั้งและใช้งาน_Tela_Studio_Pro.pdf` ให้ดาวน์โหลดครบชุด)*

---

## ความสามารถเด่น (Key Features)

- **3 โหมดสร้างผลงานหลัก:** `✨ Ref2VA` (วิดีโอ+เสียงพูดจากภาพ/วิดีโอ/เสียงเรฟ), `🎞️ FL2VA` (Text-to-Video, คีย์เฟรมเปิด-ปิด และ Seamless Loop), `🖼️ Image Still` (ภาพนิ่ง 16.8 MP พร้อม Ostris 2D VAE)
- **⚡ โหมดค้างโมเดลในแรม (`🔥 Warm Engine`) & `Ref Cache (DnA)`:** ลดเวลาโหลดโมเดลซ้ำทุกรอบ ประหยัดเวลา 15–40 วินาที/คลิป
- **✨ แปลงภาษาไทย → H3 Prompt อัตโนมัติ (Gemini API + สกิล `minimax-h3-prompter`):** คิดบทสนทนา `<d>[TH] ... </d>` แบ่ง 3–5 ช็อต กำกับดนตรี และจับคู่เสียงเรฟอัตโนมัติ
- **🎞️ คลิปลองเทคยาว `20s – 60s` & `🎬 หลายช็อต (Storyboard)`:** ใช้ VRAM เท่าคลิปสั้น พร้อมตัวคั่นจังหวะ `||` ไม่ให้พูดประโยคซ้ำ
- **🖌️ แก้เฉพาะจุด Inpaint, วาดมาสก์ & ซ่อมใบหน้าชัด (`--facefix`):** ครอปเฉพาะใบหน้ามาเรนเดอร์ความละเอียดสูงแล้วเกลี่ยกลับพร้อมรักษาเสียงพูดเดิม
- **📥 ฝัง Metadata & JSON Workflow คู่ในไฟล์ `.mp4` / `.png` อัตโนมัติ:** ลากไฟล์โยนเข้า **Tela Studio Pro** เพื่อดึงค่ากลับมาแก้ไขต่อ หรือลากโยนเข้า **ComfyUI Canvas** เพื่อกางผังโหนดทันที
- **⚙ System Settings & แปลงโมเดล `NVFP4 / INT4` ในคลิกเดียว:** แปลงโมเดล `INT8` เป็น `NVFP4` (RTX 50) หรือ `INT4` (RTX 30/40/50) เพื่อเร่งความเร็ว ~1.5–2× และลดการใช้ VRAM

---

## วิธีติดตั้งและใช้งานใน 3 ขั้นตอน

1. **วางโฟลเดอร์คู่กับ ComfyUI Portable:** ดาวน์โหลดและแตกไฟล์ `Tela_studio_pro_portable.zip` จากหน้า [Releases](https://github.com/pong159/Tela-Studio-Pro-Portable/releases/latest) ไว้คู่กับ `ComfyUI_windows_portable` (เช่น `D:\Tela_studio_pro_portable` คู่กับ `D:\ComfyUI_windows_portable`)
2. **ดับเบิลคลิก `Setup_and_Check_System.bat` (ครั้งแรกครั้งเดียว):** ระบบจะตรวจรุ่นการ์ดจอ เชื่อมต่อโฟลเดอร์ `ComfyUI\models` ให้อัตโนมัติ ตรวจเช็กไฟล์โมเดลที่จำเป็น และสร้างทางลัดบนหน้าจอ Desktop
3. **ดับเบิลคลิก `Start_Tela_Studio_Pro.bat`:** เปิดใช้งานผ่านเบราว์เซอร์ได้ทันที *(สามารถดูรายการโมเดลและลิงก์ดาวน์โหลดทั้งหมดได้ในไฟล์ `คู่มือการติดตั้งและใช้งาน_Tela_Studio_Pro.pdf`)*

---

## เครดิต (Credits)
- **Modified & Thai Studio UI:** Khumsub Reel (`@khumsubreel`)
- **Core Inference Engine (`tela.exe`):** [sfumato-ai/tela](https://github.com/sfumato-ai/tela)
