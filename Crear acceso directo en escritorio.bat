@echo off
:: Crea un acceso directo de Mercado Insight en el Escritorio del usuario.
:: Ejecutar UNA SOLA VEZ. Tras esto, doble-clic en el icono del escritorio.

setlocal

set "APP_DIR=%~dp0"
set "APP_DIR=%APP_DIR:~0,-1%"
set "TARGET=%APP_DIR%\iniciar.pyw"
set "SHORTCUT=%USERPROFILE%\Desktop\Mercado Insight.lnk"
set "VBS=%TEMP%\crear_acceso_mi.vbs"

:: Buscar pythonw.exe (evita ventana CMD al ejecutar .pyw)
for /f "delims=" %%P in ('where pythonw 2^>nul') do (
    set "PYTHONW=%%P"
    goto :found_python
)

:: Si no está en PATH, buscar en rutas habituales
for %%D in (
    "%LOCALAPPDATA%\Programs\Python\Python313\pythonw.exe"
    "%LOCALAPPDATA%\Programs\Python\Python312\pythonw.exe"
    "%LOCALAPPDATA%\Programs\Python\Python311\pythonw.exe"
    "%LOCALAPPDATA%\Programs\Python\Python310\pythonw.exe"
    "C:\Python313\pythonw.exe"
    "C:\Python312\pythonw.exe"
    "C:\Python311\pythonw.exe"
) do (
    if exist %%D (
        set "PYTHONW=%%~D"
        goto :found_python
    )
)

echo [ERROR] No se encontro pythonw.exe. Asegurate de que Python esta instalado.
pause
exit /b 1

:found_python
echo Usando: %PYTHONW%

:: Crear acceso directo mediante VBScript (sin dependencia de PowerShell)
echo Set ws = CreateObject("WScript.Shell")              > "%VBS%"
echo Set s  = ws.CreateShortcut("%SHORTCUT%")           >> "%VBS%"
echo s.TargetPath       = "%PYTHONW%"                   >> "%VBS%"
echo s.Arguments        = Chr(34) ^& "%TARGET%" ^& Chr(34) >> "%VBS%"
echo s.WorkingDirectory = "%APP_DIR%"                   >> "%VBS%"
echo s.IconLocation     = "imageres.dll,18"             >> "%VBS%"
echo s.Description      = "Iniciar Mercado Insight"     >> "%VBS%"
echo s.Save                                             >> "%VBS%"

wscript //nologo "%VBS%"
del "%VBS%" 2>nul

if exist "%SHORTCUT%" (
    echo.
    echo  Acceso directo creado en el Escritorio:
    echo  "%SHORTCUT%"
    echo.
    echo  A partir de ahora, haz doble-clic en el icono "Mercado Insight"
    echo  para abrir la aplicacion directamente en el navegador.
    echo.
) else (
    echo [ERROR] No se pudo crear el acceso directo.
)

pause
endlocal
