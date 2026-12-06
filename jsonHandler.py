import json
from datetime import datetime
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash

DATABASE = Path(__file__).resolve().parent / "Database" / "accounts.json"


def _ensure_schema(account):
    changed = False
    if "balance" not in account:
        old_total = account.pop("checking_balance", 0.0) + account.pop("savings_balance", 0.0)
        account["balance"] = round(old_total, 2) if old_total > 0 else 1000.00
        changed = True
    if "display_name" not in account:
        account["display_name"] = account.get("username", "Member")
        changed = True
    if "email" not in account:
        account["email"] = ""
        changed = True
    if "avatar" not in account:
        account["avatar"] = ""
        changed = True
    if "transactions" not in account:
        account["transactions"] = [
            {
                "title": "Opening Deposit",
                "category": "deposit",
                "date": datetime.now().strftime("%b %d, %Y %I:%M %p"),
                "amount": round(float(account["balance"]), 2),
                "signed_amount": round(float(account["balance"]), 2),
                "type": "credit"
            }
        ]
        changed = True
    else:
        for txn in account["transactions"]:
            if "category" not in txn:
                title_lower = str(txn.get("title", "")).lower()
                if "transfer" in title_lower or "received" in title_lower:
                    txn["category"] = "transfer"
                    changed = True
                elif "withdraw" in title_lower:
                    txn["category"] = "withdraw"
                    changed = True
                else:
                    txn["category"] = "deposit"
                    changed = True
            if "signed_amount" not in txn:
                raw_amt = float(txn.get("amount", 0))
                txn["signed_amount"] = raw_amt if txn.get("type") == "credit" else -abs(raw_amt)
                txn["amount"] = abs(raw_amt)
                changed = True
    return changed


def load_data():
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    if not DATABASE.exists():
        data = {"accounts": []}
        save_data(data)
        return data

    try:
        with open(DATABASE, "r", encoding="utf-8") as file:
            raw = json.load(file)
    except (json.JSONDecodeError, OSError):
        data = {"accounts": []}
        save_data(data)
        return data

    if isinstance(raw, dict) and isinstance(raw.get("accounts"), list):
        dirty = False
        for acc in raw["accounts"]:
            if _ensure_schema(acc):
                dirty = True
        if dirty:
            save_data(raw)
        return raw

    data = {"accounts": []}
    save_data(data)
    return data


def save_data(data):
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    with open(DATABASE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def _public_account(account):
    return {
        "id": account["id"],
        "username": account["username"],
        "display_name": account.get("display_name", account["username"]),
        "email": account.get("email", ""),
        "avatar": account.get("avatar", ""),
        "balance": round(float(account.get("balance", 0.0)), 2),
        "transactions": account.get("transactions", [])
    }


def create_account(username, password):
    data = load_data()
    for account in data["accounts"]:
        if account["username"].lower() == username.lower():
            return None

    new_id = max((account["id"] for account in data["accounts"]), default=0) + 1
    now_str = datetime.now().strftime("%b %d, %Y %I:%M %p")
    new_account = {
        "id": new_id,
        "username": username,
        "display_name": username,
        "email": "",
        "avatar": "",
        "password": generate_password_hash(password),
        "balance": 1000.00,
        "transactions": [
            {
                "title": "Opening Deposit",
                "category": "deposit",
                "date": now_str,
                "amount": 1000.00,
                "signed_amount": 1000.00,
                "type": "credit"
            }
        ]
    }
    data["accounts"].append(new_account)
    save_data(data)
    return _public_account(new_account)


def authenticate(username, password):
    data = load_data()
    for account in data["accounts"]:
        if account["username"].lower() == username.lower():
            if check_password_hash(account["password"], password):
                return _public_account(account)
    return None


def get_account_by_id(account_id):
    data = load_data()
    for account in data["accounts"]:
        if account["id"] == account_id:
            return _public_account(account)
    return None


def update_profile(account_id, display_name, email="", avatar=None):
    data = load_data()
    user = next((a for a in data["accounts"] if a["id"] == account_id), None)
    if user is None:
        return None, "Account not found."

    user["display_name"] = display_name
    user["email"] = email
    if avatar is not None:
        user["avatar"] = avatar

    save_data(data)
    return _public_account(user), None


def execute_action(account_id, action, amount, recipient=""):
    data = load_data()
    user = next((a for a in data["accounts"] if a["id"] == account_id), None)
    if user is None:
        return None, "Account not found."

    now_str = datetime.now().strftime("%b %d, %Y %I:%M %p")
    amount = round(float(amount), 2)

    if action == "deposit":
        user["balance"] = round(float(user["balance"]) + amount, 2)
        txn = {
            "title": "Deposit",
            "category": "deposit",
            "date": now_str,
            "amount": amount,
            "signed_amount": amount,
            "type": "credit"
        }
        user["transactions"].insert(0, txn)
        message = f"Deposited ${amount:,.2f}"

    elif action == "withdraw":
        if float(user["balance"]) < amount:
            return None, "Insufficient balance."
        user["balance"] = round(float(user["balance"]) - amount, 2)
        txn = {
            "title": "Withdraw",
            "category": "withdraw",
            "date": now_str,
            "amount": amount,
            "signed_amount": -amount,
            "type": "debit"
        }
        user["transactions"].insert(0, txn)
        message = f"Withdrew ${amount:,.2f}"

    elif action == "transfer":
        if not recipient:
            return None, "Enter a recipient username."
        if recipient.lower() == user["username"].lower():
            return None, "You cannot transfer money to yourself."
        if float(user["balance"]) < amount:
            return None, "Insufficient balance."

        target_user = next(
            (a for a in data["accounts"] if a["username"].lower() == recipient.lower()),
            None
        )
        if target_user is None:
            return None, f"User '{recipient}' not found."

        user["balance"] = round(float(user["balance"]) - amount, 2)
        target_user["balance"] = round(float(target_user["balance"]) + amount, 2)

        txn = {
            "title": f"Transfer to @{target_user['username']}",
            "category": "transfer",
            "date": now_str,
            "amount": amount,
            "signed_amount": -amount,
            "type": "debit"
        }
        user["transactions"].insert(0, txn)

        target_user["transactions"].insert(0, {
            "title": f"Transfer from @{user['username']}",
            "category": "transfer",
            "date": now_str,
            "amount": amount,
            "signed_amount": amount,
            "type": "credit"
        })
        message = f"Transferred ${amount:,.2f} to @{target_user['username']}"

    else:
        return None, "Invalid action."

    save_data(data)
    return {
        "balance": user["balance"],
        "transaction": txn,
        "message": message
    }, None