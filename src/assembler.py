import csv
import re

from .isa import Instruction, OpCode, OPERAND_BITS

OPERAND_COLUMNS = 2


def parse_source(path):
    instructions = []
    with path.open(encoding='utf-8-sig', newline='') as source:
        reader = csv.reader(source, strict=True)
        try:
            for row in reader:
                fields = [field.strip() for field in row]
                if not fields or fields == ['']:
                    continue
                instructions.append(parse_instruction(fields, reader.line_num))
        except csv.Error as error:
            message = f'строка {reader.line_num}: неверный CSV'
            raise ValueError(message) from error
    return instructions


def parse_instruction(fields, line):
    mnemonic = fields[0].upper()
    if mnemonic not in OpCode.__members__:
        raise ValueError(f'строка {line}: неизвестная команда {fields[0]!r}')
    opcode = OpCode[mnemonic]
    bits = OPERAND_BITS.get(opcode)
    if bits is None:
        if fields[1:]:
            raise ValueError(f'строка {line}: {mnemonic} не принимает операнд')
        return Instruction(opcode)
    if len(fields) != OPERAND_COLUMNS:
        raise ValueError(f'строка {line}: {mnemonic} требует один операнд')
    operand = parse_operand(fields[1], bits, line)
    return Instruction(opcode, operand)


def parse_operand(text, bits, line):
    limit = (1 << bits) - 1
    if re.fullmatch(r'[0-9]+', text) is None:
        raise ValueError(f'строка {line}: нужно неотрицательное целое число')
    digits = text.lstrip('0') or '0'
    if len(digits) > len(str(limit)) or int(digits) > limit:
        raise ValueError(f'строка {line}: операнд вне диапазона 0..{limit}')
    return int(digits)
