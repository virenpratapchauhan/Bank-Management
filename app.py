import os
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import jsonHandler

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "meridian-bank-dev-secret-key-change-me")


def _wants_json():
    return (
        request.headers.get("X-Requested-With") == "fetch"
        or "application/json" in request.headers.get("Accept", "")
    )


def _get_logged_in_account():
    if "account_id" not in session:
        return None
    account = jsonHandler.get_account_by_id(session["account_id"])
    if account is None:
        session.clear()
        return None
    return account


@app.route("/")
def home():
    if _get_logged_in_account():
        return redirect(url_for("dashboard"))
    return render_template("loginPage.html")


@app.route("/signup", methods=["POST"])
def signup():
    signup_name = request.form.get("signupUsername", "").strip()
    signup_pass = request.form.get("signupPassword", "")

    if not signup_name or not signup_pass:
        msg = "Username and password are required."
        return (jsonify({"ok": False, "message": msg}), 400) if _wants_json() else (msg, 400)

    account = jsonHandler.create_account(signup_name, signup_pass)
    if account is None:
        msg = "Username already exists."
        return (jsonify({"ok": False, "message": msg}), 409) if _wants_json() else (msg, 409)

    session["account_id"] = account["id"]
    session["username"] = account["username"]

    target = url_for("dashboard")
    if _wants_json():
        return jsonify({"ok": True, "message": "Account created!", "redirect": target})
    return redirect(target)


@app.route("/login", methods=["POST"])
def login():
    login_name = request.form.get("loginUsername", "").strip()
    login_pass = request.form.get("loginPassword", "")

    account = jsonHandler.authenticate(login_name, login_pass)
    if account is None:
        msg = "Invalid username or password."
        return (jsonify({"ok": False, "message": msg}), 401) if _wants_json() else (msg, 401)

    session["account_id"] = account["id"]
    session["username"] = account["username"]

    target = url_for("dashboard")
    if _wants_json():
        return jsonify({"ok": True, "message": "Signed in!", "redirect": target})
    return redirect(target)


@app.route("/dashboard")
def dashboard():
    account = _get_logged_in_account()
    if not account:
        return redirect(url_for("home"))

    return render_template("dashboard.html", active_page="dashboard", **account)


@app.route("/withdraw")
def withdraw_page():
    account = _get_logged_in_account()
    if not account:
        return redirect(url_for("home"))

    return render_template("withdraw.html", active_page="withdraw", **account)


@app.route("/deposit")
def deposit_page():
    account = _get_logged_in_account()
    if not account:
        return redirect(url_for("home"))

    return render_template("deposit.html", active_page="deposit", **account)


@app.route("/transfer")
def transfer_page():
    account = _get_logged_in_account()
    if not account:
        return redirect(url_for("home"))

    return render_template("transfer.html", active_page="transfer", **account)


@app.route("/account")
def account_page():
    account = _get_logged_in_account()
    if not account:
        return redirect(url_for("home"))

    return render_template("account.html", active_page="account", **account)


@app.route("/transactions")
def transactions_page():
    account = _get_logged_in_account()
    if not account:
        return redirect(url_for("home"))

    return render_template("transiction.html", active_page="transiction", **account)


@app.route("/api/action", methods=["POST"])
def account_action():
    account = _get_logged_in_account()
    if not account:
        return jsonify({"ok": False, "message": "Unauthorized"}), 401

    payload = request.get_json(silent=True) or {}
    action = str(payload.get("action", "")).strip().lower()
    recipient = str(payload.get("recipient", "")).strip()

    try:
        amount = round(float(payload.get("amount", 0)), 2)
    except (ValueError, TypeError):
        return jsonify({"ok": False, "message": "Enter a valid amount."}), 400

    if amount <= 0:
        return jsonify({"ok": False, "message": "Amount must be greater than $0.00."}), 400

    result, error = jsonHandler.execute_action(
        account_id=account["id"],
        action=action,
        amount=amount,
        recipient=recipient
    )

    if error:
        return jsonify({"ok": False, "message": error}), 400

    return jsonify({"ok": True, "message": result["message"], "data": result})


@app.route("/api/profile", methods=["POST"])
def update_profile():
    account = _get_logged_in_account()
    if not account:
        return jsonify({"ok": False, "message": "Unauthorized"}), 401

    payload = request.get_json(silent=True) or {}
    display_name = str(payload.get("display_name", "")).strip()
    email = str(payload.get("email", "")).strip()
    avatar = payload.get("avatar", None)

    if not display_name:
        return jsonify({"ok": False, "message": "Display name cannot be empty."}), 400

    if avatar is not None and avatar != "":
        if not isinstance(avatar, str) or not avatar.startswith("data:image/"):
            return jsonify({"ok": False, "message": "Please select a valid image file."}), 400
        if len(avatar) > 2_000_000:
            return jsonify({"ok": False, "message": "Profile image must be under 1.5 MB."}), 400

    updated, error = jsonHandler.update_profile(
        account_id=account["id"],
        display_name=display_name,
        email=email,
        avatar=avatar
    )

    if error:
        return jsonify({"ok": False, "message": error}), 400

    return jsonify({"ok": True, "message": "Profile updated.", "data": updated})


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)