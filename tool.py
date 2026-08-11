import sys
import os
import re
import json
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLineEdit, QLabel, QListWidget, QListWidgetItem, QFileDialog,
    QMessageBox, QCheckBox, QSpinBox, QComboBox, QGroupBox, QGridLayout, QMenu
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QDragEnterEvent, QDropEvent,QIcon


class FileRenamer(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Batch File Renamer")
        self.setWindowIcon(QIcon("title no.png"))
        self.setFixedSize(800, 550)
        self.setAcceptDrops(True)
        self.files = []
        self.rename_history = []
        self.lang = "zh"
        self.lang_data = {}
        self.load_lang_files()
        self.init_ui()
        self.apply_styles()
        self.update_ui_texts()

    def load_lang_files(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        builtin = {
            "zh": {
                "title": "批量文件重命名工具", "import": "导入文件", "clear": "清空列表",
                "rules": "重命名规则", "prefix": "前缀：", "suffix": "后缀：",
                "start_num": "起始序号：", "digits": "位数：", "find": "查找：", "replace": "替换为：",
                "regex": "使用正则表达式", "case": "大小写：",
                "case_keep": "保持原样", "case_lower": "全部小写", "case_upper": "全部大写",
                "case_capitalize": "首字母大写", "case_title": "每个词首字母大写",
                "use_number": "添加序号", "delete": "删除选中文件",
                "confirm_delete": "确定要删除 {n} 个文件吗？\n文件将移入回收站，可恢复。",
                "undo": "撤销", "rename": "执行重命名", "count": "共 {n} 个文件",
                "no_files": "没有文件可重命名", "complete": "成功重命名 {n} 个文件",
                "no_undo": "没有可撤销的操作", "undo_done": "已恢复 {n} 个文件名",
                "confirm": "确认删除", "error": "错误", "tip": "提示", "rename_fail": "重命名失败",
                "ph_prefix": "例如：旅行_", "ph_suffix": "例如：_最终版",
                "ph_find": "要替换的文字", "ph_replace": "新文字（留空则删除）",
                "export_template": "导出模板", "import_lang": "导入语言包",
                "lang_loaded": "语言包已加载", "import_fail": "导入失败",
                "export_done": "模板已导出", "select_lang_file": "选择语言包",
                "save_template": "导出语言包模板",
                "help_title": "使用说明",
                "help_text": "1. 导入文件：拖拽或点击导入按钮\n2. 设置规则：前缀、后缀、序号、替换文字\n3. 执行重命名：点击执行按钮\n\n提示：可右键删除不需要的文件\n改错了点撤销恢复",
            },
            "en": {
                "title": "Batch File Renamer", "import": "Import Files", "clear": "Clear List",
                "rules": "Rename Rules", "prefix": "Prefix:", "suffix": "Suffix:",
                "start_num": "Start Number:", "digits": "Digits:", "find": "Find:", "replace": "Replace:",
                "regex": "Use Regex", "case": "Case:",
                "case_keep": "Keep Original", "case_lower": "lowercase", "case_upper": "UPPERCASE",
                "case_capitalize": "Capitalize", "case_title": "Title Case",
                "use_number": "Add Number", "delete": "Delete Selected",
                "confirm_delete": "Delete {n} file(s)?\nFiles will be moved to recycle bin.",
                "undo": "Undo", "rename": "Rename", "count": "{n} file(s)",
                "no_files": "No files to rename", "complete": "Renamed {n} file(s)",
                "no_undo": "Nothing to undo", "undo_done": "Restored {n} file name(s)",
                "confirm": "Confirm Delete", "error": "Error", "tip": "Tip", "rename_fail": "Rename Failed",
                "ph_prefix": "e.g. Travel_", "ph_suffix": "e.g. _final",
                "ph_find": "Text to find", "ph_replace": "Replace with (empty to delete)",
                "export_template": "Export Template", "import_lang": "Import Lang Pack",
                "lang_loaded": "Language pack loaded", "import_fail": "Import failed",
                "export_done": "Template exported", "select_lang_file": "Select Language Pack",
                "save_template": "Save Template","help_title": "Help",
"help_text": "1. Import files: drag & drop or click Import\n2. Set rules: prefix, suffix, numbering, replace\n3. Execute: click Rename button\n\nTip: Right-click to delete unwanted files\nUse Undo to revert mistakes",
            },
            "ja": {
                "title": "一括ファイル名変更ツール", "import": "ファイル読込", "clear": "リストクリア",
                "rules": "変更ルール", "prefix": "接頭辞：", "suffix": "接尾辞：",
                "start_num": "開始番号：", "digits": "桁数：", "find": "検索：", "replace": "置換：",
                "regex": "正規表現", "case": "大文字小文字：",
                "case_keep": "そのまま", "case_lower": "すべて小文字", "case_upper": "すべて大文字",
                "case_capitalize": "先頭大文字", "case_title": "単語先頭大文字",
                "use_number": "番号追加", "delete": "選択削除",
                "confirm_delete": "{n}個のファイルを削除しますか？\nごみ箱に移動します。",
                "undo": "元に戻す", "rename": "名前変更実行", "count": "全 {n} ファイル",
                "no_files": "ファイルがありません", "complete": "{n} ファイルの名前変更完了",
                "no_undo": "戻す操作はありません", "undo_done": "{n} ファイル名を復元しました",
                "confirm": "削除確認", "error": "エラー", "tip": "ヒント", "rename_fail": "名前変更失敗",
                "ph_prefix": "例：旅行_", "ph_suffix": "例：_最終版",
                "ph_find": "検索文字", "ph_replace": "置換文字（空で削除）",
                "export_template": "テンプレート出力", "import_lang": "言語読込",
                "lang_loaded": "言語パックを読み込みました", "import_fail": "読込失敗",
                "export_done": "テンプレートを出力しました", "select_lang_file": "言語ファイル選択",
                "save_template": "テンプレート保存","help_title": "使い方",
"help_text": "1. ファイル読込：ドラッグ＆ドロップまたはボタン\n2. ルール設定：接頭辞、接尾辞、番号、置換\n3. 実行：名前変更ボタンをクリック\n\nヒント：右クリックで不要ファイルを削除\n元に戻すで復元可能",
            },
        }
        self.lang_data = {k: v for k, v in builtin.items()}

        for code in ["zh", "en", "ja"]:
            path = os.path.join(base_dir, f"lang_{code}.json")
            if os.path.exists(path):
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        self.lang_data[code] = json.load(f)
                except:
                    pass

    def show_help(self):
        QMessageBox.information(self, self.t("help_title"), self.t("help_text"))

    def t(self, key, **kwargs):
        text = self.lang_data.get(self.lang, {}).get(key, key)
        if kwargs:
            text = text.format(**kwargs)
        return text

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)

        top_layout = QHBoxLayout()
        self.btn_import = QPushButton()
        self.btn_import.clicked.connect(self.import_files)
        top_layout.addWidget(self.btn_import)
        self.btn_clear = QPushButton()
        self.btn_clear.clicked.connect(self.clear_list)
        top_layout.addWidget(self.btn_clear)
        self.btn_help = QPushButton()
        self.btn_help.clicked.connect(self.show_help)
        top_layout.addWidget(self.btn_help)
        top_layout.addStretch()

        self.lang_combo = QComboBox()
        self.lang_combo.addItems(list(self.lang_data.keys()))
        self.lang_combo.currentIndexChanged.connect(self.switch_lang)
        top_layout.addWidget(self.lang_combo)

        self.btn_import_lang = QPushButton()
        self.btn_import_lang.clicked.connect(self.import_lang)
        top_layout.addWidget(self.btn_import_lang)

        self.btn_export_lang = QPushButton()
        self.btn_export_lang.clicked.connect(self.export_lang)
        top_layout.addWidget(self.btn_export_lang)

        layout.addLayout(top_layout)

        self.file_list = QListWidget()
        self.file_list.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        self.file_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.file_list.customContextMenuRequested.connect(self.show_context_menu)
        layout.addWidget(self.file_list)

        self.rules_group = QGroupBox()
        rules_layout = QGridLayout(self.rules_group)
        rules_layout.setSpacing(10)

        self.prefix_label = QLabel()
        rules_layout.addWidget(self.prefix_label, 0, 0)
        self.prefix_input = QLineEdit()
        self.prefix_input.textChanged.connect(self.refresh_preview)
        rules_layout.addWidget(self.prefix_input, 0, 1)

        self.suffix_label = QLabel()
        rules_layout.addWidget(self.suffix_label, 0, 2)
        self.suffix_input = QLineEdit()
        self.suffix_input.textChanged.connect(self.refresh_preview)
        rules_layout.addWidget(self.suffix_input, 0, 3)

        self.start_label = QLabel()
        rules_layout.addWidget(self.start_label, 1, 0)
        self.start_num = QSpinBox()
        self.start_num.setRange(0, 9999)
        self.start_num.setValue(1)
        self.start_num.valueChanged.connect(self.refresh_preview)
        rules_layout.addWidget(self.start_num, 1, 1)

        self.digits_label = QLabel()
        rules_layout.addWidget(self.digits_label, 1, 2)
        self.num_digits = QSpinBox()
        self.num_digits.setRange(1, 6)
        self.num_digits.setValue(3)
        self.num_digits.valueChanged.connect(self.refresh_preview)
        rules_layout.addWidget(self.num_digits, 1, 3)

        self.use_number_cb = QCheckBox()
        self.use_number_cb.setChecked(True)
        self.use_number_cb.stateChanged.connect(self.refresh_preview)
        rules_layout.addWidget(self.use_number_cb, 1, 4)

        self.find_label = QLabel()
        rules_layout.addWidget(self.find_label, 2, 0)
        self.find_input = QLineEdit()
        self.find_input.textChanged.connect(self.refresh_preview)
        rules_layout.addWidget(self.find_input, 2, 1)

        self.replace_label = QLabel()
        rules_layout.addWidget(self.replace_label, 2, 2)
        self.replace_input = QLineEdit()
        self.replace_input.textChanged.connect(self.refresh_preview)
        rules_layout.addWidget(self.replace_input, 2, 3)

        options_layout = QHBoxLayout()
        self.regex_cb = QCheckBox()
        self.regex_cb.stateChanged.connect(self.refresh_preview)
        options_layout.addWidget(self.regex_cb)

        self.case_label = QLabel()
        options_layout.addWidget(self.case_label)
        self.case_combo = QComboBox()
        self.case_combo.currentIndexChanged.connect(self.refresh_preview)
        options_layout.addWidget(self.case_combo)

        options_layout.addStretch()
        rules_layout.addLayout(options_layout, 3, 0, 1, 4)

        layout.addWidget(self.rules_group)

        bottom_layout = QHBoxLayout()
        self.file_count_label = QLabel()
        bottom_layout.addWidget(self.file_count_label)
        bottom_layout.addStretch()
        self.btn_undo = QPushButton()
        self.btn_undo.clicked.connect(self.undo_rename)
        bottom_layout.addWidget(self.btn_undo)
        self.btn_rename = QPushButton()
        self.btn_rename.clicked.connect(self.execute_rename)
        bottom_layout.addWidget(self.btn_rename)
        layout.addLayout(bottom_layout)

    def switch_lang(self):
        available = list(self.lang_data.keys())
        idx = self.lang_combo.currentIndex()
        if idx < len(available):
            self.lang = available[idx]
            self.update_ui_texts()
            self.btn_help.setText(self.t("help_title"))

    def update_ui_texts(self):
        self.setWindowTitle(self.t("title"))
        self.btn_import.setText(self.t("import"))
        self.btn_clear.setText(self.t("clear"))
        self.rules_group.setTitle(self.t("rules"))
        self.prefix_label.setText(self.t("prefix"))
        self.suffix_label.setText(self.t("suffix"))
        self.start_label.setText(self.t("start_num"))
        self.digits_label.setText(self.t("digits"))
        self.find_label.setText(self.t("find"))
        self.replace_label.setText(self.t("replace"))
        self.regex_cb.setText(self.t("regex"))
        self.case_label.setText(self.t("case"))
        self.case_combo.clear()
        self.case_combo.addItems([self.t("case_keep"), self.t("case_lower"), self.t("case_upper"), self.t("case_capitalize"), self.t("case_title")])
        self.use_number_cb.setText(self.t("use_number"))
        self.btn_undo.setText(self.t("undo"))
        self.btn_rename.setText(self.t("rename"))
        self.btn_import_lang.setText(self.t("import_lang"))
        self.btn_export_lang.setText(self.t("export_template"))
        self.file_count_label.setText(self.t("count", n=len(self.files)))
        self.prefix_input.setPlaceholderText(self.t("ph_prefix"))
        self.suffix_input.setPlaceholderText(self.t("ph_suffix"))
        self.find_input.setPlaceholderText(self.t("ph_find"))
        self.replace_input.setPlaceholderText(self.t("ph_replace"))
        self.btn_help.setText(self.t("help_title"))

    def import_lang(self):
        file, _ = QFileDialog.getOpenFileName(self, self.t("select_lang_file"), "", "JSON (*.json)")
        if not file:
            return
        try:
            with open(file, "r", encoding="utf-8") as f:
                data = json.load(f)
            name = os.path.splitext(os.path.basename(file))[0]
            self.lang_data[name] = data
            self.lang_combo.addItem(name)
            self.lang_combo.setCurrentIndex(self.lang_combo.count() - 1)
            QMessageBox.information(self, self.t("tip"), f"{self.t('lang_loaded')}：{name}")
        except Exception as e:
            QMessageBox.warning(self, self.t("error"), f"{self.t('import_fail')}：{e}")

    def export_lang(self):
        file, _ = QFileDialog.getSaveFileName(self, self.t("save_template"), "lang_template.json", "JSON (*.json)")
        if not file:
            return
        try:
            with open(file, "w", encoding="utf-8") as f:
                json.dump(self.lang_data.get(self.lang, {}), f, ensure_ascii=False, indent=2)
            QMessageBox.information(self, self.t("tip"), f"{self.t('export_done')}：{file}")
        except Exception as e:
            QMessageBox.warning(self, self.t("error"), f"{self.t('import_fail')}：{e}")

    def apply_styles(self):
        self.setStyleSheet("""
            QWidget { background-color: #1f1f1f; color: #e0e0e0; font-size: 13px; }
            QGroupBox { border: 1px solid #3a3a3a; border-radius: 8px; margin-top: 12px; padding-top: 16px; font-weight: bold; color: #ffffff; }
            QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 6px; }
            QLineEdit, QSpinBox, QComboBox { background-color: #2b2b2b; border: 1px solid #3a3a3a; border-radius: 6px; padding: 6px 10px; color: #e0e0e0; }
            QLineEdit:focus, QSpinBox:focus, QComboBox:focus { border-color: #4da3ff; }
            QComboBox::drop-down { border: none; }
            QComboBox QAbstractItemView { background-color: #2b2b2b; color: #e0e0e0; selection-background-color: #3a3a3a; }
            QListWidget { background-color: #2b2b2b; border: 1px solid #3a3a3a; border-radius: 8px; padding: 4px; }
            QListWidget::item { padding: 6px; border-radius: 4px; }
            QListWidget::item:selected { background-color: rgba(77,163,255,20); }
            QPushButton { background-color: #2b2b2b; color: #e0e0e0; border: 1px solid #3a3a3a; border-radius: 6px; padding: 8px 16px; font-weight: bold; }
            QPushButton:hover { background-color: #3a3a3a; }
            QPushButton#rename_btn { background-color: #0059c4; color: #ffffff; border: none; }
            QPushButton#rename_btn:hover { background-color: #0070e0; }
        """)
        self.btn_rename.setObjectName("rename_btn")

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        self.add_files([url.toLocalFile() for url in event.mimeData().urls()])

    def import_files(self):
        files, _ = QFileDialog.getOpenFileNames(self, self.t("import"))
        if files:
            self.add_files(files)

    def add_files(self, paths):
        for path in paths:
            if os.path.isfile(path):
                dir_name = os.path.dirname(path)
                file_name = os.path.basename(path)
                self.files.append((dir_name, file_name))
            elif os.path.isdir(path):
                for f in os.listdir(path):
                    full = os.path.join(path, f)
                    if os.path.isfile(full):
                        self.files.append((path, f))
        self.refresh_preview()

    def clear_list(self):
        self.files.clear()
        self.file_list.clear()
        self.file_count_label.setText(self.t("count", n=0))

    def refresh_preview(self):
        self.file_list.clear()
        for i, (dir_path, old_name) in enumerate(self.files):
            new_name = self.generate_new_name(old_name, i)
            item = QListWidgetItem(f"{old_name}  ->  {new_name}")
            item.setData(Qt.ItemDataRole.UserRole, (dir_path, old_name))
            item.setCheckState(Qt.CheckState.Checked)
            self.file_list.addItem(item)
        self.file_count_label.setText(self.t("count", n=len(self.files)))

    def generate_new_name(self, old_name, index):
        name, ext = os.path.splitext(old_name)
        new_name = name

        find_text = self.find_input.text()
        if find_text:
            replace_text = self.replace_input.text()
            if self.regex_cb.isChecked():
                try:
                    new_name = re.sub(find_text, replace_text, new_name)
                except:
                    pass
            else:
                new_name = new_name.replace(find_text, replace_text)

        prefix = self.prefix_input.text()
        suffix = self.suffix_input.text()
        new_name = f"{prefix}{new_name}{suffix}"

        if self.use_number_cb.isChecked():
            num = self.start_num.value() + index
            digits = self.num_digits.value()
            new_name = f"{new_name}_{str(num).zfill(digits)}"

        case_mode = self.case_combo.currentIndex()
        if case_mode == 1:
            new_name = new_name.lower()
        elif case_mode == 2:
            new_name = new_name.upper()
        elif case_mode == 3:
            new_name = new_name.capitalize()
        elif case_mode == 4:
            new_name = new_name.title()

        return new_name + ext

    def show_context_menu(self, pos):
        menu = QMenu(self)
        delete_action = QAction(self.t("delete"), self)
        delete_action.triggered.connect(self.delete_selected)
        menu.addAction(delete_action)
        menu.exec(self.file_list.mapToGlobal(pos))

    def delete_selected(self):
        selected = self.file_list.selectedItems()
        if not selected:
            return
        confirm = QMessageBox.question(
            self, self.t("confirm"),
            self.t("confirm_delete", n=len(selected)),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if confirm != QMessageBox.StandardButton.Yes:
            return
        for item in selected:
            dir_path, file_name = item.data(Qt.ItemDataRole.UserRole)
            full_path = os.path.join(dir_path, file_name)
            try:
                import send2trash
                send2trash.send2trash(full_path)
            except:
                try:
                    os.remove(full_path)
                except:
                    pass
            self.files = [(d, f) for d, f in self.files if not (d == dir_path and f == file_name)]
        self.refresh_preview()

    def execute_rename(self):
        if not self.files:
            QMessageBox.warning(self, self.t("tip"), self.t("no_files"))
            return
        history_snapshot = []
        success = 0
        for i in range(self.file_list.count()):
            item = self.file_list.item(i)
            if item.checkState() != Qt.CheckState.Checked:
                continue
            dir_path, old_name = item.data(Qt.ItemDataRole.UserRole)
            new_name = self.generate_new_name(old_name, i)
            old_path = os.path.join(dir_path, old_name)
            new_path = os.path.join(dir_path, new_name)
            if old_name == new_name:
                continue
            if os.path.exists(new_path):
                base, ext = os.path.splitext(new_name)
                counter = 1
                while os.path.exists(os.path.join(dir_path, f"{base}_{counter}{ext}")):
                    counter += 1
                new_name = f"{base}_{counter}{ext}"
                new_path = os.path.join(dir_path, new_name)
            try:
                os.rename(old_path, new_path)
                history_snapshot.append((dir_path, new_name, old_name))
                success += 1
            except Exception as e:
                QMessageBox.warning(self, self.t("error"), f"{self.t('rename_fail')}：{old_name}\n{e}")
        if history_snapshot:
            self.rename_history.append(history_snapshot)
        self.files = []
        for i in range(self.file_list.count()):
            item = self.file_list.item(i)
            if item.checkState() == Qt.CheckState.Checked:
                continue
            dir_path, old_name = item.data(Qt.ItemDataRole.UserRole)
            self.files.append((dir_path, old_name))
        self.refresh_preview()
        QMessageBox.information(self, self.t("tip"), self.t("complete", n=success))

    def undo_rename(self):
        if not self.rename_history:
            QMessageBox.information(self, self.t("tip"), self.t("no_undo"))
            return
        last_batch = self.rename_history.pop()
        count = 0
        for dir_path, current_name, original_name in last_batch:
            try:
                os.rename(os.path.join(dir_path, current_name), os.path.join(dir_path, original_name))
                count += 1
            except:
                pass
        QMessageBox.information(self, self.t("tip"), self.t("undo_done", n=count))
        self.files.clear()
        self.file_list.clear()
        self.refresh_preview()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FileRenamer()
    window.show()
    sys.exit(app.exec())