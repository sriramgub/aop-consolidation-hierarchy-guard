@echo off
setlocal
python tools\check_repo_hygiene.py || exit /b 1
python tools\check_lint.py || exit /b 1
set PYTHONPATH=src
python tools\run_tests.py || exit /b 1
python tools\check_numbers.py || exit /b 1
echo PASS: All Windows verification gates succeeded.
endlocal
