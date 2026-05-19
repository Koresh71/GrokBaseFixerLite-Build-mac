import sys, os, platform
IS_WINDOWS = platform.system() == 'Windows'

def resource_path(relative_path):
    try: base_path = sys._MEIPASS
    except Exception: base_path = os.path.abspath('.')
    return os.path.join(base_path, relative_path)

def set_icon_safe(app_obj, icon_path):
    try:
        if IS_WINDOWS:
            app_obj.iconbitmap(resource_path(icon_path))
    except Exception: pass
import tkinter as tk
from tkinter import filedialog, messagebox
import json
import re
import os

# Фирменные цвета Grok
BG_MAIN, ACCENT = "#1c1c1c", "#10b981"

def resource_path(relative_path):
    """ Корректный путь к ресурсам (иконкам) внутри бандла """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def select_file():
    filepath = filedialog.askopenfilename(
        title="Выберите файл grok_source.txt", 
        filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
    )
    if filepath:
        source_file_var.set(filepath)
        lbl_f.config(text=f"Выбран: {os.path.basename(filepath)}")
        btn_start.config(state="normal", bg=ACCENT, fg="black")

def run_lite_conversion():
    input_path = source_file_var.get()
    if not input_path: return
    
    # Определяем папку сохранения (рядом с .app, а не внутри него)
    if getattr(sys, 'frozen', False):
        script_dir = os.path.dirname(sys.executable)
        if sys.platform == 'darwin':
            # На Mac выходим из Contents/MacOS наружу к пользователю
            script_dir = os.path.join(script_dir, "../../..") 
    else:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        
    save_path = os.path.join(script_dir, "grok_prompts.json")
    status_var.set("⏳ Обработка базы Grok...")
    root.update()
    
    try:
        with open(input_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        parts = re.split(r'##\s*([^\n]+)', content)
        final_db = []
        if len(parts) < 2:
            messagebox.showwarning("Внимание", "Метки ## не найдены!")
            return
            
        for i in range(1, len(parts), 2):
            cat_name = parts[i].strip()
            cat_name = re.sub(r'(?i)^КАТЕГОРИЯ\s*\d+:\s*', '', cat_name).strip()
            status_var.set(f"📂 Категория: {cat_name[:30]}...")
            root.update()
            cat_content = parts[i+1]
            blocks = re.split(r'\n(?=\d+\.\s)', "\n" + cat_content)
            for block in blocks:
                if not block.strip(): continue
                t_m = re.search(r'\d+\.\s*([^\n]+)', block)
                d_m = re.search(r'Описание:\s*([^\n]+)', block)
                p_m = re.search(r'Промпт:\s*(.+)', block, re.DOTALL)
                if t_m and p_m:
                    name_val = t_m.group(1).strip()
                    desc_val = d_m.group(1).strip() if d_m else ""
                    item = {
                        "category": cat_name, "category_en": cat_name,
                        "name": name_val, "desc_ru": desc_val, "desc_en": desc_val,
                        "prompt": p_m.group(1).strip()
                    }
                    final_db.append(item)
                    
        with open(save_path, "w", encoding="utf-8") as f:
            json.dump(final_db, f, ensure_ascii=False, indent=4)
        status_var.set("✅ ГОТОВО! БАЗА GROK СОХРАНЕНА")
        messagebox.showinfo("IK Designs", f"Успешно!\nФайл: grok_prompts.json\nЭффектов: {len(final_db)}")
    except Exception as e:
        status_var.set("❌ ОШИБКА")
        messagebox.showerror("Ошибка", f"Сбой: {str(e)}")
    finally:
        btn_start.config(state="normal", bg=ACCENT, fg="black")

root = tk.Tk()
root.title("Grok Base Fixer Lite v1.0")

# Настройка иконки
try:
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('ikdesigns.fixer.1')
        set_icon_safe(root, "logo.ico")
    # На Mac иконка подхватится из icns при сборке
except:
    pass

root.geometry("600x450")
root.configure(bg=BG_MAIN)
root.resizable(False, False)

# Центрирование
root.update_idletasks()
x = (root.winfo_screenwidth() // 2) - (600 // 2)
y = (root.winfo_screenheight() // 2) - (450 // 2)
root.geometry(f"+{x}+{y}")

source_file_var = tk.StringVar()
status_var = tk.StringVar(value="Выберите файл grok_source.txt")

tk.Label(root, text="🛠 Grok Base Fixer Lite", font=("Helvetica", 26, "bold"), bg=BG_MAIN, fg=ACCENT).pack(pady=(40, 5))
tk.Label(root, text="АВТОНОМНАЯ ВЕРСИЯ IK DESIGNS", font=("Helvetica", 10), bg=BG_MAIN, fg="#94a3b8").pack(pady=(0, 30))

btn_select = tk.Button(root, text="📂 ВЫБРАТЬ GROK_SOURCE.TXT", font=("Helvetica", 12, "bold"), bg="#262626", fg="white", highlightbackground=BG_MAIN, width=30, command=select_file)
btn_select.pack(pady=5)

lbl_f = tk.Label(root, text="Файл не выбран", bg=BG_MAIN, fg="#64748b", font=("Monaco", 10))
lbl_f.pack(pady=(0, 25))

btn_start = tk.Button(root, text="🚀 СОЗДАТЬ БАЗУ (JSON)", font=("Helvetica", 14, "bold"), bg="#333333", fg="white", highlightbackground=BG_MAIN, width=25, state="disabled", command=run_lite_conversion)
btn_start.pack(pady=5)

status_frame = tk.Frame(root, bg=BG_MAIN, height=80)
status_frame.pack(fill="x", side="bottom", pady=20)

lbl_status = tk.Label(status_frame, textvariable=status_var, font=("Helvetica", 11), bg=BG_MAIN, fg="#d1fae5", justify="center", wraplength=550)
lbl_status.pack(expand=True)

root.mainloop()