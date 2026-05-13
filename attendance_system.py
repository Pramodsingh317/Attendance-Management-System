
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
from datetime import date

# ─────────────────────────────────────────────────────
#  SECTION 1 — LINKED LIST DATA STRUCTURE
# ─────────────────────────────────────────────────────

class StudentNode:
    """
    One node of the singly linked list.
    Each student IS a node.
    """
    def __init__(self, name, roll, branch):
        self.name       = name
        self.roll       = roll          # unique identifier
        self.branch     = branch
        self.attendance = {}            # { "YYYY-MM-DD": "Present"/"Absent" }
        self.next       = None          # pointer to next node


class StudentLinkedList:
    """
    Singly Linked List of StudentNode objects.
    HEAD --> Node1 --> Node2 --> ... --> None
    """

    def __init__(self):
        self.head = None
        self.size = 0

    # ── Insert at tail  O(n) ──────────────────────────
    def append(self, name, roll, branch):
        new_node = StudentNode(name, roll, branch)
        if self.head is None:
            self.head = new_node          # first node becomes HEAD
        else:
            cur = self.head
            while cur.next is not None:   # traverse to tail
                cur = cur.next
            cur.next = new_node           # link tail → new node
        self.size += 1
        return new_node

    # ── Remove by roll number  O(n) ───────────────────
    def remove(self, roll):
        if self.head is None:
            return False

        # Special case: removing HEAD
        if self.head.roll == roll:
            self.head = self.head.next    # HEAD moves forward
            self.size -= 1
            return True

        # General case: find predecessor
        prev = self.head
        cur  = self.head.next
        while cur is not None:
            if cur.roll == roll:
                prev.next = cur.next      # skip over removed node
                self.size -= 1
                return True
            prev = cur
            cur  = cur.next
        return False                       # not found

    # ── Search by roll number  O(n) ───────────────────
    def find(self, roll):
        cur = self.head
        while cur is not None:
            if cur.roll == roll:
                return cur
            cur = cur.next
        return None

    # ── Return all nodes as a Python list  O(n) ───────
    def to_list(self):
        result = []
        cur = self.head
        while cur is not None:
            result.append(cur)
            cur = cur.next
        return result

    # ── Check if roll already exists ──────────────────
    def roll_exists(self, roll):
        return self.find(roll) is not None

    # ── Build a text picture of the list ──────────────
    def visualize(self):
        nodes = self.to_list()
        if not nodes:
            return "HEAD → NULL"
        parts = ["HEAD"]
        for n in nodes:
            parts.append(f"[{n.roll}:{n.name}]")
        parts.append("NULL")
        return " → ".join(parts)


# ─────────────────────────────────────────────────────
#  SECTION 2 — FILE PERSISTENCE  (JSON)
# ─────────────────────────────────────────────────────

DATA_FILE = os.path.join(os.path.dirname(__file__), "students_data.json")

def save_to_file(linked_list):
    """Serialize entire linked list to JSON."""
    data = []
    for node in linked_list.to_list():
        data.append({
            "name":       node.name,
            "roll":       node.roll,
            "branch":     node.branch,
            "attendance": node.attendance
        })
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def load_from_file(linked_list):
    """Load JSON file back into the linked list."""
    if not os.path.exists(DATA_FILE):
        return
    with open(DATA_FILE, "r") as f:
        data = json.load(f)
    for item in data:
        node = linked_list.append(item["name"], item["roll"], item["branch"])
        node.attendance = item.get("attendance", {})


# ─────────────────────────────────────────────────────
#  SECTION 3 — GUI APPLICATION
# ─────────────────────────────────────────────────────

# ── Colour palette ────────────────────────────────────
BG        = "#0f172a"   # dark navy background
CARD      = "#1e293b"   # card / panel background
ACCENT    = "#6366f1"   # indigo accent
ACCENT2   = "#818cf8"
SUCCESS   = "#22c55e"
DANGER    = "#ef4444"
WARNING   = "#f59e0b"
TEXT      = "#f1f5f9"
SUBTEXT   = "#94a3b8"
BORDER    = "#334155"
WHITE     = "#ffffff"

FONT_H1   = ("Segoe UI", 18, "bold")
FONT_H2   = ("Segoe UI", 13, "bold")
FONT_BODY = ("Segoe UI", 11)
FONT_MONO = ("Courier New", 10)
FONT_SM   = ("Segoe UI", 9)


class AttendanceApp:
    def __init__(self, root):
        self.root  = root
        self.ll    = StudentLinkedList()
        self.today = str(date.today())

        load_from_file(self.ll)

        self._setup_window()
        self._build_sidebar()
        self._build_content_area()
        self._show_page("dashboard")

    # ── Window setup ─────────────────────────────────
    def _setup_window(self):
        self.root.title("Student Attendance System — Linked List")
        self.root.geometry("1000x650")
        self.root.configure(bg=BG)
        self.root.resizable(True, True)

    # ── Sidebar navigation ───────────────────────────
    def _build_sidebar(self):
        self.sidebar = tk.Frame(self.root, bg=CARD, width=210)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        # Logo
        tk.Label(self.sidebar, text="🎓 AttendSys",
                 bg=CARD, fg=ACCENT2,
                 font=("Segoe UI", 14, "bold"),
                 pady=20).pack(fill=tk.X)

        tk.Frame(self.sidebar, bg=BORDER, height=1).pack(fill=tk.X, padx=15)

        # Nav buttons
        nav_items = [
            ("📊", "Dashboard",      "dashboard"),
            ("➕", "Add Student",    "add"),
            ("🗑️", "Remove Student", "remove"),
            ("✅", "Mark Attendance","mark"),
            ("📋", "Daily Report",   "report"),
            ("👤", "Student Detail", "detail"),
            ("🔗", "Linked List View","llview"),
        ]

        self.nav_buttons = {}
        for icon, label, page in nav_items:
            btn = tk.Button(
                self.sidebar,
                text=f"  {icon}  {label}",
                anchor="w",
                bg=CARD, fg=TEXT,
                activebackground=ACCENT,
                activeforeground=WHITE,
                font=FONT_BODY,
                bd=0, pady=10, padx=12,
                cursor="hand2",
                command=lambda p=page: self._show_page(p)
            )
            btn.pack(fill=tk.X, pady=1)
            self.nav_buttons[page] = btn

        # Bottom info
        tk.Frame(self.sidebar, bg=BORDER, height=1).pack(fill=tk.X, padx=15, pady=10)
        self.status_lbl = tk.Label(self.sidebar,
            text=f"Students: {self.ll.size}",
            bg=CARD, fg=SUBTEXT, font=FONT_SM)
        self.status_lbl.pack()
        tk.Label(self.sidebar, text=f"📅 {self.today}",
                 bg=CARD, fg=SUBTEXT, font=FONT_SM).pack(pady=4)

    def _highlight_nav(self, page):
        for p, btn in self.nav_buttons.items():
            btn.config(bg=ACCENT if p == page else CARD,
                       fg=WHITE  if p == page else TEXT)

    # ── Content area (right side) ─────────────────────
    def _build_content_area(self):
        self.content = tk.Frame(self.root, bg=BG)
        self.content.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _show_page(self, page):
        self._highlight_nav(page)
        self._clear_content()
        pages = {
            "dashboard": self._page_dashboard,
            "add":       self._page_add,
            "remove":    self._page_remove,
            "mark":      self._page_mark,
            "report":    self._page_report,
            "detail":    self._page_detail,
            "llview":    self._page_llview,
        }
        pages[page]()

    # ── Helper: card frame ───────────────────────────
    def _card(self, parent, title=None, pady=10):
        frame = tk.Frame(parent, bg=CARD,
                         highlightbackground=BORDER,
                         highlightthickness=1)
        frame.pack(fill=tk.X, padx=20, pady=pady)
        if title:
            tk.Label(frame, text=title, bg=CARD, fg=ACCENT2,
                     font=FONT_H2, pady=8, padx=14).pack(anchor="w")
            tk.Frame(frame, bg=BORDER, height=1).pack(fill=tk.X)
        return frame

    def _page_header(self, title, subtitle=""):
        tk.Label(self.content, text=title, bg=BG, fg=TEXT,
                 font=FONT_H1, pady=16, padx=20).pack(anchor="w")
        if subtitle:
            tk.Label(self.content, text=subtitle, bg=BG, fg=SUBTEXT,
                     font=FONT_BODY, padx=20).pack(anchor="w")

    def _update_status(self):
        self.status_lbl.config(text=f"Students: {self.ll.size}")

    # ════════════════════════════════════════════════
    #  PAGE: Dashboard
    # ════════════════════════════════════════════════
    def _page_dashboard(self):
        self._page_header("Dashboard", f"Today: {self.today}")

        students = self.ll.to_list()
        today_present = sum(
            1 for s in students if s.attendance.get(self.today) == "Present"
        )
        today_absent = len(students) - today_present
        pct = int(today_present / len(students) * 100) if students else 0

        # Stat cards row
        stats_frame = tk.Frame(self.content, bg=BG)
        stats_frame.pack(fill=tk.X, padx=20, pady=10)

        stats = [
            ("Total Students", str(self.ll.size), ACCENT),
            ("Present Today",  str(today_present), SUCCESS),
            ("Absent Today",   str(today_absent),  DANGER),
            ("Attendance %",   f"{pct}%",           WARNING),
        ]
        for label, val, color in stats:
            f = tk.Frame(stats_frame, bg=CARD, width=170, height=90,
                         highlightbackground=color, highlightthickness=2)
            f.pack(side=tk.LEFT, padx=8)
            f.pack_propagate(False)
            tk.Label(f, text=val, bg=CARD, fg=color,
                     font=("Segoe UI", 24, "bold")).pack(expand=True)
            tk.Label(f, text=label, bg=CARD, fg=SUBTEXT,
                     font=FONT_SM).pack(pady=(0, 8))

        # Recent students
        card = self._card(self.content, "📋  Recent Students", pady=14)
        inner = tk.Frame(card, bg=CARD)
        inner.pack(fill=tk.X, padx=14, pady=10)

        recent = students[-5:][::-1]
        if not recent:
            tk.Label(inner, text="No students yet. Add one!", bg=CARD,
                     fg=SUBTEXT, font=FONT_BODY).pack()
        for s in recent:
            row = tk.Frame(inner, bg=CARD)
            row.pack(fill=tk.X, pady=3)
            tk.Label(row, text=f"  {s.name}", bg=CARD, fg=TEXT,
                     font=FONT_BODY, width=22, anchor="w").pack(side=tk.LEFT)
            tk.Label(row, text=s.roll, bg=CARD, fg=SUBTEXT,
                     font=FONT_SM, width=10, anchor="w").pack(side=tk.LEFT)
            status = s.attendance.get(self.today, "—")
            color  = SUCCESS if status == "Present" else (DANGER if status == "Absent" else SUBTEXT)
            tk.Label(row, text=status, bg=CARD, fg=color,
                     font=FONT_SM).pack(side=tk.RIGHT, padx=10)

    # ════════════════════════════════════════════════
    #  PAGE: Add Student
    # ════════════════════════════════════════════════
    def _page_add(self):
        self._page_header("Add New Student", "Appends a new node to the tail of the linked list")

        card = self._card(self.content, "➕  Student Information", pady=20)
        form = tk.Frame(card, bg=CARD)
        form.pack(padx=20, pady=14, anchor="w")

        fields = [("Full Name", "name"), ("Roll Number", "roll"), ("Branch / Class", "branch")]
        entries = {}
        for i, (label, key) in enumerate(fields):
            tk.Label(form, text=label, bg=CARD, fg=SUBTEXT,
                     font=FONT_SM).grid(row=i*2, column=0, sticky="w", pady=(8,2))
            e = tk.Entry(form, bg=BORDER, fg=TEXT, insertbackground=TEXT,
                         font=FONT_BODY, width=32, relief="flat", bd=6)
            e.grid(row=i*2+1, column=0, sticky="ew", pady=(0,4))
            entries[key] = e

        msg_lbl = tk.Label(card, text="", bg=CARD, font=FONT_SM)
        msg_lbl.pack()

        def do_add():
            name   = entries["name"].value   if hasattr(entries["name"], "value") else entries["name"].get().strip()
            roll   = entries["roll"].get().strip()
            branch = entries["branch"].get().strip()
            name   = entries["name"].get().strip()

            if not name or not roll:
                msg_lbl.config(text="⚠ Name and Roll Number are required.", fg=WARNING)
                return
            if self.ll.roll_exists(roll):
                msg_lbl.config(text=f"⚠ Roll '{roll}' already exists!", fg=DANGER)
                return

            self.ll.append(name, roll, branch or "N/A")
            save_to_file(self.ll)
            self._update_status()

            for e in entries.values():
                e.delete(0, tk.END)
            msg_lbl.config(
                text=f"✓ {name} added! List size: {self.ll.size}",
                fg=SUCCESS
            )

        tk.Button(card, text="  Add Student  ",
                  bg=ACCENT, fg=WHITE, font=FONT_BODY,
                  relief="flat", pady=8, padx=16,
                  activebackground=ACCENT2,
                  cursor="hand2",
                  command=do_add).pack(pady=(0, 14))

        # Show linked list state
        info = self._card(self.content, "🔗  Current Linked List", pady=10)
        ll_lbl = tk.Label(info, text=self.ll.visualize(),
                          bg=CARD, fg=ACCENT2, font=FONT_MONO,
                          wraplength=700, justify="left", padx=14, pady=10)
        ll_lbl.pack(anchor="w")

    # ════════════════════════════════════════════════
    #  PAGE: Remove Student
    # ════════════════════════════════════════════════
    def _page_remove(self):
        self._page_header("Remove Student", "Removes a node and re-links the pointers")

        students = self.ll.to_list()
        card = self._card(self.content, "🗑️  Select Student to Remove", pady=20)

        if not students:
            tk.Label(card, text="No students in list.", bg=CARD,
                     fg=SUBTEXT, font=FONT_BODY, pady=20).pack()
            return

        # Treeview table
        tree_frame = tk.Frame(card, bg=CARD)
        tree_frame.pack(fill=tk.X, padx=14, pady=10)

        cols = ("Roll", "Name", "Branch")
        tree = ttk.Treeview(tree_frame, columns=cols, show="headings", height=8)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
                        background=CARD, foreground=TEXT,
                        fieldbackground=CARD, rowheight=28,
                        font=FONT_BODY)
        style.configure("Treeview.Heading",
                        background=BG, foreground=ACCENT2,
                        font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", ACCENT)])

        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=180)
        for s in students:
            tree.insert("", tk.END, iid=s.roll,
                        values=(s.roll, s.name, s.branch))
        tree.pack(fill=tk.X)

        msg_lbl = tk.Label(card, text="", bg=CARD, font=FONT_SM)
        msg_lbl.pack()

        def do_remove():
            sel = tree.selection()
            if not sel:
                msg_lbl.config(text="⚠ Select a student first.", fg=WARNING)
                return
            roll = sel[0]
            node = self.ll.find(roll)
            confirm = messagebox.askyesno(
                "Confirm", f"Remove {node.name} ({roll}) from the list?"
            )
            if not confirm:
                return
            self.ll.remove(roll)
            save_to_file(self.ll)
            self._update_status()
            tree.delete(roll)
            msg_lbl.config(text=f"✓ {node.name} removed. Pointers updated.", fg=SUCCESS)

        tk.Button(card, text="  Remove Selected  ",
                  bg=DANGER, fg=WHITE, font=FONT_BODY,
                  relief="flat", pady=8, padx=16,
                  cursor="hand2",
                  command=do_remove).pack(pady=(4, 14))

    # ════════════════════════════════════════════════
    #  PAGE: Mark Attendance
    # ════════════════════════════════════════════════
    def _page_mark(self):
        self._page_header("Mark Attendance", "Traverse the linked list and mark each student")

        students = self.ll.to_list()
        top = tk.Frame(self.content, bg=BG)
        top.pack(fill=tk.X, padx=20, pady=6)

        tk.Label(top, text="Date:", bg=BG, fg=SUBTEXT, font=FONT_BODY).pack(side=tk.LEFT)
        date_var = tk.StringVar(value=self.today)
        date_entry = tk.Entry(top, textvariable=date_var, bg=BORDER, fg=TEXT,
                              insertbackground=TEXT, font=FONT_BODY,
                              width=14, relief="flat", bd=6)
        date_entry.pack(side=tk.LEFT, padx=8)

        card = self._card(self.content, "✅  Attendance Sheet", pady=10)

        if not students:
            tk.Label(card, text="No students yet.", bg=CARD,
                     fg=SUBTEXT, font=FONT_BODY, pady=20).pack()
            return

        checks = {}
        inner = tk.Frame(card, bg=CARD)
        inner.pack(fill=tk.X, padx=14, pady=10)

        # Header row
        tk.Label(inner, text="Roll", bg=CARD, fg=ACCENT2,
                 font=("Segoe UI", 10, "bold"), width=10, anchor="w").grid(row=0, column=0)
        tk.Label(inner, text="Name", bg=CARD, fg=ACCENT2,
                 font=("Segoe UI", 10, "bold"), width=22, anchor="w").grid(row=0, column=1)
        tk.Label(inner, text="Present?", bg=CARD, fg=ACCENT2,
                 font=("Segoe UI", 10, "bold")).grid(row=0, column=2, padx=20)

        for i, s in enumerate(students, 1):
            var = tk.BooleanVar(value=(s.attendance.get(date_var.get()) == "Present"))
            checks[s.roll] = var
            tk.Label(inner, text=s.roll, bg=CARD, fg=SUBTEXT,
                     font=FONT_BODY, width=10, anchor="w").grid(row=i, column=0, pady=4)
            tk.Label(inner, text=s.name, bg=CARD, fg=TEXT,
                     font=FONT_BODY, width=22, anchor="w").grid(row=i, column=1)
            tk.Checkbutton(inner, variable=var, bg=CARD,
                           activebackground=CARD,
                           selectcolor=ACCENT).grid(row=i, column=2, padx=20)

        msg_lbl = tk.Label(card, text="", bg=CARD, font=FONT_SM)
        msg_lbl.pack()

        def do_save():
            d = date_var.get().strip()
            present_count = 0
            for s in students:
                status = "Present" if checks[s.roll].get() else "Absent"
                s.attendance[d] = status
                if status == "Present":
                    present_count += 1
            save_to_file(self.ll)
            msg_lbl.config(
                text=f"✓ Saved for {d} — Present: {present_count}, Absent: {len(students)-present_count}",
                fg=SUCCESS
            )

        tk.Button(card, text="  Save Attendance  ",
                  bg=ACCENT, fg=WHITE, font=FONT_BODY,
                  relief="flat", pady=8, padx=16,
                  cursor="hand2",
                  command=do_save).pack(pady=(4, 14))

    # ════════════════════════════════════════════════
    #  PAGE: Daily Report
    # ════════════════════════════════════════════════
    def _page_report(self):
        self._page_header("Daily Report", "Admin view — attendance summary for any date")

        top = tk.Frame(self.content, bg=BG)
        top.pack(fill=tk.X, padx=20, pady=6)
        tk.Label(top, text="Date:", bg=BG, fg=SUBTEXT, font=FONT_BODY).pack(side=tk.LEFT)
        date_var = tk.StringVar(value=self.today)
        tk.Entry(top, textvariable=date_var, bg=BORDER, fg=TEXT,
                 insertbackground=TEXT, font=FONT_BODY,
                 width=14, relief="flat", bd=6).pack(side=tk.LEFT, padx=8)

        result_frame = tk.Frame(self.content, bg=BG)
        result_frame.pack(fill=tk.BOTH, expand=True)

        def do_report():
            for w in result_frame.winfo_children():
                w.destroy()

            d = date_var.get().strip()
            students = self.ll.to_list()
            present = [s for s in students if s.attendance.get(d) == "Present"]
            absent  = [s for s in students if s.attendance.get(d) != "Present"]
            total   = len(students)
            pct     = int(len(present) / total * 100) if total else 0

            # Stats row
            sf = tk.Frame(result_frame, bg=BG)
            sf.pack(fill=tk.X, padx=20, pady=8)
            for label, val, color in [
                ("Total", total, ACCENT),
                ("Present", len(present), SUCCESS),
                ("Absent",  len(absent),  DANGER),
                (f"Attendance %", f"{pct}%", WARNING)
            ]:
                f = tk.Frame(sf, bg=CARD, width=150, height=70,
                             highlightbackground=color, highlightthickness=2)
                f.pack(side=tk.LEFT, padx=6)
                f.pack_propagate(False)
                tk.Label(f, text=str(val), bg=CARD, fg=color,
                         font=("Segoe UI", 20, "bold")).pack(expand=True)
                tk.Label(f, text=label, bg=CARD, fg=SUBTEXT,
                         font=FONT_SM).pack(pady=(0,6))

            # Progress bar (canvas)
            bar_card = tk.Frame(result_frame, bg=CARD,
                                highlightbackground=BORDER, highlightthickness=1)
            bar_card.pack(fill=tk.X, padx=20, pady=6)
            tk.Label(bar_card, text=f"Attendance Rate: {pct}%",
                     bg=CARD, fg=TEXT, font=FONT_BODY, padx=14, pady=6).pack(anchor="w")
            canvas = tk.Canvas(bar_card, bg=BORDER, height=14,
                                highlightthickness=0)
            canvas.pack(fill=tk.X, padx=14, pady=(0,10))
            canvas.update()
            w = canvas.winfo_width()
            fill_color = SUCCESS if pct >= 75 else (WARNING if pct >= 50 else DANGER)
            canvas.create_rectangle(0, 0, int(w * pct / 100), 14,
                                    fill=fill_color, outline="")

            # Two-column list
            cols_frame = tk.Frame(result_frame, bg=BG)
            cols_frame.pack(fill=tk.BOTH, expand=True, padx=20)

            for title, group, color in [
                ("✅  Present", present, SUCCESS),
                ("❌  Absent",  absent,  DANGER)
            ]:
                col = tk.Frame(cols_frame, bg=CARD,
                               highlightbackground=BORDER, highlightthickness=1)
                col.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=6, pady=4)
                tk.Label(col, text=title, bg=CARD, fg=color,
                         font=FONT_H2, pady=8, padx=12).pack(anchor="w")
                tk.Frame(col, bg=BORDER, height=1).pack(fill=tk.X)
                for s in group:
                    tk.Label(col, text=f"  {s.roll}  {s.name}",
                             bg=CARD, fg=TEXT, font=FONT_BODY,
                             pady=4, anchor="w").pack(fill=tk.X)
                if not group:
                    tk.Label(col, text="  None", bg=CARD, fg=SUBTEXT,
                             font=FONT_BODY, pady=8).pack()

        tk.Button(top, text="Generate Report",
                  bg=ACCENT, fg=WHITE, font=FONT_BODY,
                  relief="flat", pady=4, padx=12,
                  cursor="hand2",
                  command=do_report).pack(side=tk.LEFT, padx=8)
        do_report()

    # ════════════════════════════════════════════════
    #  PAGE: Student Detail
    # ════════════════════════════════════════════════
    def _page_detail(self):
        self._page_header("Student Detail", "Find a node and view full attendance history")

        students = self.ll.to_list()
        top = tk.Frame(self.content, bg=BG)
        top.pack(fill=tk.X, padx=20, pady=8)

        rolls = [f"{s.roll} — {s.name}" for s in students]
        roll_var = tk.StringVar(value=rolls[0] if rolls else "")
        tk.Label(top, text="Select Student:", bg=BG, fg=SUBTEXT,
                 font=FONT_BODY).pack(side=tk.LEFT)
        combo = ttk.Combobox(top, textvariable=roll_var,
                             values=rolls, state="readonly",
                             font=FONT_BODY, width=28)
        combo.pack(side=tk.LEFT, padx=8)

        detail_frame = tk.Frame(self.content, bg=BG)
        detail_frame.pack(fill=tk.BOTH, expand=True)

        def do_detail():
            for w in detail_frame.winfo_children():
                w.destroy()
            val = roll_var.get()
            if not val:
                return
            roll = val.split(" — ")[0]
            node = self.ll.find(roll)
            if not node:
                tk.Label(detail_frame, text="Student not found.",
                         bg=BG, fg=DANGER, font=FONT_BODY).pack()
                return

            att = node.attendance
            total   = len(att)
            present = sum(1 for v in att.values() if v == "Present")
            absent  = total - present
            pct     = int(present / total * 100) if total else 0

            # Info card
            info = tk.Frame(detail_frame, bg=CARD,
                            highlightbackground=BORDER, highlightthickness=1)
            info.pack(fill=tk.X, padx=20, pady=10)
            for label, val2 in [
                ("Name",    node.name),
                ("Roll No", node.roll),
                ("Branch",  node.branch),
                ("Next →",  node.next.name if node.next else "NULL (last node)"),
            ]:
                row = tk.Frame(info, bg=CARD)
                row.pack(fill=tk.X, padx=14, pady=3)
                tk.Label(row, text=label + ":", bg=CARD, fg=SUBTEXT,
                         font=FONT_SM, width=10, anchor="w").pack(side=tk.LEFT)
                tk.Label(row, text=val2, bg=CARD, fg=TEXT,
                         font=FONT_BODY).pack(side=tk.LEFT)

            # Stats
            sf = tk.Frame(detail_frame, bg=BG)
            sf.pack(fill=tk.X, padx=20, pady=4)
            for label, val3, color in [
                ("Days Tracked", total,   ACCENT),
                ("Present",      present, SUCCESS),
                ("Absent",       absent,  DANGER),
                ("Attendance %", f"{pct}%", WARNING if pct < 75 else SUCCESS)
            ]:
                f = tk.Frame(sf, bg=CARD, width=140, height=65,
                             highlightbackground=color, highlightthickness=2)
                f.pack(side=tk.LEFT, padx=5)
                f.pack_propagate(False)
                tk.Label(f, text=str(val3), bg=CARD, fg=color,
                         font=("Segoe UI", 18, "bold")).pack(expand=True)
                tk.Label(f, text=label, bg=CARD, fg=SUBTEXT,
                         font=FONT_SM).pack(pady=(0,5))

            # History
            hist = tk.Frame(detail_frame, bg=CARD,
                            highlightbackground=BORDER, highlightthickness=1)
            hist.pack(fill=tk.BOTH, expand=True, padx=20, pady=6)
            tk.Label(hist, text="Attendance History", bg=CARD, fg=ACCENT2,
                     font=FONT_H2, pady=8, padx=14).pack(anchor="w")
            tk.Frame(hist, bg=BORDER, height=1).pack(fill=tk.X)

            canvas = tk.Canvas(hist, bg=CARD, highlightthickness=0)
            sb = ttk.Scrollbar(hist, orient="vertical", command=canvas.yview)
            canvas.configure(yscrollcommand=sb.set)
            sb.pack(side=tk.RIGHT, fill=tk.Y)
            canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            inner = tk.Frame(canvas, bg=CARD)
            canvas.create_window((0,0), window=inner, anchor="nw")

            for d, status in sorted(att.items(), reverse=True):
                row = tk.Frame(inner, bg=CARD)
                row.pack(fill=tk.X, padx=14, pady=2)
                tk.Label(row, text=d, bg=CARD, fg=TEXT,
                         font=FONT_BODY, width=14, anchor="w").pack(side=tk.LEFT)
                color = SUCCESS if status == "Present" else DANGER
                tk.Label(row, text=status, bg=CARD, fg=color,
                         font=FONT_BODY).pack(side=tk.LEFT)

            inner.update_idletasks()
            canvas.config(scrollregion=canvas.bbox("all"))

        tk.Button(top, text="View Details",
                  bg=ACCENT, fg=WHITE, font=FONT_BODY,
                  relief="flat", pady=4, padx=12,
                  cursor="hand2",
                  command=do_detail).pack(side=tk.LEFT)
        if students:
            do_detail()

    # ════════════════════════════════════════════════
    #  PAGE: Linked List Visualizer
    # ════════════════════════════════════════════════
    def _page_llview(self):
        self._page_header("Linked List Visualizer", "See the actual node structure in memory")

        students = self.ll.to_list()

        # Draw linked list as canvas
        card = self._card(self.content, "🔗  Node Chain  (HEAD → ... → NULL)", pady=14)
        canvas = tk.Canvas(card, bg=CARD, height=110, highlightthickness=0)
        canvas.pack(fill=tk.X, padx=14, pady=10)
        canvas.update()

        def draw():
            canvas.delete("all")
            if not students:
                canvas.create_text(200, 55, text="Empty List — HEAD → NULL",
                                   fill=SUBTEXT, font=FONT_MONO)
                return

            x = 20
            # HEAD label
            canvas.create_text(x + 20, 55, text="HEAD\n  ↓", fill=ACCENT2,
                                font=("Segoe UI", 9, "bold"))
            x += 55

            for i, s in enumerate(students):
                # Node box
                box_w = 110
                canvas.create_rectangle(x, 25, x + box_w, 85,
                                        fill=BG, outline=ACCENT, width=2)
                canvas.create_text(x + box_w//2, 42, text=s.name[:12],
                                   fill=TEXT, font=("Segoe UI", 9, "bold"))
                canvas.create_text(x + box_w//2, 58, text=f"Roll: {s.roll}",
                                   fill=SUBTEXT, font=("Segoe UI", 8))
                # next pointer box
                canvas.create_rectangle(x + box_w, 40, x + box_w + 30, 70,
                                        fill=BORDER, outline=ACCENT, width=1)
                canvas.create_text(x + box_w + 15, 55, text="next",
                                   fill=SUBTEXT, font=("Courier New", 7))
                if i < len(students) - 1:
                    # Arrow to next node
                    canvas.create_line(x + box_w + 30, 55,
                                       x + box_w + 55, 55,
                                       fill=ACCENT2, arrow=tk.LAST, width=2)
                else:
                    # NULL
                    canvas.create_text(x + box_w + 50, 55, text="NULL",
                                       fill=DANGER, font=FONT_MONO)
                x += box_w + 60

        canvas.bind("<Configure>", lambda e: draw())
        draw()

        # Node detail table
        tbl = self._card(self.content, "📋  All Nodes (Traversal Order)", pady=10)
        inner = tk.Frame(tbl, bg=CARD)
        inner.pack(fill=tk.X, padx=14, pady=8)

        headers = ["#", "Roll", "Name", "Branch", "Next →", "Days Tracked"]
        for j, h in enumerate(headers):
            tk.Label(inner, text=h, bg=CARD, fg=ACCENT2,
                     font=("Segoe UI", 10, "bold"),
                     width=[4,8,18,14,18,12][j], anchor="w").grid(row=0, column=j, pady=4)

        tk.Frame(inner, bg=BORDER, height=1).grid(row=1, column=0,
                                                   columnspan=len(headers), sticky="ew")

        for i, s in enumerate(students):
            row_data = [
                str(i+1), s.roll, s.name, s.branch,
                s.next.name if s.next else "NULL",
                str(len(s.attendance))
            ]
            for j, val in enumerate(row_data):
                color = DANGER if val == "NULL" else (TEXT if j != 4 else ACCENT2)
                tk.Label(inner, text=val, bg=CARD, fg=color,
                         font=FONT_BODY,
                         width=[4,8,18,14,18,12][j], anchor="w").grid(row=i+2, column=j, pady=3)


# ─────────────────────────────────────────────────────
#  MAIN ENTRY POINT
# ─────────────────────────────────────────────────────

if __name__ == "__main__":
    root = tk.Tk()
    app  = AttendanceApp(root)
    root.mainloop()
