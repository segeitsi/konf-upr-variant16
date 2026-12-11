import argparse
from pathlib import Path
import sys

from .assembler import parse_source
from .binary import encode, hex_bytes

FIELDS_STAGE, BINARY_STAGE = 1, 2
ERROR_STATUS = 2


def build_parser():
    parser = argparse.ArgumentParser(description='УВМ, вариант 16')
    commands = parser.add_subparsers(dest='command', required=True)
    assembler = commands.add_parser('assemble', help='ассемблировать CSV')
    assembler.add_argument('source', type=Path, help='исходная программа CSV')
    assembler.add_argument('output', type=Path, help='выходной бинарный файл')
    assembler.add_argument('--test', action='store_true', help='тестовый вывод')
    assembler.add_argument(
        '--stage', type=int,
        choices=[FIELDS_STAGE, BINARY_STAGE], default=BINARY_STAGE,
        help='этап ассемблера',
    )
    return parser


def assemble(args):
    instructions = parse_source(args.source)
    print(f'Команд: {len(instructions)}')
    if args.stage == FIELDS_STAGE:
        if args.test:
            for instruction in instructions:
                print(instruction.fields())
        return
    commands = [encode(instruction) for instruction in instructions]
    args.output.write_bytes(b''.join(commands))
    if args.test:
        for command in commands:
            print(hex_bytes(command))


def main(arguments=None):
    args = build_parser().parse_args(arguments)
    try:
        assemble(args)
    except (OSError, ValueError) as error:
        print(f'Ошибка: {error}', file=sys.stderr)
        return ERROR_STATUS
    return 0
