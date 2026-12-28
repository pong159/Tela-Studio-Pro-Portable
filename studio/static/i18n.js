// Tela Studio Pro — UI Internationalization Engine (Thai default / 100% English)
(() => {
  "use strict";

  const STORAGE_KEY = "ui-lang";
  const TH_RE = /[\u0e00-\u0e7f]/;
  const TRANSLATABLE_ATTRS = ["title", "placeholder", "aria-label", "alt", "label", "data-desc"];
  const VALID_LANG_CODES = new Set(
    (window.TELA_I18N_LANGUAGES || [{ code: "en" }, { code: "th" }]).map((l) => l.code)
  );
  const LEADING_ICON_RE = /^((?:[\u2600-\u27BF\u2300-\u23FF\u2B00-\u2BFF\u2190-\u21FF\u25A0-\u25FF\u2022✓✖✕▾▴→←]|[\uD83C-\uDBFF][\uDC00-\uDFFF])[\uFE0E\uFE0F\u200D]*(?:\s+))([\s\S]+)$/;

  function normalizeLangCode(raw, fallback = "en") {
    const c = String(raw || "").trim().toLowerCase();
    return VALID_LANG_CODES.has(c) ? c : fallback;
  }

  // Exact normalized Thai -> English phrase dictionary (covers 100% of index.html & static UI labels)
  const EXACT_EN = {
    // Mixed-HTML inline fragments
    "(~21 GB) ให้เป็น": "(~21 GB) into",
    "(จำเป็นเพื่อให้ Gemini AI อ่านสกิล": "(Required for Gemini AI to load skill",
    "(ส่วนโหมดภาพนิ่ง": "(Image mode",
    "(ใกล้เคียง Full HD)": "(Near Full HD)",
    ") จาก Google AI Studio แล้วกด": ") from Google AI Studio, then click",
    ") จึงได้พิกเซล": ") delivering",
    ") หรือ": ") or",
    ") ให้อัตโนมัติ": ") automatically.",
    ") ได้หลายโฟลเดอร์ (บรรทัดละ 1 โฟลเดอร์) ระบบจะสแกนรวมถึงโฟลเดอร์ย่อยทั้งหมดให้อัตโนมัติ":
      ") across multiple folders (one folder path per line). Subfolders are scanned automatically.",
    "), โหมด": "),",
    "· ครอปเฉพาะมาสก์ เร็วขึ้น 3–7×": "· Crops masked region only (3–7× faster)",
    "ของ ComfyUI": "(ComfyUI)",
    "ของ Tela (NVFP4 / INT4)": "(Tela NVFP4 / INT4)",
    "คิดบทสนทนาและแบ่งช็อตอัตโนมัติ)": "and compose multi-shot dialogue automatically)",
    "ขยายภาพโดยสัดส่วนตัวละครไม่เพี้ยนครับ": "upscales cleanly without distorting anatomy.",
    "ขนาดหัวแปรง:": "Brush size:",
    "กำหนดโฟลเดอร์ที่เก็บไฟล์ LoRA (": "Configure one or more LoRA (",
    "ทับบริเวณที่ต้องการให้ AI วาดใหม่หรือซ่อมใบหน้าให้คมชัด ส่วนที่เป็นพื้นที่มืดจะถูกล็อกภาพเดิมไว้ 100%":
      "over areas you want AI to repaint or sharpen (FaceFix). Dark areas stay 100% locked to the original media.",
    "ที่ตรงอัตราส่วนที่สุดและคมชัดกว่า": "with exact aspect accuracy and sharper detail than",
    "มาตรฐาน (": "standard (",
    "ยังไม่ได้ใส่": "Missing",
    "รองรับสูงสุดถึง": "supports up to",
    "ระบบจะอัปเดตเฉพาะไฟล์เอ็นจินประมวลผลในโฟลเดอร์": "Only core engine binaries inside",
    "ระบาย": "Paint",
    "ลงตัว & สัดส่วนแม่นยำที่สุด:": "Exactly & True Aspect Ratio:",
    "ลงตัว ขนาด": "— dimensions",
    "ลงตัวทั้งโหมดวิดีโอ (": "resolutions for Video (",
    "วางรหัส": "Paste your",
    "วิธีใช้งาน": "Tutorial",
    "วิธีใช้งาน — เปิดคลิปสอนบน YouTube": "Tutorial — Open YouTube video tutorial playlist",
    "เปิดคลิปสอนวิธีใช้งานบน YouTube": "Open YouTube video tutorial playlist",
    "(มือใหม่ใช้ Google Gemini ได้เลย)": "(Beginners: pick Google Gemini)",
    "แนะนำ · สมัครง่าย มีโควต้าฟรี": "Recommended · Easy free quota",
    "ฟรีสำรอง · ใช้เวลา Gemini เต็ม": "Free backup when Gemini is full",
    "รวมทุกค่ายในคีย์เดียว": "All providers in one key",
    "ออฟไลน์ในเครื่อง ฟรี 100%": "100% free local offline",
    "💡 มือใหม่แนะนำตัวนี้เลย: สมัครง่ายสุดด้วยบัญชี Google มีโควต้าฟรี ส่องรูปอ้างอิงและคิดบทภาษาไทยแม่นที่สุด":
      "💡 Best for beginners: sign in easily with Gmail, generous free quota, most accurate Vision & Thai scriptwriting.",
    "💡 ตัวสำรองยอดนิยม: ใช้ฟรีได้หลายโมเดล (Qwen / Nemotron / DeepSeek) เหมาะสลับมาใช้ตอนโควต้า Gemini เต็ม":
      "💡 Best free backup: access multiple free models (Qwen / Nemotron / DeepSeek) whenever Gemini quota runs out.",
    "💡 เหมาะกับคนมีคีย์อยู่แล้ว: สลับใช้ได้ทั้งโมเดลฟรี (:free) และโมเดลพรีเมียมหลายค่าย (Claude / GPT / DeepSeek) ในคีย์เดียว":
      "💡 For existing OpenRouter users: switch between free (:free) and premium models (Claude / GPT / DeepSeek) in one key.",
    "💡 ฟรี 100% ไม่ง้อเน็ต: ไม่จำกัดรอบและไม่ต้องใช้คีย์ เหมาะกับคนที่ติดตั้งโปรแกรม Ollama ไว้ในเครื่องแล้ว":
      "💡 100% free offline: unlimited usage with no API key required for users running Ollama locally.",
    "🔗 รับคีย์ฟรี (Google AI Studio) ↗": "🔗 Get Free Key (Google AI Studio) ↗",
    "🔑 รับคีย์ฟรี NVIDIA Build ↗": "🔑 Get Free NVIDIA Build Key ↗",
    "🔑 รับคีย์ OpenRouter ↗": "🔑 Get OpenRouter Key ↗",
    "🦙 ดาวน์โหลด Ollama ↗": "🦙 Download Ollama ↗",
    "โหมด": "Mode",
    "สลับไปโหมดใช้ง่าย": "Switch to Simple Mode",
    "สลับไปโหมดโปร": "Switch to Pro Mode",
    "🎛️ โหมดหน้าจอ": "🎛️ UI Mode",
    "🔠 ขนาดฟอนต์": "🔠 Font Size",
    "✓ เลือกโหมดใช้ง่ายแล้ว — ปิดหน้าต่างนี้เพื่อสลับไปหน้าโหมดใช้ง่ายทันที":
      "✓ Simple Mode selected — close this dialog to switch to Simple Mode immediately",
    "✓ เลือกโหมดโปรแล้ว — ปิดหน้าต่างนี้เพื่อเปิดโหมดโปรทันที":
      "✓ Pro Mode selected — close this dialog to switch to Pro Mode immediately",
    "✓ ใช้งานโหมดนี้อยู่แล้ว": "✓ Already in this mode",
    "✓ เปลี่ยนเป็นโหมดโปรแล้ว": "✓ Switched to Pro Mode",
    "โหมดใช้ง่าย": "Simple Mode",
    "โหมดโปร": "Pro Mode",
    "🎛️ โหมดโปร": "🎛️ Pro Mode",
    "✨ โหมดใช้ง่าย": "✨ Simple Mode",
    "✨ ง่าย": "✨ Simple",
    "🎛️ โปร": "🎛️ Pro",
    "💡 คำแนะนำ": "💡 Tips",
    "ขนาดฟอนต์ (%)": "Font Size (%)",
    "🔒 คีย์เก็บไว้ในเครื่องของคุณเท่านั้น ปลอดภัย 100%": "🔒 Stored locally on your PC only — 100% private",
    "สลับไปหน้าจอโหมดใช้ง่าย (แยกห้องทำงานชัดเจน ดูสะอาดตาสำหรับมือใหม่)":
      "Switch to Simple Studio UI (clean room-based layout for beginners)",
    "สร้างวิดีโอ": "Create Video",
    "สร้างภาพ": "Create Image",
    "สลับตัวละคร": "Character Swap",
    "เครื่องมือ": "Tools",
    "คลังผลงาน": "Gallery",
    "พื้นที่ทำงาน": "Workspace Rooms",
    "ขยายความคมชัด 2×": "Upscale 2×",
    "ต่อคลิป / พากย์เสียง": "Extend / Dub",
    "แก้จุด/ใบหน้า": "Inpaint/Face",
    "ต่อคลิป/พากย์": "Extend/Dub",
    "อัพสเกล 2×": "Upscale 2×",
    "🖌️ แก้เฉพาะจุด & ซ่อมใบหน้า": "🖌️ Inpaint & FaceFix",
    "🎞️ ต่อคลิป & พากย์เสียง": "🎞️ Extend & Dub Audio",
    "🔍 ขยายความคมชัด 2×": "🔍 Upscale 2×",
    "🖌️ แก้จุด / ซ่อมใบหน้า": "🖌️ Inpaint / FaceFix",
    "🧬 RefMod ตัวละคร (ไม่บังคับ)": "🧬 RefMod Character (optional)",
    "เลือกไฟล์ RefMod": "Select RefMod File",
    "ไม่ใช้ RefMod": "None (No RefMod)",
    "ความแรง RefMod": "RefMod Strength",
    "สร้าง RefMod ใหม่ด่วน": "Quick Create RefMod",
    "✨ สร้าง RefMod": "✨ Create RefMod",
    "มาสก์บริเวณที่ต้องการแก้ไข": "Edit Region Mask",
    "ยังไม่ได้วาดมาสก์": "No mask yet",
    "🖌️ วาดจุดที่ต้องการแก้": "🖌️ Paint Mask",
    "📂 อัปโหลดมาสก์": "📂 Upload Mask",
    "✨ ซ่อมใบหน้าคมชัด (FaceFix)": "✨ FaceFix Sharp Restoration",
    "🔊 เก็บเสียงต้นฉบับไว้": "🔊 Keep Original Audio",
    "ความแรงการวาดใหม่ (Denoise)": "Repaint Strength (Denoise)",
    "🖌️ วาดจุดที่ต้องการแก้ไข (สีขาว = วาดใหม่)": "🖌️ Paint Region Mask (White = Repaint)",
    "🖌️ ระบายสีขาว": "🖌️ White Brush",
    "🧽 ยางลบ": "🧽 Eraser",
    "↺ ล้างทั้งหมด": "↺ Clear All",
    "💾 บันทึกมาสก์": "💾 Save Mask",
    "เทียบ A/B": "A/B Compare",
    "เปรียบเทียบผลงาน A / B": "A / B Split-Screen Compare",
    "แสดงบันทึกการทำงาน": "Show Activity Log",
    "ซ่อนบันทึกการทำงาน": "Hide Activity Log",
    "กำลังสร้างผลงาน...": "Generating...",
    "เปิดโฟลเดอร์": "Open Folder",
    "เต็มจอ": "Fullscreen",
    "ยังไม่มีผลงาน": "No outputs yet",
    "อัปเดตโมเดล / ตั้งค่า": "Models & Settings",
    "ดาวน์โหลดโมเดลเพิ่ม": "Download Models",
    "ตั้งค่า AI & ระบบ": "AI & System Settings",
    "ทั้งหมด": "All",
    "วิดีโอ": "Videos",
    "ภาพนิ่ง": "Images",
    "ตั้งค่าอัตโนมัติตามเครื่อง": "Auto-configured for your GPU",
    "สัดส่วนภาพ": "Aspect Ratio",
    "ความยาวคลิป": "Duration",
    "กำหนดความยาวคลิปเอง (วินาที)": "Custom clip duration (seconds)",
    "วิ": "s",
    "คุณภาพ": "Quality",
    "เร็ว": "Fast",
    "สมดุล": "Balanced",
    "ละเอียด": "High",
    "ภาพอ้างอิง (ไม่บังคับ)": "Reference Image (optional)",
    "ภาพต้นฉบับ (เฟิร์สเฟรม)": "First Frame (optional)",
    "ภาพปลายทาง (ลาสต์เฟรม)": "Last Frame (optional)",
    "คลิปต้นฉบับ (ท่าทาง / การเคลื่อนไหว)": "Guide Video (motion / pose)",
    "ภาพตัวละครใหม่": "Target Character Image",
    "เขียนคำสั่งที่ต้องการได้เลย (ภาษาไทยหรืออังกฤษ)": "Describe what you want (Thai or English)",
    "เช่น นักบินอวกาศหญิงเดินบนชายหาดทรายสีดำยามพระอาทิตย์ตก แสงทองอบอุ่น กล้องแพนตามช้าๆ...":
      "e.g. A female astronaut walking along a black sand beach at sunset, warm golden rim light, slow cinematic tracking shot...",
    "เช่น ภาพถ่ายพอร์ตเทรตคาเฟ่สไตล์ญี่ปุ่น แสงแดดยามเช้าผ่านหน้าต่างไม้ เลนส์ 50mm โบเก้นุ่ม...":
      "e.g. Portrait in a cozy Japanese cafe, warm morning sunlight through wooden windows, 50mm lens, soft bokeh...",
    "กด '✨ แปลงพร้อมต์ H3' เพื่อให้ AI ส่องภาพตัวละครและเขียนคำสั่งสลับตัวละคร 6 หัวข้ออัตโนมัติ...":
      "Click '✨ Compile H3' to let AI inspect your character photo and write the 6-section character swap prompt automatically...",
    "อธิบายตัวละคร ฉาก และบรรยากาศที่ต้องการให้เคลื่อนไหวตามไกด์...":
      "Describe the subject, scene, and lighting you want following your motion/camera guide...",
    "อธิบายรายละเอียดที่ต้องการให้ AI วาดใหม่ในบริเวณที่ระบายสีขาว...":
      "Describe what you want AI to repaint inside the white-masked region...",
    "อธิบายฉากที่ต้องการต่อคลิป หรือบทพูดภาษาไทยที่ต้องการพากย์เสียงใหม่...":
      "Describe the continuation scene to extend, or the dialogue/SFX to dub over the clip...",
    "ตั้งชื่อ เช่น Hero_Char": "Name e.g. Hero_Char",
    "พิมพ์สิ่งที่ต้องการเป็นภาษาไทยหรืออังกฤษ แล้วกดสร้างได้เลย ระบบตั้งค่าโมเดลให้เหมาะกับเครื่องอัตโนมัติ":
      "Describe your scene in any language and click Generate — models and settings are auto-configured for your GPU.",
    "สร้างภาพนิ่งความละเอียดสูงด้วย Ideogram 4.6 หรือ H3 Image พร้อมปรับสัดส่วนภาพได้ทันที":
      "Create high-resolution still images with Ideogram 4.6 or H3 Image in any aspect ratio.",
    "ใส่คลิปท่าทางต้นฉบับและภาพตัวละครใหม่ ระบบจะใช้ Viggle Remake (0.38mp) สลับตัวละครให้อัตโนมัติ":
      "Add a motion guide video and a target character photo — Viggle Remake (0.38mp) swaps the character automatically.",
    "วางคลิปหรือภาพไกด์เพื่อควบคุมท่าทาง การเคลื่อนไหว และมุมกล้องตามต้นฉบับอย่างแม่นยำ":
      "Drop a guide video or image to precisely control pose, motion, and camera framing.",
    "วาดมาสก์สีขาวทับจุดที่ต้องการแก้ไขหรือซ่อมใบหน้า (FaceFix) โดยคงส่วนอื่นของภาพ/คลิปไว้เหมือนเดิม":
      "Paint white over regions to repaint or run FaceFix while keeping the rest of your media locked.",
    "เลือกคลิปต้นฉบับเพื่อต่อความยาวฉากถัดไป หรือพากย์เสียงพูด/เอฟเฟกต์ใหม่ทับคลิปเดิม":
      "Pick a source clip to extend its timeline or dub fresh voiceover & sound effects.",
    "เพิ่มความคมชัดให้ภาพหรือวิดีโอเดิมเป็น 2 เท่า ด้วย RelayVSR, TaoMate 2K หรือ SeedVR2":
      "Double the sharpness and resolution of your video or image with RelayVSR, TaoMate 2K, or SeedVR2.",
    "คลิกที่ภาพหรือวิดีโอเพื่อดูเต็มจอ เปรียบเทียบ A/B หรือส่งไปขยายความคมชัด":
      "Click any video or image to inspect full-size, compare A/B, or upscale.",
    "🎬 สร้างวิดีโอ": "🎬 Create Video",
    "🖼️ สร้างภาพ": "🖼️ Create Image",
    "🎭 สลับตัวละคร": "🎭 Character Swap",
    "🗂️ คลังผลงาน": "🗂️ Gallery",
    "🖌️ เริ่มแก้เฉพาะจุด": "🖌️ Start Inpaint / FaceFix",
    "➕ เริ่มต่อคลิป": "➕ Extend Video",
    "🎙️ เริ่มพากย์เสียงใหม่": "🎙️ Start Audio Dub",
    "พื้นที่แสดงผลงานของคุณ": "Your Output Stage",
    "พิมพ์ไอเดียทางซ้าย แล้วกดสร้างได้เลย ผลงานวิดีโอหรือภาพคมชัดจะมาปรากฏที่นี่แบบเต็มตา":
      "Enter an idea on the left and hit Generate — your crisp video or image will appear right here.",
    "🎲 สุ่มไอเดีย": "🎲 Surprise Me",
    "✨ แปลงพร้อมต์ H3": "✨ Compile H3",
    "✨ แปลงพร้อมต์ Ideogram": "✨ Compile Ideogram",
    "เปลี่ยน ▾": "Change ▾",
    "ย่อ ▴": "Hide ▴",
    "⬇ โหลด": "⬇ Get",
    "⭐ สูตรสำเร็จ": "⭐ Presets",
    "เลือกสูตรสำเร็จ (ไม่บังคับ)...": "Choose a preset (optional)...",
    "ปิดคำแนะนำ": "Dismiss tip",
    "โหมดสลับตัวละคร: ใส่ 1) คลิปท่าทางต้นฉบับ และ 2) ภาพตัวละครใหม่ แล้วกดแปลงพร้อมต์ได้เลย":
      "Swap mode: add 1) motion guide video and 2) target character photo, then compile prompt.",
    "โหมด Viggle Edit: ใส่คลิปต้นฉบับและพิมพ์สิ่งที่ต้องการแก้ไข (ชุด/ฉาก)":
      "Viggle Edit mode: add source video and describe the outfit/scene edit.",
    "โหมดแก้เฉพาะจุด: ใส่ภาพ/คลิปต้นฉบับ แล้วกด 'วาดจุดที่ต้องการแก้'":
      "Inpaint mode: add source media, then click 'Paint Mask' on the area to edit.",
    "โหมดต่อคลิป/พากย์เสียง: ใส่คลิปต้นฉบับ แล้วพิมพ์ฉากต่อหรือบทพูด":
      "Extend/Dub mode: add source video, then describe the next scene or dialogue.",
    "โหมด FL2VA: ใส่เฟรมเริ่มต้น/ปลายทาง (ไม่บังคับ) แล้วพิมพ์คำสั่งได้เลย":
      "FL2VA mode: optionally add start/end frames, then enter your prompt.",
    "โหมด Ideogram 4.6: พิมพ์คำสั่งภาพนิ่ง/ข้อความบนภาพที่ต้องการได้เลย":
      "Ideogram 4.6 mode: enter your still image or typography prompt.",
    "โหมด Image H3: ใส่ภาพอ้างอิงได้หลายภาพ (ไม่บังคับ) แล้วพิมพ์คำสั่งได้เลย":
      "Image H3 mode: optionally add multiple reference images, then enter your prompt.",
    "โหมด Ref2VA: ใส่ภาพอ้างอิงได้หลายภาพ (@pic1, @pic2...) หรือ + คลิป/+ เสียง แล้วพิมพ์คำสั่ง":
      "Ref2VA mode: add multiple ref images (@pic1, @pic2...) or + video/+ audio, then enter your prompt.",
    "โหมด Ref2VA: ใส่ภาพอ้างอิงได้หลายภาพ (ไม่บังคับ · @pic1, @pic2...) หรือ + คลิป/+ เสียง แล้วพิมพ์คำสั่งได้เลย":
      "Ref2VA mode: optionally add ref images (@pic1, @pic2...) or + video/+ audio, then enter your prompt.",
    "เลือกโมเดลสร้างภาพ": "Image Engine",
    "โหมดสร้างวิดีโอ": "Video Mode",
    "✨ อ้างอิงหลายภาพ (Ref2VA)": "✨ Multi-Ref (Ref2VA)",
    "🎞️ เฟิร์ส–ลาสต์เฟรม (FL2VA)": "🎞️ First–Last (FL2VA)",
    "ภาพอ้างอิง (ใส่ได้หลายภาพ · ไม่บังคับ)": "Reference Images (multi-upload · optional)",
    "ภาพอ้างอิงตัวละคร/สไตล์ (ใส่ได้หลายภาพ)": "Character/Style Refs (multi-upload)",
    "เฟรมเริ่มต้น / เฟรมปลายทาง (FL2VA)": "Start / End Keyframes (FL2VA)",
    "เฟรมเริ่มต้น": "Start Frame",
    "+ คลิป": "+ Video",
    "+ เสียง": "+ Audio",
    "🎬 + คลิป": "🎬 + Video",
    "🎵 + เสียง": "🎵 + Audio",
    "เพิ่มภาพ": "Add Image",
    "โมเดลหลัก (Checkpoint)": "Main Model (Checkpoint)",
    "✨ อัตโนมัติ (แนะนำ)": "✨ Auto (Recommended)",
    "สมองแปลภาษา (Text Encoder)": "Text Encoder",
    "✨ อัตโนมัติตามเครื่อง": "✨ Auto by GPU/Installed",
    "🪶 Plato Key (เร็ว / ประหยัดแรม)": "🪶 Plato Key (Fast / Low RAM)",
    "💎 Qwen3-VL 32B (เน้นพูดไทยชัดสุด)": "💎 Qwen3-VL 32B (Best Thai Speech)",
    "LoRA เสริม (ไม่บังคับ)": "Optional LoRA",
    "✨ อัตโนมัติ (ใส่ Speed LoRA เมื่อจำเป็น)": "✨ Auto (Add Speed LoRA if needed)",
    "🚫 ไม่ใช้ LoRA": "🚫 None (No LoRA)",
    "ความแรง LoRA": "LoRA Strength",
    "⏹ หยุด": "⏹ Stop",
    "⏹ ยกเลิก": "⏹ Cancel",
    "⏹ ยกเลิกอัพสเกล": "⏹ Cancel Upscale",
    "⏳ กำลังยกเลิก...": "⏳ Cancelling...",
    "⚡ สร้างวิดีโอ": "⚡ Generate Video",
    "⚡ สร้างภาพ": "⚡ Generate Image",
    "⚡ สลับตัวละคร": "⚡ Swap Character",
    "⚡ อัพสเกลความคมชัด": "⚡ Upscale Media",
    "⚡ สร้างคลิปต่อ / พากย์": "⚡ Extend / Dub",
    "วิ/สเต็ป": "s/step",
    "สำหรับปุ่ม": "for button",
    "สำหรับโมเดลตระกูล": "For",
    "สีขาว": "WHITE",
    "หรือ": "or",
    "หรือการปักหมุดภาพเรฟลงบนเลขเฟรมที่ต้องการ": "models or pinning reference images to specific frame numbers.",
    "หากต้องการพรีวิวไวขึ้นให้เลือก": "For faster previews choose",
    "หารด้วย": "Divisible by",
    "อัตโนมัติ": "automatically.",
    "อัปเดตเฉพาะไฟล์เอ็นจินใน": "Updates only engine binaries inside",
    "เก็บใน": "and save to",
    "เคล็ดลับ:": "Tip:",
    "เท่านั้น — หน้าตา UI, โลโก้, โมเดล, ผลงานที่เรนเดอร์ไว้ และ Google API Key จะอยู่ครบเหมือนเดิมทุกประการ":
      "will be updated — your UI layout, logo, models, rendered outputs, and Google API Key remain 100% intact.",
    "เปิดโหมดสลับตัวละคร Viggle Remake (": "Enable Viggle Remake character swap (",
    "เพิ่ม ลบ หรือจัดลำดับปุ่มสัดส่วนภาพที่ใช้บ่อยได้ตามต้องการ (สูงสุด 12 ปุ่ม) ระบบจะคำนวณชุดความละเอียดที่หาร":
      "Add, remove, or reorder aspect ratio buttons (up to 12 buttons). Pixel sizes divisible by",
    "เพื่อใช้ปุ่ม": "to enable",
    "เพื่อให้": "so",
    "พร้อมสร้างสรรค์วิดีโอ เสียง และภาพนิ่งความละเอียดสูง":
      "Ready to generate high-definition video, synced audio, and still images",
    "⚠️ พร้อมต์ยังเป็นภาษาไทย": "⚠️ Prompt is still in Thai",
    "แปลงเป็น H3 Prompt ก่อนเรนเดอร์ไหม?": "Convert to H3 Prompt before rendering?",
    "แปลงเป็น H3-Image Prompt ก่อนเรนเดอร์ไหม?": "Convert to H3-Image Prompt before rendering?",
    "แปลงเป็น Ideogram Prompt ก่อนเรนเดอร์ไหม?": "Convert to Ideogram Prompt before rendering?",
    "เรนเดอร์เลย": "Render Anyway",
    "แก้ไข": "Edit",
    "✨ แปลงตอนนี้": "✨ Convert Now",
    "ปิดหน้าต่างแจ้งเตือน Prompt ภาษาไทย": "Close unconverted Thai prompt warning",
    "ช่อง Prompt หลัก": "Main Prompt Box",
    "พร้อมสร้างสรรค์วิดีโอ เสียง และภาพนิ่งความละเอียดสูงด้วย":
      "Ready to generate high-definition video, synced audio, and still images with",
    "เลือกโมเดล ใส่ Prompt ด้านล่าง แล้วกดปุ่ม": "Select a checkpoint, enter a prompt below, and click",
    "ได้เลย": "to begin",
    "เอ็นจินประมวลผลหลักจาก": "Core C++/CUDA inference engine from",
    "แต่หากต้องการความละเอียดสูงระดับ": "— for high-res",
    "แนะนำให้สลับไปใช้โหมด": "switch to",
    "แปลงโมเดล": "Convert",
    "และภาพนิ่ง (": "and Image (",
    "โครงสร้าง Video VAE + DiT บังคับให้กว้างและสูงต้องหารด้วย":
      "Video VAE + DiT architecture requires width & height divisible by",
    "— ไม่กระทบหน้าเว็บ UI, โลโก้, โมเดล หรือ API Key":
      "— never touches your UI, logo, models, or API Key.",
    "— หน้าเว็บ UI, โลโก้, โมเดล, ผลงาน และ API Key อยู่ครบเหมือนเดิม":
      "— your UI, logo, models, outputs, and API Key stay untouched.",
    "การแปลงใช้เวลาประมาณ 2–6 นาที และใช้พื้นที่ว่าง ~12–13 GB (ไฟล์":
      "Conversion takes ~2–6 minutes and ~12–13 GB of free space (your original",
    "ต้นฉบับจะไม่ถูกลบ)": "checkpoint is never deleted).",
    "⏱ ใช้ไปแล้ว": "⏱ Elapsed",

    // Top bar & system menu
    "โหมดการสร้างผลงาน": "Generation Modes",
    "โหมดค้างโมเดลในหน่วยความจำ (Warm Engine)": "Persistent In-Memory Model Mode (Warm Engine)",
    "โหมด Warm: ค้างโมเดลในแรมเพื่อเจนต่อเนื่องไวขึ้น (คลิกเพื่อดูคำแนะนำ / เปิด-ปิด)":
      "Warm Mode: Keeps model in GPU memory for faster repeat renders (click for guide / toggle)",
    "คืนพื้นที่แรมการ์ดจอ (VRAM) ชั่วคราวโดยไม่ต้องปิดโหมด Warm":
      "Temporarily free GPU VRAM without turning off Warm Mode",
    "🔥 โหมด Warm คืออะไร?": "🔥 What is Warm Mode?",
    "🔥 โหมด Warm (จัดการตามสเปกอัตโนมัติ)": "🔥 Warm Mode (Smart Auto by GPU Spec)",
    "ระบบเลือกวิธีจัดการแรมการ์ดจอให้เหมาะกับเครื่องและงานปั่นคลิปโดยไม่ต้องคอยกดเอง":
      "Automatically manages GPU memory for your hardware and multi-clip batches with zero manual toggling.",
    "✨ อัตโนมัติตามสเปกเครื่อง (แนะนำ)": "✨ Auto by GPU Spec (Recommended)",
    "เปิดเร่งความเร็วให้เองเมื่อปั่นหลายคลิปบนการ์ดจอ 16GB+ และคืน VRAM ทันทีเมื่อปั่นจบ (การ์ดจอ 8–12GB เคลียร์แรมทุกรอบกันแครช)":
      "Auto-accelerates multi-clip batches on 16GB+ GPUs and frees VRAM right after finishing (8–12GB GPUs flush VRAM every clip for stability).",
    "🧊 ปิดตลอด (เคลียร์แรมทุกรอบ)": "🧊 Always Off (Free VRAM Every Clip)",
    "คืนแรมการ์ดจอทุกครั้งหลังเจนเสร็จ และดูภาพพรีวิวสดได้ทุกคลิป":
      "Frees GPU memory after every render and keeps live step-by-step preview enabled.",
    "🔥 เปิดค้างไว้ตลอด (เจนต่อเนื่องไว)": "🔥 Always On (Keep Model Loaded)",
    "ค้างโมเดลไว้ในแรมตลอดแม้เจนทีละคลิป ประหยัดเวลาโหลด 15–40 วิ/รอบ (เหมาะกับการ์ดจอ 16 GB+)":
      "Keeps model loaded even between single renders, saving 15–40s reload time (for 16 GB+ GPUs).",
    "🔥 บังคับเปิดค้างโมเดลในแรมตลอดเวลาเมื่อเปิดโปรแกรม (หากไม่ติ๊ก จะใช้โหมด Warm: อัตโนมัติตามสเปกเครื่อง)":
      "🔥 Force permanent Warm Engine on startup (leave unchecked to use Smart Auto Warm by GPU spec)",
    "ค้างโมเดลไว้ในแรมการ์ดจอ เพื่อเจนคลิปรอบถัดไปไวขึ้นโดยไม่ต้องรอโหลดโมเดลซ้ำ":
      "Keeps the model loaded in GPU memory so your next render starts faster without reloading weights.",
    "🧊 ปิดไว้ (แนะนำทั่วไป)": "🧊 Keep Off (Recommended)",
    "คืนแรมการ์ดจอทุกครั้งหลังเจนเสร็จ เครื่องไม่หน่วง (เหมาะกับการ์ดจอ 8–12 GB)":
      "Frees GPU memory automatically after every render (best for 8–12 GB GPUs).",
    "🔥 เปิดใช้งาน (เจนต่อเนื่องไว)": "🔥 Turn On (Faster Batch Renders)",
    "ประหยัดเวลาโหลด 15–40 วิ/รอบ (เหมาะตอนเจนหลายคลิปติดกัน · แรมการ์ดจอ 16 GB+)":
      "Saves 15–40s reload time per render (best when generating many clips in a row on 16 GB+ GPUs).",
    "เปิดโหมดค้างโมเดลในหน่วยความจำ (tela serve) — ไม่ต้องเสียเวลาโหลดโมเดลใหม่ทุกรอบ และแคชการอ่านภาพเรฟซ้ำอัตโนมัติ (ประหยัดเวลา 15–40 วินาที/รอบ)":
      "Keep model resident in memory (tela serve) — skips reloading weights and caches reference encodings (saves 15–40s per render)",
    "🔥 Warm: อัตโนมัติ": "🔥 Warm: Auto",
    "🔥 Warm: ปิด": "🔥 Warm: Off",
    "🔥 Warm: อุ่นเครื่อง...": "🔥 Warm: Loading...",
    "🔥 Warm: พัก VRAM": "🔥 Warm: VRAM Parked",
    "🔥 Warm: เปิดไว้": "🔥 Warm: Active",
    "คืนพื้นที่ VRAM ของ Warm Engine ชั่วคราวโดยไม่ต้องปิดเซิร์ฟเวอร์ (เรียกกลับมาเรนเดอร์ต่อได้ใน 0.5 วินาที)":
      "Temporarily park Warm Engine VRAM without stopping the server (resumes in ~0.5s)",
    "🧹 คืน VRAM": "🧹 Free VRAM",
    "เลือกไฟล์วิดีโอ (.mp4) หรือภาพ (.png) เพื่อดึงการตั้งค่าทั้งหมดกลับมา (หรือลากไฟล์โยนเข้าหน้าต่างเว็บได้เลย)":
      "Pick a rendered video (.mp4) or image (.png) to restore all settings (or drag & drop anywhere onto the page)",
    "เลือกไฟล์วิดีโอ (.mp4) หรือภาพ (.png) ที่เคยเจนไว้ เพื่อดึงโมเดล, LoRA, Seed และ Prompt กลับมาทั้งหมด (หรือลากไฟล์โยนเข้าหน้าต่างเว็บได้เลย)":
      "Pick a previously rendered video (.mp4) or image (.png) to restore Checkpoint, LoRAs, Seed, and Prompt (or drag & drop onto the page)",
    "โหลดค่าจากไฟล์": "Load Metadata",
    "โหลดการตั้งค่าจากภาพ/วิดีโอ": "Load Settings from Image/Video",
    "ดึงค่าจากภาพ/วิดีโอ": "Load Settings from Image/Video",
    "สแกนรายชื่อโมเดล LoRA และ RefMod ใหม่": "Rescan Checkpoints, LoRAs, and RefMods",
    "รีโมเดล": "Refresh",
    "เปิดโฟลเดอร์เก็บผลลัพธ์ (outputs)": "Open outputs folder in Windows Explorer",
    "โฟลเดอร์": "Folder",
    "สลับโหมดเต็มจอ 16:9 / เลื่อนอิสระ": "Toggle 16:9 Widescreen Fit / Free Scroll",
    "สลับโหมดสีมืด / สว่าง": "Toggle Theme: Dark / Light",
    "โหมดสี: โหมดมืด — คลิกเพื่อสลับเป็นโหมดสว่าง": "Theme: Dark — click to switch to Light",
    "โหมดสี: โหมดสว่าง — คลิกเพื่อสลับเป็นโหมดมืด": "Theme: Light — click to switch to Dark",
    "มืด": "Dark",
    "สว่าง": "Light",
    "สลับเป็นโหมดมืด": "Switch to dark theme",
    "สลับเป็นโหมดสว่าง": "Switch to light theme",
    "เมนูระบบ (ตั้งค่าระบบ / เช็คเวอร์ชั่น)": "System Menu (System Settings / Version Check)",
    "เมนูระบบ (ตั้งค่าระบบ และ เช็คเวอร์ชั่น)": "System Menu (System Settings and Version Check)",
    "ตั้งค่าระบบ": "System Settings",
    "ใส่คีย์": "API Key",
    "เช็คเวอร์ชั่น": "Check Version",
    "ใหม่": "NEW",

    // Gemini API Banner
    "⚠️ ข้อบังคับ": "⚠️ Required",
    "✨ สกิล H3 บนเว็บ Gemini ↗": "✨ H3 Skill on Gemini Web ↗",
    "✨ สกิล H3 Prompt บนเว็บ Gemini ↗": "✨ H3 Prompt Skill on Gemini Web ↗",
    "🔗 รับคีย์ฟรี (Google AI Studio) ↗": "🔗 Get Free Key (Google AI Studio) ↗",
    "🔑 รับคีย์ฟรีที่ Google AI Studio ↗": "🔑 Get Free Key at Google AI Studio ↗",
    "🔑 เปิด System Settings เพื่อใส่ Google API Key": "🔑 Open System Settings to Enter Google API Key",

    // Left Column: Presets, Checkpoint, LoRA, RefMod, References, Inpaint, Viggle
    "ตั้งค่าโมเดลและไฟล์อ้างอิง": "Model & Reference Media Settings",
    "⭐ Preset ค่าที่ชอบ": "⭐ Saved Presets",
    "คลิกเพื่อดูรายการ Preset ทั้งหมด · เลือกใช้งาน / แก้ไขชื่อ / ลบ":
      "Click to view all presets · Load / Rename / Delete",
    "⭐ รายการ Preset ทั้งหมด": "⭐ All Saved Presets",
    "ปิดหน้าต่างรายการ Preset": "Close Preset Manager",
    "ค้นหาชื่อ Preset": "Search presets",
    "🔍 ค้นหาชื่อ Preset...": "🔍 Search presets...",
    "กรุณาพิมพ์ชื่อ Preset ใหม่ก่อนกดบันทึกครับ": "Please enter a new preset name before saving.",
    "เปลี่ยนชื่อ Preset ไม่สำเร็จ": "Failed to rename preset.",
    "คลิกเพื่อเลือกใช้งาน Preset นี้": "Click to load this preset",
    "ชื่อ Preset ใหม่": "New preset name",
    "ยังไม่มีรายการ Preset ที่บันทึกไว้": "No saved presets yet.",
    "ไม่พบ Preset ที่ตรงกับคำค้นหา": "No presets match your search.",
    "✎ แก้ชื่อ": "✎ Rename",
    "ชื่อ Preset": "Preset Name",
    "เลือกหรือตั้งชื่อ Preset...": "Select or name a preset...",
    "ล้างช่องชื่อ": "Clear preset name",
    "บันทึกค่าปัจจุบันเป็น Preset": "Save current settings as a preset",
    "💾 เซฟ": "💾 Save",
    "ลบ Preset นี้": "Delete this preset",
    "โมเดลหลัก (Checkpoint)": "Checkpoint Model",
    "เลือกและค้นหาโมเดลหลัก (Checkpoint)": "Select and search Checkpoint model",
    "กำลังโหลดรายการโมเดล...": "Loading models...",
    "เลือกโมเดลหลัก (Checkpoint)...": "Select Checkpoint model...",
    "ความแม่นยำ (Precision)": "Precision / Quant",
    "auto — เลือกตามไฟล์": "auto — Match checkpoint",
    "dit=nvfp4a8 (ชัดสูงสุด ★)": "dit=nvfp4a8 (Highest fidelity ★)",
    "dit=nvfp4 (4-bit เร็ว)": "dit=nvfp4 (4-bit Fast)",
    "nvfp4 + attn=fp4 (เร็วสุด)": "nvfp4 + attn=fp4 (Fastest)",
    "dit=w4a8 (สำหรับ INT4)": "dit=w4a8 (For INT4)",
    "dit=int8 (สำหรับ INT8)": "dit=int8 (For INT8)",
    "พรีวิวด่วน pi-H3 DWD": "Fast Preview (pi-H3 DWD)",
    "ข้ามการถอดรหัส Video VAE เพื่อพรีวิววิดีโอ+เสียงใน 2–4 สเต็ปอย่างรวดเร็ว":
      "Bypass full Video VAE decode for ultra-fast 2–4 step video+audio preview",
    "ปิด — Video VAE ปกติ": "Off — Standard Video VAE",
    "รายการ LoRA": "LoRA Stack",
    "+ เพิ่ม LoRA": "+ Add LoRA",
    "ไฟล์ LoRA": "LoRA File",
    "เลือกไฟล์ LoRA...": "Select LoRA file...",
    "ความแรง": "Strength",
    "ไม่มี LoRA (รันโมเดล Base ล้วน — กด + เพิ่ม LoRA เพื่อใช้งาน)":
      "No LoRA active (Base model only — click + Add LoRA to attach)",
    "ไม่ได้ใส่ LoRA เพิ่มเติม (โมเดลนี้ทำงานสมบูรณ์ในตัวแล้ว)":
      "No extra LoRAs attached (this checkpoint runs complete out of the box)",
    "💡 คำแนะนำการจับคู่โมเดล & LoRA": "💡 Smart Model & LoRA Pairing Assistant",
    "ปิดหน้าต่างคำแนะนำการจับคู่ LoRA": "Close LoRA pairing assistant dialog",
    "โมเดลที่เลือก:": "Selected Model:",
    "วิธีแก้ไขแนะนำ:": "Recommended Setup:",
    "เรนเดอร์ต่อตามค่าเดิม": "Render Anyway",
    "✨ ตั้งค่าคู่แนะนำ + เรนเดอร์เลย": "✨ Auto-Match & Render Now",
    "ลบ LoRA แถวนี้": "Remove this LoRA",
    "RefMod ตัวละคร": "Character RefMod",
    "▾ ขยาย": "▾ Expand",
    "▴ ย่อเก็บ": "▴ Collapse",
    "เลือกหรือเพิ่มไฟล์ RefMod ตัวละคร": "Select or add Character RefMod files",
    "+ เพิ่ม RefMod": "+ Add RefMod",
    "ชื่อ RefMod": "RefMod Name",
    "ชื่อ RefMod...": "RefMod name...",
    "ยังไม่ได้ใช้ RefMod (กด + เพิ่ม RefMod หรือสร้างใหม่ด้านล่าง)":
      "No RefMod active (click + Add RefMod or create one below)",
    "+ สร้าง RefMod ใหม่ (ปรับ Concept / Retention / Dtype ได้)":
      "+ Create New RefMod (Concept / Retention / Dtype)",
    "ชื่อไฟล์ RefMod ใหม่": "New RefMod Filename",
    "เช่น Hero_Character": "e.g. Hero_Character",
    "ไฟล์ต้นฉบับ (ภาพ/วิดีโอ/เสียง)": "Source Media (Image / Video / Audio)",
    "คำอธิบายตัวละคร (Description)": "Character Description",
    "เช่น Young woman with dark hair...": "e.g. Young woman with dark hair...",
    "✨ สร้างและบันทึก RefMod": "✨ Encode & Save RefMod",
    "⏳ กำลังเข้ารหัสสร้าง RefMod...": "⏳ Encoding RefMod...",
    "ไฟล์อ้างอิง (ลากวาง / คลิกเลือก)": "Reference Media (Drag & Drop / Click)",
    "+ ภาพ": "+ Image",
    "+ วิดีโอ": "+ Video",
    "+ เสียง": "+ Audio",
    "🎞️ คีย์เฟรมเปิด-ปิด (FL2VA First / Last Frame)": "🎞️ Opening / Closing Keyframes (FL2VA First / Last)",
    "เว้นว่างได้หากทำ T2V ล้วน": "Optional for pure T2V",
    "🔁 ทำคลิปวนลูปเนียน (Seamless Loop — ใช้เฟรมเริ่มต้นเป็นเฟรมสุดท้ายอัตโนมัติ)":
      "🔁 Seamless Loop (Automatically reuse First Frame as Last Frame)",
    "🖼️ ภาพอ้างอิง (<Picture 1..N>)": "🖼️ Reference Images (<Picture 1..N>)",
    "🎬 วิดีโออ้างอิง (<Video 1..N>)": "🎬 Reference Videos (<Video 1..N>)",
    "🔊 เสียงอ้างอิง (<Audio 1..N>)": "🔊 Reference Audio (<Audio 1..N>)",
    "🟢 เฟรมเริ่มต้น (First Frame)": "🟢 First Frame",
    "🏁 เฟรมสุดท้าย (Last Frame)": "🏁 Last Frame",
    "🔁 วนลูป (ใช้เฟรมเริ่มต้น)": "🔁 Seamless Loop (Uses First Frame)",
    "🎬 ต้นฉบับ (--canvas)": "🎬 Source Media (--canvas)",
    "⬜ มาสก์ขาว-ดำ (--mask)": "⬜ B&W Mask (--mask)",
    "ลากภาพมาวาง หรือคลิก": "Drop image or click",
    "คลิปไกด์ (.mp4)": "Guide clip (.mp4)",
    "คลิป (.mp4) หรือภาพ (.png)": "Video (.mp4) or image (.png)",
    "ไฟล์เสียง (.wav / .mp3)": "Audio file (.wav / .mp3)",
    "⏳ กำลังอัปโหลด...": "⏳ Uploading...",
    "เอาไฟล์นี้ออก": "Clear file",
    "ลบช่องนี้": "Remove slot",
    "ทุกช่วง": "All windows",
    "กำหนดช่วงหน้าต่างวิดีโอยาวที่ใช้เรฟนี้ (:w0 = ช่วงแรก, :w1 = ช่วงที่ 2)":
      "Assign which long-take window uses this reference (:w0 = 1st window, :w1 = 2nd window)",
    "🖌️ แก้เฉพาะจุด Inpaint & ซ่อมใบหน้า (FaceFix)": "🖌️ Regional Inpaint & FaceFix",
    "เปิดใช้งานโหมดแก้ไขเฉพาะจุด (--canvas + --mask)": "Enable Regional Inpaint (--canvas + --mask)",
    "นำวิดีโอหรือภาพที่แสดงอยู่บนจอผลลัพธ์ล่าสุดมาเป็นไฟล์ต้นฉบับทันที":
      "Use the current rendered output on stage as the source (--canvas) immediately",
    "📌 ใช้ผลลัพธ์บนจอเป็นต้นฉบับ": "📌 Use Stage Output as Source",
    "เปิดกระดานระบายสีขาวทับบริเวณใบหน้าหรือวัตถุที่ต้องการแก้ไข":
      "Open on-screen mask painter to brush white over faces or objects to regenerate",
    "🖌️ วาดมาสก์บนหน้าจอ": "🖌️ Paint Mask on Screen",
    "⏳ เตรียมเฟรม...": "⏳ Loading frame...",
    "ซ่อมใบหน้าระยะไกลคมชัดสูง (--facefix)": "High-Detail Distant Face Repair (--facefix)",
    "🔊 รักษาเสียงพูด/เพลงเดิมจากคลิปต้นฉบับ": "🔊 Preserve original speech/music from source clip",
    "Feather ขอบ (px)": "Edge Feather (px)",
    "Grow ขยาย (px)": "Mask Grow (px)",
    "สลับสีมาสก์ ขาว↔ดำ (:invert)": "Invert Mask White↔Black (:invert)",
    "🎭 Viggle Remake & ล็อกเฟรม (--pins)": "🎭 Viggle Remake & Frame Pins (--pins)",
    "🎭 สลับตัวละครตามคลิป (Viggle Remake)": "🎭 Character Swap from Video (Viggle Remake)",
    "เปิดโหมดสลับคนในคลิปเป็นตัวละครของเรา (6 สเต็ป)": "Enable Character Swap from Guide Video (6-Step)",
    "⬇ ดาวน์โหลด Viggle Remake": "⬇ Download Viggle Remake",
    "📌 ใช้คลิปบนจอเป็นท่าต้นแบบ": "📌 Use Stage Video as Motion Guide",
    "นำคลิปวิดีโอล่าสุดบนจอ Output Stage มาใส่ในช่องคลิปท่าทางต้นแบบทันที":
      "Load the current video on Output Stage directly into the Motion Guide Video slot",
    "✨ ใส่ Prompt สลับตัวละครอัตโนมัติ": "✨ Auto-Fill Swap Prompt",
    "ใส่ประโยคคำสั่งมาตรฐานสำหรับสลับตัวละครจากภาพเข้าสู่คลิปท่าทางให้อัตโนมัติในคลิกเดียว":
      "Insert a ready-to-render character swap prompt in one click",
    "🎬 1. คลิปท่าทางต้นแบบ": "🎬 1. Motion Guide Video",
    "🧑 2. ภาพตัวละครที่จะใส่แทน": "🧑 2. Target Character Photo",
    "ใส่ครบ 2 ช่อง (คลิปท่าทาง + ภาพตัวละคร) แล้วกด ✨ ใส่ Prompt สลับตัวละครอัตโนมัติ จากนั้นกด 🚀 เรนเดอร์ ได้เลย":
      "Fill both slots (Motion Guide Video + Character Photo), click ✨ Auto-Fill Swap Prompt, then click 🚀 Render",
    "ตั้งค่าขั้นสูง (ปักหมุดเลขเฟรม --pins)": "Advanced Settings (Frame Pins --pins)",
    "สลับตัวละคร ON": "Swap ON",
    "🎭 เปิดโหมด Viggle Remake — ตั้งค่าโมเดลสลับตัวละคร · Sampler=euler · Steps=6 · ใช้เสียงจากคลิปต้นแบบให้อัตโนมัติแล้ว":
      "🎭 Viggle Remake enabled — auto-configured Character Swap model · Sampler=euler · Steps=6 · source audio.",
    "ยังไม่มีคลิปวิดีโอบนหน้าจอครับ กรุณาเรนเดอร์วิดีโอก่อน หรือลากไฟล์คลิปมาวางในช่อง '🎬 1. คลิปท่าทางต้นแบบ' ได้เลยครับ":
      "No video is currently on the Output Stage. Render a video first or drop a video file into '🎬 1. Motion Guide Video'.",
    "โหมดสลับตัวละคร (Viggle Remake) ต้องใส่ไฟล์ให้ครบทั้ง 2 ช่องครับ:\n1. 🎬 คลิปท่าทางต้นแบบ\n2. 🧑 ภาพตัวละครที่จะใส่แทน":
      "Character Swap (Viggle Remake) requires both slots to be filled:\n1. 🎬 Motion Guide Video\n2. 🧑 Target Character Photo",
    "กรุณาใส่ไฟล์ในช่อง '🎬 1. คลิปท่าทางต้นแบบ' ก่อนกดเรนเดอร์โหมดสลับตัวละครครับ":
      "Please drop a video into '🎬 1. Motion Guide Video' before rendering in Character Swap mode.",
    "กรุณาใส่ไฟล์ในช่อง '🧑 2. ภาพตัวละครที่จะใส่แทน' ก่อนกดเรนเดอร์โหมดสลับตัวละครครับ":
      "Please drop an image into '🧑 2. Target Character Photo' before rendering in Character Swap mode.",
    "เช่น none,0 หรือ 12,184": "e.g. none,0 or 12,184",

    // Center Column: Output Stage, Progress/Render Bar, Prompt & Storyboard
    "เวทีแสดงผลลัพธ์และคำสั่งบรรยาย": "Output Stage & Prompt Director",
    "แสดงผลลัพธ์ล่าสุด (Output Stage)": "Output Stage",
    "ประวัติผลงานล่าสุด": "Recent Render History",
    "เลือกดูผลงานที่เรนเดอร์ไว้ก่อนหน้า": "Browse previously rendered outputs",
    "ยังไม่มีประวัติผลงาน": "No render history yet",
    "เริ่มเรนเดอร์": "Render",
    "ผลลัพธ์ภาพนิ่งจาก Tela": "Rendered image output from Tela",
    "อัพสเกลวิดีโอหรือภาพที่แสดงบนจอล่าสุด ×2 ด้วย C++ RelayVSR / SeedVR2 (เร็ว ~3–5 วินาที พร้อมคงเสียงพูดเดิม)":
      "Upscale current stage video or image ×2 via C++ RelayVSR / SeedVR2 (~3–5s, preserves synced audio)",
    "⚡ อัพสเกล ×2": "⚡ Upscale ×2",
    "แสดงไฟล์นี้ใน Windows Explorer": "Reveal this file in Windows Explorer",
    "ขยาย": "Zoom",
    "เปิดเต็มเฟรม": "Fill Frame",
    "เต็มเฟรม 50%": "Fill 50%",
    "เต็มเฟรม 100%": "Fill 100%",
    "เปิดเต็มจอ": "Fullscreen",
    "เปิดเต็มสกรีน": "Fullscreen",
    "✕ ออกเต็มสกรีน (Esc)": "✕ Exit Fullscreen (Esc)",
    "ออกจากโหมดเต็มสกรีน (Esc)": "Exit fullscreen stage (Esc)",
    "พร้อมเรนเดอร์": "Ready to render",
    "เริ่มเรนเดอร์ผลงาน (Render)": "Start rendering (Render)",
    "🚀 เรนเดอร์": "🚀 Render",
    "⏳ เรนเดอร์...": "⏳ Rendering...",
    "หยุดการเรนเดอร์ทันที": "Stop active render immediately",
    "■ หยุด": "■ Stop",
    "คำสั่งบรรยาย (Prompt)": "Prompt",
    "🎬 กำกับหลายช็อตต่อเนื่อง (Multi-Shot Storyboard)": "🎬 Multi-Shot Storyboard Director",
    "สลับโหมดหลายช็อตต่อเนื่อง (Storyboard --shots) เรนเดอร์หลายมุมกล้องในคลิปเดียวโดยไม่ต้องโหลดโมเดลใหม่":
      "Toggle Multi-Shot Storyboard (--shots) — render multiple camera cuts into one seamless clip without reloading models",
    "🎬 หลายช็อต": "🎬 Storyboard",
    "🔒 🎬 หลายช็อต": "🔒 🎬 Storyboard",
    "แทรกตัวคั่นจังหวะ ' || ' สำหรับแบ่งบทพูด/เหตุการณ์ในวิดีโอยาว (20–60 วินาที) ให้แต่ละช่วงพูดคนละประโยคไม่ซ้ำกัน":
      "Insert ' || ' window divider to assign distinct dialogue/actions to each 15s segment of a 20–60s long-take video",
    "➕ คั่นจังหวะ ||": "➕ Split Window ||",
    "ย้อนกลับเป็นข้อความภาษาไทยก่อนแปลง": "Restore original pre-conversion prompt text",
    "↩ คืนไทยเดิม": "↩ Undo Prompt",
    "↩ คืนพร้อมต์ไทย": "↩ Restore Thai Prompt",
    "แปลงข้อความภาษาไทยเป็นโครงสร้าง MiniMax-H3 โดยเรียกใช้สกิลจาก D:\\Tela_studio_pro_portable\\skills\\h3-prompt-writing":
      "Convert scene brief into structured MiniMax-H3 multimodal prompt using h3-prompt-writing skill + Gemini AI",
    "✨ แปลงไทย → H3 Prompt": "✨ Thai → H3 Prompt",
    "🎲 สุ่มไอเดีย": "🎲 Random Idea",
    "📚 ปั่นคลิป": "📚 Batch Clips",
    "🔁 พร้อมต์เดิม": "🔁 Same Prompt",
    "โหมดการปั่นคลิปต่อเนื่อง (Batch Prompt Mode)": "Batch Prompt Mode",
    "🔁 1. พร้อมต์เดียวกัน (สุ่ม Seed)": "🔁 1. Same Prompt (Multi-Seed)",
    "✍️ 2.1 ใส่หลายพร้อมต์เอง (เว้นบรรทัด)": "✍️ 2.1 Custom Multi-Prompts (Blank-Line Split)",
    "🤖 2.2 AI ปั่นจากคอนเซ็ปต์": "🤖 2.2 AI Concept Batch",
    "🎯 คอนเซ็ปต์หลัก": "🎯 Main Concept",
    "จำนวนคลิป": "Clip Count",
    "🤖 ให้ AI คิดพร้อมต์ไม่ซ้ำ": "🤖 Generate Unique Prompts",
    "ยกเลิก": "Cancel",
    "เช่น แมวส้มจากรูป 1 ทำอาชีพต่างๆ พูดทักทายสั้นๆ แบบตลกน่ารัก":
      "e.g., Orange cat from Pic 1 trying different jobs with short funny greetings",
    "คลิกเพื่อเลือกโหมดปั่นคลิป: 1. พร้อมต์เดียวกันสุ่ม Seed · 2.1 ใส่หลายพร้อมต์เอง · 2.2 ให้ AI ปั่นพร้อมต์จากคอนเซ็ปต์":
      "Click to switch batch mode: 1. Same prompt multi-seed · 2.1 Custom prompt list · 2.2 AI concept generator",
    "พิมพ์กำหนดจำนวนรอบเรนเดอร์ต่อเนื่องได้อย่างอิสระ (เลือกโหมดปั่นคลิปได้ทั้งพร้อมต์เดิมสุ่ม Seed หรือพร้อมต์ต่างกันทุกคลิป · กิน VRAM เท่าเดิม)":
      "Set continuous batch render count freely (supports both Same-Prompt Multi-Seed and Unique Multi-Prompt Batch · zero extra VRAM)",
    "✨ แปลงไทย → H3 Prompt ⚠️": "✨ Thai → H3 Prompt ⚠️",
    "⏳ Gemini กำลังเขียน...": "⏳ Gemini Writing...",
    "⏳ กำลังจัดโครงสร้าง (Offline)...": "⏳ Building H3 (Offline)...",
    "แปลงข้อความภาษาไทยเป็นโครงสร้าง MiniMax-H3 (มีคีย์+เน็ตใช้ Gemini AI · ไม่มีคีย์หรือออฟไลน์สลับใช้ Offline H3 Builder ในเครื่องอัตโนมัติ)":
      "Convert Thai brief into MiniMax-H3 prompt structure (uses Gemini AI when online with API key, or automatically falls back to built-in Offline H3 Builder)",
    "ล้าง": "Clear",
    'พิมพ์บรรยายฉากเป็นภาษาไทย (เช่น หญิงสาวจากรูป 1 นั่งในร้านกาแฟ พูดว่า "สวัสดีค่ะ") แล้วกดปุ่ม \'✨ แปลงไทย → H3 Prompt\' ด้านบน... (หากทำคลิปลองเทคยาว 20–120 วิ กดปุ่ม \'➕ คั่นจังหวะ ||\' เพื่อแบ่งบทพูดแต่ละช่วง)':
      'Describe your scene in English or Thai (e.g. Woman from Picture 1 sits in a sunlit cafe and speaks...) or click "✨ Thai → H3 Prompt" above to auto-generate a structured multi-shot H3 prompt. (For 20–120s long-takes, use "➕ Split Window ||" to separate dialogue per segment.)',
    "เรนเดอร์หลายคัตต่อเนื่องในไฟล์เดียว (0 โหลดโมเดลซ้ำ · ล็อกตัวละครจากภาพเรฟ/RefMod)":
      "Render multiple continuous camera cuts in a single file (zero model reloads · character identity locked via Refs/RefMod)",
    "+ เพิ่มช็อต": "+ Add Shot",
    "เชื่อมภาพต่อเนื่อง": "Chain continuity",
    "✨ ไทย→H3": "✨ AI→H3",
    "แปลงคำบรรยายภาษาไทยของช็อตนี้เป็นโครงสร้าง H3 Prompt": "Convert this shot's scene brief into structured H3 Prompt",
    "ลบช็อตนี้": "Delete this shot",

    // Right Column: Aspect & Resolution, Duration, Audio & Params, Advanced, Live Log
    "ความละเอียด พารามิเตอร์ และบันทึกการทำงาน": "Resolution, Parameters & Live Log",
    "แนวภาพ & ความละเอียด": "Aspect Ratio & Resolution",
    "ปรับแต่งปุ่มสัดส่วนภาพ (เพิ่มหรือลบปุ่มแนวภาพ)": "Customize aspect ratio buttons (add, remove, or reorder)",
    "✎ ปรับปุ่ม": "✎ Edit",
    "สัดส่วนภาพ": "Aspect Ratio",
    "โหมดเรนเดอร์ความละเอียด (Render Stage)": "Resolution Render Pipeline (Render Stage)",
    "เรนเดอร์ 1 ขั้นตอนด้วยเอ็นจิน C++ Tela (รองรับโมเดล NVFP4 12 GB ความเร็วสูงเต็มสปีด)":
      "1-Stage native C++ Tela render (supports 12 GB NVFP4/INT4 checkpoints at maximum speed)",
    "1 ขั้นตอน": "1-Stage",
    "เรนเดอร์ 2 ขั้นตอนพร้อมอัพสเกลผ่านเอ็นจิน ComfyUI (โมเดล INT8 20 GB + ขยาย Latent 3D + รีไฟน์ความละเอียดสูง)":
      "2-Stage Latent 3D Upscale via ComfyUI (20 GB INT8 checkpoint + 3D Latent Upscaler + high-res DiT refine)",
    "2 ขั้นตอน - อัพสเกล": "2-Stage Upscale",
    "ขนาดแนะนำ (★)": "Recommended Size (★)",
    "ขนาดความละเอียดแนะนำ (★)": "Resolution (★ Recommended)",
    "พิมพ์ขนาดกำหนดเอง (กว้างxสูง · ต้องหาร 32 ลงตัว)": "Custom Render Size (WxH · divisible by 32)",
    "เช่น 1312x736": "e.g. 1312x736",
    "✎ กำหนดขนาดเอง (พิมพ์ กว้างxสูง)...": "✎ Custom Size (Enter W×H)...",
    "อ่านเหตุผลที่แนะนำความละเอียดนี้": "Read why ~0.97 MP resolution is recommended",
    "ⓘ อ่าน": "ⓘ Why?",
    "ขนาดสั่งเรนเดอร์ (WxH)": "Render Size (WxH)",
    "⚡ อัพสเกล C++ อัตโนมัติหลังเรนเดอร์ (--upscaler · ใหม่ v0.5.19)":
      "⚡ Auto C++ Post-Render Upscaler (--upscaler · New v0.5.19)",
    "อัพสเกลวิดีโอและภาพนิ่งด้วยเอ็นจิน C++/CUDA ในตัว Tela 0.5.19 (ไม่ต้องพึ่ง ComfyUI · รองรับโมเดล NVFP4/INT4 และคงเสียงพูดเดิม 100%)":
      "Upscale video & images directly with Tela 0.5.19 native C++/CUDA engine (no ComfyUI required · works with NVFP4/INT4 & preserves 100% synced audio)",
    "ปิด — เรนเดอร์ขนาดปกติ": "Off — Native resolution",
    "⚡ RelayVSR ×2 (C++ เร็วพิเศษ ~3–5 วิ · แนะนำ ★)": "⚡ RelayVSR ×2 (Ultra-fast C++ ~3–5s · Recommended ★)",
    "⚡ RelayVSR ×4 (ขยาย 4 เท่าความเร็วสูง)": "⚡ RelayVSR ×4 (High-speed 4× upscale)",
    "🔍 SeedVR2 3B ×2 (C++ รายละเอียดผิวและเส้นผมคมชัดสูง)":
      "🔍 SeedVR2 3B ×2 (C++ high-detail skin & hair texture)",
    "Stage 1 · ต้นแบบ (MP)": "Stage 1 · Base (MP)",
    "Stage 2 · ขยายภาพ (MP)": "Stage 2 · Upscaled (MP)",
    "beta (★ แนะนำ)": "beta (★ Recommended)",
    "ManualSigmas สำหรับรีไฟน์ DiT ความละเอียดสูงใน Stage 2 (3 สเต็ปตาม workflow-ultrawide.json)":
      "ManualSigmas schedule for Stage 2 high-res DiT refinement (3 steps matching workflow-ultrawide.json)",
    "รันผ่านเอ็นจิน ComfyUI (INT8 Diffusion) -> MinimaxH3LatentUpscaler3D(bf16) -> Stage 2 SamplerCustomAdvanced(ManualSigmas) -> VAEDecode":
      "Executed via ComfyUI (INT8 Diffusion) -> MinimaxH3LatentUpscaler3D(bf16) -> Stage 2 SamplerCustomAdvanced(ManualSigmas) -> VAEDecode",
    "ความยาววิดีโอ (3s – 120s)": "Video Duration (3s – 120s)",
    "ความยาววิดีโอมาตรฐาน 3 ถึง 15 วินาที": "Standard video duration (3 to 15 seconds)",
    "🎞️ คลิปลองเทค (20s – 120s)": "🎞️ Long-Take (20s – 120s)",
    "🎞️ คลิปลองเทคยาวพิเศษ (20s – 120s · กิน VRAM เท่าเดิม · แบ่งบทพูดด้วย ||)":
      "🎞️ Extended Long-Take (20s – 120s · Flat VRAM usage · Split dialogue with ||)",
    "✎ กำหนดเอง": "✎ Custom",
    "กำหนดความยาววิดีโอเองอย่างอิสระ (1 – 120 วินาที)": "Set custom video duration freely (1 – 120 seconds)",
    "ระบุความยาวเอง:": "Custom duration:",
    "วินาที (สูงสุด 120s)": "seconds (max 120s)",
    "💡 คลิปยาวเกิน 60s ใช้เวลาเรนเดอร์นานขึ้น แนะนำคั่นบทพูดแต่ละช่วงด้วย ||":
      "💡 Clips over 60s take longer to render — separate dialogue segments with ||",
    "เสียง & พารามิเตอร์เรนเดอร์": "Audio & Render Parameters",
    "โหมดเสียง (Audio Mode)": "Audio Mode",
    "generate — AI สร้างเสียง": "generate — AI Synced Audio",
    "forced — ใช้เสียงจากเรฟ": "forced — Lock Reference Audio",
    "none — ปิดเสียง (เงียบ)": "none — Silent (No Audio)",
    "⚡ ON (เร็ว)": "⚡ ON (Fast)",
    "🎯 OFF (ชัด)": "🎯 OFF (Sharp)",
    "🔒 ล็อกช่วงเวลาเสียงพูดจากเรฟ (วินาที · ไม่บังคับ)": "🔒 Partial Reference Audio Lock Range (sec · optional)",
    "เช่น 0-5.5 (เว้นว่าง = ล็อกเสียงเรฟทั้งคลิป)": "e.g. 0-5.5 (blank = lock reference audio for entire clip)",
    "ฟีเจอร์ใหม่ Tela 0.5.19 (--audio forced:start-end): ล็อกเสียงจากเรฟเฉพาะช่วงวินาทีที่ระบุ แล้วให้ AI สร้างเสียงช่วงที่เหลือ":
      "New in Tela 0.5.19 (--audio forced:start-end): lock reference audio only for the specified seconds and let AI generate the rest",
    "ตัวเร่งความเร็วภาพ/วิดีโอเรฟ (Ref Cache · DnA)": "Reference KV Accelerator (Ref Cache · DnA)",
    "Divide and Accelerate (DnA): แคชค่า Reference KV ข้ามสเต็ป ช่วยให้โหมด Ref2VA เร็วขึ้น 20%–45%":
      "Divide and Accelerate (DnA): caches Reference KV across steps, speeding up Ref2VA by 20%–45%",
    "auto — เร่งความเร็วอัตโนมัติเมื่อมีเรฟ (★ แนะนำ)": "auto — Auto-accelerate when refs attached (★ Recommended)",
    "dna — แคชเต็มสปีด (Ref2VA เร็วขึ้น 20–45%)": "dna — Full-speed KV cache (Ref2VA 20–45% faster)",
    "dna:0,2 — แคชสมดุลรีเฟรชกลางทาง (คมชัดพิเศษ)": "dna:0,2 — Balanced mid-step refresh (Extra sharp)",
    "off — ปิดการแคชเรฟ": "off — Disable Ref KV cache",
    "Seed": "Seed",
    "Seed (-1=สุ่ม)": "Seed (-1=Random)",
    "สุ่มเลข Seed ใหม่": "Roll new random Seed",
    "สุ่มเลข Seed ใหม่ทันที": "Generate a new random Seed immediately",
    "ล็อค Seed": "Lock Seed",
    "ล็อค Seed อยู่: จะใช้เลข Seed เดิมซ้ำในรอบถัดไป (คลิกเพื่อปลดล็อค)":
      "Seed Locked: keeps the exact same Seed on next render (click to unlock)",
    "ปลดล็อคอยู่: จะสุ่มเลข Seed ใหม่ทุกครั้งหลังเรนเดอร์เสร็จ (คลิกเพื่อล็อค Seed)":
      "Seed Unlocked: rolls a fresh random Seed after each render (click to lock)",
    "ตั้งค่าขั้นสูง (Sampler 10 ตัว · VRAM/RAM · CRF · SwiGLU)":
      "Advanced Settings (10 Samplers · VRAM/RAM · CRF · SwiGLU)",
    "ตั้งค่าขั้นสูง (ตัวเร่งความเร็ว · VRAM/RAM · คุณภาพไฟล์ MP4)":
      "Advanced Settings (Speed Caches · VRAM/RAM · MP4 Quality)",
    "Sampler (ครบ 10 ตัว)": "Sampler (All 10)",
    "res_2s (RES4LYF คมชัดสูง · ใหม่ ★)": "res_2s (RES4LYF High Detail · New ★)",
    "piflow (pi-H3 DWD เร็วพิเศษ)": "piflow (pi-H3 DWD Ultra-fast)",
    "euler_ancestral (พลิ้วธรรมชาติ)": "euler_ancestral (Natural organic motion)",
    "er_sde (รายละเอียดพื้นผิวสูง)": "er_sde (Rich micro-texture)",
    "VRAM Budget (การ์ดจอ)": "VRAM Budget (GPU)",
    "auto (ปรับอัตโนมัติ ★)": "auto (Automatic ★)",
    "6 GB (ประหยัด VRAM)": "6 GB (Low VRAM)",
    "4 GB (การ์ดจอเล็ก)": "4 GB (Entry GPU)",
    "3 GB (ประหยัดสุด / Upscaler)": "3 GB (Ultra-low / Upscaler)",
    "RAM Budget (แรมเครื่อง)": "RAM Budget (System RAM)",
    "จำกัดเพดานใช้แรมเครื่อง (Host RAM) และสลับลง SSD NVMe อัตโนมัติสำหรับเครื่องแรม 16–32 GB":
      "Cap host system RAM usage and spill cleanly to NVMe SSD on 16–32 GB RAM PCs",
    "16 GB (สำหรับโน้ตบุ๊ก/PC 16GB)": "16 GB (For 16 GB Laptops/PCs)",
    "auto — รันรวดเดียว ★": "auto — Single pass ★",
    "single — บังคับรวดเดียว": "single — Force single pass",
    "warmup:4:5 (เชื่อมเนียน)": "warmup:4:5 (Smooth blend)",
    "pin (ล็อกเฟรมรอยต่อ)": "pin (Pin boundary frames)",
    "average (เฉลี่ยรอยต่อ)": "average (Average overlap)",
    "ปิด (--swiglu-quant off) เพื่อเพิ่มความละเอียดอ่อนของ LoRA บางตัวเมื่อรัน 4-bit/8-bit":
      "Set 'off' (--swiglu-quant off) to preserve subtle LoRA nuances on 4-bit/8-bit models",
    "auto (มาตรฐาน ★)": "auto (Standard ★)",
    "on (เปิดเร่งความเร็ว)": "on (Force quantized speed)",
    "off (เนียนพิเศษสำหรับ LoRA)": "off (Full precision for LoRAs)",
    "คุณภาพ MP4 (CRF)": "MP4 Quality (CRF)",
    "0 = Lossless ชัดสุดไฟล์ใหญ่ · 16 = คมชัดสูงมาตรฐาน ★ · 23 = ไฟล์ประหยัดพื้นที่":
      "0 = Lossless (largest file) · 16 = Studio high quality ★ · 23 = Compact file size",
    "yuv420p (รองรับทุกแอป ★)": "yuv420p (Universal compatibility ★)",
    "yuv444p (สีเต็ม Master)": "yuv444p (Full chroma Master)",
    "off (มาตรฐาน)": "off (Standard)",
    "auto (เร่งคลิปสั้น)": "auto (Boost short clips)",
    "on (บังคับเปิด)": "on (Force enable)",
    "บันทึกการทำงาน (Live Log)": "Live Log",
    "คัดลอกคำสั่ง CLI ล่าสุด": "Copy last CLI command",
    "เลื่อนบรรทัดล่างสุดอัตโนมัติ": "Auto-scroll to latest log line",
    "+ ต่อ": "+ Follow",
    "ล้างหน้าต่างบันทึก": "Clear log output",
    "> พร้อมใช้งาน Tela Studio Pro — เลือกโมเดลและกดเริ่มเรนเดอร์ได้เลยครับ":
      "> Tela Studio Pro ready — select a checkpoint and click Render to start.",
    "> ล้างหน้าต่างบันทึกแล้ว": "> Log cleared.",
    "ตรวจการ์ดจอ...": "Detecting GPU...",
    "ไม่พบ GPU": "No GPU detected",

    // System Settings Dialog
    "⚙ ตั้งค่าระบบ": "⚙ System Settings",
    "ปิดโปรแกรม (คืน VRAM)": "Quit App (Free VRAM)",
    "ปิดหน้าต่างตั้งค่าระบบ": "Close System Settings",
    "🌐 ภาษาหน้าจอ (UI Language)": "🌐 UI Language",
    "หมวดการตั้งค่าระบบ": "System Settings Tabs",
    "📁 โฟลเดอร์ & ระบบ": "📁 Folders & System",
    "⚡ แปลงโมเดล 4-Bit": "⚡ 4-Bit Model Converter",
    "🔄 อัปเดต UI": "🔄 UI Update",
    "เพดานการใช้ VRAM ของการ์ดจอ (System VRAM Limit)": "GPU VRAM Ceiling (System VRAM Limit)",
    "ปรับอัตโนมัติ": "Auto",
    "auto (ไม่จำกัดเพดานระบบ · ปรับตามหน้าหลัก ★)": "auto (No global cap · Follow main UI ★)",
    "50% ของ VRAM การ์ดจอ (ครึ่งหนึ่ง · เผื่อโปรแกรมอื่น)": "50% of GPU VRAM (Half · Headroom for other apps)",
    "50% ของ VRAM การ์ดจอ": "50% of GPU VRAM",
    "60% ของ VRAM การ์ดจอ": "60% of GPU VRAM",
    "75% ของ VRAM การ์ดจอ (สมดุลความเร็ว + ประหยัด)": "75% of GPU VRAM (Balanced speed + headroom)",
    "75% ของ VRAM การ์ดจอ": "75% of GPU VRAM",
    "85% ของ VRAM การ์ดจอ": "85% of GPU VRAM",
    "3 GB (ประหยัดสุด · Roofline Streaming)": "3 GB (Lowest · Roofline Streaming)",
    "กำหนดเพดาน VRAM ถาวรให้ทั้งโหมดเรนเดอร์, Upscaler และ Warm Engine (ส่วนที่เกินเพดานจะสตรีมผ่าน RAM/SSD อัตโนมัติ)":
      "Enforces a persistent VRAM cap across Render, Upscaler, and Warm Engine (excess weights stream automatically via RAM/SSD).",
    "⚠️ ยังไม่ได้ใส่คีย์:": "⚠️ API Key Missing:",
    "ควรใช้คีย์ Gemini API:": "Why use Gemini API Key:",
    "แปลงภาษาไทยเป็น H3 Prompt ได้สมบูรณ์แม่นยำกว่าโหมดออฟไลน์มาก วิเคราะห์ภาพอ้างอิงได้ และรองรับการทำคลิปหลายช็อต (Multi-Shot) เต็มรูปแบบ · 🔒 คีย์ของคุณเก็บไว้ในเครื่องเท่านั้น ไม่ถูกแชร์ให้ใคร ปลอดภัย 100%":
      "Produces far more complete & accurate H3 Prompts than offline mode, analyzes reference images, and unlocks full Multi-Shot directing · 🔒 Your key stays strictly on your own PC—never shared with anyone, 100% safe.",
    "Google API Key (": "Google API Key (",
    "แนะนำที่สุด ★": "Highly Recommended ★",
    "Google API Key (Gemini — ทางเลือกเสริม)": "Google API Key (Gemini — Optional)",
    "📴 โหมด Offline H3 Builder": "📴 Offline H3 Builder Mode",
    "⚠️ ยังไม่ได้ตั้งค่าคีย์": "⚠️ API Key Not Set",
    "⚠️ ยังไม่ได้ตั้งค่าคีย์ (ข้อบังคับ)": "⚠️ API Key Required",
    "วางคีย์ AQ.... หรือ AIzaSy... จาก Google AI Studio": "Paste AQ.... or AIzaSy... key from Google AI Studio",
    "วางคีย์ AQ.... หรือ AIzaSy... (เว้นว่างเพื่อใช้ Offline H3 Builder)":
      "Paste AQ.... or AIzaSy... key (leave blank to use Offline H3 Builder)",
    "วางคีย์ AQ.... หรือ AIzaSy... จาก Google AI Studio ที่นี่ (ข้อบังคับ)":
      "Paste AQ.... or AIzaSy... key from Google AI Studio here (Required)",
    "แสดงรหัส Gemini API Key": "Show or hide Gemini API Key",
    "👁 แสดง": "👁 Show",
    "🙈 ซ่อน": "🙈 Hide",
    "🧪 ทดสอบคีย์": "🧪 Test Key",
    "⏳ กำลังทดสอบ...": "⏳ Testing...",
    "ล้างคีย์ที่บันทึกไว้": "Remove saved API key",
    "ล้างคีย์": "Clear Key",
    "รุ่นโมเดล Gemini (รองรับ Flash หลายเวอร์ชัน + สลับอัตโนมัติ)":
      "Gemini Model (Multi-version Flash + Automatic Fallback)",
    "ดึงรายชื่อโมเดล Gemini ล่าสุดทั้งหมดที่คีย์ของคุณรองรับจากเซิร์ฟเวอร์ Google":
      "Fetch all live Gemini models supported by your API key directly from Google",
    "↻ ดึงรุ่นจากคีย์": "↻ Fetch Key Models",
    "⏳ ดึงรุ่น...": "⏳ Fetching...",
    "Gemini 3.x Flash (แนะนำ · รองรับทั้งบัญชีเก่าและใหม่)":
      "Gemini 3.x Flash (Recommended · Works for all new & existing accounts)",
    "gemini-3.5-flash (★ แนะนำ — ฉลาด+เร็ว · โควตาฟรี)":
      "gemini-3.5-flash (★ Recommended — Smart + Fast · Free tier)",
    "gemini-3.8-flash (ซีรีส์ 3.8 ล่าสุด · แม่นยำสูง)":
      "gemini-3.8-flash (Latest 3.8 series · High precision)",
    "gemini-3.7-flash (ซีรีส์ 3.7 Flash)": "gemini-3.7-flash (3.7 Flash series)",
    "gemini-3.6-flash (ซีรีส์ 3.6 Flash)": "gemini-3.6-flash (3.6 Flash series)",
    "gemini-3.5-flash-lite (เร็วพิเศษ · โควตาฟรีเยอะสุด)":
      "gemini-3.5-flash-lite (Ultra-fast · Highest free quota)",
    "gemini-3.1-flash-lite (3.1 Flash Lite ประหยัดโควตา)":
      "gemini-3.1-flash-lite (3.1 Flash Lite · Quota saver)",
    "Gemini Pro & รุ่นเดิม 2.5 (สำหรับบัญชีเก่า/โควตา Pro)":
      "Gemini Pro & Legacy 2.5 (Existing accounts / Pro quota)",
    "gemini-3.1-pro-preview (3.1 Pro งานซับซ้อน)": "gemini-3.1-pro-preview (3.1 Pro · Complex reasoning)",
    "gemini-2.5-flash (รุ่น 2.5 เดิม · เฉพาะบัญชีเก่า)": "gemini-2.5-flash (Legacy 2.5 · Existing accounts only)",
    "gemini-2.5-flash-lite (รุ่น 2.5 Lite · เฉพาะบัญชีเก่า)":
      "gemini-2.5-flash-lite (Legacy 2.5 Lite · Existing accounts only)",
    "gemini-2.5-pro (รุ่น 2.5 Pro · เฉพาะบัญชีเก่า)": "gemini-2.5-pro (Legacy 2.5 Pro · Existing accounts only)",
    "หากรุ่นที่เลือกถูกจำกัดสิทธิ์สำหรับบัญชีใหม่ ระบบจะสลับไปใช้รุ่น Gemini 3.x Flash ที่พร้อมใช้งานให้อัตโนมัติ":
      "If a selected legacy model is restricted on newer accounts, the system automatically falls back to an available Gemini 3.x Flash model.",
    "กำลังตรวจสอบ...": "Checking...",
    "✖ ไม่พบโฟลเดอร์": "✖ Folder not found",
    "⚠ จะสร้างโฟลเดอร์ใหม่อัตโนมัติ": "⚠ Will be created automatically",
    "เลือกโฟลเดอร์ models ของ ComfyUI": "Select ComfyUI models folder",
    "เลือกโฟลเดอร์ models ของ Tela": "Select Tela models folder",
    "เลือกโฟลเดอร์บันทึกผลลัพธ์วิดีโอและภาพ": "Select outputs folder for rendered videos and images",
    "เลือกโฟลเดอร์เก็บชุดสกิล AI (skills/)": "Select AI Skills Hub folder (skills/)",
    "📁 เลือก": "📁 Browse",
    "⏳ เลือก...": "⏳ Browsing...",
    "เปิดโฟลเดอร์ใน Windows Explorer": "Open folder in Windows Explorer",
    "เปิด": "Open",
    "โฟลเดอร์เก็บผลลัพธ์ (Outputs)": "Outputs Folder",
    "คืนพื้นที่ VRAM ที่ค้างใน ComfyUI อัตโนมัติก่อนเรนเดอร์ (เมื่อ ComfyUI ว่าง)":
      "Automatically free idle ComfyUI VRAM before rendering",
    "🔥 เปิดโหมดค้างโมเดลในแรม (Warm Engine) เป็นค่าเริ่มต้นเมื่อเปิดโปรแกรม":
      "🔥 Start Warm Engine (keep model resident in memory) by default on launch",
    "ตั้งค่าเพิ่มเติม (โฟลเดอร์ LoRA เสริม · Skills · ComfyUI URL)":
      "More Settings (Extra LoRA Folders · Skills Hub · ComfyUI URL)",
    "⚙ จัดการโฟลเดอร์ LoRA เพิ่มเติม (หลายโฟลเดอร์)...": "⚙ Manage Extra LoRA Folders (Multi-folder)...",
    "โฟลเดอร์ชุดสกิล AI (Skills Hub)": "AI Skills Hub Folder",
    "↺ คืนค่าเริ่มต้น": "↺ Reset Defaults",
    "ปิด": "Close",
    "💾 บันทึก": "💾 Save",
    "NVFP4 (~12.8 GB สำหรับ RTX 50 เร็วขึ้น ~2×)": "NVFP4 (~12.8 GB for RTX 50 · ~2× faster)",
    "INT4 (~11.8 GB สำหรับ RTX 30/40/50 ประหยัด VRAM)": "INT4 (~11.8 GB for RTX 30/40/50 · Low VRAM)",
    "1. เลือกโมเดลต้นฉบับ (INT8 จาก ComfyUI)": "1. Source Checkpoint (INT8 from ComfyUI)",
    "ไม่พบโมเดล INT8 ใน ComfyUI\\models\\diffusion_models": "No INT8 checkpoints found in ComfyUI\\models\\diffusion_models",
    "2. รูปแบบความเร็วสูง": "2. Target High-Speed Format",
    "3. ฝัง LoRA ถาวร (ไม่บังคับ)": "3. Bake LoRA Permanently (Optional)",
    "ไม่ฝัง LoRA (แนะนำ)": "Do not bake LoRA (Recommended)",
    "ไม่ฝัง LoRA (แนะนำ · เลือกสลับทีหลังได้)": "Do not bake LoRA (Recommended · load dynamically anytime)",
    "ชื่อไฟล์ผลลัพธ์": "Output Filename",
    "⚡ เริ่มแปลงโมเดล": "⚡ Start Conversion",
    "✨ แปลงโมเดลอัตโนมัติ": "✨ Auto-Convert Models",
    "✨ แปลงโมเดล 4-Bit อัตโนมัติ (เลือกตามรุ่นการ์ดจอของคุณ)":
      "✨ Automatic 4-Bit Model Converter (Matched to Your GPU)",
    "กำลังตรวจสอบรุ่นการ์ดจอและโมเดล INT8 ในเครื่อง...":
      "Detecting your GPU and scanning local INT8 checkpoints...",
    "หรือเลือกปรับแต่งเองด้านล่าง — แปลงโมเดล": "Or customize manually below — convert",
    "เก็บใน": "and save into",
    "กำลังเตรียมแปลงโมเดล...": "Preparing model quantization...",

    // Version Check & Update Confirmation Dialogs
    "🔄 เช็คเวอร์ชั่น & อัปเดตระบบ": "🔄 Version Check & Engine Update",
    "ปิดหน้าต่างเช็คเวอร์ชั่น": "Close Version Check dialog",
    "กดปุ่มเช็กอัปเดตเพื่อตรวจสอบเวอร์ชันล่าสุด": "Click Check Latest Version to query GitHub Releases",
    "⏳ กำลังตรวจสอบเวอร์ชันล่าสุดอัตโนมัติ...": "⏳ Checking latest version automatically...",
    "⬆ ยืนยันการอัปเดต": "⬆ Confirm Update",
    "มีอัปเดตใหม่": "New update available",
    "🛠️ ดูสาเหตุ & วิธีแก้": "🛠️ Why & How to Fix",
    "จำนวนรอบเรนเดอร์ต่อเนื่อง (Batch)": "Sequential Batch Count",
    "พิมพ์กำหนดจำนวนรอบเรนเดอร์ต่อเนื่องได้อย่างอิสระ (สุ่ม Seed ใหม่ทุกรอบอัตโนมัติเพื่อคัด Best Shot · กิน VRAM เท่าเดิม)":
      "Enter any custom batch count freely (auto-randomizes Seed every round to pick your Best Shot · zero extra VRAM)",
    "รอบ": "runs",
    "🛠️ วิเคราะห์สาเหตุ Error & วิธีแก้ไข": "🛠️ Error Diagnosis & How to Fix",
    "ปิดหน้าต่างวิเคราะห์ปัญหา": "Close error diagnosis dialog",
    "🔴 สาเหตุที่เกิดปัญหานี้": "🔴 Why This Happened",
    "✅ วิธีแก้ไข (ทำตามได้ทันที)": "✅ Recommended Fix",
    "📋 คัดลอกรายละเอียดเพื่อแจ้งปัญหากับแอดมิน": "📋 Copy Details to Report to Admin",
    "ผู้ให้บริการ AI คิดและแปลงพร้อมต์": "AI Prompt & Director Provider",
    "🟢 NVIDIA Build (ฟรี)": "🟢 NVIDIA Build (Free)",
    "🦙 Ollama (Local ฟรี)": "🦙 Ollama (Local Free)",
    "ชื่อโมเดล AI (แนะนำโมเดล VL เพื่อส่องภาพอ้างอิงได้)": "AI Model ID (VL model recommended for image refs)",
    "↻ ดึงรุ่นจาก API": "↻ Fetch Models",
    "🧪 ทดสอบเชื่อมต่อ": "🧪 Test Connection",
    "⚖️ เทียบ A/B": "⚖️ Compare A/B",
    "⚖️ เปรียบเทียบผลงาน A / B": "⚖️ A / B Side-by-Side Compare",
    "▶ เล่นพร้อมกัน": "▶ Play Both",
    "⏸ หยุดพร้อมกัน": "⏸ Pause Both",
    "↺ เริ่มต้น 0.0s": "↺ Restart 0.0s",
    "ซิงก์เวลา A↔B": "Sync A↔B",
    "✨ สิ่งที่อัปเดตและประโยชน์ที่ได้รับในเวอร์ชันนี้:": "✨ What's New & Immediate Benefits for Your Studio:",
    "✨ สรุปอัปเดตล่าสุด (v0.5.19):": "✨ Latest Update Summary (v0.5.19):",
    "✨ สรุปสิ่งที่อัปเดตในเวอร์ชันนี้:": "✨ Update Summary:",
    "🎯 LoRA แบบใหม่แม่นยำเทียบเท่า ComfyUI": "🎯 ComfyUI-parity LoRA weight accuracy",
    "🚀 แคช Prompt ลงดิสก์ เรนเดอร์ซ้ำไวขึ้น": "🚀 Prompt disk cache for faster repeat renders",
    "🧠 Spark & จัดการ VRAM/RAM เสถียรขึ้น (≤24 GB)": "🧠 Smarter Spark & VRAM/RAM on ≤24 GB GPUs",
    "⚡ อัพสเกล C++ ในตัว (RelayVSR / SeedVR2)": "⚡ Built-in C++ Upscaler (RelayVSR / SeedVR2)",
    "🎬 เพิ่มตัวสุ่ม res_2s & เกลี่ยขอบ Mask เนียนขึ้น": "🎬 New res_2s sampler & smoother Mask feathering",
    "🔒 ล็อกช่วงเวลาเสียงพูด & รองรับภาษาไทย/UTF-8": "🔒 Partial audio time-lock & Windows UTF-8 fix",
    "↻ เช็กเวอร์ชันล่าสุด": "↻ Check Latest Version",
    "⏳ กำลังเช็ก...": "⏳ Checking...",
    "⬆ อัปเดต Tela Engine": "⬆ Update Tela Engine",
    "📦 เปิดหน้า GitHub Releases (Tela Studio Pro) ↗": "📦 Open GitHub Releases (Tela Studio Pro) ↗",
    "📦 GitHub ↗": "📦 GitHub ↗",
    "📘 Facebook ↗": "📘 Facebook ↗",
    "▶ YouTube ↗": "▶ YouTube ↗",
    "🎨 อัปเดตหน้าเว็บ UI ย่อย (Tela Studio Pro)": "🎨 Lightweight UI Patch Updater (Tela Studio Pro)",
    "ดึงเฉพาะไฟล์ที่แก้ไขจากหน้าแรก GitHub (": "Fetches only changed files from GitHub main (",
    "กดปุ่มเช็กอัปเดต UI เพื่อตรวจสอบไฟล์แก้ไขล่าสุดจาก GitHub": "Click Check UI Update to check GitHub for lightweight patches",
    "กดปุ่มเช็กอัปเดต UI เพื่อตรวจสอบไฟล์แก้ไขล่าสุด": "Click Check UI Update to check for the latest UI fixes",
    "✨ รายการแก้ไขในอัปเดตนี้:": "✨ Changes in This Update:",
    "✨ รายการแก้ไข UI ล่าสุด:": "✨ Latest UI Changes:",
    "↻ เช็กอัปเดต UI": "↻ Check UI Update",
    "⬆ อัปเดต UI ตอนนี้": "⬆ Update UI Now",
    "📦 หน้าแรก GitHub ↗": "📦 GitHub Repo ↗",
    "อัปเดตเฉพาะไฟล์ย่อยใน": "Updates only small files inside",
    "โดยไม่ต้องโหลดไฟล์ .zip ใหญ่ — โมเดล, ผลงาน, โฟลเดอร์ที่ตั้งไว้ และ API Key อยู่ครบ 100%":
      "without downloading full .zip releases — your models, outputs, folders, and API Key remain 100% intact.",
    "ปิดหน้าต่าง": "Close",
    "⬆ ยืนยันการอัปเดต Tela Core Engine": "⬆ Confirm Tela Core Engine Update",
    "ปิดหน้าต่างยืนยันการอัปเดต": "Close update confirmation dialog",
    "อัปเกรดเอ็นจินเป็นเวอร์ชันใหม่": "Upgrade Core Engine to Latest Release",
    "✨ สิ่งที่อัปเดตและประโยชน์ที่ UI ของคุณจะได้รับทันที:":
      "✨ Release Highlights & Immediate Benefits for Your UI:",
    "ปลอดภัยต่อ UI ของคุณ 100%:": "100% Safe for Your UI & Data:",
    "ปลอดภัยต่อ UI 100%:": "100% Safe for Your UI:",
    "ยกเลิก": "Cancel",
    "⬆ ยืนยันและเริ่มอัปเดตตอนนี้": "⬆ Confirm & Start Update Now",

    // 4-Bit Quantize Confirmation Dialog & Server Quantize Statuses
    "⚡ ยืนยันการแปลงโมเดล 4-Bit": "⚡ Confirm 4-Bit Model Conversion",
    "ปิดหน้าต่างยืนยันการแปลงโมเดล": "Close conversion confirmation dialog",
    "โมเดลต้นฉบับ:": "Source Checkpoint:",
    "รูปแบบความเร็วสูง:": "Target Format:",
    "ฝัง LoRA:": "Bake LoRA:",
    "ไม่ฝัง LoRA": "None (No baked LoRA)",
    "ไฟล์ผลลัพธ์:": "Output File:",
    "โปรดยืนยันก่อนเริ่มแปลง:": "Please Confirm:",
    "⚡ ยืนยันและเริ่มแปลงโมเดล": "⚡ Confirm & Start Conversion",
    "พร้อมแปลงโมเดล": "Ready to convert model",
    "ยกเลิกการแปลงโมเดลแล้ว": "Model conversion cancelled",
    "ไม่พบ NVIDIA GPU": "No NVIDIA GPU detected",
    "Warm Engine ไม่ได้ทำงานอยู่": "Warm Engine is not active.",
    "กรุณารอให้งานเรนเดอร์ปัจจุบันเสร็จสิ้นก่อนแปลงโมเดลครับ":
      "Please wait for the current render to finish before converting a model.",
    "กำลังแปลงโมเดลอยู่ กรุณารอสักครู่ครับ": "A model conversion is already running. Please wait.",
    "รูปแบบเป้าหมายต้องเป็น nvfp4 หรือ int4 เท่านั้น": "Target format must be nvfp4 or int4.",
    "กรุณาเลือกไฟล์โมเดลต้นฉบับ (INT8 / BF16) จาก ComfyUI":
      "Please select a source checkpoint (INT8 / BF16) from ComfyUI.",
    "กำลังเรนเดอร์งานอื่นอยู่ กรุณารอหรือกดหยุดก่อนครับ":
      "Another render is currently running. Please wait or click Stop first.",
    "กรุณาระบุชื่อ Preset": "Please enter a Preset name.",
    "ไม่ได้ระบุพาธไฟล์": "File path not specified.",

    // Mask Painter Dialog
    "🖌️ วาดมาสก์ขาว-ดำ สำหรับแก้ไขเฉพาะจุด / ซ่อมใบหน้า (FaceFix)":
      "🖌️ Paint B&W Mask for Regional Inpaint / FaceFix",
    "ปิดหน้าต่างวาดมาสก์": "Close Mask Painter",
    "🖌️ พู่กันระบาย (จุดที่จะแก้)": "🖌️ White Brush (Area to Edit)",
    "🧽 ยางลบ (ล็อกภาพเดิม)": "🧽 Eraser (Lock Original)",
    "🗑️ ล้างทั้งหมด": "🗑️ Clear All",
    "⬜ ระบายเต็มจอ": "⬜ Fill White",
    "💾 บันทึกและใช้มาสก์นี้ทันที": "💾 Save & Apply Mask",
    "⏳ กำลังบันทึกมาสก์...": "⏳ Saving mask...",

    // Aspect Ratio Customizer Dialog
    "✎ ปรับแต่งปุ่มสัดส่วนภาพ (Aspect Ratio)": "✎ Customize Aspect Ratio Buttons",
    "ปิดหน้าต่างปรับแต่งปุ่มสัดส่วนภาพ": "Close Aspect Ratio Customizer",
    "ปุ่มที่แสดงอยู่บนหน้าหลัก": "Active Aspect Buttons on Main Panel",
    "⚡ จิ้มเพิ่มด่วนจากสัดส่วนยอดนิยม": "⚡ Quick-Add Popular Ratios",
    "+ เพิ่มสัดส่วนกำหนดเอง (คำนวณพิกเซล ÷32 อัตโนมัติ)": "+ Add Custom Ratio (Auto ÷32 Pixel Calculator)",
    "สัดส่วน กว้าง:สูง": "Ratio W:H",
    "เช่น 4:5 หรือ 1.85:1": "e.g. 4:5 or 1.85:1",
    "ชื่อปุ่ม (ไม่บังคับ)": "Label (Optional)",
    "เช่น IG Feed, Cinema": "e.g. IG Feed, Cinema",
    "+ เพิ่ม": "+ Add",
    "พิมพ์อัตราส่วน เช่น 4:5 เพื่อดูขนาดพิกเซลแนะนำอัตโนมัติ":
      "Type a ratio like 4:5 to preview auto-calculated ÷32 pixel dimensions",
    "รูปแบบอัตราส่วน เช่น 4:5, 3:4, 1.85:1 หรือ 2.39:1":
      "Enter a ratio format such as 4:5, 3:4, 1.85:1, or 2.39:1",
    "ต้องมีอย่างน้อย 1 ปุ่ม": "At least 1 aspect button is required",
    "↺ คืนค่าเริ่มต้น (3 ปุ่มหลัก)": "↺ Reset Defaults (3 Core Ratios)",
    "💾 บันทึกปุ่มสัดส่วน": "💾 Save Aspect Buttons",

    // Resolution Recommendation Info Dialog
    "💡 ทำไมจึงแนะนำความละเอียด ~0.97 MP?": "💡 Why Is ~0.97 MP Recommended?",
    "ปิดหน้าต่างคำอธิบายความละเอียด": "Close resolution guide",
    "ค่าแนะนำปัจจุบัน:": "Current Recommended Size:",
    "ตรงกับขนาดที่โมเดลถูกฝึกมา (~1.0 MP):": "Matches Native Training Budget (~1.0 MP):",
    "โมเดลวิดีโอ MiniMax-H3 ถูกเทรนที่งบพิกเซล ~0.95–1.00 MP ทำให้สัดส่วนร่างกายไม่เพี้ยน ใบหน้าไม่ซ้อน การเคลื่อนไหวเป็นธรรมชาติ และปากลิปซิงค์แม่นยำที่สุด (การฝืนเรนเดอร์ 1 ขั้นตอนไปที่ Full HD โดยตรงอาจเกิดภาพซ้อนและช้าลงทวีคูณ)":
      "MiniMax-H3 video models were trained at a ~0.95–1.00 MP pixel budget, giving the most accurate body proportions, natural motion, zero duplicated faces, and tightest lip-sync. (Forcing 1-stage directly to Full HD causes ghosting and quadratic slowdown.)",
    "สมดุลความเร็ว & VRAM ดีที่สุด (การ์ดจอ 16 GB):": "Optimal Speed & VRAM Sweet Spot (16 GB GPUs):",
    "เรนเดอร์พร้อมใส่ภาพ/เสียงเรฟหลายไฟล์ได้ลื่นไหลโดยแรมการ์ดจอไม่ล้น":
      "Renders smoothly even with multiple reference images, videos, and audio clips without exhausting GPU VRAM.",
    "เข้าใจแล้ว": "Got It",

    // LoRA Folders Dialog & Search Popovers & Drop Overlay
    "⚙ ตั้งค่าโฟลเดอร์ LoRA": "⚙ Configure LoRA Folders",
    "ปิดหน้าต่างตั้งค่าโฟลเดอร์ LoRA": "Close LoRA Folders dialog",
    "รายการพาธโฟลเดอร์ LoRA (บรรทัดละ 1 โฟลเดอร์)": "LoRA Folder Paths (one folder per line)",
    "📁 เลือกโฟลเดอร์เพิ่ม...": "📁 Add Folder...",
    "⏳ กำลังเปิดหน้าต่างเลือกโฟลเดอร์...": "⏳ Opening folder picker...",
    "เปิดโฟลเดอร์ใน Explorer": "Open Folder in Explorer",
    "↺ คืนค่าเริ่มต้น (ComfyUI)": "↺ Reset Default (ComfyUI)",
    "💾 บันทึกและสแกน LoRA ใหม่": "💾 Save & Rescan LoRAs",
    "พิมพ์คีย์เวิร์ดค้นหาโมเดลหลัก (Checkpoint)": "Search Checkpoint models by keyword",
    "🔍 พิมพ์คีย์เวิร์ดค้นหาโมเดลหลัก (เช่น nvfp4, int4, singularity, denomix, fl2va, image)...":
      "🔍 Search checkpoints (e.g. nvfp4, int4, singularity, denomix, fl2va, image)...",
    "พิมพ์คีย์เวิร์ดค้นหาไฟล์ LoRA": "Search LoRA files by keyword",
    "🔍 พิมพ์คีย์เวิร์ดค้นหา LoRA (เช่น anyflow2, pika, turbo, realism, fl2v)...":
      "🔍 Search LoRAs (e.g. anyflow2, pika, turbo, realism, fl2v)...",
    "ปล่อยคลิป (.mp4) หรือภาพ (.png) เพื่อโหลดการตั้งค่าทั้งหมด":
      "Drop Video (.mp4) or Image (.png) to Restore All Settings",
    "ดึงโมเดลหลัก · LoRA · Prompt · Seed · ความละเอียด กลับเข้าสู่ Tela Studio Pro ทันที (เหมือน ComfyUI Canvas)":
      "Instantly restores Checkpoint · LoRAs · Prompt · Seed · Resolution into Tela Studio Pro (just like ComfyUI Canvas)",

    // Common alerts, validation messages, and status feedback in app.js
    "Stage 1 ต้องอยู่ระหว่าง 0.10 – 12.00 MP ครับ": "Stage 1 must be between 0.10 and 12.00 MP.",
    "Stage 2 ต้องอยู่ระหว่าง Stage 1 ถึง 20.00 MP ครับ": "Stage 2 must be between Stage 1 and 20.00 MP.",
    "Stage 2 Refine Sigmas ต้องมีตัวเลขอย่างน้อย 2 ค่า (เช่น 0.9035, 0.6316, 0.3158, 0.0000) ครับ":
      "Stage 2 Refine Sigmas must contain at least 2 numeric values (e.g. 0.9035, 0.6316, 0.3158, 0.0000).",
    "กรุณาเลือกไฟล์โมเดลต้นฉบับ (INT8) ก่อนครับ": "Please select a source INT8 checkpoint first.",
    "เริ่มแปลงโมเดลไม่สำเร็จ": "Failed to start model conversion.",
    "⚠️ กรุณากรอก Google API Key ด้านบนแล้วกด '💾 บันทึก' ก่อนใช้งานปุ่มแปลงไทย → H3 Prompt":
      "⚠️ Please enter your Google API Key above and click '💾 Save' before using Thai → H3 Prompt.",
    "เลือกโฟลเดอร์": "Select folder",
    "เลือกโฟลเดอร์แล้ว — กดบันทึกด้านล่างเพื่อใช้งาน": "Folder selected — click Save below to apply.",
    "↺ คืนค่าเริ่มต้นในแบบฟอร์มแล้ว — กด 'บันทึกและสแกนโมเดลใหม่' เพื่อยืนยัน":
      "↺ Default values restored in form — click '💾 Save' to apply.",
    "กรุณาระบุโฟลเดอร์ models ของ ComfyUI": "Please specify the ComfyUI models folder.",
    "กรุณาระบุโฟลเดอร์ models ของ Tela": "Please specify the Tela models folder.",
    "กรุณาระบุโฟลเดอร์เก็บผลลัพธ์ (Outputs)": "Please specify the Outputs folder.",
    "กรุณาระบุโฟลเดอร์ชุดสกิล AI (Skills)": "Please specify the AI Skills Hub folder.",
    "ComfyUI Server URL ต้องขึ้นต้นด้วย http:// หรือ https://":
      "ComfyUI Server URL must start with http:// or https://",
    "⏳ กำลังบันทึกการตั้งค่าและสแกนโมเดลใหม่...": "⏳ Saving settings and rescanning models...",
    "✖ กรุณากรอก Google API Key ก่อนบันทึกเพื่อใช้งานปุ่ม '✨ แปลงไทย → H3 Prompt' ครับ":
      "✖ Please enter your Google API Key before saving to use '✨ Thai → H3 Prompt'.",
    "กรุณากรอก Google API Key ก่อนบันทึกเพื่อใช้งานปุ่ม '✨ แปลงไทย → H3 Prompt' ครับ":
      "Please enter your Google API Key before saving to use '✨ Thai → H3 Prompt'.",
    "⏳ กำลังตรวจสอบ Google API Key กับเซิร์ฟเวอร์ Google...": "⏳ Verifying Google API Key with Google servers...",
    "Google API Key ไม่ถูกต้อง": "Invalid Google API Key.",
    "✓ ตรวจสอบ Google API Key ผ่านแล้ว!": "✓ Google API Key verified!",
    "บันทึกการตั้งค่าไม่สำเร็จ": "Failed to save settings.",
    "✓ บันทึกและสแกนโมเดลใหม่เรียบร้อย!": "✓ Settings saved and models rescanned!",
    "บันทึกไม่สำเร็จ": "Failed to save.",
    "ยังไม่มีคลิปหรือภาพผลลัพธ์บนหน้าจอครับ กรุณาเรนเดอร์ก่อนหรือลากไฟล์มาวางในช่องต้นฉบับ (--canvas) ได้เลยครับ":
      "No rendered video or image is currently on stage. Please render first or drop a file directly into Source (--canvas).",
    "กรุณาเลือกไฟล์ต้นฉบับ (--canvas) หรือกดปุ่ม '📌 ใช้ผลลัพธ์บนจอเป็นต้นฉบับ' ก่อนเปิดกระดานวาดมาสก์ครับ":
      "Please select a Source file (--canvas) or click '📌 Use Stage Output as Source' before opening the Mask Painter.",
    "ไม่สามารถโหลดภาพต้นฉบับได้": "Unable to load source frame.",
    "โหลดภาพเฟรมต้นฉบับไม่สำเร็จ": "Failed to decode source preview frame.",
    "กรุณาตั้งชื่อไฟล์ RefMod ก่อนครับ (เช่น Hero_Character)":
      "Please enter a name for the new RefMod first (e.g. Hero_Character).",
    "กรุณาเลือกไฟล์ภาพ/วิดีโอ/เสียงต้นฉบับสำหรับสร้าง RefMod ก่อนครับ":
      "Please select a source image, video, or audio file to create the RefMod.",
    "สร้าง RefMod ไม่สำเร็จ": "Failed to create RefMod.",
    "⚠️ ยังไม่ได้ตั้งค่า Google API Key\n\nกรุณากรอก Google API Key ในหน้าต่าง System Settings ที่กำลังจะเปิดขึ้น แล้วกดบันทึกก่อนใช้งานปุ่ม '✨ แปลงไทย → H3 Prompt' ครับ":
      "⚠️ Google API Key Required\n\nPlease paste your Google API Key in the System Settings dialog opening now and click Save before using '✨ Thai → H3 Prompt'.",
    "ไม่สามารถแปลง Prompt ได้": "Unable to convert prompt.",
    "กรุณาพิมพ์คำบรรยายฉากในช็อตที่ต้องการก่อนครับ": "Please enter a scene description in at least one shot first.",
    "กรุณาพิมพ์ไอเดียฉากภาษาไทยในช่อง Prompt ก่อนครับ (เช่น: ชายหนุ่มเดินเข้าร้านกาแฟ เห็นหญิงสาวยืนหน้าเคาน์เตอร์ ช่วยคิดบทสนทนาและใส่ดนตรีสบายๆ)":
      "Please type a scene idea in the Prompt box first (e.g. A young man enters a sunlit cafe, spots a woman by the counter, add natural dialogue and warm acoustic music).",
    "กรุณาพิมพ์ชื่อ Preset ก่อนกดเซฟครับ": "Please type a Preset name before saving.",
    "ไม่พบ Metadata ในไฟล์นี้": "No metadata found in this file.",
    "ไม่พบ Metadata การตั้งค่าในไฟล์นี้ครับ": "No generation metadata found in this file.",
    "ไม่สามารถเริ่มอัพสเกลได้": "Unable to start upscaling.",
    "ไม่สามารถเริ่มเรนเดอร์ได้": "Unable to start rendering.",
    "กำลังตรวจสอบเวอร์ชันล่าสุดจาก GitHub...": "Checking latest release on GitHub...",
    "✖ ออฟไลน์ / เช็กเวอร์ชันไม่ได้": "✖ Offline / Unable to check version",
    "ไม่สามารถเริ่มอัปเดตได้": "Unable to start engine update.",
    "✖ กรุณาวาง Google API Key (ขึ้นต้นด้วย AQ.... หรือ AIzaSy...) ในช่องด้านบนก่อนกดทดสอบครับ":
      "✖ Please paste your Google API Key (AQ.... or AIzaSy...) in the field above before testing.",
    "⏳ กำลังเชื่อมต่อและตรวจสอบรหัสคีย์กับ Google Gemini API...":
      "⏳ Connecting and verifying key with Google Gemini API...",
    "⏳ กำลังทดสอบเชื่อมต่อ Google Gemini API...": "⏳ Testing Google Gemini API connection...",
    "ทดสอบไม่สำเร็จ": "API key test failed.",
    "✓ ทดสอบ Google API Key ผ่านและบันทึกอัตโนมัติแล้ว!": "✓ Google API Key verified and saved automatically!",
    "ต้องการลบ Google API Key ที่บันทึกไว้ออกจากเครื่องนี้หรือไม่?":
      "Remove the saved Google API Key from this computer?",
    "⚠️ ลบ Google API Key ออกเรียบร้อยแล้ว (กรุณาใส่คีย์ใหม่ก่อนใช้ปุ่มแปลงภาษาไทย)":
      "⚠️ Saved Google API Key removed. (Enter a key before using AI H3 Prompt conversion.)",
    "เพิ่มปุ่มได้สูงสุด 12 ปุ่มครับ (ลบปุ่มที่ไม่ได้ใช้ออกก่อน)":
      "Maximum of 12 aspect buttons allowed (remove an unused button first).",
    "กรุณากรอกในรูปแบบ กว้าง:สูง เช่น 4:5 หรือ 2.39:1 (ช่วง 0.15 ถึง 7:1)":
      "Please enter Width:Height format such as 4:5 or 2.39:1 (range 0.15 to 7:1).",
    "กรุณากรอกอัตราส่วนในรูปแบบ กว้าง:สูง เช่น 4:5 หรือ 2.39:1 ครับ":
      "Please enter a valid Width:Height ratio such as 4:5 or 2.39:1.",
    "บันทึกปุ่มสัดส่วนไม่สำเร็จ": "Failed to save aspect buttons.",
    "🧊 ปิดโหมด Warm Engine และคืนหน่วยความจำทั้งหมดแล้ว": "🧊 Warm Engine stopped and all GPU/RAM memory released.",
    "คืนพื้นที่ VRAM ของ Warm Engine เรียบร้อยแล้ว": "Warm Engine VRAM parked cleanly.",
    "✨ ซิงก์ H3 Prompt ล่าสุดจาก Antigravity Agent เข้าสู่ช่อง Prompt อัตโนมัติแล้ว!":
      "✨ Synced latest H3 Prompt into the Prompt editor automatically!",
    "➕ แทรกตัวคั่นจังหวะ ' || ' แล้ว — พิมพ์บทพูดของช่วงถัดไปต่อจากเครื่องหมาย || ได้เลยครับ":
      "➕ Inserted ' || ' window divider — type the next segment's dialogue/action after ||.",
    "⚠️ ยังไม่ได้ตั้งค่า Google API Key — เปิดหน้าต่าง System Settings เพื่อให้กรอกคีย์":
      "⚠️ Google API Key not set — opening System Settings.",
    "ℹ️ ปุ่ม '✨ แปลงไทย → H3 Prompt' พร้อมใช้งานในโหมด Offline H3 Builder (หากต้องการให้สมอง Gemini AI แปลฉากซับซ้อนและส่องรูปอ้างอิง เพิ่ม Google API Key ได้ที่ ⚙ ตั้งค่าระบบ)":
      "ℹ️ '✨ Thai → H3 Prompt' is ready in Offline H3 Builder mode (add an optional Google API Key in ⚙ System Settings anytime for Gemini AI translation & visual inspection).",
    "⚠️ ยังไม่ได้ตั้งค่า Google API Key — เมื่อกดปุ่ม '✨ แปลงไทย → H3 Prompt' ระบบจะเปิดหน้าต่าง ⚙ System Settings เพื่อให้กรอก Google API Key":
      "⚠️ Google API Key not configured — clicking '✨ Thai → H3 Prompt' will open ⚙ System Settings so you can paste your key.",
    "🎬 ปิดโหมดพรีวิว DWD — กลับสู่โหมด Video VAE คุณภาพเต็ม (คืนค่า Sampler / Steps / Precision มาตรฐานให้อัตโนมัติแล้ว)":
      "🎬 DWD Fast Preview disabled — restored full-quality Video VAE mode (Sampler / Steps / Precision reset to standard defaults).",
    "🎭 เปิดโหมด Viggle Remake — ปรับเป็น Sampler=euler · Steps=6 · CFG=1.0 (แนบวิดีโอไกด์ 1 คลิป + ภาพตัวละครเรฟ 1 ภาพ)":
      "🎭 Viggle Remake enabled — set Sampler=euler · Steps=6 · CFG=1.0 (attach 1 guide video + 1 character reference image).",
    "⚡ เลือก AnyFlow2 4-Step LoRA — ปรับพารามิเตอร์อัตโนมัติเป็น Steps=4 · Sampler=euler · Shift=12/3 · CFG=1.0 (โหมด 1 ขั้นตอน)":
      "⚡ AnyFlow2 4-Step LoRA selected — auto-configured Steps=4 · Sampler=euler · Shift=12/3 · CFG=1.0 (1-Stage).",

    // v1.3.0 — Welcome Splash Screen, Automatic Model Downloader, Free UI Font Scale, Ideogram 4.6, & Tela v0.5.25 Features
    ") · สร้างวิดีโอพร้อมเสียงพูด & ภาพนิ่ง AI ระดับสตูดิโอ":
      ") · Studio AI Video + Synced Speech & High-Resolution Still Images",
    "0 / 6 พร้อมใช้": "0 / 6 Ready",
    "1. กดยอมรับสิทธิ์ Ideogram 4.6 ↗": "1. Accept Ideogram 4.6 License ↗",
    "1. เครื่องคอมพิวเตอร์ของคุณเคยติดตั้ง": "1. Have you installed",
    "มาก่อนหรือไม่?": "on this computer before?",
    "2. ตรวจสอบและดาวน์โหลดโมเดลอัตโนมัติ": "2. Auto-Check & Download Models",
    "2. สร้างรหัส Access Token (Read) ฟรี ↗": "2. Create Free Access Token (Read) ↗",
    "Spectral Tracing (DCT Diffusion จากหยาบไปละเอียด) ช่วยเร่งความเร็วการเรนเดอร์":
      "Spectral Tracing (coarse-to-fine DCT diffusion) accelerates video & image rendering",
    "auto (int8 มาตรฐาน ★)": "auto (Standard int8 ★)",
    "auto (ตามไฟล์ ★)": "auto (Match file ★)",
    "auto (เลือกอัตโนมัติ)": "auto (Automatic)",
    "dit=bf16 (16-bit เต็มพิกัด)": "dit=bf16 (Full 16-bit precision)",
    "fp16 (สีเนียนพิเศษ)": "fp16 (Ultra-smooth color)",
    "int4 (W4A8 ประหยัดแรม)": "int4 (W4A8 Low VRAM/RAM)",
    "int4 (ประหยัด VRAM สุด)": "int4 (Lowest VRAM)",
    "int8 (เต็มความละเอียด)": "int8 (Full precision)",
    "libx264 (CPU มาตรฐาน ★)": "libx264 (Standard CPU ★)",
    "linear (มาตรฐาน ★)": "linear (Standard ★)",
    "off หรือ 7..9": "off or 7..9",
    "off — ปิด (คมชัดสุด ★)": "off — Disabled (Max sharpness ★)",
    "off — ปิด (มาตรฐาน ★)": "off — Disabled (Standard ★)",
    "· แก้เฉพาะชุด/วัตถุเมื่อใส่ภาพอ้างอิง": "· Preserves background during reference edits",
    "กำลังดาวน์โหลดโมเดลอัตโนมัติ...": "Downloading models automatically...",
    "⏳ กำลังดาวน์โหลดโมเดลอัตโนมัติ...": "⏳ Downloading models automatically...",
    "กำลังเช็ก...": "Checking...",
    "กำลังเตรียมดาวน์โหลด...": "Preparing download...",
    "ขนาดฟอนต์ด่วน": "Quick Font Size Presets",
    "ข้อมูลพารามิเตอร์: ขนาดความละเอียดแนะนำ": "Parameter info: Recommended Resolution",
    "ขาดไฟล์": "Missing",
    "ข้ามเข้าสู่โปรแกรม": "Skip to Studio",
    "ความแม่นยำของ Text Encoder (auto จะเลือกตามไฟล์ที่มีในเครื่องอัตโนมัติ)":
      "Text Encoder precision (auto matches whichever Qwen3-VL checkpoint is installed)",
    "ความแม่นยำตอนถอดรหัสภาพวิดีโอ (fp16 ให้สีเนียนพิเศษหากโหลดไฟล์ Video VAE FP16 ไว้ หรือ int4 ประหยัด VRAM สุด)":
      "Video VAE decoder precision (fp16 for ultra-smooth gradients if FP16 VAE is installed, or int4 for lowest VRAM)",
    "คาดว่าจะเสร็จ: กำลังคำนวณ...": "ETA: Calculating...",
    "คาดว่าจะเสร็จ: กำลังคำนวณจากความเร็วเน็ต...": "ETA: Calculating from network speed...",
    "จำนวนเฟรมท้ายคลิปเดิมที่ใช้ล็อกเชื่อมรอยต่อ (แนะนำ 39 เฟรม ≈ 1.6 วินาที, 0 = อัตโนมัติ)":
      "Number of tail anchor frames locked from source clip (recommended: 39 frames ≈ 1.6s, 0 = auto)",
    "ชุดขนาดโมเดลที่ต้องการดาวน์โหลด (เลือกให้เหมาะกับการ์ดจอ)":
      "Model Download Profile (Pick the best fit for your GPU)",
    "ชุดโมเดลแนะนำ": "Recommended Model Profile",
    "ดาวน์โหลดโมเดล": "Download Models",
    "⬇ ดาวน์โหลดโมเดล": "⬇ Download Models",
    "ตัวเข้ารหัส MP4 (v0.5.24)": "MP4 Video Encoder (v0.5.24)",
    "ตัวเร่งสเต็ป LiteCa (ใหม่ v0.5.24)": "Step Cache Accelerator · LiteCa (New v0.5.24)",
    "ถัดไป: ตรวจสอบ & ดาวน์โหลดโมเดล →": "Next: Check & Download Models →",
    "ที่ตรวจพบ (เปลี่ยนได้หากเก็บไว้ไดรฟ์อื่น เช่น": "detected on this PC (change if stored on another drive, e.g.",
    "ที่มีอยู่แล้วร่วมกันได้ทันที ไม่ต้องดาวน์โหลดซ้ำ": "directly without redownloading duplicate model files.",
    "นำวิดีโอล่าสุดบนจอ Output Stage มาใช้ต่อความยาวหรือพากย์เสียงทันที":
      "Load the current video on Output Stage as the source clip for Extend or Dub",
    "ปกติ ★": "Normal ★",
    "เล็ก": "Small",
    "ใหญ่": "Large",
    "ใหญ่มาก": "X-Large",
    "ปิด — สร้างวิดีโอใหม่ตามปกติ": "Off — Generate New Video Normally",
    "ปิดหน้าต่างต้อนรับ": "Close Welcome Screen",
    "พิมพ์ในช่อง Prompt ด้านขวาว่าต้องการให้ฉากดำเนินต่อไปอย่างไร (หรือต้องการเสียงพูด/ซาวด์บรรยากาศแบบไหนในโหมด --dub)":
      "Describe in the Prompt box how the scene continues (or specify the new dialogue/soundscape in --dub mode).",
    "ภาพพรีวิวสดขณะเรนเดอร์ (TAEH3 Live Preview)": "Live Denoising Preview (TAEH3 Live Preview)",
    "มี ComfyUI อยู่ในเครื่องแล้ว": "I Already Have ComfyUI Installed",
    "ไม่มี ComfyUI (มือใหม่ / ใช้งานเดี่ยว)": "No ComfyUI (Beginner / Standalone)",
    "ยังไม่มีโมเดล": "Model not installed",
    "ในเครื่อง": "on this PC",
    "ยินดีต้อนรับสู่ Tela Studio Pro": "Welcome to Tela Studio Pro",
    "ระบบกำลังตรวจสอบการ์ดจอและโมเดลในเครื่อง...": "Inspecting your NVIDIA GPU and installed models...",
    "ระบบควบคุม CFG ขั้นสูงใน Tela v0.5.21+ (ใช้เมื่อตั้งค่า CFG > 1.0)":
      "Composable CFG schedule in Tela v0.5.21+ (applies when CFG > 1.0)",
    "ระบุช่วงบล็อก DiT สำหรับทำ Skip-Layer Guidance เช่น 7..9 (เว้น off = ปิด)":
      "Specify DiT block range for Skip-Layer Guidance, e.g. 7..9 (set 'off' to disable)",
    "รีเซ็ตขนาดฟอนต์เป็นค่ามาตรฐาน 100%": "Reset UI font size to default 100%",
    "ล็อกฉากหลังภาพต้นฉบับเป๊ะ 100% (--snapback)": "Lock original background 100% (--snapback)",
    "วางรหัส hf_... จาก huggingface.co/settings/tokens": "Paste hf_... token from huggingface.co/settings/tokens",
    "หน้าต้อนรับเริ่มต้น": "Welcome Setup Wizard",
    "👋 หน้าต้อนรับเริ่มต้น": "👋 Welcome Setup Wizard",
    "อัพสเกลวิดีโอและภาพนิ่งด้วยเอ็นจิน C++/CUDA ในตัว Tela v0.5.25 (ไม่ต้องพึ่ง ComfyUI · รองรับ RelayVSR, TaoMate-RefVSR 2K และ SeedVR2 พร้อมคงเสียงพูดเดิม 100%)":
      "Upscale video & still images with Tela v0.5.25 native C++/CUDA engine (no ComfyUI needed · supports RelayVSR, TaoMate-RefVSR 2K & SeedVR2 with 100% synced audio)",
    "เข้าหน้าหลัก (โหลดทีหลัง)": "Enter Studio (Download Later)",
    "เชื่อมรอยต่อนุ่มนวล (:soft)": "Soft boundary blend (:soft)",
    "เชื่อมใช้โมเดลและ LoRA จากโฟลเดอร์": "Share existing checkpoints and LoRAs from your",
    "เฟรมเชื่อมรอยต่อ (Anchor Frames)": "Tail Anchor Frames",
    "เร่งสปีด Spectral (ใหม่ v0.5.24)": "Spectral Tracing (New v0.5.24)",
    "เลือกตระกูลโมเดลภาพนิ่ง": "Select Image Model Engine",
    "เลือกตัวเลือกที่ตรงกับเครื่องของคุณ ระบบจะตั้งค่าโฟลเดอร์เก็บโมเดลให้อัตโนมัติ ไม่ต้องจัดวางไฟล์เองให้ยุ่งยากครับ":
      "Pick the option matching your PC — model folders will be configured automatically with zero manual file moving.",
    "เลือกสถานะการติดตั้ง ComfyUI": "Select ComfyUI installation status",
    "เลือกเข้ารหัสไฟล์วิดีโอ MP4 ด้วย CPU มาตรฐาน (libx264) หรือเร่งด้วยชิปการ์ดจอ NVIDIA (h264_nvenc)":
      "Encode output MP4 via standard CPU x264 (libx264) or NVIDIA GPU hardware encoder (h264_nvenc)",
    "แคชการคำนวณ DiT ข้ามสเต็ป — โหมด LiteCa ช่วยให้การเรนเดอร์ 10+ สเต็ป (เช่น euler) เร็วขึ้น 1.7–1.8 เท่าโดยไม่ต้องจูนค่าเพิ่ม":
      "Caches DiT computations across steps — LiteCa speeds up 10+ step renders (e.g. euler) by 1.7–1.8× with zero tuning",
    "แสดงภาพพรีวิวสด TAEH3 บนหน้าจอแบบสเต็ปต่อสเต็ประหว่างกำลังเรนเดอร์ (ฟีเจอร์ใหม่ Tela v0.5.22+)":
      "Display live step-by-step TAEH3 preview frames on stage during active rendering (New in Tela v0.5.22+)",
    "โหมดทำงานกับคลิปวิดีโอเดิม (ใหม่ v0.5.25)": "Existing Video Action Mode (New v0.5.25)",
    "ใช้ขนาดภาพตามคลิปเดิมอัตโนมัติ": "Inherit source clip resolution automatically",
    "ใช้งานแบบ Stand-alone ครบจบในตัว ระบบจะดาวน์โหลดและจัดเก็บโมเดลไว้ในโฟลเดอร์โปรแกรมให้อัตโนมัติ":
      "Run 100% self-contained — models are downloaded and organized inside the portable app folder automatically.",
    "ไม่ต้องแสดงหน้าจอต้อนรับนี้อีก (ในการเปิดโปรแกรมครั้งถัดไป)":
      "Don't show this welcome screen again on next launch",
    "← ย้อนกลับ": "← Back",
    "↺ รีเซ็ต": "↺ Reset",
    "↻ เช็กไฟล์ในเครื่องใหม่": "↻ Rescan Installed Files",
    "⏩ ต่อคลิปไร้รอยต่อ (--extend) & พากย์เสียงทับ (--dub)":
      "⏩ Seamless Video Continuation (--extend) & Lossless Dubbing (--dub)",
    "⏩ ต่อคลิป (--extend) & พากย์เสียงทับ (--dub)":
      "⏩ Video Continuation (--extend) & Audio Dubbing (--dub)",
    "⏩ ต่อความยาวคลิป (--extend) & พากย์เสียงทับ (--dub)":
      "⏩ Video Continuation (--extend) & Lossless Dubbing (--dub)",
    "⏩ ต่อความยาวคลิปเดิม (--extend) & พากย์เสียงทับไม่เสียความคมชัด (--dub)":
      "⏩ Seamless Video Continuation (--extend) & Lossless Video Dubbing (--dub)",
    "⏩ ต่อความยาววิดีโอและเสียงจากคลิปเดิม (--extend)":
      "⏩ Extend Video & Audio from Existing Clip (--extend)",
    "■ หยุดพัก": "■ Pause",
    "⚡ 4-Bit INT4 (ประหยัดพื้นที่ · ทุกการ์ด RTX ★)": "⚡ 4-Bit INT4 (45% Smaller · All RTX GPUs ★)",
    "⚡ LiteCa Step Cache เร็วขึ้น 1.7–1.8× & Spectral Speed":
      "⚡ LiteCa Step Cache (1.7–1.8× faster) & Spectral Speed",
    "⚡ LiteCa Step Cache & Spectral Tracing เร่งความเร็วและเพิ่มรายละเอียดเท็กซ์เจอร์":
      "⚡ LiteCa Step Cache & Spectral Tracing for faster, sharper renders",
    "⚡ h264_nvenc (การ์ดจอ NVENC)": "⚡ h264_nvenc (NVIDIA NVENC GPU)",
    "⚡ liteca — เร็วขึ้น 1.8× (10+ สเต็ป)": "⚡ liteca — 1.8× Faster (10+ steps)",
    "⚡ speed — เร็วสูงสุด": "⚡ speed — Maximum speed",
    "⚡ ชุด 4-Bit INT4 ประหยัดพื้นที่ & แรม 45% (แนะนำ · ใช้ได้ทุกการ์ด RTX 30/40/50 ★)":
      "⚡ 4-Bit INT4 Compact Suite — Saves 45% Disk & VRAM (Recommended · All RTX 30/40/50 ★)",
    "⚡ 4-Bit INT4 ประหยัดพื้นที่ & แรม 45% (แนะนำ · ทุกการ์ด RTX ★)":
      "⚡ 4-Bit INT4 — Saves 45% Disk & VRAM (Recommended · All RTX ★)",
    "🚀 4-Bit NVFP4 เร็วสูงสุด (เฉพาะการ์ดจอ RTX 50)":
      "🚀 4-Bit NVFP4 — Maximum Speed (RTX 50 GPUs Only)",
    "💎 มาตรฐาน INT8 เต็มความละเอียด (ไฟล์ใหญ่ ~21–27 GB)":
      "💎 Standard INT8 Full Precision (~21–27 GB/file)",
    "ตรวจสุขภาพเครื่อง": "System Health Check",
    "🩺 ตรวจสุขภาพเครื่อง & วิเคราะห์ปัญหา": "🩺 System Health & Error Diagnostics",
    "🩺 ผลตรวจสุขภาพเครื่องสด (Tela Doctor)": "🩺 Live System Health (Tela Doctor)",
    "↻ ตรวจซ้ำ": "↻ Recheck",
    "กำลังตรวจสอบการ์ดจอ ไดรเวอร์ แรม และโมเดล...": "Checking GPU, CUDA driver, RAM, and models...",
    "สมองแปลภาษา (Plato Key)": "Text Encoder (Plato Key)",
    "🪶 Plato Key ประหยัดแรม & โหลดไว (แนะนำ ★)": "🪶 Plato Key — Saves RAM & 4× Faster (Recommended ★)",
    "💎 Qwen3-VL 32B เต็มพิกัด (เน้นพูดไทย/หน้าเป๊ะ)": "💎 Full Qwen3-VL 32B (Max Speech/Face Fidelity)",
    "⬇ โหลดฟรี": "⬇ Free Download",
    "🪶 แนะนำเริ่มต้น: 4-Bit INT4 + Plato Key 2B (เบาสุด ประหยัดพื้นที่ 10 GB ★)":
      "🪶 Recommended Starter: 4-Bit INT4 + Plato Key 2B (Ultra-Light · Saves 10 GB ★)",
    "⚡ 4-Bit INT4 + Qwen3-VL 32B เต็ม (แม่นยำสูง · ทุกการ์ด RTX)":
      "⚡ 4-Bit INT4 + Full Qwen3-VL 32B (High Fidelity · All RTX GPUs)",
    "🪶 4-Bit INT4 + Plato Key 2B (แนะนำ · เบาสุด ★)":
      "🪶 4-Bit INT4 + Plato Key 2B (Recommended · Lightest ★)",
    "⚡ 4-Bit INT4 + Qwen 32B (ทุกการ์ด RTX)":
      "⚡ 4-Bit INT4 + Qwen 32B (All RTX GPUs)",
    "🪶 Plato Key": "🪶 Plato Key",
    "ชุดขนาดโมเดลตามการ์ดจอ": "Model Profile for Your GPU",
    "↻ เช็กไฟล์ใหม่": "↻ Rescan Files",
    "📦 1. โมเดลหลักที่จำเป็น": "📦 1. Core Required Models",
    "✅ 1. โมเดลหลักพร้อมใช้งานครบแล้ว": "✅ 1. Core Required Models Ready",
    "📦 โมเดลหลักที่จำเป็นเพื่อเริ่มใช้งาน": "📦 Core Required Models",
    "✅ โมเดลหลักพร้อมใช้งานครบแล้ว": "✅ Core Required Models Ready",
    "✨ 2. โมเดลเสริม (เลือกโหลดเฉพาะฟีเจอร์ที่อยากใช้)": "✨ 2. Optional Add-ons (Download only features you need)",
    "✨ โมเดลเสริมเพิ่มเติม (ไม่บังคับ · โหลดทีหลังใน ⚙ ตั้งค่าระบบ ได้)":
      "✨ Optional Add-on Models (Download anytime in ⚙ System Settings)",
    "🔑 HuggingFace Token (เฉพาะโหลด Ideogram 4.6)": "🔑 HuggingFace Token (For Ideogram 4.6 Only)",
    "✓ บันทึกแล้ว": "✓ Saved",
    "✓ มีแล้ว": "✓ Ready",
    "🔑 โหลด": "🔑 Download",
    "▾ ดูรายการ": "▾ View 6 Items",
    "▴ ซ่อนรายการ": "▴ Hide",
    "กรองหมวดหมู่โมเดลเสริม": "Filter optional model categories",
    "ทั้งหมด": "All",
    "🎬 วิดีโอ": "🎬 Video",
    "🖼️ ภาพนิ่ง": "🖼️ Image",
    "⚡ อัพสเกล": "⚡ Upscale",
    "⬇ ยังไม่มี": "⬇ Not Installed",
    "⚡ อัพสเกล C++ อัตโนมัติหลังเรนเดอร์ (--upscaler / 2K RefVSR · v0.5.25)":
      "⚡ Auto C++ Post-Render Upscaler (--upscaler / 2K RefVSR · v0.5.25)",
    "✨ 2. โมเดลทางเลือก / เสริม (ไม่บังคับ — เลือกโหลดเพิ่มเฉพาะฟีเจอร์ที่อยากใช้)":
      "✨ 2. Optional Add-on Models (Download only extra features you want)",
    "✨ สรุปฟีเจอร์ล่าสุด (Tela v0.5.25):": "✨ Latest Feature Highlights (Tela v0.5.25):",
    "✨ เลือกดาวน์โหลดโมเดลทางเลือก / เสริม เพิ่มเติมพร้อมกัน (ไม่บังคับ · โหลดทีหลังใน ⚙ ตั้งค่าระบบ ได้)":
      "✨ Also select Optional Add-on Models to download now (Optional · downloadable anytime in ⚙ System Settings)",
    "⬇ ดาวน์โหลด Ideogram 4.6": "⬇ Download Ideogram 4.6",
    "⬇ ดาวน์โหลดรายการที่ติ๊กเลือก": "⬇ Download Selected Models",
    "⬇ ดาวน์โหลดโมเดลจำเป็นอัตโนมัติ": "⬇ Auto-Download Required Models",
    "⬇ โหลดโมเดลจำเป็นที่ยังขาด": "⬇ Download Missing Required Models",
    "⬇ ติ๊กเลือกโมเดลเสริมที่ต้องการโหลด": "⬇ Tick Optional Models to Download",
    "⬇ เลือกโมเดลที่ต้องการดาวน์โหลด": "⬇ Select Models to Download",
    "⬇ ยังไม่มีไฟล์": "⬇ Not Downloaded",
    "⬇ โหลด": "⬇ Download",
    "⬇ โหลดต่อ": "⬇ Resume",
    "⬇ ลองใหม่": "⬇ Retry",
    "⏳ รอคิวโหลด": "⏳ Queued",
    "ในคิว": "Queued",
    "✖ ผิดพลาด": "✖ Error",
    "หยุดพักไว้ — กดโหลดต่อได้ทันที": "Paused — click Resume anytime",
    "✓ มีในเครื่องแล้ว": "✓ Installed",
    "✓ โมเดลจำเป็นครบทุกไฟล์แล้ว": "✓ All Required Models Installed",
    "🔒 ต้องใส่ HF Token": "🔒 HF Token Needed",
    "🚀 โมเดลจำเป็นครบแล้ว — เข้าใช้งานโปรแกรมทันที": "🚀 All Required Models Ready — Enter Studio",
    "🎙️ พากย์เสียง/ใส่ซาวด์ใหม่ทับคลิปเดิม (--dub · ภาพไม่เสียคุณภาพ 100%)":
      "🎙️ Dub New Speech/Audio Over Clip (--dub · 100% Lossless Video)",
    "🎨 Ideogram 4.6 (ตัวอักษร/แก้ภาพ)": "🎨 Ideogram 4.6 (Typography / Edit)",
    "🎨 รองรับ Ideogram 4.6 dev & ล็อกฉากหลัง (--snapback)":
      "🎨 Native Ideogram 4.6 dev & Background Lock (--snapback)",
    "🎨 รองรับโมเดลภาพนิ่ง Ideogram 4.6 dev (ตัวอักษรคมชัด · Inpaint · Snapback)":
      "🎨 Native Ideogram 4.6 dev support (Typography · Inpaint · Snapback)",
    "🎬 TaoMate-RefVSR 2K ×2 (ขยายวิดีโอ 2K คมกริบ · ใหม่ v0.5.24 ★)":
      "🎬 TaoMate-RefVSR 2K ×2 (True 2K Latent Video Upscaler · New v0.5.24 ★)",
    "🎬 TaoMate-RefVSR อัพสเกลวิดีโอระดับ 2K คมกริบ & SeedVR2 7B Sharp":
      "🎬 TaoMate-RefVSR 2K Latent Video Upscaler & SeedVR2 7B Sharp",
    "🎬 อัพสเกลวิดีโอ 2K แท้ (TaoMate-RefVSR) & NVENC":
      "🎬 True 2K Video Upscaler (TaoMate-RefVSR) & NVENC",
    "🎬 คลิปวิดีโอต้นทาง (.mp4)": "🎬 Source Video Clip (.mp4)",
    "👁 พรีวิวภาพสดขณะเรนเดอร์ (TAEH3 Live Preview)": "👁 Live Denoising Preview (TAEH3 Live Preview)",
    "👁 พรีวิวสดระหว่างเรนเดอร์ด้วย TAEH3 & เข้ารหัส MP4 การ์ดจอ NVENC เร็วพิเศษ":
      "👁 Live TAEH3 Denoising Preview & Hardware NVENC H.264 MP4 encoding",
    "👁 พรีวิวสด": "👁 Live Preview",
    "พรีวิวสด": "Live Preview",
    "💎 INT8 มาตรฐาน (ไฟล์ใหญ่เต็มพิกัด)": "💎 Standard INT8 (Full-Size Weights)",
    "💎 SeedVR2 7B Sharp ×2 (รายละเอียดระดับสตูดิโอ · ใหม่)":
      "💎 SeedVR2 7B Sharp ×2 (Master Studio Detail · New)",
    "💎 ชุดมาตรฐาน INT8 เต็มความละเอียด (ไฟล์ใหญ่ ~21–27 GB/ไฟล์)":
      "💎 Standard INT8 Full-Precision Suite (Large ~21–27 GB/checkpoint)",
    "💾 บันทึก Token": "💾 Save Token",
    "💾 ประหยัด VRAM เพิ่มด้วย Video VAE INT4/FP16 & Qwen3-VL INT4/NVFP4":
      "💾 Extra VRAM savings with Video VAE INT4/FP16 & Qwen3-VL INT4/NVFP4",
    "📁 เลือกโฟลเดอร์": "📁 Browse Folder",
    "📌 ใช้คลิปบนจอเป็นต้นฉบับ": "📌 Use Stage Video as Source",
    "📦 1. โมเดลที่จะต้องดาวน์โหลด (จำเป็นต้องมี — บังคับสำหรับการทำงานหลัก)":
      "📦 1. Required Models (Essential Core Files Needed to Run)",
    "📦 โมเดลที่จะต้องดาวน์โหลด (บังคับ — จำเป็นต้องมีเพื่อเริ่มใช้งาน)":
      "📦 Required Models (Essential Core Files Needed to Start)",
    "🔇 ไม่ล็อกเสียงเดิมในช่วงรอยต่อ (:no-audio — ให้ AI สร้างเสียงใหม่ทั้งหมด)":
      "🔇 Do not lock tail audio (:no-audio — generate fresh audio throughout)",
    "🔊 แก้เสียงจี่ Spark+Spectral & สี MP4 ตรงมาตรฐาน BT.709":
      "🔊 Fixed Spark+Spectral audio hiss & accurate BT.709 MP4 colors",
    "🔑 ตั้งค่า HuggingFace Token (เฉพาะผู้ที่ต้องการโหลดโมเดลจำกัดสิทธิ์ เช่น Ideogram 4.6 dev)":
      "🔑 HuggingFace Access Token (Only needed for gated models such as Ideogram 4.6 dev)",
    "🔑 บันทึก HuggingFace Access Token เรียบร้อยแล้ว (พร้อมดาวน์โหลด Ideogram 4.6 dev)":
      "🔑 Saved HuggingFace Access Token (ready to download Ideogram 4.6 dev).",
    "🔠 ขนาดฟอนต์หน้าจอ (ปรับอิสระ)": "🔠 UI Font Size (Free Scale)",
    "🔠 ขนาดฟอนต์หน้าจอ": "🔠 UI Font Size",
    "🌐 ภาษาหน้าจอ": "🌐 UI Language",
    "💡 คำแนะนำบนปุ่ม": "💡 Hover Tips",
    "แสดงเมื่อวางเมาส์": "Show on hover",
    "💡 แสดงคำแนะนำอัตโนมัติเมื่อวางเมาส์บนปุ่มและพารามิเตอร์ (ปิดได้เมื่อจำการใช้งานได้แล้ว)":
      "💡 Show hover help tips on buttons & parameters (uncheck once you know the controls)",
    "🚀 4-Bit NVFP4 (เร็วสุด · เฉพาะ RTX 50)": "🚀 4-Bit NVFP4 (Fastest · RTX 50 Only)",
    "🚀 on — เร่งสปีด (คงเรฟชัดเต็ม)": "🚀 on — Boost speed (Full-res refs)",
    "🚀 ชุด 4-Bit NVFP4 เร็วสูงสุด (เฉพาะการ์ดจอ RTX 50 Blackwell)":
      "🚀 4-Bit NVFP4 Maximum Speed Suite (RTX 50 Blackwell GPUs Only)",
    "กรุณาติ๊กเลือกโมเดลทางเลือก / เสริม ที่ต้องการดาวน์โหลดก่อนครับ":
      "Please tick at least one Optional Add-on Model to download.",
    "กรุณาติ๊กเลือกโมเดลที่ต้องการดาวน์โหลดอย่างน้อย 1 รายการครับ":
      "Please tick at least one model package to download.",
    'กรุณาพิมพ์ไอเดียฉากภาษาไทยในช่อง Prompt ก่อนครับ (เช่น: ชายหนุ่มเดินเข้าร้านกาแฟ เห็นหญิงสาวยืนหน้าเคาน์เตอร์ พูดว่า "สวัสดีครับ")':
      'Please enter a scene idea in the Prompt box first (e.g. A young man walks into a cafe, sees a woman at the counter, and says "Hello!").',
    "กรุณาวางรหัส HuggingFace Access Token (ขึ้นต้นด้วย hf_...) ก่อนกดบันทึกครับ":
      "Please paste your HuggingFace Access Token (starting with hf_...) before clicking Save.",
    "กรุณาเลือกคลิปวิดีโอต้นทาง (.mp4) ในหมวด '⏩ ต่อความยาวคลิป & พากย์เสียงทับ' หรือเปลี่ยนโหมดกลับเป็น 'ปิด — สร้างคลิปใหม่ปกติ' ก่อนกดเรนเดอร์ครับ":
      "Please select a source video (.mp4) in '⏩ Video Continuation & Dubbing' or set the mode back to 'Off' before rendering.",
    "กรุณาเลือกหรือเรนเดอร์คลิปวิดีโอ (.mp4) บนหน้าจอผลลัพธ์ก่อน หรือลากไฟล์ .mp4 มาวางในช่องคลิปต้นทางได้เลยครับ":
      "Please render or select a video (.mp4) on the Output Stage first, or drag & drop an .mp4 file into the Source Video slot.",
    "การ์ดจอ NVIDIA": "NVIDIA GPU",
    "ดาวน์โหลดเสร็จสมบูรณ์ ✓": "Completed ✓",
    "ดาวน์โหลดโมเดลเสร็จสมบูรณ์!": "Model download complete!",
    "ดาวน์โหลดโมเดลเสร็จสมบูรณ์พร้อมใช้งาน!": "All selected models downloaded and ready to use!",
    "ดาวน์โหลดไม่สำเร็จ": "Download failed",
    "ดึงรายชื่อโมเดลไม่สำเร็จ": "Failed to fetch model list",
    "ต่อความยาวคลิป (--extend)": "Video Continuation (--extend)",
    "พากย์เสียงทับ (--dub)": "Lossless Dubbing (--dub)",
    "ต้องการลบ HuggingFace Token ที่บันทึกไว้ออกจากเครื่องนี้หรือไม่?":
      "Remove the saved HuggingFace Access Token from this computer?",
    "หยุดพักการดาวน์โหลดแล้ว": "Download paused",
    "หยุดพักไว้ (กดโหลดต่อได้ทันที)": "Paused (resume anytime)",
    "เกิดข้อผิดพลาด": "Error",
    "เชื่อมโมเดลร่วมกับ ComfyUI": "Shared with ComfyUI",
    "โหมด Standalone เก็บในโปรแกรม": "Standalone Folder",
    "โมเดล Ideogram 4.6 dev ต้องกดยอมรับสิทธิ์บน HuggingFace และวางรหัส Access Token (hf_...) ในช่อง '🔑 ตั้งค่า HuggingFace Token' ด้านบนก่อนกดดาวน์โหลดครับ":
      "Ideogram 4.6 dev is gated on HuggingFace — please accept the license on HuggingFace and paste your Access Token (hf_...) in '🔑 HuggingFace Access Token' above first.",
    "โมเดล Ideogram 4.6 dev เป็นโมเดลจำกัดสิทธิ์บน HuggingFace — กรุณาใส่รหัส HuggingFace Access Token (hf_...) ในแท็บ ⚙ ตั้งค่าระบบ → ⬇ ดาวน์โหลดโมเดล ก่อนครับ":
      "Ideogram 4.6 dev is a gated model on HuggingFace — please save your HuggingFace Access Token (hf_...) in ⚙ System Settings → ⬇ Download Models first.",
    "ไม่สามารถเริ่มดาวน์โหลดโมเดลได้": "Unable to start model download.",
    "ไม่สามารถเริ่มอัปเดต UI ได้": "Unable to start UI update.",
    "✨ แปลงไทย → Ideogram Prompt": "✨ Thai → Ideogram Prompt",
    "✨ แปลงไทย → H3-Image Prompt": "✨ Thai → H3-Image Prompt",
    "✨ แปลงไทย → Ideogram Prompt ตอนนี้": "✨ Convert to Ideogram Prompt Now",
    "✨ แปลงไทย → H3-Image Prompt ตอนนี้": "✨ Convert to H3-Image Prompt Now",
    // Built-in Beginner-Friendly Preset titles & Category headers
    "คลิกเลือก Preset หรือพิมพ์ชื่อใหม่เพื่อเซฟ...": "Click to browse Presets or type a new name to save...",
    "🔍 ค้นหา Preset (เช่น พูดได้, ภาพนิ่ง, ตัวหนังสือ, 9:16, 2K)...":
      "🔍 Search Presets (e.g. talking, portrait, text, 9:16, 2K)...",
    "ทั้งหมด": "All",
    "🎭 ตัวละครพูด": "🎭 Talking Video",
    "🎬 ข้อความ/คีย์เฟรม": "🎬 Text/Keyframe",
    "🖼️ ภาพนิ่ง": "🖼️ Still Photo",
    "⭐ ปักหมุด/ของฉัน": "⭐ Pinned / Mine",
    "วิดีโอตัวละครพูดได้ · เร็วมาตรฐาน (16:9)":
      "Talking Character Video · Fast Standard (16:9)",
    "วิดีโอตัวละครพูดได้ · สมจริง Reels/TikTok (9:16)":
      "Talking Character Video · Realistic Reels/TikTok (9:16)",
    "วิดีโอตัวละครพูดได้ · คมชัดสูงระดับ 2K (16:9)":
      "Talking Character Video · Crisp 2K Upscaled (16:9)",
    "วิดีโอตัวละครพูดได้ · คมชัด 2K ประหยัดแรม (9:16)":
      "Talking Character Video · Low-VRAM 2K RelayVSR (9:16)",
    "สลับคนในคลิป Reels/TikTok · Viggle Remake (9:16)":
      "Vertical Reels/TikTok Character Swap · Viggle Remake (9:16)",
    "แก้ชุด/ฉากในคลิปตามคำสั่ง · Viggle Edit (16:9)":
      "Edit Outfit & Scene in Guide Clip · Viggle Edit (16:9)",
    "🔄 สลับคน & แก้ไขคลิปตามต้นแบบ (Viggle Remake)":
      "🔄 Character Swap & Clip Edit (Viggle)",
    "แก้คลิป": "Edit Clip",
    "ไปใส่ไฟล์ ⤵": "Go to Slots ⤵",
    "ไปใส่ไกด์ ⤵": "Go to Guide ⤵",
    "ไปใส่คลิป ⤵": "Go to Clip ⤵",
    "ไปใส่รูป ⤵": "Go to Photo ⤵",
    "★ รองรับ Ideogram 4.6": "★ Ideogram 4.6 LoRA",
    "⛔ ของ MiniMax-H3": "⛔ MiniMax-H3 LoRA",
    "⛔ ของ Ideogram 4.6": "⛔ For Ideogram 4.6",
    "วิดีโอตัวละครพูดได้ · รายละเอียดสูงสุด 20-Step (16:9)":
      "Talking Character Video · Max-Detail 20-Step Base (16:9)",
    "วิดีโอตัวละครพูดได้ · รายละเอียดสูง 12-Step (16:9)":
      "Talking Character Video · High-Detail 12-Step (16:9)",
    "วิดีโอจากข้อความ/คีย์เฟรม · เร็วมาตรฐาน (16:9)":
      "Text / Keyframe Video · Fast Standard (16:9)",
    "วิดีโอจากข้อความ/คีย์เฟรม · Reels/TikTok (9:16)":
      "Text / Keyframe Video · Reels/TikTok (9:16)",
    "วิดีโอต่อเนื่อง Long-Take 20 วิ · Pro (16:9)":
      "Seamless Long-Take 20s Video · Pro (16:9)",
    "เช็คมุมกล้องด่วน ~15 วิ · พรีวิว 2-Step (16:9)":
      "Quick Camera Test ~15s · 2-Step Preview (16:9)",
    "พรีวิววิดีโอพร้อมเสียง ~25 วิ · 4-Step (16:9)":
      "Fast Video+Audio Preview ~25s · 4-Step (16:9)",
    "สลับคนในคลิปตามต้นแบบ · Viggle Remake (16:9)":
      "Character Swap from Guide Clip · Viggle Remake (16:9)",
    "ภาพถ่ายคนจริงผิวเนียน 2.5K · H3-Image (9:16)":
      "Smooth Realistic Portrait Photo 2.5K · H3-Image (9:16)",
    "ภาพถ่ายสตูดิโอคมชัด 2.5K · H3-Image (16:9)":
      "Crisp Studio Still Photo 2.5K · H3-Image (16:9)",
    "ภาพนิ่งพร้อมตัวหนังสือคมชัด · Ideogram + เกลี่ยผิว (9:16)":
      "Sharp Text & Smooth Portrait · Ideogram + SeedVR2 (9:16)",
    "ภาพนิ่งพร้อมตัวหนังสือคมชัด · Ideogram + เกลี่ยผิว (16:9)":
      "Sharp Text & Smooth Design · Ideogram + SeedVR2 (16:9)",
    "H3-Image · ภาพถ่ายผิวเนียนสมจริง 2.5K (9:16)": "H3-Image · Smooth Realistic Portrait 2.5K (9:16)",
    "H3-Image · ภาพนิ่งคมชัดสูงสตูดิโอ 2.5K (16:9)": "H3-Image · Smooth Studio Still 2.5K (16:9)",
    "Ideogram 4.6 · ภาพนิ่ง & ตัวอักษรผิวเนียน + SeedVR2 (9:16)":
      "Ideogram 4.6 · Smooth Skin & Crisp Text + SeedVR2 (9:16)",
    "Ideogram 4.6 · ภาพนิ่ง & ตัวอักษรผิวเนียน + SeedVR2 (16:9)":
      "Ideogram 4.6 · Smooth Skin & Crisp Text + SeedVR2 (16:9)",
    "Ideogram 4.6 · ภาพนิ่ง & ตัวอักษรคมชัด (12-Step)": "Ideogram 4.6 · Sharp Still & Typography (12-Step)",
    "Viggle Remake · สลับตัวละครตามคลิปต้นแบบ (6-Step)": "Viggle Remake · Character Swap from Guide Video (6-Step)",
    "High-Detail 12-Step + LiteCa · คมชัดสูงเร่งสปีด 1.8× (16:9)": "High-Detail 12-Step + LiteCa · 1.8× Faster Sharp Video (16:9)",
    "Cinema 2K · AnyFlow2 + อัพสเกล TaoMate-RefVSR (16:9)": "Cinema 2K · AnyFlow2 + TaoMate-RefVSR Upscale (16:9)",
    "กรุณาระบุชื่อ Preset": "Please enter a preset name.",
    "กรุณาพิมพ์ชื่อ Preset ก่อนกดเซฟครับ": "Please type a preset name before clicking Save.",
    "📜 สิทธิ์การใช้งาน (License)": "📜 Software License",
    "📜 สิทธิ์การใช้งานและเครดิตผู้พัฒนา (Software License)": "📜 Software License & Developer Attribution",
    "ปิดหน้าต่างสิทธิ์การใช้งาน": "Close Software License dialog",
    "เลือกดูส่วนของสัญญาอนุญาต": "Filter software license section",
    "📄 ฉบับเต็มรวมทั้งหมด": "📄 Full Combined License",
    "🎨 สิทธิ์หน้าเว็บ UI (Khumsub Reel)": "🎨 Web UI License (Khumsub Reel)",
    "🚀 สิทธิ์เอ็นจินหลัก (Sfumato AI)": "🚀 Core Engine License (Sfumato AI)",
    "กำลังโหลดข้อมูลสิทธิ์การใช้งาน...": "Loading software license...",
    "📋 คัดลอกข้อความ": "📋 Copy License Text",
    "✓ คัดลอกแล้ว": "✓ Copied",
    "✨ สรุปอัปเดตล่าสุด (v0.5.25):": "✨ Latest Update Summary (v0.5.25):",
    "⚡ เรนเดอร์วิดีโอเร็วขึ้นเกือบเท่าตัว พร้อมภาพและผิวตัวละครคมชัดขึ้น":
      "⚡ Nearly 2× faster video rendering with sharper character detail",
    "🎨 สร้างภาพนิ่งและตัวหนังสือบนภาพได้สวยคมชัด (รองรับ Ideogram 4.6)":
      "🎨 Crisp still images & accurate text on images (Ideogram 4.6)",
    "🎬 ขยายวิดีโอชัดระดับ 2K ในตัว พร้อมโหมดต่อความยาวคลิปและพากย์เสียงทับ":
      "🎬 Built-in 2K video upscaling, seamless clip extension, and dubbing",
    "🔊 แก้ปัญหาเสียงซ่า/เสียงรบกวน และใช้แรมการ์ดจอน้อยลง เสถียรขึ้น":
      "🔊 Cleaner audio without buzzing, lower GPU memory use, and better stability",
    // Voluntary Donation / Buy Me a Coffee UI
    "ร่วมเลี้ยงกาแฟให้กำลังใจผู้พัฒนา UI (ตามความสบายใจ ไม่บังคับครับ)":
      "Buy the UI developer a coffee (voluntary)",
    "เลี้ยงกาแฟ": "Buy Coffee",
    "เลี้ยงกาแฟผู้พัฒนา": "Buy Me a Coffee",
    "☕ เลี้ยงกาแฟผู้พัฒนา": "☕ Buy Me a Coffee",
    "สนับสนุนตามอัธยาศัย": "Voluntary Support",
    "ปิดหน้าต่างเลี้ยงกาแฟผู้พัฒนา": "Close Buy Me a Coffee dialog",
    "เลือกช่องทางสแกน QR Code": "Choose QR payment channel",
    "🟦 PromptPay (พร้อมเพย์)": "🟦 PromptPay QR",
    "QR Code สำหรับร่วมสนับสนุนผู้พัฒนา": "QR Code to support the developer",
    "สแกนด้วยแอป TrueMoney หรือแอปธนาคาร": "Scan with TrueMoney or banking app",
    "สแกนด้วยแอป TrueMoney หรือแอปธนาคารทุกธนาคาร (ตามอัธยาศัย)":
      "Scan with TrueMoney or any Thai mobile banking app",
    "QR Code เร็วๆ นี้": "QR Code coming soon",
    "ตั้งค่าระบบ/โมเดล": "Settings / Models",
    "⚡ อัพสเกลความคมชัดอัตโนมัติ": "⚡ Auto Upscale After Render",
    "⏸ หยุดพักการดาวน์โหลดโมเดลชั่วคราว (สามารถกดดาวน์โหลดต่อจากจุดเดิมได้ทันที)":
      "⏸ Model download paused (progress saved — resume anytime).",
    // Smart Model-LoRA Pairing UI strings
    "⚡ เปิดพรีวิวด่วน pi-H3 DWD อยู่ — ระบบข้ามรายการ LoRA ชั่วคราวให้อัตโนมัติ":
      "⚡ Fast Preview (pi-H3 DWD) is ON — LoRA stack is bypassed automatically for 2–4 step preview.",
    "ℹ️ โมเดล Ideogram 4.6 ทำงานสมบูรณ์ในตัว (12 Steps · ไม่ต้องใส่ไฟล์ LoRA)":
      "ℹ️ Ideogram 4.6 works standalone at 12 Steps (does not use H3 LoRAs).",
    "🧹 ถอด LoRA ซ้ำออกอัตโนมัติ": "🧹 Auto-Clean LoRA",
    "⚠️ มี LoRA คนละสายกับโมเดลที่เลือก (เช่น เอา FL2VA มาใส่ Ref2VA)":
      "⚠️ Selected LoRA belongs to a different mode (FL2VA vs Ref2VA) than this checkpoint.",
    "✨ สลับเป็น LoRA ตรงรุ่นอัตโนมัติ": "✨ Auto-Match Correct LoRA",
    "⚠️ มี Speed LoRA ซ้อนกันหลายตัว (ภาพอาจไหม้หรือเพี้ยน ควรใช้ Speed LoRA เพียง 1 ตัว)":
      "⚠️ Multiple Speed LoRAs stacked together — keep only 1 Speed LoRA to prevent over-sharpening/burn.",
    "✨ เหลือตัวที่เหมาะสุด 1 ตัว": "✨ Keep Best 1 Only",
    "⚠️ ยังไม่มีไฟล์ Speed LoRA คู่กับโมเดลนี้ในเครื่อง (ดาวน์โหลดฟรี หรือตั้ง 22 Steps · CFG 3.0)":
      "⚠️ No matching Speed LoRA found on disk for this Base model (download free or use 22 Steps · CFG 3.0).",
    "⬇ ดาวน์โหลด LoRA คู่โมเดลนี้": "⬇ Download Matching LoRA",
    "⚠️ ใช้ในช่อง DWD": "⚠️ Use in DWD menu",
    "⚠️ คนละระบบ": "⚠️ Not for H3 LoRA",
    "⚠️ Ideogram ไม่ใช้ LoRA": "⚠️ Ideogram needs no LoRA",
    "⚠️ ซ้ำซ้อน (โมเดลมีในตัวแล้ว)": "⚠️ Redundant Speed LoRA",
    "🎨 เสริมสไตล์ได้": "🎨 Optional Style",
    "🎨 เสริมสไตล์/ท่าทาง": "🎨 Add-on Style",
    "⚠️ คนละโหมด": "⚠️ Different Mode",
    "⚠️ สำหรับโมเดล FL2VA": "⚠️ For FL2VA only",
    "⚠️ สำหรับโมเดล Ref2VA": "⚠️ For Ref2VA only",
    "ปรับเป็น 22 Steps · Sampler euler · CFG 3.0 (โหมด Base มาตรฐาน)":
      "Raise Steps to 22 · Sampler euler · CFG 3.0 (Standard Base Mode)",
    "✨ ปรับเป็น 22 Steps + เรนเดอร์เลย": "✨ Set 22 Steps & Render",
    "สลับเป็น Speed LoRA ที่ตรงสายกับโมเดลให้อัตโนมัติ": "Switch to matching Speed LoRA automatically",
    "✨ สลับให้ตรงคู่ + เรนเดอร์เลย": "✨ Auto-Fix & Render Now",
    "⚠️ มีการใส่ Speed LoRA ซ้อนกันมากกว่า 1 ตัว ซึ่งมักทำให้สีภาพไหม้หรือตัวละครเพี้ยนครับ":
      "⚠️ Multiple Speed LoRAs are stacked at the same time — this often causes over-saturated or burned frames.",
    "เก็บเฉพาะ Speed LoRA ตัวที่ตรงรุ่นที่สุด 1 ตัว (คง LoRA สไตล์ไว้ตามเดิม)":
      "Keep only the best matching Speed LoRA (preserving style LoRAs)",
    "✨ แก้ให้อัตโนมัติ + เรนเดอร์เลย": "✨ Auto-Fix & Render Now",
    "✨ ถอดตัวซ้ำ + เรนเดอร์เลย": "✨ Auto-Clean & Render Now",
    // Simple Studio UI complete English mappings
    "Tela Studio Pro v1.4.1 — โหมดใช้ง่าย (Simple Studio)": "Tela Studio Pro v1.4.1 — Simple Studio",
    "🎨 Tela Studio Pro (อัปเดตปรับปรุง & แก้ไขปัญหาต่อเนื่อง)": "🎨 Tela Studio Pro (Continuous Improvements & Bug Fixes)",
    "✨ รายการอัปเดตล่าสุด:": "✨ Latest Updates:",
    "⬆ อัปเดตเป็นเวอร์ชันล่าสุด": "⬆ Update to Latest Version",
    "กำลังตรวจเครื่อง...": "Checking GPU...",
    "ตั้งค่า": "Settings",
    "กำลังเลือกโมเดลที่เหมาะกับเครื่อง...": "Selecting best model for your GPU...",
    "⚠️ ยังไม่มีโมเดลสลับตัวละคร (viggle-remake-swap)": "⚠️ Missing character swap model (viggle-remake-swap)",
    "โหมดนี้ต้องใช้ไฟล์": "This mode requires",
    "เท่านั้น เพื่อป้องกันผลลัพธ์คายคลิปเดิมออกมา": "only, to prevent returning the unchanged source video.",
    "⬇ ไปหน้าดาวน์โหลดโมเดล": "⬇ Go to Model Downloader",
    "1. คลิปต้นฉบับ": "1. Source Clip",
    "ท่าทาง / การเคลื่อนไหว": "Motion / Pose",
    "2. ภาพตัวละครใหม่": "2. New Character Image",
    "ใบหน้า / ชุดชัดเจน": "Clear Face / Outfit",
    "ไฟล์ต้นฉบับ (วิดีโอหรือภาพ)": "Source File (Video or Image)",
    "ใช้ผลงานบนจอ": "Use Stage Media",
    "ลากไฟล์มาวาง หรือคลิกเลือก": "Drag & drop or click to choose",
    "รองรับ .mp4, .webm, .png, .jpg": "Supports .mp4, .webm, .png, .jpg",
    "ตัวช่วยขยายความคมชัด": "Upscaler Engine",
    "✨ อัตโนมัติ 2× (แนะนำ)": "✨ Auto 2× (Recommended)",
    "RelayVSR ×2 (วิดีโอ/ภาพ)": "RelayVSR ×2 (Video/Image)",
    "TaoMate 2K (วิดีโอคมชัดสูง)": "TaoMate 2K (High-Detail Video)",
    "SeedVR2 ×2 (ภาพ/วิดีโอ)": "SeedVR2 ×2 (Image/Video)",
    "✕ ล้าง": "✕ Clear",
    "รูปแบบการทำงาน": "Workflow Mode",
    "➕ ต่อคลิปยาวขึ้น": "➕ Extend Video Longer",
    "🎙️ พากย์เสียงใหม่": "🎙️ Redub Audio",
    "ไม่บังคับ": "Optional",
    "เฟรมปลายทาง": "End Frame",
    "⚡ เร็ว": "⚡ Fast",
    "✨ สมดุล": "✨ Balanced",
    "💎 ละเอียด": "💎 High",
    "กำลังเตรียมสร้างผลงาน...": "Preparing to generate...",
    "⛶ เต็มจอ": "⛶ Fullscreen",
    "📁 เปิดโฟลเดอร์": "📁 Open Folder",
    "กรองประเภทผลงาน": "Filter media type",
    "↻ รีเฟรช": "↻ Refresh",
    "ซิงก์เวลา": "Sync Time",
    "ขนาด": "Size",
    "สลับโหมดสี สว่าง/มืด": "Toggle light / dark theme",
    "Language / เปลี่ยนภาษา": "Language",
    "ตั้งค่า AI Key, โฟลเดอร์, รูปแบบหน้าจอ และดาวน์โหลดโมเดล": "Configure AI Key, folders, UI mode, and download models",
    "อัปโหลดคลิปต้นฉบับสำหรับสลับตัวละคร": "Upload source clip for character swap",
    "ลบคลิปต้นฉบับ": "Remove source clip",
    "อัปโหลดภาพตัวละครใหม่": "Upload new character image",
    "ลบภาพตัวละครใหม่": "Remove new character image",
    "อัปโหลดไฟล์ต้นฉบับ": "Upload source file",
    "ลบไฟล์ต้นฉบับ": "Remove source file",
    "อัปโหลดเฟรมเริ่มต้น": "Upload start frame",
    "ลบเฟรมเริ่มต้น": "Remove start frame",
    "อัปโหลดเฟรมปลายทาง": "Upload end frame",
    "ลบเฟรมปลายทาง": "Remove end frame",
    "ปิดการแจ้งเตือน": "Dismiss alert",
    "ผลงานล่าสุด": "Recent outputs",
    "ปิดหน้าต่างเปรียบเทียบ": "Close compare dialog",
    "ผลงาน A": "Output A",
    "ผลงาน B": "Output B",
    "ปิดกระดานวาดมาสก์": "Close mask painter",
    "ตั้งค่าระบบและดาวน์โหลดโมเดล": "System settings & model downloads",
    // Creator Boosters, Director Pitch, Prompt X-Ray & Publish Kit
    "แจ้งเตือนเมื่อเรนเดอร์เสร็จ": "Notify when render completes",
    "🎬 แตก 3 มุม": "🎬 3 Angles",
    "💡 ช่วยคิด / แปล": "💡 Ideas & Check",
    "สุ่มไอเดียสำเร็จรูป": "Surprise Me",
    "นึกไม่ออก? สุ่มฉากพร้อมเวลาที่เหมาะกับเครื่องให้ทันที": "Pick a ready-made scene + GPU-safe duration instantly",
    "ขยายเป็น 3 มุมกล้อง": "Pitch 3 Director Angles",
    "พิมพ์ไอเดียสั้นๆ แล้วให้ AI แต่งเป็น 3 สไตล์ให้เลือก": "Turn a brief idea into 3 distinct cinematic treatments",
    "แปลเช็กความหมาย": "Prompt X-Ray Check",
    "แปลพร้อมต์อังกฤษกลับมาตรวจฉากและบทพูดก่อนเรนเดอร์": "Translate & inspect visuals, camera, and voice before rendering",
    "🎬 เลือกมุมมองผู้กำกับ (3 สไตล์)": "🎬 Director's Pitch (3 Styles)",
    "↻ คิดใหม่ 3 มุม": "↻ Regenerate 3",
    "⏳ ผู้ช่วยผู้กำกับกำลังคิด 3 แนวทาง...": "⏳ Crafting 3 director treatments...",
    "⏳ กำลังแปลและแยกองค์ประกอบพร้อมต์...": "⏳ Translating & breaking down prompt...",
    "เลือกแนวทางนี้ →": "Use This Treatment →",
    "เลือกสไตล์นี้ →": "Use This Style →",
    "เลือกแนวนี้ →": "Use This Style →",
    "เลือกแบบนี้ →": "Use This Style →",
    "💡 จุดประกายไอเดีย": "💡 Spark Idea",
    "🎲 สุ่มไอเดีย & ผู้ช่วยแปลงพร้อมต์ H3": "🎲 Idea Studio & H3 Prompt Helper",
    "ปิดหน้าต่างสุ่มไอเดีย": "Close idea studio",
    "💡 ไอเดียตั้งต้น (แก้ไขเองหรือกดสุ่มใหม่ได้)": "💡 Seed Idea (edit freely or roll another)",
    "🎲 สุ่มไอเดียใหม่": "🎲 Roll Another",
    "พิมพ์ไอเดียสั้นๆ หรือกดสุ่มไอเดียใหม่...": "Type a short idea or click Roll Another...",
    "🎬 ขยายเป็น 3 สไตล์": "🎬 Expand into 3 Styles",
    "🎬 ขยายเป็น 3 แนว": "🎬 Expand into 3 Styles",
    "🎬 ขยายไอเดียเป็น 3 แบบ": "🎬 Expand into 3 Styles",
    "✨ แปลงพร้อมต์ H3 + แปลเช็ก": "✨ Compile H3 + Meaning Check",
    "✨ แปลงพร้อมต์ H3 + ตรวจทาน": "✨ Compile H3 + Meaning Check",
    "⏳ กำลังประมวลผล...": "⏳ Processing...",
    "🎬 เลือกสไตล์ที่ชอบ (คลิกเพื่อนำไปใส่ในช่องไอเดีย)": "🎬 Pick a Style (click to load into your idea)",
    "🎬 เลือกแนวที่ชอบ (คลิกเพื่อนำไปใส่ในช่องไอเดีย)": "🎬 Pick a Style (click to load into your idea)",
    "🎬 เลือกแบบที่ชอบ (คลิกเพื่อนำไปใส่ในช่องไอเดีย)": "🎬 Pick a Style (click to load into your idea)",
    "✨ พร้อมต์ H3 ภาษาอังกฤษ (พร้อมสร้างจริง)": "✨ Compiled H3 Prompt (Ready to Render)",
    "👁️ แปลเช็กความหมายก่อนเรนเดอร์": "👁️ Verified Meaning Breakdown",
    "กด \"นำไปใช้\" เพื่อส่งคำสั่งกลับหน้าหลักทันที": "Click \"Use This Prompt\" to send it to the main studio",
    "✅ นำคำสั่งนี้ไปใช้": "✅ Use This Prompt",
    "✓ แปลงพร้อมต์ H3 แล้ว": "✓ H3 Prompt Ready",
    "✓ แปลงพร้อมต์ Ideogram แล้ว": "✓ Ideogram Prompt Ready",
    "ให้ผู้ช่วยผู้กำกับแตกไอเดียเป็น 3 แนวทางให้เลือก": "Pitch 3 distinct cinematic treatments from your idea",
    "👁️ แปลเช็ก": "👁️ X-Ray Check",
    "แปลและแยกองค์ประกอบพร้อมต์เพื่อตรวจเช็กก่อนเรนเดอร์": "Translate & break down the prompt before rendering",
    "🎬 เลือกมุมมองผู้กำกับ (คลิกเพื่อใช้งาน)": "🎬 Director's Pitch (Click to Apply)",
    "ปิดกล่องแตกไอเดีย": "Close director pitch tray",
    "👁️ ตรวจเช็กความหมายพร้อมต์ (Prompt X-Ray)": "👁️ Prompt X-Ray Breakdown",
    "ปิดหน้าต่างแปลเช็ก": "Close prompt X-Ray",
    "🖼️ ฉาก/ภาพ": "🖼️ Visuals",
    "🎥 มุมกล้อง": "🎥 Camera",
    "🔊 เสียง/บท": "🔊 Audio/Voice",
    "↪ ใช้ต่อ": "↪ Reuse",
    "ส่งผลงานบนจอไปใส่เป็นภาพ/คลิปอ้างอิงทันที": "Send stage media directly to reference slot",
    "♻️ โหลดสูตรเดิม": "♻️ Remix",
    "♻️ โหลดสูตร": "♻️ Remix",
    "ดึงคำสั่งและค่าตั้งค่าเดิมจากผลงานนี้กลับมาสร้างซ้ำ": "Restore original prompt & settings from metadata",
    "📣 ชุดโพสต์": "📣 Publish Kit",
    "📣 โพสต์": "📣 Post Kit",
    "สร้างชื่อคลิป แคปชัน และแฮชแท็กสำหรับโพสต์ลงโซเชียล": "Generate hook title, caption & hashtags for social media",
    "🔍 ค้นหาชื่อไฟล์หรือ Prompt...": "🔍 Search filename or prompt...",
    "ค้นหาผลงาน": "Search gallery outputs",
    "ไม่พบผลงานที่ตรงกับคำค้นหา": "No outputs match your search",
    "📣 ชุดโพสต์พร้อมลงโซเชียล (Creator Publish Kit)": "📣 Creator Publish Kit",
    "ปิดหน้าต่างชุดโพสต์": "Close publish kit",
    "เลือกแพลตฟอร์ม": "Choose platform",
    "ภาษาชุดโพสต์": "Publish kit language",
    "✨ สร้างชุดโพสต์": "✨ Generate Kit",
    "🎯 ชื่อคลิป / พาดหัว": "🎯 Hook Title",
    "ชื่อคลิปชวนคลิกจะปรากฏที่นี่...": "Catchy title will appear here...",
    "📝 แคปชัน / คำอธิบายคลิป": "📝 Caption / Description",
    "คำอธิบายคลิปพร้อมโพสต์...": "Ready-to-post description...",
    "#️⃣ แฮชแท็ก": "#️⃣ Hashtags",
    "📋 คัดลอก": "📋 Copy",
    "📋 คัดลอกทั้งหมด": "📋 Copy All",
    "📋 วางภาพจากคลิปบอร์ดเข้าช่องอ้างอิงแล้ว": "📋 Pasted clipboard image into reference slot",
    "♻️ โหลดคำสั่งและค่าตั้งค่าเดิมเรียบร้อยแล้ว": "♻️ Restored prompt & settings",
    "📋 คัดลอกลงคลิปบอร์ดแล้ว": "📋 Copied to clipboard",
    "📋 คัดลอกชุดโพสต์ทั้งหมดแล้ว": "📋 Copied full publish kit",
    // In-app Landing Page: New Project Coming Soon Teaser
    "ประกาศโปรเจกต์ใหม่เร็วๆ นี้": "Upcoming New Project Announcement",
    "รอพบกับโปรเจกต์ใหม่เร็วๆ นี้!": "New Project Coming Soon!",
    "สตูดิโอ AI โฉมใหม่จาก Khumsub Reel ที่ออกแบบใหม่หมดให้ใช้งานง่ายและครบเครื่องยิ่งกว่าเดิม":
      "A brand-new AI creative studio from Khumsub Reel — redesigned from the ground up to be simpler and more powerful.",
    "📣 ติดตามข่าวเปิดตัว ↗": "📣 Follow Launch News ↗",
  };

  // Dynamic pattern rules for counters, resolution presets, dropdowns, tooltips, and server messages
  const PATTERN_RULES = [
    // Counts & pills
    [/^(\d+)\s*รายการ$/, "$1 items"],
    [/^(\d+\s*\/\s*\d+)\s*โมเดล$/, "$1 models"],
    [/^(\d+)\s*โมเดล$/, "$1 models"],
    [/^(\d+\s*\/\s*\d+)\s*ไฟล์$/, "$1 files"],
    [/^(\d+)\s*ไฟล์$/, "$1 files"],
    [/^(\d+)\s*ช่อง$/, "$1 slots"],
    [/^(\d+)\s*ช็อต\s*·\s*(~\d+s)$/, "$1 shots · $2"],
    [/^(\d+\s*\/\s*\d+)\s*ปุ่ม$/, "$1 buttons"],
    [/^(\d+)\s*ปุ่ม$/, "$1 buttons"],
    [/^ใช้งาน\s*(\d+)$/, "$1 active"],

    // Resolution labels e.g. "1312 × 736 (0.97 MP ★ แนะนำ)" / "1568 × 672 (1.01 MP ★ แนะนำ 21:9)" / "(1.25 MP คมชัด)" / "(0.59 MP เร็ว)"
    [/★\s*1K\s*แนะนำ/g, "★ 1K Recommended"],
    [/★\s*แนะนำ(\s*[\d:.]+)?/g, "★ Recommended$1"],
    [/2K\s*คมชัด/g, "2K Sharp"],
    [/(\d+(?:\.\d+)?\s*MP)\s+คมชัด/g, "$1 Sharp"],
    [/(\d+(?:\.\d+)?\s*MP)\s+เร็ว/g, "$1 Fast"],

    // Native C++ upscaler dynamic options
    [
      /^⚡ RelayVSR ×2 \(C\+\+ เร็วพิเศษ ~3–5 วิ( · ✓ พร้อมใช้)?\)$/,
      (_, rdy) => `⚡ RelayVSR ×2 (Ultra-fast C++ ~3–5s${rdy ? " · ✓ Ready" : ""})`,
    ],
    [
      /^🎬 TaoMate-RefVSR ×2 \(2K Latent Upscaler คมกริบ · ใหม่ v0\.5\.25( · ✓ พร้อมใช้)?\)$/,
      (_, rdy) => `🎬 TaoMate-RefVSR ×2 (True 2K Latent Upscaler · New v0.5.25${rdy ? " · ✓ Ready" : ""})`,
    ],
    [
      /^🔍 SeedVR2 3B ×2 \(C\+\+ รายละเอียดผิว(?:\/|และ)เส้นผมคมชัด(?:สูง)?( · ✓ พร้อมใช้)?\)$/,
      (_, rdy) => `🔍 SeedVR2 3B ×2 (C++ High-detail skin/hair${rdy ? " · ✓ Ready" : ""})`,
    ],
    [
      /^🔍 SeedVR2 7B INT8 ×2 \((?:C\+\+ )?คมชัดสูงสุด(?:ระดับมาสเตอร์)?( · ✓ พร้อมใช้)?\)$/,
      (_, rdy) => `🔍 SeedVR2 7B INT8 ×2 (Master studio detail${rdy ? " · ✓ Ready" : ""})`,
    ],

    // Warm Engine states
    [/^🔥 Warm:\s*พร้อม\s*\((\d+)\)$/, "🔥 Warm: Ready ($1)"],
    [/^🔥 Warm:\s*อัตโนมัติ\s*\((\d+)\)$/, "🔥 Warm: Auto ($1)"],

    // Duration & Long-Take tooltips / tags
    [
      /^คลิปลองเทค\s*(\d+)\s*วินาที\s*\(ใช้ปุ่ม '➕ คั่นจังหวะ \|\|' ในช่อง Prompt เพื่อแบ่งบทพูดแต่ละช่วง\)$/,
      "$1s Long-Take clip (use '➕ Split Window ||' in Prompt to separate dialogue per segment)",
    ],
    [/(\d+)\s*เฟรม/g, "$1 frames"],
    [/·\s*ลองเทค/g, "· Long-Take"],

    // Reference slots & Storyboard shots
    [/^ช่วงเวลาของ\s*(.+)$/, "Window scope for $1"],
    [/🖼️ ภาพเรฟ\s*(\d+)/g, "🖼️ Ref Image $1"],
    [/🎞️ วิดีโอเรฟ\s*(\d+)/g, "🎞️ Ref Video $1"],
    [/🎵 เสียงเรฟ\s*(\d+)/g, "🎵 Ref Audio $1"],
    [/^🎬 ช็อตที่\s*(\d+)$/, "🎬 Shot $1"],
    [/^ความยาวช็อตที่\s*(\d+)$/, "Shot $1 duration"],
    [/^บรรยายฉากและบทพูดของช็อตที่\s*(\d+)\s*\(ภาษาไทยหรืออังกฤษ\)\.\.\.$/, "Describe scene and dialogue for Shot $1..."],
    [/^คลิกเพื่อแทรก\s*(.+?)\s*ลงใน Prompt$/, "Click to insert $1 into Prompt"],
    [/^:w(\d+)\s*\(ช่วง\s*(\d+)\)$/, ":w$1 (Window $2)"],

    // Picker tooltips & empty states
    [/\n\(คลิกเพื่อพิมพ์คีย์เวิร์ดค้นหาโมเดลหลัก\)$/, "\n(Click to search Checkpoints by keyword)"],
    [/\n\(คลิกเพื่อพิมพ์คีย์เวิร์ดค้นหา LoRA\)$/, "\n(Click to search LoRAs by keyword)"],
    [/^เลือกและค้นหาไฟล์ LoRA แถวที่\s*(\d+)$/, "Select and search LoRA row $1"],
    [/^ความแรง LoRA ที่\s*(\d+)$/, "LoRA $1 strength"],
    [/^ชื่อ RefMod ที่\s*(\d+)$/, "RefMod $1 name"],
    [/^ความแรง RefMod ที่\s*(\d+)$/, "RefMod $1 strength"],
    [/^จำนวน Copies ที่\s*(\d+)$/, "RefMod $1 copies"],
    [/^ไม่พบไฟล์ LoRA ที่ตรงกับ\s*"(.+)"$/, 'No LoRA files matching "$1"'],
    [/^ไม่พบโมเดลหลักที่ตรงกับ\s*"(.+)"$/, 'No Checkpoints matching "$1"'],

    [
      /^✨ \[(.+?)\] แปลงภาษาไทยเป็น H3 Prompt ครบ (\d+) ช็อตใน Storyboard เรียบร้อยแล้ว$/,
      "✨ [$1] Converted $2 Storyboard shot(s) into H3 Prompt format.",
    ],
    [
      /^💡 หมายเหตุผู้กำกับ:\s*จัดโครงสร้างด้วย Offline H3 Builder ในเครื่อง[\s\S]*$/,
      "💡 Director Note: Built with built-in Offline H3 Builder (no internet/API key required) — add a Google API Key in ⚙ System Settings anytime for full Gemini AI translation & reference image analysis.",
    ],
    [
      /^💡 หมายเหตุผู้กำกับ:\s*ไม่พบการเชื่อมต่ออินเทอร์เน็ต[\s\S]*$/,
      "💡 Director Note: No internet connection detected — automatically switched to built-in Offline H3 Builder.",
    ],
    [/^💡 หมายเหตุผู้กำกับ:\s*(.+)$/, "💡 Director Note: $1"],
    // System path stats & Gemini key status
    [
      /^✓ โมเดล\s*(\d+)\s*·\s*LoRA\s*(\d+)\s*·\s*VAE\s*(\d+)\s*·\s*TE\s*(\d+)$/,
      "✓ Models $1 · LoRA $2 · VAE $3 · TE $4",
    ],
    [/^✓ พบ NVFP4\s*(\d+)(?:\s*·\s*INT4\s*(\d+))?\s*โมเดล$/, (_, n4, i4) => `✓ Found NVFP4 ${n4}${i4 ? ` · INT4 ${i4}` : ""} models`],
    [/^✓ พร้อมใช้งาน\s*·\s*(\d+)\s*ไฟล์$/, "✓ Ready · $1 files"],
    [/^✓ พบ\s*(\d+)\s*สกิล$/, "✓ Found $1 skills"],
    [/^✓ พบ\s*(\d+)\s*ไฟล์$/, "✓ Found $1 files"],
    [/^✓ ตั้งค่าคีย์แล้ว\s*\((.+)\)$/, (_, m) => `✓ Key Configured (${m === "พร้อมใช้งาน" ? "Ready" : m})`],
    [/^บันทึกคีย์ไว้แล้ว\s*\((.+?)\)\s*—\s*วางคีย์ใหม่หากต้องการเปลี่ยน$/, "Key saved ($1) — paste a new key to replace"],
    [/^(.+?)\s*\(รุ่นจากคีย์ของคุณ\)$/, "$1 (From your API key)"],
    [/^(.+?)\s*\((.+?)\s*·\s*ดึงสดจากคีย์\)$/, "$1 ($2 · Live from key)"],
    [
      /^✓ คีย์นี้รองรับ Gemini ทั้งหมด\s*(\d+)\s*รุ่น\s*\((.+)\)$/,
      (_, tot, tail) => {
        const mNew = tail.match(/เพิ่มรุ่นใหม่\s*(\d+)\s*รุ่น/);
        return mNew
          ? `✓ This key supports ${tot} Gemini models (added ${mNew[1]} new models to list)`
          : `✓ This key supports ${tot} Gemini models (all already listed)`;
      },
    ],
    [/^เปิดโฟลเดอร์เก็บผลลัพธ์\s*(.+)$/, "Open outputs folder: $1"],
    [/^สแกนพบ\s*(\d+)\s*ไฟล์ จาก:\n([\s\S]+)$/, "Found $1 files in:\n$2"],

    // Quantizer options & progress
    [/มี NVFP4 แล้ว ✓/g, "NVFP4 Ready ✓"],
    [/มี INT4 แล้ว ✓/g, "INT4 Ready ✓"],
    [/^(?:\[\d+\/\d+\]\s*)?กำลังแปลงเป็น\s*(.+)$/, (m) => m.replace("กำลังแปลงเป็น", "Converting to")],
    [/^(?:\[\d+\/\d+\]\s*)?กำลังคำนวณบีบอัด\s*(.+?)\s*:\s*(.+)$/, (_, f, r) => `Quantizing ${f}: ${r}`],
    [/^✓ แปลงโมเดลอัตโนมัติครบ (\d+) โมเดลสำเร็จ!\s*\(ใช้เวลา (.+?) วินาที\)$/, "✓ Auto-converted all $1 models! ($2s)"],
    [/^✨ เริ่มแปลงโมเดลอัตโนมัติ (\d+) โมเดล เป็น (.+?) ตามรุ่นการ์ดจอ\.\.\.$/, "✨ Started auto-converting $1 model(s) to $2 for your GPU..."],
    [/^โมเดล INT8 ทั้งหมดในเครื่องถูกแปลงเป็น (.+?) ครบทุกไฟล์แล้วครับ$/, "All INT8 checkpoints on this PC are already converted to $1."],
    [/^✓ แปลงโมเดลสำเร็จ:\s*(.+?)\s*\((.+?) ใน (.+?) วินาที\)$/, "✓ Conversion complete: $1 ($2 in $3s)"],
    [/^✖ แปลงโมเดลไม่สำเร็จ\s*(.+)$/, "✖ Conversion failed $1"],
    [/^ไม่พบไฟล์โมเดลต้นฉบับ:\s*(.+)$/, "Source checkpoint not found: $1"],
    [/^ไม่พบไฟล์ต้นฉบับ:\s*(.+)$/, "Source file not found: $1"],
    [/^ดึงเฟรมจากวิดีโอไม่สำเร็จ:\s*(.*)$/, "Failed to extract video frame: $1"],
    [/^คืนพื้นที่ VRAM เรียบร้อย\s*\(ว่าง (.+?)\)$/, "Freed Warm Engine VRAM ($1 free)"],
    [/^✖ ข้อผิดพลาด:\s*(.+)$/, "✖ Error: $1"],
    [/^เชื่อมต่อ GitHub ไม่สำเร็จ:\s*(.+)$/, "Failed to connect to GitHub: $1"],
    [/^ไม่พบ Metadata การตั้งค่าในไฟล์ '(.+?)'[\s\S]*$/, 'No embedded generation metadata found in "$1".'],
    [/^✨ สรุปอัปเดตล่าสุด \((.+?)\):$/, "✨ Latest Update Summary ($1):"],
    [/^✨ สิ่งที่อัปเดตใน (.+?):$/, "✨ What's New in $1:"],

    // Built-in Preset labels
    [/ภาพนิ่ง & ตัวอักษรคมชัด/g, "Sharp Still & Typography"],
    [/สลับตัวละครตามคลิปต้นแบบ/g, "Character Swap from Guide Video"],
    [/คมชัดสูงเร่งสปีด/g, "Faster High-Detail"],
    [/อัพสเกล TaoMate-RefVSR/g, "TaoMate-RefVSR Upscale"],
    [/พรีวิวด่วนพิเศษ/g, "Fast Preview"],
    [/พรีวิวเร็วพร้อมเสียง/g, "Fast Audio Preview"],
    [/เร็วพิเศษ/g, "Ultra-Fast"],
    [/ภาพนิ่งคมชัดสูง/g, "Ultra-Sharp Still"],

    // Version Check & Updater status messages
    [/^✖ เช็กไม่สำเร็จ\s*\((.+)\)$/, (_, e) => `✖ Check failed (${e === "เชื่อมต่อไม่ได้" ? "Connection failed" : e})`],
    [/^★ มีเวอร์ชันใหม่\s*(v[\d.]+)\s*พร้อมให้อัปเดต$/, "★ New release $1 available to update"],
    [/^⬆ อัปเดตเป็น\s*(v[\d.]+)(.*)$/, "⬆ Update to $1$2"],
    [/^✓ เป็นเวอร์ชันล่าสุดแล้ว\s*\((v[\d.]+)\)$/, "✓ Up to date ($1)"],
    [/^กำลังตรวจสอบเวอร์ชันล่าสุด\.\.\.$/, "Checking latest version..."],
    [/^กำลังเชื่อมต่อดาวน์โหลด Tela\s*(.+)$/, "Connecting to download Tela $1"],
    [/^⬇ ดาวน์โหลด\s*(.+)$/, "⬇ Downloading $1"],
    [/^📦 กำลังแตกไฟล์ติดตั้ง Tela\s*(.+)$/, "📦 Extracting and installing Tela $1"],
    [/^🔍 กำลังตรวจสอบความสมบูรณ์ของ tela\.exe\.\.\.$/, "🔍 Verifying tela.exe integrity..."],
    [/^กำลังดาวน์โหลด\s*(.+)$/, "Downloading $1"],
    [/^กำลังแตกไฟล์และติดตั้งเอ็นจิน\s*(.+)$/, "Extracting and installing engine $1"],
    [/^✓ อัปเดตเป็น Tela\s*(.+?)\s*สำเร็จ!(?:\s*\(เพิ่ม Preset ใหม่ (\d+) รายการ\))?$/, (_, v, n) => `✓ Updated to Tela ${v} successfully!${n ? ` (added ${n} new preset${n === "1" ? "" : "s"})` : ""}`],
    [/^✖ อัปเดตไม่สำเร็จ:\s*(.+)$/, "✖ Update failed: $1"],
    [/^กรุณารอให้งานเรนเดอร์หรือการแปลงโมเดลเสร็จสิ้นก่อนอัปเดตเอ็นจินครับ$/, "Please wait for active rendering or model conversion to finish before updating."],
    [/^กำลังดำเนินการอัปเดตอยู่ครับ$/, "An engine update is already in progress."],

    // Aspect Ratio customizer dynamic labels
    [/^วิดีโอแนะนำ:\s*(.+?)\s*·\s*ภาพนิ่ง:\s*(.+)$/, "Recommended Video: $1 · Image: $2"],
    [/^เลื่อน\s*(.+?)\s*ขึ้น$/, "Move $1 up"],
    [/^เลื่อน\s*(.+?)\s*ลง$/, "Move $1 down"],
    [/^ลบปุ่ม\s*(.+)$/, "Remove $1 button"],

    // Stage 2 validation & general error wrappers
    [/^Stage 2 \((.+?) MP\) ต้องมากกว่าหรือเท่ากับ Stage 1 \((.+?) MP\) ครับ$/, "Stage 2 ($1 MP) must be >= Stage 1 ($2 MP)."],
    [/^เชื่อมต่อเซิร์ฟเวอร์ไม่สำเร็จ:\s*(.+)$/, "Server connection failed: $1"],
    [/^เกิดข้อผิดพลาดในการเชื่อมต่อเซิร์ฟเวอร์:\s*(.+)$/, "Server connection error: $1"],
    [/^ไม่สามารถเปิดหน้าต่างเลือกโฟลเดอร์ได้:\s*(.+)$/, "Could not open folder picker: $1"],
    [/^เปิดกระดานวาดมาสก์ไม่สำเร็จ:\s*(.+)$/, "Failed to open Mask Painter: $1"],
    [/^บันทึกมาสก์ไม่สำเร็จ:\s*(.+)$/, "Failed to save mask: $1"],
    [/^เกิดข้อผิดพลาดในการแปลง Prompt:\s*(.+)$/, "Prompt conversion error: $1"],
    [/^เกิดข้อผิดพลาดในการอ่าน Metadata:\s*(.+)$/, "Metadata read error: $1"],
    [/^✖ ดึงรายชื่อโมเดลไม่สำเร็จ:\s*(.+)$/, "✖ Failed to fetch models: $1"],
    [/^ต้องการลบ Preset "(.+?)" หรือไม่\?$/, 'Delete preset "$1"?'],

    // Server phase_text translations during active render / upscale / quantize
    [/^กำลังเรนเดอร์\.\.\.(\s*\(.*\))?$/, (_, p) => `Rendering...${p || ""}`],
    [/^กำลังโหลดโมเดล\.\.\.$/, "Loading model..."],
    [/^กำลังเข้ารหัส Prompt\.\.\.$/, "Encoding prompt..."],
    [/^กำลังถอดรหัส Video VAE\.\.\.$/, "Decoding Video VAE..."],
    [/^กำลังบันทึกไฟล์ MP4\.\.\.$/, "Encoding MP4 output..."],
    [/^กำลังอัพสเกลด้วย C\+\+\s*(.+)$/, "Upscaling via C++ $1"],
    [/^เรนเดอร์เสร็จสมบูรณ์!?(.*)$/, "Render complete!$1"],
    [/^VRAM การ์ดจอไม่พอ \(เหลือว่าง (.+?) — ปิด\/คืนแรมโปรแกรมอื่นก่อน\)$/, "Insufficient GPU VRAM ($1 free — close or free VRAM in other apps first)"],
    [/^เกิดข้อผิดพลาด:\s*(.+)$/, "Error: $1"],
    [/^หยุดการเรนเดอร์แล้ว$/, "Render stopped"],

    // DWD select options
    [/~(\d+)\s*วิ(?=\s|\)|$)/g, "~$1s"],

    // Live Log lines
    [/^↻ สแกนโมเดลใหม่แล้ว:\s*(.+)$/, "↻ Rescanned models: $1"],
    [/^⭐ บันทึก Preset "(.+?)" เรียบร้อยแล้ว$/, '⭐ Saved preset "$1".'],
    [/^✎ เปลี่ยนชื่อ Preset "(.+?)" เป็น "(.+?)" เรียบร้อยแล้ว$/, '✎ Renamed preset "$1" to "$2".'],
    [/^⭐ เพิ่ม Preset ใหม่จาก Tela อัตโนมัติ \((\d+) รายการ\):\s*(.+)$/, "⭐ Auto-imported $1 new preset(s) from Tela: $2"],
    [/^🗑️ ลบ Preset "(.+?)" แล้ว \(จดจำการลบไว้แล้ว ระบบจะไม่โหลดกลับมาอีกเมื่ออัปเดต\)$/, '🗑️ Deleted preset "$1" (remembered — will not be re-added on future updates).'],
    [/^🔥 เปิดโหมด Warm Engine \(tela serve\) — ระบบจะค้างโมเดล "(.+?)" ไว้ในหน่วยความจำและแคชภาพเรฟอัตโนมัติ$/,
      '🔥 Warm Engine (tela serve) enabled — keeping "$1" resident in memory with automatic ref caching.'],
    [/^✖ สลับโหมด Warm Engine ไม่สำเร็จ:\s*(.+)$/, "✖ Failed to toggle Warm Engine: $1"],
    [/^⚡ เปิดโหมดพรีวิวด่วน pi-H3 DWD \((.+?) · ข้าม Video VAE\) — ปรับ (.+) ให้อัตโนมัติแล้ว$/,
      "⚡ Fast Preview pi-H3 DWD ($1 · bypasses Video VAE) — auto-set $2."],
    [/^★ พบ Tela เวอร์ชันใหม่บน GitHub:\s*(.+)$/, "★ New Tela release found on GitHub: $1"],
    [/^⬇ เริ่มดาวน์โหลดและอัปเดตเอ็นจิน Tela เป็น\s*(.+)$/, "⬇ Downloading and updating Tela engine to $1"],
    [/^🎉 อัปเดตเอ็นจินเป็น Tela\s*(.+?)\s*เรียบร้อยพร้อมใช้งานทันที!$/, "🎉 Updated engine to Tela $1 — ready to render!"],
    [/^✖ อัปเดตเอ็นจินไม่สำเร็จ:\s*(.+)$/, "✖ Engine update failed: $1"],
    [/^✎ บันทึกปุ่มสัดส่วนภาพเรียบร้อย\s*\((.+)\)$/, "✎ Saved aspect ratio buttons ($1)."],
    [/^📌 นำไฟล์บนจอ "(.+?)" มาตั้งเป็นต้นฉบับ Inpaint\/FaceFix \(--canvas\) เรียบร้อยแล้ว$/,
      '📌 Loaded stage output "$1" into Inpaint/FaceFix Source (--canvas).'],
    [/^🖌️ บันทึกมาสก์ขาว-ดำ \((.+?)\) เข้าสู่ช่อง --mask เรียบร้อยแล้ว$/,
      "🖌️ Saved B&W mask ($1) to --mask slot."],
    [/^✓ สร้าง RefMod สำเร็จ:\s*(.+)$/, "✓ Created RefMod: $1"],
    [/^✖ สร้าง RefMod ไม่สำเร็จ:\s*(.+)$/, "✖ RefMod creation failed: $1"],
    [/^✖ อัปโหลดไม่สำเร็จ:\s*(.+)$/, "✖ Upload failed: $1"],
    [/^⚡ เริ่มแปลงโมเดล "(.+?)" เป็น (.+)$/, '⚡ Started converting "$1" to $2'],
    [/^✖ แปลงโมเดลไม่สำเร็จ:\s*(.+)$/, "✖ Model conversion failed: $1"],
    [/^⚙ อัปเดตโฟลเดอร์ LoRA แล้ว \((.+?) ไฟล์ จาก (.+?) โฟลเดอร์\)$/, "⚙ Updated LoRA folders ($1 files across $2 folders)."],
    [/^⚙ บันทึกตั้งค่าระบบเรียบร้อย — ComfyUI Models: (.+?) \(พบ Checkpoint (\d+) · LoRA (\d+)\)$/,
      "⚙ System settings saved — ComfyUI Models: $1 (Checkpoints: $2 · LoRAs: $3)."],
    [/^⏳ กำลังอ่าน Metadata จากไฟล์ "(.+?)"\.\.\.$/, '⏳ Reading metadata from "$1"...'],
    [/^📥 โหลดการตั้งค่าจาก "(.+?)" \((.+?)\) สำเร็จ!\s*(.+)$/, '📥 Restored settings from "$1" ($2)! $3'],
    [/^✖ อ่าน Metadata ไม่สำเร็จ:\s*(.+)$/, "✖ Failed to read metadata: $1"],
    [/^✨ Gemini AI แปลงภาษาไทยเป็น H3 Prompt ครบ (\d+) ช็อตใน Storyboard เรียบร้อยแล้ว$/,
      "✨ Gemini AI converted $1 Storyboard shots into structured H3 Prompts."],
    [/^✨ \[(.+?)\] แปลงภาษาไทยเป็นโครงสร้าง H3 Prompt เรียบร้อย \((?:(\d+) ช่วงจังหวะ · )?ใช้สกิลจาก (.+?)\)$/,
      (_, eng, segs, sk) => `✨ [${eng}] Converted brief into H3 Prompt (${segs ? `${segs} windows · ` : ""}skill: ${sk}).`],
    [/^💡 หมายเหตุผู้กำกับ:\s*(.+)$/, "💡 Director's Note: $1"],

    // v1.3.0 Model Downloader, Extend/Dub, & HF Token dynamic patterns
    [/^(?:✓\s*)?บันทึก HF Token ไว้แล้ว\s*\((.+?)\)\s*—\s*วางใหม่หากต้องการเปลี่ยน$/, "✓ HF Token saved ($1) — paste a new token to replace"],
    [/^📌 นำคลิปบนจอ "(.+?)" มาตั้งเป็นคลิปต้นทางสำหรับโหมด (.+?) เรียบร้อยแล้ว$/, '📌 Loaded stage video "$1" into $2 source slot.'],
    [/^⬇ เริ่มดาวน์โหลดโมเดลอัตโนมัติ \((.+?) ไฟล์ · ชุด (.+?)\)\.\.\.$/, "⬇ Started automatic model download ($1 files · $2 profile)..."],
    [/^ดาวน์โหลดโมเดลครบทั้งหมด (\d+) ไฟล์ เรียบร้อยพร้อมใช้งาน!$/, "Downloaded all $1 model file(s) — ready to use!"],
    [/^🎉 ดาวน์โหลดโมเดลครบทั้งหมด (\d+) ไฟล์ เรียบร้อยพร้อมใช้งาน!$/, "🎉 Downloaded all $1 model file(s) — ready to use!"],
    [/^✖ ดาวน์โหลดโมเดลไม่สำเร็จ:\s*(.+)$/, "✖ Model download failed: $1"],
    [/^หยุดการดาวน์โหลดแล้ว \(ไฟล์ที่โหลดค้างไว้จะต่อจากเดิมอัตโนมัติเมื่อกดโหลดอีกครั้ง\)$/, "Download paused (partial files will resume automatically next time)."],
    [/^กำลังหยุดดาวน์โหลด \(เก็บไฟล์ \.part ไว้โหลดต่อครั้งหน้าได้ทันที\)\.\.\.$/, "Stopping download (keeping .part file for instant resume)..."],
    [/^กำลังเชื่อมต่อดาวน์โหลด (.+)\.\.\.$/, "Connecting to download $1..."],
    [/^กำลังดาวน์โหลดต่อจากเดิม \((.+?)\):\s*(.+)$/, "Resuming download ($1): $2"],
    [/^ต้องการรหัส HuggingFace Access Token[\s\S]*$/, "HuggingFace Access Token required for this gated model — accept the license on HuggingFace and paste your hf_... token first."],
    [/^ตัวอัพสเกล TaoMate-RefVSR 2K รองรับเฉพาะไฟล์วิดีโอ[\s\S]*$/, "TaoMate-RefVSR 2K supports video (.mp4) files only. For still images, choose RelayVSR ×2 or SeedVR2."],
    [/^ยังไม่ได้ดาวน์โหลดโมเดล '(.+?)'[\s\S]*$/, "Model '$1' is not downloaded yet — download it in ⚙ System Settings → ⬇ Download Models."],
    [/^ข้อมูลพารามิเตอร์:\s*(.+)$/, "Parameter info: $1"],
    // Smart Model-LoRA Pairing dynamic patterns
    [/^★ แนะนำ · (\d+)-Step \((.+?)\)$/, "★ Match · $1-Step $2"],
    [/^⚡ ใส่ (.+?) อัตโนมัติ$/, "⚡ Auto-Pair $1"],
    [/^⚡ สลับเป็น (.+)$/, "⚡ Switch to $1"],
    [/^ℹ️ โหมด Base ละเอียดสูง \((\d+) Steps · รันโดยไม่ใช้ Speed LoRA\)$/, "ℹ️ High-Detail Base Mode ($1 Steps · running without Speed LoRA)"],
    [/^⇄ สลับเป็น (.+)$/, "⇄ Switch to $1"],
    [/^✅ จับคู่ตรงสายแล้ว:\s*(.+)$/, "✅ Matched: $1"],
    [/^✅ โมเดลนี้พร้อมใช้ในตัว \((.+?)\) — ไม่ต้องใส่ Speed LoRA$/, "✅ Ready built-in ($1) — no Speed LoRA needed."],
    [/^⚠️ โมเดลนี้ฝังความเร็ว (\d+)-Step ในตัวอยู่แล้ว ไม่ควรใส่ Speed LoRA ซ้ำ$/, "⚠️ This model already has built-in $1-step speed — remove redundant Speed LoRA to avoid artifacts."],
    [/^⚠️ โมเดล Base ยังไม่ได้ใส่ Speed LoRA \(ถ้าไม่ใส่ต้องใช้ 20\+ Steps · แนะนำจับคู่ (.+?)\)$/, "⚠️ Base model without Speed LoRA needs 20–24 Steps (or pair $1 for fast render)."],
    [/^⚡ จับคู่ Speed LoRA "(.+?)" — ตั้งค่าอัตโนมัติเป็น (.+)$/, '⚡ Paired Speed LoRA "$1" — auto-configured $2'],
    [/^✅ โมเดล "(.+?)" มีความเร็วฝังในตัวอยู่แล้ว — ถอด Speed LoRA ซ้ำซ้อนและตั้งค่า (.+?) ให้อัตโนมัติ$/, '✅ "$1" has built-in distillation — removed redundant Speed LoRA and auto-configured $2.'],
  ];

  function normalizeKey(str) {
    return String(str).replace(/\s+/g, " ").trim();
  }

  function translateCore(trimmed) {
    if (!trimmed || !TH_RE.test(trimmed)) return trimmed;
    if (Object.prototype.hasOwnProperty.call(EXACT_EN, trimmed)) {
      return EXACT_EN[trimmed];
    }
    const norm = normalizeKey(trimmed);
    if (Object.prototype.hasOwnProperty.call(EXACT_EN, norm)) {
      return EXACT_EN[norm];
    }
    // Multi-line strings (e.g., button titles with \n or alert dialogs)
    if (trimmed.includes("\n")) {
      let multi = trimmed;
      for (const [re, rep] of PATTERN_RULES) {
        multi = multi.replace(re, rep);
      }
      if (!TH_RE.test(multi)) return multi;
      return multi
        .split("\n")
        .map((line) => translateText(line, "en"))
        .join("\n");
    }
    let out = norm;
    for (const [re, rep] of PATTERN_RULES) {
      out = out.replace(re, rep);
      if (!TH_RE.test(out)) return out;
    }
    return out;
  }

  function translateEnglishToLocale(enText, lang) {
    if (!enText || lang === "en" || lang === "th") return enText;
    const dict = window.TELA_I18N_LOCALES?.[lang];
    if (!dict) return enText;
    if (Object.prototype.hasOwnProperty.call(dict, enText)) return dict[enText];
    const norm = normalizeKey(enText);
    if (Object.prototype.hasOwnProperty.call(dict, norm)) return dict[norm];
    const mIcon = norm.match(LEADING_ICON_RE);
    if (mIcon) {
      const [, prefix, core] = mIcon;
      if (Object.prototype.hasOwnProperty.call(dict, core)) {
        return prefix + dict[core];
      }
    }
    return enText;
  }

  function translateText(raw, targetLang) {
    const lang = normalizeLangCode(targetLang || currentLang, currentLang);
    if (lang === "th" || raw == null) return raw;
    const s = String(raw);
    const m = s.match(/^(\s*)([\s\S]*?)(\s*)$/);
    if (!m) return s;
    const [, lead, body, trail] = m;
    if (!body) return s;
    const enBody = TH_RE.test(body) ? translateCore(body) : body;
    const finalBody = lang === "en" ? enBody : translateEnglishToLocale(enBody, lang);
    return lead + finalBody + trail;
  }

  function shouldSkipElement(el) {
    if (!el || el.nodeType !== 1) return false;
    const tag = el.tagName;
    if (tag === "SCRIPT" || tag === "STYLE") return true;
    // Keep native language names on language menu popovers untouched
    if (el.closest?.(".lang-menu-popover, .s-lang-popover, [data-i18n-skip]")) return true;
    if (el.id === "output-path-text") return true;
    if (el.id === "param-help-popover") return true;
    return false;
  }

  function shouldSkipTextParent(parent) {
    if (!parent || parent.nodeType !== 1) return true;
    const tag = parent.tagName;
    if (tag === "SCRIPT" || tag === "STYLE" || tag === "TEXTAREA") return true;
    if (parent.closest?.(".lang-menu-popover, .s-lang-popover, [data-i18n-skip]")) return true;
    if (parent.id === "output-path-text") return true;
    if (parent.closest?.("#param-help-popover")) return true;
    if (parent.id === "license-text-box") {
      const lTxt = normalizeKey(parent.textContent || "");
      return !(lTxt === "กำลังโหลดข้อมูลสิทธิ์การใช้งาน..." || lTxt === "Loading software license...");
    }
    if (parent.id === "live-log") {
      // Only translate the single-line initial greeting or "log cleared" notice; leave active render logs intact
      const txt = normalizeKey(parent.textContent || "");
      return !(
        txt === "> พร้อมใช้งาน Tela Studio Pro — เลือกโมเดลและกดเริ่มเรนเดอร์ได้เลยครับ" ||
        txt === "> Tela Studio Pro ready — select a checkpoint and click Render to start." ||
        txt === "> ล้างหน้าต่างบันทึกแล้ว" ||
        txt === "> Log cleared."
      );
    }
    return false;
  }

  function processTextNode(node, lang) {
    if (shouldSkipTextParent(node.parentElement)) return;
    const cur = node.nodeValue;
    if (!cur) return;

    if (node.__origSrc == null || (cur !== node.__appliedText && TH_RE.test(cur))) {
      node.__origSrc = cur;
    } else if (cur !== node.__appliedText && cur !== node.__origSrc) {
      node.__origSrc = cur;
    }

    if (lang === "th") {
      if (node.__origSrc != null && cur !== node.__origSrc) {
        node.__appliedText = node.__origSrc;
        node.nodeValue = node.__origSrc;
      }
      return;
    }

    const src = node.__origSrc;
    if (!src) return;
    const out = translateText(src, lang);
    if (out != null && out !== cur) {
      node.__appliedText = out;
      node.nodeValue = out;
    }
  }

  function processElementAttrs(el, lang) {
    if (shouldSkipElement(el)) return;
    for (const attr of TRANSLATABLE_ATTRS) {
      if (!el.hasAttribute(attr)) continue;
      const cur = el.getAttribute(attr);
      if (!cur) continue;

      if (!el.__origAttrs) el.__origAttrs = {};
      if (!el.__appliedAttrs) el.__appliedAttrs = {};
      if (el.__origAttrs[attr] == null || (cur !== el.__appliedAttrs[attr] && cur !== el.__origAttrs[attr])) {
        el.__origAttrs[attr] = cur;
      }

      if (lang === "th") {
        const orig = el.__origAttrs[attr];
        if (orig != null && cur !== orig) {
          el.__appliedAttrs[attr] = orig;
          el.setAttribute(attr, orig);
        }
        continue;
      }

      const src = el.__origAttrs[attr];
      if (!src) continue;
      const out = translateText(src, lang);
      if (out != null && out !== cur) {
        el.__appliedAttrs[attr] = out;
        el.setAttribute(attr, out);
      }
    }
  }

  let currentLang = "en";
  try {
    const savedLocal = localStorage.getItem(STORAGE_KEY);
    if (savedLocal && VALID_LANG_CODES.has(savedLocal)) {
      currentLang = savedLocal;
    } else if (document.documentElement.lang && VALID_LANG_CODES.has(document.documentElement.lang)) {
      currentLang = document.documentElement.lang;
    }
  } catch {
    if (document.documentElement.lang && VALID_LANG_CODES.has(document.documentElement.lang)) {
      currentLang = document.documentElement.lang;
    }
  }

  let isApplying = false;

  function applyDom(root = document.body) {
    if (!root || isApplying) return;
    isApplying = true;
    try {
      if (root.nodeType === 3) {
        processTextNode(root, currentLang);
        return;
      }
      if (root.nodeType !== 1 && root.nodeType !== 9 && root.nodeType !== 11) return;

      if (root.nodeType === 1) {
        processElementAttrs(root, currentLang);
      }

      const walker = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT);
      let n = walker.nextNode();
      while (n) {
        if (n.nodeType === 1) {
          processElementAttrs(n, currentLang);
        } else if (n.nodeType === 3) {
          processTextNode(n, currentLang);
        }
        n = walker.nextNode();
      }
    } finally {
      isApplying = false;
    }
  }

  function setLang(lang, opts = {}) {
    const next = normalizeLangCode(lang, "en");
    const changed = next !== currentLang;
    currentLang = next;
    document.documentElement.lang = next;
    if (!opts.skipStorage) {
      try {
        localStorage.setItem(STORAGE_KEY, next);
      } catch {}
    }
    applyDom(document.body || document.documentElement);
    if (changed || opts.forceEvent) {
      window.dispatchEvent(new CustomEvent("tela:langchange", { detail: { lang: next } }));
    }
    return next;
  }

  function getLang() {
    return currentLang;
  }

  function getLanguages() {
    return window.TELA_I18N_LANGUAGES || [
      { code: "en", short: "EN", name: "English", native: "English" },
      { code: "th", short: "TH", name: "Thai", native: "ภาษาไทย" },
    ];
  }

  function t(thStr, enStr) {
    if (currentLang === "th") return thStr;
    if (currentLang === "en") return enStr;
    return translateEnglishToLocale(enStr, currentLang);
  }

  function tr(str) {
    return currentLang === "th" ? str : translateText(str, currentLang);
  }

  // Observe dynamic DOM updates so any newly rendered elements/text translate automatically
  const observer = new MutationObserver((mutations) => {
    if (isApplying || currentLang === "th") return;
    isApplying = true;
    try {
      for (const m of mutations) {
        if (m.type === "characterData") {
          processTextNode(m.target, currentLang);
        } else if (m.type === "attributes" && m.target.nodeType === 1) {
          processElementAttrs(m.target, currentLang);
        } else if (m.type === "childList") {
          for (const added of m.addedNodes) {
            if (added.nodeType === 3) {
              processTextNode(added, currentLang);
            } else if (added.nodeType === 1) {
              processElementAttrs(added, currentLang);
              const w = document.createTreeWalker(added, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT);
              let sub = w.nextNode();
              while (sub) {
                if (sub.nodeType === 1) processElementAttrs(sub, currentLang);
                else if (sub.nodeType === 3) processTextNode(sub, currentLang);
                sub = w.nextNode();
              }
            }
          }
        }
      }
    } finally {
      isApplying = false;
    }
  });

  function bootI18n() {
    document.documentElement.lang = currentLang;
    if (document.body) {
      applyDom(document.body);
      observer.observe(document.body, {
        childList: true,
        subtree: true,
        characterData: true,
        attributes: true,
        attributeFilter: TRANSLATABLE_ATTRS,
      });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", bootI18n, { once: true });
  } else {
    bootI18n();
  }

  window.TelaI18n = {
    getLang,
    setLang,
    getLanguages,
    normalizeLangCode,
    t,
    tr,
    translateText,
    applyDom,
  };
})();
