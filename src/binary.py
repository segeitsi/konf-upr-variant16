from .isa import INSTRUCTION_BYTES, OPCODE_BITS


def encode(instruction):
    operand = instruction.operand or 0
    word = (operand << OPCODE_BITS) | instruction.opcode
    return word.to_bytes(INSTRUCTION_BYTES, byteorder='little')


def hex_bytes(command):
    return ', '.join(f'0x{byte:02X}' for byte in command)
