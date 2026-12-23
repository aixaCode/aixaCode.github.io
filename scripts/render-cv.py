#!/usr/bin/env python3
"""Print the website CV to site/cv.pdf with an installed Chrome or Edge.

The page's own print styles set the layout. Set BROWSER to use another Chromium browser.
"""
import hashlib
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BROWSERS = [
    os.environ.get('BROWSER'),
    shutil.which('google-chrome'), shutil.which('chromium'),
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    'C:/Program Files/Google/Chrome/Application/chrome.exe',
    'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
]

if __name__ == '__main__':
    browser = next((path for path in BROWSERS if path and Path(path).is_file()), None)
    if not browser:
        raise SystemExit('Chrome or Edge is needed to print the CV; set BROWSER to its path')
    source, pdf = ROOT / 'site/cv.html', ROOT / 'site/cv.pdf'
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as work:
        printed = Path(work) / 'cv.pdf'
        subprocess.run([browser, '--headless=new', '--disable-gpu', '--no-pdf-header-footer',
                        f'--user-data-dir={work}/profile', '--virtual-time-budget=5000',
                        f'--print-to-pdf={printed}', source.as_uri()], check=True, timeout=90, stderr=subprocess.DEVNULL)
        shutil.copyfile(printed, pdf)
    (ROOT / 'content/cv-pdf-source.sha256').write_text(hashlib.sha256(source.read_bytes()).hexdigest() + '\n', newline='\n')
    print(f'Printed {pdf.relative_to(ROOT)} ({pdf.stat().st_size // 1024} KB)')
