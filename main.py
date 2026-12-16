import tkinter as tk
from gui import OnetNumberGUI

def main():
    root = tk.Tk()
    app = OnetNumberGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()