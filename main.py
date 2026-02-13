import sys
import os
from io import BytesIO
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QLineEdit, QListWidget, QPushButton, 
                             QMessageBox, QListWidgetItem, QAbstractItemView)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QDragEnterEvent, QDropEvent
from pypdf import PdfReader, PdfWriter
from PIL import Image, ImageOps

SUPPORTED_PDF_EXTENSIONS = {".pdf"}
SUPPORTED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
SUPPORTED_EXTENSIONS = SUPPORTED_PDF_EXTENSIONS | SUPPORTED_IMAGE_EXTENSIONS
A4_SIZE = (595, 842)  # points at 72 DPI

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
        invalid_files = []
        for url in links:
            ext = os.path.splitext(url)[1].lower()
            if os.path.exists(url) and ext in SUPPORTED_EXTENSIONS:
                item = QListWidgetItem(url)
                self.addItem(item)
            else:
                invalid_files.append(url)

        if invalid_files:
            QMessageBox.warning(
                self,
                "Unsupported or Invalid Files",
                "Only PDF and image files are supported.\n\nIgnored files:\n"
                + "\n".join(invalid_files),
            )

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
        list_label = QLabel("Drag and drop PDF or image files below (Drag to reorder):")
        layout.addWidget(list_label)

        self.list_widget = DragDropListWidget()
        layout.addWidget(self.list_widget)

        # Buttons Section
        btn_layout = QHBoxLayout()
        self.clear_btn = QPushButton("Clear List")
        self.clear_btn.clicked.connect(self.list_widget.clear)
        self.remove_btn = QPushButton("Remove Selected")
        self.remove_btn.clicked.connect(self.remove_selected)
        self.merge_btn = QPushButton("Merge to PDF")
        self.merge_btn.clicked.connect(self.merge_pdfs)

        btn_layout.addWidget(self.clear_btn)
        btn_layout.addWidget(self.remove_btn)
        btn_layout.addWidget(self.merge_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def remove_selected(self):
        for item in self.list_widget.selectedItems():
            self.list_widget.takeItem(self.list_widget.row(item))

    def image_to_pdf_page(self, image_path):
        with Image.open(image_path) as img:
            img = ImageOps.exif_transpose(img).convert("RGB")

            target_width, target_height = A4_SIZE
            image_ratio = img.width / img.height
            page_ratio = target_width / target_height

            if image_ratio > page_ratio:
                resized_width = target_width
                resized_height = int(target_width / image_ratio)
            else:
                resized_height = target_height
                resized_width = int(target_height * image_ratio)

            resized_img = img.resize((resized_width, resized_height), Image.Resampling.LANCZOS)
            page = Image.new("RGB", A4_SIZE, "white")
            x_offset = (target_width - resized_width) // 2
            y_offset = (target_height - resized_height) // 2
            page.paste(resized_img, (x_offset, y_offset))

            img_pdf_buffer = BytesIO()
            page.save(img_pdf_buffer, format="PDF")
            img_pdf_buffer.seek(0)
            reader = PdfReader(img_pdf_buffer)
            return reader.pages[0]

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
            for input_path in input_paths:
                ext = os.path.splitext(input_path)[1].lower()
                try:
                    if ext in SUPPORTED_PDF_EXTENSIONS:
                        merger.append(input_path)
                    elif ext in SUPPORTED_IMAGE_EXTENSIONS:
                        merger.add_page(self.image_to_pdf_page(input_path))
                    else:
                        raise ValueError(f"Unsupported file extension: {ext}")
                except Exception as file_error:
                    raise RuntimeError(f"Failed to process file '{input_path}': {file_error}") from file_error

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
