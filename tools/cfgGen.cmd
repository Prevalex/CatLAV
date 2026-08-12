@Echo Off
if not "%~1"=="*" Goto :help

set $catPath=%.WRK%\CodeWorks\Pycharm\Wrk\PyCat\.PyCat.Cat
for %%f in (%$catPath%\SRC_*.json) do call :Gen "%%~nf" "%%~f"
Goto :EOF

:Gen
set $name=%~1
set $name=%$name:~4,3%
echo catlav-scaffold supplier --name %$name% --input "%~2" --own-module application.catalog_config.schema --out .\sample_configs
::	 catlav-scaffold supplier --name %$name% --input "%~2" --own-module application.catalog_config.schema --out .\sample_configs
goto :EOF

:help
type %~f0
