"""
屏幕连点器 - Screen Auto Clicker
适用于 Windows 11
作者: Tio-Plato-YP
"""

import tkinter as tk
from tkinter import messagebox
import threading
import time
import pyautogui
import sys
import os

# PyAutoGUI 安全设置
pyautogui.FAILSAFE = True  # 鼠标移到左上角立即停止

# 全局状态
is_running = False
click_thread = None
stop_event = threading.Event()


def get_resource_path(relative_path):
    """获取资源文件路径（兼容打包后的 exe）"""
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)


class AutoClicker:
    def __init__(self, root):
        self.root = root
        self.root.title("屏幕连点器 v1.0")
        self.root.geometry("420x520")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")

        # 变量
        self.click_type = tk.StringVar(value="left")
        self.click_mode = tk.StringVar(value="current")
        self.interval = tk.DoubleVar(value=0.1)
        self.click_count = tk.IntVar(value=0)
        self.total_clicks = tk.IntVar(value=10)
        self.pos_x = tk.IntVar(value=100)
        self.pos_y = tk.IntVar(value=100)
        self.is_running = False
        self.current_clicks = 0

        self._build_ui()

    def _build_ui(self):
        bg = "#1e1e2e"
        fg = "#cdd6f4"
        accent = "#89b4fa"
        btn_bg = "#313244"
        btn_fg = "#cdd6f4"

        title = tk.Label(
            self.root, text="🖱️ 屏幕连点器",
            font=("Segoe UI", 18, "bold"),
            bg=bg, fg=accent
        )
        title.pack(pady=(18, 4))

        subtitle = tk.Label(
            self.root, text="Windows 11 适用",
            font=("Segoe UI", 9),
            bg=bg, fg="#6c7086"
        )
        subtitle.pack(pady=(0, 14))

        # --- 点击类型 ---
        frame_type = tk.Frame(self.root, bg=bg)
        frame_type.pack(fill="x", padx=24, pady=4)
        tk.Label(frame_type, text="点击类型", font=("Segoe UI", 10), bg=bg, fg=fg).pack(anchor="w")
        frame_type_btn = tk.Frame(frame_type, bg=bg)
        frame_type_btn.pack(anchor="w", pady=(4, 0))
        for val, txt in [("left", "左键"), ("right", "右键"), ("double", "双击")]:
            tk.Radiobutton(
                frame_type_btn, text=txt, variable=self.click_type, value=val,
                font=("Segoe UI", 10), bg=bg, fg=fg, activebackground=bg,
                selectcolor="#313244"
            ).pack(side="left", padx=(0, 14))

        # --- 点击模式 ---
        frame_mode = tk.Frame(self.root, bg=bg)
        frame_mode.pack(fill="x", padx=24, pady=4)
        tk.Label(frame_mode, text="点击位置", font=("Segoe UI", 10), bg=bg, fg=fg).pack(anchor="w")
        frame_mode_btn = tk.Frame(frame_mode, bg=bg)
        frame_mode_btn.pack(anchor="w", pady=(4, 0))
        for val, txt in [("current", "当前位置"), ("fixed", "指定坐标")]:
            tk.Radiobutton(
                frame_mode_btn, text=txt, variable=self.click_mode, value=val,
                font=("Segoe UI", 10), bg=bg, fg=fg, activebackground=bg,
                selectcolor="#313244"
            ).pack(side="left", padx=(0, 14))

        # --- 坐标输入 ---
        frame_pos = tk.Frame(self.root, bg=bg)
        frame_pos.pack(fill="x", padx=24, pady=4)
        tk.Label(frame_pos, text="坐标 X / Y（仅指定坐标时生效）",
                 font=("Segoe UI", 9), bg=bg, fg="#6c7086").pack(anchor="w")
        frame_pos_input = tk.Frame(frame_pos, bg=bg)
        frame_pos_input.pack(anchor="w", pady=(4, 0))
        tk.Label(frame_pos_input, text="X:", font=("Segoe UI", 11), bg=bg, fg=fg).pack(side="left")
        tk.Entry(frame_pos_input, textvariable=self.pos_x, width=8,
                 font=("Segoe UI", 11), bg="#313244", fg="#cdd6f4",
                 insertbackground="#cdd6f4", relief="flat").pack(side="left", padx=(2, 12))
        tk.Label(frame_pos_input, text="Y:", font=("Segoe UI", 11), bg=bg, fg=fg).pack(side="left")
        tk.Entry(frame_pos_input, textvariable=self.pos_y, width=8,
                 font=("Segoe UI", 11), bg="#313244", fg="#cdd6f4",
                 insertbackground="#cdd6f4", relief="flat").pack(side="left", padx=(2, 0))

        # --- 点击间隔 ---
        frame_interval = tk.Frame(self.root, bg=bg)
        frame_interval.pack(fill="x", padx=24, pady=4)
        tk.Label(frame_interval, text="点击间隔（秒）", font=("Segoe UI", 10), bg=bg, fg=fg).pack(anchor="w")
        frame_interval_input = tk.Frame(frame_interval, bg=bg)
        frame_interval_input.pack(anchor="w", pady=(4, 0))
        tk.Entry(frame_interval_input, textvariable=self.interval, width=10,
                 font=("Segoe UI", 11), bg="#313244", fg="#cdd6f4",
                 insertbackground="#cdd6f4", relief="flat").pack(side="left")
        tk.Label(frame_interval_input, text="  秒/次（0.1 = 100毫秒）",
                 font=("Segoe UI", 9), bg=bg, fg="#6c7086").pack(side="left", padx=(4, 0))

        # --- 点击次数 ---
        frame_count = tk.Frame(self.root, bg=bg)
        frame_count.pack(fill="x", padx=24, pady=4)
        tk.Label(frame_count, text="点击次数（0 = 无限）", font=("Segoe UI", 10), bg=bg, fg=fg).pack(anchor="w")
        tk.Entry(frame_count, textvariable=self.total_clicks, width=10,
                 font=("Segoe UI", 11), bg="#313244", fg="#cdd6f4",
                 insertbackground="#cdd6f4", relief="flat").pack(anchor="w", pady=(4, 0))

        # --- 获取当前坐标按钮 ---
        frame_get = tk.Frame(self.root, bg=bg)
        frame_get.pack(fill="x", padx=24, pady=(4, 0))
        tk.Button(
            frame_get, text="📌 获取当前鼠标坐标",
            font=("Segoe UI", 9), bg="#313244", fg="#cdd6f4",
            relief="flat", padx=10, pady=3,
            command=self._get_current_pos
        ).pack(anchor="w")

        # --- 状态显示 ---
        self.status_label = tk.Label(
            self.root, text="状态: 待机",
            font=("Segoe UI", 12, "bold"), bg=bg, fg="#a6adc8"
        )
        self.status_label.pack(pady=(12, 2))

        self.click_label = tk.Label(
            self.root, text="已点击: 0 次",
            font=("Segoe UI", 10), bg=bg, fg="#6c7086"
        )
        self.click_label.pack()

        # --- 提示 ---
        tip_label = tk.Label(
            self.root,
            text="⚠️ 提示: 鼠标移到屏幕左上角可立即停止",
            font=("Segoe UI", 8), bg=bg, fg="#fab387"
        )
        tip_label.pack(pady=(6, 0))

        # --- 控制按钮 ---
        frame_btns = tk.Frame(self.root, bg=bg)
        frame_btns.pack(pady=14)

        self.start_btn = tk.Button(
            frame_btns, text="▶ 开始", font=("Segoe UI", 13, "bold"),
            bg="#89b4fa", fg="#1e1e2e", relief="flat", padx=24, pady=6,
            command=self._start_clicking
        )
        self.start_btn.pack(side="left", padx=8)

        self.stop_btn = tk.Button(
            frame_btns, text="■ 停止", font=("Segoe UI", 13, "bold"),
            bg="#f38ba8", fg="#1e1e2e", relief="flat", padx=24, pady=6,
            state="disabled", command=self._stop_clicking
        )
        self.stop_btn.pack(side="left", padx=8)

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _get_current_pos(self):
        x, y = pyautogui.position()
        self.pos_x.set(x)
        self.pos_y.set(y)

    def _start_clicking(self):
        if self.is_running:
            return
        interval = self.interval.get()
        if interval <= 0:
            messagebox.showwarning("参数错误", "点击间隔必须大于 0")
            return

        self.is_running = True
        self.current_clicks = 0
        self.start_btn.config(state="disabled", bg="#585b70")
        self.stop_btn.config(state="normal", bg="#f38ba8")
        self.status_label.config(text="状态: 运行中 🔴", fg="#f38ba8")
        self.click_label.config(text=f"已点击: 0 / {'无限' if self.total_clicks.get() == 0 else self.total_clicks.get()} 次")

        self.click_thread = threading.Thread(target=self._click_worker, daemon=True)
        self.click_thread.start()

    def _click_worker(self):
        click_type = self.click_type.get()
        click_mode = self.click_mode.get()
        interval = self.interval.get()
        total = self.total_clicks.get()

        while self.is_running:
            if total > 0 and self.current_clicks >= total:
                break

            if click_mode == "fixed":
                x, y = self.pos_x.get(), self.pos_y.get()
                pyautogui.moveTo(x, y, duration=0)

            try:
                if click_type == "left":
                    pyautogui.click(button='left')
                elif click_type == "right":
                    pyautogui.click(button='right')
                elif click_type == "double":
                    pyautogui.doubleClick()
            except Exception:
                pass

            self.current_clicks += 1
            self.click_label.after(0, lambda c=self.current_clicks: self.click_label.config(
                text=f"已点击: {c} / {'无限' if total == 0 else total} 次"
            ))

            if interval > 0:
                time.sleep(interval)

        self.is_running = False
        self.click_label.after(0, self._on_finished)

    def _on_finished(self):
        self.start_btn.config(state="normal", bg="#89b4fa")
        self.stop_btn.config(state="disabled", bg="#585b70")
        self.status_label.config(text="状态: 已完成 ✓", fg="#a6e3a1")
        self.click_label.config(
            text=f"已完成: {self.current_clicks} 次",
            fg="#a6e3a1"
        )

    def _stop_clicking(self):
        self.is_running = False
        self.status_label.config(text="状态: 已停止 ⏹", fg="#f9e2af")
        self.start_btn.config(state="normal", bg="#89b4fa")
        self.stop_btn.config(state="disabled", bg="#585b70")

    def _on_close(self):
        self.is_running = False
        self.root.destroy()


def main():
    # 隐藏控制台窗口（仅显示 GUI）
    # import ctypes
    # ctypes.windll.user32.ShowWindow(ctypes.windll.kernel32.GetConsoleWindow(), 0)
    root = tk.Tk()
    AutoClicker(root)
    root.mainloop()


if __name__ == "__main__":
    main()
