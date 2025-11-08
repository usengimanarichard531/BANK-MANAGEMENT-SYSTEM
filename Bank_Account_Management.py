import json
import os
from datetime import datetime
from typing import List, Dict, Optional

class BankAccount:
    """Represents a bank account with deposit, withdrawal, and balance tracking."""
    
    def __init__(self, account_number: str, account_holder: str, pin: str, balance: float = 0.0):
        self.account_number = account_number
        self.account_holder = account_holder
        self._pin = pin
        self.balance = balance
        self.transaction_history: List[Dict] = []
    
    def verify_pin(self, pin: str) -> bool:
        """Verify if the provided PIN matches the account PIN."""
        return self._pin == pin
    
    def deposit(self, amount: float) -> bool:
        """Deposit money into the account."""
        if amount <= 0:
            print("❌ Deposit amount must be positive!")
            return False
        
        self.balance += amount
        self._add_transaction("Deposit", amount)
        print(f"Successfully deposited ${amount:.2f}")
        print(f"New balance: ${self.balance:.2f}")
        return True
    
    def withdraw(self, amount: float) -> bool:
        """Withdraw money from the account if sufficient balance exists."""
        if amount <= 0:
            print("❌ Withdrawal amount must be positive!")
            return False
        
        if amount > self.balance:
            print(f"❌ Insufficient balance! Current balance: ${self.balance:.2f}")
            return False
        
        self.balance -= amount
        self._add_transaction("Withdrawal", amount)
        print(f"Successfully withdrew ${amount:.2f}")
        print(f"New balance: ${self.balance:.2f}")
        return True
    
    def display_balance(self) -> None:
        """Display the current account balance."""
        print(f"\n{'='*50}")
        print(f"Account Holder: {self.account_holder}")
        print(f"Account Number: {self.account_number}")
        print(f"Current Balance: ${self.balance:.2f}")
        print(f"{'='*50}\n")
    
    def _add_transaction(self, transaction_type: str, amount: float) -> None:
        """Add a transaction to the history."""
        transaction = {
            "type": transaction_type,
            "amount": amount,
            "balance_after": self.balance,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.transaction_history.append(transaction)
    
    def display_transaction_history(self) -> None:
        """Display all transactions for this account."""
        if not self.transaction_history:
            print("📋 No transactions yet.")
            return
        
        print(f"\n{'='*70}")
        print(f"Transaction History for {self.account_holder} ({self.account_number})")
        print(f"{'='*70}")
        print(f"{'Date & Time':<20} {'Type':<15} {'Amount':<15} {'Balance After':<15}")
        print(f"{'-'*70}")
        
        for transaction in self.transaction_history:
            print(f"{transaction['timestamp']:<20} "
                  f"{transaction['type']:<15} "
                  f"${transaction['amount']:<14.2f} "
                  f"${transaction['balance_after']:<14.2f}")
        print(f"{'='*70}\n")
    
    def to_dict(self) -> Dict:
        """Convert account to dictionary for JSON serialization."""
        return {
            "account_number": self.account_number,
            "account_holder": self.account_holder,
            "pin": self._pin,
            "balance": self.balance,
            "transaction_history": self.transaction_history
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'BankAccount':
        """Create a BankAccount instance from a dictionary."""
        account = cls(
            data["account_number"],
            data["account_holder"],
            data["pin"],
            data["balance"]
        )
        account.transaction_history = data.get("transaction_history", [])
        return account


class BankSystem:
    """Manages multiple bank accounts and provides system-level operations."""
    
    def __init__(self, data_file: str = "bank_accounts.json"):
        self.accounts: Dict[str, BankAccount] = {}
        self.data_file = data_file
        self.load_accounts()
    
    def load_accounts(self) -> None:
        """Load accounts from JSON file."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    for acc_num, acc_data in data.items():
                        self.accounts[acc_num] = BankAccount.from_dict(acc_data)
                print(f"✅ Loaded {len(self.accounts)} account(s) from file.")
            except Exception as e:
                print(f"⚠️ Error loading accounts: {e}")
    
    def save_accounts(self) -> None:
        """Save all accounts to JSON file."""
        try:
            data = {acc_num: acc.to_dict() for acc_num, acc in self.accounts.items()}
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2)
            print("✅ Accounts saved successfully.")
        except Exception as e:
            print(f"❌ Error saving accounts: {e}")
    
    def generate_account_number(self) -> str:
        """Generate a unique account number."""
        if not self.accounts:
            return "ACC1001"
        
        last_num = max([int(acc[3:]) for acc in self.accounts.keys()])
        return f"ACC{last_num + 1}"
    
    def create_account(self, account_holder: str, pin: str, initial_deposit: float = 0.0) -> Optional[BankAccount]:
        """Create a new bank account."""
        account_number = self.generate_account_number()
        
        if initial_deposit < 0:
            print("❌ Initial deposit cannot be negative!")
            return None
        
        account = BankAccount(account_number, account_holder, pin, initial_deposit)
        if initial_deposit > 0:
            account._add_transaction("Initial Deposit", initial_deposit)
        
        self.accounts[account_number] = account
        self.save_accounts()
        
        print(f"\nAccount created successfully!")
        print(f"Account Number: {account_number}")
        print(f"Account Holder: {account_holder}")
        print(f"Initial Balance: ${initial_deposit:.2f}\n")
        
        return account
    
    def get_account(self, account_number: str, pin: str) -> Optional[BankAccount]:
        """Retrieve an account after PIN verification."""
        account = self.accounts.get(account_number)
        
        if not account:
            print("❌ Account not found!")
            return None
        
        if not account.verify_pin(pin):
            print("❌ Invalid PIN!")
            return None
        
        return account
    
    def list_all_accounts(self) -> None:
        """List all accounts (admin view - no sensitive info)."""
        if not self.accounts:
            print("📋 No accounts in the system.")
            return
        
        print(f"\n{'='*60}")
        print(f"{'Account Number':<15} {'Account Holder':<25} {'Balance':<15}")
        print(f"{'-'*60}")
        for acc in self.accounts.values():
            print(f"{acc.account_number:<15} {acc.account_holder:<25} ${acc.balance:<14.2f}")
        print(f"{'='*60}\n")


def display_main_menu():
    """Display the main menu."""
    print("\n" + "="*50)
    print("🏦 BANK of Kigali MANAGEMENT SYSTEM")
    print("="*50)
    print("1. Create New Account")
    print("2. Login to Existing Account")
    print("3. View All Accounts (Admin)")
    print("4. Exit")
    print("="*50)


def display_account_menu():
    """Display the account operations menu."""
    print("\n" + "="*50)
    print("📊 ACCOUNT OPERATIONS")
    print("="*50)
    print("1. Deposit Money")
    print("2. Withdraw Money")
    print("3. Check Balance")
    print("4. View Transaction History")
    print("5. Logout")
    print("="*50)


def main():
    """Main function to run the bank system."""
    bank_system = BankSystem()
    
    print("\n🎉 Welcome to the Bank of Kigali System! 🎉\n")
    
    while True:
        display_main_menu()
        choice = input("Enter your choice (1-4): ").strip()
        
        if choice == "1":
            # Create new account
            print("\n--- Create New Account ---")
            name = input("Enter account holder name: ").strip()
            
            if not name:
                print("❌ Name cannot be empty!")
                continue
            
            pin = input("Set a 4-digit PIN: ").strip()
            
            if len(pin) != 4 or not pin.isdigit():
                print("❌ PIN must be exactly 4 digits!")
                continue
            
            try:
                initial = float(input("Enter initial deposit amount (0 or more): $"))
                bank_system.create_account(name, pin, initial)
            except ValueError:
                print("❌ Invalid amount!")
        
        elif choice == "2":
            # Login to existing account
            print("\n--- Login ---")
            acc_num = input("Enter account number: ").strip()
            pin = input("Enter PIN: ").strip()
            
            account = bank_system.get_account(acc_num, pin)
            
            if account:
                print(f"\n✅ Welcome, {account.account_holder}!")
                
                # Account operations loop
                while True:
                    display_account_menu()
                    op_choice = input("Enter your choice (1-5): ").strip()
                    
                    if op_choice == "1":
                        try:
                            amount = float(input("Enter deposit amount: $"))
                            account.deposit(amount)
                            bank_system.save_accounts()
                        except ValueError:
                            print("❌ Invalid amount!")
                    
                    elif op_choice == "2":
                        try:
                            amount = float(input("Enter withdrawal amount: $"))
                            if account.withdraw(amount):
                                bank_system.save_accounts()
                        except ValueError:
                            print("❌ Invalid amount!")
                    
                    elif op_choice == "3":
                        account.display_balance()
                    
                    elif op_choice == "4":
                        account.display_transaction_history()
                    
                    elif op_choice == "5":
                        print("👋 Logging out...")
                        break
                    
                    else:
                        print("❌ Invalid choice! Please try again.")
        
        elif choice == "3":
            # Admin view
            bank_system.list_all_accounts()
        
        elif choice == "4":
            print("\n👋 Thank you for chossing Bank of Kigali System. Goodbye!")
            break
        
        else:
            print("❌ Invalid choice! Please try again.")


if __name__ == "__main__":
    main()