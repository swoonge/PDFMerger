# .venv/bin/python main.py
import sys
import os
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QLineEdit, QListWidget, QPushButton, 
                             QMessageBox, QListWidgetItem, QAbstractItemView)
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QDragEnterEvent, QDropEvent
from pypdf import PdfWriter

class DragDropListWidget(QListWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove) # Allow reordering

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            event.setDropAction(Qt.DropAction.CopyAction)
            event.accept()
        else:
            super().dragMoveEvent(event)

    def dropEvent(self, event: QDropEvent):
        if event.mimeData().hasUrls():
            event.setDropAction(Qt.DropAction.CopyAction)
            event.accept()
            links = []
            for url in event.mimeData().urls():
                links.append(str(url.toLocalFile()))
            self.addpkgs(links)
        else:
            super().dropEvent(event)

    def addpkgs(self, links):
        for url in links:
            if os.path.exists(url) and url.lower().endswith('.pdf'):
                # Avoid duplicates if desired, or allow them. 
                # For merging, sometimes duplication is intended, but usually not.
                # Let's allow it for flexibility or user can remove it.
                item = QListWidgetItem(url)
                self.addItem(item)
            else:
                print(f"Ignored non-pdf or invalid file: {url}")

class PDFMergerApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PDF Merger with Drag & Drop")
        self.resize(600, 400)
        self.initUI()

    def initUI(self):
        layout = QVBoxLayout()

        # Output Filename Section
        name_layout = QHBoxLayout()
        name_label = QLabel("Output Filename:")
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("merged.pdf")
        name_layout.addWidget(name_label)
        name_layout.addWidget(self.name_input)
        layout.addLayout(name_layout)

        # List Widget Section
        list_label = QLabel("Drag and drop PDF files below (Drag to reorder):")
        layout.addWidget(list_label)

        self.list_widget = DragDropListWidget()
        layout.addWidget(self.list_widget)

        # Buttons Section
        btn_layout = QHBoxLayout()
        self.clear_btn = QPushButton("Clear List")
        self.clear_btn.clicked.connect(self.list_widget.clear)
        self.remove_btn = QPushButton("Remove Selected")
        self.remove_btn.clicked.connect(self.remove_selected)
        self.merge_btn = QPushButton("Merge PDFs")
        self.merge_btn.clicked.connect(self.merge_pdfs)

        btn_layout.addWidget(self.clear_btn)
        btn_layout.addWidget(self.remove_btn)
        btn_layout.addWidget(self.merge_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def remove_selected(self):
        for item in self.list_widget.selectedItems():
            self.list_widget.takeItem(self.list_widget.row(item))

    def merge_pdfs(self):
        output_filename = self.name_input.text().strip()
        if not output_filename:
            QMessageBox.warning(self, "Input Error", "Please enter an output filename.")
            return

        if not output_filename.lower().endswith('.pdf'):
            output_filename += '.pdf'

        count = self.list_widget.count()
        if count == 0:
            QMessageBox.warning(self, "Input Error", "No PDF files to merge.")
            return

        input_paths = [self.list_widget.item(i).text() for i in range(count)]

        try:
            merger = PdfWriter()
            for pdf in input_paths:
                merger.append(pdf)
            
            # Determine output path. currently saving in the same directory as the first file 
            # or current working directory if not absolute.
            # Let's use simple absolute path logic or default to CWD.
            # If user didn't provide a path, just a name, save in CWD.
            
            merger.write(output_filename)
            merger.close()
            
            QMessageBox.information(self, "Success", f"Successfully merged {count} files into:\n{os.path.abspath(output_filename)}")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred while merging:\n{str(e)}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    ex = PDFMergerApp()
    ex.show()
    sys.exit(app.exec())
