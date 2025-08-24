import tkinter as tk
from GUI import RestaurantGUI

if __name__ == '__main__':
    root = tk.Tk()
    root.geometry("1080x720")
    app = RestaurantGUI(root)
    root.mainloop()

