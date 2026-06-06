@Echo Off
if not "%~1"=="*" Goto :help

set $catPath=%.WRK%\CodeWorks\Pycharm\Wrk\ReCat\.PyCat.Cat
for %%f in (%$catPath%\SRC_*.json) do call :Gen "%%~nf" "%%~f"
Goto :EOF

:Gen
set $tag=%~1
set $tag=%$tag:~4,3%
echo python codegen.py --tag %$tag% --input "%~2" --out .\sample_configs
	 python codegen.py --tag %$tag% --input "%~2" --out .\supple_configs
goto :EOF

:help
type %~f0
