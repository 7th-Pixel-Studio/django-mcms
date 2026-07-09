@echo off
setlocal EnableDelayedExpansion

REM ============================================================
REM django-mcms Package Bootstrap Script
REM Creates a new package following the django-mcms conventions.
REM
REM Usage:
REM     create-package.bat mcms-content
REM ============================================================

REM ----------------------------------------------------------------
REM Validate argument
REM ----------------------------------------------------------------

if "%~1"=="" (
    echo Usage:
    echo     create-package.bat ^<package-name^>
    echo.
    echo Example:
    echo     create-package.bat mcms-content
    exit /b 1
)

set PACKAGE_NAME=%~1

REM Convert hyphens to underscores for the Python module name.
set MODULE_NAME=%PACKAGE_NAME:-=_%

set PACKAGE_PATH=packages\%PACKAGE_NAME%
set MODULE_PATH=%PACKAGE_PATH%\src\%MODULE_NAME%

REM ----------------------------------------------------------------
REM Check if package already exists
REM ----------------------------------------------------------------

if exist "%PACKAGE_PATH%" (
    echo.
    echo ERROR: Package "%PACKAGE_NAME%" already exists.
    exit /b 1
)

echo.
echo ============================================================
echo Creating package: %PACKAGE_NAME%
echo Module name:      %MODULE_NAME%
echo ============================================================
echo.

REM ----------------------------------------------------------------
REM Create uv package
REM ----------------------------------------------------------------

call uv init "%PACKAGE_PATH%" --package

if errorlevel 1 (
    echo.
    echo Failed to initialise package with uv.
    exit /b 1
)

REM ----------------------------------------------------------------
REM Create folder structure
REM ----------------------------------------------------------------

mkdir "%PACKAGE_PATH%\docs"

mkdir "%MODULE_PATH%\models"
mkdir "%MODULE_PATH%\services"
mkdir "%MODULE_PATH%\compiler"
mkdir "%MODULE_PATH%\registry"
mkdir "%MODULE_PATH%\tests"
mkdir "%MODULE_PATH%\migrations"

REM ----------------------------------------------------------------
REM Create empty files
REM ----------------------------------------------------------------

type nul > "%MODULE_PATH%\apps.py"

type nul > "%MODULE_PATH%\models\__init__.py"
type nul > "%MODULE_PATH%\services\__init__.py"
type nul > "%MODULE_PATH%\compiler\__init__.py"
type nul > "%MODULE_PATH%\registry\__init__.py"
type nul > "%MODULE_PATH%\tests\__init__.py"
type nul > "%MODULE_PATH%\migrations\__init__.py"

type nul > "%PACKAGE_PATH%\docs\README.md"

echo.
echo ============================================================
echo Package created successfully.
echo ============================================================
echo.
echo Package:
echo     %PACKAGE_PATH%
echo.
echo Python module:
echo     %MODULE_NAME%
echo.
echo Next step:
echo     Open apps.py and create the AppConfig.
echo.

endlocal