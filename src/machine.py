import csv
from math import sqrt

from .binary import decode
from .isa import INSTRUCTION_BYTES, MEMORY_SIZE, OpCode

STORE_ITEMS = 2
SQRT_MINIMUM = 0


class Machine:
    def __init__(self, binary):
        count, remainder = divmod(len(binary), INSTRUCTION_BYTES)
        if remainder:
            raise ValueError('размер программы не кратен пяти байтам')
        if count > MEMORY_SIZE:
            raise ValueError('программа превышает объём памяти')
        self.size = count
        self.stack = []
        self.memory = [0] * MEMORY_SIZE
        offsets = range(0, len(binary), INSTRUCTION_BYTES)
        for address, offset in enumerate(offsets):
            command = binary[offset:offset + INSTRUCTION_BYTES]
            self.memory[address] = int.from_bytes(command, byteorder='little')

    def run(self):
        for address in range(self.size):
            try:
                instruction = decode(self.memory[address])
                self.execute(instruction)
            except ValueError as error:
                raise ValueError(f'адрес команды {address}: {error}') from error

    def execute(self, instruction):
        opcode = instruction.opcode
        if opcode == OpCode.PUSH:
            self.stack.append(instruction.operand)
        elif opcode == OpCode.LOAD:
            self.stack.append(self.memory[instruction.operand])
        elif opcode == OpCode.STORE:
            self.store()
        elif opcode == OpCode.SQRT:
            self.square_root()

    def store(self):
        if len(self.stack) < STORE_ITEMS:
            raise ValueError('в стек нужны адрес и значение для STORE')
        value = self.stack.pop()
        address = checked_address(self.stack.pop())
        self.memory[address] = value

    def square_root(self):
        if not self.stack:
            raise ValueError('в стек нужен адрес для SQRT')
        address = checked_address(self.stack.pop())
        value = self.memory[address]
        if value < SQRT_MINIMUM:
            raise ValueError(f'SQRT из отрицательного значения: {value}')
        self.stack.append(sqrt(value))

    def dump(self, path, start, end):
        checked_address(start)
        checked_address(end)
        if start > end:
            raise ValueError('начало диапазона больше конца')
        with path.open('w', encoding='utf-8', newline='') as target:
            writer = csv.writer(target, lineterminator='\n')
            writer.writerow(('address', 'value'))
            for address in range(start, end + 1):
                writer.writerow((address, self.memory[address]))


def checked_address(address):
    if type(address) is not int or address not in range(MEMORY_SIZE):
        raise ValueError(f'неверный адрес памяти: {address}')
    return address
