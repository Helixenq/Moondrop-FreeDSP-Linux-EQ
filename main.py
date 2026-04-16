import tkinter as tk

from gui.main_window import FreeDSPApp


def main():
    root = tk.Tk()
    app = FreeDSPApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
