@echo off
setlocal
set "GAME=C:\Program Files (x86)\Steam\steamapps\common\Farming Simulator 25/"
cd /d "%~dp0"
if not exist "i3dConverter.exe" goto noconverter
if not exist "i3d\tableSolid.i3d" goto nomodel
if not exist "%GAME%data" goto nogame
for %%T in (tableSolid tableNoCollision) do i3dConverter.exe -in "%~dp0i3d\%%T.i3d" -out "%~dp0i3d\%%T.i3d" -gamePath "%GAME%"
echo.
echo Files now in the i3d folder:
dir /b i3d
goto end
:noconverter
echo Put i3dConverter.exe in the same folder as this file.
goto end
:nomodel
echo Put this file in the folder that contains the i3d folder.
goto end
:nogame
echo Farming Simulator 25 was not found at the path set near the top of this file.
:end
echo.
pause
