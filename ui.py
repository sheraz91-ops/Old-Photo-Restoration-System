# ui.py
# Desktop window for Old Photo Restoration.
# Layout: header on top, controls on the left, photo in the centre,
# damage report cards at the bottom.

import tkinter as tk
from tkinter import filedialog, messagebox
import cv2
from PIL import Image, ImageTk
import restore

BG = "#f4f1ea"        # warm paper background
DARK = "#1f2a24"      # header green
GREEN = "#1f6b3a"     # primary button
GOLD = "#c9a227"      # accent
CARD = "#ffffff"
TEXT = "#222222"
MUTED = "#666666"


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Old Photo Restoration - Group 6")
        self.root.geometry("1180x760")
        self.root.minsize(980, 640)
        self.root.configure(bg=BG)
        self.original = None
        self.restored = None
        self.photo = None

        self.build_header()
        self.build_body()
        self.build_report()
        # keyboard shortcuts: Ctrl+O open, Ctrl+R restore, Ctrl+S save
        root.bind("<Control-o>", lambda e: self.upload())
        root.bind("<Control-r>", lambda e: self.do_restore())
        root.bind("<Control-s>", lambda e: self.download())

    # ---------- layout ----------
    def build_header(self):
        header = tk.Frame(self.root, bg=DARK)
        header.pack(fill="x")
        tk.Label(header, text="Old Photo Restoration", bg=DARK, fg="white",
                 font=("Arial", 20, "bold")).pack(anchor="w", padx=24, pady=(14, 0))
        tk.Label(header,
                 text="Digital Image Processing Semester Project  |  BS Computer Science, Section D",
                 bg=DARK, fg="#cfe0d4", font=("Arial", 10)).pack(anchor="w", padx=24, pady=(0, 14))
        tk.Label(header, text="Group 6", bg=GOLD, fg=DARK,
                 font=("Arial", 10, "bold"), padx=14, pady=4).place(relx=0.985, y=22, anchor="ne")

    def build_body(self):
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=18, pady=16)

        # left control panel
        panel = tk.Frame(body, bg=CARD, highlightbackground="#ddd6c8", highlightthickness=1)
        panel.pack(side="left", fill="y", padx=(0, 16))
        tk.Label(panel, text="Controls", bg=CARD, fg=TEXT,
                 font=("Arial", 13, "bold")).pack(anchor="w", padx=18, pady=(16, 10))

        self.btn_upload = self.make_button(panel, "Upload Photo", self.upload, primary=True)
        self.btn_restore = self.make_button(panel, "Auto Restore", self.do_restore, primary=True)
        self.btn_heat = self.make_button(panel, "Damage Heatmap", self.show_heatmap)
        self.btn_save = self.make_button(panel, "Download Restored", self.download)

        tk.Label(panel, text="Before / After", bg=CARD, fg=TEXT,
                 font=("Arial", 10, "bold")).pack(anchor="w", padx=18, pady=(18, 0))
        self.slider = tk.Scale(panel, from_=0, to=100, orient="horizontal",
                               bg=CARD, fg=TEXT, highlightthickness=0,
                               command=self.compare)
        self.slider.set(50)
        self.slider.pack(fill="x", padx=18)

        tk.Label(panel,
                 text="System pehle photo ka damage\nanalyse karta hai, phir usi\nhisaab se filters apply karta hai.",
                 bg=CARD, fg=MUTED, font=("Arial", 9), justify="left").pack(anchor="w", padx=18, pady=18)

        self.status = tk.Label(panel, text="Upload an old photo to start.",
                               bg=CARD, fg=MUTED, font=("Arial", 9),
                               wraplength=210, justify="left")
        self.status.pack(anchor="w", padx=18, pady=(0, 16))

        # centre photo stage
        stage = tk.Frame(body, bg="#222222")
        stage.pack(side="left", fill="both", expand=True)
        self.canvas = tk.Canvas(stage, bg="#222222", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.create_text(420, 250, text="Upload an old photo to start restoration.",
                                fill="#bbbbbb", font=("Arial", 13), tags="empty")
        self.canvas.bind("<Configure>", lambda e: self.redraw())

    def build_report(self):
        report = tk.Frame(self.root, bg=BG)
        report.pack(fill="x", padx=18, pady=(0, 16))
        self.cards = {}
        for key, label in [("noise", "Noise Level"), ("scratches", "Scratches"),
                           ("contrast", "Contrast"), ("score", "Restoration Score")]:
            card = tk.Frame(report, bg=CARD, highlightbackground="#ddd6c8", highlightthickness=1)
            card.pack(side="left", fill="x", expand=True, padx=5)
            value = tk.Label(card, text="—", bg=CARD, fg=GREEN, font=("Arial", 18, "bold"))
            value.pack(pady=(10, 0))
            tk.Label(card, text=label, bg=CARD, fg=MUTED, font=("Arial", 9)).pack(pady=(0, 10))
            self.cards[key] = value

    def make_button(self, parent, text, command, primary=False):
        btn = tk.Button(parent, text=text, command=command, width=24,
                        bg=GREEN if primary else "#ece7db",
                        fg="white" if primary else TEXT,
                        activebackground="#17512c" if primary else "#ddd6c8",
                        font=("Arial", 11, "bold"), relief="flat",
                        padx=10, pady=9, cursor="hand2")
        btn.pack(padx=18, pady=5)
        # hover effect, like professional software
        normal = btn.cget("bg")
        hover = "#17512c" if primary else "#ddd6c8"
        btn.bind("<Enter>", lambda e: btn.config(bg=hover))
        btn.bind("<Leave>", lambda e: btn.config(bg=normal))
        return btn

    # ---------- image handling ----------
    def to_photo(self, img):
        width = max(300, self.canvas.winfo_width() - 20)
        height = max(300, self.canvas.winfo_height() - 20)
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        pil = Image.fromarray(rgb)
        pil.thumbnail((width, height))
        return ImageTk.PhotoImage(pil)

    def show(self, img):
        self.current = img
        self.photo = self.to_photo(img)
        self.canvas.delete("all")
        self.canvas.create_image(self.canvas.winfo_width() // 2,
                                 self.canvas.winfo_height() // 2,
                                 image=self.photo)

    def redraw(self):
        if getattr(self, "current", None) is not None:
            self.show(self.current)

    # ---------- actions ----------
    def upload(self):
        path = filedialog.askopenfilename(
            filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp")])
        if not path:
            return
        self.original = cv2.imread(path)
        self.restored = None
        self.show(self.original)
        report = restore.analyse_damage(self.original)
        self.update_cards(report, None)
        self.status.config(text="Photo loaded. Damage report neeche hai. Ab Auto Restore dabao.")

    def do_restore(self):
        if self.original is None:
            messagebox.showinfo("No photo", "Please upload a photo first.")
            return
        self.restored, report, score = restore.auto_restore(self.original)
        self.update_cards(report, score)
        self.compare(self.slider.get())
        self.status.config(text="Restoration complete. Slider se Before / After compare karo.")

    def compare(self, value):
        if self.original is None or self.restored is None:
            return
        value = int(float(value))
        h, w = self.original.shape[:2]
        split = int(w * value / 100)
        mixed = self.original.copy()
        mixed[:, split:] = self.restored[:, split:]
        cv2.line(mixed, (split, 0), (split, h), (39, 162, 201), 2)
        cv2.putText(mixed, "BEFORE", (16, 34), cv2.FONT_HERSHEY_SIMPLEX,
                    0.8, (255, 255, 255), 2)
        cv2.putText(mixed, "AFTER", (w - 110, 34), cv2.FONT_HERSHEY_SIMPLEX,
                    0.8, (255, 255, 255), 2)
        self.show(mixed)

    def show_heatmap(self):
        if self.original is None:
            messagebox.showinfo("No photo", "Please upload a photo first.")
            return
        self.show(restore.damage_heatmap(self.original))
        self.status.config(text="Red areas show detected damage.")

    def download(self):
        if self.restored is None:
            messagebox.showinfo("Nothing to save", "Restore a photo first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".jpg",
                                            filetypes=[("JPEG", "*.jpg")])
        if path:
            cv2.imwrite(path, self.restored)
            self.status.config(text="Restored photo saved.")

    def update_cards(self, report, score):
        self.cards["noise"].config(text=str(report["noise"]))
        self.cards["scratches"].config(text=f"{report['scratches']}%")
        self.cards["contrast"].config(text=str(report["contrast"]))
        self.cards["score"].config(text=f"{score}/100" if score is not None else "—")


def start():
    root = tk.Tk()
    App(root)
    root.mainloop()
