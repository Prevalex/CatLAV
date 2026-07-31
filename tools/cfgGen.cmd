@Echo Off
if not "%~1"=="*" Goto :help

set $catPath=%.WRK%\CodeWorks\Pycharm\Wrk\PyCat\.PyCat.Cat
for %%f in (%$catPath%\SRC_*.json) do call :Gen "%%~nf" "%%~f"
Goto :EOF

:Gen
set $tag=%~1
set $tag=%$tag:~4,3%
set $own=%~2
set $own=%$own:SRC_=DST_%
echo python config_scaffold.py supplier --tag %$tag% --input "%~2" --own-input "%$own%" --own-module application.catalog_config.schema --out .\sample_configs
::	 python config_scaffold.py supplier --tag %$tag% --input "%~2" --own-input "%$own%" --own-module application.catalog_config.schema --out .\sample_configs
goto :EOF

:help
type %~f0
