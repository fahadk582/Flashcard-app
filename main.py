# Flashcard Revision App - A-Level Computer Science
# Python 3, Tkinter (GUI), SQLite (Database)

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import sqlite3
import random
from datetime import date

DB_NAME = "flashcards.db"
BG_MAIN = "#f0f4f8"
BG_HEADER = "#1e3a5f"

# ========================= DATABASE =========================

def run_query(query, params=(), fetch=False, fetchone=False):
    """Execute a database query and optionally fetch results."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")
    cursor.execute(query, params)
    result = None
    if fetchone:
        result = cursor.fetchone()
    elif fetch:
        result = cursor.fetchall()
    conn.commit()
    conn.close()
    return result

def create_database():
    #Creates all the required tables
    tables = [
        #Creates User table
        """CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL, password TEXT NOT NULL)""",
        #Creates Decks table
        """CREATE TABLE IF NOT EXISTS decks (
            deck_id INTEGER PRIMARY KEY AUTOINCREMENT,
            deck_name TEXT NOT NULL, user_id INTEGER NOT NULL,
            last_used TEXT, FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE)""",
        #Creates Subdecks table
        """CREATE TABLE IF NOT EXISTS subdecks (
            subdeck_id INTEGER PRIMARY KEY AUTOINCREMENT,
            subdeck_name TEXT NOT NULL, deck_id INTEGER NOT NULL,
            FOREIGN KEY (deck_id) REFERENCES decks(deck_id) ON DELETE CASCADE)""",
        #Creates Cards table
        """CREATE TABLE IF NOT EXISTS cards (
            card_id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL, answer TEXT NOT NULL,
            confidence TEXT DEFAULT 'Red', deck_id INTEGER NOT NULL,
            subdeck_id INTEGER,
            FOREIGN KEY (deck_id) REFERENCES decks(deck_id) ON DELETE CASCADE,
            FOREIGN KEY (subdeck_id) REFERENCES subdecks(subdeck_id) ON DELETE SET NULL)""",
        #Creates Leaderboard table
        """CREATE TABLE IF NOT EXISTS leaderboard (
            leaderboard_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL, daily_score INTEGER DEFAULT 0,
            date TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
            UNIQUE(user_id, date))"""
    ]
    for sql in tables:
        run_query(sql)

# ========================= ALGORITHMS =========================

def merge_sort(items, key_func, reverse=False):
    #Creating the merge sort algorithm
    if len(items) <= 1:
        return items
    mid = len(items) // 2
    left = merge_sort(items[:mid], key_func, reverse)
    right = merge_sort(items[mid:], key_func, reverse)
    return merge(left, right, key_func, reverse)

def merge(left, right, key_func, reverse):
    #Merge two sorted lists into one sorted list
    result, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if (key_func(left[i]) >= key_func(right[j])) == reverse or \
           (key_func(left[i]) <= key_func(right[j])) != reverse:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    return result + left[i:] + right[j:]

def binary_search(sorted_cards, target):
    #Coding binary search algorithm
    low, high = 0, len(sorted_cards) - 1
    target = target.lower()
    while low <= high:
        mid = (low + high) // 2
        mid_val = sorted_cards[mid][1].lower()
        if mid_val == target:
            return mid
        elif mid_val < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1

def randomise_cards(cards):
    #Shuffle using randint
    shuffled = list(cards)
    for i in range(len(shuffled) - 1, 0, -1):
        j = random.randint(0, i)
        shuffled[i], shuffled[j] = shuffled[j], shuffled[i]
    return shuffled

# ========================= USER FUNCTIONS =========================

def register_user(username, password):
    #Register a new user account
    if len(password) < 7:
        messagebox.showerror("Error", "Password must be at least 7 characters.")
        return False
    if not username.strip():
        messagebox.showerror("Error", "Username cannot be empty.")
        return False
    try:
        run_query("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        messagebox.showinfo("Success", "Registration successful!")
        return True
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Username already exists.")
        return False

def login_user(username, password):
    #Authenticate user and return user_id or None
    result = run_query("SELECT user_id FROM users WHERE username = ? AND password = ?",
                       (username, password), fetchone=True)
    return result[0] if result else None

def update_username(user_id, new_username):
    #Update username if available
    if not new_username.strip():
        messagebox.showerror("Error", "Username cannot be empty.")
        return False
    existing = run_query("SELECT user_id FROM users WHERE username = ? AND user_id != ?",
                         (new_username, user_id), fetchone=True)
    if existing:
        messagebox.showerror("Error", "Username already taken.")
        return False
    run_query("UPDATE users SET username = ? WHERE user_id = ?", (new_username, user_id))
    return True

def update_password(user_id, current_pw, new_pw):
    #Update password after verifying current password
    if len(new_pw) < 7:
        messagebox.showerror("Error", "New password must be at least 7 characters.")
        return False
    result = run_query("SELECT user_id FROM users WHERE user_id = ? AND password = ?",
                       (user_id, current_pw), fetchone=True)
    if not result:
        messagebox.showerror("Error", "Current password is incorrect.")
        return False
    run_query("UPDATE users SET password = ? WHERE user_id = ?", (new_pw, user_id))
    return True

# ========================= DECK FUNCTIONS =========================

def create_deck(name, user_id):
    if not name.strip():
        messagebox.showerror("Error", "Deck name cannot be empty.")
        return False
    run_query("INSERT INTO decks (deck_name, user_id, last_used) VALUES (?, ?, ?)",
              (name, user_id, str(date.today())))
    return True

def get_user_decks(user_id):
    return run_query("SELECT * FROM decks WHERE user_id = ?", (user_id,), fetch=True)

def rename_deck(deck_id, new_name):
    if not new_name.strip():
        messagebox.showerror("Error", "Deck name cannot be empty.")
        return False
    run_query("UPDATE decks SET deck_name = ? WHERE deck_id = ?", (new_name, deck_id))
    return True

def delete_deck(deck_id):
    run_query("DELETE FROM decks WHERE deck_id = ?", (deck_id,))

def update_deck_last_used(deck_id):
    run_query("UPDATE decks SET last_used = ? WHERE deck_id = ?", (str(date.today()), deck_id))

# ========================= SUBDECK FUNCTIONS =========================

def create_subdeck(name, deck_id):
    if not name.strip():
        messagebox.showerror("Error", "Subdeck name cannot be empty.")
        return False
    run_query("INSERT INTO subdecks (subdeck_name, deck_id) VALUES (?, ?)", (name, deck_id))
    return True

def get_deck_subdecks(deck_id):
    return run_query("SELECT * FROM subdecks WHERE deck_id = ?", (deck_id,), fetch=True)

def rename_subdeck(subdeck_id, new_name):
    if not new_name.strip():
        messagebox.showerror("Error", "Subdeck name cannot be empty.")
        return False
    run_query("UPDATE subdecks SET subdeck_name = ? WHERE subdeck_id = ?", (new_name, subdeck_id))
    return True

def delete_subdeck(subdeck_id):
    run_query("DELETE FROM subdecks WHERE subdeck_id = ?", (subdeck_id,))

# ========================= CARD FUNCTIONS =========================

def create_card(question, answer, deck_id, subdeck_id=None):
    if not question.strip() or not answer.strip():
        messagebox.showerror("Error", "Question and answer cannot be empty.")
        return False
    run_query("INSERT INTO cards (question, answer, confidence, deck_id, subdeck_id) VALUES (?, ?, 'Red', ?, ?)",
              (question, answer, deck_id, subdeck_id))
    return True

def get_deck_cards(deck_id):
    return run_query("SELECT * FROM cards WHERE deck_id = ?", (deck_id,), fetch=True)

def get_subdeck_cards(subdeck_id):
    return run_query("SELECT * FROM cards WHERE subdeck_id = ?", (subdeck_id,), fetch=True)

def update_card(card_id, question, answer, subdeck_id=None):
    if not question.strip() or not answer.strip():
        messagebox.showerror("Error", "Question and answer cannot be empty.")
        return False
    run_query("UPDATE cards SET question = ?, answer = ?, subdeck_id = ? WHERE card_id = ?",
              (question, answer, subdeck_id, card_id))
    return True

def update_card_confidence(card_id, confidence):
    run_query("UPDATE cards SET confidence = ? WHERE card_id = ?", (confidence, card_id))

def delete_card(card_id):
    run_query("DELETE FROM cards WHERE card_id = ?", (card_id,))

# ========================= LEADERBOARD =========================

def increment_daily_score(user_id):
    today = str(date.today())
    run_query("UPDATE leaderboard SET daily_score = daily_score + 1 WHERE user_id = ? AND date = ?",
              (user_id, today))
    # If no rows updated, insert new record
    existing = run_query("SELECT * FROM leaderboard WHERE user_id = ? AND date = ?",
                         (user_id, today), fetchone=True)
    if not existing:
        run_query("INSERT INTO leaderboard (user_id, daily_score, date) VALUES (?, 1, ?)",
                  (user_id, today))

def get_leaderboard():
    today = str(date.today())
    results = run_query("""SELECT users.username, leaderboard.daily_score FROM leaderboard
                          JOIN users ON leaderboard.user_id = users.user_id WHERE date = ?""",
                        (today,), fetch=True)
    return merge_sort(results, lambda x: x[1], reverse=True)

# ========================= GUI CLASS =========================

class FlashcardApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Revision Buddy")
        self.root.geometry("800x600")
        self.root.configure(bg=BG_MAIN)
        self.user_id = self.username = None
        self.deck_id = self.deck_name = None
        self.subdeck_id = self.subdeck_name = None
        self.rev_cards = []
        self.card_idx = 0
        self.answer_shown = False
        create_database()
        self.show_login()

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def header(self, text, color=BG_HEADER):
        f = tk.Frame(self.root, bg=color, height=80)
        f.pack(fill=tk.X)
        f.pack_propagate(False)
        tk.Label(f, text=text, font=("Arial", 18, "bold"), bg=color, fg="white").pack(pady=25)

    def btn(self, parent, text, cmd, bg="#3182ce", **kw):
        return tk.Button(parent, text=text, command=cmd, font=("Arial", 11), bg=bg, fg="white", **kw)

    # -------------------- LOGIN --------------------
    def show_login(self):
        self.clear()
        f = tk.Frame(self.root, bg=BG_MAIN)
        f.pack(expand=True)
        tk.Label(f, text="Revision Buddy", font=("Arial", 24, "bold"), bg=BG_MAIN, fg=BG_HEADER).pack(pady=20)
        tk.Label(f, text="Welcome! Please log in or register.", font=("Arial", 12), bg=BG_MAIN).pack(pady=10)
        
        for lbl, show in [("Username:", ""), ("Password:", "*")]:
            row = tk.Frame(f, bg=BG_MAIN)
            row.pack(pady=5)
            tk.Label(row, text=lbl, font=("Arial", 12), bg=BG_MAIN, width=10, anchor="e").pack(side=tk.LEFT)
            e = tk.Entry(row, font=("Arial", 12), width=25, show=show if show else None)
            e.pack(side=tk.LEFT, padx=5)
            if lbl == "Username:":
                self.ent_user = e
            else:
                self.ent_pass = e
        
        tk.Label(f, text="(Password: min 7 characters)", font=("Arial", 10, "italic"), bg=BG_MAIN, fg="#718096").pack(pady=5)
        bf = tk.Frame(f, bg=BG_MAIN)
        bf.pack(pady=20)
        self.btn(bf, "Login", self.do_login, width=12).pack(side=tk.LEFT, padx=10)
        self.btn(bf, "Register", self.do_register, bg="#48bb78", width=12).pack(side=tk.LEFT, padx=10)

    def do_login(self):
        uid = login_user(self.ent_user.get(), self.ent_pass.get())
        if uid:
            self.user_id, self.username = uid, self.ent_user.get()
            messagebox.showinfo("Success", f"Welcome back, {self.username}!")
            self.show_menu()
        else:
            messagebox.showerror("Error", "Invalid username or password.")

    def do_register(self):
        if register_user(self.ent_user.get(), self.ent_pass.get()):
            self.ent_user.delete(0, tk.END)
            self.ent_pass.delete(0, tk.END)

    # -------------------- MAIN MENU --------------------
    def show_menu(self):
        self.clear()
        self.header(f"Welcome, {self.username}!")
        f = tk.Frame(self.root, bg=BG_MAIN)
        f.pack(expand=True, fill=tk.BOTH, padx=50, pady=30)
        tk.Label(f, text="Main Menu", font=("Arial", 20, "bold"), bg=BG_MAIN).pack(pady=20)
        btns = [("My Decks", "#4299e1", self.show_decks),
                ("Leaderboard", "#ed8936", self.show_leaderboard),
                ("Settings", "#9f7aea", self.show_settings),
                ("Logout", "#e53e3e", self.logout)]
        for txt, bg, cmd in btns:
            self.btn(f, txt, cmd, bg=bg, width=25, height=2).pack(pady=10)

    def logout(self):
        self.user_id = self.username = self.deck_id = self.deck_name = None
        self.show_login()

    # -------------------- SETTINGS --------------------
    def show_settings(self):
        self.clear()
        self.header("Settings", "#9f7aea")
        f = tk.Frame(self.root, bg=BG_MAIN)
        f.pack(expand=True, fill=tk.BOTH, padx=50, pady=30)
        tk.Label(f, text=f"Current Username: {self.username}", font=("Arial", 14), bg=BG_MAIN).pack(pady=10)
        
        # Username section
        uf = tk.LabelFrame(f, text="Change Username", font=("Arial", 12, "bold"), bg=BG_MAIN, padx=20, pady=15)
        uf.pack(fill=tk.X, pady=15)
        row = tk.Frame(uf, bg=BG_MAIN)
        row.pack()
        tk.Label(row, text="New Username:", font=("Arial", 11), bg=BG_MAIN, width=15, anchor="e").pack(side=tk.LEFT)
        self.new_user_ent = tk.Entry(row, font=("Arial", 11), width=25)
        self.new_user_ent.pack(side=tk.LEFT, padx=5)
        self.btn(row, "Update", self.change_username, bg="#48bb78").pack(side=tk.LEFT, padx=10)
        
        # Password section
        pf = tk.LabelFrame(f, text="Change Password", font=("Arial", 12, "bold"), bg=BG_MAIN, padx=20, pady=15)
        pf.pack(fill=tk.X, pady=15)
        self.pw_entries = []
        for lbl in ["Current Password:", "New Password:", "Confirm Password:"]:
            row = tk.Frame(pf, bg=BG_MAIN)
            row.pack(pady=5)
            tk.Label(row, text=lbl, font=("Arial", 11), bg=BG_MAIN, width=15, anchor="e").pack(side=tk.LEFT)
            e = tk.Entry(row, font=("Arial", 11), width=25, show="*")
            e.pack(side=tk.LEFT, padx=5)
            self.pw_entries.append(e)
        tk.Label(pf, text="(Min 7 characters)", font=("Arial", 10, "italic"), bg=BG_MAIN, fg="#718096").pack(pady=5)
        self.btn(pf, "Update Password", self.change_password, bg="#48bb78").pack(pady=10)
        self.btn(f, "Back to Menu", self.show_menu, bg="#718096").pack(pady=20)

    def change_username(self):
        new = self.new_user_ent.get().strip()
        if not new:
            messagebox.showerror("Error", "Please enter a new username.")
        elif new == self.username:
            messagebox.showinfo("Info", "This is already your username.")
        elif update_username(self.user_id, new):
            self.username = new
            messagebox.showinfo("Success", f"Username changed to '{new}'!")
            self.show_settings()

    def change_password(self):
        cur, new, conf = [e.get() for e in self.pw_entries]
        if not all([cur, new, conf]):
            messagebox.showerror("Error", "Please fill all fields.")
        elif new != conf:
            messagebox.showerror("Error", "Passwords do not match.")
        elif update_password(self.user_id, cur, new):
            messagebox.showinfo("Success", "Password changed!")
            for e in self.pw_entries:
                e.delete(0, tk.END)

    # -------------------- DECK MANAGEMENT --------------------
    def show_decks(self):
        self.clear()
        self.header("My Decks")
        f = tk.Frame(self.root, bg=BG_MAIN)
        f.pack(expand=True, fill=tk.BOTH, padx=30, pady=20)
        
        af = tk.Frame(f, bg=BG_MAIN)
        af.pack(fill=tk.X, pady=10)
        self.btn(af, "Create Deck", self.create_deck_dialog, bg="#48bb78").pack(side=tk.LEFT)
        
        sf = tk.Frame(af, bg=BG_MAIN)
        sf.pack(side=tk.RIGHT)
        tk.Label(sf, text="Sort:", font=("Arial", 11), bg=BG_MAIN).pack(side=tk.LEFT, padx=5)
        self.sort_var = tk.StringVar(value="alpha")
        for txt, val in [("A-Z", "alpha"), ("Z-A", "rev"), ("Recent", "recent")]:
            tk.Radiobutton(sf, text=txt, variable=self.sort_var, value=val, bg=BG_MAIN,
                          command=self.refresh_decks).pack(side=tk.LEFT, padx=3)
        
        lf = tk.Frame(f, bg=BG_MAIN)
        lf.pack(fill=tk.BOTH, expand=True, pady=10)
        sb = tk.Scrollbar(lf)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.deck_lb = tk.Listbox(lf, font=("Arial", 12), height=12, yscrollcommand=sb.set, bg="white", selectbackground="#4299e1")
        self.deck_lb.pack(fill=tk.BOTH, expand=True)
        sb.config(command=self.deck_lb.yview)
        self.deck_data = []
        self.refresh_decks()
        
        bf = tk.Frame(f, bg=BG_MAIN)
        bf.pack(fill=tk.X, pady=10)
        for txt, bg, cmd in [("Open", "#4299e1", self.open_deck), ("Rename", "#ed8936", self.rename_deck_dialog),
                             ("Delete", "#e53e3e", self.delete_deck_dialog)]:
            self.btn(bf, txt, cmd, bg=bg, width=12).pack(side=tk.LEFT, padx=5)
        self.btn(f, "Back to Menu", self.show_menu, bg="#718096").pack(pady=10)

    def refresh_decks(self):
        self.deck_lb.delete(0, tk.END)
        decks = get_user_decks(self.user_id)
        opt = self.sort_var.get()
        if opt == "alpha":
            decks = merge_sort(decks, lambda d: d[1].lower(), False)
        elif opt == "rev":
            decks = merge_sort(decks, lambda d: d[1].lower(), True)
        else:
            decks = merge_sort(decks, lambda d: d[3] or "0000-00-00", True)
        self.deck_data = decks
        for d in decks:
            cards = len(get_deck_cards(d[0]))
            subs = len(get_deck_subdecks(d[0]))
            txt = f"{d[1]} ({cards} cards" + (f", {subs} subdecks)" if subs else ")")
            self.deck_lb.insert(tk.END, txt)

    def get_sel_deck(self):
        sel = self.deck_lb.curselection()
        if not sel:
            messagebox.showwarning("Warning", "Select a deck first.")
            return None
        return self.deck_data[sel[0]]

    def create_deck_dialog(self):
        name = simpledialog.askstring("Create Deck", "Enter deck name:")
        if name and create_deck(name, self.user_id):
            messagebox.showinfo("Success", f"Deck '{name}' created!")
            self.refresh_decks()

    def open_deck(self):
        d = self.get_sel_deck()
        if d:
            self.deck_id, self.deck_name = d[0], d[1]
            self.subdeck_id = self.subdeck_name = None
            self.show_cards()

    def rename_deck_dialog(self):
        d = self.get_sel_deck()
        if d:
            new = simpledialog.askstring("Rename", f"New name for '{d[1]}':")
            if new and rename_deck(d[0], new):
                messagebox.showinfo("Success", "Deck renamed!")
                self.refresh_decks()

    def delete_deck_dialog(self):
        d = self.get_sel_deck()
        if d and messagebox.askyesno("Confirm", f"Delete '{d[1]}' and all its cards?"):
            delete_deck(d[0])
            messagebox.showinfo("Success", "Deck deleted!")
            self.refresh_decks()

    # -------------------- CARD EDITOR --------------------
    def show_cards(self):
        self.clear()
        self.header(f"Deck: {self.deck_name}")
        f = tk.Frame(self.root, bg=BG_MAIN)
        f.pack(expand=True, fill=tk.BOTH, padx=30, pady=20)
        
        af = tk.Frame(f, bg=BG_MAIN)
        af.pack(fill=tk.X, pady=10)
        for txt, bg, cmd in [("Add Card", "#48bb78", self.add_card_dialog),
                             ("Subdecks", "#9f7aea", self.show_subdecks),
                             ("Search", "#667eea", self.search_card)]:
            self.btn(af, txt, cmd, bg=bg).pack(side=tk.LEFT, padx=5)
        self.btn(af, "Revise", self.revision_options, bg="#3182ce").pack(side=tk.RIGHT, padx=5)
        
        lf = tk.Frame(f, bg=BG_MAIN)
        lf.pack(fill=tk.BOTH, expand=True, pady=10)
        cols = ("Question", "Answer", "Confidence", "Subdeck")
        self.card_tree = ttk.Treeview(lf, columns=cols, show="headings", height=10)
        for c in cols:
            self.card_tree.heading(c, text=c)
        self.card_tree.column("Question", width=200)
        self.card_tree.column("Answer", width=200)
        self.card_tree.column("Confidence", width=80, anchor="center")
        self.card_tree.column("Subdeck", width=100, anchor="center")
        sb = ttk.Scrollbar(lf, orient="vertical", command=self.card_tree.yview)
        self.card_tree.configure(yscrollcommand=sb.set)
        self.card_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.card_data = []
        self.refresh_cards()
        
        bf = tk.Frame(f, bg=BG_MAIN)
        bf.pack(fill=tk.X, pady=10)
        self.btn(bf, "Edit", self.edit_card_dialog, bg="#ed8936", width=12).pack(side=tk.LEFT, padx=5)
        self.btn(bf, "Delete", self.delete_card_dialog, bg="#e53e3e", width=12).pack(side=tk.LEFT, padx=5)
        self.btn(f, "Back to Decks", self.show_decks, bg="#718096").pack(pady=10)

    def refresh_cards(self):
        for i in self.card_tree.get_children():
            self.card_tree.delete(i)
        self.card_data = get_deck_cards(self.deck_id)
        subs = {s[0]: s[1] for s in get_deck_subdecks(self.deck_id)}
        for c in self.card_data:
            q = c[1][:35] + "..." if len(c[1]) > 35 else c[1]
            a = c[2][:35] + "..." if len(c[2]) > 35 else c[2]
            conf = {"Red": "", "Yellow": "", "Green": ""}.get(c[3], "") + " " + c[3]
            sub = subs.get(c[5], "”") if c[5] else ""
            self.card_tree.insert("", tk.END, values=(q, a, conf, sub))

    def get_sel_card(self):
        sel = self.card_tree.selection()
        if not sel:
            messagebox.showwarning("Warning", "Select a card first.")
            return None
        return self.card_data[self.card_tree.index(sel[0])]

    def card_dialog(self, card=None):
        dlg = tk.Toplevel(self.root)
        dlg.title("Edit Card" if card else "Add Card")
        dlg.geometry("450x400")
        dlg.configure(bg=BG_MAIN)
        dlg.grab_set()
        
        tk.Label(dlg, text="Question:", font=("Arial", 12), bg=BG_MAIN).pack(pady=(20, 5))
        q_txt = tk.Text(dlg, font=("Arial", 11), height=4, width=45)
        q_txt.pack(padx=20)
        if card:
            q_txt.insert("1.0", card[1])
        
        tk.Label(dlg, text="Answer:", font=("Arial", 12), bg=BG_MAIN).pack(pady=(15, 5))
        a_txt = tk.Text(dlg, font=("Arial", 11), height=4, width=45)
        a_txt.pack(padx=20)
        if card:
            a_txt.insert("1.0", card[2])
        
        tk.Label(dlg, text="Subdeck:", font=("Arial", 12), bg=BG_MAIN).pack(pady=(15, 5))
        subs = get_deck_subdecks(self.deck_id)
        opts = ["None"] + [s[1] for s in subs]
        ids = [None] + [s[0] for s in subs]
        sub_var = tk.StringVar(value="None")
        if card and card[5]:
            for s in subs:
                if s[0] == card[5]:
                    sub_var.set(s[1])
        ttk.Combobox(dlg, textvariable=sub_var, values=opts, state="readonly", width=42).pack(padx=20)
        
        def save():
            q, a = q_txt.get("1.0", tk.END).strip(), a_txt.get("1.0", tk.END).strip()
            sid = ids[opts.index(sub_var.get())]
            if card:
                if update_card(card[0], q, a, sid):
                    dlg.destroy()
                    self.refresh_cards()
            else:
                if create_card(q, a, self.deck_id, sid):
                    dlg.destroy()
                    self.refresh_cards()
        
        self.btn(dlg, "Save", save, bg="#48bb78").pack(pady=20)

    def add_card_dialog(self):
        self.card_dialog()

    def edit_card_dialog(self):
        c = self.get_sel_card()
        if c:
            self.card_dialog(c)

    def delete_card_dialog(self):
        c = self.get_sel_card()
        if c and messagebox.askyesno("Confirm", "Delete this card?"):
            delete_card(c[0])
            self.refresh_cards()

    def search_card(self):
        cards = get_deck_cards(self.deck_id)
        if not cards:
            messagebox.showinfo("Info", "No cards in this deck.")
            return
        term = simpledialog.askstring("Search", "Enter question to search:")
        if not term:
            return
        sorted_cards = merge_sort(cards, lambda c: c[1].lower(), False)
        idx = binary_search(sorted_cards, term)
        if idx != -1:
            c = sorted_cards[idx]
            messagebox.showinfo("Found!", f"Q: {c[1]}\n\nA: {c[2]}\n\nConfidence: {c[3]}")
        else:
            messagebox.showinfo("Not Found", f"No exact match for '{term}'.")

    # -------------------- SUBDECKS --------------------
    def show_subdecks(self):
        dlg = tk.Toplevel(self.root)
        dlg.title(f"Subdecks - {self.deck_name}")
        dlg.geometry("500x400")
        dlg.configure(bg=BG_MAIN)
        dlg.grab_set()
        
        tk.Label(dlg, text="Subdecks", font=("Arial", 16, "bold"), bg=BG_MAIN).pack(pady=15)
        af = tk.Frame(dlg, bg=BG_MAIN)
        af.pack(fill=tk.X, padx=20, pady=10)
        name_ent = tk.Entry(af, font=("Arial", 11), width=30)
        name_ent.pack(side=tk.LEFT, padx=5)
        
        def add():
            if create_subdeck(name_ent.get().strip(), self.deck_id):
                messagebox.showinfo("Success", "Subdeck created!")
                name_ent.delete(0, tk.END)
                refresh()
        
        self.btn(af, "Add", add, bg="#48bb78").pack(side=tk.LEFT, padx=5)
        
        lf = tk.Frame(dlg, bg=BG_MAIN)
        lf.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        sb = tk.Scrollbar(lf)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        lb = tk.Listbox(lf, font=("Arial", 12), height=10, yscrollcommand=sb.set, bg="white", selectbackground="#9f7aea")
        lb.pack(fill=tk.BOTH, expand=True)
        sb.config(command=lb.yview)
        sub_data = []
        
        def refresh():
            nonlocal sub_data
            lb.delete(0, tk.END)
            sub_data = get_deck_subdecks(self.deck_id)
            for s in sub_data:
                lb.insert(tk.END, f"{s[1]} ({len(get_subdeck_cards(s[0]))} cards)")
        refresh()
        
        bf = tk.Frame(dlg, bg=BG_MAIN)
        bf.pack(fill=tk.X, padx=20, pady=10)
        
        def rename():
            sel = lb.curselection()
            if not sel:
                messagebox.showwarning("Warning", "Select a subdeck.")
                return
            s = sub_data[sel[0]]
            new = simpledialog.askstring("Rename", f"New name for '{s[1]}':")
            if new and rename_subdeck(s[0], new):
                messagebox.showinfo("Success", "Renamed!")
                refresh()
        
        def delete():
            sel = lb.curselection()
            if not sel:
                messagebox.showwarning("Warning", "Select a subdeck.")
                return
            s = sub_data[sel[0]]
            if messagebox.askyesno("Confirm", f"Delete '{s[1]}'?"):
                delete_subdeck(s[0])
                messagebox.showinfo("Success", "Deleted!")
                refresh()
        
        self.btn(bf, "Rename", rename, bg="#ed8936", width=10).pack(side=tk.LEFT, padx=5)
        self.btn(bf, "Delete", delete, bg="#e53e3e", width=10).pack(side=tk.LEFT, padx=5)
        self.btn(dlg, "Close", lambda: [dlg.destroy(), self.refresh_cards()], bg="#718096").pack(pady=15)

    # -------------------- REVISION --------------------
    def revision_options(self):
        cards = get_deck_cards(self.deck_id)
        subs = get_deck_subdecks(self.deck_id)
        if not cards:
            messagebox.showwarning("Warning", "No cards to revise!")
            return
        if not subs:
            self.subdeck_id = self.subdeck_name = None
            self.start_revision()
            return
        
        dlg = tk.Toplevel(self.root)
        dlg.title("Choose Revision")
        dlg.geometry("400x350")
        dlg.configure(bg=BG_MAIN)
        dlg.grab_set()
        
        tk.Label(dlg, text="What to revise?", font=("Arial", 14, "bold"), bg=BG_MAIN).pack(pady=20)
        
        def start_all():
            self.subdeck_id = self.subdeck_name = None
            dlg.destroy()
            self.start_revision()
        
        self.btn(dlg, f"Entire Deck ({len(cards)} cards)", start_all, width=30, height=2).pack(pady=10)
        tk.Label(dlg, text="Or choose a subdeck:", font=("Arial", 12), bg=BG_MAIN).pack(pady=15)
        
        for s in subs:
            sc = get_subdeck_cards(s[0])
            if sc:
                def start_sub(sid=s[0], sname=s[1]):
                    self.subdeck_id, self.subdeck_name = sid, sname
                    dlg.destroy()
                    self.start_revision()
                self.btn(dlg, f" {s[1]} ({len(sc)} cards)", start_sub, bg="#9f7aea", width=30).pack(pady=5)
        
        self.btn(dlg, "Cancel", dlg.destroy, bg="#718096").pack(pady=15)

    def start_revision(self):
        cards = get_subdeck_cards(self.subdeck_id) if self.subdeck_id else get_deck_cards(self.deck_id)
        if not cards:
            messagebox.showwarning("Warning", "No cards!")
            return
        update_deck_last_used(self.deck_id)
        self.rev_cards = randomise_cards(cards)
        self.card_idx = 0
        self.answer_shown = False
        self.show_revision()

    def show_revision(self):
        self.clear()
        if self.card_idx >= len(self.rev_cards):
            self.show_complete()
            return
        
        c = self.rev_cards[self.card_idx]
        title = f"Revising: {self.subdeck_name or self.deck_name} - Card {self.card_idx + 1}/{len(self.rev_cards)}"
        self.header(title)
        
        f = tk.Frame(self.root, bg=BG_MAIN)
        f.pack(expand=True, fill=tk.BOTH, padx=50, pady=30)
        
        qf = tk.Frame(f, bg="white", bd=2, relief="raised")
        qf.pack(fill=tk.X, pady=20, ipady=20)
        tk.Label(qf, text="QUESTION", font=("Arial", 10, "bold"), bg="white", fg="#718096").pack(pady=(15, 5))
        tk.Label(qf, text=c[1], font=("Arial", 16), bg="white", wraplength=600).pack(pady=10)
        
        if self.answer_shown:
            af = tk.Frame(f, bg="#e6fffa", bd=2, relief="raised")
            af.pack(fill=tk.X, pady=10, ipady=20)
            tk.Label(af, text="ANSWER", font=("Arial", 10, "bold"), bg="#e6fffa", fg="#234e52").pack(pady=(15, 5))
            tk.Label(af, text=c[2], font=("Arial", 16), bg="#e6fffa", fg="#234e52", wraplength=600).pack(pady=10)
            
            tk.Label(f, text="How confident?", font=("Arial", 14, "bold"), bg=BG_MAIN).pack(pady=20)
            cf = tk.Frame(f, bg=BG_MAIN)
            cf.pack()
            for txt, color, fg, conf in [("Low", "#fc8181", "white", "Red"),
                                          ("Medium", "#f6e05e", "#744210", "Yellow"),
                                          ("High", "#68d391", "white", "Green")]:
                tk.Button(cf, text=txt, font=("Arial", 12, "bold"), bg=color, fg=fg, width=10, height=2,
                         command=lambda co=conf: self.submit_conf(c[0], co)).pack(side=tk.LEFT, padx=10)
        else:
            self.btn(f, "Reveal Answer", self.reveal, width=20, height=2).pack(pady=30)
        
        self.btn(f, "Exit", self.show_cards, bg="#e53e3e").pack(pady=20)

    def reveal(self):
        self.answer_shown = True
        self.show_revision()

    def submit_conf(self, card_id, conf):
        update_card_confidence(card_id, conf)
        increment_daily_score(self.user_id)
        self.card_idx += 1
        self.answer_shown = False
        self.show_revision()

    def show_complete(self):
        self.clear()
        f = tk.Frame(self.root, bg=BG_MAIN)
        f.pack(expand=True)
        tk.Label(f, text="", font=("Arial", 64), bg=BG_MAIN).pack(pady=20)
        tk.Label(f, text="Revision Complete!", font=("Arial", 24, "bold"), bg=BG_MAIN).pack(pady=10)
        tk.Label(f, text=f"Reviewed {len(self.rev_cards)} cards.", font=("Arial", 14), bg=BG_MAIN, fg="#4a5568").pack(pady=10)
        tk.Label(f, text=f"+{len(self.rev_cards)} points!", font=("Arial", 12), bg=BG_MAIN, fg="#48bb78").pack(pady=5)
        bf = tk.Frame(f, bg=BG_MAIN)
        bf.pack(pady=30)
        self.btn(bf, "Back to Deck", self.show_cards, width=15, height=2).pack(side=tk.LEFT, padx=10)
        self.btn(bf, "Revise Again", self.start_revision, bg="#48bb78", width=15, height=2).pack(side=tk.LEFT, padx=10)

    # -------------------- LEADERBOARD --------------------
    def show_leaderboard(self):
        self.clear()
        self.header("Today's Leaderboard", "#ed8936")
        f = tk.Frame(self.root, bg=BG_MAIN)
        f.pack(expand=True, fill=tk.BOTH, padx=50, pady=30)
        tk.Label(f, text=f"Date: {date.today().strftime('%d %B %Y')}", font=("Arial", 12), bg=BG_MAIN, fg="#718096").pack(pady=10)
        
        data = get_leaderboard()
        if not data:
            tk.Label(f, text="No scores today.\nStart revising!", font=("Arial", 14), bg=BG_MAIN).pack(pady=50)
        else:
            for rank, (user, score) in enumerate(data, 1):
                medal = {1: "", 2: "ˆ", 3: ""}.get(rank, f"#{rank}")
                bg = {1: "#faf089", 2: "#e2e8f0", 3: "#fbd38d"}.get(rank, "white")
                fg = "#3182ce" if user == self.username else "#2d3748"
                weight = "bold" if user == self.username else "normal"
                row = tk.Frame(f, bg=bg, bd=1, relief="solid")
                row.pack(fill=tk.X, pady=2, padx=20)
                tk.Label(row, text=medal, font=("Arial", 14), bg=bg, width=5).pack(side=tk.LEFT, padx=10, pady=8)
                tk.Label(row, text=user, font=("Arial", 14, weight), bg=bg, fg=fg, width=20, anchor="w").pack(side=tk.LEFT, padx=10)
                tk.Label(row, text=f"{score} cards", font=("Arial", 14), bg=bg, fg="#718096", width=15, anchor="e").pack(side=tk.RIGHT, padx=10)
        
        self.btn(f, "Back to Menu", self.show_menu, bg="#718096").pack(pady=30)

# ========================= MAIN =========================

if __name__ == "__main__":
    root = tk.Tk()
    FlashcardApp(root)
    root.mainloop()
