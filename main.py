import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from database.db import init_db, create_complaint, list_complaints, get_by_reference, update_status, dashboard_counts, export_csv
from core.classifier import suggest_category
from core.engine import CivicEngine

STATUSES = ["New", "Under Review", "In Progress", "Resolved", "Rejected"]
CATEGORIES = ["Road", "Garbage", "Streetlight", "Water", "Drainage", "Other"]

class CivicShieldApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CIVICSHIELD | Smart Civic Complaint Management")
        self.geometry("1100x720")
        self.minsize(900, 600)
        self.configure(bg="#f3f6fb")
        init_db()
        self.engine = CivicEngine()
        self._style()
        self._build()

    def _style(self):
        s = ttk.Style(self)
        try: s.theme_use("clam")
        except tk.TclError: pass
        s.configure("TFrame", background="#f3f6fb")
        s.configure("TLabel", background="#f3f6fb", foreground="#17243a", font=("Segoe UI", 10))
        s.configure("Title.TLabel", font=("Segoe UI", 23, "bold"), foreground="#14233b")
        s.configure("Sub.TLabel", font=("Segoe UI", 10), foreground="#607089")
        s.configure("TButton", font=("Segoe UI", 10, "bold"), padding=8)
        s.configure("Accent.TButton", background="#2463eb", foreground="white")
        s.map("Accent.TButton", background=[("active", "#174fc7")])
        s.configure("Treeview", rowheight=28, font=("Segoe UI", 9))
        s.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))

    def _build(self):
        header = ttk.Frame(self, padding=(24, 18))
        header.pack(fill="x")
        ttk.Label(header, text="CIVICSHIELD", style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="Smart Civic Complaint Management",
                  style="Sub.TLabel").pack(anchor="w", pady=(3, 0))
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=20, pady=(0, 18))
        self.submit_tab = ttk.Frame(self.tabs, padding=18)
        self.track_tab = ttk.Frame(self.tabs, padding=18)
        self.admin_tab = ttk.Frame(self.tabs, padding=18)
        self.dash_tab = ttk.Frame(self.tabs, padding=18)
        self.tabs.add(self.submit_tab, text="Submit Complaint")
        self.tabs.add(self.track_tab, text="Track Complaint")
        self.tabs.add(self.admin_tab, text="Admin Dashboard")
        self.tabs.add(self.dash_tab, text="Overview")
        self._build_submit()
        self._build_track()
        self._build_admin()
        self._build_dashboard()
        self.refresh_all()

    def _build_submit(self):
        f = self.submit_tab
        ttk.Label(f, text="Report a civic issue", style="Title.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 15))
        self.title_var = tk.StringVar()
        self.category_var = tk.StringVar(value="Other")
        self.area_var = tk.StringVar()
        self.contact_var = tk.StringVar()
        self.description = tk.Text(f, height=8, wrap="word", font=("Segoe UI", 10), relief="solid", bd=1)
        self._field(f, "Complaint title *", self.title_var, 1)
        ttk.Label(f, text="Description *").grid(row=2, column=0, sticky="nw", pady=8)
        self.description.grid(row=2, column=1, sticky="ew", pady=8)
        ttk.Label(f, text="Category").grid(row=3, column=0, sticky="w", pady=8)
        self.category_box = ttk.Combobox(f, textvariable=self.category_var, values=CATEGORIES, state="readonly")
        self.category_box.grid(row=3, column=1, sticky="ew", pady=8)
        self._field(f, "Area / locality *", self.area_var, 4)
        self._field(f, "Contact (optional)", self.contact_var, 5)
        ttk.Button(f, text="Suggest category from text", command=self._suggest).grid(row=6, column=1, sticky="w", pady=7)
        ttk.Button(f, text="Submit complaint", style="Accent.TButton", command=self._submit).grid(row=7, column=1, sticky="w", pady=12)
        f.columnconfigure(1, weight=1)
        ttk.Label(f, text="Your information is saved locally on this computer. The prototype does not contact authorities.",
                  style="Sub.TLabel", wraplength=700).grid(row=8, column=0, columnspan=2, sticky="w", pady=12)

    def _field(self, parent, label, variable, row):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=8)
        ttk.Entry(parent, textvariable=variable).grid(row=row, column=1, sticky="ew", pady=8)

    def _suggest(self):
        text = self.title_var.get() + " " + self.description.get("1.0", "end").strip()
        category = suggest_category(text)
        self.category_var.set(category)
        messagebox.showinfo("Category suggestion", f"Suggested category: {category}\n"
        "You can change it before submitting."
        )

    def _submit(self):
        title = self.title_var.get().strip()
        desc = self.description.get("1.0", "end").strip()
        area = self.area_var.get().strip()
        if not title or not desc or not area:
            messagebox.showwarning("Missing information", "Title, description and area are required.")
            return
        category = self.category_var.get()
        try:
            existing = list_complaints()
            similar = []
            same_area_count = sum(1 for row in existing
                                  if row["category"] == category and row["area"].strip().lower() == area.lower())
            score = self.engine.priority(category, title + " " + desc, same_area_count)
            for row in existing:
                if row["category"] == category and row["area"].strip().lower() == area.lower():
                    sim = self.engine.similarity(title + " " + desc, row["title"] + " " + row["description"])
                    if sim >= 35:
                        similar.append(row["reference_id"])
            ref = create_complaint(title, desc, category, area, self.contact_var.get().strip(), score)
        except Exception as e:
            messagebox.showerror("Could not save", str(e))
            return
        note = "\nPossible similar report(s): " + ", ".join(similar) if similar else ""
        messagebox.showinfo(
            "Complaint saved",
             f"Reference ID: {ref}\n" 
             f"Priority score: {score}/100{note}\n\n"
             "Keep this reference ID to track the report."
             )
        self.title_var.set(""); self.description.delete("1.0", "end")
        self.category_var.set("Other"); self.area_var.set(""); self.contact_var.set("")
        self.refresh_all()

    def _build_track(self):
        f = self.track_tab
        ttk.Label(f, text="Track a complaint", style="Title.TLabel").pack(anchor="w", pady=(0, 14))
        bar = ttk.Frame(f); bar.pack(fill="x")
        self.track_var = tk.StringVar()
        ttk.Entry(bar, textvariable=self.track_var, width=35).pack(side="left", padx=(0, 8))
        ttk.Button(bar, text="Find report", command=self._track).pack(side="left")
        self.track_result = tk.Text(f, height=14, wrap="word", font=("Segoe UI", 10), state="disabled")
        self.track_result.pack(fill="both", expand=True, pady=16)

    def _track(self):
        row = get_by_reference(self.track_var.get().strip())
        self.track_result.configure(state="normal"); self.track_result.delete("1.0", "end")
        if not row:
            self.track_result.insert("end", "No complaint found. Check the reference ID and try again.")
        else:
            self.track_result.insert("end", f"Reference: {row['reference_id']}\n"
            f"Title: {row['title']}\n"
            f"Category: {row['category']}\n"
            f"Area: {row['area']}\n"
            f"Submitted: {row['created_at']}\n"
            f"Priority: {row['priority_score']}/100\n"
            f"Status: {row['status']}\n\n"
            f"Description: {row['description']}")
        self.track_result.configure(state="disabled")

    def _build_admin(self):
        f = self.admin_tab
        top = ttk.Frame(f); top.pack(fill="x")
        ttk.Label(top, text="Complaint review queue", style="Title.TLabel").pack(side="left")
        ttk.Button(top, text="Refresh", command=self.refresh_admin).pack(side="right", padx=4)
        ttk.Button(top, text="Export CSV", command=self._export).pack(side="right", padx=4)
        filters = ttk.Frame(f); filters.pack(fill="x", pady=12)
        self.filter_var = tk.StringVar(value="All")
        ttk.Label(filters, text="Status:").pack(side="left")
        cb = ttk.Combobox(filters, textvariable=self.filter_var, values=["All"] + STATUSES, state="readonly", width=18)
        cb.pack(side="left", padx=8); cb.bind("<<ComboboxSelected>>", lambda e: self.refresh_admin())
        cols = ("reference_id", "title", "category", "area", "priority_score", "status")
        self.tree = ttk.Treeview(f, columns=cols, show="headings", height=13)
        headings = {"reference_id":"Reference ID","title":"Title","category":"Category","area":"Area","priority_score":"Score","status":"Status"}
        widths = {"reference_id":145,"title":260,"category":110,"area":150,"priority_score":70,"status":120}
        for c in cols:
            self.tree.heading(c, text=headings[c]); self.tree.column(c, width=widths[c], anchor="w")
        self.tree.pack(fill="both", expand=True)
        bottom = ttk.Frame(f); bottom.pack(fill="x", pady=12)
        ttk.Label(bottom, text="Update selected status:").pack(side="left")
        self.status_var = tk.StringVar(value="Under Review")
        ttk.Combobox(bottom, textvariable=self.status_var, values=STATUSES, state="readonly", width=18).pack(side="left", padx=8)
        ttk.Button(bottom, text="Save status", style="Accent.TButton", command=self._update_status).pack(side="left")

    def refresh_admin(self):
        if not hasattr(self, "tree"): return
        for item in self.tree.get_children(): self.tree.delete(item)
        status = self.filter_var.get() if hasattr(self, "filter_var") else "All"
        for r in list_complaints(status):
            self.tree.insert("", "end", iid=str(r["id"]), values=(r["reference_id"], r["title"], r["category"], r["area"], r["priority_score"], r["status"]))

    def _update_status(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select a report", "Choose a complaint from the table first.")
            return
        update_status(int(selected[0]), self.status_var.get())
        self.refresh_all()
        messagebox.showinfo("Updated", "Complaint status updated.")

    def _export(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files","*.csv")])
        if path:
            export_csv(path)
            messagebox.showinfo(
                "Export complete", f"Saved to:\n{path}"
            )

    def _build_dashboard(self):
        f = self.dash_tab
        ttk.Label(f, text="Civic issue overview", style="Title.TLabel").pack(anchor="w", pady=(0, 18))
        self.metrics = ttk.Frame(f); self.metrics.pack(fill="x")
        self.metric_labels = {}
        for name in ["Total reports", "New", "Under Review", "In Progress", "Resolved", "Rejected"]:
            card = ttk.Frame(self.metrics, padding=14, relief="solid")
            card.pack(side="left", fill="both", expand=True, padx=4)
            ttk.Label(card, text=name, style="Sub.TLabel").pack(anchor="w")
            val = ttk.Label(card, text="0", font=("Segoe UI", 22, "bold"))
            val.pack(anchor="w", pady=(6, 0)); self.metric_labels[name] = val
        ttk.Label(f, text="Priority guide: 0–34 Low • 35–69 Medium • 70–100 High", style="Sub.TLabel").pack(anchor="w", pady=20)
        ttk.Label(f, text="CIVICSHIELD organises reports; it does not verify emergencies or automatically notify a government office.",
                  wraplength=850).pack(anchor="w")

    def refresh_dashboard(self):
        counts = dashboard_counts()
        self.metric_labels["Total reports"].configure(text=str(counts.get("Total", 0)))
        for status in STATUSES:
            self.metric_labels[status].configure(text=str(counts.get(status, 0)))

    def refresh_all(self):
        self.refresh_admin()
        self.refresh_dashboard()

if __name__ == "__main__":
    CivicShieldApp().mainloop()
