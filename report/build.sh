# Builds trading-journal.pdf from journal.html. Run from the repo root in Git Bash.
set -e
python -X utf8 report/charts.py
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless --disable-gpu --no-pdf-header-footer --user-data-dir="$(cygpath -w "$(mktemp -d)")" --print-to-pdf="$(cygpath -w "$PWD/trading-journal.pdf")" "file:///$(cygpath -m "$PWD/report/journal.html")"
