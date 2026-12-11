import unittest

from src.assembler import parse_instruction
from src.binary import encode
from src.machine import Machine


def binary(*rows):
    instructions = [parse_instruction(row.split(','), line)
                    for line, row in enumerate(rows, 1)]
    return b''.join(map(encode, instructions))


class MachineTests(unittest.TestCase):
    def test_load_and_store_copy_values_in_order(self):
        machine = Machine(binary(
            'PUSH,100', 'PUSH,11', 'STORE',
            'PUSH,101', 'PUSH,29', 'STORE',
            'PUSH,200', 'LOAD,100', 'STORE',
            'PUSH,201', 'LOAD,101', 'STORE',
        ))
        machine.run()
        self.assertEqual(machine.memory[100:102], [11, 29])
        self.assertEqual(machine.memory[200:202], [11, 29])
        self.assertEqual(machine.stack, [])

    def test_store_can_modify_a_future_instruction(self):
        machine = Machine(binary('PUSH,3', 'PUSH,294', 'STORE', 'PUSH,1'))
        machine.run()
        self.assertEqual(machine.memory[3], 294)
        self.assertEqual(machine.stack, [2])

    def test_load_can_read_code_as_data(self):
        machine = Machine(binary('PUSH,2', 'LOAD,0'))
        machine.run()
        self.assertEqual(machine.stack, [2, 294])

    def test_truncated_binary_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'не кратен'):
            Machine(b'\x26')

    def test_stack_underflow_includes_instruction_address(self):
        with self.assertRaisesRegex(ValueError, 'адрес команды 0.*стек'):
            Machine(binary('STORE')).run()

    def test_store_checks_address_range(self):
        with self.assertRaisesRegex(ValueError, 'адрес памяти'):
            Machine(binary('PUSH,4096', 'PUSH,1', 'STORE')).run()

    def test_unknown_opcode_and_unused_bits(self):
        for command in [bytes.fromhex('0000000000'),
                        bytes.fromhex('3101000000')]:
            with self.subTest(command=command), self.assertRaises(ValueError):
                Machine(command).run()
