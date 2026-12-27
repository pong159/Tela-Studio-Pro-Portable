import base64
import json
import mimetypes
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

# ---------------------------------------------------------------------------
# Offline Thai -> MiniMax-H3 Prompt Compiler
# Primary Skills Hub : D:\Tela_studio_pro_portable\skills\<skill-name>\SKILL.md
# Active H3 Skill    : D:\Tela_studio_pro_portable\skills\h3-prompt-writing\SKILL.md
#   (MiniMax H3 All-in-One: FL2VA · I2VA · L2VA · T2VA · Ref2VA · Image Still)
# ---------------------------------------------------------------------------

TELA_ROOT_DIR = Path(__file__).resolve().parent.parent
TELA_SKILLS_DIR = TELA_ROOT_DIR / "skills"
PRIMARY_SKILL_NAME = "h3-prompt-writing"
PRIMARY_SKILL_DIR = TELA_SKILLS_DIR / PRIMARY_SKILL_NAME

_SKILL_CACHE: dict[str, object] = {"dir": "", "sig": None, "spec": None}


def set_skills_dir(new_dir: Path | str) -> None:
    global TELA_SKILLS_DIR, PRIMARY_SKILL_DIR
    resolved = Path(str(new_dir).strip())
    if resolved != TELA_SKILLS_DIR:
        TELA_SKILLS_DIR = resolved
        PRIMARY_SKILL_DIR = TELA_SKILLS_DIR / PRIMARY_SKILL_NAME
        _SKILL_CACHE["dir"] = ""
        _SKILL_CACHE["sig"] = None
        _SKILL_CACHE["spec"] = None


def discover_tela_skills() -> list[dict]:
    """
    Scans D:\\Tela\\skills\\ for installed skills (any subfolder containing SKILL.md).
    """
    found: list[dict] = []
    if not TELA_SKILLS_DIR.is_dir():
        return found
    for child in sorted(TELA_SKILLS_DIR.iterdir(), key=lambda p: p.name.lower()):
        skill_md = child / "SKILL.md"
        if child.is_dir() and skill_md.is_file():
            found.append(
                {
                    "name": child.name,
                    "dir": str(child),
                    "skill_md": str(skill_md),
                }
            )
    return found


def resolve_skill_dir(skill_name: str = PRIMARY_SKILL_NAME) -> Path:
    primary = TELA_SKILLS_DIR / skill_name
    if (primary / "SKILL.md").is_file():
        return primary
    # Fallback to any discovered skill in D:\Tela\skills if renamed
    for item in discover_tela_skills():
        if "h3" in item["name"].lower():
            return Path(item["dir"])
    return primary


def resolve_active_skill_dir() -> Path:
    return resolve_skill_dir(PRIMARY_SKILL_NAME)


def load_active_skill_spec() -> dict:
    """
    Loads and hot-reloads (by mtime_ns) D:\\Tela\\skills\\minimax-h3-prompter\\SKILL.md
    (plus any optional files under references/) so updates take effect immediately.
    """
    skill_dir = resolve_active_skill_dir()
    files_to_read = [skill_dir / "SKILL.md"]
    refs_dir = skill_dir / "references"
    if refs_dir.is_dir():
        for rf in sorted(refs_dir.iterdir(), key=lambda p: p.name.lower()):
            if rf.is_file() and rf.suffix.lower() in {".md", ".txt"}:
                files_to_read.append(rf)

    existing = [p for p in files_to_read if p.is_file()]
    sig = tuple((str(p), p.stat().st_mtime_ns) for p in existing)
    if _SKILL_CACHE.get("dir") == str(skill_dir) and _SKILL_CACHE.get("sig") == sig and _SKILL_CACHE.get("spec"):
        return _SKILL_CACHE["spec"]  # type: ignore[return-value]

    texts: dict[str, str] = {}
    for p in existing:
        try:
            texts[p.name] = p.read_text(encoding="utf-8")
        except Exception:
            texts[p.name] = ""

    skill_md = texts.get("SKILL.md", "")

    # Detect dialogue language tag from SKILL.md (`<d>[TH] ...` vs `<d>[Thai] ...`)
    th_tag = "TH" if "<d>[TH]" in skill_md or "`[TH]`" in skill_md or not skill_md else "TH"

    # Extract exact alignment lines from SKILL.md §4
    fl2va_align_tpl = (
        "How the reference pictures align with the target video \u2014 "
        "Picture 1 (from Shot 1) aligns with the 0.00-second mark of the target video; "
        "Picture 2 (from {end_shot}) aligns with the {dur_2f}-second mark of the target video."
    )
    i2va_align_line = (
        "For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced."
    )
    l2va_align_tpl = (
        "How the reference pictures align with the target video \u2014 "
        "<Picture 1> (from [{end_shot}]) aligns with the {dur_2f}-second mark of the target video."
    )

    spec = {
        "skill_name": skill_dir.name,
        "skill_dir": str(skill_dir),
        "loaded_files": [p.name for p in existing],
        "skill_md_text": skill_md,
        "extra_refs_text": "\n\n".join(
            f"--- {name} ---\n{txt}" for name, txt in texts.items() if name != "SKILL.md" and txt.strip()
        ),
        "th_tag": th_tag,
        "fl2va_align_tpl": fl2va_align_tpl,
        "i2va_align_line": i2va_align_line,
        "l2va_align_tpl": l2va_align_tpl,
    }
    _SKILL_CACHE["dir"] = str(skill_dir)
    _SKILL_CACHE["sig"] = sig
    _SKILL_CACHE["spec"] = spec
    return spec


THAI_CHAR_RE = re.compile(r"[\u0E00-\u0E7F]+")

# Camera vocabulary strictly adhering to minimax-h3-prompter §8:
# ONLY the four exact phrases (`with small amplitude`, `with large amplitude`, `at slow speed`, `at fast speed`)
# or static (`the camera holds a static shot`), NEVER with adverbs (`slowly`, `gently`, `smoothly`, `gradually`, `quickly`).
CAMERA_CUES: list[tuple[str, str]] = [
    ("กล้องนิ่งบนขาตั้ง", "The camera holds a static shot on a locked-off tripod."),
    ("กล้องนิ่ง", "The camera holds a static shot."),
    ("ซูมเข้าเร็ว", "The camera zooms in with large amplitude at fast speed."),
    ("แครชซูม", "The camera zooms in with large amplitude at fast speed."),
    ("ซูมเข้าช้าๆ", "The camera pushes in with small amplitude at slow speed."),
    ("ซูมเข้า", "The camera pushes in with small amplitude at slow speed."),
    ("ดอลลี่เข้า", "The camera pushes in with small amplitude at slow speed."),
    ("ซูมออกช้าๆ", "The camera pulls back with small amplitude at slow speed."),
    ("ซูมออก", "The camera pulls back with small amplitude at slow speed."),
    ("ดอลลี่ถอยหลัง", "The camera pulls back with small amplitude at slow speed."),
    ("กล้องเดินตาม", "The camera trucks with small amplitude at slow speed to keep the subject in frame."),
    ("แพนกล้องเร็ว", "The camera pans with large amplitude at fast speed."),
    ("แพนกล้องช้าๆ", "The camera pans with small amplitude at slow speed."),
    ("แพนกล้อง", "The camera pans with small amplitude at slow speed."),
    ("ทิลต์ขึ้น", "The camera tilts up with small amplitude at slow speed."),
    ("ทิลต์ลง", "The camera tilts down with small amplitude at slow speed."),
    ("กล้องลอยขึ้น", "The camera pedestals up with small amplitude at slow speed."),
    ("กล้องมือถือถ่ายเซลฟี่", "Handheld front-facing selfie framing; the camera holds steady with subtle hand micro-motion."),
    ("ถ่ายเซลฟี่", "Handheld front-facing selfie framing; the camera holds steady."),
    ("กล้องมือถือ", "Handheld documentary framing; the camera holds a steady eye-level shot."),
]

# Multi-word & single-word Thai -> English cinematic phrasebook (NO preservation walls, NO camera adverbs)
PHRASEBOOK: list[tuple[str, str]] = [
    # Task / Reference modes
    ("แทนที่คนในวิดีโอ", "replaces the performer in <Video 1>"),
    ("แทนที่คนในคลิป", "replaces the performer in <Video 1>"),
    ("เปลี่ยนคนในคลิป", "replaces the performer in <Video 1>"),
    ("ตามท่าทางในคลิป", "following the body choreography and timing of <Video 1>"),
    # Shot sizes & angles
    ("มุมมองบุคคลที่หนึ่ง", "first-person POV framing"),
    ("มุมสูงกดลงมา", "high-angle downward shot"),
    ("มุมเสย", "low-angle upward shot"),
    ("มุมสูง", "high-angle shot"),
    ("มุมต่ำ", "low-angle shot"),
    ("ภาพมุมกว้างมาก", "extreme wide establishing shot"),
    ("ภาพมุมกว้าง", "wide establishing shot"),
    ("มุมกว้าง", "wide shot"),
    ("โคลสอัพใบหน้า", "close-up shot on the face"),
    ("เอ็กซ์ตรีมโคลสอัพ", "extreme close-up shot"),
    ("โคลสอัพ", "close-up shot"),
    ("มีเดียมโคลสอัพ", "medium close-up shot"),
    ("มีเดียมช็อต", "medium waist-up shot"),
    ("ภาพครึ่งตัว", "medium waist-up shot"),
    ("ภาพเต็มตัว", "full-body shot"),
    ("เต็มตัว", "full-body framing"),
    ("ข้ามไหล่", "over-the-shoulder shot"),
    # People & Roles
    ("พนักงานสาว", "the female cafe staff member behind the counter"),
    ("พนักงานชาย", "the male staff member behind the counter"),
    ("พนักงาน", "the staff member behind the counter"),
    ("บาริสต้า", "the barista behind the counter"),
    ("ลูกค้า", "the customer"),
    ("หญิงสาวสวย", "the young woman"),
    ("ผู้หญิงสาว", "the young woman"),
    ("หญิงสาว", "the young woman"),
    ("ผู้หญิง", "the woman"),
    ("ชายหนุ่ม", "the young man"),
    ("ผู้ชาย", "the man"),
    ("เด็กผู้หญิง", "the young girl"),
    ("เด็กผู้ชาย", "the young boy"),
    ("ชายชรา", "the elderly man"),
    ("หญิงชรา", "the elderly woman"),
    ("คุณยาย", "the elderly woman"),
    ("คุณตา", "the elderly man"),
    ("พระสงฆ์", "the Buddhist monk in saffron robes"),
    ("นางแบบ", "the fashion model"),
    ("นักรบ", "the warrior"),
    ("หมาน้อย", "a small playful puppy"),
    ("ลูกหมา", "a small puppy"),
    ("ลูกสุนัข", "a small puppy"),
    ("ลูกแมว", "a small kitten"),
    ("แมว", "the cat"),
    ("สุนัข", "the dog"),
    ("หมา", "the dog"),
    # Concrete physical actions & cause-and-effect motion (§9)
    ("นอนขวางถนน", "lying stretched across the walkway path"),
    ("นอนขวางทาง", "lying across the walkway path"),
    ("เข้าไปเล่นหยอกล้อ", "crouches down beside it and playfully pets and teases it"),
    ("เล่นหยอกล้อ", "playfully pets and teases it"),
    ("หยอกล้อ", "playfully interacts"),
    ("เกาคาง", "gently scratching under its chin"),
    ("ลูบหัว", "gently petting its head"),
    ("นั่งยองๆ", "crouches down low"),
    ("ก้มลง", "leans and crouches down"),
    ("เจอ", "spots"),
    ("เดินไปนั่งที่เก้าอี้แล้วหยิบโทรศัพท์ขึ้นมาเล่น", "walks across the floor to an empty chair, lowers into the seat with a natural weight shift, reaches into a pocket to pull out a smartphone, and taps the screen while glancing down"),
    ("เดินไปนั่งรอที่เก้าอี้ว่าง", "walks over to an empty chair and lowers into the seat with a natural weight shift"),
    ("เดินไปนั่งที่เก้าอี้ว่าง", "walks over to an empty chair and settles into the seat"),
    ("เดินไปนั่งที่เก้าอี้", "walks over to a chair and settles into the seat with a natural weight shift"),
    ("เดินไปนั่งรอ", "walks over and settles onto a seat to wait"),
    ("หยิบโทรศัพท์ขึ้นมาเล่น", "reaches for a smartphone, lifts it in hand, and scrolls across the screen"),
    ("หยิบมือถือขึ้นมาเล่น", "reaches for a smartphone, lifts it in hand, and taps the screen"),
    ("หยิบโทรศัพท์", "reaches out and picks up a smartphone"),
    ("เล่นโทรศัพท์", "holds a smartphone and taps the screen"),
    ("เดินเข้าไปใน", "pushes open the door and walks inside"),
    ("เดินเข้าไปหา", "walks forward toward"),
    ("เดินเข้าไป", "walks inside toward the counter"),
    ("เดินเข้ามาหา", "walks forward toward the camera with steady heel-to-toe steps"),
    ("เดินไปข้างหน้า", "walks forward with grounded heel-to-toe steps"),
    ("เดินช้าๆ", "walks forward at a calm unhurried pace"),
    ("เดินเล่น", "walks unhurriedly along the path"),
    ("เดินออก", "turns and walks away toward the exit"),
    ("เดิน", "walks with natural weight transfer"),
    ("วิ่งหนี", "sprints forward urgently with quick strides"),
    ("วิ่งออกกำลังกาย", "jogs at a steady rhythmic pace"),
    ("วิ่ง", "runs forward with active arm swing"),
    ("หันมามองกล้อง", "turns the head toward the lens and makes direct eye contact"),
    ("มองตรงมาที่กล้อง", "looks directly into the camera lens"),
    ("มองกล้อง", "looks toward the camera lens"),
    ("สบตากล้อง", "meets the camera lens with direct eye contact"),
    ("ยิ้มอย่างอบอุ่น", "lets a warm genuine smile lift the cheeks"),
    ("ยิ้มอ่อนโยน", "offers a soft gentle smile"),
    ("ยิ้มบางๆ", "lets a subtle smile form at the corners of the mouth"),
    ("ยิ้ม", "smiles naturally"),
    ("หัวเราะ", "lets out a quiet laugh as the shoulders lift"),
    ("สีหน้าจริงจัง", "sets the jaw in a focused serious expression"),
    ("สีหน้าตกใจ", "widens the eyes in sudden surprise"),
    ("สีหน้าเศร้า", "lowers the gaze with a quiet somber expression"),
    ("ร้องไห้", "tears gather along the lower eyelids and trace down the cheek"),
    ("พยักหน้า", "gives a subtle nod"),
    ("ส่ายหน้า", "shakes the head once from side to side"),
    ("กะพริบตา", "blinks once"),
    ("ถอนหายใจ", "lets out a visible breath as the shoulders drop"),
    ("หายใจเข้าลึกๆ", "draws a deep breath as the chest rises"),
    ("พูดกับ", "steps up and turns toward"),
    ("คุยกับ", "turns to face"),
    ("ถาม", "turns and asks"),
    ("ตอบกลับ", "looks back and replies"),
    ("ตอบ", "replies"),
    ("จากนั้น", "then"),
    ("แล้วเดินไป", "then turns and walks over to"),
    ("แล้ว", "and then"),
    ("สแกนจ่ายเงิน", "raises a smartphone to scan payment at the counter"),
    ("จ่ายเงิน", "hands payment across the counter"),
    ("รับแก้ว", "reaches out, grasps the drink cup from the counter, and lifts it"),
    ("ยกแก้วกาแฟขึ้นดื่ม", "reaches for the ceramic coffee cup, lifts it to the lips, and takes a sip"),
    ("ยกแก้วขึ้นดื่ม", "lifts the cup to the lips and takes a sip"),
    ("ดื่มกาแฟ", "lifts a ceramic coffee cup and takes a small sip"),
    ("ดื่มน้ำ", "lifts a glass of water and takes a sip"),
    ("ถือโทรศัพท์", "holds a smartphone in hand"),
    ("ถือแก้ว", "holds a drink cup in hand"),
    ("ถือดาบ", "grips a steel sword handle firmly"),
    ("ถือปืน", "holds a firearm with both hands"),
    ("โบกมือทักทาย", "raises one hand in a friendly wave"),
    ("โบกมือ", "lifts a hand and waves"),
    ("เสยผม", "lifts fingers to tuck loose hair behind the ear"),
    ("ลมพัดผมปลิว", "a breeze lifts loose strands of hair across the cheek"),
    ("ลมพัดเบาๆ", "a light breeze stirs the hair and fabric"),
    ("นั่งอยู่บนเตียง", "sits on the edge of the mattress"),
    ("นอนอยู่บนเตียง", "lies resting on the bed"),
    ("นั่งเก้าอี้", "sits on a chair"),
    ("เก้าอี้ว่าง", "an empty chair"),
    ("เก้าอี้", "a chair"),
    ("นั่งรอ", "sits waiting"),
    ("นั่งลง", "lowers onto the seat with a natural weight shift"),
    ("นั่ง", "sits poised"),
    ("ลุกขึ้นยืน", "leans forward and rises to a standing posture"),
    ("ยืนอยู่", "stands"),
    ("ยืน", "stands"),
    # Locations & Environments
    ("ในร้านกาแฟ", "inside a sunlit cafe with wooden tables and an espresso counter"),
    ("ร้านกาแฟ", "a sunlit cafe with wooden tables and an espresso counter"),
    ("ในคาเฟ่", "inside a modern cafe with warm wood counters and daylight through glass windows"),
    ("คาเฟ่", "a modern cafe with warm wood counters and daylight through glass windows"),
    ("ในห้องนอน", "inside a lived-in bedroom with soft window light across linen bedding"),
    ("ห้องนอน", "a lived-in bedroom with linen bedding"),
    ("ในห้องนั่งเล่น", "inside a lived-in living room with a sofa and warm lamp light"),
    ("ห้องนั่งเล่น", "a lived-in living room"),
    ("ในห้องครัว", "inside a domestic kitchen with countertop utensils"),
    ("ห้องครัว", "a domestic kitchen"),
    ("ในห้องทำงาน", "inside a quiet workroom with a desk and bookshelves"),
    ("ห้องทำงาน", "a quiet workroom with a desk"),
    ("ในออฟฟิศ", "inside a glass-walled modern office"),
    ("ออฟฟิศ", "a glass-walled modern office"),
    ("ในสตูดิโอ", "inside a portrait studio"),
    ("สตูดิโอ", "a portrait studio"),
    ("บนถนนในเมือง", "along an urban city sidewalk with passing street reflections"),
    ("ถนนในเมือง", "an urban city street"),
    ("ในตรอกกลางคืน", "in a rain-wet narrow night alleyway lit by practical shop lamps"),
    ("ตรอกกลางคืน", "a rain-wet narrow night alleyway"),
    ("ริมถนน", "along a city sidewalk"),
    ("ในรถยนต์", "inside a car cabin with dashboard trim and window daylight"),
    ("ในรถ", "inside a car cabin"),
    ("ในสวนสาธารณะ", "along a tree-lined park walkway with dappled leaf shadows"),
    ("สวนสาธารณะ", "a tree-lined park walkway"),
    ("ริมชายหาด", "along wet coastal sand where shallow waves wash ashore"),
    ("ชายหาด", "a sandy ocean shoreline"),
    ("ริมทะเล", "along an open ocean shoreline"),
    ("ทะเล", "an open ocean coastline"),
    ("บนภูเขา", "on a rocky mountain ridge overlooking distant valleys"),
    ("ภูเขา", "a rocky mountain ridge"),
    ("ในป่าลึก", "deep inside a dense forest with filtered canopy light"),
    ("ป่าลึก", "a dense forest with filtered canopy light"),
    ("ในป่า", "along a forest trail among tall trees"),
    ("ป่า", "a lush forest"),
    ("ในวัดไทย", "in a traditional Thai temple courtyard with carved eaves"),
    ("วัดไทย", "a traditional Thai temple courtyard"),
    ("ในบ้านไม้ไทย", "inside a weathered traditional Thai teakwood house"),
    ("บ้านไม้ไทย", "a traditional Thai teakwood house"),
    ("ในบ้านไม้", "inside a timber-walled wooden house"),
    ("บ้านไม้", "a timber-walled wooden house"),
    ("บนระเบียง", "out on an open balcony"),
    ("ระเบียง", "an open balcony"),
    # Lighting, Time & Weather (§5.3 concrete physical light)
    ("แสงแดดยามเช้า", "low-angle morning sunlight casting soft shadows"),
    ("ตอนเช้า", "in crisp morning daylight"),
    ("กลางวัน", "under diffused midday daylight"),
    ("แสงธรรมชาติ", "soft diffused natural window daylight"),
    ("แสงเย็นยามอาทิตย์ตก", "warm low-angle late-afternoon sunlight"),
    ("พระอาทิตย์ตก", "under amber dusk sky light"),
    ("ตอนกลางคืน", "at night lit by practical lamps against dark sky"),
    ("กลางคืน", "at night under practical tungsten and street lamps"),
    ("แสงไฟนีออน", "colored neon storefront light reflecting on damp surfaces"),
    ("แสงเทียน", "flickering warm flame light from candles"),
    ("แสงสลัว", "dim low-key tungsten practical light"),
    ("ฝนตกหนัก", "heavy rain streaking down onto wet pavement"),
    ("ฝนตก", "steady rain falling onto wet ground"),
    ("หลังฝนตก", "wet pavement reflecting light after rain"),
    ("หมอกบางๆ", "thin ground mist drifting across the air"),
    # Wardrobe & Appearance
    ("เสื้อยืดสีขาว", "a plain white cotton t-shirt"),
    ("เสื้อยืดสีดำ", "a matte black cotton t-shirt"),
    ("เสื้อเชิ้ต", "a crisp button-down shirt"),
    ("ชุดสูท", "a tailored dark suit"),
    ("ชุดเดรส", "a woven fabric dress"),
    ("ชุดออกกำลังกาย", "fitted athletic sportswear"),
    ("ชุดไทย", "traditional woven Thai silk attire"),
    ("ผมยาว", "with long dark hair"),
    ("ผมสั้น", "with short neat hair"),
    # Visual style (§5.1, §9)
    ("สมจริงมาก", "Live-action 35mm cinema"),
    ("สมจริง", "Live-action cinematic"),
    ("ภาพยนตร์", "Live-action anamorphic cinema"),
    ("อนิเมะ", "2D cel-shaded Japanese animation"),
    ("การ์ตูน 3 มิติ", "Stylized 3D animation"),
]

SORTED_CAMERA_CUES = sorted(CAMERA_CUES, key=lambda kv: len(kv[0]), reverse=True)
SORTED_PHRASES = sorted(PHRASEBOOK, key=lambda kv: len(kv[0]), reverse=True)

# Continuous ambience floor ONLY (§10: never speech, never music, never "no background noise" / "clean audio")
AMBIENCE_FLOOR_CUES: list[tuple[str, str]] = [
    ("ฝน", "Steady rain pattering against wet pavement and nearby eaves, accompanied by damp outdoor air tone"),
    ("กาแฟ", "Low indoor cafe room tone, faint espresso machine steam hiss in the distance, and soft air conditioning hum"),
    ("คาเฟ่", "Low indoor cafe room tone, distant muffled counter activity, and soft ventilation hum"),
    ("วิ่ง", "Open outdoor air tone, distant street hum, and rhythmic wind brush"),
    ("เดิน", "Natural ambient room and air tone with faint distant environmental hum"),
    ("รถ", "Low continuous car cabin road hum and gentle air vent flow"),
    ("ทะเล", "Continuous ocean surf washing over wet sand and steady coastal breeze"),
    ("ชายหาด", "Continuous gentle wave wash along the shore and open sea breeze"),
    ("ป่า", "Continuous wind rustling through tree canopy leaves and distant forest birds"),
    ("ลม", "Steady natural wind moving across open air and foliage"),
    ("วัด", "Quiet open courtyard air tone with faint breeze and distant temple wind chimes"),
    ("ห้อง", "Quiet residential room tone with a faint air-conditioner hum and soft fabric movement"),
]

TALKING_CUE_RE = re.compile(
    r"(พูดกับ[^\"“\n]{0,35}?ว่า|พูดว่า|บอกว่า|ถามว่า|ตอบกลับว่า|ตอบว่า|กระซิบว่า|ตะโกนว่า|ทักว่า|ร้องเพลงว่า)",
    flags=re.IGNORECASE,
)


def _clean_thai_dialogue(line: str) -> str:
    # Reproduce user's words accurately (§7 line 198), only stripping outer quote wrappers
    cleaned = line.strip().strip("\"'“”‘’")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def _speech_gender_hint(speech: str, context: str = "") -> str:
    if re.search(r"(ครับ|คับ|ผม\b)", speech) or any(w in context for w in ("ชาย", "หนุ่ม", "พ่อ", "ลุง", "ตา", "เคน")):
        return "M"
    if re.search(r"(ค่ะ|คะ|นะคะ|จ้ะ|จ๊ะ|หนู\b|ดิฉัน)", speech) or any(
        w in context for w in ("หญิง", "สาว", "พนักงานสาว", "แม่", "ยาย", "แก้ว")
    ):
        return "F"
    return ""


def _strip_duration_directives(text: str, default_dur: int) -> tuple[str, int]:
    """
    Parses optional inline Thai duration mentions like 'ความยาว 15 วินาที' or '8 วินาที' and strips
    shot-count meta directives like 'จำนวน 2 ช็อต' / '2 ช็อต', returning (cleaned_text, effective_duration_s).
    """
    dur = default_dur
    m = re.search(r"(?:ความยาว\s*)?(\d{1,2})\s*(?:วินาที|วิ\b)", text, flags=re.IGNORECASE)
    if m:
        val = int(m.group(1))
        if 2 <= val <= 60:
            dur = val
        text = text[: m.start()] + " " + text[m.end() :]
    text = re.sub(r"(?:จำนวน\s*)?\d{1,2}\s*ช็อต", " ", text, flags=re.IGNORECASE)
    return re.sub(r"\s{2,}", " ", text).strip(), dur


def _extract_named_ref_entities(raw_text: str) -> tuple[str, dict[int, dict]]:
    """
    Detects patterns like:
      - `เคน(ref1)` / `เคน (รูป 1)` / `พนักงานชื่อแก้ว(ref2)` / `คาเฟ่(ref3)`
    Replaces every subsequent occurrence of those Thai proper names (`เคน`, `แก้ว`) with `<Subject K>`
    so multi-character Thai stories map cleanly without dropping Thai proper names!
    """
    entities: dict[int, dict] = {}
    working = raw_text

    # Pattern A: `(พนักงาน|หญิงสาว|ชายหนุ่ม)?ชื่อ<Name>\s*\((?:ref|รูป|ภาพ|เรฟ)\s*(\d+)\)`
    pat_named_role = re.compile(
        r"(พนักงานสาว|พนักงานชาย|พนักงาน|บาริสต้า|หญิงสาว|ชายหนุ่ม|ผู้หญิง|ผู้ชาย|ลูกค้า)?\s*ชื่อ\s*([\u0E00-\u0E7FA-Za-z]{2,20})\s*\(\s*(?:ref|รูปที่|รูป|ภาพที่|ภาพ|เรฟ)\s*(\d+)\s*\)",
        flags=re.IGNORECASE,
    )

    def _repl_named_role(m: re.Match) -> str:
        role_th = (m.group(1) or "").strip()
        name_th = m.group(2).strip()
        idx = int(m.group(3))
        gender = "F" if any(k in (role_th + name_th) for k in ("สาว", "หญิง", "แก้ว")) else ("M" if any(k in (role_th + name_th) for k in ("ชาย", "หนุ่ม", "เคน")) else "")
        kind = "person"
        entities[idx] = {"name": name_th, "role_th": role_th, "kind": kind, "gender": gender}
        return f" __SUBJ_{idx}__ "

    working = pat_named_role.sub(_repl_named_role, working)

    # Pattern B: `<Word>\s*\((?:ref|รูป|ภาพ|เรฟ)\s*(\d+)\)`
    pat_direct = re.compile(
        r"([\u0E00-\u0E7FA-Za-z]{2,24})\s*\(\s*(?:ref|รูปที่|รูป|ภาพที่|ภาพ|เรฟ)\s*(\d+)\s*\)",
        flags=re.IGNORECASE,
    )

    place_keywords = ("คาเฟ่", "ร้าน", "ห้อง", "บ้าน", "ถนน", "ป่า", "ทะเล", "ชายหาด", "วัด", "ออฟฟิศ", "สตูดิโอ", "สวน", "ฉาก")

    def _repl_direct(m: re.Match) -> str:
        token = m.group(1).strip()
        prefix_keep = ""
        prep_en = ""
        core = token
        for v_th, p_en in (
            ("เดินเข้าไปใน", "pushes open the door and walks inside "),
            ("วิ่งเข้าไปใน", "runs inside "),
            ("เข้าไปใน", "enters inside "),
            ("เดินอยู่ใน", "walks inside "),
            ("นั่งอยู่ใน", "sits inside "),
            ("ยืนอยู่ใน", "stands inside "),
            ("เดินใน", "walks inside "),
            ("วิ่งใน", "runs inside "),
            ("นั่งใน", "sits inside "),
            ("ยืนใน", "stands inside "),
            ("นอนใน", "lies resting inside "),
            ("อยู่ใน", "inside "),
        ):
            idx_pos = core.find(v_th)
            if idx_pos >= 0 and len(core) > idx_pos + len(v_th):
                prefix_keep = core[:idx_pos]
                prep_en = p_en
                core = core[idx_pos + len(v_th) :]
                break
        if not prep_en:
            for p_th, p_en in (("ใน", "inside "), ("ที่", "at "), ("กับ", "to ")):
                if core.startswith(p_th) and len(core) > len(p_th) + 1:
                    prep_en = p_en
                    core = core[len(p_th) :]
                    break
        idx = int(m.group(2))
        is_place = any(pk in core for pk in place_keywords)
        gender = ""
        if not is_place:
            if any(k in core for k in ("สาว", "หญิง", "แก้ว", "แม่", "ยาย")):
                gender = "F"
            elif any(k in core for k in ("ชาย", "หนุ่ม", "เคน", "พ่อ", "ตา")):
                gender = "M"
        if idx not in entities:
            entities[idx] = {
                "name": core,
                "role_th": core,
                "kind": "place" if is_place else "person",
                "gender": gender,
            }
        return f" {prefix_keep} {prep_en}__SUBJ_{idx}__ "

    working = pat_direct.sub(_repl_direct, working)

    # Replace subsequent occurrences of discovered person proper names (outside quotes!) with `__SUBJ_K__`
    # Protect quoted strings temporarily so names spoken inside quotes remain untouched!
    quote_stash: list[str] = []

    def _stash_q(qm: re.Match) -> str:
        q_idx = len(quote_stash)
        quote_stash.append(qm.group(0))
        return f"__QSTASH_{q_idx}__"

    working = re.sub(r"<d>.*?</d>|[\"“][^\"”]+[\"”]", _stash_q, working, flags=re.DOTALL)

    for idx, info in sorted(entities.items(), key=lambda kv: len(kv[1]["name"]), reverse=True):
        nm = info["name"]
        if info["kind"] == "person" and len(nm) >= 2 and nm not in ("หญิงสาว", "ชายหนุ่ม", "ผู้หญิง", "ผู้ชาย", "พนักงาน", "ลูกค้า"):
            working = working.replace(nm, f" __SUBJ_{idx}__ ")

    for q_idx, orig_q in enumerate(quote_stash):
        working = working.replace(f"__QSTASH_{q_idx}__", orig_q)

    return working, entities


def extract_dialogues(raw_text: str) -> tuple[str, list[dict]]:
    """
    Extracts spoken dialogue in strict left-to-right chronological order (§7: dialogue only when requested;
    each line appears ONLY ONCE inside <d>[TH] ...</d>).
    """
    dialogues: list[dict] = []

    def _store(speech: str, cue_before: str = "", verb_hint: str = "says") -> str:
        clean_sp = _clean_thai_dialogue(speech)
        if not clean_sp:
            return ""
        lang = "TH" if THAI_CHAR_RE.search(clean_sp) else "EN"
        ph = f"__DLG_{len(dialogues)}__"
        dialogues.append(
            {
                "ph": ph,
                "lang": lang,
                "speech": clean_sp,
                "cue": cue_before,
                "verb": verb_hint,
            }
        )
        return f" {ph} "

    combined_re = re.compile(
        r"<d>\s*(?:\[([^\]]+)\])?\s*(.*?)\s*</d>"
        r"|(พูดกับ[^\"“\n]{1,40}?ว่า|พูดว่า|บอกว่า|ถามว่า|ตอบกลับว่า|ตอบว่า|กระซิบว่า|ตะโกนว่า|ร้องเพลงว่า)?\s*[\"“]([^\"”]{1,260})[\"”]",
        flags=re.DOTALL | re.IGNORECASE,
    )

    def _repl_combined(m: re.Match) -> str:
        start = max(0, m.start() - 48)
        ctx_before = raw_text[start : m.start()]
        if m.group(2) is not None:
            return _store(m.group(2), ctx_before, "says")
        cue = (m.group(3) or "").strip()
        verb = "sings" if "ร้องเพลง" in cue else ("asks" if "ถาม" in cue else ("replies" if "ตอบ" in cue else "says"))
        # Preserve `พูดกับ __SUBJ_2__ ว่า` target listener!
        listener_prefix = ""
        m_to = re.search(r"พูดกับ\s*(__SUBJ_\d+__|[^\s\"“]+?)\s*ว่า$", cue)
        if m_to:
            listener_prefix = f" turns toward {m_to.group(1)} and "
        return listener_prefix + _store(m.group(4) or "", ctx_before + " " + cue, verb)

    working = combined_re.sub(_repl_combined, raw_text)

    # Fallback only when zero quoted/<d> dialogues were found AND user explicitly wrote a talking cue
    if not dialogues and TALKING_CUE_RE.search(working):
        working = re.sub(
            r"(พูดว่า|บอกว่า|ถามว่า|ตอบว่า|กระซิบว่า|ร้องเพลงว่า)\s+([^\n.,;|]{2,140})",
            lambda m: " " + _store(m.group(2), raw_text[: m.start()] + " " + m.group(1), "sings" if "ร้องเพลง" in m.group(1) else "says"),
            working,
        )

    return working, dialogues


def infer_ambience_floor(raw_thai: str, music_requested: bool = False) -> tuple[str, str]:
    """
    §10 SOUND (SEED AUDIO 1.0):
    - overall_soundscape = continuous ambience floor only. Never speech, lyrics, or "clean audio / no background noise".
    - non_diegetic_music = N/A unless user explicitly asked for background music/score.
    """
    amb_picks: list[str] = []
    for kw, desc in AMBIENCE_FLOOR_CUES:
        if kw in raw_thai and desc not in amb_picks:
            amb_picks.append(desc)
    if not amb_picks:
        amb_picks.append("Quiet natural room tone with subtle air movement and faint fabric rustle")

    soundscape = ". ".join(amb_picks[:2]).rstrip(".") + "."

    music = "N/A"
    if music_requested or any(k in raw_thai for k in ("เพลงประกอบ", "ดนตรีประกอบ", "เพลงบรรเลง", "ใส่ดนตรี", "ดนตรีคลอ", "ใส่เพลง", "ดนตรีสบาย")):
        music = "Low understated acoustic instrumental bed with gentle piano and warm strings at a slow steady tempo, sitting softly beneath the room tone."
    return soundscape, music


def _extract_camera_sentence(thai_seg: str, has_travel_motion: bool) -> tuple[str, str]:
    """
    §8 CAMERA: Every shot gets one clean camera sentence before any dialogue line.
    - Explicit camera term in Thai -> mapped to the 4 legal phrases (zero adverbs).
    - Otherwise -> static shot, or gentle tracking truck if subject walks/runs.
    """
    cleaned = thai_seg
    for th_cam, en_cam in SORTED_CAMERA_CUES:
        if th_cam in cleaned:
            cleaned = cleaned.replace(th_cam, " ", 1)
            return cleaned, en_cam
    if has_travel_motion:
        return cleaned, "The camera trucks with small amplitude at slow speed to keep the subject in frame."
    return cleaned, "The camera holds a static shot."


def _split_into_narrative_shots(working_text: str, duration_s: int, allow_cuts: bool) -> list[str]:
    """
    §6 PACING & SHOTS:
    - FL2VA or clips <= 6s: [Shot 1] alone.
    - Clips > 6s (e.g. 8s-15s): if user wrote explicit Shot markers, honor them; otherwise if multiple dialogue turns
      or distinct sequential clauses exist, break cleanly into 2-4 shots so pacing breathes naturally.
    """
    explicit = [
        s.strip()
        for s in re.split(r"(?:\n\s*\n|(?:^|\s)(?:ช็อตที่|ช็อต|Shot)\s*\d+\s*[:.-]?)", working_text, flags=re.IGNORECASE)
        if s and s.strip()
    ]
    if not allow_cuts or duration_s <= 6:
        return [" ".join(explicit)] if explicit else [working_text]
    if len(explicit) >= 2:
        return explicit[:5]

    # Auto-split a single long paragraph around dialogue placeholders (`__DLG_k__`) and trailing post-dialogue action
    one = explicit[0] if explicit else working_text
    if "__DLG_" in one:
        parts: list[str] = []
        tokens = re.split(r"(__DLG_\d+__)", one)
        # Group each pre-context + its `__DLG_k__` into a shot beat, and any substantial trailing action into a closing shot
        cur = ""
        for tok in tokens:
            if re.match(r"^__DLG_\d+__$", tok):
                cur = (cur + " " + tok).strip()
                parts.append(cur)
                cur = ""
            else:
                cur = (cur + " " + tok).strip()
        if cur:
            # Only make trailing text its own shot if it has meaningful action words (not just 1-2 leftover particles)
            if len(re.sub(r"\s+", "", cur)) >= 6:
                parts.append(cur)
            elif parts:
                parts[-1] = (parts[-1] + " " + cur).strip()
        if len(parts) >= 2:
            return parts[:5]

    # Non-dialogue long clip: split on `จากนั้น` / `ต่อมา` / `เลยเข้าไป` if present
    seq_parts = [p.strip() for p in re.split(r"(?:จากนั้น|ต่อมา|สักพัก|(?=เลยเข้าไป))", one) if p and p.strip()]
    if len(seq_parts) >= 2:
        return seq_parts[:4]
    return [one]


def _render_Anchor_Label(subj_idx: int, mode: str) -> str:
    if mode == "ref2va":
        return f"<Subject {subj_idx}>"
    if mode == "fl2va":
        return f"Picture {subj_idx}"
    return f"<Picture {subj_idx}>"


def compile_thai_to_h3(payload: dict) -> dict:
    raw_input = (payload.get("prompt") or "").strip()
    if not raw_input:
        return {"ok": False, "error": "กรุณาพิมพ์คำอธิบายฉากภาษาไทยในช่อง Prompt ก่อนกดแปลงครับ"}

    skill_spec = load_active_skill_spec()
    skill_dir_str = skill_spec["skill_dir"]
    th_tag = str(skill_spec["th_tag"])

    num_auds = int(payload.get("num_auds") or 0)

    # Avoid double-wrapping an already compiled H3 prompt (still bind <Audio 1..N> if newly attached)
    if (
        "subject_definitions:" in raw_input
        or "integrated_multimodal_description:" in raw_input
        or raw_input.startswith("How the reference pictures align with the target video")
        or raw_input.startswith("For the target video, at 0.00 seconds into the target video")
    ):
        patched, mod = ensure_audio_ref_bindings(raw_input, num_auds)
        return {"ok": True, "prompt": patched, "already_formatted": not mod, "skill_dir": skill_dir_str}

    tab = (payload.get("tab") or "ref2va").strip()
    image_engine = str(payload.get("image_engine") or "").strip().lower()
    ckpt_low = str(payload.get("checkpoint") or "").strip().lower()
    snapback_on = bool(payload.get("snapback", True))
    is_ideogram = tab == "image" and (image_engine == "ideogram" or "ideogram" in ckpt_low)
    remake_mode = (bool(payload.get("remake_mode")) or ("viggle" in ckpt_low)) and tab != "image"
    is_viggle_edit = remake_mode and ("edit" in ckpt_low)
    num_pics = int(payload.get("num_pics") or 0)
    num_vids = int(payload.get("num_vids") or 0)
    num_refmods = int(payload.get("num_refmods") or 0)
    has_first = bool(payload.get("has_first"))
    has_last = bool(payload.get("has_last"))
    ui_duration_s = max(3, int(payload.get("duration_s") or 15))

    cleaned_input, duration_s = _strip_duration_directives(raw_input, ui_duration_s)

    # In Still Image mode (especially Ideogram 4.6), quoted text ("KHUMSUB CAFE", 'OPEN') is visible typography/signage, NOT spoken <d> dialogue!
    preserved_signs: dict[str, str] = {}
    if tab == "image":
        def _capture_sign_quote(qm: re.Match) -> str:
            txt = (qm.group(1) or qm.group(2) or "").strip()
            if not txt:
                return qm.group(0)
            idx_s = len(preserved_signs) + 1
            tok = f"__SIGNTXT_{idx_s}__"
            preserved_signs[tok] = txt
            return f' text reading {tok} '

        cleaned_input = re.sub(
            r'(?:คำว่า|ข้อความว่า|เขียนว่า|อ่านว่า|ป้ายชื่อ|ป้ายไฟ|ป้าย)?\s*(?:"([^"\n]{1,120})"|“([^”\n]{1,120})”)',
            _capture_sign_quote,
            cleaned_input,
        )

    working_with_entities, entities = _extract_named_ref_entities(cleaned_input)

    # Also detect inline `รูป 1` / `ภาพ 2` / `ref1` mentions
    max_mentioned_pic = max(
        [0, *entities.keys()]
        + [int(x) for x in re.findall(r"(?:ref|รูปที่|รูป|ภาพที่|ภาพ|เรฟ)\s*([1-9])", cleaned_input, flags=re.IGNORECASE)]
    )
    eff_pics = max(num_pics, max_mentioned_pic)

    # §2 MODE ROUTER
    if tab == "image":
        active_mode = "image"
    elif tab == "t2v":
        if has_first and has_last:
            active_mode = "fl2va"
        elif has_first:
            active_mode = "i2va"
        elif has_last:
            active_mode = "l2va"
        else:
            active_mode = "t2va"
    else:
        # Ref2VA tab: if user attached refs / videos / audios / refmods / named (ref1), use Ref2VA 6-section;
        # if zero references at all, route cleanly to T2VA (§2: 0 attachments -> T2VA)!
        if eff_pics > 0 or num_vids > 0 or num_auds > 0 or num_refmods > 0:
            active_mode = "ref2va"
        else:
            active_mode = "t2va"

    # Extract ALL dialogues once across the entire clip so speaker IDs (S1), (S2) stay 100% stable across shots (§7 line 210)
    if tab == "image":
        text_no_dlg, all_dialogues = working_with_entities, []
    else:
        text_no_dlg, all_dialogues = extract_dialogues(working_with_entities)

    # Assign stable (S1), (S2)... in order of first vocal event, linking to __SUBJ_K__ when known
    speaker_for_subj: dict[int, int] = {}
    subj_for_speaker: dict[int, int] = {}
    next_spk_num = 1
    first_gender = _speech_gender_hint(all_dialogues[0]["speech"], all_dialogues[0]["cue"]) if all_dialogues else ""

    for d_idx, dlg in enumerate(all_dialogues):
        cue = dlg["cue"]
        # Find the closest non-place `__SUBJ_K__` before the quote (excluding `พูดกับ __SUBJ_M__ ว่า` listener!)
        cue_without_listener = re.sub(r"พูดกับ\s*__SUBJ_\d+__\s*ว่า", "", cue)
        subj_hits = [
            int(x)
            for x in re.findall(r"__SUBJ_(\d+)__", cue_without_listener)
            if entities.get(int(x), {}).get("kind") != "place"
        ]
        if not subj_hits:
            pic_hits = [
                int(x)
                for x in re.findall(
                    r"(?:รูปที่|รูป|ภาพที่|ภาพ|เสียงที่|เสียง|คนที่|ตัวละครที่)\s*([1-9])",
                    cue_without_listener,
                    flags=re.IGNORECASE,
                )
            ]
            if pic_hits:
                subj_hits = [pic_hits[-1]]

        assigned_subj = subj_hits[-1] if subj_hits else 0
        g = _speech_gender_hint(dlg["speech"], cue_without_listener)

        if assigned_subj > 0:
            if assigned_subj not in speaker_for_subj:
                speaker_for_subj[assigned_subj] = next_spk_num
                subj_for_speaker[next_spk_num] = assigned_subj
                next_spk_num += 1
            spk_id = speaker_for_subj[assigned_subj]
        else:
            if d_idx == 0:
                spk_id = 1
                next_spk_num = max(next_spk_num, 2)
            elif first_gender and g and g != first_gender:
                spk_id = 2
                next_spk_num = max(next_spk_num, 3)
            elif "ตอบ" in cue:
                spk_id = 2
                next_spk_num = max(next_spk_num, 3)
            else:
                spk_id = 1
            if eff_pics >= spk_id and spk_id not in subj_for_speaker:
                subj_for_speaker[spk_id] = spk_id
                speaker_for_subj[spk_id] = spk_id

        dlg["spk_id"] = spk_id
        dlg["subj_idx"] = assigned_subj or subj_for_speaker.get(spk_id, 1 if eff_pics >= 1 else 0)
        dlg["gender"] = g or (entities.get(dlg["subj_idx"], {}).get("gender", ""))

    # Determine visual style opening (§5.1, §9: style always stated at start of [Shot 1])
    style_lead = "Live-action cinematic"
    if "อนิเมะ" in raw_input:
        style_lead = "2D cel-shaded Japanese animation"
    elif "การ์ตูน 3 มิติ" in raw_input:
        style_lead = "Stylized 3D animation"

    # Split into shots per §6
    user_asked_cuts = bool(re.search(r"(?:ช็อตที่|ช็อต|Shot)\s*\d+", raw_input, flags=re.IGNORECASE))
    allow_cuts = (active_mode not in {"fl2va", "l2va", "image"}) or user_asked_cuts
    raw_shot_segments = _split_into_narrative_shots(text_no_dlg, duration_s, allow_cuts=allow_cuts)

    dlg_by_ph = {d["ph"]: d for d in all_dialogues}

    def _translate_segment(seg_th: str, shot_idx: int) -> tuple[str, str]:
        has_travel = any(w in seg_th for w in ("เดิน", "วิ่ง", "ขี่", "ขับ"))
        seg_wo_cam, cam_sentence = _extract_camera_sentence(seg_th, has_travel)

        out = seg_wo_cam
        # Replace Thai ref mentions
        if active_mode == "ref2va":
            out = re.sub(r"(?:ref|รูปที่|รูป|ภาพที่|ภาพ|เรฟ)\s*(\d+)", r"<Subject \1>", out, flags=re.IGNORECASE)
        elif active_mode == "fl2va":
            out = re.sub(r"(?:ref|รูปที่|รูป|ภาพที่|ภาพ|เรฟ)\s*(\d+)", r"Picture \1", out, flags=re.IGNORECASE)
        elif active_mode == "image" and is_ideogram:
            out = re.sub(r"(?:ref|รูปที่|รูป|ภาพที่|ภาพ|เรฟ)\s*(\d+)", r"the reference image", out, flags=re.IGNORECASE)
        else:
            out = re.sub(r"(?:ref|รูปที่|รูป|ภาพที่|ภาพ|เรฟ)\s*(\d+)", r"<Picture \1>", out, flags=re.IGNORECASE)

        out = re.sub(r"(?:คลิปที่|คลิป|วิดีโอที่|วิดีโอ)\s*(\d+)", r"<Video \1>", out)
        out = re.sub(r"(?:เสียงที่|เสียง)\s*(\d+)", r"<Audio \1>", out)

        # Resolve `__SUBJ_K__` placeholders according to mode (§5.1 referring phrase vs §4.4 `<Subject K>`)
        def _repl_subj_token(sm: re.Match) -> str:
            k = int(sm.group(1))
            ent = entities.get(k, {})
            if active_mode == "ref2va":
                return f"<Subject {k}>"
            if active_mode == "fl2va":
                noun = "woman" if ent.get("gender") == "F" else ("man" if ent.get("gender") == "M" else "person")
                return f"the {noun} shown in Picture 1, exactly as they appear there," if shot_idx == 0 and k == 1 else f"the {noun} from Picture 1"
            if active_mode == "image" and is_ideogram:
                noun = "woman" if ent.get("gender") == "F" else ("man" if ent.get("gender") == "M" else "subject")
                return f"the {noun} in the reference image"
            if active_mode in {"i2va", "image"}:
                noun = "woman" if ent.get("gender") == "F" else ("man" if ent.get("gender") == "M" else "person")
                return f"the {noun} shown in <Picture 1>, exactly as they appear there," if shot_idx == 0 and k == 1 else f"the {noun} from <Picture 1>"
            return "the main character"

        out = re.sub(r"__SUBJ_(\d+)__", _repl_subj_token, out)

        for th_p, en_p in SORTED_PHRASES:
            if th_p in out:
                out = out.replace(th_p, f" {en_p} ")

        # Remove remaining non-dialogue Thai filler particles
        out = THAI_CHAR_RE.sub(" ", out)
        out = re.sub(r"\(\s*\)", " ", out)
        out = re.sub(r"\s+([,.;:])", r"\1", out)
        out = re.sub(r"\s{2,}", " ", out).strip(" ,;-")

        # Restore dialogue placeholders in this shot following §7 line 202:
        # `camera sentence -> speaker + jaw/lip movement + voice + native Thai accent (Sx) says: <d>[TH] ...</d> Mouth closes.`
        for ph, dlg in dlg_by_ph.items():
            if ph not in out:
                continue
            spk_num = dlg["spk_id"]
            s_idx = dlg["subj_idx"]
            g = dlg["gender"]
            poss = "her" if g == "F" else ("his" if g == "M" else "their")
            pron_cap = "She" if g == "F" else ("He" if g == "M" else "The speaker")

            if active_mode == "ref2va" and s_idx >= 1:
                spk_noun = f"<Subject {s_idx}>"
            elif g == "F":
                spk_noun = "the young woman"
            elif g == "M":
                spk_noun = "the young man"
            else:
                spk_noun = "the speaker"

            voice_ref_clause = (
                f"in the vocal timbre and cadence of <Audio {spk_num}> "
                if (active_mode == "ref2va" and spk_num <= num_auds)
                else (
                    "with a warm clear voice " if g == "F" else ("with a steady natural voice " if g == "M" else "with a clear natural voice ")
                )
            )
            accent_clause = (
                f"and a clear native Thai accent (S{spk_num}) {dlg['verb']}: <d>[{th_tag}] {dlg['speech']}</d>"
                if dlg["lang"] == "TH"
                else f"(S{spk_num}) {dlg['verb']}: <d>[EN] {dlg['speech']}</d>"
            )
            closing_clause = f"{pron_cap} closes {poss} lips naturally."
            dlg_prose = (
                f", {poss} jaw and lips moving clearly through every word, {spk_noun} "
                f"{voice_ref_clause}{accent_clause} {closing_clause}"
            )
            # Avoid stuttering `<Subject 1> ... <Subject 1>` right before `her/his jaw`
            out = re.sub(rf"{re.escape(spk_noun)}\s*{re.escape(ph)}", ph, out)
            out = out.replace(ph, dlg_prose)

        out = re.sub(r"\s+,", ",", out)
        out = re.sub(r"^,\s*", "", out)
        out = re.sub(r"\band\s*,", "and,", out)
        out = re.sub(r"\s{2,}", " ", out).strip(" ,;")
        if not out:
            out = "Moves subtly with natural breathing in the space."
        else:
            if out[0].islower():
                out = out[0].upper() + out[1:]
            if not out.endswith((".", "!", "?")):
                out += "."
        return cam_sentence, out

    compiled_pairs = [_translate_segment(seg, idx) for idx, seg in enumerate(raw_shot_segments)]
    soundscape, music = infer_ambience_floor(raw_input)

    # -----------------------------------------------------------------------
    # 1. IMAGE STILL MODE (Ideogram 4.6 vs MiniMax H3-Image)
    # -----------------------------------------------------------------------
    if active_mode == "image":
        body = " ".join(action for _, action in compiled_pairs)
        body = re.sub(r"<d>.*?</d>", "", body).strip()
        for tok, orig_sign in preserved_signs.items():
            body = body.replace(tok, f'"{orig_sign}"')
            body = body.replace(tok.lower(), f'"{orig_sign}"')
        has_typography = bool(preserved_signs) or any(
            kw in raw_input for kw in ("ป้าย", "ตัวอักษร", "ตัวหนังสือ", "ข้อความ", "โลโก้", "ชื่อร้าน")
        )
        if is_ideogram:
            if eff_pics >= 1:
                anchor = (
                    "Using the provided reference image while preserving the original subject identity, pose, lighting, and untouched background intact, "
                    if snapback_on
                    else "Featuring the exact subject from the reference image, "
                )
            else:
                anchor = ""
            tail = (
                "Crisp accurate typography with no extra unintended background lettering, natural flattering lighting, smooth skin texture, and clean 85mm optical clarity."
                if has_typography
                else "Soft flattering natural lighting, smooth realistic skin texture, natural hand anatomy, and crisp 85mm prime lens clarity."
            )
            img_prompt = f"{style_lead} editorial photograph. {anchor}{body} {tail}"
        else:
            anchor = "The subject shown in <Picture 1>, " if (eff_pics >= 1 or num_refmods >= 1) else ""
            tail = (
                "Natural physical lighting, crisp prime lens optical clarity, and clean accurate signage."
                if has_typography
                else "Natural physical lighting, crisp prime lens optical clarity, zero on-screen text or watermarks."
            )
            img_prompt = f"{style_lead} medium-format editorial still photograph. {anchor}{body} {tail}"
        return {"ok": True, "prompt": re.sub(r"\s{2,}", " ", img_prompt).strip(), "skill_dir": skill_dir_str}

    def _inject_referring_anchor(sentence_no_dot: str, pic_token: str) -> str:
        m_lead = re.match(
            r"^(The (?:young woman|woman|young man|man|young girl|young boy|elderly man|elderly woman|cat|dog|fashion model|warrior|Buddhist monk in saffron robes))\b(.*)$",
            sentence_no_dot,
            flags=re.IGNORECASE,
        )
        if m_lead:
            lead_np = m_lead.group(1)
            rest = m_lead.group(2)
            low_np = lead_np.lower()
            pron = "she" if ("woman" in low_np or "girl" in low_np) else ("he" if ("man" in low_np or "boy" in low_np or "monk" in low_np) else "it")
            verb_app = "appears"
            return f"{lead_np[0].upper() + lead_np[1:]} shown in {pic_token}, exactly as {pron} {verb_app} there,{rest}"
        lowered = sentence_no_dot[0].lower() + sentence_no_dot[1:] if len(sentence_no_dot) > 1 else sentence_no_dot
        return f"The subject shown in {pic_token}, exactly as shown there, {lowered}"

    # -----------------------------------------------------------------------
    # 2. FL2VA MODE (§4 & §5.2 — exact alignment line, single paragraph, journey to Picture 2)
    # -----------------------------------------------------------------------
    if active_mode == "fl2va":
        n_shots = len(compiled_pairs)
        end_shot_lbl = f"Shot {n_shots}"
        align_line = str(skill_spec["fl2va_align_tpl"]).format(
            end_shot=end_shot_lbl,
            dur_2f=f"{float(duration_s):.2f}",
        )
        shot_chunks: list[str] = []
        for i, (cam_s, act_s) in enumerate(compiled_pairs):
            is_last = i == n_shots - 1
            act_clean = act_s.rstrip(".")
            if i == 0 and "Picture 1" not in act_clean:
                act_clean = _inject_referring_anchor(act_clean, "Picture 1")
            if is_last and "Picture 2" not in act_clean:
                act_clean += ", progressively narrowing the remaining motion until settling into the pose and framing shown in Picture 2"
            act_clean += "."
            if i == 0:
                shot_chunks.append(f"[Shot 1] {style_lead} framing. {cam_s} {act_clean}")
            else:
                t_cut = round((duration_s * i) / n_shots, 1)
                mm, ss = int(t_cut // 60), t_cut - int(t_cut // 60) * 60
                shot_chunks.append(f"[Shot {i+1}] At {mm:02d}:{ss:06.3f}, the camera cuts to a new angle. {cam_s} {act_clean}")

        imd_one_paragraph = re.sub(r"\s+", " ", " ".join(shot_chunks)).strip()
        final_fl2va = (
            f"{align_line}\n\n"
            f"integrated_multimodal_description: {imd_one_paragraph}\n\n"
            f"overall_soundscape: {soundscape}\n\n"
            f"non_diegetic_music: {music}"
        )
        return {"ok": True, "prompt": final_fl2va, "skill_dir": skill_dir_str}

    # -----------------------------------------------------------------------
    # 3. I2VA & L2VA MODES (§4 & §5.1 — referring anchor, ZERO keeps/preserves walls)
    # -----------------------------------------------------------------------
    if active_mode in {"i2va", "l2va"}:
        n_shots = len(compiled_pairs)
        if active_mode == "i2va":
            align_line = str(skill_spec["i2va_align_line"])
        else:
            align_line = str(skill_spec["l2va_align_tpl"]).format(
                end_shot=f"Shot {n_shots}",
                dur_2f=f"{float(duration_s):.2f}",
            )

        shot_chunks = []
        for i, (cam_s, act_s) in enumerate(compiled_pairs):
            act_clean = act_s.rstrip(".")
            if active_mode == "i2va" and i == 0 and "<Picture 1>" not in act_clean:
                act_clean = _inject_referring_anchor(act_clean, "<Picture 1>")
            if active_mode == "l2va" and i == n_shots - 1 and "<Picture 1>" not in act_clean:
                act_clean += ", gradually converging to settle into the exact arrangement, camera angle and composition shown in <Picture 1>"
            act_clean += "."
            if i == 0:
                shot_chunks.append(f"[Shot 1] {style_lead} framing. {cam_s} {act_clean}")
            else:
                t_cut = round((duration_s * i) / n_shots, 1)
                mm, ss = int(t_cut // 60), t_cut - int(t_cut // 60) * 60
                cut_size = "medium close-up three-quarter shot" if i % 2 == 1 else "medium wide shot"
                shot_chunks.append(f"[Shot {i+1}] At {mm:02d}:{ss:06.3f}, the camera cuts to a {cut_size}. {cam_s} {act_clean}")

        imd_one_paragraph = re.sub(r"\s+", " ", " ".join(shot_chunks)).strip()
        final_i2va = (
            f"{align_line}\n\n"
            f"integrated_multimodal_description: {imd_one_paragraph}\n\n"
            f"overall_soundscape: {soundscape}\n\n"
            f"non_diegetic_music: {music}"
        )
        return {"ok": True, "prompt": final_i2va, "skill_dir": skill_dir_str}

    # -----------------------------------------------------------------------
    # 4. T2VA MODE (§4 & §5.3 — NO alignment line ever; concrete visual specification first)
    # -----------------------------------------------------------------------
    if active_mode == "t2va":
        n_shots = len(compiled_pairs)
        shot_chunks = []
        # Build concrete §5.3 opening spec if user didn't already specify full wardrobe/light
        has_person = any(w in raw_input for w in ("หญิง", "สาว", "ชาย", "หนุ่ม", "คน", "พนักงาน", "ลูกค้า", "เด็ก", "ยาย", "ตา", "พระ"))
        if has_person:
            g0 = first_gender or ("F" if any(w in raw_input for w in ("หญิง", "สาว", "ยาย")) else "M")
            subj_spec = (
                "a Thai woman in her mid-20s with natural dark hair and expressive eyes, wearing smart casual woven cotton attire"
                if g0 == "F"
                else "a Thai man in his late 20s with short dark hair, wearing a clean casual cotton shirt"
            )
            opening_spec = f"{style_lead}, medium eye-level shot of {subj_spec}, under soft diffused natural light."
        else:
            opening_spec = f"{style_lead}, medium wide eye-level shot with crisp physical textures and natural diffused light."

        for i, (cam_s, act_s) in enumerate(compiled_pairs):
            if i == 0:
                shot_chunks.append(f"[Shot 1] {opening_spec} {cam_s} {act_s}")
            else:
                t_cut = round((duration_s * i) / n_shots, 1)
                mm, ss = int(t_cut // 60), t_cut - int(t_cut // 60) * 60
                cut_size = "medium close-up shot" if i % 2 == 1 else "wide angle shot"
                shot_chunks.append(f"[Shot {i+1}] At {mm:02d}:{ss:06.3f}, the camera cuts to a {cut_size}. {cam_s} {act_s}")

        imd_one_paragraph = re.sub(r"\s+", " ", " ".join(shot_chunks)).strip()
        final_t2va = (
            f"integrated_multimodal_description: {imd_one_paragraph}\n\n"
            f"overall_soundscape: {soundscape}\n\n"
            f"non_diegetic_music: {music}"
        )
        return {"ok": True, "prompt": final_t2va, "skill_dir": skill_dir_str}

    if remake_mode:
        pic_count = max(1, eff_pics)
        pic_refs_str = " and ".join(f"<Picture {i}>" for i in range(1, pic_count + 1))
        trans_bits = [act_s.strip() for _, act_s in compiled_pairs if act_s and act_s.strip()]
        user_detail = re.sub(r"\s+", " ", " ".join(trans_bits)).strip()
        if not user_detail:
            user_detail = (
                "matches the visual change shown in " + pic_refs_str
                if is_viggle_edit
                else "the character shown in " + pic_refs_str
            )
        if is_viggle_edit:
            final_viggle = (
                "subject_definitions:\n"
                "<Video 1> is the source video for the target video edit.\n"
                f"{pic_refs_str} is a frame of the target video, showing the intended visual edit.\n"
                f"<Subject 1> is the edited target element shown in {pic_refs_str}: {user_detail}\n\n"
                "summary:\n"
                f"[video editing] The target video is an edited version of <Video 1>. The camera movement, framing, timing, and untouched elements remain identical to <Video 1>, while <Subject 1> appears exactly as shown in {pic_refs_str}.\n\n"
                "retention_analysis:\n"
                "<Video 1> (source video editing): fully_preserved - the camera movement, framing, motion, timing, and untouched background elements are copied frame for frame.\n"
                f"<Picture 1> (appears in [Shot 1]): reference - the target edit appearance, lighting integration, and details are taken from <Picture 1>.\n"
                f"<Subject 1> (appears in [Shot 1]): changed - matches {pic_refs_str} consistently in every frame.\n\n"
                "detailed_description:\n"
                f"The target video is a photorealistic edited version of <Video 1> with matching lighting and natural motion.\n"
                f"[Shot 1] From 00:00.000 to the end, the shot follows the exact camera movement and timing of <Video 1>, while <Subject 1> ({user_detail}) integrates seamlessly throughout every frame.\n\n"
                "overall_soundscape:\n"
                f"{soundscape}\n\n"
                "non_diegetic_music:\n"
                "N/A"
            )
        else:
            pronoun = "She" if first_gender == "F" else ("He" if first_gender == "M" else "They")
            final_viggle = (
                "subject_definitions:\n"
                "<Video 1> is the source video for the editing task.\n"
                f"{pic_refs_str} is the target character reference image.\n"
                f"<Subject 1> is the character shown in {pic_refs_str}: {user_detail}. {pronoun} replaces the performer in <Video 1>.\n\n"
                "summary:\n"
                f"[video editing + character replacement] The target video is an edited version of <Video 1> in which the performer becomes <Subject 1>, looking exactly as in {pic_refs_str}. The camera framing, motion, lighting, timing, and background of <Video 1> are kept.\n\n"
                "retention_analysis:\n"
                "<Video 1> (source video editing): fully_preserved - the camera framing and movement, the background setting and lighting, and the body motion and timing of the performance are copied frame for frame.\n"
                f"<Picture 1> (appears in [Shot 1]): reference - the face, hair, clothing, and overall appearance of <Subject 1> are taken from <Picture 1>.\n"
                f"<Subject 1> (appears in [Shot 1]): fully_preserved - the character's identity, face, hair, and outfit from {pic_refs_str} stay identical in every frame.\n\n"
                "detailed_description:\n"
                "The target video is a photorealistic live-action scene matching the natural lighting and atmosphere of <Video 1>.\n"
                f"[Shot 1] From 00:00.000 to the end, <Subject 1> performs the exact same body movements, poses, gestures, and timing as the performer in <Video 1>, with matching scene lighting, shadows, and natural facial expressions throughout the clip.\n\n"
                "overall_soundscape:\n"
                f"{soundscape}\n\n"
                "non_diegetic_music:\n"
                "N/A"
            )
        return {"ok": True, "prompt": final_viggle, "skill_dir": skill_dir_str}

    # -----------------------------------------------------------------------
    # 5. REF2VA FULL-REFERENCE 6-SECTION MODE (§4.4, §4.5, §5.5 — multi-subject, voice & motion locks)
    # -----------------------------------------------------------------------
    total_subjects = max(1, eff_pics)
    n_shots = len(compiled_pairs)
    all_shot_labels = ", ".join(f"[Shot {i+1}]" for i in range(n_shots))

    subj_lines: list[str] = []
    ret_lines: list[str] = []
    place_subjects: list[int] = []

    for k in range(1, total_subjects + 1):
        ent = entities.get(k, {})
        kind = ent.get("kind", "")
        # Heuristic if not explicitly tagged via `คาเฟ่(ref3)`: check if `รูป K` was preceded by `ใน`/`ร้าน`/`คาเฟ่`/`ฉาก`
        if not kind:
            if k >= 2 and re.search(
                rf"(?:คาเฟ่|ร้าน|ห้อง|บ้าน|ฉาก|สถานที่|พื้นหลัง)\s*(?:\(\s*)?(?:ref|รูปที่|รูป|ภาพที่|ภาพ|เรฟ)\s*{k}",
                raw_input,
                flags=re.IGNORECASE,
            ):
                kind = "place"
            elif k == 1 or k in speaker_for_subj or k <= num_auds:
                kind = "person"
            else:
                kind = "person" if re.search(rf"(?:พูด|ตอบ|ถาม|คน|สาว|ชาย|พนักงาน)", raw_input) and k == 2 else "element"

        spk_id = speaker_for_subj.get(k)
        spk_tag = f" <Subject {k}> is speaker (S{spk_id})." if spk_id else ""
        pic_src = f"<Picture {k}>" if num_pics >= k or max_mentioned_pic >= k else "the active character referenceMod"

        if kind == "place":
            place_subjects.append(k)
            subj_lines.append(
                f"<Subject {k}> is the interior/exterior environment and spatial setting seen in {pic_src}, serving as the environment, architecture, and lighting source."
            )
            ret_lines.append(
                f"<Subject {k}> (appears in {all_shot_labels}): fully_preserved - spatial layout, surface materials, props, and ambient lighting direction follow {pic_src} throughout the scene."
            )
        elif kind == "person":
            g_lbl = "woman" if ent.get("gender") == "F" else ("man" if ent.get("gender") == "M" else "individual")
            subj_lines.append(
                f"<Subject {k}> is the sole and unique {g_lbl} seen in {pic_src}, serving as the identity and wardrobe source. Exactly one instance of this individual exists in the scene.{spk_tag}"
            )
            ret_lines.append(
                f"<Subject {k}> (appears in {all_shot_labels}): fully_preserved - remains the exact same sole individual from {pic_src} across every listed shot without cloning into other figures, while each shot freely directs pose, expression, and movement."
            )
        else:
            subj_lines.append(
                f"<Subject {k}> is the referenced prop or visual element seen in {pic_src}."
            )
            ret_lines.append(
                f"<Subject {k}> (appears in {all_shot_labels}): fully_preserved - design, proportions, and surface appearance match {pic_src}."
            )

    if num_vids >= 1:
        subj_lines.append(
            "<Video 1> is the motion choreography and timing source clip."
        )
        ret_lines.append(
            f"<Video 1> (appears in {all_shot_labels}): attribute_transfer - body-joint motion choreography and timing follow <Video 1> at 1.0x speed while visual identities come from the picture references."
        )

    for a_idx in range(1, num_auds + 1):
        linked_subj = subj_for_speaker.get(a_idx, a_idx if a_idx <= total_subjects else 1)
        target_lbl = f"<Subject {linked_subj}> (S{a_idx})" if linked_subj <= total_subjects else f"speaker (S{a_idx})"
        subj_lines.append(
            f"<Audio {a_idx}> is only the voice-identity reference for {target_lbl}: guides vocal timbre, pitch range, perceived age, and cadence for the new dialogue without copying source words."
        )
        ret_lines.append(
            f"<Audio {a_idx}>: reference - guide only (S{a_idx})'s vocal timbre, pitch range, and delivery while generating the new prompt-authored words; copy none of the source waveform or source wording."
        )

    # Summary (§4.4 & §7 line 194: NEVER repeat or paraphrase spoken dialogue lines in summary!)
    task_tag = "[reference generation + audio reference]" if num_auds >= 1 else "[reference generation]"
    person_subjs = [f"<Subject {k}>" for k in range(1, total_subjects + 1) if k not in place_subjects]
    env_tail = f" inside the <Subject {place_subjects[0]}> setting" if place_subjects else ""
    if num_vids >= 1:
        summary_line = (
            f"{task_tag} The target video depicts {', '.join(person_subjs[:3])} performing the motion choreography from <Video 1>{env_tail} in a continuous live-action scene."
        )
    else:
        interaction_note = " in an on-screen conversational exchange" if len(all_dialogues) >= 2 else (" speaking on camera" if all_dialogues else " in natural physical action")
        summary_line = (
            f"{task_tag} The target video depicts {', '.join(person_subjs[:3])}{env_tail}{interaction_note} across {n_shots} {'shot' if n_shots == 1 else 'shots'}."
        )

    # Detailed description (§4.4: style sentence first, then each [Shot N] on its own line; §5.5 anti-drift setting anchor)
    env_anchor = f" within <Subject {place_subjects[0]}>" if place_subjects else ""
    detail_lines = [
        f"The target video is in a {style_lead.lower()} style with natural physical lighting, level horizon framing, and 1.0x real-time motion{env_anchor}."
    ]
    for i, (cam_s, act_s) in enumerate(compiled_pairs):
        lead_subj = ""
        if "<Subject " not in act_s and person_subjs:
            lead_subj = f"{person_subjs[0]} "
        if i == 0:
            detail_lines.append(f"[Shot 1] Medium establishing framing{env_anchor}. {cam_s} {lead_subj}{act_s}")
        else:
            t_cut = round((duration_s * i) / n_shots, 1)
            mm, ss = int(t_cut // 60), t_cut - int(t_cut // 60) * 60
            cut_size = "medium close-up three-quarter shot" if i % 2 == 1 else "medium wide shot"
            detail_lines.append(
                f"[Shot {i+1}] At {mm:02d}:{ss:06.3f}, the camera cuts to a {cut_size}{env_anchor}. {cam_s} {lead_subj}{act_s}"
            )

    final_ref2va = (
        "subject_definitions:\n"
        + "\n".join(subj_lines)
        + "\n\nsummary:\n"
        + summary_line
        + "\n\nretention_analysis:\n"
        + "\n".join(ret_lines)
        + "\n\ndetailed_description:\n"
        + "\n".join(detail_lines)
        + "\n\noverall_soundscape:\n"
        + soundscape
        + "\n\nnon_diegetic_music:\n"
        + music
    )
    return {"ok": True, "prompt": final_ref2va, "skill_dir": skill_dir_str}


def build_master_template(tab: str, num_pics: int, num_vids: int, num_auds: int, has_first: bool, has_last: bool) -> str:
    """
    Returns a clean minimax-h3-prompter starter template matching the active tab and attached slots.
    """
    spec = load_active_skill_spec()
    th_tag = spec["th_tag"]

    if tab == "image":
        if num_pics >= 1:
            return (
                "Live-action cinematic medium-format editorial still photograph of the individual shown in <Picture 1>, "
                "posed naturally beside a sunlit window with soft diffused daylight, crisp 85mm prime lens clarity, "
                "zero on-screen text or watermarks."
            )
        return (
            "Live-action cinematic medium-format editorial still photograph in soft diffused morning daylight, "
            "rich physical textures, crisp 50mm prime lens clarity, zero on-screen text or watermarks."
        )

    if tab == "t2v":
        if has_first and has_last:
            align = str(spec["fl2va_align_tpl"]).format(end_shot="Shot 1", dur_2f="15.00")
            return (
                f"{align}\n\n"
                "integrated_multimodal_description: [Shot 1] Live-action cinematic framing. The camera pushes in with small amplitude at slow speed. "
                "The person shown in Picture 1, exactly as they appear there, turns toward the lens and, their jaw and lips moving clearly through every word, "
                f"the speaker with a clear native Thai accent (S1) says: <d>[{th_tag}] สวัสดีครับทุกคน วันนี้อากาศดีมากเลยครับ</d> "
                "They close their lips naturally and progressively settle into the pose and framing shown in Picture 2.\n\n"
                "overall_soundscape: Quiet natural room tone with faint air movement and subtle fabric rustle.\n\n"
                "non_diegetic_music: N/A"
            )
        if has_first:
            align = str(spec["i2va_align_line"])
            return (
                f"{align}\n\n"
                "integrated_multimodal_description: [Shot 1] Live-action cinematic framing. The camera holds a static shot. "
                "The woman shown in <Picture 1>, exactly as she appears there, lifts a ceramic cup for a small sip and sets it down on the wooden table. "
                "[Shot 2] At 00:05.000, the camera cuts to a medium close-up three-quarter shot. The camera pushes in with small amplitude at slow speed. "
                "She turns toward the lens and, her jaw and lips moving clearly through every word, the young woman with a warm clear voice and a clear native Thai accent (S1) says: "
                f"<d>[{th_tag}] วันนี้อากาศดีจังเลยนะคะ กาแฟก็หอมมากด้วย</d> She closes her lips naturally.\n\n"
                "overall_soundscape: Low indoor cafe room tone, distant muffled counter activity, and soft ventilation hum.\n\n"
                "non_diegetic_music: N/A"
            )
        return (
            "integrated_multimodal_description: [Shot 1] Live-action cinematic, medium eye-level shot of a Thai woman in her mid-20s with shoulder-length dark hair, "
            "wearing a cream woven cotton blouse, seated at a wooden table inside a sunlit cafe with glass windows behind her under soft morning daylight. "
            "The camera holds a static shot while steam rises from the ceramic cup in front of her. "
            "[Shot 2] At 00:05.000, the camera cuts to a medium close-up shot. The camera pushes in with small amplitude at slow speed. "
            "She looks toward the lens and, her jaw and lips moving clearly through every word, the young woman with a warm clear voice and a clear native Thai accent (S1) says: "
            f"<d>[{th_tag}] วันนี้อากาศดีจังเลยนะคะ กาแฟก็หอมมากด้วย</d> She closes her lips naturally.\n\n"
            "overall_soundscape: Low indoor cafe room tone, distant muffled counter activity, and soft ventilation hum.\n\n"
            "non_diegetic_music: N/A"
        )

    # Ref2VA 6-section template
    return (
        "subject_definitions:\n"
        "<Subject 1> is the sole and unique individual seen in <Picture 1>, serving as the identity and wardrobe source. Exactly one instance of this individual exists in the scene. <Subject 1> is speaker (S1).\n\n"
        "summary:\n"
        "[reference generation] The target video depicts <Subject 1> speaking on camera across 2 shots.\n\n"
        "retention_analysis:\n"
        "<Subject 1> (appears in [Shot 1], [Shot 2]): fully_preserved - remains the exact same sole individual from <Picture 1> across every listed shot without cloning into other figures, while each shot freely directs pose, expression, and movement.\n\n"
        "detailed_description:\n"
        "The target video is in a live-action cinematic style with natural physical lighting, level horizon framing, and 1.0x real-time motion.\n"
        "[Shot 1] Medium establishing framing. The camera holds a static shot. <Subject 1> sits poised at a table and turns calmly toward the lens.\n"
        "[Shot 2] At 00:04.500, the camera cuts to a medium close-up three-quarter shot. The camera pushes in with small amplitude at slow speed. "
        f"Their jaw and lips moving clearly through every word, <Subject 1> with a clear native Thai accent (S1) says: <d>[{th_tag}] สวัสดีครับทุกคน ตอนนี้ระบบพร้อมใช้งานเต็มรูปแบบแล้วครับ</d> The speaker closes their lips naturally.\n\n"
        "overall_soundscape:\n"
        "Quiet natural room tone with subtle air movement and faint fabric rustle.\n\n"
        "non_diegetic_music:\n"
        "N/A"
    )


def ensure_audio_ref_bindings(raw_prompt: str, num_auds: int) -> tuple[str, bool]:
    """
    Enforces MiniMax-H3's 4-point voice-identity reference binding (<Audio 1..N>)
    whenever standalone reference audio is attached with `audio_mode == "generate"`.
    """
    prompt = (raw_prompt or "").strip()
    if num_auds <= 0 or not prompt:
        return prompt, False
    if (
        "subject_definitions:" in prompt
        and "audio reference]" in prompt
        and all(f"<Audio {k}>: reference -" in prompt for k in range(1, num_auds + 1))
    ):
        return prompt, False
    # Case A: Upgrade T2VA `integrated_multimodal_description:` prompt to 6-section Ref2VA + Audio Reference
    if "integrated_multimodal_description:" in prompt and "subject_definitions:" not in prompt:
        m_imd = re.search(
            r"integrated_multimodal_description:\s*(.*?)(?=\n\s*overall_soundscape:|\Z)",
            prompt,
            flags=re.DOTALL,
        )
        m_snd = re.search(
            r"overall_soundscape:\s*(.*?)(?=\n\s*non_diegetic_music:|\Z)",
            prompt,
            flags=re.DOTALL,
        )
        imd_body = m_imd.group(1).strip() if m_imd else prompt
        snd_body = (
            m_snd.group(1).strip()
            if m_snd
            else "Quiet natural room tone with subtle air movement and faint fabric rustle."
        )
        for k in range(1, num_auds + 1):
            imd_body = re.sub(
                rf"\(S{k}\)\s+(says|replies|asks|sings|speaking)\b",
                f"in the vocal timbre and cadence of <Audio {k}> (S{k}) \\1",
                imd_body,
            )
        subj_defs = [
            "<Subject 1> is the sole and unique primary individual in the scene. Exactly one instance of this individual exists in the scene. <Subject 1> is speaker (S1)."
        ]
        ret_defs = [
            "<Subject 1> (appears in [Shot 1]): fully_preserved - remains the exact same sole individual across the entire take while freely directing pose, expression, and movement."
        ]
        for k in range(1, num_auds + 1):
            target_lbl = "<Subject 1> (S1)" if k == 1 else f"speaker (S{k})"
            subj_defs.append(
                f"<Audio {k}> is only the voice-identity reference for {target_lbl}: guides vocal timbre, pitch range, perceived age, and cadence for the new dialogue without copying source words."
            )
            ret_defs.append(
                f"<Audio {k}>: reference - guide only (S{k})'s vocal timbre, pitch range, and delivery while generating the new prompt-authored words; copy none of the source waveform or source wording."
            )
        upgraded = (
            "subject_definitions:\n"
            + "\n".join(subj_defs)
            + "\n\nsummary:\n"
            "[reference generation + audio reference] The target video depicts <Subject 1> speaking on camera with vocal identity guided by <Audio 1>.\n\n"
            "retention_analysis:\n"
            + "\n".join(ret_defs)
            + "\n\ndetailed_description:\n"
            "The target video is in a live-action cinematic style with natural physical lighting, level horizon framing, and 1.0x real-time motion.\n"
            + imd_body
            + "\n\noverall_soundscape:\n"
            + snd_body
            + "\n\nnon_diegetic_music:\nN/A"
        )
        return upgraded, True

    # Case B: Patch existing 6-section `subject_definitions:` Ref2VA prompt
    if "subject_definitions:" in prompt:
        patched = prompt
        if "<Subject 1> is speaker (S1)" not in patched:
            patched = re.sub(
                r"(<Subject 1>[^\n]+)",
                r"\1 <Subject 1> is speaker (S1).",
                patched,
                count=1,
            )
        audio_subj_add = []
        for k in range(1, num_auds + 1):
            if f"<Audio {k}> is" not in patched:
                target_lbl = f"<Subject {k}> (S{k})" if f"<Subject {k}>" in patched else f"speaker (S{k})"
                audio_subj_add.append(
                    f"<Audio {k}> is only the voice-identity reference for {target_lbl}: guides vocal timbre, pitch range, perceived age, and cadence for the new dialogue without copying source words."
                )
        if audio_subj_add:
            patched = re.sub(
                r"\n+summary:",
                "\n" + "\n".join(audio_subj_add) + "\n\nsummary:",
                patched,
                count=1,
            )
        if "audio reference]" not in patched:
            patched = patched.replace("[reference generation]", "[reference generation + audio reference]", 1)

        patched = re.sub(r"\n<Audio \d+>\s*\(appears in[^\n]+", "", patched)
        audio_ret_add = []
        for k in range(1, num_auds + 1):
            if f"<Audio {k}>: reference -" not in patched:
                audio_ret_add.append(
                    f"<Audio {k}>: reference - guide only (S{k})'s vocal timbre, pitch range, and delivery while generating the new prompt-authored words; copy none of the source waveform or source wording."
                )
        if audio_ret_add:
            patched = re.sub(
                r"\n+detailed_description:",
                "\n" + "\n".join(audio_ret_add) + "\n\ndetailed_description:",
                patched,
                count=1,
            )
        for k in range(1, num_auds + 1):
            if f"of <Audio {k}>" not in patched:
                patched = re.sub(
                    rf"\(S{k}\)\s+(says|replies|asks|sings|speaking)\b",
                    f"in the vocal timbre and cadence of <Audio {k}> (S{k}) \\1",
                    patched,
                )
        return patched, (patched != prompt)

    return prompt, False


# ---------------------------------------------------------------------------
# Gemini API Director Engine (Reads D:\Tela_studio_pro_portable\skills\h3-prompt-writing\SKILL.md)
# ---------------------------------------------------------------------------
DEFAULT_GEMINI_MODEL = "gemini-3.5-flash"
AI_PROVIDER_PRESETS: dict[str, dict] = {
    "gemini": {
        "id": "gemini",
        "label": "Google Gemini",
        "base_url": "",
        "default_model": DEFAULT_GEMINI_MODEL,
        "requires_key": True,
        "key_url": "https://aistudio.google.com/apikey",
        "suggested_models": [DEFAULT_GEMINI_MODEL, "gemini-3.8-flash", "gemini-3.5-flash-lite"],
    },
    "nvidia": {
        "id": "nvidia",
        "label": "NVIDIA Build API (ฟรี)",
        "base_url": "https://integrate.api.nvidia.com/v1",
        "default_model": "qwen/qwen2.5-vl-72b-instruct",
        "requires_key": True,
        "key_url": "https://build.nvidia.com",
        "suggested_models": [
            "qwen/qwen2.5-vl-72b-instruct",
            "meta/llama-3.2-90b-vision-instruct",
            "nvidia/llama-3.3-nemotron-super-49b-v1",
            "deepseek-ai/deepseek-r1",
            "moonshotai/kimi-k2-instruct",
            "meta/llama-3.3-70b-instruct",
        ],
    },
    "openrouter": {
        "id": "openrouter",
        "label": "OpenRouter",
        "base_url": "https://openrouter.ai/api/v1",
        "default_model": "qwen/qwen2.5-vl-72b-instruct:free",
        "requires_key": True,
        "key_url": "https://openrouter.ai/keys",
        "suggested_models": [
            "qwen/qwen2.5-vl-72b-instruct:free",
            "google/gemini-2.5-flash",
            "deepseek/deepseek-chat-v3-0324:free",
            "meta-llama/llama-3.3-70b-instruct:free",
        ],
    },
    "ollama": {
        "id": "ollama",
        "label": "Ollama (Local ฟรี)",
        "base_url": "http://127.0.0.1:11434/v1",
        "default_model": "qwen2.5vl:7b",
        "requires_key": False,
        "key_url": "https://ollama.com",
        "suggested_models": [
            "qwen2.5vl:7b",
            "qwen3:8b",
            "llama3.2-vision:11b",
            "gemma3:12b",
        ],
    },
}
ALLOWED_GEMINI_MODELS = (
    "gemini-3.5-flash",
    "gemini-3.8-flash",
    "gemini-3.7-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3-flash-preview",
    "gemini-3.1-pro-preview",
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.5-pro",
)
FALLBACK_GEMINI_MODELS = (
    "gemini-3.5-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash",
    "gemini-3-flash-preview",
    "gemini-3.7-flash",
    "gemini-3.8-flash",
    "gemini-3.1-flash-lite",
)


def list_available_gemini_models(api_key: str) -> dict:
    clean_key = sanitize_api_key(api_key)
    if not clean_key:
        return {
            "ok": False,
            "code": "GEMINI_KEY_REQUIRED",
            "error": "กรุณาวาง Google API Key (AQ.... หรือ AIzaSy...) ก่อนดึงรายชื่อโมเดลครับ",
        }
    url = "https://generativelanguage.googleapis.com/v1beta/models?pageSize=100"
    req = urllib.request.Request(
        url,
        headers={"x-goog-api-key": clean_key},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=15.0) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as e:
        return {"ok": False, "error": _parse_gemini_http_error(e)}
    except urllib.error.URLError as e:
        return {"ok": False, "error": f"ไม่สามารถเชื่อมต่ออินเทอร์เน็ตไปยัง Gemini API ได้: {e.reason}"}
    except Exception as e:
        return {"ok": False, "error": f"ดึงรายชื่อโมเดลไม่สำเร็จ: {e}"}

    skip_tokens = (
        "-tts",
        "-image",
        "-transcribe",
        "-live",
        "-computer-use",
        "-embedding",
        "embedding-",
        "aqa",
        "imagen",
        "veo",
        "gemma",
        "customtools",
    )
    found: list[dict] = []
    seen_ids: set[str] = set()
    for item in data.get("models") or []:
        if not isinstance(item, dict):
            continue
        methods = item.get("supportedGenerationMethods") or []
        if "generateContent" not in methods:
            continue
        raw_name = str(item.get("name") or "")
        model_id = raw_name.split("/", 1)[-1].strip()
        low_id = model_id.lower()
        if not low_id.startswith("gemini-") or model_id in seen_ids:
            continue
        if any(tok in low_id for tok in skip_tokens):
            continue
        seen_ids.add(model_id)
        disp = str(item.get("displayName") or model_id).strip()
        is_flash = "flash" in low_id
        is_3x = low_id.startswith("gemini-3") or low_id.startswith("gemini-4")
        found.append(
            {
                "id": model_id,
                "display_name": disp,
                "is_flash": is_flash,
                "is_modern": is_3x,
            }
        )

    priority_rank = {m: i for i, m in enumerate(ALLOWED_GEMINI_MODELS)}
    found.sort(
        key=lambda m: (
            0 if m["id"] == DEFAULT_GEMINI_MODEL else 1,
            0 if (m["is_modern"] and m["is_flash"]) else (1 if m["is_flash"] else 2),
            priority_rank.get(m["id"], 99),
            m["id"],
        )
    )
    return {"ok": True, "models": found}


def mask_api_key(key: str) -> str:
    k = (key or "").strip()
    if not k:
        return ""
    if len(k) <= 10:
        return k[:3] + "•" * max(3, len(k) - 3)
    return f"{k[:6]}••••••••{k[-4:]}"


def _encode_image_part_if_small(img_path_str: str, max_bytes: int = 4 * 1024 * 1024) -> dict | None:
    s = (img_path_str or "").strip()
    if not s:
        return None
    p = Path(s)
    if not p.is_file():
        return None
    try:
        sz = p.stat().st_size
        if sz <= 0 or sz > max_bytes:
            return None
        mime, _ = mimetypes.guess_type(str(p))
        if not mime or not mime.startswith("image/"):
            ext = p.suffix.lower()
            mime = {
                ".png": "image/png",
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".webp": "image/webp",
            }.get(ext, "image/jpeg")
        b64 = base64.b64encode(p.read_bytes()).decode("ascii")
        return {"inline_data": {"mime_type": mime, "data": b64}}
    except Exception:
        return None


def _extract_code_block_and_note(raw_llm_text: str) -> tuple[str, str]:
    txt = (raw_llm_text or "").strip()
    m = re.search(r"```(?:text|plaintext)?\s*\n(.*?)```", txt, flags=re.DOTALL | re.IGNORECASE)
    if m:
        prompt_body = m.group(1).strip()
        after = txt[m.end() :].strip()
        note_line = after.splitlines()[0].strip() if after else ""
        return prompt_body, note_line
    # If Gemini returned raw prompt directly without code fences
    return txt, ""


def sanitize_api_key(raw_key: str) -> str:
    return re.sub(r"[\s\u200b-\u200d\ufeff\"']+", "", str(raw_key or ""))


def _parse_gemini_http_error(exc: urllib.error.HTTPError) -> str:
    code = exc.code
    detail = ""
    reason = ""
    try:
        body = exc.read().decode("utf-8", errors="replace")
        j = json.loads(body)
        err_obj = j.get("error", {}) if isinstance(j, dict) else {}
        detail = err_obj.get("message", "") or body[:240]
        for item in err_obj.get("details") or []:
            if isinstance(item, dict) and item.get("reason"):
                reason = str(item.get("reason"))
                break
    except Exception:
        pass
    low_det = detail.lower()
    if reason == "API_KEY_HTTP_REFERRER_BLOCKED" or "referer" in low_det or "referrer" in low_det:
        return (
            f"คีย์นี้ถูกตั้งค่าจำกัดเฉพาะเว็บไซต์ (HTTP Referrer Blocked · HTTP {code}) — "
            "กรุณาสร้างคีย์ใหม่จาก https://aistudio.google.com/apikey (หรือปลด Application restrictions เป็น None)"
        )
    if reason in ("SERVICE_DISABLED", "API_KEY_SERVICE_BLOCKED") or "generative language api has not been used" in low_det:
        return (
            f"คีย์นี้ยังไม่ได้เปิดสิทธิ์ใช้งาน Generative Language API (HTTP {code}) — "
            "แนะนำให้กดสร้างคีย์ฟรีโดยตรงจาก Google AI Studio: https://aistudio.google.com/apikey"
        )
    if reason == "API_KEY_IP_ADDRESS_BLOCKED":
        return f"คีย์นี้ถูกจำกัด IP Address (HTTP {code}) — กรุณาปลด IP restrictions หรือสร้างคีย์จาก Google AI Studio"
    if reason == "API_KEY_INVALID" or (code in (400, 401, 403) and ("api key not valid" in low_det or "api_key_invalid" in low_det)):
        return (
            f"รหัส Google API Key ไม่ถูกต้องหรือสร้างผิดแหล่ง (HTTP {code}) — "
            "กรุณาสร้างคีย์จากหน้า Google AI Studio โดยตรงที่ https://aistudio.google.com/apikey "
            "(รองรับทั้งคีย์ AQ.... และ AIzaSy... · ห้ามใช้คีย์จากหน้า Google Cloud Vertex AI และหากตั้ง API Restrictions ต้องเลือก Generative Language API)"
        )
    if code in (401, 403):
        return (
            f"Google API Key ไม่มีสิทธิ์ใช้งาน Gemini Developer API (HTTP {code}) — "
            "กรุณาสร้างคีย์จากหน้า Google AI Studio โดยตรงที่ https://aistudio.google.com/apikey "
            f"(ห้ามใช้คีย์จาก Vertex AI Express Mode · รายละเอียด: {detail or exc.reason})"
        )
    if code == 429:
        return f"โควตาโมเดลนี้เต็มชั่วคราว (HTTP 429): แนะนำให้เลือกรุ่น gemini-3.5-flash หรือ gemini-3.5-flash-lite ({detail})"
    return f"Gemini API ตอบกลับข้อผิดพลาด (HTTP {code}): {detail or exc.reason}"


def test_gemini_api_key(api_key: str, model: str = DEFAULT_GEMINI_MODEL) -> dict:
    clean_key = sanitize_api_key(api_key)
    if not clean_key:
        return {"ok": False, "code": "GEMINI_KEY_REQUIRED", "error": "กรุณาวาง Google API Key (ขึ้นต้นด้วย AQ.... หรือ AIzaSy...) ในช่องก่อนกดทดสอบครับ"}
    requested_model = (model or DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL
    candidates_to_try = [requested_model] + [m for m in FALLBACK_GEMINI_MODELS if m != requested_model]

    use_model = requested_model
    fallback_from = ""
    last_http_err: urllib.error.HTTPError | None = None

    # Step 1: Verify API key validity & model access via zero-quota models.get endpoint (with automatic 404 fallback for new accounts)
    for idx, cand_m in enumerate(candidates_to_try):
        meta_url = f"https://generativelanguage.googleapis.com/v1beta/models/{cand_m}"
        meta_req = urllib.request.Request(
            meta_url,
            headers={"x-goog-api-key": clean_key},
            method="GET",
        )
        try:
            with urllib.request.urlopen(meta_req, timeout=15.0) as meta_resp:
                meta_raw = meta_resp.read().decode("utf-8", errors="replace")
                meta_data = json.loads(meta_raw)
                if meta_data.get("name"):
                    use_model = cand_m
                    if idx > 0:
                        fallback_from = requested_model
                    last_http_err = None
                    break
        except urllib.error.HTTPError as e:
            last_http_err = e
            if e.code == 404 and idx + 1 < len(candidates_to_try):
                continue
            return {"ok": False, "error": _parse_gemini_http_error(e)}
        except urllib.error.URLError as e:
            return {"ok": False, "error": f"ไม่สามารถเชื่อมต่ออินเทอร์เน็ตไปยัง Google Gemini API ได้: {e.reason}"}
        except Exception as e:
            return {"ok": False, "error": f"เกิดข้อผิดพลาดในการตรวจสอบ Google API Key: {e}"}

    if last_http_err is not None:
        return {"ok": False, "error": _parse_gemini_http_error(last_http_err)}

    # Step 2: Live generateContent ping (with automatic 404/429 fallback across series 3.x models)
    gen_candidates = [use_model] + [m for m in FALLBACK_GEMINI_MODELS if m != use_model]
    for idx, active_m in enumerate(gen_candidates):
        gen_cfg: dict[str, object] = {"maxOutputTokens": 64, "temperature": 0.0}
        if "2.5-flash" in active_m:
            gen_cfg["thinkingConfig"] = {"thinkingBudget": 0}
        elif "2.5-pro" in active_m:
            gen_cfg["maxOutputTokens"] = 256

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{active_m}:generateContent"
        req_body = {
            "contents": [{"role": "user", "parts": [{"text": "Reply OK"}]}],
            "generationConfig": gen_cfg,
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(req_body).encode("utf-8"),
            headers={
                "Content-Type": "application/json; charset=utf-8",
                "x-goog-api-key": clean_key,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=10.0) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                data = json.loads(raw)
                if not (data.get("candidates") or []):
                    return {"ok": False, "error": "เชื่อมต่อได้แต่ไม่ได้รับข้อความตอบกลับจากโมเดล"}
                switched = (active_m != requested_model)
                msg = (
                    f"✓ ทดสอบคีย์ผ่าน! สลับจาก {requested_model} เป็นรุ่นที่พร้อมใช้งาน {active_m} ให้อัตโนมัติแล้ว"
                    if switched
                    else f"✓ ทดสอบ Google API Key ผ่านและบันทึกอัตโนมัติแล้ว! พร้อมใช้งานโมเดล {active_m}"
                )
                return {
                    "ok": True,
                    "model": active_m,
                    "fallback_from": requested_model if switched else "",
                    "masked": mask_api_key(clean_key),
                    "message": msg,
                }
        except urllib.error.HTTPError as e:
            if e.code in (404, 429, 500, 502, 503, 504) and idx + 1 < len(gen_candidates):
                fallback_from = requested_model
                continue
            if e.code == 429:
                note = (
                    f"✓ รหัส Google API Key ถูกต้องและบันทึกแล้ว! (หมายเหตุ: โมเดล {active_m} ติดจำกัดโควตาฟรีชั่วคราว แนะนำให้สลับเป็น gemini-3.5-flash หรือ gemini-3.5-flash-lite)"
                    if "pro" in active_m
                    else "✓ รหัส Google API Key ถูกต้องและบันทึกแล้ว! (โควตาต่อนาทีเต็มชั่วคราว รอสักครู่แล้วกดแปลงได้เลยครับ)"
                )
                return {
                    "ok": True,
                    "quota_warning": True,
                    "model": active_m,
                    "masked": mask_api_key(clean_key),
                    "message": note,
                }
            return {"ok": False, "error": _parse_gemini_http_error(e)}
        except urllib.error.URLError as e:
            if "timed out" in str(e.reason).lower() and idx + 1 < len(gen_candidates):
                continue
            return {"ok": False, "error": f"ไม่สามารถเชื่อมต่ออินเทอร์เน็ตไปยัง Gemini API ได้: {e.reason}"}
        except TimeoutError:
            if idx + 1 < len(gen_candidates):
                continue
            return {"ok": False, "error": f"เซิร์ฟเวอร์โมเดล {active_m} ตอบสนองช้าเกินกำหนด (Timeout)"}
        except Exception as e:
            return {"ok": False, "error": f"เกิดข้อผิดพลาดในการทดสอบ Gemini API: {e}"}

    return {"ok": False, "error": f"ไม่สามารถเรียกใช้โมเดล {requested_model} ได้"}


def _run_offline_h3_fallback(payload: dict, reason_code: str, note_msg: str) -> dict:
    off = compile_thai_to_h3(payload)
    if off.get("ok"):
        off["engine"] = "Offline H3 Builder"
        off["offline_fallback"] = True
        off["offline_reason"] = reason_code
        off["director_note"] = note_msg
    return off


def _normalize_openai_chat_url(base_url: str) -> str:
    b = (base_url or "").strip().rstrip("/")
    if not b:
        return ""
    if b.endswith("/chat/completions"):
        return b
    return f"{b}/chat/completions"


def _call_openai_compat_chat(
    base_url: str,
    api_key: str,
    model: str,
    sys_instruction: str,
    user_text: str,
    image_parts: list[dict] | None = None,
    temperature: float = 0.65,
    max_tokens: int = 4096,
    timeout: float = 35.0,
) -> tuple[bool, str, str]:
    chat_url = _normalize_openai_chat_url(base_url)
    if not chat_url:
        return False, "", "ไม่ได้ระบุ Base URL ของผู้ให้บริการ AI"
    use_model = (model or "").strip()
    if not use_model:
        return False, "", "ไม่ได้ระบุชื่อโมเดล AI"

    headers = {"Content-Type": "application/json; charset=utf-8"}
    clean_k = sanitize_api_key(api_key)
    if clean_k:
        headers["Authorization"] = f"Bearer {clean_k}"
    if "openrouter.ai" in chat_url.lower():
        headers["HTTP-Referer"] = "http://127.0.0.1:7865"
        headers["X-Title"] = "Tela Studio Pro"

    def _build_body(with_images: bool) -> bytes:
        if with_images and image_parts:
            user_content: object = []
            for ip in image_parts:
                inl = ip.get("inline_data") if isinstance(ip, dict) else None
                if inl and inl.get("data"):
                    mime = inl.get("mime_type") or "image/jpeg"
                    user_content.append(
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:{mime};base64,{inl['data']}"},
                        }
                    )
            user_content.append({"type": "text", "text": user_text})
        else:
            user_content = user_text

        messages: list[dict] = []
        if sys_instruction and sys_instruction.strip():
            messages.append({"role": "system", "content": sys_instruction})
        messages.append({"role": "user", "content": user_content})

        body = {
            "model": use_model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        return json.dumps(body).encode("utf-8")

    has_imgs = bool(image_parts)
    for attempt_imgs in ([True, False] if has_imgs else [False]):
        req = urllib.request.Request(
            chat_url,
            data=_build_body(attempt_imgs),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                data = json.loads(raw)
        except urllib.error.HTTPError as e:
            if attempt_imgs and e.code in (400, 422):
                continue
            try:
                err_body = e.read().decode("utf-8", errors="replace")
                j_err = json.loads(err_body)
                detail = (
                    j_err.get("error", {}).get("message")
                    if isinstance(j_err.get("error"), dict)
                    else (j_err.get("error") or j_err.get("detail") or err_body[:240])
                )
            except Exception:
                detail = f"HTTP {e.code}"
            return False, "", f"HTTP {e.code}: {detail}"
        except TimeoutError:
            return False, "", "หมดเวลารอการตอบกลับจากเซิร์ฟเวอร์ AI (Timeout)"
        except urllib.error.URLError as e:
            return False, "", f"เชื่อมต่อเซิร์ฟเวอร์ AI ไม่สำเร็จ: {e.reason}"
        except Exception as e:
            return False, "", f"เกิดข้อผิดพลาดในการเรียก AI API: {e}"

        choices = data.get("choices") or []
        if not choices:
            return False, "", "AI API ตอบกลับโดยไม่มีข้อความ (empty choices)"
        msg_content = (choices[0].get("message") or {}).get("content")
        if isinstance(msg_content, list):
            out_txt = "".join(
                str(part.get("text") or "")
                for part in msg_content
                if isinstance(part, dict)
            ).strip()
        else:
            out_txt = str(msg_content or "").strip()
        if not out_txt:
            return False, "", "AI API ตอบกลับเป็นข้อความว่าง"
        return True, out_txt, ""

    return False, "", "เรียกใช้ AI API ไม่สำเร็จ"


def test_openai_compat_connection(
    provider: str,
    base_url: str,
    api_key: str,
    model: str,
) -> dict:
    prov = (provider or "nvidia").strip().lower()
    preset = AI_PROVIDER_PRESETS.get(prov) or AI_PROVIDER_PRESETS["nvidia"]
    eff_base = (base_url or preset["base_url"]).strip().rstrip("/")
    eff_model = (model or preset["default_model"]).strip()
    clean_k = sanitize_api_key(api_key)
    if preset.get("requires_key") and not clean_k:
        return {"ok": False, "error": f"กรุณาวาง API Key สำหรับ {preset['label']} ก่อนกดทดสอบครับ"}
    if not eff_base:
        return {"ok": False, "error": "กรุณาระบุ Base URL (เช่น https://integrate.api.nvidia.com/v1)"}

    ok, _txt, err = _call_openai_compat_chat(
        base_url=eff_base,
        api_key=clean_k,
        model=eff_model,
        sys_instruction="Reply with OK only.",
        user_text="Reply OK",
        image_parts=None,
        temperature=0.0,
        max_tokens=16,
        timeout=20.0,
    )
    if not ok:
        return {"ok": False, "error": err}
    return {
        "ok": True,
        "provider": prov,
        "base_url": eff_base,
        "model": eff_model,
        "masked": mask_api_key(clean_k) if clean_k else "",
        "message": f"✓ ทดสอบเชื่อมต่อ {preset['label']} สำเร็จ! พร้อมใช้งานโมเดล {eff_model}",
    }


def list_openai_compat_models(
    provider: str,
    base_url: str,
    api_key: str,
) -> dict:
    prov = (provider or "nvidia").strip().lower()
    preset = AI_PROVIDER_PRESETS.get(prov) or AI_PROVIDER_PRESETS["nvidia"]
    eff_base = (base_url or preset["base_url"]).strip().rstrip("/")
    if eff_base.endswith("/chat/completions"):
        eff_base = eff_base[: -len("/chat/completions")]
    clean_k = sanitize_api_key(api_key)
    if preset.get("requires_key") and not clean_k:
        return {"ok": False, "error": f"กรุณาวาง API Key สำหรับ {preset['label']} ก่อนดึงรายชื่อโมเดลครับ"}

    headers = {"Accept": "application/json"}
    if clean_k:
        headers["Authorization"] = f"Bearer {clean_k}"
    if "openrouter.ai" in eff_base.lower():
        headers["HTTP-Referer"] = "http://127.0.0.1:7865"
        headers["X-Title"] = "Tela Studio Pro"

    models_out: list[dict] = []
    try:
        req = urllib.request.Request(f"{eff_base}/models", headers=headers, method="GET")
        with urllib.request.urlopen(req, timeout=15.0) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
        for item in data.get("data") or []:
            mid = str((item or {}).get("id") or "").strip()
            if mid:
                models_out.append({"id": mid, "display_name": str(item.get("name") or mid)})
    except Exception as exc:
        if prov != "ollama":
            return {"ok": False, "error": f"ดึงรายชื่อโมเดลจาก {preset['label']} ไม่สำเร็จ: {exc}"}

    if not models_out and prov == "ollama":
        host_base = eff_base[:-3] if eff_base.endswith("/v1") else eff_base
        try:
            req = urllib.request.Request(f"{host_base.rstrip('/')}/api/tags", method="GET")
            with urllib.request.urlopen(req, timeout=10.0) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="replace"))
            for item in data.get("models") or []:
                mid = str((item or {}).get("name") or "").strip()
                if mid:
                    models_out.append({"id": mid, "display_name": mid})
        except Exception as exc:
            return {"ok": False, "error": f"ไม่สามารถเชื่อมต่อ Ollama ที่ {host_base} ได้ (กรุณาเปิดโปรแกรม Ollama ก่อน): {exc}"}

    if not models_out:
        models_out = [{"id": m, "display_name": m} for m in preset.get("suggested_models") or []]
    models_out.sort(key=lambda m: m["id"].lower())
    return {"ok": True, "models": models_out}


def compile_thai_to_h3_with_gemini(
    payload: dict,
    api_key: str,
    model: str = DEFAULT_GEMINI_MODEL,
    provider: str = "gemini",
    base_url: str = "",
) -> dict:
    raw_input = (payload.get("prompt") or "").strip()
    if not raw_input:
        return {"ok": False, "error": "กรุณาพิมพ์คำอธิบายฉากภาษาไทยในช่อง Prompt ก่อนกดแปลงครับ"}

    skill_spec = load_active_skill_spec()
    skill_dir_str = str(skill_spec["skill_dir"])
    skill_md_text = str(skill_spec.get("skill_md_text") or "").strip()
    extra_refs_text = str(skill_spec.get("extra_refs_text") or "").strip()
    num_auds = int(payload.get("num_auds") or 0)

    # Avoid double-wrapping an already compiled H3 prompt (still bind <Audio 1..N> if newly attached)
    if (
        "subject_definitions:" in raw_input
        or "integrated_multimodal_description:" in raw_input
        or raw_input.startswith("How the reference pictures align with the target video")
        or raw_input.startswith("For the target video, at 0.00 seconds into the target video")
    ):
        patched, mod = ensure_audio_ref_bindings(raw_input, num_auds)
        return {
            "ok": True,
            "prompt": patched,
            "already_formatted": not mod,
            "skill_dir": skill_dir_str,
            "engine": "already_formatted",
        }

    active_prov = (provider or "gemini").strip().lower()
    if active_prov not in AI_PROVIDER_PRESETS:
        active_prov = "gemini"
    prov_preset = AI_PROVIDER_PRESETS[active_prov]
    clean_key = (
        sanitize_api_key(api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "")
        if active_prov == "gemini"
        else sanitize_api_key(api_key or "")
    )
    if prov_preset.get("requires_key") and not clean_key:
        return _run_offline_h3_fallback(
            payload,
            "no_api_key",
            "จัดโครงสร้างด้วย Offline H3 Builder ในเครื่อง (ไม่ใช้เน็ต/API Key) — หากต้องการให้ AI แปลฉากซับซ้อนและส่องรูปอ้างอิง เพิ่ม API Key (Gemini / NVIDIA Build / OpenRouter) หรือเลือก Ollama ได้ที่ ⚙ ตั้งค่าระบบ",
        )

    tab = (payload.get("tab") or "ref2va").strip()
    image_engine = str(payload.get("image_engine") or "").strip().lower()
    ckpt_low = str(payload.get("checkpoint") or "").strip().lower()
    snapback_on = bool(payload.get("snapback", True))
    is_ideogram = tab == "image" and (image_engine == "ideogram" or "ideogram" in ckpt_low)
    is_viggle_remake = (bool(payload.get("remake_mode")) or ("viggle" in ckpt_low)) and tab != "image"
    is_viggle_edit = is_viggle_remake and ("edit" in ckpt_low)
    num_pics = int(payload.get("num_pics") or 0)
    num_vids = int(payload.get("num_vids") or 0)
    num_refmods = int(payload.get("num_refmods") or 0)
    has_first = bool(payload.get("has_first"))
    has_last = bool(payload.get("has_last"))
    ui_duration_s = max(3, int(payload.get("duration_s") or 15))
    _, eff_dur = _strip_duration_directives(raw_input, ui_duration_s)

    max_mentioned_pic = max(
        [0] + [int(x) for x in re.findall(r"(?:ref|รูปที่|รูป|ภาพที่|ภาพ|เรฟ)\s*([1-9])", raw_input, flags=re.IGNORECASE)]
    )
    eff_pics = max(num_pics, max_mentioned_pic)

    if tab == "image":
        active_mode = "IDEOGRAM_IMAGE" if is_ideogram else "IMAGE_STILL"
    elif is_viggle_remake:
        active_mode = "VIGGLE_REMAKE"
    elif tab == "t2v":
        if has_first and has_last:
            active_mode = "FL2VA"
        elif has_first:
            active_mode = "I2VA"
        elif has_last:
            active_mode = "L2VA"
        else:
            active_mode = "T2VA"
    else:
        if eff_pics > 0 or num_vids > 0 or num_auds > 0 or num_refmods > 0:
            active_mode = "REF2VA"
        else:
            active_mode = "T2VA"

    # Build runtime attachment & format directive complementing SKILL.md
    if active_mode == "IDEOGRAM_IMAGE":
        ref_rule = (
            f"- Attached reference images: {eff_pics} (`--snapback {'on' if snapback_on else 'off'}`).\n"
            + (
                "- REFERENCE EDITING (`--snapback on` pixel-locked background): Refer naturally in plain English to `the person/subject in the reference image` (NEVER use `<Picture 1>` or `<Subject 1>` tags!). Clearly state the requested edit (e.g., new outfit, held object, sign text, or color change) while keeping the original identity, pose, lighting, and untouched background consistent with the reference image.\n"
                if (eff_pics > 0 and snapback_on)
                else (
                    "- REFERENCE CHARACTER (`--snapback off`): Refer naturally to `the exact person/subject from the reference image` (NEVER use `<Picture 1>` or `<Subject 1>` tags!) placed naturally into the newly described scene.\n"
                    if eff_pics > 0
                    else "- Standalone still-image generation (0 reference images): do NOT mention reference images.\n"
                )
            )
        )
        mode_directive = (
            "ACTIVE STUDIO MODE: IDEOGRAM_IMAGE (Ideogram 4.6 dev Still Photograph, Typography & Reference Editing — OVERRIDES MiniMax-H3 tag rules!).\n"
            f"{ref_rule}"
            "- Output ONE natural, rich single-paragraph English still-image prompt inside ONE ```text code block.\n"
            "- STRICTLY NO MiniMax-H3 video/tag syntax: NEVER output `integrated_multimodal_description:`, `subject_definitions:`, `[Shot 1]`, `(S1)`, `<d>...</d>`, `<Picture 1>`, or `<Subject 1>`.\n"
            "- TYPOGRAPHY & SIGNS: Whenever the user asks for visible text, signage, neon signs, logos, titles, or labels, enclose the EXACT requested lettering verbatim inside straight double quotes `\"...\"` (e.g., `a warm-gold glowing neon sign reading \"KHUMSUB CAFE\"`), specify font style/material/placement clearly, and state `with no other extra text or menus in the background` so background details stay clean.\n"
            "- SKIN & OPTICAL QUALITY: For human portraits, specify flattering diffused lighting, prime lens optics (e.g. `50mm` or `85mm f/1.4`), `smooth glowing healthy skin`, and `natural finger anatomy`. Avoid gritty oversharpening buzzwords (`8K`, `hyperrealistic`, `ultra-sharpened`)."
        )
    elif active_mode == "IMAGE_STILL":
        mode_directive = (
            "ACTIVE STUDIO MODE: IMAGE_STILL (MiniMax-H3-Image 1-frame still photograph).\n"
            f"- Attached reference pictures: {eff_pics} (`<Picture 1>`.. if > 0).\n"
            "- Output ONE rich single-paragraph English still-photograph prompt inside one ```text code block (NO `integrated_multimodal_description:`, NO `[Shot N]`, NO `<d>` speech tags).\n"
            "- If the user asks for visible text or a sign (e.g. neon sign), place the exact text inside straight double quotes `\"...\"` cleanly as visible signage (NOT spoken `<d>` dialogue)."
        )
    elif active_mode == "VIGGLE_REMAKE":
        summary_tag = "[video editing]" if is_viggle_edit else "[video editing + character replacement]"
        mode_directive = (
            f"ACTIVE STUDIO MODE: VIGGLE_REMAKE ({'Video Edit' if is_viggle_edit else 'Character Swap'} — OVERRIDES standard Ref2VA wording!).\n"
            f"- Attached assets: 1 source guide video (`<Video 1>`), {eff_pics} reference image(s) (`<Picture 1..{max(1, eff_pics)}>`).\n"
            "- CRITICAL: Viggle Remake runs Qwen3-VL in `remake_text_only` mode WITHOUT vision embeddings! Therefore, you MUST inspect the attached `<Picture 1..N>` image(s) carefully and describe `<Subject 1>`'s concrete visual appearance (face, hair, hairstyle, clothing, garment colors, fabrics, accessories, silhouette, etc.) in rich explicit English inside `subject_definitions:`.\n"
            "- Output the EXACT 6-section Viggle Remake format inside ONE ```text code block (with one blank line between sections):\n"
            "  1. `subject_definitions:` (`<Video 1> is the source video for the editing task.`; `<Picture 1>` reference line; `<Subject 1>` concrete visual description + `He/She replaces the performer in <Video 1>.` or edited target description)\n"
            f"  2. `summary:` (start with `{summary_tag}`, describe the target video as an edited version of `<Video 1>` where the performer becomes `<Subject 1>`, looking exactly as in `<Picture 1>`, while keeping motion, camera, lighting, timing, and background)\n"
            "  3. `retention_analysis:` (`<Video 1> (source video editing): fully_preserved - ...`; `<Picture 1> (appears in [Shot 1]): reference - ...`; `<Subject 1> (appears in [Shot 1]): fully_preserved - ...` or `changed - ...`)\n"
            "  4. `detailed_description:` (style opening sentence first, then `[Shot 1] From 00:00.000 to the end, ...` written as a description of the TARGET video, NOT as an imperative instruction like 'replace the man'!)\n"
            "  5. `overall_soundscape:` (continuous natural ambience floor matching the scene)\n"
            "  6. `non_diegetic_music:` `N/A`"
        )
    elif active_mode == "REF2VA":
        mode_directive = (
            "ACTIVE STUDIO MODE: REF2VA (MiniMax-H3 6-Section Full-Reference Video+Audio Mode).\n"
            f"- Target clip duration: {eff_dur} seconds (if > 6s, break `detailed_description` into 3–5 shots per §6: `[Shot 1]` untimed, later shots `[Shot 2] At MM:SS.mmm, ...`; if <= 6s, `[Shot 1]` alone).\n"
            f"- Attached assets: {eff_pics} reference picture(s) (`<Picture 1..{max(1, eff_pics)}>`), {num_vids} reference video(s) (`<Video 1..>`), {num_auds} voice-identity audio reference(s) (`<Audio 1..>`), {num_refmods} character RefMod(s).\n"
            "- User shorthand like `เคน(ref1)`, `แก้ว(ref2)`, `คาเฟ่(ref3)` maps `ref1` -> `<Subject 1>` from `<Picture 1>`, `ref2` -> `<Subject 2>` from `<Picture 2>`, `ref3` -> `<Subject 3>` from `<Picture 3>`.\n"
            "- Output the exact 6-section MiniMax-H3 Ref2VA format inside one ```text code block (with one blank line between sections):\n"
            "  1. `subject_definitions:` (define `<Subject N>` ownership roles; if `<Subject K>` speaks, end its line with `<Subject K> is speaker (Sx).`; if `<Audio M>` is attached, define `<Audio M> is only the voice-identity reference for <Subject K> (Sx): ...`)\n"
            "  2. `summary:` (`[reference generation]` or `[reference generation + audio reference]` — NEVER quote or paraphrase dialogue words here!)\n"
            "  3. `retention_analysis:` (`<Subject N> (appears in [Shot ...]): fully_preserved - ...`; `<Video 1>: attribute_transfer - ...`; `<Audio M>: reference - ...`)\n"
            "  4. `detailed_description:` (style opening sentence first, then each `[Shot N]` on its own line, following all §7 `<d>[TH] ...</d>` native Thai accent + jaw/lip rules and §8 4-phrase camera rules with zero adverbs!)\n"
            "  5. `overall_soundscape:` (continuous ambience floor only per §10)\n"
            "  6. `non_diegetic_music:` (`N/A` unless user requested music; if requested, concrete instruments, tempo, rhythm, dynamics)"
        )
    elif active_mode == "FL2VA":
        mode_directive = (
            f"ACTIVE STUDIO MODE: FL2VA (First + Last Frame -> Video + Audio, duration S.SS = {float(eff_dur):.2f} seconds).\n"
            "- Follow §4 FL2VA and §5.2 strictly (`How the reference pictures align with the target video — Picture 1 (from Shot 1) aligns with the 0.00-second mark of the target video; Picture 2 (from Shot 1) aligns with the "
            f"{float(eff_dur):.2f}-second mark of the target video.`). Single paragraph inside `integrated_multimodal_description:`."
        )
    elif active_mode == "I2VA":
        mode_directive = (
            f"ACTIVE STUDIO MODE: I2VA (First Frame -> Video + Audio, duration = {eff_dur} seconds).\n"
            "- Follow §4 I2VA and §5.1 strictly (`For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced.`). "
            "Break > 6s clips into 3–5 shots inside ONE single paragraph in `integrated_multimodal_description:` (no line breaks inside `integrated_multimodal_description:`)."
        )
    elif active_mode == "L2VA":
        mode_directive = (
            f"ACTIVE STUDIO MODE: L2VA (Last Frame -> Video + Audio, duration S.SS = {float(eff_dur):.2f} seconds).\n"
            f"- Alignment line: `How the reference pictures align with the target video — <Picture 1> (from [Shot 1]) aligns with the {float(eff_dur):.2f}-second mark of the target video.`"
        )
    else:
        mode_directive = (
            f"ACTIVE STUDIO MODE: T2VA (Text -> Video + Audio, 0 attached pictures, target duration = {eff_dur} seconds).\n"
            "- Follow §4 T2VA, §5.3, §5.4, §6, §7, §8, §9, §10 strictly. NO alignment line, ever — open directly at `integrated_multimodal_description:`.\n"
            "- For duration > 6s (e.g. 15s–25s), break into 3–5 shots (`[Shot 1]` untimed, `[Shot 2] At MM:SS.mmm, ...`, `[Shot 3] At MM:SS.mmm, ...`) running in ONE single paragraph inside `integrated_multimodal_description:` with NO line breaks inside that field.\n"
            "- Whenever the user asks to invent dialogue, conversation, follow-up action, or music, author natural Thai lines inside `<d>[TH] ...</d>` and concrete musical instrumentation directly — NEVER ask questions or output a multi-unit plan table."
        )

    sys_instruction = (
        f"{skill_md_text}\n\n"
        + (f"{extra_refs_text}\n\n" if extra_refs_text else "")
        + "=== TELA STUDIO PRO SINGLE-CLIP EXECUTION CONTEXT ===\n"
        "- Always execute §3.A (Single Clip): output ONE final ready-to-paste MiniMax-H3 prompt inside ONE ```text code block immediately. Never output a multi-unit planning table and never ask clarifying questions.\n"
        f"{mode_directive}"
    )

    # Assemble multimodal user parts (attach actual reference image thumbnails if present on disk!)
    user_parts: list[dict] = []
    if active_mode == "FL2VA":
        p1 = _encode_image_part_if_small(str(payload.get("first_frame_path") or ""))
        p2 = _encode_image_part_if_small(str(payload.get("last_frame_path") or ""))
        if p1:
            user_parts.append({"text": "[Attached Picture 1 (Opening Frame at 0.00s)]:"})
            user_parts.append(p1)
        if p2:
            user_parts.append({"text": f"[Attached Picture 2 (Closing Frame at {float(eff_dur):.2f}s)]:"})
            user_parts.append(p2)
    elif active_mode in ("I2VA", "L2VA"):
        frame_p = payload.get("first_frame_path") if active_mode == "I2VA" else payload.get("last_frame_path")
        p1 = _encode_image_part_if_small(str(frame_p or ""))
        if p1:
            user_parts.append({"text": "[Attached <Picture 1>]:"})
            user_parts.append(p1)
    elif active_mode in ("REF2VA", "VIGGLE_REMAKE", "IMAGE_STILL", "IDEOGRAM_IMAGE"):
        pic_paths = payload.get("pic_paths") or []
        if isinstance(pic_paths, list):
            for idx, p_str in enumerate(pic_paths[:4], start=1):
                part = _encode_image_part_if_small(str(p_str or ""))
                if part:
                    lbl = f"[Attached Reference Image {idx}]:" if active_mode == "IDEOGRAM_IMAGE" else f"[Attached <Picture {idx}>]:"
                    user_parts.append({"text": lbl})
                    user_parts.append(part)

    user_req_header = (
        "Target output: Single still image (1 frame).\n"
        if active_mode in ("IMAGE_STILL", "IDEOGRAM_IMAGE")
        else f"Target clip duration: {eff_dur} seconds.\n"
    )
    user_parts.append(
        {
            "text": (
                f"{user_req_header}"
                f"User's Thai scene/direction request:\n{raw_input}"
            )
        }
    )

    requested_model = (model or prov_preset["default_model"]).strip() or prov_preset["default_model"]
    if active_prov != "gemini":
        eff_base = (base_url or prov_preset["base_url"]).strip().rstrip("/")
        img_parts = [p for p in user_parts if isinstance(p, dict) and "inline_data" in p]
        txt_parts = [str(p.get("text") or "") for p in user_parts if isinstance(p, dict) and "text" in p]
        joined_user_text = "\n".join(t for t in txt_parts if t.strip())
        ok_oa, raw_text_out, err_oa = _call_openai_compat_chat(
            base_url=eff_base,
            api_key=clean_key,
            model=requested_model,
            sys_instruction=sys_instruction,
            user_text=joined_user_text,
            image_parts=img_parts,
            temperature=0.65,
            max_tokens=4096,
            timeout=45.0,
        )
        if not ok_oa:
            return _run_offline_h3_fallback(
                payload,
                "api_error",
                f"เรียกใช้ {prov_preset['label']} ไม่สำเร็จ ({err_oa}) — สลับมาใช้ Offline H3 Builder ในเครื่องชั่วคราว",
            )
        compiled_prompt, director_note = _extract_code_block_and_note(raw_text_out)
        if active_mode == "REF2VA" and num_auds > 0:
            compiled_prompt, _ = ensure_audio_ref_bindings(compiled_prompt, num_auds)
        return {
            "ok": True,
            "prompt": compiled_prompt,
            "director_note": director_note,
            "skill_dir": skill_dir_str,
            "engine": f"{prov_preset['label']} ({requested_model})",
        }

    models_to_try = [requested_model] + [m for m in FALLBACK_GEMINI_MODELS if m != requested_model]
    req_body = {
        "system_instruction": {"parts": [{"text": sys_instruction}]},
        "contents": [{"role": "user", "parts": user_parts}],
        "generationConfig": {
            "temperature": 0.65,
            "maxOutputTokens": 8192,
        },
    }
    encoded_body = json.dumps(req_body).encode("utf-8")

    data = None
    use_model = requested_model
    for idx, cand_m in enumerate(models_to_try):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{cand_m}:generateContent"
        req = urllib.request.Request(
            url,
            data=encoded_body,
            headers={
                "Content-Type": "application/json; charset=utf-8",
                "x-goog-api-key": clean_key,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20.0) as resp:
                raw_resp = resp.read().decode("utf-8", errors="replace")
                data = json.loads(raw_resp)
                use_model = cand_m
                break
        except urllib.error.HTTPError as e:
            if e.code in (404, 429, 500, 502, 503, 504) and idx + 1 < len(models_to_try):
                continue
            if e.code in (429, 500, 502, 503, 504):
                return _run_offline_h3_fallback(
                    payload,
                    "api_unavailable",
                    f"โควตาหรือเซิร์ฟเวอร์ Gemini ไม่ว่างชั่วคราว (HTTP {e.code}) — สลับมาใช้ Offline H3 Builder ในเครื่องให้อัตโนมัติแล้วครับ",
                )
            return _run_offline_h3_fallback(
                payload,
                "api_error",
                f"เรียกใช้ Gemini API ไม่สำเร็จ ({_parse_gemini_http_error(e)}) — สลับมาใช้ Offline H3 Builder ในเครื่องชั่วคราว (ตรวจสอบคีย์ได้ที่ ⚙ ตั้งค่าระบบ)",
            )
        except TimeoutError:
            if idx + 1 < len(models_to_try):
                continue
            return _run_offline_h3_fallback(
                payload,
                "network_offline",
                "เซิร์ฟเวอร์ Gemini ตอบสนองช้าเกินเวลา — สลับมาใช้ Offline H3 Builder ในเครื่องให้อัตโนมัติแล้วครับ",
            )
        except (urllib.error.URLError, ConnectionError) as e:
            if isinstance(e, urllib.error.URLError) and "timed out" in str(e.reason).lower() and idx + 1 < len(models_to_try):
                continue
            return _run_offline_h3_fallback(
                payload,
                "network_offline",
                "ไม่พบการเชื่อมต่ออินเทอร์เน็ต — สลับมาใช้ Offline H3 Builder ในเครื่องให้อัตโนมัติแล้วครับ",
            )
        except Exception as e:
            return _run_offline_h3_fallback(
                payload,
                "network_offline",
                f"ไม่สามารถเชื่อมต่อ Gemini API ({e}) — สลับมาใช้ Offline H3 Builder ในเครื่องให้อัตโนมัติแล้วครับ",
            )

    if data is None:
        return {"ok": False, "error": "ไม่ได้รับข้อมูลตอบกลับจาก Gemini API"}

    candidates = data.get("candidates") or []
    if not candidates:
        block_reason = data.get("promptFeedback", {}).get("blockReason", "")
        return {
            "ok": False,
            "error": f"Gemini ไม่สามารถสร้าง Prompt สำหรับเนื้อหานี้ได้ ({block_reason or 'no candidates'})",
        }

    parts_out = candidates[0].get("content", {}).get("parts") or []
    raw_text_out = "".join(str(p.get("text") or "") for p in parts_out if "text" in p).strip()
    if not raw_text_out:
        return {"ok": False, "error": "Gemini ตอบกลับเป็นข้อความว่าง กรุณาลองกดแปลงอีกครั้งครับ"}

    compiled_prompt, director_note = _extract_code_block_and_note(raw_text_out)
    if active_mode == "REF2VA" and num_auds > 0:
        compiled_prompt, _ = ensure_audio_ref_bindings(compiled_prompt, num_auds)

    return {
        "ok": True,
        "prompt": compiled_prompt,
        "director_note": director_note,
        "skill_dir": skill_dir_str,
        "engine": f"Gemini ({use_model})",
    }


# ---------------------------------------------------------------------------
# Multi-Prompt Batch Parsing & AI Concept -> Unique Batch Prompts Expansion
# ---------------------------------------------------------------------------

_H3_CONT_HEADER_RE = re.compile(
    r"^\s*(?:summary|retention_analysis|detailed_description|overall_soundscape|non_diegetic_music)\s*:",
    flags=re.IGNORECASE,
)
_H3_STRUCTURED_RE = re.compile(
    r"(?:subject_definitions\s*:|integrated_multimodal_description\s*:|^How the reference pictures align|^For the target video)",
    flags=re.IGNORECASE | re.MULTILINE,
)
_LEADING_ITEM_NUM_RE = re.compile(
    r"^\s*(?:(?:#|คลิปที่|ข้อที่|ฉากที่|พร้อมต์ที่|clip|prompt|scene)\s*)?\d{1,4}\s*[\.\)\-:]\s+",
    flags=re.IGNORECASE,
)
_QUOTED_OR_DLG_RE = re.compile(r"<d>[\s\S]*?</d>|\"[^\"]*\"|“[^”]*”")


def strip_leading_item_number(text: str) -> str:
    s = (text or "").strip()
    if not s or _H3_STRUCTURED_RE.search(s):
        return s
    return _LEADING_ITEM_NUM_RE.sub("", s, count=1).strip() or s


def needs_thai_to_h3_compile(raw_prompt: str) -> bool:
    s = (raw_prompt or "").strip()
    if not s:
        return False
    if _H3_STRUCTURED_RE.search(s):
        return False
    # Strip legitimate Thai dialogue (<d>[TH] ...</d>) or quoted visible signage ("...")
    outside = _QUOTED_OR_DLG_RE.sub(" ", s)
    return bool(THAI_CHAR_RE.search(outside))


def parse_multi_prompt_items(raw_text: str) -> list[str]:
    """
    Splits a multi-prompt box into distinct per-clip prompts:
    1. Explicit `===` divider lines (used when multiple compiled H3 prompts are displayed).
    2. Blank-line-separated blocks (`\\n\\n`), automatically merging MiniMax-H3 Ref2VA 6-section
       continuation blocks (`summary:`, `retention_analysis:`, `detailed_description:`,
       `overall_soundscape:`, `non_diegetic_music:`) back onto their owning prompt.
    3. Single-newline fallback when the user pastes a multi-line 1-line-per-clip list with no blank lines.
    """
    norm = (raw_text or "").replace("\r\n", "\n").replace("\r", "\n").strip()
    if not norm:
        return []

    if re.search(r"(?:^|\n)[ \t]*={3,}[ \t]*(?:\n|$)", norm):
        parts = [p.strip() for p in re.split(r"(?:^|\n)[ \t]*={3,}[ \t]*(?:\n|$)", norm) if p.strip()]
        return parts

    raw_blocks = [b.strip() for b in re.split(r"\n(?:[ \t]*\n)+", norm) if b.strip()]
    merged: list[str] = []
    for blk in raw_blocks:
        if merged and _H3_CONT_HEADER_RE.match(blk):
            merged[-1] = f"{merged[-1]}\n\n{blk}"
        else:
            merged.append(blk)

    if len(merged) == 1 and not _H3_STRUCTURED_RE.search(merged[0]):
        lines = [ln.strip() for ln in merged[0].split("\n") if ln.strip()]
        if len(lines) >= 2:
            return lines

    return merged


def _expand_concept_offline_fallback(
    concept: str,
    count: int,
    tab: str,
    num_pics: int,
    audio_mode: str,
    start_index: int = 1,
) -> list[str]:
    settings_pool = [
        "ในคาเฟ่ไม้แสงแดดเช้าอุ่นๆ",
        "บนดาดฟ้าตึกสูงยามพระอาทิตย์ตกแสงสีทอง",
        "ในตรอกเมืองญี่ปุ่นยามค่ำคืนที่มีโคมไฟอบอุ่น",
        "ริมชายหาดน้ำทะเลใสยามบ่าย",
        "ในสตูดิโอถ่ายภาพมินิมอลไฟซอฟต์บ็อกซ์นุ่มนวล",
        "กลางสวนดอกไม้ที่มีลมพัดละอองเกสรเบาๆ",
        "ในห้องสมุดคลาสสิกโทนไม้อบอุ่น",
        "ในครัวโมเดิร์นแสงธรรมชาติส่องผ่านหน้าต่าง",
        "ท่ามกลางถนนคนเดินยามเย็นไฟโบเก้ระยิบระยับ",
        "บนระเบียงไม้ริมภูเขาที่มีหมอกจางๆ ยามเช้า",
        "ในห้องแล็บอนาคตดีไซน์คลีนแสงนีออนฟ้าอ่อน",
        "ในร้านหนังสือวินเทจบรรยากาศเงียบสงบ",
    ]
    cameras_pool = [
        "ภาพมีเดียมโคลสอัพ กล้องซูมเข้าช้าๆ",
        "ภาพครึ่งตัวระดับสายตา กล้องแพนกล้องช้าๆ",
        "ภาพมุมกว้างเห็นบรรยากาศรอบตัว กล้องดอลลี่เข้า",
        "ภาพโคลสอัพใบหน้าคมชัด กล้องนิ่งบนขาตั้ง",
        "ภาพเต็มตัวองค์ประกอบภาพยนตร์ กล้องเดินตาม",
        "มุมต่ำเสยขึ้นเล็กน้อยให้ดูโดดเด่น กล้องซูมออกช้าๆ",
    ]
    actions_pool = [
        "หันมามองกล้องแล้วยิ้มอย่างอบอุ่น",
        "กำลังตั้งใจลงมือทำกิจกรรมตรงหน้าอย่างคล่องแคล่ว",
        "ขยับตัวอย่างเป็นธรรมชาติพร้อมแสดงสีหน้ามีความสุข",
        "เงยหน้าขึ้นมองแสงไฟแล้วหัวเราะเบาๆ อย่างอารมณ์ดี",
        "ยื่นของสำคัญมาด้านหน้าพร้อมแววตาเป็นประกาย",
        "เดินเข้ามาหยุดกลางเฟรมอย่างมั่นใจ",
    ]
    quotes_pool = [
        "มาดูกันครับว่าวันนี้จะมีอะไรสนุกๆ บ้าง!",
        "บรรยากาศตรงนี้ดีมากๆ อยากให้ทุกคนได้ลองเลยครับ",
        "ตั้งใจทำเต็มที่เลยครับ รอดูผลลัพธ์กันได้เลย!",
        "มุมนี้สวยมากครับ เก็บไว้เป็นไอเดียได้เลยนะ",
        "พร้อมลุยต่อกันหรือยังครับ ไปกันเลย!",
        "แค่เริ่มต้นวันดีๆ ทุกอย่างก็ราบรื่นแล้วครับ",
    ]

    subj_prefix = (
        "ตัวละครจากรูป 1 และรูป 2 "
        if (tab in ("ref2va", "image") and num_pics >= 2)
        else ("ตัวละครจากรูป 1 " if (tab in ("ref2va", "image") and num_pics == 1) else "")
    )
    out: list[str] = []
    for i in range(count):
        k = start_index - 1 + i
        st = settings_pool[k % len(settings_pool)]
        cm = cameras_pool[(k * 3 + 1) % len(cameras_pool)]
        ac = actions_pool[(k * 5 + 2) % len(actions_pool)]
        qt = quotes_pool[(k * 7 + 3) % len(quotes_pool)]
        if tab == "image":
            item = f"{cm} {subj_prefix}ในธีม {concept} {st} {ac} แสงภาพยนตร์คมชัดรายละเอียดสมจริง"
        elif audio_mode == "none":
            item = f"{cm} {subj_prefix}ถ่ายทอดฉาก {concept} {st} {ac} พร้อมเสียงบรรยากาศสมจริง"
        else:
            item = f"{cm} {subj_prefix}ในคอนเซ็ปต์ {concept} {st} {ac} แล้วพูดว่า \"{qt}\""
        out.append(re.sub(r"\s+", " ", item).strip())
    return out


def _parse_gemini_prompt_list(raw_text: str, expected_n: int) -> list[str]:
    cleaned = (raw_text or "").strip()
    if not cleaned:
        return []
    # Strip markdown ```json ... ``` wrapper if present
    fence_m = re.search(r"```(?:json|text)?\s*([\s\S]*?)```", cleaned, flags=re.IGNORECASE)
    cand = fence_m.group(1).strip() if fence_m else cleaned

    # 1. Try JSON array of strings / objects
    arr_start = cand.find("[")
    arr_end = cand.rfind("]")
    if arr_start != -1 and arr_end > arr_start:
        try:
            parsed = json.loads(cand[arr_start : arr_end + 1])
            if isinstance(parsed, list):
                items: list[str] = []
                for el in parsed:
                    if isinstance(el, str) and el.strip():
                        items.append(strip_leading_item_number(el.strip()))
                    elif isinstance(el, dict):
                        val = str(el.get("prompt") or el.get("scene") or el.get("text") or "").strip()
                        if val:
                            items.append(strip_leading_item_number(val))
                if items:
                    return items[:expected_n]
        except Exception:
            pass

    # 2. Fallback to multi-prompt block / line parser
    items = [strip_leading_item_number(x) for x in parse_multi_prompt_items(cand) if strip_leading_item_number(x)]
    return items[:expected_n]


def expand_concept_to_batch_prompts(
    payload: dict,
    api_key: str,
    model: str = DEFAULT_GEMINI_MODEL,
    provider: str = "gemini",
    base_url: str = "",
) -> dict:
    """
    Expands a single user concept into `count` (1..30 per chunk) distinct, non-repeating
    Thai scene prompts ready to be previewed/edited or auto-compiled per round during batch render.
    """
    concept = str(payload.get("concept") or "").strip()
    if not concept:
        return {"ok": False, "error": "กรุณาพิมพ์คอนเซ็ปต์หลักก่อนให้ AI ช่วยคิดพร้อมต์ครับ"}

    try:
        count = max(1, min(30, int(payload.get("count") or 5)))
    except Exception:
        count = 5
    try:
        start_index = max(1, int(payload.get("start_index") or 1))
    except Exception:
        start_index = 1
    try:
        total_target = max(count, int(payload.get("total_target") or count))
    except Exception:
        total_target = count

    tab = str(payload.get("tab") or "ref2va").strip().lower()
    num_pics = max(0, int(payload.get("num_pics") or 0))
    has_first = bool(payload.get("has_first"))
    duration_s = max(3, int(payload.get("duration_s") or 10))
    audio_mode = str(payload.get("audio_mode") or ("none" if tab == "image" else "generate")).strip().lower()
    avoid_raw = payload.get("avoid_summaries") or []
    avoid_list = [str(x).strip()[:90] for x in avoid_raw if str(x).strip()][-80:]

    active_prov = (provider or "gemini").strip().lower()
    if active_prov not in AI_PROVIDER_PRESETS:
        active_prov = "gemini"
    prov_preset = AI_PROVIDER_PRESETS[active_prov]
    clean_key = (
        sanitize_api_key(api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "")
        if active_prov == "gemini"
        else sanitize_api_key(api_key or "")
    )
    if prov_preset.get("requires_key") and not clean_key:
        fb_items = _expand_concept_offline_fallback(concept, count, tab, num_pics, audio_mode, start_index=start_index)
        return {
            "ok": True,
            "prompts": fb_items,
            "engine": "Offline Concept Variator",
            "offline_fallback": True,
            "note": "สร้างชุดไอเดียด้วยระบบ Offline ในเครื่อง — หากต้องการให้ AI แต่งฉากและบทพูดไม่ซ้ำแบบสร้างสรรค์เต็มรูปแบบ เพิ่ม API Key (Gemini / NVIDIA Build / OpenRouter) หรือเลือก Ollama ได้ที่ ⚙ ตั้งค่าระบบ",
        }

    if tab == "image":
        mode_guide = (
            "- งานภาพนิ่ง (Still Image): บรรยายองค์ประกอบภาพ มุมกล้อง แสง สี ฉากหลัง และท่าทาง/อารมณ์ให้ชัดเจน ห้ามใส่บทพูด\n"
            + (
                f"- มีรูปอ้างอิงแนบอยู่ {num_pics} รูป: ให้กล่าวถึง 'ตัวละครจากรูป 1' (และ 'รูป 2' ถ้ามี) เป็นตัวเอกของทุกภาพ\n"
                if num_pics > 0
                else ""
            )
        )
    elif tab == "t2v":
        mode_guide = (
            f"- งานวิดีโอความยาวประมาณ {duration_s} วินาที (โหมด {'First-Frame ต่อเนื่องจากภาพแรก' if has_first else 'Text-to-Video สร้างฉากใหม่'}):\n"
            "- บรรยายการกระทำต่อเนื่อง มุมกล้อง บรรยากาศ แสง และเสียงประกอบให้เหมาะกับความยาวคลิป\n"
            + (
                "- หากฉากมีตัวละครพูด ให้ใส่ประโยคพูดภาษาไทยสั้นๆ เป็นธรรมชาติในเครื่องหมายคำพูด \"...\" ที่พูดจบพอดีภายในเวลาคลิป\n"
                if audio_mode != "none"
                else "- โหมดปิดเสียงพูด: เน้นการเคลื่อนไหวและภาพที่ทรงพลังโดยไม่ต้องมีบทพูด\n"
            )
        )
    else:
        mode_guide = (
            f"- งานวิดีโอความยาวประมาณ {duration_s} วินาที (โหมด Ref2VA):\n"
            + (
                f"- มีรูปอ้างอิงแนบอยู่ {num_pics} รูป: ให้ระบุ 'ตัวละครจากรูป 1' {'และ รูป 2 ' if num_pics >= 2 else ''}ในทุกพร้อมต์เพื่อให้ระบบล็อกหน้าตัวละครตรงปก\n"
                if num_pics > 0
                else "- บรรยายรูปลักษณ์ตัวเอก ฉาก การกระทำ และมุมกล้องให้ชัดเจนจบในพร้อมต์เดียว\n"
            )
            + (
                "- ใส่บทพูดภาษาไทยสั้นๆ ที่เป็นธรรมชาติและไม่ซ้ำกันในเครื่องหมายคำพูด \"...\" ให้พูดจบพอดีกับความยาวคลิป พร้อมระบุเสียงบรรยากาศ\n"
                if audio_mode != "none"
                else "- โหมดไม่ใช้เสียงพูด: เน้นแอ็กชัน สีหน้า มุมกล้อง และบรรยากาศภาพยนตร์\n"
            )
        )

    avoid_block = ""
    if avoid_list:
        joined_avoid = "\n".join(f"- {a}" for a in avoid_list)
        avoid_block = f"\nห้ามซ้ำกับฉาก/อาชีพ/สถานที่/มุกที่ได้สร้างไปแล้วก่อนหน้านี้โดยเด็ดขาด:\n{joined_avoid}\n"

    sys_prompt = (
        "คุณคือผู้กำกับโฆษณาและนักเขียนบทวิดีโอ AI มืออาชีพของ Tela Studio Pro\n"
        "หน้าที่ของคุณคือรับ 'คอนเซ็ปต์หลัก' จากผู้ใช้ แล้วแตกไอเดียเป็นคำสั่งบรรยายฉาก (Prompt ภาษาไทย) ที่แตกต่างกันทั้งหมด 100% ทุกคลิปไม่ซ้ำฉาก ไม่ซ้ำแอ็กชัน ไม่ซ้ำมุมกล้อง และไม่ซ้ำบทพูด\n"
        f"{mode_guide}"
        "- แต่ละพร้อมต์ต้องเขียนเป็นภาษาไทยล้วนที่อ่านเข้าใจง่าย ยาว 2–4 ประโยคครบองค์ประกอบ (ตัวละคร + สถานที่/แสง + การกระทำ/มุมกล้อง + เสียง/คำพูดถ้ามี) ไม่มีเลขข้อนำหน้า และไม่มีการเว้นบรรทัดภายใน 1 พร้อมต์\n"
        "- ตอบกลับเป็น JSON Array ของ string เท่านั้น เช่น [\"พร้อมต์ที่ 1\", \"พร้อมต์ที่ 2\"] ห้ามใส่คำอธิบายอื่นนอก JSON"
    )
    user_msg = (
        f"คอนเซ็ปต์หลัก: {concept}\n"
        f"ต้องการสร้างชุดนี้จำนวน: {count} พร้อมต์ (ลำดับที่ {start_index} ถึง {start_index + count - 1} จากเป้าหมายทั้งหมด {total_target} คลิป)\n"
        f"{avoid_block}"
        f"กรุณาสร้าง JSON Array ที่มีสมาชิกครบ {count} พร้อมต์ที่ไม่ซ้ำกันเลย:"
    )

    requested_model = (model or prov_preset["default_model"]).strip() or prov_preset["default_model"]
    if active_prov != "gemini":
        eff_base = (base_url or prov_preset["base_url"]).strip().rstrip("/")
        ok_oa, raw_out_oa, err_oa = _call_openai_compat_chat(
            base_url=eff_base,
            api_key=clean_key,
            model=requested_model,
            sys_instruction=sys_prompt,
            user_text=user_msg,
            image_parts=None,
            temperature=0.85,
            max_tokens=4096,
            timeout=45.0,
        )
        if not ok_oa:
            fb_items = _expand_concept_offline_fallback(concept, count, tab, num_pics, audio_mode, start_index=start_index)
            return {
                "ok": True,
                "prompts": fb_items,
                "engine": "Offline Concept Variator",
                "offline_fallback": True,
                "note": f"{prov_preset['label']} ไม่ว่างชั่วคราว ({err_oa}) — สลับใช้ระบบสร้างไอเดีย Offline ในเครื่องให้อัตโนมัติ",
            }
        items = _parse_gemini_prompt_list(raw_out_oa, count)
        if len(items) < count:
            items.extend(
                _expand_concept_offline_fallback(
                    concept,
                    count - len(items),
                    tab,
                    num_pics,
                    audio_mode,
                    start_index=start_index + len(items),
                )
            )
        return {
            "ok": True,
            "prompts": items[:count],
            "engine": f"{prov_preset['label']} ({requested_model})",
        }

    models_to_try = [requested_model] + [m for m in FALLBACK_GEMINI_MODELS if m != requested_model]
    req_body = {
        "system_instruction": {"parts": [{"text": sys_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_msg}]}],
        "generationConfig": {
            "temperature": 0.85,
            "maxOutputTokens": 8192,
            "responseMimeType": "application/json",
        },
    }
    encoded_body = json.dumps(req_body).encode("utf-8")

    data = None
    use_model = requested_model
    for idx, cand_m in enumerate(models_to_try):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{cand_m}:generateContent"
        req = urllib.request.Request(
            url,
            data=encoded_body,
            headers={
                "Content-Type": "application/json; charset=utf-8",
                "x-goog-api-key": clean_key,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=35.0) as resp:
                raw_resp = resp.read().decode("utf-8", errors="replace")
                data = json.loads(raw_resp)
                use_model = cand_m
                break
        except urllib.error.HTTPError as e:
            if e.code in (404, 429, 500, 502, 503, 504) and idx + 1 < len(models_to_try):
                continue
            fb_items = _expand_concept_offline_fallback(concept, count, tab, num_pics, audio_mode, start_index=start_index)
            return {
                "ok": True,
                "prompts": fb_items,
                "engine": "Offline Concept Variator",
                "offline_fallback": True,
                "note": f"Gemini API ไม่ว่างชั่วคราว ({_parse_gemini_http_error(e)}) — สลับใช้ระบบสร้างไอเดีย Offline ในเครื่องให้อัตโนมัติ",
            }
        except Exception as e:
            if idx + 1 < len(models_to_try):
                continue
            fb_items = _expand_concept_offline_fallback(concept, count, tab, num_pics, audio_mode, start_index=start_index)
            return {
                "ok": True,
                "prompts": fb_items,
                "engine": "Offline Concept Variator",
                "offline_fallback": True,
                "note": f"เชื่อมต่อ Gemini API ไม่สำเร็จ ({e}) — สลับใช้ระบบสร้างไอเดีย Offline ในเครื่องให้อัตโนมัติ",
            }

    candidates = (data or {}).get("candidates") or []
    parts_out = (candidates[0].get("content", {}).get("parts") or []) if candidates else []
    raw_out = "".join(str(p.get("text") or "") for p in parts_out if "text" in p).strip()
    items = _parse_gemini_prompt_list(raw_out, count)

    if len(items) < count:
        extra_fb = _expand_concept_offline_fallback(
            concept,
            count - len(items),
            tab,
            num_pics,
            audio_mode,
            start_index=start_index + len(items),
        )
        items.extend(extra_fb)

    return {
        "ok": True,
        "prompts": items[:count],
        "engine": f"Gemini ({use_model})",
    }
