import sys
import hashlib
import hmac
import random
import requests
import pytesseract
import time
import mss
import tkinter as tk
import re
import os
import json
import math
from collections import defaultdict
from datetime import datetime
from PIL import Image
from openai import OpenAI
import logging
import traceback
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout,
    QTextEdit, QLineEdit, QDialog, QTabWidget, QFormLayout, QMessageBox
)
from PySide6.QtCore import Qt, QPoint, QTimer, QPropertyAnimation, QEasingCurve, QParallelAnimationGroup
from PySide6.QtGui import QPainter, QColor, QBrush

key_part_api = ""
key_part_secret = ""
key_part_token = ""

def _check_license():
    return key_part_api + key_part_token

kslp_nc29 = ""
ap88_em42 = ""
pq82_nf16 = ""
vm47_gh22 = ""
xm29_bx71 = ""
zgwd_fh73 = ""
rt93_lk58 = ""
nx44_tc63 = ""
wy61_dh34 = ""
cn75_jf19 = ""
qv56_br27 = ""


def zgwd_get():
    return zgwd_fh73 + kslp_nc29

def pq82_get():
    return pq82_nf16 + vm47_gh22

def rt93_get():
    return rt93_lk58 + wy61_dh34

def cn75_get():
    return cn75_jf19 + ap88_em42

def qv56_get():
    return qv56_br27 + nx44_tc63

CONFIG_FILE = "config.json"
LOG_FILE = "error.log"
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.ERROR,
    format='[%(asctime)s] %(message)s',
    encoding='utf-8'
)

def log_error(msg):
    logging.error(msg + "\n" + traceback.format_exc())

DEFAULT_CONFIG = {
    "zgwdag": {"fh73": "", "nc29": ""},
    "kslpqo": {"bx71": ""},
    "xm29pq": {"lk58": "", "wy61": ""},
    "rt93cn": {"br27": ""}
}

class RateLimiter:
    def __init__(self, max_per_minute=10):
        self.max_per_minute = max_per_minute
        self.records = defaultdict(list)
        self._bubble = None
    
    def allow(self, engine):
        now = time.time()
        self.records[engine] = [t for t in self.records[engine] if now - t < 60]
        if len(self.records[engine]) >= self.max_per_minute:
            return False
        self.records[engine].append(now)
        return True

rate_limiter = RateLimiter(max_per_minute=10)


def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                config = json.load(f)
                for key in DEFAULT_CONFIG:
                    if key not in config:
                        config[key] = DEFAULT_CONFIG[key].copy()
                return config
        except:
            pass
    return json.loads(json.dumps(DEFAULT_CONFIG))


def save_config(config):
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def has_baidu_config(config):
    return bool(config.get("zgwdag", {}).get("fh73") and config.get("zgwdag", {}).get("nc29"))


def has_deepl_config(config):
    return bool(config.get("kslpqo", {}).get("bx71"))


def has_tencent_config(config):
    return bool(config.get("xm29pq", {}).get("lk58") and config.get("xm29pq", {}).get("wy61"))


def has_deepseek_config(config):
    return bool(config.get("rt93cn", {}).get("br27"))


class TranslateMode:
    BAIDU = "zgwdag"
    DEEPL = "kslpqo"
    TENCENT = "xm29pq"


STYLE = """
    QDialog, QWidget#main { background-color: #2d2d3d; }
    QLabel { color: #cdd6f4; font-size: 13px; }
    QLineEdit { background-color: #313244; color: #cdd6f4; border: 1px solid #45475a; border-radius: 6px; padding: 6px 10px; }
    QLineEdit:focus { border-color: #89b4fa; }
    QTabWidget::pane { background-color: #2d2d3d; border: 1px solid #313244; border-radius: 8px; }
    QTabBar::tab { background-color: #313244; color: #a6adc8; padding: 6px 14px; border-radius: 6px 6px 0 0; margin-right: 2px; }
    QTabBar::tab:selected { background-color: #89b4fa; color: #1e1e2e; }
    QPushButton { background-color: #89b4fa; color: #1e1e2e; border: none; border-radius: 6px; padding: 8px 20px; font-weight: bold; }
    QPushButton:hover { background-color: #74c7ec; }
    QPushButton#cancel_btn { background-color: #45475a; color: #cdd6f4; }
    QPushButton#cancel_btn:hover { background-color: #585b70; }
"""


class LoginDialog(QDialog):
    def __init__(self, mode, parent=None):
        super().__init__(parent)
        self.mode = mode
        self.error_count = 0
        self.is_testing = False
        self.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.WindowCloseButtonHint)
        self.setWindowTitle("API 配置")
        self.setFixedSize(420, 300)
        self.setStyleSheet(STYLE)
        self.init_ui()
        self.load_current_config()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("翻译 API 配置")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #89b4fa;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        self.tab = QTabWidget()
        layout.addWidget(self.tab)

        baidu_tab = QWidget()
        bl = QFormLayout(baidu_tab)
        bl.setSpacing(10)
        self.baidu_app_id = QLineEdit()
        self.baidu_app_id.setPlaceholderText("APP ID")
        self.baidu_secret = QLineEdit()
        self.baidu_secret.setPlaceholderText("密钥")
        bl.addRow("APP ID:", self.baidu_app_id)
        bl.addRow("密钥:", self.baidu_secret)
        self.tab.addTab(baidu_tab, "百度")

        deepl_tab = QWidget()
        dl = QFormLayout(deepl_tab)
        dl.setSpacing(10)
        self.deepl_key = QLineEdit()
        self.deepl_key.setPlaceholderText("API Key")
        dl.addRow("密钥:", self.deepl_key)
        self.tab.addTab(deepl_tab, "DeepL")

        tencent_tab = QWidget()
        tl = QFormLayout(tencent_tab)
        tl.setSpacing(10)
        self.tencent_id = QLineEdit()
        self.tencent_id.setPlaceholderText("SecretId")
        self.tencent_key = QLineEdit()
        self.tencent_key.setPlaceholderText("SecretKey")
        tl.addRow("SecretId:", self.tencent_id)
        tl.addRow("SecretKey:", self.tencent_key)
        self.tab.addTab(tencent_tab, "腾讯")

        deepseek_tab = QWidget()
        dsl = QFormLayout(deepseek_tab)
        dsl.setSpacing(10)
        self.deepseek_key = QLineEdit()
        self.deepseek_key.setPlaceholderText("API Key")
        dsl.addRow("密钥:", self.deepseek_key)
        self.tab.addTab(deepseek_tab, "DeepSeek")

        tab_index = {"zgwdag": 0, "kslpqo": 1, "xm29pq": 2}
        self.tab.setCurrentIndex(tab_index.get(self.mode, 0))

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        clear_btn = QPushButton("清除配置")
        clear_btn.setObjectName("cancel_btn")
        clear_btn.clicked.connect(self.clear_config)
        btn_layout.addWidget(clear_btn)
        self.save_btn = QPushButton("保存")
        self.save_btn.clicked.connect(self.on_save)
        btn_layout.addWidget(self.save_btn)
        cancel_btn = QPushButton("取消")
        cancel_btn.setObjectName("cancel_btn")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

    def load_current_config(self):
        config = load_config()
        if config["zgwdag"]["fh73"]:
            self.baidu_app_id.setText(config["zgwdag"]["fh73"])
            self.baidu_secret.setText(config["zgwdag"]["nc29"])
        if config["kslpqo"]["bx71"]:
            self.deepl_key.setText(config["kslpqo"]["bx71"])
        if config["xm29pq"]["lk58"]:
            self.tencent_id.setText(config["xm29pq"]["lk58"])
            self.tencent_key.setText(config["xm29pq"]["wy61"])
        if config["rt93cn"]["br27"]:
            self.deepseek_key.setText(config["rt93cn"]["br27"])

    def clear_config(self):
        save_config(json.loads(json.dumps(DEFAULT_CONFIG)))
        self.baidu_app_id.clear()
        self.baidu_secret.clear()
        self.deepl_key.clear()
        self.tencent_id.clear()
        self.tencent_key.clear()
        self.deepseek_key.clear()
        QMessageBox.information(self, "提示", "所有配置已清除")

    def on_save(self):
        if self.is_testing:
            return

        current_tab = self.tab.currentIndex()
        if current_tab == 0:
            texts = [self.baidu_app_id.text().strip(), self.baidu_secret.text().strip()]
        elif current_tab == 1:
            texts = [self.deepl_key.text().strip()]
        elif current_tab == 2:
            texts = [self.tencent_id.text().strip(), self.tencent_key.text().strip()]
        else:
            texts = [self.deepseek_key.text().strip()]

        if any(not t for t in texts):
            self.error_count += 1
            if self.error_count >= 3:
                QMessageBox.warning(self, "提示", "请检查输入内容。")
                self.reject()
                return
            QMessageBox.warning(self, "错误", "输入内容不能为空。")
            return

        self.is_testing = True
        self.save_btn.setEnabled(False)
        self.save_btn.setText("验证中...")

        if current_tab == 0:
            success, msg = self.test_baidu(texts[0], texts[1])
        elif current_tab == 1:
            success, msg = self.test_deepl(texts[0])
        elif current_tab == 2:
            success, msg = True, "腾讯API暂不支持预验证，将直接保存"
        else:
            success, msg = self.test_deepseek(texts[0])

        self.is_testing = False
        self.save_btn.setEnabled(True)
        self.save_btn.setText("保存")

        if success:
            config = load_config()
            if current_tab == 0:
                config["zgwdag"] = {"fh73": texts[0], "nc29": texts[1]}
            elif current_tab == 1:
                config["kslpqo"]["bx71"] = texts[0]
            elif current_tab == 2:
                config["xm29pq"] = {"lk58": texts[0], "wy61": texts[1]}
            else:
                config["rt93cn"]["br27"] = texts[0]
            save_config(config)
            QMessageBox.information(self, "成功", "配置已保存。")
            self.accept()
        else:
            self.error_count += 1
            if self.error_count >= 3:
                QMessageBox.warning(self, "提示", "请检查输入内容。")
                self.reject()
                return
            QMessageBox.warning(self, "验证失败", f"验证失败：{msg}")

    def test_baidu(self, app_id, secret):
        try:
            salt = str(random.randint(32768, 65536))
            sign = hashlib.md5((app_id + "hello" + salt + secret).encode()).hexdigest()
            r = requests.get("https://fanyi-api.baidu.com/api/trans/vip/translate",
                             params={"q": "hello", "from": "en", "to": "zh",
                                     "appid": app_id, "salt": salt, "sign": sign}, timeout=10)
            res = r.json()
            if "trans_result" in res:
                return True, "验证成功"
            return False, f"错误: {res.get('error_msg', '未知')}"
        except Exception as e:
            return False, f"网络错误: {e}"

    def test_deepl(self, api_key):
        try:
            r = requests.post("https://api-free.deepl.com/v2/translate",
                              headers={"Authorization": f"DeepL-Auth-Key {api_key}"},
                              data={"text": "hello", "target_lang": "ZH", "source_lang": "EN"}, timeout=10)
            res = r.json()
            if "translations" in res:
                return True, "验证成功"
            return False, f"错误: {res.get('message', '未知')}"
        except Exception as e:
            return False, f"网络错误: {e}"

    def test_deepseek(self, api_key):
        try:
            client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
            r = client.chat.completions.create(
                model="deepseek-chat",
                messages=[{"role": "user", "content": "hi"}],
                max_tokens=5,
                temperature=0
            )
            return True, "验证成功"
        except Exception as e:
            return False, f"验证失败: {e}"


class ResultPopup(QWidget):
    COLORS = {
        TranslateMode.BAIDU: "#4A90D9",
        TranslateMode.DEEPL: "#D94A4A",
        TranslateMode.TENCENT: "#F5A623"
    }
    NAMES = {
        TranslateMode.BAIDU: "百度",
        TranslateMode.DEEPL: "DeepL",
        TranslateMode.TENCENT: "腾讯"
    }

    def __init__(self, original, translated, mode):
        super().__init__()
        if "[额度耗尽]" in translated:
            QMessageBox.warning(
                self, "额度耗尽",
                f"{self.NAMES.get(mode, '当前引擎')}本月免费额度已用尽！\n\n"
                "请双击悬浮球，选择其他翻译引擎继续使用。\n"
                "可用引擎:百度、DeepL、腾讯"
            )
            translated = translated.replace("[额度耗尽]", "⚠️ 额度已用尽，请切换引擎")
        self.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        mc = self.COLORS.get(mode, "#89b4fa")
        self.setStyleSheet(f"""
            QWidget#main {{ background-color: rgba(30,30,30,235); border-radius: 16px; border: 2px solid {mc}; }}
            QLabel#title {{ color: #888; font-size: 12px; }}
            QLabel#mode {{ color: {mc}; font-size: 11px; padding: 2px 8px; background: rgba(255,255,255,10); border-radius: 10px; }}
            QTextEdit {{ color: #fff; font-size: 14px; padding: 10px; background: rgba(255,255,255,10); border-radius: 8px; border: 1px solid rgba(255,255,255,15); }}
            QPushButton {{ background: transparent; color: #888; border: none; font-size: 13px; padding: 6px 16px; border-radius: 6px; }}
            QPushButton:hover {{ color: #fff; background: rgba(255,255,255,15); }}
        """)
        QApplication.clipboard().setText(translated)

        main = QWidget(objectName="main")
        layout = QVBoxLayout(main)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(8)

        hr = QHBoxLayout()
        hr.addWidget(QLabel("翻译结果", objectName="title"))
        hr.addWidget(QLabel(self.NAMES.get(mode, "未知"), objectName="mode"), alignment=Qt.AlignmentFlag.AlignRight)
        cb = QPushButton("✕", clicked=self.close)
        cb.setFixedSize(28, 28)
        hr.addWidget(cb, alignment=Qt.AlignmentFlag.AlignRight)
        layout.addLayout(hr)

        self.orig = QTextEdit()
        self.orig.setPlainText(original)
        self.orig.setReadOnly(True)
        self.orig.setMaximumHeight(80)
        layout.addWidget(self.orig)

        self.trans = QTextEdit()
        self.trans.setPlainText(translated)
        self.trans.setReadOnly(True)
        self.trans.setMinimumHeight(100)
        self.trans.setMaximumHeight(350)
        layout.addWidget(self.trans)

        br = QHBoxLayout()
        br.addWidget(QPushButton("复制", clicked=self.copy_text))
        br.addWidget(QPushButton("关闭", clicked=self.close), alignment=Qt.AlignmentFlag.AlignRight)
        layout.addLayout(br)

        ml = QVBoxLayout(self)
        ml.setContentsMargins(0, 0, 0, 0)
        ml.addWidget(main)
        self.setFixedSize(480, 360)
        self._center()
        self.drag_pos = QPoint()
        self.show()

    def copy_text(self):
        t = self.trans.toPlainText()
        if t:
            QApplication.clipboard().setText(t)

    def _center(self):
        s = QApplication.primaryScreen().geometry()
        self.move((s.width() - 480) // 2, (s.height() - 360) // 2)

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = e.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        if e.buttons() == Qt.MouseButton.LeftButton:
            self.move(e.globalPosition().toPoint() - self.drag_pos)


class Ball(QWidget):
    def __init__(self, parent, color, angle, label_text=""):
        super().__init__()
        self.parent_ball = parent
        self.angle = angle
        self.radius = 70
        self.label_text = label_text
        self.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(42, 42)
        self.color = color
        self.hovering = False

        self.tooltip = QLabel(label_text, None)
        self.tooltip.setWindowFlags(Qt.WindowType.ToolTip | Qt.WindowType.WindowStaysOnTopHint)
        self.tooltip.setStyleSheet("""
            background: rgba(30,30,30,220); color: #fff;
            padding: 4px 10px; border-radius: 6px; font-size: 12px;
        """)
        self.tooltip.hide()

        self.anim_o = QPropertyAnimation(self, b"windowOpacity", duration=250, easingCurve=QEasingCurve.Type.OutCubic)
        self.anim_p = QPropertyAnimation(self, b"pos", duration=350, easingCurve=QEasingCurve.Type.OutBack)
        self.anim_g = QParallelAnimationGroup()
        self.anim_g.addAnimation(self.anim_o)
        self.anim_g.addAnimation(self.anim_p)
        self.hide()
        self.setWindowOpacity(0.0)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        c = QColor(self.color).lighter(140) if self.hovering else QColor(self.color)
        p.setBrush(QBrush(c))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(2, 2, 38, 38)
        p.setBrush(QColor(255, 255, 255, 60))
        p.drawEllipse(8, 8, 12, 7)

    def enterEvent(self, e):
        self.hovering = True
        self.update()
        p = self.get_target_pos()
        self.tooltip.move(p.x() + 46, p.y() + 10)
        self.tooltip.show()

    def leaveEvent(self, e):
        self.hovering = False
        self.update()
        self.tooltip.hide()

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            if self.parent_ball.selector and self.parent_ball.selector.showing:
                self.parent_ball.on_ball_clicked(self)

    def get_target_pos(self):
        p = self.parent_ball.pos()
        dx = int(self.radius * math.cos(self.angle))
        dy = int(self.radius * math.sin(self.angle))
        return QPoint(p.x() + 7 + dx, p.y() + 7 + dy)

    def move_to(self, animate=True):
        t = self.get_target_pos()
        if animate:
            self.anim_p.setEndValue(t)
        else:
            self.move(t)

    def appear(self, animate=True):
        self.show()
        target = self.get_target_pos()
        if animate:
            self.setWindowOpacity(0.0)
            center = self.parent_ball.pos() + QPoint(7, 7)
            self.anim_p.setStartValue(center)
            self.anim_p.setEndValue(target)
            self.anim_o.setStartValue(0.0)
            self.anim_o.setEndValue(1.0)
            self.anim_g.start()
        else:
            self.setWindowOpacity(1.0)
            self.move(target)

    def disappear(self, animate=True):
        if animate:
            self.anim_o.setStartValue(1.0)
            self.anim_o.setEndValue(0.0)
            center = self.parent_ball.pos() + QPoint(7, 7)
            self.anim_p.setEndValue(center)
            self.anim_p.setStartValue(self.pos())
            self.anim_g.start()
            QTimer.singleShot(400, self.hide)
        else:
            self.hide()
            self.setWindowOpacity(0.0)

class ModeSelector:
    def __init__(self, parent):
        self.parent = parent
        self.showing = False
        n = 9
        angles = [2 * math.pi * i / n - math.pi / 2 for i in range(n)]
        self.balls = [
            Ball(parent, "#4A90D9", angles[0], "百度"),
            Ball(parent, "#D94A4A", angles[1], "DeepL"),
            Ball(parent, "#F5A623", angles[2], "腾讯"),
            Ball(parent, "#C084FC", angles[3], "随机语句"),
            Ball(parent, "#40A02B", angles[4], "重置"),
            Ball(parent, "#585B70", angles[5], "退出"),
            Ball(parent, "#10B981", angles[6], "托盘"),
            Ball(parent, "#6366F1", angles[7], "设置"),
            Ball(parent, "#F59E0B", angles[8],"划词模式"),
        ]
        for b in self.balls:
            b.parent_ball = parent

    def show(self, animate=True):
        if self.showing:
            return
        self.showing = True
        for b in self.balls:
            b.move_to(False)
            b.appear(animate)

    def hide(self, animate=True):
        if not self.showing:
            return
        self.showing = False
        for b in self.balls:
            b.disappear(animate)

    def update_pos(self, animate=True):
        for b in self.balls:
            b.move_to(animate)


class ScreenSelector:
    def __init__(self, callback):
        self.cb = callback
        self.root = tk.Tk()
        self.root.attributes('-alpha', 0.3, '-fullscreen', True, '-topmost', True)
        self.root.configure(bg='black', cursor='cross')
        self.sx = self.sy = self.rect = self.hint = None

        self.cv = tk.Canvas(self.root, bg='black', highlightthickness=0)
        self.cv.pack(fill=tk.BOTH, expand=True)

        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        self.hint = self.cv.create_text(
            screen_w // 2, screen_h - 60,
            text="拖拽鼠标框选翻译区域 | 按 ESC 取消",
            fill="#ffffff",
            font=("Microsoft YaHei", 16),
            anchor="center"
        )

        self.cv.bind('<ButtonPress-1>', self.on_press)
        self.cv.bind('<B1-Motion>', self.on_drag)
        self.cv.bind('<ButtonRelease-1>', self.on_release)
        
        self.root.bind('<KeyPress-Escape>', self._cancel)
        
        self.root.focus_force()
        self.cv.focus_force()
        self.root.mainloop()

    def _cancel(self, e=None):
        self.root.destroy()
        self.cb(None, None, None, None)

    def on_press(self, e):
        self.sx, self.sy = e.x, e.y
        if self.rect:
            self.cv.delete(self.rect)
            self.rect = None

    def on_drag(self, e):
        if self.sx is not None:
            if self.rect:
                self.cv.delete(self.rect)
            self.rect = self.cv.create_rectangle(
                self.sx, self.sy, e.x, e.y,
                outline='white', width=2, fill='white', stipple='gray50'
            )

    def on_release(self, e):
        if self.sx is not None:
            x1, y1 = min(self.sx, e.x), min(self.sy, e.y)
            x2, y2 = max(self.sx, e.x), max(self.sy, e.y)
            self.root.destroy()
            if abs(x2 - x1) > 10 and abs(y2 - y1) > 10:
                self.cb(x1, y1, x2, y2)
            else:
                self.cb(None, None, None, None)


class FloatingBall(QWidget):
    def __init__(self):
        super().__init__()
        self.word_mode = False
        self.word_timer = QTimer()
        self.word_timer.timeout.connect(self._check_clipboard)
        self.last_clipboard = ""
        self.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(60, 60)
        self.drag_pos = QPoint()
        self.hovering = False
        self.timer = QTimer(singleShot=True, timeout=self._single)
        self.clicks = 0
        self.translating = False
        self.popup = None
        self.selector = None
        self.mode = TranslateMode.BAIDU
        self.login_dlg = None
        self.show()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        c = QColor(240, 240, 250) if self.hovering else QColor(220, 220, 230)
        p.setBrush(QBrush(c))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(5, 5, 50, 50)
        p.setBrush(QColor(255, 255, 255, 120))
        p.drawEllipse(12, 12, 20, 10)

    def enterEvent(self, e):
        self.hovering = True
        self.update()

    def leaveEvent(self, e):
        self.hovering = False
        self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = e.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        if e.buttons() == Qt.MouseButton.LeftButton:
            self.move(e.globalPosition().toPoint() - self.drag_pos)
            if self.selector and self.selector.showing:
                self.selector.update_pos(False)

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.clicks += 1
            if self.clicks == 1:
                self.timer.start(300)
            elif self.clicks >= 2:
                self.timer.stop()
                self.clicks = 0
                if self.selector and self.selector.showing:
                    self.selector.hide()
                    QTimer.singleShot(400, lambda: setattr(self, 'selector', None))
                else:
                    self._show_selector()

    def _single(self):
        self.clicks = 0

    def _toggle_word_mode(self):
        self.word_mode = not self.word_mode
        if self.word_mode:
            self.last_clipboard = QApplication.clipboard().text()
            self.word_timer.start(300)
            QMessageBox.information(self, "划词模式", "已开启划词翻译\n选中文字后自动翻译\n再次点击划词球退出")
        else:
            self.word_timer.stop()
            QMessageBox.information(self, "提示", "已退出划词模式")

    def _check_clipboard(self):
        current = QApplication.clipboard().text()
        if current and current != self.last_clipboard and current.strip():
            self.last_clipboard = current
            self._translate_word(current.strip())

    def _translate_word(self, text):
        try:
            if len(text) > 2000:
                return
            config = load_config()
            result = None
            
            if has_deepl_config(config):
                result = self._tr_deepl(text, config["kslpqo"]["bx71"])
            elif has_baidu_config(config):
                result = self._tr_baidu(text, config["zgwdag"]["fh73"], config["zgwdag"]["nc29"])
            elif has_tencent_config(config):
                result = self._tr_tencent(text, config["xm29pq"]["lk58"], config["xm29pq"]["wy61"])
            
            if result and "[翻译失败]" not in result and "[额度耗尽]" not in result:
                self._show_word_bubble(text, result)
            elif not result:
                self._show_word_bubble(text, "请先配置翻译引擎")
        except Exception as e:
            log_error(f"划词翻译异常: {e}")

    def _show_word_bubble(self, original, translated):
        if hasattr(self, '_bubble') and self._bubble:
            self._bubble.close()
        
        self._bubble = QLabel(translated, None)
        self._bubble.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool)
        self._bubble.setStyleSheet("""
            background-color: rgba(30,30,30,235); color: #cdd6f4;
            font-size: 14px; padding: 12px 16px; border-radius: 12px;
            border: 2px solid #F59E0B;
        """)
        self._bubble.setWordWrap(True)
        self._bubble.setMaximumWidth(400)
        self._bubble.adjustSize()
        
        p = self.pos()
        self._bubble.move(p.x() + 70, p.y())
        self._bubble.show()
        QTimer.singleShot(5000, self._bubble.close)

    def _show_settings(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("设置")
        dlg.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Dialog)
        dlg.setFixedSize(420, 380)
        dlg.setStyleSheet(STYLE)
        
        layout = QVBoxLayout(dlg)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)
        
        tab = QTabWidget()
        layout.addWidget(tab)
        
        guide_tab = QWidget()
        gl = QVBoxLayout(guide_tab)
        guide_label = QLabel(
            "【使用说明】\n\n"
            "· 双击悬浮球展开环绕菜单\n"
            "· 悬停子球查看功能名称\n"
            "· 选择翻译引擎后框选屏幕区域\n"
            "· 按 ESC 取消截图\n"
            "· 拖拽悬浮球可移动位置\n\n"
            "【划词功能】\n\n"
            "·点击对应色球开启划词翻译 \n"
            "·选中文字后进行复制→自动翻译弹窗\n"
            "再次点击对应色球退出·\n"
            "【翻译引擎】\n"
            "· 百度翻译\n"
            "· DeepL\n"
            "· 腾讯翻译\n"
            "· DeepSeek"
        )
        guide_label.setWordWrap(True)
        guide_label.setStyleSheet("color: #cdd6f4; font-size: 13px; padding: 10px;")
        gl.addWidget(guide_label)
        tab.addTab(guide_tab, "使用说明")
        
        lang_tab = QWidget()
        ll = QVBoxLayout(lang_tab)
        
        try:
            tesseract_path = self._find_tesseract()
            tessdata_dir = os.path.join(os.path.dirname(tesseract_path), "tessdata")
            
            all_langs = {
                "chi_tra": "中文繁体", "jpn": "日语", "kor": "韩语",
                "rus": "俄语", "deu": "德语", "fra": "法语",
                "spa": "西班牙语", "ita": "意大利语", "por": "葡萄牙语",
                "ara": "阿拉伯语", "tha": "泰语", "vie": "越南语",
                "nld": "荷兰语", "pol": "波兰语", "ukr": "乌克兰语",
            }
            
            installed = []
            if os.path.exists(tessdata_dir):
                for f in os.listdir(tessdata_dir):
                    if f.endswith(".traineddata"):
                        installed.append(f.replace(".traineddata", ""))
            
            lines = []
            for code, name in all_langs.items():
                status = "✅" if code in installed else "❌"
                lines.append(f"{status}  {name}")
            
            lang_text = "已安装的语言包：\n\n" + "\n".join(lines)
            lang_text += f"\n\n📁 路径：{tessdata_dir}"
            
            lang_label = QLabel(lang_text)
            lang_label.setWordWrap(True)
            lang_label.setStyleSheet("color: #cdd6f4; font-size: 13px; padding: 10px;")
            ll.addWidget(lang_label)
            
            guide_btn = QPushButton("如何安装更多语言包")
            guide_btn.clicked.connect(self._show_language_guide)
            guide_btn.setStyleSheet("""
                QPushButton { background-color: transparent; color: #06B6D4; border: 1px solid #06B6D4; border-radius: 6px; padding: 6px 14px; }
                QPushButton:hover { background-color: rgba(6,182,212,15); }
            """)
            ll.addWidget(guide_btn)
        except Exception as e:
            lang_label = QLabel(f"获取失败: {e}")
            lang_label.setStyleSheet("color: #cdd6f4; font-size: 13px;")
            ll.addWidget(lang_label)
        
        tab.addTab(lang_tab, "语言包")
        
        about_tab = QWidget()
        al = QVBoxLayout(about_tab)
        about_label = QLabel(
            "Floating Translator v0.114514 \n\n"
            "更新内容：\n"
            "划词翻译模式 \n"
            "· 环绕布局 + 悬停标签\n"
            "· 多语言OCR识别\n"
            "· 多引擎翻译\n"
            "· 语言包管理\n"
            "· 速率限制保护\n\n"
            "反馈邮箱：2861051740@qq.com"
        )
        about_label.setWordWrap(True)
        about_label.setStyleSheet("color: #cdd6f4; font-size: 13px; padding: 10px;")
        al.addWidget(about_label)
        tab.addTab(about_tab, "关于")
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(dlg.close)
        layout.addWidget(close_btn)

        dlg.raise_()
        dlg.activateWindow()
        dlg.exec()

    def _show_selector(self):
        if self.selector:
            return
        self.selector = ModeSelector(self)
        self.selector.show()

    def on_ball_clicked(self, ball):
        if not self.selector or not self.selector.showing:
            return
        idx = self.selector.balls.index(ball) if ball in self.selector.balls else -1
        self.selector.hide()
        self.selector = None

        if idx == 4:
            self._reset()
            return
        if idx == 5:
            QApplication.quit()
            return
        if idx == 3:
            self._show_quote()
            return
        if idx == 6:
            QMessageBox.information(self, "提示", "系统托盘功能开发中,大概率开发不出来，敬请期待。")
            return
        if idx == 7:
            self._show_settings()
            return

        if idx == 8:
            self._toggle_word_mode()
            return

        modes = {0: TranslateMode.BAIDU, 1: TranslateMode.DEEPL, 2: TranslateMode.TENCENT}
        self.mode = modes.get(idx, TranslateMode.BAIDU)
        QTimer.singleShot(300, self._check)



    def _show_language_guide(self):
        guide = (
            "📖 OCR 语言包安装指南\n\n"
            "1. 打开 Tesseract 安装目录\n"
            "   默认路径：C:\\Program Files\\Tesseract-OCR\n\n"
            "2. 进入 tessdata 文件夹\n\n"
            "3. 下载所需语言包：\n"
            "   打开浏览器，访问：\n"
            "   https://github.com/tesseract-ocr/tessdata\n\n"
            "4. 找到对应的 .traineddata 文件\n"
            "   例如：jpn.traineddata（日语）\n"
            "         kor.traineddata（韩语）\n"
            "         rus.traineddata（俄语）\n\n"
            "5. 点击文件 → 右上角「Download」按钮\n\n"
            "6. 将下载的文件放入 tessdata 文件夹\n\n"
            "7. 重启本程序即可生效\n\n"
            "💡 国内用户可访问镜像站：\n"
            "   https://mirrors.sjtug.sjtu.edu.cn/\n"
            "   tesseract-ocr/tessdata/"
        )
        
        msg = QMessageBox(self)
        msg.setWindowTitle("安装指南")
        msg.setText(guide)
        msg.setIcon(QMessageBox.Icon.NoIcon)
        msg.setStyleSheet("""
            QMessageBox { background-color: #2d2d3d; }
            QLabel { color: #cdd6f4; font-size: 13px; padding: 20px; min-width: 400px; line-height: 1.6; }
            QPushButton { background-color: #06B6D4; color: #fff; border-radius: 6px; padding: 8px 24px; font-weight: bold; }
            QPushButton:hover { background-color: #0891b2; }
        """)
        msg.exec()

    def _reset(self):
            save_config(json.loads(json.dumps(DEFAULT_CONFIG)))
            QMessageBox.information(self, "提示", "所有配置已重置")

    def _show_quote(self):
        import random

        fallback_quotes = [
            "当清晨自然醒，当夜晚独自归，当你可以做任何想做的事情，这究竟是自由还是孤独？靠近它就靠近了孤独，远离它就远离了自由。",
            "也许你是开宇宙飞船的天才，可惜生不逢时没办法。",
            "当初的愿望实现了吗？事到如今只好祭奠吗？\n— 《老男孩》",
            "若黑夜也能绽放光芒，便能化作星空。\n— 《若能绽放光芒》",
            "洋葱会让伤害它的人流眼泪，有时你必须承认你不如一个洋葱。",
            "两个好朋友究竟怎么个好法？两个晦气沉沉的人见了面，一切都变得光鲜灿烂了起来。\n— 木心",
            "不是只有伟大的艺术家才能创作出好作品的。\n— 尼尔叔叔",
            "你对别人好无非是希望别人也能对你好，那还不如对自己好，没有中间商赚差价。",
            "如果同时为多个理由哭泣，会省很多时间。\n— 沃夏吉巴硕徳",
            "是人就会犯错，所以铅笔的另一头才会有橡皮，哪怕是钢笔，只要还有撕掉重来的勇气，错误就不会是终点。",
            "幸福总是一闪而过，所以我是幸无能。",
            "这个世界上有很多不用特意去准备也可以去做的事情。",
            "你总觉得就算被拒绝，至少能当个朋友，可那已经不是朋友了，是不死心的小丑。",
            "这是一个随随便便就能找到涩图的时代，不要轻易放弃。",
            "去喜欢本身就很好的人。",
            "不需要完全喜欢的自己的过去，也不需要强迫自己释怀，只需要知道过去的作用是把你带到现在。 \n- 约翰·史崔勒基",
            "按自己的意愿，度过漫长的一生，这是件很了不起的事。\n- 汤米·巴特勒",
            "如果一件事的确值得去说或去做，那么就请不要反复思量是否符号你的身份。 \n-马克·奥勒留",
            "总有一条路你必须走，总有一条路你必须放弃，选择根本就是放弃的同义词。 \n- 伊塔洛·卡尔维诺",
            "不接近的人连烦恼都不接近，所以总觉得别人的生活光鲜亮丽，当你能清楚地看见对方的烦恼，才算得上接近的人吧。",
            "祝你出门捡到一百块。\n— 我",
            "遇到事情不能坐以待毙。\n— 朝仓陆",
            "别人是宝马是奔驰，最不济也是四个轮子的，而你是电动车是自行车，甚至可能不是交通工具，可你仍然到达了这里，你应该为自己骄傲，\n你是凭着一双腿也能追上交通工具的人。",
            "热忱之心不可泯灭。\n— 艾斯奥特曼",
            "绕远路才是我最短的捷径！\n— 杰洛·齐贝林",
            "在真正的春天里，没人会在意青山绿水的盈亏，因为春天就是春天。",
            "就庆祝什么也没有发生那不也挺好的吗？",
            "人为什么一定要往高处走，四处走不行吗？",
            "语言有时候会贬值，我爱你宝贝只是谢谢的意思；语言有时候也会升值，再见会是不要走的意思。",
            "我发现视频比照片更有生命力，尽管记录下来吧，记录就是了。",
            "要有被讨厌的勇气。",
            "我想人生是可以慢半拍，再慢半拍的，生命的钟表，一味地往前拨，要习惯自己是生活的迟到者。\n— 迟子健",
            "你又开始扮演一个什么都无所谓的人了，你的沉默能惩罚到谁？人家本来就不搭理你。",
            "比起肉体出轨跟精神出轨，还是火车出轨更伤人。",
            "永远不要让别人来告诉你什么能做什么不能做，大家都说贝多芬没办法成为伟大的音乐家，但他听进去了吗？没有。",
        ]

        quote = random.choice(fallback_quotes)

        dlg = QDialog(self)
        dlg.setWindowTitle("")
        dlg.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        dlg.setFixedSize(420, 260)
        dlg.setStyleSheet("""
            QDialog {
                background-color: #1e1b4b;
                border-radius: 20px;
                border: 2px solid #818cf8;
            }
        """)
        
        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(28, 28, 28, 20)
        layout.setSpacing(20)
        
        line = QLabel()
        line.setFixedHeight(2)
        line.setStyleSheet("background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #818cf8, stop:0.5 #c084fc, stop:1 #f59e0b); border-radius: 1px;")
        layout.addWidget(line)
        
        quote_mark = QLabel("❝")
        quote_mark.setStyleSheet("color: #818cf8; font-size: 28px; font-weight: bold;")
        quote_mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(quote_mark)
        
        label = QLabel(quote)
        label.setWordWrap(True)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("""
            color: #e0e7ff; font-size: 15px; 
            padding: 0px 16px;
            line-height: 1.6;
        """)
        layout.addWidget(label)
        
        close_btn = QPushButton("✕  关闭")
        close_btn.clicked.connect(dlg.close)
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.setStyleSheet("""
            QPushButton {
                background: rgba(129,140,248,20);
                color: #a5b4fc;
                border: 1px solid rgba(129,140,248,40);
                border-radius: 12px;
                padding: 8px 0px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: rgba(129,140,248,35);
                color: #c7d2fe;
                border-color: #818cf8;
            }
        """)
        layout.addWidget(close_btn)
        
        s = QApplication.primaryScreen().geometry()
        dlg.move((s.width() - 420) // 2, (s.height() - 260) // 2)
        
        dlg.setWindowOpacity(0.0)
        anim = QPropertyAnimation(dlg, b"windowOpacity")
        anim.setDuration(300)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.start()
        
        dlg.exec()

    def _check(self):
        config = load_config()
        need_config = (
            (self.mode == TranslateMode.BAIDU and not has_baidu_config(config)) or
            (self.mode == TranslateMode.DEEPL and not has_deepl_config(config)) or
            (self.mode == TranslateMode.TENCENT and not has_tencent_config(config))
        )
        
        if need_config:
            self.login_dlg = LoginDialog(self.mode, parent=None)
            self.login_dlg.finished.connect(self._on_login)
            self.login_dlg.show()
        else:
            self._capture()

    def _on_login(self, result):
        self.login_dlg = None
        if result == QDialog.DialogCode.Accepted:
            self._capture()

    def _capture(self):
        if self.translating:
            return
        self.translating = True
        self.hide()
        QTimer.singleShot(300, lambda: ScreenSelector(self._on_area))

    def _on_area(self, x1, y1, x2, y2):
        if x1 is None:
            self.translating = False
            self.show()
            return
        try:
            with mss.mss() as sct:
                mon = sct.monitors[1]
                img = Image.frombytes(
                    "RGB", (x2 - x1, y2 - y1),
                    sct.grab({
                        "left": mon["left"] + x1,
                        "top": mon["top"] + y1,
                        "width": x2 - x1,
                        "height": y2 - y1
                    }).bgra, "raw", "BGRX"
                )
                self._ocr(img)
        except Exception as e:
            log_error(f"截图失败: {e}")
            QMessageBox.warning(self, "错误", f"截图失败: {e}")
            self.translating = False
            self.show()

    def _find_tesseract(self):
        import shutil
        
        base = os.path.dirname(os.path.abspath(__file__))
        portable = os.path.join(base, "tesseract", "tesseract.exe")
        if os.path.exists(portable):
            return portable
        
        portable2 = os.path.join(base, "tesseract.exe")
        if os.path.exists(portable2):
            return portable2
       
        path = shutil.which("tesseract")
        if path:
            return path

        common_paths = [
            os.path.join(os.environ.get("ProgramFiles", "C:\\Program Files"), "Tesseract-OCR", "tesseract.exe"),
            os.path.join(os.environ.get("ProgramFiles(x86)", "C:\\Program Files (x86)"), "Tesseract-OCR", "tesseract.exe"),
            r"D:\Tesseract-OCR\tesseract.exe",
            r"E:\Tesseract-OCR\tesseract.exe",
            r"E:\OCR\tesseract.exe",
        ]

        for p in common_paths:
            if os.path.exists(p):
                return p

        raise FileNotFoundError(
            "未找到 Tesseract OCR，请安装后重试。\n"
            "下载地址: https://github.com/UB-Mannheim/tesseract/wiki"
        )

    def _ocr(self, img):
        try:
            img = img.convert('L').resize((img.width * 2, img.height * 2), Image.Resampling.LANCZOS)
            tesseract_path = self._find_tesseract()
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
            tessdata_dir = os.path.join(os.path.dirname(tesseract_path), "tessdata")
            os.environ["TESSDATA_PREFIX"] = tessdata_dir
            text = pytesseract.image_to_string(img, lang='jpn+kor+rus+deu+fra+chi_sim+eng', config='--psm 6 --oem 1')

            if not text or not text.strip():
                QMessageBox.warning(self, "提示", "未识别到文字，请重新选择区域。")
                self.translating = False
                self.show()
                return

            text = text.strip()
            text = re.sub(r'\n\s*\n+', '\n', text)
            text = '\n'.join(line.strip() for line in text.split('\n') if line.strip())

            text = self._deepseek_fix(text)

            if not rate_limiter.allow(self.mode):
                QMessageBox.warning(self, "频率限制", "请求过于频繁，请稍后再试。")
                self.translating = False
                self.show()
                return

            config = load_config()
            if self.mode == TranslateMode.BAIDU:
                baidu_text = text.replace('\n', ' ').replace('\r', ' ')
                baidu_text = ' '.join(baidu_text.split())
                result = self._tr_baidu(baidu_text, config["zgwdag"]["fh73"], config["zgwdag"]["nc29"])
            elif self.mode == TranslateMode.DEEPL:
                result = self._tr_deepl(text, config["kslpqo"]["bx71"])
            else:
                tencent_text = text.replace('\n', ' ').replace('\r', ' ')
                tencent_text = ' '.join(tencent_text.split())
                result = self._tr_tencent(tencent_text, config["xm29pq"]["lk58"], config["xm29pq"]["wy61"])

            
            if "[翻译失败]" in result:
                QMessageBox.warning(
                    self, "翻译失败",
                    f"翻译出错，请检查网络连接或API配置。\n\n"
                    f"详细信息：{result}\n\n"
                    "可双击悬浮球切换其他翻译引擎。"
                )

            self.popup = ResultPopup(text, result, self.mode)    

        except Exception as e:
            log_error(f"OCR/翻译失败: {e}")
            QMessageBox.warning(self, "错误", f"识别/翻译失败: {e}")
        finally:
            self.translating = False
            self.show()

    def _deepseek_fix(self, text):
        config = load_config()
        api_key = config.get("rt93cn", {}).get("br27", "")
        if not api_key:
            return text
        try:
            client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
            r = client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "修正以下OCR文本中的识别错误，只返回修正后的文本，不要添加任何解释。"},
                    {"role": "user", "content": text}
                ],
                max_tokens=200,
                temperature=0
            )
            fixed = r.choices[0].message.content.strip()
            return fixed if fixed else text
        except Exception:
            return text

    def _tr_baidu(self, text, app_id, secret):
        try:
            salt = str(random.randint(32768, 65536))
            sign = hashlib.md5((app_id + text + salt + secret).encode()).hexdigest()
            r = requests.get(
                "https://fanyi-api.baidu.com/api/trans/vip/translate",
                params={
                    "q": text, "from": "auto", "to": "zh",
                    "appid": app_id, "salt": salt, "sign": sign
                },
                timeout=30
            )
            res = r.json()
            if "trans_result" in res:
                return res["trans_result"][0]["dst"]
            error_code = res.get("error_code", "")
            if error_code == "54005":
                return "[额度耗尽]"
            return f"[百度翻译错误: {res.get('error_msg', '未知')}]"
        except Exception as e:
            log_error(f"翻译失败: {e}")
            return f"[翻译失败: {e}]"

    def _tr_deepl(self, text, key):
        try:
            r = requests.post(
                "https://api-free.deepl.com/v2/translate",
                headers={"Authorization": f"DeepL-Auth-Key {key}"},
                data={"text": text, "target_lang": "ZH"},
                timeout=30
            )
            res = r.json()
            if "translations" in res:
                return res["translations"][0]["text"]
            msg = res.get("message", "")
            if "quota" in msg.lower() or "limit" in msg.lower():
                return "[额度耗尽]"
            return f"[翻译失败: {msg}]"
        except Exception as e:
            log_error(f"翻译失败: {e}")
            return f"[翻译失败: {e}]"

    def _tr_tencent(self, text, secret_id, secret_key):
        try:
            service = "tmt"
            host = "tmt.tencentcloudapi.com"
            endpoint = f"https://{host}"
            action = "TextTranslate"
            version = "2018-03-21"
            region = "ap-guangzhou"
            algorithm = "TC3-HMAC-SHA256"

            payload = json.dumps({
                "SourceText": text,
                "Source": "auto",
                "Target": "zh",
                "ProjectId": 0
            })

            from datetime import timezone
            timestamp = int(datetime.now(timezone.utc).timestamp())
            date = datetime.fromtimestamp(timestamp, tz=timezone.utc).strftime("%Y-%m-%d")

            http_request_method = "POST"
            canonical_uri = "/"
            canonical_querystring = ""
            ct = "application/json; charset=utf-8"
            canonical_headers = f"content-type:{ct}\nhost:{host}\nx-tc-action:{action.lower()}\n"
            signed_headers = "content-type;host;x-tc-action"
            hashed_payload = hashlib.sha256(payload.encode("utf-8")).hexdigest()
            canonical_request = (
                f"{http_request_method}\n{canonical_uri}\n{canonical_querystring}\n"
                f"{canonical_headers}\n{signed_headers}\n{hashed_payload}"
            )

            credential_scope = f"{date}/{service}/tc3_request"
            hashed_canonical_request = hashlib.sha256(canonical_request.encode("utf-8")).hexdigest()
            string_to_sign = f"{algorithm}\n{timestamp}\n{credential_scope}\n{hashed_canonical_request}"

            def sign(key, msg):
                return hmac.new(key, msg.encode("utf-8"), hashlib.sha256).digest()

            secret_date = sign(("TC3" + secret_key).encode("utf-8"), date)
            secret_service = sign(secret_date, service)
            secret_signing = sign(secret_service, "tc3_request")
            signature = hmac.new(secret_signing, string_to_sign.encode("utf-8"), hashlib.sha256).hexdigest()

            authorization = (
                f"{algorithm} Credential={secret_id}/{credential_scope}, "
                f"SignedHeaders={signed_headers}, Signature={signature}"
            )

            headers = {
                "Authorization": authorization,
                "Content-Type": ct,
                "Host": host,
                "X-TC-Action": action,
                "X-TC-Timestamp": str(timestamp),
                "X-TC-Version": version,
                "X-TC-Region": region
            }

            r = requests.post(endpoint, headers=headers, data=payload, timeout=30)
            res = r.json()
            if "Response" in res and "TargetText" in res["Response"]:
                return res["Response"]["TargetText"]
            if "Error" in res.get("Response", {}):
                err = res["Response"]["Error"]
                if "LimitExceeded" in err.get("Code", "") or "quota" in err.get("Message", "").lower():
                    return "[额度耗尽]"
                return f"[腾讯翻译错误: {res['Response']['Error'].get('Message', '未知')}]"
            return "[翻译失败]"
        except Exception as e:
            log_error(f"翻译失败: {e}")
            return f"[翻译失败: {e}]"


if __name__ == "__main__":
    app = QApplication(sys.argv)
    ball = FloatingBall()
    sys.exit(app.exec())