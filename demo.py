import argparse
from pathlib import Path

from src.cli import main as vm_cli

ROOT = Path(__file__).resolve().parent
EXAMPLES = ROOT / 'examples'
OUTPUT = ROOT / 'output'

SCENARIOS = {
    3: [('copy', '200:202', 'Копия массива [11, 29, 37]')],
    4: [('sqrt', '100:101', 'Исходное число 2 и его квадратный корень')],
    5: [
        ('vector-squares', '128:134', '[1, 4, 9, 16, 25, 36, 49]'),
        ('vector-mixed', '128:134', '[81, 0, 9, 100, 16, 16, 4]'),
        ('vector-fractions', '128:134', '[2, 3, 5, 7, 10, 11, 13]'),
    ],
}
FIRST_STAGE, LAST_ASSEMBLER_STAGE, LAST_STAGE = 1, 2, 5
STAGES = range(FIRST_STAGE, LAST_STAGE + 1)


def assemble(name, *options):
    source = EXAMPLES / f'{name}.csv'
    binary = OUTPUT / f'{name}.bin'
    return vm_cli(['assemble', str(source), str(binary), *options])


def show_memory(name, bounds, title):
    print(f'\n{title}', flush=True)
    status = assemble(name)
    if status:
        return status
    binary = OUTPUT / f'{name}.bin'
    dump = OUTPUT / f'{name}.csv'
    status = vm_cli(['run', str(binary), str(dump), '--range', bounds])
    if not status:
        print(dump.read_text(encoding='utf-8'), end='')
    return status


def demo_stage(stage):
    print(f'\n=== Этап {stage} ===', flush=True)
    if stage <= LAST_ASSEMBLER_STAGE:
        return assemble('spec', '--stage', str(stage), '--test')
    for scenario in SCENARIOS[stage]:
        status = show_memory(*scenario)
        if status:
            return status
    return 0


def main():
    parser = argparse.ArgumentParser(description='Демонстрация ПР №3')
    parser.add_argument('stage', nargs='?', type=int, choices=STAGES)
    args = parser.parse_args()
    OUTPUT.mkdir(exist_ok=True)
    stages = STAGES if args.stage is None else [args.stage]
    for stage in stages:
        status = demo_stage(stage)
        if status:
            return status
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
