(() => {
  "use strict";

  const RES_PRESETS = {
    video: {
      "9:16": [
        { value: "736x1312", label: "736 × 1312 (0.97 MP ★ แนะนำ)" },
        { value: "832x1504", label: "832 × 1504 (1.25 MP คมชัด)" },
        { value: "576x1024", label: "576 × 1024 (0.59 MP เร็ว)" },
        { value: "1088x1920", label: "1088 × 1920 (Full HD 9:16)" },
      ],
      "16:9": [
        { value: "1312x736", label: "1312 × 736 (0.97 MP ★ แนะนำ)" },
        { value: "1504x832", label: "1504 × 832 (1.25 MP คมชัด)" },
        { value: "1280x704", label: "1280 × 704 (HD 16:9)" },
        { value: "1024x576", label: "1024 × 576 (0.59 MP เร็ว)" },
        { value: "1920x1088", label: "1920 × 1088 (Full HD 16:9)" },
      ],
      "1:1": [
        { value: "960x960", label: "960 × 960 (0.92 MP ★ แนะนำ)" },
        { value: "1024x1024", label: "1024 × 1024 (1.05 MP)" },
        { value: "768x768", label: "768 × 768 (0.59 MP เร็ว)" },
      ],
      "21:9": [
        { value: "1568x672", label: "1568 × 672 (1.01 MP ★ แนะนำ 21:9)" },
        { value: "1792x768", label: "1792 × 768 (1.31 MP คมชัด)" },
        { value: "2016x864", label: "2016 × 864 (1.66 MP Cinema 21:9)" },
        { value: "2464x1056", label: "2464 × 1056 (2.48 MP Ultra 21:9)" },
        { value: "1344x576", label: "1344 × 576 (0.74 MP เร็ว)" },
      ],
    },
    image: {
      "9:16": [
        { value: "1440x2560", label: "1440 × 2560 (3.69 MP ★ แนะนำ ผิวเนียนคมชัด)" },
        { value: "1152x2048", label: "1152 × 2048 (2.36 MP เร็ว)" },
        { value: "2304x4096", label: "2304 × 4096 (9.44 MP Ultra 4K)" },
        { value: "3072x5472", label: "3072 × 5472 (16.81 MP ★ Native H3-Image)" },
      ],
      "16:9": [
        { value: "2560x1440", label: "2560 × 1440 (3.69 MP ★ แนะนำ ผิวเนียนคมชัด)" },
        { value: "2048x1152", label: "2048 × 1152 (2.36 MP เร็ว)" },
        { value: "4096x2304", label: "4096 × 2304 (9.44 MP Ultra 4K)" },
        { value: "5472x3072", label: "5472 × 3072 (16.81 MP ★ Native H3-Image)" },
      ],
      "1:1": [
        { value: "2048x2048", label: "2048 × 2048 (4.19 MP ★ แนะนำ ผิวเนียนคมชัด)" },
        { value: "1024x1024", label: "1024 × 1024 (1.05 MP เร็ว)" },
        { value: "2880x2880", label: "2880 × 2880 (8.29 MP Ultra)" },
        { value: "4096x4096", label: "4096 × 4096 (16.78 MP ★ Native 1:1)" },
      ],
      "21:9": [
        { value: "3136x1344", label: "3136 × 1344 (4.21 MP ★ แนะนำ Cinema 21:9)" },
        { value: "2240x960", label: "2240 × 960 (2.15 MP เร็ว)" },
        { value: "4480x1920", label: "4480 × 1920 (8.60 MP Ultra 21:9)" },
        { value: "6272x2688", label: "6272 × 2688 (16.86 MP ★ Native H3-Image)" },
      ],
    },
    ideogram: {
      "9:16": [
        { value: "736x1312", label: "736 × 1312 (0.97 MP ★ 1K แนะนำ)" },
        { value: "864x1536", label: "864 × 1536 (1.33 MP คมชัด)" },
        { value: "1152x2048", label: "1152 × 2048 (2.36 MP 2K Ultra)" },
      ],
      "16:9": [
        { value: "1312x736", label: "1312 × 736 (0.97 MP ★ 1K แนะนำ)" },
        { value: "1536x864", label: "1536 × 864 (1.33 MP คมชัด)" },
        { value: "2048x1152", label: "2048 × 1152 (2.36 MP 2K Ultra)" },
      ],
      "1:1": [
        { value: "1024x1024", label: "1024 × 1024 (1.05 MP ★ 1K แนะนำ)" },
        { value: "1536x1536", label: "1536 × 1536 (2.36 MP คมชัด)" },
        { value: "2048x2048", label: "2048 × 2048 (4.19 MP 2K Ultra)" },
      ],
      "21:9": [
        { value: "1568x672", label: "1568 × 672 (1.05 MP เร็ว)" },
        { value: "1920x832", label: "1920 × 832 (1.60 MP ★ Cinema 21:9)" },
        { value: "2560x1088", label: "2560 × 1088 (2.79 MP 2K Ultra)" },
      ],
    },
  };

  const DEFAULT_ASPECT_BUTTONS = [
    { ratio: "9:16", name: "Portrait" },
    { ratio: "16:9", name: "Landscape" },
    { ratio: "21:9", name: "Ultrawide" },
  ];

  const POPULAR_ASPECT_GALLERY = [
    { ratio: "9:16", name: "Portrait" },
    { ratio: "16:9", name: "Landscape" },
    { ratio: "1:1", name: "Square" },
    { ratio: "21:9", name: "Ultrawide" },
    { ratio: "4:5", name: "IG / Social" },
    { ratio: "3:4", name: "Portrait 3:4" },
    { ratio: "4:3", name: "Classic 4:3" },
    { ratio: "3:2", name: "Photo 3:2" },
    { ratio: "2:3", name: "Poster 2:3" },
    { ratio: "2.39:1", name: "CinemaScope" },
  ];

  const state = {
    tab: "ref2va",
    proUnlocked: false,
    showHoverTips: true,
    imageEngine: "h3",
    livePreview: true,
    stageFullFrame: false,
    lastLivePreviewSeq: 0,
    aspect: "16:9",
    aspectButtons: DEFAULT_ASPECT_BUTTONS.map((x) => ({ ...x })),
    renderStages: 1,
    stage1Mp: 0.5,
    stage2Mp: 1.5,
    durationS: 6,
    spark: true,
    warmEngine: false,
    warmStatus: null,
    storyboardEnabled: false,
    shots: [
      { duration_s: 5, chain: false, seed: "", prompt: "" },
      { duration_s: 5, chain: true, seed: "", prompt: "" },
    ],
    seedLocked: false,
    lastActualSeed: null,
    currentOutputUrl: "",
    currentOutputPath: "",
    currentOutputKind: "video",
    lastAppliedStatusOutputUrl: "",
    recentOutputs: [],
    autoScrollLog: true,
    checkpoints: [],
    lorasCatalog: [],
    dwdAdapters: [],
    quantizeSources: [],
    hasOstrisVae: false,
    hasTaomate2k: false,
    autoSwitchedUpscalerFromVideo: "",
    loraDirs: [],
    loraDirStats: [],
    defaultLoraDirs: [
      "D:\\ComfyUI_windows_portable\\ComfyUI\\models\\loras",
    ],
    systemSettings: {
      comfy_models_dir: "D:\\ComfyUI_windows_portable\\ComfyUI\\models",
      tela_models_dir: "D:\\Tela_studio_pro_portable\\models",
      output_dir: "D:\\Tela_studio_pro_portable\\outputs",
      skills_dir: "D:\\Tela_studio_pro_portable\\skills",
      comfy_api_url: "http://127.0.0.1:8188",
      auto_free_comfy_vram: true,
      warm_engine_default: false,
      vram_limit: "auto",
      resolved_vram_budget: "auto",
      gpu_vram_total_mb: 0,
      has_gemini_api_key: false,
      gemini_key_masked: "",
      gemini_model: "gemini-3.5-flash",
      ui_language: "th",
      ui_theme: "",
      ui_font_scale: 1.0,
      comfy_setup_mode: "",
      hide_welcome_splash: false,
      download_profile: "",
      has_hf_token: false,
      hf_token_masked: "",
    },
    systemDefaults: {
      comfy_models_dir: "D:\\ComfyUI_windows_portable\\ComfyUI\\models",
      tela_models_dir: "D:\\Tela_studio_pro_portable\\models",
      output_dir: "D:\\Tela_studio_pro_portable\\outputs",
      skills_dir: "D:\\Tela_studio_pro_portable\\skills",
      comfy_api_url: "http://127.0.0.1:8188",
      auto_free_comfy_vram: true,
      warm_engine_default: false,
      vram_limit: "auto",
      ui_language: "th",
      ui_theme: "",
      ui_font_scale: 1.0,
    },
    gpuVramTotalMb: 0,
    gpuInfo: { name: "", cc: 0 },
    hasUiUpdate: false,
    pinnedPresets: [],
    activePresetCat: "all",
    activePresetMgrCat: "all",
    downloadCatalog: null,
    selectedRequiredDlIds: new Set(),
    selectedOptionalDlIds: new Set(),
    dlSelectionInitialized: false,
    systemPathStats: null,
    refmodsCatalog: [],
    presets: {},
    activeKnots: "",
    recentOutputs: [],
    loraRows: [],
    refmodRows: [],
    picSlots: [null, null],
    picScopes: ["", ""],
    vidSlots: [null],
    vidScopes: [""],
    audSlots: [null],
    firstFrame: null,
    lastFrame: null,
    inpaintCanvas: null,
    inpaintMask: null,
    videoToolSrc: null,
    currentOutputPath: "",
    currentOutputUrl: "",
    currentOutputKind: "video",
    lastCommand: "",
    wasRunning: false,
    savedThaiDraft: "",
    savedStoryboardThaiDrafts: null,
    isUndoThaiMode: false,
    lastConvertedPrompt: "",
    lastAgentPromptMtime: null,
  };

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));
  const tr = (s) => (window.TelaI18n ? window.TelaI18n.tr(s) : s);
  const alert = (msg) => window.alert(tr(msg));
  const confirm = (msg) => window.confirm(tr(msg));

  function secondsToH3Frames(sec) {
    const raw = Math.max(5, Math.round(sec * 24));
    const k = Math.max(0, Math.round((raw - 5) / 17));
    return 17 * k + 5;
  }

  function fmtMMSS(sec) {
    if (sec == null || !Number.isFinite(sec) || sec < 0) return "--:--";
    const s = Math.round(sec);
    const m = Math.floor(s / 60);
    const r = s % 60;
    return `${String(m).padStart(2, "0")}:${String(r).padStart(2, "0")}`;
  }

  // -------------------------------------------------------------------------
  // Persistent Two-State Theme Toggle: Dark (มืด) <-> Light (สว่าง)
  // -------------------------------------------------------------------------
  const VALID_THEMES = ["dark", "light"];
  const metaScheme = document.querySelector('meta[name="color-scheme"]');
  const sysDarkMQ = window.matchMedia("(prefers-color-scheme: dark)");

  function normalizeThemeChoice(val) {
    if (val === "comfort") return "dark";
    return VALID_THEMES.includes(val) ? val : "";
  }

  function currentRenderedScheme() {
    const dt = normalizeThemeChoice(document.documentElement.dataset.theme);
    if (dt) return dt;
    const c = metaScheme?.content || "light dark";
    if (c === "dark" || c === "light") return c;
    return sysDarkMQ.matches ? "dark" : "light";
  }

  function updateThemeButtonTooltip(scheme) {
    const btn = $("#btn-theme-toggle");
    if (!btn) return;
    btn.removeAttribute("title");
    btn.setAttribute(
      "aria-label",
      scheme === "light"
        ? "โหมดสี: โหมดสว่าง — คลิกเพื่อสลับเป็นโหมดมืด"
        : "โหมดสี: โหมดมืด — คลิกเพื่อสลับเป็นโหมดสว่าง"
    );
  }

  function applyStoredTheme(rawScheme, persistBackend = false) {
    const scheme = normalizeThemeChoice(rawScheme);
    if (!scheme) return;
    document.documentElement.dataset.theme = scheme;
    if (metaScheme) {
      metaScheme.content = scheme === "light" ? "light" : "dark";
    }
    try {
      localStorage.setItem("color-scheme", scheme);
    } catch {}
    state.systemSettings.ui_theme = scheme;
    updateThemeButtonTooltip(scheme);
    if (persistBackend) {
      fetch("/api/ui-prefs", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ui_theme: scheme }),
      }).catch(() => {});
    }
  }

  updateThemeButtonTooltip(currentRenderedScheme());

  $("#btn-theme-toggle").addEventListener("click", () => {
    const cur = currentRenderedScheme();
    applyStoredTheme(cur === "dark" ? "light" : "dark", true);
  });

  window.addEventListener("storage", (e) => {
    if (e.key === "color-scheme") {
      const val = normalizeThemeChoice(e.newValue || "");
      if (val) {
        document.documentElement.dataset.theme = val;
        if (metaScheme) metaScheme.content = val === "light" ? "light" : "dark";
        updateThemeButtonTooltip(val);
      } else {
        delete document.documentElement.dataset.theme;
        if (metaScheme) metaScheme.content = "light dark";
      }
    }
  });

  // -------------------------------------------------------------------------
  // Duration Grid (Standard 3..15s + Long-Take 20..60s + Custom up to 120s)
  // -------------------------------------------------------------------------
  const DURATION_OPTIONS = [3, 4, 6, 8, 10, 12, 15];
  const LONG_DURATION_OPTIONS = [20, 30, 45, 60];
  const ALL_DURATION_OPTIONS = [...DURATION_OPTIONS, ...LONG_DURATION_OPTIONS];
  const MIN_VIDEO_DURATION_S = 1;
  const MAX_VIDEO_DURATION_S = 120;
  let customDurationModeOpen = false;
  let lastCustomDurationVal = 90;

  function clampVideoDuration(sec) {
    const n = Number(sec);
    if (!Number.isFinite(n)) return 6;
    return Math.max(MIN_VIDEO_DURATION_S, Math.min(MAX_VIDEO_DURATION_S, Math.round(n)));
  }

  function buildDurationButtons() {
    const grid = $("#duration-grid");
    grid.innerHTML = "";
    for (const s of DURATION_OPTIONS) {
      const btn = document.createElement("button");
      btn.type = "button";
      const active = !customDurationModeOpen && s === state.durationS;
      btn.className = "dur-btn" + (active ? " is-active" : "");
      btn.dataset.dur = String(s);
      btn.setAttribute("aria-pressed", active ? "true" : "false");
      btn.textContent = `${s}s`;
      btn.addEventListener("click", () => setDuration(s, { keepCustomOpen: false }));
      grid.appendChild(btn);
    }

    const longGrid = $("#longtake-grid");
    if (longGrid) {
      longGrid.innerHTML = "";
      const locked = !state.proUnlocked;
      for (const s of LONG_DURATION_OPTIONS) {
        const btn = document.createElement("button");
        btn.type = "button";
        const active = !locked && !customDurationModeOpen && s === state.durationS;
        btn.className = "dur-btn" + (active ? " is-active" : "") + (locked ? " is-pro-locked" : "");
        btn.dataset.dur = String(s);
        btn.setAttribute("aria-pressed", active ? "true" : "false");
        btn.textContent = locked ? `🔒 ${s}s` : `${s}s`;
        btn.title = locked
          ? `🔒 คลิปลองเทค ${s} วินาที — คลิกเพื่อปลดล็อกฟรีถาวร (กดติดตามเพจ Khumsub Reel)`
          : `คลิปลองเทค ${s} วินาที (ใช้ปุ่ม '➕ คั่นจังหวะ ||' ในช่อง Prompt เพื่อแบ่งบทพูดแต่ละช่วง)`;
        btn.addEventListener("click", () => {
          if (
            !requireProFeature(
              `คลิปลองเทคยาว ${s} วินาที`,
              `${s}s Long-Take Video`,
              () => setDuration(s, { keepCustomOpen: false })
            )
          ) {
            return;
          }
          setDuration(s, { keepCustomOpen: false });
        });
        longGrid.appendChild(btn);
      }

      const customBtn = document.createElement("button");
      customBtn.type = "button";
      customBtn.id = "btn-custom-duration";
      const isEn = window.TelaI18n?.getLang() === "en";
      const customActive = !locked && (customDurationModeOpen || !ALL_DURATION_OPTIONS.includes(state.durationS));
      customBtn.className =
        "dur-btn is-custom-dur-btn" + (customActive ? " is-active" : "") + (locked ? " is-pro-locked" : "");
      customBtn.dataset.dur = "custom";
      customBtn.setAttribute("aria-pressed", customActive ? "true" : "false");
      const baseCustomLbl = isEn ? "✎ Custom" : "✎ กำหนดเอง";
      customBtn.textContent = locked ? `🔒 ${baseCustomLbl}` : baseCustomLbl;
      customBtn.title = locked
        ? "🔒 กำหนดความยาวคลิปลองเทคเองสูงสุด 120 วินาที — คลิกเพื่อปลดล็อกฟรีถาวร"
        : "กำหนดความยาววิดีโอเองอย่างอิสระ (1 – 120 วินาที)";
      const activateCustomDur = () => {
        const inp = $("#custom-duration-input");
        const initialVal = !ALL_DURATION_OPTIONS.includes(state.durationS)
          ? state.durationS
          : clampVideoDuration(Number(inp?.value) || lastCustomDurationVal || 90);
        setDuration(initialVal, { keepCustomOpen: true });
        requestAnimationFrame(() => {
          inp?.focus();
          inp?.select();
        });
      };
      customBtn.addEventListener("click", () => {
        if (
          !requireProFeature(
            "กำหนดความยาวคลิปลองเทคเอง (สูงสุด 120 วินาที)",
            "Custom Long-Take Duration (up to 120s)",
            activateCustomDur
          )
        ) {
          return;
        }
        activateCustomDur();
      });
      longGrid.appendChild(customBtn);
    }
    syncCustomDurationUI();
    updateDurationBadge();
  }

  function syncCustomDurationUI() {
    const isPreset = ALL_DURATION_OPTIONS.includes(state.durationS);
    const showCustom = state.proUnlocked && (customDurationModeOpen || !isPreset);
    const wrap = $("#custom-duration-wrap");
    const inp = $("#custom-duration-input");
    const hint = $("#custom-duration-hint");
    if (wrap) wrap.hidden = !showCustom;
    if (inp && document.activeElement !== inp) {
      inp.value = String(state.durationS);
    }
    if (hint) {
      hint.hidden = !(showCustom && state.durationS > 60);
    }
    $$(".dur-btn").forEach((b) => {
      const isCustomBtn = b.dataset.dur === "custom";
      const active = isCustomBtn ? showCustom : !showCustom && Number(b.dataset.dur) === state.durationS;
      b.classList.toggle("is-active", active);
      b.setAttribute("aria-pressed", active ? "true" : "false");
    });
  }

  function setDuration(sec, { keepCustomOpen = false } = {}) {
    let clamped = clampVideoDuration(sec);
    if (!state.proUnlocked && clamped > 15) {
      clamped = 15;
      keepCustomOpen = false;
    }
    state.durationS = clamped;
    const isPreset = ALL_DURATION_OPTIONS.includes(clamped);
    customDurationModeOpen = Boolean(keepCustomOpen) || !isPreset;
    if (customDurationModeOpen) {
      lastCustomDurationVal = clamped;
    }
    // Windowed long-take (>15s) in tela.exe does not support --dwd-adapter; auto-disable DWD safely
    if (clamped > 15) {
      const dwdSel = $("#dwd-adapter-select");
      if (dwdSel && dwdSel.value) {
        dwdSel.value = "";
        applySmartLoraPairingForCheckpoint({ silent: true });
      }
    }
    syncCustomDurationUI();
    updateDurationBadge();
  }

  $("#custom-duration-input")?.addEventListener("input", (e) => {
    const raw = e.target.value.trim();
    if (!raw) return;
    let val = Number(raw);
    if (!Number.isFinite(val)) return;
    if (val > MAX_VIDEO_DURATION_S) {
      val = MAX_VIDEO_DURATION_S;
      e.target.value = String(MAX_VIDEO_DURATION_S);
    }
    if (val >= MIN_VIDEO_DURATION_S) {
      setDuration(val, { keepCustomOpen: true });
    }
  });

  $("#custom-duration-input")?.addEventListener("change", (e) => {
    const clamped = clampVideoDuration(e.target.value || lastCustomDurationVal || 90);
    e.target.value = String(clamped);
    setDuration(clamped, { keepCustomOpen: true });
    scheduleSaveWorkspacePreferences();
  });

  function updateDurationBadge() {
    const f = secondsToH3Frames(state.durationS);
    const realS = (f / 24).toFixed(2);
    const winTag = state.durationS > 15 ? " · ลองเทค" : "";
    $("#duration-info").textContent = `${state.durationS} s → ${f} frames (${realS}s${winTag})`;
  }

  // -------------------------------------------------------------------------
  // Aspect Ratio, 1-Stage / 2-Stage Latent Upscaler Mode & Resolution Presets
  // -------------------------------------------------------------------------
  const ASPECT_RATIOS = {
    "16:9": 16 / 9,
    "9:16": 9 / 16,
    "1:1": 1,
    "21:9": 21 / 9,
  };

  function formatRatioNumber(v) {
    if (Math.abs(v - Math.round(v)) < 1e-4) return String(Math.round(v));
    return v.toFixed(2).replace(/\.?0+$/, "");
  }

  function parseAspectSpec(rawStr) {
    const s = String(rawStr || "").trim();
    const m = s.match(/^\s*(\d+(?:\.\d+)?)\s*[:/xX]\s*(\d+(?:\.\d+)?)\s*$/);
    if (!m) return null;
    const w = Number(m[1]);
    const h = Number(m[2]);
    if (!Number.isFinite(w) || !Number.isFinite(h) || w <= 0 || h <= 0) return null;
    const val = w / h;
    if (val < 0.15 || val > 7.0) return null;
    return {
      w,
      h,
      val,
      ratio: `${formatRatioNumber(w)}:${formatRatioNumber(h)}`,
    };
  }

  function parseAspectRatioValue(aspectStr) {
    if (ASPECT_RATIOS[aspectStr]) return ASPECT_RATIOS[aspectStr];
    const parsed = parseAspectSpec(aspectStr);
    return parsed ? parsed.val : 16 / 9;
  }

  function defaultNameForRatioVal(val) {
    if (Math.abs(val - 1) < 0.04) return "Square";
    if (val >= 2.1) return "Ultrawide";
    return val > 1 ? "Landscape" : "Portrait";
  }

  function normalizeAspectButtonsClient(rawList) {
    if (!Array.isArray(rawList)) return DEFAULT_ASPECT_BUTTONS.map((x) => ({ ...x }));
    const out = [];
    const seen = new Set();
    for (const item of rawList) {
      const rawRatio = typeof item === "string" ? item : item?.ratio;
      const rawName = typeof item === "object" && item ? String(item.name || "").trim() : "";
      const parsed = parseAspectSpec(rawRatio);
      if (!parsed || seen.has(parsed.ratio)) continue;
      seen.add(parsed.ratio);
      out.push({
        ratio: parsed.ratio,
        name: (rawName || defaultNameForRatioVal(parsed.val)).slice(0, 20),
      });
      if (out.length >= 12) break;
    }
    return out.length > 0 ? out : DEFAULT_ASPECT_BUTTONS.map((x) => ({ ...x }));
  }

  function normalizeAspect(a) {
    if (a === "6:1") return "21:9";
    if (a === "2.37:1" && !state.aspectButtons.some((b) => b.ratio === "2.37:1")) {
      return "21:9";
    }
    const parsed = parseAspectSpec(a);
    return parsed ? parsed.ratio : "16:9";
  }

  function mpToAlignedWH(mp, aspect = state.aspect, align = 32) {
    const ratio = parseAspectRatioValue(aspect);
    const targetPixels = Math.max(0.05, Number(mp) || 0.5) * 1024 * 1024;
    const hRaw = Math.sqrt(targetPixels / ratio);
    const wRaw = hRaw * ratio;
    const w = Math.max(64, Math.round(wRaw / align) * align);
    const h = Math.max(64, Math.round(hRaw / align) * align);
    return { w, h };
  }

  function decimalMpToAlignedWH(decimalMp, aspect, align = 32) {
    const ratio = parseAspectRatioValue(aspect);
    const targetPixels = Math.max(0.1, Number(decimalMp) || 0.97) * 1_000_000;
    const hRaw = Math.sqrt(targetPixels / ratio);
    const wRaw = hRaw * ratio;
    const w = Math.max(64, Math.round(wRaw / align) * align);
    const h = Math.max(64, Math.round(hRaw / align) * align);
    const actualMp = ((w * h) / 1_000_000).toFixed(2);
    return { w, h, actualMp };
  }

  function isIdeogramCheckpointObj(c) {
    if (!c) return false;
    return c.family === "ideogram" || /ideogram/i.test(c.name || "");
  }

  function isIdeogramActive() {
    if (state.tab !== "image") return false;
    if (state.imageEngine === "ideogram") return true;
    const ckptVal = $("#checkpoint-select")?.value || "";
    return /ideogram/i.test(ckptVal);
  }

  function getResolutionPresetsForAspect(aspect, isImage = false) {
    const useIdeo = isImage && isIdeogramActive();
    const bucket = useIdeo ? RES_PRESETS.ideogram : isImage ? RES_PRESETS.image : RES_PRESETS.video;
    if (bucket[aspect]) return bucket[aspect];

    const tiers = useIdeo
      ? [
          { mp: 1.08, suffix: "★ 1K แนะนำ" },
          { mp: 2.36, suffix: "2K คมชัด" },
          { mp: 4.19, suffix: "Ultra" },
        ]
      : isImage
      ? [
          { mp: 2.02, suffix: "เร็ว" },
          { mp: 4.05, suffix: "คมชัด" },
          { mp: 8.2, suffix: "Ultra" },
          { mp: 16.8, suffix: "★ Native H3-Image" },
        ]
      : [
          { mp: 0.97, suffix: "★ แนะนำ" },
          { mp: 1.25, suffix: "คมชัด" },
          { mp: 0.59, suffix: "เร็ว" },
          { mp: 2.07, suffix: "Full HD" },
        ];

    const out = [];
    const seen = new Set();
    for (const t of tiers) {
      const { w, h, actualMp } = decimalMpToAlignedWH(t.mp, aspect, 32);
      const val = `${w}x${h}`;
      if (seen.has(val)) continue;
      seen.add(val);
      out.push({
        value: val,
        label: `${w} × ${h} (${actualMp} MP ${t.suffix})`,
      });
    }
    return out;
  }

  function computeAspectIconBox(ratioStr) {
    const r = parseAspectRatioValue(ratioStr);
    if (Math.abs(r - 1) < 0.06) return { w: 11, h: 11 };
    if (r > 1) {
      const w = Math.min(22, Math.max(13, Math.round(9 * Math.min(r, 2.45))));
      return { w, h: 9 };
    }
    const h = Math.min(15, Math.max(11, Math.round(9 / Math.max(r, 0.52))));
    return { w: 9, h };
  }

  function clearStage2ValidationErrors() {}

  function validateStage2Megapixels() {
    return true;
  }

  function updateTwoStagePreview() {
    updateStageBadgeFromInput();
  }

  function setRenderStages() {
    state.renderStages = 1;
    updateStageBadgeFromInput();
  }

  const CUSTOM_RES_VAL = "__custom__";

  function syncCustomSizeVisibility() {
    const wrap = $("#custom-size-wrap");
    const sel = $("#res-preset-select");
    if (wrap && sel) {
      wrap.hidden = sel.value !== CUSTOM_RES_VAL;
    }
  }

  function applySizeValueToResolutionControls(rawSize) {
    const norm = String(rawSize || "")
      .trim()
      .toLowerCase()
      .replace("×", "x")
      .replace(/\s+/g, "");
    if (!norm) return;
    $("#size-input").value = norm;
    const sel = $("#res-preset-select");
    if (sel) {
      const matched = Array.from(sel.options).some((o) => o.value !== CUSTOM_RES_VAL && o.value === norm);
      sel.value = matched ? norm : CUSTOM_RES_VAL;
    }
    syncCustomSizeVisibility();
    updateStageBadgeFromInput();
  }

  function populateResolutionSelect(keepCustom = false) {
    const list = getResolutionPresetsForAspect(state.aspect, state.tab === "image");
    const sel = $("#res-preset-select");
    const prevVal = $("#size-input").value.trim().toLowerCase().replace("×", "x").replace(/\s+/g, "");
    sel.innerHTML = "";
    for (const item of list) {
      const opt = document.createElement("option");
      opt.value = item.value;
      opt.textContent = item.label;
      sel.appendChild(opt);
    }
    const customOpt = document.createElement("option");
    customOpt.value = CUSTOM_RES_VAL;
    customOpt.textContent = "✎ กำหนดขนาดเอง (พิมพ์ กว้างxสูง)...";
    sel.appendChild(customOpt);

    const match = list.find((x) => x.value === prevVal);
    if (keepCustom && match) {
      sel.value = match.value;
    } else if (keepCustom && prevVal) {
      sel.value = CUSTOM_RES_VAL;
    } else {
      sel.value = list[0].value;
      $("#size-input").value = list[0].value;
    }
    syncCustomSizeVisibility();
    updateTwoStagePreview();
  }

  function updateStageBadgeFromInput() {
    if (state.wasRunning || state.currentOutputUrl) return;
    const badge = $("#stage-res-badge");
    if (!badge) return;
    const v = $("#size-input").value.trim().replace(/[xX]/g, " × ");
    badge.textContent = v;
  }

  function syncAspectButtons(activeAspect) {
    $$(".aspect-btn").forEach((b) => {
      const on = b.dataset.aspect === activeAspect;
      b.classList.toggle("is-active", on);
      b.setAttribute("aria-pressed", on ? "true" : "false");
    });
  }

  function renderAspectButtons() {
    const grid = $("#aspect-grid") || $(".aspect-grid");
    if (!grid) return;
    const items = state.aspectButtons;
    const count = items.length;
    const cols = count <= 5 ? Math.max(1, count) : count <= 8 ? 4 : 5;
    grid.style.setProperty("--aspect-cols", String(cols));
    grid.innerHTML = "";

    for (const item of items) {
      const btn = document.createElement("button");
      btn.type = "button";
      const on = item.ratio === state.aspect;
      btn.className = "aspect-btn" + (on ? " is-active" : "");
      btn.dataset.aspect = item.ratio;
      btn.setAttribute("aria-pressed", on ? "true" : "false");
      btn.title = `${item.name} (${item.ratio})`;

      const icon = document.createElement("span");
      icon.className = "aspect-icon";
      icon.setAttribute("aria-hidden", "true");
      const box = computeAspectIconBox(item.ratio);
      icon.style.setProperty("--icon-w", `${box.w}px`);
      icon.style.setProperty("--icon-h", `${box.h}px`);

      const ratioSpan = document.createElement("span");
      ratioSpan.className = "aspect-ratio-txt mono";
      ratioSpan.textContent = item.ratio;

      const nameSpan = document.createElement("span");
      nameSpan.className = "aspect-name-txt";
      nameSpan.textContent = item.name;

      btn.append(icon, ratioSpan, nameSpan);
      btn.addEventListener("click", () => {
        state.aspect = item.ratio;
        syncAspectButtons(state.aspect);
        populateResolutionSelect(false);
      });
      grid.appendChild(btn);
    }
  }

  renderAspectButtons();

  $("#res-preset-select").addEventListener("change", (e) => {
    if (e.target.value === CUSTOM_RES_VAL) {
      syncCustomSizeVisibility();
      const inp = $("#size-input");
      if (inp) {
        inp.focus();
        inp.select();
      }
      return;
    }
    $("#size-input").value = e.target.value;
    syncCustomSizeVisibility();
    updateStageBadgeFromInput();
  });

  $("#size-input").addEventListener("input", updateStageBadgeFromInput);

  // -------------------------------------------------------------------------
  // Mode Tabs (Ref2VA Studio / T2V & FL2VA / Image: H3-Image & Ideogram 4.6)
  // -------------------------------------------------------------------------
  function findIdeogramCheckpoint() {
    return state.checkpoints.find((c) => isIdeogramCheckpointObj(c)) || null;
  }

  function findViggleCheckpoint() {
    return (
      state.checkpoints.find((c) => /viggle.*nvfp4/i.test(c.name || "")) ||
      state.checkpoints.find((c) => /viggle.*int4/i.test(c.name || "")) ||
      state.checkpoints.find((c) => /viggle/i.test(c.name || "")) ||
      null
    );
  }

  function syncViggleMissingBox() {
    const missBox = $("#viggle-missing-box");
    if (!missBox) return;
    const remOn = Boolean($("#chk-remake-mode")?.checked);
    const hasViggle = Boolean(findViggleCheckpoint());
    missBox.hidden = !(remOn && !hasViggle);
  }

  function findH3ImageCheckpoint() {
    return (
      state.checkpoints.find((c) => c.capabilities && !c.capabilities.video && !isIdeogramCheckpointObj(c)) ||
      state.checkpoints.find((c) => /h3[_-]?image/i.test(c.name || "") && !isIdeogramCheckpointObj(c)) ||
      null
    );
  }

  function syncImageEngineBoxes() {
    const isImg = state.tab === "image";
    const bar = $("#image-engine-bar");
    if (bar) bar.hidden = !isImg;
    $$(".img-engine-btn").forEach((b) => {
      const active = b.dataset.imgEngine === state.imageEngine;
      b.classList.toggle("is-active", active);
      b.setAttribute("aria-pressed", active ? "true" : "false");
    });
    const isIdeo = isImg && state.imageEngine === "ideogram";
    const hasIdeo = Boolean(findIdeogramCheckpoint());
    const missBox = $("#ideogram-missing-box");
    if (missBox) missBox.hidden = !(isIdeo && !hasIdeo);
    const snapBox = $("#ideogram-snapback-box");
    if (snapBox) snapBox.hidden = !isIdeo;
    syncViggleMissingBox();
    syncConvertThaiButtonUI();
  }

  function pickBestIdeogramUpscaler() {
    const ups = state.upscalers || [];
    const hasSeed3b = ups.some(
      (u) => (u.name || "").toLowerCase().includes("seedvr") && !(u.name || "").toLowerCase().includes("7b")
    );
    if (hasSeed3b) return "seedvr2:x2";
    const hasSeed7b = ups.some(
      (u) => (u.name || "").toLowerCase().includes("seedvr") && (u.name || "").toLowerCase().includes("7b")
    );
    if (hasSeed7b) return "seedvr2-7b:x2";
    return "off";
  }

  function applyRecommendedImageEngineDefaults() {
    populateResolutionSelect(false);
    populateNativeUpscalerSelect();
    const upSel = $("#native-upscaler-select");
    if (state.imageEngine === "ideogram") {
      const bestUp = pickBestIdeogramUpscaler();
      if (upSel) upSel.value = bestUp;
      if (bestUp === "off") {
        if (state.aspect === "9:16") applySizeValueToResolutionControls("864x1536");
        else if (state.aspect === "16:9") applySizeValueToResolutionControls("1536x864");
      }
    } else if (upSel) {
      upSel.value = "off";
    }
  }

  function setImageEngine(eng, autoPickModel = true) {
    state.imageEngine = eng === "ideogram" ? "ideogram" : "h3";
    syncImageEngineBoxes();
    if (state.tab === "image" && autoPickModel) {
      if (state.imageEngine === "ideogram") {
        const ideoCkpt = findIdeogramCheckpoint();
        if (ideoCkpt) $("#checkpoint-select").value = ideoCkpt.name;
        $("#sampler-select").value = "euler";
        $("#steps-input").value = "12";
        $("#shift-input").value = "3/3";
        $("#cfg-input").value = "1.0";
      } else {
        const h3Img = findH3ImageCheckpoint();
        if (h3Img) $("#checkpoint-select").value = h3Img.name;
        $("#sampler-select").value = "euler";
        $("#steps-input").value = "6";
        $("#shift-input").value = "3/3";
        $("#cfg-input").value = "1.0";
      }
      state.loraRows = [];
      renderLoraRows();
      updateCheckpointBadges();
      applyRecommendedImageEngineDefaults();
    }
  }

  $$(".img-engine-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      setImageEngine(btn.dataset.imgEngine || "h3", true);
    });
  });

  $("#btn-goto-dl-ideogram")?.addEventListener("click", () => {
    openSystemSettingsDialog({ initialTab: "downloads", highlightItemId: "opt_ideogram_46" });
  });

  $("#btn-goto-dl-viggle")?.addEventListener("click", () => {
    openSystemSettingsDialog({ initialTab: "downloads", highlightItemId: "opt_viggle_remake" });
  });

  function setTab(tab, autoPickModel = true) {
    if (autoPickModel) state.activeKnots = "";
    state.tab = tab;
    $$(".mode-tab").forEach((b) => b.classList.toggle("is-active", b.dataset.tab === tab));

    const isImg = tab === "image";
    const isT2V = tab === "t2v";

    $("#card-duration").hidden = isImg;
    $("#fl2va-keyframes-box").hidden = !isT2V;
    $("#ref-pics-group").hidden = isT2V;
    $("#ref-vids-group").hidden = isImg || isT2V;
    $("#ref-auds-group").hidden = isImg;
    $("#btn-add-pic").hidden = isT2V;
    $("#btn-add-vid").hidden = isImg || isT2V;
    $("#btn-add-aud").hidden = isImg;
    $("#audio-mode-select").disabled = isImg;
    const dwdWrap = $("#dwd-field-wrap");
    if (dwdWrap) dwdWrap.hidden = isImg;
    const cardViggle = $("#card-viggle");
    if (cardViggle) cardViggle.hidden = isImg;
    const cardExtendDub = $("#card-extend-dub");
    if (cardExtendDub) cardExtendDub.hidden = isImg;
    const btnSb = $("#btn-toggle-storyboard");
    if (btnSb) btnSb.hidden = isImg;
    if (isImg && state.storyboardEnabled) {
      setStoryboardEnabled(false);
    }
    const btnBeat = $("#btn-insert-beat");
    if (btnBeat) btnBeat.hidden = isImg || state.storyboardEnabled;
    syncImageEngineBoxes();

    if (autoPickModel && state.checkpoints.length > 0) {
      const cur = $("#checkpoint-select").value;
      const curObj = state.checkpoints.find((c) => c.name === cur);
      if (isImg) {
        if (state.imageEngine === "ideogram") {
          const ideoCkpt = findIdeogramCheckpoint();
          if (ideoCkpt) $("#checkpoint-select").value = ideoCkpt.name;
          $("#sampler-select").value = "euler";
          $("#steps-input").value = "12";
          $("#shift-input").value = "3/3";
        } else {
          const imgCkpt = findH3ImageCheckpoint() || findIdeogramCheckpoint();
          if (imgCkpt) {
            $("#checkpoint-select").value = imgCkpt.name;
            if (isIdeogramCheckpointObj(imgCkpt)) {
              state.imageEngine = "ideogram";
            }
          }
          $("#sampler-select").value = "euler";
          $("#steps-input").value = state.imageEngine === "ideogram" ? "12" : "6";
          $("#shift-input").value = "3/3";
        }
        state.loraRows = [];
        renderLoraRows();
        syncImageEngineBoxes();
      } else if (curObj && curObj.capabilities && !curObj.capabilities.video) {
        const vidCkpt =
          state.checkpoints.find((c) => c.capabilities?.video && (tab === "t2v" ? c.name.toLowerCase().includes("fl2va") : c.name.toLowerCase().includes("ref2va"))) ||
          state.checkpoints.find((c) => c.capabilities?.video);
        if (vidCkpt) $("#checkpoint-select").value = vidCkpt.name;
        if (tab === "ref2va") {
          $("#sampler-select").value = "lcm";
          $("#steps-input").value = "6";
          $("#shift-input").value = "12/3";
        }
      }
      updateCheckpointBadges();
      applySmartLoraPairingForCheckpoint({ silent: true });
    }

    if (isImg && autoPickModel) {
      applyRecommendedImageEngineDefaults();
    } else {
      populateResolutionSelect(false);
      populateNativeUpscalerSelect();
    }
    updateLoraSmartBanner();
  }

  $$(".mode-tab").forEach((btn) => {
    btn.addEventListener("click", () => setTab(btn.dataset.tab, true));
  });

  // -------------------------------------------------------------------------
  // Spark Toggle & Seed Dice
  // -------------------------------------------------------------------------
  function setSpark(on) {
    state.spark = Boolean(on);
    $$(".spark-btn").forEach((b) => b.classList.toggle("is-active", (b.dataset.spark === "on") === state.spark));
  }

  $$(".spark-btn").forEach((btn) => {
    btn.addEventListener("click", () => setSpark(btn.dataset.spark === "on"));
  });

  function generateRandomSeed() {
    if (window.crypto && window.crypto.getRandomValues) {
      const buf = new Uint32Array(1);
      window.crypto.getRandomValues(buf);
      return (buf[0] % 2147483646) + 1;
    }
    return Math.floor(Math.random() * 2147483646) + 1;
  }

  function rollNewSeed() {
    const next = generateRandomSeed();
    const inp = $("#seed-input");
    if (inp) inp.value = String(next);
    return next;
  }

  function setSeedLocked(locked) {
    state.seedLocked = Boolean(locked);
    const btn = $("#btn-lock-seed");
    const inp = $("#seed-input");
    if (state.seedLocked && inp && Number(inp.value) < 0) {
      inp.value = String(state.lastActualSeed || generateRandomSeed());
    }
    if (btn) {
      btn.setAttribute("aria-pressed", state.seedLocked ? "true" : "false");
      btn.title = state.seedLocked
        ? "ล็อค Seed อยู่: จะใช้เลข Seed เดิมซ้ำในรอบถัดไป (คลิกเพื่อปลดล็อค)"
        : "ปลดล็อคอยู่: จะสุ่มเลข Seed ใหม่ทุกครั้งหลังเรนเดอร์เสร็จ (คลิกเพื่อล็อค Seed)";
    }
  }

  $("#btn-random-seed").addEventListener("click", (e) => {
    rollNewSeed();
    const btn = e.currentTarget;
    btn.classList.remove("is-rolling");
    void btn.offsetWidth;
    btn.classList.add("is-rolling");
  });

  $("#btn-lock-seed")?.addEventListener("click", () => {
    setSeedLocked(!state.seedLocked);
  });

  // -------------------------------------------------------------------------
  // LoRA & RefMod Dynamic Rows
  // -------------------------------------------------------------------------
  function currentAutoLoraMode() {
    const ckptName = $("#checkpoint-select").value || "";
    const obj = state.checkpoints.find((c) => c.name === ckptName);
    const fmt = (obj?.format || (ckptName.toLowerCase().includes("nvfp4") ? "NVFP4" : "INT8")).toUpperCase();
    return fmt === "NVFP4" || fmt === "INT4" || fmt === "W4A4" ? "branch" : "fold";
  }

  function formatCheckpointDisplay(ckptName) {
    const name = (ckptName || "").trim();
    if (!name) return "เลือกโมเดลหลัก (Checkpoint)...";
    const c = state.checkpoints.find((x) => x.name === name);
    if (!c) return name;
    const tag = c.format === "NVFP4" ? "⚡ NVFP4" : c.format;
    const src = c.source === "tela" ? "Tela" : "ComfyUI";
    return `[${tag} · ${c.size_gb} GB · ${src}] ${c.name}`;
  }

  function updateCheckpointBadges() {
    const ckptName = $("#checkpoint-select").value || "";
    const disp = formatCheckpointDisplay(ckptName);
    const trigTxt = $("#ckpt-trigger-text");
    const trigBtn = $("#ckpt-picker-trigger");
    if (trigTxt) trigTxt.textContent = disp;
    if (trigBtn) trigBtn.title = `${disp}\n(คลิกเพื่อพิมพ์คีย์เวิร์ดค้นหาโมเดลหลัก)`;
  }

  function setCheckpointValue(ckptName, fireChange = true) {
    const inp = $("#checkpoint-select");
    inp.value = ckptName || "";
    if (fireChange) {
      inp.dispatchEvent(new Event("change"));
    } else {
      updateCheckpointBadges();
    }
  }

  function hideCheckpointSyncBanner() {
    const el = $("#ckpt-sync-banner");
    if (el) {
      el.hidden = true;
      el.innerHTML = "";
    }
  }

  function showCheckpointSyncBanner(tone, messageText, undoFn = null) {
    const el = $("#ckpt-sync-banner");
    if (!el || !messageText) return;
    const isEn = window.TelaI18n?.getLang() === "en";
    el.innerHTML = "";
    el.className = `lora-smart-banner ckpt-sync-banner ${tone || "is-info"}`;
    const msgSpan = document.createElement("span");
    msgSpan.className = "lora-smart-msg";
    msgSpan.textContent = messageText;
    el.appendChild(msgSpan);

    const actWrap = document.createElement("div");
    actWrap.className = "lora-smart-actions";
    if (typeof undoFn === "function") {
      const undoBtn = document.createElement("button");
      undoBtn.type = "button";
      undoBtn.className = "lora-smart-chip";
      undoBtn.textContent = isEn ? "↩ Undo LoRA" : "↩ คืนค่า LoRA เดิม";
      undoBtn.addEventListener("click", () => {
        undoFn();
        hideCheckpointSyncBanner();
      });
      actWrap.appendChild(undoBtn);
    }
    const closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.className = "ckpt-sync-close";
    closeBtn.setAttribute("aria-label", isEn ? "Dismiss notice" : "ปิดข้อความแจ้งเตือน");
    closeBtn.textContent = "✕";
    closeBtn.addEventListener("click", hideCheckpointSyncBanner);
    actWrap.appendChild(closeBtn);
    el.appendChild(actWrap);
    el.hidden = false;
  }

  $("#checkpoint-select").addEventListener("change", () => {
    updateCheckpointBadges();
    const isEn = window.TelaI18n?.getLang() === "en";
    const ckptName = $("#checkpoint-select").value || "";
    const obj = state.checkpoints.find((c) => c.name === ckptName);
    const ckptProf = analyzeCheckpointProfile(ckptName);

    const prevLoras = state.loraRows.map((r) => ({ ...r }));
    const prevSteps = $("#steps-input")?.value || "6";
    const prevSampler = $("#sampler-select")?.value || "euler";
    const prevShift = $("#shift-input")?.value || "12/3";
    const prevCfg = $("#cfg-input")?.value || "1.0";
    const hadPresetKnots = Boolean(state.activeKnots);
    const syncNotes = [];

    // 1. Always clear hidden preset-specific sigma knots so they don't clash with the new checkpoint
    state.activeKnots = "";

    const qSel = $("#quant-select");
    if (qSel) {
      qSel.value = "auto";
    }

    // 2. Clear incompatible pi-H3 DWD preview adapter if user switched away from FL2VA/Hybrid video
    const dwdSel = $("#dwd-adapter-select");
    if (dwdSel && (dwdSel.value || "").trim()) {
      const dwdCompatible =
        ckptProf.modality === "fl2va" || ckptProf.modality === "hybrid";
      if (!dwdCompatible) {
        dwdSel.value = "";
        syncNotes.push(isEn ? "turned off incompatible DWD preview" : "ปิดโหมดพรีวิวด่วน DWD ที่ไม่ตรงรุ่น");
      }
    }

    // 3. Auto-sync Remake toggle & active Tab when user manually picks a cross-mode checkpoint
    const remakeChk = $("#chk-remake-mode");
    if (remakeChk) {
      if (ckptProf.modality === "viggle" && !remakeChk.checked) {
        if (state.tab !== "ref2va") {
          setTab("ref2va", false);
          populateResolutionSelect(false);
        }
      } else if (ckptProf.modality !== "viggle" && remakeChk.checked) {
        remakeChk.checked = false;
        remakeChk.dispatchEvent(new Event("change"));
      }
    }

    if (ckptProf.modality === "ideogram" || ckptProf.modality === "image") {
      const targetEng = ckptProf.modality === "ideogram" ? "ideogram" : "h3";
      const tabChanged = state.tab !== "image";
      const engChanged = state.imageEngine !== targetEng;
      state.imageEngine = targetEng;
      if (tabChanged) {
        setTab("image", false);
        syncNotes.push(
          isEn
            ? `switched to Image tab (${targetEng === "ideogram" ? "Ideogram 4.6" : "H3-Image"})`
            : `สลับไปแท็บ Image (${targetEng === "ideogram" ? "Ideogram 4.6" : "H3-Image"})`
        );
      }
      if (tabChanged || engChanged) {
        syncImageEngineBoxes();
        populateResolutionSelect(false);
      }
    } else if (state.tab === "image") {
      const targetVidTab = ckptProf.modality === "fl2va" ? "t2v" : "ref2va";
      setTab(targetVidTab, false);
      populateResolutionSelect(false);
      syncNotes.push(
        isEn
          ? `switched to ${targetVidTab === "t2v" ? "FL2VA,T2V" : "Ref2VA"} video tab`
          : `สลับไปแท็บวิดีโอ ${targetVidTab === "t2v" ? "FL2VA,T2V" : "Ref2VA"}`
      );
    } else if (ckptProf.modality === "fl2va" && state.tab === "ref2va") {
      setTab("t2v", false);
      syncNotes.push(isEn ? "switched to FL2VA,T2V tab" : "สลับไปแท็บ FL2VA,T2V ให้ตรงกับโมเดล");
    } else if (ckptProf.modality === "ref2va" && state.tab === "t2v") {
      setTab("ref2va", false);
      syncNotes.push(isEn ? "switched to Ref2VA tab" : "สลับไปแท็บ Ref2VA ให้ตรงกับโมเดล");
    } else if (state.tab === "image" && obj) {
      const nextEng = isIdeogramCheckpointObj(obj) ? "ideogram" : "h3";
      if (state.imageEngine !== nextEng) {
        state.imageEngine = nextEng;
        syncImageEngineBoxes();
        populateResolutionSelect(false);
      }
    }

    // 4. Auto-pair / clean LoRAs & sync upscaler compatibility for the newly selected checkpoint
    applySmartLoraPairingForCheckpoint({ silent: false });
    populateNativeUpscalerSelect();
    if (ckptProf.modality === "ideogram" || ckptProf.modality === "image") {
      const upSel = $("#native-upscaler-select");
      if (ckptProf.modality === "ideogram") {
        const bestUp = pickBestIdeogramUpscaler();
        if (upSel) upSel.value = bestUp;
        if (bestUp !== "off") {
          syncNotes.push(isEn ? `enabled ${bestUp === "seedvr2:x2" ? "SeedVR2 3B ×2" : "SeedVR2 7B ×2"} smooth skin upscale` : "เปิด SeedVR2 ×2 เกลี่ยผิวเนียนให้อัตโนมัติ");
        }
      } else if (upSel) {
        upSel.value = "off";
      }
    }

    // 5. Build clear inline feedback right beneath Checkpoint selector (Layer 1)
    const afterLoras = state.loraRows.filter((r) => r && (r.file || "").trim());
    const prevFilesSig = prevLoras.filter((r) => r && (r.file || "").trim()).map((r) => r.file).join("|");
    const afterFilesSig = afterLoras.map((r) => r.file).join("|");
    const lorasChanged = prevFilesSig !== afterFilesSig;

    if (lorasChanged || syncNotes.length > 0 || hadPresetKnots) {
      const activeSpeed = afterLoras.map((r) => analyzeLoraProfile(r.file)).find((lp) => lp.role === "speed");
      let summary = "";
      if (ckptProf.kind === "no_lora_supported") {
        summary = isEn
          ? `🔄 Switched to Ideogram 4.6 (12 Steps · H3 LoRAs cleared automatically)`
          : `🔄 ซิงก์โมเดล Ideogram 4.6 แล้ว (ตั้งค่า 12 Steps · ถอด LoRA ของ H3 ออกให้อัตโนมัติ)`;
      } else if (ckptProf.kind === "baked_distilled") {
        summary = isEn
          ? `🔄 Built-in speed model (${ckptProf.recSteps} Steps · ${ckptProf.recSampler}${lorasChanged ? " · redundant LoRA removed" : ""})`
          : `🔄 ซิงก์โมเดลสปีดในตัวแล้ว (${ckptProf.recSteps} Steps · ${ckptProf.recSampler}${lorasChanged ? " · ถอด LoRA ที่ไม่เข้ากันออกให้อัตโนมัติ" : ""})`;
      } else if (activeSpeed) {
        summary = isEn
          ? `🔄 Auto-paired LoRA: ${activeSpeed.shortTitle} (${activeSpeed.steps} Steps · ${activeSpeed.sampler})`
          : `🔄 จับคู่ LoRA ให้ตรงกับโมเดลใหม่แล้ว: ${activeSpeed.shortTitle} (${activeSpeed.steps} Steps · ${activeSpeed.sampler})`;
      } else {
        summary = isEn
          ? `🔄 Synced settings for "${ckptProf.name}"`
          : `🔄 ปรับการตั้งค่าให้เข้ากับโมเดลใหม่เรียบร้อยแล้ว`;
      }
      if (syncNotes.length > 0) {
        summary += ` · ${syncNotes.join(" · ")}`;
      }
      const hasHardIncompatibleInPrev = prevLoras.some((r) => {
        const role = analyzeLoraProfile(r.file).role;
        return ["other_arch", "dwd_adapter", "upscaler_adapter"].includes(role);
      });
      const canOfferUndo = lorasChanged && prevLoras.length > 0 && ckptProf.kind !== "no_lora_supported" && !hasHardIncompatibleInPrev;
      showCheckpointSyncBanner(
        "is-ok",
        summary,
        canOfferUndo
          ? () => {
              state.loraRows = prevLoras.map((r) => ({ ...r }));
              if ($("#steps-input")) $("#steps-input").value = prevSteps;
              if ($("#sampler-select")) $("#sampler-select").value = prevSampler;
              if ($("#shift-input")) $("#shift-input").value = prevShift;
              if ($("#cfg-input")) $("#cfg-input").value = prevCfg;
              renderLoraRows();
              scheduleSaveWorkspacePreferences();
            }
          : null
      );
    } else {
      hideCheckpointSyncBanner();
    }
    scheduleSaveWorkspacePreferences();
  });

  // -------------------------------------------------------------------------
  // Future-Proof Smart Model-LoRA Pairing Engine (Covers Singularity v2/v3+, DenoMix,
  // FL2VA, Hybrid, FastH3, Hyperflow, PRISM/TurboFusion, Viggle, H3-Image, Ideogram & Future H3 Models)
  // -------------------------------------------------------------------------
  function analyzeCheckpointProfile(ckptNameInput) {
    const ckptName = String(ckptNameInput ?? $("#checkpoint-select")?.value ?? "").trim();
    const obj = state.checkpoints.find((c) => c.name === ckptName);
    const low = ckptName.toLowerCase();

    if (!ckptName) {
      return { name: "", kind: "unknown", modality: "ref2va", recSteps: 6, recSampler: "lcm", recShift: "12/3", recCfg: 1.0 };
    }
    if (obj?.family === "ideogram" || low.includes("ideogram")) {
      return {
        name: ckptName,
        kind: "no_lora_supported",
        modality: "ideogram",
        recSteps: 12,
        recSampler: "euler",
        recShift: "3/3",
        recCfg: 1.0,
      };
    }
    if (low.includes("viggle") || low.includes("remake")) {
      return {
        name: ckptName,
        kind: "baked_distilled",
        modality: "viggle",
        recSteps: 6,
        recSampler: "euler",
        recShift: "12/3",
        recCfg: 1.0,
      };
    }
    const isImgOnly =
      (obj?.capabilities && !obj.capabilities.video && obj.capabilities.image) ||
      /h3[_-]?image|minimax[_-]h3[_-]image/.test(low);
    if (isImgOnly) {
      return {
        name: ckptName,
        kind: "baked_distilled",
        modality: "image",
        recSteps: 6,
        recSampler: "euler",
        recShift: "3/3",
        recCfg: 1.0,
      };
    }

    // Determine video modality (Hybrid vs FL2VA/T2V vs Ref2VA)
    let modality = "ref2va";
    if (/hybrid|omniref|b20[-_]49/.test(low) || (low.includes("fl2v") && low.includes("ref2v"))) {
      modality = "hybrid";
    } else if (/fl2v|t2va|_t2v|-t2v/.test(low) && !low.includes("ref2v")) {
      modality = "fl2va";
    }

    // Detect pre-distilled / baked-in speed checkpoints (future-proof token check)
    const stepMatch = low.match(/(?:^|[_-])([23468])[_-]?step/);
    const isBaked =
      Boolean(stepMatch) ||
      /fasth3|fast[_-]h3|fastvideo|hyperflow|flash|turbo|pika|anyflow|dmad|pdmd|(?:^|[_-])dmd(?:[_-]|$)|(?:^|[_-])acc[_-]|distill|lightning|(?:^|[_-])lcm(?:[_-]|$)/.test(
        low
      );

    if (isBaked) {
      let recSteps = stepMatch ? Number(stepMatch[1]) : 6;
      if (!stepMatch && /fasth3|fast[_-]h3|fastvideo/.test(low)) recSteps = 8;
      else if (!stepMatch && /4step|dmad|anyflow/.test(low)) recSteps = 4;
      const recSampler = /pika|lcm/.test(low) && !/euler/.test(low) ? "lcm" : "euler";
      return {
        name: ckptName,
        kind: "baked_distilled",
        modality,
        recSteps,
        recSampler,
        recShift: "12/3",
        recCfg: 1.0,
      };
    }

    // Standard / Fine-tuned Base Video Checkpoint (e.g. Singularity v2, Singularity v3, DenoMix v3, Base Ref2VA/FL2VA, future H3 base merges)
    return {
      name: ckptName,
      kind: "needs_speed_lora",
      modality,
      recSteps: 22,
      recSampler: "euler",
      recShift: "12/3",
      recCfg: 3.0,
    };
  }

  function analyzeLoraProfile(itemOrVal) {
    const rawVal = typeof itemOrVal === "string" ? itemOrVal : itemOrVal?.value || "";
    const item =
      typeof itemOrVal === "object" && itemOrVal
        ? itemOrVal
        : state.lorasCatalog.find((l) => l.value === rawVal) || null;
    const baseName = (item?.name || rawVal.replace(/\\/g, "/").split("/").pop() || "").trim();
    const low = baseName.toLowerCase();

    if (!baseName) {
      return { value: rawVal, name: "", role: "unknown", modality: "universal_video", archLabel: "" };
    }
    const headerArch = String(item?.arch || "").toLowerCase();
    const headerArchLabel = String(item?.arch_label || "").trim();
    if (headerArch === "dwd_adapter" || /dwd[_-]?adapter/.test(low)) {
      return {
        value: item?.value || rawVal,
        name: baseName,
        role: "dwd_adapter",
        modality: "adapter",
        archLabel: headerArchLabel || "pi-H3 DWD",
      };
    }
    if (headerArch === "upscaler_adapter" || /taomate_refvsr_adapter|refvsr_adapter/.test(low)) {
      return {
        value: item?.value || rawVal,
        name: baseName,
        role: "upscaler_adapter",
        modality: "adapter",
        archLabel: headerArchLabel || "TaoMate 2K",
      };
    }
    if (headerArch === "other_arch" || (/krea2|sdxl|flux|wan2|hunyuan|ltxv|sd15/.test(low) && !/h3|minimax/.test(low))) {
      return {
        value: item?.value || rawVal,
        name: baseName,
        role: "other_arch",
        modality: "other",
        archLabel: headerArchLabel || "Non-H3",
      };
    }

    let modality = "universal_video";
    if (/h3[_-]?image|p-h3-image/.test(low)) {
      modality = "image";
    } else if (/fl2v|t2va/.test(low) && !/ref2v|r2v/.test(low)) {
      modality = "fl2va";
    } else if (/ref2v/.test(low) && !/fl2v|t2va/.test(low)) {
      modality = "ref2va";
    }

    const stepMatch = low.match(/(?:^|[_-])([23468])[_-]?step/);
    const isSpeed =
      Boolean(stepMatch) ||
      /anyflow|pika|turbo|lightx2v|dmad|pdmd|(?:^|[_-])dmd(?:[_-]|$)|(?:^|[_-])acc[_-]|hyperflow|distill|lightning|(?:^|[_-])lcm(?:[_-]|$)/.test(
        low
      );

    if (isSpeed) {
      let steps = stepMatch ? Number(stepMatch[1]) : 6;
      if (!stepMatch) {
        if (/anyflow|dmad|pdmd|lightx2v/.test(low)) steps = 4;
        else if (/pika/.test(low)) steps = 6;
        else if (/turbo/.test(low)) steps = 4;
      }
      const isClassicPika6 = /pika/.test(low) && steps === 6 && !/turbo/.test(low);
      const sampler = isClassicPika6 ? "lcm" : "euler";
      const shift = modality === "image" ? "3/3" : "12/3";

      let rank = 50;
      if (/anyflow2/.test(low)) rank = 10;
      else if (/anyflow/.test(low)) rank = 12;
      else if (isClassicPika6) rank = 20;
      else if (/pika.*4step|turbo_fusion_4step|turbo_4step/.test(low)) rank = 25;
      else if (steps === 4) rank = 30;
      else if (steps === 8) rank = 35;
      else if (steps === 3) rank = 38;

      let shortTitle = baseName.replace(/\.safetensors$/i, "");
      if (/anyflow2/.test(low)) {
        shortTitle = modality === "fl2va" ? "AnyFlow2 T2VA (4-Step)" : "AnyFlow2 Ref2VA (4-Step)";
      } else if (isClassicPika6) {
        shortTitle = modality === "fl2va" ? "Pika Flex FL2VA (6-Step)" : "Pika Flex Ref2VA (6-Step)";
      } else if (/pika.*4step/.test(low)) {
        shortTitle = modality === "fl2va" ? "Pika Turbo FL2VA (4-Step)" : "Pika Turbo Ref2VA (4-Step)";
      }

      return {
        value: item?.value || rawVal,
        name: baseName,
        shortTitle,
        role: "speed",
        modality,
        steps,
        sampler,
        shift,
        cfg: 1.0,
        rank,
      };
    }

    return {
      value: item?.value || rawVal,
      name: baseName,
      shortTitle: baseName.replace(/\.safetensors$/i, ""),
      role: "style",
      modality,
    };
  }

  function effectiveTargetVideoModality(ckptProf) {
    if (ckptProf.modality === "fl2va") return "fl2va";
    if (ckptProf.modality === "ref2va") return "ref2va";
    if (ckptProf.modality === "hybrid") return state.tab === "t2v" ? "fl2va" : "ref2va";
    return ckptProf.modality;
  }

  function isLoraModalityCompatible(loraProf, ckptProf) {
    if (!loraProf || !ckptProf) return true;
    if (["dwd_adapter", "upscaler_adapter", "other_arch"].includes(loraProf.role)) return false;
    if (ckptProf.kind === "no_lora_supported" || ckptProf.modality === "viggle") return false;
    if (ckptProf.modality === "image") return loraProf.modality === "image";
    if (loraProf.modality === "image") return false;
    if (ckptProf.modality === "hybrid" || loraProf.modality === "universal_video") return true;
    return loraProf.modality === ckptProf.modality;
  }

  function evaluateLoraCompatibility(itemOrVal, ckptProfInput) {
    const ckptProf = ckptProfInput || analyzeCheckpointProfile();
    const lp = analyzeLoraProfile(itemOrVal);
    const isEn = window.TelaI18n?.getLang() === "en";

    if (lp.role === "dwd_adapter") {
      return {
        tier: 4,
        profile: lp,
        badgeClass: "is-incompatible",
        badgeText: isEn ? "⛔ Use in DWD menu" : "⛔ ใช้ในช่อง DWD",
      };
    }
    if (lp.role === "upscaler_adapter") {
      return {
        tier: 4,
        profile: lp,
        badgeClass: "is-incompatible",
        badgeText: isEn ? "⛔ TaoMate 2K Adapter" : "⛔ ตัวเสริมอัพสเกล 2K",
      };
    }
    if (lp.role === "other_arch") {
      const fam = lp.archLabel && lp.archLabel !== "Non-H3" ? ` (${lp.archLabel})` : "";
      return {
        tier: 4,
        profile: lp,
        badgeClass: "is-incompatible",
        badgeText: isEn ? `⛔ Incompatible${fam}` : `⛔ คนละค่าย${fam}`,
      };
    }
    if (ckptProf.kind === "no_lora_supported") {
      return {
        tier: 4,
        profile: lp,
        badgeClass: "is-incompatible",
        badgeText: isEn ? "⛔ Ideogram uses no LoRA" : "⛔ Ideogram ไม่ใช้ LoRA",
      };
    }
    if (ckptProf.modality === "viggle") {
      return {
        tier: 3,
        profile: lp,
        badgeClass: "is-mismatch",
        badgeText: isEn ? "⚠️ Viggle uses no LoRA" : "⚠️ Viggle ไม่ต้องใส่ LoRA",
      };
    }
    if (ckptProf.kind === "baked_distilled") {
      if (lp.role === "speed") {
        return {
          tier: 3,
          profile: lp,
          badgeClass: "is-mismatch",
          badgeText: isEn ? "⚠️ Redundant Speed LoRA" : "⚠️ ซ้ำซ้อน (โมเดลมีในตัวแล้ว)",
        };
      }
      if (isLoraModalityCompatible(lp, ckptProf)) {
        return {
          tier: 1,
          profile: lp,
          badgeClass: "is-style",
          badgeText: isEn ? "🎨 Optional Style" : "🎨 เสริมสไตล์ได้",
        };
      }
      return {
        tier: 3,
        profile: lp,
        badgeClass: "is-mismatch",
        badgeText: isEn ? "⚠️ Different Mode" : "⚠️ คนละโหมด",
      };
    }

    // ckptProf.kind === "needs_speed_lora"
    const wantedMod = effectiveTargetVideoModality(ckptProf);
    if (lp.role === "speed") {
      if (isLoraModalityCompatible(lp, ckptProf)) {
        const exactModMatch = lp.modality === wantedMod;
        return {
          tier: exactModMatch ? 0 : 1,
          profile: lp,
          badgeClass: "is-rec",
          badgeText: isEn
            ? `★ Match · ${lp.steps}-Step ${lp.sampler}`
            : `★ แนะนำ · ${lp.steps}-Step (${lp.sampler})`,
        };
      }
      return {
        tier: 3,
        profile: lp,
        badgeClass: "is-mismatch",
        badgeText:
          lp.modality === "fl2va"
            ? isEn
              ? "⚠️ For FL2VA only"
              : "⚠️ สำหรับโมเดล FL2VA"
            : isEn
              ? "⚠️ For Ref2VA only"
              : "⚠️ สำหรับโมเดล Ref2VA",
      };
    }

    if (isLoraModalityCompatible(lp, ckptProf)) {
      return {
        tier: 2,
        profile: lp,
        badgeClass: "is-style",
        badgeText: isEn ? "🎨 Add-on Style" : "🎨 เสริมสไตล์/ท่าทาง",
      };
    }
    return {
      tier: 3,
      profile: lp,
      badgeClass: "is-mismatch",
      badgeText: isEn ? "⚠️ Different Mode" : "⚠️ คนละโหมด",
    };
  }

  function findRecommendedSpeedLoras(ckptProfInput) {
    const ckptProf = ckptProfInput || analyzeCheckpointProfile();
    if (ckptProf.kind !== "needs_speed_lora") return [];
    const wantedMod = effectiveTargetVideoModality(ckptProf);
    const matches = [];
    for (const item of state.lorasCatalog) {
      if (/\bcopy\b/i.test(item.name || "")) continue;
      const lp = analyzeLoraProfile(item);
      if (lp.role !== "speed") continue;
      if (!isLoraModalityCompatible(lp, ckptProf)) continue;
      const modPenalty = lp.modality === wantedMod ? 0 : lp.modality === "universal_video" ? 8 : 15;
      matches.push({ item, profile: lp, score: lp.rank + modPenalty });
    }
    matches.sort((a, b) => a.score - b.score);
    return matches;
  }

  function applySpeedLoraParams(lp, { logChange = false } = {}) {
    if (!lp || lp.role !== "speed") return;
    if ($("#steps-input")) $("#steps-input").value = String(lp.steps);
    if ($("#sampler-select")) {
      const sel = $("#sampler-select");
      if ([...sel.options].some((o) => o.value === lp.sampler)) {
        sel.value = lp.sampler;
      }
    }
    if ($("#shift-input")) $("#shift-input").value = lp.shift || "12/3";
    if ($("#cfg-input")) $("#cfg-input").value = String(lp.cfg ?? 1.0);
    setSpark(true);
    setRenderStages(1);
    if (logChange) {
      appendLogLine(
        `⚡ จับคู่ Speed LoRA "${lp.shortTitle}" — ตั้งค่าอัตโนมัติเป็น Steps=${lp.steps} · Sampler=${lp.sampler} · Shift=${lp.shift} · CFG=1.0`
      );
    }
  }

  function applySmartLoraPairingForCheckpoint({ onlyIfEmptyOrMismatched = false, silent = false } = {}) {
    if (Boolean($("#chk-remake-mode")?.checked)) {
      updateLoraSmartBanner();
      return;
    }
    const dwdOn = Boolean(($("#dwd-adapter-select")?.value || "").trim()) && state.tab !== "image";
    if (dwdOn) {
      updateLoraSmartBanner();
      return;
    }
    const ckptProf = analyzeCheckpointProfile();
    if (!ckptProf.name) {
      updateLoraSmartBanner();
      return;
    }

    const activeRows = state.loraRows.filter((r) => r && (r.file || "").trim());
    const styleRows = activeRows.filter((r) => analyzeLoraProfile(r.file).role === "style" && isLoraModalityCompatible(analyzeLoraProfile(r.file), ckptProf));
    const speedRows = activeRows.filter((r) => analyzeLoraProfile(r.file).role === "speed");

    if (ckptProf.kind === "no_lora_supported") {
      if (state.loraRows.length > 0) {
        state.loraRows = [];
      }
      if ($("#steps-input")) $("#steps-input").value = String(ckptProf.recSteps);
      if ($("#sampler-select")) $("#sampler-select").value = ckptProf.recSampler;
      if ($("#shift-input")) $("#shift-input").value = ckptProf.recShift;
      if ($("#cfg-input")) $("#cfg-input").value = "1.0";
      renderLoraRows();
      return;
    }

    if (ckptProf.kind === "baked_distilled") {
      const hadRedundantSpeed = speedRows.length > 0 || activeRows.length !== styleRows.length;
      if (hadRedundantSpeed) {
        state.loraRows = styleRows;
      }
      if (!onlyIfEmptyOrMismatched || hadRedundantSpeed) {
        if ($("#steps-input")) $("#steps-input").value = String(ckptProf.recSteps);
        if ($("#sampler-select")) $("#sampler-select").value = ckptProf.recSampler;
        if ($("#shift-input")) $("#shift-input").value = ckptProf.recShift;
        if ($("#cfg-input")) $("#cfg-input").value = String(ckptProf.recCfg);
        if (!silent) {
          appendLogLine(
            `✅ โมเดล "${ckptProf.name}" มีความเร็วฝังในตัวอยู่แล้ว — ถอด Speed LoRA ซ้ำซ้อนและตั้งค่า Steps=${ckptProf.recSteps} · Sampler=${ckptProf.recSampler} ให้อัตโนมัติ`
          );
        }
      }
      renderLoraRows();
      return;
    }

    // ckptProf.kind === "needs_speed_lora"
    const compatSpeedRows = speedRows.filter((r) => isLoraModalityCompatible(analyzeLoraProfile(r.file), ckptProf));
    if (compatSpeedRows.length === 1 && speedRows.length === 1) {
      // Already has exactly 1 compatible speed LoRA -> just sync its ideal steps/sampler if user switched checkpoints
      const keepLp = analyzeLoraProfile(compatSpeedRows[0].file);
      state.loraRows = [compatSpeedRows[0], ...styleRows];
      if (!onlyIfEmptyOrMismatched) {
        applySpeedLoraParams(keepLp, { logChange: !silent });
      }
      renderLoraRows();
      return;
    }

    const recs = findRecommendedSpeedLoras(ckptProf);
    if (recs.length > 0) {
      const best = recs[0];
      state.loraRows = [{ file: best.item.value, strength: "1.0", mode: "auto" }, ...styleRows];
      applySpeedLoraParams(best.profile, { logChange: !silent });
      renderLoraRows();
    } else {
      // No compatible Speed LoRA installed on disk -> remove wrong-modality / foreign-arch LoRAs and warn clearly in banner
      if (activeRows.length !== styleRows.length) {
        state.loraRows = styleRows;
      }
      renderLoraRows();
    }
  }

  function updateLoraSmartBanner() {
    const banner = $("#lora-smart-banner");
    if (!banner) return;

    const isEn = window.TelaI18n?.getLang() === "en";
    const ckptProf = analyzeCheckpointProfile();
    if (!ckptProf.name) {
      banner.hidden = true;
      return;
    }

    banner.innerHTML = "";
    banner.hidden = false;

    const addMsgAndActions = (tone, msgText, buttons = []) => {
      banner.className = `lora-smart-banner ${tone}`;
      const span = document.createElement("span");
      span.className = "lora-smart-msg";
      span.textContent = msgText;
      banner.appendChild(span);
      if (buttons.length > 0) {
        const actWrap = document.createElement("div");
        actWrap.className = "lora-smart-actions";
        for (const bSpec of buttons) {
          const b = document.createElement("button");
          b.type = "button";
          b.className = "lora-smart-chip" + (bSpec.isFix ? " is-fix" : "");
          b.textContent = bSpec.label;
          b.addEventListener("click", bSpec.onClick);
          actWrap.appendChild(b);
        }
        banner.appendChild(actWrap);
      }
    };

    const dwdVal = ($("#dwd-adapter-select")?.value || "").trim();
    if (dwdVal && state.tab !== "image") {
      addMsgAndActions(
        "is-info",
        isEn
          ? "⚡ Fast Preview (pi-H3 DWD) is ON — LoRA stack is bypassed automatically for 2–4 step preview."
          : "⚡ เปิดพรีวิวด่วน pi-H3 DWD อยู่ — ระบบข้ามรายการ LoRA ชั่วคราวให้อัตโนมัติ"
      );
      return;
    }

    const activeRows = state.loraRows.filter((r) => r && (r.file || "").trim());
    const hardBadRows = activeRows.filter((r) =>
      ["other_arch", "dwd_adapter", "upscaler_adapter"].includes(analyzeLoraProfile(r.file).role)
    );

    if (ckptProf.kind === "no_lora_supported") {
      if (activeRows.length > 0) {
        addMsgAndActions(
          "is-warn",
          isEn
            ? "⛔ Ideogram 4.6 does not use H3 LoRAs — remove attached LoRAs before rendering."
            : "⛔ โมเดล Ideogram 4.6 ไม่ใช้ไฟล์ LoRA ของ H3 — กดถอดออกเพื่อป้องกันข้อผิดพลาด",
          [
            {
              label: isEn ? "🧹 Clear LoRAs" : "🧹 ถอด LoRA ออกอัตโนมัติ",
              isFix: true,
              onClick: () => {
                state.loraRows = [];
                renderLoraRows();
                scheduleSaveWorkspacePreferences();
              },
            },
          ]
        );
      } else {
        addMsgAndActions(
          "is-info",
          isEn
            ? "ℹ️ Ideogram 4.6 works standalone at 12 Steps (does not use H3 LoRAs)."
            : "ℹ️ โมเดล Ideogram 4.6 ทำงานสมบูรณ์ในตัว (12 Steps · ไม่ต้องใส่ไฟล์ LoRA)"
        );
      }
      return;
    }

    if (hardBadRows.length > 0) {
      const badLp = analyzeLoraProfile(hardBadRows[0].file);
      const reasonTh =
        badLp.role === "dwd_adapter"
          ? `ไฟล์ "${badLp.name}" เป็นตัวเร่งพรีวิว DWD (ต้องเลือกในช่อง pi-H3 DWD ด้านบน ไม่ใช่ช่อง LoRA)`
          : badLp.role === "upscaler_adapter"
            ? `ไฟล์ "${badLp.name}" เป็นตัวเสริมอัพสเกล TaoMate 2K (ไม่สามารถใส่ในช่อง LoRA ปกติได้)`
            : `ไฟล์ "${badLp.name}" เป็น LoRA คนละสถาปัตยกรรม (${badLp.archLabel || "ไม่ใช่ MiniMax-H3"}) ใช้เรนเดอร์ร่วมกันไม่ได้`;
      const reasonEn =
        badLp.role === "dwd_adapter"
          ? `"${badLp.name}" is a pi-H3 DWD Adapter (select it in the DWD field above, not in LoRA stack).`
          : badLp.role === "upscaler_adapter"
            ? `"${badLp.name}" is a TaoMate 2K upscaler adapter (not a regular LoRA).`
            : `"${badLp.name}" is a non-H3 LoRA (${badLp.archLabel || "incompatible architecture"}) and will fail if rendered.`;
      addMsgAndActions("is-warn", `⛔ ${isEn ? reasonEn : reasonTh}`, [
        {
          label: isEn ? "🧹 Remove Incompatible LoRA" : "🧹 ถอดไฟล์ที่ไม่เข้ากันออก",
          isFix: true,
          onClick: () => {
            applySmartLoraPairingForCheckpoint({ silent: false });
            scheduleSaveWorkspacePreferences();
          },
        },
      ]);
      return;
    }

    const speedRows = activeRows.filter((r) => analyzeLoraProfile(r.file).role === "speed");
    const badModRows = activeRows.filter((r) => !isLoraModalityCompatible(analyzeLoraProfile(r.file), ckptProf));

    if (ckptProf.kind === "baked_distilled") {
      if (badModRows.length > 0 && speedRows.length === 0) {
        addMsgAndActions(
          "is-warn",
          isEn
            ? "⚠️ Attached LoRA is incompatible with this checkpoint mode (e.g. Video LoRA on Still Image / Viggle model)."
            : "⚠️ มีไฟล์ LoRA คนละโหมดกับโมเดลที่เลือกอยู่ (เช่น เอา LoRA วิดีโอมาใส่โมเดลภาพนิ่ง/Viggle)",
          [
            {
              label: isEn ? "🧹 Remove Mismatched LoRA" : "🧹 ถอด LoRA ที่ไม่เข้ากันออก",
              isFix: true,
              onClick: () => {
                applySmartLoraPairingForCheckpoint({ silent: false });
                scheduleSaveWorkspacePreferences();
              },
            },
          ]
        );
        return;
      }
      if (speedRows.length > 0 || badModRows.length > 0) {
        addMsgAndActions(
          "is-warn",
          isEn
            ? `⚠️ This model already has built-in ${ckptProf.recSteps}-step speed — remove redundant Speed LoRA to avoid artifacts.`
            : `⚠️ โมเดลนี้ฝังความเร็ว ${ckptProf.recSteps}-Step ในตัวอยู่แล้ว ไม่ควรใส่ Speed LoRA ซ้ำ`,
          [
            {
              label: isEn ? "🧹 Auto-Clean LoRA" : "🧹 ถอด LoRA ซ้ำออกอัตโนมัติ",
              isFix: true,
              onClick: () => {
                applySmartLoraPairingForCheckpoint({ silent: false });
                scheduleSaveWorkspacePreferences();
              },
            },
          ]
        );
      } else {
        addMsgAndActions(
          "is-ok",
          isEn
            ? `✅ Ready built-in (${ckptProf.recSteps} Steps · ${ckptProf.recSampler}) — no Speed LoRA needed.`
            : `✅ โมเดลนี้พร้อมใช้ในตัว (${ckptProf.recSteps} Steps · ${ckptProf.recSampler}) — ไม่ต้องใส่ Speed LoRA`
        );
      }
      return;
    }

    // ckptProf.kind === "needs_speed_lora"
    const recs = findRecommendedSpeedLoras(ckptProf);
    if (badModRows.length > 0) {
      addMsgAndActions(
        "is-warn",
        isEn
          ? "⚠️ Selected LoRA belongs to a different mode (FL2VA vs Ref2VA) than this checkpoint."
          : "⚠️ มี LoRA คนละสายกับโมเดลที่เลือก (เช่น เอา FL2VA มาใส่ Ref2VA)",
        [
          {
            label: isEn ? "✨ Auto-Match Correct LoRA" : "✨ สลับเป็น LoRA ตรงรุ่นอัตโนมัติ",
            isFix: true,
            onClick: () => {
              applySmartLoraPairingForCheckpoint({ silent: false });
              scheduleSaveWorkspacePreferences();
            },
          },
        ]
      );
      return;
    }

    if (speedRows.length > 1) {
      addMsgAndActions(
        "is-warn",
        isEn
          ? "⚠️ Multiple Speed LoRAs stacked together — keep only 1 Speed LoRA to prevent over-sharpening/burn."
          : "⚠️ มี Speed LoRA ซ้อนกันหลายตัว (ภาพอาจไหม้หรือเพี้ยน ควรใช้ Speed LoRA เพียง 1 ตัว)",
        [
          {
            label: isEn ? "✨ Keep Best 1 Only" : "✨ เหลือตัวที่เหมาะสุด 1 ตัว",
            isFix: true,
            onClick: () => {
              applySmartLoraPairingForCheckpoint({ silent: false });
              scheduleSaveWorkspacePreferences();
            },
          },
        ]
      );
      return;
    }

    if (speedRows.length === 0) {
      const stepsNow = Number($("#steps-input")?.value) || 6;
      if (stepsNow >= 12) {
        const chips = [];
        if (recs.length > 0) {
          const best = recs[0].profile;
          chips.push({
            label: isEn ? `⚡ Switch to ${best.shortTitle}` : `⚡ สลับเป็น ${best.shortTitle}`,
            isFix: false,
            onClick: () => {
              applySmartLoraPairingForCheckpoint({ silent: false });
              scheduleSaveWorkspacePreferences();
            },
          });
        }
        addMsgAndActions(
          "is-info",
          isEn
            ? `ℹ️ High-Detail Base Mode (${stepsNow} Steps · running without Speed LoRA)`
            : `ℹ️ โหมด Base ละเอียดสูง (${stepsNow} Steps · รันโดยไม่ใช้ Speed LoRA)`,
          chips
        );
        return;
      }
      if (recs.length > 0) {
        const best = recs[0].profile;
        addMsgAndActions(
          "is-warn",
          isEn
            ? `⚠️ Base model without Speed LoRA needs 20–24 Steps (or pair ${best.shortTitle} for fast ${best.steps}-Step render).`
            : `⚠️ โมเดล Base ยังไม่ได้ใส่ Speed LoRA (ถ้าไม่ใส่ต้องใช้ 20+ Steps · แนะนำจับคู่ ${best.shortTitle})`,
          [
            {
              label: isEn ? `⚡ Auto-Pair ${best.shortTitle}` : `⚡ ใส่ ${best.shortTitle} อัตโนมัติ`,
              isFix: true,
              onClick: () => {
                applySmartLoraPairingForCheckpoint({ silent: false });
                scheduleSaveWorkspacePreferences();
              },
            },
          ]
        );
      } else {
        const dlTarget = effectiveTargetVideoModality(ckptProf) === "fl2va" ? "opt_fl2va_bundle" : "req_anyflow2_ref2va";
        addMsgAndActions(
          "is-warn",
          isEn
            ? "⚠️ No matching Speed LoRA found on disk for this Base model (download free or use 22 Steps · CFG 3.0)."
            : "⚠️ ยังไม่มีไฟล์ Speed LoRA คู่กับโมเดลนี้ในเครื่อง (ดาวน์โหลดฟรี หรือตั้ง 22 Steps · CFG 3.0)",
          [
            {
              label: isEn ? "⬇ Download Matching LoRA" : "⬇ ดาวน์โหลด LoRA คู่โมเดลนี้",
              isFix: true,
              onClick: () => openSystemSettingsDialog({ initialTab: "downloads", highlightItemId: dlTarget }),
            },
          ]
        );
      }
      return;
    }

    // Exactly 1 compatible Speed LoRA active! Offer quick-switch chip if an alternate top Speed LoRA (e.g. AnyFlow2 vs Pika) exists
    const activeLp = analyzeLoraProfile(speedRows[0].file);
    const altRec = recs.find(
      (r) =>
        r.item.value !== speedRows[0].file &&
        ((/anyflow2/.test(activeLp.name.toLowerCase()) && /pika/.test(r.profile.name.toLowerCase()) && r.profile.steps === 6) ||
          (/pika/.test(activeLp.name.toLowerCase()) && /anyflow2/.test(r.profile.name.toLowerCase())))
    );
    const chips = [];
    if (altRec) {
      chips.push({
        label: isEn ? `⇄ Switch to ${altRec.profile.shortTitle}` : `⇄ สลับเป็น ${altRec.profile.shortTitle}`,
        isFix: false,
        onClick: () => {
          const styleOnly = activeRows.filter((r) => analyzeLoraProfile(r.file).role !== "speed");
          state.loraRows = [{ file: altRec.item.value, strength: "1.0", mode: "auto" }, ...styleOnly];
          applySpeedLoraParams(altRec.profile, { logChange: true });
          renderLoraRows();
          scheduleSaveWorkspacePreferences();
        },
      });
    }
    addMsgAndActions(
      "is-ok",
      isEn
        ? `✅ Matched: ${activeLp.shortTitle} (${activeLp.steps} Steps · ${activeLp.sampler})`
        : `✅ จับคู่ตรงสายแล้ว: ${activeLp.shortTitle} (${activeLp.steps} Steps · ${activeLp.sampler})`,
      chips
    );
  }

  function matchCatalogLoraValue(rawFile) {
    const target = (rawFile || "").trim();
    if (!target) return "";
    const exact = state.lorasCatalog.find((l) => l.value === target);
    if (exact) return exact.value;
    const low = target.toLowerCase().replace(/\\/g, "/");
    const base = low.split("/").pop();
    const byName = state.lorasCatalog.find(
      (l) => (l.name || "").toLowerCase() === base || (l.label || "").toLowerCase() === low
    );
    return byName ? byName.value : target;
  }

  function displayLabelForLoraValue(rawFile) {
    const val = (rawFile || "").trim();
    if (!val) return "เลือกไฟล์ LoRA...";
    const found = state.lorasCatalog.find((l) => l.value === val);
    if (found) return found.label;
    return val.replace(/\\/g, "/").split("/").pop() || val;
  }

  // -------------------------------------------------------------------------
  // Keyword-Searchable LoRA Dropdown Popover
  // -------------------------------------------------------------------------
  const loraPickerPopover = $("#lora-picker-popover");
  const loraPickerSearch = $("#lora-picker-search");
  const loraPickerOptions = $("#lora-picker-options");
  const loraPickerMatchCount = $("#lora-picker-match-count");
  const hasNativePopover = Object.hasOwn(HTMLElement.prototype, "popover");

  let activeLoraRowIdx = -1;
  let activeLoraTriggerBtn = null;
  let filteredLoraItems = [];
  let highlightedLoraIdx = 0;

  function appendHighlightedText(container, text, tokens) {
    if (!tokens.length) {
      container.textContent = text;
      return;
    }
    const escaped = tokens.map((t) => t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
    const rx = new RegExp(`(${escaped.join("|")})`, "gi");
    let lastIdx = 0;
    let match;
    while ((match = rx.exec(text)) !== null) {
      if (match.index > lastIdx) {
        container.appendChild(document.createTextNode(text.slice(lastIdx, match.index)));
      }
      const mk = document.createElement("mark");
      mk.textContent = match[0];
      container.appendChild(mk);
      lastIdx = rx.lastIndex;
    }
    if (lastIdx < text.length) {
      container.appendChild(document.createTextNode(text.slice(lastIdx)));
    }
  }

  function closeLoraPicker() {
    if (!loraPickerPopover) return;
    if (hasNativePopover) {
      if (loraPickerPopover.matches(":popover-open")) {
        loraPickerPopover.hidePopover();
      }
    } else {
      loraPickerPopover.classList.remove("is-manual-open");
      loraPickerPopover.hidden = true;
    }
    if (activeLoraTriggerBtn) {
      activeLoraTriggerBtn.setAttribute("aria-expanded", "false");
    }
  }

  function applyAnyFlow2ParamsIfMatched(loraFileOrName) {
    const low = String(loraFileOrName || "").toLowerCase();
    if (!low.includes("anyflow2")) return;
    $("#steps-input").value = "4";
    $("#sampler-select").value = "euler";
    $("#shift-input").value = "12/3";
    $("#cfg-input").value = "1.0";
    setSpark(true);
    setRenderStages(1, false);
    appendLogLine("⚡ เลือก AnyFlow2 4-Step LoRA — ปรับพารามิเตอร์อัตโนมัติเป็น Steps=4 · Sampler=euler · Shift=12/3 · CFG=1.0 (โหมด 1 ขั้นตอน)");
  }

  function selectLoraFromPicker(item) {
    suppressPickerReopenUntil = performance.now() + 260;
    const targetIdx = activeLoraRowIdx;
    if (targetIdx >= 0 && state.loraRows[targetIdx]) {
      state.loraRows[targetIdx].file = item.value;
      const lp = analyzeLoraProfile(item);
      if (lp.role === "speed") {
        applySpeedLoraParams(lp, { logChange: true });
      }
      renderLoraRows();
      scheduleSaveWorkspacePreferences();
    }
    closeLoraPicker();
    $(`#lora-trigger-${targetIdx}`)?.focus();
  }

  function renderLoraPickerOptions(queryStr) {
    if (!loraPickerOptions) return;
    const tokens = (queryStr || "")
      .toLowerCase()
      .trim()
      .split(/\s+/)
      .filter(Boolean);

    const curVal = activeLoraRowIdx >= 0 ? state.loraRows[activeLoraRowIdx]?.file || "" : "";
    const ckptProf = analyzeCheckpointProfile();

    const evaluated = state.lorasCatalog
      .filter((l) => {
        if (!tokens.length) return true;
        const hay = `${l.label} ${l.name || ""} ${l.source || ""}`.toLowerCase();
        return tokens.every((tk) => hay.includes(tk));
      })
      .map((item) => ({ item, compat: evaluateLoraCompatibility(item, ckptProf) }));

    evaluated.sort((a, b) => {
      if (a.compat.tier !== b.compat.tier) return a.compat.tier - b.compat.tier;
      const ra = a.compat.profile.rank ?? 99;
      const rb = b.compat.profile.rank ?? 99;
      if (ra !== rb) return ra - rb;
      return (a.item.label || "").localeCompare(b.item.label || "");
    });

    filteredLoraItems = evaluated.map((x) => x.item);

    if (loraPickerMatchCount) {
      loraPickerMatchCount.textContent = tokens.length
        ? `${filteredLoraItems.length}/${state.lorasCatalog.length}`
        : `${state.lorasCatalog.length}`;
    }

    loraPickerOptions.innerHTML = "";

    if (filteredLoraItems.length === 0) {
      const empty = document.createElement("div");
      empty.className = "lora-picker-empty";
      empty.textContent = `ไม่พบไฟล์ LoRA ที่ตรงกับ "${queryStr.trim()}"`;
      loraPickerOptions.appendChild(empty);
      highlightedLoraIdx = -1;
      return;
    }

    if (!tokens.length) {
      const selIdx = filteredLoraItems.findIndex((l) => l.value === curVal);
      highlightedLoraIdx = selIdx >= 0 ? selIdx : 0;
    } else {
      highlightedLoraIdx = Math.min(Math.max(0, highlightedLoraIdx), filteredLoraItems.length - 1);
    }

    const isEn = window.TelaI18n?.getLang() === "en";
    const incompatibleTotal = evaluated.filter((x) => x.compat.tier >= 3).length;
    let insertedMismatchDivider = false;

    evaluated.forEach(({ item, compat }, i) => {
      if (!insertedMismatchDivider && compat.tier >= 3 && incompatibleTotal < evaluated.length) {
        insertedMismatchDivider = true;
        const sep = document.createElement("div");
        sep.className = "lora-picker-group-sep";
        sep.setAttribute("role", "presentation");
        sep.textContent = isEn
          ? `── Not matched with current checkpoint (${incompatibleTotal}) ──`
          : `── ไฟล์ที่ไม่เข้ากับโมเดลที่เลือก (${incompatibleTotal} ไฟล์) ──`;
        loraPickerOptions.appendChild(sep);
      }

      const btn = document.createElement("button");
      btn.type = "button";
      btn.dataset.optIdx = String(i);
      btn.className =
        "lora-option-btn" +
        (compat.tier >= 4 ? " is-incompatible-opt" : compat.tier >= 3 ? " is-mismatch-opt" : "") +
        (item.value === curVal ? " is-selected" : "") +
        (i === highlightedLoraIdx ? " is-highlighted" : "");
      btn.title = item.value;

      const nameSpan = document.createElement("span");
      nameSpan.className = "lora-option-name";
      if (compat.badgeText) {
        const badge = document.createElement("span");
        badge.className = `lora-compat-badge ${compat.badgeClass}`;
        badge.textContent = compat.badgeText;
        nameSpan.appendChild(badge);
      }
      const lblNode = document.createElement("span");
      appendHighlightedText(lblNode, item.label, tokens);
      nameSpan.appendChild(lblNode);

      const metaSpan = document.createElement("span");
      metaSpan.className = "lora-option-meta mono";
      metaSpan.textContent = `${item.source} · ${item.size_mb} MB`;

      btn.append(nameSpan, metaSpan);
      btn.addEventListener("click", () => selectLoraFromPicker(item));
      loraPickerOptions.appendChild(btn);
    });

    const activeEl = loraPickerOptions.querySelector(`.lora-option-btn[data-opt-idx="${highlightedLoraIdx}"]`);
    activeEl?.scrollIntoView({ block: "nearest" });
  }

  function updateHighlightOnly(nextIdx) {
    if (!filteredLoraItems.length || !loraPickerOptions) return;
    highlightedLoraIdx = (nextIdx + filteredLoraItems.length) % filteredLoraItems.length;
    loraPickerOptions.querySelectorAll(".lora-option-btn").forEach((el) => {
      el.classList.toggle("is-highlighted", Number(el.dataset.optIdx) === highlightedLoraIdx);
    });
    loraPickerOptions
      .querySelector(`.lora-option-btn[data-opt-idx="${highlightedLoraIdx}"]`)
      ?.scrollIntoView({ block: "nearest" });
  }

  function positionPickerFallback(triggerBtn) {
    if (!loraPickerPopover || !triggerBtn) return;
    const rect = triggerBtn.getBoundingClientRect();
    const popW = Math.min(460, window.innerWidth - 24);
    const estH = 330;
    let left = Math.max(12, Math.min(rect.left, window.innerWidth - popW - 12));
    let top = rect.bottom + 5;
    if (top + estH > window.innerHeight - 10 && rect.top > estH) {
      top = Math.max(10, rect.top - estH - 5);
    }
    loraPickerPopover.style.setProperty("--picker-left", `${Math.round(left)}px`);
    loraPickerPopover.style.setProperty("--picker-top", `${Math.round(top)}px`);
  }

  function openLoraPickerForRow(rowIdx, triggerBtn) {
    if (!loraPickerPopover) return;
    if (performance.now() < suppressPickerReopenUntil) return;
    if (
      activeLoraRowIdx === rowIdx &&
      ((hasNativePopover && loraPickerPopover.matches(":popover-open")) ||
        loraPickerPopover.classList.contains("is-manual-open"))
    ) {
      closeLoraPicker();
      return;
    }

    activeLoraRowIdx = rowIdx;
    activeLoraTriggerBtn = triggerBtn;
    positionPickerFallback(triggerBtn);

    if (loraPickerSearch) loraPickerSearch.value = "";
    renderLoraPickerOptions("");

    if (hasNativePopover) {
      try {
        loraPickerPopover.showPopover({ source: triggerBtn });
      } catch {
        loraPickerPopover.showPopover();
      }
    } else {
      loraPickerPopover.hidden = false;
      loraPickerPopover.classList.add("is-manual-open");
    }
    triggerBtn.setAttribute("aria-expanded", "true");
    requestAnimationFrame(() => {
      loraPickerSearch?.focus();
    });
  }

  if (loraPickerPopover && hasNativePopover) {
    loraPickerPopover.addEventListener("toggle", (e) => {
      if (e.newState === "closed" && activeLoraTriggerBtn) {
        activeLoraTriggerBtn.setAttribute("aria-expanded", "false");
      }
    });
  } else if (loraPickerPopover && !hasNativePopover) {
    loraPickerPopover.hidden = true;
    document.addEventListener("pointerdown", (e) => {
      if (
        loraPickerPopover.classList.contains("is-manual-open") &&
        !loraPickerPopover.contains(e.target) &&
        !activeLoraTriggerBtn?.contains(e.target)
      ) {
        closeLoraPicker();
      }
    });
  }

  if (loraPickerSearch) {
    loraPickerSearch.addEventListener("input", () => {
      highlightedLoraIdx = 0;
      renderLoraPickerOptions(loraPickerSearch.value);
    });

    loraPickerSearch.addEventListener("keydown", (e) => {
      if (e.isComposing) return;
      if (e.key === "ArrowDown") {
        e.preventDefault();
        updateHighlightOnly(highlightedLoraIdx + 1);
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        updateHighlightOnly(highlightedLoraIdx - 1);
      } else if (e.key === "Enter") {
        e.preventDefault();
        e.stopPropagation();
        if (highlightedLoraIdx >= 0 && filteredLoraItems[highlightedLoraIdx]) {
          selectLoraFromPicker(filteredLoraItems[highlightedLoraIdx]);
        }
      } else if (e.key === "Escape" && !hasNativePopover) {
        e.preventDefault();
        closeLoraPicker();
      }
    });
  }

  // -------------------------------------------------------------------------
  // Keyword-Searchable Checkpoint Dropdown Popover
  // -------------------------------------------------------------------------
  const ckptPickerPopover = $("#ckpt-picker-popover");
  const ckptPickerTrigger = $("#ckpt-picker-trigger");
  const ckptPickerSearch = $("#ckpt-picker-search");
  const ckptPickerOptions = $("#ckpt-picker-options");
  const ckptPickerMatchCount = $("#ckpt-picker-match-count");

  let filteredCkptItems = [];
  let highlightedCkptIdx = 0;
  let suppressPickerReopenUntil = 0;

  function closeCkptPicker() {
    if (!ckptPickerPopover) return;
    if (hasNativePopover) {
      if (ckptPickerPopover.matches(":popover-open")) {
        ckptPickerPopover.hidePopover();
      }
    } else {
      ckptPickerPopover.classList.remove("is-manual-open");
      ckptPickerPopover.hidden = true;
    }
    ckptPickerTrigger?.setAttribute("aria-expanded", "false");
  }

  function selectCkptFromPicker(item) {
    suppressPickerReopenUntil = performance.now() + 260;
    if (/viggle|remake/i.test(item.name || "") && !state.proUnlocked) {
      closeCkptPicker();
      requireProFeature("สลับตัวละครตามคลิป (Viggle Remake)", "Viggle Remake Character Swap", () => {
        setCheckpointValue(item.name, true);
      });
      return;
    }
    setCheckpointValue(item.name, true);
    closeCkptPicker();
    ckptPickerTrigger?.focus();
  }

  function renderCkptPickerOptions(queryStr) {
    if (!ckptPickerOptions) return;
    const tokens = (queryStr || "")
      .toLowerCase()
      .trim()
      .split(/\s+/)
      .filter(Boolean);

    const curVal = $("#checkpoint-select").value || "";

    filteredCkptItems = state.checkpoints.filter((c) => {
      if (!tokens.length) return true;
      const src = c.source === "tela" ? "tela" : "comfyui";
      const hay = `${c.name} ${c.format || ""} ${src} ${c.size_gb}gb`.toLowerCase();
      return tokens.every((tk) => hay.includes(tk));
    });

    if (ckptPickerMatchCount) {
      ckptPickerMatchCount.textContent = tokens.length
        ? `${filteredCkptItems.length}/${state.checkpoints.length}`
        : `${state.checkpoints.length}`;
    }

    ckptPickerOptions.innerHTML = "";

    if (filteredCkptItems.length === 0) {
      const empty = document.createElement("div");
      empty.className = "lora-picker-empty";
      empty.textContent = `ไม่พบโมเดลหลักที่ตรงกับ "${queryStr.trim()}"`;
      ckptPickerOptions.appendChild(empty);
      highlightedCkptIdx = -1;
      return;
    }

    if (!tokens.length) {
      const selIdx = filteredCkptItems.findIndex((c) => c.name === curVal);
      highlightedCkptIdx = selIdx >= 0 ? selIdx : 0;
    } else {
      highlightedCkptIdx = Math.min(Math.max(0, highlightedCkptIdx), filteredCkptItems.length - 1);
    }

    filteredCkptItems.forEach((item, i) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className =
        "lora-option-btn" +
        (item.name === curVal ? " is-selected" : "") +
        (i === highlightedCkptIdx ? " is-highlighted" : "");
      const src = item.source === "tela" ? "Tela" : "ComfyUI";
      const isNvfp4 = (item.format || "").toUpperCase() === "NVFP4";
      btn.title = `[${item.format} · ${item.size_gb} GB · ${src}] ${item.name}`;

      const nameSpan = document.createElement("span");
      nameSpan.className = "lora-option-name";
      appendHighlightedText(nameSpan, item.name, tokens);

      const pillSpan = document.createElement("span");
      pillSpan.className = "ckpt-fmt-pill mono" + (isNvfp4 ? " is-nvfp4" : "");
      pillSpan.textContent = `${isNvfp4 ? "⚡ NVFP4" : item.format} · ${item.size_gb} GB · ${src}`;

      btn.append(nameSpan, pillSpan);
      btn.addEventListener("click", () => selectCkptFromPicker(item));
      ckptPickerOptions.appendChild(btn);
    });

    ckptPickerOptions.children[highlightedCkptIdx]?.scrollIntoView({ block: "nearest" });
  }

  function updateCkptHighlightOnly(nextIdx) {
    if (!filteredCkptItems.length || !ckptPickerOptions) return;
    highlightedCkptIdx = (nextIdx + filteredCkptItems.length) % filteredCkptItems.length;
    Array.from(ckptPickerOptions.children).forEach((el, i) => {
      el.classList.toggle("is-highlighted", i === highlightedCkptIdx);
    });
    ckptPickerOptions.children[highlightedCkptIdx]?.scrollIntoView({ block: "nearest" });
  }

  function openCkptPicker() {
    if (!ckptPickerPopover || !ckptPickerTrigger) return;
    if (performance.now() < suppressPickerReopenUntil) return;
    if (
      (hasNativePopover && ckptPickerPopover.matches(":popover-open")) ||
      ckptPickerPopover.classList.contains("is-manual-open")
    ) {
      closeCkptPicker();
      return;
    }

    const rect = ckptPickerTrigger.getBoundingClientRect();
    const popW = Math.min(500, window.innerWidth - 24);
    const estH = 330;
    let left = Math.max(12, Math.min(rect.left, window.innerWidth - popW - 12));
    let top = rect.bottom + 5;
    if (top + estH > window.innerHeight - 10 && rect.top > estH) {
      top = Math.max(10, rect.top - estH - 5);
    }
    ckptPickerPopover.style.setProperty("--picker-left", `${Math.round(left)}px`);
    ckptPickerPopover.style.setProperty("--picker-top", `${Math.round(top)}px`);

    if (ckptPickerSearch) ckptPickerSearch.value = "";
    renderCkptPickerOptions("");

    if (hasNativePopover) {
      try {
        ckptPickerPopover.showPopover({ source: ckptPickerTrigger });
      } catch {
        ckptPickerPopover.showPopover();
      }
    } else {
      ckptPickerPopover.hidden = false;
      ckptPickerPopover.classList.add("is-manual-open");
    }
    ckptPickerTrigger.setAttribute("aria-expanded", "true");
    requestAnimationFrame(() => {
      ckptPickerSearch?.focus();
    });
  }

  ckptPickerTrigger?.addEventListener("click", openCkptPicker);

  if (ckptPickerPopover && hasNativePopover) {
    ckptPickerPopover.addEventListener("toggle", (e) => {
      if (e.newState === "closed") {
        ckptPickerTrigger?.setAttribute("aria-expanded", "false");
      }
    });
  } else if (ckptPickerPopover && !hasNativePopover) {
    ckptPickerPopover.hidden = true;
    document.addEventListener("pointerdown", (e) => {
      if (
        ckptPickerPopover.classList.contains("is-manual-open") &&
        !ckptPickerPopover.contains(e.target) &&
        !ckptPickerTrigger?.contains(e.target)
      ) {
        closeCkptPicker();
      }
    });
  }

  if (ckptPickerSearch) {
    ckptPickerSearch.addEventListener("input", () => {
      highlightedCkptIdx = 0;
      renderCkptPickerOptions(ckptPickerSearch.value);
    });

    ckptPickerSearch.addEventListener("keydown", (e) => {
      if (e.isComposing) return;
      if (e.key === "ArrowDown") {
        e.preventDefault();
        updateCkptHighlightOnly(highlightedCkptIdx + 1);
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        updateCkptHighlightOnly(highlightedCkptIdx - 1);
      } else if (e.key === "Enter") {
        e.preventDefault();
        e.stopPropagation();
        if (highlightedCkptIdx >= 0 && filteredCkptItems[highlightedCkptIdx]) {
          selectCkptFromPicker(filteredCkptItems[highlightedCkptIdx]);
        }
      } else if (e.key === "Escape" && !hasNativePopover) {
        e.preventDefault();
        closeCkptPicker();
      }
    });
  }

  function renderLoraRows() {
    const container = $("#lora-list");
    container.innerHTML = "";
    const eff = currentAutoLoraMode();
    $("#lora-table-head").hidden = state.loraRows.length === 0;

    if (state.loraRows.length === 0) {
      const ckptProf = analyzeCheckpointProfile();
      const empty = document.createElement("div");
      empty.className = "empty-hint";
      empty.textContent =
        ckptProf.kind === "baked_distilled" || ckptProf.kind === "no_lora_supported"
          ? "ไม่ได้ใส่ LoRA เพิ่มเติม (โมเดลนี้ทำงานสมบูรณ์ในตัวแล้ว)"
          : "ไม่มี LoRA (รันโมเดล Base ล้วน — กด + เพิ่ม LoRA เพื่อใช้งาน)";
      container.appendChild(empty);
      updateLoraSmartBanner();
      return;
    }

    state.loraRows.forEach((row, idx) => {
      const wrap = document.createElement("div");
      wrap.className = "lora-grid";

      const matchedVal = matchCatalogLoraValue(row.file);
      if (matchedVal) row.file = matchedVal;
      if (!row.file && state.lorasCatalog.length > 0) {
        row.file = state.lorasCatalog[0].value;
      }

      // Trigger button that opens the keyword-searchable LoRA popover
      const rowCompat = evaluateLoraCompatibility(row.file);
      const triggerBtn = document.createElement("button");
      triggerBtn.type = "button";
      triggerBtn.id = `lora-trigger-${idx}`;
      triggerBtn.className =
        "lora-picker-trigger" +
        (rowCompat.tier >= 4 ? " is-row-incompatible" : rowCompat.tier >= 3 ? " is-row-mismatch" : "");
      triggerBtn.setAttribute("aria-label", `เลือกและค้นหาไฟล์ LoRA แถวที่ ${idx + 1}`);
      triggerBtn.setAttribute("aria-expanded", "false");
      triggerBtn.setAttribute("aria-controls", "lora-picker-popover");
      triggerBtn.title = `${displayLabelForLoraValue(row.file)}\n(คลิกเพื่อพิมพ์คีย์เวิร์ดค้นหา LoRA)`;

      const txtSpan = document.createElement("span");
      txtSpan.className = "lora-trigger-text";
      if (rowCompat.tier >= 3 && rowCompat.badgeText) {
        const rowBadge = document.createElement("span");
        rowBadge.className = `lora-compat-badge lora-row-inline-badge ${rowCompat.badgeClass}`;
        rowBadge.textContent = rowCompat.badgeText;
        txtSpan.appendChild(rowBadge);
      }
      txtSpan.appendChild(document.createTextNode(displayLabelForLoraValue(row.file)));

      const caretSpan = document.createElement("span");
      caretSpan.className = "lora-trigger-caret";
      caretSpan.setAttribute("aria-hidden", "true");
      caretSpan.textContent = "▼";

      triggerBtn.append(txtSpan, caretSpan);
      triggerBtn.addEventListener("click", () => openLoraPickerForRow(idx, triggerBtn));

      // Strength
      const strInp = document.createElement("input");
      strInp.type = "number";
      strInp.name = `lora_str_${idx}`;
      strInp.setAttribute("aria-label", `ความแรง LoRA ที่ ${idx + 1}`);
      strInp.className = "mono";
      strInp.step = "0.05";
      strInp.min = "-4";
      strInp.max = "4";
      strInp.value = row.strength ?? "1.0";
      strInp.addEventListener("input", () => {
        row.strength = strInp.value;
      });

      // Always keep automatic LoRA mode behind the scenes (branch for NVFP4/4-bit, fold for INT8/BF16)
      row.mode = "auto";

      // Remove btn
      const delBtn = document.createElement("button");
      delBtn.type = "button";
      delBtn.className = "btn-danger-icon";
      delBtn.textContent = "✕";
      delBtn.title = "ลบ LoRA แถวนี้";
      delBtn.addEventListener("click", () => {
        closeLoraPicker();
        state.loraRows.splice(idx, 1);
        renderLoraRows();
      });

      wrap.append(triggerBtn, strInp, delBtn);
      container.appendChild(wrap);
    });
    updateLoraSmartBanner();
  }

  $("#btn-add-lora").addEventListener("click", () => {
    const ckptProf = analyzeCheckpointProfile();
    const activeFiles = new Set(state.loraRows.map((r) => r.file));
    let defFile = "";
    if (ckptProf.kind === "needs_speed_lora") {
      const hasSpeedAlready = state.loraRows.some((r) => analyzeLoraProfile(r.file).role === "speed");
      if (!hasSpeedAlready) {
        const recs = findRecommendedSpeedLoras(ckptProf);
        defFile = recs[0]?.item?.value || "";
      }
    }
    if (!defFile) {
      const styleCand = state.lorasCatalog.find(
        (l) => !activeFiles.has(l.value) && analyzeLoraProfile(l).role === "style" && isLoraModalityCompatible(analyzeLoraProfile(l), ckptProf)
      );
      defFile = styleCand?.value || state.lorasCatalog[0]?.value || "";
    }
    state.loraRows.push({ file: defFile, strength: "1.0", mode: "auto" });
    const addedLp = analyzeLoraProfile(defFile);
    if (addedLp.role === "speed" && state.loraRows.filter((r) => analyzeLoraProfile(r.file).role === "speed").length === 1) {
      applySpeedLoraParams(addedLp, { logChange: false });
    }
    renderLoraRows();
    const newIdx = state.loraRows.length - 1;
    const newBtn = $(`#lora-trigger-${newIdx}`);
    if (newBtn) openLoraPickerForRow(newIdx, newBtn);
  });

  // -------------------------------------------------------------------------
  // System Settings Modal Dialog (<dialog id="system-settings-dialog">)
  // -------------------------------------------------------------------------
  const systemSettingsDialog = $("#system-settings-dialog");
  const systemSettingsForm = $("#system-settings-form");

  function attachDialogClosedByFallback(dlg) {
    if (!dlg || "closedBy" in HTMLDialogElement.prototype) return;
    const outsideDialog = (e) => {
      const r = dlg.getBoundingClientRect();
      return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
    };
    let pressedOutside = false;
    dlg.addEventListener("pointerdown", (e) => {
      pressedOutside = e.target === dlg && outsideDialog(e);
    });
    dlg.addEventListener("pointerup", (e) => {
      if (pressedOutside && e.target === dlg && outsideDialog(e)) {
        dlg.close();
      }
      pressedOutside = false;
    });
  }

  attachDialogClosedByFallback(systemSettingsDialog);

  if (systemSettingsDialog) {
    systemSettingsDialog.addEventListener("close", () => {
      systemSettingsDialog.returnValue = "";
    });
  }

  function setSysPill(el, ok, text) {
    if (!el) return;
    el.className = "lora-stat-pill mono " + (ok ? "is-ok" : "is-missing");
    el.textContent = text;
  }

  function renderSystemPathStats(stats) {
    if (!stats) return;
    state.systemPathStats = stats;

    const cm = stats.comfy_models;
    if (cm) {
      setSysPill(
        $("#sys-stat-comfy"),
        cm.exists,
        cm.exists
          ? `✓ โมเดล ${cm.diffusion_count} · LoRA ${cm.lora_count} · VAE ${cm.vae_count} · TE ${cm.text_encoder_count}`
          : "✖ ไม่พบโฟลเดอร์"
      );
    }

    const tm = stats.tela_models;
    if (tm) {
      const i4Txt = tm.int4_count ? ` · INT4 ${tm.int4_count}` : "";
      setSysPill(
        $("#sys-stat-tela"),
        tm.exists,
        tm.exists ? `✓ พบ NVFP4 ${tm.nvfp4_count}${i4Txt} โมเดล` : "✖ ไม่พบโฟลเดอร์"
      );
    }

    const od = stats.output_dir;
    if (od) {
      setSysPill(
        $("#sys-stat-output"),
        od.exists,
        od.exists ? `✓ พร้อมใช้งาน · ${od.media_count} ไฟล์` : "⚠ จะสร้างโฟลเดอร์ใหม่อัตโนมัติ"
      );
    }

    const sd = stats.skills_dir;
    if (sd) {
      setSysPill(
        $("#sys-stat-skills"),
        sd.exists,
        sd.exists ? `✓ พบ ${sd.skill_count} สกิล` : "✖ ไม่พบโฟลเดอร์"
      );
    }
  }

  function syncGeminiKeyAlertUI(cfg = state.systemSettings) {
    const hasKey = Boolean(cfg?.has_gemini_api_key);
    const masked = cfg?.gemini_key_masked || "";
    const banner = $("#gemini-missing-banner");
    if (banner) banner.hidden = true;

    const sysBtn = $("#btn-system-settings");
    const sysDot = $("#sys-alert-dot");
    const showAlert = Boolean(state.hasEngineUpdate || state.hasUiUpdate);
    if (sysBtn) sysBtn.classList.remove("is-attention");
    if (sysDot) sysDot.hidden = !showAlert;
    const apiMenuBadge = $("#menu-badge-api-missing");
    if (apiMenuBadge) apiMenuBadge.hidden = true;
    const updMenuBadge = $("#menu-badge-update-avail");
    if (updMenuBadge) updMenuBadge.hidden = !showAlert;

    const convBtn = $("#btn-convert-thai");
    if (convBtn && !convBtn.disabled) {
      convBtn.classList.remove("needs-api-key");
      syncConvertThaiButtonUI();
    }

    const statPill = $("#sys-stat-gemini");
    if (statPill) {
      statPill.className = "lora-stat-pill mono " + (hasKey ? "is-ok" : "");
      statPill.textContent = hasKey
        ? `✓ ตั้งค่าคีย์แล้ว (${masked || "พร้อมใช้งาน"})`
        : "📴 โหมด Offline H3 Builder";
    }

    const gemInp = $("#sys-gemini-api-key");
    if (gemInp) gemInp.classList.toggle("is-token-saved", hasKey);

    const clearBtn = $("#btn-clear-sys-gemini-key");
    if (clearBtn) clearBtn.hidden = !hasKey;

    const notice = $("#sys-gemini-missing-notice");
    if (notice) notice.hidden = true;
  }

  function getEffectiveUiLanguage(cfg) {
    let savedLocal = "";
    try {
      savedLocal = localStorage.getItem("ui-lang") || "";
    } catch {}
    if (savedLocal === "en" || savedLocal === "th") return savedLocal;
    if (cfg?.ui_language === "en") return "en";
    return window.TelaI18n?.getLang() === "en" ? "en" : "th";
  }

  function syncUiLanguageRadios(lang) {
    const norm = lang === "en" ? "en" : "th";
    const rTh = $("#sys-lang-th");
    const rEn = $("#sys-lang-en");
    if (rTh) rTh.checked = norm === "th";
    if (rEn) rEn.checked = norm === "en";
  }

  $$("#sys-lang-th, #sys-lang-en").forEach((radio) => {
    radio.addEventListener("change", () => {
      if (!radio.checked) return;
      const nextLang = radio.value === "en" ? "en" : "th";
      state.systemSettings.ui_language = nextLang;
      window.TelaI18n?.setLang(nextLang);
      fetch("/api/ui-prefs", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ui_language: nextLang }),
      }).catch(() => {});
    });
  });

  window.addEventListener("tela:langchange", () => {
    updateLoraSmartBanner();
  });

  $("#steps-input")?.addEventListener("change", () => {
    updateLoraSmartBanner();
  });

  // -------------------------------------------------------------------------
  // Free UI Font Size Adjustment (75% – 150% via --ui-font-scale)
  // -------------------------------------------------------------------------
  let fontScaleSaveTimer = null;

  function clampFontScale(rawVal) {
    const n = Number(rawVal);
    if (!Number.isFinite(n) || n <= 0) return 1.0;
    const norm = n > 5 ? n / 100 : n;
    return Math.round(Math.min(1.5, Math.max(0.75, norm)) * 100) / 100;
  }

  function getEffectiveUiFontScale(cfg) {
    try {
      const loc = Number(localStorage.getItem("ui-font-scale"));
      if (Number.isFinite(loc) && loc >= 0.7 && loc <= 1.65) {
        return clampFontScale(loc);
      }
    } catch {}
    if (cfg?.ui_font_scale != null) {
      return clampFontScale(cfg.ui_font_scale);
    }
    return 1.0;
  }

  function applyUiFontScale(rawScale, { persistLocal = true, persistServer = false } = {}) {
    const scale = clampFontScale(rawScale);
    document.documentElement.style.setProperty("--ui-font-scale", String(scale));
    state.systemSettings.ui_font_scale = scale;

    const pct = Math.round(scale * 100);
    const rangeEl = $("#sys-font-scale-range");
    if (rangeEl) {
      rangeEl.value = String(pct);
      rangeEl.style.setProperty("--control-value", String(pct));
    }
    const badgeEl = $("#sys-font-scale-badge");
    if (badgeEl) {
      badgeEl.textContent = `${pct}% · ${(13 * scale).toFixed(1)}px`;
    }

    if (persistLocal) {
      try {
        localStorage.setItem("ui-font-scale", String(scale));
      } catch {}
    }
    if (persistServer) {
      if (fontScaleSaveTimer) clearTimeout(fontScaleSaveTimer);
      fontScaleSaveTimer = setTimeout(() => {
        fetch("/api/ui-prefs", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ ui_font_scale: scale }),
        }).catch(() => {});
      }, 220);
    }
    return scale;
  }

  $("#sys-font-scale-range")?.addEventListener("input", (e) => {
    const pct = Number(e.target.value) || 100;
    applyUiFontScale(pct / 100, { persistLocal: true, persistServer: true });
  });

  $("#btn-reset-font-scale")?.addEventListener("click", () => {
    applyUiFontScale(1.0, { persistLocal: true, persistServer: true });
  });

  function getEffectiveShowHoverTips(cfg) {
    if (cfg && typeof cfg.show_hover_tips === "boolean") {
      return cfg.show_hover_tips;
    }
    try {
      const loc = localStorage.getItem("show-hover-tips");
      if (loc === "0") return false;
      if (loc === "1") return true;
    } catch {}
    return true;
  }

  function syncNativeTitlesForHoverPreference(showTips) {
    if (!document.body) return;
    if (!showTips) {
      document.body.querySelectorAll("[title]").forEach((el) => {
        const cur = el.getAttribute("title");
        if (cur) {
          el.dataset.savedNativeTitle = cur;
        }
        el.removeAttribute("title");
      });
    } else {
      document.body.querySelectorAll("[data-saved-native-title]").forEach((el) => {
        if (!el.dataset.helpWired && el.dataset.savedNativeTitle) {
          el.setAttribute("title", el.dataset.savedNativeTitle);
        }
      });
    }
  }

  function applyHoverTipsPreference(enabled, { persistLocal = true, persistServer = true } = {}) {
    const val = Boolean(enabled);
    state.showHoverTips = val;
    state.systemSettings.show_hover_tips = val;
    const chk = $("#sys-show-hover-tips");
    if (chk) chk.checked = val;
    if (!val) {
      const helpPop = $("#param-help-popover");
      try {
        if (helpPop?.matches?.(":popover-open")) helpPop.hidePopover();
      } catch {}
      helpPop?.classList.remove("is-manual-open");
    }
    syncNativeTitlesForHoverPreference(val);
    if (persistLocal) {
      try {
        localStorage.setItem("show-hover-tips", val ? "1" : "0");
      } catch {}
    }
    if (persistServer) {
      fetch("/api/ui-prefs", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ show_hover_tips: val }),
      }).catch(() => {});
    }
    return val;
  }

  applyHoverTipsPreference(getEffectiveShowHoverTips(null), {
    persistLocal: false,
    persistServer: false,
  });

  $("#sys-show-hover-tips")?.addEventListener("change", (e) => {
    applyHoverTipsPreference(Boolean(e.target.checked), {
      persistLocal: true,
      persistServer: true,
    });
  });

  function getDetectedGpuVramMb() {
    return Number(state.gpuVramTotalMb || state.systemSettings.gpu_vram_total_mb || 0);
  }

  function updateSysVramLimitBadge(specOverride) {
    const pill = $("#sys-stat-vram");
    if (!pill) return;
    const sel = $("#sys-vram-limit");
    const spec = String(specOverride ?? sel?.value ?? state.systemSettings.vram_limit ?? "auto").trim().toLowerCase();
    const totalMb = getDetectedGpuVramMb();
    const totalGb = totalMb > 0 ? (totalMb / 1024).toFixed(1) : "";
    const isEn = window.TelaI18n?.getLang() === "en";

    if (!spec || spec === "auto") {
      pill.className = "lora-stat-pill is-ok mono";
      pill.textContent = totalGb
        ? (isEn ? `GPU ${totalGb} GB · Auto` : `การ์ดจอ ${totalGb} GB · ปรับอัตโนมัติ`)
        : (isEn ? "Auto" : "ปรับอัตโนมัติ");
      return;
    }

    pill.className = "lora-stat-pill is-ok mono";
    if (spec.endsWith("%")) {
      const pct = Math.max(10, Math.min(100, parseInt(spec, 10) || 50));
      if (totalMb > 0) {
        const minFloor = totalMb < 3200 ? 2048 : 3072;
        const calcMb = Math.min(totalMb, Math.max(minFloor, Math.round((totalMb * pct) / 100)));
        const calcGb = (calcMb / 1024).toFixed(1);
        pill.textContent = isEn
          ? `Cap ~${calcGb} GB (${calcMb} MB / ${totalGb} GB)`
          : `จำกัด ~${calcGb} GB (${calcMb} MB / ${totalGb} GB)`;
      } else {
        pill.textContent = isEn ? `Cap ${pct}% of GPU VRAM` : `จำกัด ${pct}% ของ VRAM การ์ดจอ`;
      }
      return;
    }

    pill.textContent = isEn ? `Cap ${spec.toUpperCase()}` : `จำกัดเพดาน ${spec.toUpperCase()}`;
  }

  function syncMainVramSelectWithSystemLimit(cfg = state.systemSettings, force = false) {
    const mainSel = $("#vram-select");
    if (!mainSel) return;
    const lim = String(cfg?.vram_limit || "auto").trim().toLowerCase();
    if (lim && lim !== "auto") {
      if (![...mainSel.options].some((o) => o.value === lim)) {
        const opt = document.createElement("option");
        opt.value = lim;
        opt.textContent = lim.toUpperCase();
        mainSel.appendChild(opt);
      }
      if (force || !mainSel.value || mainSel.value === "auto") {
        mainSel.value = lim;
      }
    } else if (force) {
      mainSel.value = "auto";
    }
  }

  $("#sys-vram-limit")?.addEventListener("change", () => {
    updateSysVramLimitBadge($("#sys-vram-limit")?.value || "auto");
  });

  function populateSystemSettingsForm(cfg) {
    if (!cfg) return;
    const fComfy = $("#sys-comfy-models-dir");
    const fTela = $("#sys-tela-models-dir");
    const fOut = $("#sys-output-dir");
    const fSkills = $("#sys-skills-dir");
    const fUrl = $("#sys-comfy-api-url");
    const fAutoFree = $("#sys-auto-free-vram");
    const fWarmDef = $("#sys-warm-default");
    const fVramLimit = $("#sys-vram-limit");
    const fGemKey = $("#sys-gemini-api-key");
    const fGemModel = $("#sys-gemini-model");

    const activeLang = getEffectiveUiLanguage(cfg);
    syncUiLanguageRadios(activeLang);
    applyUiFontScale(getEffectiveUiFontScale(cfg), { persistLocal: false, persistServer: false });
    applyHoverTipsPreference(getEffectiveShowHoverTips(cfg), { persistLocal: false, persistServer: false });
    syncHfTokenStatusUI(cfg);

    if (fComfy) fComfy.value = cfg.comfy_models_dir || "";
    if (fTela) fTela.value = cfg.tela_models_dir || "";
    if (fOut) fOut.value = cfg.output_dir || "";
    if (fSkills) fSkills.value = cfg.skills_dir || "";
    if (fUrl) fUrl.value = cfg.comfy_api_url || "http://127.0.0.1:8188";
    if (fAutoFree) fAutoFree.checked = cfg.auto_free_comfy_vram !== false;
    if (fWarmDef) fWarmDef.checked = Boolean(cfg.warm_engine_default);
    if (fVramLimit) {
      const targetVram = String(cfg.vram_limit || "auto").trim().toLowerCase() || "auto";
      if (![...fVramLimit.options].some((o) => o.value === targetVram)) {
        const dynVOpt = document.createElement("option");
        dynVOpt.value = targetVram;
        dynVOpt.textContent = targetVram.toUpperCase();
        fVramLimit.appendChild(dynVOpt);
      }
      fVramLimit.value = targetVram;
    }
    updateSysVramLimitBadge(cfg.vram_limit || "auto");
    if (fGemModel) {
      const targetModel = cfg.gemini_model || "gemini-3.5-flash";
      if (![...fGemModel.options].some((o) => o.value === targetModel)) {
        const dynOpt = document.createElement("option");
        dynOpt.value = targetModel;
        dynOpt.textContent = `${targetModel} (รุ่นจากคีย์ของคุณ)`;
        fGemModel.prepend(dynOpt);
      }
      fGemModel.value = targetModel;
    }
    if (fGemKey) {
      fGemKey.value = "";
      fGemKey.placeholder = cfg.has_gemini_api_key
        ? `บันทึกคีย์ไว้แล้ว (${cfg.gemini_key_masked}) — วางคีย์ใหม่หากต้องการเปลี่ยน`
        : "วางคีย์ AQ.... หรือ AIzaSy... (เว้นว่างเพื่อใช้ Offline H3 Builder)";
    }
    syncGeminiKeyAlertUI(cfg);

    [fComfy, fTela, fOut, fSkills, fUrl].forEach((inp) => {
      if (!inp) return;
      inp.setCustomValidity("");
      inp.removeAttribute("aria-invalid");
      inp.dataset.edited = "";
    });
  }

  function setSysFeedback(msg, isError = false) {
    const box = $("#sys-settings-feedback");
    if (!box) return;
    box.textContent = msg || "";
    box.classList.toggle("is-error", Boolean(isError));
  }

  function setGeminiTestResult(msg, variant = "") {
    const box = $("#sys-gemini-test-result");
    if (!box) return;
    if (!msg) {
      box.hidden = true;
      box.textContent = "";
      box.className = "gemini-test-result";
      return;
    }
    box.className = "gemini-test-result" + (variant ? ` is-${variant}` : "");
    box.textContent = msg;
    box.hidden = false;
  }

  // Contextual blur/input validation per modern-web-guidance forms timing matrix
  ["#sys-comfy-models-dir", "#sys-tela-models-dir", "#sys-output-dir", "#sys-skills-dir", "#sys-comfy-api-url"].forEach((sel) => {
    const inp = $(sel);
    if (!inp) return;
    inp.addEventListener("input", () => {
      inp.dataset.edited = "1";
      inp.setCustomValidity("");
      inp.removeAttribute("aria-invalid");
      setSysFeedback("", false);
    });
    inp.addEventListener("blur", () => {
      if (!inp.dataset.edited) return;
      const val = inp.value.trim();
      if (inp.required && !val) {
        inp.setAttribute("aria-invalid", "true");
      } else if (inp.type === "url" && val && !/^https?:\/\/.+/i.test(val)) {
        inp.setAttribute("aria-invalid", "true");
      } else {
        inp.removeAttribute("aria-invalid");
      }
    });
  });

  let quantFmtManuallyEdited = false;

  function isBlackwellGpu() {
    const cc = Number(state.gpuInfo?.cc || state.downloadCatalog?.gpu_cc || 0);
    if (cc >= 100) return true;
    const gName = String(state.gpuInfo?.name || state.downloadCatalog?.gpu_name || $("#gpu-badge")?.textContent || "");
    return /\b(?:rtx\s*50\d\d|blackwell|pro\s*6000)\b/i.test(gName);
  }

  function getRecommendedQuantFormat() {
    return isBlackwellGpu() ? "nvfp4" : "int4";
  }

  function getShortDetectedGpuName() {
    const raw = String(state.gpuInfo?.name || state.downloadCatalog?.gpu_name || $("#gpu-badge")?.textContent || "").trim();
    if (!raw || raw.includes("ตรวจการ์ดจอ") || raw.includes("Detecting")) return "NVIDIA GPU";
    return raw.replace(/^NVIDIA\s+GeForce\s+/i, "").replace(/^NVIDIA\s+/i, "").trim() || raw;
  }

  function getUnconvertedQuantSources(fmt) {
    const targetFmt = fmt === "int4" ? "int4" : "nvfp4";
    return (state.quantizeSources || []).filter((item) => (targetFmt === "int4" ? !item.has_int4 : !item.has_nvfp4));
  }

  function populateQuantizerControls() {
    const srcSel = $("#quant-src-select");
    const fmtSel = $("#quant-fmt-select");
    const bakeSel = $("#quant-bake-lora");
    if (!srcSel) return;

    const isEn = window.TelaI18n?.getLang() === "en";
    const recFmt = getRecommendedQuantFormat();
    const gpuShort = getShortDetectedGpuName();

    if (fmtSel) {
      const optNv = fmtSel.querySelector('option[value="nvfp4"]');
      const optI4 = fmtSel.querySelector('option[value="int4"]');
      if (optNv) {
        optNv.textContent =
          recFmt === "nvfp4"
            ? isEn
              ? "NVFP4 (~12.8 GB · Recommended for your RTX 50 ★)"
              : "NVFP4 (~12.8 GB · แนะนำสำหรับ RTX 50 ของคุณ ★)"
            : isEn
            ? "NVFP4 (~12.8 GB · RTX 50 Blackwell only)"
            : "NVFP4 (~12.8 GB · เฉพาะการ์ดจอ RTX 50)";
      }
      if (optI4) {
        optI4.textContent =
          recFmt === "int4"
            ? isEn
              ? "INT4 (~11.8 GB · Recommended for your GPU ★)"
              : "INT4 (~11.8 GB · แนะนำสำหรับการ์ดจอของคุณ ★)"
            : isEn
            ? "INT4 (~11.8 GB · RTX 30 / 40 / 50)"
            : "INT4 (~11.8 GB · RTX 30 / 40 / 50)";
      }
      if (!quantFmtManuallyEdited) {
        fmtSel.value = recFmt;
      }
    }

    const gpuRecPill = $("#quant-gpu-rec-pill");
    if (gpuRecPill) {
      gpuRecPill.textContent = `${gpuShort} → ${recFmt.toUpperCase()} ★`;
    }

    const prevSrc = srcSel.value;
    srcSel.innerHTML = "";
    if (!state.quantizeSources.length) {
      const opt = document.createElement("option");
      opt.value = "";
      opt.textContent = "ไม่พบโมเดล INT8 ใน ComfyUI\\models\\diffusion_models";
      srcSel.appendChild(opt);
    } else {
      state.quantizeSources.forEach((item) => {
        const opt = document.createElement("option");
        opt.value = item.name;
        const tags = [];
        if (item.has_nvfp4) tags.push("มี NVFP4 แล้ว ✓");
        if (item.has_int4) tags.push("มี INT4 แล้ว ✓");
        const sfx = tags.length ? ` [${tags.join(" · ")}]` : "";
        opt.textContent = `${item.name} (${item.size_gb} GB)${sfx}`;
        srcSel.appendChild(opt);
      });
      const unconverted = getUnconvertedQuantSources(fmtSel?.value || recFmt);
      if (prevSrc && state.quantizeSources.some((x) => x.name === prevSrc)) {
        srcSel.value = prevSrc;
      } else if (unconverted.length > 0) {
        srcSel.value = unconverted[0].name;
      }
    }

    if (bakeSel) {
      const prevBake = bakeSel.value;
      bakeSel.innerHTML = '<option value="">ไม่ฝัง LoRA (แนะนำ · เลือกสลับทีหลังได้)</option>';
      state.lorasCatalog.forEach((l) => {
        const opt = document.createElement("option");
        opt.value = l.value;
        opt.textContent = `${l.label} (${l.size_mb} MB)`;
        bakeSel.appendChild(opt);
      });
      if (prevBake && state.lorasCatalog.some((l) => l.value === prevBake)) {
        bakeSel.value = prevBake;
      }
    }

    const autoSum = $("#quant-auto-summary");
    const autoBtn = $("#btn-auto-quantize");
    const unconvertedForGpu = getUnconvertedQuantSources(recFmt);
    const isQuantRunning = Boolean(quantPollTimer);

    if (autoSum) {
      if (!state.quantizeSources.length) {
        autoSum.textContent = isEn
          ? `🖥️ ${gpuShort} (${recFmt.toUpperCase()}) · No INT8 checkpoints found (you can download ready-made 4-Bit models in ⬇ Download Models)`
          : `🖥️ ${gpuShort} (${recFmt.toUpperCase()}) · ไม่พบไฟล์โมเดลต้นฉบับ INT8 (ดาวน์โหลดโมเดล 4-Bit สำเร็จรูปได้ที่แท็บ ⬇ ดาวน์โหลดโมเดล)`;
      } else if (unconvertedForGpu.length > 0) {
        autoSum.textContent = isEn
          ? `🖥️ ${gpuShort} → Auto-selected ${recFmt.toUpperCase()} ★ · Found ${unconvertedForGpu.length} unconverted INT8 model(s)`
          : `🖥️ ${gpuShort} → เลือก ${recFmt.toUpperCase()} อัตโนมัติ ★ · พบ ${unconvertedForGpu.length} โมเดล INT8 ที่ยังไม่ได้แปลง`;
      } else {
        autoSum.textContent = isEn
          ? `🖥️ ${gpuShort} (${recFmt.toUpperCase()}) · ✓ All ${state.quantizeSources.length} INT8 model(s) on this PC are already converted!`
          : `🖥️ ${gpuShort} (${recFmt.toUpperCase()}) · ✓ โมเดล INT8 ทั้ง ${state.quantizeSources.length} ตัวในเครื่องถูกแปลงเป็น ${recFmt.toUpperCase()} ครบแล้ว!`;
      }
    }
    if (autoBtn) {
      if (!state.quantizeSources.length) {
        autoBtn.disabled = true;
        autoBtn.classList.remove("is-attention-pulse");
        autoBtn.textContent = isEn ? "✨ Auto-Convert" : "✨ แปลงโมเดลอัตโนมัติ";
      } else if (unconvertedForGpu.length === 0) {
        autoBtn.disabled = true;
        autoBtn.classList.remove("is-attention-pulse");
        autoBtn.textContent = isEn ? `✓ All ${recFmt.toUpperCase()} Ready` : `✓ แปลง ${recFmt.toUpperCase()} ครบแล้ว`;
      } else {
        autoBtn.disabled = isQuantRunning;
        autoBtn.classList.toggle("is-attention-pulse", !isQuantRunning);
        autoBtn.textContent =
          unconvertedForGpu.length > 1
            ? isEn
              ? `✨ Auto-Convert All (${unconvertedForGpu.length} → ${recFmt.toUpperCase()})`
              : `✨ แปลงอัตโนมัติ (${unconvertedForGpu.length} โมเดล → ${recFmt.toUpperCase()})`
            : isEn
            ? `✨ Auto-Convert (${recFmt.toUpperCase()})`
            : `✨ แปลงโมเดลอัตโนมัติ (${recFmt.toUpperCase()})`;
      }
    }

    syncSuggestedQuantOutName();
  }

  function syncSuggestedQuantOutName() {
    const srcName = $("#quant-src-select")?.value || "";
    const fmt = $("#quant-fmt-select")?.value || "nvfp4";
    const outInp = $("#quant-out-name");
    if (!outInp) return;
    const obj = state.quantizeSources.find((x) => x.name === srcName);
    if (!obj) {
      outInp.value = "";
      return;
    }
    outInp.value = fmt === "int4" ? obj.suggested_int4 : obj.suggested_nvfp4;
  }

  $("#quant-src-select")?.addEventListener("change", syncSuggestedQuantOutName);
  $("#quant-fmt-select")?.addEventListener("change", () => {
    quantFmtManuallyEdited = true;
    syncSuggestedQuantOutName();
  });

  let quantPollTimer = null;

  async function pollQuantizeProgress() {
    try {
      const res = await fetch("/api/quantize/status");
      const st = await res.json();
      const wrap = $("#quant-progress-wrap");
      const msgEl = $("#quant-status-msg");
      const pctEl = $("#quant-pct");
      const progEl = $("#quant-progress");
      const logEl = $("#quant-log");
      const startBtn = $("#btn-start-quantize");
      const autoBtn = $("#btn-auto-quantize");
      const stopBtn = $("#btn-stop-quantize");

      if (wrap) wrap.hidden = st.phase === "idle" && !st.running;
      if (msgEl) msgEl.textContent = st.message || "";
      if (pctEl) pctEl.textContent = `${st.percent || 0}%`;
      if (progEl) progEl.value = st.percent || 0;
      if (logEl && Array.isArray(st.logs)) {
        logEl.textContent = st.logs.join("\n");
        logEl.scrollTop = logEl.scrollHeight;
      }
      if (startBtn) startBtn.disabled = Boolean(st.running);
      if (autoBtn && state.quantizeSources.length > 0) {
        const remCnt = getUnconvertedQuantSources(getRecommendedQuantFormat()).length;
        const shouldDisable = Boolean(st.running) || remCnt === 0;
        autoBtn.disabled = shouldDisable;
        autoBtn.classList.toggle("is-attention-pulse", !shouldDisable && remCnt > 0);
      }
      if (stopBtn) stopBtn.hidden = !st.running;

      if (!st.running && quantPollTimer) {
        clearInterval(quantPollTimer);
        quantPollTimer = null;
        if (st.phase === "done") {
          appendLogLine(`⚡ ${st.message}`);
          await loadModelsCatalog(false);
          try {
            const sRes = await fetch("/api/settings");
            const sData = await sRes.json();
            if (sData.ok) {
              if (sData.path_stats) renderSystemPathStats(sData.path_stats);
              if (sData.quantize_sources) {
                state.quantizeSources = sData.quantize_sources;
                populateQuantizerControls();
              }
            }
          } catch {}
        } else if (st.phase === "error") {
          appendLogLine(`✖ แปลงโมเดลไม่สำเร็จ: ${st.error || st.message}`);
        }
      }
    } catch {}
  }

  const quantConfirmDialog = $("#quant-confirm-dialog");
  let pendingQuantPayload = null;

  quantConfirmDialog?.addEventListener("close", () => {
    quantConfirmDialog.returnValue = "";
  });

  async function executeQuantizeJob(job) {
    if (!job) return;
    const startBtn = $("#btn-start-quantize");
    const autoBtn = $("#btn-auto-quantize");
    if (startBtn) startBtn.disabled = true;
    if (autoBtn) {
      autoBtn.disabled = true;
      autoBtn.classList.remove("is-attention-pulse");
    }
    try {
      const reqBody = Array.isArray(job.jobs)
        ? {
            format: job.fmt,
            jobs: job.jobs.map((j) => ({
              source_checkpoint: j.src,
              format: j.fmt,
              output_name: j.outName,
              bake_lora: j.bakeLora || "",
              bake_strength: 1.0,
            })),
          }
        : {
            source_checkpoint: job.src,
            format: job.fmt,
            output_name: job.outName,
            bake_lora: job.bakeLora,
            bake_strength: 1.0,
          };
      const res = await fetch("/api/quantize/start", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(reqBody),
      });
      const data = await res.json();
      if (!data.ok) {
        alert(data.error || "เริ่มแปลงโมเดลไม่สำเร็จ");
        if (startBtn) startBtn.disabled = false;
        populateQuantizerControls();
        return;
      }
      const wrap = $("#quant-progress-wrap");
      if (wrap) wrap.hidden = false;
      if (Array.isArray(job.jobs) && job.jobs.length > 1) {
        appendLogLine(`✨ เริ่มแปลงโมเดลอัตโนมัติ ${job.jobs.length} โมเดล เป็น ${job.fmt.toUpperCase()} ตามรุ่นการ์ดจอ...`);
      } else {
        const singleSrc = Array.isArray(job.jobs) ? job.jobs[0]?.src : job.src;
        appendLogLine(`⚡ เริ่มแปลงโมเดล "${singleSrc}" เป็น ${job.fmt.toUpperCase()} → ${data.output_path}`);
      }
      if (quantPollTimer) clearInterval(quantPollTimer);
      quantPollTimer = setInterval(pollQuantizeProgress, 650);
      pollQuantizeProgress();
    } catch (err) {
      alert("เชื่อมต่อเซิร์ฟเวอร์ไม่สำเร็จ: " + err.message);
      if (startBtn) startBtn.disabled = false;
      populateQuantizerControls();
    }
  }

  function openQuantConfirmModal(jobPayload) {
    pendingQuantPayload = jobPayload;
    if (!quantConfirmDialog) {
      executeQuantizeJob(pendingQuantPayload);
      return;
    }
    const isEn = window.TelaI18n?.getLang() === "en";
    const srcEl = $("#quant-confirm-src");
    const fmtEl = $("#quant-confirm-fmt");
    const loraEl = $("#quant-confirm-lora");
    const outEl = $("#quant-confirm-out");
    const fmt = jobPayload.fmt || "nvfp4";

    if (Array.isArray(jobPayload.jobs) && jobPayload.jobs.length > 1) {
      const names = jobPayload.jobs.map((j) => j.src).join(", ");
      const outs = jobPayload.jobs.map((j) => j.outName).join(", ");
      if (srcEl) {
        srcEl.textContent = isEn
          ? `${jobPayload.jobs.length} models (${names})`
          : `อัตโนมัติ ${jobPayload.jobs.length} โมเดล (${names})`;
      }
      if (outEl) {
        outEl.textContent = `models\\diffusion_models\\ (${outs})`;
      }
      if (loraEl) {
        loraEl.textContent = tr("ไม่ฝัง LoRA");
      }
    } else {
      const single = Array.isArray(jobPayload.jobs) ? jobPayload.jobs[0] : jobPayload;
      if (srcEl) srcEl.textContent = single.src;
      if (loraEl) {
        loraEl.textContent = single.bakeLora
          ? displayLabelForLoraValue(single.bakeLora)
          : tr("ไม่ฝัง LoRA");
      }
      if (outEl) {
        outEl.textContent = single.outName ? `models\\diffusion_models\\${single.outName}` : `(${fmt.toUpperCase()})`;
      }
    }

    if (fmtEl) {
      const gpuShort = getShortDetectedGpuName();
      fmtEl.textContent =
        fmt === "int4"
          ? `INT4 (~11.8 GB · ${gpuShort})`
          : `NVFP4 (~12.8 GB · ${gpuShort})`;
    }
    if (!quantConfirmDialog.open) {
      quantConfirmDialog.showModal();
    }
  }

  $("#btn-auto-quantize")?.addEventListener("click", () => {
    const recFmt = getRecommendedQuantFormat();
    const fmtSel = $("#quant-fmt-select");
    if (fmtSel) {
      quantFmtManuallyEdited = false;
      fmtSel.value = recFmt;
    }
    if ($("#quant-bake-lora")) {
      $("#quant-bake-lora").value = "";
    }
    syncSuggestedQuantOutName();

    const targets = getUnconvertedQuantSources(recFmt);
    if (!targets.length) {
      alert(`โมเดล INT8 ทั้งหมดในเครื่องถูกแปลงเป็น ${recFmt.toUpperCase()} ครบทุกไฟล์แล้วครับ`);
      return;
    }
    const jobs = targets.map((t) => ({
      src: t.name,
      fmt: recFmt,
      outName: recFmt === "int4" ? t.suggested_int4 : t.suggested_nvfp4,
      bakeLora: "",
    }));
    if ($("#quant-src-select")) {
      $("#quant-src-select").value = jobs[0].src;
      syncSuggestedQuantOutName();
    }
    openQuantConfirmModal({ fmt: recFmt, jobs });
  });

  $("#btn-start-quantize")?.addEventListener("click", () => {
    const src = $("#quant-src-select")?.value || "";
    const fmt = $("#quant-fmt-select")?.value || getRecommendedQuantFormat();
    const outName = ($("#quant-out-name")?.value || "").trim();
    const bakeLora = $("#quant-bake-lora")?.value || "";
    if (!src) {
      alert("กรุณาเลือกไฟล์โมเดลต้นฉบับ (INT8) ก่อนครับ");
      return;
    }
    openQuantConfirmModal({ src, fmt, outName, bakeLora });
  });

  $("#btn-confirm-start-quantize")?.addEventListener("click", async () => {
    const job = pendingQuantPayload;
    pendingQuantPayload = null;
    quantConfirmDialog?.close("confirm");
    await executeQuantizeJob(job);
  });

  $("#btn-stop-quantize")?.addEventListener("click", async () => {
    await fetch("/api/quantize/stop", { method: "POST" });
    pollQuantizeProgress();
  });

  let pendingConvertAfterKeySave = false;

  function switchSysSettingsTab(tabKey = "api") {
    const validKey = ["api", "downloads", "paths", "quant"].includes(tabKey) ? tabKey : "api";
    $$(".sys-tab").forEach((btn) => {
      const active = btn.dataset.sysTab === validKey;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-selected", active ? "true" : "false");
      btn.tabIndex = active ? 0 : -1;
    });
    const pApi = $("#sys-tab-panel-api");
    const pDl = $("#sys-tab-panel-downloads");
    const pPaths = $("#sys-tab-panel-paths");
    const pQuant = $("#sys-tab-panel-quant");
    if (pApi) pApi.hidden = validKey !== "api";
    if (pDl) pDl.hidden = validKey !== "downloads";
    if (pPaths) pPaths.hidden = validKey !== "paths";
    if (pQuant) pQuant.hidden = validKey !== "quant";
    const formFooter = $("#sys-form-footer");
    const outsideFormTab = validKey === "quant" || validKey === "downloads";
    if (formFooter) formFooter.hidden = outsideFormTab;
    if (systemSettingsForm) systemSettingsForm.hidden = outsideFormTab;
    if (validKey === "downloads") {
      refreshDownloadCatalog().catch(() => {});
      pollModelDownloadStatus().catch(() => {});
    }
  }

  $$(".sys-tab").forEach((btn, idx, allTabs) => {
    btn.addEventListener("click", () => {
      switchSysSettingsTab(btn.dataset.sysTab || "api");
    });
    btn.addEventListener("keydown", (ev) => {
      if (ev.key !== "ArrowRight" && ev.key !== "ArrowLeft") return;
      ev.preventDefault();
      const nextIdx = (idx + (ev.key === "ArrowRight" ? 1 : -1) + allTabs.length) % allTabs.length;
      const nextBtn = allTabs[nextIdx];
      switchSysSettingsTab(nextBtn.dataset.sysTab || "api");
      nextBtn.focus();
    });
  });

  async function openSystemSettingsDialog({
    focusGeminiKey = false,
    autoConvertAfterSave = false,
    missingApiNotice = false,
    initialTab = "",
    highlightItemId = "",
  } = {}) {
    pendingConvertAfterKeySave = Boolean(autoConvertAfterSave);
    quantFmtManuallyEdited = Boolean(state.systemSettings?.workspace_prefs?.quant_fmt);
    const chosenTab =
      initialTab || (focusGeminiKey || missingApiNotice ? "api" : state.lastSysTab || "api");
    switchSysSettingsTab(chosenTab);
    setGeminiTestResult("", "");
    setSysFeedback(
      missingApiNotice
        ? "⚠️ กรุณากรอก Google API Key ด้านบนแล้วกด '💾 บันทึก' ก่อนใช้งานปุ่มแปลงไทย → H3 Prompt"
        : "",
      missingApiNotice
    );
    populateSystemSettingsForm(state.systemSettings);
    populateQuantizerControls();
    const notice = $("#sys-gemini-missing-notice");
    if (notice) {
      notice.hidden = !missingApiNotice;
    }
    if (state.systemPathStats) {
      renderSystemPathStats(state.systemPathStats);
    }
    if (systemSettingsDialog && !systemSettingsDialog.open) {
      systemSettingsDialog.showModal();
    }
    if (focusGeminiKey) {
      systemSettingsDialog?.scrollTo?.({ top: 0, behavior: "instant" });
      $("#sys-gemini-api-key")?.focus();
    }
    pollQuantizeProgress();
    try {
      const res = await fetch("/api/settings");
      const data = await res.json();
      if (data.ok) {
        if (data.system_settings) {
          state.systemSettings = { ...state.systemSettings, ...data.system_settings };
          const typedVal = $("#sys-gemini-api-key")?.value || "";
          populateSystemSettingsForm(state.systemSettings);
          if (typedVal && $("#sys-gemini-api-key")) {
            $("#sys-gemini-api-key").value = typedVal;
          }
          if (notice) {
            notice.hidden = !missingApiNotice;
          }
        }
        if (data.defaults) {
          state.systemDefaults = { ...state.systemDefaults, ...data.defaults };
        }
        if (data.gpu) {
          state.gpuInfo = { ...state.gpuInfo, ...data.gpu };
        }
        if (data.quantize_sources) {
          state.quantizeSources = data.quantize_sources;
          populateQuantizerControls();
        }
        if (data.path_stats) {
          renderSystemPathStats(data.path_stats);
        }
        state.loraDirs = data.lora_dirs || state.loraDirs;
        state.loraDirStats = data.lora_dir_stats || state.loraDirStats;
        state.defaultLoraDirs = data.default_lora_dirs || state.defaultLoraDirs;
      }
    } catch {}
    if (focusGeminiKey) {
      $("#sys-gemini-api-key")?.focus();
    }
    if (highlightItemId && chosenTab === "downloads") {
      await refreshDownloadCatalog();
      const rowEl = document.querySelector(`#sys-tab-panel-downloads [data-dl-item-id="${highlightItemId}"]`);
      if (rowEl) {
        rowEl.scrollIntoView({ behavior: "smooth", block: "center" });
      }
    }
  }

  // Top-Right Gear Dropdown Menu (`#btn-system-settings` -> `#sys-menu-popover`)
  const sysGearBtn = $("#btn-system-settings");
  const sysMenuPopover = $("#sys-menu-popover");
  let sysMenuEnterByKeyboard = false;

  if (typeof HTMLElement !== "undefined" && !("focusGroup" in HTMLElement.prototype)) {
    $$('[focusgroup~="menu"]').forEach((group) => {
      group.setAttribute("role", "menu");
      group.querySelectorAll("button:not([role])").forEach((item) => {
        item.setAttribute("role", "menuitem");
      });
      group.addEventListener(
        "keydown",
        (event) => {
          if (!["ArrowDown", "ArrowUp", "Home", "End"].includes(event.key)) return;
          const items = [...group.querySelectorAll("button")].filter(
            (item) => item.closest("[focusgroup]") === group && !item.disabled
          );
          const current = items.indexOf(document.activeElement);
          if (current < 0) return;
          const next =
            event.key === "Home"
              ? 0
              : event.key === "End"
              ? items.length - 1
              : (current + (event.key === "ArrowUp" ? -1 : 1) + items.length) % items.length;
          event.preventDefault();
          event.stopImmediatePropagation();
          items[next].focus({ preventScroll: true });
        },
        true
      );
    });
  }

  function positionSysMenuFallback() {
    if (!sysGearBtn || !sysMenuPopover) return;
    if (typeof CSS !== "undefined" && CSS.supports && CSS.supports("position-area", "block-end")) return;
    const r = sysGearBtn.getBoundingClientRect();
    const menuW = Math.max(sysMenuPopover.offsetWidth || 200, 196);
    const left = Math.max(8, Math.min(window.innerWidth - menuW - 8, r.right - menuW));
    const top = Math.min(window.innerHeight - 110, r.bottom + 6);
    sysMenuPopover.style.setProperty("--sys-menu-left", `${Math.round(left)}px`);
    sysMenuPopover.style.setProperty("--sys-menu-top", `${Math.round(top)}px`);
  }

  sysGearBtn?.addEventListener("pointerdown", () => {
    sysMenuEnterByKeyboard = false;
  });

  sysGearBtn?.addEventListener("keydown", (ev) => {
    if (ev.key === "Enter" || ev.key === " ") {
      sysMenuEnterByKeyboard = true;
    } else if (ev.key === "ArrowDown") {
      ev.preventDefault();
      sysMenuEnterByKeyboard = true;
      if (sysMenuPopover && !sysMenuPopover.matches(":popover-open")) {
        sysMenuPopover.showPopover?.();
      } else {
        sysMenuPopover?.querySelector(".sys-menu-item")?.focus({ preventScroll: true });
      }
    }
  });

  sysMenuPopover?.addEventListener("toggle", (ev) => {
    const isOpen = ev.newState === "open";
    sysGearBtn?.setAttribute("aria-expanded", isOpen ? "true" : "false");
    if (isOpen) {
      positionSysMenuFallback();
      if (sysMenuEnterByKeyboard) {
        sysMenuPopover.querySelector(".sys-menu-item")?.focus({ preventScroll: true });
      }
    }
    sysMenuEnterByKeyboard = false;
  });

  sysMenuPopover?.addEventListener("keydown", (ev) => {
    if (ev.key === "Tab") {
      sysMenuPopover.hidePopover?.();
    }
  });

  $("#menu-item-sys-settings")?.addEventListener("click", () => {
    sysMenuPopover?.hidePopover?.();
    openSystemSettingsDialog({ focusGeminiKey: !state.systemSettings.has_gemini_api_key });
  });

  $("#menu-item-welcome-wizard")?.addEventListener("click", () => {
    sysMenuPopover?.hidePopover?.();
    openWelcomeSplashDialog({ forceOpen: true });
  });

  $("#menu-item-check-version")?.addEventListener("click", () => {
    sysMenuPopover?.hidePopover?.();
    openVersionCheckDialog();
  });

  $("#menu-item-donate")?.addEventListener("click", () => {
    sysMenuPopover?.hidePopover?.();
    openDonateDialog();
  });

  $("#menu-item-shutdown-server")?.addEventListener("click", async () => {
    sysMenuPopover?.hidePopover?.();
    const isEn = window.TelaI18n?.getLang() === "en";
    const confirmMsg = state.wasRunning
      ? (isEn
          ? "A render is currently running. Stop the job, free GPU VRAM, and shut down Tela Studio Pro?"
          : "กำลังมีงานเรนเดอร์ทำงานอยู่ ต้องการหยุดงาน คืนพื้นที่ VRAM และปิดโปรแกรมเบื้องหลังทั้งหมดหรือไม่?")
      : (isEn
          ? "Shut down Tela Studio Pro background server and free all GPU VRAM?"
          : "ต้องการปิดเซิร์ฟเวอร์เบื้องหลังของ Tela Studio Pro และคืนพื้นที่ VRAM ทั้งหมดหรือไม่?");
    if (!confirm(confirmMsg)) return;
    state.serverShutDown = true;
    try {
      await fetch("/api/server/shutdown", { method: "POST" });
    } catch {}
    try {
      window.close();
    } catch {}
    document.title = isEn ? "Tela Studio Pro — Stopped" : "Tela Studio Pro — ปิดโปรแกรมแล้ว";
    document.body.innerHTML = `
      <div style="min-height:100dvh;display:flex;align-items:center;justify-content:center;padding:24px;background:var(--bg-app,#0b0f17);color:var(--text-main,#e2e8f0);font-family:inherit;text-align:center;">
        <div style="max-width:460px;padding:28px 26px;border-radius:16px;border:1px solid var(--border-card,rgba(148,163,184,0.22));background:var(--bg-card,#131a26);box-shadow:0 18px 42px rgba(0,0,0,0.35);">
          <div style="font-size:36px;line-height:1;margin-bottom:12px;">⏻</div>
          <h1 style="font-size:18px;margin:0 0 8px;">${
            isEn ? "Tela Studio Pro Server Stopped" : "ปิดเซิร์ฟเวอร์เบื้องหลังเรียบร้อยแล้ว"
          }</h1>
          <p style="font-size:13.5px;line-height:1.6;color:var(--text-muted,#94a3b8);margin:0;">
            ${
              isEn
                ? "All background processes and GPU VRAM have been released. You can safely close this browser tab. Double-click <code>Start_Tela_Studio_Pro.bat</code> whenever you want to launch again."
                : "คืนพื้นที่แรมและ VRAM ทั้งหมดเรียบร้อยแล้ว สามารถปิดแท็บเบราว์เซอร์นี้ได้เลยครับ (เมื่อต้องการเปิดใช้งานใหม่ ให้ดับเบิลคลิกไฟล์ <code>Start_Tela_Studio_Pro.bat</code>)"
            }
          </p>
        </div>
      </div>`;
  });

  $$(".sys-browse-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const targetId = btn.dataset.target;
      const inp = targetId ? document.getElementById(targetId) : null;
      if (!inp) return;
      btn.disabled = true;
      btn.textContent = "⏳ เลือก...";
      try {
        const res = await fetch("/api/pick-folder", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            initial_dir: inp.value.trim(),
            description: btn.dataset.desc || "เลือกโฟลเดอร์",
          }),
        });
        const data = await res.json();
        if (data.ok && data.picked) {
          inp.value = data.picked;
          inp.setCustomValidity("");
          inp.removeAttribute("aria-invalid");
          setSysFeedback("เลือกโฟลเดอร์แล้ว — กดบันทึกด้านล่างเพื่อใช้งาน", false);
        }
      } catch (err) {
        setSysFeedback("ไม่สามารถเปิดหน้าต่างเลือกโฟลเดอร์ได้: " + err.message, true);
      } finally {
        btn.disabled = false;
        btn.textContent = "📁 เลือก";
      }
    });
  });

  $$(".sys-open-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const targetId = btn.dataset.target;
      const inp = targetId ? document.getElementById(targetId) : null;
      const folderPath = inp ? inp.value.trim() : "";
      if (!folderPath) return;
      await fetch("/api/open-folder", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ path: folderPath }),
      });
    });
  });

  $("#btn-reset-sys-settings")?.addEventListener("click", () => {
    populateSystemSettingsForm(state.systemDefaults);
    state.systemSettings.ui_language = "th";
    window.TelaI18n?.setLang("th");
    applyUiFontScale(1.0, { persistLocal: true, persistServer: true });
    setSysFeedback("↺ คืนค่าเริ่มต้นในแบบฟอร์มแล้ว — กด 'บันทึกและสแกนโมเดลใหม่' เพื่อยืนยัน", false);
  });

  $("#btn-cancel-sys-settings")?.addEventListener("click", () => {
    systemSettingsDialog?.close("cancel");
  });

  $("#btn-open-lora-from-sys")?.addEventListener("click", () => {
    systemSettingsDialog?.close("lora");
    openLoraSettingsDialog();
  });

  systemSettingsForm?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const requiredFields = [
      { el: $("#sys-comfy-models-dir"), msg: "กรุณาระบุโฟลเดอร์ models ของ ComfyUI" },
      { el: $("#sys-tela-models-dir"), msg: "กรุณาระบุโฟลเดอร์ models ของ Tela" },
      { el: $("#sys-output-dir"), msg: "กรุณาระบุโฟลเดอร์เก็บผลลัพธ์ (Outputs)" },
      { el: $("#sys-skills-dir"), msg: "กรุณาระบุโฟลเดอร์ชุดสกิล AI (Skills)" },
    ];
    for (const item of requiredFields) {
      if (!item.el) continue;
      if (!item.el.value.trim()) {
        item.el.setAttribute("aria-invalid", "true");
        setSysFeedback(item.msg, true);
        item.el.focus();
        return;
      }
    }
    const urlInp = $("#sys-comfy-api-url");
    const urlVal = (urlInp?.value || "").trim() || "http://127.0.0.1:8188";
    if (!/^https?:\/\/.+/i.test(urlVal)) {
      urlInp?.setAttribute("aria-invalid", "true");
      setSysFeedback("ComfyUI Server URL ต้องขึ้นต้นด้วย http:// หรือ https://", true);
      urlInp?.focus();
      return;
    }

    const saveBtn = $("#btn-save-sys-settings");
    if (saveBtn) saveBtn.disabled = true;
    setSysFeedback("⏳ กำลังบันทึกการตั้งค่าและสแกนโมเดลใหม่...", false);

    try {
      const oldComfyLoras = ((state.systemSettings.comfy_models_dir || "").replace(/[\\/]+$/, "") + "\\loras").toLowerCase();
      const newComfyDir = $("#sys-comfy-models-dir").value.trim().replace(/[\\/]+$/, "");
      const newComfyLoras = newComfyDir + "\\loras";
      let syncedLoras = (state.loraDirs || []).map((d) => (d.toLowerCase() === oldComfyLoras ? newComfyLoras : d));
      if (!syncedLoras.some((d) => d.toLowerCase() === newComfyLoras.toLowerCase())) {
        syncedLoras = [newComfyLoras, ...syncedLoras];
      }

      const rawGemKey = ($("#sys-gemini-api-key")?.value || "").trim();
      let gemModel = $("#sys-gemini-model")?.value || "gemini-3.5-flash";
      if (rawGemKey && !rawGemKey.includes("•")) {
        setGeminiTestResult("⏳ กำลังตรวจสอบ Google API Key กับเซิร์ฟเวอร์ Google...", "loading");
        setSysFeedback("⏳ กำลังตรวจสอบ Google API Key กับเซิร์ฟเวอร์ Google...", false);
        const tRes = await fetch("/api/gemini/test", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ api_key: rawGemKey, model: gemModel, auto_save: true }),
        });
        const tData = await tRes.json();
        if (!tData.ok) {
          $("#sys-gemini-api-key")?.setAttribute("aria-invalid", "true");
          setGeminiTestResult("✖ " + (tData.error || "Google API Key ไม่ถูกต้อง"), "error");
          $("#sys-gemini-api-key")?.focus();
          throw new Error(tData.error || "Google API Key ไม่ถูกต้อง");
        }
        if (tData.model) gemModel = tData.model;
        setGeminiTestResult(tData.message || "✓ ตรวจสอบ Google API Key ผ่านแล้ว!", "ok");
      }

      const chosenLang = $("#sys-lang-en")?.checked ? "en" : "th";
      const payload = {
        comfy_models_dir: newComfyDir,
        tela_models_dir: $("#sys-tela-models-dir").value.trim(),
        output_dir: $("#sys-output-dir").value.trim(),
        skills_dir: $("#sys-skills-dir").value.trim(),
        comfy_api_url: urlVal,
        auto_free_comfy_vram: Boolean($("#sys-auto-free-vram")?.checked),
        warm_engine_default: Boolean($("#sys-warm-default")?.checked),
        vram_limit: $("#sys-vram-limit")?.value || "auto",
        gemini_model: gemModel,
        ui_language: chosenLang,
        ui_theme: state.systemSettings.ui_theme || "",
        ui_font_scale: state.systemSettings.ui_font_scale || 1.0,
        lora_dirs: syncedLoras,
      };
      window.TelaI18n?.setLang(chosenLang);
      if (rawGemKey && !rawGemKey.includes("•")) {
        payload.gemini_api_key = rawGemKey;
      }
      const res = await fetch("/api/settings", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!data.ok) throw new Error(data.error || "บันทึกการตั้งค่าไม่สำเร็จ");

      state.systemSettings = { ...state.systemSettings, ...payload, ...(data.system_settings || {}) };
      populateSystemSettingsForm(state.systemSettings);
      syncMainVramSelectWithSystemLimit(state.systemSettings, true);
      if (data.path_stats) {
        renderSystemPathStats(data.path_stats);
      }
      state.loraDirs = data.lora_dirs || state.loraDirs;
      state.loraDirStats = data.lora_dir_stats || state.loraDirStats;
      state.defaultLoraDirs = data.default_lora_dirs || state.defaultLoraDirs;

      await loadModelsCatalog(false);
      renderLoraRows();
      renderRefmodRows();

      appendLogLine(
        `⚙ บันทึกตั้งค่าระบบเรียบร้อย — ComfyUI Models: ${state.systemSettings.comfy_models_dir} (พบ Checkpoint ${state.checkpoints.length} · LoRA ${state.lorasCatalog.length})`
      );
      setSysFeedback("✓ บันทึกและสแกนโมเดลใหม่เรียบร้อย!", false);
      const shouldAutoConvert = pendingConvertAfterKeySave && Boolean(state.systemSettings.has_gemini_api_key);
      pendingConvertAfterKeySave = false;
      systemSettingsDialog?.close("saved");
      if (shouldAutoConvert) {
        const hasText = state.storyboardEnabled
          ? state.shots.some((s) => (s.prompt || "").trim())
          : Boolean($("#prompt-textarea")?.value.trim());
        if (hasText) {
          await runConvertThaiToH3Flow();
        }
      }
    } catch (err) {
      setSysFeedback("✖ " + err.message, true);
    } finally {
      if (saveBtn) saveBtn.disabled = false;
    }
  });

  // -------------------------------------------------------------------------
  // LoRA Folder Settings Modal Dialog (<dialog closedby="any">)
  // -------------------------------------------------------------------------
  const loraSettingsDialog = $("#lora-settings-dialog");
  attachDialogClosedByFallback(loraSettingsDialog);

  if (loraSettingsDialog) {
    loraSettingsDialog.addEventListener("close", () => {
      loraSettingsDialog.returnValue = "";
    });
  }

  function renderLoraDirStats(stats) {
    const box = $("#lora-dir-stats-list");
    if (!box) return;
    box.innerHTML = "";
    (stats || []).forEach((st) => {
      const row = document.createElement("div");
      row.className = "lora-stat-item";
      const pSpan = document.createElement("span");
      pSpan.className = "lora-stat-path mono";
      pSpan.textContent = st.path;
      pSpan.title = st.path;
      const pill = document.createElement("span");
      pill.className = "lora-stat-pill " + (st.exists ? "is-ok" : "is-missing");
      pill.textContent = st.exists ? `✓ พบ ${st.count} ไฟล์` : "✖ ไม่พบโฟลเดอร์";
      row.append(pSpan, pill);
      box.appendChild(row);
    });
  }

  async function openLoraSettingsDialog() {
    try {
      const res = await fetch("/api/settings");
      const data = await res.json();
      if (data.ok) {
        state.loraDirs = data.lora_dirs || state.loraDirs;
        state.loraDirStats = data.lora_dir_stats || state.loraDirStats;
        state.defaultLoraDirs = data.default_lora_dirs || state.defaultLoraDirs;
      }
    } catch {}
    $("#lora-dirs-textarea").value = (state.loraDirs || []).join("\n");
    renderLoraDirStats(state.loraDirStats);
    loraSettingsDialog?.showModal();
  }

  $("#btn-reset-lora-dirs").addEventListener("click", () => {
    $("#lora-dirs-textarea").value = (state.defaultLoraDirs || []).join("\n");
  });

  $("#btn-open-lora-explorer").addEventListener("click", async () => {
    const firstLine = ($("#lora-dirs-textarea").value.split(/\r?\n/).find((l) => l.trim()) || "").trim();
    if (!firstLine) return;
    await fetch("/api/open-folder", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path: firstLine }),
    });
  });

  $("#btn-browse-lora-dir").addEventListener("click", async () => {
    const btn = $("#btn-browse-lora-dir");
    btn.disabled = true;
    btn.textContent = "⏳ กำลังเปิดหน้าต่างเลือกโฟลเดอร์...";
    try {
      const firstLine = ($("#lora-dirs-textarea").value.split(/\r?\n/).find((l) => l.trim()) || "").trim();
      const res = await fetch("/api/pick-folder", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ initial_dir: firstLine }),
      });
      const data = await res.json();
      if (data.ok && data.picked) {
        const ta = $("#lora-dirs-textarea");
        const existing = ta.value
          .split(/\r?\n/)
          .map((s) => s.trim())
          .filter(Boolean);
        if (!existing.some((p) => p.toLowerCase() === data.picked.toLowerCase())) {
          existing.unshift(data.picked);
        }
        ta.value = existing.join("\n");
      }
    } catch (err) {
      alert("ไม่สามารถเปิดหน้าต่างเลือกโฟลเดอร์ได้: " + err.message);
    } finally {
      btn.disabled = false;
      btn.textContent = "📁 เลือกโฟลเดอร์เพิ่ม...";
    }
  });

  $("#btn-save-lora-dirs").addEventListener("click", async () => {
    const btn = $("#btn-save-lora-dirs");
    btn.disabled = true;
    try {
      const lines = $("#lora-dirs-textarea")
        .value.split(/\r?\n/)
        .map((s) => s.trim())
        .filter(Boolean);
      const res = await fetch("/api/settings", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ lora_dirs: lines }),
      });
      const data = await res.json();
      if (!data.ok) throw new Error(data.error || "บันทึกไม่สำเร็จ");
      state.loraDirs = data.lora_dirs || [];
      state.loraDirStats = data.lora_dir_stats || [];
      renderLoraDirStats(state.loraDirStats);
      await loadModelsCatalog(false);
      renderLoraRows();
      appendLogLine(`⚙ อัปเดตโฟลเดอร์ LoRA แล้ว (${state.lorasCatalog.length} ไฟล์ จาก ${state.loraDirs.length} โฟลเดอร์)`);
      loraSettingsDialog.close("saved");
    } catch (err) {
      alert(err.message);
    } finally {
      btn.disabled = false;
    }
  });

  function updateRefmodSummaryPill() {
    const activeCount = state.refmodRows.filter((r) => r.name && r.name.trim()).length;
    const pill = $("#refmod-active-pill");
    if (!pill) return;
    if (activeCount > 0) {
      pill.textContent = `ใช้งาน ${activeCount}`;
      pill.classList.add("is-active-pill");
      pill.hidden = false;
    } else {
      pill.textContent = "";
      pill.classList.remove("is-active-pill");
      pill.hidden = true;
    }
  }

  function renderRefmodRows() {
    const container = $("#refmod-list");
    container.innerHTML = "";
    $("#refmod-table-head").hidden = state.refmodRows.length === 0;
    updateRefmodSummaryPill();

    if (state.refmodRows.length === 0) {
      const empty = document.createElement("div");
      empty.className = "empty-hint";
      empty.textContent = "ยังไม่ได้ใช้ RefMod (กด + เพิ่ม RefMod หรือสร้างใหม่ด้านล่าง)";
      container.appendChild(empty);
      return;
    }

    state.refmodRows.forEach((row, idx) => {
      const wrap = document.createElement("div");
      wrap.className = "refmod-grid";

      const nameBox = document.createElement("div");
      nameBox.className = "clearable-input";
      const inp = document.createElement("input");
      inp.type = "text";
      inp.name = `refmod_name_${idx}`;
      inp.setAttribute("aria-label", `ชื่อ RefMod ที่ ${idx + 1}`);
      inp.setAttribute("list", "refmod-datalist");
      inp.placeholder = "ชื่อ RefMod...";
      inp.value = row.name || "";
      inp.addEventListener("input", () => {
        row.name = inp.value;
        updateRefmodSummaryPill();
      });
      const clr = document.createElement("button");
      clr.type = "button";
      clr.className = "clear-x";
      clr.textContent = "×";
      clr.addEventListener("click", () => {
        inp.value = "";
        row.name = "";
        updateRefmodSummaryPill();
      });
      nameBox.append(inp, clr);

      const strInp = document.createElement("input");
      strInp.type = "number";
      strInp.name = `refmod_str_${idx}`;
      strInp.setAttribute("aria-label", `ความแรง RefMod ที่ ${idx + 1}`);
      strInp.className = "mono";
      strInp.step = "0.05";
      strInp.min = "0";
      strInp.max = "1";
      strInp.value = row.strength ?? "1.0";
      strInp.addEventListener("input", () => {
        row.strength = strInp.value;
      });

      const copInp = document.createElement("input");
      copInp.type = "number";
      copInp.name = `refmod_cop_${idx}`;
      copInp.setAttribute("aria-label", `จำนวน Copies ที่ ${idx + 1}`);
      copInp.className = "mono";
      copInp.min = "1";
      copInp.max = "10";
      copInp.value = row.copies ?? "1";
      copInp.addEventListener("input", () => {
        row.copies = copInp.value;
      });

      const delBtn = document.createElement("button");
      delBtn.type = "button";
      delBtn.className = "btn-danger-icon";
      delBtn.textContent = "✕";
      delBtn.addEventListener("click", () => {
        state.refmodRows.splice(idx, 1);
        renderRefmodRows();
      });

      wrap.append(nameBox, strInp, copInp, delBtn);
      container.appendChild(wrap);
    });
  }

  $("#btn-add-refmod").addEventListener("click", () => {
    const defRm = state.refmodsCatalog[0]?.value || "";
    state.refmodRows.push({ name: defRm, strength: "1.0", copies: "1" });
    renderRefmodRows();
  });

  // -------------------------------------------------------------------------
  // File Upload & Reference Media Slots (<Picture 1..N>, <Video 1..N>, <Audio 1..N>)
  // -------------------------------------------------------------------------
  async function uploadFile(file) {
    const res = await fetch("/api/upload", {
      method: "POST",
      headers: {
        "Content-Type": "application/octet-stream",
        "X-Filename": encodeURIComponent(file.name),
      },
      body: file,
    });
    const data = await res.json();
    if (!data.ok) throw new Error(data.error || "Upload failed");
    return data; // { name, path, url }
  }

  function insertTagIntoPrompt(tagText) {
    const ta = $("#prompt-textarea");
    const start = ta.selectionStart ?? ta.value.length;
    const end = ta.selectionEnd ?? ta.value.length;
    ta.value = ta.value.slice(0, start) + tagText + ta.value.slice(end);
    ta.focus();
    ta.selectionStart = ta.selectionEnd = start + tagText.length;
  }

  function buildDropSlotElement({ label, tag, accept, mediaType, item, scopeVal, onScopeChange, onUpload, onClear, onRemoveSlot }) {
    const box = document.createElement("div");
    box.className = "drop-slot" + (item ? " is-filled" : "");

    const head = document.createElement("div");
    head.className = "slot-head";
    const titleSpan = document.createElement("span");
    titleSpan.textContent = label;
    const rightWrap = document.createElement("div");
    rightWrap.className = "inline-btns";

    if (onScopeChange && item) {
      const scSel = document.createElement("select");
      scSel.className = "studio-select compact slot-scope-select mono";
      scSel.title = "กำหนดช่วงหน้าต่างวิดีโอยาวที่ใช้เรฟนี้ (:w0 = ช่วงแรก, :w1 = ช่วงที่ 2)";
      scSel.setAttribute("aria-label", `ช่วงเวลาของ ${label}`);
      [
        { v: "", t: "ทุกช่วง" },
        { v: "w0", t: ":w0" },
        { v: "w1", t: ":w1" },
        { v: "w2", t: ":w2" },
        { v: "w0-1", t: ":w0-1" },
        { v: "w1-2", t: ":w1-2" },
      ].forEach((o) => {
        const opt = document.createElement("option");
        opt.value = o.v;
        opt.textContent = o.t;
        scSel.appendChild(opt);
      });
      scSel.value = scopeVal || "";
      scSel.addEventListener("click", (e) => e.stopPropagation());
      scSel.addEventListener("change", (e) => {
        e.stopPropagation();
        onScopeChange(scSel.value);
      });
      rightWrap.appendChild(scSel);
    }

    if (tag) {
      const tagBtn = document.createElement("button");
      tagBtn.type = "button";
      tagBtn.className = "slot-tag";
      tagBtn.textContent = tag;
      tagBtn.title = `คลิกเพื่อแทรก ${tag} ลงใน Prompt`;
      tagBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        insertTagIntoPrompt(tag);
      });
      rightWrap.appendChild(tagBtn);
    }

    if (item || onRemoveSlot) {
      const xBtn = document.createElement("button");
      xBtn.type = "button";
      xBtn.className = "mini-btn";
      xBtn.textContent = "×";
      xBtn.title = item ? "เอาไฟล์นี้ออก" : "ลบช่องนี้";
      xBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        if (item) onClear();
        else if (onRemoveSlot) onRemoveSlot();
      });
      rightWrap.appendChild(xBtn);
    }

    head.append(titleSpan, rightWrap);

    const fileInp = document.createElement("input");
    fileInp.type = "file";
    fileInp.accept = accept;
    fileInp.hidden = true;

    const body = document.createElement("div");
    body.className = "slot-body";

    if (item) {
      const fname = document.createElement("div");
      fname.className = "slot-filename mono";
      fname.textContent = item.name;
      body.appendChild(fname);

      if (mediaType === "image" || (mediaType === "any_visual" && !/\.(mp4|mov|mkv|webm)$/i.test(item.name || item.path || ""))) {
        const img = document.createElement("img");
        img.src = item.url;
        img.alt = item.name;
        body.appendChild(img);
      } else if (mediaType === "video" || mediaType === "any_visual") {
        const vid = document.createElement("video");
        vid.src = item.url;
        vid.muted = true;
        vid.controls = true;
        body.appendChild(vid);
      } else if (mediaType === "audio") {
        const aud = document.createElement("audio");
        aud.src = item.url;
        aud.controls = true;
        body.appendChild(aud);
      }
    } else {
      const icon = document.createElement("span");
      icon.textContent = mediaType === "image" ? "🖼️" : mediaType === "video" ? "🎞️" : mediaType === "any_visual" ? "🎬" : "🎵";
      const hint = document.createElement("span");
      hint.textContent =
        mediaType === "image"
          ? "ลากภาพมาวาง หรือคลิก"
          : mediaType === "video"
          ? "คลิปไกด์ (.mp4)"
          : mediaType === "any_visual"
          ? "คลิป (.mp4) หรือภาพ (.png)"
          : "ไฟล์เสียง (.wav / .mp3)";
      body.append(icon, hint);
    }

    const handleFile = async (f) => {
      if (!f) return;
      body.textContent = "⏳ กำลังอัปโหลด...";
      try {
        const uploaded = await uploadFile(f);
        onUpload(uploaded);
      } catch (err) {
        appendLogLine(`✖ อัปโหลดไม่สำเร็จ: ${err.message}`);
        renderAllSlots();
      }
    };

    body.addEventListener("click", (e) => {
      if (e.target.tagName === "VIDEO" || e.target.tagName === "AUDIO") return;
      fileInp.click();
    });

    fileInp.addEventListener("change", () => {
      if (fileInp.files?.[0]) handleFile(fileInp.files[0]);
    });

    box.addEventListener("dragenter", (e) => {
      e.preventDefault();
      e.stopPropagation();
      box.classList.add("is-dragover");
      hideGlobalMetaOverlay();
    });
    box.addEventListener("dragover", (e) => {
      e.preventDefault();
      e.stopPropagation();
      box.classList.add("is-dragover");
      hideGlobalMetaOverlay();
    });
    box.addEventListener("dragleave", () => box.classList.remove("is-dragover"));
    box.addEventListener("drop", (e) => {
      e.preventDefault();
      e.stopPropagation();
      box.classList.remove("is-dragover");
      hideGlobalMetaOverlay();
      if (e.dataTransfer?.files?.[0]) handleFile(e.dataTransfer.files[0]);
    });

    box.append(head, fileInp, body);
    return box;
  }

  function updateInpaintAndVigglePills() {
    const inpOn = Boolean($("#chk-inpaint-enabled")?.checked) && Boolean(state.inpaintCanvas);
    const ffOn = Boolean($("#chk-facefix")?.checked);
    const inpPill = $("#inpaint-active-pill");
    if (inpPill) {
      if (inpOn) {
        inpPill.textContent = ffOn ? "FaceFix ON" : "Inpaint ON";
        inpPill.classList.add("is-active-pill");
        inpPill.hidden = false;
      } else {
        inpPill.hidden = true;
        inpPill.classList.remove("is-active-pill");
      }
    }

    const remOn = Boolean($("#chk-remake-mode")?.checked);
    const pinsVal = ($("#pins-input")?.value || "").trim();
    const vigPill = $("#viggle-active-pill");
    if (vigPill) {
      if (remOn || pinsVal) {
        vigPill.textContent = remOn ? "สลับตัวละคร ON" : `Pins: ${pinsVal}`;
        vigPill.classList.add("is-active-pill");
        vigPill.hidden = false;
      } else {
        vigPill.hidden = true;
        vigPill.classList.remove("is-active-pill");
      }
    }
    syncViggleMissingBox();

    syncVideoToolUI();
  }

  function syncVideoToolUI() {
    const mode = $("#video-tool-mode-select")?.value || "off";
    const body = $("#video-tool-body");
    const extBox = $("#extend-options-box");
    const pill = $("#extend-dub-active-pill");
    if (body) body.hidden = mode === "off";
    if (extBox) extBox.hidden = mode !== "extend";
    if (pill) {
      if (mode === "extend") {
        pill.textContent = "Extend ON";
        pill.classList.add("is-active-pill");
        pill.hidden = false;
      } else if (mode === "dub") {
        pill.textContent = "Dub ON";
        pill.classList.add("is-active-pill");
        pill.hidden = false;
      } else {
        pill.hidden = true;
        pill.classList.remove("is-active-pill");
      }
    }
  }

  function renderAllSlots() {
    while (state.picScopes.length < state.picSlots.length) state.picScopes.push("");
    while (state.vidScopes.length < state.vidSlots.length) state.vidScopes.push("");

    // Picture slots
    const picGrid = $("#pic-slots");
    picGrid.innerHTML = "";
    $("#pic-slot-count").textContent = `${state.picSlots.length} ช่อง`;
    state.picSlots.forEach((item, idx) => {
      picGrid.appendChild(
        buildDropSlotElement({
          label: `🖼️ ภาพเรฟ ${idx + 1}`,
          tag: `<Picture ${idx + 1}>`,
          accept: "image/*",
          mediaType: "image",
          item,
          scopeVal: state.picScopes[idx] || "",
          onScopeChange: (v) => {
            state.picScopes[idx] = v;
          },
          onUpload: (up) => {
            state.picSlots[idx] = up;
            renderAllSlots();
          },
          onClear: () => {
            state.picSlots[idx] = null;
            state.picScopes[idx] = "";
            renderAllSlots();
          },
          onRemoveSlot:
            state.picSlots.length > 1
              ? () => {
                  state.picSlots.splice(idx, 1);
                  state.picScopes.splice(idx, 1);
                  renderAllSlots();
                }
              : null,
        })
      );
    });

    // Video slots
    const vidList = $("#vid-slots");
    vidList.innerHTML = "";
    $("#vid-slot-count").textContent = `${state.vidSlots.length} ช่อง`;
    const activeVidCount = state.vidSlots.filter(Boolean).length;
    const vidPill = $("#vid-active-pill");
    if (vidPill) {
      if (activeVidCount > 0) {
        vidPill.textContent = `ใช้งาน ${activeVidCount}`;
        vidPill.classList.add("is-active-pill");
        vidPill.hidden = false;
      } else {
        vidPill.textContent = "";
        vidPill.classList.remove("is-active-pill");
        vidPill.hidden = true;
      }
    }
    state.vidSlots.forEach((item, idx) => {
      vidList.appendChild(
        buildDropSlotElement({
          label: `🎞️ วิดีโอเรฟ ${idx + 1}`,
          tag: `<Video ${idx + 1}>`,
          accept: "video/*",
          mediaType: "video",
          item,
          scopeVal: state.vidScopes[idx] || "",
          onScopeChange: (v) => {
            state.vidScopes[idx] = v;
          },
          onUpload: (up) => {
            state.vidSlots[idx] = up;
            renderAllSlots();
          },
          onClear: () => {
            state.vidSlots[idx] = null;
            state.vidScopes[idx] = "";
            renderAllSlots();
          },
          onRemoveSlot:
            state.vidSlots.length > 1
              ? () => {
                  state.vidSlots.splice(idx, 1);
                  state.vidScopes.splice(idx, 1);
                  renderAllSlots();
                }
              : null,
        })
      );
    });

    // Audio slots
    const audList = $("#aud-slots");
    audList.innerHTML = "";
    $("#aud-slot-count").textContent = `${state.audSlots.length} ช่อง`;
    state.audSlots.forEach((item, idx) => {
      audList.appendChild(
        buildDropSlotElement({
          label: `🎵 เสียงเรฟ ${idx + 1}`,
          tag: `<Audio ${idx + 1}>`,
          accept: "audio/*",
          mediaType: "audio",
          item,
          onUpload: (up) => {
            state.audSlots[idx] = up;
            renderAllSlots();
          },
          onClear: () => {
            state.audSlots[idx] = null;
            renderAllSlots();
          },
          onRemoveSlot:
            state.audSlots.length > 1
              ? () => {
                  state.audSlots.splice(idx, 1);
                  renderAllSlots();
                }
              : null,
        })
      );
    });

    // FL2VA Keyframes + Seamless Loop sync
    const loopOn = Boolean($("#chk-seamless-loop")?.checked);
    const ffContainer = $("#slot-first-frame");
    const lfContainer = $("#slot-last-frame");
    ffContainer.replaceWith(
      (() => {
        const el = buildDropSlotElement({
          label: "🟢 เฟรมเริ่มต้น (First Frame)",
          tag: null,
          accept: "image/*",
          mediaType: "image",
          item: state.firstFrame,
          onUpload: (up) => {
            state.firstFrame = up;
            if ($("#chk-seamless-loop")?.checked) state.lastFrame = up;
            renderAllSlots();
          },
          onClear: () => {
            state.firstFrame = null;
            if ($("#chk-seamless-loop")?.checked) state.lastFrame = null;
            renderAllSlots();
          },
        });
        el.id = "slot-first-frame";
        return el;
      })()
    );
    lfContainer.replaceWith(
      (() => {
        const effLast = loopOn && state.firstFrame ? state.firstFrame : state.lastFrame;
        const el = buildDropSlotElement({
          label: loopOn ? "🔁 วนลูป (ใช้เฟรมเริ่มต้น)" : "🏁 เฟรมสุดท้าย (Last Frame)",
          tag: null,
          accept: "image/*",
          mediaType: "image",
          item: effLast,
          onUpload: (up) => {
            state.lastFrame = up;
            if ($("#chk-seamless-loop")) $("#chk-seamless-loop").checked = false;
            renderAllSlots();
          },
          onClear: () => {
            state.lastFrame = null;
            if ($("#chk-seamless-loop")) $("#chk-seamless-loop").checked = false;
            renderAllSlots();
          },
        });
        el.id = "slot-last-frame";
        return el;
      })()
    );

    // Inpaint Canvas & Mask slots
    const cvSlot = $("#slot-inpaint-canvas");
    const mkSlot = $("#slot-inpaint-mask");
    if (cvSlot) {
      cvSlot.replaceWith(
        (() => {
          const el = buildDropSlotElement({
            label: "🎬 ต้นฉบับ (--canvas)",
            tag: null,
            accept: "image/*,video/*",
            mediaType: "any_visual",
            item: state.inpaintCanvas,
            onUpload: (up) => {
              state.inpaintCanvas = up;
              if ($("#chk-inpaint-enabled")) $("#chk-inpaint-enabled").checked = true;
              renderAllSlots();
            },
            onClear: () => {
              state.inpaintCanvas = null;
              renderAllSlots();
            },
          });
          el.id = "slot-inpaint-canvas";
          return el;
        })()
      );
    }
    if (mkSlot) {
      mkSlot.replaceWith(
        (() => {
          const el = buildDropSlotElement({
            label: "⬜ มาสก์ขาว-ดำ (--mask)",
            tag: null,
            accept: "image/*,video/*",
            mediaType: "any_visual",
            item: state.inpaintMask,
            onUpload: (up) => {
              state.inpaintMask = up;
              if ($("#chk-inpaint-enabled")) $("#chk-inpaint-enabled").checked = true;
              renderAllSlots();
            },
            onClear: () => {
              state.inpaintMask = null;
              renderAllSlots();
            },
          });
          el.id = "slot-inpaint-mask";
          return el;
        })()
      );
    }

    // Extend / Dub Source Video Slot (--extend / --dub)
    const vtSlot = $("#slot-video-tool-src");
    if (vtSlot) {
      vtSlot.replaceWith(
        (() => {
          const el = buildDropSlotElement({
            label: "🎬 คลิปวิดีโอต้นทาง (.mp4)",
            tag: null,
            accept: "video/*",
            mediaType: "video",
            item: state.videoToolSrc,
            onUpload: (up) => {
              state.videoToolSrc = up;
              const sel = $("#video-tool-mode-select");
              if (sel && sel.value === "off") sel.value = "extend";
              renderAllSlots();
            },
            onClear: () => {
              state.videoToolSrc = null;
              renderAllSlots();
            },
          });
          el.id = "slot-video-tool-src";
          return el;
        })()
      );
    }

    // 1-Stop Viggle Remake Guide Video (<Video 1>) & Target Character (<Picture 1>) Slots
    const vigVidSlot = $("#slot-viggle-video");
    if (vigVidSlot) {
      vigVidSlot.replaceWith(
        (() => {
          const el = buildDropSlotElement({
            label: "🎬 1. คลิปท่าทางต้นแบบ",
            tag: "<Video 1>",
            accept: "video/*",
            mediaType: "video",
            item: state.vidSlots[0] || null,
            onUpload: (up) => {
              if (state.vidSlots.length === 0) state.vidSlots.push(up);
              else state.vidSlots[0] = up;
              const chk = $("#chk-remake-mode");
              if (chk && !chk.checked) {
                chk.checked = true;
                applyViggleRemakeToggle(true);
              }
              renderAllSlots();
            },
            onClear: () => {
              if (state.vidSlots.length > 0) state.vidSlots[0] = null;
              if (state.vidScopes.length > 0) state.vidScopes[0] = "";
              renderAllSlots();
            },
          });
          el.id = "slot-viggle-video";
          return el;
        })()
      );
    }

    const vigCharSlot = $("#slot-viggle-char");
    if (vigCharSlot) {
      vigCharSlot.replaceWith(
        (() => {
          const el = buildDropSlotElement({
            label: "🧑 2. ภาพตัวละครที่จะใส่แทน",
            tag: "<Picture 1>",
            accept: "image/*",
            mediaType: "image",
            item: state.picSlots[0] || null,
            onUpload: (up) => {
              if (state.picSlots.length === 0) state.picSlots.push(up);
              else state.picSlots[0] = up;
              const chk = $("#chk-remake-mode");
              if (chk && !chk.checked) {
                chk.checked = true;
                applyViggleRemakeToggle(true);
              }
              renderAllSlots();
            },
            onClear: () => {
              if (state.picSlots.length > 0) state.picSlots[0] = null;
              if (state.picScopes.length > 0) state.picScopes[0] = "";
              renderAllSlots();
            },
          });
          el.id = "slot-viggle-char";
          return el;
        })()
      );
    }

    updateInpaintAndVigglePills();
  }

  $("#btn-add-pic").addEventListener("click", () => {
    state.picSlots.push(null);
    state.picScopes.push("");
    renderAllSlots();
  });
  $("#btn-add-vid").addEventListener("click", () => {
    const vidGrp = $("#ref-vids-group");
    if (vidGrp && "open" in vidGrp && !vidGrp.open) {
      vidGrp.open = true;
      return;
    }
    state.vidSlots.push(null);
    state.vidScopes.push("");
    renderAllSlots();
  });
  $("#btn-add-aud").addEventListener("click", () => {
    state.audSlots.push(null);
    renderAllSlots();
  });

  $("#chk-seamless-loop")?.addEventListener("change", () => {
    if ($("#chk-seamless-loop").checked && state.firstFrame) {
      state.lastFrame = state.firstFrame;
    }
    renderAllSlots();
  });

  // -------------------------------------------------------------------------
  // Pro Features Free Unlock System (Facebook Page Follow + Auto-Reply Code)
  // -------------------------------------------------------------------------
  const proUnlockDialog = $("#pro-unlock-dialog");
  attachDialogClosedByFallback(proUnlockDialog);
  let pendingProUnlockCallback = null;
  let proFbCountdownTimer = null;
  let proFbStepDone = false;
  try {
    proFbStepDone = localStorage.getItem("tela_pro_fb_visited") === "1";
  } catch {}

  if (proUnlockDialog) {
    proUnlockDialog.addEventListener("close", () => {
      proUnlockDialog.returnValue = "";
    });
  }

  function syncProDialogTexts() {
    const isEn = window.TelaI18n?.getLang() === "en";
    const titleEl = $("#pro-unlock-title");
    if (titleEl) {
      titleEl.textContent = isEn ? "🎁 Unlock Pro Features Free" : "🎁 ปลดล็อกฟีเจอร์ Pro ฟรีถาวร";
    }
    const s1Title = $("#pro-step1-title");
    if (s1Title) {
      s1Title.textContent = isEn
        ? "Follow Page & Get Code via Chat"
        : "กดติดตามเพจ & ทักแชทรับรหัสอัตโนมัติ";
    }
    const s1Btn = $("#btn-pro-step1-fb");
    if (s1Btn) {
      s1Btn.textContent = isEn ? "📘 Follow Page ↗" : "📘 กดติดตามเพจ ↗";
    }
    const s2Btn = $("#btn-pro-step2-chat");
    if (s2Btn) {
      s2Btn.textContent = isEn ? "💬 Get Code in Chat ↗" : "💬 ทักแชทรับรหัส ↗";
    }
    const s2Desc = $("#pro-step2-desc");
    if (s2Desc) {
      s2Desc.innerHTML = isEn
        ? 'Tap the FAQ question in chat or send <strong>UNLOCK</strong> for an instant code.'
        : 'กดปุ่มคำถามในแชท หรือพิมพ์ส่งคำว่า <strong>UNLOCK</strong> ระบบเพจจะส่งรหัสให้ทันที';
    }
    const s3Title = $("#pro-step3-title");
    if (s3Title) {
      s3Title.textContent = isEn ? "Enter Unlock Code" : "นำรหัสที่ได้มาวางเพื่อปลดล็อก";
    }
    const subBtn = $("#btn-pro-submit");
    if (subBtn && !subBtn.dataset.busy) {
      subBtn.textContent = isEn ? "✨ Unlock" : "✨ ปลดล็อก";
    }
    syncProStep1GateUI();
  }

  function syncProStep1GateUI() {
    const isEn = window.TelaI18n?.getLang() === "en";
    const card1 = $("#pro-step1-card");
    const badge1 = $("#pro-step1-badge");
    const codeInp = $("#pro-unlock-code-input");
    const subBtn = $("#btn-pro-submit");
    if (card1) card1.classList.toggle("is-step-done", proFbStepDone);
    if (badge1) {
      badge1.hidden = !proFbStepDone;
      badge1.classList.toggle("is-done", proFbStepDone);
      if (proFbStepDone) {
        badge1.textContent = isEn ? "✓ Ready" : "✓ เปิดเพจแล้ว";
      }
    }
    if (codeInp) {
      codeInp.disabled = !proFbStepDone;
      codeInp.placeholder = proFbStepDone
        ? (isEn ? "Paste unlock code here..." : "วางรหัสจากแชทเพจที่นี่...")
        : (isEn ? "Click Follow Page above first..." : "กดปุ่มติดตามเพจด้านบนก่อนกรอกรหัส...");
    }
    if (subBtn && !subBtn.dataset.busy) {
      subBtn.disabled = !proFbStepDone;
    }
  }

  function syncProLockUI() {
    const locked = !state.proUnlocked;
    const isEn = window.TelaI18n?.getLang() === "en";
    $$("[data-pro-lock-badge]").forEach((el) => {
      el.hidden = !locked;
      if (el.id === "btn-longtake-pro-pill") {
        el.textContent = isEn ? "🔒 Pro · Free Unlock" : "🔒 Pro · ปลดล็อกฟรี";
      } else {
        el.textContent = isEn ? "🔒 Free Pro" : "🔒 Pro ฟรี";
      }
    });
    const sbBtn = $("#btn-toggle-storyboard");
    if (sbBtn) {
      sbBtn.classList.toggle("is-pro-locked", locked);
      const baseSb = isEn ? "🎬 Multi-Shot (Storyboard)" : "🎬 หลายช็อต (Storyboard)";
      sbBtn.textContent = locked ? `🔒 ${baseSb}` : baseSb;
    }
    if (locked) {
      for (const sel of ["#card-extend-dub", "#card-inpaint", "#card-viggle"]) {
        const det = $(sel);
        if (det && "open" in det) det.open = false;
      }
      if (state.storyboardEnabled) setStoryboardEnabled(false);
      if (state.durationS > 15) setDuration(15);
      if ($("#chk-inpaint-enabled")) $("#chk-inpaint-enabled").checked = false;
      if ($("#chk-facefix")) $("#chk-facefix").checked = false;
      if ($("#chk-remake-mode") && $("#chk-remake-mode").checked) {
        $("#chk-remake-mode").checked = false;
      }
      if ($("#video-tool-mode-select") && $("#video-tool-mode-select").value !== "off") {
        $("#video-tool-mode-select").value = "off";
      }
    }
    buildDurationButtons();
    updateInpaintAndVigglePills();
  }

  function openProUnlockDialog(featureTh = "", featureEn = "", onUnlockedFn = null) {
    pendingProUnlockCallback = typeof onUnlockedFn === "function" ? onUnlockedFn : null;
    syncProDialogTexts();
    const isEn = window.TelaI18n?.getLang() === "en";
    const ctxEl = $("#pro-unlock-context");
    if (ctxEl) {
      ctxEl.innerHTML = isEn
        ? `Follow <strong>Khumsub Reel</strong> & message us on Facebook for your free lifetime unlock code.`
        : `กดติดตามเพจ <strong>Khumsub Reel</strong> และทักแชทเพื่อรับรหัสปลดล็อกฟรี (ทำครั้งเดียวใช้ได้ถาวร)`;
    }
    const fbEl = $("#pro-unlock-feedback");
    if (fbEl) {
      fbEl.hidden = true;
      fbEl.textContent = "";
    }
    if (proUnlockDialog && !proUnlockDialog.open) {
      proUnlockDialog.showModal();
      if (proFbStepDone) {
        requestAnimationFrame(() => $("#pro-unlock-code-input")?.focus());
      }
    }
  }

  function requireProFeature(featureTh, featureEn = "", onUnlockedFn = null) {
    if (state.proUnlocked) return true;
    openProUnlockDialog(featureTh, featureEn, onUnlockedFn);
    return false;
  }

  $("#btn-longtake-pro-pill")?.addEventListener("click", () => {
    openProUnlockDialog("คลิปลองเทคยาวพิเศษ 20s – 120s", "Long-Take Video (20s – 120s)");
  });

  function triggerProPageVisitUnlock() {
    if (proFbStepDone) return;
    const isEn = window.TelaI18n?.getLang() === "en";
    const badge1 = $("#pro-step1-badge");
    if (proFbCountdownTimer) clearInterval(proFbCountdownTimer);
    let remain = 3;
    if (badge1) {
      badge1.hidden = false;
      badge1.textContent = isEn ? `${remain}s...` : `รอ ${remain} วิ...`;
    }
    proFbCountdownTimer = setInterval(() => {
      remain -= 1;
      if (remain > 0) {
        if (badge1) {
          badge1.textContent = isEn ? `${remain}s...` : `รอ ${remain} วิ...`;
        }
      } else {
        clearInterval(proFbCountdownTimer);
        proFbCountdownTimer = null;
        proFbStepDone = true;
        try {
          localStorage.setItem("tela_pro_fb_visited", "1");
        } catch {}
        syncProStep1GateUI();
        $("#pro-unlock-code-input")?.focus();
      }
    }, 1000);
  }

  $("#btn-pro-step1-fb")?.addEventListener("click", triggerProPageVisitUnlock);

  $("#pro-unlock-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!proFbStepDone) return;
    const isEn = window.TelaI18n?.getLang() === "en";
    const inp = $("#pro-unlock-code-input");
    const subBtn = $("#btn-pro-submit");
    const fbEl = $("#pro-unlock-feedback");
    const codeVal = (inp?.value || "").trim();
    if (!codeVal) {
      if (fbEl) {
        fbEl.className = "pro-unlock-feedback is-err";
        fbEl.textContent = isEn
          ? "Please enter the unlock code received from our Facebook Page chat."
          : "กรุณาวางรหัสปลดล็อกที่ได้รับจากแชทเพจ Khumsub Reel ก่อนกดยืนยันครับ";
        fbEl.hidden = false;
      }
      inp?.focus();
      return;
    }
    if (subBtn) {
      subBtn.disabled = true;
      subBtn.dataset.busy = "1";
      subBtn.textContent = isEn ? "Verifying..." : "กำลังตรวจสอบ...";
    }
    try {
      const res = await fetch("/api/pro-unlock", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code: codeVal }),
      });
      const d = await res.json();
      if (!res.ok || !d.ok) {
        if (fbEl) {
          fbEl.className = "pro-unlock-feedback is-err";
          fbEl.textContent = isEn
            ? "✖ Invalid unlock code — please copy the exact code from Khumsub Reel Messenger chat."
            : `✖ ${d.error || "รหัสปลดล็อกไม่ถูกต้อง กรุณาตรวจสอบรหัสจากแชทเพจอีกครั้งครับ"}`;
          fbEl.hidden = false;
        }
        inp?.select();
        return;
      }
      state.proUnlocked = true;
      state.systemSettings.pro_unlocked = true;
      syncProLockUI();
      if (fbEl) {
        fbEl.className = "pro-unlock-feedback is-ok";
        fbEl.textContent = isEn
          ? "🎉 Unlocked! All Pro Studio features are now permanently active!"
          : "🎉 ปลดล็อกสำเร็จ! เปิดใช้งานฟีเจอร์ Pro ทั้งหมดให้ถาวรเรียบร้อยแล้วครับ";
        fbEl.hidden = false;
      }
      appendLogLine("🎉 ปลดล็อกฟีเจอร์ Pro ครบชุดเรียบร้อยแล้ว (บันทึกสิทธิ์ถาวรในเครื่อง)");
      const cb = pendingProUnlockCallback;
      pendingProUnlockCallback = null;
      setTimeout(() => {
        proUnlockDialog?.close();
        if (inp) inp.value = "";
        if (typeof cb === "function") cb();
      }, 650);
    } catch (err) {
      if (fbEl) {
        fbEl.className = "pro-unlock-feedback is-err";
        fbEl.textContent = (isEn ? "Connection error: " : "เชื่อมต่อเซิร์ฟเวอร์ไม่สำเร็จ: ") + err.message;
        fbEl.hidden = false;
      }
    } finally {
      if (subBtn) {
        delete subBtn.dataset.busy;
        subBtn.disabled = !proFbStepDone;
        subBtn.textContent = isEn ? "✨ Unlock" : "✨ ปลดล็อก";
      }
    }
  });

  for (const [cardSel, labelTh, labelEn] of [
    ["#card-extend-dub", "ต่อคลิป (--extend) & พากย์เสียงทับ (--dub)", "Video Extend (--extend) & Audio Dubbing (--dub)"],
    ["#card-inpaint", "แก้เฉพาะจุด (Inpaint) & ซ่อมใบหน้า (--facefix)", "Localized Inpaint & High-Detail FaceFix"],
    ["#card-viggle", "สลับตัวละครตามคลิป (Viggle Remake)", "Viggle Remake Character Swap"],
  ]) {
    const detEl = $(cardSel);
    const sumEl = detEl?.querySelector("summary");
    sumEl?.addEventListener("click", (e) => {
      if (!state.proUnlocked) {
        e.preventDefault();
        e.stopPropagation();
        requireProFeature(labelTh, labelEn, () => {
          detEl.open = true;
        });
      }
    });
  }

  $("#chk-inpaint-enabled")?.addEventListener("change", (e) => {
    if (e.target.checked && !requireProFeature("แก้เฉพาะจุด (Inpaint) & ซ่อมใบหน้า", "Inpaint & FaceFix", () => {
      e.target.checked = true;
      const c = $("#card-inpaint");
      if (c && "open" in c) c.open = true;
      updateInpaintAndVigglePills();
    })) {
      e.target.checked = false;
      return;
    }
    updateInpaintAndVigglePills();
  });
  $("#chk-facefix")?.addEventListener("change", (e) => {
    if (e.target.checked && !requireProFeature("ซ่อมใบหน้าคมชัดสูง (--facefix)", "High-Detail FaceFix", () => {
      e.target.checked = true;
      if ($("#chk-inpaint-enabled")) $("#chk-inpaint-enabled").checked = true;
      const c = $("#card-inpaint");
      if (c && "open" in c) c.open = true;
      updateInpaintAndVigglePills();
    })) {
      e.target.checked = false;
      return;
    }
    if ($("#chk-facefix").checked) {
      if ($("#chk-inpaint-enabled")) $("#chk-inpaint-enabled").checked = true;
      const den = $("#inpaint-denoise-input");
      if (den && Number(den.value) > 0.8) den.value = "0.65";
      setRenderStages(1, false);
    }
    updateInpaintAndVigglePills();
  });

  function getRecommendedViggleSizeForAspect(aspectStr) {
    const a = normalizeAspect(aspectStr || state.aspect || "16:9");
    if (a === "9:16") return "480x832";
    if (a === "1:1") return "640x640";
    if (a === "21:9") return "960x416";
    return "832x480";
  }

  function applyViggleRemakeToggle(enabled) {
    if (enabled) {
      state.savedPreViggleState = {
        tab: state.tab === "image" ? "ref2va" : state.tab,
        checkpoint: $("#checkpoint-select")?.value || "",
        loraRows: state.loraRows.map((r) => ({ ...r })),
        sampler: $("#sampler-select")?.value || "lcm",
        steps: $("#steps-input")?.value || "6",
        cfg: $("#cfg-input")?.value || "1.0",
        audioMode: $("#audio-mode-select")?.value || "generate",
        size: $("#size-input")?.value || "1312x736",
      };
      if (state.tab !== "ref2va") {
        setTab("ref2va", false);
      }
      const vigCkpt = findViggleCheckpoint();
      if (vigCkpt) {
        $("#checkpoint-select").value = vigCkpt.name;
      }
      state.loraRows = [];
      renderLoraRows();
      updateCheckpointBadges();
      $("#sampler-select").value = "euler";
      $("#steps-input").value = "6";
      $("#cfg-input").value = "1.0";
      $("#audio-mode-select").value = "forced";
      syncAudioLockVisibility();
      setRenderStages(1, false);
      applySizeValueToResolutionControls(getRecommendedViggleSizeForAspect(state.aspect));
      appendLogLine(
        "🎭 เปิดโหมด Viggle Remake — ตั้งค่าโมเดลสลับตัวละคร · Sampler=euler · Steps=6 · ใช้เสียงจากคลิปต้นแบบให้อัตโนมัติแล้ว"
      );
    } else if (state.savedPreViggleState) {
      const prev = state.savedPreViggleState;
      state.savedPreViggleState = null;
      if (prev.checkpoint && state.checkpoints.some((c) => c.name === prev.checkpoint)) {
        $("#checkpoint-select").value = prev.checkpoint;
      }
      state.loraRows = Array.isArray(prev.loraRows) ? prev.loraRows.map((r) => ({ ...r })) : [];
      renderLoraRows();
      updateCheckpointBadges();
      if ($("#sampler-select")) $("#sampler-select").value = prev.sampler;
      if ($("#steps-input")) $("#steps-input").value = prev.steps;
      if ($("#cfg-input")) $("#cfg-input").value = prev.cfg;
      if ($("#audio-mode-select")) $("#audio-mode-select").value = prev.audioMode;
      syncAudioLockVisibility();
      if (prev.size) applySizeValueToResolutionControls(prev.size);
    }
    updateInpaintAndVigglePills();
  }

  $("#chk-remake-mode")?.addEventListener("change", (e) => {
    if (
      e.target.checked &&
      !requireProFeature("สลับตัวละครตามคลิป (Viggle Remake)", "Viggle Remake Character Swap", () => {
        e.target.checked = true;
        const c = $("#card-viggle");
        if (c && "open" in c) c.open = true;
        applyViggleRemakeToggle(true);
      })
    ) {
      e.target.checked = false;
      return;
    }
    applyViggleRemakeToggle(Boolean($("#chk-remake-mode")?.checked));
  });
  $("#pins-input")?.addEventListener("input", updateInpaintAndVigglePills);

  $("#btn-use-stage-viggle-video")?.addEventListener("click", () => {
    if (!state.currentOutputPath || !state.currentOutputUrl || state.currentOutputKind !== "video") {
      alert("ยังไม่มีคลิปวิดีโอบนหน้าจอครับ กรุณาเรนเดอร์วิดีโอก่อน หรือลากไฟล์คลิปมาวางในช่อง '🎬 1. คลิปท่าทางต้นแบบ' ได้เลยครับ");
      return;
    }
    const baseName = state.currentOutputPath.replace(/\\/g, "/").split("/").pop() || "stage_video.mp4";
    const item = {
      name: baseName,
      path: state.currentOutputPath,
      url: state.currentOutputUrl,
      kind: "video",
    };
    if (state.vidSlots.length === 0) state.vidSlots.push(item);
    else state.vidSlots[0] = item;
    const chk = $("#chk-remake-mode");
    if (chk && !chk.checked) {
      chk.checked = true;
      applyViggleRemakeToggle(true);
    }
    renderAllSlots();
  });

  $("#btn-fill-viggle-prompt")?.addEventListener("click", () => {
    if (state.storyboardEnabled) setStoryboardEnabled(false);
    const ta = $("#prompt-textarea");
    if (!ta) return;
    if (ta.value.trim()) {
      state.savedThaiDraft = ta.value;
      state.lastConvertedPrompt =
        "Replace the person in <Video 1> with the character from <Picture 1>, matching the exact body motion, pose, camera framing, scene lighting, and natural facial expression throughout the clip.";
      setUndoThaiMode(true);
    }
    ta.value =
      "Replace the person in <Video 1> with the character from <Picture 1>, matching the exact body motion, pose, camera framing, scene lighting, and natural facial expression throughout the clip.";
    const chk = $("#chk-remake-mode");
    if (chk && !chk.checked) {
      chk.checked = true;
      applyViggleRemakeToggle(true);
    }
    ta.focus();
  });

  $("#btn-use-stage-canvas")?.addEventListener("click", () => {
    if (!state.currentOutputPath || !state.currentOutputUrl) {
      alert("ยังไม่มีคลิปหรือภาพผลลัพธ์บนหน้าจอครับ กรุณาเรนเดอร์ก่อนหรือลากไฟล์มาวางในช่องต้นฉบับ (--canvas) ได้เลยครับ");
      return;
    }
    const baseName = state.currentOutputPath.replace(/\\/g, "/").split("/").pop() || "stage_output";
    state.inpaintCanvas = {
      name: baseName,
      path: state.currentOutputPath,
      url: state.currentOutputUrl,
    };
    if ($("#chk-inpaint-enabled")) $("#chk-inpaint-enabled").checked = true;
    const cardInp = $("#card-inpaint");
    if (cardInp && "open" in cardInp) cardInp.open = true;
    setRenderStages(1, false);
    renderAllSlots();
    appendLogLine(`📌 นำไฟล์บนจอ "${baseName}" มาตั้งเป็นต้นฉบับ Inpaint/FaceFix (--canvas) เรียบร้อยแล้ว`);
  });

  $("#video-tool-mode-select")?.addEventListener("change", (e) => {
    const mode = $("#video-tool-mode-select")?.value || "off";
    if (
      mode !== "off" &&
      !requireProFeature("ต่อคลิป (--extend) & พากย์เสียงทับ (--dub)", "Video Extend & Audio Dubbing", () => {
        e.target.value = mode;
        syncVideoToolUI();
        const card = $("#card-extend-dub");
        if (card && "open" in card) card.open = true;
      })
    ) {
      e.target.value = "off";
      syncVideoToolUI();
      return;
    }
    syncVideoToolUI();
    const card = $("#card-extend-dub");
    if (mode !== "off" && card && "open" in card) {
      card.open = true;
    }
  });

  $("#btn-use-stage-video-tool")?.addEventListener("click", () => {
    if (!state.currentOutputPath || !state.currentOutputUrl || state.currentOutputKind !== "video") {
      alert("กรุณาเลือกหรือเรนเดอร์คลิปวิดีโอ (.mp4) บนหน้าจอผลลัพธ์ก่อน หรือลากไฟล์ .mp4 มาวางในช่องคลิปต้นทางได้เลยครับ");
      return;
    }
    const baseName = state.currentOutputPath.replace(/\\/g, "/").split("/").pop() || "stage_clip.mp4";
    state.videoToolSrc = {
      name: baseName,
      path: state.currentOutputPath,
      url: state.currentOutputUrl,
    };
    const sel = $("#video-tool-mode-select");
    if (sel && sel.value === "off") sel.value = "extend";
    const card = $("#card-extend-dub");
    if (card && "open" in card) card.open = true;
    setRenderStages(1, false);
    renderAllSlots();
    const modeLbl = sel?.value === "dub" ? "พากย์เสียงทับ (--dub)" : "ต่อความยาวคลิป (--extend)";
    appendLogLine(`📌 นำคลิปบนจอ "${baseName}" มาตั้งเป็นคลิปต้นทางสำหรับโหมด ${modeLbl} เรียบร้อยแล้ว`);
  });

  // -------------------------------------------------------------------------
  // Interactive HTML5 Canvas Mask Painter (<dialog id="mask-painter-dialog">)
  // -------------------------------------------------------------------------
  const maskPainterDialog = $("#mask-painter-dialog");
  const maskBgCanvas = $("#mask-bg-canvas");
  const maskDrawCanvas = $("#mask-draw-canvas");
  attachDialogClosedByFallback(maskPainterDialog);
  if (maskPainterDialog) {
    maskPainterDialog.addEventListener("close", () => {
      maskPainterDialog.returnValue = "";
    });
  }

  let maskBrushMode = "brush"; // "brush" | "eraser"
  let maskIsDrawing = false;
  let maskLastPt = null;

  function setMaskTool(mode) {
    maskBrushMode = mode;
    $("#btn-mask-brush")?.classList.toggle("is-tool-active", mode === "brush");
    $("#btn-mask-brush")?.classList.toggle("btn-emerald", mode === "brush");
    $("#btn-mask-brush")?.classList.toggle("mini-btn", mode !== "brush");
    $("#btn-mask-eraser")?.classList.toggle("is-tool-active", mode === "eraser");
    $("#btn-mask-eraser")?.classList.toggle("btn-emerald", mode === "eraser");
    $("#btn-mask-eraser")?.classList.toggle("mini-btn", mode !== "eraser");
  }

  $("#btn-mask-brush")?.addEventListener("click", () => setMaskTool("brush"));
  $("#btn-mask-eraser")?.addEventListener("click", () => setMaskTool("eraser"));
  $("#mask-brush-size")?.addEventListener("input", (e) => {
    const lbl = $("#mask-brush-val");
    if (lbl) lbl.textContent = e.target.value;
  });

  $("#btn-mask-clear")?.addEventListener("click", () => {
    if (!maskDrawCanvas) return;
    const ctx = maskDrawCanvas.getContext("2d");
    ctx.clearRect(0, 0, maskDrawCanvas.width, maskDrawCanvas.height);
  });

  $("#btn-mask-fill")?.addEventListener("click", () => {
    if (!maskDrawCanvas) return;
    const ctx = maskDrawCanvas.getContext("2d");
    ctx.globalCompositeOperation = "source-over";
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, maskDrawCanvas.width, maskDrawCanvas.height);
  });

  function canvasCoordsFromEvent(e) {
    const rect = maskDrawCanvas.getBoundingClientRect();
    const scaleX = maskDrawCanvas.width / Math.max(1, rect.width);
    const scaleY = maskDrawCanvas.height / Math.max(1, rect.height);
    return {
      x: (e.clientX - rect.left) * scaleX,
      y: (e.clientY - rect.top) * scaleY,
      scale: (scaleX + scaleY) * 0.5,
    };
  }

  function strokeMaskSegment(fromPt, toPt) {
    if (!maskDrawCanvas) return;
    const ctx = maskDrawCanvas.getContext("2d");
    const sizeUi = Number($("#mask-brush-size")?.value || 42);
    const radiusPx = Math.max(2, sizeUi * (toPt.scale || 1) * 0.5);
    ctx.save();
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.lineWidth = radiusPx * 2;
    if (maskBrushMode === "eraser") {
      ctx.globalCompositeOperation = "destination-out";
      ctx.strokeStyle = "rgba(0,0,0,1)";
    } else {
      ctx.globalCompositeOperation = "source-over";
      ctx.strokeStyle = "#ffffff";
    }
    ctx.beginPath();
    ctx.moveTo(fromPt.x, fromPt.y);
    ctx.lineTo(toPt.x, toPt.y);
    ctx.stroke();
    ctx.restore();
  }

  if (maskDrawCanvas) {
    maskDrawCanvas.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      maskDrawCanvas.setPointerCapture(e.pointerId);
      maskIsDrawing = true;
      const pt = canvasCoordsFromEvent(e);
      maskLastPt = pt;
      strokeMaskSegment(pt, pt);
    });
    maskDrawCanvas.addEventListener("pointermove", (e) => {
      if (!maskIsDrawing) return;
      e.preventDefault();
      const pt = canvasCoordsFromEvent(e);
      strokeMaskSegment(maskLastPt || pt, pt);
      maskLastPt = pt;
    });
    const endStroke = () => {
      maskIsDrawing = false;
      maskLastPt = null;
    };
    maskDrawCanvas.addEventListener("pointerup", endStroke);
    maskDrawCanvas.addEventListener("pointercancel", endStroke);
  }

  $("#btn-open-mask-painter")?.addEventListener("click", async () => {
    if (!state.inpaintCanvas && state.currentOutputPath && state.currentOutputUrl) {
      const baseName = state.currentOutputPath.replace(/\\/g, "/").split("/").pop() || "stage_output";
      state.inpaintCanvas = { name: baseName, path: state.currentOutputPath, url: state.currentOutputUrl };
      if ($("#chk-inpaint-enabled")) $("#chk-inpaint-enabled").checked = true;
      renderAllSlots();
    }
    if (!state.inpaintCanvas?.path) {
      alert("กรุณาเลือกไฟล์ต้นฉบับ (--canvas) หรือกดปุ่ม '📌 ใช้ผลลัพธ์บนจอเป็นต้นฉบับ' ก่อนเปิดกระดานวาดมาสก์ครับ");
      return;
    }
    const btn = $("#btn-open-mask-painter");
    btn.disabled = true;
    btn.textContent = "⏳ เตรียมเฟรม...";
    try {
      const res = await fetch("/api/extract-frame", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ path: state.inpaintCanvas.path }),
      });
      const data = await res.json();
      if (!data.ok) throw new Error(data.error || "ไม่สามารถโหลดภาพต้นฉบับได้");

      const img = new Image();
      await new Promise((resolve, reject) => {
        img.onload = resolve;
        img.onerror = () => reject(new Error("โหลดภาพเฟรมต้นฉบับไม่สำเร็จ"));
        img.src = data.frame_url + "?t=" + Date.now();
      });

      const w = img.naturalWidth || 1280;
      const h = img.naturalHeight || 720;
      maskBgCanvas.width = w;
      maskBgCanvas.height = h;
      maskDrawCanvas.width = w;
      maskDrawCanvas.height = h;

      const bgCtx = maskBgCanvas.getContext("2d");
      bgCtx.clearRect(0, 0, w, h);
      bgCtx.drawImage(img, 0, 0, w, h);

      const drawCtx = maskDrawCanvas.getContext("2d");
      drawCtx.clearRect(0, 0, w, h);
      setMaskTool("brush");
      maskPainterDialog?.showModal();
    } catch (err) {
      alert("เปิดกระดานวาดมาสก์ไม่สำเร็จ: " + err.message);
    } finally {
      btn.disabled = false;
      btn.textContent = "🖌️ วาดมาสก์บนหน้าจอ";
    }
  });

  $("#btn-save-painted-mask")?.addEventListener("click", async () => {
    if (!maskDrawCanvas) return;
    const btn = $("#btn-save-painted-mask");
    btn.disabled = true;
    btn.textContent = "⏳ กำลังบันทึกมาสก์...";
    try {
      const outCv = document.createElement("canvas");
      outCv.width = maskDrawCanvas.width;
      outCv.height = maskDrawCanvas.height;
      const oCtx = outCv.getContext("2d");
      // Pure black = untouched locked pixels; pure white = regenerated region (per tela --mask luminance contract)
      oCtx.fillStyle = "#000000";
      oCtx.fillRect(0, 0, outCv.width, outCv.height);
      oCtx.drawImage(maskDrawCanvas, 0, 0);

      const blob = await new Promise((resolve) => outCv.toBlob(resolve, "image/png"));
      const fileObj = new File([blob], `mask_${Date.now()}.png`, { type: "image/png" });
      const uploaded = await uploadFile(fileObj);
      state.inpaintMask = uploaded;
      if ($("#chk-inpaint-enabled")) $("#chk-inpaint-enabled").checked = true;
      setRenderStages(1, false);
      renderAllSlots();
      appendLogLine(`🖌️ บันทึกมาสก์ขาว-ดำ (${outCv.width}×${outCv.height}) เข้าสู่ช่อง --mask เรียบร้อยแล้ว`);
      maskPainterDialog?.close("saved");
    } catch (err) {
      alert("บันทึกมาสก์ไม่สำเร็จ: " + err.message);
    } finally {
      btn.disabled = false;
      btn.textContent = "💾 บันทึกและใช้มาสก์นี้ทันที";
    }
  });

  // -------------------------------------------------------------------------
  // RefMod Creation Builder
  // -------------------------------------------------------------------------
  $("#btn-create-refmod").addEventListener("click", async () => {
    const name = $("#rm-new-name").value.trim();
    const file = $("#rm-new-file").files?.[0];
    if (!name) {
      alert("กรุณาตั้งชื่อไฟล์ RefMod ก่อนครับ (เช่น Hero_Character)");
      return;
    }
    if (!file) {
      alert("กรุณาเลือกไฟล์ภาพ/วิดีโอ/เสียงต้นฉบับสำหรับสร้าง RefMod ก่อนครับ");
      return;
    }
    const btn = $("#btn-create-refmod");
    btn.disabled = true;
    btn.textContent = "⏳ กำลังเข้ารหัสสร้าง RefMod...";
    try {
      const up = await uploadFile(file);
      const res = await fetch("/api/refmod", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name,
          ref_path: up.path,
          concept: $("#rm-concept").value,
          retention: $("#rm-retention").value,
          dtype: $("#rm-dtype").value,
          description: $("#rm-desc").value,
        }),
      });
      const data = await res.json();
      if (!data.ok) throw new Error(data.error || "สร้าง RefMod ไม่สำเร็จ");
      appendLogLine(`✓ สร้าง RefMod สำเร็จ: ${data.name}.safetensors`);
      await loadModelsCatalog();
      state.refmodRows.push({ name: data.name, strength: "1.0", copies: "1" });
      renderRefmodRows();
      $("#rm-new-name").value = "";
    } catch (err) {
      appendLogLine(`✖ สร้าง RefMod ไม่สำเร็จ: ${err.message}`);
      alert(err.message);
    } finally {
      btn.disabled = false;
      btn.textContent = "✨ สร้างและบันทึก RefMod";
    }
  });

  // -------------------------------------------------------------------------
  // Prompt Helpers (minimax-h3-prompter Master Template, Offline Thai->H3 Compiler & Agent Bridge)
  // -------------------------------------------------------------------------
  function currentSlotCounts() {
    const activePics = state.picSlots.filter(Boolean);
    return {
      tab: state.tab,
      image_engine: state.imageEngine,
      checkpoint: $("#checkpoint-select")?.value || "",
      snapback: $("#chk-ideogram-snapback")?.checked !== false,
      duration_s: state.durationS,
      num_pics: activePics.length,
      pic_paths: activePics.map((s) => s.path).filter(Boolean),
      num_vids: state.vidSlots.filter(Boolean).length,
      num_auds: state.audSlots.filter(Boolean).length,
      num_refmods: state.refmodRows.filter((r) => r.name && r.name.trim()).length,
      has_first: Boolean(state.firstFrame),
      first_frame_path: state.firstFrame?.path || "",
      has_last: Boolean(state.lastFrame),
      last_frame_path: state.lastFrame?.path || "",
    };
  }

  // -------------------------------------------------------------------------
  // Multi-Shot Storyboard Builder (--shots @storyboard.json) & Beat Splitter
  // -------------------------------------------------------------------------
  function updateStoryboardTotalBadge() {
    const badge = $("#storyboard-total-badge");
    if (!badge) return;
    const totS = state.shots.reduce((acc, s) => acc + (Number(s.duration_s) || 5), 0);
    badge.textContent = `${state.shots.length} ช็อต · ~${totS}s`;
  }

  function setStoryboardEnabled(enabled) {
    state.storyboardEnabled = Boolean(enabled) && state.proUnlocked && state.tab !== "image";
    const btn = $("#btn-toggle-storyboard");
    if (btn) btn.setAttribute("aria-pressed", state.storyboardEnabled ? "true" : "false");
    const singleP = $("#single-prompt-panel");
    const sbP = $("#storyboard-panel");
    if (singleP) singleP.hidden = state.storyboardEnabled;
    if (sbP) sbP.hidden = !state.storyboardEnabled;
    const btnBeat = $("#btn-insert-beat");
    if (btnBeat) btnBeat.hidden = state.storyboardEnabled || state.tab === "image";
    const heading = $("#prompt-card-heading");
    if (heading) {
      heading.textContent = state.storyboardEnabled
        ? "🎬 กำกับหลายช็อตต่อเนื่อง (Multi-Shot Storyboard)"
        : "คำสั่งบรรยาย (Prompt)";
    }
    if (state.storyboardEnabled) {
      setRenderStages(1, false);
      renderStoryboardShots();
    }
    syncConvertThaiButtonUI();
  }

  function renderStoryboardShots() {
    const list = $("#storyboard-shots-list");
    if (!list) return;
    list.innerHTML = "";
    state.shots.forEach((shot, idx) => {
      const card = document.createElement("div");
      card.className = "shot-card";

      const head = document.createElement("div");
      head.className = "shot-head";

      const title = document.createElement("span");
      title.className = "shot-title-badge mono";
      title.textContent = `🎬 ช็อตที่ ${idx + 1}`;

      const ctrls = document.createElement("div");
      ctrls.className = "shot-controls";

      const durSel = document.createElement("select");
      durSel.className = "studio-select compact shot-dur-select mono";
      durSel.setAttribute("aria-label", `ความยาวช็อตที่ ${idx + 1}`);
      [3, 4, 5, 6, 8, 10, 12, 15].forEach((s) => {
        const opt = document.createElement("option");
        opt.value = String(s);
        opt.textContent = `${s}s`;
        durSel.appendChild(opt);
      });
      durSel.value = String(shot.duration_s || 5);
      durSel.addEventListener("change", () => {
        shot.duration_s = Number(durSel.value) || 5;
        updateStoryboardTotalBadge();
      });
      ctrls.appendChild(durSel);

      if (idx > 0) {
        const chainLbl = document.createElement("label");
        chainLbl.className = "sys-check-row compact-check-row";
        const chainChk = document.createElement("input");
        chainChk.type = "checkbox";
        chainChk.checked = shot.chain !== false;
        chainChk.addEventListener("change", () => {
          shot.chain = chainChk.checked;
        });
        const chainTxt = document.createElement("span");
        chainTxt.textContent = "เชื่อมภาพต่อเนื่อง";
        chainLbl.append(chainChk, chainTxt);
        ctrls.appendChild(chainLbl);
      }

      const convBtn = document.createElement("button");
      convBtn.type = "button";
      convBtn.className = "mini-btn";
      convBtn.textContent = "✨ ไทย→H3";
      convBtn.title = "แปลงคำบรรยายภาษาไทยของช็อตนี้เป็นโครงสร้าง H3 Prompt";
      convBtn.addEventListener("click", async () => {
        const raw = (shot.prompt || "").trim();
        if (!raw) return;
        convBtn.disabled = true;
        try {
          const res = await fetch("/api/convert-prompt", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ prompt: raw, ...currentSlotCounts(), duration_s: shot.duration_s || 5 }),
          });
          const data = await res.json();
          if (data.ok && data.prompt) {
            shot.prompt = data.prompt;
            ta.value = data.prompt;
          }
        } catch {}
        convBtn.disabled = false;
      });
      ctrls.appendChild(convBtn);

      if (state.shots.length > 1) {
        const delBtn = document.createElement("button");
        delBtn.type = "button";
        delBtn.className = "mini-btn";
        delBtn.textContent = "✕";
        delBtn.title = "ลบช็อตนี้";
        delBtn.addEventListener("click", () => {
          state.shots.splice(idx, 1);
          renderStoryboardShots();
        });
        ctrls.appendChild(delBtn);
      }

      head.append(title, ctrls);

      const ta = document.createElement("textarea");
      ta.rows = 2;
      ta.placeholder = `บรรยายฉากและบทพูดของช็อตที่ ${idx + 1} (ภาษาไทยหรืออังกฤษ)...`;
      ta.value = shot.prompt || "";
      ta.addEventListener("input", () => {
        shot.prompt = ta.value;
      });

      card.append(head, ta);
      list.appendChild(card);
    });
    updateStoryboardTotalBadge();
  }

  $("#btn-toggle-storyboard")?.addEventListener("click", () => {
    if (!state.storyboardEnabled) {
      if (
        !requireProFeature("โหมดกำกับหลายช็อต (Multi-Shot Storyboard)", "Multi-Shot Storyboard", () =>
          setStoryboardEnabled(true)
        )
      ) {
        return;
      }
    }
    setStoryboardEnabled(!state.storyboardEnabled);
  });

  $("#btn-add-shot")?.addEventListener("click", () => {
    state.shots.push({ duration_s: 5, chain: true, seed: "", prompt: "" });
    renderStoryboardShots();
  });

  $("#btn-insert-beat")?.addEventListener("click", () => {
    insertTagIntoPrompt("\n || \n");
    appendLogLine("➕ แทรกตัวคั่นจังหวะ ' || ' แล้ว — พิมพ์บทพูดของช่วงถัดไปต่อจากเครื่องหมาย || ได้เลยครับ");
  });

  function getActivePromptTargetNames() {
    const isEn = window.TelaI18n?.getLang() === "en";
    if (isIdeogramActive()) {
      return {
        shortName: "Ideogram Prompt",
        btnConvert: isEn ? "✨ Thai → Ideogram Prompt" : "✨ แปลงไทย → Ideogram Prompt",
        btnWarnConvert: isEn ? "✨ Convert to Ideogram Prompt Now" : "✨ แปลงไทย → Ideogram Prompt ตอนนี้",
        warnTitle: isEn
          ? "⚠️ Prompt is still in Thai (not converted to Ideogram Prompt)"
          : "⚠️ Prompt ยังเป็นภาษาไทย (ยังไม่ได้แปลงเป็น Ideogram Prompt)",
        logName: "Ideogram 4.6 Prompt",
      };
    }
    if (state.tab === "image") {
      return {
        shortName: "H3-Image Prompt",
        btnConvert: isEn ? "✨ Thai → H3-Image Prompt" : "✨ แปลงไทย → H3-Image Prompt",
        btnWarnConvert: isEn ? "✨ Convert to H3-Image Prompt Now" : "✨ แปลงไทย → H3-Image Prompt ตอนนี้",
        warnTitle: isEn
          ? "⚠️ Prompt is still in Thai (not converted to H3-Image Prompt)"
          : "⚠️ Prompt ยังเป็นภาษาไทย (ยังไม่ได้แปลงเป็น H3-Image Prompt)",
        logName: "H3-Image Prompt",
      };
    }
    return {
      shortName: "H3 Prompt",
      btnConvert: isEn ? "✨ Thai → H3 Prompt" : "✨ แปลงไทย → H3 Prompt",
      btnWarnConvert: isEn ? "✨ Convert Thai → H3 Prompt Now" : "✨ แปลงไทย → H3 Prompt ตอนนี้",
      warnTitle: isEn
        ? "⚠️ Prompt is still in Thai (not converted to H3 Prompt)"
        : "⚠️ Prompt ยังเป็นภาษาไทย (ยังไม่ได้แปลงเป็น H3 Prompt)",
      logName: "โครงสร้าง H3 Prompt",
    };
  }

  function syncConvertThaiButtonUI() {
    const btn = $("#btn-convert-thai");
    if (!btn || btn.disabled) return;
    const isEn = window.TelaI18n?.getLang() === "en";
    const canUndo = Boolean(
      state.isUndoThaiMode &&
        (state.storyboardEnabled
          ? Array.isArray(state.savedStoryboardThaiDrafts) && state.savedStoryboardThaiDrafts.some((s) => (s || "").trim())
          : (state.savedThaiDraft || "").trim())
    );
    const targetNames = getActivePromptTargetNames();
    btn.classList.toggle("is-undo-mode", canUndo);
    btn.setAttribute("aria-pressed", canUndo ? "true" : "false");
    if (canUndo) {
      btn.textContent = isEn ? "↩ Restore Thai Prompt" : "↩ คืนพร้อมต์ไทย";
    } else {
      btn.textContent = targetNames.btnConvert;
    }
    const warnBtn = $("#btn-warn-convert-now");
    if (warnBtn) warnBtn.textContent = targetNames.btnWarnConvert;
  }

  function setUndoThaiMode(enabled) {
    state.isUndoThaiMode = Boolean(enabled);
    syncConvertThaiButtonUI();
  }

  async function runConvertThaiToH3Flow() {
    const btn = $("#btn-convert-thai");
    const loadingText = state.systemSettings.has_gemini_api_key
      ? "⏳ Gemini กำลังเขียน..."
      : "⏳ กำลังจัดโครงสร้าง (Offline)...";

    if (state.storyboardEnabled) {
      const priorDrafts = state.shots.map((sh) => sh.prompt || "");
      btn.disabled = true;
      btn.classList.remove("is-undo-mode");
      btn.textContent = loadingText;
      try {
        let converted = 0;
        let engineUsed = "Offline H3 Builder";
        let lastNote = "";
        for (const sh of state.shots) {
          const raw = (sh.prompt || "").trim();
          if (!raw) continue;
          const res = await fetch("/api/convert-prompt", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ prompt: raw, ...currentSlotCounts(), duration_s: sh.duration_s || 5 }),
          });
          const data = await res.json();
          if (!data.ok) {
            alert(data.error || "ไม่สามารถแปลง Prompt ได้");
            return;
          }
          if (data.engine) engineUsed = data.engine;
          if (data.director_note) lastNote = data.director_note;
          if (data.prompt) {
            sh.prompt = data.prompt;
            converted++;
          }
        }
        renderStoryboardShots();
        if (converted > 0) {
          state.savedStoryboardThaiDrafts = priorDrafts;
          state.isUndoThaiMode = true;
          appendLogLine(`✨ [${engineUsed}] แปลงภาษาไทยเป็น H3 Prompt ครบ ${converted} ช็อตใน Storyboard เรียบร้อยแล้ว`);
          if (lastNote) appendLogLine(`💡 หมายเหตุผู้กำกับ: ${lastNote}`);
        } else {
          alert("กรุณาพิมพ์คำบรรยายฉากในช็อตที่ต้องการก่อนครับ");
        }
      } finally {
        btn.disabled = false;
        syncGeminiKeyAlertUI();
      }
      return;
    }

    const ta = $("#prompt-textarea");
    const raw = ta.value.trim();
    if (!raw) {
      alert('กรุณาพิมพ์ไอเดียฉากภาษาไทยในช่อง Prompt ก่อนครับ (เช่น: ชายหนุ่มเดินเข้าร้านกาแฟ เห็นหญิงสาวยืนหน้าเคาน์เตอร์ พูดว่า "สวัสดีครับ")');
      ta.focus();
      return;
    }

    btn.disabled = true;
    btn.classList.remove("is-undo-mode");
    btn.textContent = loadingText;
    try {
      const segments = raw.split(/\s*\|\|\s*/).filter(Boolean);
      const outSegs = [];
      let skillSrc = "skills\\h3-prompt-writing";
      let engineLbl = "Offline H3 Builder";
      const notes = [];
      for (const seg of segments) {
        const res = await fetch("/api/convert-prompt", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ prompt: seg, ...currentSlotCounts() }),
        });
        const data = await res.json();
        if (!data.ok) {
          alert(data.error || "ไม่สามารถแปลง Prompt ได้");
          return;
        }
        if (data.skill_dir) skillSrc = data.skill_dir;
        if (data.engine) engineLbl = data.engine;
        if (data.director_note && !notes.includes(data.director_note)) notes.push(data.director_note);
        outSegs.push(data.prompt);
      }
      const joinedOut = outSegs.join("\n || \n");
      state.savedThaiDraft = raw;
      state.lastConvertedPrompt = joinedOut;
      state.isUndoThaiMode = true;
      ta.value = joinedOut;
      ta.focus();
      const targetNames = getActivePromptTargetNames();
      appendLogLine(
        `✨ [${engineLbl}] แปลงภาษาไทยเป็น ${targetNames.logName} เรียบร้อย (${outSegs.length > 1 ? outSegs.length + " ช่วงจังหวะ · " : ""}ใช้สกิลจาก ${skillSrc})`
      );
      for (const nt of notes) {
        appendLogLine(`💡 หมายเหตุผู้กำกับ: ${nt}`);
      }
    } catch (err) {
      alert("เกิดข้อผิดพลาดในการแปลง Prompt: " + err.message);
    } finally {
      btn.disabled = false;
      syncGeminiKeyAlertUI();
    }
  }

  function restoreSavedThaiPrompt() {
    if (state.storyboardEnabled && Array.isArray(state.savedStoryboardThaiDrafts)) {
      state.shots.forEach((sh, idx) => {
        if (idx < state.savedStoryboardThaiDrafts.length) {
          sh.prompt = state.savedStoryboardThaiDrafts[idx];
        }
      });
      setUndoThaiMode(false);
      renderStoryboardShots();
      return;
    }
    if (state.savedThaiDraft) {
      const ta = $("#prompt-textarea");
      if (ta) {
        ta.value = state.savedThaiDraft;
        ta.focus();
      }
      setUndoThaiMode(false);
    }
  }

  $("#btn-convert-thai").addEventListener("click", () => {
    const canUndo = Boolean(
      state.isUndoThaiMode &&
        (state.storyboardEnabled
          ? Array.isArray(state.savedStoryboardThaiDrafts) && state.savedStoryboardThaiDrafts.some((s) => (s || "").trim())
          : (state.savedThaiDraft || "").trim())
    );
    if (canUndo) {
      restoreSavedThaiPrompt();
    } else {
      runConvertThaiToH3Flow();
    }
  });

  $("#prompt-textarea")?.addEventListener("input", () => {
    if (!state.isUndoThaiMode) return;
    const val = ($("#prompt-textarea")?.value || "").trim();
    if (!val) {
      setUndoThaiMode(false);
    } else if (
      /[\u0E00-\u0E7F]/.test(val) &&
      !/integrated_multimodal_description:/i.test(val) &&
      val !== (state.lastConvertedPrompt || "").trim()
    ) {
      // User typed/pasted a fresh Thai prompt directly -> ready to convert immediately
      setUndoThaiMode(false);
    }
  });

  window.addEventListener("tela:langchange", syncConvertThaiButtonUI);

  $("#btn-clear-prompt").addEventListener("click", () => {
    $("#prompt-textarea").value = "";
    state.savedThaiDraft = "";
    state.lastConvertedPrompt = "";
    setUndoThaiMode(false);
    $("#prompt-textarea").focus();
  });

  async function pollAgentPrompt(isInitial = false) {
    if (state.serverShutDown) return;
    try {
      const res = await fetch("/api/agent-prompt");
      const d = await res.json();
      if (isInitial) {
        state.lastAgentPromptMtime = d.mtime_ns || 0;
        return;
      }
      if (d.has_prompt && d.mtime_ns && d.mtime_ns !== state.lastAgentPromptMtime) {
        state.lastAgentPromptMtime = d.mtime_ns;
        const ta = $("#prompt-textarea");
        if (ta.value.trim() && ta.value.trim() !== d.prompt) {
          state.savedThaiDraft = ta.value;
          state.lastConvertedPrompt = d.prompt;
          setUndoThaiMode(true);
        }
        ta.value = d.prompt;
        appendLogLine("✨ ซิงก์ H3 Prompt ล่าสุดจาก Antigravity Agent เข้าสู่ช่อง Prompt อัตโนมัติแล้ว!");
      }
    } catch {}
  }

  // -------------------------------------------------------------------------
  // Presets Load / Save / Apply / Delete + Grouped & Filterable Preset Popover
  // -------------------------------------------------------------------------
  let presetDisplayToKey = {};

  const RETIRED_LEGACY_BUILTIN_PRESETS = new Set([
    "anyflow2 4-step · ref2va เร็วพิเศษ (16:9)",
    "anyflow2 4-step · fl2va,t2v เร็วพิเศษ (16:9)",
    "ref2va nvfp4 + realism portrait 9:16",
    "pi-h3 dwd 2-step · พรีวิวด่วนพิเศษ ~15 วิ (16:9)",
    "pi-h3 dwd 4-step · พรีวิวเร็วพร้อมเสียง ~25 วิ (16:9)",
    "viggle remake · สลับตัวละครตามคลิปต้นแบบ (6-step)",
    "high-detail 12-step + liteca · คมชัดสูงเร่งสปีด 1.8× (16:9)",
    "cinema 2k · anyflow2 + อัพสเกล taomate-refvsr (16:9)",
    "h3-image 16.82mp ภาพนิ่งคมชัดสูง (nvfp4)",
    "ideogram 4.6 · ภาพนิ่ง & ตัวอักษรคมชัด (12-step)",
    "h3-image · ภาพถ่ายผิวเนียนสมจริง 2.5k (9:16)",
    "h3-image · ภาพนิ่งคมชัดสูงสตูดิโอ 2.5k (16:9)",
    "ideogram 4.6 · ภาพนิ่ง & ตัวอักษรผิวเนียน + seedvr2 (9:16)",
    "ideogram 4.6 · ภาพนิ่ง & ตัวอักษรผิวเนียน + seedvr2 (16:9)",
    "วิดีโอตัวละครพูดได้ · เร็วมาตรฐาน (แนวนอน 16:9)",
    "วิดีโอตัวละครพูดได้ · สมจริงแนวตั้ง reels/tiktok (9:16)",
    "วิดีโอตัวละครพูดได้ · คมชัดสูงระดับ 2k (แนวนอน 16:9)",
    "วิดีโอตัวละครพูดได้ · รายละเอียดสูง 12-step (แนวนอน 16:9)",
    "วิดีโอจากข้อความ/คีย์เฟรม · เร็วมาตรฐาน (แนวนอน 16:9)",
    "เช็คมุมกล้องด่วน ~15 วิ · พรีวิว 2-step (แนวนอน 16:9)",
    "พรีวิววิดีโอพร้อมเสียง ~25 วิ · 4-step (แนวนอน 16:9)",
    "สลับคนในคลิปตามต้นแบบ · viggle remake (แนวนอน 16:9)",
    "ภาพถ่ายคนจริงผิวเนียน 2.5k · h3-image (แนวตั้ง 9:16)",
    "ภาพถ่ายสตูดิโอคมชัด 2.5k · h3-image (แนวนอน 16:9)",
    "ภาพนิ่งพร้อมตัวหนังสือคมชัด · ideogram + เกลี่ยผิว (แนวตั้ง 9:16)",
    "ภาพนิ่งพร้อมตัวหนังสือคมชัด · ideogram + เกลี่ยผิว (แนวนอน 16:9)",
    "วิดีโอตัวละครพูดได้ · รายละเอียดสูง 12-step (16:9)",
  ]);

  const BUILTIN_PRESET_KEY_ORDER = [
    "วิดีโอตัวละครพูดได้ · เร็วมาตรฐาน (16:9)",
    "วิดีโอตัวละครพูดได้ · สมจริง Reels/TikTok (9:16)",
    "วิดีโอตัวละครพูดได้ · คมชัดสูงระดับ 2K (16:9)",
    "วิดีโอตัวละครพูดได้ · รายละเอียดสูงสุด 20-Step (16:9)",
    "วิดีโอจากข้อความ/คีย์เฟรม · เร็วมาตรฐาน (16:9)",
    "วิดีโอจากข้อความ/คีย์เฟรม · Reels/TikTok (9:16)",
    "วิดีโอต่อเนื่อง Long-Take 20 วิ · Pro (16:9)",
    "เช็คมุมกล้องด่วน ~15 วิ · พรีวิว 2-Step (16:9)",
    "พรีวิววิดีโอพร้อมเสียง ~25 วิ · 4-Step (16:9)",
    "สลับคนในคลิปตามต้นแบบ · Viggle Remake (16:9)",
    "ภาพถ่ายคนจริงผิวเนียน 2.5K · H3-Image (9:16)",
    "ภาพถ่ายสตูดิโอคมชัด 2.5K · H3-Image (16:9)",
    "ภาพนิ่งพร้อมตัวหนังสือคมชัด · Ideogram + เกลี่ยผิว (9:16)",
    "ภาพนิ่งพร้อมตัวหนังสือคมชัด · Ideogram + เกลี่ยผิว (16:9)",
  ];
  const BUILTIN_PRESET_KEY_SET = new Set(BUILTIN_PRESET_KEY_ORDER.map((k) => k.toLowerCase()));

  function loadPinnedPresetsFromStorage() {
    try {
      const raw = localStorage.getItem("tela_pinned_presets_v1");
      if (raw) {
        const arr = JSON.parse(raw);
        if (Array.isArray(arr)) {
          state.pinnedPresets = arr.filter((x) => typeof x === "string" && x.trim());
        }
      }
    } catch {}
  }
  loadPinnedPresetsFromStorage();

  function savePinnedPresetsToStorage() {
    try {
      localStorage.setItem("tela_pinned_presets_v1", JSON.stringify(state.pinnedPresets));
    } catch {}
    scheduleSaveWorkspacePreferences();
  }

  function isPresetPinned(key) {
    return state.pinnedPresets.includes(key);
  }

  function togglePresetPin(key) {
    if (!key) return;
    const idx = state.pinnedPresets.indexOf(key);
    if (idx >= 0) {
      state.pinnedPresets.splice(idx, 1);
    } else {
      state.pinnedPresets.unshift(key);
    }
    savePinnedPresetsToStorage();
    renderPresetPickerOptions(presetPickerSearch?.value || "");
    const mgrDlg = $("#preset-manager-dialog");
    if (mgrDlg?.open) {
      renderPresetManagerList($("#preset-mgr-search")?.value || "");
    }
  }

  function sanitizePresetsCatalogMap(rawMap) {
    if (!rawMap || typeof rawMap !== "object") return {};
    const hasNewBuiltins = Object.keys(rawMap).some((k) => BUILTIN_PRESET_KEY_SET.has(k.toLowerCase()));
    const out = {};
    for (const [k, v] of Object.entries(rawMap)) {
      if (hasNewBuiltins && RETIRED_LEGACY_BUILTIN_PRESETS.has(k.toLowerCase())) {
        continue;
      }
      out[k] = v;
    }
    return out;
  }

  function classifyPresetEntry(key, p) {
    const obj = p && typeof p === "object" ? p : {};
    const ckLow = String(obj.checkpoint || "").toLowerCase();
    const keyLow = String(key || "").toLowerCase();
    const isBuiltin = Boolean(obj._builtin) || Boolean(obj._upstream_file) || BUILTIN_PRESET_KEY_SET.has(keyLow);
    const isCustom = !isBuiltin;
    const isPinned = isPresetPinned(key);

    let group = "ref2va";
    if (obj.category === "remake" || obj.remake_mode || /viggle|remake/i.test(ckLow) || /viggle|remake/i.test(keyLow)) {
      group = "remake";
    } else if (
      obj.category === "image" ||
      obj.tab === "image" ||
      /ideogram|h3[_-]?image/i.test(ckLow) ||
      /ideogram|h3-image/i.test(keyLow)
    ) {
      group = "image";
    } else if (obj.category === "t2v" || obj.tab === "t2v" || Boolean(obj.dwd_adapter)) {
      group = "t2v";
    }

    const isIdeogram = group === "image" && (obj.image_engine === "ideogram" || /ideogram/i.test(ckLow) || /ideogram/i.test(keyLow));
    const builtinRank = BUILTIN_PRESET_KEY_ORDER.findIndex((b) => b.toLowerCase() === keyLow);

    return {
      key,
      data: obj,
      group,
      isIdeogram,
      isCustom,
      isPinned,
      builtinRank: builtinRank >= 0 ? builtinRank : 999,
    };
  }

  function getPresetSectionTitle(sectionId, isEn) {
    switch (sectionId) {
      case "pinned":
        return isEn ? "📌 Pinned Favorites" : "📌 ปักหมุดที่ใช้บ่อย";
      case "custom":
        return isEn ? "⭐ My Saved Presets" : "⭐ ของฉัน (บันทึกเอง)";
      case "ref2va":
        return isEn ? "🎭 Talking Character Videos (Ref2VA)" : "🎭 วิดีโอตัวละครพูดได้ (ใส่รูปอ้างอิง · Ref2VA)";
      case "t2v":
        return isEn ? "🎬 Text & Keyframe Videos (T2V / FL2VA)" : "🎬 วิดีโอจากข้อความ / ภาพเปิด-ปิด (T2V & FL2VA)";
      case "remake":
        return isEn ? "🔄 Character Swap from Clip (Viggle)" : "🔄 สลับคนในคลิปตามต้นแบบ (Viggle Remake)";
      case "image":
        return isEn ? "🖼️ Crisp Still Photos & Text (Image)" : "🖼️ ภาพนิ่งคมชัด & ตัวหนังสือ (H3-Image & Ideogram)";
      default:
        return isEn ? "Presets" : "รายการ Preset";
    }
  }

  function getPresetBadgeInfo(info, isEn) {
    if (info.isCustom) {
      return { text: isEn ? "My Preset" : "ของฉัน", cls: "cat-mine" };
    }
    if (info.group === "remake") {
      return { text: isEn ? "Swap" : "สลับคน", cls: "cat-remake" };
    }
    if (info.group === "image") {
      return {
        text: info.isIdeogram ? (isEn ? "Text+Photo" : "ภาพ+ตัวหนังสือ") : (isEn ? "Portrait H3" : "ภาพถ่าย H3"),
        cls: "cat-image",
      };
    }
    if (info.group === "t2v") {
      return { text: isEn ? "Text/Keyframe" : "ข้อความ/คีย์เฟรม", cls: "cat-t2v" };
    }
    return { text: isEn ? "Ref2VA" : "ตัวละครพูด", cls: "cat-ref2va" };
  }

  function buildPresetFriendlyMeta(info, isEn) {
    const p = info.data || {};
    const parts = [];
    if (p.aspect) {
      parts.push(p.aspect);
    }
    const rawSz = String(p.size || "");
    const upLow = String(p.native_upscaler || "off").toLowerCase();
    const mWh = rawSz.match(/^(\d+)x(\d+)$/i);
    if (mWh && upLow !== "off" && !upLow.includes("auto")) {
      const factor = upLow.includes("x4") ? 4 : 2;
      const outW = Number(mWh[1]) * factor;
      const outH = Number(mWh[2]) * factor;
      const upTag = upLow.includes("taomate")
        ? "TaoMate 2K"
        : upLow.includes("seedvr")
          ? "SeedVR2 ×2"
          : `Upscale ×${factor}`;
      parts.push(`${outW}×${outH} (${upTag})`);
    } else if (rawSz) {
      parts.push(rawSz.replace(/x/i, "×"));
    }
    if (p.steps) {
      parts.push(`${p.steps} Steps`);
    }
    if (p.dwd_adapter) {
      parts.push("pi-H3 DWD");
    } else if (Array.isArray(p.loras) && p.loras.length > 0) {
      const firstLora = String(p.loras[0]?.file || "").toLowerCase();
      if (firstLora.includes("anyflow")) parts.push("AnyFlow2");
      else if (firstLora.includes("pika")) parts.push("Pika");
    }
    return parts.join(" · ");
  }

  function getGroupedSortedPresetEntries({ filterCat = "all", queryStr = "" } = {}) {
    const isEn = window.TelaI18n?.getLang() === "en";
    const tokens = (queryStr || "")
      .toLowerCase()
      .trim()
      .split(/\s+/)
      .filter(Boolean);

    const allInfos = Object.keys(state.presets || {}).map((k) => classifyPresetEntry(k, state.presets[k]));

    const filtered = allInfos.filter((info) => {
      if (filterCat === "mine") {
        if (!info.isPinned && !info.isCustom) return false;
      } else if (filterCat === "ref2va") {
        if (info.group !== "ref2va" && info.group !== "remake") return false;
      } else if (filterCat === "t2v") {
        if (info.group !== "t2v") return false;
      } else if (filterCat === "image") {
        if (info.group !== "image") return false;
      }

      if (!tokens.length) return true;
      const disp = isEn ? tr(info.key) : info.key;
      const p = info.data || {};
      const loraStr = Array.isArray(p.loras) ? p.loras.map((l) => l.file || "").join(" ") : "";
      const hay = `${info.key} ${disp} ${info.group} ${p.checkpoint || ""} ${loraStr} ${p.aspect || ""} ${p.size || ""} ${p.native_upscaler || ""} ${p.dwd_adapter || ""}`.toLowerCase();
      return tokens.every((tk) => hay.includes(tk));
    });

    const sortWithinGroup = (a, b) => {
      if (a.group === "image" && b.group === "image" && a.isIdeogram !== b.isIdeogram) {
        return a.isIdeogram ? 1 : -1;
      }
      if (a.builtinRank !== b.builtinRank) return a.builtinRank - b.builtinRank;
      return a.key.localeCompare(b.key, "th");
    };

    const sections = [];
    const usedKeys = new Set();

    const pushSection = (secId, list) => {
      if (!list.length) return;
      sections.push({
        id: secId,
        title: getPresetSectionTitle(secId, isEn),
        items: list,
      });
      list.forEach((it) => usedKeys.add(it.key));
    };

    if (filterCat === "all" || filterCat === "mine") {
      const pinnedList = filtered
        .filter((x) => x.isPinned)
        .sort((a, b) => state.pinnedPresets.indexOf(a.key) - state.pinnedPresets.indexOf(b.key));
      pushSection("pinned", pinnedList);

      const customList = filtered.filter((x) => !usedKeys.has(x.key) && x.isCustom).sort(sortWithinGroup);
      pushSection("custom", customList);
    }

    const groupOrder = ["ref2va", "t2v", "remake", "image"];
    for (const g of groupOrder) {
      const gItems = filtered.filter((x) => !usedKeys.has(x.key) && x.group === g).sort(sortWithinGroup);
      pushSection(g, gItems);
    }

    return { sections, tokens, totalCount: allInfos.length, matchedCount: filtered.length };
  }

  function resolvePresetKey(inputVal) {
    const v = (inputVal || "").trim();
    if (!v) return "";
    if (Object.prototype.hasOwnProperty.call(state.presets, v)) return v;
    if (Object.prototype.hasOwnProperty.call(presetDisplayToKey, v)) return presetDisplayToKey[v];
    return v;
  }

  function refreshPresetUI() {
    state.presets = sanitizePresetsCatalogMap(state.presets);
    const names = Object.keys(state.presets);
    const isEn = window.TelaI18n?.getLang() === "en";
    $("#preset-count").textContent = String(names.length);
    presetDisplayToKey = {};
    names.forEach((n) => {
      const disp = isEn ? tr(n) : n;
      presetDisplayToKey[disp] = n;
    });
    const inp = $("#preset-input");
    if (inp && inp.value.trim()) {
      const origKey = resolvePresetKey(inp.value);
      if (state.presets[origKey]) {
        inp.value = isEn ? tr(origKey) : origKey;
      }
    }
    if (isPresetPickerOpen()) {
      renderPresetPickerOptions(presetPickerSearch?.value || "");
    }
    const mgrDlg = $("#preset-manager-dialog");
    if (mgrDlg?.open) {
      renderPresetManagerList($("#preset-mgr-search")?.value || "");
    }
  }

  $("#steps-input")?.addEventListener("input", () => {
    state.activeKnots = "";
  });

  async function loadPresetsCatalog() {
    try {
      const pRes = await fetch("/api/presets", { cache: "no-store" });
      const pData = await pRes.json();
      if (pData && pData.presets) {
        state.presets = pData.presets;
        refreshPresetUI();
      }
    } catch {}
  }

  function resolveInstalledLoraRowsForPreset(rawRows) {
    if (!Array.isArray(rawRows) || !rawRows.length) return [];
    const cat = state.lorasCatalog || [];
    if (!cat.length) return rawRows.map((x) => ({ ...x }));

    const findExactOrBase = (fileStr) => {
      const f = String(fileStr || "").trim();
      if (!f) return null;
      const fLow = f.toLowerCase();
      const baseLow = fLow.split(/[\\/]/).pop();
      return (
        cat.find((c) => c.value === f || c.name === f) ||
        cat.find((c) => (c.value || "").toLowerCase() === fLow || (c.name || "").toLowerCase() === baseLow) ||
        null
      );
    };

    const resolved = [];
    for (const row of rawRows) {
      if (!row || !row.file) continue;
      const hit = findExactOrBase(row.file);
      if (hit) {
        resolved.push({ ...row, file: hit.value });
        continue;
      }
      const low = String(row.file).toLowerCase();
      let alias = null;
      if (low.includes("pika") && low.includes("ref2va")) {
        alias =
          cat.find((c) => {
            const n = (c.name || "").toLowerCase();
            return n.includes("pika") && n.includes("ref2va") && !n.includes("lite");
          }) ||
          cat.find((c) => (c.name || "").toLowerCase().includes("pika") && (c.name || "").toLowerCase().includes("ref2va"));
      } else if (low.includes("anyflow") && low.includes("ref2va")) {
        alias = cat.find((c) => {
          const n = (c.name || "").toLowerCase();
          return n.includes("anyflow") && n.includes("ref2va");
        });
      } else if (low.includes("anyflow") && (low.includes("t2va") || low.includes("fl2v"))) {
        alias = cat.find((c) => {
          const n = (c.name || "").toLowerCase();
          return n.includes("anyflow") && (n.includes("t2va") || n.includes("fl2v"));
        });
      }
      if (alias) {
        resolved.push({ ...row, file: alias.value });
      }
    }
    return resolved;
  }

  function presetRequiresPro(p) {
    if (!p || typeof p !== "object") return false;
    return Boolean(
      (Number(p.duration_s) || 0) > 15 ||
        p.storyboard_enabled ||
        p.remake_mode ||
        /viggle/i.test(p.checkpoint || "") ||
        p.inpaint_enabled ||
        p.facefix ||
        (p.video_tool_mode && p.video_tool_mode !== "off")
    );
  }

  function applyPreset(name) {
    const p = state.presets[name];
    if (!p) return;
    if (!state.proUnlocked && presetRequiresPro(p)) {
      requireProFeature(`Preset "${name}"`, `Preset "${name}"`, () => {
        if ($("#preset-input")) $("#preset-input").value = name;
        applyPreset(name);
      });
      return;
    }
    hideCheckpointSyncBanner();
    state.activeKnots = typeof p.knots === "string" ? p.knots : "";
    if (p.image_engine) {
      state.imageEngine = p.image_engine === "ideogram" ? "ideogram" : "h3";
    } else if (p.tab === "image") {
      state.imageEngine = /ideogram/i.test(p.checkpoint || "") ? "ideogram" : "h3";
    }
    if (p.tab) setTab(p.tab, false);
    syncImageEngineBoxes();
    if (p.checkpoint) {
      if (state.checkpoints.some((c) => c.name === p.checkpoint)) {
        $("#checkpoint-select").value = p.checkpoint;
      } else {
        const wantTab = p.tab || state.tab;
        const wantsIdeogram = wantTab === "image" && (state.imageEngine === "ideogram" || /ideogram/i.test(p.checkpoint));
        const wantsViggle = Boolean(p.remake_mode) || /viggle/i.test(p.checkpoint || "");
        const wantsInt8 = Boolean(p.dwd_adapter) || p.quant_preset === "int8";
        const fallbackCkpt =
          (wantsViggle && findViggleCheckpoint()) ||
          (wantsIdeogram && findIdeogramCheckpoint()) ||
          (wantTab === "image" && !wantsIdeogram && findH3ImageCheckpoint()) ||
          (!wantsIdeogram && wantsInt8 && state.checkpoints.find((c) => /fl2va/i.test(c.name) && /int8/i.test(c.name))) ||
          (!wantsIdeogram && wantsInt8 && state.checkpoints.find((c) => /int8/i.test(c.name) && !/image|ideogram/i.test(c.name))) ||
          (wantTab === "t2v" && state.checkpoints.find((c) => /fl2va.*nvfp4|hybrid.*fl2va.*nvfp4/i.test(c.name))) ||
          (wantTab === "t2v" && state.checkpoints.find((c) => /fl2va|hybrid/i.test(c.name))) ||
          (!wantsIdeogram && state.checkpoints.find((c) => c.name.toLowerCase().includes("singularity_ref2va"))) ||
          (!wantsIdeogram && state.checkpoints.find((c) => c.name.toLowerCase().includes("ref2va"))) ||
          (!wantsIdeogram && state.checkpoints[0]);
        if (fallbackCkpt) $("#checkpoint-select").value = fallbackCkpt.name;
      }
    }
    $("#quant-select").value = p.quant_preset || "auto";
    state.loraRows = resolveInstalledLoraRowsForPreset(p.loras);
    state.refmodRows = Array.isArray(p.refmods) ? p.refmods.map((x) => ({ ...x })) : [];
    renderLoraRows();
    renderRefmodRows();
    const rmCard = $("#card-refmod");
    if (rmCard && "open" in rmCard) {
      rmCard.open = state.refmodRows.some((r) => r.name && r.name.trim());
    }
    updateCheckpointBadges();

    if (p.aspect) {
      state.aspect = normalizeAspect(p.aspect);
      syncAspectButtons(state.aspect);
      populateResolutionSelect(true);
    }
    if (p.size) {
      applySizeValueToResolutionControls(p.size);
    }
    setRenderStages(1);
    if (p.duration_s) setDuration(Number(p.duration_s));
    if (p.audio_mode) $("#audio-mode-select").value = p.audio_mode;
    if (typeof p.spark === "boolean") setSpark(p.spark);
    if ($("#ref-cache-select")) $("#ref-cache-select").value = p.ref_cache || "off";
    let matchedDwd = "";
    if ($("#dwd-adapter-select")) {
      matchedDwd = matchDwdAdapterValue(p.dwd_adapter || "");
      $("#dwd-adapter-select").value = matchedDwd;
    }
    if (p.dwd_adapter && !matchedDwd) {
      applySmartLoraPairingForCheckpoint({ silent: true });
    } else {
      if (p.sampler && $("#sampler-select")) {
        const sel = $("#sampler-select");
        sel.value = [...sel.options].some((o) => o.value === p.sampler) ? p.sampler : "euler";
      }
      if (p.steps != null) $("#steps-input").value = String(p.steps);
      if (p.shift) $("#shift-input").value = p.shift;
      if (p.cfg != null) $("#cfg-input").value = String(p.cfg);
    }
    if (p.crf != null && $("#crf-input")) $("#crf-input").value = String(p.crf);
    if (p.pix_fmt && $("#pix-fmt-select")) $("#pix-fmt-select").value = p.pix_fmt;
    if ($("#cuda-graph-select")) $("#cuda-graph-select").value = p.cuda_graph || "off";
    if (p.seed != null) {
      if (Number(p.seed) < 0) {
        if (!state.seedLocked && $("#seed-input")) $("#seed-input").value = "-1";
      } else {
        $("#seed-input").value = String(p.seed);
      }
    }
    if ($("#vram-select")) {
      const sysLim = state.systemSettings.vram_limit || "auto";
      $("#vram-select").value = p.vram_budget && p.vram_budget !== "auto" ? p.vram_budget : sysLim;
    }
    if ($("#ram-budget-select")) $("#ram-budget-select").value = p.ram_budget || "auto";
    if ($("#swiglu-quant-select")) $("#swiglu-quant-select").value = p.swiglu_quant || "auto";
    state.autoSwitchedUpscalerFromVideo = "";
    populateNativeUpscalerSelect();
    let targetPresetUp = p.native_upscaler || "off";
    if (/^seedvr2/i.test(targetPresetUp)) {
      const bestSeed = pickBestIdeogramUpscaler();
      if (bestSeed === "off") {
        targetPresetUp = "off";
        if (p.size === "736x1312") applySizeValueToResolutionControls("864x1536");
        else if (p.size === "1312x736") applySizeValueToResolutionControls("1536x864");
      } else if (targetPresetUp.toLowerCase() === "seedvr2:x2" && bestSeed !== "seedvr2:x2") {
        targetPresetUp = bestSeed;
      }
    } else if (/^taomate/i.test(targetPresetUp)) {
      const ups = state.upscalers || [];
      const hasTaomate =
        Boolean(state.hasTaomate2k) || ups.some((u) => /taomate|latent_upscaler/i.test(u.family || u.name || ""));
      if (!hasTaomate) {
        const hasRelayX2 = ups.some((u) => {
          const low = (u.family || u.name || "").toLowerCase();
          return low.includes("relay") && !low.includes("x4");
        });
        targetPresetUp = hasRelayX2 ? "relayvsr:x2" : "off";
      }
    }
    if ($("#native-upscaler-select")) $("#native-upscaler-select").value = targetPresetUp;
    if ($("#audio-lock-range-input")) $("#audio-lock-range-input").value = p.audio_lock_range || "";
    syncAudioLockVisibility();
    if ($("#window-select")) $("#window-select").value = p.window_blend || "auto";

    if ($("#chk-seamless-loop")) $("#chk-seamless-loop").checked = Boolean(p.seamless_loop);
    if ($("#chk-remake-mode")) $("#chk-remake-mode").checked = Boolean(p.remake_mode);
    if ($("#pins-input")) $("#pins-input").value = p.pins || "";
    if ($("#keyframe-until-input") && p.keyframe_until != null) {
      $("#keyframe-until-input").value = String(p.keyframe_until);
    }
    const cardVig = $("#card-viggle");
    if (cardVig && "open" in cardVig && (p.remake_mode || (p.pins && p.pins.trim()))) {
      cardVig.open = true;
    }
    if ($("#chk-inpaint-enabled")) $("#chk-inpaint-enabled").checked = Boolean(p.inpaint_enabled);
    if ($("#chk-facefix")) $("#chk-facefix").checked = Boolean(p.facefix);
    syncImageEngineBoxes();
    if ($("#chk-ideogram-snapback") && typeof p.snapback === "boolean") {
      $("#chk-ideogram-snapback").checked = p.snapback;
    }
    if ($("#step-cache-select")) $("#step-cache-select").value = p.step_cache || "off";
    if ($("#spectral-select")) $("#spectral-select").value = p.spectral || "off";
    if ($("#video-codec-select")) $("#video-codec-select").value = p.video_codec || "libx264";
    if ($("#vae-video-dec-select")) $("#vae-video-dec-select").value = p.vae_video_dec || "auto";
    if ($("#text-quant-select")) $("#text-quant-select").value = p.text_quant || "auto";
    if ($("#guidance-select")) $("#guidance-select").value = p.guidance || "";
    if ($("#slg-input")) $("#slg-input").value = p.slg || "";
    if ($("#video-tool-mode-select")) $("#video-tool-mode-select").value = p.video_tool_mode || "off";
    if ($("#extend-anchor-input") && p.extend_anchor_frames != null) {
      $("#extend-anchor-input").value = String(p.extend_anchor_frames);
    }
    if ($("#chk-extend-inherit-size") && typeof p.extend_inherit_size === "boolean") {
      $("#chk-extend-inherit-size").checked = p.extend_inherit_size;
    }
    if ($("#chk-extend-soft")) $("#chk-extend-soft").checked = Boolean(p.extend_soft);
    if ($("#chk-extend-no-audio")) $("#chk-extend-no-audio").checked = Boolean(p.extend_no_audio);
    setStoryboardEnabled(Boolean(p.storyboard_enabled));
    updateInpaintAndVigglePills();

    if (typeof p.prompt === "string" && p.prompt.trim()) {
      $("#prompt-textarea").value = p.prompt;
    }
  }

  function syncAudioLockVisibility() {
    const wrap = $("#audio-lock-range-wrap");
    const sel = $("#audio-mode-select");
    if (!wrap || !sel) return;
    wrap.hidden = sel.value !== "forced" || state.tab === "image";
  }

  $("#audio-mode-select")?.addEventListener("change", syncAudioLockVisibility);

  function collectCurrentPresetData() {
    return {
      tab: state.tab,
      checkpoint: $("#checkpoint-select").value,
      quant_preset: $("#quant-select").value,
      loras: state.loraRows.filter((r) => r.file && r.file.trim()),
      refmods: state.refmodRows.filter((r) => r.name && r.name.trim()),
      aspect: state.aspect,
      render_stages: 1,
      native_upscaler: $("#native-upscaler-select")?.value || "off",
      size: $("#size-input").value.trim(),
      duration_s: state.durationS,
      audio_mode: $("#audio-mode-select").value,
      audio_lock_range: ($("#audio-lock-range-input")?.value || "").trim(),
      spark: state.spark,
      ref_cache: $("#ref-cache-select")?.value || "auto",
      dwd_adapter: $("#dwd-adapter-select")?.value || "",
      sampler: $("#sampler-select").value,
      steps: Number($("#steps-input").value) || 6,
      knots: state.activeKnots || "",
      shift: $("#shift-input").value.trim(),
      cfg: Number($("#cfg-input").value) || 1.0,
      crf: Number($("#crf-input")?.value ?? 16),
      pix_fmt: $("#pix-fmt-select")?.value || "yuv420p",
      cuda_graph: $("#cuda-graph-select")?.value || "off",
      swiglu_quant: $("#swiglu-quant-select")?.value || "auto",
      seed: Number($("#seed-input").value),
      vram_budget: $("#vram-select").value,
      ram_budget: $("#ram-budget-select")?.value || "auto",
      window_blend: $("#window-select").value,
      prompt: $("#prompt-textarea").value,
      seamless_loop: Boolean($("#chk-seamless-loop")?.checked),
      remake_mode: Boolean($("#chk-remake-mode")?.checked),
      pins: ($("#pins-input")?.value || "").trim(),
      keyframe_until: Number($("#keyframe-until-input")?.value ?? 0.9),
      inpaint_enabled: Boolean($("#chk-inpaint-enabled")?.checked),
      facefix: Boolean($("#chk-facefix")?.checked),
      keep_canvas_audio: Boolean($("#chk-keep-canvas-audio")?.checked),
      denoise: Number($("#inpaint-denoise-input")?.value ?? 0.85),
      mask_feather: Number($("#mask-feather-input")?.value ?? 12),
      mask_grow: Number($("#mask-grow-input")?.value ?? 8),
      mask_invert: Boolean($("#chk-mask-invert")?.checked),
      image_engine: state.imageEngine,
      snapback: $("#chk-ideogram-snapback")?.checked !== false,
      step_cache: $("#step-cache-select")?.value || "off",
      spectral: $("#spectral-select")?.value || "off",
      live_preview: Boolean(state.livePreview),
      video_codec: $("#video-codec-select")?.value || "libx264",
      vae_video_dec: $("#vae-video-dec-select")?.value || "auto",
      text_quant: $("#text-quant-select")?.value || "auto",
      guidance: ($("#guidance-select")?.value || "").trim(),
      slg: ($("#slg-input")?.value || "").trim(),
      video_tool_mode: state.tab === "image" ? "off" : ($("#video-tool-mode-select")?.value || "off"),
      extend_anchor_frames: Number($("#extend-anchor-input")?.value) || 0,
      extend_inherit_size: $("#chk-extend-inherit-size")?.checked !== false,
      extend_soft: Boolean($("#chk-extend-soft")?.checked),
      extend_no_audio: Boolean($("#chk-extend-no-audio")?.checked),
      storyboard_enabled: state.storyboardEnabled,
      shots: state.shots.map((s) => ({ ...s })),
    };
  }

  const presetPickerPopover = $("#preset-picker-popover");
  const presetComboWrap = $("#preset-combobox-wrap");
  const presetToggleBtn = $("#btn-toggle-preset-popover");
  const presetPickerSearch = $("#preset-picker-search");
  const presetPickerOptions = $("#preset-picker-options");
  const presetPickerMatchCount = $("#preset-picker-match-count");

  let flatFilteredPresets = [];
  let highlightedPresetIdx = 0;
  let suppressPresetReopenUntil = 0;

  function isPresetPickerOpen() {
    if (!presetPickerPopover) return false;
    return hasNativePopover
      ? presetPickerPopover.matches(":popover-open")
      : presetPickerPopover.classList.contains("is-manual-open");
  }

  function closePresetPicker() {
    if (!presetPickerPopover) return;
    if (hasNativePopover) {
      if (presetPickerPopover.matches(":popover-open")) {
        presetPickerPopover.hidePopover();
      }
    } else {
      presetPickerPopover.classList.remove("is-manual-open");
      presetPickerPopover.hidden = true;
    }
    presetToggleBtn?.setAttribute("aria-expanded", "false");
  }

  function selectPresetFromPicker(key) {
    suppressPresetReopenUntil = performance.now() + 260;
    const isEn = window.TelaI18n?.getLang() === "en";
    if ($("#preset-input")) {
      $("#preset-input").value = isEn ? tr(key) : key;
    }
    closePresetPicker();
    applyPreset(key);
    scheduleSaveWorkspacePreferences();
  }

  function syncPresetCategoryPillUI() {
    $$("#preset-cat-pills .preset-cat-pill").forEach((btn) => {
      const active = (btn.dataset.presetCat || "all") === state.activePresetCat;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-pressed", active ? "true" : "false");
    });
    $$("#preset-mgr-cat-pills .preset-cat-pill").forEach((btn) => {
      const active = (btn.dataset.presetMgrCat || "all") === state.activePresetMgrCat;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-pressed", active ? "true" : "false");
    });
  }

  function renderPresetPickerOptions(queryStr = "") {
    if (!presetPickerOptions) return;
    const isEn = window.TelaI18n?.getLang() === "en";
    const curSelectedKey = resolvePresetKey($("#preset-input")?.value || "");
    const { sections, tokens, totalCount, matchedCount } = getGroupedSortedPresetEntries({
      filterCat: state.activePresetCat,
      queryStr,
    });

    if (presetPickerMatchCount) {
      presetPickerMatchCount.textContent =
        tokens.length || state.activePresetCat !== "all"
          ? `${matchedCount}/${totalCount}`
          : `${totalCount}`;
    }

    presetPickerOptions.innerHTML = "";
    flatFilteredPresets = [];

    if (sections.length === 0) {
      const empty = document.createElement("div");
      empty.className = "lora-picker-empty";
      if (state.activePresetCat === "mine" && !tokens.length) {
        empty.textContent = isEn
          ? "No pinned or custom presets yet — click ☆ next to any preset to pin it here, or type a new name and click 💾 Save."
          : "ยังไม่มีรายการที่ปักหมุดหรือสร้างเอง — กดดาว ☆ ท้ายรายการที่ใช้บ่อยเพื่อปักหมุดไว้ที่นี่ หรือพิมพ์ชื่อใหม่แล้วกด 💾 เซฟ ได้เลยครับ";
      } else {
        empty.textContent = isEn
          ? `No presets match "${queryStr.trim()}"`
          : `ไม่พบ Preset ที่ตรงกับ "${queryStr.trim()}"`;
      }
      presetPickerOptions.appendChild(empty);
      highlightedPresetIdx = -1;
      return;
    }

    sections.forEach((sec) => {
      const hdr = document.createElement("div");
      hdr.className = "preset-group-header";
      const titleSpan = document.createElement("span");
      titleSpan.textContent = sec.title;
      const cntSpan = document.createElement("span");
      cntSpan.className = "mono";
      cntSpan.textContent = `${sec.items.length}`;
      hdr.append(titleSpan, cntSpan);
      presetPickerOptions.appendChild(hdr);

      sec.items.forEach((info) => {
        const flatIdx = flatFilteredPresets.length;
        const dispName = isEn ? tr(info.key) : info.key;
        const badge = getPresetBadgeInfo(info, isEn);
        const metaTxt = buildPresetFriendlyMeta(info, isEn);

        const row = document.createElement("div");
        row.className = "preset-option-row" + (info.key === curSelectedKey ? " is-selected" : "");

        const mainBtn = document.createElement("button");
        mainBtn.type = "button";
        mainBtn.className = "preset-option-main";
        mainBtn.title = `${dispName}\n${metaTxt}`;

        const topRow = document.createElement("div");
        topRow.className = "preset-option-top";

        const titleEl = document.createElement("span");
        titleEl.className = "preset-option-title";
        appendHighlightedText(titleEl, dispName, tokens);

        const badgeEl = document.createElement("span");
        badgeEl.className = `preset-mode-badge ${badge.cls}`;
        badgeEl.textContent = badge.text;

        topRow.append(titleEl, badgeEl);

        const subRow = document.createElement("div");
        subRow.className = "preset-option-sub mono";
        subRow.textContent = metaTxt;

        mainBtn.append(topRow, subRow);
        mainBtn.addEventListener("click", () => selectPresetFromPicker(info.key));

        const pinBtn = document.createElement("button");
        pinBtn.type = "button";
        pinBtn.className = "preset-pin-btn" + (info.isPinned ? " is-pinned" : "");
        pinBtn.textContent = info.isPinned ? "★" : "☆";
        pinBtn.title = info.isPinned
          ? isEn
            ? "Unpin from favorites"
            : "เลิกปักหมุดรายการนี้"
          : isEn
            ? "Pin to top of preset list"
            : "ปักหมุดไว้บนสุดของรายการ";
        pinBtn.setAttribute("aria-label", pinBtn.title);
        pinBtn.addEventListener("click", (ev) => {
          ev.preventDefault();
          ev.stopPropagation();
          togglePresetPin(info.key);
        });

        row.append(mainBtn, pinBtn);
        presetPickerOptions.appendChild(row);
        flatFilteredPresets.push({ key: info.key, rowEl: row });
      });
    });

    if (!tokens.length) {
      const selIdx = flatFilteredPresets.findIndex((x) => x.key === curSelectedKey);
      highlightedPresetIdx = selIdx >= 0 ? selIdx : 0;
    } else {
      highlightedPresetIdx = Math.min(Math.max(0, highlightedPresetIdx), flatFilteredPresets.length - 1);
    }
    flatFilteredPresets.forEach((item, idx) => {
      item.rowEl.classList.toggle("is-highlighted", idx === highlightedPresetIdx);
    });
    flatFilteredPresets[highlightedPresetIdx]?.rowEl?.scrollIntoView({ block: "nearest" });
  }

  function movePresetHighlight(delta) {
    if (!flatFilteredPresets.length) return;
    highlightedPresetIdx = (highlightedPresetIdx + delta + flatFilteredPresets.length) % flatFilteredPresets.length;
    flatFilteredPresets.forEach((item, idx) => {
      item.rowEl.classList.toggle("is-highlighted", idx === highlightedPresetIdx);
    });
    flatFilteredPresets[highlightedPresetIdx]?.rowEl?.scrollIntoView({ block: "nearest" });
  }

  function openPresetPicker({ focusSearch = true } = {}) {
    if (!presetPickerPopover || !presetComboWrap) return;
    if (performance.now() < suppressPresetReopenUntil) return;

    const rect = presetComboWrap.getBoundingClientRect();
    const popW = Math.min(540, window.innerWidth - 24);
    const estH = 390;
    let left = Math.max(12, Math.min(rect.left, window.innerWidth - popW - 12));
    let top = rect.bottom + 5;
    if (top + estH > window.innerHeight - 10 && rect.top > estH) {
      top = Math.max(10, rect.top - estH - 5);
    }
    presetPickerPopover.style.setProperty("--picker-left", `${Math.round(left)}px`);
    presetPickerPopover.style.setProperty("--picker-top", `${Math.round(top)}px`);

    if (presetPickerSearch) presetPickerSearch.value = "";
    syncPresetCategoryPillUI();
    renderPresetPickerOptions("");

    if (!isPresetPickerOpen()) {
      if (hasNativePopover) {
        try {
          presetPickerPopover.showPopover({ source: presetComboWrap });
        } catch {
          presetPickerPopover.showPopover();
        }
      } else {
        presetPickerPopover.hidden = false;
        presetPickerPopover.classList.add("is-manual-open");
      }
    }
    presetToggleBtn?.setAttribute("aria-expanded", "true");
    if (focusSearch) {
      requestAnimationFrame(() => {
        presetPickerSearch?.focus();
      });
    }
  }

  let wasPresetOpenOnToggleDown = false;

  if (presetPickerPopover && hasNativePopover) {
    presetPickerPopover.addEventListener("toggle", (ev) => {
      const openNow = ev.newState === "open";
      presetToggleBtn?.setAttribute("aria-expanded", openNow ? "true" : "false");
    });
  } else if (presetPickerPopover && !hasNativePopover) {
    presetPickerPopover.hidden = true;
    document.addEventListener("pointerdown", (e) => {
      if (
        presetPickerPopover.classList.contains("is-manual-open") &&
        !presetPickerPopover.contains(e.target) &&
        !presetComboWrap?.contains(e.target)
      ) {
        closePresetPicker();
      }
    });
  }

  presetToggleBtn?.addEventListener("pointerdown", () => {
    wasPresetOpenOnToggleDown = isPresetPickerOpen();
  });

  presetToggleBtn?.addEventListener("click", (ev) => {
    ev.preventDefault();
    if (wasPresetOpenOnToggleDown || isPresetPickerOpen()) {
      closePresetPicker();
    } else {
      openPresetPicker({ focusSearch: true });
    }
    wasPresetOpenOnToggleDown = false;
  });

  let wasPresetOpenOnInputDown = false;
  $("#preset-input")?.addEventListener("pointerdown", () => {
    wasPresetOpenOnInputDown = isPresetPickerOpen();
  });

  $("#preset-input")?.addEventListener("click", () => {
    if (!wasPresetOpenOnInputDown && !isPresetPickerOpen()) {
      openPresetPicker({ focusSearch: false });
    }
    wasPresetOpenOnInputDown = false;
  });

  $("#preset-input")?.addEventListener("input", (e) => {
    const val = e.target.value || "";
    suppressPresetReopenUntil = 0;
    if (!isPresetPickerOpen()) {
      openPresetPicker({ focusSearch: false });
    }
    if (presetPickerSearch) presetPickerSearch.value = val;
    renderPresetPickerOptions(val);
  });

  $("#preset-input")?.addEventListener("keydown", (ev) => {
    if (ev.isComposing) return;
    if (ev.key === "ArrowDown") {
      ev.preventDefault();
      if (!isPresetPickerOpen()) openPresetPicker({ focusSearch: false });
      else movePresetHighlight(1);
    } else if (ev.key === "ArrowUp") {
      ev.preventDefault();
      if (!isPresetPickerOpen()) openPresetPicker({ focusSearch: false });
      else movePresetHighlight(-1);
    } else if (ev.key === "Enter") {
      const exactKey = resolvePresetKey($("#preset-input").value);
      if (state.presets[exactKey]) {
        ev.preventDefault();
        selectPresetFromPicker(exactKey);
      } else if (isPresetPickerOpen() && flatFilteredPresets[highlightedPresetIdx] && !$("#preset-input").value.trim()) {
        ev.preventDefault();
        selectPresetFromPicker(flatFilteredPresets[highlightedPresetIdx].key);
      }
    } else if (ev.key === "Escape" && isPresetPickerOpen()) {
      ev.preventDefault();
      closePresetPicker();
    }
  });

  presetPickerSearch?.addEventListener("input", (e) => {
    highlightedPresetIdx = 0;
    renderPresetPickerOptions(e.target.value || "");
  });

  presetPickerSearch?.addEventListener("keydown", (ev) => {
    if (ev.isComposing) return;
    if (ev.key === "ArrowDown") {
      ev.preventDefault();
      movePresetHighlight(1);
    } else if (ev.key === "ArrowUp") {
      ev.preventDefault();
      movePresetHighlight(-1);
    } else if (ev.key === "Enter") {
      if (flatFilteredPresets[highlightedPresetIdx]) {
        ev.preventDefault();
        selectPresetFromPicker(flatFilteredPresets[highlightedPresetIdx].key);
      }
    } else if (ev.key === "Escape") {
      ev.preventDefault();
      closePresetPicker();
      $("#preset-input")?.focus();
    }
  });

  $$("#preset-cat-pills .preset-cat-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.activePresetCat = btn.dataset.presetCat || "all";
      syncPresetCategoryPillUI();
      renderPresetPickerOptions(presetPickerSearch?.value || "");
    });
  });

  $$("#preset-mgr-cat-pills .preset-cat-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.activePresetMgrCat = btn.dataset.presetMgrCat || "all";
      syncPresetCategoryPillUI();
      renderPresetManagerList($("#preset-mgr-search")?.value || "");
    });
  });

  $("#preset-input").addEventListener("change", () => {
    const key = resolvePresetKey($("#preset-input").value);
    if (state.presets[key]) applyPreset(key);
  });

  $("#btn-clear-preset").addEventListener("click", () => {
    $("#preset-input").value = "";
    if (presetPickerSearch) presetPickerSearch.value = "";
    if (isPresetPickerOpen()) renderPresetPickerOptions("");
    $("#preset-input").focus();
  });

  $("#btn-save-preset").addEventListener("click", async () => {
    const rawTyped = $("#preset-input").value.trim();
    const name = resolvePresetKey(rawTyped);
    if (!name) {
      alert("กรุณาพิมพ์ชื่อ Preset ก่อนกดเซฟครับ");
      $("#preset-input").focus();
      return;
    }
    closePresetPicker();
    const presetData = collectCurrentPresetData();
    delete presetData.prompt;
    delete presetData.shots;
    if (presetData.dwd_adapter) {
      presetData.dwd_adapter = presetData.dwd_adapter.split(/[\\/]/).pop();
    }
    if (!state.seedLocked) {
      presetData.seed = -1;
    }
    const res = await fetch("/api/presets", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, data: presetData }),
    });
    const d = await res.json();
    if (d.ok) {
      state.presets = d.presets;
      refreshPresetUI();
      appendLogLine(`⭐ บันทึก Preset "${name}" เรียบร้อยแล้ว`);
    }
  });

  async function deletePresetByName(name) {
    if (!name || !state.presets[name]) return false;
    if (!confirm(tr(`ต้องการลบ Preset "${name}" หรือไม่?`))) return false;
    const res = await fetch("/api/presets/delete", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name }),
    });
    const d = await res.json();
    if (d.ok) {
      state.presets = d.presets;
      const pinIdx = state.pinnedPresets.indexOf(name);
      if (pinIdx >= 0) {
        state.pinnedPresets.splice(pinIdx, 1);
        savePinnedPresetsToStorage();
      }
      const curSelected = resolvePresetKey($("#preset-input")?.value || "");
      if (curSelected === name && $("#preset-input")) {
        $("#preset-input").value = "";
      }
      refreshPresetUI();
      scheduleSaveWorkspacePreferences();
      appendLogLine(`🗑️ ลบ Preset "${name}" แล้ว (จดจำการลบไว้แล้ว ระบบจะไม่โหลดกลับมาอีกเมื่ออัปเดต)`);
      return true;
    }
    return false;
  }

  async function renamePresetByName(oldName, rawNewName) {
    const newName = (rawNewName || "").trim();
    if (!oldName || !state.presets[oldName]) return { ok: false };
    if (!newName) {
      alert(tr("กรุณาพิมพ์ชื่อ Preset ใหม่ก่อนกดบันทึกครับ"));
      return { ok: false };
    }
    if (newName === oldName) {
      return { ok: true, unchanged: true };
    }
    try {
      const res = await fetch("/api/presets/rename", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ old_name: oldName, new_name: newName }),
      });
      if (res.status === 404) {
        // Fallback if running an older un-restarted server process without /api/presets/rename
        const entryCopy = { ...state.presets[oldName] };
        delete entryCopy._upstream_file;
        delete entryCopy._builtin;
        const saveRes = await fetch("/api/presets", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ name: newName, data: entryCopy }),
        });
        const saveData = await saveRes.json();
        if (!saveData.ok) {
          alert(tr(saveData.error || "เปลี่ยนชื่อ Preset ไม่สำเร็จ"));
          return { ok: false };
        }
        const delRes = await fetch("/api/presets/delete", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ name: oldName }),
        });
        const delData = await delRes.json();
        state.presets = delData.presets || saveData.presets;
      } else {
        const d = await res.json();
        if (!d.ok) {
          alert(tr(d.error || "เปลี่ยนชื่อ Preset ไม่สำเร็จ"));
          return { ok: false };
        }
        state.presets = d.presets;
      }
      const pinIdx = state.pinnedPresets.indexOf(oldName);
      if (pinIdx >= 0) {
        state.pinnedPresets[pinIdx] = newName;
        savePinnedPresetsToStorage();
      }
      const curSelected = resolvePresetKey($("#preset-input")?.value || "");
      if (curSelected === oldName && $("#preset-input")) {
        const isEn = window.TelaI18n?.getLang() === "en";
        $("#preset-input").value = isEn ? tr(newName) : newName;
      }
      refreshPresetUI();
      scheduleSaveWorkspacePreferences();
      appendLogLine(`✎ เปลี่ยนชื่อ Preset "${oldName}" เป็น "${newName}" เรียบร้อยแล้ว`);
      return { ok: true };
    } catch (err) {
      alert(tr("เชื่อมต่อเซิร์ฟเวอร์ไม่สำเร็จ: ") + err.message);
      return { ok: false };
    }
  }

  let editingPresetKey = "";

  function renderPresetManagerList(filterText = "") {
    const listEl = $("#preset-mgr-list");
    const badgeEl = $("#preset-mgr-badge");
    if (!listEl) return;
    const isEn = window.TelaI18n?.getLang() === "en";
    const curSelected = resolvePresetKey($("#preset-input")?.value || "");
    const { sections, totalCount, matchedCount } = getGroupedSortedPresetEntries({
      filterCat: state.activePresetMgrCat,
      queryStr: filterText,
    });

    if (badgeEl) {
      badgeEl.textContent =
        filterText.trim() || state.activePresetMgrCat !== "all"
          ? `${matchedCount}/${totalCount}`
          : `${totalCount}`;
    }

    listEl.innerHTML = "";
    if (sections.length === 0) {
      const empty = document.createElement("div");
      empty.className = "preset-mgr-empty";
      empty.textContent =
        state.activePresetMgrCat === "mine" && !filterText.trim()
          ? isEn
            ? "No pinned or custom presets yet — click ☆ next to any preset to pin it here."
            : "ยังไม่มีรายการปักหมุดหรือสร้างเอง — กดดาว ☆ ท้ายรายการที่ใช้บ่อยเพื่อปักหมุดไว้ที่นี่ได้ครับ"
          : totalCount === 0
            ? isEn
              ? "No saved presets yet."
              : "ยังไม่มีรายการ Preset ที่บันทึกไว้"
            : isEn
              ? "No presets match your search."
              : "ไม่พบ Preset ที่ตรงกับคำค้นหา";
      listEl.appendChild(empty);
      return;
    }

    sections.forEach((sec) => {
      const hdr = document.createElement("div");
      hdr.className = "preset-group-header";
      const titleSpan = document.createElement("span");
      titleSpan.textContent = sec.title;
      const cntSpan = document.createElement("span");
      cntSpan.className = "mono";
      cntSpan.textContent = `${sec.items.length}`;
      hdr.append(titleSpan, cntSpan);
      listEl.appendChild(hdr);

      sec.items.forEach((info) => {
        const key = info.key;
        const dispName = isEn ? tr(key) : key;
        const badge = getPresetBadgeInfo(info, isEn);
        const row = document.createElement("div");
        row.className = "preset-mgr-row" + (curSelected === key ? " is-active-preset" : "");
        row.setAttribute("role", "listitem");

        if (editingPresetKey === key) {
          const form = document.createElement("div");
          form.className = "preset-mgr-edit-form";

          const inp = document.createElement("input");
          inp.type = "text";
          inp.value = key;
          inp.setAttribute("aria-label", isEn ? "New preset name" : "ชื่อ Preset ใหม่");

          const saveBtn = document.createElement("button");
          saveBtn.type = "button";
          saveBtn.className = "btn-emerald";
          saveBtn.textContent = isEn ? "💾 Save" : "💾 บันทึก";

          const cancelBtn = document.createElement("button");
          cancelBtn.type = "button";
          cancelBtn.className = "mini-btn";
          cancelBtn.textContent = isEn ? "Cancel" : "ยกเลิก";

          const commitRename = async () => {
            saveBtn.disabled = true;
            const out = await renamePresetByName(key, inp.value);
            saveBtn.disabled = false;
            if (out.ok) {
              editingPresetKey = "";
              renderPresetManagerList($("#preset-mgr-search")?.value || "");
            } else {
              inp.focus();
            }
          };

          saveBtn.addEventListener("click", commitRename);
          cancelBtn.addEventListener("click", () => {
            editingPresetKey = "";
            renderPresetManagerList($("#preset-mgr-search")?.value || "");
          });
          inp.addEventListener("keydown", (ev) => {
            if (ev.key === "Enter") {
              ev.preventDefault();
              commitRename();
            } else if (ev.key === "Escape") {
              ev.preventDefault();
              ev.stopPropagation();
              editingPresetKey = "";
              renderPresetManagerList($("#preset-mgr-search")?.value || "");
            }
          });

          form.append(inp, saveBtn, cancelBtn);
          row.appendChild(form);
          listEl.appendChild(row);
          requestAnimationFrame(() => {
            inp.focus();
            inp.select();
          });
          return;
        }

        const selectBtn = document.createElement("button");
        selectBtn.type = "button";
        selectBtn.className = "preset-mgr-select-btn";
        selectBtn.title = isEn ? "Click to load this preset" : "คลิกเพื่อเลือกใช้งาน Preset นี้";

        const topWrap = document.createElement("div");
        topWrap.className = "preset-option-top";

        const nameEl = document.createElement("span");
        nameEl.className = "preset-mgr-name";
        nameEl.textContent = dispName;

        const badgeEl = document.createElement("span");
        badgeEl.className = `preset-mode-badge ${badge.cls}`;
        badgeEl.textContent = badge.text;

        topWrap.append(nameEl, badgeEl);

        const metaEl = document.createElement("span");
        metaEl.className = "preset-mgr-meta mono";
        metaEl.textContent = buildPresetFriendlyMeta(info, isEn);

        selectBtn.append(topWrap, metaEl);
        selectBtn.addEventListener("click", () => {
          if ($("#preset-input")) {
            $("#preset-input").value = dispName;
          }
          applyPreset(key);
          scheduleSaveWorkspacePreferences();
          $("#preset-manager-dialog")?.close("selected");
        });

        const actions = document.createElement("div");
        actions.className = "preset-mgr-actions";

        const pinBtn = document.createElement("button");
        pinBtn.type = "button";
        pinBtn.className = "preset-pin-btn" + (info.isPinned ? " is-pinned" : "");
        pinBtn.textContent = info.isPinned ? "★" : "☆";
        pinBtn.title = info.isPinned
          ? isEn
            ? "Unpin from favorites"
            : "เลิกปักหมุดรายการนี้"
          : isEn
            ? "Pin to top of preset list"
            : "ปักหมุดไว้บนสุดของรายการ";
        pinBtn.addEventListener("click", () => togglePresetPin(key));

        const useBtn = document.createElement("button");
        useBtn.type = "button";
        useBtn.className = "btn-add-emerald";
        useBtn.textContent = isEn ? "Use" : "เลือก";
        useBtn.addEventListener("click", () => selectBtn.click());

        const editBtn = document.createElement("button");
        editBtn.type = "button";
        editBtn.className = "mini-btn";
        editBtn.textContent = isEn ? "✎ Rename" : "✎ แก้ชื่อ";
        editBtn.addEventListener("click", () => {
          editingPresetKey = key;
          renderPresetManagerList($("#preset-mgr-search")?.value || "");
        });

        const delBtn = document.createElement("button");
        delBtn.type = "button";
        delBtn.className = "btn-danger-icon";
        delBtn.textContent = "🗑️";
        delBtn.title = isEn ? "Delete this preset" : "ลบ Preset นี้";
        delBtn.addEventListener("click", async () => {
          await deletePresetByName(key);
        });

        actions.append(pinBtn, useBtn, editBtn, delBtn);
        row.append(selectBtn, actions);
        listEl.appendChild(row);
      });
    });
  }

  function openPresetManagerDialog() {
    const dlg = $("#preset-manager-dialog");
    if (!dlg) return;
    closePresetPicker();
    editingPresetKey = "";
    state.activePresetMgrCat = "all";
    syncPresetCategoryPillUI();
    const searchInp = $("#preset-mgr-search");
    if (searchInp) searchInp.value = "";
    renderPresetManagerList("");
    if (!dlg.open) dlg.showModal();
  }

  const presetMgrDialogEl = $("#preset-manager-dialog");
  attachDialogClosedByFallback(presetMgrDialogEl);

  $("#preset-count")?.addEventListener("click", openPresetManagerDialog);
  $("#preset-mgr-search")?.addEventListener("input", (e) => {
    renderPresetManagerList(e.target.value || "");
  });

  $("#btn-delete-preset").addEventListener("click", async () => {
    const name = resolvePresetKey($("#preset-input").value);
    if (!name || !state.presets[name]) return;
    await deletePresetByName(name);
  });

  // -------------------------------------------------------------------------
  // ComfyUI-Style Drag & Drop Metadata Importer (MP4 / PNG -> Tela Studio Pro)
  // -------------------------------------------------------------------------
  const globalMetaDropzone = $("#global-meta-dropzone");
  let windowDragDepth = 0;

  function hideGlobalMetaOverlay() {
    windowDragDepth = 0;
    if (globalMetaDropzone) globalMetaDropzone.hidden = true;
  }

  function applyExtractedMetadata(metaResp) {
    const p = metaResp.settings || {};
    const srcLabel = metaResp.source === "comfyui" ? "ComfyUI Workflow" : "Tela Studio Metadata";

    if (p.tab) setTab(p.tab, false);
    if (p.checkpoint) {
      setCheckpointValue(p.checkpoint, true);
    }
    if (p.quant_preset) {
      $("#quant-select").value = p.quant_preset;
    }
    if (Array.isArray(p.loras)) {
      state.loraRows = p.loras.map((x) => ({
        file: x.file || "",
        strength: String(x.strength ?? "1.0"),
        mode: x.mode || "auto",
      }));
      renderLoraRows();
    }
    if (Array.isArray(p.refmods)) {
      state.refmodRows = p.refmods.map((x) => ({
        name: x.name || "",
        strength: String(x.strength ?? "1.0"),
        copies: String(x.copies ?? "1"),
      }));
      renderRefmodRows();
      const rmCard = $("#card-refmod");
      if (rmCard && "open" in rmCard) {
        rmCard.open = state.refmodRows.some((r) => r.name && r.name.trim());
      }
    }
    updateCheckpointBadges();

    if (p.aspect) {
      state.aspect = normalizeAspect(p.aspect);
      syncAspectButtons(state.aspect);
      populateResolutionSelect(true);
    }
    if (p.size) {
      applySizeValueToResolutionControls(p.size);
    }
    setRenderStages(1);
    if (p.duration_s) setDuration(Math.max(1, Math.min(120, Math.round(Number(p.duration_s)))));
    if (p.audio_mode) $("#audio-mode-select").value = p.audio_mode;
    if (typeof p.spark === "boolean") setSpark(p.spark);
    if (p.ref_cache && $("#ref-cache-select")) $("#ref-cache-select").value = p.ref_cache;
    if (p.dwd_adapter !== undefined && $("#dwd-adapter-select")) {
      $("#dwd-adapter-select").value = matchDwdAdapterValue(p.dwd_adapter);
    }
    if (p.sampler && $("#sampler-select")) {
      const sel = $("#sampler-select");
      sel.value = [...sel.options].some((o) => o.value === p.sampler) ? p.sampler : "euler";
    }
    if (p.steps != null) $("#steps-input").value = String(p.steps);
    if (p.shift) $("#shift-input").value = p.shift;
    if (p.cfg != null) $("#cfg-input").value = String(p.cfg);
    if (p.crf != null && $("#crf-input")) $("#crf-input").value = String(p.crf);
    if (p.pix_fmt && $("#pix-fmt-select")) $("#pix-fmt-select").value = p.pix_fmt;
    if (p.cuda_graph && $("#cuda-graph-select")) $("#cuda-graph-select").value = p.cuda_graph;
    if (p.actual_seed != null) {
      $("#seed-input").value = String(p.actual_seed);
    } else if (p.seed != null) {
      $("#seed-input").value = String(p.seed);
    }
    if (p.vram_budget) $("#vram-select").value = p.vram_budget;
    if (p.ram_budget && $("#ram-budget-select")) $("#ram-budget-select").value = p.ram_budget;
    if (p.swiglu_quant && $("#swiglu-quant-select")) $("#swiglu-quant-select").value = p.swiglu_quant;
    if (p.native_upscaler && $("#native-upscaler-select")) $("#native-upscaler-select").value = p.native_upscaler;
    if (p.audio_lock_range !== undefined && $("#audio-lock-range-input")) $("#audio-lock-range-input").value = p.audio_lock_range || "";
    syncAudioLockVisibility();
    if (p.window_blend) $("#window-select").value = p.window_blend;

    if (p.prompt != null) {
      $("#prompt-textarea").value = p.prompt;
    }
    if ($("#chk-seamless-loop")) $("#chk-seamless-loop").checked = Boolean(p.seamless_loop);
    if ($("#chk-remake-mode")) $("#chk-remake-mode").checked = Boolean(p.remake_mode) && state.proUnlocked;
    if ($("#pins-input") && p.pins !== undefined) $("#pins-input").value = p.pins || "";
    if ($("#keyframe-until-input") && p.keyframe_until != null) $("#keyframe-until-input").value = String(p.keyframe_until);
    if ($("#chk-inpaint-enabled")) $("#chk-inpaint-enabled").checked = Boolean(p.inpaint_enabled) && state.proUnlocked;
    if ($("#chk-facefix")) $("#chk-facefix").checked = Boolean(p.facefix) && state.proUnlocked;
    if ($("#chk-keep-canvas-audio") && p.keep_canvas_audio !== undefined) $("#chk-keep-canvas-audio").checked = Boolean(p.keep_canvas_audio);
    if ($("#inpaint-denoise-input") && p.denoise != null) $("#inpaint-denoise-input").value = String(p.denoise);
    if ($("#mask-feather-input") && p.mask_feather != null) $("#mask-feather-input").value = String(p.mask_feather);
    if ($("#mask-grow-input") && p.mask_grow != null) $("#mask-grow-input").value = String(p.mask_grow);
    if ($("#chk-mask-invert")) $("#chk-mask-invert").checked = Boolean(p.mask_invert);
    if (p.image_engine) {
      state.imageEngine = p.image_engine === "ideogram" ? "ideogram" : "h3";
      syncImageEngineBoxes();
    }
    if ($("#chk-ideogram-snapback") && typeof p.snapback === "boolean") {
      $("#chk-ideogram-snapback").checked = p.snapback;
    }
    if (p.step_cache && $("#step-cache-select")) $("#step-cache-select").value = p.step_cache;
    if (p.spectral && $("#spectral-select")) $("#spectral-select").value = p.spectral;
    if (p.video_codec && $("#video-codec-select")) $("#video-codec-select").value = p.video_codec;
    if (p.vae_video_dec && $("#vae-video-dec-select")) $("#vae-video-dec-select").value = p.vae_video_dec;
    if (p.text_quant && $("#text-quant-select")) $("#text-quant-select").value = p.text_quant;
    if (p.guidance !== undefined && $("#guidance-select")) $("#guidance-select").value = p.guidance || "";
    if (p.slg !== undefined && $("#slg-input")) $("#slg-input").value = p.slg || "";
    if (Array.isArray(p.shots) && p.shots.length > 0) {
      state.shots = p.shots.map((s) => ({ ...s }));
    }
    setStoryboardEnabled(Boolean(p.storyboard_enabled));
    if (p.thai_draft && p.thai_draft.trim() && p.thai_draft.trim() !== (p.prompt || "").trim()) {
      state.savedThaiDraft = p.thai_draft;
      state.lastConvertedPrompt = (p.prompt || "").trim();
      setUndoThaiMode(true);
    } else {
      state.savedThaiDraft = "";
      state.lastConvertedPrompt = "";
      setUndoThaiMode(false);
    }

    // Restore reference slots if local reference files still exist
    let touchedSlots = false;
    if (Array.isArray(p.ref_image_slots) && p.ref_image_slots.length > 0) {
      const slots = p.ref_image_slots.slice();
      while (slots.length < 2) slots.push(null);
      state.picSlots = slots;
      touchedSlots = true;
    }
    if (Array.isArray(p.ref_video_slots) && p.ref_video_slots.length > 0) {
      state.vidSlots = p.ref_video_slots.slice();
      const vidGrp = $("#ref-vids-group");
      if (vidGrp && "open" in vidGrp) vidGrp.open = true;
      touchedSlots = true;
    }
    if (Array.isArray(p.ref_audio_slots) && p.ref_audio_slots.length > 0) {
      state.audSlots = p.ref_audio_slots.slice();
      touchedSlots = true;
    }
    if (p.first_frame_slot) {
      state.firstFrame = p.first_frame_slot;
      touchedSlots = true;
    }
    if (p.last_frame_slot) {
      state.lastFrame = p.last_frame_slot;
      touchedSlots = true;
    }
    if (p.canvas_slot) {
      state.inpaintCanvas = p.canvas_slot;
      const cardInp = $("#card-inpaint");
      if (cardInp && "open" in cardInp) cardInp.open = true;
      touchedSlots = true;
    }
    if (p.mask_slot) {
      state.inpaintMask = p.mask_slot;
      touchedSlots = true;
    }
    if (Array.isArray(p.ref_image_scopes)) {
      state.picScopes = p.ref_image_scopes.slice();
    }
    if (Array.isArray(p.ref_video_scopes)) {
      state.vidScopes = p.ref_video_scopes.slice();
    }
    if (touchedSlots) renderAllSlots();
    updateInpaintAndVigglePills();

    const seedShown = $("#seed-input").value;
    const ckptShown = $("#checkpoint-select").value;
    appendLogLine(
      `📥 โหลดการตั้งค่าจาก "${metaResp.filename}" (${srcLabel}) สำเร็จ! [Model: ${ckptShown} · LoRAs: ${state.loraRows.length} · Seed: ${seedShown}]`
    );
  }

  async function importMetadataFromDroppedFile(file) {
    if (!file) return;
    appendLogLine(`⏳ กำลังอ่าน Metadata จากไฟล์ "${file.name}"...`);
    try {
      const res = await fetch("/api/extract-metadata-upload", {
        method: "POST",
        headers: {
          "Content-Type": "application/octet-stream",
          "X-Filename": encodeURIComponent(file.name),
        },
        body: file,
      });
      const data = await res.json();
      if (!data.ok) {
        appendLogLine(`⚠ ${data.error || "ไม่พบ Metadata ในไฟล์นี้"}`);
        alert(data.error || "ไม่พบ Metadata การตั้งค่าในไฟล์นี้ครับ");
        return;
      }
      applyExtractedMetadata(data);
    } catch (err) {
      appendLogLine(`✖ อ่าน Metadata ไม่สำเร็จ: ${err.message}`);
      alert("เกิดข้อผิดพลาดในการอ่าน Metadata: " + err.message);
    }
  }

  function hasDraggedFiles(e) {
    return Array.from(e.dataTransfer?.types || []).includes("Files");
  }

  window.addEventListener("dragenter", (e) => {
    if (!hasDraggedFiles(e)) return;
    if (e.target?.closest?.(".drop-slot")) {
      hideGlobalMetaOverlay();
      return;
    }
    e.preventDefault();
    windowDragDepth++;
    if (globalMetaDropzone) globalMetaDropzone.hidden = false;
  });

  window.addEventListener("dragover", (e) => {
    if (!hasDraggedFiles(e)) return;
    if (e.target?.closest?.(".drop-slot")) {
      hideGlobalMetaOverlay();
      return;
    }
    e.preventDefault();
    if (e.dataTransfer) e.dataTransfer.dropEffect = "copy";
    if (globalMetaDropzone) globalMetaDropzone.hidden = false;
  });

  window.addEventListener("dragleave", (e) => {
    if (!hasDraggedFiles(e)) return;
    windowDragDepth = Math.max(0, windowDragDepth - 1);
    if (windowDragDepth === 0 || (!e.relatedTarget && e.clientX <= 0 && e.clientY <= 0)) {
      hideGlobalMetaOverlay();
    }
  });

  window.addEventListener("drop", (e) => {
    if (!hasDraggedFiles(e)) return;
    if (e.target?.closest?.(".drop-slot")) {
      hideGlobalMetaOverlay();
      return;
    }
    e.preventDefault();
    hideGlobalMetaOverlay();
    const file = e.dataTransfer?.files?.[0];
    if (file) importMetadataFromDroppedFile(file);
  });

  $("#btn-import-meta-file")?.addEventListener("click", () => {
    const inp = $("#meta-file-input");
    if (inp) {
      inp.value = "";
      inp.click();
    }
  });

  $("#meta-file-input")?.addEventListener("change", (e) => {
    const file = e.target.files?.[0];
    if (file) importMetadataFromDroppedFile(file);
  });

  // -------------------------------------------------------------------------
  // Output Stage Display & History
  // -------------------------------------------------------------------------
  function showOutputMedia(url, pathStr, kind, sizeLabel, { autoplay = false } = {}) {
    if (!url) return;
    state.currentOutputUrl = url;
    state.currentOutputPath = pathStr || "";
    state.currentOutputKind = kind || "video";
    $("#stage-empty").hidden = true;
    const vid = $("#stage-video");
    const img = $("#stage-image");

    if (kind === "image") {
      vid.pause();
      vid.hidden = true;
      img.src = url;
      img.hidden = false;
    } else {
      img.hidden = true;
      if (vid.getAttribute("data-src") !== url) {
        vid.setAttribute("data-src", url);
        vid.src = url;
        vid.load();
        if (autoplay) {
          vid.play().catch(() => {});
        } else {
          vid.pause();
        }
      } else if (!autoplay) {
        vid.pause();
      }
      vid.hidden = false;
    }

    if (pathStr) $("#output-path-text").textContent = pathStr;
    const resBadge = $("#stage-res-badge");
    if (sizeLabel && resBadge) resBadge.textContent = sizeLabel;
    const isVideoFile =
      kind !== "image" && Boolean(pathStr) && /\.(mp4|mov|mkv|webm)$/i.test(String(pathStr).trim());
    const upStageBtn = $("#btn-upscale-stage");
    if (upStageBtn) upStageBtn.hidden = !isVideoFile;
    syncHistorySelectToCurrentPath();
    requestAnimationFrame(() => applyStageFrameZoom());
  }

  $("#btn-upscale-stage")?.addEventListener("click", async () => {
    if (!state.currentOutputPath) return;
    const chosenSel = $("#native-upscaler-select")?.value || "off";
    const isStageImg = state.currentOutputKind === "image" || /\.(png|jpe?g|webp)$/i.test(state.currentOutputPath);
    const upSpec =
      chosenSel && chosenSel !== "off" && !(isStageImg && /^taomate/i.test(chosenSel))
        ? chosenSel
        : "auto:x2";
    try {
      const res = await fetch("/api/upscale-standalone", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          input_path: state.currentOutputPath,
          upscaler: upSpec,
          checkpoint: $("#checkpoint-select")?.value || "",
          prompt: $("#prompt-textarea")?.value || "",
          vram_budget: $("#vram-select")?.value || "auto",
          ram_budget: $("#ram-budget-select")?.value || "auto",
          crf: Number($("#crf-input")?.value ?? 16),
          pix_fmt: $("#pix-fmt-select")?.value || "yuv420p",
        }),
      });
      const data = await res.json();
      if (!data.ok) {
        recordPreRenderErrorForDoctor(data.error || "ไม่สามารถเริ่มอัพสเกลได้");
        alert(data.error || "ไม่สามารถเริ่มอัพสเกลได้");
        return;
      }
      clearErrorDoctorState();
      state.lastCommand = data.command || "";
      pollRenderStatus();
    } catch (err) {
      alert("เชื่อมต่อเซิร์ฟเวอร์ไม่สำเร็จ: " + err.message);
    }
  });

  function syncHistorySelectToCurrentPath() {
    const sel = $("#history-select");
    if (!sel || !Array.isArray(state.recentOutputs) || state.recentOutputs.length === 0) return;
    const curLow = String(state.currentOutputPath || "").trim().toLowerCase();
    const hitIdx = curLow
      ? state.recentOutputs.findIndex((it) => String(it.path || "").trim().toLowerCase() === curLow)
      : -1;
    const phOpt = sel.querySelector('option[value="__none__"]');
    if (hitIdx >= 0) {
      sel.value = String(hitIdx);
      if (phOpt) phOpt.hidden = true;
    } else if (phOpt) {
      phOpt.hidden = false;
      sel.value = "__none__";
    }
  }

  function populateHistorySelect(outputs) {
    state.recentOutputs = outputs || [];
    const sel = $("#history-select");
    sel.innerHTML = "";
    if (state.recentOutputs.length === 0) {
      const opt = document.createElement("option");
      opt.value = "";
      opt.textContent = "ยังไม่มีประวัติผลงาน";
      sel.appendChild(opt);
      sel.hidden = true;
      return;
    }
    sel.hidden = false;
    const phOpt = document.createElement("option");
    phOpt.value = "__none__";
    phOpt.textContent = "📂 เลือกดูผลงานในโฟลเดอร์...";
    phOpt.hidden = true;
    sel.appendChild(phOpt);
    state.recentOutputs.forEach((item, idx) => {
      const opt = document.createElement("option");
      opt.value = String(idx);
      opt.textContent = `${item.kind === "video" ? "🎬" : "🖼️"} ${item.name}`;
      sel.appendChild(opt);
    });
    syncHistorySelectToCurrentPath();
  }

  $("#history-select").addEventListener("change", (e) => {
    if (e.target.value === "__none__" || e.target.value === "") return;
    const item = state.recentOutputs[Number(e.target.value)];
    if (item) {
      const bustUrl = item.url.includes("?") ? item.url : `${item.url}?t=${item.mtime || Date.now()}`;
      showOutputMedia(bustUrl, item.path, item.kind, undefined, { autoplay: false });
    }
  });

  const stageViewportEl = $("#stage-viewport");
  const exitStageFsBtn = $("#btn-exit-stage-fullscreen");
  const stageFullFrameBtn = $("#btn-stage-fullframe");
  const stageFullFrameLbl = $("#stage-fullframe-label");

  let stageNaturalVpHeight = 0;

  function normalizeStageFrameMode(val) {
    if (val === 50 || val === "50" || val === true || val === "1") return 50;
    return 0;
  }

  function clearMediaInlineZoom(el) {
    if (!el) return;
    el.style.width = "";
    el.style.height = "";
    el.style.objectFit = "";
  }

  function applyStageFrameZoom() {
    if (!stageViewportEl) return;
    const mode = state.stageFrameMode || 0;
    const isFs = document.fullscreenElement === stageViewportEl;
    const vid = $("#stage-video");
    const img = $("#stage-image");
    const livePrev = $("#stage-live-preview");

    [vid, img, livePrev].forEach(clearMediaInlineZoom);
    if (isFs || mode === 0) {
      stageNaturalVpHeight = stageViewportEl.clientHeight || stageNaturalVpHeight;
      return;
    }

    const activeEl =
      (livePrev && !livePrev.hidden && livePrev.naturalWidth > 0 ? livePrev : null) ||
      (vid && !vid.hidden ? vid : null) ||
      (img && !img.hidden ? img : null);
    if (!activeEl) return;

    const natW = Number(activeEl.videoWidth || activeEl.naturalWidth || 0);
    const natH = Number(activeEl.videoHeight || activeEl.naturalHeight || 0);
    const vpW = stageViewportEl.clientWidth || 0;
    if (!natW || !natH || !vpW) return;

    const baseMaxH = Math.max(185, window.innerHeight - 485);
    const baseVpH = Math.max(stageNaturalVpHeight || 0, baseMaxH);
    const fitScale = Math.min(vpW / natW, baseMaxH / natH);
    const w0 = natW * fitScale;
    const h0 = natH * fitScale;

    if (w0 < vpW - 6) {
      // Portrait or Square media: 50% expands width halfway toward full frame without cropping head/feet.
      const w50 = Math.round(w0 + 0.5 * (vpW - w0));
      activeEl.style.width = `${w50}px`;
      activeEl.style.height = "auto";
      activeEl.style.objectFit = "contain";
    } else {
      // Landscape / Ultrawide media: 50% expands height halfway toward fullTargetH.
      const fullTargetH = Math.max(baseVpH, Math.round(h0 * 1.24));
      const targetH = Math.round(h0 + 0.5 * (fullTargetH - h0));
      activeEl.style.width = "100%";
      activeEl.style.height = `${targetH}px`;
      activeEl.style.objectFit = "cover";
    }
  }

  function updateStageFullFrameButtonLabel(mode) {
    const isEn = window.TelaI18n ? window.TelaI18n.getLang() === "en" : (document.documentElement.lang || "").toLowerCase().startsWith("en");
    if (stageFullFrameLbl) {
      stageFullFrameLbl.textContent = isEn ? "Zoom" : "ขยาย";
    }
    if (stageFullFrameBtn) {
      stageFullFrameBtn.title =
        mode === 50
          ? isEn
            ? "Zoom (50% active — click to restore 0%)"
            : "ขยาย (กำลังขยาย 50% — คลิกเพื่อกลับขนาดปกติ 0%)"
          : isEn
            ? "Zoom (0% normal — click to zoom 50%)"
            : "ขยาย (ปกติ 0% — คลิกเพื่อขยาย 50%)";
    }
  }

  function setStageFullFrame(modeOrBool, saveLocal = true) {
    const mode = normalizeStageFrameMode(modeOrBool);
    state.stageFrameMode = mode;
    state.stageFullFrame = mode > 0;
    if (stageViewportEl) {
      stageViewportEl.classList.remove("is-full-frame");
      stageViewportEl.classList.toggle("is-half-frame", mode === 50);
    }
    if (stageFullFrameBtn) {
      stageFullFrameBtn.classList.toggle("is-on", mode === 50);
      stageFullFrameBtn.setAttribute("aria-pressed", mode === 50 ? "true" : "false");
      updateStageFullFrameButtonLabel(mode);
    }
    applyStageFrameZoom();
    if (saveLocal) {
      try {
        localStorage.setItem("stage-frame-mode", String(mode));
        localStorage.setItem("stage-full-frame", mode > 0 ? "1" : "0");
      } catch {}
    }
  }

  // Always start at 0% (normal unexpanded size) on load
  setStageFullFrame(0, false);

  // Toggle 2 steps: 0 (0% normal) <-> 50 (Expand 50%)
  stageFullFrameBtn?.addEventListener("click", () => {
    const cur = state.stageFrameMode || 0;
    const next = cur === 0 ? 50 : 0;
    state.userExplicitStageMode = true;
    setStageFullFrame(next, true);
  });

  window.addEventListener("tela:langchange", () => {
    updateStageFullFrameButtonLabel(state.stageFrameMode || 0);
  });

  $("#stage-video")?.addEventListener("loadedmetadata", applyStageFrameZoom);
  $("#stage-image")?.addEventListener("load", applyStageFrameZoom);
  $("#stage-live-preview")?.addEventListener("load", applyStageFrameZoom);
  window.addEventListener("resize", () => requestAnimationFrame(applyStageFrameZoom));
  document.addEventListener("fullscreenchange", () => requestAnimationFrame(applyStageFrameZoom));

  async function toggleStageViewportFullscreen() {
    if (!stageViewportEl) return;
    try {
      if (document.fullscreenElement) {
        await document.exitFullscreen();
      } else if (stageViewportEl.requestFullscreen) {
        await stageViewportEl.requestFullscreen();
      }
    } catch {}
  }

  function syncStageFullscreenUI() {
    const isFs = Boolean(stageViewportEl && document.fullscreenElement === stageViewportEl);
    if (exitStageFsBtn) {
      exitStageFsBtn.hidden = !isFs;
    }
    $("#btn-stage-fullscreen")?.setAttribute("aria-pressed", isFs ? "true" : "false");
  }

  $("#btn-stage-fullscreen")?.addEventListener("click", toggleStageViewportFullscreen);
  exitStageFsBtn?.addEventListener("click", () => {
    if (document.fullscreenElement) {
      document.exitFullscreen().catch(() => {});
    }
  });
  document.addEventListener("fullscreenchange", syncStageFullscreenUI);

  $("#btn-reveal-file").addEventListener("click", () => {
    fetch("/api/open-folder", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path: "" }),
    });
  });

  // -------------------------------------------------------------------------
  // Live Log & CLI Copy
  // -------------------------------------------------------------------------
  function appendLogLine(text) {
    const pre = $("#live-log");
    const outText = tr(text);
    pre.textContent += (pre.textContent ? "\n" : "") + outText;
    if (state.autoScrollLog) pre.scrollTop = pre.scrollHeight;
  }

  $("#btn-copy-cmd").addEventListener("click", async () => {
    const txt = state.lastCommand || $("#live-log").textContent;
    try {
      await navigator.clipboard.writeText(txt);
      $("#btn-copy-cmd").textContent = "✓";
      setTimeout(() => ($("#btn-copy-cmd").textContent = "📋"), 1200);
    } catch {}
  });

  $("#btn-clear-log").addEventListener("click", () => {
    $("#live-log").textContent = "> ล้างหน้าต่างบันทึกแล้ว";
  });

  // -------------------------------------------------------------------------
  // Unconverted Thai Prompt Pre-Render Check
  // -------------------------------------------------------------------------
  function isSegmentUnconvertedThai(segText) {
    const seg = (segText || "").trim();
    if (!seg) return false;
    const totalThai = (seg.match(/[\u0E00-\u0E7F]/g) || []).length;
    if (totalThai === 0) return false;

    // 1. Exempt Thai dialogue legitimately wrapped inside H3 <d>...</d> tags
    const outsideD = seg.replace(/<d\b[^>]*>[\s\S]*?<\/d>/gi, " ");
    const thaiOutsideD = (outsideD.match(/[\u0E00-\u0E7F]/g) || []).length;
    const engOutsideD = (outsideD.match(/[A-Za-z]/g) || []).length;
    if (thaiOutsideD === 0 && engOutsideD >= 6) {
      return false;
    }

    // 2. Exempt quoted Thai signage/speech ("...", “...”, '...') when surrounding visual prompt is English
    const unquotedVisual = outsideD.replace(/"[^"\n]*"|“[^”\n]*”|'[^'\n]*'|‘[^’\n]*’/g, " ");
    const thaiInVisual = (unquotedVisual.match(/[\u0E00-\u0E7F]/g) || []).length;
    const engInVisual = (unquotedVisual.match(/[A-Za-z]/g) || []).length;
    if (thaiInVisual === 0 && engInVisual >= 20) {
      return false;
    }

    return true;
  }

  function findUnconvertedThaiPromptIssue() {
    if (isIdeogramActive()) {
      return null;
    }
    if (state.storyboardEnabled && state.tab !== "image") {
      const badShots = [];
      let firstSnippet = "";
      let firstIdx = -1;
      state.shots.forEach((sh, idx) => {
        const raw = (sh.prompt || "").trim();
        if (raw && isSegmentUnconvertedThai(raw)) {
          badShots.push(idx + 1);
          if (!firstSnippet) {
            firstSnippet = raw;
            firstIdx = idx;
          }
        }
      });
      if (badShots.length > 0) {
        return {
          mode: "storyboard",
          shotIndex: firstIdx,
          locationLabel: `Multi-Shot Storyboard (ช็อตที่ ${badShots.join(", ")})`,
          snippet: firstSnippet.length > 180 ? firstSnippet.slice(0, 180) + "…" : firstSnippet,
        };
      }
      return null;
    }

    const raw = ($("#prompt-textarea")?.value || "").trim();
    if (!raw) return null;
    const segments = raw.split(/\s*\|\|\s*/);
    const badBeats = [];
    let firstSnippet = "";
    segments.forEach((seg, idx) => {
      const trimmed = seg.trim();
      if (trimmed && isSegmentUnconvertedThai(trimmed)) {
        badBeats.push(idx + 1);
        if (!firstSnippet) firstSnippet = trimmed;
      }
    });
    if (badBeats.length > 0) {
      const loc =
        segments.length > 1
          ? `ช่อง Prompt หลัก (ช่วงจังหวะ || ที่ ${badBeats.join(", ")})`
          : "ช่อง Prompt หลัก";
      return {
        mode: "single",
        locationLabel: loc,
        snippet: firstSnippet.length > 180 ? firstSnippet.slice(0, 180) + "…" : firstSnippet,
      };
    }
    return null;
  }

  let lastThaiWarnIssue = null;

  function showThaiPromptWarningDialog(issue) {
    lastThaiWarnIssue = issue;
    const dlg = $("#thai-prompt-warn-dialog");
    const locEl = $("#thai-warn-location");
    const snipEl = $("#thai-warn-snippet");
    const titleEl = $("#thai-prompt-warn-title");
    const warnBtn = $("#btn-warn-convert-now");
    const targetNames = getActivePromptTargetNames();
    if (titleEl) titleEl.textContent = targetNames.warnTitle;
    if (warnBtn) warnBtn.textContent = targetNames.btnWarnConvert;
    if (locEl) locEl.textContent = tr(issue.locationLabel);
    if (snipEl) snipEl.textContent = issue.snippet || "-";
    if (dlg && typeof dlg.showModal === "function") {
      dlg.showModal();
    } else {
      const wantConvert = confirm(
        `${targetNames.warnTitle} (${issue.locationLabel})\n\n` +
          `ตรวจพบข้อความภาษาไทยที่ยังไม่ได้แปลงเป็น ${targetNames.shortName} ภาษาอังกฤษ:\n"${issue.snippet}"\n\n` +
          `กด OK เพื่อแปลงเป็น ${targetNames.shortName} ตอนนี้ หรือกด Cancel เพื่อกลับไปแก้ไข`
      );
      if (wantConvert) {
        runConvertThaiToH3Flow();
      }
    }
  }

  // -------------------------------------------------------------------------
  // TAEH3 Live Preview Toggle (`--preview on`) — Always defaults to ON on startup
  // -------------------------------------------------------------------------
  function syncStageLivePreviewVisibility(showing) {
    const prevImg = $("#stage-live-preview");
    const prevBadge = $("#live-preview-badge");
    const emptyEl = $("#stage-empty");
    const vidEl = $("#stage-video");
    const imgEl = $("#stage-image");
    if (showing) {
      if (prevImg) prevImg.hidden = false;
      if (prevBadge) prevBadge.hidden = false;
      if (emptyEl) emptyEl.hidden = true;
      if (vidEl) vidEl.hidden = true;
      if (imgEl) imgEl.hidden = true;
    } else {
      if (prevImg) prevImg.hidden = true;
      if (prevBadge) prevBadge.hidden = true;
      if (state.currentOutputUrl) {
        if (emptyEl) emptyEl.hidden = true;
        if (state.currentOutputKind === "image") {
          if (vidEl) vidEl.hidden = true;
          if (imgEl) imgEl.hidden = false;
        } else {
          if (imgEl) imgEl.hidden = true;
          if (vidEl) vidEl.hidden = false;
        }
      } else {
        if (vidEl) vidEl.hidden = true;
        if (imgEl) imgEl.hidden = true;
        if (emptyEl) emptyEl.hidden = false;
      }
    }
  }

  function setLivePreviewEnabled(on) {
    state.livePreview = Boolean(on);
    const btn = $("#btn-toggle-live-preview");
    if (btn) {
      btn.classList.toggle("is-on", state.livePreview);
      btn.setAttribute("aria-pressed", state.livePreview ? "true" : "false");
    }
    if (!state.livePreview) {
      syncStageLivePreviewVisibility(false);
    }
  }

  try {
    localStorage.removeItem("live-preview");
  } catch {}
  setLivePreviewEnabled(true);

  $("#btn-toggle-live-preview")?.addEventListener("click", () => {
    setLivePreviewEnabled(!state.livePreview);
  });

  // -------------------------------------------------------------------------
  // Pre-Render Model-LoRA Pairing Guard Dialog
  // -------------------------------------------------------------------------
  const loraWarnDialogEl = $("#lora-pairing-warn-dialog");
  attachDialogClosedByFallback(loraWarnDialogEl);
  if (loraWarnDialogEl) {
    loraWarnDialogEl.addEventListener("close", () => {
      loraWarnDialogEl.returnValue = "";
    });
  }
  let pendingLoraFixAction = null;

  function findLoraPairingRenderIssue() {
    const videoToolMode = state.tab === "image" ? "off" : ($("#video-tool-mode-select")?.value || "off");
    if (videoToolMode === "dub") return null;

    const ckptProf = analyzeCheckpointProfile();
    if (!ckptProf.name) return null;
    const isEn = window.TelaI18n?.getLang() === "en";
    const stepsNow = Number($("#steps-input")?.value) || 6;
    const dwdVal = state.tab === "image" ? "" : ($("#dwd-adapter-select")?.value || "").trim();
    const remakeOn = state.tab !== "image" && Boolean($("#chk-remake-mode")?.checked);
    const activeRows = state.loraRows.filter((r) => r && (r.file || "").trim());

    // 1. If DWD fast preview is active, server bypasses LoRAs automatically
    if (dwdVal) return null;

    // 2. Hard-incompatible files (Flux/Wan/SDXL/Non-H3, DWD adapter in LoRA slot, TaoMate upscaler adapter) on ANY tab!
    const hardBadRows = activeRows.filter((r) =>
      ["other_arch", "dwd_adapter", "upscaler_adapter"].includes(analyzeLoraProfile(r.file).role)
    );
    if (hardBadRows.length > 0) {
      const badLp = analyzeLoraProfile(hardBadRows[0].file);
      const descTh =
        badLp.role === "dwd_adapter"
          ? `⛔ ไฟล์ "${badLp.name}" เป็นตัวเร่งพรีวิว pi-H3 DWD (ไม่ใช่ LoRA ปกติ) หากส่งเข้าช่อง LoRA จะเกิดข้อผิดพลาดทันทีครับ`
          : badLp.role === "upscaler_adapter"
            ? `⛔ ไฟล์ "${badLp.name}" เป็นตัวเสริมอัพสเกล TaoMate 2K (ระบบจะเรียกใช้อัตโนมัติเมื่อเปิดอัพสเกล 2K ไม่ต้องใส่ในช่อง LoRA ครับ)`
            : `⛔ ไฟล์ "${badLp.name}" เป็น LoRA คนละสถาปัตยกรรม (${badLp.archLabel || "ไม่ใช่ MiniMax-H3"}) ไม่สามารถใช้ร่วมกับโมเดล "${ckptProf.name}" ได้และจะทำให้เรนเดอร์ล้มเหลวครับ`;
      const descEn =
        badLp.role === "dwd_adapter"
          ? `⛔ "${badLp.name}" is a pi-H3 DWD Adapter (use the DWD selector above, not the LoRA stack).`
          : badLp.role === "upscaler_adapter"
            ? `⛔ "${badLp.name}" is a TaoMate 2K upscaler adapter and cannot be loaded as a standard LoRA.`
            : `⛔ "${badLp.name}" belongs to a different model architecture (${badLp.archLabel || "Non-H3"}) and cannot run with "${ckptProf.name}".`;
      return {
        ckpt: ckptProf.name,
        blockIgnore: true,
        desc: isEn ? descEn : descTh,
        fixSummary: isEn
          ? "Remove incompatible file(s) & auto-pair matching settings"
          : "ถอดไฟล์ที่ไม่รองรับออก และจัดคู่ LoRA ที่เข้ากับโมเดลให้อัตโนมัติ",
        btnLabel: isEn ? "✨ Remove & Render Now" : "✨ ถอดไฟล์ที่ไม่เข้ากัน + เรนเดอร์เลย",
        applyFix: () => {
          applySmartLoraPairingForCheckpoint({ silent: false });
          scheduleSaveWorkspacePreferences();
          return true;
        },
      };
    }

    // 3. Ideogram 4.6 with any H3 LoRA attached
    if (ckptProf.kind === "no_lora_supported" && activeRows.length > 0) {
      return {
        ckpt: ckptProf.name,
        blockIgnore: true,
        desc: isEn
          ? `⛔ Ideogram 4.6 is a standalone image architecture and cannot load MiniMax-H3 LoRAs.`
          : `⛔ โมเดล "${ckptProf.name}" เป็นสถาปัตยกรรม Ideogram 4.6 ซึ่งทำงานสมบูรณ์ในตัวและไม่สามารถโหลดไฟล์ LoRA ของ MiniMax-H3 ได้ครับ`,
        fixSummary: isEn ? "Clear H3 LoRAs & render with Ideogram 4.6 (12 Steps)" : "ถอดรายการ LoRA ของ H3 ออก และเรนเดอร์ด้วย Ideogram 4.6 ทันที",
        btnLabel: isEn ? "✨ Clear LoRA & Render Now" : "✨ ถอด LoRA ออก + เรนเดอร์เลย",
        applyFix: () => {
          state.loraRows = [];
          renderLoraRows();
          scheduleSaveWorkspacePreferences();
          return true;
        },
      };
    }

    // 4. Viggle Remake mode with extra LoRAs attached
    if ((remakeOn || ckptProf.modality === "viggle") && activeRows.length > 0) {
      return {
        ckpt: ckptProf.name,
        desc: isEn
          ? `⚠️ Viggle Remake already has 6-step character-swap weights built in — attached LoRAs may break character motion or cause errors.`
          : `⚠️ โมเดลสลับตัวละคร "${ckptProf.name}" ทำงานสมบูรณ์ในตัว 6 สเต็ปอยู่แล้ว การใส่ LoRA ค้างไว้อาจทำให้ท่าทางเพี้ยนหรือเรนเดอร์ผิดพลาดครับ`,
        fixSummary: isEn ? "Clear attached LoRA & use Viggle 6-Step preset" : "ถอด LoRA ที่ค้างอยู่ออก เพื่อสลับตัวละครได้แม่นยำ 100%",
        btnLabel: isEn ? "✨ Clear LoRA & Render Now" : "✨ ถอด LoRA + เรนเดอร์เลย",
        applyFix: () => {
          state.loraRows = [];
          renderLoraRows();
          scheduleSaveWorkspacePreferences();
          return true;
        },
      };
    }

    const speedRows = activeRows.filter((r) => analyzeLoraProfile(r.file).role === "speed");
    const badModRows = activeRows.filter((r) => !isLoraModalityCompatible(analyzeLoraProfile(r.file), ckptProf));

    // 5. Baked / H3-Image checkpoint with wrong-modality LoRAs (e.g. Video LoRA on H3-Image)
    if (ckptProf.kind === "baked_distilled" && badModRows.length > 0 && speedRows.length === 0) {
      return {
        ckpt: ckptProf.name,
        desc: isEn
          ? `⚠️ Attached LoRA does not match "${ckptProf.name}" (e.g. Video LoRA attached to Still Image model).`
          : `⚠️ มีไฟล์ LoRA คนละโหมดค้างอยู่ ไม่ตรงกับโมเดล "${ckptProf.name}" (เช่น นำ LoRA วิดีโอมาใส่โมเดลภาพนิ่ง) อาจทำให้เกิดข้อผิดพลาดตอนเรนเดอร์ครับ`,
        fixSummary: isEn
          ? `Remove mismatched LoRA & keep ${ckptProf.recSteps} Steps · ${ckptProf.recSampler}`
          : `ถอด LoRA ที่ผิดโหมดออก และใช้ค่ามาตรฐาน ${ckptProf.recSteps} Steps · ${ckptProf.recSampler}`,
        btnLabel: isEn ? "✨ Clean LoRA & Render Now" : "✨ ถอดตัวที่ไม่ตรงรุ่น + เรนเดอร์เลย",
        applyFix: () => {
          applySmartLoraPairingForCheckpoint({ silent: false });
          scheduleSaveWorkspacePreferences();
          return true;
        },
      };
    }

    if (state.tab === "image" && speedRows.length === 0 && badModRows.length === 0) {
      return null;
    }

    if (ckptProf.kind === "needs_speed_lora" && speedRows.length === 0 && stepsNow <= 10) {
      const recs = findRecommendedSpeedLoras(ckptProf);
      if (recs.length > 0) {
        const best = recs[0];
        return {
          ckpt: ckptProf.name,
          desc: isEn
            ? `💡 "${ckptProf.name}" is a Base model, currently set to ${stepsNow} Steps with NO Speed LoRA — rendering like this will produce blurry video and quiet audio.`
            : `💡 โมเดล "${ckptProf.name}" เป็นโมเดล Base แต่ตอนนี้ตั้งไว้แค่ ${stepsNow} Steps โดยยังไม่ได้ใส่ Speed LoRA — หากเรนเดอร์เลยภาพจะเบลอและเสียงเบาครับ`,
          fixSummary: isEn
            ? `Pair "${best.profile.shortTitle}" (${best.profile.steps} Steps · ${best.profile.sampler})`
            : `จับคู่ "${best.profile.shortTitle}" (${best.profile.steps} Steps · ${best.profile.sampler}) ให้อัตโนมัติ`,
          btnLabel: isEn ? "✨ Auto-Pair & Render Now" : "✨ ตั้งค่าคู่แนะนำ + เรนเดอร์เลย",
          applyFix: () => {
            applySmartLoraPairingForCheckpoint({ silent: false });
            scheduleSaveWorkspacePreferences();
            return true;
          },
        };
      }
      return {
        ckpt: ckptProf.name,
        desc: isEn
          ? `💡 "${ckptProf.name}" is a Base model with no Speed LoRA installed on disk — running at ${stepsNow} Steps will look blurry.`
          : `💡 โมเดล "${ckptProf.name}" เป็นโมเดล Base และในเครื่องยังไม่มี Speed LoRA คู่กับโมเดลนี้ — การรันแค่ ${stepsNow} Steps จะทำให้ภาพเบลอครับ`,
        fixSummary: isEn
          ? "Raise Steps to 22 · Sampler euler · CFG 3.0 (Standard Base Mode)"
          : "ปรับเป็น 22 Steps · Sampler euler · CFG 3.0 (โหมด Base มาตรฐาน)",
        btnLabel: isEn ? "✨ Set 22 Steps & Render" : "✨ ปรับเป็น 22 Steps + เรนเดอร์เลย",
        applyFix: () => {
          if ($("#steps-input")) $("#steps-input").value = "22";
          if ($("#sampler-select")) $("#sampler-select").value = "euler";
          if ($("#cfg-input")) $("#cfg-input").value = "3.0";
          scheduleSaveWorkspacePreferences();
          return true;
        },
      };
    }

    if (ckptProf.kind === "needs_speed_lora" && badModRows.length > 0) {
      return {
        ckpt: ckptProf.name,
        desc: isEn
          ? `⚠️ The selected LoRA is designed for a different model mode (FL2VA vs Ref2VA) than "${ckptProf.name}".`
          : `⚠️ ไฟล์ LoRA ที่เลือกอยู่เป็นคนละสายกับโมเดล "${ckptProf.name}" (เช่น นำ LoRA ของ FL2VA มาใส่โมเดล Ref2VA) อาจทำให้ท่าทางหรือภาพเพี้ยนได้ครับ`,
        fixSummary: isEn ? "Switch to matching Speed LoRA automatically" : "สลับเป็น Speed LoRA ที่ตรงสายกับโมเดลให้อัตโนมัติ",
        btnLabel: isEn ? "✨ Auto-Fix & Render Now" : "✨ สลับให้ตรงคู่ + เรนเดอร์เลย",
        applyFix: () => {
          applySmartLoraPairingForCheckpoint({ silent: false });
          scheduleSaveWorkspacePreferences();
          return true;
        },
      };
    }

    if (ckptProf.kind === "needs_speed_lora" && speedRows.length > 1) {
      return {
        ckpt: ckptProf.name,
        desc: isEn
          ? "⚠️ Multiple Speed LoRAs are stacked at the same time — this often causes over-saturated or burned frames."
          : "⚠️ มีการใส่ Speed LoRA ซ้อนกันมากกว่า 1 ตัว ซึ่งมักทำให้สีภาพไหม้หรือตัวละครเพี้ยนครับ",
        fixSummary: isEn ? "Keep only the best matching Speed LoRA" : "เก็บเฉพาะ Speed LoRA ตัวที่ตรงรุ่นที่สุด 1 ตัว (คง LoRA สไตล์ไว้ตามเดิม)",
        btnLabel: isEn ? "✨ Auto-Fix & Render Now" : "✨ แก้ให้อัตโนมัติ + เรนเดอร์เลย",
        applyFix: () => {
          applySmartLoraPairingForCheckpoint({ silent: false });
          scheduleSaveWorkspacePreferences();
          return true;
        },
      };
    }

    if (ckptProf.kind === "baked_distilled" && speedRows.length > 0) {
      return {
        ckpt: ckptProf.name,
        desc: isEn
          ? `⚠️ "${ckptProf.name}" already has ${ckptProf.recSteps}-step distillation built in — adding an extra Speed LoRA on top can ruin quality.`
          : `⚠️ โมเดล "${ckptProf.name}" มีความเร็ว ${ckptProf.recSteps}-Step ฝังในตัวอยู่แล้ว การใส่ Speed LoRA ทับซ้อนเข้าไปจะทำให้ภาพเสียคุณภาพครับ`,
        fixSummary: isEn
          ? `Remove redundant Speed LoRA & use ${ckptProf.recSteps} Steps · ${ckptProf.recSampler}`
          : `ถอด Speed LoRA ซ้ำซ้อนออก และใช้ ${ckptProf.recSteps} Steps · ${ckptProf.recSampler}`,
        btnLabel: isEn ? "✨ Auto-Clean & Render Now" : "✨ ถอดตัวซ้ำ + เรนเดอร์เลย",
        applyFix: () => {
          applySmartLoraPairingForCheckpoint({ silent: false });
          scheduleSaveWorkspacePreferences();
          return true;
        },
      };
    }

    return null;
  }

  $("#btn-lora-warn-autofix")?.addEventListener("click", () => {
    const fn = pendingLoraFixAction;
    pendingLoraFixAction = null;
    loraWarnDialogEl?.close();
    if (typeof fn === "function") fn();
    executeStartRender({ skipThaiPromptCheck: false, skipLoraPairingCheck: true });
  });

  $("#btn-lora-warn-ignore")?.addEventListener("click", () => {
    pendingLoraFixAction = null;
    loraWarnDialogEl?.close();
    executeStartRender({ skipThaiPromptCheck: false, skipLoraPairingCheck: true });
  });

  // -------------------------------------------------------------------------
  // Render Start / Stop & Live Status Polling
  // -------------------------------------------------------------------------
  async function executeStartRender({ skipThaiPromptCheck = false, skipLoraPairingCheck = false } = {}) {
    if (!validateStage2Megapixels(true)) {
      return;
    }
    const videoToolMode = state.tab === "image" ? "off" : ($("#video-tool-mode-select")?.value || "off");
    if (videoToolMode !== "off" && !state.videoToolSrc?.path) {
      const card = $("#card-extend-dub");
      if (card && "open" in card) card.open = true;
      alert(
        "กรุณาเลือกคลิปวิดีโอต้นทาง (.mp4) ในหมวด '⏩ ต่อความยาวคลิป & พากย์เสียงทับ' หรือเปลี่ยนโหมดกลับเป็น 'ปิด — สร้างคลิปใหม่ปกติ' ก่อนกดเรนเดอร์ครับ"
      );
      return;
    }
    if (state.tab !== "image" && Boolean($("#chk-remake-mode")?.checked)) {
      const hasGuideVid = state.vidSlots.some((it) => it && it.path);
      const hasCharPic = state.picSlots.some((it) => it && it.path);
      if (!hasGuideVid || !hasCharPic) {
        const vCard = $("#card-viggle");
        if (vCard && "open" in vCard) vCard.open = true;
        alert(
          !hasGuideVid && !hasCharPic
            ? "โหมดสลับตัวละคร (Viggle Remake) ต้องใส่ไฟล์ให้ครบทั้ง 2 ช่องครับ:\n1. 🎬 คลิปท่าทางต้นแบบ\n2. 🧑 ภาพตัวละครที่จะใส่แทน"
            : !hasGuideVid
              ? "กรุณาใส่ไฟล์ในช่อง '🎬 1. คลิปท่าทางต้นแบบ' ก่อนกดเรนเดอร์โหมดสลับตัวละครครับ"
              : "กรุณาใส่ไฟล์ในช่อง '🧑 2. ภาพตัวละครที่จะใส่แทน' ก่อนกดเรนเดอร์โหมดสลับตัวละครครับ"
        );
        return;
      }
    }
    if (!skipLoraPairingCheck) {
      const loraIssue = findLoraPairingRenderIssue();
      if (loraIssue && loraWarnDialogEl) {
        const descEl = $("#lora-warn-desc");
        const ckptEl = $("#lora-warn-ckpt");
        const fixEl = $("#lora-warn-fix-summary");
        const fixBtn = $("#btn-lora-warn-autofix");
        const ignoreBtn = $("#btn-lora-warn-ignore");
        if (descEl) descEl.textContent = loraIssue.desc;
        if (ckptEl) ckptEl.textContent = loraIssue.ckpt;
        if (fixEl) fixEl.textContent = loraIssue.fixSummary;
        if (fixBtn) fixBtn.textContent = loraIssue.btnLabel;
        if (ignoreBtn) ignoreBtn.hidden = Boolean(loraIssue.blockIgnore);
        pendingLoraFixAction = loraIssue.applyFix;
        loraWarnDialogEl.showModal();
        return;
      }
    }
    if (!skipThaiPromptCheck) {
      const thaiIssue = findUnconvertedThaiPromptIssue();
      if (thaiIssue) {
        showThaiPromptWarningDialog(thaiIssue);
        return;
      }
    }
    const activePicItems = [];
    const activePicScopes = [];
    state.picSlots.forEach((it, i) => {
      if (it && it.path) {
        activePicItems.push(it.path);
        activePicScopes.push(state.picScopes[i] || "");
      }
    });
    const activeVidItems = [];
    const activeVidScopes = [];
    state.vidSlots.forEach((it, i) => {
      if (it && it.path) {
        activeVidItems.push(it.path);
        activeVidScopes.push(state.vidScopes[i] || "");
      }
    });

    const payload = {
      ...collectCurrentPresetData(),
      warm_engine: state.warmEngine,
      thai_draft: state.savedThaiDraft || "",
      frames: state.tab === "image" ? 1 : secondsToH3Frames(state.durationS),
      ref_images: activePicItems,
      ref_image_scopes: activePicScopes,
      ref_videos: activeVidItems,
      ref_video_scopes: activeVidScopes,
      ref_audios: state.audSlots.filter(Boolean).map((x) => x.path),
      first_frame: state.firstFrame?.path || "",
      last_frame: state.lastFrame?.path || "",
      canvas_path: state.inpaintCanvas?.path || "",
      mask_path: state.inpaintMask?.path || "",
      extend_video_path: videoToolMode === "extend" ? (state.videoToolSrc?.path || "") : "",
      dub_video_path: videoToolMode === "dub" ? (state.videoToolSrc?.path || "") : "",
    };

    try {
      const res = await fetch("/api/render", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const d = await res.json();
      if (!d.ok) {
        if (d.pro_locked) {
          openProUnlockDialog();
          return;
        }
        recordPreRenderErrorForDoctor(d.error || "ไม่สามารถเริ่มเรนเดอร์ได้");
        alert(d.error || "ไม่สามารถเริ่มเรนเดอร์ได้");
        return;
      }
      clearErrorDoctorState();
      if (d.actual_seed != null) {
        state.lastActualSeed = d.actual_seed;
      }
      state.lastCommand = d.command || "";
      pollRenderStatus();
    } catch (err) {
      alert("เกิดข้อผิดพลาดในการเชื่อมต่อเซิร์ฟเวอร์: " + err.message);
    }
  }

  $("#btn-start-render").addEventListener("click", () => {
    executeStartRender({ skipThaiPromptCheck: false });
  });

  $("#btn-warn-convert-now")?.addEventListener("click", async () => {
    $("#thai-prompt-warn-dialog")?.close();
    await runConvertThaiToH3Flow();
  });

  $("#btn-force-render-thai")?.addEventListener("click", () => {
    $("#thai-prompt-warn-dialog")?.close();
    executeStartRender({ skipThaiPromptCheck: true });
  });

  $("#btn-cancel-thai-warn")?.addEventListener("click", () => {
    $("#thai-prompt-warn-dialog")?.close();
    if (lastThaiWarnIssue?.mode === "storyboard" && lastThaiWarnIssue.shotIndex >= 0) {
      const tas = document.querySelectorAll("#storyboard-shots-list textarea");
      tas[lastThaiWarnIssue.shotIndex]?.focus();
    } else {
      $("#prompt-textarea")?.focus();
    }
  });

  $("#btn-stop-render").addEventListener("click", async () => {
    await fetch("/api/stop", { method: "POST" });
    pollRenderStatus();
  });

  // -------------------------------------------------------------------------
  // Smart Error Doctor (`🛠️ ดูสาเหตุ & วิธีแก้` beside Render button)
  // -------------------------------------------------------------------------
  const errorDoctorDialog = $("#error-doctor-dialog");
  const btnErrorDoctor = $("#btn-error-doctor");
  attachDialogClosedByFallback(errorDoctorDialog);
  let lastErrorDoctorSnap = null;
  let activeQuickFixHandler = null;

  errorDoctorDialog?.addEventListener("close", () => {
    errorDoctorDialog.returnValue = "";
  });

  function clearErrorDoctorState() {
    lastErrorDoctorSnap = null;
    if (btnErrorDoctor) btnErrorDoctor.hidden = true;
  }

  function recordPreRenderErrorForDoctor(errText) {
    const msg = String(errText || "").trim();
    if (!msg) return;
    lastErrorDoctorSnap = {
      source: "pre_render",
      phase: "error",
      phase_text: msg,
      error: msg,
      logs: [`✖ ${msg}`],
    };
    if (btnErrorDoctor) btnErrorDoctor.hidden = false;
  }

  function syncErrorDoctorButtonFromStatus(s) {
    if (!btnErrorDoctor || !s) return;
    if (s.running || s.phase === "done" || s.phase === "stopped") {
      lastErrorDoctorSnap = null;
      btnErrorDoctor.hidden = true;
      return;
    }
    if (s.phase === "error") {
      lastErrorDoctorSnap = {
        source: "engine",
        phase: "error",
        phase_text: String(s.phase_text || ""),
        error: String(s.error || ""),
        logs: Array.isArray(s.logs) ? s.logs.slice(-35) : [],
      };
      btnErrorDoctor.hidden = false;
    } else if (!lastErrorDoctorSnap) {
      btnErrorDoctor.hidden = true;
    }
  }

  function pickRecommendedSafeVramCap() {
    const totalMb = typeof getDetectedGpuVramMb === "function" ? Number(getDetectedGpuVramMb() || 0) : 0;
    if (totalMb > 20000) return "16gb";
    if (totalMb >= 13800 || totalMb <= 0) return "12gb";
    if (totalMb >= 10000) return "8gb";
    return "6gb";
  }

  function extractRawErrorLine(snap) {
    const logs = Array.isArray(snap?.logs) ? snap.logs : [];
    const joined = logs.join("\n");
    const telaMatches = [...joined.matchAll(/(?:^|\n)tela:\s*(.+)/gi)]
      .map((m) => m[1].trim())
      .filter((ln) => !/^(?:warning|note|hint|info):/i.test(ln));
    if (telaMatches.length > 0) {
      return `tela: ${telaMatches[telaMatches.length - 1]}`;
    }
    const errLines = logs.filter((ln) => /✖|error|out of memory|exception|failed|ไม่พบ|ไม่พอ/i.test(ln));
    if (errLines.length > 0) {
      return errLines[errLines.length - 1].trim();
    }
    return String(snap?.error || snap?.phase_text || "").trim();
  }

  function diagnoseRenderError(snap) {
    const isEn = window.TelaI18n?.getLang() === "en";
    const logs = Array.isArray(snap?.logs) ? snap.logs : [];
    const haystack = `${snap?.phase_text || ""}\n${snap?.error || ""}\n${logs.join("\n")}`;
    const low = haystack.toLowerCase();
    const rawLine = extractRawErrorLine(snap);
    const safeCap = pickRecommendedSafeVramCap();
    const safeCapLbl = safeCap.toUpperCase().replace("GB", " GB");

    // 1. GPU VRAM Out-of-Memory or cuBLASLt status 13
    if (
      low.includes("out of memory") ||
      low.includes("cudaerrormemoryallocation") ||
      /status\s*13\b/.test(low) ||
      /error\s*13\b/.test(low) ||
      low.includes("vram การ์ดจอไม่พอ") ||
      low.includes("vram การ์ดจอชนเพดาน")
    ) {
      return {
        badge: "VRAM / GPU MEMORY",
        headline: isEn
          ? "GPU VRAM ran out or hit Windows ceiling"
          : "แรมการ์ดจอ (VRAM) เหลือไม่พอ หรือชนเพดานขณะประมวลผล",
        cause: isEn
          ? "Another app (such as ComfyUI, a game, or heavy browser tabs) is holding GPU VRAM, or high-res / 2K upscaling exceeded available free VRAM."
          : "มีโปรแกรมอื่นกำลังแย่งแรมการ์ดจออยู่ (เช่น เปิด ComfyUI, เกม หรือแท็บเบราว์เซอร์จำนวนมากค้างไว้) หรือการเรนเดอร์ความละเอียดสูง/อัพสเกล 2K ใช้ VRAM เกินพื้นที่ที่เหลือว่าง",
        rawLine,
        steps: isEn
          ? [
              `Click the button below to cap VRAM usage at ${safeCapLbl} (surplus data will stream safely via system RAM) and free cached VRAM.`,
              "Close other GPU-heavy apps (or wait for ComfyUI to finish if running simultaneously).",
              "If upscaling video on ≤16 GB VRAM, RelayVSR ×2 uses only ~3 GB VRAM and runs fastest.",
            ]
          : [
              `กดปุ่มลัดสีเขียวด้านล่างเพื่อตั้งเพดาน VRAM เป็น ${safeCapLbl} (ให้โปรแกรมแบ่งส่วนเกินไปพักใน RAM เครื่องอัตโนมัติ) พร้อมล้าง VRAM ที่ค้างอยู่`,
              "ปิดโปรแกรมอื่นที่กินการ์ดจอ (เช่น เกม หรือรอให้งานใน ComfyUI เสร็จก่อน)",
              "หากต้องการอัพสเกลวิดีโอแบบประหยัดแรมที่สุด แนะนำเลือก '⚡ RelayVSR ×2' (กิน VRAM แค่ ~3 GB)",
            ],
        quickFixLabel: isEn
          ? `⚡ Set VRAM Limit to ${safeCapLbl} & Free VRAM Now`
          : `⚡ ตั้งเพดาน VRAM ${safeCapLbl} & คืนแรมทันที`,
        quickFix: async () => {
          await fetch("/api/ui-prefs", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ vram_limit: safeCap }),
          });
          await fetch("/api/warm/free", { method: "POST" }).catch(() => {});
          state.systemSettings.vram_limit = safeCap;
          syncMainVramSelectWithSystemLimit(state.systemSettings, true);
          if ($("#sys-vram-limit")) $("#sys-vram-limit").value = safeCap;
          updateSysVramLimitBadge(safeCap);
          return isEn
            ? `✓ Saved VRAM limit (${safeCapLbl}) & freed cached VRAM — ready to render again!`
            : `✓ ตั้งเพดาน VRAM เป็น ${safeCapLbl} และคืนแรมเรียบร้อย — ลองกดเรนเดอร์ใหม่ได้เลย!`;
        },
      };
    }

    // 2. Incompatible ComfyUI CUTLASS NVFP4 / block sidecar checkpoint
    if (
      low.includes("unsupported comfyui nvfp4") ||
      low.includes("cutlass 128x4") ||
      low.includes("block sidecar") ||
      low.includes("missing non-block tensors") ||
      low.includes("weight_scale_2")
    ) {
      return {
        badge: "MODEL FORMAT",
        headline: isEn
          ? "Checkpoint uses ComfyUI-only NVFP4 format"
          : "ไฟล์โมเดล NVFP4 ตัวนี้เป็นฟอร์แมตเฉพาะของ ComfyUI",
        cause: isEn
          ? "Tela's native C++ engine requires self-contained 4-Bit models converted by Tela (or downloaded from Tela Studio Pro's built-in downloader), not ComfyUI CUTLASS sidecar files."
          : "ไฟล์ .safetensors ที่เลือกถูกบีบอัดแบบ CUTLASS เฉพาะของ ComfyUI (หรือเป็นไฟล์ Sidecar ไม่ครบส่วน) ซึ่งเอ็นจิน C++ ของ Tela ต้องใช้ไฟล์ 4-Bit ที่แปลงผ่าน Tela หรือโหลดจากศูนย์ดาวน์โหลดในโปรแกรมเท่านั้น",
        rawLine,
        steps: isEn
          ? [
              "Click the button below to open the 1-Click 4-Bit Model Converter and convert your INT8 model automatically, OR",
              "Select an INT4 / NVFP4 model downloaded via '⚙ System Settings → ⬇ Download Models'.",
            ]
          : [
              "กดปุ่มด้านล่างเพื่อเปิดหน้า '⚡ แปลงโมเดล 4-Bit' แล้วกดแปลงจากไฟล์ INT8 ให้เป็นไฟล์ที่ Tela รองรับในคลิกเดียว หรือ",
              "ดาวน์โหลดโมเดล INT4 / NVFP4 สำเร็จรูปจากเมนู '⚙ ตั้งค่าระบบ → ⬇ ดาวน์โหลดโมเดล'",
            ],
        quickFixLabel: isEn ? "⚡ Open 4-Bit Model Converter" : "⚡ เปิดหน้าแปลงโมเดล 4-Bit ทันที",
        quickFix: () => {
          errorDoctorDialog?.close();
          openSystemSettingsDialog({ initialTab: "quant" });
          return "";
        },
      };
    }

    // 3. LoRA / Adapter / DWD conflict with checkpoint
    if (
      low.includes(":fold loras cannot be applied") ||
      low.includes("adapter overlays") ||
      low.includes("not supported on kernel :branch") ||
      low.includes("conflicting peft adapters") ||
      low.includes("anyflow 2.0 lora") ||
      low.includes("dwd_adapter") ||
      low.includes("ไม่ใช่ lora ของ minimax-h3") ||
      low.includes("เป็นตัวเร่งพรีวิว pi-h3 dwd") ||
      low.includes("เป็นตัวเสริมของระบบอัพสเกล")
    ) {
      return {
        badge: "LORA / ADAPTER",
        headline: isEn
          ? "LoRA or DWD Adapter is incompatible with the selected Checkpoint"
          : "ไฟล์ LoRA หรือ DWD Adapter ไม่เข้ากับโมเดลหลักที่เลือก",
        cause: isEn
          ? "A LoRA from another architecture, wrong mode (:fold on a 4-Bit model), or DWD adapter on a pre-quantized 4-Bit checkpoint caused the engine to reject loading."
          : "มีการใส่ไฟล์ LoRA ข้ามตระกูล, โหมด LoRA ไม่ตรงกับโมเดล 4-Bit (INT4/NVFP4) หรือเปิดพรีวิวด่วน DWD ค้างไว้บนโมเดลที่ไม่รองรับ",
        rawLine,
        steps: isEn
          ? [
              "Click the button below to automatically pair compatible LoRAs and clear incompatible DWD settings.",
              "Click Render again.",
            ]
          : [
              "กดปุ่มสีเขียวด้านล่างเพื่อให้ระบบจัดคู่ LoRA ที่เข้ากับโมเดลหลักตัวปัจจุบัน (และรีเซ็ต DWD ที่ขัดกัน) ให้อัตโนมัติ",
              "กดปุ่ม 🚀 เรนเดอร์ ใหม่อีกครั้งได้เลย",
            ],
        quickFixLabel: isEn ? "🔧 Auto-Fix LoRA Pairing Now" : "🔧 จัดคู่ LoRA ให้ตรงโมเดลอัตโนมัติ",
        quickFix: () => {
          if ($("#dwd-adapter-select")) $("#dwd-adapter-select").value = "";
          applySmartLoraPairingForCheckpoint({ onlyIfEmptyOrMismatched: false, silent: false });
          return isEn
            ? "✓ Paired compatible LoRA for current model — ready to render!"
            : "✓ จัดคู่ LoRA ให้ตรงกับโมเดลเรียบร้อยแล้ว — ลองกดเรนเดอร์ใหม่ได้เลย!";
        },
      };
    }

    // 4. Missing required model / VAE / Text Encoder / Upscaler files
    if (
      low.includes("ไม่พบไฟล์") ||
      low.includes("ยังขาดไฟล์ประกอบ") ||
      low.includes("ยังไม่ได้ดาวน์โหลดโมเดล") ||
      low.includes("not found") ||
      low.includes("no such file") ||
      low.includes("cannot open") ||
      low.includes("failed to open") ||
      low.includes("does not exist") ||
      low.includes("missing")
    ) {
      return {
        badge: "MISSING MODEL FILE",
        headline: isEn
          ? "Required model, Text Encoder, VAE, or Upscaler file is missing"
          : "ยังขาดไฟล์โมเดลจำเป็น (Text Encoder / VAE / ตัวอัพสเกล)",
        cause: isEn
          ? "One or more required model files for the active mode have not been downloaded yet, or the model folder path points to a different location."
          : "ในเครื่องยังไม่มีไฟล์ประกอบที่จำเป็นของโหมดที่เลือก (เช่น Qwen3-VL Text Encoder, Video/Audio VAE, ชุดไฟล์ Ideogram 4.6 หรือโมเดลอัพสเกล) หรือชี้โฟลเดอร์เก็บโมเดลผิดที่",
        rawLine,
        steps: isEn
          ? [
              "Click the button below to open the Automatic Model Download Center and download any missing required/add-on items.",
              "If you already have the files inside ComfyUI, check your ComfyUI models path in '📁 Folders & System'.",
            ]
          : [
              "กดปุ่มด้านล่างเพื่อเปิด 'ศูนย์ดาวน์โหลดโมเดลอัตโนมัติ' แล้วกดโหลดรายการที่ยังขาดให้ครบ",
              "หากมีไฟล์อยู่ในเครื่องแล้ว ให้เช็กพาธโฟลเดอร์โมเดลในแท็บ '📁 โฟลเดอร์ & ระบบ'",
            ],
        quickFixLabel: isEn ? "⬇ Open Model Download Center" : "⬇ เปิดหน้าดาวน์โหลดโมเดลทันที",
        quickFix: () => {
          errorDoctorDialog?.close();
          openSystemSettingsDialog({ initialTab: "downloads" });
          return "";
        },
      };
    }

    // 5. Outdated NVIDIA GPU Driver
    if (
      low.includes("cudaerrorinsufficientdriver") ||
      low.includes("no_kernel_image") ||
      low.includes("insufficient driver") ||
      low.includes("needs 13.4")
    ) {
      return {
        badge: "GPU DRIVER",
        headline: isEn
          ? "NVIDIA GPU driver is too old for the CUDA engine"
          : "ไดรเวอร์การ์ดจอ NVIDIA ในเครื่องเป็นเวอร์ชันเก่าเกินไป",
        cause: isEn
          ? "Your current NVIDIA display driver does not support the CUDA toolkit required by Tela Engine."
          : "ไดรเวอร์การ์ดจอ NVIDIA ปัจจุบันเก่ากว่าเกณฑ์ขั้นต่ำที่เอ็นจิน CUDA ต้องการ (ต้องใช้เวอร์ชัน 570+ และแนะนำ 572.xx ขึ้นไปสำหรับ RTX 50)",
        rawLine,
        steps: isEn
          ? [
              "Update your NVIDIA Game Ready / Studio Driver to version 572.xx or newer via NVIDIA App or nvidia.com.",
              "Restart your PC once after updating the driver, then launch Tela Studio Pro again.",
            ]
          : [
              "อัปเดตไดรเวอร์การ์ดจอ NVIDIA เป็นเวอร์ชัน 572.xx ขึ้นไป (ผ่านแอป NVIDIA App หรือเว็บไซต์ nvidia.com)",
              "รีสตาร์ทเครื่องคอมพิวเตอร์ 1 ครั้งหลังอัปเดตเสร็จ แล้วเปิดโปรแกรมใช้งานใหม่",
            ],
      };
    }

    // 6. Warm Engine (`tela serve`) error
    if (low.includes("warm engine") || low.includes("tela serve")) {
      return {
        badge: "WARM ENGINE",
        headline: isEn
          ? "Background Warm Engine encountered an error"
          : "ระบบค้างโมเดลเบื้องหลัง (Warm Engine) ขัดข้อง",
        cause: isEn
          ? "The persistent background engine ran out of VRAM while switching checkpoints or stalled before becoming ready."
          : "เซิร์ฟเวอร์ Warm Engine เบื้องหลังสลับโมเดลไม่ทันหรือมี VRAM ค้างจากการเรนเดอร์รอบก่อนหน้า",
        rawLine,
        steps: isEn
          ? [
              "Click the button below to turn off Warm Mode and release all cached GPU VRAM immediately.",
              "Click Render again in standard CLI mode.",
            ]
          : [
              "กดปุ่มด้านล่างเพื่อปิดโหมด 🔥 Warm และคืนพื้นที่ VRAM ทั้งหมดทันที",
              "กดปุ่ม 🚀 เรนเดอร์ ใหม่อีกครั้งได้เลย",
            ],
        quickFixLabel: isEn ? "🧹 Turn Off Warm Mode & Free VRAM" : "🧹 ปิดโหมด Warm & คืน VRAM ทันที",
        quickFix: async () => {
          const res = await fetch("/api/warm/toggle", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ enabled: false }),
          });
          const data = await res.json().catch(() => ({}));
          if (data?.warm_status) applyWarmStatus(data.warm_status);
          return isEn
            ? "✓ Warm Mode turned off & GPU VRAM freed — ready to render!"
            : "✓ ปิดโหมด Warm และคืนพื้นที่ VRAM เรียบร้อย — กดเรนเดอร์ใหม่ได้เลย!";
        },
      };
    }

    // 7. Folder write permission / locked output file
    if (
      low.includes("permission denied") ||
      low.includes("errno 13") ||
      low.includes("access is denied") ||
      low.includes("cannot write")
    ) {
      return {
        badge: "FILE PERMISSION",
        headline: isEn
          ? "Windows blocked writing to the output/program folder"
          : "โฟลเดอร์ติดสิทธิ์บล็อกการเขียนไฟล์ของ Windows",
        cause: isEn
          ? "The program is placed inside a protected Windows folder (such as C:\\Program Files) or the target file is locked by another media player/editor."
          : "โฟลเดอร์โปรแกรมอาจวางอยู่ในพื้นที่ที่ Windows จำกัดสิทธิ์เขียน (เช่น C:\\Program Files) หรือไฟล์ปลายทางกำลังถูกเปิดค้างอยู่ในโปรแกรมอื่น",
        rawLine,
        steps: isEn
          ? [
              "Move Tela_studio_pro_portable to a normal drive folder such as D:\\Tela_studio_pro_portable.",
              "Or click below to choose a writable Outputs folder.",
            ]
          : [
              "แนะนำให้วางโฟลเดอร์โปรแกรมไว้ในพาร์ทิชันปกติ เช่น D:\\Tela_studio_pro_portable (หลีกเลี่ยง C:\\Program Files)",
              "หรือกดปุ่มด้านล่างเพื่อเลือกโฟลเดอร์ Outputs ใหม่ที่เขียนไฟล์ได้อิสระ",
            ],
        quickFixLabel: isEn ? "📁 Check Folder Settings" : "📁 เปิดตั้งค่าโฟลเดอร์เก็บผลงาน",
        quickFix: () => {
          errorDoctorDialog?.close();
          openSystemSettingsDialog({ initialTab: "paths" });
          return "";
        },
      };
    }

    // 8. Corrupted / incomplete .safetensors model download
    if (
      low.includes("unexpected eof") ||
      low.includes("deserializ") ||
      low.includes("header too large") ||
      low.includes("invalid safetensors") ||
      low.includes("corrupt")
    ) {
      return {
        badge: "CORRUPTED FILE",
        headline: isEn
          ? "A model file (.safetensors) appears incomplete or corrupted"
          : "ไฟล์โมเดล (.safetensors) โหลดมาไม่สมบูรณ์หรือไฟล์เสียหาย",
        cause: isEn
          ? "An interrupted download or disk error left a truncated .safetensors file."
          : "ไฟล์โมเดลบางตัวอาจดาวน์โหลดค้างหรือเสียหายระหว่างเน็ตหลุด ทำให้เอ็นจินอ่านหัวไฟล์ไม่ได้",
        rawLine,
        steps: isEn
          ? [
              "Delete the corrupted .safetensors file mentioned in the error box above.",
              "Re-download it cleanly from '⚙ System Settings → ⬇ Download Models'.",
            ]
          : [
              "ลบไฟล์ .safetensors ตัวที่แจ้งชื่ออยู่ในกรอบข้อความ Error ด้านบนออก",
              "กดดาวน์โหลดใหม่อีกครั้งผ่านเมนู '⚙ ตั้งค่าระบบ → ⬇ ดาวน์โหลดโมเดล'",
            ],
        quickFixLabel: isEn ? "⬇ Open Model Download Center" : "⬇ เปิดหน้าดาวน์โหลดโมเดล",
        quickFix: () => {
          errorDoctorDialog?.close();
          openSystemSettingsDialog({ initialTab: "downloads" });
          return "";
        },
      };
    }

    // 9. General fallback diagnosis
    return {
      badge: "RENDER ERROR",
      headline: isEn
        ? "Render stopped due to a parameter or engine error"
        : "การเรนเดอร์หยุดลงเนื่องจากค่าพารามิเตอร์หรือข้อจำกัดของโมเดล",
      cause: isEn
        ? "A combination of active parameters, reference media, or custom settings was rejected by the inference engine. Check the technical message below for exact details."
        : "เกิดจากค่าพารามิเตอร์บางตัว, ไฟล์อ้างอิง หรือโหมดเสริมที่เปิดใช้งานอยู่ขัดกับข้อกำหนดของโมเดล (ดูบรรทัดแจ้งเตือนจากเอ็นจินด้านล่าง)",
      rawLine,
      steps: isEn
        ? [
            "Try selecting one of the 14 built-in Presets (top-left) so all parameters are paired automatically.",
            "Click '🧹 Free VRAM' below if GPU memory was stuck from a previous job.",
            "If the error persists, click '📋 Copy Diagnostic Report' and send it to the Khumsub Reel page.",
          ]
        : [
            "ลองคลิกเลือก '⭐ Preset ค่าที่ชอบ' มาตรฐานด้านซ้ายบน เพื่อให้ระบบตั้งค่าพารามิเตอร์ที่เข้ากัน 100% ให้อัตโนมัติ",
            "กดปุ่ม '🧹 ล้าง VRAM ที่ค้าง' ด้านล่าง เผื่อมีหน่วยความจำค้างจากรอบก่อน",
            "หากยังพบปัญหา กดปุ่ม '📋 คัดลอกรายละเอียดแจ้งปัญหา' ด้านล่างเพื่อส่งให้เพจ Khumsub Reel ช่วยตรวจได้ทันที",
          ],
      quickFixLabel: isEn ? "🧹 Free Cached GPU VRAM" : "🧹 ล้างพื้นที่ VRAM ที่ค้างทันที",
      quickFix: async () => {
        await fetch("/api/warm/free", { method: "POST" }).catch(() => {});
        return isEn ? "✓ Freed cached GPU VRAM." : "✓ ล้างพื้นที่ VRAM ที่ค้างเรียบร้อยแล้ว";
      },
    };
  }

  function openErrorDoctorDialog() {
    if (!errorDoctorDialog) return;
    const snap = lastErrorDoctorSnap || {
      phase_text: $("#phase-text")?.textContent || "",
      error: "",
      logs: ($("#live-log")?.textContent || "").split("\n").slice(-30),
    };
    const diag = diagnoseRenderError(snap);
    if ($("#err-doc-badge")) $("#err-doc-badge").textContent = diag.badge;
    if ($("#err-doc-headline")) $("#err-doc-headline").textContent = diag.headline;
    if ($("#err-doc-cause-text")) $("#err-doc-cause-text").textContent = diag.cause;

    const rawEl = $("#err-doc-raw-line");
    if (rawEl) {
      if (diag.rawLine) {
        rawEl.textContent = diag.rawLine;
        rawEl.hidden = false;
      } else {
        rawEl.textContent = "";
        rawEl.hidden = true;
      }
    }

    const stepsOl = $("#err-doc-steps");
    if (stepsOl) {
      stepsOl.innerHTML = "";
      for (const stTxt of diag.steps || []) {
        const li = document.createElement("li");
        li.textContent = stTxt;
        stepsOl.appendChild(li);
      }
    }

    const qfRow = $("#err-doc-quickfix-row");
    const qfBtn = $("#btn-err-doc-quickfix");
    const qfFb = $("#err-doc-quickfix-feedback");
    if (qfFb) {
      qfFb.textContent = "";
      qfFb.hidden = true;
    }
    if (qfRow && qfBtn && typeof diag.quickFix === "function" && diag.quickFixLabel) {
      activeQuickFixHandler = diag.quickFix;
      qfBtn.textContent = diag.quickFixLabel;
      qfBtn.disabled = false;
      qfRow.hidden = false;
    } else {
      activeQuickFixHandler = null;
      if (qfRow) qfRow.hidden = true;
    }

    if (!errorDoctorDialog.open) {
      errorDoctorDialog.showModal();
    }
  }

  btnErrorDoctor?.addEventListener("click", openErrorDoctorDialog);

  $("#btn-err-doc-quickfix")?.addEventListener("click", async () => {
    if (typeof activeQuickFixHandler !== "function") return;
    const qfBtn = $("#btn-err-doc-quickfix");
    const qfFb = $("#err-doc-quickfix-feedback");
    if (qfBtn) qfBtn.disabled = true;
    try {
      const msg = await activeQuickFixHandler();
      if (msg && qfFb) {
        qfFb.textContent = msg;
        qfFb.hidden = false;
      }
    } catch (err) {
      if (qfFb) {
        qfFb.textContent = "✖ " + (err?.message || "Error");
        qfFb.hidden = false;
      }
    } finally {
      if (qfBtn) qfBtn.disabled = false;
    }
  });

  $("#btn-err-doc-copy")?.addEventListener("click", async () => {
    const btn = $("#btn-err-doc-copy");
    const isEn = window.TelaI18n?.getLang() === "en";
    const snap = lastErrorDoctorSnap || {};
    const gpuTxt = $("#gpu-badge")?.textContent?.trim() || "-";
    const vramTxt = $("#hw-vram-txt")?.textContent?.trim() || "-";
    const ramTxt = $("#hw-ram-txt")?.textContent?.trim() || "-";
    const uiVer = state.uiVersion || "1.3.5";
    const telaVer = state.telaVersion || "0.5.26";
    const ckpt = $("#checkpoint-select")?.value || "-";
    const upSel = $("#native-upscaler-select")?.value || "off";
    const sz = $("#size-input")?.value || "-";
    const vramLim = $("#vram-select")?.value || "auto";
    const rawTail = (Array.isArray(snap.logs) ? snap.logs.slice(-8) : [])
      .join("\n")
      .replace(/AIzaSy[0-9A-Za-z_-]+/g, "[REDACTED]")
      .replace(/hf_[0-9A-Za-z]+/g, "[REDACTED]");

    const report = [
      `[Tela Studio Pro UI v${uiVer} · Tela ${telaVer}]`,
      `GPU: ${gpuTxt} | VRAM: ${vramTxt} (Limit: ${vramLim}) | RAM: ${ramTxt}`,
      `Mode: ${state.tab} | Checkpoint: ${ckpt} | Size: ${sz} | Upscaler: ${upSel} | Warm: ${state.warmEngine ? "ON" : "OFF"}`,
      `Status: ${snap.phase_text || $("#phase-text")?.textContent || "-"}`,
      `Log:\n${rawTail || extractRawErrorLine(snap) || "-"}`,
    ].join("\n");

    try {
      await navigator.clipboard.writeText(report);
      if (btn) {
        const orig = btn.textContent;
        btn.textContent = isEn ? "✓ Copied Report!" : "✓ คัดลอกรายงานแล้ว!";
        setTimeout(() => {
          btn.textContent = orig;
        }, 1600);
      }
    } catch {}
  });

  async function pollRenderStatus(isInitialSync = false) {
    if (state.serverShutDown) return;
    try {
      const res = await fetch("/api/status");
      const s = await res.json();

      $("#phase-text").textContent = s.phase_text || "พร้อมเรนเดอร์";
      const led = $("#status-led");
      led.className =
        "status-led" +
        (s.running ? " is-running" : s.phase === "done" ? " is-done" : s.phase === "error" ? " is-error" : "");

      const prog = $("#render-progress");
      if (s.running && (s.phase === "load" || s.phase === "encode")) {
        prog.removeAttribute("value"); // Indeterminate animation
        $("#progress-pct").textContent = `${s.percent || 0}%`;
      } else {
        prog.value = s.percent || 0;
        $("#progress-pct").textContent = `${s.percent || 0}%`;
      }

      $("#meta-elapsed").textContent = fmtMMSS(s.elapsed_s);
      $("#meta-speed").textContent = s.sec_per_step != null ? s.sec_per_step.toFixed(1) : "--";

      $("#btn-start-render").disabled = s.running;
      $("#btn-start-render").textContent = s.running ? "⏳ เรนเดอร์..." : "🚀 เรนเดอร์";
      const stopRenderBtn = $("#btn-stop-render");
      if (stopRenderBtn) {
        stopRenderBtn.disabled = !s.running;
        stopRenderBtn.hidden = !s.running;
      }
      syncErrorDoctorButtonFromStatus(s);

      const liveImg = $("#stage-live-preview");
      const prevBadge = $("#live-preview-badge");
      const liveSeq = Number(s.live_preview_seq || 0);
      const isEn = window.TelaI18n?.getLang() === "en";
      if (s.running && state.livePreview && s.using_warm_engine) {
        syncStageLivePreviewVisibility(false);
        if (prevBadge) {
          prevBadge.textContent = isEn
            ? "🔥 WARM MODE (Live Preview skipped for speed)"
            : "🔥 โหมด Warm: ข้ามพรีวิวสดเพื่อเรนเดอร์ไวสุด";
          prevBadge.hidden = false;
        }
      } else if (s.running && state.livePreview && liveSeq > 0) {
        if (prevBadge) prevBadge.textContent = "🔴 LIVE PREVIEW";
        if (liveImg && liveSeq !== state.lastLivePreviewSeq) {
          state.lastLivePreviewSeq = liveSeq;
          liveImg.src = `/api/preview/live?seq=${liveSeq}`;
        }
        syncStageLivePreviewVisibility(true);
      } else {
        if (prevBadge) prevBadge.textContent = "🔴 LIVE PREVIEW";
        if (!s.running) state.lastLivePreviewSeq = 0;
        syncStageLivePreviewVisibility(false);
      }

      if (s.command) state.lastCommand = s.command;
      if (Array.isArray(s.logs) && s.logs.length > 0) {
        const pre = $("#live-log");
        const joined = s.logs.join("\n");
        if (pre.textContent !== joined) {
          pre.textContent = joined;
          if (state.autoScrollLog) pre.scrollTop = pre.scrollHeight;
        }
      }

      const isFreshStatusOutput = Boolean(s.output_url && s.output_url !== state.lastAppliedStatusOutputUrl);
      if (isFreshStatusOutput) {
        state.lastAppliedStatusOutputUrl = s.output_url;
        const statusPathLow = String(s.output_path || "").trim().toLowerCase();
        const deletedSinceRender =
          isInitialSync &&
          !s.running &&
          Array.isArray(state.recentOutputs) &&
          state.recentOutputs.length > 0 &&
          statusPathLow &&
          !state.recentOutputs.some((it) => String(it.path || "").trim().toLowerCase() === statusPathLow);
        if (!deletedSinceRender) {
          showOutputMedia(s.output_url, s.output_path, s.output_kind, s.output_size_label, {
            autoplay: false,
          });
        }
      }

      if (!s.running && s.phase === "done" && (state.wasRunning || (!isInitialSync && isFreshStatusOutput))) {
        requestAnimationFrame(() => applyStageFrameZoom());
      }

      if (state.wasRunning && !s.running && s.phase === "done") {
        if (!state.seedLocked && Number($("#seed-input")?.value) >= 0) {
          rollNewSeed();
        }
        loadModelsCatalog(false);
      }
      state.wasRunning = s.running;
    } catch {}
  }

  // -------------------------------------------------------------------------
  // Warm Engine Controls (`tela serve`) & DWD Fast Preview Selector
  // -------------------------------------------------------------------------
  function applyWarmStatus(st) {
    if (!st) return;
    state.warmStatus = st;
    state.warmEngine = Boolean(st.enabled);
    const btn = $("#btn-warm-toggle");
    const led = $("#warm-led");
    const lbl = $("#warm-btn-label");
    const freeBtn = $("#btn-warm-free");
    const optOff = $("#btn-warm-opt-off");
    const optOn = $("#btn-warm-opt-on");

    if (btn) btn.dataset.warmActive = state.warmEngine ? "true" : "false";
    if (optOff) {
      optOff.classList.toggle("is-selected", !state.warmEngine);
      optOff.setAttribute("aria-pressed", !state.warmEngine ? "true" : "false");
    }
    if (optOn) {
      optOn.classList.toggle("is-selected", state.warmEngine);
      optOn.setAttribute("aria-pressed", state.warmEngine ? "true" : "false");
    }
    if (led) {
      led.className =
        "warm-led" +
        (st.state === "ready"
          ? " is-ready"
          : st.state === "loading"
          ? " is-loading"
          : st.state === "parked"
          ? " is-parked"
          : "");
    }
    if (lbl) {
      if (!st.enabled && !st.alive) lbl.textContent = "🔥 Warm: ปิด";
      else if (st.state === "loading") lbl.textContent = "🔥 Warm: อุ่นเครื่อง...";
      else if (st.state === "ready") lbl.textContent = `🔥 Warm: พร้อม (${st.renders || 0})`;
      else if (st.state === "parked") lbl.textContent = "🔥 Warm: พัก VRAM";
      else lbl.textContent = "🔥 Warm: เปิดไว้";
    }
    if (freeBtn) {
      freeBtn.hidden = !(st.alive && st.ready && !st.parked);
    }
  }

  const warmMenuPopover = $("#warm-menu-popover");
  const warmToggleBtn = $("#btn-warm-toggle");

  function positionWarmMenuFallback() {
    if (!warmToggleBtn || !warmMenuPopover) return;
    if (typeof CSS !== "undefined" && CSS.supports && CSS.supports("position-area", "block-end")) return;
    const r = warmToggleBtn.getBoundingClientRect();
    const menuW = Math.max(warmMenuPopover.offsetWidth || 320, 300);
    const left = Math.max(8, Math.min(window.innerWidth - menuW - 8, r.left));
    const top = Math.min(window.innerHeight - 220, r.bottom + 6);
    warmMenuPopover.style.setProperty("--sys-menu-left", `${Math.round(left)}px`);
    warmMenuPopover.style.setProperty("--sys-menu-top", `${Math.round(top)}px`);
  }

  warmMenuPopover?.addEventListener("toggle", (ev) => {
    const isOpen = ev.newState === "open";
    warmToggleBtn?.setAttribute("aria-expanded", isOpen ? "true" : "false");
    if (isOpen) positionWarmMenuFallback();
  });

  async function setWarmEngineEnabled(next) {
    warmMenuPopover?.hidePopover?.();
    if (Boolean(next) === Boolean(state.warmEngine)) return;
    const ckpt = $("#checkpoint-select")?.value || "";
    try {
      const res = await fetch("/api/warm/toggle", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ enabled: Boolean(next), checkpoint: ckpt }),
      });
      const data = await res.json();
      if (data.ok && data.warm_status) {
        applyWarmStatus(data.warm_status);
        appendLogLine(
          next
            ? `🔥 เปิดโหมด Warm Engine (tela serve) — ระบบจะค้างโมเดล "${ckpt}" ไว้ในหน่วยความจำและแคชภาพเรฟอัตโนมัติ`
            : "🧊 ปิดโหมด Warm Engine และคืนหน่วยความจำทั้งหมดแล้ว"
        );
      }
    } catch (err) {
      appendLogLine(`✖ สลับโหมด Warm Engine ไม่สำเร็จ: ${err.message}`);
    }
  }

  $("#btn-warm-opt-off")?.addEventListener("click", () => setWarmEngineEnabled(false));
  $("#btn-warm-opt-on")?.addEventListener("click", () => setWarmEngineEnabled(true));

  $("#btn-warm-free")?.addEventListener("click", async () => {
    const btn = $("#btn-warm-free");
    btn.disabled = true;
    try {
      const res = await fetch("/api/warm/free", { method: "POST" });
      const data = await res.json();
      if (data.ok) {
        appendLogLine(`🧹 ${data.message || "คืนพื้นที่ VRAM ของ Warm Engine เรียบร้อยแล้ว"}`);
      }
      const wRes = await fetch("/api/warm/status");
      applyWarmStatus(await wRes.json());
    } catch {}
    btn.disabled = false;
  });

  function matchDwdAdapterValue(raw) {
    const t = (raw || "").trim();
    if (!t) return "";
    const exact = state.dwdAdapters.find((d) => d.value === t || d.name === t);
    if (exact) return exact.value;
    const low = t.toLowerCase();
    const byName = state.dwdAdapters.find((d) => d.name.toLowerCase() === low || low.endsWith(d.name.toLowerCase()));
    if (byName) return byName.value;
    const wantSteps = low.includes("2step") ? 2 : low.includes("4step") ? 4 : 0;
    if (wantSteps > 0) {
      const byStep = state.dwdAdapters.find((d) => Number(d.steps) === wantSteps);
      if (byStep) return byStep.value;
    }
    return "";
  }

  function populateDwdSelect() {
    const sel = $("#dwd-adapter-select");
    if (!sel) return;
    const prev = sel.value;
    sel.innerHTML = '<option value="">ปิด — Video VAE ปกติ</option>';
    state.dwdAdapters.forEach((d) => {
      const opt = document.createElement("option");
      opt.value = d.value;
      const eta = d.steps <= 2 ? "~15 วิ" : "~25 วิ";
      opt.textContent = `⚡ ${d.steps}-Step DWD (${eta}) · ${d.name}`;
      sel.appendChild(opt);
    });
    if (prev && state.dwdAdapters.some((d) => d.value === prev)) {
      sel.value = prev;
    }
  }

  $("#dwd-adapter-select")?.addEventListener("change", () => {
    const val = $("#dwd-adapter-select").value;
    if (!val) {
      if ($("#sampler-select")?.value === "piflow") {
        $("#sampler-select").value = state.tab === "ref2va" ? "lcm" : "euler";
      }
      if (Number($("#steps-input")?.value) <= 3) {
        const has4Step = state.loraRows.some((r) => /4step|anyflow2/i.test(r.file || ""));
        $("#steps-input").value = has4Step ? "4" : "6";
      }
      if ($("#quant-select")?.value === "int8") {
        $("#quant-select").value = "auto";
      }
      if ($("#window-select")?.value === "single") {
        $("#window-select").value = "auto";
      }
      appendLogLine(
        "🎬 ปิดโหมดพรีวิว DWD — กลับสู่โหมด Video VAE คุณภาพเต็ม (คืนค่า Sampler / Steps / Precision มาตรฐานให้อัตโนมัติแล้ว)"
      );
      return;
    }
    const found = state.dwdAdapters.find((d) => d.value === val);
    const st = found?.steps || 4;
    $("#sampler-select").value = "piflow";
    $("#steps-input").value = String(st);
    $("#shift-input").value = "12/3";
    $("#cfg-input").value = "1.0";
    setSpark(true);
    setRenderStages(1, false);
    if (state.durationS > 6) setDuration(4);
    appendLogLine(
      `⚡ เปิดโหมดพรีวิวด่วน pi-H3 DWD (${st} Steps · ข้าม Video VAE) — ปรับ Sampler=piflow · Steps=${st} · Shift=12/3 · CFG=1.0 ให้อัตโนมัติแล้ว`
    );
    updateLoraSmartBanner();
  });

  // -------------------------------------------------------------------------
  // Hardware Telemetry Polling
  // -------------------------------------------------------------------------
  async function pollHardware() {
    if (state.serverShutDown) return;
    try {
      const [res, wRes] = await Promise.all([fetch("/api/hardware"), fetch("/api/warm/status")]);
      const h = await res.json();
      const w = await wRes.json();
      applyWarmStatus(w);
      const gpuEl = $("#gpu-badge");
      if (gpuEl) gpuEl.textContent = h.gpu_name || "ไม่พบ GPU";
      $("#hw-cpu-bar").style.width = `${h.cpu_pct}%`;
      $("#hw-cpu-txt").textContent = `${h.cpu_pct}%`;

      $("#hw-ram-bar").style.width = `${h.ram_pct}%`;
      $("#hw-ram-txt").textContent = `${h.ram_used_gb.toFixed(1)}/${h.ram_total_gb.toFixed(1)}GB (${h.ram_pct}%)`;

      $("#hw-vram-bar").style.width = `${h.vram_pct}%`;
      $("#hw-vram-txt").textContent = `${h.vram_used_gb.toFixed(1)}/${h.vram_total_gb.toFixed(1)}GB (${h.vram_pct}%)`;
      if (h.vram_total_mb > 0 && state.gpuVramTotalMb !== h.vram_total_mb) {
        state.gpuVramTotalMb = h.vram_total_mb;
        if (systemSettingsDialog?.open) updateSysVramLimitBadge();
      }

      $("#hw-gpu-txt").textContent = `${h.gpu_util}% · ${h.gpu_temp}°C`;
    } catch {}
  }

  // -------------------------------------------------------------------------
  // Initial Catalog & Presets Bootstrap
  // -------------------------------------------------------------------------
  async function loadModelsCatalog(resetSelection = false) {
    const res = await fetch("/api/models");
    const data = await res.json();

    state.checkpoints = data.checkpoints || [];
    state.upscalers = data.upscalers || [];
    state.lorasCatalog = data.loras || [];
    state.dwdAdapters = data.dwd_adapters || [];
    state.quantizeSources = data.quantize_sources || [];
    state.hasOstrisVae = Boolean(data.has_ostris_image_vae);
    state.hasTaomate2k = Boolean(data.has_taomate_2k);
    state.loraDirs = data.lora_dirs || state.loraDirs;
    state.loraDirStats = data.lora_dir_stats || state.loraDirStats;
    state.defaultLoraDirs = data.default_lora_dirs || state.defaultLoraDirs;
    state.refmodsCatalog = data.refmods || [];
    state.proUnlocked = Boolean(data.pro_unlocked || data.system_settings?.pro_unlocked);
    syncProLockUI();
    if (data.warm_status) {
      applyWarmStatus(data.warm_status);
    }
    populateDwdSelect();
    if (data.system_settings) {
      state.systemSettings = { ...state.systemSettings, ...data.system_settings };
      // Restore saved UI theme (Dark / Light) across restarts & zip overwrites
      let localScheme = "";
      try {
        localScheme = normalizeThemeChoice(localStorage.getItem("color-scheme") || "");
      } catch {}
      const cfgTheme = normalizeThemeChoice(data.system_settings.ui_theme);
      if (cfgTheme) {
        applyStoredTheme(cfgTheme, false);
      } else if (localScheme) {
        applyStoredTheme(localScheme, true);
      }
      // Restore saved UI language (Thai / 100% English) without letting missing backend key overwrite localStorage
      const effLang = getEffectiveUiLanguage(data.system_settings);
      syncUiLanguageRadios(effLang);
      if (window.TelaI18n && window.TelaI18n.getLang() !== effLang) {
        window.TelaI18n.setLang(effLang);
      }
      applyUiFontScale(getEffectiveUiFontScale(data.system_settings), {
        persistLocal: false,
        persistServer: false,
      });
      applyHoverTipsPreference(getEffectiveShowHoverTips(data.system_settings), {
        persistLocal: true,
        persistServer: false,
      });
      if (Array.isArray(data.system_settings.aspect_buttons)) {
        state.aspectButtons = normalizeAspectButtonsClient(data.system_settings.aspect_buttons);
        renderAspectButtons();
      }
      syncGeminiKeyAlertUI(state.systemSettings);
      syncMainVramSelectWithSystemLimit(state.systemSettings, resetSelection);
      updateSysVramLimitBadge(state.systemSettings.vram_limit || "auto");
      // Mirror server-persisted Welcome & Optional Download choices into client state/localStorage
      if (data.system_settings.comfy_setup_mode) {
        try {
          localStorage.setItem("comfy-setup-mode", data.system_settings.comfy_setup_mode);
        } catch {}
      }
      if (typeof data.system_settings.hide_welcome_splash === "boolean") {
        try {
          localStorage.setItem("hide-welcome-splash", data.system_settings.hide_welcome_splash ? "1" : "0");
        } catch {}
      }
      if (data.system_settings.download_profile) {
        try {
          localStorage.setItem("download-profile", data.system_settings.download_profile);
        } catch {}
      }
      if (Array.isArray(data.system_settings.selected_optional_downloads) && !state.optionalDlHydrated) {
        state.optionalDlHydrated = true;
        data.system_settings.selected_optional_downloads.forEach((id) => {
          if (id) state.selectedOptionalDlIds.add(String(id));
        });
      }
    }
    if (data.output_dir) {
      const pathTxt = $("#output-path-text");
      if (pathTxt && !state.currentOutputPath) {
        pathTxt.textContent = data.output_dir.replace(/[\\/]+$/, "") + "\\";
      }
    }

    const loraBadge = $("#lora-count-badge");
    if (loraBadge) {
      loraBadge.textContent = String(state.lorasCatalog.length);
      loraBadge.title = `สแกนพบ ${state.lorasCatalog.length} ไฟล์ จาก:\n${(state.loraDirs || []).join("\n")}`;
    }

    if (data.gpu) {
      state.gpuInfo = { ...state.gpuInfo, ...data.gpu };
    }
    if (data.gpu?.name) {
      const gpuEl = $("#gpu-badge");
      if (gpuEl) gpuEl.textContent = data.gpu.name;
    }
    if (data.tela_version) {
      state.telaVersion = data.tela_version;
      const verEl = $("#hw-version-txt");
      if (verEl) verEl.textContent = `Tela ${data.tela_version}`;
    }
    if (data.ui_version) {
      state.uiVersion = data.ui_version;
      const hwUiVer = $("#hw-ui-version-txt");
      if (hwUiVer) hwUiVer.textContent = `UI v${data.ui_version}`;
    }
    populateNativeUpscalerSelect();

    const ckptBadge = $("#ckpt-count-badge");
    if (ckptBadge) {
      ckptBadge.textContent = String(state.checkpoints.length);
    }

    const ckptSel = $("#checkpoint-select");
    const prevCkpt = ckptSel.value;
    if (!resetSelection && prevCkpt && state.checkpoints.some((c) => c.name === prevCkpt)) {
      ckptSel.value = prevCkpt;
    } else {
      const pref =
        state.checkpoints.find((c) => c.name.includes("Singularity_ref2va_v2_nvfp4")) ||
        state.checkpoints.find((c) => c.name.toLowerCase().includes("singularity_ref2va")) ||
        state.checkpoints.find((c) => c.name.toLowerCase().includes("denomix_ref2va")) ||
        state.checkpoints.find((c) => c.name.toLowerCase().includes("ref2va")) ||
        state.checkpoints[0];
      if (pref) ckptSel.value = pref.name;
    }

    // Datalists for LoRA & RefMod
    const loraDl = $("#lora-datalist");
    loraDl.innerHTML = "";
    state.lorasCatalog.forEach((l) => {
      const opt = document.createElement("option");
      opt.value = l.value;
      opt.label = `${l.label} (${l.size_mb} MB)`;
      loraDl.appendChild(opt);
    });

    const rmDl = $("#refmod-datalist");
    rmDl.innerHTML = "";
    state.refmodsCatalog.forEach((r) => {
      const opt = document.createElement("option");
      opt.value = r.value;
      opt.label = `${r.name} (${r.source})`;
      rmDl.appendChild(opt);
    });

    populateHistorySelect(data.recent_outputs || []);
    if (!state.currentOutputUrl && data.recent_outputs?.length > 0) {
      const latest = data.recent_outputs[0];
      const bustUrl = latest.url.includes("?") ? latest.url : `${latest.url}?t=${latest.mtime || Date.now()}`;
      showOutputMedia(bustUrl, latest.path, latest.kind, undefined, { autoplay: false });
    }

    updateCheckpointBadges();
    syncImageEngineBoxes();
    if (Boolean($("#chk-remake-mode")?.checked)) {
      const curCkpt = $("#checkpoint-select")?.value || "";
      const vigCkpt = findViggleCheckpoint();
      if (vigCkpt && !/viggle/i.test(curCkpt)) {
        $("#checkpoint-select").value = vigCkpt.name;
        updateCheckpointBadges();
      }
    }
  }

  $("#native-upscaler-select")?.addEventListener("change", () => {
    state.autoSwitchedUpscalerFromVideo = "";
  });

  function populateNativeUpscalerSelect() {
    const sel = $("#native-upscaler-select");
    if (!sel) return;
    const isEn = window.TelaI18n?.getLang() === "en";
    let prev = sel.value || "off";
    const ckptName = ($("#checkpoint-select")?.value || "").toLowerCase();
    const isImgMode =
      state.tab === "image" ||
      ckptName.includes("ideogram") ||
      ckptName.includes("h3_image") ||
      ckptName.includes("h3-image");

    const ups = state.upscalers || [];
    const hasRelayX2 = ups.some((u) => {
      const low = (u.family || u.name || "").toLowerCase();
      return low.includes("relay") && !low.includes("x4");
    });
    const hasRelayX4 = ups.some((u) => {
      const low = (u.family || u.name || "").toLowerCase();
      return low.includes("relay") && low.includes("x4");
    });
    const hasTaomate =
      Boolean(state.hasTaomate2k) || ups.some((u) => /taomate|latent_upscaler/i.test(u.family || u.name || ""));
    const hasSeed3b = ups.some(
      (u) => (u.name || "").toLowerCase().includes("seedvr") && !(u.name || "").toLowerCase().includes("7b")
    );
    const hasSeed7b = ups.some(
      (u) => (u.name || "").toLowerCase().includes("seedvr") && (u.name || "").toLowerCase().includes("7b")
    );

    let autoTarget = "";
    if (isImgMode && hasSeed3b) {
      autoTarget = "SeedVR2 3B";
    } else if (isImgMode && hasSeed7b) {
      autoTarget = "SeedVR2 7B";
    } else if (hasRelayX2) {
      autoTarget = "RelayVSR ×2";
    } else if (!isImgMode && hasTaomate) {
      autoTarget = "TaoMate 2K";
    } else if (hasSeed3b) {
      autoTarget = "SeedVR2 3B";
    } else if (hasSeed7b) {
      autoTarget = "SeedVR2 7B";
    }

    const autoLabel = isEn
      ? `✨ Auto ×2 (${autoTarget ? `Matches model → ${autoTarget}` : "Auto-matches installed upscaler"})`
      : `✨ อัตโนมัติ ×2 (${autoTarget ? `จับคู่ตามโมเดล → ${autoTarget}` : "เลือกตัวที่เข้ากับโมเดลในเครื่องให้เอง"})`;

    const opts = [
      { value: "off", label: isEn ? "Off — Standard native size" : "ปิด — เรนเดอร์ขนาดปกติ" },
      { value: "auto:x2", label: autoLabel },
      {
        value: "relayvsr:x2",
        label: isEn
          ? `⚡ RelayVSR ×2 (Ultra-fast C++ ~3–5s${hasRelayX2 ? " · ✓ Ready" : ""})`
          : `⚡ RelayVSR ×2 (C++ เร็วพิเศษ ~3–5 วิ${hasRelayX2 ? " · ✓ พร้อมใช้" : ""})`,
      },
      {
        value: "taomate:x2",
        disabled: isImgMode,
        label: isImgMode
          ? isEn
            ? "🎬 TaoMate-RefVSR ×2 (H3 Video only)"
            : "🎬 TaoMate-RefVSR ×2 (เฉพาะงานวิดีโอ H3)"
          : isEn
            ? `🎬 TaoMate-RefVSR ×2 (2K Video Latent Upscaler${hasTaomate ? " · ✓ Ready" : ""})`
            : `🎬 TaoMate-RefVSR ×2 (2K Latent Upscaler คมกริบ${hasTaomate ? " · ✓ พร้อมใช้" : ""})`,
      },
      {
        value: "relayvsr:x4",
        label: isEn
          ? `⚡ RelayVSR ×4 (Fast 4× C++ Upscale${hasRelayX4 ? " · ✓ Ready" : ""})`
          : `⚡ RelayVSR ×4 (ขยาย 4 เท่าความเร็วสูง${hasRelayX4 ? " · ✓ พร้อมใช้" : ""})`,
      },
      {
        value: "seedvr2:x2",
        label: isEn
          ? `🔍 SeedVR2 3B ×2 (Crisp skin & hair detail${hasSeed3b ? " · ✓ Ready" : ""})`
          : `🔍 SeedVR2 3B ×2 (C++ รายละเอียดผิว/เส้นผมคมชัด${hasSeed3b ? " · ✓ พร้อมใช้" : ""})`,
      },
      {
        value: "seedvr2-7b:x2",
        label: isEn
          ? `🔍 SeedVR2 7B INT8 ×2 (Master studio detail${hasSeed7b ? " · ✓ Ready" : ""})`
          : `🔍 SeedVR2 7B INT8 ×2 (คมชัดสูงสุดระดับมาสเตอร์${hasSeed7b ? " · ✓ พร้อมใช้" : ""})`,
      },
    ];

    // Auto-switch away from video-only TaoMate when entering Still Image mode (and restore if returning untouched)
    if (isImgMode && prev === "taomate:x2") {
      state.autoSwitchedUpscalerFromVideo = "taomate:x2";
      prev = hasRelayX2 || hasSeed3b || hasSeed7b ? "auto:x2" : "off";
    } else if (!isImgMode && state.autoSwitchedUpscalerFromVideo === "taomate:x2" && (prev === "auto:x2" || prev === "off")) {
      prev = "taomate:x2";
      state.autoSwitchedUpscalerFromVideo = "";
    }

    sel.innerHTML = "";
    for (const o of opts) {
      const el = document.createElement("option");
      el.value = o.value;
      el.textContent = o.label;
      if (o.disabled) el.disabled = true;
      sel.appendChild(el);
    }
    if ([...sel.options].some((o) => o.value === prev && !o.disabled)) {
      sel.value = prev;
    } else {
      sel.value = "off";
    }
  }

  // -------------------------------------------------------------------------
  // Version Check Dialog & 1-Click Engine Updater (sfumato-ai/tela)
  // -------------------------------------------------------------------------
  const versionCheckDialog = $("#version-check-dialog");
  const updateConfirmDialog = $("#update-confirm-dialog");
  const btnCheckUpdate = $("#btn-check-update");
  const btnApplyUpdate = $("#btn-apply-update");
  const verEngineCtaWrap = $("#ver-engine-cta-wrap");
  const btnConfirmStartUpdate = $("#btn-confirm-start-update");
  const updateStatusPill = $("#ver-tela-status");
  const verProgressWrap = $("#ver-update-progress-wrap");
  const verProgressBar = $("#ver-update-progress");
  const verHighlightsWrap = $("#ver-highlights-wrap");
  const verHighlightsHeading = $("#ver-highlights-heading");
  const verHighlightsList = $("#ver-highlights-list");
  let latestUpdateInfo = null;
  let updatePollTimer = null;

  const DEFAULT_ENGINE_HIGHLIGHTS = {
    th: [
      "⚡ เรนเดอร์วิดีโอเร็วขึ้นเกือบเท่าตัว พร้อมภาพและผิวตัวละครคมชัดขึ้น",
      "🎨 สร้างภาพนิ่งและตัวหนังสือบนภาพได้สวยคมชัด (รองรับ Ideogram 4.6)",
      "🎬 ขยายวิดีโอชัดระดับ 2K ในตัว พร้อมโหมดต่อความยาวคลิปและพากย์เสียงทับ",
      "🔊 แก้ปัญหาเสียงซ่า/เสียงรบกวน และใช้แรมการ์ดจอน้อยลง เสถียรขึ้น",
    ],
    en: [
      "⚡ Nearly 2× faster video rendering with sharper character detail",
      "🎨 Crisp still images & accurate text on images (Ideogram 4.6)",
      "🎬 Built-in 2K video upscaling, seamless clip extension, and dubbing",
      "🔊 Cleaner audio without buzzing, lower GPU memory use, and better stability",
    ],
  };

  function getActiveHighlightsList(info) {
    const isEn = window.TelaI18n?.getLang() === "en";
    const arr = isEn ? info?.highlights_en || info?.highlights_th : info?.highlights_th || info?.highlights_en;
    if (Array.isArray(arr) && arr.length > 0) return arr;
    return isEn ? DEFAULT_ENGINE_HIGHLIGHTS.en : DEFAULT_ENGINE_HIGHLIGHTS.th;
  }

  function populateHighlightBullets(ulEl, items) {
    if (!ulEl) return;
    ulEl.innerHTML = "";
    for (const item of items) {
      const li = document.createElement("li");
      li.textContent = item;
      ulEl.appendChild(li);
    }
  }

  function renderReleaseHighlights(info) {
    if (!verHighlightsWrap || !verHighlightsList) return;
    const bullets = getActiveHighlightsList(info);
    const isEn = window.TelaI18n?.getLang() === "en";
    const verTxt = info?.latest_version
      ? `v${info.latest_version}`
      : state.telaVersion
      ? `v${state.telaVersion}`
      : "v0.5.25";
    if (verHighlightsHeading) {
      if (info?.has_update) {
        verHighlightsHeading.textContent = isEn
          ? `✨ What's New in ${verTxt}:`
          : `✨ สิ่งที่อัปเดตใน ${verTxt}:`;
      } else {
        verHighlightsHeading.textContent = isEn
          ? `✨ Latest Update Summary (${verTxt}):`
          : `✨ สรุปอัปเดตล่าสุด (${verTxt}):`;
      }
    }
    populateHighlightBullets(verHighlightsList, bullets);
    verHighlightsWrap.hidden = false;

    const confirmList = $("#upd-confirm-highlights-list");
    if (confirmList) {
      populateHighlightBullets(confirmList, bullets);
    }
  }

  function setEngineUpdateCtaVisible(visible, labelText = "") {
    if (verEngineCtaWrap) verEngineCtaWrap.hidden = !visible;
    if (btnApplyUpdate) {
      btnApplyUpdate.hidden = !visible;
      if (labelText) btnApplyUpdate.textContent = labelText;
    }
  }

  function formatEngineConfirmBtnLabel(info) {
    const isEn = window.TelaI18n?.getLang() === "en";
    const verTxt = info?.latest_version ? ` v${info.latest_version}` : "";
    const szTxt = info?.asset_size_mb ? ` (${info.asset_size_mb} MB)` : "";
    return isEn ? `⬆ Confirm Update${verTxt}${szTxt}` : `⬆ ยืนยันการอัปเดต${verTxt}${szTxt}`;
  }

  function formatUiConfirmBtnLabel(info) {
    const isEn = window.TelaI18n?.getLang() === "en";
    const verTxt = info?.latest_version ? ` v${info.latest_version}` : "";
    return isEn ? `⬆ Confirm Update${verTxt}` : `⬆ ยืนยันการอัปเดต${verTxt}`;
  }

  window.addEventListener("tela:langchange", () => {
    renderReleaseHighlights(latestUpdateInfo);
    renderUiPatchNotes(latestUiUpdateInfo);
    if (latestUpdateInfo?.has_update) {
      setEngineUpdateCtaVisible(true, formatEngineConfirmBtnLabel(latestUpdateInfo));
    }
    if (latestUiUpdateInfo?.has_update) {
      setUiUpdateCtaVisible(true, formatUiConfirmBtnLabel(latestUiUpdateInfo));
    }
    updateSysVramLimitBadge();
    refreshPresetUI();
    populateQuantizerControls();
    renderActiveLicensePart();
    renderDonateChannelsUI();
    if (state.downloadCatalog) {
      renderDownloadCatalogUI(state.downloadCatalog);
    }
  });

  function setUpdatePill(text, variant = "") {
    if (!updateStatusPill) return;
    updateStatusPill.className = "update-status-pill mono" + (variant ? ` ${variant}` : "");
    updateStatusPill.textContent = text || "";
  }

  async function runVersionCheck() {
    const isEn = window.TelaI18n?.getLang() === "en";
    if (btnCheckUpdate) {
      btnCheckUpdate.disabled = true;
      btnCheckUpdate.textContent = isEn ? "⏳ Checking..." : "⏳ กำลังเช็ก...";
    }
    setUpdatePill(
      isEn ? "⏳ Checking latest version automatically..." : "⏳ กำลังตรวจสอบเวอร์ชันล่าสุดอัตโนมัติ...",
      ""
    );
    try {
      const res = await fetch("/api/update/check", { method: "POST" });
      const data = await res.json();
      if (!data.ok) {
        setUpdatePill(
          (isEn ? "✖ Check failed (" : "✖ เช็กไม่สำเร็จ (") + (data.error || (isEn ? "Connection error" : "เชื่อมต่อไม่ได้")) + ")",
          "is-error"
        );
        return;
      }
      latestUpdateInfo = data;
      if (data.ui_version) {
        if ($("#hw-ui-version-txt")) $("#hw-ui-version-txt").textContent = `UI v${data.ui_version}`;
      }
      state.hasEngineUpdate = Boolean(data.has_update);
      syncGeminiKeyAlertUI(state.systemSettings);
      renderReleaseHighlights(data);

      if (data.has_update) {
        setUpdatePill(
          isEn
            ? `★ New version v${data.latest_version} ready to update`
            : `★ มีเวอร์ชันใหม่ v${data.latest_version} พร้อมให้อัปเดต`,
          "is-new-avail"
        );
        setEngineUpdateCtaVisible(true, formatEngineConfirmBtnLabel(data));
        appendLogLine(`★ พบ Tela เวอร์ชันใหม่บน GitHub: v${data.current_version} → v${data.latest_version}`);
      } else {
        setEngineUpdateCtaVisible(false);
        setUpdatePill(
          isEn ? `✓ Up to date (v${data.current_version})` : `✓ เป็นเวอร์ชันล่าสุดแล้ว (v${data.current_version})`,
          "is-up-to-date"
        );
      }
    } catch {
      setUpdatePill(
        isEn ? "✖ Offline / Unable to check version" : "✖ ออฟไลน์ / เช็กเวอร์ชันไม่ได้",
        "is-error"
      );
    } finally {
      if (btnCheckUpdate) {
        btnCheckUpdate.disabled = false;
        btnCheckUpdate.textContent = isEn ? "↻ Check Latest Version" : "↻ เช็กเวอร์ชันล่าสุด";
      }
    }
  }

  function openVersionCheckDialog() {
    renderReleaseHighlights(latestUpdateInfo);
    if (versionCheckDialog && !versionCheckDialog.open) {
      versionCheckDialog.showModal();
    }
    if (!updatePollTimer) {
      runVersionCheck();
    }
    if (!uiUpdatePollTimer) {
      runUiVersionCheck();
    }
  }

  versionCheckDialog?.addEventListener("close", () => {
    versionCheckDialog.returnValue = "";
  });

  updateConfirmDialog?.addEventListener("close", () => {
    updateConfirmDialog.returnValue = "";
  });

  // Software License & Attribution Dialog
  const licenseDialog = $("#license-dialog");
  attachDialogClosedByFallback(licenseDialog);
  let cachedLicenseData = null;
  let activeLicensePart = "combined";

  function stripThaiSummaryIfEnglish(txt) {
    if (!txt || window.TelaI18n?.getLang() !== "en") return txt;
    return txt.replace(/\n*-{10,}\nสรุปเงื่อนไขภาษาไทย[\s\S]*?(?=\n={10,}|$)/g, "");
  }

  function renderActiveLicensePart() {
    const box = $("#license-text-box");
    if (!box || !cachedLicenseData) return;
    const raw =
      activeLicensePart === "ui"
        ? cachedLicenseData.ui_license
        : activeLicensePart === "engine"
        ? cachedLicenseData.engine_license
        : cachedLicenseData.combined_license;
    box.textContent = stripThaiSummaryIfEnglish(raw || "");
  }

  async function openLicenseDialog() {
    if (!licenseDialog) return;
    if (!licenseDialog.open) {
      licenseDialog.showModal();
    }
    if (!cachedLicenseData) {
      const box = $("#license-text-box");
      if (box) box.textContent = tr("กำลังโหลดข้อมูลสิทธิ์การใช้งาน...");
      try {
        const res = await fetch("/api/license", { cache: "no-store" });
        const data = await res.json();
        if (data && data.ok) {
          cachedLicenseData = data;
        }
      } catch (err) {
        const boxErr = $("#license-text-box");
        if (boxErr) boxErr.textContent = "✖ " + err.message;
        return;
      }
    }
    renderActiveLicensePart();
  }

  $("#btn-open-license")?.addEventListener("click", openLicenseDialog);

  $$(".license-tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      activeLicensePart = btn.dataset.licPart || "combined";
      $$(".license-tab-btn").forEach((b) => {
        const on = b === btn;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
      renderActiveLicensePart();
      const box = $("#license-text-box");
      if (box) box.scrollTop = 0;
    });
  });

  $("#btn-copy-license")?.addEventListener("click", async () => {
    const box = $("#license-text-box");
    const btn = $("#btn-copy-license");
    if (!box || !btn) return;
    try {
      await navigator.clipboard.writeText(box.textContent || "");
      btn.textContent = tr("✓ คัดลอกแล้ว");
      setTimeout(() => {
        btn.textContent = tr("📋 คัดลอกข้อความ");
      }, 1400);
    } catch {}
  });

  licenseDialog?.addEventListener("close", () => {
    licenseDialog.returnValue = "";
  });

  // Voluntary Donation / Buy Me a Coffee Dialog (TrueMoney Wallet & PromptPay auto-detection)
  const donateDialog = $("#donate-dialog");
  attachDialogClosedByFallback(donateDialog);
  let donateChannels = [];
  let activeDonateChannelId = "truemoney";

  function renderDonateChannelsUI() {
    const activeWrap = $("#donate-qr-active-wrap");
    const standbyBox = $("#donate-qr-standby-box");
    const tabsBox = $("#donate-method-tabs");
    const badgeEl = $("#donate-qr-channel-badge");
    const imgEl = $("#donate-qr-img");
    const hintEl = $("#donate-qr-hint");
    if (!activeWrap || !standbyBox) return;

    if (!Array.isArray(donateChannels) || donateChannels.length === 0) {
      activeWrap.hidden = true;
      standbyBox.hidden = false;
      if (imgEl) imgEl.removeAttribute("src");
      return;
    }

    standbyBox.hidden = true;
    activeWrap.hidden = false;
    const isEn = window.TelaI18n?.getLang() === "en";
    let chosen = donateChannels.find((c) => c.id === activeDonateChannelId) || donateChannels[0];
    activeDonateChannelId = chosen.id;

    if (tabsBox) {
      tabsBox.innerHTML = "";
      if (donateChannels.length > 1) {
        tabsBox.hidden = false;
        for (const ch of donateChannels) {
          const btn = document.createElement("button");
          btn.type = "button";
          const isSel = ch.id === chosen.id;
          btn.className = "donate-method-btn" + (isSel ? " is-active" : "");
          btn.setAttribute("aria-pressed", isSel ? "true" : "false");
          btn.textContent = isEn ? ch.label_en : ch.label_th;
          btn.addEventListener("click", () => {
            activeDonateChannelId = ch.id;
            renderDonateChannelsUI();
          });
          tabsBox.appendChild(btn);
        }
      } else {
        tabsBox.hidden = true;
      }
    }

    if (badgeEl) badgeEl.textContent = isEn ? chosen.label_en : chosen.label_th;
    if (imgEl && chosen.url) imgEl.src = chosen.url;
    if (hintEl) hintEl.textContent = isEn ? chosen.hint_en : chosen.hint_th;
  }

  async function openDonateDialog() {
    if (!donateDialog) return;
    renderDonateChannelsUI();
    if (!donateDialog.open) {
      donateDialog.showModal();
    }
    try {
      const res = await fetch("/api/donation-info", { cache: "no-store" });
      const data = await res.json();
      if (data && data.ok) {
        donateChannels = Array.isArray(data.channels) ? data.channels : [];
        renderDonateChannelsUI();
      }
    } catch {
      donateChannels = [];
      renderDonateChannelsUI();
    }
  }

  $("#btn-ver-open-donate")?.addEventListener("click", openDonateDialog);

  donateDialog?.addEventListener("close", () => {
    donateDialog.returnValue = "";
  });

  btnCheckUpdate?.addEventListener("click", runVersionCheck);

  async function pollEngineUpdateProgress() {
    try {
      const res = await fetch("/api/update/status");
      const st = await res.json();
      if (st.running && verProgressWrap && verProgressBar) {
        verProgressWrap.hidden = false;
        verProgressBar.value = Number(st.percent || 0);
      }
      if (st.message) {
        const cls = st.phase === "done" ? "is-up-to-date" : st.phase === "error" ? "is-error" : "is-new-avail";
        setUpdatePill(st.message, cls);
      }
      if (!st.running) {
        if (updatePollTimer) {
          clearInterval(updatePollTimer);
          updatePollTimer = null;
        }
        if (verProgressWrap) verProgressWrap.hidden = true;
        if (btnCheckUpdate) btnCheckUpdate.disabled = false;
        if (btnApplyUpdate) btnApplyUpdate.disabled = false;
        if (st.phase === "done") {
          setEngineUpdateCtaVisible(false);
          state.hasEngineUpdate = false;
          syncGeminiKeyAlertUI(state.systemSettings);
          if (latestUpdateInfo && st.new_version) {
            latestUpdateInfo.current_version = st.new_version;
            latestUpdateInfo.has_update = false;
            renderReleaseHighlights(latestUpdateInfo);
          }
          appendLogLine(`🎉 อัปเดตเอ็นจินเป็น Tela v${st.new_version} เรียบร้อยพร้อมใช้งานทันที!`);
          await Promise.all([loadModelsCatalog(false), loadPresetsCatalog()]);
          if (Array.isArray(st.added_presets) && st.added_presets.length > 0) {
            appendLogLine(`⭐ เพิ่ม Preset ใหม่จาก Tela อัตโนมัติ (${st.added_presets.length} รายการ): ${st.added_presets.join(", ")}`);
          }
        } else if (st.phase === "error") {
          appendLogLine(`✖ อัปเดตเอ็นจินไม่สำเร็จ: ${st.error}`);
          alert(st.message || st.error);
        }
      }
    } catch {}
  }

  async function executeEngineUpdate() {
    if (!btnApplyUpdate) return;
    btnApplyUpdate.disabled = true;
    if (btnCheckUpdate) btnCheckUpdate.disabled = true;
    try {
      const res = await fetch("/api/update/apply", { method: "POST" });
      const data = await res.json();
      if (!data.ok) {
        alert(data.error || "ไม่สามารถเริ่มอัปเดตได้");
        btnApplyUpdate.disabled = false;
        if (btnCheckUpdate) btnCheckUpdate.disabled = false;
        return;
      }
      if (verProgressWrap && verProgressBar) {
        verProgressWrap.hidden = false;
        verProgressBar.value = 2;
      }
      appendLogLine(`⬇ เริ่มดาวน์โหลดและอัปเดตเอ็นจิน Tela เป็น v${data.target_version}...`);
      if (updatePollTimer) clearInterval(updatePollTimer);
      updatePollTimer = setInterval(pollEngineUpdateProgress, 600);
      pollEngineUpdateProgress();
    } catch (err) {
      alert("เชื่อมต่อเซิร์ฟเวอร์ไม่สำเร็จ: " + err.message);
      btnApplyUpdate.disabled = false;
      if (btnCheckUpdate) btnCheckUpdate.disabled = false;
    }
  }

  btnApplyUpdate?.addEventListener("click", () => {
    executeEngineUpdate();
  });

  btnConfirmStartUpdate?.addEventListener("click", async () => {
    updateConfirmDialog?.close("confirm");
    await executeEngineUpdate();
  });

  // -------------------------------------------------------------------------
  // Lightweight UI Patch Updater (pong159/Tela-Studio-Pro-Portable ui_manifest.json)
  // -------------------------------------------------------------------------
  let latestUiUpdateInfo = null;
  let uiUpdatePollTimer = null;

  const btnSysCheckUiUpdate = $("#btn-sys-check-ui-update");
  const btnSysApplyUiUpdate = $("#btn-sys-apply-ui-update");
  const btnVerCheckUiUpdate = $("#btn-check-ui-update");
  const btnVerApplyUiUpdate = $("#btn-apply-ui-update");
  const verUiCtaWrap = $("#ver-ui-cta-wrap");

  function setUiUpdateCtaVisible(visible, labelText = "") {
    if (verUiCtaWrap) verUiCtaWrap.hidden = !visible;
    [btnSysApplyUiUpdate, btnVerApplyUiUpdate].filter(Boolean).forEach((b) => {
      b.hidden = !visible;
      if (labelText) b.textContent = labelText;
    });
  }

  function setUiUpdatePills(text, variant = "") {
    for (const sel of ["#sys-ui-upd-status", "#ver-ui-status"]) {
      const el = $(sel);
      if (!el) continue;
      el.className = "update-status-pill mono" + (variant ? ` ${variant}` : "");
      el.textContent = text || "";
    }
  }

  function setUiVersionBadges(verStr) {
    if (!verStr) return;
    state.uiVersion = verStr;
    if ($("#sys-ui-ver-current")) $("#sys-ui-ver-current").textContent = `v${verStr}`;
    if ($("#hw-ui-version-txt")) $("#hw-ui-version-txt").textContent = `UI v${verStr}`;
  }

  function setUiProgressBars(visible, pct = 0) {
    for (const [wrapSel, barSel] of [
      ["#sys-ui-upd-progress-wrap", "#sys-ui-upd-progress"],
      ["#ver-ui-progress-wrap", "#ver-ui-progress"],
    ]) {
      const w = $(wrapSel);
      const b = $(barSel);
      if (w) w.hidden = !visible;
      if (b && visible) b.value = Number(pct || 0);
    }
  }

  function simplifyUiBulletText(rawLine) {
    let s = String(rawLine || "").trim();
    if (!s) return "";
    // Strip trailing parenthetical technical explanations so bullets stay short & 1-line
    s = s.replace(/\s*\([^()]{12,}\)\s*/g, " ").replace(/\s{2,}/g, " ").trim();
    // Trim detailed technical clause after colon if the lead summary is already clear
    const colonIdx = s.indexOf(": ");
    if (colonIdx >= 14) {
      s = s.slice(0, colonIdx).trim();
    }
    return s;
  }

  function getConciseCurrentUiHighlights(isEn) {
    return isEn
      ? [
          "🛠️ Smart Error Doctor button next to Render explains causes & 1-click fixes",
          "🔄 Automatic version check on open + ★ Confirm Update button",
          "🎬 Fixed TaoMate 2K on 4-Bit models & auto VRAM guard on ≤16 GB GPUs",
          "⭐ Grouped 14 easy Presets, Ideogram Thai converter & cleaner UI controls",
        ]
      : [
          "🛠️ ปุ่ม 'ดูสาเหตุ & วิธีแก้' ข้างปุ่มเรนเดอร์ แปล Error และกดแก้ได้ในคลิกเดียว",
          "🔄 หน้าเช็คเวอร์ชั่นตรวจให้อัตโนมัติทันที พร้อมดาวกะพริบเมื่อมีอัปเดตใหม่",
          "🎬 แก้บัก TaoMate 2K บนโมเดล 4-Bit และคุม VRAM อัตโนมัติกัน Error 13",
          "⭐ จัดหมวดหมู่ 14 Preset ใหม่ แปลงไทย → Ideogram และปุ่มกระชับขึ้น",
        ];
  }

  function renderUiPatchNotes(info) {
    const isEn = window.TelaI18n?.getLang() === "en";
    const notes = isEn ? info?.notes_en || info?.notes_th : info?.notes_th || info?.notes_en;
    const changedFiles = Array.isArray(info?.changed_files) ? info.changed_files : [];
    const hasNotes = Array.isArray(notes) && notes.length > 0;
    const showBox = Boolean(info && (hasNotes || changedFiles.length > 0 || !info?.has_update));
    const verTxt = info?.latest_version ? `v${info.latest_version}` : `v${state.uiVersion || "1.3.5"}`;

    for (const [wrapSel, headSel, listSel] of [
      ["#sys-ui-notes-wrap", "#sys-ui-notes-heading", "#sys-ui-notes-list"],
      ["#ver-ui-highlights-wrap", "#ver-ui-highlights-heading", "#ver-ui-highlights-list"],
    ]) {
      const wrap = $(wrapSel);
      const head = $(headSel);
      const list = $(listSel);
      if (!wrap || !list) continue;
      if (!showBox) {
        wrap.hidden = true;
        continue;
      }
      if (head) {
        head.textContent = info?.has_update
          ? (isEn ? `✨ New UI Update (${verTxt}):` : `✨ สรุปอัปเดตใหม่ (${verTxt}):`)
          : (isEn ? `✨ Latest Update Summary (${verTxt}):` : `✨ สรุปอัปเดตล่าสุด (${verTxt}):`);
      }
      const bullets = !info?.has_update
        ? getConciseCurrentUiHighlights(isEn)
        : hasNotes
          ? notes.map(simplifyUiBulletText).filter(Boolean).slice(0, 4)
          : changedFiles.slice(0, 4).map((f) => (isEn ? `Updated: ${f}` : `อัปเดตไฟล์: ${f}`));
      populateHighlightBullets(list, bullets);
      wrap.hidden = false;
    }

    const hintEl = $("#ver-ui-files-hint");
    if (hintEl) {
      if (changedFiles.length > 0) {
        const kbTxt = info?.total_kb ? ` (${info.total_kb} KB)` : "";
        const restartTxt = info?.needs_restart
          ? (isEn ? " · Auto-restarts server" : " · รีสตาร์ทเซิร์ฟเวอร์อัตโนมัติ")
          : (isEn ? " · Instant reload" : " · รีเฟรชหน้าเว็บใช้งานได้ทันที");
        hintEl.textContent =
          (isEn ? `Files to update (${changedFiles.length})${kbTxt}: ` : `ไฟล์ที่จะอัปเดต (${changedFiles.length} ไฟล์)${kbTxt}: `) +
          changedFiles.join(", ") +
          restartTxt;
        hintEl.hidden = false;
      } else {
        hintEl.textContent = "";
        hintEl.hidden = true;
      }
    }
  }

  async function runUiVersionCheck({ silent = false } = {}) {
    const checkBtns = [btnSysCheckUiUpdate, btnVerCheckUiUpdate].filter(Boolean);
    const applyBtns = [btnSysApplyUiUpdate, btnVerApplyUiUpdate].filter(Boolean);
    const isEn = window.TelaI18n?.getLang() === "en";

    if (!silent) {
      checkBtns.forEach((b) => {
        b.disabled = true;
        b.textContent = isEn ? "⏳ Checking..." : "⏳ กำลังเช็ก...";
      });
      setUiUpdatePills(
        isEn ? "⏳ Checking latest version automatically..." : "⏳ กำลังตรวจสอบเวอร์ชันล่าสุดอัตโนมัติ...",
        ""
      );
    }

    try {
      const res = await fetch("/api/ui-update/check", { method: "POST" });
      const data = await res.json();
      if (!data.ok) {
        if (!silent) {
          setUiUpdatePills(
            (isEn ? "✖ Check failed (" : "✖ เช็กอัปเดต UI ไม่สำเร็จ (") + (data.error || "Error") + ")",
            "is-error"
          );
        }
        return;
      }
      latestUiUpdateInfo = data;
      if (data.current_version) {
        setUiVersionBadges(data.current_version);
      }
      state.hasUiUpdate = Boolean(data.has_update);
      syncGeminiKeyAlertUI(state.systemSettings);
      renderUiPatchNotes(data);

      if (data.has_update) {
        const fCnt = (data.changed_files || []).length;
        const kbTxt = data.total_kb ? ` · ${data.total_kb} KB` : "";
        setUiUpdatePills(
          isEn
            ? `★ New UI update v${data.latest_version} available (${fCnt} file${fCnt === 1 ? "" : "s"}${kbTxt})`
            : `★ มีอัปเดต UI ใหม่ v${data.latest_version} พร้อมติดตั้ง (${fCnt} ไฟล์${kbTxt})`,
          "is-new-avail"
        );
        setUiUpdateCtaVisible(true, formatUiConfirmBtnLabel(data));
        if (!silent) {
          appendLogLine(`★ พบอัปเดต UI ใหม่บนหน้าแรก GitHub: v${data.current_version} → v${data.latest_version} (${fCnt} ไฟล์)`);
        }
      } else {
        setUiUpdateCtaVisible(false);
        setUiUpdatePills(
          isEn
            ? `✓ UI is up to date (v${data.current_version})`
            : `✓ หน้าเว็บ UI เป็นเวอร์ชันล่าสุดแล้ว (v${data.current_version})`,
          "is-up-to-date"
        );
      }
    } catch {
      if (!silent) {
        setUiUpdatePills(
          isEn ? "✖ Offline / Unable to check GitHub" : "✖ ออฟไลน์ / เช็กอัปเดต UI จาก GitHub ไม่ได้",
          "is-error"
        );
      }
    } finally {
      if (!silent) {
        checkBtns.forEach((b) => {
          b.disabled = false;
          b.textContent = isEn ? "↻ Check UI Update" : "↻ เช็กอัปเดต UI";
        });
      }
    }
  }

  async function waitForServerRestartAndReload() {
    const t0 = Date.now();
    await new Promise((r) => setTimeout(r, 1400));
    while (Date.now() - t0 < 22000) {
      try {
        const res = await fetch("/api/hardware", { cache: "no-store" });
        if (res.ok) {
          window.location.reload();
          return;
        }
      } catch {}
      await new Promise((r) => setTimeout(r, 650));
    }
    window.location.reload();
  }

  async function pollUiUpdateProgress() {
    try {
      const res = await fetch("/api/ui-update/status", { cache: "no-store" });
      const st = await res.json();
      if (st.running) {
        setUiProgressBars(true, st.percent || 10);
      }
      if (st.message) {
        const cls = st.phase === "done" ? "is-up-to-date" : st.phase === "error" ? "is-error" : "is-new-avail";
        setUiUpdatePills(st.message, cls);
      }
      if (!st.running) {
        if (uiUpdatePollTimer) {
          clearInterval(uiUpdatePollTimer);
          uiUpdatePollTimer = null;
        }
        setUiProgressBars(false, 0);
        [btnSysCheckUiUpdate, btnVerCheckUiUpdate, btnSysApplyUiUpdate, btnVerApplyUiUpdate]
          .filter(Boolean)
          .forEach((b) => {
            b.disabled = false;
          });
        if (st.phase === "done") {
          setUiUpdateCtaVisible(false);
          state.hasUiUpdate = false;
          if (st.new_version) {
            setUiVersionBadges(st.new_version);
          }
          syncGeminiKeyAlertUI(state.systemSettings);
          appendLogLine(`🎉 อัปเดตหน้าเว็บ UI เป็น v${st.new_version} สำเร็จ!`);
          if (st.needs_restart) {
            await waitForServerRestartAndReload();
          } else {
            setTimeout(() => window.location.reload(), 950);
          }
        } else if (st.phase === "error") {
          appendLogLine(`✖ อัปเดต UI ไม่สำเร็จ: ${st.error}`);
          alert(st.message || st.error);
        }
      }
    } catch {
      // Server may already be restarting after applying a .py patch
    }
  }

  async function executeUiUpdate() {
    const checkBtns = [btnSysCheckUiUpdate, btnVerCheckUiUpdate].filter(Boolean);
    const applyBtns = [btnSysApplyUiUpdate, btnVerApplyUiUpdate].filter(Boolean);
    [...checkBtns, ...applyBtns].forEach((b) => {
      b.disabled = true;
    });
    try {
      const res = await fetch("/api/ui-update/apply", { method: "POST" });
      const data = await res.json();
      if (!data.ok) {
        alert(data.error || "ไม่สามารถเริ่มอัปเดต UI ได้");
        [...checkBtns, ...applyBtns].forEach((b) => {
          b.disabled = false;
        });
        return;
      }
      setUiProgressBars(true, 5);
      appendLogLine(`⬇ เริ่มดาวน์โหลดไฟล์อัปเดต UI v${data.target_version} (${data.file_count} ไฟล์)...`);
      if (uiUpdatePollTimer) clearInterval(uiUpdatePollTimer);
      uiUpdatePollTimer = setInterval(pollUiUpdateProgress, 500);
      pollUiUpdateProgress();
    } catch (err) {
      alert("เชื่อมต่อเซิร์ฟเวอร์ไม่สำเร็จ: " + err.message);
      [...checkBtns, ...applyBtns].forEach((b) => {
        b.disabled = false;
      });
    }
  }

  btnSysCheckUiUpdate?.addEventListener("click", () => runUiVersionCheck({ silent: false }));
  btnVerCheckUiUpdate?.addEventListener("click", () => runUiVersionCheck({ silent: false }));
  btnSysApplyUiUpdate?.addEventListener("click", executeUiUpdate);
  btnVerApplyUiUpdate?.addEventListener("click", executeUiUpdate);

  // -------------------------------------------------------------------------
  // Welcome Splash Screen & Automatic Model Downloader (Required + Optional)
  // -------------------------------------------------------------------------
  const welcomeSplashDialog = $("#welcome-splash-dialog");
  attachDialogClosedByFallback(welcomeSplashDialog);
  let dlPollTimer = null;
  let lastDlRunning = false;
  let lastCompletedItemsCount = 0;

  function syncHfTokenStatusUI(cfg = state.systemSettings) {
    const inp = $("#sys-hf-token-input");
    const clrBtn = $("#btn-clear-hf-token");
    const hasTok = Boolean(cfg?.has_hf_token);
    const masked = cfg?.hf_token_masked || "";
    if (inp) {
      inp.classList.toggle("is-token-saved", hasTok);
      if (!inp.value) {
        inp.placeholder = hasTok
          ? `✓ บันทึก HF Token ไว้แล้ว (${masked}) — วางใหม่หากต้องการเปลี่ยน`
          : "วางรหัส hf_... จาก huggingface.co/settings/tokens";
      }
    }
    if (clrBtn) clrBtn.hidden = !hasTok;
  }

  function formatSizeLabel(bytesNum) {
    const b = Number(bytesNum || 0);
    if (b >= 950_000_000) {
      return `${(b / 1e9).toFixed(2)} GB`;
    }
    return `${Math.max(1, Math.round(b / 1e6))} MB`;
  }

  function formatEtaFromSecondsAndClock(sec, clockStr, running, phase) {
    const isEn = window.TelaI18n?.getLang() === "en";
    if (!running) {
      if (phase === "done") return isEn ? "Completed ✓" : "ดาวน์โหลดเสร็จสมบูรณ์ ✓";
      if (phase === "stopped") return isEn ? "Paused — click Resume anytime" : "หยุดพักไว้ — กดโหลดต่อได้ทันที";
      if (phase === "error") return isEn ? "Download error" : "เกิดข้อผิดพลาด";
      return "";
    }
    if (sec == null || !Number.isFinite(sec) || sec < 0) {
      return isEn ? "ETA: Calculating..." : "คาดว่าจะเสร็จ: กำลังคำนวณ...";
    }
    let remTxt = "";
    if (sec < 60) {
      remTxt = isEn ? `~${sec}s left` : `อีก ~${sec} วินาที`;
    } else if (sec < 3600) {
      const m = Math.floor(sec / 60);
      const r = sec % 60;
      remTxt = isEn ? `~${m}m ${r}s left` : `อีก ~${m} นาที ${r} วิ`;
    } else {
      const h = Math.floor(sec / 3600);
      const m = Math.round((sec % 3600) / 60);
      remTxt = isEn ? `~${h}h ${m}m left` : `อีก ~${h} ชม. ${m} นาที`;
    }
    const clock = clockStr ? (isEn ? ` (~${clockStr})` : ` (เสร็จ ~${clockStr})`) : "";
    return isEn ? `ETA: ${remTxt}${clock}` : `คาดว่าจะเสร็จ: ${remTxt}${clock}`;
  }

  function getActiveDownloadProfile() {
    const splashOpen = Boolean(welcomeSplashDialog?.open);
    const sel = splashOpen ? $("#splash-dl-profile-select") : $("#sys-dl-profile-select");
    return sel?.value || state.downloadCatalog?.profile || state.systemSettings.download_profile || "";
  }

  function syncSplashDontShowCheckboxes(checked, persist = true) {
    const val = Boolean(checked);
    const c1 = $("#chk-splash-dont-show");
    const c2 = $("#chk-splash-dont-show-2");
    if (c1) c1.checked = val;
    if (c2) c2.checked = val;
    state.systemSettings.hide_welcome_splash = val;
    if (persist) {
      try {
        localStorage.setItem("hide-welcome-splash", val ? "1" : "0");
      } catch {}
      fetch("/api/ui-prefs", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ hide_welcome_splash: val }),
      }).catch(() => {});
    }
  }

  function syncSplashStep1ChoiceUI() {
    const hasComfy = Boolean($("#radio-splash-has-comfy")?.checked);
    $("#splash-card-comfy")?.classList.toggle("is-selected", hasComfy);
    $("#splash-card-standalone")?.classList.toggle("is-selected", !hasComfy);
    const pathBox = $("#splash-comfy-path-box");
    if (pathBox) pathBox.hidden = !hasComfy;
  }

  function syncDownloadActionButtons(isRunning = lastDlRunning) {
    const cat = state.downloadCatalog;
    if (!cat) return;
    const isEn = window.TelaI18n?.getLang() === "en";
    const items = Array.isArray(cat.items) ? cat.items : [];

    // Required missing items
    const missingReq = items.filter((it) => it.category === "required" && !it.installed);
    const missingReqBytes = missingReq.reduce((acc, it) => acc + Number(it.missing_bytes || 0), 0);

    // Selected uninstalled items across Required + Optional
    const selectedUninstalled = items.filter(
      (it) =>
        !it.installed &&
        (it.category === "required"
          ? state.selectedRequiredDlIds.has(it.id)
          : state.selectedOptionalDlIds.has(it.id))
    );
    const selBytes = selectedUninstalled.reduce((acc, it) => acc + Number(it.missing_bytes || 0), 0);
    const selectedOptOnly = items.filter((it) => !it.installed && it.category === "optional" && state.selectedOptionalDlIds.has(it.id));
    const selOptBytes = selectedOptOnly.reduce((acc, it) => acc + Number(it.missing_bytes || 0), 0);

    const btnSysReq = $("#btn-sys-download-required");
    if (btnSysReq) {
      if (cat.required_ready) {
        btnSysReq.disabled = true;
        btnSysReq.textContent = isEn ? "✓ All Required Models Installed" : "✓ โมเดลจำเป็นครบทุกไฟล์แล้ว";
      } else {
        btnSysReq.disabled = Boolean(isRunning);
        btnSysReq.textContent = isEn
          ? `⬇ Download Missing Required (${missingReq.length} · ~${formatSizeLabel(missingReqBytes)})`
          : `⬇ โหลดโมเดลจำเป็นที่ยังขาด (${missingReq.length} ชุด · ~${formatSizeLabel(missingReqBytes)})`;
      }
    }

    const btnSysOpt = $("#btn-sys-download-selected");
    if (btnSysOpt) {
      btnSysOpt.hidden = selectedOptOnly.length === 0;
      btnSysOpt.disabled = selectedOptOnly.length === 0;
      if (selectedOptOnly.length > 0) {
        btnSysOpt.textContent = isEn
          ? `⬇ Download Checked (${selectedOptOnly.length} · ~${formatSizeLabel(selOptBytes)})`
          : `⬇ โหลดที่ติ๊กพร้อมกัน (${selectedOptOnly.length} ชุด · ~${formatSizeLabel(selOptBytes)})`;
      }
    }

    const btnSplashStart = $("#btn-splash-start-dl");
    if (btnSplashStart) {
      if (isRunning) {
        btnSplashStart.disabled = true;
        btnSplashStart.textContent = isEn ? "⏳ Downloading Models..." : "⏳ กำลังดาวน์โหลดโมเดลอัตโนมัติ...";
      } else if (selectedUninstalled.length > 0) {
        btnSplashStart.disabled = false;
        btnSplashStart.textContent = isEn
          ? `⬇ Auto-Download Selected Models (${selectedUninstalled.length} · ~${formatSizeLabel(selBytes)})`
          : `⬇ ดาวน์โหลดโมเดลอัตโนมัติ (${selectedUninstalled.length} ชุด · ~${formatSizeLabel(selBytes)})`;
      } else if (cat.required_ready) {
        btnSplashStart.disabled = false;
        btnSplashStart.textContent = isEn
          ? "🚀 All Required Models Ready — Enter Studio"
          : "🚀 โมเดลจำเป็นครบแล้ว — เข้าใช้งานโปรแกรมทันที";
      } else {
        btnSplashStart.disabled = false;
        btnSplashStart.textContent = isEn
          ? "⬇ Select Models to Download"
          : "⬇ เลือกโมเดลที่ต้องการดาวน์โหลด";
      }
    }
  }

  function buildDownloadItemCard(item, scopePrefix) {
    const isEn = window.TelaI18n?.getLang() === "en";
    const row = document.createElement("div");
    row.className = "dl-item-row" + (item.installed ? " is-installed" : "");
    row.dataset.dlItemId = item.id;

    const mainLine = document.createElement("div");
    mainLine.className = "dl-item-main";

    const left = document.createElement("div");
    left.className = "dl-item-left";

    const chk = document.createElement("input");
    chk.type = "checkbox";
    const itemTitleStr = isEn ? item.title_en || item.title_th : item.title_th;
    chk.setAttribute("aria-label", itemTitleStr);
    const isReq = item.category === "required";
    if (item.installed) {
      chk.checked = true;
      chk.disabled = true;
    } else {
      chk.checked = isReq ? state.selectedRequiredDlIds.has(item.id) : state.selectedOptionalDlIds.has(item.id);
      chk.addEventListener("change", () => {
        const targetSet = isReq ? state.selectedRequiredDlIds : state.selectedOptionalDlIds;
        if (chk.checked) targetSet.add(item.id);
        else targetSet.delete(item.id);
        $$(`[data-dl-item-id="${item.id}"] input[type="checkbox"]`).forEach((other) => {
          if (other !== chk && !other.disabled) other.checked = chk.checked;
        });
        if (!isReq) {
          const optArr = [...state.selectedOptionalDlIds];
          state.systemSettings.selected_optional_downloads = optArr;
          try {
            localStorage.setItem("selected-optional-downloads", JSON.stringify(optArr));
          } catch {}
          fetch("/api/ui-prefs", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ selected_optional_downloads: optArr }),
          }).catch(() => {});
        }
        syncDownloadActionButtons();
      });
    }

    const info = document.createElement("div");
    info.className = "dl-item-info";

    const titleLine = document.createElement("div");
    titleLine.className = "dl-item-title-line";
    const titleTxt = document.createElement("span");
    titleTxt.textContent = itemTitleStr;
    titleLine.appendChild(titleTxt);

    if (item.gated) {
      const gateTag = document.createElement("span");
      gateTag.className = "dl-size-pill mono";
      gateTag.textContent = "🔑 HF Token";
      titleLine.appendChild(gateTag);
    }

    const descEl = document.createElement("div");
    descEl.className = "dl-item-desc";
    descEl.textContent = isEn ? item.desc_en || item.desc_th : item.desc_th;

    info.append(titleLine, descEl);

    if (item.found_summary) {
      const foundEl = document.createElement("div");
      foundEl.className = "dl-item-found mono";
      foundEl.textContent = isEn ? `✓ Found: ${item.found_summary}` : `✓ พบไฟล์ในเครื่อง: ${item.found_summary}`;
      info.appendChild(foundEl);
    }

    left.append(chk, info);

    const right = document.createElement("div");
    right.className = "dl-item-right";

    const szPill = document.createElement("span");
    szPill.className = "dl-size-pill mono";
    szPill.textContent = formatSizeLabel(item.installed ? item.total_bytes : item.missing_bytes || item.total_bytes);
    right.appendChild(szPill);

    const stPill = document.createElement("span");
    const needsToken = Boolean(item.gated && !item.installed && !state.downloadCatalog?.has_hf_token);
    let basePillClass = "dl-status-pill is-missing";
    let basePillText = "";
    if (item.installed) {
      basePillClass = "dl-status-pill is-ok";
      basePillText = isEn ? "✓ Installed" : "✓ มีในเครื่องแล้ว";
    } else if (needsToken) {
      basePillClass = "dl-status-pill is-gated";
      basePillText = isEn ? "🔒 HF Token Needed" : "🔒 ต้องใส่ HF Token";
    } else {
      const instCnt = (item.files || []).filter((f) => f.installed).length;
      const totCnt = (item.files || []).length;
      basePillText =
        instCnt > 0 && instCnt < totCnt
          ? isEn
            ? `⬇ Missing ${totCnt - instCnt}/${totCnt}`
            : `⬇ ขาด ${totCnt - instCnt}/${totCnt} ไฟล์`
          : isEn
          ? "⬇ Not Downloaded"
          : "⬇ ยังไม่มีไฟล์";
    }
    stPill.className = basePillClass;
    stPill.textContent = basePillText;
    stPill.dataset.baseClass = basePillClass;
    stPill.dataset.baseText = basePillText;
    right.appendChild(stPill);

    // Direct 1-click Download button (no checkbox tick needed!) + Inline Pause button
    if (!item.installed) {
      const oneBtn = document.createElement("button");
      oneBtn.type = "button";
      oneBtn.className = "btn-add-emerald dl-row-action-btn";
      oneBtn.textContent = isEn ? "⬇ Download" : "⬇ โหลด";
      oneBtn.addEventListener("click", (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (needsToken) {
          if (scopePrefix !== "sys") {
            closeSplashCleanly();
            openSystemSettingsDialog({ initialTab: "downloads", highlightItemId: item.id });
          }
          const det = document.querySelector(".dl-hf-token-details");
          if (det) det.open = true;
          $("#sys-hf-token-input")?.focus();
          alert(
            "โมเดล Ideogram 4.6 dev ต้องกดยอมรับสิทธิ์บน HuggingFace และวางรหัส Access Token (hf_...) ในช่อง '🔑 ตั้งค่า HuggingFace Token' ด้านบนก่อนกดดาวน์โหลดครับ"
          );
          return;
        }
        const profSel = scopePrefix === "splash" ? $("#splash-dl-profile-select") : $("#sys-dl-profile-select");
        startModelDownload([item.id], profSel?.value || "");
      });

      const stopBtn = document.createElement("button");
      stopBtn.type = "button";
      stopBtn.className = "btn-stop-render dl-row-stop-btn";
      stopBtn.textContent = isEn ? "■ Pause" : "■ หยุดพัก";
      stopBtn.hidden = true;
      stopBtn.addEventListener("click", (e) => {
        e.preventDefault();
        e.stopPropagation();
        stopModelDownload();
      });

      right.append(oneBtn, stopBtn);
    }

    mainLine.append(left, right);

    // Per-Item Inline Live Progress Bar directly underneath this model option
    const inlineProg = document.createElement("div");
    inlineProg.className = "dl-item-inline-prog";
    inlineProg.hidden = true;

    const progTop = document.createElement("div");
    progTop.className = "dl-inline-prog-top";
    const fileSpan = document.createElement("span");
    fileSpan.className = "dl-inline-file mono";
    const pctSpan = document.createElement("span");
    pctSpan.className = "dl-inline-pct progress-pct mono";
    pctSpan.textContent = "0%";
    progTop.append(fileSpan, pctSpan);

    const progBar = document.createElement("progress");
    progBar.className = "dl-inline-bar";
    progBar.max = 100;
    progBar.value = 0;

    const progMeta = document.createElement("div");
    progMeta.className = "dl-inline-prog-meta mono";
    const bytesSpan = document.createElement("span");
    bytesSpan.className = "dl-inline-bytes";
    const speedSpan = document.createElement("span");
    speedSpan.className = "dl-inline-speed";
    const etaSpan = document.createElement("span");
    etaSpan.className = "dl-inline-eta";
    progMeta.append(bytesSpan, speedSpan, etaSpan);

    inlineProg.append(progTop, progBar, progMeta);
    row.append(mainLine, inlineProg);
    return row;
  }

  function renderDownloadCatalogUI(cat) {
    if (!cat) return;
    state.downloadCatalog = cat;
    const isEn = window.TelaI18n?.getLang() === "en";

    if (cat.has_hf_token !== undefined) {
      state.systemSettings.has_hf_token = Boolean(cat.has_hf_token);
      state.systemSettings.hf_token_masked = cat.hf_token_masked || "";
      syncHfTokenStatusUI(state.systemSettings);
    }

    const menuMissingBadge = $("#menu-badge-models-missing");
    if (menuMissingBadge) {
      menuMissingBadge.hidden = Boolean(cat.required_ready);
    }

    for (const sel of [$("#sys-dl-profile-select"), $("#splash-dl-profile-select")]) {
      if (sel && cat.profile && [...sel.options].some((o) => o.value === cat.profile)) {
        sel.value = cat.profile;
      }
    }

    const items = Array.isArray(cat.items) ? cat.items : [];
    // Initialize default checkbox state: all missing required items checked by default!
    const validReqIds = new Set();
    items.forEach((it) => {
      if (it.category === "required" && !it.installed) {
        validReqIds.add(it.id);
        if (!state.dlSelectionInitialized) {
          state.selectedRequiredDlIds.add(it.id);
        }
      }
    });
    // Ensure newly uncovered missing required items (e.g. after switching profile) are selected
    validReqIds.forEach((id) => {
      if (!state.selectedRequiredDlIds.has(id) && !state.dlSelectionInitialized) {
        state.selectedRequiredDlIds.add(id);
      }
    });
    state.dlSelectionInitialized = true;

    const reqBadgeTxt = cat.required_ready
      ? isEn
        ? `✓ ${cat.required_ready_count}/${cat.required_total_count} Ready`
        : `✓ ${cat.required_ready_count}/${cat.required_total_count} พร้อมใช้งาน`
      : isEn
      ? `${cat.required_ready_count}/${cat.required_total_count} Ready · Missing ~${cat.required_missing_gb} GB`
      : `พร้อมแล้ว ${cat.required_ready_count}/${cat.required_total_count} · ขาดอีก ~${cat.required_missing_gb} GB`;

    if ($("#sys-dl-req-badge")) $("#sys-dl-req-badge").textContent = reqBadgeTxt;
    if ($("#splash-dl-req-badge")) $("#splash-dl-req-badge").textContent = reqBadgeTxt;

    const gpuSum = $("#splash-gpu-summary");
    if (gpuSum) {
      const gName = cat.gpu_name || (isEn ? "NVIDIA GPU" : "การ์ดจอ NVIDIA");
      const vTxt = cat.vram_total_gb ? ` (${Number(cat.vram_total_gb).toFixed(0)} GB VRAM)` : "";
      const modeTxt = cat.use_comfy
        ? isEn
          ? "Shared with ComfyUI"
          : "เชื่อมโมเดลร่วมกับ ComfyUI"
        : isEn
        ? "Standalone Folder"
        : "โหมด Standalone เก็บในโปรแกรม";
      const recProf = String(cat.recommended_profile || "int4").toUpperCase();
      gpuSum.textContent = isEn
        ? `🖥️ ${gName}${vTxt} · Recommended: ${recProf} · Mode: ${modeTxt}`
        : `🖥️ ${gName}${vTxt} · แนะนำชุด ${recProf} · ${modeTxt}`;
    }

    const reqItems = items.filter((it) => it.category === "required");
    const optItems = items.filter((it) => it.category === "optional");

    const sysReqEl = $("#sys-dl-required-list");
    const sysOptEl = $("#sys-dl-optional-list");
    const spReqEl = $("#splash-dl-required-list");
    const spOptEl = $("#splash-dl-optional-list");

    if (sysReqEl) {
      sysReqEl.innerHTML = "";
      reqItems.forEach((it) => sysReqEl.appendChild(buildDownloadItemCard(it, "sys")));
    }
    if (sysOptEl) {
      sysOptEl.innerHTML = "";
      optItems.forEach((it) => sysOptEl.appendChild(buildDownloadItemCard(it, "sys")));
    }
    if (spReqEl) {
      spReqEl.innerHTML = "";
      reqItems.forEach((it) => spReqEl.appendChild(buildDownloadItemCard(it, "splash")));
    }
    if (spOptEl) {
      spOptEl.innerHTML = "";
      optItems.forEach((it) => spOptEl.appendChild(buildDownloadItemCard(it, "splash")));
    }

    if (cat.download_status && cat.download_status.running) {
      updateDownloadProgressUI(cat.download_status);
      ensureDownloadPolling();
    } else {
      syncDownloadActionButtons(false);
    }
  }

  async function refreshDownloadCatalog({ profileOverride = "", useComfyOverride = null, comfyDirOverride = "" } = {}) {
    const qs = new URLSearchParams();
    const prof = profileOverride || getActiveDownloadProfile();
    if (prof) qs.set("profile", prof);
    if (useComfyOverride !== null) qs.set("use_comfy", useComfyOverride ? "1" : "0");
    if (comfyDirOverride) qs.set("comfy_dir", comfyDirOverride);

    const res = await fetch(`/api/downloads/catalog?${qs.toString()}`, { cache: "no-store" });
    const data = await res.json();
    if (data.ok) {
      // Reset required selection when changing profile so newly missing required files are auto-checked
      if (profileOverride) {
        state.selectedRequiredDlIds.clear();
        (data.items || []).forEach((it) => {
          if (it.category === "required" && !it.installed) {
            state.selectedRequiredDlIds.add(it.id);
          }
        });
      }
      renderDownloadCatalogUI(data);
    }
    return data;
  }

  function updateDownloadProgressUI(st) {
    if (!st) return;
    const isEn = window.TelaI18n?.getLang() === "en";

    // Always keep the top global banners hidden — progress renders inline right beneath each downloading model card
    for (const prefix of ["sys-dl", "splash-dl"]) {
      const topBox = $(`#${prefix}-progress-box`);
      if (topBox) topBox.hidden = true;
    }

    const queuedSet = new Set(Array.isArray(st.queued_item_ids) ? st.queued_item_ids : []);
    const itemPct = Number(st.item_percent ?? st.file_percent ?? 0);
    const itemDlGb = Number(st.item_downloaded_gb ?? st.file_downloaded_gb ?? 0);
    const itemTotGb = Number(st.item_total_gb ?? st.file_total_gb ?? 0);
    const itemEtaSec = st.item_eta_seconds !== undefined ? st.item_eta_seconds : st.eta_seconds;
    const itemEtaClock = st.item_eta_clock_time || st.eta_clock_time || "";

    $$(".dl-item-row[data-dl-item-id]").forEach((row) => {
      const itemId = row.dataset.dlItemId || "";
      const isInstalled = row.classList.contains("is-installed");
      const isCurrent = Boolean(itemId && itemId === st.current_item_id && !isInstalled);
      const isQueued = Boolean(!isInstalled && !isCurrent && st.running && queuedSet.has(itemId));

      const stPill = row.querySelector(".dl-status-pill");
      const oneBtn = row.querySelector(".dl-row-action-btn");
      const stopBtn = row.querySelector(".dl-row-stop-btn");
      const inlineProg = row.querySelector(".dl-item-inline-prog");
      const fileEl = row.querySelector(".dl-inline-file");
      const pctEl = row.querySelector(".dl-inline-pct");
      const barEl = row.querySelector(".dl-inline-bar");
      const bytesEl = row.querySelector(".dl-inline-bytes");
      const speedEl = row.querySelector(".dl-inline-speed");
      const etaEl = row.querySelector(".dl-inline-eta");

      if (isCurrent && st.running) {
        row.classList.add("is-downloading");
        row.classList.remove("is-queued");
        if (stPill) {
          stPill.className = "dl-status-pill is-active-dl mono";
          stPill.textContent = `⏳ ${itemPct.toFixed(1)}%`;
        }
        if (oneBtn) oneBtn.hidden = true;
        if (stopBtn) stopBtn.hidden = false;
        if (inlineProg) {
          inlineProg.hidden = false;
          const fStep = st.item_total_files > 1 ? `(${st.item_file_index}/${st.item_total_files}) ` : "";
          if (fileEl) fileEl.textContent = `📄 ${fStep}${st.current_file || "..."}`;
          if (pctEl) pctEl.textContent = `${itemPct.toFixed(1)}%`;
          if (barEl) barEl.value = itemPct;
          if (bytesEl) bytesEl.textContent = `${itemDlGb.toFixed(2)} / ${itemTotGb.toFixed(2)} GB`;
          if (speedEl) {
            speedEl.textContent = st.speed_mb_s > 0 ? `⚡ ${Number(st.speed_mb_s).toFixed(1)} MB/s` : "-- MB/s";
          }
          if (etaEl) {
            etaEl.textContent = formatEtaFromSecondsAndClock(itemEtaSec, itemEtaClock, true, st.phase);
          }
        }
      } else if (isQueued) {
        row.classList.remove("is-downloading");
        row.classList.add("is-queued");
        if (stPill) {
          stPill.className = "dl-status-pill is-queued";
          stPill.textContent = isEn ? "⏳ Queued" : "⏳ รอคิวโหลด";
        }
        if (oneBtn) {
          oneBtn.hidden = false;
          oneBtn.disabled = true;
          oneBtn.textContent = isEn ? "Queued" : "ในคิว";
        }
        if (stopBtn) stopBtn.hidden = true;
        if (inlineProg) inlineProg.hidden = true;
      } else if (isCurrent && !st.running && (st.phase === "stopped" || st.phase === "error")) {
        row.classList.remove("is-downloading", "is-queued");
        if (stPill) {
          stPill.className = stPill.dataset.baseClass || "dl-status-pill is-missing";
          stPill.textContent =
            st.phase === "stopped"
              ? isEn
                ? `⏸ Paused (${itemPct.toFixed(0)}%)`
                : `⏸ พักไว้ (${itemPct.toFixed(0)}%)`
              : isEn
              ? "✖ Error"
              : "✖ ผิดพลาด";
        }
        if (oneBtn) {
          oneBtn.hidden = false;
          oneBtn.disabled = false;
          oneBtn.textContent =
            st.phase === "stopped"
              ? isEn
                ? "⬇ Resume"
                : "⬇ โหลดต่อ"
              : isEn
              ? "⬇ Retry"
              : "⬇ ลองใหม่";
        }
        if (stopBtn) stopBtn.hidden = true;
        if (inlineProg) {
          inlineProg.hidden = false;
          if (fileEl) {
            fileEl.textContent =
              st.phase === "error"
                ? `✖ ${tr(st.error || st.message || "ดาวน์โหลดไม่สำเร็จ")}`
                : `⏸ ${st.current_file || ""}`;
          }
          if (pctEl) pctEl.textContent = `${itemPct.toFixed(1)}%`;
          if (barEl) barEl.value = itemPct;
          if (bytesEl) bytesEl.textContent = `${itemDlGb.toFixed(2)} / ${itemTotGb.toFixed(2)} GB`;
          if (speedEl) speedEl.textContent = "";
          if (etaEl) {
            etaEl.textContent = formatEtaFromSecondsAndClock(null, "", false, st.phase);
          }
        }
      } else {
        row.classList.remove("is-downloading", "is-queued");
        if (stPill && stPill.dataset.baseClass) {
          stPill.className = stPill.dataset.baseClass;
          stPill.textContent = stPill.dataset.baseText || stPill.textContent;
        }
        if (oneBtn) {
          oneBtn.hidden = false;
          oneBtn.disabled = false;
          oneBtn.textContent = isEn ? "⬇ Download" : "⬇ โหลด";
        }
        if (stopBtn) stopBtn.hidden = true;
        if (inlineProg) inlineProg.hidden = true;
      }
    });

    syncDownloadActionButtons(Boolean(st.running));
  }

  function ensureDownloadPolling() {
    if (dlPollTimer) return;
    dlPollTimer = setInterval(pollModelDownloadStatus, 550);
  }

  async function pollModelDownloadStatus() {
    try {
      const res = await fetch("/api/downloads/status", { cache: "no-store" });
      const st = await res.json();
      const wasRunning = lastDlRunning;
      lastDlRunning = Boolean(st.running);
      const doneItemsLen = Array.isArray(st.completed_item_ids) ? st.completed_item_ids.length : 0;

      if (st.running && doneItemsLen > lastCompletedItemsCount) {
        lastCompletedItemsCount = doneItemsLen;
        await Promise.all([loadModelsCatalog(false), refreshDownloadCatalog()]);
      }
      updateDownloadProgressUI(st);

      if (!st.running) {
        lastCompletedItemsCount = 0;
        if (dlPollTimer) {
          clearInterval(dlPollTimer);
          dlPollTimer = null;
        }
        if (wasRunning) {
          if (st.phase === "done") {
            appendLogLine(`🎉 ${st.message || "ดาวน์โหลดโมเดลเสร็จสมบูรณ์!"}`);
          } else if (st.phase === "error") {
            appendLogLine(`✖ ดาวน์โหลดโมเดลไม่สำเร็จ: ${st.error || st.message}`);
          } else if (st.phase === "stopped") {
            appendLogLine("⏸ หยุดพักการดาวน์โหลดโมเดลชั่วคราว (สามารถกดดาวน์โหลดต่อจากจุดเดิมได้ทันที)");
          }
          await Promise.all([loadModelsCatalog(false), refreshDownloadCatalog()]);
        }
      }
    } catch {}
  }

  async function startModelDownload(itemIds, profileOverride = "") {
    if (!Array.isArray(itemIds) || itemIds.length === 0) return;
    const cat = state.downloadCatalog;
    if (cat && !cat.has_hf_token) {
      const gatedSelected = (cat.items || []).find((it) => itemIds.includes(it.id) && it.gated && !it.installed);
      if (gatedSelected) {
        const det = document.querySelector(".dl-hf-token-details");
        if (det) det.open = true;
        alert(
          "โมเดล Ideogram 4.6 dev เป็นโมเดลจำกัดสิทธิ์บน HuggingFace — กรุณาใส่รหัส HuggingFace Access Token (hf_...) ในแท็บ ⚙ ตั้งค่าระบบ → ⬇ ดาวน์โหลดโมเดล ก่อนครับ"
        );
        return;
      }
    }
    // Optimistically unfold inline progress right under the clicked item immediately (0ms feedback)
    if (!lastDlRunning && itemIds.length > 0) {
      const firstId = itemIds[0];
      $$(`.dl-item-row[data-dl-item-id="${firstId}"]`).forEach((row) => {
        row.classList.add("is-downloading");
        const inlineProg = row.querySelector(".dl-item-inline-prog");
        const fileEl = row.querySelector(".dl-inline-file");
        const oneBtn = row.querySelector(".dl-row-action-btn");
        const stopBtn = row.querySelector(".dl-row-stop-btn");
        if (oneBtn) oneBtn.hidden = true;
        if (stopBtn) stopBtn.hidden = false;
        if (inlineProg) inlineProg.hidden = false;
        if (fileEl && !fileEl.textContent) {
          fileEl.textContent = tr("กำลังเตรียมดาวน์โหลด...");
        }
      });
    }

    const prof = profileOverride || getActiveDownloadProfile() || "int4";
    try {
      const res = await fetch("/api/downloads/start", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          item_ids: itemIds,
          profile: prof,
        }),
      });
      const data = await res.json();
      if (!data.ok) {
        if (String(data.error || "").includes("กำลังดาวน์โหลดโมเดลอยู่")) {
          ensureDownloadPolling();
          pollModelDownloadStatus();
          return;
        }
        alert(data.error || "ไม่สามารถเริ่มดาวน์โหลดโมเดลได้");
        pollModelDownloadStatus();
        return;
      }
      lastDlRunning = true;
      ensureDownloadPolling();
      pollModelDownloadStatus();
      if (!data.already_complete) {
        appendLogLine(`⬇ เริ่มดาวน์โหลดโมเดลอัตโนมัติ (${data.queued_files || itemIds.length} ไฟล์ · ชุด ${prof.toUpperCase()})...`);
      }
    } catch (err) {
      alert("เชื่อมต่อเซิร์ฟเวอร์ไม่สำเร็จ: " + err.message);
    }
  }

  async function stopModelDownload() {
    try {
      await fetch("/api/downloads/stop", { method: "POST" });
      pollModelDownloadStatus();
    } catch {}
  }

  function persistSplashStep1Choice({ refreshCatalogNow = false } = {}) {
    const useComfy = Boolean($("#radio-splash-has-comfy")?.checked);
    const mode = useComfy ? "comfy" : "standalone";
    const comfyDir = ($("#splash-comfy-dir-input")?.value || "").trim();
    state.systemSettings.comfy_setup_mode = mode;
    try {
      localStorage.setItem("comfy-setup-mode", mode);
    } catch {}
    const payload = { comfy_setup_mode: mode };
    if (useComfy && comfyDir) {
      state.systemSettings.comfy_models_dir = comfyDir;
      if ($("#sys-comfy-models-dir")) $("#sys-comfy-models-dir").value = comfyDir;
      payload.comfy_models_dir = comfyDir;
    }
    fetch("/api/ui-prefs", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }).catch(() => {});
    if (refreshCatalogNow) {
      refreshDownloadCatalog({ useComfyOverride: useComfy, comfyDirOverride: useComfy ? comfyDir : "" }).catch(
        () => {}
      );
    }
  }

  function openWelcomeSplashDialog({ forceOpen = false } = {}) {
    if (!welcomeSplashDialog) return;
    let hiddenLocal = false;
    let savedModeLocal = "";
    let savedProfLocal = "";
    try {
      hiddenLocal = localStorage.getItem("hide-welcome-splash") === "1";
      savedModeLocal = localStorage.getItem("comfy-setup-mode") || "";
      savedProfLocal = localStorage.getItem("download-profile") || "";
      if (!state.optionalDlHydrated) {
        const rawOpt = JSON.parse(localStorage.getItem("selected-optional-downloads") || "[]");
        if (Array.isArray(rawOpt)) {
          rawOpt.forEach((id) => {
            if (id) state.selectedOptionalDlIds.add(String(id));
          });
          state.optionalDlHydrated = true;
        }
      }
    } catch {}
    const shouldHide =
      typeof state.systemSettings.hide_welcome_splash === "boolean"
        ? Boolean(state.systemSettings.hide_welcome_splash)
        : hiddenLocal;
    if (!forceOpen && shouldHide) return;

    syncSplashDontShowCheckboxes(shouldHide, false);

    // Pre-select Step 1 choice from saved comfy_setup_mode (server -> localStorage -> detected ComfyUI folder)
    const savedMode = state.systemSettings.comfy_setup_mode || savedModeLocal || "";
    const comfyExists = Boolean(
      state.systemPathStats?.comfy_models?.exists || state.checkpoints.some((c) => c.source === "comfy")
    );
    const preferComfy = savedMode ? savedMode !== "standalone" : comfyExists;

    const rComfy = $("#radio-splash-has-comfy");
    const rSolo = $("#radio-splash-no-comfy");
    if (rComfy) rComfy.checked = preferComfy;
    if (rSolo) rSolo.checked = !preferComfy;
    const cmInp = $("#splash-comfy-dir-input");
    if (cmInp) cmInp.value = state.systemSettings.comfy_models_dir || "";
    syncSplashStep1ChoiceUI();

    const savedProf = state.systemSettings.download_profile || savedProfLocal || "";
    if (savedProf) {
      for (const sel of [$("#splash-dl-profile-select"), $("#sys-dl-profile-select")]) {
        if (sel && [...sel.options].some((o) => o.value === savedProf)) sel.value = savedProf;
      }
    }

    if ($("#splash-step-1")) $("#splash-step-1").hidden = false;
    if ($("#splash-step-2")) $("#splash-step-2").hidden = true;

    if (!welcomeSplashDialog.open) {
      welcomeSplashDialog.showModal();
    }
  }

  $("#radio-splash-has-comfy")?.addEventListener("change", () => {
    syncSplashStep1ChoiceUI();
    persistSplashStep1Choice({ refreshCatalogNow: true });
  });
  $("#radio-splash-no-comfy")?.addEventListener("change", () => {
    syncSplashStep1ChoiceUI();
    persistSplashStep1Choice({ refreshCatalogNow: true });
  });
  $("#splash-comfy-dir-input")?.addEventListener("change", () => {
    persistSplashStep1Choice({ refreshCatalogNow: true });
  });

  $("#chk-splash-dont-show")?.addEventListener("change", (e) => {
    syncSplashDontShowCheckboxes(e.target.checked, true);
  });
  $("#chk-splash-dont-show-2")?.addEventListener("change", (e) => {
    syncSplashDontShowCheckboxes(e.target.checked, true);
  });

  $("#btn-splash-browse-comfy")?.addEventListener("click", async () => {
    const btn = $("#btn-splash-browse-comfy");
    const inp = $("#splash-comfy-dir-input");
    if (!btn || !inp) return;
    btn.disabled = true;
    try {
      const res = await fetch("/api/pick-folder", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          initial_dir: inp.value.trim(),
          description: "เลือกโฟลเดอร์ models ของ ComfyUI",
        }),
      });
      const data = await res.json();
      if (data.ok && data.picked) {
        inp.value = data.picked;
        persistSplashStep1Choice({ refreshCatalogNow: true });
      }
    } catch {}
    btn.disabled = false;
  });

  function closeSplashCleanly() {
    welcomeSplashDialog?.close("dismiss");
  }

  $("#btn-close-splash-top")?.addEventListener("click", closeSplashCleanly);
  $("#btn-splash-skip-step1")?.addEventListener("click", closeSplashCleanly);
  $("#btn-splash-finish-later")?.addEventListener("click", closeSplashCleanly);

  $("#btn-splash-back-step1")?.addEventListener("click", () => {
    if ($("#splash-step-2")) $("#splash-step-2").hidden = true;
    if ($("#splash-step-1")) $("#splash-step-1").hidden = false;
  });

  $("#btn-splash-next-step2")?.addEventListener("click", async () => {
    const btn = $("#btn-splash-next-step2");
    const useComfy = Boolean($("#radio-splash-has-comfy")?.checked);
    const mode = useComfy ? "comfy" : "standalone";
    const comfyDir = ($("#splash-comfy-dir-input")?.value || "").trim();
    const dontShow = Boolean($("#chk-splash-dont-show")?.checked);

    if (btn) btn.disabled = true;
    try {
      const prefPayload = {
        comfy_setup_mode: mode,
        hide_welcome_splash: dontShow,
      };
      if (useComfy && comfyDir) {
        prefPayload.comfy_models_dir = comfyDir;
      }
      await fetch("/api/ui-prefs", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(prefPayload),
      });
      state.systemSettings.comfy_setup_mode = mode;
      if (useComfy && comfyDir) {
        state.systemSettings.comfy_models_dir = comfyDir;
      }

      if ($("#splash-step-1")) $("#splash-step-1").hidden = true;
      if ($("#splash-step-2")) $("#splash-step-2").hidden = false;

      state.dlSelectionInitialized = false;
      state.selectedRequiredDlIds.clear();
      const [catData] = await Promise.all([
        refreshDownloadCatalog({ useComfyOverride: useComfy, comfyDirOverride: useComfy ? comfyDir : "" }),
        loadModelsCatalog(false),
      ]);

      // Automatically begin downloading missing Required models upon advancing to Step 2
      if (catData?.ok && !catData.required_ready && !catData.download_status?.running) {
        const reqIds = (catData.items || [])
          .filter((it) => it.category === "required" && !it.installed)
          .map((it) => it.id);
        if (reqIds.length > 0) {
          await startModelDownload(reqIds, catData.profile || "int4");
        }
      }
    } finally {
      if (btn) btn.disabled = false;
    }
  });

  $("#btn-splash-start-dl")?.addEventListener("click", () => {
    const cat = state.downloadCatalog;
    if (!cat) return;
    const ids = (cat.items || [])
      .filter(
        (it) =>
          !it.installed &&
          (it.category === "required"
            ? state.selectedRequiredDlIds.has(it.id)
            : state.selectedOptionalDlIds.has(it.id))
      )
      .map((it) => it.id);
    if (ids.length === 0 && cat.required_ready) {
      closeSplashCleanly();
      return;
    }
    if (ids.length === 0) {
      alert("กรุณาติ๊กเลือกโมเดลที่ต้องการดาวน์โหลดอย่างน้อย 1 รายการครับ");
      return;
    }
    startModelDownload(ids, $("#splash-dl-profile-select")?.value || cat.profile || "int4");
  });

  $("#splash-dl-profile-select")?.addEventListener("change", (e) => {
    const nextProf = e.target.value;
    state.systemSettings.download_profile = nextProf;
    try {
      localStorage.setItem("download-profile", nextProf);
    } catch {}
    if ($("#sys-dl-profile-select")) $("#sys-dl-profile-select").value = nextProf;
    fetch("/api/ui-prefs", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ download_profile: nextProf }),
    }).catch(() => {});
    refreshDownloadCatalog({ profileOverride: nextProf });
  });

  $("#sys-dl-profile-select")?.addEventListener("change", (e) => {
    const nextProf = e.target.value;
    state.systemSettings.download_profile = nextProf;
    try {
      localStorage.setItem("download-profile", nextProf);
    } catch {}
    if ($("#splash-dl-profile-select")) $("#splash-dl-profile-select").value = nextProf;
    fetch("/api/ui-prefs", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ download_profile: nextProf }),
    }).catch(() => {});
    refreshDownloadCatalog({ profileOverride: nextProf });
  });

  $("#btn-sys-refresh-catalog")?.addEventListener("click", async () => {
    const btn = $("#btn-sys-refresh-catalog");
    if (btn) btn.disabled = true;
    try {
      await Promise.all([refreshDownloadCatalog(), loadModelsCatalog(false), loadPresetsCatalog()]);
    } finally {
      if (btn) btn.disabled = false;
    }
  });

  $("#btn-sys-download-required")?.addEventListener("click", () => {
    const cat = state.downloadCatalog;
    if (!cat) return;
    const reqIds = (cat.items || [])
      .filter((it) => it.category === "required" && !it.installed)
      .map((it) => it.id);
    if (reqIds.length > 0) {
      startModelDownload(reqIds, $("#sys-dl-profile-select")?.value || cat.profile || "int4");
    }
  });

  $("#btn-sys-download-selected")?.addEventListener("click", () => {
    const cat = state.downloadCatalog;
    if (!cat) return;
    const optIds = (cat.items || [])
      .filter((it) => !it.installed && it.category === "optional" && state.selectedOptionalDlIds.has(it.id))
      .map((it) => it.id);
    if (optIds.length === 0) {
      alert("กรุณาติ๊กเลือกโมเดลทางเลือก / เสริม ที่ต้องการดาวน์โหลดก่อนครับ");
      return;
    }
    startModelDownload(optIds, $("#sys-dl-profile-select")?.value || cat.profile || "int4");
  });

  $("#btn-sys-stop-dl")?.addEventListener("click", stopModelDownload);
  $("#btn-splash-stop-dl")?.addEventListener("click", stopModelDownload);

  $("#btn-save-hf-token")?.addEventListener("click", async () => {
    const inp = $("#sys-hf-token-input");
    const raw = (inp?.value || "").trim();
    if (!raw) {
      alert("กรุณาวางรหัส HuggingFace Access Token (ขึ้นต้นด้วย hf_...) ก่อนกดบันทึกครับ");
      inp?.focus();
      return;
    }
    const btn = $("#btn-save-hf-token");
    if (btn) btn.disabled = true;
    try {
      const res = await fetch("/api/settings", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ hf_token: raw }),
      });
      const data = await res.json();
      if (data.ok) {
        if (inp) inp.value = "";
        if (data.system_settings) {
          state.systemSettings = { ...state.systemSettings, ...data.system_settings };
          syncHfTokenStatusUI(state.systemSettings);
        }
        await refreshDownloadCatalog();
        appendLogLine("🔑 บันทึก HuggingFace Access Token เรียบร้อยแล้ว (พร้อมดาวน์โหลด Ideogram 4.6 dev)");
      }
    } finally {
      if (btn) btn.disabled = false;
    }
  });

  $("#btn-clear-hf-token")?.addEventListener("click", async () => {
    if (!confirm("ต้องการลบ HuggingFace Token ที่บันทึกไว้ออกจากเครื่องนี้หรือไม่?")) return;
    const res = await fetch("/api/settings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ clear_hf_token: true }),
    });
    const data = await res.json();
    if (data.ok) {
      if (data.system_settings) {
        state.systemSettings = { ...state.systemSettings, ...data.system_settings };
        syncHfTokenStatusUI(state.systemSettings);
      }
      await refreshDownloadCatalog();
    }
  });

  // -------------------------------------------------------------------------
  // Persistent Workspace Choices (Remembers user selections across restarts & future updates)
  // -------------------------------------------------------------------------
  let isBootstrappingWorkspace = true;
  let wsPrefsSaveTimer = null;

  function collectWorkspacePreferencesSnapshot() {
    const activeSysTabBtn = document.querySelector(".sys-tab.is-active");
    return {
      tab: state.tab || "ref2va",
      image_engine: state.imageEngine || "h3",
      snapback: $("#chk-ideogram-snapback")?.checked !== false,
      checkpoint: $("#checkpoint-select")?.value || "",
      quant_preset: $("#quant-select")?.value || "auto",
      loras: state.loraRows.filter((r) => r && r.file && r.file.trim()).map((r) => ({ file: r.file, strength: r.strength ?? "1.0" })),
      refmods: state.refmodRows
        .filter((r) => r && r.name && r.name.trim())
        .map((r) => ({ name: r.name, strength: r.strength ?? "1.0", copies: r.copies ?? 1 })),
      preset_name: resolvePresetKey($("#preset-input")?.value || ""),
      pinned_presets: Array.isArray(state.pinnedPresets) ? state.pinnedPresets.slice(0, 50) : [],
      aspect: state.aspect || "16:9",
      render_stages: 1,
      native_upscaler: $("#native-upscaler-select")?.value || "off",
      size: ($("#size-input")?.value || "").trim(),
      audio_mode: $("#audio-mode-select")?.value || "generate",
      audio_lock_range: ($("#audio-lock-range-input")?.value || "").trim(),
      spark: Boolean(state.spark),
      sampler: $("#sampler-select")?.value || "lcm",
      cfg: Number($("#cfg-input")?.value) || 1.0,
      steps: Number($("#steps-input")?.value) || 6,
      shift: ($("#shift-input")?.value || "12/3").trim(),
      seed_locked: Boolean(state.seedLocked),
      seed: state.seedLocked ? Number($("#seed-input")?.value) || -1 : -1,
      ref_cache: $("#ref-cache-select")?.value || "auto",
      step_cache: $("#step-cache-select")?.value || "off",
      spectral: $("#spectral-select")?.value || "off",
      vram_budget: $("#vram-select")?.value || "auto",
      ram_budget: $("#ram-budget-select")?.value || "auto",
      window_blend: $("#window-select")?.value || "auto",
      swiglu_quant: $("#swiglu-quant-select")?.value || "auto",
      crf: Number($("#crf-input")?.value ?? 16),
      pix_fmt: $("#pix-fmt-select")?.value || "yuv420p",
      cuda_graph: $("#cuda-graph-select")?.value || "off",
      video_codec: $("#video-codec-select")?.value || "libx264",
      vae_video_dec: $("#vae-video-dec-select")?.value || "auto",
      text_quant: $("#text-quant-select")?.value || "auto",
      guidance: $("#guidance-select")?.value || "linear",
      slg: ($("#slg-input")?.value || "off").trim(),
      last_sys_tab: activeSysTabBtn?.dataset?.sysTab || "api",
      quant_fmt: $("#quant-fmt-select")?.value || "",
    };
  }

  function scheduleSaveWorkspacePreferences() {
    if (isBootstrappingWorkspace) return;
    const snap = collectWorkspacePreferencesSnapshot();
    state.systemSettings.workspace_prefs = snap;
    try {
      localStorage.setItem("tela-workspace-prefs", JSON.stringify(snap));
    } catch {}
    if (wsPrefsSaveTimer) clearTimeout(wsPrefsSaveTimer);
    wsPrefsSaveTimer = setTimeout(() => {
      fetch("/api/ui-prefs", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ workspace_prefs: snap }),
      }).catch(() => {});
    }, 320);
  }

  function restoreWorkspacePreferences() {
    let localSnap = null;
    try {
      const raw = localStorage.getItem("tela-workspace-prefs");
      if (raw) localSnap = JSON.parse(raw);
    } catch {}
    const serverSnap =
      state.systemSettings?.workspace_prefs &&
      typeof state.systemSettings.workspace_prefs === "object" &&
      Object.keys(state.systemSettings.workspace_prefs).length > 0
        ? state.systemSettings.workspace_prefs
        : null;
    const wp = serverSnap || localSnap;
    if (!wp || typeof wp !== "object") return false;

    const setSelectIfValid = (selId, val) => {
      const el = $(selId);
      if (el && val != null && val !== "" && [...el.options].some((o) => o.value === String(val))) {
        el.value = String(val);
        return true;
      }
      return false;
    };

    if (wp.image_engine === "ideogram" || wp.image_engine === "h3") {
      state.imageEngine = wp.image_engine;
    }
    if (wp.tab && ["ref2va", "t2v", "image"].includes(wp.tab)) {
      setTab(wp.tab, false);
    }
    if ($("#chk-ideogram-snapback") && typeof wp.snapback === "boolean") {
      $("#chk-ideogram-snapback").checked = wp.snapback;
    }
    syncImageEngineBoxes();

    if (wp.checkpoint && state.checkpoints.some((c) => c.name === wp.checkpoint)) {
      $("#checkpoint-select").value = wp.checkpoint;
    }
    setSelectIfValid("#quant-select", wp.quant_preset);

    if (Array.isArray(wp.loras)) {
      state.loraRows = wp.loras
        .filter((r) => r && r.file)
        .map((r) => ({ file: String(r.file), strength: r.strength ?? "1.0", mode: "auto" }));
    } else {
      state.loraRows = [];
    }
    if (Array.isArray(wp.refmods)) {
      state.refmodRows = wp.refmods
        .filter((r) => r && r.name)
        .map((r) => ({ name: String(r.name), strength: r.strength ?? "1.0", copies: r.copies ?? 1 }));
    }
    renderLoraRows();
    renderRefmodRows();
    const rmCard = $("#card-refmod");
    if (rmCard && "open" in rmCard) {
      rmCard.open = state.refmodRows.some((r) => r.name && r.name.trim());
    }
    updateCheckpointBadges();

    if (Array.isArray(wp.pinned_presets) && wp.pinned_presets.length > 0 && state.pinnedPresets.length === 0) {
      state.pinnedPresets = wp.pinned_presets.filter((x) => typeof x === "string" && x.trim());
    }
    if (typeof wp.preset_name === "string" && $("#preset-input")) {
      const isEn = window.TelaI18n?.getLang() === "en";
      $("#preset-input").value =
        wp.preset_name && state.presets[wp.preset_name]
          ? isEn
            ? tr(wp.preset_name)
            : wp.preset_name
          : "";
    }

    if (wp.aspect && state.aspectButtons.some((b) => b.ratio === wp.aspect)) {
      state.aspect = wp.aspect;
    }
    renderAspectButtons();
    populateResolutionSelect(false);

    setRenderStages(1);
    if (wp.size) {
      applySizeValueToResolutionControls(wp.size);
    }
    setSelectIfValid("#native-upscaler-select", wp.native_upscaler);
    updateTwoStagePreview();

    setDuration(6);
    setSelectIfValid("#audio-mode-select", wp.audio_mode);
    if (typeof wp.audio_lock_range === "string" && $("#audio-lock-range-input")) {
      $("#audio-lock-range-input").value = wp.audio_lock_range;
    }
    syncAudioLockVisibility();
    if (typeof wp.spark === "boolean") {
      setSpark(wp.spark);
    }
    setSelectIfValid("#sampler-select", wp.sampler);
    if (wp.cfg != null && $("#cfg-input")) $("#cfg-input").value = String(wp.cfg);
    if (wp.steps != null && $("#steps-input")) $("#steps-input").value = String(wp.steps);
    if (wp.shift && $("#shift-input")) $("#shift-input").value = String(wp.shift);

    setLivePreviewEnabled(true);
    // Always start each session with Seed = -1 (random) as requested
    setSeedLocked(false);
    if ($("#seed-input")) {
      $("#seed-input").value = "-1";
    }

    setSelectIfValid("#ref-cache-select", wp.ref_cache);
    setSelectIfValid("#step-cache-select", wp.step_cache);
    setSelectIfValid("#spectral-select", wp.spectral);
    setSelectIfValid("#vram-select", wp.vram_budget);
    setSelectIfValid("#ram-budget-select", wp.ram_budget);
    setSelectIfValid("#window-select", wp.window_blend);
    setSelectIfValid("#swiglu-quant-select", wp.swiglu_quant);
    if (wp.crf != null && $("#crf-input")) $("#crf-input").value = String(wp.crf);
    setSelectIfValid("#pix-fmt-select", wp.pix_fmt);
    setSelectIfValid("#cuda-graph-select", wp.cuda_graph);
    setSelectIfValid("#video-codec-select", wp.video_codec);
    setSelectIfValid("#vae-video-dec-select", wp.vae_video_dec);
    setSelectIfValid("#text-quant-select", wp.text_quant);
    setSelectIfValid("#guidance-select", wp.guidance);
    if (wp.slg && $("#slg-input")) $("#slg-input").value = String(wp.slg);
    setSelectIfValid("#quant-fmt-select", wp.quant_fmt);

    if (wp.last_sys_tab && ["api", "downloads", "paths", "quant"].includes(wp.last_sys_tab)) {
      state.lastSysTab = wp.last_sys_tab;
    }
    return true;
  }

  function wireWorkspacePreferenceWatchers() {
    document.addEventListener("change", (e) => {
      const t = e.target;
      if (!t || !(t instanceof HTMLElement)) return;
      if (t.id === "prompt-textarea" || t.type === "file" || t.type === "password" || t.type === "search") return;
      scheduleSaveWorkspacePreferences();
    });
    document.addEventListener("click", (e) => {
      const btn = e.target instanceof Element ? e.target.closest("button") : null;
      if (!btn) return;
      if (
        btn.classList.contains("mode-tab") ||
        btn.classList.contains("img-engine-btn") ||
        btn.classList.contains("aspect-btn") ||
        btn.classList.contains("spark-btn") ||
        btn.classList.contains("sys-tab") ||
        btn.classList.contains("lora-option-btn") ||
        btn.id === "btn-lock-seed" ||
        btn.id === "btn-random-seed" ||
        btn.id === "btn-add-lora" ||
        btn.id === "btn-clear-preset"
      ) {
        setTimeout(scheduleSaveWorkspacePreferences, 20);
      }
    });
  }

  async function init() {
    buildDurationButtons();
    populateResolutionSelect(false);
    renderAllSlots();

    await loadModelsCatalog(true);
    await loadPresetsCatalog();

    // Default baseline before restoring any saved user choices
    $("#preset-input").value = "";
    state.loraRows = [];
    renderLoraRows();
    renderRefmodRows();

    const has16x9 = state.aspectButtons.some((b) => b.ratio === "16:9");
    state.aspect = has16x9 ? "16:9" : (state.aspectButtons[0]?.ratio || "16:9");
    renderAspectButtons();
    populateResolutionSelect(false);
    setRenderStages(1);
    setDuration(6);
    setSeedLocked(false);
    if ($("#seed-input")) {
      $("#seed-input").value = "-1";
    }

    // Restore user's last-chosen workspace settings (saved in settings.json + %APPDATA% across updates)
    const didRestoreWs = restoreWorkspacePreferences();
    if (!didRestoreWs) {
      applySmartLoraPairingForCheckpoint({ silent: true });
    } else {
      updateLoraSmartBanner();
    }
    window.addEventListener("tela:langchange", () => {
      updateLoraSmartBanner();
      syncProLockUI();
      populateNativeUpscalerSelect();
      if (proUnlockDialog?.open) syncProDialogTexts();
    });
    isBootstrappingWorkspace = false;
    wireWorkspacePreferenceWatchers();

    await Promise.all([
      pollHardware(),
      pollRenderStatus(true),
      pollAgentPrompt(true),
      refreshDownloadCatalog().catch(() => null),
    ]);
    openWelcomeSplashDialog({ forceOpen: false });
    if (!state.systemSettings.has_gemini_api_key) {
      appendLogLine(
        "ℹ️ ปุ่ม '✨ แปลงไทย → H3 Prompt' พร้อมใช้งานในโหมด Offline H3 Builder (หากต้องการให้สมอง Gemini AI แปลฉากซับซ้อนและส่องรูปอ้างอิง เพิ่ม Google API Key ได้ที่ ⚙ ตั้งค่าระบบ)"
      );
    }
    setInterval(pollHardware, 2000);
    setInterval(() => {
      pollRenderStatus();
    }, 450);
    setInterval(() => {
      pollAgentPrompt(false);
    }, 1500);
    setTimeout(() => {
      runUiVersionCheck({ silent: true });
    }, 2500);
  }

  // -------------------------------------------------------------------------
  // Gemini API Key Reveal Toggle & Live Verification in System Settings
  // -------------------------------------------------------------------------
  function wireSecretRevealButton(btnSel, inputSel) {
    const btn = $(btnSel);
    const inp = $(inputSel);
    if (!btn || !inp) return;
    btn.addEventListener("click", () => {
      const showing = inp.type === "text";
      inp.type = showing ? "password" : "text";
      btn.setAttribute("aria-pressed", showing ? "false" : "true");
      btn.textContent = showing ? "👁 แสดง" : "🙈 ซ่อน";
    });
  }

  wireSecretRevealButton("#btn-toggle-sys-gemini-key", "#sys-gemini-api-key");

  $("#btn-banner-setup-gemini")?.addEventListener("click", () => {
    openSystemSettingsDialog({ focusGeminiKey: true, missingApiNotice: true, initialTab: "api" });
  });

  $("#btn-refresh-gemini-models")?.addEventListener("click", async () => {
    const btn = $("#btn-refresh-gemini-models");
    const sel = $("#sys-gemini-model");
    const rawKey = ($("#sys-gemini-api-key")?.value || "").trim();
    if (!btn || !sel) return;
    btn.disabled = true;
    btn.textContent = "⏳ ดึงรุ่น...";
    try {
      const res = await fetch("/api/gemini/models", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ api_key: rawKey }),
      });
      const data = await res.json();
      if (!data.ok) {
        setGeminiTestResult("✖ " + (data.error || "ดึงรายชื่อโมเดลไม่สำเร็จ"), "error");
        return;
      }
      const prevVal = sel.value || "gemini-3.5-flash";
      const existingVals = new Set([...sel.options].map((o) => o.value));
      let addedCount = 0;
      const firstGroup = sel.querySelector("optgroup") || sel;
      for (const m of data.models || []) {
        if (!existingVals.has(m.id)) {
          const opt = document.createElement("option");
          opt.value = m.id;
          opt.textContent = `${m.id} (${m.display_name} · ดึงสดจากคีย์)`;
          firstGroup.appendChild(opt);
          existingVals.add(m.id);
          addedCount++;
        }
      }
      if (existingVals.has(prevVal)) sel.value = prevVal;
      const totalAvail = (data.models || []).length;
      setGeminiTestResult(
        `✓ คีย์นี้รองรับ Gemini ทั้งหมด ${totalAvail} รุ่น` + (addedCount > 0 ? ` (เพิ่มรุ่นใหม่ ${addedCount} รุ่นในรายการแล้ว)` : " (มีครบทุกรุ่นในรายการแล้ว)"),
        "ok"
      );
    } catch (err) {
      setGeminiTestResult("✖ ดึงรายชื่อโมเดลไม่สำเร็จ: " + err.message, "error");
    } finally {
      btn.disabled = false;
      btn.textContent = "↻ ดึงรุ่นจากคีย์";
    }
  });

  $("#sys-gemini-api-key")?.addEventListener("input", () => {
    $("#sys-gemini-api-key")?.removeAttribute("aria-invalid");
    setGeminiTestResult("", "");
  });

  $("#btn-test-sys-gemini-key")?.addEventListener("click", async () => {
    const btn = $("#btn-test-sys-gemini-key");
    const inp = $("#sys-gemini-api-key");
    const rawKey = (inp?.value || "").trim();
    const model = $("#sys-gemini-model")?.value || "gemini-3.5-flash";
    if (!rawKey && !state.systemSettings.has_gemini_api_key) {
      const msg = "✖ กรุณาวาง Google API Key (ขึ้นต้นด้วย AQ.... หรือ AIzaSy...) ในช่องด้านบนก่อนกดทดสอบครับ";
      setGeminiTestResult(msg, "error");
      setSysFeedback(msg, true);
      inp?.setAttribute("aria-invalid", "true");
      inp?.focus();
      return;
    }
    btn.disabled = true;
    btn.textContent = "⏳ กำลังทดสอบ...";
    setGeminiTestResult("⏳ กำลังเชื่อมต่อและตรวจสอบรหัสคีย์กับ Google Gemini API...", "loading");
    setSysFeedback("⏳ กำลังทดสอบเชื่อมต่อ Google Gemini API...", false);
    try {
      const res = await fetch("/api/gemini/test", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ api_key: rawKey, model, auto_save: true }),
      });
      const data = await res.json();
      if (!data.ok) {
        inp?.setAttribute("aria-invalid", "true");
        throw new Error(data.error || "ทดสอบไม่สำเร็จ");
      }
      inp?.removeAttribute("aria-invalid");
      if (data.system_settings) {
        state.systemSettings = { ...state.systemSettings, ...data.system_settings };
        populateSystemSettingsForm(state.systemSettings);
      }
      const okMsg = data.message || "✓ ทดสอบ Google API Key ผ่านและบันทึกอัตโนมัติแล้ว!";
      setGeminiTestResult(okMsg, "ok");
      setSysFeedback(okMsg, false);
      appendLogLine(`🔑 ${okMsg}`);
    } catch (err) {
      const errMsg = "✖ " + err.message;
      setGeminiTestResult(errMsg, "error");
      setSysFeedback(errMsg, true);
    } finally {
      btn.disabled = false;
      btn.textContent = "🧪 ทดสอบคีย์";
    }
  });

  $("#btn-clear-sys-gemini-key")?.addEventListener("click", async () => {
    if (!confirm("ต้องการลบ Google API Key ที่บันทึกไว้ออกจากเครื่องนี้หรือไม่?")) return;
    try {
      const res = await fetch("/api/settings", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ clear_gemini_api_key: true }),
      });
      const data = await res.json();
      if (data.ok && data.system_settings) {
        state.systemSettings = { ...state.systemSettings, ...data.system_settings };
        populateSystemSettingsForm(state.systemSettings);
        const notice = $("#sys-gemini-missing-notice");
        if (notice) notice.hidden = false;
        const msg = "⚠️ ลบ Google API Key ออกเรียบร้อยแล้ว (กรุณาใส่คีย์ใหม่ก่อนใช้ปุ่มแปลงภาษาไทย)";
        setGeminiTestResult(msg, "error");
        setSysFeedback(msg, true);
      }
    } catch (err) {
      setSysFeedback("✖ " + err.message, true);
    }
  });

  systemSettingsDialog?.addEventListener("close", async () => {
    systemSettingsDialog.returnValue = "";
    if (pendingConvertAfterKeySave) {
      const shouldRun = Boolean(state.systemSettings.has_gemini_api_key);
      pendingConvertAfterKeySave = false;
      if (shouldRun) {
        const hasText = state.storyboardEnabled
          ? state.shots.some((s) => (s.prompt || "").trim())
          : Boolean($("#prompt-textarea")?.value.trim());
        if (hasText) {
          await runConvertThaiToH3Flow();
        }
      }
    }
  });

  // -------------------------------------------------------------------------
  // Customizable Aspect Ratio Buttons Dialog (✎ ปรับปุ่ม)
  // -------------------------------------------------------------------------
  const btnEditAspects = $("#btn-edit-aspects");
  const aspectSettingsDialog = $("#aspect-settings-dialog");
  const aspectActiveList = $("#aspect-active-list");
  const aspectActiveCount = $("#aspect-active-count");
  const aspectQuickChips = $("#aspect-quick-chips");
  const aspectCustomForm = $("#aspect-custom-form");
  const aspectCustomRatio = $("#aspect-custom-ratio");
  const aspectCustomName = $("#aspect-custom-name");
  const aspectCustomPreview = $("#aspect-custom-preview");
  const aspectCustomError = $("#aspect-custom-error");
  let draftAspectButtons = [];

  function clearCustomAspectError() {
    if (aspectCustomRatio) {
      aspectCustomRatio.setCustomValidity("");
      aspectCustomRatio.removeAttribute("aria-invalid");
    }
    if (aspectCustomError) {
      aspectCustomError.hidden = true;
      aspectCustomError.textContent = "";
    }
  }

  function showCustomAspectError(msg, focusField = false) {
    if (aspectCustomRatio) {
      aspectCustomRatio.setCustomValidity(msg);
      aspectCustomRatio.setAttribute("aria-invalid", "true");
      if (focusField) aspectCustomRatio.focus();
    }
    if (aspectCustomError) {
      aspectCustomError.textContent = msg;
      aspectCustomError.hidden = false;
    }
  }

  function updateCustomAspectPreview() {
    if (!aspectCustomRatio || !aspectCustomPreview) return;
    const raw = aspectCustomRatio.value.trim();
    if (!raw) {
      aspectCustomPreview.textContent = "พิมพ์อัตราส่วน เช่น 4:5 เพื่อดูขนาดพิกเซลแนะนำอัตโนมัติ";
      return;
    }
    const parsed = parseAspectSpec(raw);
    if (!parsed) {
      aspectCustomPreview.textContent = "รูปแบบอัตราส่วน เช่น 4:5, 3:4, 1.85:1 หรือ 2.39:1";
      return;
    }
    const recVid = getResolutionPresetsForAspect(parsed.ratio, false)[0];
    const recImg = getResolutionPresetsForAspect(parsed.ratio, true)[0];
    aspectCustomPreview.textContent = `วิดีโอแนะนำ: ${recVid.label} · ภาพนิ่ง: ${recImg.value.replace("x", "×")}`;
  }

  function renderAspectDialogDraft() {
    if (!aspectActiveList || !aspectQuickChips) return;
    if (aspectActiveCount) {
      aspectActiveCount.textContent = `${draftAspectButtons.length} / 12 ปุ่ม`;
    }

    aspectActiveList.innerHTML = "";
    draftAspectButtons.forEach((item, idx) => {
      const row = document.createElement("div");
      row.className = "aspect-active-item";
      row.setAttribute("role", "listitem");

      const left = document.createElement("div");
      left.className = "aspect-active-info";

      const icon = document.createElement("span");
      icon.className = "aspect-icon";
      icon.setAttribute("aria-hidden", "true");
      const box = computeAspectIconBox(item.ratio);
      icon.style.setProperty("--icon-w", `${box.w}px`);
      icon.style.setProperty("--icon-h", `${box.h}px`);

      const ratioEl = document.createElement("span");
      ratioEl.className = "aspect-active-ratio mono";
      ratioEl.textContent = item.ratio;

      const nameEl = document.createElement("span");
      nameEl.className = "aspect-active-name";
      nameEl.textContent = item.name;

      const recVid = getResolutionPresetsForAspect(item.ratio, false)[0];
      const resEl = document.createElement("span");
      resEl.className = "aspect-active-res mono";
      resEl.textContent = `→ ${recVid.value.replace("x", "×")}`;

      left.append(icon, ratioEl, nameEl, resEl);

      const actions = document.createElement("div");
      actions.className = "aspect-item-actions";

      const btnUp = document.createElement("button");
      btnUp.type = "button";
      btnUp.className = "aspect-item-btn";
      btnUp.textContent = "↑";
      btnUp.disabled = idx === 0;
      btnUp.setAttribute("aria-label", `เลื่อน ${item.ratio} ขึ้น`);
      btnUp.addEventListener("click", () => {
        if (idx <= 0) return;
        const tmp = draftAspectButtons[idx - 1];
        draftAspectButtons[idx - 1] = draftAspectButtons[idx];
        draftAspectButtons[idx] = tmp;
        renderAspectDialogDraft();
      });

      const btnDown = document.createElement("button");
      btnDown.type = "button";
      btnDown.className = "aspect-item-btn";
      btnDown.textContent = "↓";
      btnDown.disabled = idx === draftAspectButtons.length - 1;
      btnDown.setAttribute("aria-label", `เลื่อน ${item.ratio} ลง`);
      btnDown.addEventListener("click", () => {
        if (idx >= draftAspectButtons.length - 1) return;
        const tmp = draftAspectButtons[idx + 1];
        draftAspectButtons[idx + 1] = draftAspectButtons[idx];
        draftAspectButtons[idx] = tmp;
        renderAspectDialogDraft();
      });

      const btnDel = document.createElement("button");
      btnDel.type = "button";
      btnDel.className = "aspect-item-btn is-del";
      btnDel.textContent = "✕";
      btnDel.disabled = draftAspectButtons.length <= 1;
      btnDel.setAttribute("aria-label", `ลบปุ่ม ${item.ratio}`);
      btnDel.title = draftAspectButtons.length <= 1 ? "ต้องมีอย่างน้อย 1 ปุ่ม" : `ลบปุ่ม ${item.ratio}`;
      btnDel.addEventListener("click", () => {
        if (draftAspectButtons.length <= 1) return;
        draftAspectButtons.splice(idx, 1);
        renderAspectDialogDraft();
      });

      actions.append(btnUp, btnDown, btnDel);
      row.append(left, actions);
      aspectActiveList.appendChild(row);
    });

    const activeSet = new Set(draftAspectButtons.map((x) => x.ratio));
    aspectQuickChips.innerHTML = "";
    for (const preset of POPULAR_ASPECT_GALLERY) {
      const added = activeSet.has(preset.ratio);
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = "aspect-chip-btn" + (added ? " is-added" : "");
      chip.setAttribute("aria-pressed", added ? "true" : "false");
      chip.textContent = `${added ? "✓" : "+"} ${preset.ratio} · ${preset.name}`;
      chip.addEventListener("click", () => {
        clearCustomAspectError();
        const existingIdx = draftAspectButtons.findIndex((x) => x.ratio === preset.ratio);
        if (existingIdx >= 0) {
          if (draftAspectButtons.length <= 1) return;
          draftAspectButtons.splice(existingIdx, 1);
        } else {
          if (draftAspectButtons.length >= 12) {
            showCustomAspectError("เพิ่มปุ่มได้สูงสุด 12 ปุ่มครับ (ลบปุ่มที่ไม่ได้ใช้ออกก่อน)");
            return;
          }
          draftAspectButtons.push({ ratio: preset.ratio, name: preset.name });
        }
        renderAspectDialogDraft();
      });
      aspectQuickChips.appendChild(chip);
    }
  }

  if (btnEditAspects && aspectSettingsDialog) {
    btnEditAspects.addEventListener("click", () => {
      draftAspectButtons = state.aspectButtons.map((x) => ({ ...x }));
      clearCustomAspectError();
      if (aspectCustomRatio) aspectCustomRatio.value = "";
      if (aspectCustomName) aspectCustomName.value = "";
      updateCustomAspectPreview();
      renderAspectDialogDraft();
      aspectSettingsDialog.showModal();
    });

    aspectSettingsDialog.addEventListener("close", () => {
      aspectSettingsDialog.returnValue = "";
    });
  }

  if (aspectCustomRatio) {
    aspectCustomRatio.addEventListener("input", () => {
      clearCustomAspectError();
      updateCustomAspectPreview();
    });
    aspectCustomRatio.addEventListener("blur", () => {
      const raw = aspectCustomRatio.value.trim();
      if (raw && !parseAspectSpec(raw)) {
        showCustomAspectError("กรุณากรอกในรูปแบบ กว้าง:สูง เช่น 4:5 หรือ 2.39:1 (ช่วง 0.15 ถึง 7:1)", false);
      }
    });
  }

  if (aspectCustomForm) {
    aspectCustomForm.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && e.isComposing) {
        e.preventDefault();
      }
    });
    aspectCustomForm.addEventListener("submit", (e) => {
      e.preventDefault();
      clearCustomAspectError();
      if (draftAspectButtons.length >= 12) {
        showCustomAspectError("เพิ่มปุ่มได้สูงสุด 12 ปุ่มครับ (ลบปุ่มที่ไม่ได้ใช้ออกก่อน)", true);
        return;
      }
      const rawRatio = (aspectCustomRatio?.value || "").trim();
      const parsed = parseAspectSpec(rawRatio);
      if (!parsed) {
        showCustomAspectError("กรุณากรอกอัตราส่วนในรูปแบบ กว้าง:สูง เช่น 4:5 หรือ 2.39:1 ครับ", true);
        return;
      }
      const customName = (aspectCustomName?.value || "").trim();
      const finalName = (customName || defaultNameForRatioVal(parsed.val)).slice(0, 20);
      const existing = draftAspectButtons.find((x) => x.ratio === parsed.ratio);
      if (existing) {
        if (customName) existing.name = finalName;
      } else {
        draftAspectButtons.push({ ratio: parsed.ratio, name: finalName });
      }
      if (aspectCustomRatio) aspectCustomRatio.value = "";
      if (aspectCustomName) aspectCustomName.value = "";
      updateCustomAspectPreview();
      renderAspectDialogDraft();
    });
  }

  $("#btn-reset-aspects")?.addEventListener("click", () => {
    clearCustomAspectError();
    draftAspectButtons = DEFAULT_ASPECT_BUTTONS.map((x) => ({ ...x }));
    renderAspectDialogDraft();
  });

  $("#btn-save-aspects")?.addEventListener("click", async () => {
    const saveBtn = $("#btn-save-aspects");
    const normalized = normalizeAspectButtonsClient(draftAspectButtons);
    if (saveBtn) saveBtn.disabled = true;
    try {
      const res = await fetch("/api/settings", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ aspect_buttons: normalized }),
      });
      const data = await res.json();
      if (!data.ok) throw new Error(data.error || "บันทึกปุ่มสัดส่วนไม่สำเร็จ");

      const savedList = normalizeAspectButtonsClient(data.system_settings?.aspect_buttons || normalized);
      state.aspectButtons = savedList;
      state.systemSettings = { ...state.systemSettings, ...(data.system_settings || {}) };
      if (!state.aspectButtons.some((b) => b.ratio === state.aspect)) {
        state.aspect = state.aspectButtons[0]?.ratio || "16:9";
      }
      renderAspectButtons();
      populateResolutionSelect(false);
      appendLogLine(
        `✎ บันทึกปุ่มสัดส่วนภาพเรียบร้อย (${state.aspectButtons.map((b) => b.ratio).join(", ")})`
      );
      aspectSettingsDialog?.close("saved");
    } catch (err) {
      showCustomAspectError(err.message || "บันทึกไม่สำเร็จ", false);
    } finally {
      if (saveBtn) saveBtn.disabled = false;
    }
  });

  // -------------------------------------------------------------------------
  // Circled-i Parameter Help Icons & Concise Bilingual Popover
  // -------------------------------------------------------------------------
  const PARAM_HELP_SVG =
    `<svg viewBox="0 0 20 20" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">` +
    `<circle cx="10" cy="10" r="8"/>` +
    `<line x1="10" y1="9" x2="10" y2="14"/>` +
    `<circle cx="10" cy="6.1" r="1" fill="currentColor" stroke="none"/>` +
    `</svg>`;

  const PARAM_HELP_CATALOG = {
    // Top Header Bar Mode Tabs & Quick Controls
    tab_ref2va: {
      title_th: `โหมด Ref2VA (สร้างวิดีโอ+เสียงจากไฟล์อ้างอิง)`,
      desc_th: `ใส่รูปหน้าตัวละคร คลิปท่าทาง หรือไฟล์เสียงต้นแบบ เพื่อให้ AI สร้างวิดีโอพร้อมเสียงพูดโดยคงหน้าตาและน้ำเสียงเดิม`,
      rec_th: `★ แนะนำ: เลือกโหมดนี้เมื่อมีรูปตัวละคร/สินค้าต้นแบบ หรือต้องการสลับตัวละครตามคลิป (Viggle Remake)`,
      title_en: `Ref2VA Mode (Reference → Video + Audio)`,
      desc_en: `Generates video with synced speech while preserving character face, outfit, or voice from reference files.`,
      rec_en: `★ Recommended: Use whenever you have character/product reference photos or run Viggle Remake.`,
    },
    tab_t2v: {
      title_th: `โหมด FL2VA,T2V (ข้อความ / คีย์เฟรม → วิดีโอ+เสียง)`,
      desc_th: `สร้างวิดีโอพร้อมเสียงจากคำบรรยายล้วน (T2V) หรือกำหนดภาพเฟรมแรกและเฟรมจบของคลิป (FL2VA)`,
      rec_th: `★ แนะนำ: เลือกเมื่อต้องการเสกคลิปใหม่จากข้อความล้วน หรือทำภาพนิ่งให้ขยับตามคีย์เฟรมเปิด-ปิด`,
      title_en: `FL2VA,T2V Mode (Text / Keyframes → Video + Audio)`,
      desc_en: `Creates video+audio from pure text prompts (T2V) or animates between First and Last keyframes (FL2VA).`,
      rec_en: `★ Recommended: Use for pure text-to-video generation or animating start/end still frames.`,
    },
    tab_image: {
      title_th: `โหมด Image (สร้างและแก้ไขภาพนิ่งคมชัดสูง)`,
      desc_th: `สร้างภาพนิ่งละเอียดสูงถึง 16.8 MP (H3-Image) หรือสร้างภาพพร้อมตัวหนังสือคมกริบและแก้ชุด/ฉาก (Ideogram 4.6)`,
      rec_th: `★ แนะนำ: สร้างภาพตัวละครต้นแบบที่นี่ก่อน แล้วนำไปต่อยอดสร้างวิดีโอในโหมด Ref2VA หรือ FL2VA`,
      title_en: `Image Mode (High-Res Stills & Typography)`,
      desc_en: `Generates 16.8 MP studio stills (H3-Image) or sharp text designs & reference edits (Ideogram 4.6).`,
      rec_en: `★ Recommended: Create character sheets here first, then animate them in Ref2VA or FL2VA.`,
    },
    top_warm: {
      title_th: `โหมด Warm (ค้างโมเดลในแรม)`,
      desc_th: `เก็บโมเดลที่เพิ่งใช้ไว้ในแรมการ์ดจอชั่วคราว เพื่อเจนคลิปรอบถัดไปไวขึ้นโดยไม่ต้องรอโหลดโมเดลซ้ำ`,
      rec_th: `★ แนะนำ: ปิดไว้สำหรับงานทั่วไป (ประหยัดแรม) · คลิกเปิดเมื่อจะเจนต่อเนื่องหลายคลิปติดกัน`,
      title_en: `Warm Engine Mode`,
      desc_en: `Keeps the active model resident in GPU memory so consecutive renders start immediately without reloading.`,
      rec_en: `★ Recommended: Off for general use (frees VRAM); click to enable during multi-clip batch sessions.`,
    },
    top_yt_tutorial: {
      title_th: `คลิปสอนวิธีใช้งาน (YouTube Playlist)`,
      desc_th: `คลิกเพื่อเปิดรับชมวิดีโอสอนการใช้งาน Tela Studio Pro ทีละขั้นตอนบนช่อง YouTube (เปิดในแท็บใหม่)`,
      rec_th: `★ แนะนำสำหรับมือใหม่: ดูควบคู่ไปพร้อมกับการทดลองกดใช้งานจริง จะเข้าใจไวที่สุดครับ`,
      title_en: `Video Tutorial Playlist (YouTube)`,
      desc_en: `Opens the step-by-step Tela Studio Pro video tutorial playlist on YouTube in a new browser tab.`,
      rec_en: `★ Recommended for beginners: Watch alongside the app to master every workflow quickly.`,
    },
    top_theme: {
      title_th: `สลับโหมดสีหน้าจอ (สว่าง / มืด)`,
      desc_th: `คลิกเพื่อสลับโทนสีทั้งโปรแกรมระหว่างโหมดสว่างและโหมดมืด พร้อมจดจำค่าที่เลือกไว้อัตโนมัติ`,
      rec_th: `★ แนะนำ: โหมดสว่างอ่านคมชัดในที่แสงจ้า · โหมดมืดสบายตาเวลาทำงานกลางคืนหรือเช็กสีวิดีโอ`,
      title_en: `Color Theme Toggle (Light / Dark)`,
      desc_en: `Switches the entire interface between Light and Dark themes and remembers your preference.`,
      rec_en: `★ Recommended: Light mode for bright rooms; Dark mode for night work and accurate video color preview.`,
    },
    top_sys_menu: {
      title_th: `เมนูระบบ & อัปเดต (System Menu)`,
      desc_th: `ศูนย์รวมตั้งค่าระบบ, ภาษา/ขนาดตัวอักษร, ดาวน์โหลดโมเดล, แปลงโมเดล 4-Bit, เช็กอัปเดตเวอร์ชัน และปิดโปรแกรมคืน VRAM`,
      rec_th: `★ แนะนำ: คลิกเพื่อจัดการโฟลเดอร์โมเดล ดาวน์โหลดโมเดลเพิ่ม หรือกดเช็กอัปเดตเวอร์ชันใหม่`,
      title_en: `System Menu & Updates`,
      desc_en: `Central menu for system settings, language/font size, model downloads, 4-bit conversion, updates, and clean shutdown.`,
      rec_en: `★ Recommended: Click to manage model folders, download add-ons, or check for Engine & UI updates.`,
    },

    // Left Column — Cards & Model Controls
    preset: {
      title_th: `Preset ค่าที่ชอบ`,
      desc_th: `ชุดการตั้งค่าสำเร็จรูปที่รวมโมเดล, LoRA, ความละเอียด และสเต็ปไว้ในคลิกเดียว`,
      rec_th: `★ แนะนำ: เลือก Preset มาตรฐานก่อนเริ่มงาน หรือกด 💾 เซฟ เก็บสูตรที่ใช้บ่อย`,
      title_en: `Favorite Presets`,
      desc_en: `One-click saved setups bundling model, LoRA, resolution, and sampler steps.`,
      rec_en: `★ Recommended: Pick a built-in preset to start fast, or click 💾 Save for your own setup.`,
    },
    btn_preset_count: {
      title_th: `จัดการรายการ Preset ทั้งหมด`,
      desc_th: `เปิดหน้าต่างดูรายการ Preset ทั้งหมดในเครื่อง เพื่อคลิกเลือกใช้งาน แก้ไขชื่อ หรือลบรายการที่ไม่ใช้`,
      rec_th: `★ แนะนำ: คลิกเมื่อต้องการค้นหา เปลี่ยนชื่อ หรือจัดระเบียบ Preset ที่บันทึกไว้`,
      title_en: `Manage All Presets`,
      desc_en: `Opens the Preset Manager dialog to browse, load, rename, or delete saved presets.`,
      rec_en: `★ Recommended: Click anytime you want to organize or rename your presets.`,
    },
    btn_import_meta: {
      title_th: `ดึงค่าจากภาพ/วิดีโอ`,
      desc_th: `ดึงโมเดล, LoRA, ความละเอียด, Seed และ Prompt ที่ฝังอยู่ในไฟล์วิดีโอ (.mp4) หรือภาพ (.png) กลับมาตั้งค่าให้ครบชุดทันที`,
      rec_th: `★ แนะนำ: คลิกเลือกไฟล์ หรือลากไฟล์ผลงานโยนเข้าหน้าต่างเว็บตรงไหนก็ได้เลย`,
      title_en: `Load Settings from Image/Video`,
      desc_en: `Restores checkpoint, LoRAs, resolution, seed, and prompt embedded inside a rendered .mp4 or .png file.`,
      rec_en: `★ Recommended: Click to browse a file, or drag-and-drop any rendered media onto the page.`,
    },
    checkpoint: {
      title_th: `โมเดลหลัก (Checkpoint)`,
      desc_th: `สมองหลักของ AI ที่ใช้สร้างวิดีโอ เสียงพูด หรือภาพนิ่งตามแท็บที่เลือก`,
      rec_th: `★ แนะนำ: การ์ดจอ RTX 50 เลือก NVFP4 · การ์ดจอ RTX 30/40 เลือก INT4 เพื่อประหยัดแรม`,
      title_en: `Main Checkpoint`,
      desc_en: `Primary AI base model used to generate video, speech audio, or still images.`,
      rec_en: `★ Recommended: Choose NVFP4 on RTX 50 GPUs, or INT4 on RTX 30/40 GPUs to save VRAM.`,
    },
    "quant-select": {
      title_th: `ความแม่นยำ (Precision)`,
      desc_th: `ระดับบิตการคำนวณของโมเดล ยิ่งบิตต่ำยิ่งเรนเดอร์ไวและกินแรมการ์ดจอน้อยลง`,
      rec_th: `★ แนะนำ: เลือก auto — เลือกตามไฟล์ (สมดุลและตรงกับไฟล์โมเดลที่สุด)`,
      title_en: `Compute Precision`,
      desc_en: `Model compute bit-depth; lower precision runs faster and uses less VRAM.`,
      rec_en: `★ Recommended: Keep "auto — match file" for automatic optimal precision.`,
    },
    "dwd-adapter-select": {
      title_th: `พรีวิวด่วน pi-H3 DWD`,
      desc_th: `ตัวช่วยพรีวิวคลิปและเสียงแบบเร่งด่วนใน 2–4 สเต็ปโดยข้ามการถอดรหัส Video VAE เต็มรูปแบบ`,
      rec_th: `★ แนะนำ: ปิดไว้สำหรับงานจริง · เปิดเฉพาะตอนอยากเทสต์จังหวะคลิปไวๆ`,
      title_en: `Fast Preview (pi-H3 DWD)`,
      desc_en: `Ultra-fast 2–4 step video+audio preview adapter that bypasses full Video VAE decoding.`,
      rec_en: `★ Recommended: Off for final renders; enable only for quick motion/dialogue tests.`,
    },
    "chk-ideogram-snapback": {
      title_th: `ล็อกฉากหลังภาพต้นฉบับ (--snapback)`,
      desc_th: `คงพิกเซลพื้นหลังของภาพอ้างอิงไว้เดิม 100% แก้ไขเฉพาะเสื้อผ้าหรือจุดที่สั่งในโหมด Ideogram 4.6`,
      rec_th: `★ แนะนำ: ติ๊กเปิดไว้เมื่อต้องการแก้ภาพอ้างอิงโดยไม่ให้ฉากหลังเพี้ยน`,
      title_en: `Lock Original Background (--snapback)`,
      desc_en: `Preserves untouched background pixels 100% during Ideogram 4.6 reference image edits.`,
      rec_en: `★ Recommended: Keep checked when editing outfits or objects on an existing photo.`,
    },
    lora: {
      title_th: `รายการ LoRA`,
      desc_th: `โมเดลเสริมขนาดเล็กสำหรับเร่งความเร็ว (เช่น Pika 6-Step, AnyFlow2) หรือปรับสไตล์ภาพ`,
      rec_th: `★ แนะนำ: ใส่ LoRA เร่งสปีด 1 ตัวเพื่อให้เรนเดอร์จบไวใน 6–8 สเต็ป`,
      title_en: `LoRA Stack`,
      desc_en: `Lightweight add-on adapters for fast 6–8 step generation (Pika, AnyFlow2) or visual styles.`,
      rec_en: `★ Recommended: Use 1 speed/distill LoRA so renders finish cleanly in 6–8 steps.`,
    },
    lora_strength: {
      title_th: `ความแรง LoRA (Strength)`,
      desc_th: `น้ำหนักอิทธิพลของไฟล์ LoRA ต่อภาพและการเคลื่อนไหว`,
      rec_th: `★ แนะนำ: 1.00 สำหรับ LoRA เร่งสปีดหลัก · 0.50–0.80 หากผสม LoRA สไตล์เพิ่ม`,
      title_en: `LoRA Strength`,
      desc_en: `Controls how strongly each LoRA influences motion and visual style.`,
      rec_en: `★ Recommended: 1.00 for primary distill LoRAs; 0.50–0.80 when blending style LoRAs.`,
    },
    refmod: {
      title_th: `RefMod ตัวละคร`,
      desc_th: `ไฟล์โปรไฟล์ตัวละคร/สไตล์สำเร็จรูปที่แพ็กไว้เรียกใช้ซ้ำโดยไม่ต้องอัปโหลดรูปใหม่ทุกครั้ง`,
      rec_th: `★ แนะนำ: สร้างเก็บไว้สำหรับตัวละครหลักที่ใช้ถ่ายทำหลายตอน`,
      title_en: `Character RefMod`,
      desc_en: `Reusable pre-packed character or style profile so you don't have to re-upload reference media.`,
      rec_en: `★ Recommended: Create a RefMod for recurring characters used across multiple episodes.`,
    },
    "rm-new-name": {
      title_th: `ชื่อไฟล์ RefMod ใหม่`,
      desc_th: `ชื่อสำหรับบันทึกไฟล์ตัวละคร RefMod ไว้เรียกใช้ในรายการด้านบน`,
      rec_th: `★ แนะนำ: ตั้งชื่อภาษาอังกฤษสั้นๆ จำง่าย เช่น Hero_Girl`,
      title_en: `New RefMod Name`,
      desc_en: `Filename used to save and select your custom RefMod profile.`,
      rec_en: `★ Recommended: Use a short, clear name such as Hero_Girl.`,
    },
    "rm-new-file": {
      title_th: `ไฟล์ต้นฉบับ RefMod`,
      desc_th: `ไฟล์ภาพ วิดีโอ หรือเสียงต้นแบบที่จะนำมาสกัดเป็นโปรไฟล์ RefMod`,
      rec_th: `★ แนะนำ: ใช้ภาพใบหน้า/ตัวละครที่ชัดเจน แสงสว่างเคลียร์ ไม่มีสิ่งบดบัง`,
      title_en: `RefMod Source Media`,
      desc_en: `Reference image, video, or audio clip to encode into a reusable RefMod.`,
      rec_en: `★ Recommended: Pick a clear, well-lit character photo without obstructions.`,
    },
    "rm-concept": {
      title_th: `ประเภทต้นแบบ (Concept)`,
      desc_th: `บอก AI ว่าไฟล์นี้ต้องการให้จำอะไรเป็นหลัก (ตัวละคร, สไตล์ภาพ, วัตถุ หรือฉาก)`,
      rec_th: `★ แนะนำ: เลือก character สำหรับล็อกหน้าตาและชุดตัวละคร`,
      title_en: `RefMod Concept`,
      desc_en: `Tells the AI whether to lock a character, visual style, object, or scene.`,
      rec_en: `★ Recommended: Choose "character" to preserve face and outfit identity.`,
    },
    "rm-retention": {
      title_th: `ระดับความเหมือน (Retention)`,
      desc_th: `กำหนดว่าจะล็อกรายละเอียดจากต้นฉบับแน่นแค่ไหน`,
      rec_th: `★ แนะนำ: เลือก fully_preserved เพื่อให้หน้าตาเหมือนต้นฉบับมากที่สุด`,
      title_en: `Identity Retention`,
      desc_en: `Controls how strictly features from the reference media are preserved.`,
      rec_en: `★ Recommended: Choose "fully_preserved" for maximum face and outfit consistency.`,
    },
    "rm-dtype": {
      title_th: `ความละเอียดไฟล์ RefMod (Dtype)`,
      desc_th: `รูปแบบทศนิยมที่ใช้บันทึกข้อมูลโปรไฟล์ RefMod`,
      rec_th: `★ แนะนำ: เลือก bf16 หรือ f32 (f32 แม่นยำสุด · bf16 ไฟล์เล็กลงครึ่งหนึ่ง)`,
      title_en: `RefMod Data Type (Dtype)`,
      desc_en: `Numeric precision used when saving the encoded RefMod file.`,
      rec_en: `★ Recommended: f32 for maximum fidelity, or bf16 for half the file size.`,
    },
    "rm-desc": {
      title_th: `คำอธิบายตัวละคร (Description)`,
      desc_th: `ข้อความสั้นๆ ช่วยระบุลักษณะเด่นของตัวละครกำกับไว้ในไฟล์ RefMod`,
      rec_th: `★ แนะนำ: เขียนสั้นๆ เช่น Young Thai woman with long black hair (หรือเว้นว่างได้)`,
      title_en: `RefMod Description`,
      desc_en: `Optional short note describing key character traits inside the RefMod.`,
      rec_en: `★ Recommended: Brief phrase like "Young woman with dark hair" (or leave blank).`,
    },
    refs: {
      title_th: `ไฟล์อ้างอิง (Reference Media)`,
      desc_th: `ช่องใส่ภาพ วิดีโอ หรือเสียงต้นแบบ เพื่อให้ AI สร้างคลิปโดยยึดหน้าตัวละครหรือน้ำเสียงเดิม`,
      rec_th: `★ แนะนำ: อ้างถึงใน Prompt เป็น <Picture 1>, <Video 1>, <Audio 1> ตามลำดับช่อง`,
      title_en: `Reference Media`,
      desc_en: `Dropzones for reference images, videos, or voice clips to lock character appearance and voice.`,
      rec_en: `★ Recommended: Refer to slots in your prompt as <Picture 1>, <Video 1>, or <Audio 1>.`,
    },
    fl2va_keyframes: {
      title_th: `คีย์เฟรมเปิด-ปิด (First / Last Frame)`,
      desc_th: `กำหนดภาพเฟรมแรกและ/หรือเฟรมจบของวิดีโอในโหมด FL2VA เพื่อให้ AI สร้างภาพเคลื่อนไหวเชื่อมระหว่างกัน`,
      rec_th: `★ แนะนำ: ใส่เฉพาะเฟรมแรกสำหรับ I2V หรือใส่ทั้งคู่เมื่อต้องการล็อกท่าจบ (เว้นว่างได้หากทำ T2V)`,
      title_en: `First / Last Keyframes (FL2VA)`,
      desc_en: `Sets the opening and/or ending frame in FL2VA mode so AI animates smoothly between them.`,
      rec_en: `★ Recommended: Drop First Frame for I2V, both for start-to-end transitions, or leave empty for T2V.`,
    },
    "chk-seamless-loop": {
      title_th: `ทำคลิปวนลูปเนียน (Seamless Loop)`,
      desc_th: `ใช้ภาพเฟรมแรกเป็นเฟรมสุดท้ายอัตโนมัติ เพื่อให้คลิปเล่นวนซ้ำได้แบบไร้รอยต่อ`,
      rec_th: `★ แนะนำ: ปิดไว้สำหรับคลิปทั่วไป · เปิดเฉพาะตอนทำคลิป Background วนลูป`,
      title_en: `Seamless Loop`,
      desc_en: `Automatically reuses the First Frame as the Last Frame for endless looping clips.`,
      rec_en: `★ Recommended: Off for normal scenes; enable for seamless looping backgrounds.`,
    },
    ref_pics: {
      title_th: `ภาพอ้างอิง (<Picture 1..N>)`,
      desc_th: `ภาพใบหน้าตัวละคร สินค้า หรือฉากที่ต้องการให้ปรากฏในวิดีโอหรือภาพนิ่ง`,
      rec_th: `★ แนะนำ: ใส่ 1–3 ภาพที่เห็นหน้าชัด แสงเคลียร์ จะได้ผลลัพธ์ตรงปกและประหยัด VRAM`,
      title_en: `Reference Images (<Picture 1..N>)`,
      desc_en: `Character, product, or scene photos to maintain consistent identity in your output.`,
      rec_en: `★ Recommended: Use 1–3 clear, well-lit reference images for best likeness and speed.`,
    },
    ref_vids: {
      title_th: `วิดีโออ้างอิง (<Video 1..N>)`,
      desc_th: `คลิปต้นแบบสำหรับอ้างอิงท่าทาง จังหวะกล้อง หรือใช้เป็นคลิปไกด์ในโหมด Viggle Remake`,
      rec_th: `★ แนะนำ: ใช้คลิปสั้นกระชับ 3–10 วินาทีเพื่อไม่ให้กิน VRAM สูงเกินไป`,
      title_en: `Reference Videos (<Video 1..N>)`,
      desc_en: `Guide video clips for motion transfer, camera movement, or Viggle Remake character swap.`,
      rec_en: `★ Recommended: Keep reference clips short (3–10s) for fast, low-VRAM processing.`,
    },
    ref_auds: {
      title_th: `เสียงอ้างอิง (<Audio 1..N>)`,
      desc_th: `ไฟล์เสียงต้นแบบสำหรับโคลนโทนเสียงพูด (Voice Reference) หรือบังคับลิปซิงค์ตามไฟล์เสียง`,
      rec_th: `★ แนะนำ: ใช้ไฟล์เสียงพูดที่ใส ไม่มีเสียงดนตรีดังกลบ ความยาว 3–15 วินาที`,
      title_en: `Reference Audio (<Audio 1..N>)`,
      desc_en: `Voice sample for cloning speaker timbre or driving lip-sync in forced audio mode.`,
      rec_en: `★ Recommended: Use a clean 3–15s speech clip without loud background music.`,
    },
    extend_dub: {
      title_th: `ต่อคลิป (--extend) & พากย์เสียงทับ (--dub)`,
      desc_th: `เครื่องมือถ่ายต่อจากท้ายคลิปเดิมให้ยาวขึ้นแบบไร้รอยต่อ หรือพากย์เสียงใหม่ทับคลิปเดิมโดยภาพไม่เสีย`,
      rec_th: `★ แนะนำ: ปิดไว้เมื่อสร้างคลิปใหม่ · เปิดเมื่ออยากต่อคลิปบนจอหรือเปลี่ยนเสียงพากย์`,
      title_en: `Extend Video (--extend) & Audio Dub (--dub)`,
      desc_en: `Seamlessly continues an existing video clip or replaces its audio track with zero video quality loss.`,
      rec_en: `★ Recommended: Leave Off for new clips; open when continuing or re-dubbing a finished clip.`,
    },
    "video-tool-mode-select": {
      title_th: `โหมดทำงานกับคลิปวิดีโอเดิม`,
      desc_th: `เลือกว่าจะสร้างคลิปใหม่, ต่อความยาวท้ายคลิปเดิม (--extend) หรือพากย์เสียงใหม่ทับคลิปเดิม (--dub)`,
      rec_th: `★ แนะนำ: เลือก "ปิด" สำหรับงานทั่วไป หรือเลือกตามงานที่ต้องการแก้ไขคลิปเดิม`,
      title_en: `Existing Video Tool Mode`,
      desc_en: `Selects normal new generation, seamless clip continuation (--extend), or lossless re-dubbing (--dub).`,
      rec_en: `★ Recommended: Keep "Off" for new generations; switch to Extend or Dub when working on an existing clip.`,
    },
    "extend-anchor-input": {
      title_th: `เฟรมเชื่อมรอยต่อ (Anchor Frames)`,
      desc_th: `จำนวนเฟรมท้ายคลิปเดิมที่นำมาล็อกเป็นสะพานเชื่อมเข้าสู่ฉากใหม่ในโหมด --extend`,
      rec_th: `★ แนะนำ: ใช้ค่ามาตรฐาน 39 เฟรม (~1.6 วินาที) รอยต่อจะสมูทเป็นธรรมชาติที่สุด`,
      title_en: `Anchor Frames`,
      desc_en: `Number of trailing frames from the source clip locked as context when extending a video.`,
      rec_en: `★ Recommended: 39 frames (~1.6s) gives the smoothest motion and audio continuity.`,
    },
    "chk-extend-inherit-size": {
      title_th: `ใช้ขนาดภาพตามคลิปเดิมอัตโนมัติ`,
      desc_th: `ล็อกความกว้าง×สูงของคลิปส่วนที่ต่อเพิ่มให้เท่ากับคลิปต้นฉบับเป๊ะโดยไม่ต้องตั้งเอง`,
      rec_th: `★ แนะนำ: ติ๊กเปิดไว้เสมอ เพื่อป้องกันภาพบิดเบี้ยวช่วงรอยต่อ`,
      title_en: `Inherit Source Resolution`,
      desc_en: `Automatically matches the output width and height to the source video being extended.`,
      rec_en: `★ Recommended: Keep checked so aspect ratio and framing match seamlessly.`,
    },
    "chk-extend-soft": {
      title_th: `เชื่อมรอยต่อนุ่มนวล (:soft)`,
      desc_th: `คลายการล็อกเฟรมช่วงรอยต่อเล็กน้อย เหมาะเมื่อต้องการเปลี่ยนมุมกล้องหรือเปลี่ยนท่าทางใหม่`,
      rec_th: `★ แนะนำ: ปิดไว้หากถ่ายต่อเนื่องมุมเดิม · เปิดเมื่ออยากให้ฉากเปลี่ยนจังหวะนุ่มขึ้น`,
      title_en: `Soft Transition (:soft)`,
      desc_en: `Slightly relaxes frame locking across the splice boundary for smoother pose or camera shifts.`,
      rec_en: `★ Recommended: Off for continuous takes; enable if motion feels too stiff at the splice.`,
    },
    "chk-extend-no-audio": {
      title_th: `ไม่ล็อกเสียงเดิมในช่วงรอยต่อ (:no-audio)`,
      desc_th: `สั่งให้ AI สร้างเสียงบรรยากาศ/เสียงพูดใหม่ทั้งหมดโดยไม่ยึดเสียงท้ายคลิปเดิม`,
      rec_th: `★ แนะนำ: ปิดไว้หากเป็นบทสนทนาต่อเนื่อง · เปิดเมื่อต้องการเปลี่ยนซาวด์ฉากใหม่`,
      title_en: `Ignore Source Audio at Splice (:no-audio)`,
      desc_en: `Generates fresh audio in the extended section without conditioning on trailing source audio.`,
      rec_en: `★ Recommended: Off to keep voice/ambience continuous; check when switching to new audio.`,
    },
    inpaint_card: {
      title_th: `แก้เฉพาะจุด Inpaint & ซ่อมใบหน้า (FaceFix)`,
      desc_th: `ระบายมาสก์สีขาวทับจุดที่เพี้ยนหรือใบหน้าที่อยู่ไกล เพื่อให้ AI วาดซ่อมเฉพาะจุดนั้นโดยไม่แก้ทั้งคลิป`,
      rec_th: `★ แนะนำ: ใช้ปุ่ม "📌 ใช้ผลลัพธ์บนจอ" คู่กับ "🖌️ วาดมาสก์" เมื่อต้องการซ่อมหน้าหรือมือ`,
      title_en: `Localized Inpaint & FaceFix`,
      desc_en: `Repaints only white-masked areas (such as distant faces or hands) while keeping unmasked pixels intact.`,
      rec_en: `★ Recommended: Click "📌 Use Stage Output" + "🖌️ Paint Mask" after a render to fix details.`,
    },
    "chk-inpaint-enabled": {
      title_th: `เปิดใช้งานโหมดแก้ไขเฉพาะจุด`,
      desc_th: `สวิตช์เปิดระบบส่งไฟล์ต้นฉบับ (--canvas) และมาสก์ขาว-ดำ (--mask) เข้าสู่การเรนเดอร์`,
      rec_th: `★ แนะนำ: เปิดเฉพาะตอนซ่อมงาน และอย่าลืมติ๊กออกเมื่อกลับไปสร้างคลิปใหม่`,
      title_en: `Enable Inpaint Mode (--canvas + --mask)`,
      desc_en: `Activates localized repainting using the Canvas source media and black-and-white Mask.`,
      rec_en: `★ Recommended: Enable only while fixing a clip/image; uncheck before starting a new scene.`,
    },
    "chk-facefix": {
      title_th: `ซ่อมใบหน้าระยะไกลคมชัดสูง (--facefix)`,
      desc_th: `ครอปซูมเฉพาะบริเวณมาสก์ขึ้นมาเรนเดอร์ความละเอียดสูงแล้วแปะกลับเนียนๆ เร็วกว่าเดิม 3–7 เท่า`,
      rec_th: `★ แนะนำ: ติ๊กเปิดเมื่อระบายมาสก์ซ่อมใบหน้าตัวละครที่ยืนอยู่ไกลให้คมชัด`,
      title_en: `High-Detail FaceFix (--facefix)`,
      desc_en: `Crops around the painted mask, renders at full detail, and blends back 3–7× faster.`,
      rec_en: `★ Recommended: Check this whenever repairing small or distant character faces.`,
    },
    "chk-keep-canvas-audio": {
      title_th: `รักษาเสียงเดิมจากคลิปต้นฉบับ`,
      desc_th: `เก็บเสียงพูดและซาวด์เดิมของคลิปต้นฉบับไว้ 100% ระหว่างการซ่อมภาพเฉพาะจุด`,
      rec_th: `★ แนะนำ: ติ๊กเปิดไว้เสมอ เพื่อให้เสียงลิปซิงค์เดิมไม่เปลี่ยน`,
      title_en: `Keep Original Canvas Audio`,
      desc_en: `Preserves 100% of the original dialogue and audio track while repainting visual regions.`,
      rec_en: `★ Recommended: Keep checked so existing lip-sync and audio remain untouched.`,
    },
    "inpaint-denoise-input": {
      title_th: `ความแรงการวาดใหม่ (Denoise)`,
      desc_th: `กำหนดว่าจุดที่ระบายมาสก์จะถูกวาดใหม่มากน้อยแค่ไหน (ค่าน้อย = คงโครงเดิม, ค่ามาก = เปลี่ยนใหม่)`,
      rec_th: `★ แนะนำ: 0.55–0.70 สำหรับซ่อมใบหน้า (FaceFix) · 0.85–1.00 สำหรับเปลี่ยนวัตถุใหม่`,
      title_en: `Inpaint Denoise Strength`,
      desc_en: `Controls how much the masked area changes (lower keeps original structure, higher redraws freely).`,
      rec_en: `★ Recommended: 0.55–0.70 for subtle FaceFix; 0.85–1.00 when replacing objects.`,
    },
    "mask-feather-input": {
      title_th: `ความฟุ้งขอบมาสก์ (Feather)`,
      desc_th: `เกลี่ยขอบมาสก์ให้นุ่มนวลเป็นพิกเซล เพื่อไม่ให้เห็นรอยตัดระหว่างจุดที่แก้กับภาพเดิม`,
      rec_th: `★ แนะนำ: ตั้งไว้ที่ 10–16 px ขอบจะกลืนเนียนเป็นธรรมชาติ`,
      title_en: `Mask Edge Feather (px)`,
      desc_en: `Softens mask edges in pixels so repainted areas blend invisibly into the surrounding frame.`,
      rec_en: `★ Recommended: 10–16 px for seamless, invisible blending.`,
    },
    "mask-grow-input": {
      title_th: `ขยายพื้นที่มาสก์ (Grow)`,
      desc_th: `เผื่อขอบเขตสีขาวของมาสก์กว้างออกไปรอบๆ อัตโนมัติ ช่วยครอบคลุมเงาหรือปอยผมที่ขยับ`,
      rec_th: `★ แนะนำ: ตั้งไว้ที่ 6–12 px เพื่อกันขอบใบหน้าตกหล่นเวลามีการขยับ`,
      title_en: `Mask Grow / Expand (px)`,
      desc_en: `Expands the white mask boundary outward in pixels to cover moving hair or edges.`,
      rec_en: `★ Recommended: 6–12 px so moving facial edges stay cleanly inside the mask.`,
    },
    "chk-mask-invert": {
      title_th: `สลับสีมาสก์ ขาว↔ดำ (:invert)`,
      desc_th: `กลับด้านให้แก้เฉพาะพื้นที่สีดำ และล็อกพื้นที่สีขาวไว้แทน`,
      rec_th: `★ แนะนำ: ปิดไว้ตามปกติ (ใช้เฉพาะเมื่อต้องการล็อกตัวละครไว้แล้วเปลี่ยนฉากหลังทั้งหมด)`,
      title_en: `Invert Mask (:invert)`,
      desc_en: `Swaps white and black mask regions so the background is repainted instead of the painted subject.`,
      rec_en: `★ Recommended: Leave unchecked normally; check only to keep the subject and replace the background.`,
    },
    viggle_card: {
      title_th: `สลับตัวละครตามคลิป (Viggle Remake)`,
      desc_th: `เปลี่ยนคนในคลิปท่าทางต้นแบบให้กลายเป็นตัวละครจากรูปภาพของเราโดยคงท่าเต้น/การขยับเดิมไว้ใน 6 สเต็ป`,
      rec_th: `★ แนะนำ: ติ๊กเปิดโหมด ใส่คลิปท่าทาง + ภาพตัวละคร แล้วกดปุ่ม ✨ ใส่ Prompt สลับตัวละครอัตโนมัติ`,
      title_en: `Character Swap from Video (Viggle Remake)`,
      desc_en: `Replaces the person in a motion guide video with your reference character photo in 6 fast steps.`,
      rec_en: `★ Recommended: Toggle on, drop Guide Video + Character Photo, and click ✨ Auto-Fill Swap Prompt.`,
    },
    "chk-remake-mode": {
      title_th: `สวิตช์โหมดสลับตัวละคร (6 สเต็ป)`,
      desc_th: `เมื่อเปิด ระบบจะเลือกโมเดล Viggle Remake, พัก LoRA และตั้งค่า euler 6 สเต็ปพร้อมเสียงต้นฉบับให้อัตโนมัติ`,
      rec_th: `★ แนะนำ: เปิดเมื่อต้องการสลับตัวละคร และติ๊กออกเมื่อกลับไปสร้างวิดีโอทั่วไป (ระบบคืนค่าเดิมให้อัตโนมัติ)`,
      title_en: `Enable 6-Step Character Swap`,
      desc_en: `Automatically selects the Viggle Remake model, pauses LoRAs, and sets 6-step euler + source audio.`,
      rec_en: `★ Recommended: Check to swap characters; uncheck to restore your previous model & settings.`,
    },
    "pins-input": {
      title_th: `ปักหมุดเลขเฟรม (Frame Pins)`,
      desc_th: `บังคับให้ภาพอ้างอิงแต่ละช่องไปล็อกปรากฏตรงเลขเฟรมที่กำหนด (คั่นด้วยลูกน้ำตามลำดับรูป)`,
      rec_th: `★ แนะนำ: เว้นว่างไว้สำหรับงานทั่วไป (ใช้เฉพาะงานกำกับคีย์เฟรมขั้นสูง เช่น none,0)`,
      title_en: `Frame Pins (--pins)`,
      desc_en: `Pins each reference image to a specific video frame number (comma-separated per reference slot).`,
      rec_en: `★ Recommended: Leave empty for standard use; set values like "none,0" only for manual frame pinning.`,
    },
    "keyframe-until-input": {
      title_th: `ระยะเวลาคุมคีย์เฟรม (Keyframe Until)`,
      desc_th: `สัดส่วนช่วงสเต็ป (0–1) ที่ให้คีย์เฟรมหรือหมุดล็อกเฟรมบังคับโครงสร้างภาพ`,
      rec_th: `★ แนะนำ: ค่ามาตรฐาน 0.90 (ล็อกแม่นยำและปล่อยปลาย 10% สุดท้ายให้ภาพเนียน)`,
      title_en: `Keyframe Until (0–1)`,
      desc_en: `Fraction of denoising steps (0–1) during which pinned keyframes remain actively enforced.`,
      rec_en: `★ Recommended: Keep 0.90 for accurate keyframe adherence with natural final polish.`,
    },

    // Center Column — Stage & Prompt
    output_stage: {
      title_th: `เวทีแสดงผลลัพธ์ (Output Stage)`,
      desc_th: `หน้าจอแสดงภาพพรีวิวสดขณะเรนเดอร์ และเล่นวิดีโอ/ภาพนิ่งที่เจนเสร็จพร้อมปุ่มอัพสเกล ×2 ด่วน`,
      rec_th: `★ แนะนำ: เปิดปุ่ม "พรีวิวสด" ไว้เพื่อดูภาพตั้งแต่สเต็ปแรกๆ ได้เลย`,
      title_en: `Output Stage`,
      desc_en: `Displays live step-by-step TAEH3 previews during rendering and plays completed videos/images.`,
      rec_en: `★ Recommended: Keep "Live Preview" enabled to watch frames form early while rendering.`,
    },
    live_preview: {
      title_th: `พรีวิวสดขณะเรนเดอร์ (Live Preview)`,
      desc_th: `แสดงภาพตัวอย่างบนหน้าจอแบบสเต็ปต่อสเต็ประหว่างกำลังเรนเดอร์ ให้เห็นองค์ประกอบภาพทันทีโดยไม่ต้องรอจบ`,
      rec_th: `★ แนะนำ: เปิดไว้เสมอ (ตัวหนังสือสีส้ม) เพื่อเช็กมุมกล้องและท่าทางตั้งแต่สเต็ปแรกๆ`,
      title_en: `Live Step-by-Step Preview`,
      desc_en: `Streams live TAEH3 preview frames onto the stage after each denoising step while rendering.`,
      rec_en: `★ Recommended: Keep enabled (orange text) to inspect framing and motion early without waiting.`,
    },
    btn_upscale_stage: {
      title_th: `อัพสเกลวิดีโอบนจอ ×2 ด่วน`,
      desc_th: `ขยายคลิปวิดีโอบนจอให้คมชัดขึ้น 2 เท่าด้วยเอ็นจิน C++ ความเร็วสูง พร้อมคงเสียงพูดเดิม 100%`,
      rec_th: `★ แนะนำ: เจนคลิปขนาดปกติให้ถูกใจก่อน แล้วกดปุ่มนี้ขยายเป็นระดับ 2K เฉพาะช็อตที่เลือกใช้จริง`,
      title_en: `Quick ×2 Video Upscale`,
      desc_en: `Upscales the current stage video (.mp4) by 2× in fast native C++ while preserving 100% of audio.`,
      rec_en: `★ Recommended: Render video at standard size first, then 1-click upscale your favorite takes to 2K.`,
    },
    btn_reveal_file: {
      title_th: `เปิดโฟลเดอร์เก็บไฟล์ผลงาน (Outputs)`,
      desc_th: `เปิดหน้าต่าง Windows Explorer ไปยังโฟลเดอร์ที่บันทึกไฟล์วิดีโอ (.mp4) หรือภาพนิ่ง (.png) ทันที`,
      rec_th: `★ แนะนำ: คลิกเมื่อต้องการนำไฟล์ผลงานจริงไปตัดต่อหรืออัปโหลดลงโซเชียล`,
      title_en: `Open Output Folder`,
      desc_en: `Opens Windows Explorer directly at your Outputs folder and highlights the latest rendered file.`,
      rec_en: `★ Recommended: Click anytime you want to grab your finished .mp4 or .png file.`,
    },
    btn_stage_fullframe: {
      title_th: `ขยายภาพบนจอ (0% ↔ 50%)`,
      desc_th: `ค่าเริ่มต้นคือ 0% (ขนาดปกติ) · กดปุ่ม "ขยาย" เพื่อซูมภาพบนจอขึ้น 50% และกดอีกครั้งเพื่อย่อกลับเป็นขนาดเดิม 0%`,
      rec_th: `★ แนะนำ: กดขยาย 50% เมื่อต้องการส่องดูรายละเอียดคลิปหรือภาพแนวตั้งให้ใหญ่ขึ้นพอดีสายตา`,
      title_en: `Stage Zoom Toggle (0% ↔ 50%)`,
      desc_en: `Defaults to 0% (normal fit). Click "Zoom" to expand the stage view by 50%, and click again to return to 0%.`,
      rec_en: `★ Recommended: Use 50% zoom for comfortable viewing of portrait clips and still images.`,
    },
    btn_stage_fullscreen: {
      title_th: `เปิดเต็มจอ (Fullscreen)`,
      desc_th: `ขยายพื้นที่แสดงภาพพื้นสีดำ (Output Stage) ให้เต็มหน้าจอมอนิเตอร์ 100% ดูได้ทั้งคลิป ภาพนิ่ง และพรีวิวสด`,
      rec_th: `★ แนะนำ: กดดูภาพพรีวิวสดหรือผลงานแบบเต็มจอมอนิเตอร์ (กดปุ่ม Esc หรือปุ่มมุมขวาบนเพื่อออก)`,
      title_en: `Fullscreen`,
      desc_en: `Expands the black Output Stage display area to fill 100% of your monitor for videos, images, and Live Preview.`,
      rec_en: `★ Recommended: Press Esc or click the top-right Exit button anytime to return.`,
    },
    btn_start_render: {
      title_th: `เริ่มสร้างผลงาน (Render)`,
      desc_th: `สั่งให้ AI เริ่มสร้างวิดีโอ เสียงพูด หรือภาพนิ่งตามโมเดลและคำสั่ง Prompt ที่ตั้งค่าไว้`,
      rec_th: `★ แนะนำ: กด "✨ แปลงไทย → H3 Prompt" ก่อนกดปุ่มนี้หากยังพิมพ์บทบรรยายไว้เป็นภาษาไทย`,
      title_en: `Start Render`,
      desc_en: `Starts generating your video, synced speech audio, or still image with the current settings.`,
      rec_en: `★ Recommended: Click "✨ Thai → H3 Prompt" first if your prompt is still a short Thai brief.`,
    },
    btn_stop_render: {
      title_th: `หยุดการเรนเดอร์ทันที (Stop)`,
      desc_th: `ยกเลิกงานที่กำลังเรนเดอร์อยู่กลางคันและคืนพื้นที่แรมการ์ดจอทันทีโดยไม่ต้องรอจนจบ`,
      rec_th: `★ แนะนำ: กดหยุดได้เลยเมื่อดูจาก "พรีวิวสด" แล้วอยากเปลี่ยนมุมกล้องหรือคำพูดใหม่ เพื่อประหยัดเวลา`,
      title_en: `Stop Render Immediately`,
      desc_en: `Cancels the active render right away and releases GPU memory without waiting for completion.`,
      rec_en: `★ Recommended: Stop early anytime Live Preview shows framing you want to adjust.`,
    },
    prompt_editor: {
      title_th: `คำสั่งบรรยายฉาก (Prompt & Storyboard)`,
      desc_th: `ช่องเขียนบทบรรยายฉาก มุมกล้อง และคำพูดตัวละคร (พิมพ์ภาษาไทยแล้วกดปุ่ม ✨ แปลงไทย → H3 Prompt ได้เลย)`,
      rec_th: `★ แนะนำ: พิมพ์ไทยสั้นๆ ระบุตัวละคร ฉาก คำพูด แล้วกด ✨ แปลงไทย → H3 Prompt ก่อนเรนเดอร์`,
      title_en: `Scene Prompt & Storyboard`,
      desc_en: `Describe your scene, camera action, and character dialogue (supports 1-click Thai → H3 Prompt conversion).`,
      rec_en: `★ Recommended: Write your scene idea & dialogue, then click "✨ Thai → H3 Prompt" before rendering.`,
    },
    btn_storyboard: {
      title_th: `โหมดหลายช็อตต่อเนื่อง (Storyboard)`,
      desc_th: `สั่งถ่ายหลายมุมกล้องหรือหลายฉากต่อเนื่องกันให้ออกมาเป็นคลิปวิดีโอไฟล์เดียวจบ โดยไม่ต้องรอโหลดโมเดลซ้ำ`,
      rec_th: `★ แนะนำ: ปิดไว้สำหรับคลิปช็อตเดียว · คลิกเปิดเมื่อต้องการกำกับเรื่องราวหลายคัตต่อเนื่อง`,
      title_en: `Multi-Shot Storyboard Mode`,
      desc_en: `Renders multiple sequential camera cuts into a single combined video file without reloading the model.`,
      rec_en: `★ Recommended: Off for single-shot clips; click to enable when directing multi-cut sequences.`,
    },
    btn_insert_beat: {
      title_th: `ตัวคั่นจังหวะคลิปยาว ( || )`,
      desc_th: `แทรกเครื่องหมาย || เพื่อแบ่งช่วงบทพูดและเหตุการณ์ในคลิปลองเทคยาว 20–60 วินาที ไม่ให้พูดประโยคซ้ำ`,
      rec_th: `★ แนะนำ: ใช้คู่กับความยาวคลิป 20s–60s (1 ช่วง || แทนเหตุการณ์ประมาณ 10–15 วินาที)`,
      title_en: `Long-Take Beat Separator ( || )`,
      desc_en: `Inserts " || " to divide dialogue and action across 20–60s long-take windows so lines don't repeat.`,
      rec_en: `★ Recommended: Use on 20s–60s long-take videos (~10–15 seconds of dialogue per beat).`,
    },
    btn_convert_thai: {
      title_th: `แปลงไทย → H3 Prompt / คืนพร้อมต์ไทย`,
      desc_th: `คลิกเพื่อแปลงคำบรรยายภาษาไทยเป็นโครงสร้าง H3 Prompt และคลิกปุ่มเดิมซ้ำ ("↩ คืนพร้อมต์ไทย") เพื่อสลับกลับเป็นข้อความไทยต้นฉบับ`,
      rec_th: `★ แนะนำ: พิมพ์เล่าฉากเป็นภาษาไทยแล้วกดปุ่มนี้ก่อน 🚀 เรนเดอร์ · หากต้องการแก้คำไทย กดปุ่มเดิมเพื่อคืนค่าได้ทันที`,
      title_en: `Thai → H3 Prompt / Restore Thai`,
      desc_en: `Converts a plain Thai brief into a structured H3 English prompt, and toggles back ("↩ Restore Thai Prompt") on a second click.`,
      rec_en: `★ Recommended: Convert your Thai brief before 🚀 Render; click the same button anytime to revert and edit your Thai text.`,
    },

    // Right Column — Aspect Ratio, Resolution & Duration
    aspect_ratio: {
      title_th: `แนวภาพ & ความละเอียด`,
      desc_th: `เลือกสัดส่วนกรอบภาพ เช่น 9:16 (TikTok/Reels/Shorts), 16:9 (YouTube) หรือ 21:9 (หนังจอกว้าง)`,
      rec_th: `★ แนะนำ: เลือกสัดส่วนก่อน ระบบจะตั้งขนาดพิกเซลที่เหมาะสมที่สุดให้อัตโนมัติ`,
      title_en: `Aspect Ratio & Resolution`,
      desc_en: `Selects frame aspect ratio: 9:16 (Reels/TikTok/Shorts), 16:9 (YouTube), or 21:9 (Cinematic).`,
      rec_en: `★ Recommended: Pick your target aspect ratio first—optimal pixel dimensions update automatically.`,
    },
    render_stages: {
      title_th: `โหมดเรนเดอร์ความละเอียด (Render Stage)`,
      desc_th: `เลือกระหว่าง "1 ขั้นตอน" (รันด้วยเอ็นจิน C++ Tela เร็วสูง) หรือ "2 ขั้นตอน" (ขยาย Latent ผ่าน ComfyUI)`,
      rec_th: `★ แนะนำ: เลือก "1 ขั้นตอน" คู่กับตัวอัพสเกล C++ ด้านล่าง เร็วและง่ายที่สุด`,
      title_en: `Render Stage Mode`,
      desc_en: `Chooses fast 1-Stage native C++ Tela rendering or 2-Stage ComfyUI 3D latent upscaling.`,
      rec_en: `★ Recommended: Use "1 Stage" paired with the native C++ Upscaler below for maximum speed.`,
    },
    res_preset: {
      title_th: `ขนาดความละเอียดแนะนำ`,
      desc_th: `ขนาดพิกเซล (กว้าง×สูง หาร 32 ลงตัว) ที่โมเดลถนัดที่สุด ทำให้สัดส่วนตัวละครไม่เพี้ยนและลิปซิงค์แม่นยำ`,
      rec_th: `★ แนะนำ: วิดีโอเลือกตัวเลือกที่มี ★ (~0.97 MP) แล้วเปิดอัพสเกล ×2 หากต้องการชัดระดับ 2K`,
      title_en: `Recommended Resolution`,
      desc_en: `Native ÷32 pixel sizes where the model produces accurate anatomy, motion, and lip-sync.`,
      rec_en: `★ Recommended: Pick the ★ (~0.97 MP) option for video, plus C++ ×2 Upscaler when you want 2K.`,
    },
    "size-input": {
      title_th: `ขนาดกำหนดเอง (กว้างxสูง)`,
      desc_th: `พิมพ์ความละเอียดพิกเซลเองได้อิสระ โดยตัวเลขทั้งกว้างและสูงต้องหารด้วย 32 ลงตัว`,
      rec_th: `★ แนะนำ: วิดีโอไม่ควรเกิน ~1.3 MP ในขั้นตอนแรก เพื่อป้องกันภาพซ้อน`,
      title_en: `Custom Size (WxH)`,
      desc_en: `Manual pixel dimensions; both width and height must be multiples of 32.`,
      rec_en: `★ Recommended: Keep 1-stage video around 0.9–1.3 MP to avoid duplicate limbs or slowdowns.`,
    },
    "native-upscaler-select": {
      title_th: `อัพสเกล C++ อัตโนมัติหลังเรนเดอร์`,
      desc_th: `ขยายวิดีโอหรือภาพนิ่งให้คมชัดระดับ Full HD / 2K / 4K ทันทีหลังเรนเดอร์เสร็จ พร้อมคงเสียงเดิม 100%`,
      rec_th: `★ แนะนำ: ปิดไว้ตอนเทสต์ · งานจริงเลือก ✨ อัตโนมัติ ×2 (โปรแกรมเลือกตัวที่เหมาะกับโมเดลให้เอง)`,
      title_en: `Auto Native C++ Upscaler`,
      desc_en: `Automatically upscales finished renders to crisp 2K/4K in native C++/CUDA while keeping 100% of audio.`,
      rec_en: `★ Recommended: Off while testing; pick ✨ Auto ×2 so the studio selects the best compatible upscaler automatically.`,
    },
    "stage1-mp-input": {
      title_th: `Stage 1 · ต้นแบบ (MP)`,
      desc_th: `งบเมกะพิกเซลของภาพร่างขั้นแรกในโหมด 2 ขั้นตอน (ComfyUI)`,
      rec_th: `★ แนะนำ: ตั้งไว้ที่ 0.50 MP เพื่อให้วางโครงท่าทางได้รวดเร็วและแม่นยำ`,
      title_en: `Stage 1 Base Megapixels`,
      desc_en: `Initial generation megapixel budget for 2-Stage ComfyUI rendering.`,
      rec_en: `★ Recommended: 0.50 MP for fast, natural base motion and framing.`,
    },
    "stage2-mp-input": {
      title_th: `Stage 2 · ขยายภาพ (MP)`,
      desc_th: `งบเมกะพิกเซลเป้าหมายหลังขยายและรีไฟน์ความคมชัดในโหมด 2 ขั้นตอน`,
      rec_th: `★ แนะนำ: 1.50 MP (คมชัดใกล้เคียง Full HD และไม่กิน VRAM จนล้น)`,
      title_en: `Stage 2 Target Megapixels`,
      desc_en: `Final high-resolution megapixel target refined during Stage 2 latent upscaling.`,
      rec_en: `★ Recommended: 1.50 MP for crisp near-1080p quality without excessive VRAM usage.`,
    },
    "stage1-scheduler-select": {
      title_th: `Stage 1 Scheduler`,
      desc_th: `รูปแบบการจัดจังหวะลดสัญญาณรบกวน (Noise Schedule) ของการเรนเดอร์ขั้นแรก`,
      rec_th: `★ แนะนำ: เลือก beta (★ แนะนำ) ให้ภาพคมและสีสมดุลที่สุด`,
      title_en: `Stage 1 Scheduler`,
      desc_en: `Noise timestep schedule used during Stage 1 ComfyUI sampling.`,
      rec_en: `★ Recommended: Keep "beta (★)" for balanced contrast and detail.`,
    },
    "stage2-sigmas-input": {
      title_th: `Stage 2 Refine Sigmas`,
      desc_th: `ชุดตัวเลขควบคุมจังหวะเกลี่ยความคมชัด 3 สเต็ปในขั้นตอนขยายภาพ Stage 2`,
      rec_th: `★ แนะนำ: ใช้ค่าเริ่มต้น 0.9035, 0.6316, 0.3158, 0.0000 ไม่ต้องแก้ไข`,
      title_en: `Stage 2 Refine Sigmas`,
      desc_en: `Manual sigma schedule driving the 3 high-resolution refinement steps in Stage 2.`,
      rec_en: `★ Recommended: Leave at default "0.9035, 0.6316, 0.3158, 0.0000".`,
    },
    duration: {
      title_th: `ความยาววิดีโอ (3s – 120s)`,
      desc_th: `กำหนดความยาวคลิปเป็นวินาที (24 เฟรม/วินาที · เลือกปุ่มลัดหรือกด '✎ กำหนดเอง' ได้สูงสุด 120 วินาที)`,
      rec_th: `★ แนะนำ: 6s–10s สำหรับช็อตสั้นทั่วไป · 15s สำหรับฉากพูดคุยเต็มประโยค`,
      title_en: `Video Duration (3s – 120s)`,
      desc_en: `Target clip length in seconds at 24 fps (pick a quick preset or click '✎ Custom' up to 120s).`,
      rec_en: `★ Recommended: 6s–10s for standard shots, or 15s for full dialogue scenes.`,
    },
    longtake: {
      title_th: `คลิปลองเทคยาวพิเศษ (20s – 120s)`,
      desc_th: `เรนเดอร์คลิปต่อเนื่องยาวสูงสุด 120 วินาที (2 นาที) โดยกิน VRAM เท่ากับคลิปสั้นด้วยระบบแบ่งช่วงอัตโนมัติ`,
      rec_th: `★ แนะนำ: คั่นบทพูดแต่ละช่วงใน Prompt ด้วยเครื่องหมาย || เพื่อไม่ให้พูดประโยคซ้ำ`,
      title_en: `Long-Take Clips (20s – 120s)`,
      desc_en: `Generates continuous 20–120s single-take videos using sliding windows at the same VRAM cost as short clips.`,
      rec_en: `★ Recommended: Separate dialogue beats with " || " in your prompt so lines don't repeat.`,
    },

    // Right Column — Audio & Sampler Parameters
    audio_render_card: {
      title_th: `เสียง & พารามิเตอร์เรนเดอร์`,
      desc_th: `หมวดควบคุมโหมดเสียงพูด ตัวเร่งความเร็ว อัลกอริทึมวาดภาพ (Sampler) จำนวนสเต็ป และเลขสุ่ม Seed`,
      rec_th: `★ แนะนำ: มือใหม่ใช้ค่าตาม Preset ที่เลือกได้เลย ไม่จำเป็นต้องปรับแก้เอง`,
      title_en: `Audio & Render Parameters`,
      desc_en: `Controls audio mode, speed accelerators, sampler, denoising steps, CFG, and random seed.`,
      rec_en: `★ Recommended: Beginners can keep the defaults set by their chosen Preset.`,
    },
    live_log_card: {
      title_th: `บันทึกการทำงาน (Live Log)`,
      desc_th: `หน้าต่างแสดงสถานะการทำงานสด ความเร็วต่อสเต็ป และข้อความแจ้งเตือนสาเหตุเมื่อเกิดข้อผิดพลาด`,
      rec_th: `★ แนะนำ: ดูข้อความบรรทัดล่างสุดหากเรนเดอร์ติดขัด (กด 📋 เพื่อคัดลอกคำสั่ง หรือ 🗑️ เพื่อล้างหน้าจอ)`,
      title_en: `Live Activity Log`,
      desc_en: `Real-time terminal showing engine progress, step speed, and clear diagnostic messages if an error occurs.`,
      rec_en: `★ Recommended: Check the bottom lines if a render fails (click 📋 to copy CLI command or 🗑️ to clear).`,
    },
    "audio-mode-select": {
      title_th: `โหมดเสียง (Audio Mode)`,
      desc_th: `เลือกว่าจะให้ AI สร้างเสียงพูด+ซาวด์เอง (generate), ลิปซิงค์ตามไฟล์เสียงเรฟ (forced) หรือปิดเสียง (none)`,
      rec_th: `★ แนะนำ: เลือก generate สำหรับสร้างเสียงพูดตามบท หรือ forced เมื่อใส่ไฟล์เสียงพากย์เอง`,
      title_en: `Audio Mode`,
      desc_en: `Chooses AI speech+SFX generation (generate), lip-sync to reference audio (forced), or silent video (none).`,
      rec_en: `★ Recommended: "generate" for AI dialogue & SFX, or "forced" when syncing to an uploaded voice clip.`,
    },
    spark: {
      title_th: `Spark Attention`,
      desc_th: `เทคโนโลยีเร่งความเร็วการคำนวณ Attention ของวิดีโอให้เร็วขึ้นมากโดยแทบไม่เสียคุณภาพ`,
      rec_th: `★ แนะนำ: เปิด ⚡ ON (เร็ว) ไว้เป็นค่าหลัก · ปิด OFF เฉพาะงานภาพนิ่งหรืองานเน้นรายละเอียดสูงสุด`,
      title_en: `Spark Sparse Attention`,
      desc_en: `Hardware-accelerated sparse attention that dramatically speeds up video rendering.`,
      rec_en: `★ Recommended: Keep ⚡ ON for fast video generation; switch OFF only for maximum fine-grain detail.`,
    },
    "audio-lock-range-input": {
      title_th: `ล็อกช่วงเวลาเสียงพูดจากเรฟ`,
      desc_th: `ระบุช่วงวินาที (เช่น 0-5.5) ที่ต้องการบังคับใช้เสียงจากไฟล์เรฟ แล้วปล่อยช่วงที่เหลือให้ AI สร้างต่อเอง`,
      rec_th: `★ แนะนำ: เว้นว่างไว้ หากต้องการใช้เสียงจากไฟล์เรฟตลอดทั้งคลิป`,
      title_en: `Forced Audio Time Range`,
      desc_en: `Locks reference audio only within a "start-end" second range and lets AI generate the rest.`,
      rec_en: `★ Recommended: Leave blank to lock reference audio across the entire clip.`,
    },
    "sampler-select": {
      title_th: `อัลกอริทึมวาดภาพ (Sampler)`,
      desc_th: `วิธีคำนวณลดสัญญาณรบกวนในแต่ละสเต็ป ซึ่งต้องเลือกให้เข้าคู่กับโมเดลหรือ LoRA ที่ใช้`,
      rec_th: `★ แนะนำ: lcm คู่กับ Pika 6-Step · euler คู่กับ AnyFlow2 / ภาพนิ่ง · res_2s เมื่อเน้นความคมกริบ`,
      title_en: `Sampler`,
      desc_en: `Denoising solver paired with your chosen checkpoint or speed LoRA.`,
      rec_en: `★ Recommended: "lcm" for Pika 6-Step, "euler" for AnyFlow2/Image/Ideogram, or "res_2s" for extra sharpness.`,
    },
    "cfg-input": {
      title_th: `ความเคร่งครัดตามคำสั่ง (CFG Scale)`,
      desc_th: `ควบคุมว่า AI ต้องเชื่อฟัง Prompt เคร่งครัดแค่ไหน (ตั้งสูงเกินไปในโมเดล Distill จะทำให้สีไหม้/เพี้ยน)`,
      rec_th: `★ แนะนำ: 1.0 สำหรับโมเดล 6–8 สเต็ป (Pika/AnyFlow2) · 2.0–4.0 สำหรับโมเดล Base / Ideogram`,
      title_en: `CFG Scale`,
      desc_en: `Prompt guidance strength (setting too high on distilled models causes oversaturated artifacts).`,
      rec_en: `★ Recommended: 1.0 for 6–8 step distilled setups (Pika/AnyFlow2); 2.0–4.0 for Base or Ideogram.`,
    },
    "steps-input": {
      title_th: `จำนวนรอบวาดภาพ (Steps)`,
      desc_th: `จำนวนสเต็ปในการเกลาภาพและเสียง ยิ่งมากยิ่งละเอียดแต่ใช้เวลานานขึ้น`,
      rec_th: `★ แนะนำ: 6–8 สเต็ปเมื่อใช้ LoRA เร่งสปีด · 12–20 สเต็ปสำหรับงานภาพนิ่งหรือเน้นความคมสูง`,
      title_en: `Sampling Steps`,
      desc_en: `Number of denoising iterations; more steps refine detail further at the cost of time.`,
      rec_en: `★ Recommended: 6–8 steps with speed LoRAs (Pika/AnyFlow2), or 12–20 steps for high-detail stills/base models.`,
    },
    "shift-input": {
      title_th: `ค่าชดเชยไทม์สเต็ป (Shift)`,
      desc_th: `ปรับสมดุลโครงสร้างภาพและเสียง (ใส่ค่าเดียว หรือใส่ ภาพ/เสียง แยกกัน เช่น 12/3)`,
      rec_th: `★ แนะนำ: วิดีโอใช้ 12/3 (หรือ 5.0 สำหรับ AnyFlow2) · ภาพนิ่ง H3 ใช้ 3.0 · Ideogram ใช้ 1.0`,
      title_en: `Timestep Shift`,
      desc_en: `Flow-matching schedule shift (single value or "video/audio" pair such as 12/3).`,
      rec_en: `★ Recommended: 12/3 for standard H3 video (5.0 for AnyFlow2), 3.0 for H3-Image, 1.0 for Ideogram.`,
    },
    "seed-input": {
      title_th: `รหัสสุ่มผลลัพธ์ (Seed)`,
      desc_th: `ตัวเลขตั้งต้นของการสุ่ม (-1 คือสุ่มใหม่ทุกรอบ, เลขเดิม+ตั้งค่าเดิมจะได้ท่าทางคล้ายเดิม)`,
      rec_th: `★ แนะนำ: ตั้ง -1 เพื่อสุ่มไอเดียใหม่ หรือกด 🔒 ล็อค Seed เมื่อเจอช็อตที่ถูกใจแล้วอยากแก้เฉพาะบางคำ`,
      title_en: `Random Seed`,
      desc_en: `Controls randomness (-1 picks a fresh seed every render; locking a seed reproduces composition).`,
      rec_en: `★ Recommended: Use -1 to explore variations; click 🔒 Lock Seed once you like a shot and want small tweaks.`,
    },

    // Right Column — Advanced Settings
    "ref-cache-select": {
      title_th: `ตัวเร่งความเร็วไฟล์เรฟ (Ref Cache · DnA)`,
      desc_th: `แคชข้อมูลภาพ/เสียงอ้างอิงข้ามสเต็ป ช่วยให้โหมด Ref2VA เรนเดอร์เร็วขึ้น 20%–45%`,
      rec_th: `★ แนะนำ: เลือก auto (เปิดเร่งความเร็วให้อัตโนมัติเมื่อมีการใส่ไฟล์เรฟ)`,
      title_en: `Reference KV Cache (DnA)`,
      desc_en: `Caches reference media features across steps, speeding up Ref2VA renders by 20%–45%.`,
      rec_en: `★ Recommended: Keep "auto" so caching activates automatically whenever references are used.`,
    },
    "step-cache-select": {
      title_th: `ตัวเร่งสเต็ป LiteCa`,
      desc_th: `ข้ามการคำนวณซ้ำซ้อนในบางสเต็ป ช่วยเร่งความเร็วได้สูงสุด ~1.8× สำหรับการเรนเดอร์ 10 สเต็ปขึ้นไป`,
      rec_th: `★ แนะนำ: ปิด (off) เมื่อรัน 6–8 สเต็ป · เลือก liteca เมื่อรันละเอียด 12–25 สเต็ป`,
      title_en: `Step Cache (LiteCa)`,
      desc_en: `Reuses intermediate DiT states across steps for ~1.8× speedup on 10+ step renders.`,
      rec_en: `★ Recommended: "off" for fast 6–8 step presets; enable "liteca" for 12–25 step renders.`,
    },
    "spectral-select": {
      title_th: `เร่งสปีด Spectral`,
      desc_th: `ประมวลผลจากความถี่หยาบไปละเอียด (DCT Spectral Tracing) เพื่อลดเวลาเรนเดอร์คลิปยาว`,
      rec_th: `★ แนะนำ: เลือก off เพื่อความคมชัดสูงสุด หรือเลือก on เมื่อต้องการเร่งความเร็วเพิ่ม`,
      title_en: `Spectral Tracing`,
      desc_en: `Coarse-to-fine frequency diffusion that reduces compute time on higher-resolution or longer clips.`,
      rec_en: `★ Recommended: "off" for maximum crispness, or "on" when you want extra speed.`,
    },
    "vram-select": {
      title_th: `งบแรมการ์ดจอ (VRAM Budget)`,
      desc_th: `จำกัดเพดานแรมการ์ดจอให้เหมาะกับเครื่อง ส่วนที่เกินจะสตรีมผ่าน RAM เครื่องให้อัตโนมัติไม่ให้แครช`,
      rec_th: `★ แนะนำ: เลือก auto (หรือตั้ง 6gb / 8gb หากเปิดโปรแกรมอื่นค้างไว้พร้อมกัน)`,
      title_en: `GPU VRAM Budget`,
      desc_en: `Caps GPU memory usage for this render and streams remaining weights from system RAM.`,
      rec_en: `★ Recommended: "auto" (or pick 6gb–8gb if running other GPU apps alongside Tela).`,
    },
    "ram-budget-select": {
      title_th: `งบแรมเครื่อง (RAM Budget)`,
      desc_th: `จำกัดเพดานการใช้แรมหลักของคอมพิวเตอร์ (Host RAM) ป้องกันเครื่องค้างในคอมที่มีแรม 16–32 GB`,
      rec_th: `★ แนะนำ: เลือก auto (หรือเลือก 16gb หากคอมพิวเตอร์ของคุณมีแรม 16 GB)`,
      title_en: `System RAM Budget`,
      desc_en: `Caps host RAM usage and spills cleanly to NVMe SSD on 16–32 GB machines.`,
      rec_en: `★ Recommended: "auto" (or select "16gb" on 16 GB RAM laptops/PCs).`,
    },
    "window-select": {
      title_th: `โหมดเชื่อมช่วงคลิปยาว (Window Mode)`,
      desc_th: `วิธีเกลี่ยรอยต่อระหว่างช่วงเวลาเมื่อเรนเดอร์คลิปลองเทคยาว 20–60 วินาที`,
      rec_th: `★ แนะนำ: เลือก auto (คลิปสั้นรันรวดเดียว · คลิปยาวเชื่อมรอยต่อให้อัตโนมัติ)`,
      title_en: `Temporal Window Mode`,
      desc_en: `Controls how sliding temporal windows blend together on long-take clips.`,
      rec_en: `★ Recommended: Keep "auto" (single-pass on normal clips, smooth blending on long takes).`,
    },
    "swiglu-quant-select": {
      title_th: `SwiGLU Quant`,
      desc_th: `การบีบอัดเลเยอร์ SwiGLU ในโมเดล 4-bit/8-bit เพื่อเพิ่มความเร็ว`,
      rec_th: `★ แนะนำ: เลือก auto (เลือก off เฉพาะกรณีใช้ LoRA บางตัวแล้วรายละเอียดดูแข็งไป)`,
      title_en: `SwiGLU Quantization`,
      desc_en: `Quantizes MLP SwiGLU activations on 4-bit/8-bit models for extra throughput.`,
      rec_en: `★ Recommended: "auto" (switch to "off" only if a specific LoRA loses subtle nuance).`,
    },
    "crf-input": {
      title_th: `คุณภาพไฟล์วิดีโอ MP4 (CRF)`,
      desc_th: `ระดับการบีบอัดไฟล์วิดีโอ (ตัวเลขยิ่งน้อย ภาพยิ่งชัดใสแต่ไฟล์ใหญ่ขึ้น)`,
      rec_th: `★ แนะนำ: 16 (คมชัดสูงระดับสตูดิโอ ไฟล์ไม่ใหญ่เกินไป)`,
      title_en: `MP4 Quality (CRF)`,
      desc_en: `H.264 compression factor—lower numbers keep sharper detail with larger file sizes.`,
      rec_en: `★ Recommended: 16 for studio-grade clarity at a practical file size.`,
    },
    "pix-fmt-select": {
      title_th: `รูปแบบสีวิดีโอ (Pixel Format)`,
      desc_th: `มาตรฐานการเก็บข้อมูลสีของไฟล์ MP4`,
      rec_th: `★ แนะนำ: เลือก yuv420p เพื่อเปิดดูได้ทุกแอป มือถือ และโซเชียลมีเดียไม่มีจอดำ`,
      title_en: `MP4 Pixel Format`,
      desc_en: `Chroma subsampling format used when saving MP4 video files.`,
      rec_en: `★ Recommended: "yuv420p" for 100% playback compatibility across phones, browsers, and social apps.`,
    },
    "cuda-graph-select": {
      title_th: `CUDA Graph`,
      desc_th: `รวบคำสั่งการ์ดจอเพื่อลดคอขวดของ CPU ในการเรนเดอร์คลิปสั้นความเร็วสูง`,
      rec_th: `★ แนะนำ: เลือก off เพื่อความเสถียรและประหยัด VRAM สูงสุดในทุกขนาดคลิป`,
      title_en: `CUDA Graph Capture`,
      desc_en: `Captures GPU kernel launches to trim CPU overhead on fixed-shape short renders.`,
      rec_en: `★ Recommended: Keep "off" for lowest VRAM overhead and maximum stability.`,
    },
    "video-codec-select": {
      title_th: `ตัวเข้ารหัสไฟล์ MP4 (Video Codec)`,
      desc_th: `เลือกว่าจะบีบอัดไฟล์ MP4 ตอนจบด้วย CPU (libx264) หรือชิปการ์ดจอ (h264_nvenc)`,
      rec_th: `★ แนะนำ: เลือก libx264 (คุณภาพไฟล์ต่อขนาดดีที่สุดและเสถียรทุกเครื่อง)`,
      title_en: `MP4 Video Encoder`,
      desc_en: `Selects standard CPU encoding (libx264) or NVIDIA hardware encoding (h264_nvenc).`,
      rec_en: `★ Recommended: "libx264" for best compression quality and universal stability.`,
    },
    "vae-video-dec-select": {
      title_th: `ความละเอียดถอดรหัสภาพ (Video VAE)`,
      desc_th: `ระดับความแม่นยำตอนแปลงภาพออกจาก Latent เป็นวิดีโอในช่วงท้ายการเรนเดอร์`,
      rec_th: `★ แนะนำ: เลือก auto (สมดุลที่สุด) · เลือก int4 หากการ์ดจอ VRAM น้อยและค้างตอนจบ`,
      title_en: `Video VAE Decoder Precision`,
      desc_en: `Precision used while decoding final video frames at the end of a render.`,
      rec_en: `★ Recommended: "auto" (standard int8), or "int4" on 8 GB GPUs to save peak VRAM.`,
    },
    "text-quant-select": {
      title_th: `ความแม่นยำตัวอ่านคำสั่ง (Qwen3-VL Quant)`,
      desc_th: `ระดับบิตของโมเดลอ่านข้อความและภาพเรฟ (Qwen3-VL Text/Vision Encoder)`,
      rec_th: `★ แนะนำ: เลือก auto (ระบบเลือกตามไฟล์โมเดลในเครื่องให้อัตโนมัติ)`,
      title_en: `Qwen3-VL Encoder Precision`,
      desc_en: `Bit-width used when running the Qwen3-VL text & vision prompt encoder.`,
      rec_en: `★ Recommended: Keep "auto" to match your installed Qwen3-VL encoder file.`,
    },
    "guidance-select": {
      title_th: `รูปแบบควบคุมคำสั่ง (Composable Guidance)`,
      desc_th: `สูตรคำนวณ CFG แบบลดอาการสีไหม้เมื่อตั้งค่า CFG Scale สูงกว่า 1.0`,
      rec_th: `★ แนะนำ: เลือก linear (มาตรฐาน) หรือ apg เมื่อตั้ง CFG 3.0+ ในโมเดล Base`,
      title_en: `Composable Guidance (--guidance)`,
      desc_en: `Advanced CFG formulation used when CFG Scale is above 1.0 to prevent over-saturation.`,
      rec_en: `★ Recommended: "linear" by default, or "apg" when running CFG 3.0+ on base models.`,
    },
    "slg-input": {
      title_th: `Skip-Layer Guidance (--slg)`,
      desc_th: `ข้ามเลเยอร์ DiT บางบล็อกในฝั่ง Unconditional เพื่อช่วยให้โครงสร้างท่าทางคมชัดขึ้นในโมเดล Base`,
      rec_th: `★ แนะนำ: ตั้งไว้เป็น off สำหรับการใช้งานทั่วไปและโมเดล 6–8 สเต็ป`,
      title_en: `Skip-Layer Guidance (--slg)`,
      desc_en: `Skips selected DiT blocks (e.g., 7..9) on the unconditioned pass to sharpen base-model structure.`,
      rec_en: `★ Recommended: Leave as "off" for distilled 6–8 step presets and everyday use.`,
    },

    // System Settings Dialog Parameters
    "sys-show-hover-tips": {
      title_th: `เปิด/ปิดคำแนะนำเมื่อวางเมาส์`,
      desc_th: `ควบคุมการแสดงกล่องคำแนะนำอัตโนมัติเวลาเลื่อนเมาส์ไปวางบนปุ่มหรือไอคอน ⓘ`,
      rec_th: `★ แนะนำ: เปิดไว้สำหรับมือใหม่ · ติ๊กออกได้เมื่อจำหน้าที่ปุ่มต่างๆ ได้คล่องแล้ว (ยังคลิกที่ ⓘ เพื่อเปิดอ่านเองได้เสมอ)`,
      title_en: `Show Hover Help Tooltips`,
      desc_en: `Toggles automatic popup explanations when hovering over buttons or ⓘ parameter icons.`,
      rec_en: `★ Recommended: Keep checked while learning; uncheck anytime for a distraction-free workspace (clicking ⓘ still works).`,
    },
    "sys-font-scale-range": {
      title_th: `ขนาดฟอนต์หน้าจอ`,
      desc_th: `ปรับย่อ-ขยายตัวหนังสือและปุ่มทั้งโปรแกรมให้อ่านสบายตาตามความละเอียดจอของคุณ`,
      rec_th: `★ แนะนำ: 100% สำหรับจอทั่วไป หรือ 110%–125% สำหรับจอ 2K / 4K`,
      title_en: `UI Font Scale`,
      desc_en: `Scales text and control sizing across the entire studio interface in real time.`,
      rec_en: `★ Recommended: 100% on 1080p screens, or 110%–125% on high-DPI 2K/4K monitors.`,
    },
    "sys-gemini-api-key": {
      title_th: `Google API Key (Gemini — แนะนำที่สุด ★)`,
      desc_th: `ควรใช้คีย์ Gemini API เพราะช่วยแปลงภาษาไทยเป็น H3 Prompt ได้สมบูรณ์แม่นยำกว่าโหมดออฟไลน์มาก วิเคราะห์ภาพอ้างอิงได้ และทำคลิปหลายช็อต (Multi-Shot) ได้เต็มรูปแบบ · 🔒 คีย์ของคุณเก็บไว้ในเครื่องเท่านั้น ไม่ถูกแชร์ให้ใคร ปลอดภัย 100%`,
      rec_th: `★ แนะนำที่สุด: กดรับคีย์ฟรีจาก Google AI Studio มาวางไว้ครั้งเดียว ใช้งานได้ฟรีตลอด`,
      title_en: `Google API Key (Gemini — Highly Recommended ★)`,
      desc_en: `Strongly recommended: Gemini API converts briefs into far richer, more accurate H3 Prompts with reference analysis and full Multi-Shot support. 🔒 Stored locally on your PC only—never shared with anyone, 100% safe.`,
      rec_en: `★ Highly Recommended: Get a free key from Google AI Studio once and paste it here.`,
    },
    "sys-gemini-model": {
      title_th: `รุ่นโมเดล Gemini`,
      desc_th: `เลือกรุ่น AI ของ Google ที่ใช้คิดบทสนทนาและมุมกล้องเมื่อกดแปลง Prompt`,
      rec_th: `★ แนะนำ: เลือก gemini-3.5-flash (ฉลาด เร็ว และใช้โควตาฟรีได้คุ้มที่สุด)`,
      title_en: `Gemini Model`,
      desc_en: `Selects which Gemini model writes H3 camera & dialogue prompts (with automatic fallback).`,
      rec_en: `★ Recommended: "gemini-3.5-flash" for fast, accurate creative writing on the free tier.`,
    },
    "sys-comfy-models-dir": {
      title_th: `โฟลเดอร์ models ของ ComfyUI`,
      desc_th: `ที่อยู่โฟลเดอร์เก็บโมเดลและ LoRA ของ ComfyUI เพื่อให้แชร์ไฟล์ร่วมกันโดยไม่ต้องโหลดซ้ำ`,
      rec_th: `★ แนะนำ: ชี้ไปที่ ComfyUI\\models ที่มีอยู่ (หากไม่มี ComfyUI ให้ชี้ไปที่โฟลเดอร์ models ของโปรแกรมนี้ได้)`,
      title_en: `ComfyUI Models Folder`,
      desc_en: `Path to your existing ComfyUI models directory so checkpoints and LoRAs are shared without duplicates.`,
      rec_en: `★ Recommended: Point to ComfyUI\\models if installed, or use Tela's own models folder.`,
    },
    "sys-tela-models-dir": {
      title_th: `โฟลเดอร์ models ของ Tela`,
      desc_th: `โฟลเดอร์หลักของโปรแกรมสำหรับเก็บโมเดลความเร็วสูง 4-Bit (NVFP4 / INT4) และไฟล์ที่ดาวน์โหลดใหม่`,
      rec_th: `★ แนะนำ: วางไว้ในไดรฟ์ SSD (NVMe) ที่มีพื้นที่ว่างอย่างน้อย 25–40 GB เพื่อโหลดโมเดลไวที่สุด`,
      title_en: `Tela Models Folder`,
      desc_en: `Primary folder storing fast 4-bit (NVFP4/INT4) models and newly downloaded assets.`,
      rec_en: `★ Recommended: Store on an NVMe SSD with at least 25–40 GB of free space.`,
    },
    "sys-output-dir": {
      title_th: `โฟลเดอร์เก็บผลลัพธ์ (Outputs)`,
      desc_th: `โฟลเดอร์ที่ใช้บันทึกไฟล์วิดีโอ (.mp4) และภาพนิ่ง (.png) ทุกชิ้นที่เรนเดอร์เสร็จ`,
      rec_th: `★ แนะนำ: ใช้ค่าเริ่มต้น outputs ในโฟลเดอร์โปรแกรม หรือเลือกไดรฟ์ที่มีพื้นที่ว่างเยอะ`,
      title_en: `Outputs Folder`,
      desc_en: `Destination folder where all rendered MP4 videos and PNG images are saved.`,
      rec_en: `★ Recommended: Keep default "outputs" folder or point to a drive with plenty of space.`,
    },
    "sys-vram-limit": {
      title_th: `เพดานการใช้ VRAM ของระบบ`,
      desc_th: `จำกัดเพดานแรมการ์ดจอถาวรทั้งโปรแกรม (ครอบคลุมทั้งเรนเดอร์, อัพสเกล และโหมด Warm)`,
      rec_th: `★ แนะนำ: ตั้งเป็น auto (หรือเลือก 75% หากชอบเปิดเบราว์เซอร์/โปรแกรมตัดต่อควบคู่กัน)`,
      title_en: `System VRAM Limit`,
      desc_en: `Global GPU VRAM ceiling applied across rendering, upscaling, and Warm Engine sessions.`,
      rec_en: `★ Recommended: "auto", or "75%" if you run browsers or video editors at the same time.`,
    },
    "sys-auto-free-vram": {
      title_th: `คืนพื้นที่ VRAM จาก ComfyUI อัตโนมัติ`,
      desc_th: `สั่งให้ ComfyUI ที่เปิดทิ้งไว้คายแรมการ์ดจอก่อนเริ่มเรนเดอร์ใน Tela (ทำงานเฉพาะตอน ComfyUI ว่าง)`,
      rec_th: `★ แนะนำ: ติ๊กเปิดไว้เสมอ เพื่อป้องกันแรมการ์ดจอเต็มเมื่อเปิดสองโปรแกรมพร้อมกัน`,
      title_en: `Auto-Free Idle ComfyUI VRAM`,
      desc_en: `Politely asks an idle local ComfyUI server to unload cached models before Tela starts rendering.`,
      rec_en: `★ Recommended: Keep checked to prevent out-of-VRAM errors when ComfyUI is open in the background.`,
    },
    "sys-warm-default": {
      title_th: `เปิดโหมด Warm เป็นค่าเริ่มต้น`,
      desc_th: `สั่งให้ค้างโมเดลไว้ในแรมทันทีทุกครั้งที่เปิดโปรแกรม เพื่อเจนคลิปรอบถัดไปได้ไวขึ้น`,
      rec_th: `★ แนะนำ: ปิดไว้สำหรับเครื่องทั่วไป (ค่อยกดเปิดปุ่ม 🔥 Warm ด้านบนเฉพาะช่วงที่จะเจนรัวๆ)`,
      title_en: `Start with Warm Engine Enabled`,
      desc_en: `Automatically keeps the active checkpoint resident in memory whenever Tela Studio Pro launches.`,
      rec_en: `★ Recommended: Leave unchecked by default; toggle 🔥 Warm on the top bar during batch sessions.`,
    },
    "sys-skills-dir": {
      title_th: `โฟลเดอร์ชุดสกิล AI (Skills Hub)`,
      desc_th: `โฟลเดอร์เก็บคู่มือโครงสร้างการเขียน H3 Prompt สำหรับระบบแปลงภาษาไทย`,
      rec_th: `★ แนะนำ: ใช้ค่าเริ่มต้น skills ของโปรแกรม ไม่จำเป็นต้องเปลี่ยน`,
      title_en: `AI Skills Hub Folder`,
      desc_en: `Directory holding H3 prompt-writing skill guides used by the Thai → H3 converter.`,
      rec_en: `★ Recommended: Keep the default "skills" directory.`,
    },
    "sys-comfy-api-url": {
      title_th: `ComfyUI Server URL`,
      desc_th: `ที่อยู่เซิร์ฟเวอร์ ComfyUI ในเครื่อง สำหรับโหมดเรนเดอร์ 2 ขั้นตอนและการสั่งคืน VRAM อัตโนมัติ`,
      rec_th: `★ แนะนำ: ใช้ค่ามาตรฐาน http://127.0.0.1:8188`,
      title_en: `ComfyUI Server URL`,
      desc_en: `Local ComfyUI HTTP endpoint used for 2-Stage latent upscaling and automatic VRAM release.`,
      rec_en: `★ Recommended: Keep standard "http://127.0.0.1:8188".`,
    },
    "sys-dl-profile-select": {
      title_th: `ชุดขนาดโมเดลที่ต้องการดาวน์โหลด`,
      desc_th: `กรองรายการดาวน์โหลดโมเดลให้เหมาะกับรุ่นการ์ดจอและพื้นที่เก็บข้อมูลของเครื่องคุณ`,
      rec_th: `★ แนะนำ: RTX 30/40 เลือกชุด 4-Bit INT4 · RTX 50 เลือกชุด 4-Bit NVFP4 (เร็วสุด)`,
      title_en: `Model Download Profile`,
      desc_en: `Selects model quantization tier tailored to your GPU generation and disk space.`,
      rec_en: `★ Recommended: 4-Bit INT4 for RTX 30/40 GPUs, or 4-Bit NVFP4 for RTX 50 Blackwell GPUs.`,
    },
    "quant-src-select": {
      title_th: `โมเดลต้นฉบับ (INT8)`,
      desc_th: `ไฟล์โมเดลขนาดเต็ม (~21 GB) ในเครื่องที่จะนำมาบีบอัดเป็น 4-Bit ความเร็วสูง`,
      rec_th: `★ แนะนำ: เลือกโมเดลหลักที่ใช้บ่อย (ไฟล์ต้นฉบับจะไม่ถูกลบหลังแปลงเสร็จ)`,
      title_en: `Source INT8 Checkpoint`,
      desc_en: `Full-size (~21 GB) INT8 model to convert into a fast, compact 4-bit checkpoint.`,
      rec_en: `★ Recommended: Pick your main checkpoint (the original INT8 file is safely preserved).`,
    },
    "quant-fmt-select": {
      title_th: `รูปแบบโมเดล 4-Bit ความเร็วสูง`,
      desc_th: `เลือกรูปแบบการบีบอัด 4-Bit ให้ตรงกับสถาปัตยกรรมชิปการ์ดจอของคุณ`,
      rec_th: `★ แนะนำ: NVFP4 สำหรับ RTX 50 ซีรีส์เท่านั้น · INT4 สำหรับการ์ดจอ RTX 30 / 40 / 50 ทุกรุ่น`,
      title_en: `4-Bit Target Format`,
      desc_en: `Selects hardware-matched 4-bit quantization format (~12 GB output).`,
      rec_en: `★ Recommended: NVFP4 on RTX 50 GPUs; INT4 on RTX 30 / 40 (and compatible with RTX 50).`,
    },
    "quant-bake-lora": {
      title_th: `ฝัง LoRA ถาวรลงในโมเดล`,
      desc_th: `หลอมรวมไฟล์ LoRA เข้าไปเป็นเนื้อเดียวกับโมเดล 4-Bit ที่แปลงใหม่`,
      rec_th: `★ แนะนำ: เลือก "ไม่ฝัง LoRA" เพื่อให้สลับเปลี่ยน LoRA หน้างานได้อย่างอิสระ`,
      title_en: `Bake LoRA Permanently`,
      desc_en: `Optionally fuses a single LoRA directly into the converted 4-bit weights.`,
      rec_en: `★ Recommended: Keep "Do not bake LoRA" so you can swap LoRAs freely per project.`,
    },
    "quant-out-name": {
      title_th: `ชื่อไฟล์โมเดล 4-Bit ผลลัพธ์`,
      desc_th: `ชื่อไฟล์ .safetensors ใหม่ที่จะถูกบันทึกไว้ในโฟลเดอร์ models\\diffusion_models`,
      rec_th: `★ แนะนำ: ใช้ชื่อที่ระบบตั้งให้อัตโนมัติ (จะมีคำว่า nvfp4 หรือ int4 ต่อท้ายชัดเจน)`,
      title_en: `Output Filename`,
      desc_en: `Target .safetensors filename saved into models\\diffusion_models.`,
      rec_en: `★ Recommended: Keep the auto-generated filename with its clear -nvfp4 or -int4 suffix.`,
    },
  };

  function mountParameterHelpIcons() {
    const helpPopover = $("#param-help-popover");
    const titleEl = $("#param-help-title");
    const descEl = $("#param-help-desc");
    const recEl = $("#param-help-rec");
    if (!helpPopover || !titleEl || !descEl || !recEl) return;

    let activeBtn = null;
    let pinnedByClick = false;
    let hoverOpenTimer = null;
    let hoverCloseTimer = null;

    const isEnLang = () =>
      (window.TelaI18n && window.TelaI18n.getLang() === "en") ||
      document.documentElement.lang === "en";

    const clearTimers = () => {
      if (hoverOpenTimer) {
        clearTimeout(hoverOpenTimer);
        hoverOpenTimer = null;
      }
      if (hoverCloseTimer) {
        clearTimeout(hoverCloseTimer);
        hoverCloseTimer = null;
      }
    };

    const isHelpOpen = () =>
      helpPopover.matches(":popover-open") || helpPopover.classList.contains("is-manual-open");

    const closeParamHelp = () => {
      clearTimers();
      pinnedByClick = false;
      if (activeBtn) {
        activeBtn.classList.remove("is-open");
        activeBtn.removeAttribute("aria-expanded");
        activeBtn = null;
      }
      try {
        if (helpPopover.matches(":popover-open")) helpPopover.hidePopover();
      } catch {}
      helpPopover.classList.remove("is-manual-open");
    };

    const fillParamHelpContent = (key) => {
      const entry = PARAM_HELP_CATALOG[key];
      if (!entry) return false;
      const en = isEnLang();
      titleEl.textContent = en ? entry.title_en : entry.title_th;
      descEl.textContent = en ? entry.desc_en : entry.desc_th;
      const recText = en ? entry.rec_en : entry.rec_th;
      if (recText) {
        recEl.textContent = recText;
        recEl.hidden = false;
      } else {
        recEl.textContent = "";
        recEl.hidden = true;
      }
      return true;
    };

    const positionParamHelp = (btn) => {
      if (!btn) return;
      const rect = btn.getBoundingClientRect();
      const popRect = helpPopover.getBoundingClientRect();
      const popW = popRect.width || 296;
      const popH = popRect.height || 108;
      const margin = 10;
      let left = rect.left + rect.width / 2 - popW / 2;
      left = Math.max(margin, Math.min(left, window.innerWidth - popW - margin));
      let top = rect.bottom + 7;
      if (top + popH > window.innerHeight - margin && rect.top - popH - 7 >= margin) {
        top = rect.top - popH - 7;
      }
      helpPopover.style.setProperty("--help-left", `${Math.round(left)}px`);
      helpPopover.style.setProperty("--help-top", `${Math.round(top)}px`);
    };

    const openParamHelp = (btn) => {
      const key = btn?.dataset?.helpKey;
      if (!key || !fillParamHelpContent(key)) return;
      clearTimers();
      if (activeBtn && activeBtn !== btn) {
        activeBtn.classList.remove("is-open");
        activeBtn.removeAttribute("aria-expanded");
      }
      activeBtn = btn;
      pinnedByClick = false;
      btn.classList.add("is-open");
      btn.setAttribute("aria-expanded", "true");

      // Keep popover inside any open modal <dialog> so modal inertness never blocks hover/click
      const host = btn.closest("dialog[open]") || document.body;
      if (helpPopover.parentElement !== host) {
        host.appendChild(helpPopover);
      }

      try {
        if (typeof helpPopover.showPopover === "function") {
          if (!helpPopover.matches(":popover-open")) helpPopover.showPopover();
        } else {
          helpPopover.classList.add("is-manual-open");
        }
      } catch {
        helpPopover.classList.add("is-manual-open");
      }
      positionParamHelp(btn);
    };

    const scheduleCloseParamHelp = () => {
      clearTimers();
      hoverCloseTimer = setTimeout(() => {
        closeParamHelp();
      }, 130);
    };

    const syncBtnAriaLabel = (btn) => {
      const key = btn?.dataset?.helpKey;
      const entry = key ? PARAM_HELP_CATALOG[key] : null;
      if (!entry) return;
      const en = isEnLang();
      btn.setAttribute(
        "aria-label",
        en ? `Parameter info: ${entry.title_en}` : `ข้อมูลพารามิเตอร์: ${entry.title_th}`
      );
    };

    const wireInfoButton = (btn, key) => {
      if (!btn || btn.dataset.helpWired === "1") return;
      btn.dataset.helpKey = key;
      btn.dataset.helpWired = "1";
      btn.removeAttribute("title");
      syncBtnAriaLabel(btn);

      btn.addEventListener("pointerenter", (e) => {
        if (e.pointerType === "touch") return;
        clearTimers();
        if (!state.showHoverTips) return;
        if (activeBtn === btn && isHelpOpen()) return;
        hoverOpenTimer = setTimeout(() => {
          if (state.showHoverTips) openParamHelp(btn);
        }, 110);
      });

      btn.addEventListener("pointerleave", (e) => {
        if (e.pointerType === "touch") return;
        scheduleCloseParamHelp();
      });

      btn.addEventListener("focus", () => {
        if (!state.showHoverTips) return;
        if (!isHelpOpen() || activeBtn !== btn) {
          openParamHelp(btn);
        }
      });

      btn.addEventListener("blur", () => {
        scheduleCloseParamHelp();
      });

      btn.addEventListener("click", (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (!isHelpOpen() || activeBtn !== btn) {
          openParamHelp(btn);
        }
      });
    };

    const createInfoBtn = (key) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "param-info-btn";
      btn.innerHTML = PARAM_HELP_SVG;
      wireInfoButton(btn, key);
      return btn;
    };

    // 1. Wire existing #btn-res-info button in index.html + hover help on action buttons
    const existingResBtn = $("#btn-res-info");
    if (existingResBtn) {
      wireInfoButton(existingResBtn, "res_preset");
    }

    const wireHoverHelpOnActionButton = (
      btn,
      key,
      { skipWhenPopoverOpenId = "", allowWhenDisabled = false } = {}
    ) => {
      if (!btn || btn.dataset.helpWired === "1") return;
      btn.dataset.helpKey = key;
      btn.dataset.helpWired = "1";
      btn.removeAttribute("title");
      let hoverHost = btn;
      if (allowWhenDisabled && btn.parentElement && !btn.parentElement.classList.contains("action-help-wrap")) {
        const wrap = document.createElement("span");
        wrap.className = "action-help-wrap";
        btn.parentElement.insertBefore(wrap, btn);
        wrap.appendChild(btn);
        hoverHost = wrap;
      }
      const isCompanionMenuOpen = () => {
        if (!skipWhenPopoverOpenId) return false;
        const pop = document.getElementById(skipWhenPopoverOpenId);
        return Boolean(pop && (pop.matches?.(":popover-open") || pop.classList.contains("is-manual-open")));
      };
      hoverHost.addEventListener("pointerenter", (e) => {
        if (!state.showHoverTips || e.pointerType === "touch" || isCompanionMenuOpen()) return;
        clearTimers();
        if (activeBtn === btn && isHelpOpen()) return;
        hoverOpenTimer = setTimeout(() => {
          if (state.showHoverTips && !isCompanionMenuOpen()) openParamHelp(btn, false);
        }, 110);
      });
      hoverHost.addEventListener("pointerleave", (e) => {
        if (e.pointerType === "touch") return;
        scheduleCloseParamHelp();
      });
      hoverHost.addEventListener("pointerdown", () => {
        clearTimers();
        if (isHelpOpen()) closeParamHelp();
      });
    };

    wireHoverHelpOnActionButton(document.querySelector('.mode-tab[data-tab="ref2va"]'), "tab_ref2va");
    wireHoverHelpOnActionButton(document.querySelector('.mode-tab[data-tab="t2v"]'), "tab_t2v");
    wireHoverHelpOnActionButton(document.querySelector('.mode-tab[data-tab="image"]'), "tab_image");
    wireHoverHelpOnActionButton($("#btn-toggle-live-preview"), "live_preview");
    wireHoverHelpOnActionButton($("#btn-upscale-stage"), "btn_upscale_stage");
    wireHoverHelpOnActionButton($("#btn-reveal-file"), "btn_reveal_file");
    wireHoverHelpOnActionButton($("#btn-stage-fullframe"), "btn_stage_fullframe");
    wireHoverHelpOnActionButton($("#btn-stage-fullscreen"), "btn_stage_fullscreen");
    wireHoverHelpOnActionButton($("#btn-start-render"), "btn_start_render", { allowWhenDisabled: true });
    wireHoverHelpOnActionButton($("#btn-stop-render"), "btn_stop_render", { allowWhenDisabled: true });
    wireHoverHelpOnActionButton($("#btn-yt-tutorial"), "top_yt_tutorial");
    wireHoverHelpOnActionButton($("#btn-warm-toggle"), "top_warm", {
      skipWhenPopoverOpenId: "warm-menu-popover",
    });
    wireHoverHelpOnActionButton($("#btn-theme-toggle"), "top_theme");
    wireHoverHelpOnActionButton($("#btn-system-settings"), "top_sys_menu", {
      skipWhenPopoverOpenId: "sys-menu-popover",
    });
    wireHoverHelpOnActionButton($("#btn-toggle-storyboard"), "btn_storyboard");
    wireHoverHelpOnActionButton($("#btn-insert-beat"), "btn_insert_beat");
    wireHoverHelpOnActionButton($("#btn-convert-thai"), "btn_convert_thai");
    wireHoverHelpOnActionButton($("#preset-count"), "btn_preset_count");
    wireHoverHelpOnActionButton($("#btn-import-meta-file"), "btn_import_meta");

    // 2. Attach circled-i button to every form label[for="<id>"] in PARAM_HELP_CATALOG
    for (const key of Object.keys(PARAM_HELP_CATALOG)) {
      if (key === "res_preset") continue;
      const lbl = document.querySelector(`label[for="${CSS.escape(key)}"]`);
      if (!lbl || lbl.classList.contains("sr-only") || lbl.classList.contains("visually-hidden")) {
        continue;
      }
      const parent = lbl.parentElement;
      if (!parent) continue;
      if (parent.querySelector(`.param-info-btn[data-help-key="${CSS.escape(key)}"]`)) continue;

      const btn = createInfoBtn(key);
      if (parent.classList.contains("sys-check-row")) {
        lbl.insertAdjacentElement("afterend", btn);
      } else if (
        parent.classList.contains("sys-label-row") ||
        parent.classList.contains("sys-font-head") ||
        parent.classList.contains("label-row-inline")
      ) {
        const wrap = document.createElement("span");
        wrap.className = "param-label-inline";
        parent.insertBefore(wrap, lbl);
        wrap.appendChild(lbl);
        wrap.appendChild(btn);
      } else if (parent.classList.contains("param-label-bar")) {
        parent.appendChild(btn);
      } else {
        const bar = document.createElement("div");
        bar.className = "param-label-bar";
        parent.insertBefore(bar, lbl);
        bar.appendChild(lbl);
        bar.appendChild(btn);
      }
    }

    // 3. Attach circled-i button to section headers, non-input group labels & table columns
    const appendInfoTo = (el, key, beforeEl = null) => {
      if (!el || !PARAM_HELP_CATALOG[key]) return;
      if (el.querySelector(`.param-info-btn[data-help-key="${CSS.escape(key)}"]`)) return;
      const btn = createInfoBtn(key);
      if (beforeEl && beforeEl.parentElement === el) {
        el.insertBefore(btn, beforeEl);
      } else {
        el.appendChild(btn);
      }
    };

    appendInfoTo(document.querySelector(".col-left > article.card:first-of-type .card-title"), "preset");
    const ckptBadge = $("#ckpt-count-badge");
    if (ckptBadge?.parentElement) appendInfoTo(ckptBadge.parentElement, "checkpoint", ckptBadge);
    const loraBadge = $("#lora-count-badge");
    if (loraBadge?.parentElement) appendInfoTo(loraBadge.parentElement, "lora", loraBadge);

    const loraStrengthCol = document.querySelector("#lora-table-head > span:nth-child(2)");
    if (loraStrengthCol) {
      loraStrengthCol.classList.add("has-param-info");
      appendInfoTo(loraStrengthCol, "lora_strength");
    }

    appendInfoTo(document.querySelector("#card-refmod > summary .card-title"), "refmod");
    appendInfoTo(document.querySelector("#card-refs > .card-head .card-title"), "refs");

    for (const [sel, key] of [
      ["#fl2va-keyframes-box > .ref-group-head > span:first-child", "fl2va_keyframes"],
      ["#ref-pics-group > .ref-group-head > span:first-child", "ref_pics"],
      ["#ref-vids-group > summary > span:first-child", "ref_vids"],
      ["#ref-auds-group > .ref-group-head > span:first-child", "ref_auds"],
      ["#longtake-heading", "longtake"],
    ]) {
      const spanEl = document.querySelector(sel);
      if (spanEl) {
        spanEl.classList.add("has-param-info");
        appendInfoTo(spanEl, key);
      }
    }

    appendInfoTo(document.querySelector("#card-extend-dub > summary .card-title"), "extend_dub");
    appendInfoTo(document.querySelector("#card-inpaint > summary .card-title"), "inpaint_card");
    appendInfoTo(document.querySelector("#card-viggle > summary .card-title"), "viggle_card");
    appendInfoTo(document.querySelector(".stage-card > .card-head .card-title"), "output_stage");

    const promptHeading = $("#prompt-card-heading");
    if (promptHeading?.parentElement) {
      appendInfoTo(promptHeading.parentElement, "prompt_editor");
    }

    appendInfoTo(
      document.querySelector(".col-right > article.card:first-of-type > .card-head .card-title"),
      "aspect_ratio"
    );
    appendInfoTo(document.querySelector("#card-duration > .card-head .card-title"), "duration");
    appendInfoTo(
      document.querySelector("#audio-mode-select")?.closest("article.card")?.querySelector(".card-head .card-title"),
      "audio_render_card"
    );
    appendInfoTo(document.querySelector(".log-card > .card-head .card-title"), "live_log_card");

    const sparkLbl = $("#spark-param-label");
    if (sparkLbl?.parentElement && !sparkLbl.parentElement.classList.contains("param-label-bar")) {
      const bar = document.createElement("div");
      bar.className = "param-label-bar";
      sparkLbl.parentElement.insertBefore(bar, sparkLbl);
      bar.appendChild(sparkLbl);
      bar.appendChild(createInfoBtn("spark"));
    }

    // Keep open when user moves pointer onto the tooltip itself (WCAG 1.4.13)
    helpPopover.addEventListener("pointerenter", () => {
      clearTimers();
    });
    helpPopover.addEventListener("pointerleave", (e) => {
      if (e.pointerType === "touch") return;
      scheduleCloseParamHelp();
    });

    helpPopover.addEventListener("toggle", (e) => {
      if (e.newState === "closed") {
        clearTimers();
        pinnedByClick = false;
        if (activeBtn) {
          activeBtn.classList.remove("is-open");
          activeBtn.removeAttribute("aria-expanded");
          activeBtn = null;
        }
      }
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && isHelpOpen()) {
        closeParamHelp();
      }
    });

    window.addEventListener(
      "scroll",
      () => {
        if (activeBtn && isHelpOpen()) positionParamHelp(activeBtn);
      },
      { passive: true, capture: true }
    );
    window.addEventListener(
      "resize",
      () => {
        if (activeBtn && isHelpOpen()) positionParamHelp(activeBtn);
      },
      { passive: true }
    );

    window.addEventListener("tela:langchange", () => {
      for (const btn of $$(".param-info-btn[data-help-key]")) {
        syncBtnAriaLabel(btn);
      }
      if (activeBtn && isHelpOpen()) {
        fillParamHelpContent(activeBtn.dataset.helpKey);
        positionParamHelp(activeBtn);
      }
    });
  }

  mountParameterHelpIcons();

  if (typeof HTMLDialogElement !== "undefined" && !("closedBy" in HTMLDialogElement.prototype)) {
    const isOutsideDialog = (e, dlg) => {
      const r = dlg.getBoundingClientRect();
      return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
    };
    for (const dlg of $$('dialog[closedby="any"]')) {
      let pressedOutside = false;
      dlg.addEventListener("pointerdown", (e) => {
        pressedOutside = isOutsideDialog(e, dlg);
      });
      dlg.addEventListener("pointerup", (e) => {
        if (pressedOutside && isOutsideDialog(e, dlg)) dlg.close();
      });
    }
  }

  init();
})();
