param(
    [switch]$AutoStartOnly
)

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Continue"

$StudioDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$TelaRoot  = Split-Path -Parent $StudioDir
$BinDir    = Join-Path $TelaRoot "bin"
$ModelsDir = Join-Path $TelaRoot "models"
$OutDir    = Join-Path $TelaRoot "outputs"
$SkillsDir = Join-Path $TelaRoot "skills"
$SettingsJsonPath = Join-Path $StudioDir "settings.json"
$PyCacheTxtPath   = Join-Path $StudioDir "python_path.txt"

foreach ($d in @(
    $ModelsDir,
    (Join-Path $ModelsDir "diffusion_models"),
    (Join-Path $ModelsDir "vae"),
    (Join-Path $ModelsDir "text_encoders"),
    (Join-Path $ModelsDir "loras"),
    $OutDir,
    $SkillsDir
)) {
    if (!(Test-Path -LiteralPath $d)) {
        New-Item -ItemType Directory -Path $d -Force | Out-Null
    }
}

function Write-Title($text) {
    Write-Host ""
    Write-Host "======================================================================" -ForegroundColor Cyan
    Write-Host "  $text" -ForegroundColor White
    Write-Host "======================================================================" -ForegroundColor Cyan
}

function Write-Step($text) {
    Write-Host ""
    Write-Host "▶ $text" -ForegroundColor Cyan
}

function Write-Ok($text) {
    Write-Host "  [✓] $text" -ForegroundColor Green
}

function Write-Warn($text) {
    Write-Host "  [!] $text" -ForegroundColor Yellow
}

function Write-Fail($text) {
    Write-Host "  [✖] $text" -ForegroundColor Red
}

function Write-Info($text) {
    Write-Host "      $text" -ForegroundColor Gray
}

function Find-ComfyInstall {
    $parentDir = Split-Path -Parent $TelaRoot
    $driveRoot = [System.IO.Path]::GetPathRoot($TelaRoot)
    $candidates = @()

    # 0. Check existing settings.json first
    if (Test-Path -LiteralPath $SettingsJsonPath) {
        try {
            $cfg = Get-Content -LiteralPath $SettingsJsonPath -Raw -Encoding UTF8 | ConvertFrom-Json
            if ($cfg.comfy_models_dir -and (Test-Path -LiteralPath $cfg.comfy_models_dir)) {
                $cm = (Resolve-Path -LiteralPath $cfg.comfy_models_dir).Path
                $cRoot = Split-Path -Parent $cm
                $portRoot = Split-Path -Parent $cRoot
                $candidates += $portRoot
                $candidates += $cRoot
            }
        } catch {}
    }

    $candidates += @(
        (Join-Path $parentDir "ComfyUI_windows_portable"),
        (Join-Path $parentDir "ComfyUI"),
        (Join-Path $driveRoot "ComfyUI_windows_portable"),
        (Join-Path $driveRoot "AI\ComfyUI_windows_portable"),
        (Join-Path $driveRoot "ComfyUI")
    )

    foreach ($drv in @("D:\", "C:\", "E:\", "F:\")) {
        if (Test-Path -LiteralPath $drv) {
            $candidates += (Join-Path $drv "ComfyUI_windows_portable")
            $candidates += (Join-Path $drv "AI\ComfyUI_windows_portable")
            $candidates += (Join-Path $drv "ComfyUI")
        }
    }
    $candidates += (Join-Path $env:USERPROFILE "Desktop\ComfyUI_windows_portable")
    $candidates += (Join-Path $env:USERPROFILE "Downloads\ComfyUI_windows_portable")
    $candidates += (Join-Path $env:USERPROFILE "Documents\ComfyUI_windows_portable")
    $candidates += (Join-Path $env:USERPROFILE "OneDrive\Desktop\ComfyUI_windows_portable")
    $candidates += (Join-Path $env:USERPROFILE "ComfyUI")

    $foundModels = $null
    $foundPython = $null
    $bundledPy = Join-Path $TelaRoot "python_embeded\python.exe"
    if (Test-Path -LiteralPath $bundledPy) {
        $foundPython = (Resolve-Path -LiteralPath $bundledPy).Path
    }

    foreach ($cand in $candidates) {
        if (!$cand -or !(Test-Path -LiteralPath $cand)) { continue }
        $m1 = Join-Path $cand "ComfyUI\models"
        $m2 = Join-Path $cand "models"
        $py1 = Join-Path $cand "python_embeded\python.exe"
        $py2 = Join-Path (Split-Path -Parent $cand) "python_embeded\python.exe"

        if (!$foundModels) {
            if (Test-Path -LiteralPath $m1) { $foundModels = (Resolve-Path -LiteralPath $m1).Path }
            elseif ((Test-Path -LiteralPath $m2) -and (Test-Path -LiteralPath (Join-Path $cand "comfy"))) {
                $foundModels = (Resolve-Path -LiteralPath $m2).Path
            }
        }
        if (!$foundPython) {
            if (Test-Path -LiteralPath $py1) { $foundPython = (Resolve-Path -LiteralPath $py1).Path }
            elseif (Test-Path -LiteralPath $py2) { $foundPython = (Resolve-Path -LiteralPath $py2).Path }
        }
        if ($foundModels -and $foundPython) { break }
    }

    if (!$foundPython) {
        $sysPy = Get-Command python.exe -ErrorAction SilentlyContinue
        if ($sysPy -and $sysPy.Source -notmatch "WindowsApps") {
            try {
                & $sysPy.Source -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" 2>$null
                if ($LASTEXITCODE -eq 0) { $foundPython = $sysPy.Source }
            } catch {}
        }
    }

    return @{
        ModelsDir = $foundModels
        PythonExe = $foundPython
    }
}

function Save-StudioSettings($comfyModelsPath) {
    $existingLoras = @()
    $comfyUrl = "http://127.0.0.1:8188"
    $autoFree = $true
    $warmDef  = $false
    $vramLim  = "auto"
    $gemKey   = ""
    $gemModel = "gemini-3.5-flash"
    $hfToken  = ""
    $uiLang   = "th"
    $uiTheme  = ""
    $fontScale = 1.0
    $cmSetup  = ""
    $hideSplash = $false
    $dlProf   = ""
    $aspBtns  = $null

    $ProfileJsonPath = if ($env:APPDATA) {
        Join-Path $env:APPDATA "TelaStudioPro\user_profile.json"
    } else {
        Join-Path $env:USERPROFILE "TelaStudioPro\user_profile.json"
    }
    if (Test-Path -LiteralPath $ProfileJsonPath) {
        try {
            $prof = Get-Content -LiteralPath $ProfileJsonPath -Raw -Encoding UTF8 | ConvertFrom-Json
            if ($prof.gemini_api_key -and ($prof.key_explicitly_cleared -ne $true)) {
                $gemKey = [string]$prof.gemini_api_key
            }
            if ($prof.hf_token -and ($prof.hf_explicitly_cleared -ne $true)) {
                $hfToken = [string]$prof.hf_token
            }
            if ($prof.gemini_model) { $gemModel = [string]$prof.gemini_model }
            if ($prof.vram_limit) { $vramLim = [string]$prof.vram_limit }
            if ($prof.ui_language) { $uiLang = [string]$prof.ui_language }
            if ($prof.ui_theme) { $uiTheme = [string]$prof.ui_theme }
            if ($null -ne $prof.ui_font_scale) { $fontScale = [double]$prof.ui_font_scale }
            if ($prof.comfy_setup_mode) { $cmSetup = [string]$prof.comfy_setup_mode }
            if ($null -ne $prof.hide_welcome_splash) { $hideSplash = [bool]$prof.hide_welcome_splash }
            if ($prof.download_profile) { $dlProf = [string]$prof.download_profile }
            if ($null -ne $prof.auto_free_comfy_vram) { $autoFree = [bool]$prof.auto_free_comfy_vram }
            if ($null -ne $prof.warm_engine_default) { $warmDef = [bool]$prof.warm_engine_default }
        } catch {}
    }

    if (Test-Path -LiteralPath $SettingsJsonPath) {
        try {
            $old = Get-Content -LiteralPath $SettingsJsonPath -Raw -Encoding UTF8 | ConvertFrom-Json
            if ($old.comfy_api_url) { $comfyUrl = $old.comfy_api_url }
            if ($null -ne $old.auto_free_comfy_vram) { $autoFree = [bool]$old.auto_free_comfy_vram }
            if ($null -ne $old.warm_engine_default) { $warmDef = [bool]$old.warm_engine_default }
            if ($old.vram_limit) { $vramLim = [string]$old.vram_limit }
            if ($old.gemini_api_key) { $gemKey = [string]$old.gemini_api_key }
            if ($old.hf_token) { $hfToken = [string]$old.hf_token }
            if ($old.gemini_model) { $gemModel = [string]$old.gemini_model }
            if ($old.ui_language) { $uiLang = [string]$old.ui_language }
            if ($old.ui_theme) { $uiTheme = [string]$old.ui_theme }
            if ($null -ne $old.ui_font_scale) { $fontScale = [double]$old.ui_font_scale }
            if ($old.comfy_setup_mode) { $cmSetup = [string]$old.comfy_setup_mode }
            if ($null -ne $old.hide_welcome_splash) { $hideSplash = [bool]$old.hide_welcome_splash }
            if ($old.download_profile) { $dlProf = [string]$old.download_profile }
            if ($old.aspect_buttons) { $aspBtns = $old.aspect_buttons }
            if ($old.lora_dirs) { $existingLoras = @($old.lora_dirs) }
        } catch {}
    }

    $cmClean = $comfyModelsPath
    if (!$cmClean) {
        $cmClean = $ModelsDir
    }
    $defaultLora = Join-Path $cmClean "loras"
    $telaLora    = Join-Path $ModelsDir "loras"
    $finalLoras  = @($defaultLora)
    if ($telaLora.ToLower() -ne $defaultLora.ToLower()) {
        $finalLoras += $telaLora
    }
    foreach ($l in $existingLoras) {
        if ($l -and ($l.ToLower() -ne $defaultLora.ToLower()) -and (Test-Path -LiteralPath $l)) {
            $finalLoras += $l
        }
    }

    $obj = [ordered]@{
        comfy_models_dir     = $cmClean
        tela_models_dir      = $ModelsDir
        output_dir           = $OutDir
        skills_dir           = $SkillsDir
        comfy_api_url        = $comfyUrl
        auto_free_comfy_vram = $autoFree
        warm_engine_default  = $warmDef
        vram_limit           = $vramLim
        gemini_api_key       = $gemKey
        gemini_model         = $gemModel
        hf_token             = $hfToken
        ui_language          = $uiLang
        ui_theme             = $uiTheme
        ui_font_scale        = $fontScale
        comfy_setup_mode     = $cmSetup
        hide_welcome_splash  = $hideSplash
        download_profile     = $dlProf
        lora_dirs            = $finalLoras
    }
    if ($null -ne $aspBtns) {
        $obj["aspect_buttons"] = $aspBtns
    }
    $jsonText = $obj | ConvertTo-Json -Depth 5
    [System.IO.File]::WriteAllText($SettingsJsonPath, $jsonText, (New-Object System.Text.UTF8Encoding($false)))
}

# Fast quiet mode when called by Start_Tela_Studio_Pro.bat
if ($AutoStartOnly) {
    $det = Find-ComfyInstall
    if (!(Test-Path -LiteralPath $SettingsJsonPath)) {
        $initModels = if ($det.ModelsDir) { $det.ModelsDir } else { $ModelsDir }
        Save-StudioSettings $initModels
    }
    if ($det.PythonExe) {
        [System.IO.File]::WriteAllText($PyCacheTxtPath, $det.PythonExe, (New-Object System.Text.UTF8Encoding($false)))
        exit 0
    }
    exit 1
}

# ===========================================================================
# Interactive Guided Setup & Hardware Advisor for Beginners
# ===========================================================================
Write-Title "Tela Studio Pro (Portable) — ระบบตรวจเช็กเครื่องและตั้งค่าอัตโนมัติ"
Write-Host "  โฟลเดอร์โปรแกรมปัจจุบัน : $TelaRoot" -ForegroundColor Gray

# 1. Check System RAM
Write-Step "1/4 ตรวจสอบหน่วยความจำเครื่อง (System RAM) และไฟล์ระบบ Tela"
try {
    $cs = Get-CimInstance Win32_ComputerSystem -ErrorAction Stop
    $ramGB = [math]::Round($cs.TotalPhysicalMemory / 1GB, 1)
    if ($ramGB -ge 31) {
        Write-Ok "แรมเครื่อง (RAM): $ramGB GB (เพียงพอสำหรับโหลดโมเดลขนาดใหญ่ได้ลื่นไหล)"
    } else {
        Write-Warn "แรมเครื่อง (RAM): $ramGB GB (แนะนำ 32 GB ขึ้นไป)"
        Write-Info "คำแนะนำ: หากเรนเดอร์โหมด '2 ขั้นตอน - อัพสเกล' แล้วแรมเต็ม แนะนำให้ตั้งค่า Virtual Memory (Pagefile) ของ Windows ไว้ที่ 32768 MB (32 GB) ขึ้นไปครับ"
    }
} catch {}

$telaExe = Join-Path $BinDir "tela.exe"
$ffmpegExe = Join-Path $BinDir "ffmpeg.exe"
$ffprobeExe = Join-Path $BinDir "ffprobe.exe"

if (Test-Path -LiteralPath $telaExe) {
    Write-Ok "พบเอ็นจินหลัก: bin\tela.exe"
} else {
    Write-Fail "ไม่พบไฟล์ bin\tela.exe กรุณาแตกไฟล์ Portable ให้ครบทุกโฟลเดอร์"
}

if ((Test-Path -LiteralPath $ffmpegExe) -and (Test-Path -LiteralPath $ffprobeExe)) {
    Write-Ok "พบชุดประมวลผลวิดีโอ/เสียงในตัว: bin\ffmpeg.exe และ bin\ffprobe.exe (ไม่ต้องติดตั้งเพิ่ม)"
} elseif (Get-Command ffmpeg.exe -ErrorAction SilentlyContinue) {
    Write-Ok "พบ FFmpeg ติดตั้งอยู่ในระบบ Windows แล้ว"
} else {
    Write-Warn "ไม่พบ ffmpeg.exe — แนะนำให้วาง ffmpeg.exe และ ffprobe.exe ไว้ในโฟลเดอร์ bin\"
}

# 2. Check NVIDIA GPU, Architecture (RTX 50 vs RTX 30/40), VRAM, and Driver
Write-Step "2/4 ตรวจสอบการ์ดจอ NVIDIA RTX, ขนาด VRAM และไดรเวอร์"
$nvSmi = Get-Command nvidia-smi.exe -ErrorAction SilentlyContinue
if (!$nvSmi -and (Test-Path "C:\Windows\System32\nvidia-smi.exe")) {
    $nvSmi = Get-Item "C:\Windows\System32\nvidia-smi.exe"
}

$isBlackwell = $false
if (!$nvSmi) {
    Write-Fail "ไม่พบการ์ดจอ NVIDIA หรือยังไม่ได้ติดตั้งไดรเวอร์ NVIDIA!"
    Write-Info "สิ่งที่ต้องทำ: โปรแกรมนี้ต้องใช้การ์ดจอ NVIDIA ตระกูล GeForce RTX และต้องติดตั้ง NVIDIA Driver ล่าสุดจาก https://www.nvidia.com/Download/index.aspx"
} else {
    $smiSrc = if ($nvSmi.Source) { $nvSmi.Source } else { $nvSmi.FullName }
    $gpuCsv = & $smiSrc "--query-gpu=name,memory.total,driver_version,compute_cap" "--format=csv,noheader,nounits" 2>$null
    if ($LASTEXITCODE -eq 0 -and $gpuCsv) {
        $firstGpu = ($gpuCsv -split "`r?`n")[0]
        $parts = $firstGpu -split ","
        $gName   = $parts[0].Trim()
        $vramMB  = [double]($parts[1].Trim())
        $vramGB  = [math]::Round($vramMB / 1024.0, 1)
        $drvVer  = $parts[2].Trim()
        $ccStr   = if ($parts.Count -ge 4) { $parts[3].Trim() } else { "0.0" }
        $ccMajor = [int](($ccStr -split "\.")[0])

        Write-Ok "รุ่นการ์ดจอ : $gName (VRAM: $vramGB GB | Driver: $drvVer | Compute Cap: $ccStr)"

        # Driver version check
        $drvMajor = [int](($drvVer -split "\.")[0])
        if ($drvMajor -lt 570) {
            Write-Warn "ไดรเวอร์ NVIDIA เวอร์ชัน $drvVer ค่อนข้างเก่า — แนะนำให้อัปเดตเป็นเวอร์ชัน 572.xx ขึ้นไปเพื่อรองรับ CUDA 12.8 / 13.4 เต็มประสิทธิภาพ"
        } else {
            Write-Ok "เวอร์ชันไดรเวอร์ NVIDIA ($drvVer) ทันสมัย พร้อมใช้งาน"
        }

        # Architecture recommendation
        if ($ccMajor -ge 12 -or $gName -match "RTX\s*50") {
            $isBlackwell = $true
            Write-Ok "สถาปัตยกรรม Blackwell (RTX 50 Series) — รองรับครบ 100% ทั้งโมเดล NVFP4 และ INT8!"
            $nvfp4Count = @(Get-ChildItem -Path (Join-Path $ModelsDir "diffusion_models") -Filter "*nvfp4*.safetensors" -ErrorAction SilentlyContinue).Count
            if ($nvfp4Count -gt 0) {
                Write-Ok "พบโมเดลความเร็วสูง NVFP4 จำนวน $nvfp4Count ไฟล์ ใน Tela_studio_pro_portable\models\diffusion_models\"
            } else {
                Write-Warn "คำแนะนำสำหรับการ์ดจอ RTX 50 ของคุณ:"
                Write-Info "• ชุด Portable นี้ไม่ได้แถมไฟล์โมเดล NVFP4 (~12.8 GB) มาด้วยเพื่อประหยัดพื้นที่"
                Write-Info "• คุณสามารถรันด้วยโมเดล INT8 ของ ComfyUI ได้ทันที หรือคลิกปุ่มฟันเฟือง '⚙ System Settings' มุมบนขวาของหน้าเว็บ"
                Write-Info "  แล้วกดปุ่ม '⚡ เริ่มแปลงโมเดล' เพื่อแปลงโมเดลเป็น NVFP4 (~25–45 วินาที) เร่งสปีดโหมด '1 ขั้นตอน' ให้เร็วขึ้น ~2 เท่าได้ในคลิกเดียว!"
            }
        } elseif ($ccMajor -ge 8) {
            Write-Warn "สถาปัตยกรรม RTX 30 / 40 Series (Compute $ccStr) — คำแนะนำสำคัญ:"
            Write-Info "• การ์ดจอรุ่นนี้ไม่มีฮาร์ดแวร์ FP4 (เฉพาะ RTX 50 เท่านั้นที่ใช้โมเดล NVFP4 ได้) จึง 'ไม่ต้อง' ดาวน์โหลดโมเดล NVFP4 มาใส่"
            Write-Info "• ให้เลือกใช้โมเดลตระกูล [INT8 · ComfyUI] หรือ [INT4] ในช่อง 'โมเดลหลัก (Checkpoint)' แทน ซึ่งใช้งานได้ครบทั้งโหมด '1 ขั้นตอน' และ '2 ขั้นตอน - อัพสเกล' ครับ!"
        } else {
            Write-Warn "การ์ดจอรุ่นนี้อาจมีข้อจำกัดในการประมวลผลโมเดลวิดีโอขนาดใหญ่ แนะนำการ์ดจอ RTX 3060 12GB / RTX 4070 / RTX 5070 ขึ้นไป"
        }

        if ($vramGB -lt 11.5) {
            Write-Warn "VRAM ของการ์ดจอมี $vramGB GB (น้อยกว่า 12 GB): แนะนำให้เรนเดอร์ความยาว 3–6 วินาที หรือความละเอียด 0.50–0.97 MP"
        } elseif ($vramGB -lt 16.5) {
            Write-Ok "ขนาด VRAM $vramGB GB: รองรับวิดีโอ 15 วินาที และโหมด '2 ขั้นตอน - อัพสเกล (1.50 MP)' ผ่านระบบ DynamicVRAM ได้สมบูรณ์"
        } else {
            Write-Ok "ขนาด VRAM $vramGB GB: พื้นที่เหลือเฟือสำหรับทุกโหมดความละเอียดสูง"
        }
    }
}

# 3. Locate ComfyUI_windows_portable & Python runtime
Write-Step "3/4 ค้นหาและเชื่อมต่อโฟลเดอร์ ComfyUI & Python อัตโนมัติ"
$det = Find-ComfyInstall
$comfyModels = $det.ModelsDir
$pythonExe   = $det.PythonExe

if (!$comfyModels) {
    Write-Warn "ไม่พบโฟลเดอร์ ComfyUI ในตำแหน่งอัตโนมัติ — ระบบสามารถทำงานแบบ Stand-alone 100% ได้ทันที!"
    Write-Info "• โหมด Stand-alone: วางไฟล์โมเดลไว้ในโฟลเดอร์ Tela_studio_pro_portable\models\ (vae, text_encoders, diffusion_models, loras) ได้เลยโดยไม่ต้องติดตั้ง ComfyUI"
    try {
        Add-Type -AssemblyName System.Windows.Forms
        $ans = [System.Windows.Forms.MessageBox]::Show(
            "ไม่พบโฟลเดอร์ ComfyUI ในตำแหน่งอัตโนมัติ`n`n• กด 'No' เพื่อใช้งานแบบ Stand-alone 100% ทันที (วางไฟล์โมเดลไว้ใน Tela_studio_pro_portable\models\ ได้เลยโดยไม่ต้องมี ComfyUI)`n• กด 'Yes' หากคุณมีโฟลเดอร์ ComfyUI หรือโฟลเดอร์เก็บโมเดลอยู่แล้วและต้องการคลิกเลือกโฟลเดอร์เอง",
            "เลือกโหมดโฟลเดอร์โมเดล — Tela Studio Pro",
            [System.Windows.Forms.MessageBoxButtons]::YesNo,
            [System.Windows.Forms.MessageBoxIcon]::Question
        )
        if ($ans -eq [System.Windows.Forms.DialogResult]::Yes) {
            $dlg = New-Object System.Windows.Forms.FolderBrowserDialog
            $dlg.Description = "เลือกโฟลเดอร์ ComfyUI_windows_portable หรือโฟลเดอร์เก็บโมเดล (models)"
            $top = New-Object System.Windows.Forms.Form
            $top.TopMost = $true
            if ($dlg.ShowDialog($top) -eq [System.Windows.Forms.DialogResult]::OK) {
                $picked = $dlg.SelectedPath
                if (Test-Path -LiteralPath (Join-Path $picked "ComfyUI\models")) {
                    $comfyModels = (Resolve-Path -LiteralPath (Join-Path $picked "ComfyUI\models")).Path
                } elseif (Test-Path -LiteralPath (Join-Path $picked "models")) {
                    $comfyModels = (Resolve-Path -LiteralPath (Join-Path $picked "models")).Path
                } else {
                    $comfyModels = $picked
                }
            }
        }
    } catch {}
    if (!$comfyModels) {
        $comfyModels = $ModelsDir
    }
}

if ($comfyModels -and (Test-Path -LiteralPath $comfyModels)) {
    if ($comfyModels.ToLower() -eq $ModelsDir.ToLower()) {
        Write-Ok "เปิดใช้งานโหมด Stand-alone 100% — โฟลเดอร์เก็บโมเดลหลัก: $comfyModels"
    } else {
        Write-Ok "เชื่อมต่อโฟลเดอร์โมเดลสำเร็จ: $comfyModels"
    }
    Save-StudioSettings $comfyModels
    Write-Ok "บันทึกการตั้งค่าลงใน studio\settings.json อัตโนมัติแล้ว"
}

if ($pythonExe -and (Test-Path -LiteralPath $pythonExe)) {
    Write-Ok "พบชุด Python พร้อมรันในตัว: $pythonExe (ไม่ต้องติดตั้ง Python เพิ่ม)"
    [System.IO.File]::WriteAllText($PyCacheTxtPath, $pythonExe, (New-Object System.Text.UTF8Encoding($false)))
} else {
    Write-Fail "ไม่พบ python_embeded\python.exe หรือ Python ในระบบ"
}

# 4. Detailed Model Checklist inside ComfyUI\models
Write-Step "4/4 ตรวจสอบรายการไฟล์โมเดลจำเป็นสำหรับ MiniMax-H3 (Checklist)"
if ($comfyModels -and (Test-Path -LiteralPath $comfyModels)) {
    $dmDir = Join-Path $comfyModels "diffusion_models"
    $teDir = Join-Path $comfyModels "text_encoders"
    $vaeDir = Join-Path $comfyModels "vae"
    $upDir = Join-Path $comfyModels "latent_upscale_models"
    $loraDir = Join-Path $comfyModels "loras"

    $dmFiles = @(Get-ChildItem -LiteralPath $dmDir -Filter "*.safetensors" -ErrorAction SilentlyContinue)
    $nvFiles = @(Get-ChildItem -LiteralPath (Join-Path $ModelsDir "diffusion_models") -Filter "*.safetensors" -ErrorAction SilentlyContinue)
    if (($dmFiles.Count + $nvFiles.Count) -gt 0) {
        Write-Ok "1. โมเดลหลัก (Diffusion Checkpoints) : พบใน ComfyUI $($dmFiles.Count) ไฟล์ / ใน Tela $($nvFiles.Count) ไฟล์"
    } else {
        Write-Fail "1. โมเดลหลัก (Diffusion Checkpoint) : ยังไม่มี! ต้องมีอย่างน้อย 1 ไฟล์ใน $dmDir"
        Write-Info "   เช่น Minimax-h3_Singularity_ref2va_v2_pruned_int8_convrot_r2.safetensors"
    }

    $qwenFiles = @(
        Get-ChildItem -LiteralPath $teDir -Filter "*qwen*minimax*.safetensors" -ErrorAction SilentlyContinue
        Get-ChildItem -LiteralPath (Join-Path $ModelsDir "text_encoders") -Filter "*qwen*minimax*.safetensors" -ErrorAction SilentlyContinue
    )
    if ($qwenFiles.Count -gt 0) {
        Write-Ok "2. Text Encoder (Qwen3-VL 32B)       : พบแล้ว ($($qwenFiles[0].Name))"
    } else {
        Write-Fail "2. Text Encoder (Qwen3-VL 32B)       : ยังไม่มี! ต้องวางไฟล์ qwen3vl_32b_minimax_h3_*.safetensors ไว้ใน $teDir"
    }

    $vidVaeFiles = @(
        Get-ChildItem -LiteralPath $vaeDir -Filter "*minimax*vae*.safetensors" -ErrorAction SilentlyContinue | Where-Object { $_.Name -notmatch "audio|image" }
        Get-ChildItem -LiteralPath (Join-Path $ModelsDir "vae") -Filter "*minimax*vae*.safetensors" -ErrorAction SilentlyContinue | Where-Object { $_.Name -notmatch "audio|image" }
    )
    if ($vidVaeFiles.Count -gt 0) {
        Write-Ok "3. Video VAE                         : พบแล้ว ($($vidVaeFiles[0].Name))"
    } else {
        Write-Fail "3. Video VAE                         : ยังไม่มี! ต้องวางไฟล์ minimax_h3_video_vae_int8_convrot.safetensors ไว้ใน $vaeDir"
    }

    $audVaeFound = (Test-Path -LiteralPath (Join-Path $vaeDir "minimax_h3_audio_vae_fp32.safetensors")) -or (Test-Path -LiteralPath (Join-Path $ModelsDir "vae\minimax_h3_audio_vae_fp32.safetensors"))
    if ($audVaeFound) {
        Write-Ok "4. Audio VAE (สร้างเสียงพูด/เอฟเฟกต์) : พบแล้ว (minimax_h3_audio_vae_fp32.safetensors)"
    } else {
        Write-Fail "4. Audio VAE                         : ยังไม่มี! ต้องวางไฟล์ minimax_h3_audio_vae_fp32.safetensors ไว้ใน $vaeDir"
    }

    $upFile = Join-Path $upDir "minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors"
    if (Test-Path -LiteralPath $upFile) {
        Write-Ok "5. Latent Upscaler 3D (โหมด 2 ขั้นตอน): พบแล้ว (minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors)"
    } else {
        Write-Warn "5. Latent Upscaler 3D (โหมด 2 ขั้นตอน): ยังไม่มีใน $upDir"
        Write-Info "   (ยังเรนเดอร์โหมด '1 ขั้นตอน' ได้ปกติ แต่ถ้าจะใช้โหมด '2 ขั้นตอน - อัพสเกล' ต้องมีไฟล์ minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors)"
    }

    $loraFiles = @(Get-ChildItem -LiteralPath $loraDir -Filter "*.safetensors" -Recurse -ErrorAction SilentlyContinue)
    Write-Ok "6. โฟลเดอร์ LoRA                     : พบ $($loraFiles.Count) ไฟล์ ใน $loraDir"
} else {
    Write-Info "ข้ามการตรวจเช็กไฟล์โมเดลย่อย (เนื่องจากยังไม่ได้ระบุโฟลเดอร์ ComfyUI\models)"
}

Write-Host ""
Write-Host "----------------------------------------------------------------------" -ForegroundColor DarkCyan
$createSc = Read-Host "ต้องการสร้างปุ่มทางลัด 'Tela Studio Pro' ไว้บนหน้าจอ Desktop หรือไม่? (กด Y = สร้าง / กด Enter = ข้าม)"
if ($createSc -match "^[Yy]") {
    try {
        $desk = [Environment]::GetFolderPath("Desktop")
        $lnkPath = Join-Path $desk "Tela Studio Pro.lnk"
        $wsh = New-Object -ComObject WScript.Shell
        $sc = $wsh.CreateShortcut($lnkPath)
        $sc.TargetPath = Join-Path $TelaRoot "Start_Tela_Studio_Pro.bat"
        $sc.WorkingDirectory = $TelaRoot
        $sc.Description = "เปิดโปรแกรม Tela Studio Pro"
        if (Test-Path -LiteralPath $telaExe) {
            $sc.IconLocation = "$telaExe,0"
        }
        $sc.Save()
        Write-Ok "สร้างทางลัดบนหน้าจอ Desktop เรียบร้อยแล้ว: $lnkPath"
    } catch {
        Write-Warn "ไม่สามารถสร้างทางลัดบน Desktop ได้: $_"
    }
}

if ($pythonExe -and (Test-Path -LiteralPath $pythonExe)) {
    Write-Host ""
    $launchNow = Read-Host "ระบบพร้อมใช้งานแล้ว! ต้องการเปิดโปรแกรม Tela Studio Pro ตอนนี้เลยหรือไม่? (กด Y หรือ Enter = เปิดทันที / กด N = ปิดหน้าต่างนี้)"
    if ($launchNow -eq "" -or $launchNow -match "^[Yy]") {
        Start-Process -FilePath (Join-Path $TelaRoot "Start_Tela_Studio_Pro.bat") -WorkingDirectory $TelaRoot
    }
} else {
    Write-Host ""
    Read-Host "กดปุ่ม Enter เพื่อปิดหน้าต่างนี้"
}
