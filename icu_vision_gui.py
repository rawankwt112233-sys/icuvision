# ICU Vision - desktop GUI version
# Same KNN model as the web app, but with a normal window (tkinter).
# Run it with:  python icu_vision_gui.py
# It needs knn_model.pkl, scaler.pkl and recommendations.py in the same folder.

import csv
import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

import joblib
import pandas as pd

from recommendations import RECOMMENDATIONS

# ---------- colors (medical theme) ----------
TEAL = "#0e7490"
DARK_TEAL = "#155e75"
LIGHT_BG = "#f0f9fa"
WHITE = "#ffffff"
TEXT = "#1e293b"

RESULT_COLORS = {
    "Normal": "#16a34a",
    "Warning": "#d97706",
    "Emergency": "#dc2626",
}

LOG_FILE = "records.csv"

# ---------- load model and scaler ----------
model = joblib.load("knn_model.pkl")
scaler = joblib.load("scaler.pkl")

# (label, key, min, max, default)
FIELDS = [
    ("SpO2 (%)", "spo2", 50, 100, 96),
    ("Respiratory rate (/min)", "resp_rate", 0, 60, 16),
    ("Heart rate (/min)", "heart_rate", 20, 220, 80),
    ("Systolic BP (mmHg)", "systolic_bp", 40, 260, 120),
    ("Temperature (C)", "temp", 30, 43, 37),
]


class ICUVision:
    def __init__(self, root):
        self.root = root
        root.title("ICU Vision")
        root.geometry("900x680")
        root.configure(bg=LIGHT_BG)

        self.entries = {}
        self.make_style()
        self.make_header()

        # two tabs: new patient and log
        tabs = ttk.Notebook(root)
        tabs.pack(fill="both", expand=True, padx=15, pady=15)

        self.tab_patient = tk.Frame(tabs, bg=LIGHT_BG)
        self.tab_log = tk.Frame(tabs, bg=LIGHT_BG)
        tabs.add(self.tab_patient, text="  New patient  ")
        tabs.add(self.tab_log, text="  Log  ")

        self.make_patient_tab()
        self.make_log_tab()
        self.load_log()

    def make_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook", background=LIGHT_BG, borderwidth=0)
        style.configure("TNotebook.Tab", padding=(10, 6), font=("Segoe UI", 10, "bold"))
        style.configure("Treeview", rowheight=24, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                        background=TEAL, foreground=WHITE)

    def make_header(self):
        header = tk.Frame(self.root, bg=TEAL, height=70)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="ICU Vision", bg=TEAL, fg=WHITE,
                 font=("Segoe UI", 24, "bold")).pack(side="left", padx=20)
        tk.Label(header, text="Respiratory care triage", bg=TEAL, fg="#cffafe",
                 font=("Segoe UI", 11)).pack(side="left", pady=(10, 0))

    def make_patient_tab(self):
        form = tk.Frame(self.tab_patient, bg=WHITE, padx=20, pady=15)
        form.pack(fill="x", padx=10, pady=10)

        # patient code
        tk.Label(form, text="Patient code (fake ID only)", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 10)).grid(row=0, column=0, sticky="w")
        self.patient_entry = tk.Entry(form, font=("Segoe UI", 11), width=22)
        self.patient_entry.grid(row=1, column=0, sticky="w", pady=(0, 10))

        # the 5 vital signs, 3 per row
        for i, (label, key, lo, hi, default) in enumerate(FIELDS):
            row = 2 + (i // 3) * 2
            col = i % 3
            tk.Label(form, text=label, bg=WHITE, fg=TEXT,
                     font=("Segoe UI", 10)).grid(row=row, column=col, sticky="w", padx=(0, 25))
            entry = tk.Entry(form, font=("Segoe UI", 11), width=14)
            entry.insert(0, str(default))
            entry.grid(row=row + 1, column=col, sticky="w", padx=(0, 25), pady=(0, 10))
            self.entries[key] = entry

        tk.Button(form, text="Classify", command=self.classify, bg=TEAL, fg=WHITE,
                  activebackground=DARK_TEAL, activeforeground=WHITE,
                  font=("Segoe UI", 12, "bold"), relief="flat",
                  padx=25, pady=6, cursor="hand2").grid(row=6, column=0, sticky="w", pady=(5, 0))

        # result box
        self.result_label = tk.Label(self.tab_patient, text="", bg=LIGHT_BG, fg=WHITE,
                                     font=("Segoe UI", 22, "bold"), pady=10)
        self.result_label.pack(fill="x", padx=10, pady=(5, 5))

        # recommendations text
        self.rec_text = tk.Text(self.tab_patient, height=11, font=("Segoe UI", 10),
                                bg=WHITE, fg=TEXT, relief="flat", padx=15, pady=10,
                                state="disabled")
        self.rec_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.rec_text.tag_configure("title", font=("Segoe UI", 10, "bold"), foreground=DARK_TEAL)

    def make_log_tab(self):
        cols = ("time", "patient", "spo2", "resp_rate", "heart_rate",
                "systolic_bp", "temp", "result")
        self.tree = ttk.Treeview(self.tab_log, columns=cols, show="headings")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=95, anchor="center")
        self.tree.column("time", width=140)
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

    def get_values(self):
        # read the boxes and check the ranges
        values = {}
        for label, key, lo, hi, default in FIELDS:
            text = self.entries[key].get().strip()
            try:
                num = float(text)
            except ValueError:
                messagebox.showerror("Wrong value", label + " must be a number")
                return None
            if num < lo or num > hi:
                messagebox.showerror("Wrong value", f"{label} must be between {lo} and {hi}")
                return None
            values[key] = num
        return values

    def classify(self):
        values = self.get_values()
        if values is None:
            return

        x = pd.DataFrame([values])
        result = model.predict(scaler.transform(x))[0]

        # show the result
        self.result_label.config(text=result.upper(), bg=RESULT_COLORS[result])

        # show the recommendations
        rec = RECOMMENDATIONS[result]
        self.rec_text.config(state="normal")
        self.rec_text.delete("1.0", "end")
        for section in ["actions", "nutrition", "treatment", "devices"]:
            self.rec_text.insert("end", section.capitalize() + "\n", "title")
            for item in rec[section]:
                self.rec_text.insert("end", "   - " + item + "\n")
            self.rec_text.insert("end", "\n")
        self.rec_text.config(state="disabled")

        self.save_record(values, result)

    def save_record(self, values, result):
        row = [datetime.now().strftime("%Y-%m-%d %H:%M"),
               self.patient_entry.get().strip(),
               values["spo2"], values["resp_rate"], values["heart_rate"],
               values["systolic_bp"], values["temp"], result]

        with open(LOG_FILE, "a", newline="") as f:
            csv.writer(f).writerow(row)

        # newest on top
        self.tree.insert("", 0, values=row)

    def load_log(self):
        if not os.path.exists(LOG_FILE):
            return
        with open(LOG_FILE, newline="") as f:
            for row in csv.reader(f):
                self.tree.insert("", 0, values=row)


if __name__ == "__main__":
    root = tk.Tk()
    ICUVision(root)
    root.mainloop()
