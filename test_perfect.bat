@echo off
cls
title HixShares Perfect Test
echo ========================================
echo    HIXSHARES PERFECT VERSION TEST
echo ========================================
echo.

echo Creating test file...
echo "This is a perfect test of the HixShares YouTube storage system!" > perfect_test.txt
echo Test file created: perfect_test.txt
echo.

echo Testing hixshares_perfect.exe help...
hixshares_perfect.exe --help
echo.

echo Testing encoding...
hixshares_perfect.exe encode perfect_test.txt perfect_video.mp4
echo.

echo Testing decoding...
hixshares_perfect.exe decode perfect_video.mp4 perfect_restored.txt
echo.

echo Comparing original and restored files...
fc perfect_test.txt perfect_restored.txt >nul
if %errorlevel% equ 0 (
    echo ✅ SUCCESS: Files match perfectly!
) else (
    echo ❌ FAILED: Files don't match
)

echo.
echo Test completed!
echo Original file: perfect_test.txt
echo Encoded video: perfect_video.mp4  
echo Decoded file: perfect_restored.txt
echo.
pause