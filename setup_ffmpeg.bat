@echo off
echo FFmpeg o'rnatilmoqda...

REM imageio_ffmpeg dan ffmpeg ni nusxalash
set FFMPEG_SOURCE=%~dp0venv\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe
set FFMPEG_DEST=%~dp0venv\Scripts\ffmpeg.exe

if exist "%FFMPEG_SOURCE%" (
    copy "%FFMPEG_SOURCE%" "%FFMPEG_DEST%" >nul
    echo ✅ FFmpeg muvaffaqiyatli o'rnatildi!
) else (
    echo ❌ FFmpeg topilmadi! Avval: pip install imageio-ffmpeg
)

pause
