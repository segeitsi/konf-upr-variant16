import argparse
from pathlib import Path
import sys

from .assembler import parse_source
from .binary import encode, hex_bytes
from .machine import Machine, checked_address

FIELDS_STAGE, BINARY_STAGE = 1, 2
ERROR_STATUS = 2


def build_parser():
    parser = argparse.ArgumentParser(description='УВМ, вариант 16')
    commands = parser.add_subparsers(dest='command', required=True)
    assembler = commands.add_parser('assemble', help='ассемблировать CSV')
    assembler.add_argument('source', type=Path, help='исходная программа CSV')
    assembler.add_argument('output', type=Path, help='выходной бинарный файл')
    assembler.add_argument('--test', action='store_true', help='тестовый вывод')
    assembler.add_argument('--stage', type=int, choices=[FIELDS_STAGE, BINARY_STAGE],
                           default=BINARY_STAGE, help='этап ассемблера')
    interpreter = commands.add_parser('run', help='выполнить бинарный файл')
    interpreter.add_argument('binary', type=Path, help='бинарная программа')
    interpreter.add_argument('dump', type=Path, help='выходной дамп CSV')
    interpreter.add_argument('--range', required=True, dest='addresses',
                             type=address_range, help='НАЧАЛО:КОНЕЦ включительно')
    return parser


def address_range(text):
    try:
        first, last = text.split(':')
        start = checked_address(int(first))
        end = checked_address(int(last))
        if start > end:
            raise ValueError('начало больше конца')
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            f'ожидается диапазон НАЧАЛО:КОНЕЦ (0..4095): {text}',
        ) from error
    return start, end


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


def run(args):
    machine = Machine(args.binary.read_bytes())
    machine.run()
    machine.dump(args.dump, *args.addresses)
    print(f'Дамп памяти: {args.dump}')


def main(arguments=None):
    args = build_parser().parse_args(arguments)
    try:
        if args.command == 'assemble':
            assemble(args)
        else:
            run(args)
    except (OSError, ValueError) as error:
        print(f'Ошибка: {error}', file=sys.stderr)
        return ERROR_STATUS
    return 0
