<#
.SYNOPSIS
    Generate TTS audio via ElevenLabs API and optionally produce an MP4 video.
.PARAMETER Text
    The text to speak. Avoid em-dashes and special chars (cause 400 errors).
.PARAMETER OutputMp3
    Path for the output MP3 file.
.PARAMETER VoiceId
    ElevenLabs voice ID. Default: Rachel (21m00Tcm4TlvDq8ikWAM).
.PARAMETER MakeVideo
    If set, also generate an MP4 with the audio and a title card.
.PARAMETER VideoTitle
    Title text shown in video (only used with -MakeVideo).
.PARAMETER OutputMp4
    Path for the output MP4 (only used with -MakeVideo).
.EXAMPLE
    .\elevenlabs-tts.ps1 -Text "Hello world" -OutputMp3 "C:\out\hello.mp3"
    .\elevenlabs-tts.ps1 -Text "SEO God intro" -OutputMp3 "C:\out\v.mp3" -MakeVideo -VideoTitle "SEO GOD" -OutputMp4 "C:\out\v.mp4"
#>
param(
    [Parameter(Mandatory)][string]$Text,
    [Parameter(Mandatory)][string]$OutputMp3,
    [string]$VoiceId = "21m00Tcm4TlvDq8ikWAM",
    [switch]$MakeVideo,
    [string]$VideoTitle = "",
    [string]$OutputMp4 = ""
)

$ErrorActionPreference = "Stop"

# API key — read from env or vault
$ApiKey = $env:ELEVENLABS_API_KEY
if (-not $ApiKey) {
    Write-Error "Set `$env:ELEVENLABS_API_KEY or fetch the key from the vault"
    exit 1
}

# Write payload to temp file (avoids special char escaping issues)
$PayloadFile = [System.IO.Path]::GetTempFileName() + ".json"
$Payload = @{
    text = $Text
    model_id = "eleven_multilingual_v2"
    voice_settings = @{
        stability = 0.45
        similarity_boost = 0.8
        style = 0.3
        use_speaker_boost = $true
    }
} | ConvertTo-Json -Depth 3
$Payload | Out-File -FilePath $PayloadFile -Encoding utf8 -NoNewline

try {
    $status = & curl -s -X POST "https://api.elevenlabs.io/v1/text-to-speech/$VoiceId" `
        -H "xi-api-key: $ApiKey" `
        -H "Content-Type: application/json" `
        -d "@$PayloadFile" `
        --output $OutputMp3 `
        -w "%{http_code}"

    if ($status -ne "200") {
        Write-Error "ElevenLabs API returned HTTP $status. Check text for special characters (em-dash etc)."
        exit 1
    }

    Write-Host "Audio saved: $OutputMp3"

    if ($MakeVideo) {
        if (-not $OutputMp4) { $OutputMp4 = $OutputMp3 -replace '\.mp3$', '.mp4' }
        if (-not $VideoTitle) { $VideoTitle = "Video" }

        $Duration = & ffprobe -v quiet -show_entries format=duration -of csv=p=0 $OutputMp3
        $FontBold = "/c/Windows/Fonts/arialbd.ttf"
        $FontReg  = "/c/Windows/Fonts/segoeui.ttf"

        & ffmpeg -y `
            -f lavfi -i "color=c=0x0d1117:s=1920x1080:r=30:d=$Duration" `
            -i $OutputMp3 `
            -filter_complex "[0:v]drawbox=x=0:y=0:w=iw:h=4:color=0x58a6ff:t=fill,drawtext=fontfile=${FontBold}:text='${VideoTitle}':fontsize=100:fontcolor=white:x=(w-text_w)/2:y=(h-text_h)/2-40,drawtext=fontfile=${FontReg}:text='AI-Powered':fontsize=36:fontcolor=0x58a6ff:x=(w-text_w)/2:y=(h-text_h)/2+70[v]" `
            -map "[v]" -map "1:a" `
            -t $Duration `
            -c:v libx264 -preset medium -crf 18 `
            -c:a aac -b:a 192k `
            $OutputMp4

        Write-Host "Video saved: $OutputMp4"
    }
} finally {
    Remove-Item $PayloadFile -ErrorAction SilentlyContinue
}
