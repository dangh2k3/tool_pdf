import tkinter as tk
from tkinter import filedialog, messagebox
import PyPDF2
import os
from pdf2image import convert_from_path
from PIL import Image, ImageTk
from tkinterdnd2 import *

class PDFSplitterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Tách File PDF")
        self.root.minsize(800, 600)  # Kích thước tối thiểu cửa sổ
        self.pdf_path = ""
        self.total_pages = 0
        self.current_page = 1
        self.photo = None

        # Tạo giao diện
        self.setup_ui()

    def setup_ui(self):
        # Khung chính
        main_frame = tk.Frame(self.root)
        main_frame.pack(padx=10, pady=10, fill="both", expand=True)

        # Khung chọn file và thư mục
        input_frame = tk.LabelFrame(main_frame, text="Chọn File và Thư mục", padx=5, pady=5)
        input_frame.pack(fill="x", padx=5, pady=5)

        tk.Label(input_frame, text="File PDF:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.input_pdf_entry = tk.Entry(input_frame, width=40)
        self.input_pdf_entry.grid(row=0, column=1, padx=5, pady=5)
        self.input_pdf_entry.drop_target_register(DND_FILES)
        self.input_pdf_entry.dnd_bind('<<Drop>>', self.handle_drop)
        tk.Button(input_frame, text="Chọn File", command=self.select_input_file).grid(row=0, column=2, padx=5, pady=5)

        tk.Label(input_frame, text="Thư mục lưu:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.output_dir_entry = tk.Entry(input_frame, width=40)
        self.output_dir_entry.grid(row=1, column=1, padx=5, pady=5)
        tk.Button(input_frame, text="Chọn Thư mục", command=self.select_output_dir).grid(row=1, column=2, padx=5, pady=5)

        # Khung xem trước
        preview_frame = tk.LabelFrame(main_frame, text="Xem Trước PDF", padx=5, pady=5)
        preview_frame.pack(side="right", padx=5, pady=5, fill="both", expand=True)

        # Điều khiển xem trước
        preview_controls = tk.Frame(preview_frame)
        preview_controls.pack(fill="x", padx=5, pady=5)

        tk.Label(preview_controls, text="Trang:").pack(side="left", padx=5)
        self.page_preview_entry = tk.Entry(preview_controls, width=5)
        self.page_preview_entry.pack(side="left", padx=5)
        tk.Button(preview_controls, text="Hiển thị", command=self.show_preview).pack(side="left", padx=5)
        tk.Button(preview_controls, text="Trang Trước", command=self.prev_page).pack(side="left", padx=5)
        tk.Button(preview_controls, text="Trang Sau", command=self.next_page).pack(side="left", padx=5)

        # Khu vực hiển thị ảnh
        self.preview_label = tk.Label(preview_frame, text="Chưa có file PDF được chọn", bg="white", width=40, height=25)
        self.preview_label.pack(padx=5, pady=5, fill="both", expand=True)

        # Khung tách file
        split_frame = tk.LabelFrame(main_frame, text="Tách File", padx=5, pady=5)
        split_frame.pack(fill="x", padx=5, pady=5)

        tk.Label(split_frame, text="Khoảng trang (ví dụ: 1-10,11-20):").grid(row=0, column=0, padx=5, pady=5)
        self.page_ranges_entry = tk.Entry(split_frame, width=40)
        self.page_ranges_entry.grid(row=0, column=1, padx=5, pady=5)
        tk.Button(split_frame, text="Tách File", command=self.on_split_button_click).grid(row=1, column=0, columnspan=2, pady=10)

    def handle_drop(self, event):
        file_path = event.data
        if file_path.startswith('{') and file_path.endswith('}'):
            file_path = file_path[1:-1]
        if file_path.lower().endswith('.pdf'):
            self.pdf_path = file_path
            self.input_pdf_entry.delete(0, tk.END)
            self.input_pdf_entry.insert(0, os.path.basename(file_path))
            try:
                with open(file_path, 'rb') as file:
                    reader = PyPDF2.PdfReader(file)
                    self.total_pages = len(reader.pages)
                self.current_page = 1
                self.page_preview_entry.delete(0, tk.END)
                self.page_preview_entry.insert(0, str(self.current_page))
                self.show_preview()
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể mở file PDF: {e}")
        else:
            messagebox.showerror("Lỗi", "Vui lòng chọn file PDF.")

    def select_input_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
        if file_path:
            self.pdf_path = file_path
            self.input_pdf_entry.delete(0, tk.END)
            self.input_pdf_entry.insert(0, os.path.basename(file_path))
            try:
                with open(file_path, 'rb') as file:
                    reader = PyPDF2.PdfReader(file)
                    self.total_pages = len(reader.pages)
                self.current_page = 1
                self.page_preview_entry.delete(0, tk.END)
                self.page_preview_entry.insert(0, str(self.current_page))
                self.show_preview()
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể mở file PDF: {e}")

    def select_output_dir(self):
        dir_path = filedialog.askdirectory()
        if dir_path:
            self.output_dir_entry.delete(0, tk.END)
            self.output_dir_entry.insert(0, dir_path)

    def show_preview(self):
        try:
            page_num = int(self.page_preview_entry.get())
            if page_num < 1 or page_num > self.total_pages:
                messagebox.showwarning("Cảnh báo", f"Trang {page_num} không hợp lệ. Vui lòng chọn từ 1 đến {self.total_pages}.")
                return
            self.current_page = page_num
            images = convert_from_path(self.pdf_path, first_page=page_num, last_page=page_num)
            img = images[0]
            img = img.resize((300, 400), Image.Resampling.LANCZOS)
            self.photo = ImageTk.PhotoImage(img)
            self.preview_label.configure(image=self.photo, text="")
        except ValueError:
            messagebox.showerror("Lỗi", "Vui lòng nhập số trang hợp lệ.")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể hiển thị trang: {e}")

    def prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self.page_preview_entry.delete(0, tk.END)
            self.page_preview_entry.insert(0, str(self.current_page))
            self.show_preview()

    def next_page(self):
        if self.current_page < self.total_pages:
            self.current_page += 1
            self.page_preview_entry.delete(0, tk.END)
            self.page_preview_entry.insert(0, str(self.current_page))
            self.show_preview()

    def split_pdf(self, input_pdf, output_dir, page_ranges):
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        try:
            with open(input_pdf, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                total_pages = len(reader.pages)
                for idx, (start, end) in enumerate(page_ranges, 1):
                    start_page = start - 1
                    end_page = end - 1
                    if start_page < 0 or end_page >= total_pages or start_page > end_page:
                        messagebox.showwarning("Cảnh báo", f"Khoảng trang {start}-{end} không hợp lệ. Bỏ qua.")
                        continue
                    writer = PyPDF2.PdfWriter()
                    for page in range(start_page, end_page + 1):
                        writer.add_page(reader.pages[page])
                    output_filename = f"{output_dir}/part_{idx}_pages_{start}-{end}.pdf"
                    with open(output_filename, 'wb') as output_file:
                        writer.write(output_file)
            messagebox.showinfo("Thành công", "Tách file PDF thành công!")
        except FileNotFoundError:
            messagebox.showerror("Lỗi", f"Không tìm thấy file: {input_pdf}")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi: {e}")

    def on_split_button_click(self):
        input_pdf = self.pdf_path
        output_dir = self.output_dir_entry.get()
        ranges_str = self.page_ranges_entry.get()
        if not input_pdf or not output_dir:
            messagebox.showerror("Lỗi", "Vui lòng chọn file PDF và thư mục lưu.")
            return
        try:
            page_ranges = [tuple(map(int, r.split('-'))) for r in ranges_str.split(',')]
        except ValueError:
            messagebox.showerror("Lỗi", "Định dạng khoảng trang không hợp lệ. Vui lòng nhập theo dạng '1-10,11-20'.")
            return
        self.split_pdf(input_pdf, output_dir, page_ranges)

if __name__ == "__main__":
    root = TkinterDnD.Tk()
    app = PDFSplitterApp(root)
    root.mainloop()