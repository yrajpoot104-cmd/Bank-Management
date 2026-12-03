import json
import os
import random
import string

import streamlit as st

DB_FILE = "data.json"

# --------------------------------------------------------------------------
# Backend (same logic as your Bank class, with bugs fixed)
# --------------------------------------------------------------------------


class Bank:
    database = DB_FILE

    @classmethod
    def load(cls):
        if not os.path.exists(cls.database):
            with open(cls.database, "w") as fs:
                fs.write("[]")
        try:
            with open(cls.database, "r") as fs:
                return json.load(fs)
        except json.JSONDecodeError:
            return []

    @classmethod
    def save(cls, data):
        with open(cls.database, "w") as fs:
            json.dump(data, fs, indent=2)

    @staticmethod
    def generate_account(existing):
        while True:
            digit = random.choices(string.digits, k=3)
            alpha = random.choices(string.ascii_letters, k=2)
            special = random.choices("!@#$%^&*", k=1)
            chars = digit + alpha + special
            random.shuffle(chars)
            acc = "".join(chars)
            # make sure the account number is unique
            if all(u["accountNo"] != acc for u in existing):
                return acc

    @classmethod
    def find_user(cls, data, account_no, pin):
        for u in data:
            if u["accountNo"] == account_no.strip() and str(u["pin"]) == str(pin).strip():
                return u
        return None

    @classmethod
    def create_account(cls, name, age, phone, email, pin):
        data = cls.load()
        if not name.strip():
            return False, "Name is required.", None
        if age < 18:
            return False, "You must be at least 18 years old.", None
        if not (pin.isdigit() and len(pin) == 4):
            return False, "PIN must be exactly 4 digits.", None
        if not (phone.isdigit() and len(phone) == 10):
            return False, "Phone number must be 10 digits.", None
        if "@" not in email:
            return False, "Enter a valid email.", None

        info = {
            "name": name.strip(),
            "age": int(age),
            "Phone": phone,
            "Email": email.strip(),
            "pin": int(pin),
            "accountNo": cls.generate_account(data),
            "Balance": 0,
        }
        data.append(info)
        cls.save(data)
        return True, "Account created successfully!", info

    @classmethod
    def deposit(cls, account_no, pin, amount):
        data = cls.load()
        user = cls.find_user(data, account_no, pin)
        if not user:
            return False, "User does not exist (wrong account number or PIN)."
        if amount <= 0:
            return False, "Amount must be greater than 0."
        if amount > 10000:
            return False, "Maximum deposit limit is ₹10,000 per transaction."
        user["Balance"] += amount
        cls.save(data)
        return True, f"₹{amount} deposited successfully. New balance: ₹{user['Balance']}"

    @classmethod
    def withdraw(cls, account_no, pin, amount):
        data = cls.load()
        user = cls.find_user(data, account_no, pin)
        if not user:
            return False, "User does not exist (wrong account number or PIN)."
        if amount <= 0:
            return False, "Amount must be greater than 0."
        if user["Balance"] < amount:
            return False, "Insufficient balance."
        user["Balance"] -= amount
        cls.save(data)
        return True, f"₹{amount} withdrawn successfully. New balance: ₹{user['Balance']}"

    @classmethod
    def update_details(cls, account_no, pin, name, age, email, new_pin, phone):
        data = cls.load()
        user = cls.find_user(data, account_no, pin)
        if not user:
            return False, "User does not exist (wrong account number or PIN)."

        # empty = keep old value
        if name.strip():
            user["name"] = name.strip()
        if age:
            if age < 18:
                return False, "Age must be at least 18."
            user["age"] = int(age)
        if email.strip():
            if "@" not in email:
                return False, "Enter a valid email."
            user["Email"] = email.strip()
        if new_pin.strip():
            if not (new_pin.isdigit() and len(new_pin) == 4):
                return False, "New PIN must be exactly 4 digits."
            user["pin"] = int(new_pin)
        if phone.strip():
            if not (phone.isdigit() and len(phone) == 10):
                return False, "Phone number must be 10 digits."
            user["Phone"] = phone.strip()

        cls.save(data)
        return True, "Details updated successfully."

    @classmethod
    def delete_account(cls, account_no, pin):
        data = cls.load()
        user = cls.find_user(data, account_no, pin)
        if not user:
            return False, "User does not exist (wrong account number or PIN)."
        data.remove(user)
        cls.save(data)
        return True, "Account deleted successfully."


# --------------------------------------------------------------------------
# UI
# --------------------------------------------------------------------------

st.set_page_config(page_title="Python Bank", page_icon="🏦", layout="centered")

st.markdown(
    """
    <style>
    .block-container {padding-top: 2rem;}
    .bank-header {
        background: linear-gradient(90deg, #1e3c72, #2a5298);
        padding: 1.2rem 1.5rem;
        border-radius: 14px;
        color: white;
        margin-bottom: 1.5rem;
    }
    .bank-header h1 {margin: 0; font-size: 1.8rem; color: white;}
    .bank-header p {margin: 0.2rem 0 0 0; opacity: 0.85;}
    .acc-card {
        background: linear-gradient(135deg, #232526, #414345);
        color: white;
        padding: 1.2rem 1.5rem;
        border-radius: 14px;
        margin: 0.5rem 0 1rem 0;
    }
    .acc-card .label {font-size: 0.75rem; opacity: 0.7; text-transform: uppercase;}
    .acc-card .value {font-size: 1.1rem; font-weight: 600;}
    </style>
    <div class="bank-header">
        <h1>🏦 Python Bank</h1>
        <p>Simple &amp; secure account management</p>
    </div>
    """,
    unsafe_allow_html=True,
)


def show(result):
    ok, msg = result[0], result[1]
    (st.success if ok else st.error)(msg)
    return ok


def credentials(key):
    c1, c2 = st.columns(2)
    acc = c1.text_input("Account Number", key=f"acc_{key}")
    pin = c2.text_input("PIN", type="password", max_chars=4, key=f"pin_{key}")
    return acc, pin


st.sidebar.title("Menu")
page = st.sidebar.radio(
    "Go to",
    [
        "🆕 Create Account",
        "💰 Deposit",
        "💸 Withdraw",
        "📄 Account Details",
        "✏️ Update Details",
        "🗑️ Delete Account",
    ],
)

total = len(Bank.load())
st.sidebar.metric("Total accounts", total)

# ---------------------------- Create Account ----------------------------
if page == "🆕 Create Account":
    st.subheader("Create a new account")
    with st.form("create_form", clear_on_submit=False):
        name = st.text_input("Full name")
        c1, c2 = st.columns(2)
        age = c1.number_input("Age", min_value=1, max_value=120, value=18, step=1)
        phone = c2.text_input("Contact number (10 digits)", max_chars=10)
        email = st.text_input("Email")
        pin = st.text_input("Set a 4-digit PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Create Account", use_container_width=True)

    if submitted:
        ok, msg, info = Bank.create_account(name, int(age), phone, email, pin)
        if ok:
            st.success(msg)
            st.balloons()
            st.markdown(
                f"""
                <div class="acc-card">
                    <div class="label">Account Holder</div><div class="value">{info['name']}</div><br>
                    <div class="label">Account Number</div><div class="value">{info['accountNo']}</div><br>
                    <div class="label">Balance</div><div class="value">₹{info['Balance']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.warning("Save your account number. You need it with your PIN for every action.")
        else:
            st.error(msg)

# ------------------------------- Deposit --------------------------------
elif page == "💰 Deposit":
    st.subheader("Deposit money")
    acc, pin = credentials("dep")
    amount = st.number_input("Amount (max ₹10,000)", min_value=0, max_value=10000, step=100)
    if st.button("Deposit", use_container_width=True):
        show(Bank.deposit(acc, pin, int(amount)))

# ------------------------------ Withdraw --------------------------------
elif page == "💸 Withdraw":
    st.subheader("Withdraw money")
    acc, pin = credentials("wd")
    amount = st.number_input("Amount", min_value=0, step=100)
    if st.button("Withdraw", use_container_width=True):
        show(Bank.withdraw(acc, pin, int(amount)))

# --------------------------- Account Details ----------------------------
elif page == "📄 Account Details":
    st.subheader("Account details")
    acc, pin = credentials("det")
    if st.button("Show Details", use_container_width=True):
        user = Bank.find_user(Bank.load(), acc, pin)
        if not user:
            st.error("User does not exist (wrong account number or PIN).")
        else:
            st.markdown(
                f"""
                <div class="acc-card">
                    <div class="label">Account Holder</div><div class="value">{user['name']}</div><br>
                    <div class="label">Account Number</div><div class="value">{user['accountNo']}</div><br>
                    <div class="label">Balance</div><div class="value">₹{user['Balance']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            c1, c2, c3 = st.columns(3)
            c1.metric("Age", user["age"])
            c2.metric("Phone", user["Phone"])
            c3.metric("Balance", f"₹{user['Balance']}")
            st.write(f"**Email:** {user['Email']}")

# --------------------------- Update Details -----------------------------
elif page == "✏️ Update Details":
    st.subheader("Update details")
    st.caption("Leave a field empty to keep the old value. Account number and balance cannot be changed.")
    acc, pin = credentials("upd")
    name = st.text_input("New name")
    c1, c2 = st.columns(2)
    age = c1.number_input("New age (0 = no change)", min_value=0, max_value=120, value=0, step=1)
    phone = c2.text_input("New phone (10 digits)", max_chars=10)
    email = st.text_input("New email")
    new_pin = st.text_input("New PIN (4 digits)", type="password", max_chars=4)
    if st.button("Update", use_container_width=True):
        show(Bank.update_details(acc, pin, name, int(age), email, new_pin, phone))

# --------------------------- Delete Account -----------------------------
elif page == "🗑️ Delete Account":
    st.subheader("Delete account")
    st.warning("This action cannot be undone.")
    acc, pin = credentials("del")
    confirm = st.checkbox("I really want to delete my account")
    if st.button("Delete Account", type="primary", use_container_width=True, disabled=not confirm):
        show(Bank.delete_account(acc, pin))