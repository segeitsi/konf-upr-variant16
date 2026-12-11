import unittest

from test_machine import binary
from src.machine import Machine


class SqrtTests(unittest.TestCase):
    def test_sqrt_reads_address_and_pushes_real_result(self):
        machine = Machine(binary(
            'PUSH,100', 'PUSH,2', 'STORE',
            'PUSH,101', 'PUSH,100', 'SQRT', 'STORE',
        ))
        machine.run()
        self.assertEqual(machine.memory[100], 2)
        self.assertAlmostEqual(machine.memory[101], 1.4142135623730951)
        self.assertEqual(machine.stack, [])

    def test_sqrt_checks_address(self):
        with self.assertRaisesRegex(ValueError, 'неверный адрес памяти'):
            Machine(binary('PUSH,4096', 'SQRT')).run()

    def test_sqrt_requires_an_address_on_stack(self):
        with self.assertRaisesRegex(ValueError, 'стек'):
            Machine(binary('SQRT')).run()
