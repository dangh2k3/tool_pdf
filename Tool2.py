import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tkinterdnd2 import TkinterDnD, DND_FILES
from pdf2image import convert_from_path
from PIL import Image, ImageTk
from pypdf import PdfReader, PdfWriter
import os
import sys

def get_poppler_path():
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
        poppler_path = os.path.join(base_path, 'poppler', 'Library', 'bin')
    else:
        poppler_path = r"D:\Release-24.08.0-0\poppler-24.08.0\Library\bin"
    return poppler_path

class ModernPDFSelectorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Trình Chọn Trang PDF - Giao Diện Hiện Đại")
        
        # Adjust window size for 1366x768 resolution
        screen_width = 1366
        screen_height = 768
        window_width = int(screen_width * 0.85)
        window_height = int(screen_height * 0.85)
        self.root.geometry(f"{window_width}x{window_height}")
        self.root.configure(bg='#f0f0f0')
        self.root.minsize(600, 400)
        
        # Configure modern style
        self.setup_styles()
        
        self.images = []
        self.check_vars = []
        self.pages_images = []
        self.pdf_path = None
        self.output_dir = None
        self.thumbnail_size = (180, 250)
        self.num_columns = 4
        self.resize_timer = None
        
        self.merge_files = []
        self.merge_images = []  # Danh sách các PhotoImage
        self.merge_pages = []   # Danh sách các trang PIL Image cho từng file
        self.merge_page_counts = []  # Lưu số trang của mỗi file
        # Enable drag and drop
        self.root.drop_target_register(DND_FILES)
        self.root.dnd_bind('<<Drop>>', self.handle_drop)
        
        self.create_modern_interface()
        
        # Bind window resize event
        self.root.bind("<Configure>", self.on_window_resize)
        
    def setup_styles(self):
        """Configure modern ttk styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('Primary.TButton',
                       background='#2196F3',
                       foreground='white',
                       font=('Segoe UI', self.scale_font(11), 'bold'),
                       padding=(15, 8))
        
        style.configure('Secondary.TButton',
                       background='#757575',
                       foreground='white',
                       font=('Segoe UI', self.scale_font(10)),
                       padding=(12, 6))
        
        style.configure('Success.TButton',
                       background='#4CAF50',
                       foreground='white',
                       font=('Segoe UI', self.scale_font(12), 'bold'),
                       padding=(20, 10))
        
        style.configure('Card.TFrame',
                       background='white',
                       relief='flat',
                       borderwidth=1)
        
    def create_modern_interface(self):
        """Create modern, organized interface"""
        main_container = tk.Frame(self.root, bg='#f0f0f0')
        main_container.pack(fill='both', expand=True, padx=5, pady=5)
        
        self.create_header(main_container)
        self.create_control_panel(main_container)
        self.create_content_area(main_container)
        self.create_status_bar(main_container)
        
    def create_header(self, parent):
        """Create header with title, file selection, guide button, and merge button"""
        header_frame = tk.Frame(parent, bg='#2196F3', height=60)
        header_frame.pack(fill='x', pady=(0, 5))
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(header_frame, 
                              text="📄 Trình Chọn Trang PDF",
                              font=('Segoe UI', self.scale_font(16), 'bold'),
                              fg='white', bg='#2196F3')
        title_label.pack(side='left', padx=self.scale_size(10), pady=10)
        
        file_frame = tk.Frame(header_frame, bg='#2196F3')
        file_frame.pack(side='right', padx=self.scale_size(10), pady=8)
        
        self.file_label = tk.Label(file_frame,
                                  text="Kéo & Thả tệp PDF tại đây hoặc nhấp để duyệt",
                                  font=('Segoe UI', self.scale_font(10)),
                                  fg='white', bg='#2196F3')
        self.file_label.pack()
        
        browse_btn = tk.Button(file_frame,
                              text="📁 Duyệt Tệp PDF",
                              command=self.load_pdf,
                              font=('Segoe UI', self.scale_font(10)),
                              bg='white', fg='#2196F3',
                              relief='flat', padx=self.scale_size(12), pady=4,
                              cursor='hand2')
        browse_btn.pack(pady=(2, 0))
        
        merge_btn = tk.Button(header_frame,
                             text="🔗 Ghép PDF",
                             command=self.open_merge_window,
                             font=('Segoe UI', self.scale_font(10)),
                             bg='white', fg='#2196F3',
                             relief='flat', padx=self.scale_size(12), pady=4,
                             cursor='hand2')
        merge_btn.pack(side='right', padx=(0, self.scale_size(10)), pady=8)
        
        guide_btn = tk.Button(header_frame,
                             text="ℹ Hướng Dẫn",
                             command=self.show_guide,
                             font=('Segoe UI', self.scale_font(10)),
                             bg='white', fg='#2196F3',
                             relief='flat', padx=self.scale_size(12), pady=4,
                             cursor='hand2')
        guide_btn.pack(side='right', padx=(0, self.scale_size(10)), pady=8)
        
    def open_merge_window(self):
        """Open a new window for PDF merging"""
        merge_window = tk.Toplevel(self.root)
        merge_window.title("Ghép Tệp PDF")
        window_width = int(self.root.winfo_screenwidth() * 0.7)
        window_height = int(self.root.winfo_screenheight() * 0.8)
        merge_window.geometry(f"{window_width}x{window_height}")
        merge_window.configure(bg='#f0f0f0')
        merge_window.transient(self.root)
        merge_window.grab_set()
        
        # Enable drag and drop
        merge_window.drop_target_register(DND_FILES)
        merge_window.dnd_bind('<<Drop>>', lambda e: self.handle_merge_drop(e, merge_window))
        
        # Header
        header = tk.Frame(merge_window, bg='#2196F3', height=40)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        tk.Label(header, text="🔗 Ghép Tệp PDF",
                font=('Segoe UI', self.scale_font(14), 'bold'),
                fg='white', bg='#2196F3').pack(pady=10)
        
        # File selection area
        file_frame = tk.Frame(merge_window, bg='white', relief='solid', bd=1)
        file_frame.pack(fill='x', padx=10, pady=10)
        
        self.merge_file_list = tk.Listbox(file_frame, height=5, font=('Segoe UI', self.scale_font(10)),
                                        selectmode='extended', relief='solid', bd=1)
        self.merge_file_list.pack(fill='x', padx=10, pady=10)
        
        btn_frame = tk.Frame(file_frame, bg='white')
        btn_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Button(btn_frame, text="📁 Thêm Tệp PDF", command=lambda: self.add_merge_files(merge_window),
                 bg='#4CAF50', fg='white', font=('Segoe UI', self.scale_font(10)),
                 relief='flat', padx=10, pady=5, cursor='hand2').pack(side='left', padx=5)
        
        tk.Button(btn_frame, text="🗑 Xóa Tệp", command=self.remove_merge_files,
                 bg='#f44336', fg='white', font=('Segoe UI', self.scale_font(10)),
                 relief='flat', padx=10, pady=5, cursor='hand2').pack(side='left', padx=5)
        
        # Preview area
        preview_frame = tk.Frame(merge_window, bg='white', relief='solid', bd=1)
        preview_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.merge_canvas = tk.Canvas(preview_frame, bg='white', highlightthickness=0)
        self.merge_scrollbar = ttk.Scrollbar(preview_frame, orient="vertical", command=self.merge_canvas.yview)
        self.merge_canvas.configure(yscrollcommand=self.merge_scrollbar.set)
        
        self.merge_scrollbar.pack(side="right", fill="y")
        self.merge_canvas.pack(side="left", fill="both", expand=True)
        
        self.merge_inner_frame = tk.Frame(self.merge_canvas, bg='white')
        self.merge_canvas.create_window((0, 0), window=self.merge_inner_frame, anchor="nw")
        
        self.merge_canvas.bind("<Configure>", lambda e: self.merge_canvas.itemconfig(self.merge_canvas.create_window((0, 0), window=self.merge_inner_frame), width=e.width))
        self.merge_inner_frame.bind("<Configure>", lambda e: self.merge_canvas.configure(scrollregion=self.merge_canvas.bbox("all")))
        self.merge_canvas.bind("<MouseWheel>", lambda e: self.merge_canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        
        # Output settings
        output_frame = tk.Frame(merge_window, bg='#f0f0f0')
        output_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(output_frame, text="Tên tệp đầu ra:", font=('Segoe UI', self.scale_font(10)), bg='#f0f0f0').pack(side='left')
        self.merge_output_entry = tk.Entry(output_frame, width=30, font=('Segoe UI', self.scale_font(10)), relief='solid', bd=1)
        self.merge_output_entry.pack(side='left', padx=10)
        self.merge_output_entry.insert(0, "merged_output.pdf")
        
        tk.Label(output_frame, text="Thư mục đầu ra:", font=('Segoe UI', self.scale_font(10)), bg='#f0f0f0').pack(side='left')
        self.merge_output_dir_entry = tk.Entry(output_frame, width=30, font=('Segoe UI', self.scale_font(10)), relief='solid', bd=1)
        self.merge_output_dir_entry.pack(side='left', padx=10)
        tk.Button(output_frame, text="📁", command=self.select_merge_output_dir,
                 bg='#757575', fg='white', font=('Segoe UI', self.scale_font(10)),
                 relief='flat', padx=8, pady=3, cursor='hand2').pack(side='left')
        
        # Merge button
        tk.Button(merge_window, text="🚀 Ghép PDF", command=self.merge_pdfs,
                 bg='#4CAF50', fg='white', font=('Segoe UI', self.scale_font(12), 'bold'),
                 relief='flat', padx=20, pady=8, cursor='hand2').pack(pady=10)
        
        self.merge_files = []
        self.merge_images = []
        
    def handle_merge_drop(self, event, window):
        """Handle drag and drop for merge window"""
        files = event.data
        if files.startswith('{') and files.endswith('}'):
            files = files[1:-1]
        files = files.split('} {')
        for file in files:
            file = file.strip('{}')
            if file.lower().endswith('.pdf') and file not in self.merge_files:
                self.merge_files.append(file)
                self.merge_file_list.insert(tk.END, os.path.basename(file))
                self.load_merge_preview(file)
        
    def add_merge_files(self, window):
        """Add PDF files for merging"""
        files = filedialog.askopenfilenames(filetypes=[("Tệp PDF", "*.pdf")])
        for file in files:
            if file not in self.merge_files:
                self.merge_files.append(file)
                self.merge_file_list.insert(tk.END, os.path.basename(file))
                self.load_merge_preview(file)
        
    def remove_merge_files(self):
        """Remove selected files from merge list"""
        selected = self.merge_file_list.curselection()
        for index in reversed(selected):
            self.merge_files.pop(index)
            self.merge_images.pop(index)
            self.merge_pages.pop(index)
            self.merge_page_counts.pop(index)
            self.merge_file_list.delete(index)
        self.update_merge_preview()
        
    def load_merge_preview(self, file_path):
        """Load preview for all pages of a PDF file"""
        try:
            poppler_path = get_poppler_path()
            pages = convert_from_path(file_path, dpi=100, poppler_path=poppler_path)
            if not pages:
                raise Exception("Không tìm thấy trang nào trong PDF")
                
            self.merge_pages.append(pages)
            self.merge_page_counts.append(len(pages))
            images = []
            for page in pages:
                thumbnail = page.resize(self.thumbnail_size, Image.LANCZOS)
                img = ImageTk.PhotoImage(thumbnail)
                images.append(img)
            self.merge_images.append(images)
            self.update_merge_preview()
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể tải xem trước cho {os.path.basename(file_path)}.\n{e}")
        
    def update_merge_preview(self):
        """Update preview area with thumbnails for all pages"""
        for widget in self.merge_inner_frame.winfo_children():
            widget.destroy()
        
        for file_idx, (file, pages) in enumerate(zip(self.merge_files, self.merge_images)):
            # Frame chứa thông tin file
            file_frame = tk.Frame(self.merge_inner_frame, bg='white', relief='solid', bd=1)
            file_frame.pack(fill='x', padx=5, pady=5)
            
            tk.Label(file_frame, text=f"Tệp: {os.path.basename(file)} ({len(pages)} trang)", 
                    font=('Segoe UI', self.scale_font(10), 'bold'), bg='white').pack(anchor='w', padx=5, pady=2)
            
            # Grid cho các trang
            pages_frame = tk.Frame(file_frame, bg='white')
            pages_frame.pack(fill='x', padx=5, pady=5)
            
            for col in range(self.num_columns):
                pages_frame.grid_columnconfigure(col, weight=1, uniform="column")
            
            for page_idx, img in enumerate(pages):
                row = page_idx // self.num_columns
                col = page_idx % self.num_columns
                
                card_frame = tk.Frame(pages_frame, bg='white', relief='solid', bd=1)
                card_frame.grid(row=row, column=col, padx=self.scale_size(6), pady=self.scale_size(6), sticky='nsew')
                
                img_frame = tk.Frame(card_frame, bg='white')
                img_frame.pack(padx=self.scale_size(8), pady=(self.scale_size(8), 4))
                
                label = tk.Label(img_frame, image=img, cursor="hand2", bg='white')
                label.pack()
                label.bind("<Button-1>", lambda e, fi=file_idx, pi=page_idx: self.show_large_merge_image(fi, pi))
                label.bind("<Enter>", lambda e, l=label: l.configure(relief='solid', bd=2))
                label.bind("<Leave>", lambda e, l=label: l.configure(relief='flat', bd=0))
                
                tk.Label(card_frame, text=f"Trang {page_idx+1}",
                        font=('Segoe UI', self.scale_font(9), 'bold'), bg='white', fg='#333').pack(padx=5, pady=2)
                
                if page_idx % 3 == 0:
                    self.root.update_idletasks()
        
        self.merge_canvas.update_idletasks()
        self.merge_canvas.configure(scrollregion=self.merge_canvas.bbox("all"))
        
    def show_large_merge_image(self, file_index, page_index):
        """Show large preview of selected page from a PDF"""
        preview_window = tk.Toplevel(self.root)
        preview_window.title(f"Xem trước {os.path.basename(self.merge_files[file_index])} - Trang {page_index+1}")
        window_width = int(self.root.winfo_screenwidth() * 0.65)
        window_height = int(self.root.winfo_screenheight() * 0.75)
        preview_window.geometry(f"{window_width}x{window_height}")
        preview_window.configure(bg='#f0f0f0')
        preview_window.transient(self.root)
        preview_window.grab_set()
        
        header = tk.Frame(preview_window, bg='#2196F3', height=40)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        tk.Label(header, text=f"📄 Xem trước {os.path.basename(self.merge_files[file_index])} - Trang {page_index+1}",
                font=('Segoe UI', self.scale_font(14), 'bold'),
                fg='white', bg='#2196F3').pack(pady=10)
        
        img_container = tk.Frame(preview_window, bg='white', relief='solid', bd=1)
        img_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        canvas = tk.Canvas(img_container, bg='white', highlightthickness=0)
        canvas.pack(side='left', fill='both', expand=True)
        
        v_scrollbar = ttk.Scrollbar(img_container, orient="vertical", command=canvas.yview)
        v_scrollbar.pack(side='right', fill='y')
        
        canvas.configure(yscrollcommand=v_scrollbar.set)
        
        img = self.merge_pages[file_index][page_index]
        w, h = img.size
        max_height = int(window_height * 0.75)
        initial_ratio = max_height / h
        initial_w, initial_h = int(w * initial_ratio), max_height
        
        scale_factor = tk.DoubleVar(value=1.0)
        
        def update_image():
            new_w = int(initial_w * scale_factor.get())
            new_h = int(initial_h * scale_factor.get())
            if new_w < 1 or new_h < 1:
                return
            resized_img = img.resize((new_w, new_h), Image.LANCZOS)
            img_tk = ImageTk.PhotoImage(resized_img)
            canvas.delete("all")
            canvas.create_image(0, 0, anchor='nw', image=img_tk, tags="image")
            canvas.image = img_tk
            canvas.configure(scrollregion=(0, 0, new_w, new_h))
            canvas.update_idletasks()
        
        def zoom_in():
            scale_factor.set(min(scale_factor.get() + 0.2, 5.0))
            update_image()
        
        def zoom_out():
            scale_factor.set(max(scale_factor.get() - 0.2, 0.2))
            update_image()
        
        def zoom_reset():
            scale_factor.set(1.0)
            update_image()
        
        control_frame = tk.Frame(preview_window, bg='#f0f0f0')
        control_frame.pack(fill='x', pady=(0, 6))
        
        zoom_in_btn = tk.Button(control_frame, text="🔎 Phóng To",
                               command=zoom_in,
                               bg='#4CAF50', fg='white',
                               font=('Segoe UI', self.scale_font(9)),
                               relief='flat', padx=10, pady=3,
                               cursor='hand2')
        zoom_in_btn.pack(side='left', padx=(10, 4))
        
        zoom_out_btn = tk.Button(control_frame, text="🔍 Thu Nhỏ",
                                command=zoom_out,
                                bg='#f44336', fg='white',
                                font=('Segoe UI', self.scale_font(9)),
                                relief='flat', padx=10, pady=3,
                                cursor='hand2')
        zoom_out_btn.pack(side='left', padx=4)
        
        zoom_reset_btn = tk.Button(control_frame, text="↻ Đặt Lại",
                                  command=zoom_reset,
                                  bg='#757575', fg='white',
                                  font=('Segoe UI', self.scale_font(9)),
                                  relief='flat', padx=10, pady=3,
                                  cursor='hand2')
        zoom_reset_btn.pack(side='left', padx=4)
        
        close_btn = tk.Button(preview_window, text="✕ Đóng",
                             command=preview_window.destroy,
                             bg='#757575', fg='white',
                             font=('Segoe UI', self.scale_font(10), 'bold'),
                             relief='flat', padx=12, pady=6,
                             cursor='hand2')
        close_btn.pack(pady=(0, 10))
        
        update_image()
        
        canvas.bind("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        
    def select_merge_output_dir(self):
        """Select output directory for merged PDF"""
        folder = filedialog.askdirectory()
        if folder:
            self.merge_output_dir_entry.delete(0, tk.END)
            self.merge_output_dir_entry.insert(0, folder)
        
    def merge_pdfs(self):
        """Merge selected PDF files"""
        if len(self.merge_files) < 2:
            messagebox.showerror("Lỗi", "Vui lòng chọn ít nhất 2 tệp PDF để ghép.")
            return
        
        output_dir = self.merge_output_dir_entry.get()
        output_filename = self.merge_output_entry.get().strip()
        if not output_dir:
            messagebox.showerror("Lỗi", "Vui lòng chọn thư mục đầu ra.")
            return
        
        if not output_filename.lower().endswith('.pdf'):
            output_filename += '.pdf'
        
        try:
            writer = PdfWriter()
            for file in self.merge_files:
                reader = PdfReader(file)
                for page in reader.pages:
                    writer.add_page(page)
            
            output_path = os.path.join(output_dir, output_filename)
            with open(output_path, "wb") as f:
                writer.write(f)
            
            messagebox.showinfo("Thành Công", f"Đã ghép thành công {len(self.merge_files)} tệp PDF vào:\n{output_path}")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể ghép PDF.\n{e}")
        
    def show_guide(self):
        """Display usage guide window"""
        guide_window = tk.Toplevel(self.root)
        guide_window.title("Hướng Dẫn Sử Dụng")
        window_width = int(self.root.winfo_screenwidth() * 0.6)
        window_height = int(self.root.winfo_screenheight() * 0.65)
        guide_window.geometry(f"{window_width}x{window_height}")
        guide_window.configure(bg='#f0f0f0')
        guide_window.transient(self.root)
        guide_window.grab_set()
        
        header = tk.Frame(guide_window, bg='#2196F3', height=40)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        tk.Label(header, text="📘 Hướng Dẫn Sử Dụng",
                font=('Segoe UI', self.scale_font(14), 'bold'),
                fg='white', bg='#2196F3').pack(pady=10)
        
        content = tk.Frame(guide_window, bg='white', relief='solid', bd=1)
        content.pack(fill='both', expand=True, padx=self.scale_size(10), pady=10)
        
        guide_text = """
            ══════════════════════════════════════════════
            📘 HƯỚNG DẪN SỬ DỤNG - TRÌNH CHỌN TRANG PDF
            ══════════════════════════════════════════════

            1️ TẢI TỆP PDF
            ──────────────────────
            - 📂 Kéo và Thả: Kéo tệp PDF từ máy tính và thả vào khu vực được chỉ định.
            - 📁 Duyệt Tệp: Nhấn nút "Duyệt Tệp PDF" để chọn từ máy tính.

            2️ CHỌN TRANG
            ──────────────────────
            - 🔍 Xem trước: Các trang PDF hiển thị dạng hình thu nhỏ. Nhấp để xem lớn.
            - ✅ Chọn từng trang: Sử dụng ô kiểm (checkbox) để chọn trang cần trích xuất.
            - 🧮 Chọn tất cả/Bỏ chọn: Dùng nút "Chọn Tất Cả" hoặc "Bỏ Chọn Tất Cả".
            - 🔢 Chọn theo phạm vi: Nhập phạm vi như: 1-5,7,9-12 vào ô "Phạm vi trang".

            3️ GHÉP PDF
            ──────────────────────
            - 🔗 Nhấn nút "Ghép PDF" để mở cửa sổ ghép.
            - 📂 Kéo và thả hoặc thêm nhiều tệp PDF.
            - 🔍 Xem trước trang đầu tiên của mỗi tệp PDF.
            - 📁 Chọn thư mục và tên tệp đầu ra.
            - 🚀 Nhấn "Ghép PDF" để tạo tệp PDF gộp.

            4️ CÀI ĐẶT ĐẦU RA
            ──────────────────────
            - 📂 Thư mục đầu ra: Nhấn nút 📁 để chọn thư mục lưu kết quả.
            - 📝 Tên tệp: Nhập tên tệp PDF đầu ra trong cửa sổ hiện ra sau khi chọn trang.

            5️ TRÍCH XUẤT
            ──────────────────────
            - ▶️ Nhấn nút "Trích Xuất Các Trang Đã Chọn" để tạo PDF mới.
            - ✅ Sau khi hoàn tất, bạn sẽ nhận được thông báo xác nhận cùng đường dẫn lưu tệp.

            💡 LƯU Ý
            ──────────────────────
            - Đảm bảo tệp PDF không bị hỏng và không bị mã hóa bảo vệ.

            ══════════════════════════════════════════════
            """

        text_area = tk.Text(content, wrap='word', font=('Segoe UI', self.scale_font(9)), height=18)
        text_area.insert('1.0', guide_text)
        text_area.config(state='disabled')
        text_area.pack(fill='both', expand=True, padx=self.scale_size(6), pady=6)
        
        scrollbar = ttk.Scrollbar(content, orient="vertical", command=text_area.yview)
        scrollbar.pack(side="right", fill="y")
        text_area.configure(yscrollcommand=scrollbar.set)
        
        close_btn = tk.Button(guide_window, text="✕ Đóng",
                             command=guide_window.destroy,
                             bg='#757575', fg='white',
                             font=('Segoe UI', self.scale_font(10), 'bold'),
                             relief='flat', padx=self.scale_size(12), pady=6,
                             cursor='hand2')
        close_btn.pack(pady=(0, 10))
        
    def create_control_panel(self, parent):
        """Create organized control panel"""
        control_frame = ttk.Frame(parent, style='Card.TFrame')
        control_frame.pack(fill='x', pady=(0, 5))
        
        selection_frame = tk.Frame(control_frame, bg='white')
        selection_frame.pack(fill='x', padx=self.scale_size(10), pady=8)
        
        tk.Label(selection_frame, text="Chọn Trang:",
                font=('Segoe UI', self.scale_font(11), 'bold'), bg='white').pack(anchor='w')
        
        btn_frame = tk.Frame(selection_frame, bg='white')
        btn_frame.pack(fill='x', pady=(4, 0))
        
        select_all_btn = tk.Button(btn_frame, text="✓ Chọn Tất Cả",
                                  command=self.select_all,
                                  bg='#4CAF50', fg='white',
                                  relief='flat', padx=self.scale_size(10), pady=3,
                                  font=('Segoe UI', self.scale_font(12)), cursor='hand2')
        select_all_btn.pack(side='left', padx=(0, 6))
        
        deselect_all_btn = tk.Button(btn_frame, text="✗ Bỏ Chọn Tất Cả",
                                    command=self.deselect_all,
                                    bg='#f44336', fg='white',
                                    relief='flat', padx=self.scale_size(10), pady=3,
                                    font=('Segoe UI', self.scale_font(12)), cursor='hand2')
        deselect_all_btn.pack(side='left', padx=(0, 10))
        
        range_frame = tk.Frame(btn_frame, bg='white')
        range_frame.pack(side='left')
        
        tk.Label(range_frame, text="Phạm vi trang (ví dụ: 1-5,7,9-12):",
                font=('Segoe UI', self.scale_font(12)), bg='white').pack(side='left', padx=(0, 4))
        
        self.page_range_entry = tk.Entry(range_frame, width=30,
                                        font=('Segoe UI', self.scale_font(12)),
                                        relief='solid', bd=1)
        self.page_range_entry.pack(side='left')
        
        output_frame = tk.Frame(control_frame, bg='white')
        output_frame.pack(fill='x', padx=self.scale_size(10), pady=(0, 8))
        
        tk.Label(output_frame, text="Cài Đặt Đầu Ra:",
                font=('Segoe UI', self.scale_font(11), 'bold'), bg='white').pack(anchor='w')
        
        settings_frame = tk.Frame(output_frame, bg='white')
        settings_frame.pack(fill='x', pady=(4, 0))
        
        tk.Label(settings_frame, text="Lưu vào:", font=('Segoe UI', self.scale_font(9)), bg='white').pack(side='left')
        
        self.output_dir_entry = tk.Entry(settings_frame, width=50,
                                        font=('Segoe UI', self.scale_font(12)),
                                        relief='solid', bd=1)
        self.output_dir_entry.pack(side='left', padx=(4, 6))
        
        browse_dir_btn = tk.Button(settings_frame, text="📁",
                                  command=self.select_output_dir,
                                  bg='#757575', fg='white',
                                  relief='flat', padx=self.scale_size(8), pady=3,
                                  cursor='hand2')
        browse_dir_btn.pack(side='left', padx=(0, 10))
        
        action_frame = tk.Frame(control_frame, bg='white')
        action_frame.pack(fill='x', padx=self.scale_size(10), pady=(8, 0))
        
        self.split_btn = tk.Button(action_frame,
                                  text="🚀 Trích Xuất Các Trang Đã Chọn",
                                  command=self.split_selected_pages,
                                  bg='#4CAF50', fg='white',
                                  font=('Segoe UI', self.scale_font(12), 'bold'),
                                  relief='flat', padx=self.scale_size(20), pady=8,
                                  cursor='hand2', state='disabled')
        self.split_btn.pack(anchor='e')
        
    def create_content_area(self, parent):
        """Create scrollable content area for thumbnails"""
        content_frame = tk.Frame(parent, bg='white', relief='solid', bd=1)
        content_frame.pack(fill='both', expand=True)
        
        content_header = tk.Frame(content_frame, bg='#f8f9fa', height=40)
        content_header.pack(fill='x')
        content_header.pack_propagate(False)
        
        self.pages_label = tk.Label(content_header,
                                   text="📄 Các Trang PDF (Nhấp để xem trước)",
                                   font=('Segoe UI', self.scale_font(11), 'bold'),
                                   bg='#f8f9fa', fg='#333')
        self.pages_label.pack(side='left', padx=self.scale_size(10), pady=6)
        
        canvas_frame = tk.Frame(content_frame)
        canvas_frame.pack(fill='both', expand=True, padx=self.scale_size(6), pady=6)
        
        self.canvas = tk.Canvas(canvas_frame, bg='white', highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        
        self.inner_frame = tk.Frame(self.canvas, bg='white')
        self.canvas_window = self.canvas.create_window((0, 0), window=self.inner_frame, anchor="nw")
        
        self.canvas.bind("<Configure>", self.on_canvas_configure)
        self.inner_frame.bind("<Configure>", self.on_frame_configure)
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)
        
        self.canvas.bind("<Enter>", self._bind_mousewheel)
        self.canvas.bind("<Leave>", self._unbind_mousewheel)
        
    def _bind_mousewheel(self, event):
        """Bind mouse wheel when mouse enters canvas"""
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        
    def _unbind_mousewheel(self, event):
        """Unbind mouse wheel when mouse leaves canvas"""
        self.canvas.unbind_all("<MouseWheel>")
        
    def scale_size(self, size):
        """Scale size based on screen width"""
        screen_width = 1366
        return int(size * (screen_width / 1920))
        
    def scale_font(self, size):
        """Scale font size based on screen width with 30% increase"""
        screen_width = 1366
        return int(size * (screen_width / 1920) * 1.3)
        
    def on_window_resize(self, event):
        """Handle window resize"""
        if event.widget == self.root and hasattr(self, 'pages_images') and self.pages_images:
            if self.resize_timer:
                self.root.after_cancel(self.resize_timer)
            self.resize_timer = self.root.after(300, self.handle_resize)
            
    def on_canvas_configure(self, event):
        """Handle canvas resize"""
        canvas_width = event.width
        self.canvas.itemconfig(self.canvas_window, width=canvas_width)
        
        if hasattr(self, 'pages_images') and self.pages_images:
            if self.resize_timer:
                self.root.after_cancel(self.resize_timer)
            self.resize_timer = self.root.after(300, self.handle_resize)
    
    def on_frame_configure(self, event):
        """Update scroll region when inner_frame resizes"""
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        
    def create_status_bar(self, parent):
        """Create status bar with status label only"""
        status_frame = tk.Frame(parent, bg='#f0f0f0')
        status_frame.pack(fill='x', pady=(5, 0))
        
        self.status_label = tk.Label(status_frame,
                                    text="Sẵn sàng - Chọn tệp PDF để bắt đầu",
                                    font=('Segoe UI', self.scale_font(9)),
                                    bg='#f0f0f0', fg='#666')
        self.status_label.pack(side='left')
        
    def _on_mousewheel(self, event):
        """Handle mouse wheel scrolling"""
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
    def calculate_layout(self):
        """Calculate optimal layout parameters"""
        canvas_width = self.canvas.winfo_width()
        if canvas_width <= 1:
            return None
            
        padding = self.scale_size(10)
        min_thumb_width = self.scale_size(150)
        max_columns = max(2, min(4, canvas_width // min_thumb_width))
        
        available_width = canvas_width - self.scale_size(30)
        
        for cols in range(1, max_columns + 1):
            thumb_width = (available_width - (cols + 1) * padding) // cols
            if thumb_width >= min_thumb_width:
                self.num_columns = cols
            else:
                break
        
        thumb_width = max(min_thumb_width, (available_width - (self.num_columns + 1) * padding) // self.num_columns)
        thumb_height = int(thumb_width * 1.4)
        
        return (thumb_width, thumb_height)
        
    def handle_resize(self):
        """Handle actual resize after throttling"""
        if not self.pages_images:
            return
            
        layout = self.calculate_layout()
        if not layout:
            return
            
        new_size = layout
        
        if abs(new_size[0] - self.thumbnail_size[0]) > self.scale_size(20):
            self.thumbnail_size = new_size
            self.force_update_thumbnails()
            
    def force_update_thumbnails(self):
        """Update thumbnails with proper grid layout"""
        if not self.pages_images:
            return
            
        layout = self.calculate_layout()
        if not layout:
            self.root.after(200, self.force_update_thumbnails)
            return
            
        self.thumbnail_size = layout
        
        for widget in self.inner_frame.winfo_children():
            widget.destroy()
        self.images.clear()
        self.check_vars.clear()
        
        for col in range(self.num_columns):
            self.inner_frame.grid_columnconfigure(col, weight=1, uniform="column")
        
        total_pages = len(self.pages_images)
        
        for idx, page in enumerate(self.pages_images):
            self.update_status(f"Đang tạo hình thu nhỏ {idx+1}/{total_pages}")
            
            thumbnail = page.resize(self.thumbnail_size, Image.LANCZOS)
            img = ImageTk.PhotoImage(thumbnail)
            
            row = idx // self.num_columns
            col = idx % self.num_columns
            
            card_frame = tk.Frame(self.inner_frame, bg='white', relief='solid', bd=1)
            card_frame.grid(row=row, column=col, padx=self.scale_size(6), pady=self.scale_size(6), sticky='nsew')
            
            img_frame = tk.Frame(card_frame, bg='white')
            img_frame.pack(padx=self.scale_size(8), pady=(self.scale_size(8), 4))
            
            label = tk.Label(img_frame, image=img, cursor="hand2", bg='white')
            label.pack()
            label.bind("<Button-1>", lambda e, i=idx: self.show_large_image(i))
            label.bind("<Enter>", lambda e, l=label: l.configure(relief='solid', bd=2))
            label.bind("<Leave>", lambda e, l=label: l.configure(relief='flat', bd=0))
            
            var = tk.BooleanVar()
            cb_frame = tk.Frame(card_frame, bg='white')
            cb_frame.pack(fill='x', padx=self.scale_size(8), pady=(0, self.scale_size(8)))
            
            cb = tk.Checkbutton(cb_frame, text=f"Trang {idx+1}",
                               variable=var, bg='white',
                               font=('Segoe UI', self.scale_font(9), 'bold'),
                               fg='#333', cursor='hand2')
            cb.pack()
            
            self.images.append(img)
            self.check_vars.append(var)
            
            if idx % 3 == 0:
                self.root.update_idletasks()
        
        self.root.after(100, self.update_canvas_scroll)
        
    def update_canvas_scroll(self):
        """Update canvas scroll region"""
        self.inner_frame.update_idletasks()
        self.canvas.update_idletasks()
        
        bbox = self.canvas.bbox("all")
        if bbox:
            self.canvas.configure(scrollregion=bbox)
        
        self.canvas.yview_moveto(0)
        
        self.update_status(f"Đã tải thành công {len(self.pages_images)} trang")
        self.split_btn.config(state='normal')
        
    def update_status(self, message):
        """Update status bar message"""
        self.status_label.config(text=message)
        self.root.update_idletasks()
        
    def handle_drop(self, event):
        """Handle drag and drop with proper loading"""
        file_path = event.data
        if file_path.startswith('{') and file_path.endswith('}'):
            file_path = file_path[1:-1]
        if file_path.lower().endswith('.pdf'):
            self.pdf_path = file_path
            self.file_label.config(text=f"📄 {os.path.basename(file_path)}")
            self.root.after(200, self.load_pdf_complete)
        else:
            messagebox.showerror("Lỗi", "Vui lòng thả tệp PDF.")

    def load_pdf(self):
        """Load PDF from file dialog"""
        file_path = filedialog.askopenfilename(filetypes=[("Tệp PDF", "*.pdf")])
        if file_path:
            self.pdf_path = file_path
            self.file_label.config(text=f"📄 {os.path.basename(file_path)}")
            self.root.after(200, self.load_pdf_complete)

    def load_pdf_complete(self):
        """Complete PDF loading process"""
        if not self.pdf_path:
            return
        
        self.update_status("Đang tải các trang PDF...")
        self.split_btn.config(state='disabled')
    
        for widget in self.inner_frame.winfo_children():
            widget.destroy()
    
        self.images.clear()
        self.check_vars.clear()
        self.pages_images.clear()
    
        self.canvas.update()
    
        try:
            poppler_path = get_poppler_path()
            self.update_status("Đang chuyển đổi các trang PDF...")
            pages = convert_from_path(self.pdf_path, dpi=100, poppler_path=poppler_path)
        
            if not pages:
                raise Exception("Không tìm thấy trang nào trong PDF")
            
            self.pages_images = pages
            self.update_status(f"Đang xử lý {len(pages)} trang...")
        
            self.root.after(500, self.force_update_thumbnails)
        
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể chuyển đổi PDF thành hình ảnh.\n{e}")
            self.update_status("Lỗi khi tải PDF")
            self.split_btn.config(state='disabled')
            
    def select_all(self):
        for var in self.check_vars:
            var.set(True)
        self.update_status(f"Đã chọn tất cả {len(self.check_vars)} trang")
        
    def deselect_all(self):
        for var in self.check_vars:
            var.set(False)
        self.update_status("Đã bỏ chọn tất cả các trang")
        
    def select_output_dir(self):
        folder = filedialog.askdirectory()
        if folder:
            self.output_dir = folder
            self.output_dir_entry.delete(0, tk.END)
            self.output_dir_entry.insert(0, folder)
            
    def show_large_image(self, index):
        """Display large preview with customizable zoom"""
        preview_window = tk.Toplevel(self.root)
        preview_window.title(f"Xem trước Trang {index+1}")
        preview_window.configure(bg='#f0f0f0')
        
        window_width = int(self.root.winfo_screenwidth() * 0.65)
        window_height = int(self.root.winfo_screenheight() * 0.75)
        preview_window.geometry(f"{window_width}x{window_height}")
        preview_window.transient(self.root)
        preview_window.grab_set()
        
        header = tk.Frame(preview_window, bg='#2196F3', height=40)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        tk.Label(header, text=f"📄 Xem trước Trang {index+1}",
                font=('Segoe UI', self.scale_font(14), 'bold'),
                fg='white', bg='#2196F3').pack(pady=10)
        
        img_container = tk.Frame(preview_window, bg='white', relief='solid', bd=1)
        img_container.pack(fill='both', expand=True, padx=self.scale_size(10), pady=10)
        
        canvas = tk.Canvas(img_container, bg='white', highlightthickness=0)
        canvas.pack(side='left', fill='both', expand=True)
        
        v_scrollbar = ttk.Scrollbar(img_container, orient="vertical", command=canvas.yview)
        v_scrollbar.pack(side='right', fill='y')
        
        canvas.configure(yscrollcommand=v_scrollbar.set)
        
        img = self.pages_images[index]
        w, h = img.size
        max_height = int(window_height * 0.75)
        initial_ratio = max_height / h
        initial_w, initial_h = int(w * initial_ratio), max_height
        
        scale_factor = tk.DoubleVar(value=1.0)
        
        def update_image():
            new_w = int(initial_w * scale_factor.get())
            new_h = int(initial_h * scale_factor.get())
            if new_w < 1 or new_h < 1:
                return
            resized_img = img.resize((new_w, new_h), Image.LANCZOS)
            img_tk = ImageTk.PhotoImage(resized_img)
            canvas.delete("all")
            canvas.create_image(0, 0, anchor='nw', image=img_tk, tags="image")
            canvas.image = img_tk
            canvas.configure(scrollregion=(0, 0, new_w, new_h))
            canvas.update_idletasks()
        
        def zoom_in():
            scale_factor.set(min(scale_factor.get() + 0.2, 5.0))
            update_image()
        
        def zoom_out():
            scale_factor.set(max(scale_factor.get() - 0.2, 0.2))
            update_image()
        
        def zoom_reset():
            scale_factor.set(1.0)
            update_image()
        
        control_frame = tk.Frame(preview_window, bg='#f0f0f0')
        control_frame.pack(fill='x', pady=(0, 6))
        
        zoom_in_btn = tk.Button(control_frame, text="🔎 Phóng To",
                               command=zoom_in,
                               bg='#4CAF50', fg='white',
                               font=('Segoe UI', self.scale_font(9)),
                               relief='flat', padx=self.scale_size(10), pady=3,
                               cursor='hand2')
        zoom_in_btn.pack(side='left', padx=(self.scale_size(10), 4))
        
        zoom_out_btn = tk.Button(control_frame, text="🔍 Thu Nhỏ",
                                command=zoom_out,
                                bg='#f44336', fg='white',
                                font=('Segoe UI', self.scale_font(9)),
                                relief='flat', padx=self.scale_size(10), pady=3,
                                cursor='hand2')
        zoom_out_btn.pack(side='left', padx=4)
        
        zoom_reset_btn = tk.Button(control_frame, text="↻ Đặt Lại",
                                  command=zoom_reset,
                                  bg='#757575', fg='white',
                                  font=('Segoe UI', self.scale_font(9)),
                                  relief='flat', padx=self.scale_size(10), pady=3,
                                  cursor='hand2')
        zoom_reset_btn.pack(side='left', padx=4)
        
        close_btn = tk.Button(preview_window, text="✕ Đóng",
                             command=preview_window.destroy,
                             bg='#757575', fg='white',
                             font=('Segoe UI', self.scale_font(10), 'bold'),
                             relief='flat', padx=self.scale_size(12), pady=6,
                             cursor='hand2')
        close_btn.pack(pady=(0, 10))
        
        update_image()
        
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind("<MouseWheel>", on_mousewheel)
        
    def parse_page_ranges(self, range_text, total_pages):
        """Parse page ranges into a list of (start, end) tuples"""
        if not range_text:
            return []
        ranges = []
        range_texts = range_text.replace(' ', '').split(',')
        for r in range_texts:
            if '-' in r:
                try:
                    start, end = map(int, r.split('-'))
                    if 1 <= start <= end <= total_pages:
                        ranges.append((start-1, end))
                    else:
                        raise ValueError("Phạm vi trang không hợp lệ")
                except ValueError:
                    return None
            else:
                try:
                    page = int(r)
                    if 1 <= page <= total_pages:
                        ranges.append((page-1, page))
                    else:
                        raise ValueError("Trang không hợp lệ")
                except ValueError:
                    return None
        return ranges
        
    def prompt_for_filenames(self, ranges, has_checkbox_pages):
        """Prompt user to input filenames for checkbox pages and each range with scrollbar"""
        filenames = []
        window = tk.Toplevel(self.root)
        window.title("Nhập Tên Tệp Cho Các Tệp PDF")
        window_width = int(self.root.winfo_screenwidth() * 0.5)
        window_height = min(int(self.root.winfo_screenheight() * 0.5), 600)
        window.geometry(f"{window_width}x{window_height}")
        window.configure(bg='#f0f0f0')
        window.transient(self.root)
        window.grab_set()

        canvas = tk.Canvas(window, bg='#f0f0f0', highlightthickness=0)
        scrollbar = ttk.Scrollbar(window, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        entry_frame = tk.Frame(canvas, bg='#f0f0f0')
        canvas.create_window((0, 0), window=entry_frame, anchor="nw")

        def update_scroll_region(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))

        entry_frame.bind("<Configure>", update_scroll_region)

        tk.Label(entry_frame, text="Nhập tên tệp cho các tệp PDF:", 
                 font=('Segoe UI', self.scale_font(12), 'bold'), bg='#f0f0f0').pack(pady=10)

        entries = []
        if has_checkbox_pages:
            frame = tk.Frame(entry_frame, bg='#f0f0f0')
            frame.pack(fill='x', padx=10, pady=5)
            tk.Label(frame, text="Các trang được chọn bằng tay:", 
                     font=('Segoe UI', self.scale_font(10)), bg='#f0f0f0').pack(side='left')
            entry = tk.Entry(frame, width=30, font=('Segoe UI', self.scale_font(10)), relief='solid', bd=1)
            entry.pack(side='left', padx=10)
            entry.insert(0, "output_checkbox_pages.pdf")
            entries.append(entry)

        for i, (start, end) in enumerate(ranges):
            frame = tk.Frame(entry_frame, bg='#f0f0f0')
            frame.pack(fill='x', padx=10, pady=5)
            tk.Label(frame, text=f"Phạm vi {start+1}-{end}:", 
                     font=('Segoe UI', self.scale_font(10)), bg='#f0f0f0').pack(side='left')
            entry = tk.Entry(frame, width=30, font=('Segoe UI', self.scale_font(10)), relief='solid', bd=1)
            entry.pack(side='left', padx=10)
            entry.insert(0, f"output_range_{start+1}_{end}.pdf")
            entries.append(entry)

        button_frame = tk.Frame(entry_frame, bg='#f0f0f0')
        button_frame.pack(pady=10)
        tk.Button(button_frame, text="Xác Nhận", command=lambda: submit(), 
                  bg='#4CAF50', fg='white', font=('Segoe UI', self.scale_font(10), 'bold'), 
                  relief='flat', padx=10, pady=5, cursor='hand2').pack(side='left', padx=5)
        tk.Button(button_frame, text="Hủy", command=lambda: cancel(), 
                  bg='#f44336', fg='white', font=('Segoe UI', self.scale_font(10), 'bold'), 
                  relief='flat', padx=10, pady=5, cursor='hand2').pack(side='left', padx=5)

        def submit():
            for entry in entries:
                filename = entry.get().strip()
                if not filename.lower().endswith('.pdf'):
                    filename += '.pdf'
                filenames.append(filename)
            window.destroy()

        def cancel():
            window.destroy()

        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

        window.update_idletasks()
        update_scroll_region()

        window.wait_window()
        return filenames if filenames else None
        
    def split_selected_pages(self):
        """Extract selected pages into a single PDF for checkbox pages and separate PDFs for each range"""
        if not self.pdf_path or not self.check_vars:
            messagebox.showerror("Lỗi", "Không có tệp PDF nào được chọn.")
            return

        if not self.output_dir:
            messagebox.showerror("Lỗi", "Vui lòng chọn thư mục đầu ra.")
            return

        selected_pages = sorted([i for i, var in enumerate(self.check_vars) if var.get()])
        
        range_text = self.page_range_entry.get()
        total_pages = len(self.pages_images)
        ranges = self.parse_page_ranges(range_text, total_pages)
        
        if ranges is None:
            messagebox.showerror("Lỗi", "Định dạng phạm vi trang không hợp lệ. Ví dụ: 1-5,7,9-12")
            return

        if not selected_pages and not ranges:
            messagebox.showwarning("Không Có Lựa Chọn", "Vui lòng chọn ít nhất một trang hoặc phạm vi.")
            return

        has_checkbox_pages = bool(selected_pages)
        filenames = self.prompt_for_filenames(ranges, has_checkbox_pages)
        if not filenames:
            self.update_status("Đã hủy trích xuất")
            return

        self.update_status("Đang trích xuất các trang...")
        self.split_btn.config(state='disabled')

        try:
            reader = PdfReader(self.pdf_path)
            output_files = []
            filename_index = 0

            if selected_pages:
                writer = PdfWriter()
                for i in selected_pages:
                    writer.add_page(reader.pages[i])
                out_path = os.path.join(self.output_dir, filenames[filename_index])
                with open(out_path, "wb") as f:
                    writer.write(f)
                output_files.append((filenames[filename_index], len(selected_pages)))
                filename_index += 1

            for start, end in ranges:
                writer = PdfWriter()
                for i in range(start, end):
                    writer.add_page(reader.pages[i])
                out_path = os.path.join(self.output_dir, filenames[filename_index])
                with open(out_path, "wb") as f:
                    writer.write(f)
                output_files.append((filenames[filename_index], end - start))
                filename_index += 1

            success_message = "Đã trích xuất thành công:\n\n"
            for filename, page_count in output_files:
                success_message += f"- {filename}: {page_count} trang\n"
            success_message += f"\nĐã lưu vào:\n{self.output_dir}"
            
            self.update_status("Trích xuất hoàn tất")
            messagebox.showinfo("Thành Công", success_message)

        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể tạo tệp PDF.\n{e}")
            self.update_status("Lỗi khi tạo PDF")
        finally:
            self.split_btn.config(state='normal')

if __name__ == "__main__":
    root = TkinterDnD.Tk()
    app = ModernPDFSelectorApp(root)
    root.mainloop()