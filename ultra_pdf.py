import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import fitz  # PyMuPDF
import os

class PDFMergerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF & Image Merger")
        self.root.geometry("500x600")
        
        # Internal state: list of full file paths
        self.file_list = []

        # --- Asset Loading ---
        # Note: Ensure these files exist in an 'assets' folder
        try:
            up_img = Image.open("assets/arrow_up.jpeg").resize((20, 20))
            self.up_icon = ImageTk.PhotoImage(up_img)
            # You can do the same for down_icon if you have the file
        except:
            self.up_icon = None

        # --- UI Layout ---
        self.label = tk.Label(root, text="Selected Files:", font=('Arial', 10, 'bold'))
        self.label.pack(pady=5)
        
        # Listbox to visualize the queue
        self.listbox = tk.Listbox(root, selectmode=tk.SINGLE, width=60, height=15)
        self.listbox.pack(pady=5, padx=10)

        # Main Action Buttons
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Add Files", command=self.add_files).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="Clear All", command=self.clear_list).grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="Merge & Save", command=self.process_merge, bg="#2ecc71", fg="white").grid(row=0, column=2, padx=5)

        # Reordering Controls
        reorder_frame = tk.Frame(root)
        reorder_frame.pack(pady=10)

        # Using your image for the "Up" button
        self.up_btn = tk.Button(reorder_frame, image=self.up_icon, text=" Up", compound="left", command=lambda: self.move_file(-1))
        self.up_btn.grid(row=0, column=0, padx=10)

        self.down_btn = tk.Button(reorder_frame, text="Down ↓", command=lambda: self.move_file(1))
        self.down_btn.grid(row=0, column=1, padx=10)

    def add_files(self):
        """Opens file dialog and adds paths to the list."""
        files = filedialog.askopenfilenames(
            title="Select PDF or Image files",
            filetypes=[("All Supported", "*.pdf *.png *.jpg *.jpeg"), ("PDF files", "*.pdf"), ("Images", "*.png *.jpg *.jpeg")]
        )
        for f in files:
            if f not in self.file_list:
                self.file_list.append(f)
                self.listbox.insert(tk.END, os.path.basename(f))

    def move_file(self, direction):
        """Moves the selected item up or down in the list."""
        selected = self.listbox.curselection()
        if not selected:
            return
        
        idx = selected[0]
        new_idx = idx + direction
        
        if 0 <= new_idx < len(self.file_list):
            # Swap data
            self.file_list[idx], self.file_list[new_idx] = self.file_list[new_idx], self.file_list[idx]
            # Update UI
            self.refresh_listbox()
            self.listbox.select_set(new_idx)

    def refresh_listbox(self):
        self.listbox.delete(0, tk.END)
        for f in self.file_list:
            self.listbox.insert(tk.END, os.path.basename(f))

    def clear_list(self):
        self.file_list = []
        self.listbox.delete(0, tk.END)

    def process_merge(self):
        """The core merging logic from your original script."""
        if not self.file_list:
            messagebox.showwarning("Empty List", "Please add some files first!")
            return

        save_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF file", "*.pdf")])
        if not save_path:
            return

        doc_out = fitz.open()
        
        try:
            for path in self.file_list:
                if path.lower().endswith((".png", ".jpg", ".jpeg")):
                    # Create a temporary PDF page for the image
                    img_doc = fitz.open()
                    # Standard A4 dimensions
                    page = img_doc.new_page(width=595, height=842)
                    page.insert_image(fitz.Rect(0, 0, 595, 842), filename=path, keep_proportion=True)
                    doc_out.insert_pdf(img_doc)
                    img_doc.close()
                else:
                    # Append existing PDF
                    with fitz.open(path) as f:
                        doc_out.insert_pdf(f)

            doc_out.save(save_path)
            doc_out.close()
            messagebox.showinfo("Done", "Files merged successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to merge: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = PDFMergerApp(root)
    root.mainloop()