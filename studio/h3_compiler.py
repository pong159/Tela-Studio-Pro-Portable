import base64
import json
import math
import mimetypes
import os
import re
import time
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

    # Use MiniMax-H3's official full English language name (`<d>[Thai] ...</d>`) matching `[English]` / `[Chinese]`
    th_tag = "Thai"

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
    # People & Roles (default to ethnic Thai subjects for Thai prompts unless overridden by non-Thai words/refs)
    ("พนักงานสาว", "the young Thai female cafe staff member behind the counter"),
    ("พนักงานชาย", "the young Thai male staff member behind the counter"),
    ("พนักงาน", "the Thai staff member behind the counter"),
    ("บาริสต้า", "the Thai barista behind the counter"),
    ("ลูกค้า", "the Thai customer"),
    ("หญิงสาวสวย", "the young Thai woman"),
    ("ผู้หญิงสาว", "the young Thai woman"),
    ("หญิงสาว", "the young Thai woman"),
    ("ผู้หญิง", "the Thai woman"),
    ("ชายหนุ่ม", "the young Thai man"),
    ("ผู้ชาย", "the Thai man"),
    ("เด็กผู้หญิง", "the young Thai girl"),
    ("เด็กผู้ชาย", "the young Thai boy"),
    ("ชายชรา", "the elderly Thai man"),
    ("หญิงชรา", "the elderly Thai woman"),
    ("คุณยาย", "the elderly Thai woman"),
    ("คุณตา", "the elderly Thai man"),
    ("ตัวละคร", "the young Thai person"),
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


def _strip_phantom_thai_ref_mentions(raw_thai: str) -> str:
    """
    When 0 reference images are actually attached, replaces accidental template mentions like
    'ตัวละครจากรูป 1' / 'หญิงสาวจากรูป 1' / 'จากรูป 1' with explicit ethnic Thai character descriptions
    so the compiler and LLM never emit phantom `<Picture 1>` headers or unspecified Western faces.
    """
    s = raw_thai
    has_male = bool(re.search(r"(ครับ|คับ|ผม\b)", s))
    has_female = bool(re.search(r"(ค่ะ|คะ|นะคะ|หนู\b|ดิฉัน)", s))
    default_person = (
        "ชายหนุ่มชาวไทย"
        if (has_male and not has_female)
        else ("หญิงสาวชาวไทย" if (has_female and not has_male) else "คนไทยวัยหนุ่มสาว")
    )
    s = re.sub(
        r"(หญิงสาว|ผู้หญิง)\s*จาก\s*(?:ref|รูปที่|รูป|ภาพที่|ภาพ|เรฟ)\s*\d+",
        "หญิงสาวชาวไทย",
        s,
        flags=re.IGNORECASE,
    )
    s = re.sub(
        r"(ชายหนุ่ม|ผู้ชาย)\s*จาก\s*(?:ref|รูปที่|รูป|ภาพที่|ภาพ|เรฟ)\s*\d+",
        "ชายหนุ่มชาวไทย",
        s,
        flags=re.IGNORECASE,
    )
    s = re.sub(
        r"ตัวละคร\s*จาก\s*(?:ref|รูปที่|รูป|ภาพที่|ภาพ|เรฟ)\s*\d+",
        default_person,
        s,
        flags=re.IGNORECASE,
    )
    s = re.sub(
        r"จาก\s*(?:ref|รูปที่|รูป|ภาพที่|ภาพ|เรฟ)\s*\d+",
        "ชาวไทย",
        s,
        flags=re.IGNORECASE,
    )
    s = re.sub(r"\(\s*(?:ref|รูปที่|รูป|ภาพที่|ภาพ|เรฟ)\s*\d+\s*\)", "", s, flags=re.IGNORECASE)
    return re.sub(r"\s{2,}", " ", s).strip()


_USER_MUSIC_REQ_RE = re.compile(
    r"(?:เพลง|ดนตรี|ซาวด์แทร็ก|เมโลดี้|กีตาร์|เปียโน|ไวโอลิน|\bmusic\b|\bbgm\b|\bscore\b|\bsoundtrack\b|\bmelody\b|\bguitar\b|\bpiano\b|\binstrumental\b)",
    flags=re.IGNORECASE,
)


def normalize_h3_dialogue_and_phantom_refs(
    prompt_text: str,
    actual_attached_pics: int = -1,
    raw_user_text: str = "",
    enforce_verbatim_quotes: bool = False,
) -> str:
    """
    1. Enforces MiniMax-H3's official full English language tags `<d>[Thai] ...</d>` and `<d>[English] ...</d>`
       (upgrading any legacy `<d>[TH] ...` or `<d>[EN] ...` tags), removes syllable-fragmenting ASCII hyphens `-`
       between Thai characters inside `<d>...</d>`, and optionally restores verbatim user-quoted Thai dialogue.
    2. Prevents premature Thai syllable truncation by replacing `closes his/her lips` right after `</d>` and
       forcing `non_diegetic_music: N/A` on Thai speech clips unless background music was explicitly requested.
    3. If `actual_attached_pics == 0`, strips hallucinated `For the target video... <Picture 1>` / `How the reference pictures align...`
       headers and replaces phantom `shown in <Picture 1>` phrases with explicit ethnic Thai character descriptions.
    """
    if not prompt_text:
        return prompt_text
    out = re.sub(r"<d>\s*\[(?:TH|th|ไทย|thai)\]\s*", "<d>[Thai] ", prompt_text)
    out = re.sub(r"<d>\s*\[(?:EN|en)\]\s*", "<d>[English] ", out)

    def _clean_dialogue_inner(m: re.Match) -> str:
        inner = m.group(1).strip()
        if THAI_CHAR_RE.search(inner):
            inner = re.sub(r"[ \t]{2,}", " ", inner).strip()
            if not inner.startswith("["):
                return f"<d>[Thai] {inner}</d>"
            return f"<d>{inner}</d>"
        return m.group(0)

    out = re.sub(r"<d>([\s\S]*?)</d>", _clean_dialogue_inner, out)

    if enforce_verbatim_quotes and raw_user_text and "<d>[Thai]" in out:
        spoken_quotes = [
            m_q.group(1).strip()
            for m_q in re.finditer(
                r"(?:พูด|บอก|ถาม|ตอบ|กระซิบ|ตะโกน|ทัก|เอ่ย)?[^\n\"“]{0,24}?ว่า\s*[\"“]([^\"”\n]*[\u0E00-\u0E7F][^\"”\n]*)[\"”]",
                raw_user_text,
            )
            if m_q.group(1).strip()
        ]
        th_d_matches = list(re.finditer(r"<d>\[Thai\]\s*([\s\S]*?)</d>", out))
        if spoken_quotes and len(spoken_quotes) == len(th_d_matches):
            q_iter = iter(spoken_quotes)
            out = re.sub(
                r"<d>\[Thai\]\s*([\s\S]*?)</d>",
                lambda _m: f"<d>[Thai] {next(q_iter)}</d>",
                out,
            )

    if "<d>[Thai]" in out:
        # Keep non_diegetic_music = N/A on Thai dialogue clips unless user explicitly asked for music/BGM
        music_check_src = raw_user_text.strip()
        if music_check_src and not _USER_MUSIC_REQ_RE.search(music_check_src):
            out = re.sub(
                r"(\bnon_diegetic_music:[ \t]*\n?[ \t]*)(?!N/A\b)[^\n|]+",
                r"\1N/A",
                out,
            )

    if actual_attached_pics == 0:
        out = re.sub(
            r"^\s*(?:For the target video,\s*at\s+[0-9.]+\s+seconds[^\n]*\n+|How the reference pictures align with the target video[^\n]*\n+)",
            "",
            out,
            flags=re.IGNORECASE,
        )
        out = re.sub(
            r"\b(?:the|a)\s+(young\s+|middle-aged\s+|elderly\s+)?(?:Thai\s+)?(man|woman|person|girl|boy|character)\s+shown\s+in\s+<?Picture\s+\d+>?(?:,\s*exactly as (?:he|she|they) appears? there,?)?",
            lambda m: f"a {(m.group(1) or '')}Thai {m.group(2)} with natural Southeast-Asian Thai features",
            out,
            flags=re.IGNORECASE,
        )
        out = re.sub(
            r",?\s*preserving (?:his|her|their) appearance(?:,\s*clothing)?(?:,\s*seat position)?(?:,?\s*and [^.]+?)?(?=[.,])",
            "",
            out,
            flags=re.IGNORECASE,
        )
        out = re.sub(r"\s*from\s+<?Picture\s+\d+>?", "", out, flags=re.IGNORECASE)
        out = re.sub(r"<?Picture\s+\d+>?", "the Thai subject", out, flags=re.IGNORECASE)
    return out.strip()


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


def _fmt_mmss(sec: float) -> str:
    sec_c = max(0.0, float(sec))
    mm = int(sec_c // 60)
    ss = sec_c - mm * 60
    return f"{mm:02d}:{ss:06.3f}"


def _estimate_dialogue_timing(raw_text: str, duration_s: int) -> dict:
    """Estimate when spoken dialogue finishes inside `duration_s` so post-speech silence can be explicitly timestamped."""
    dur = max(3, int(duration_s or 8))
    quotes: list[str] = []
    for m in re.finditer(r"<d>(?:\[[^\]]+\]\s*)?([^<]+)</d>", raw_text or ""):
        q = m.group(1).strip()
        if q:
            quotes.append(q)
    if not quotes:
        for m in re.finditer(r"[\"“]([^\"”\n]{2,300})[\"”]", raw_text or ""):
            q = m.group(1).strip()
            if q and (THAI_CHAR_RE.search(q) or len(q.split()) >= 2):
                quotes.append(q)
    if not quotes:
        return {
            "has_dialogue": False,
            "est_speech_s": 0.0,
            "speech_end_s": 0.0,
            "remaining_silent_s": float(dur),
        }
    total_s = 0.5  # natural opening lead-in
    for idx, q in enumerate(quotes):
        if THAI_CHAR_RE.search(q):
            thai_letters = len(re.findall(r"[\u0E01-\u0E2E\u0E30-\u0E46]", q))
            line_s = max(1.6, thai_letters / 10.5 + 0.5)
        else:
            words = max(1, len(q.split()))
            line_s = max(1.6, words / 2.6 + 0.5)
        total_s += line_s + (0.45 if idx > 0 else 0.0)
    est_s = round(total_s, 1)
    speech_end_s = min(round(float(dur), 1), max(2.0, est_s))
    remaining_silent_s = max(0.0, round(float(dur) - speech_end_s, 1))
    return {
        "has_dialogue": True,
        "est_speech_s": est_s,
        "speech_end_s": speech_end_s,
        "remaining_silent_s": remaining_silent_s,
    }


def _split_into_narrative_shots(
    working_text: str,
    duration_s: int,
    allow_cuts: bool,
    requested_shots: int = 0,
    has_trailing_silence: bool = False,
) -> list[str]:
    """
    §6 PACING & SHOTS:
    - If `requested_shots` is explicitly set (1..5), honor that exact shot count.
    - Otherwise (auto): FL2VA or clips <= 6s -> [Shot 1]; clips > 6s -> break cleanly into 2-4 shots
      (and add a silent closing beat when dialogue finishes early so H3 doesn't babble in leftover time).
    """
    explicit = [
        s.strip()
        for s in re.split(r"(?:\n\s*\n|(?:^|\s)(?:ช็อตที่|ช็อต|Shot)\s*\d+\s*[:.-]?)", working_text, flags=re.IGNORECASE)
        if s and s.strip()
    ]
    if requested_shots == 1:
        return [" ".join(explicit)] if explicit else [working_text]

    if requested_shots >= 2:
        target_n = min(5, requested_shots)
        if len(explicit) >= target_n:
            return explicit[:target_n]
        one = " ".join(explicit) if explicit else working_text
        parts: list[str] = []
        if len(explicit) >= 2:
            parts = list(explicit)
        elif "__DLG_" in one:
            tokens = re.split(r"(__DLG_\d+__)", one)
            cur = ""
            for tok in tokens:
                if re.match(r"^__DLG_\d+__$", tok):
                    cur = (cur + " " + tok).strip()
                    parts.append(cur)
                    cur = ""
                else:
                    cur = (cur + " " + tok).strip()
            if cur and len(re.sub(r"\s+", "", cur)) >= 4:
                parts.append(cur)
        else:
            parts = [p.strip() for p in re.split(r"(?:จากนั้น|ต่อมา|สักพัก|แล้วจึง|(?=เลยเข้าไป)|,|;)", one) if p and p.strip()]
        if not parts:
            parts = [one]
        while len(parts) > target_n:
            parts[-2] = (parts[-2] + " " + parts[-1]).strip()
            parts.pop()
        silent_pad = (
            "Remains completely silent with lips gently closed in a calm natural expression, no further speech or vocalization, only quiet ambient sound continuing."
            if "__DLG_" in working_text
            else "Continues the natural motion smoothly from a complementary camera angle with authentic ambient sound."
        )
        while len(parts) < target_n:
            parts.append(silent_pad)
        return parts[:target_n]

    if not allow_cuts or duration_s <= 6:
        return [" ".join(explicit)] if explicit else [working_text]
    if len(explicit) >= 2:
        return explicit[:5]

    # Auto-split a single long paragraph around dialogue placeholders (`__DLG_k__`) and trailing post-dialogue action
    one = explicit[0] if explicit else working_text
    if "__DLG_" in one:
        parts = []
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
        if len(parts) == 1 and has_trailing_silence:
            parts.append("Remains completely silent with lips gently closed in a calm natural expression, no further speech or vocalization, only quiet ambient sound continuing.")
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

    num_pics = int(payload.get("num_pics") or 0)
    num_vids = int(payload.get("num_vids") or 0)
    num_refmods = int(payload.get("num_refmods") or 0)
    has_first = bool(payload.get("has_first"))
    has_last = bool(payload.get("has_last"))
    actual_attached_pics = num_pics + (1 if has_first else 0) + (1 if has_last else 0) + num_refmods

    # Avoid double-wrapping an already compiled H3 prompt (still bind <Audio 1..N> and normalize <d>[Thai] + phantom refs)
    if (
        "subject_definitions:" in raw_input
        or "integrated_multimodal_description:" in raw_input
        or raw_input.startswith("How the reference pictures align with the target video")
        or raw_input.startswith("For the target video, at 0.00 seconds into the target video")
    ):
        norm_in = normalize_h3_dialogue_and_phantom_refs(raw_input, actual_attached_pics)
        patched, mod = ensure_audio_ref_bindings(norm_in, num_auds)
        changed = mod or (patched != raw_input)
        return {"ok": True, "prompt": patched, "already_formatted": not changed, "skill_dir": skill_dir_str}

    tab = (payload.get("tab") or "ref2va").strip()
    image_engine = str(payload.get("image_engine") or "").strip().lower()
    ckpt_low = str(payload.get("checkpoint") or "").strip().lower()
    snapback_on = bool(payload.get("snapback", True))
    is_ideogram = tab == "image" and (image_engine == "ideogram" or "ideogram" in ckpt_low)
    remake_mode = (bool(payload.get("remake_mode")) or ("viggle" in ckpt_low)) and tab != "image"
    is_viggle_edit = remake_mode and ("edit" in ckpt_low)
    ui_duration_s = max(3, int(payload.get("duration_s") or 15))

    if actual_attached_pics == 0 and num_vids == 0:
        raw_input = _strip_phantom_thai_ref_mentions(raw_input)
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

    # Only honor inline `รูป 1` / `ref1` mentions when at least 1 actual reference picture/refmod is attached!
    max_mentioned_pic = max(
        [0, *entities.keys()]
        + [int(x) for x in re.findall(r"(?:ref|รูปที่|รูป|ภาพที่|ภาพ|เรฟ)\s*([1-9])", cleaned_input, flags=re.IGNORECASE)]
    )
    eff_pics = max(num_pics, max_mentioned_pic) if (num_pics > 0 or num_refmods > 0) else 0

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

    # Split into shots per §6 (respecting explicit shot_count 1..5 if requested)
    try:
        req_shots = max(0, min(5, int(payload.get("shot_count") or 0)))
    except Exception:
        req_shots = 0
    dlg_timing = _estimate_dialogue_timing(raw_input, duration_s)
    user_asked_cuts = bool(re.search(r"(?:ช็อตที่|ช็อต|Shot)\s*\d+", raw_input, flags=re.IGNORECASE))
    allow_cuts = (req_shots >= 2) or (active_mode not in {"fl2va", "l2va", "image"}) or user_asked_cuts
    raw_shot_segments = _split_into_narrative_shots(
        text_no_dlg,
        duration_s,
        allow_cuts=allow_cuts,
        requested_shots=req_shots,
        has_trailing_silence=bool(dlg_timing["has_dialogue"] and dlg_timing["remaining_silent_s"] >= 1.5),
    )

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
                spk_noun = "the young Thai woman"
            elif g == "M":
                spk_noun = "the young Thai man"
            else:
                spk_noun = "the Thai speaker"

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
                else f"(S{spk_num}) {dlg['verb']}: <d>[English] {dlg['speech']}</d>"
            )
            closing_clause = f"{pron_cap} finishes speaking clearly, closes {poss} lips naturally, and remains completely silent with no further speech."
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
    # If single-shot clip has dialogue that ends well before clip end, anchor the post-speech silence explicitly by timestamp
    if (
        len(compiled_pairs) == 1
        and active_mode != "image"
        and dlg_timing["has_dialogue"]
        and dlg_timing["remaining_silent_s"] >= 1.5
    ):
        c0, a0 = compiled_pairs[0]
        a0_clean = a0.rstrip(".")
        a0_with_ts = (
            f"{a0_clean}. From {_fmt_mmss(dlg_timing['speech_end_s'])} to {_fmt_mmss(duration_s)}, "
            f"all characters keep their lips closed in complete vocal silence with no further speech or vocalization, "
            f"holding a calm natural expression while only quiet ambient sound continues."
        )
        compiled_pairs[0] = (c0, a0_with_ts)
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

    num_pics_early = int(payload.get("num_pics") or 0)
    num_vids_early = int(payload.get("num_vids") or 0)
    num_refmods_early = int(payload.get("num_refmods") or 0)
    has_first_early = bool(payload.get("has_first"))
    has_last_early = bool(payload.get("has_last"))
    actual_attached_pics = num_pics_early + (1 if has_first_early else 0) + (1 if has_last_early else 0) + num_refmods_early

    # Avoid double-wrapping an already compiled H3 prompt (still bind <Audio 1..N> and normalize <d>[Thai] + phantom refs)
    if (
        "subject_definitions:" in raw_input
        or "integrated_multimodal_description:" in raw_input
        or raw_input.startswith("How the reference pictures align with the target video")
        or raw_input.startswith("For the target video, at 0.00 seconds into the target video")
    ):
        norm_in = normalize_h3_dialogue_and_phantom_refs(raw_input, actual_attached_pics)
        patched, mod = ensure_audio_ref_bindings(norm_in, num_auds)
        changed = mod or (patched != raw_input)
        return {
            "ok": True,
            "prompt": patched,
            "already_formatted": not changed,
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

    if actual_attached_pics == 0 and num_vids == 0:
        raw_input = _strip_phantom_thai_ref_mentions(raw_input)

    max_mentioned_pic = max(
        [0] + [int(x) for x in re.findall(r"(?:ref|รูปที่|รูป|ภาพที่|ภาพ|เรฟ)\s*([1-9])", raw_input, flags=re.IGNORECASE)]
    )
    eff_pics = max(num_pics, max_mentioned_pic) if (num_pics > 0 or num_refmods > 0) else 0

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
            "  4. `detailed_description:` (style opening sentence first, then each `[Shot N]` on its own line, following all §3 `<d>[Thai] ...</d>` full language name + native Thai accent + jaw/lip rules and §4 4-phrase camera rules with zero adverbs!)\n"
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
            "- ZERO ATTACHED IMAGES: There are NO `<Picture N>` or `<Subject N>` files attached. NEVER emit `For the target video...`, NEVER emit `How the reference pictures align...`, and NEVER write `<Picture 1>` or `<Subject 1>`. Open directly at `integrated_multimodal_description:`.\n"
            "- Keep all `[Shot 1] ... [Shot N] ...` sentences running in ONE single paragraph inside `integrated_multimodal_description:` with NO line breaks inside that field.\n"
            "- Explicit Thai character appearance: Since 0 reference photos are attached, explicitly describe every human subject's ethnic Thai / Southeast-Asian appearance, warm natural Thai skin tone, dark hair, age, and contemporary Thai clothing in `[Shot 1]`.\n"
            "- Whenever the user includes or asks for Thai dialogue, use `<d>[Thai] ...</d>` (full language word `[Thai]`, NEVER `[TH]`), assign explicit speaker ID `(S1)` (and `(S2)` for 2 speakers) right before `speaks: <d>[Thai] ...</d>`, copy 100% of every quoted Thai word and polite particle (`ครับ`, `ค่ะ`, `เลยค่ะ`, `วันนี้`, `จัง`) verbatim with ZERO omitted words and ZERO hyphens (`-`) between Thai words, and set `non_diegetic_music: N/A` unless the user explicitly requested background music."
        )

    try:
        req_shots = max(0, min(5, int(payload.get("shot_count") or 0)))
    except Exception:
        req_shots = 0
    dlg_timing = _estimate_dialogue_timing(raw_input, eff_dur)
    is_video_mode = active_mode not in ("IMAGE_STILL", "IDEOGRAM_IMAGE", "VIGGLE_REMAKE")

    shot_count_directive = ""
    if is_video_mode:
        if req_shots == 1:
            shot_count_directive = (
                f"\n- MANDATORY SHOT COUNT (USER SELECTED): EXACTLY 1 SHOT (`[Shot 1]` ONLY — single continuous take for the entire {eff_dur}s clip; DO NOT add `[Shot 2]`)."
            )
        elif req_shots >= 2:
            ts_examples = ", ".join(
                f"[Shot {k + 1}] At {_fmt_mmss(round((eff_dur * k) / req_shots, 1))}"
                for k in range(1, req_shots)
            )
            shot_count_directive = (
                f"\n- MANDATORY SHOT COUNT (USER SELECTED): EXACTLY {req_shots} SHOTS (`[Shot 1]` through `[Shot {req_shots}]`) across the {eff_dur}s clip, "
                f"with strictly increasing explicit timestamps (e.g., {ts_examples}) and alternating shot sizes/angles. Never merge into a single take."
            )
        else:
            shot_count_directive = (
                f"\n- SHOT COUNT (AUTO): For clips <= 6s use `[Shot 1]`; for clips > 6s ({eff_dur}s) break naturally into 2–4 timed shots (`[Shot 1]` untimed, subsequent shots `[Shot 2] At MM:SS.mmm, ...`) with strictly increasing timestamps."
            )

    speech_timestamp_directive = ""
    if is_video_mode and dlg_timing["has_dialogue"]:
        end_mmss = _fmt_mmss(dlg_timing["speech_end_s"])
        dur_mmss = _fmt_mmss(eff_dur)
        rem_s = dlg_timing["remaining_silent_s"]
        if req_shots == 1 or rem_s < 1.5:
            post_speech_rule = (
                f"Inside `[Shot 1]`, explicitly anchor the post-speech silence by timestamp: "
                f"`From {end_mmss} to {dur_mmss}, the speaker keeps lips gently closed in complete vocal silence with no further speech or vocalization, holding a calm natural expression while only quiet ambient sound continues.`"
            )
        else:
            post_speech_rule = (
                f"Right after the dialogue finishes around {end_mmss}, CUT to a SILENT reaction / cutaway / detail shot at `[Shot 2] At {end_mmss}, ...` "
                f"(and any remaining shots up to {dur_mmss}) where NO character speaks — explicitly state `with lips gently closed and complete vocal silence (zero further dialogue or vocalization); only the quiet ambient soundscape continues until {dur_mmss}`."
            )
        speech_timestamp_directive = (
            f"\n- EXPLICIT SPEECH TIMESTAMPS & ANTI-GIBBERISH POST-SPEECH SILENCE (CRITICAL — PREVENTS FOREIGN BABBLING IN LEFTOVER TIME): "
            f"The quoted dialogue is estimated to take ~{dlg_timing['est_speech_s']:.1f}s (ending around {end_mmss}) inside this {eff_dur}s clip ({rem_s:.1f}s remaining). "
            f"Have `(S1)` begin speaking promptly near 00:00.500 (no long silent intro), state right after `</d>` that the speaker finishes the final word clearly, closes their lips naturally, and stops speaking completely. "
            f"{post_speech_rule}"
        )

    sys_instruction = (
        f"{skill_md_text}\n\n"
        + (f"{extra_refs_text}\n\n" if extra_refs_text else "")
        + "=== TELA STUDIO PRO SINGLE-CLIP EXECUTION CONTEXT ===\n"
        "- Always execute §3.A (Single Clip): output ONE final ready-to-paste MiniMax-H3 prompt inside ONE ```text code block immediately. Never output a multi-unit planning table and never ask clarifying questions.\n"
        "- THAI CULTURAL & SUBJECT CONSISTENCY: Whenever the user's request is in Thai or set in Thailand (e.g., Bangkok, Yaowarat, Chiang Mai, Thai market, Thai cafe, Thai street food, or Thai dialogue) and does NOT explicitly specify a different nationality or attach a non-Thai reference face, ALWAYS explicitly describe human subjects as ethnic Thai or Thai-Chinese (e.g., 'a middle-aged Thai-Chinese street-food vendor', 'a young Thai woman in her mid-20s', 'two young Thai friends') with authentic Thai/Southeast-Asian facial features, everyday Thai clothing, and authentic Thai setting details — NEVER drift into South Asian/Indian, Western, or mismatched ethnicities.\n"
        "- 100% COMPLETE THAI SPEECH CLARITY: Copy user-provided Thai quotes 100% verbatim inside `<d>[Thai] ...</d>` (never shorten, skip words, or hyphenate Thai syllables), insert natural Thai phrase spaces between logical clauses (e.g., `เช้านี้อากาศดี และของกินน่าอร่อย ทุกอย่างเลยค่ะ` instead of jamming 40+ Thai characters with zero spaces so BPE never merges across word boundaries), always include explicit speaker ID `(S1)` (and `(S2)` for 2 speakers) right before `speaks: <d>[Thai] ...</d>`, keep `overall_soundscape:` subtle, quiet, and strictly NON-VOCAL during speech (NEVER include distant vendors chatting, crowd talking, or background voices in `overall_soundscape`), and ALWAYS output `non_diegetic_music: N/A` on dialogue clips unless the user explicitly requested background music/BGM.\n"
        f"{mode_directive}{shot_count_directive}{speech_timestamp_directive}"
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
        else (
            f"Target clip duration: {eff_dur} seconds.\n"
            + (f"Requested shot count: EXACTLY {req_shots} {'shot' if req_shots == 1 else 'shots'}.\n" if req_shots >= 1 else "")
        )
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
        compiled_prompt = normalize_h3_dialogue_and_phantom_refs(
            compiled_prompt, actual_attached_pics, raw_user_text=raw_input, enforce_verbatim_quotes=True
        )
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
    compiled_prompt = normalize_h3_dialogue_and_phantom_refs(
        compiled_prompt, actual_attached_pics, raw_user_text=raw_input, enforce_verbatim_quotes=True
    )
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
        "- บริบทสังคมไทย (สำคัญมาก): หากคอนเซ็ปต์หลักไม่ได้ระบุเชื้อชาติหรือประเทศอื่นไว้ และไม่ได้ใส่รูปชาวต่างชาติ ให้ระบุตัวละครคนชัดเจนว่าเป็น 'ชาวไทย' (เช่น ชายหนุ่มชาวไทย, หญิงสาวชาวไทย, พ่อค้าชาวไทย) และวางฉากในบรรยากาศเมืองไทยที่สมจริง ไม่หลุดเป็นฝรั่งหรืออินเดีย\n"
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


_DIRECTOR_LANG_NAMES = {
    "en": "English",
    "th": "Thai (ภาษาไทย)",
    "zh": "Simplified Chinese (简体中文)",
    "ja": "Japanese (日本語)",
    "ko": "Korean (한국어)",
    "es": "Spanish (Español)",
    "pt": "Portuguese (Português)",
    "ru": "Russian (Русский)",
    "vi": "Vietnamese (Tiếng Việt)",
    "id": "Indonesian (Bahasa Indonesia)",
    "th_en": "Bilingual Thai + English (ภาษาไทยคู่ภาษาอังกฤษ)",
}


def _call_active_llm_json(
    sys_prompt: str,
    user_msg: str,
    api_key: str,
    model: str = DEFAULT_GEMINI_MODEL,
    provider: str = "gemini",
    base_url: str = "",
    temperature: float = 0.75,
    max_tokens: int = 2048,
) -> tuple[bool, dict | list | None, str, str]:
    """Shared lightweight JSON caller across Gemini / NVIDIA Build / OpenRouter / Ollama."""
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
        return False, None, "Offline", "no_api_key"

    requested_model = (model or prov_preset["default_model"]).strip() or prov_preset["default_model"]
    raw_out = ""
    engine_lbl = ""

    if active_prov != "gemini":
        eff_base = (base_url or prov_preset["base_url"]).strip().rstrip("/")
        ok_oa, raw_oa, err_oa = _call_openai_compat_chat(
            base_url=eff_base,
            api_key=clean_key,
            model=requested_model,
            sys_instruction=sys_prompt,
            user_text=user_msg,
            image_parts=None,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=35.0,
        )
        if not ok_oa:
            return False, None, "Offline", err_oa
        raw_out = raw_oa
        engine_lbl = f"{prov_preset['label']} ({requested_model})"
    else:
        models_to_try = [requested_model] + [m for m in FALLBACK_GEMINI_MODELS if m != requested_model]
        req_body = {
            "system_instruction": {"parts": [{"text": sys_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_msg}]}],
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_tokens,
                "responseMimeType": "application/json",
            },
        }
        encoded = json.dumps(req_body).encode("utf-8")
        data = None
        use_model = requested_model
        last_err = "request_failed"
        for idx, cand_m in enumerate(models_to_try):
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{cand_m}:generateContent"
            req = urllib.request.Request(
                url,
                data=encoded,
                headers={"Content-Type": "application/json; charset=utf-8", "x-goog-api-key": clean_key},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=30.0) as resp:
                    data = json.loads(resp.read().decode("utf-8", errors="replace"))
                    use_model = cand_m
                    break
            except urllib.error.HTTPError as e:
                last_err = _parse_gemini_http_error(e)
                if e.code in (404, 429, 500, 502, 503, 504) and idx + 1 < len(models_to_try):
                    continue
                return False, None, "Offline", last_err
            except Exception as e:
                last_err = str(e)
                if idx + 1 < len(models_to_try):
                    continue
                return False, None, "Offline", last_err
        if not data:
            return False, None, "Offline", last_err
        cands = data.get("candidates") or []
        parts = (cands[0].get("content", {}).get("parts") or []) if cands else []
        raw_out = "".join(str(p.get("text") or "") for p in parts if "text" in p).strip()
        engine_lbl = f"Gemini ({use_model})"

    # Strip optional markdown json fences and parse
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_out.strip(), flags=re.IGNORECASE).strip()
    try:
        return True, json.loads(cleaned), engine_lbl, ""
    except Exception:
        m = re.search(r"(\{[\s\S]*\}|\[[\s\S]*\])", cleaned)
        if m:
            try:
                return True, json.loads(m.group(1)), engine_lbl, ""
            except Exception:
                pass
    return False, None, engine_lbl or "Offline", "invalid_json"


def director_pitch_treatments(
    payload: dict,
    api_key: str,
    model: str = DEFAULT_GEMINI_MODEL,
    provider: str = "gemini",
    base_url: str = "",
) -> dict:
    """Generates 3 distinct cinematic directorial treatments (Cinematic / Viral Hook / Artistic) from a brief seed."""
    concept = str(payload.get("concept") or "").strip()
    room = str(payload.get("room") or "video").strip().lower()
    lang = str(payload.get("lang") or "en").strip().lower()
    if lang not in _DIRECTOR_LANG_NAMES:
        lang = "en"
    lang_name = _DIRECTOR_LANG_NAMES[lang]
    is_img = room == "image"

    if not concept:
        concept = "บาริสต้าเทลาเต้อาร์ตในร้านกาแฟแสงเช้า" if lang == "th" else "a barista pouring latte art in a sunlit morning cafe"

    def _offline_pitches() -> list[dict]:
        if lang == "th":
            return [
                {
                    "id": "cinematic",
                    "badge": "🎬 ภาพยนตร์สมจริง",
                    "title": "โทนหนังใหญ่ แสงธรรมชาติ",
                    "prompt": f"{concept} แสงแดดสีทองยามเย็นส่องเฉียงผ่านหมอกบางๆ กล้องแพนตามอย่างนุ่มนวล เลนส์ 50mm ฉากหลังละลายนุ่มลึก"
                    + ("" if is_img else " พร้อมเสียงบรรยากาศสมจริง"),
                },
                {
                    "id": "viral",
                    "badge": "⚡ หยุดนิ้วไวรัล",
                    "title": "เปิดฉากกระชับ จังหวะชวนดูต่อ",
                    "prompt": f"มุมโคลสอัพจัดจ้านของ {concept} เผยรายละเอียดคมชัดและจังหวะการเคลื่อนไหวที่สะดุดตาตั้งแต่เฟรมแรก โทนสีสดคมชัดตัดกันเด่น"
                    + ("" if is_img else " กล้องดอลลี่ซูมเข้าเร็วพร้อมเสียงซาวด์เอฟเฟกต์ชัดเจน"),
                },
                {
                    "id": "artistic",
                    "badge": "🎨 อาร์ตสตูดิโอ",
                    "title": "แสงนีออน & องค์ประกอบศิลป์",
                    "prompt": f"{concept} ในบรรยากาศสไตล์สตูดิโออาร์ต แสงขอบริมไลต์สีฟ้า-อำพันตัดเงาลึก องค์ประกอบภาพสมมาตรประณีต ราวกับภาพโปสเตอร์งานศิลป์",
                },
            ]
        return [
            {
                "id": "cinematic",
                "badge": "🎬 Cinematic",
                "title": "Natural Film Look",
                "prompt": f"{concept}, warm golden-hour rim lighting through subtle atmospheric haze, smooth 50mm cinematic tracking camera, shallow depth of field"
                + ("" if is_img else ", immersive natural ambient sound"),
            },
            {
                "id": "viral",
                "badge": "⚡ Viral Hook",
                "title": "High-Impact Opening",
                "prompt": f"Striking macro close-up of {concept}, instant visual punch from frame one, crisp high-contrast lighting, dynamic motion"
                + ("" if is_img else " with punchy foley sound design and snappy dolly-in"),
            },
            {
                "id": "artistic",
                "badge": "🎨 Studio Art",
                "title": "Stylized Color & Mood",
                "prompt": f"{concept} staged with dramatic teal-and-amber rim lighting, deep studio shadows, symmetrical fine-art framing, rich tactile textures",
            },
        ]

    media_hint = (
        "Still image creative concept (no spoken dialogue; describe subject, composition, lighting, colors, and texture)."
        if is_img
        else "Short video creative concept (describe subject action, setting, camera movement, lighting mood, and brief natural sound/dialogue if fitting)."
    )
    lang_lock_rule = (
        "Write every single field (`badge`, `title`, and `prompt`) strictly in natural English."
        if lang == "en"
        else (
            f"CRITICAL LANGUAGE RULE: Write EVERY SINGLE field (`badge`, `title`, AND the entire `prompt` paragraph) "
            f"100% in natural, fluent {lang_name}. Do NOT write the `prompt` in English and do NOT mix English words/letters into {lang_name} words! "
            f"This is a human-readable creative concept for the creator to read and choose in {lang_name} before converting to an English technical prompt later."
        )
    )
    sys_prompt = (
        "You are Tela Studio Pro's Creative Director.\n"
        f"Take the user's short idea and pitch EXACTLY 3 distinct creative directions.\n"
        f"{lang_lock_rule}\n"
        f"Target medium: {media_hint}\n"
        "Return strictly a JSON object with key `pitches` containing 3 objects:\n"
        '{"pitches": [{"id":"cinematic","badge":"🎬 ...","title":"short 3-5 word title","prompt":"2-3 vivid sentences"}, '
        '{"id":"viral","badge":"⚡ ...","title":"...","prompt":"..."}, '
        '{"id":"artistic","badge":"🎨 ...","title":"...","prompt":"..."}]}\n'
        "Make each direction genuinely different in framing, lighting, pacing, and mood. Never wrap outside JSON."
    )
    user_msg = f"User seed idea: {concept}\nLanguage: {lang_name}"
    ok, parsed, engine_lbl, err = _call_active_llm_json(
        sys_prompt, user_msg, api_key=api_key, model=model, provider=provider, base_url=base_url, temperature=0.85
    )
    if ok and isinstance(parsed, dict) and isinstance(parsed.get("pitches"), list) and len(parsed["pitches"]) >= 3:
        clean_pitches = []
        for idx, item in enumerate(parsed["pitches"][:3]):
            if not isinstance(item, dict):
                continue
            pr = str(item.get("prompt") or "").strip()
            if not pr:
                continue
            clean_pitches.append(
                {
                    "id": str(item.get("id") or f"opt_{idx + 1}"),
                    "badge": str(item.get("badge") or ["🎬", "⚡", "🎨"][idx]).strip(),
                    "title": str(item.get("title") or "").strip(),
                    "prompt": pr,
                }
            )
        if len(clean_pitches) >= 3:
            return {"ok": True, "pitches": clean_pitches, "engine": engine_lbl, "offline_fallback": False}

    return {
        "ok": True,
        "pitches": _offline_pitches(),
        "engine": "Tela Offline Director",
        "offline_fallback": True,
        "note": err or "offline",
    }


def xray_translate_prompt(
    payload: dict,
    api_key: str,
    model: str = DEFAULT_GEMINI_MODEL,
    provider: str = "gemini",
    base_url: str = "",
) -> dict:
    """Translates and breaks down an H3/Ideogram prompt into readable visual/camera/audio checkpoints in target_lang."""
    raw_prompt = str(payload.get("prompt") or "").strip()
    if not raw_prompt:
        return {"ok": False, "error": "กรุณาพิมพ์หรือแปลงพร้อมต์ก่อนตรวจเช็กความหมายครับ"}

    target_lang = str(payload.get("target_lang") or "th").strip().lower()
    if target_lang not in _DIRECTOR_LANG_NAMES:
        target_lang = "th"
    lang_name = _DIRECTOR_LANG_NAMES[target_lang]

    sys_prompt = (
        "You are Tela Studio Pro's Prompt X-Ray Assistant.\n"
        f"Translate and summarize the user's AI video/image prompt into natural, crystal-clear {lang_name} "
        "so the creator can verify what will be generated before rendering.\n"
        "Return strictly a JSON object with these keys (all values written in the requested target language):\n"
        '{"summary": "1-2 sentence plain-language overview of the whole scene", '
        '"visual": "subject, setting, lighting, key details", '
        '"camera": "camera angle, lens, movement / shot cuts", '
        '"audio": "spoken dialogue (quote verbatim) and ambient/SFX sounds, or empty string if silent/still image"}\n'
        "Do not add extra keys or markdown fences."
    )
    user_msg = f"Target language: {lang_name}\nPrompt to inspect:\n{raw_prompt}"
    ok, parsed, engine_lbl, err = _call_active_llm_json(
        sys_prompt, user_msg, api_key=api_key, model=model, provider=provider, base_url=base_url, temperature=0.25, max_tokens=1200
    )
    if ok and isinstance(parsed, dict) and str(parsed.get("summary") or "").strip():
        return {
            "ok": True,
            "summary": str(parsed.get("summary") or "").strip(),
            "visual": str(parsed.get("visual") or "").strip(),
            "camera": str(parsed.get("camera") or "").strip(),
            "audio": str(parsed.get("audio") or "").strip(),
            "target_lang": target_lang,
            "engine": engine_lbl,
            "offline_fallback": False,
        }

    # Clean offline structural X-Ray fallback
    quotes = re.findall(r'"([^"]{2,160})"', raw_prompt)
    cam_hits = re.findall(
        r"\b(?:close-up|medium shot|wide shot|tracking shot|pan|tilt|dolly|zoom|slow motion|handheld|aerial|drone|overhead|pov|cut to|shot \d+)[^.,;\n]*",
        raw_prompt,
        flags=re.IGNORECASE,
    )
    return {
        "ok": True,
        "summary": raw_prompt[:320] + ("..." if len(raw_prompt) > 320 else ""),
        "visual": raw_prompt[:240],
        "camera": " · ".join(cam_hits[:4]) if cam_hits else ("—" if target_lang != "th" else "ไม่ระบุมุมกล้องเฉพาะเจาะจง"),
        "audio": (" / ".join(f'"{q}"' for q in quotes[:4])) if quotes else ("—" if target_lang != "th" else "ไม่มีบทพูดในเครื่องหมายคำพูด"),
        "target_lang": target_lang,
        "engine": "Tela Offline X-Ray",
        "offline_fallback": True,
        "note": err or "offline",
    }


def generate_publish_kit(
    payload: dict,
    api_key: str,
    model: str = DEFAULT_GEMINI_MODEL,
    provider: str = "gemini",
    base_url: str = "",
) -> dict:
    """Generates a platform-tailored Hook Title, Caption, and Hashtags from the scene prompt."""
    raw_prompt = str(payload.get("prompt") or "").strip()
    platform = str(payload.get("platform") or "youtube").strip().lower()
    if platform not in {"youtube", "tiktok", "facebook"}:
        platform = "youtube"
    lang = str(payload.get("lang") or "th").strip().lower()
    if lang not in _DIRECTOR_LANG_NAMES:
        lang = "th"
    lang_name = _DIRECTOR_LANG_NAMES[lang]
    media_kind = str(payload.get("media_kind") or "video").strip().lower()

    if not raw_prompt:
        return {"ok": False, "error": "ยังไม่มีข้อมูล Prompt ของผลงานสำหรับสร้างชุดโพสต์ครับ"}

    plat_guide = {
        "youtube": "YouTube / YouTube Shorts: strong curiosity/visual hook title <= 95 chars, crisp 2-3 sentence description inviting viewers to watch & comment, 5-8 targeted hashtags.",
        "tiktok": "TikTok / Instagram Reels: punchy scroll-stopping title <= 80 chars, short energetic 1-2 sentence caption, 6-10 viral + niche AI video hashtags.",
        "facebook": "Facebook Reels / Page post: engaging storytelling title <= 95 chars, warm conversational 2-3 sentence caption, 5-7 clean hashtags.",
    }[platform]

    sys_prompt = (
        "You are Tela Studio Pro's Social Media Creator Copywriter.\n"
        f"Write a ready-to-publish post kit in {lang_name} for {plat_guide}\n"
        "Rules:\n"
        "- Base the copy strictly on the actual scene/media prompt below (never invent unrelated plot).\n"
        "- NEVER open with cliché phrases like 'รู้หรือไม่ว่า' or 'Did you know'. Start directly with a vivid hook.\n"
        "- Return strictly a JSON object:\n"
        '{"title": "catchy title <= 95 chars", "caption": "2-3 sentence ready-to-paste caption (no hashtags inside caption)", "hashtags": "#tag1 #tag2 #tag3 ..."}\n'
        "No markdown fences or extra text."
    )
    user_msg = f"Platform: {platform}\nMedia type: {media_kind}\nLanguage: {lang_name}\nScene prompt:\n{raw_prompt}"
    ok, parsed, engine_lbl, err = _call_active_llm_json(
        sys_prompt, user_msg, api_key=api_key, model=model, provider=provider, base_url=base_url, temperature=0.8, max_tokens=1024
    )
    if ok and isinstance(parsed, dict) and str(parsed.get("title") or "").strip():
        raw_tags = parsed.get("hashtags")
        if isinstance(raw_tags, list):
            tags_str = " ".join(t if str(t).startswith("#") else f"#{t}" for t in raw_tags if str(t).strip())
        else:
            tags_str = str(raw_tags or "").strip()
        return {
            "ok": True,
            "title": str(parsed.get("title") or "").strip()[:100],
            "caption": str(parsed.get("caption") or "").strip(),
            "hashtags": tags_str,
            "platform": platform,
            "lang": lang,
            "engine": engine_lbl,
            "offline_fallback": False,
        }

    # Crisp offline fallback
    snippet = re.sub(r"\s+", " ", raw_prompt).strip()
    short_title = (snippet[:72] + "...") if len(snippet) > 75 else snippet
    if lang == "th":
        return {
            "ok": True,
            "title": f"✨ {short_title}"[:95],
            "caption": f"สร้างสรรค์ด้วย AI Local GPU บน Tela Studio Pro — {snippet[:200]}",
            "hashtags": "#AIVideo #TelaStudioPro #MiniMaxH3 #AIสร้างวิดีโอ #LocalAI",
            "platform": platform,
            "lang": lang,
            "engine": "Tela Offline Copywriter",
            "offline_fallback": True,
            "note": err or "offline",
        }
    return {
        "ok": True,
        "title": f"✨ {short_title}"[:95],
        "caption": f"Crafted locally with Tela Studio Pro — {snippet[:200]}",
        "hashtags": "#AIVideo #TelaStudioPro #MiniMaxH3 #LocalAI #GenerativeVideo",
        "platform": platform,
        "lang": lang,
        "engine": "Tela Offline Copywriter",
        "offline_fallback": True,
        "note": err or "offline",
    }


# ---------------------------------------------------------------------------
# Long-Take Beat Math & AI Story Splitter (20s - 120s Anti-Loop Helper)
# ---------------------------------------------------------------------------
H3_WINDOW_OVERLAP = 22
H3_WINDOW_MIN = 141
H3_WINDOW_MAX = 362


def seconds_to_h3_frames_exact(sec: float) -> int:
    raw = max(5, round(float(sec) * 24.0))
    k = max(0, round((raw - 5) / 17.0))
    return 17 * k + 5


def min_windows_for_h3_frames(frames: int) -> int:
    """Minimum number of H3 sliding windows (<=362f, overlap=22f) required to cover `frames`."""
    f = max(5, int(frames))
    if f <= H3_WINDOW_MAX:
        return 1
    stride_max = H3_WINDOW_MAX - H3_WINDOW_OVERLAP  # 340 frames (~14.17s)
    return 1 + math.ceil((f - H3_WINDOW_MAX) / stride_max)


def recommended_longtake_beats(duration_s: float) -> int:
    """Recommended number of `||` beats for a long-take duration so every window gets unique progression."""
    f = seconds_to_h3_frames_exact(duration_s)
    return max(2, min(12, min_windows_for_h3_frames(f)))


def _split_longtake_offline_fallback(raw_prompt: str, target_beats: int, num_pics: int = 0) -> list[str]:
    """
    Deterministic offline fallback that splits a single story/prompt into `target_beats`
    chronological non-repeating beats when no LLM API key is available or the API fails.
    """
    n = max(2, min(12, int(target_beats)))
    existing_beats = [s.strip() for s in re.split(r"\s*\|\|\s*", raw_prompt or "") if s.strip()]
    if len(existing_beats) >= n:
        return existing_beats[:n]

    text = re.sub(r"\s+", " ", (raw_prompt or "").strip())
    is_thai = bool(re.search(r"[\u0E00-\u0E7F]", text))

    # Extract existing [Shot N] blocks if present in a compiled H3 prompt
    shot_matches = re.findall(r"\[Shot\s*\d+\][^\[]+", raw_prompt or "", flags=re.IGNORECASE)
    if len(shot_matches) >= 2:
        cleaned_shots = [re.sub(r"\s+", " ", s).strip() for s in shot_matches if s.strip()]
        if len(cleaned_shots) >= n:
            # Evenly group shots into n beats
            out_s: list[str] = []
            for i in range(n):
                a = (i * len(cleaned_shots)) // n
                b = ((i + 1) * len(cleaned_shots)) // n
                chunk = " ".join(cleaned_shots[a : max(a + 1, b)]).strip()
                out_s.append(chunk)
            return out_s

    base_clean = text
    # Strip leading H3 boilerplate headers if offline splitting a compiled prompt
    m_det = re.search(r"detailed_description:\s*(.+?)(?:\n\s*overall_soundscape:|$)", raw_prompt or "", flags=re.S | re.I)
    if m_det:
        base_clean = re.sub(r"\s+", " ", m_det.group(1)).strip()
    if len(base_clean) > 260:
        base_clean = base_clean[:260].rsplit(" ", 1)[0].strip()

    ref_hint_th = ""
    if num_pics >= 2 and "รูป 1" not in base_clean and "<Picture 1>" not in base_clean:
        ref_hint_th = "ตัวละครจากรูป 1 และรูป 2 "
    elif num_pics == 1 and "รูป 1" not in base_clean and "<Picture 1>" not in base_clean:
        ref_hint_th = "ตัวละครจากรูป 1 "

    if is_thai:
        arc_th = [
            f"เปิดฉากต่อเนื่อง: {ref_hint_th}{base_clean} กล้องเริ่มจากมุมกว้างแล้วค่อยๆ เคลื่อนเข้าใกล้เพื่อแนะนำบรรยากาศและท่าทีของตัวละคร",
            f"จังหวะถัดมาต่อเนื่องจากเฟรมก่อนหน้า: {ref_hint_th}เริ่มขยับเข้าสู่การกระทำที่เข้มข้นขึ้น สีหน้าและท่าทางเปลี่ยนไปอย่างชัดเจน กล้องแพนตามการเคลื่อนไหวอย่างลื่นไหลในฉากเดิม",
            f"เหตุการณ์พลิกผันต่อเนื่องจากช่วงก่อน: แรงปะทะและอารมณ์ทวีความตึงเครียดขึ้น กล้องซูมเข้ามุมใกล้เห็นรายละเอียดสีหน้าและปฏิกิริยาอย่างชัดเจน แสงและเสียงบรรยากาศหนักแน่นขึ้น",
            f"จุดไคลแม็กซ์ของฉากต่อเนื่องจากช่วงก่อน: {ref_hint_th}แสดงจังหวะสำคัญที่สุดด้วยพลังและอารมณ์เต็มที่ กล้องเคลื่อนโอบมุมต่ำเพิ่มความยิ่งใหญ่แบบภาพยนตร์",
            f"บทสรุปและจังหวะคลี่คลายต่อเนื่องจากช่วงก่อน: การเคลื่อนไหวค่อยๆ ชะลอลง เผยผลลัพธ์และอารมณ์หลังเหตุการณ์ กล้องค่อยๆ ถอยออกเป็นมุมกว้างปิดฉากอย่างสวยงาม",
        ]
        mid_extra_th = [
            f"จังหวะต่อเนื่องในฉากเดิม: {ref_hint_th}ตอบโต้และขยับเปลี่ยนตำแหน่งใหม่ กล้องติดตามจากมุมด้านข้างให้เห็นมิติและความต่อเนื่องของเหตุการณ์",
            f"เหตุการณ์ดำเนินต่อไปอีกขั้น: จังหวะการเคลื่อนไหวเร็วและเฉียบคมขึ้น มีรายละเอียดสิ่งแวดล้อมรอบข้างขยับตามแรงกระทำอย่างสมจริง",
        ]
        if n == 2:
            return [arc_th[0], arc_th[4]]
        if n == 3:
            return [arc_th[0], arc_th[2], arc_th[4]]
        if n == 4:
            return [arc_th[0], arc_th[1], arc_th[3], arc_th[4]]
        if n == 5:
            return arc_th
        out_th = [arc_th[0], arc_th[1]]
        for idx in range(n - 4):
            out_th.append(mid_extra_th[idx % len(mid_extra_th)])
        out_th.extend([arc_th[3], arc_th[4]])
        return out_th[:n]

    arc_en = [
        f"Opening beat: {base_clean} Camera establishes the space in a wide shot before pushing smoothly toward the main subject.",
        f"Continuing directly from the previous moment: the subject escalates the action with sharper movement and changing expression while the camera tracks smoothly across the same location.",
        f"Mid-scene turning point continuing seamlessly: tension rises with a tighter close-up reaction and dynamic counter-movement, accompanied by richer environmental sound.",
        f"Climactic peak continuing from the last motion: the decisive action unfolds at full energy as the camera sweeps in a cinematic low-angle arc.",
        f"Closing resolution continuing smoothly: motion settles into the aftermath as the subject reacts and the camera pulls back to a lingering wide frame.",
    ]
    if n == 2:
        return [arc_en[0], arc_en[4]]
    if n == 3:
        return [arc_en[0], arc_en[2], arc_en[4]]
    if n == 4:
        return [arc_en[0], arc_en[1], arc_en[3], arc_en[4]]
    out_en = [arc_en[0]]
    for idx in range(n - 2):
        out_en.append(arc_en[1 + (idx % 3)])
    out_en.append(arc_en[4])
    return out_en[:n]


def split_prompt_into_longtake_beats(
    payload: dict,
    api_key: str,
    model: str = DEFAULT_GEMINI_MODEL,
    provider: str = "gemini",
    base_url: str = "",
) -> dict:
    """
    Expands a single prompt (Thai or already-compiled English H3 prompt) into N chronological,
    non-repeating beats suitable for either Long-Take `||` windowing or Multi-Shot Storyboard.
    Optionally compiles each beat to H3 Prompt format when `compile_h3=True`.
    """
    raw_prompt = str(payload.get("prompt") or "").strip()
    thai_draft = str(payload.get("thai_draft") or "").strip()
    source_text = thai_draft if (thai_draft and ("subject_definitions:" in raw_prompt or "detailed_description:" in raw_prompt)) else (raw_prompt or thai_draft)
    if not source_text:
        return {"ok": False, "error": "กรุณาพิมพ์คำอธิบายฉากในช่อง Prompt ก่อนให้ AI แบ่งช่วงครับ"}

    try:
        duration_s = max(16, min(120, int(round(float(payload.get("duration_s") or 30)))))
    except Exception:
        duration_s = 30

    rec_beats = recommended_longtake_beats(duration_s)
    try:
        req_beats = int(payload.get("target_beats") or 0)
    except Exception:
        req_beats = 0
    target_beats = max(2, min(12, req_beats if req_beats >= 2 else rec_beats))
    per_beat_s = max(5, min(15, round(duration_s / target_beats)))

    tab = str(payload.get("tab") or "ref2va").strip().lower()
    num_pics = max(0, int(payload.get("num_pics") or 0))
    num_auds = max(0, int(payload.get("num_auds") or 0))
    audio_mode = str(payload.get("audio_mode") or "generate").strip().lower()
    compile_h3 = bool(payload.get("compile_h3", False))
    output_lang = str(payload.get("lang") or "th").strip().lower()
    if output_lang not in ("th", "en"):
        output_lang = "th"

    ref_guide = ""
    if num_pics >= 2:
        ref_guide = f"- มีภาพอ้างอิง {num_pics} ภาพ: ให้คงการอ้างอิงตัวละครเดิม (เช่น รูป 1 / รูป 2 หรือ <Subject 1> / <Subject 2>) ในทุกช่วงเพื่อให้หน้าตาและชุดไม่เพี้ยน\n"
    elif num_pics == 1:
        ref_guide = "- มีภาพอ้างอิง 1 ภาพ: ให้คงการอ้างอิงตัวละครจากรูป 1 (หรือ <Subject 1>) ในทุกช่วงเพื่อให้หน้าตาและชุดไม่เพี้ยน\n"
    if num_auds > 0:
        ref_guide += f"- มีไฟล์เสียงอ้างอิง {num_auds} ไฟล์สำหรับโคลนเสียงพูดของตัวละคร\n"

    audio_guide = (
        "- โหมดเสียงพูด (generate): หากฉากมีบทสนทนา ให้เขียนบทพูดภาษาไทยใหม่ที่ต่อเนื่องกันในแต่ละช่วง (ในเครื่องหมายคำพูด \"...\") ห้ามพูดประโยคเดิมซ้ำข้ามช่วง และกะความยาวให้พูดจบพอดีใน ~"
        f"{per_beat_s} วินาที\n"
        if audio_mode != "none"
        else "- โหมดปิดเสียงพูด (none): ห้ามใส่บทพูด ให้เน้นการเคลื่อนไหว สีหน้า มุมกล้อง และบรรยากาศต่อเนื่อง\n"
    )

    lang_rule = (
        "- เขียนแต่ละช่วงเป็นภาษาไทยที่อ่านเข้าใจง่ายและนำไปแก้ไขต่อได้สะดวก ยาวช่วงละ 2–3 ประโยค (ตัวละคร + แอ็กชันต่อเนื่องจากช่วงก่อน + มุมกล้อง + เสียง/บทพูดถ้ามี)\n"
        if output_lang == "th"
        else "- Write each beat in vivid natural English (2–3 sentences per beat: characters + chronological action continuing from prior beat + camera movement + dialogue/sound if any).\n"
    )

    sys_prompt = (
        "คุณคือผู้กำกับภาพยนตร์และนักออกแบบลำดับฉากลองเทค (Long-Take Director) ของ Tela Studio Pro (MiniMax H3)\n"
        "หน้าที่ของคุณคือรับเรื่องราว/Prompt 1 ก้อน แล้วแตกเป็นเหตุการณ์ต่อเนื่องตามลำดับเวลา (Chronological Beats) "
        f"จำนวน {target_beats} ช่วง (ช่วงละประมาณ {per_beat_s} วินาที รวม ~{duration_s} วินาที) เพื่อป้องกันไม่ให้ AI เล่นฉากแรกวนลูปซ้ำ\n"
        "กฎสำคัญที่ต้องทำตามเคร่งครัด:\n"
        "1. ต่อเนื่องจริงตามลำดับเวลา: ช่วงที่ 2 ต้องเริ่มต่อจากจุดจบของช่วงที่ 1, ช่วงที่ 3 ต่อจากช่วงที่ 2 ไปจนจบ ห้ามย้อนกลับไปเปิดฉากหรือตั้งท่าเริ่มใหม่\n"
        "2. ห้ามซ้ำแอ็กชันและห้ามซ้ำบทพูดข้ามช่วงเด็ดขาด ทุกช่วงต้องมีเหตุการณ์หรือพัฒนาการใหม่ที่ชัดเจน\n"
        "3. รักษาตัวละคร ชุด สถานที่ แสง และโทนภาพเดิมให้สอดคล้องกันทั้งคลิป\n"
        f"{ref_guide}"
        f"{audio_guide}"
        f"{lang_rule}"
        "4. ห้ามใส่เครื่องหมาย `||` หรือเลขข้อนำหน้าไว้ข้างในข้อความของแต่ละช่วง\n"
        "5. ตอบกลับเป็น JSON Object เท่านั้นในรูปแบบ:\n"
        '{"beats": ["ช่วงที่ 1 ...", "ช่วงที่ 2 ...", ...], "summary_note": "สรุปโครงเรื่องสั้นๆ 1 ประโยค"}\n'
        "ห้ามใส่ข้อความอื่นหรือ markdown code fence นอก JSON"
    )
    user_msg = (
        f"โหมด: {tab} | ความยาวรวมเป้าหมาย: {duration_s} วินาที | ต้องการแบ่งเป็น: {target_beats} ช่วงต่อเนื่อง (~{per_beat_s} วินาที/ช่วง)\n"
        f"ต้นฉบับเรื่องราว/Prompt ของผู้ใช้:\n{source_text}"
    )

    ok_llm, parsed, engine_lbl, err_llm = _call_active_llm_json(
        sys_prompt,
        user_msg,
        api_key=api_key,
        model=model,
        provider=provider,
        base_url=base_url,
        temperature=0.75,
        max_tokens=4096,
    )

    beats: list[str] = []
    summary_note = ""
    offline_fb = False
    if ok_llm:
        raw_list = parsed.get("beats") if isinstance(parsed, dict) else (parsed if isinstance(parsed, list) else [])
        if isinstance(parsed, dict):
            summary_note = str(parsed.get("summary_note") or "").strip()
        if isinstance(raw_list, list):
            for item in raw_list:
                cleaned = re.sub(r"\s*\|\|\s*", " ", str(item or "")).strip()
                cleaned = re.sub(r"^\s*(?:ช่วงที่|Beat|Shot|Part)\s*\d+\s*[:\-\.\)]\s*", "", cleaned, flags=re.IGNORECASE).strip()
                if cleaned:
                    beats.append(cleaned)

    if len(beats) < 2:
        beats = _split_longtake_offline_fallback(source_text, target_beats, num_pics=num_pics)
        offline_fb = True
        engine_lbl = "Tela Offline Long-Take Splitter"
        if not summary_note:
            summary_note = (
                f"แบ่งเรื่องเป็น {len(beats)} ช่วงต่อเนื่องด้วยระบบ Offline ในเครื่อง "
                + (f"({err_llm})" if err_llm else "(สามารถแก้ข้อความแต่ละช่วงก่อนกดเรนเดอร์ได้)")
            )
    elif len(beats) > target_beats:
        beats = beats[:target_beats]
    elif len(beats) < target_beats:
        extra = _split_longtake_offline_fallback(source_text, target_beats, num_pics=num_pics)
        while len(beats) < target_beats:
            beats.append(extra[len(beats)])

    thai_joined = "\n || \n".join(beats)
    if not compile_h3:
        return {
            "ok": True,
            "beats": beats,
            "prompt": thai_joined,
            "thai_prompt": thai_joined,
            "beat_count": len(beats),
            "per_beat_s": per_beat_s,
            "duration_s": duration_s,
            "engine": engine_lbl,
            "offline_fallback": offline_fb,
            "note": summary_note,
        }

    # Optional immediate compilation of each beat into H3 Prompt format
    compiled_beats: list[str] = []
    compile_engine = engine_lbl
    active_prov = (provider or "gemini").strip().lower()
    has_key = bool(sanitize_api_key(api_key or ""))
    last_ts = 0.0
    for idx, b_txt in enumerate(beats):
        if active_prov == "gemini" and has_key and not offline_fb and last_ts > 0:
            gap = time.monotonic() - last_ts
            if gap < 3.1:
                time.sleep(3.1 - gap)
        sub_payload = dict(payload)
        sub_payload["prompt"] = b_txt
        sub_payload["duration_s"] = per_beat_s
        c_res = compile_thai_to_h3_with_gemini(
            sub_payload,
            api_key=api_key,
            model=model,
            provider=provider,
            base_url=base_url,
        )
        if active_prov == "gemini" and has_key and not offline_fb:
            last_ts = time.monotonic()
        if c_res.get("ok") and c_res.get("prompt"):
            compiled_beats.append(str(c_res["prompt"]).strip())
            if c_res.get("engine"):
                compile_engine = str(c_res["engine"])
        else:
            compiled_beats.append(b_txt)

    return {
        "ok": True,
        "beats": beats,
        "compiled_beats": compiled_beats,
        "prompt": "\n || \n".join(compiled_beats),
        "thai_prompt": thai_joined,
        "beat_count": len(compiled_beats),
        "per_beat_s": per_beat_s,
        "duration_s": duration_s,
        "engine": compile_engine,
        "offline_fallback": offline_fb,
        "note": summary_note,
    }
