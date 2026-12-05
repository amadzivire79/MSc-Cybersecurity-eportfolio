"""Unit and concurrency tests for banking.py (Python standard unittest)."""
import unittest
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from threading import Barrier
from uuid import uuid4

from banking import BankAccount, TransactionSimulator


class BankAccountTests(unittest.TestCase):
    def setUp(self):
        self.account = BankAccount('100.00', str(uuid4()))

    def test_initial_balance_and_identifier(self):
        self.assertEqual(self.account.balance, Decimal('100.00'))
        self.assertTrue(self.account.account_number)
        self.assertNotEqual(BankAccount().account_number, BankAccount().account_number)

    def test_deposit_and_withdraw(self):
        self.account.deposit('20.00')
        self.assertTrue(self.account.withdraw('15.00'))
        self.assertEqual(self.account.get_balance(), Decimal('105.00'))

    def test_insufficient_funds_no_overdraft(self):
        self.assertFalse(self.account.withdraw('101.00'))
        self.assertEqual(self.account.get_balance(), Decimal('100.00'))

    def test_invalid_monetary_inputs(self):
        for invalid in ('0', '-1', '1.001', 'NaN', 'Infinity', 'abc', True):
            with self.subTest(value=invalid):
                with self.assertRaises(ValueError):
                    self.account.deposit(invalid)
                with self.assertRaises(ValueError):
                    self.account.withdraw(invalid)
        self.assertEqual(self.account.get_balance(), Decimal('100.00'))

    def test_invalid_initial_balance(self):
        for invalid in ('-0.01', 'NaN', '1.001', True):
            with self.subTest(value=invalid):
                with self.assertRaises(ValueError):
                    BankAccount(invalid)

    def test_transfer_and_rejected_transfer(self):
        other = BankAccount('50.00')
        self.assertTrue(self.account.transfer_to(other, '25.00'))
        self.assertEqual(self.account.balance, Decimal('75.00'))
        self.assertEqual(other.balance, Decimal('75.00'))
        self.assertFalse(self.account.transfer_to(other, '100.00'))
        self.assertEqual(self.account.balance + other.balance, Decimal('150.00'))

    def test_invalid_transfer_target_and_self_transfer(self):
        with self.assertRaises(ValueError):
            self.account.transfer_to(self.account, '1.00')
        with self.assertRaises(TypeError):
            self.account.transfer_to('not an account', '1.00')
        with self.assertRaises(ValueError):
            self.account.transfer_to(BankAccount('1.00', self.account.account_number), '1.00')

    def test_concurrent_simulation_expected_balance(self):
        result = TransactionSimulator(self.account).run(users=20, transactions_per_user=100)
        self.assertEqual(result['deposits'], 2000)
        self.assertEqual(result['successful_withdrawals'], 2000)
        self.assertEqual(result['rejected_withdrawals'], 0)
        self.assertEqual(result['final_balance'], Decimal('10100.00'))

    def test_simulator_rejects_bad_configuration(self):
        simulator = TransactionSimulator(self.account)
        with self.assertRaises(ValueError):
            simulator.run(users=0)
        with self.assertRaises(ValueError):
            simulator.run(transactions_per_user=-1)

    def test_simultaneous_withdrawals_cannot_overdraw(self):
        account = BankAccount('10.00')
        gate = Barrier(20)
        def take_money(_):
            gate.wait()
            return account.withdraw('1.00')
        with ThreadPoolExecutor(max_workers=20) as pool:
            results = list(pool.map(take_money, range(20)))
        self.assertEqual(sum(results), 10)
        self.assertEqual(account.balance, Decimal('0.00'))

    def test_opposing_transfers_no_deadlock_and_preserve_total(self):
        a, b = BankAccount('500.00', 'A'), BankAccount('500.00', 'B')
        gate = Barrier(8)
        def transfer_many(i):
            gate.wait()
            source, target = (a, b) if i % 2 == 0 else (b, a)
            return all(source.transfer_to(target, '1.00') for _ in range(100))
        with ThreadPoolExecutor(max_workers=8) as pool:
            result = list(pool.map(transfer_many, range(8)))
        self.assertTrue(all(result))
        self.assertEqual(a.balance, Decimal('500.00'))
        self.assertEqual(b.balance, Decimal('500.00'))

    def test_repeat_contention_stress(self):
        for _ in range(5):
            account = BankAccount('100.00')
            result = TransactionSimulator(account).run(users=10, transactions_per_user=200,
                                                       deposit_amount='2.00', withdrawal_amount='1.00')
            self.assertEqual(result['final_balance'], Decimal('2100.00'))
            self.assertEqual(result['rejected_withdrawals'], 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
