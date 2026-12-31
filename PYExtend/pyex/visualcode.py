import sys
import tkinter as tk
from tkinter import ttk, messagebox
from contextlib import contextmanager
import os


# =====================================
# VISUALCODE - N14C
# =====================================

window = None

pages = {}
current_page = None
visible_page = None
page_history = []
layout_stack = []


# =====================================
# APPLICATION
# =====================================

def _ensure_window():
    global window

    if window is None:
        window = tk.Tk()

    return window


def _get_background(widget):
    try:
        return widget.cget("bg")
    except tk.TclError:
        return "SystemButtonFace"


def get_parent():
    root = _ensure_window()

    if layout_stack:
        return layout_stack[-1]

    if current_page is not None:
        return pages[current_page]

    return root



# =====================================
# PAGE SYSTEM
# =====================================

@contextmanager
def page(name):
    global current_page

    root = _ensure_window()

    if name not in pages:
        pages[name] = tk.Frame(
            root,
            bg=root.cget("bg")
        )

    previous_page = current_page
    current_page = name

    try:
        yield
    finally:
        current_page = previous_page


def showpage(name):
    global visible_page

    if name not in pages:
        print("Visualcode: Page not found:", name)
        return

    if visible_page is not None and visible_page != name:
        page_history.append(visible_page)

    for frame in pages.values():
        frame.pack_forget()

    pages[name].pack(fill="both", expand=True)
    visible_page = name


def winback(text="Back"):
    def go_back():
        global visible_page

        if not page_history:
            return

        previous = page_history.pop()

        for frame in pages.values():
            frame.pack_forget()

        pages[previous].pack(fill="both", expand=True)
        visible_page = previous

    return button(text, go_back)


# =====================================
# WINDOW COMMANDS
# =====================================

def winname(name):
    _ensure_window().title(name)


def winsize(width, height):
    _ensure_window().geometry(f"{width}x{height}")


def winbackground(color):
    parent = get_parent()
    parent.configure(bg=color)

    if parent == window:
        for frame in pages.values():
            frame.configure(bg=color)



# =====================================
# PICTURES AND ICONS
# =====================================

def _image_path(path):
    if os.path.isabs(path):
        return path

    project_directory = os.path.dirname(
        os.path.abspath(sys.argv[0])
    )

    return os.path.join(project_directory, path)


def winpic(path, width=200, height=150):
    location = _image_path(path)

    if not os.path.isfile(location):
        print("Visualcode: Picture not found:", location)
        return

    picture = tk.PhotoImage(file=location)

    factor = max(
        1,
        (picture.width() + width - 1) // width,
        (picture.height() + height - 1) // height
    )

    picture = picture.subsample(factor, factor)

    parent = get_parent()

    label = tk.Label(
        parent,
        image=picture,
        bg=_get_background(parent)
    )

    label.image = picture
    label.pack(pady=8)

    return label


def winicon(path):
    root = _ensure_window()
    location = _image_path(path)

    if not os.path.isfile(location):
        print("Visualcode: Icon not found:", location)
        return

    picture = tk.PhotoImage(file=location)

    root.iconphoto(True, picture)
    root.icon_image = picture


# =====================================
# TEXT
# =====================================

def winprint(text, size=12, color="black"):
    parent = get_parent()

    label = tk.Label(
        parent,
        text=str(text),
        font=("Arial", size),
        fg=color,
        bg=_get_background(parent),
        wraplength=450,
        justify="left"
    )

    label.pack(pady=8)
    return label


# =====================================
# BUTTONS
# =====================================

def button(text, action=None):
    btn = ttk.Button(
        get_parent(),
        text=text,
        command=action
    )

    btn.pack(pady=8)
    return btn


# =====================================
# TEXT INPUT
# =====================================

def wininput(prompt=None, width=25):
    parent = get_parent()

    if prompt:
        winprint(prompt)

    entry = ttk.Entry(
        parent,
        width=width
    )

    entry.pack(pady=8)
    return entry


# =====================================
# CHECKBOX
# =====================================

def wincheck(text, default=False):
    variable = tk.BooleanVar(value=default)

    checkbox = ttk.Checkbutton(
        get_parent(),
        text=text,
        variable=variable
    )

    checkbox.pack(pady=8)
    variable.widget = checkbox

    return variable


# =====================================
# MESSAGE BOXES
# =====================================

def winmessage(text, title="Visualcode"):
    return messagebox.showinfo(
        title, str(text), parent=_ensure_window()
    )


def winerror(text, title="Error"):
    return messagebox.showerror(
        title, str(text), parent=_ensure_window()
    )


def winconfirm(text, title="Confirm"):
    return messagebox.askyesno(
        title, str(text), parent=_ensure_window()
    )


# =====================================
# LAYOUT
# =====================================

@contextmanager
def winrow():
    parent = get_parent()

    frame = tk.Frame(
        parent,
        bg=_get_background(parent)
    )

    frame.pack(pady=8)
    layout_stack.append(frame)

    try:
        yield
    finally:
        layout_stack.pop()


@contextmanager
def winsection(title):
    section = tk.LabelFrame(
        get_parent(),
        text=title,
        padx=12,
        pady=8
    )

    section.pack(fill="x", padx=12, pady=8)
    layout_stack.append(section)

    try:
        yield
    finally:
        layout_stack.pop()


def wincenter(widget):
    widget.pack_configure(anchor="center")
    return widget


# =====================================
# KEYBOARD EVENTS
# =====================================

def winkey(key, action):
    _ensure_window().bind_all(
        key,
        lambda event: action()
    )

def windestroy():
    global window

    if window is not None:
        root = window
        window = None
        root.after(0, root.destroy)
# =====================================
# START APPLICATION
# =====================================

def dot():
    _ensure_window().mainloop()


# =====================================
# PUBLIC COMMANDS
# =====================================

__all__ = [
    "page",
    "showpage",
    "winback",
    "winname",
    "winsize",
    "winbackground",
    "winpic",
    "winicon",
    "winprint",
    "button",
    "wininput",
    "wincheck",
    "winmessage",
    "winerror",
    "winconfirm",
    "winrow",
    "winsection",
    "wincenter",
    "winkey",
    "dot",
    "windestroy"
]


# =====================================
# N14C - 2026
# =====================================
