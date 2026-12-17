"""lumen - a small image viewer for one folder at a time.

Shows PNG, GIF, PPM and PGM files using only tkinter's PhotoImage.
"""
import json
import os
import tkinter as tk
from tkinter import ttk, filedialog

EXTS = (".png", ".gif", ".ppm", ".pgm")
STEPS = [(1, 8), (1, 4), (1, 3), (1, 2), (1, 1), (2, 1), (3, 1), (4, 1), (6, 1), (8, 1)]
ONE_TO_ONE = STEPS.index((1, 1))


def config_dir(name="lumen"):
    """Return (and create) the per-user settings directory for this app."""
    if os.name == "nt":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, name)
    os.makedirs(path, exist_ok=True)
    return path


def list_images(folder):
    """Sorted image paths in folder whose extension tkinter can load."""
    try:
        names = os.listdir(folder)
    except OSError:
        return []
    keep = [n for n in names if n.lower().endswith(EXTS)]
    return [os.path.join(folder, n) for n in sorted(keep, key=str.lower)]


def fit_step(img_w, img_h, box_w, box_h):
    """Pick the (zoom, subsample) pair from STEPS that fits the box best."""
    best = STEPS[0]
    for z, s in STEPS:
        if img_w * z / s <= box_w and img_h * z / s <= box_h:
            best = (z, s)
    return best


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return "%d %s" % (n, unit) if unit == "B" else "%.1f %s" % (n, unit)
        n /= 1024.0


class Lumen:
    def __init__(self, root):
        self.root = root
        root.title("lumen")
        root.geometry("820x600")
        self.settings_file = os.path.join(config_dir(), "settings.json")
        self.files, self.index = [], 0
        self.step = ONE_TO_ONE
        self.fit = True
        self.photo = None
        self.folder = ""
        self._build()
        self._load_settings()

    def _build(self):
        bar = ttk.Frame(self.root, padding=4)
        bar.pack(fill="x")
        for text, cmd in (("Open folder...", self.choose_folder), ("Prev", self.prev),
                          ("Next", self.next), ("Zoom -", self.zoom_out),
                          ("Zoom +", self.zoom_in), ("1:1", self.actual), ("Fit", self.set_fit)):
            ttk.Button(bar, text=text, command=cmd).pack(side="left", padx=2)
        self.canvas = tk.Canvas(self.root, bg="#202020", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.info = tk.StringVar(value="Open a folder to begin (O).")
        ttk.Label(self.root, textvariable=self.info, relief="sunken", anchor="w",
                  padding=3).pack(fill="x")
        r = self.root
        for key, fn in (("<Right>", self.next), ("<Left>", self.prev), ("<space>", self.next),
                        ("<BackSpace>", self.prev), ("<plus>", self.zoom_in),
                        ("<equal>", self.zoom_in), ("<minus>", self.zoom_out),
                        ("<Key-0>", self.actual), ("<Key-f>", self.set_fit),
                        ("<Key-o>", self.choose_folder), ("<Home>", self.first),
                        ("<End>", self.last)):
            r.bind(key, lambda e, f=fn: f())
        self.canvas.bind("<Configure>", lambda e: self.show())
        r.protocol("WM_DELETE_WINDOW", self.quit)

    def _load_settings(self):
        try:
            with open(self.settings_file) as fh:
                folder = json.load(fh).get("folder", "")
        except (OSError, ValueError):
            folder = ""
        if folder and os.path.isdir(folder):
            self.load_folder(folder)

    def quit(self):
        try:
            with open(self.settings_file, "w") as fh:
                json.dump({"folder": self.folder}, fh)
        except OSError:
            pass
        self.root.destroy()

    def choose_folder(self):
        folder = filedialog.askdirectory(initialdir=self.folder or os.path.expanduser("~"))
        if folder:
            self.load_folder(folder)

    def load_folder(self, folder):
        self.folder = folder
        self.files = list_images(folder)
        self.index = 0
        self.show()

    def _go(self, i):
        if self.files:
            self.index = i % len(self.files)
            self.show()

    def next(self): self._go(self.index + 1)
    def prev(self): self._go(self.index - 1)
    def first(self): self._go(0)
    def last(self): self._go(len(self.files) - 1)

    def zoom_in(self):
        self.fit = False
        self.step = min(self.step + 1, len(STEPS) - 1)
        self.show()

    def zoom_out(self):
        self.fit = False
        self.step = max(self.step - 1, 0)
        self.show()

    def actual(self):
        self.fit, self.step = False, ONE_TO_ONE
        self.show()

    def set_fit(self):
        self.fit = True
        self.show()

    def show(self):
        self.canvas.delete("all")
        self.photo = None
        if not self.files:
            msg = "No PNG/GIF/PPM/PGM files here." if self.folder else "Open a folder to begin (O)."
            self.info.set(msg)
            return
        path = self.files[self.index]
        try:
            base = tk.PhotoImage(file=path)
        except tk.TclError as exc:
            self.info.set("%s: cannot load (%s)" % (os.path.basename(path), exc))
            return
        w, h = base.width(), base.height()
        cw, ch = max(self.canvas.winfo_width(), 50), max(self.canvas.winfo_height(), 50)
        if self.fit:
            z, s = fit_step(w, h, cw, ch)
            self.step = STEPS.index((z, s))
        z, s = STEPS[self.step]
        img = base.zoom(z, z) if z > 1 else base
        if s > 1:
            img = img.subsample(s, s)
        self.photo = img
        self.canvas.create_image(cw // 2, ch // 2, image=img)
        pct = int(100 * z / s)
        mode = "fit" if self.fit else "manual"
        size = human_size(os.path.getsize(path))
        self.info.set("%s  |  %d x %d  |  %s  |  %d%% (%s)  |  %d of %d" % (
            os.path.basename(path), w, h, size, pct, mode, self.index + 1, len(self.files)))


def main():
    root = tk.Tk()
    Lumen(root)
    root.mainloop()


if __name__ == "__main__":
    main()
