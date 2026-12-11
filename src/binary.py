from .isa import (
    Instruction, OpCode, INSTRUCTION_BYTES, OPCODE_BITS, OPERAND_BITS,
)

OPCODE_MASK = (1 << OPCODE_BITS) - 1
MIN_WORD = 0


def encode(instruction):
    operand = instruction.operand or 0
    word = (operand << OPCODE_BITS) | instruction.opcode
    return word.to_bytes(INSTRUCTION_BYTES, byteorder='little')


def hex_bytes(command):
    return ', '.join(f'0x{byte:02X}' for byte in command)


def decode(word):
    if type(word) is not int or word < MIN_WORD:
        raise ValueError('в ячейке команды должно быть целое машинное слово')
    code = word & OPCODE_MASK
    try:
        opcode = OpCode(code)
    except ValueError:
        raise ValueError(f'неизвестный код операции A={code}') from None

    operand = word >> OPCODE_BITS
    bits = OPERAND_BITS.get(opcode, 0)
    limit = 1 << bits
    if operand >= limit:
        raise ValueError(f'ненулевые биты вне полей команды {opcode.name}')
    return Instruction(opcode, operand if bits else None)
