import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import ImageTk, Image
from client_handler import handler
import socket
import os
import matplotlib

matplotlib.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]

window = tk.Tk()
window.title("学生信息管理系统")
window.geometry("800x700")
window.configure(bg="white")

style = ttk.Style()
style.theme_use("default")

style.configure("White.TFrame", background="white")
style.configure("White.TLabelframe", background="white")
style.configure("White.TLabelframe.Label", background="white", font=("微软雅黑", 10))
style.configure("White.TLabel", background="white", font=("微软雅黑", 10))
style.configure("White.TRadiobutton", background="white", font=("微软雅黑", 10))

# Canvas + Scrollbar
canvas = tk.Canvas(window, bg="white", highlightthickness=0)
scrollbar = ttk.Scrollbar(window, orient="vertical", command=canvas.yview)
canvas.configure(yscrollcommand=scrollbar.set)

scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

main_frame = ttk.Frame(canvas, padding=20, style="White.TFrame")
canvas_window = canvas.create_window((0, 0), window=main_frame, anchor="nw")

def on_frame_configure(event):
    canvas.configure(scrollregion=canvas.bbox("all"))

def on_canvas_resize(event):
    canvas.itemconfig(canvas_window, width=event.width)

main_frame.bind("<Configure>", on_frame_configure)
canvas.bind("<Configure>", on_canvas_resize)

def on_mousewheel(event):
    canvas.yview_scroll(int(-event.delta / 120), "units")

canvas.bind_all("<MouseWheel>", on_mousewheel)

ttk.Label(
    main_frame,
    text="学生信息管理系统",
    font=("微软雅黑", 16, "bold"),
    style="White.TLabel"
).pack(pady=10)

# 操作选择
operation_frame = ttk.LabelFrame(
    main_frame, text="操作选择", padding=10, style="White.TLabelframe"
)
operation_frame.pack(fill=tk.X, pady=10)

tk_method = tk.StringVar()

# 学生信息
input_frame = ttk.LabelFrame(
    main_frame, text="学生信息", padding=10, style="White.TLabelframe"
)
input_frame.pack(fill=tk.X, pady=10)

tk_id = tk.StringVar()
tk_name = tk.StringVar()

row1 = ttk.Frame(input_frame, style="White.TFrame")
row1.pack(fill=tk.X, pady=5)
ttk.Label(row1, text="学号:", width=10, style="White.TLabel").pack(side=tk.LEFT)
ttk.Entry(row1, textvariable=tk_id).pack(side=tk.LEFT, fill=tk.X, expand=True)

row2 = ttk.Frame(input_frame, style="White.TFrame")
row2.pack(fill=tk.X, pady=5)
ttk.Label(row2, text="姓名:", width=10, style="White.TLabel").pack(side=tk.LEFT)
ttk.Entry(row2, textvariable=tk_name).pack(side=tk.LEFT, fill=tk.X, expand=True)

# 照片上传
photo_frame = ttk.LabelFrame(
    main_frame, text="照片上传", padding=10, style="White.TLabelframe"
)
photo_frame.pack(fill=tk.X, pady=10)

file_path = []
get_img = []

photo_path_label = ttk.Label(
    photo_frame, text="未选择照片", foreground="gray", style="White.TLabel"
)
photo_path_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

def add_file():
    file_path.clear()
    get_img.clear()

    f = filedialog.askopenfilename(
        title="选择照片",
        filetypes=[("图片文件", "*.jpg;*.jpeg;*.png;*.bmp")]
    )
    if not f:
        return

    file_path.append(f)
    photo_path_label.config(text=os.path.basename(f), foreground="black")

    try:
        img = Image.open(f)
        img.thumbnail((200, 200))
        tk_img = ImageTk.PhotoImage(img)
        get_img.append(tk_img)
        preview_label.config(image=tk_img, text="")
        preview_label.image = tk_img
    except Exception as e:
        messagebox.showerror("错误", f"图片预览失败: {e}")

ttk.Button(photo_frame, text="选择照片", command=add_file).pack(side=tk.RIGHT)

# 预览区
preview_frame = ttk.LabelFrame(
    main_frame, text="照片预览", padding=10, style="White.TLabelframe"
)
preview_frame.pack(fill=tk.BOTH, expand=True, pady=10)

preview_label = ttk.Label(
    preview_frame, text="暂无图片", style="White.TLabel"
)
preview_label.pack(pady=20)

# 操作结果
result_frame = ttk.LabelFrame(
    main_frame, text="操作结果", padding=10, style="White.TLabelframe"
)
result_frame.pack(fill=tk.BOTH, expand=True, pady=10)

result_text = tk.StringVar()
ttk.Label(
    result_frame, textvariable=result_text, justify=tk.LEFT, style="White.TLabel"
).pack(anchor="w")

# 清空函数
def clear_all_inputs():
    tk_id.set("")
    tk_name.set("")

    file_path.clear()
    get_img.clear()
    photo_path_label.config(text="未选择照片", foreground="gray")

    preview_label.config(image="", text="暂无图片")
    preview_label.image = None

    result_text.set("")

# 操作单选按钮
for text, value in [
    ("查询学生信息", "get"),
    ("添加新学生", "add"),
    ("删除学生", "delete"),
    ("更新学生信息", "update"),
]:
    ttk.Radiobutton(
        operation_frame,
        text=text,
        variable=tk_method,
        value=value,
        style="White.TRadiobutton",
        command=clear_all_inputs
    ).pack(side=tk.LEFT, padx=15)

def generate_info_dict():
    instr = tk_method.get()
    if not tk_id.get():
        return None

    data = {"id": tk_id.get()}

    if tk_name.get():
        data["name"] = tk_name.get()

    if file_path and instr in ("add", "update"):
        with open(file_path[-1], "rb") as f:
            data["photo"] = f.read()
        data["val_photo"] = "1"
    else:
        data["val_photo"] = "0"

    return data

def run():
    instr = tk_method.get()
    if not instr:
        messagebox.showerror("错误", "请选择操作类型")
        return

    info = generate_info_dict()
    if info is None:
        messagebox.showerror("错误", "信息不完整")
        return

    sc, ret = handler(instr, info, s)

    if sc != "OK":
        result_text.set(f"操作失败: {sc}")
        return

    if instr == "get" and ret:
        result_text.set(f"学号: {ret['id']}\n姓名: {ret['name']}")
        try:
            with open("tmp.jpg", "wb") as f:
                f.write(ret["photo"])
            img = Image.open("tmp.jpg")
            img.thumbnail((200, 200))
            tk_img = ImageTk.PhotoImage(img)
            get_img.append(tk_img)
            preview_label.config(image=tk_img, text="")
            preview_label.image = tk_img
        except:
            preview_label.config(text="图片加载失败")
    else:
        result_text.set("操作成功")

# 执行按钮
ttk.Button(main_frame, text="执行操作", command=run).pack(pady=10, anchor="e")

# 服务器连接
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    s.connect(("127.0.0.1", 8998))
except Exception as e:
    messagebox.showerror("连接错误", str(e))

window.mainloop()
