@echo off
REM Gera o executavel do jogo e o ZIP para entrega.
cd /d "%~dp0"

.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --windowed --name FeiticoRoubado main.py
if errorlevel 1 (
    echo ERRO ao gerar o executavel.
    exit /b 1
)

REM Os assets nao entram no .exe: copiamos as pastas para o lado dele
xcopy /E /I /Y imagens dist\imagens >nul
xcopy /E /I /Y sons dist\sons >nul

REM Documentacao para quem abrir o ZIP
copy /Y LEIA-ME.txt dist\ >nul
copy /Y README.md dist\ >nul
xcopy /E /I /Y docs dist\docs >nul

REM O antivirus pode travar o .exe recem-criado por alguns segundos: tenta ate 10 vezes
powershell -NoProfile -Command "Add-Type -AssemblyName System.IO.Compression.FileSystem; $zip = Join-Path (Get-Location) 'FeiticoRoubado.zip'; for ($i = 0; $i -lt 20; $i++) { try { if (Test-Path $zip) { Remove-Item $zip }; [IO.Compression.ZipFile]::CreateFromDirectory((Resolve-Path dist).Path, $zip); exit 0 } catch { Start-Sleep -Seconds 3 } }; exit 1"
if errorlevel 1 (
    echo ERRO ao criar o ZIP. Rode o build.bat de novo.
    exit /b 1
)
echo.
echo Pronto! Executavel em dist\FeiticoRoubado.exe e ZIP em FeiticoRoubado.zip
