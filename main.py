
import time
import tkinter as tk

import keyboard
import pyperclip
import win32api
import win32con
import win32gui


target_hwnd = None
previous_pressed = False
selecting = False

WAIT_TIME = 0.2


def select_window():
    global previous_pressed
    global selecting

    if selecting:
        return

    selecting = True
    previous_pressed = True

    status_label.config(text="入力先をクリックしてください")

    root.after(10, monitor_click)


def monitor_click():
    global target_hwnd
    global previous_pressed
    global selecting

    pressed = bool(
        win32api.GetAsyncKeyState(win32con.VK_LBUTTON)
        & 0x8000
    )

    if pressed and not previous_pressed:
        pos = win32gui.GetCursorPos()
        hwnd = win32gui.WindowFromPoint(pos)

        root_hwnd = win32gui.GetAncestor(
            hwnd, win32con.GA_ROOT
        )

        own_hwnd = win32gui.GetAncestor(
            root.winfo_id(), win32con.GA_ROOT
        )

        if root_hwnd and root_hwnd != own_hwnd:
            target_hwnd = root_hwnd
            title = win32gui.GetWindowText(target_hwnd)

            target_label.config(text=title)
            status_label.config(text="入力先を設定しました")

            print("Window handle:", target_hwnd)
            print("Window title:", title)

            selecting = False
            return

    previous_pressed = pressed

    root.after(10, monitor_click)


def activate_window(hwnd):
    win32gui.SetForegroundWindow(hwnd)

    time.sleep(WAIT_TIME)

    if win32gui.GetForegroundWindow() != hwnd:
        raise RuntimeError("ウィンドウのアクティブ化に失敗しました")


def send_text(text):
    if selecting:
        status_label.config(text="入力先を指定してください")
        return

    if target_hwnd is None:
        status_label.config(text="入力先が設定されていません")
        return

    if not win32gui.IsWindow(target_hwnd):
        status_label.config(text="入力先が存在しません")
        return

    # 現在のウィンドウを記憶
    original_hwnd = win32gui.GetForegroundWindow()

    suffix = suffix_var.get()
    status = "送信要求完了"

    try:
        # クリップボードに文字列を格納
        pyperclip.copy(text)

        # 入力先をアクティブ化
        activate_window(target_hwnd)

        # Ctrl+Vで貼り付け
        keyboard.send("ctrl+v")

        time.sleep(WAIT_TIME)

        # 入力先が変わっていないことを確認
        if win32gui.GetForegroundWindow() != target_hwnd:
            raise RuntimeError("入力先が切り替わりました")

        # 末尾キーを送信
        if suffix == "enter":
            keyboard.send("enter")

        elif suffix == "tab":
            keyboard.send("tab")

        time.sleep(WAIT_TIME)

    except Exception as e:
        status = f"送信失敗: {e}"

    finally:
        # 元のウィンドウをアクティブ化
        try:
            if win32gui.IsWindow(original_hwnd):
                activate_window(original_hwnd)
            else:
                raise RuntimeError("元のウィンドウが存在しません")

        except Exception as e:
            status += f" / 復帰失敗: {e}"

    status_label.config(text=status)


# メインウィンドウ
root = tk.Tk()
root.title("文字入力テスト")
root.geometry("400x260")


# 入力先ウィンドウの表示
target_label = tk.Label(
    root,
    text="入力先：未設定",
    font=("", 12),
)
target_label.pack(pady=10)


# ウィンドウ指定ボタン
tk.Button(
    root,
    text="ウィンドウの指定",
    command=select_window,
    width=25,
).pack(pady=5)


# 末尾文字の選択
suffix_var = tk.StringVar(value="none")

suffix_frame = tk.LabelFrame(root, text="末尾文字")
suffix_frame.pack(padx=10, pady=10)

tk.Radiobutton(
    suffix_frame,
    text="末尾なし",
    variable=suffix_var,
    value="none",
).pack(side=tk.LEFT, padx=5)

tk.Radiobutton(
    suffix_frame,
    text="末尾ENTER",
    variable=suffix_var,
    value="enter",
).pack(side=tk.LEFT, padx=5)

tk.Radiobutton(
    suffix_frame,
    text="末尾TAB",
    variable=suffix_var,
    value="tab",
).pack(side=tk.LEFT, padx=5)


# 文字入力ボタン
button_frame = tk.Frame(root)
button_frame.pack(pady=10)

tk.Button(
    button_frame,
    text="Hello",
    command=lambda: send_text("Hello"),
    width=12,
).pack(side=tk.LEFT, padx=5)

tk.Button(
    button_frame,
    text="GoodBye",
    command=lambda: send_text("GoodBye"),
    width=12,
).pack(side=tk.LEFT, padx=5)


# ステータス表示
status_label = tk.Label(root, text="待機中")
status_label.pack(pady=10)


root.mainloop()
