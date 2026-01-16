# ==================================================
# 匯入需要用到的模組
# ==================================================

# tkinter：Python 內建的 GUI 視窗套件
import tkinter as tk

# ttk：美化版的 GUI 元件（按鈕、表格等）
# messagebox：跳出提示視窗（警告、確認）
from tkinter import ttk, messagebox

# json：用來儲存與讀取任務資料
import json

# os：用來檢查檔案是否存在
import os


# ==================================================
# 任務資料檔案名稱
# 所有任務都會存在這個 json 檔
# ==================================================

DATA_FILE = "tasks.json"


# ==================================================
# 任務資料處理相關函式
# ==================================================

def load_tasks():
    """
    從 tasks.json 載入任務資料
    - 如果檔案不存在，回傳空清單
    - 如果檔案損壞，顯示錯誤訊息並回傳空清單
    """
    if not os.path.exists(DATA_FILE):
        return []

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, IOError):
        messagebox.showerror("錯誤", "任務資料檔案損壞，已重新建立")
        return []


def save_tasks(tasks):
    """
    將目前的任務清單存回 tasks.json
    ensure_ascii=False：避免中文亂碼
    indent=4：讓檔案排版整齊、方便閱讀
    """
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, ensure_ascii=False, indent=4)


# ==================================================
# 主程式（GUI 介面）
# ==================================================

class TodoApp:
    """
    TodoApp 類別：
    - 負責整個視窗的建立
    - 管理任務資料
    - 處理所有按鈕與功能
    """

    def __init__(self, root):
        # 建立主視窗
        self.root = root
        self.root.title("智慧待辦事項管理系統")
        self.root.geometry("900x520")
        self.root.configure(bg="#f4f6f9")

        # 載入任務資料
        self.tasks = load_tasks()

        # 記錄目前是否正在編輯任務（None = 沒有）
        self.edit_index = None

        # -------- 排序狀態 --------
        # 用來記錄排序方向（True / False）
        self.priority_reverse = False
        self.status_reverse = False
        self.title_reverse = False

        # 建立畫面
        self.create_ui()

        # 顯示任務到表格
        self.refresh_table()

    # ==================================================
    # 建立 UI 介面
    # ==================================================

    def create_ui(self):
        # -------- 標題 --------
        tk.Label(
            self.root,
            text="智慧待辦事項管理系統",
            font=("Segoe UI", 18, "bold"),
            bg="#f4f6f9",
            fg="#2c3e50"
        ).pack(pady=10)

        # -------- 主容器 --------
        container = tk.Frame(self.root, bg="#f4f6f9")
        container.pack(fill="both", expand=True, padx=10)

        # ==================================================
        # 左側：任務表格
        # ==================================================
        left = tk.Frame(container, bg="#f4f6f9")
        left.pack(side="left", fill="both", expand=True)

        # 定義表格欄位
        columns = ("title", "category", "priority", "status", "note")

        # 建立表格（Treeview）
        self.tree = ttk.Treeview(left, columns=columns, show="headings")

        # 表格標題（可點擊排序）
        self.tree.heading("title", text="任務名稱", command=self.sort_by_title)
        self.tree.heading("category", text="分類")
        self.tree.heading("priority", text="優先度", command=self.sort_by_priority)
        self.tree.heading("status", text="狀態", command=self.sort_by_status)
        self.tree.heading("note", text="備註")

        # 設定欄位寬度
        self.tree.column("title", width=160)
        self.tree.column("category", width=80)
        self.tree.column("priority", width=80)
        self.tree.column("status", width=80)
        self.tree.column("note", width=260)

        self.tree.pack(fill="both", expand=True)

        # ==================================================
        # 右側：操作區
        # ==================================================
        right = tk.Frame(container, bg="#f4f6f9")
        right.pack(side="right", fill="y", padx=10)

        # 任務名稱輸入
        tk.Label(right, text="任務名稱").pack(anchor="w")
        self.title_entry = tk.Entry(right, width=30)
        self.title_entry.pack()

        # 任務分類選單
        tk.Label(right, text="分類").pack(anchor="w", pady=(5, 0))
        self.category_box = ttk.Combobox(
            right, values=["學業", "工作", "生活"], state="readonly"
        )
        self.category_box.pack()

        # 優先度選單
        tk.Label(right, text="優先度").pack(anchor="w", pady=(5, 0))
        self.priority_box = ttk.Combobox(
            right, values=["高", "中", "低"], state="readonly"
        )
        self.priority_box.pack()

        # 備註輸入
        tk.Label(right, text="備註").pack(anchor="w", pady=(5, 0))
        self.note_entry = tk.Entry(right, width=30)
        self.note_entry.pack()

        # 新增 / 儲存按鈕
        self.add_btn = ttk.Button(right, text="新增任務", command=self.add_task)
        self.add_btn.pack(fill="x", pady=6)

        # 其他操作按鈕
        ttk.Button(right, text="編輯任務", command=self.edit_task).pack(fill="x", pady=4)
        ttk.Button(right, text="標記完成 / 取消", command=self.toggle_done).pack(fill="x", pady=4)
        ttk.Button(right, text="刪除任務", command=self.delete_task).pack(fill="x", pady=4)

        ttk.Separator(right).pack(fill="x", pady=10)

        # 排序按鈕
        ttk.Label(right, text="排序").pack(anchor="w")
        ttk.Button(right, text="依優先度", command=self.sort_by_priority).pack(fill="x")
        ttk.Button(right, text="依狀態", command=self.sort_by_status).pack(fill="x")
        ttk.Button(right, text="依名稱", command=self.sort_by_title).pack(fill="x")

    # ==================================================
    # 任務顯示與基本功能
    # ==================================================

    def refresh_table(self):
        """重新整理表格內容"""
        self.tree.delete(*self.tree.get_children())
        for task in self.tasks:
            self.tree.insert("", "end", values=(
                task["title"],
                task["category"],
                task["priority"],
                "已完成" if task["done"] else "未完成",
                task["note"]
            ))

    def get_selected_index(self):
        """取得目前被選取的任務索引"""
        selected = self.tree.selection()
        if not selected:
            return None
        return self.tree.index(selected[0])

    def add_task(self):
        """新增任務 或 儲存編輯後的任務"""
        title = self.title_entry.get().strip()
        category = self.category_box.get()
        priority = self.priority_box.get()
        note = self.note_entry.get().strip()

        # 防呆檢查
        if not title or not category or not priority:
            messagebox.showwarning("錯誤", "請完整填寫任務資料")
            return

        # 編輯模式
        if self.edit_index is not None:
            self.tasks[self.edit_index].update({
                "title": title,
                "category": category,
                "priority": priority,
                "note": note
            })
            self.edit_index = None
            self.add_btn.config(text="新增任務")
        else:
            # 新增模式
            self.tasks.append({
                "title": title,
                "category": category,
                "priority": priority,
                "note": note,
                "done": False
            })

        save_tasks(self.tasks)
        self.refresh_table()
        self.clear_inputs()

    def edit_task(self):
        """將選取的任務載入到輸入欄位"""
        idx = self.get_selected_index()
        if idx is None:
            messagebox.showwarning("提醒", "請先選擇任務")
            return

        task = self.tasks[idx]
        self.edit_index = idx

        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, task["title"])
        self.category_box.set(task["category"])
        self.priority_box.set(task["priority"])
        self.note_entry.delete(0, tk.END)
        self.note_entry.insert(0, task["note"])

        self.add_btn.config(text="儲存變更")

    def toggle_done(self):
        """切換任務完成 / 未完成"""
        idx = self.get_selected_index()
        if idx is None:
            return
        self.tasks[idx]["done"] = not self.tasks[idx]["done"]
        save_tasks(self.tasks)
        self.refresh_table()

    def delete_task(self):
        """刪除任務（含確認）"""
        idx = self.get_selected_index()
        if idx is None:
            return
        if messagebox.askyesno("確認刪除", "確定要刪除這個任務嗎？"):
            self.tasks.pop(idx)
            save_tasks(self.tasks)
            self.refresh_table()

    def clear_inputs(self):
        """清空所有輸入欄位"""
        self.title_entry.delete(0, tk.END)
        self.note_entry.delete(0, tk.END)
        self.category_box.set("")
        self.priority_box.set("")

    # ==================================================
    # 排序功能（加分重點）
    # ==================================================

    def sort_by_priority(self):
        """
        依照：
        1. 是否完成
        2. 優先度（高 → 中 → 低）
        3. 任務名稱
        進行排序，並可切換升冪 / 降冪
        """
        order = {"高": 0, "中": 1, "低": 2}
        self.tasks.sort(
            key=lambda x: (x["done"], order.get(x["priority"], 3), x["title"]),
            reverse=self.priority_reverse
        )
        self.priority_reverse = not self.priority_reverse
        save_tasks(self.tasks)
        self.refresh_table()

    def sort_by_status(self):
        """依完成狀態排序（未完成在前）"""
        self.tasks.sort(
            key=lambda x: (x["done"], x["title"]),
            reverse=self.status_reverse
        )
        self.status_reverse = not self.status_reverse
        save_tasks(self.tasks)
        self.refresh_table()

    def sort_by_title(self):
        """依任務名稱排序（未完成優先）"""
        self.tasks.sort(
            key=lambda x: (x["done"], x["title"]),
            reverse=self.title_reverse
        )
        self.title_reverse = not self.title_reverse
        save_tasks(self.tasks)
        self.refresh_table()


# ==================================================
# 程式進入點
# ==================================================

if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()
