Tela Studio Pro | Minimax H3 (Portable Edition)

Web UI สตูดิโอ 2 ภาษา (🇹🇭 ไทย / 🇬🇧 English 100%) แบบพกพาครบวงจร สำหรับสร้างวิดีโอพร้อมเสียงพูด (Ref2VA · FL2VA,T2V · Storyboard · Inpaint & FaceFix · Native C++ Upscaler) และภาพนิ่งความละเอียดสูง 16.8 MP บน Windows + NVIDIA RTX — ทำงานแบบ Stand-alone 100% ได้ทันทีแม้ไม่เคยลง ComfyUI หรือ Python
Modified by: Khumsub Reel (@khumsubreel)

   

🚀 มีอะไรใหม่ในเวอร์ชัน v1.2.0 (What's New)
🔄 อัปเดตหน้าเว็บ UI ย่อยในคลิกเดียว (Lightweight OTA UI Updater): กด ⚙ → เช็คเวอร์ชั่น เพื่ออัปเดตได้ทั้ง Tela Core Engine (bin\) และ Tela Studio Pro Web UI (studio\) โดยดึงเฉพาะไฟล์ย่อยที่แก้ไขจาก GitHub ไม่ต้องเสียเวลาโหลดไฟล์ .zip ใหญ่ซ้ำในอนาคต
👻 โหมดทำงานเบื้องหลังไร้หน้าต่างสีดำ (pythonw.exe): เปิดโปรแกรมผ่าน Start_Tela_Studio_Pro.bat แล้วหน้าต่าง CMD สีดำจะปิดตัวเองอัตโนมัติ เซิร์ฟเวอร์รันเงียบในพื้นหลัง และเมื่อเลิกใช้งานสามารถกด ⚙ → ⏻ ปิดโปรแกรม (คืน VRAM) บนหน้าเว็บได้ทันที
🎛️ ตั้งค่าเพดานการใช้ VRAM ใน System Settings (รองรับ % และ GB): กำหนดเพดาน VRAM ถาวรได้ทั้งแบบเปอร์เซ็นต์ (50%, 60%, 75%, 85% ของ VRAM การ์ดจอ) และแบบ GB ครอบคลุมทั้งโหมดเรนเดอร์, Upscaler และ Warm Engine
🔒 จดจำ API Key, โทนมืด/สบายตา/สว่าง และภาษาถาวร (%APPDATA%): สำรองค่าสำคัญไว้นอกโฟลเดอร์โปรแกรมอัตโนมัติ ต่อให้แตกไฟล์ .zip เวอร์ชันใหม่วางทับโฟลเดอร์เดิม คีย์และโทนหน้าจอที่เลือกไว้ก็ไม่หาย
⚡ มาพร้อมเอ็นจิน Tela Core v0.5.20 ล่าสุด: รองรับการ์ดจอตระกูล Turing (RTX 20 Series), ขยายภาพ/วิดีโอ RelayVSR ×4, ControlNet-Union v2, --dial Steering Vectors และปรับปรุงการเล่นคลิปหลังเรนเดอร์
จุดเด่นหลักจาก v1.1.0 ที่รวมอยู่ในชุดนี้ครบถ้วน
📦 Stand-alone 100% (python_embeded ในตัว): แนบ Python 3.12 มาให้ในชุดเดียว เปิดรันได้ทันทีแม้เครื่องไม่เคยติดตั้ง ComfyUI หรือ Python มาก่อน (หรือใครมี ComfyUI / เก็บโมเดลแยกไดรฟ์ เช่น D:\My_model ก็เชื่อมแชร์โฟลเดอร์โมเดลได้ทันทีไม่ต้องโหลดซ้ำ)
🧠 ระบบแปลงพร้อมต์สลับอัตโนมัติ (Hybrid Prompt Compiler): กดปุ่ม ✨ แปลงไทย → H3 Prompt ใช้งานได้ทันทีทั้ง Online (Gemini AI) และ Offline (Offline H3 Builder ในตัวโปรแกรม)
🌐 รองรับ 2 ภาษา (🇹🇭 ไทย / 🇬🇧 English 100%) และ 3 โหมดสี (🌙 มืด · 🌿 สบายตา · ☀️ สว่าง)
🖥️ ตัวอย่างหน้าจอโปรแกรม (User Interface)

รองรับการสลับธีม 3 โหมดสี (🌙 มืด · 🌿 สบายตา · ☀️ สว่าง) และสลับภาษา ไทย / English ได้ทันทีจากมุมบนขวา

🌙 โทนมืด (Dark Mode)

Preview unavailable

☀️ โทนสว่าง (Light Mode)

Preview unavailable

💻 สเปกคอมพิวเตอร์ขั้นต่ำและสเปกแนะนำ (System Requirements)
หมวดหมู่	ขั้นต่ำสุด — คอมตั้งโต๊ะ (Desktop)	ขั้นต่ำสุด — โน้ตบุ๊ก (Laptop)*	สเปกแนะนำ (ทำงานลื่นไหลเต็มสปีด)
การ์ดจอ (NVIDIA RTX)	RTX 2060 / 3050 (8 GB) (หรือ 6 GB แบบเค้นสุด)	RTX 3060 Laptop (6 GB) / RTX 4050 (6 GB)	RTX 3060 12GB / RTX 4070+ หรือ RTX 5070 Ti / 5080 / 5090 (NVFP4)
แรมเครื่อง (System RAM)	16 GB (ต้องตั้ง Pagefile บน SSD 32–48 GB)	16 GB (ต้องตั้ง Pagefile บน SSD 32–48 GB)	32 GB – 64 GB
ซีพียู (CPU)	Core i3/i5 Gen 10+ หรือ Ryzen 5 3600+	Core i5-11400H+ หรือ Ryzen 5 5600H+	Core i5/i7 Gen 12+ หรือ Ryzen 7 5800X+
พื้นที่เก็บข้อมูล (SSD)	SSD ว่าง 60 GB+ (ห้ามวางบน HDD จานหมุน)	NVMe SSD ว่าง 60 GB+	NVMe M.2 SSD ว่าง 100 GB+
ระบบ & ไดรเวอร์	Windows 10/11 (64-bit) · Driver 570.xx+	Windows 10/11 (64-bit) · Driver 570.xx+	Windows 11 (64-bit) · Driver 572.xx+

*โน้ตบุ๊กควรเสียบสายชาร์จไฟ (AC Adapter) ทุกครั้งขณะสั่งเรนเดอร์

⛔ สเปกที่ไม่รองรับ: การ์ดจอ VRAM 4 GB ลงไป (เช่น Laptop RTX 3050 4GB / GTX 1650), การ์ดจอค่าย AMD Radeon / Intel Arc / ออนบอร์ด และเครื่อง Mac (เอ็นจินใช้ CUDA ของการ์ดจอ NVIDIA RTX 20 / 30 / 40 / 50 Series)
💡 คำแนะนำสำหรับเครื่องสเปกขั้นต่ำ (VRAM 6–8 GB / RAM 16 GB):
เลือกใช้ชุดโมเดลหลักและ Text Encoder รุ่น INT4 คู่กับ LoRA เร่งความเร็ว AnyFlow2 4-Step (ห้ามใช้ไฟล์ NVFP4 ซึ่งรองรับเฉพาะ RTX 50)
เปิด ⚙ ตั้งค่าระบบ → 📁 โฟลเดอร์ & ระบบ → ตั้งเพดาน VRAM Limit = 50% หรือ 75% (หรือ 4 GB / 6 GB)
เริ่มเรนเดอร์คลิปสั้น 3–6 วินาที ที่ความละเอียด 0.59 MP (1024×576) แล้วกดปุ่ม ⚡ อัพสเกล ×2 (RelayVSR) ขยายให้คมชัดภายหลัง
📥 ดาวน์โหลด (Download)

👉 🔗 หน้า Release ล่าสุด: https://github.com/pong159/Tela-Studio-Pro-Portable/releases/latest

(ในหน้า Release มีไฟล์ Tela_studio_pro_portable.zip และคู่มือภาษาไทย Tela_Studio_Pro_User_Guide.pdf พร้อมลิงก์ดาวน์โหลดโมเดลครบทุกตัว)

✨ ความสามารถเด่นทั้งหมด (Key Features)
3 แท็บโหมดสร้างผลงานหลัก:
✨ Ref2VA — สร้างวิดีโอพร้อมเสียงพูดภาษาไทย/หลายภาษา อ้างอิงใบหน้า/ชุด/ฉาก <Picture 1..N>, ท่าทาง <Video 1..N> และโคลนน้ำเสียงพูด <Audio 1..N> หรือ RefMod
🎞️ FL2VA,T2V — สร้างวิดีโอจากข้อความล้วน (T2V), กำหนดเฟรมเปิด-ปิด (I2VA / FL2VA) และทำคลิปวนลูปเนียน (Seamless Loop)
🖼️ Image — สร้างภาพนิ่งความละเอียดสูงพิเศษ 16.8 MP พร้อม Ostris 2D Image VAE
🔥 Warm Engine (tela serve) & พรีวิวด่วน pi-H3 DWD: ค้างโมเดลในหน่วยความจำ ลดเวลาโหลดซ้ำ 15–40 วินาที/รอบ และพรีวิวองค์ประกอบภาพ+เสียงใน 2–4 สเต็ป
🎞️ คลิปลองเทคยาว 20s – 60s & 🎬 หลายช็อต (Storyboard): สร้างวิดีโอยาวต่อเนื่องโดยกิน VRAM เท่าคลิปสั้น พร้อมตัวคั่นจังหวะ ||
🖌️ แก้เฉพาะจุด Inpaint, วาดมาสก์บนจอ & ซ่อมใบหน้า (--facefix): ครอปเฉพาะจุดหรือใบหน้าระยะไกลมาซ่อมให้คมชัดเร็วขึ้น 3–7× พร้อมคงเสียงพูดเดิม
📥 ฝัง Dual Metadata & ComfyUI JSON Workflow ในไฟล์ .mp4 / .png อัตโนมัติ: ลากไฟล์ผลลัพธ์โยนกลับเข้า Tela Studio Pro เพื่อดึงการตั้งค่าทั้งหมดกลับมา หรือโยนเข้าหน้า ComfyUI Canvas เพื่อกางโหนดได้ทันที
⚡ แปลงโมเดล 4-Bit (NVFP4 / INT4) ในคลิกเดียว: แปลงโมเดล INT8 เป็น NVFP4 (เฉพาะ RTX 50) หรือ INT4 (RTX 30 / 40 / 50) เร่งสปีด ~1.5–2× และประหยัด VRAM
🛠️ วิธีติดตั้งและใช้งานใน 3 ขั้นตอน
แตกไฟล์ Tela_studio_pro_portable.zip ลงไดรฟ์ใดก็ได้: เช่น D:\Tela_studio_pro_portable
กรณีอัปเดตจากเวอร์ชันเดิม: แตกไฟล์วางทับโฟลเดอร์เดิมได้เลย โมเดล, ผลงาน, API Key และโทนสีหน้าจอเดิมจะอยู่ครบอัตโนมัติ (และตั้งแต่ v1.2.0 เป็นต้นไป สามารถกดอัปเดต UI ย่อยได้โดยตรงจากเมนู ⚙ → เช็คเวอร์ชั่น)
กรณีมี ComfyUI อยู่แล้ว: วางไว้ไดรฟ์เดียวกัน (หรือชี้พาธไปโฟลเดอร์เก็บโมเดล เช่น D:\My_model ใน ⚙ ตั้งค่าระบบ) เพื่อแชร์โมเดลอัตโนมัติโดยไม่ต้องโหลดซ้ำ
กรณี Stand-alone (ไม่มี ComfyUI): นำไฟล์โมเดลไปวางในโฟลเดอร์ย่อยของ Tela_studio_pro_portable\models\ (vae, text_encoders, diffusion_models, loras) ได้โดยตรง
ดับเบิลคลิก Setup_and_Check_System.bat (ครั้งแรกครั้งเดียว): ตรวจสอบการ์ดจอ NVIDIA RTX เชื่อมโฟลเดอร์โมเดล เช็กรายการไฟล์โมเดลที่จำเป็น และสร้างทางลัดบนหน้าจอ Desktop
ดับเบิลคลิก Start_Tela_Studio_Pro.bat: เซิร์ฟเวอร์จะรันเบื้องหลังเงียบๆ โดยไม่มีหน้าต่างดำค้าง และเปิดหน้าเว็บสตูดิโอขึ้นมาทันที (เมื่อเลิกใช้งานกด ⚙ → ⏻ ปิดโปรแกรม (คืน VRAM) บนหน้าเว็บได้เลย · ดูลิงก์ดาวน์โหลดโมเดลและวิธีใช้งานละเอียดได้ใน Tela_Studio_Pro_User_Guide.pdf)
🙏 เครดิต (Credits)
Modified & Bilingual Studio Web UI: Khumsub Reel (@khumsubreel)
Core C++/CUDA Inference Engine (tela.exe): sfumato-ai/tela
