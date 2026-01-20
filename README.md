# PDF Merger

A simple and user-friendly desktop application to merge multiple PDF files into one. Built with Python and PyQt6.

## Features

- **Drag & Drop**: Easily add files by dragging them into the application.
- **Reorder**: Drag items in the list to change the merge order.
- **Custom Output Name**: Specify the name of the resulting merged PDF.
- **Remove/Clear**: Easily remove specific files or clear the entire list.

## Prerequisites

- Python 3.8 or higher
- `pip` (Python package installer)

## Installation

1. Clone the repository:
   ```bash
   git clone <YOUR_REPOSITORY_URL>
   cd PDFMerger
   ```

2. (Optional but recommended) Create and activate a virtual environment:
   ```bash
   # Linux/Mac
   python3 -m venv .venv
   source .venv/bin/activate

   # Windows
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. Install requirements:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the application with:
```bash
python main.py
```

1. Enter a name for the output file in the "Output Filename" field (e.g., `final_doc`).
2. Drag and drop your PDF files into the list area.
3. Reorder files if necessary.
4. Click **Merge PDFs**.
5. The merged file will be saved in the same directory (or the path you specified).

## Troubleshooting (Linux)

If you encounter an error like `qt.qpa.plugin: Could not load the Qt platform plugin "xcb"`, you may need to install the `libxcb-cursor0` library:

```bash
sudo apt-get install libxcb-cursor0
```

## License

MIT
