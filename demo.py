import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / 'output'

EXAMPLES = {
    'Библиотека': 'library',
    'Метеостанции': 'weather',
}


def main():
    OUTPUT.mkdir(exist_ok=True)
    python = ROOT / '.venv/bin/python'
    if sys.platform == 'win32':
        python = ROOT / '.venv/Scripts/python.exe'
    interpreter = str(python) if python.is_file() else sys.executable
    for title, name in EXAMPLES.items():
        source = ROOT / 'examples' / f'{name}.conf'
        target = OUTPUT / f'{name}.xml'
        print(f'\n=== {title} ({source.name}) ===', flush=True)
        result = subprocess.run(
            [interpreter, '-B', '-m', 'src', '-o', str(target)],
            cwd=ROOT, input=source.read_bytes(), check=False,
        )
        if result.returncode:
            return result.returncode
        print(target.read_text(encoding='utf-8'), end='')
        print(f'Файл сохранён: {target}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
