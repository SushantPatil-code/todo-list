import tkinter as tk
from tkinter import messagebox, simpledialog
import sqlite3
import os

DB_FILE = "tasks.db"


class ToDoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("📝 Simple To-Do List")
        self.root.geometry("420x460")
        self.root.resizable(False, False)
        self.root.configure(bg="#f0f0f0")

        # Connect to SQLite
        self.conn = sqlite3.connect(DB_FILE)
        self.cursor = self.conn.cursor()
        self.create_table()

        # UI Setup
        tk.Label(
            root, text="My To-Do List", font=("Arial", 16, "bold"), bg="#f0f0f0"
        ).pack(pady=10)

        self.listbox = tk.Listbox(
            root,
            width=50,
            height=15,
            font=("Arial", 11),
            bg="white",
            selectmode=tk.SINGLE,
        )
        self.listbox.pack(pady=10)

        self.task_entry = tk.Entry(root, width=35, font=("Arial", 12))
        self.task_entry.pack(pady=5)

        btn_frame = tk.Frame(root, bg="#f0f0f0")
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Add Task", width=12, command=self.add_task).grid(
            row=0, column=0, padx=5
        )
        tk.Button(btn_frame, text="Edit Task", width=12, command=self.edit_task).grid(
            row=0, column=1, padx=5
        )
        tk.Button(
            btn_frame, text="Delete Task", width=12, command=self.delete_task
        ).grid(row=0, column=2, padx=5)
        tk.Button(
            btn_frame, text="Clear All", width=12, command=self.clear_tasks
        ).grid(row=1, column=0, columnspan=3, pady=10)

        tk.Button(
            root,
            text="Quit",
            width=12,
            bg="#e74c3c",
            fg="white",
            command=self.quit_app,
        ).pack(pady=5)

        self.load_tasks()

    # -----------------------------
    # Database Handling
    # -----------------------------
    def create_table(self):
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task TEXT NOT NULL
            )
            """
        )
        self.conn.commit()

    def load_tasks(self):
        self.listbox.delete(0, tk.END)
        self.cursor.execute("SELECT task FROM tasks")
        rows = self.cursor.fetchall()
        for row in rows:
            self.listbox.insert(tk.END, row[0])

    def add_task(self):
        task = self.task_entry.get().strip()
        if not task:
            messagebox.showwarning("Warning", "Please enter a task.")
            return
        self.cursor.execute("INSERT INTO tasks (task) VALUES (?)", (task,))
        self.conn.commit()
        self.load_tasks()
        self.task_entry.delete(0, tk.END)

    def delete_task(self):
        try:
            index = self.listbox.curselection()[0]
            task = self.listbox.get(index)
            self.cursor.execute("DELETE FROM tasks WHERE task=?", (task,))
            self.conn.commit()
            self.load_tasks()
            messagebox.showinfo("Deleted", f"Task deleted: {task}")
        except IndexError:
            messagebox.showwarning("Warning", "Select a task to delete.")

    def edit_task(self):
        try:
            index = self.listbox.curselection()[0]
            old_task = self.listbox.get(index)
            new_task = simpledialog.askstring(
                "Edit Task", "Update the task:", initialvalue=old_task
            )
            if new_task and new_task.strip():
                self.cursor.execute(
                    "UPDATE tasks SET task=? WHERE task=?", (new_task.strip(), old_task)
                )
                self.conn.commit()
                self.load_tasks()
        except IndexError:
            messagebox.showwarning("Warning", "Select a task to edit.")

    def clear_tasks(self):
        if messagebox.askyesno(
            "Confirm", "Are you sure you want to clear all tasks?"
        ):
            self.cursor.execute("DELETE FROM tasks")
            self.conn.commit()
            self.load_tasks()

    def quit_app(self):
        self.conn.close()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = ToDoApp(root)
    root.mainloop()
