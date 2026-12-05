"""Thread-safe in-memory banking demonstration for academic assessment.

Uses explicit locks and Decimal monetary amounts; not a production banking platform.
Implementation developed for this project; see accompanying report for sources.
"""
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal, InvalidOperation
from threading import Barrier, Lock
from uuid import uuid4

CENT = Decimal('0.01')


def money(amount):
    """Accept positive, finite GBP amounts with at most pence precision."""
    if isinstance(amount, bool):
        raise ValueError('Amount must be a positive monetary value')
    try:
        value = Decimal(str(amount))
        if not value.is_finite() or value <= 0 or value != value.quantize(CENT):
            raise ValueError('Amount must be positive and have at most two decimal places')
        return value.quantize(CENT)
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError('Amount must be positive, finite and in whole pence') from exc


class BankAccount:
    """Account with a stable unique identifier and locked balance operations."""

    def __init__(self, balance='0.00', account_number=None):
        self._account_number = str(account_number or uuid4())
        if not self._account_number.strip():
            raise ValueError('Account number cannot be blank')
        self._lock = Lock()
        if isinstance(balance, bool):
            raise ValueError('Invalid starting balance')
        try:
            starting = Decimal(str(balance))
            if not starting.is_finite() or starting < 0 or starting != starting.quantize(CENT):
                raise ValueError('Invalid starting balance')
            self._balance = starting.quantize(CENT)
        except (InvalidOperation, TypeError) as exc:
            raise ValueError('Invalid starting balance') from exc

    @property
    def account_number(self):
        return self._account_number

    @property
    def balance(self):
        """Thread-safe, read-only snapshot of current balance."""
        return self.get_balance()

    def deposit(self, amount):
        value = money(amount)
        with self._lock:
            self._balance += value
            return self._balance

    def withdraw(self, amount):
        value = money(amount)
        with self._lock:
            if self._balance < value:
                return False
            self._balance -= value
            return True

    def get_balance(self):
        with self._lock:
            return self._balance

    def transfer_to(self, recipient, amount):
        """Transfer atomically, acquiring two account locks in a stable order."""
        if not isinstance(recipient, BankAccount):
            raise TypeError('Recipient must be a BankAccount')
        if recipient is self:
            raise ValueError('Cannot transfer to the same account')
        value = money(amount)
        # Unique identifiers are enforced here for accounts in one transfer.
        if self.account_number == recipient.account_number:
            raise ValueError('Different accounts must have distinct identifiers')
        first, second = sorted((self, recipient), key=lambda a: a.account_number)
        with first._lock:
            with second._lock:
                if self._balance < value:
                    return False
                self._balance -= value
                recipient._balance += value
                return True


class TransactionSimulator:
    """Run concurrent deposit/withdraw sequences against one shared account."""

    def __init__(self, account):
        self.account = account

    def run(self, users=20, transactions_per_user=100,
            deposit_amount='10.00', withdrawal_amount='5.00'):
        if not isinstance(users, int) or isinstance(users, bool) or users < 1:
            raise ValueError('users must be a positive integer')
        if (not isinstance(transactions_per_user, int)
                or isinstance(transactions_per_user, bool)
                or transactions_per_user < 1):
            raise ValueError('transactions_per_user must be a positive integer')
        deposit = money(deposit_amount)
        withdrawal = money(withdrawal_amount)
        gate = Barrier(users)

        def worker(_user_index):
            gate.wait()  # All user threads begin together.
            completed = 0
            rejected = 0
            for _ in range(transactions_per_user):
                self.account.deposit(deposit)
                if self.account.withdraw(withdrawal):
                    completed += 1
                else:
                    rejected += 1
            return completed, rejected

        with ThreadPoolExecutor(max_workers=users) as pool:
            counts = list(pool.map(worker, range(users)))
        return {
            'users': users,
            'deposits': users * transactions_per_user,
            'successful_withdrawals': sum(item[0] for item in counts),
            'rejected_withdrawals': sum(item[1] for item in counts),
            'final_balance': self.account.get_balance(),
        }


def demonstration():
    shared = BankAccount('1000.00', 'SHARED-001')
    result = TransactionSimulator(shared).run()
    expected = Decimal('1000.00') + 20 * 100 * (Decimal('10.00') - Decimal('5.00'))
    print('CONCURRENT TRANSACTION DEMONSTRATION')
    print('Users:', result['users'])
    print('Deposits:', result['deposits'])
    print('Successful withdrawals:', result['successful_withdrawals'])
    print('Rejected withdrawals:', result['rejected_withdrawals'])
    print('Expected balance: £', expected, sep='')
    print('Actual balance:   £', result['final_balance'], sep='')
    print('Balance correct:', result['final_balance'] == expected)

    left = BankAccount('500.00', 'ACCOUNT-A')
    right = BankAccount('500.00', 'ACCOUNT-B')
    def opposing_transfer(direction):
        source, target = (left, right) if direction % 2 == 0 else (right, left)
        for _ in range(100):
            if not source.transfer_to(target, '1.00'):
                raise AssertionError('Unexpected transfer rejection')
    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(opposing_transfer, range(8)))
    total = left.get_balance() + right.get_balance()
    print('\nOPPOSING TRANSFER DEMONSTRATION')
    print('Account A: £', left.get_balance(), sep='')
    print('Account B: £', right.get_balance(), sep='')
    print('Total preserved: £', total, sep='')
    print('Transfer integrity:', total == Decimal('1000.00'))


if __name__ == '__main__':
    demonstration()
