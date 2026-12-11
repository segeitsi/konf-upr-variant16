from dataclasses import dataclass
from enum import IntEnum


class OpCode(IntEnum):
    PUSH = 38
    LOAD = 9
    STORE = 49
    SQRT = 7


OPCODE_BITS = 7
CONSTANT_BITS = 23
ADDRESS_BITS = 12
INSTRUCTION_BYTES = 5
MEMORY_SIZE = 1 << ADDRESS_BITS

OPERAND_BITS = {
    OpCode.PUSH: CONSTANT_BITS,
    OpCode.LOAD: ADDRESS_BITS,
}


@dataclass(frozen=True)
class Instruction:
    opcode: OpCode
    operand: int | None = None

    def fields(self):
        text = f'A={self.opcode.value}'
        if self.operand is not None:
            text += f', B={self.operand}'
        return text
