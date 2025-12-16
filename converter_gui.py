"""
File Converter GUI - Versi dengan antarmuka grafis
===================================================
Menggunakan tkinter untuk interface yang mudah digunakan.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import sys
import threading
from pathlib import Path

# Import converter module
try:
    from converter import FileConverter, batch_convert
except ImportError:
    # Jika dijalankan langsung, import dari folder yang sama
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from converter import FileConverter, batch_convert


class ConverterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("File Converter")
        self.root.geometry("700x600")
        self.root.minsize(600, 500)
        
        # Converter instance
        self.converter = FileConverter()
        
        # Variabel
        self.input_file = tk.StringVar()
        self.output_file = tk.StringVar()
        self.output_format = tk.StringVar(value='xlsx')
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup antarmuka"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(main_frame, text="📁 File Converter", 
                               font=('Segoe UI', 16, 'bold'))
        title_label.pack(pady=(0, 15))
        
        # Notebook (tabs)
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Tab 1: Single File
        self.create_single_tab(notebook)
        
        # Tab 2: Batch Convert
        self.create_batch_tab(notebook)
        
        # Tab 3: Preview
        self.create_preview_tab(notebook)
        
        # Status bar
        self.status_var = tk.StringVar(value="Siap")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, 
                               relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(fill=tk.X, pady=(10, 0))
    
    def create_single_tab(self, notebook):
        """Tab untuk konversi single file"""
        tab = ttk.Frame(notebook, padding="10")
        notebook.add(tab, text="Konversi File")
        
        # Input file
        input_frame = ttk.LabelFrame(tab, text="File Input", padding="10")
        input_frame.pack(fill=tk.X, pady=(0, 10))
        
        input_entry = ttk.Entry(input_frame, textvariable=self.input_file, width=60)
        input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        browse_btn = ttk.Button(input_frame, text="Browse...", 
                               command=self.browse_input)
        browse_btn.pack(side=tk.RIGHT)
        
        # Output format
        format_frame = ttk.LabelFrame(tab, text="Format Output", padding="10")
        format_frame.pack(fill=tk.X, pady=(0, 10))
        
        formats = [
            ('Excel (.xlsx)', 'xlsx'),
            ('CSV', 'csv'),
            ('JSON', 'json'),
            ('Parquet', 'parquet'),
            ('SQLite (.db)', 'db'),
            ('HTML', 'html'),
            ('Markdown', 'md'),
            ('TSV', 'tsv'),
        ]
        
        for i, (text, value) in enumerate(formats):
            rb = ttk.Radiobutton(format_frame, text=text, value=value, 
                                variable=self.output_format)
            rb.grid(row=i//4, column=i%4, padx=10, pady=5, sticky=tk.W)
        
        # Output file
        output_frame = ttk.LabelFrame(tab, text="File Output", padding="10")
        output_frame.pack(fill=tk.X, pady=(0, 10))
        
        output_entry = ttk.Entry(output_frame, textvariable=self.output_file, width=60)
        output_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        save_btn = ttk.Button(output_frame, text="Save As...", 
                             command=self.browse_output)
        save_btn.pack(side=tk.RIGHT)
        
        # Convert button
        convert_btn = ttk.Button(tab, text="🔄 Convert", 
                                command=self.convert_single,
                                style='Accent.TButton')
        convert_btn.pack(pady=20)
        
        # Configure button style
        style = ttk.Style()
        style.configure('Accent.TButton', font=('Segoe UI', 11, 'bold'))
    
    def create_batch_tab(self, notebook):
        """Tab untuk batch conversion"""
        tab = ttk.Frame(notebook, padding="10")
        notebook.add(tab, text="Batch Convert")
        
        # Input folder
        input_frame = ttk.LabelFrame(tab, text="Folder Input", padding="10")
        input_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.batch_input_dir = tk.StringVar()
        input_entry = ttk.Entry(input_frame, textvariable=self.batch_input_dir, width=60)
        input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        browse_btn = ttk.Button(input_frame, text="Browse...", 
                               command=lambda: self.browse_folder(self.batch_input_dir))
        browse_btn.pack(side=tk.RIGHT)
        
        # Output folder
        output_frame = ttk.LabelFrame(tab, text="Folder Output", padding="10")
        output_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.batch_output_dir = tk.StringVar()
        output_entry = ttk.Entry(output_frame, textvariable=self.batch_output_dir, width=60)
        output_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        browse_btn2 = ttk.Button(output_frame, text="Browse...", 
                                command=lambda: self.browse_folder(self.batch_output_dir))
        browse_btn2.pack(side=tk.RIGHT)
        
        # Format selection
        format_frame = ttk.LabelFrame(tab, text="Format", padding="10")
        format_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(format_frame, text="Dari:").pack(side=tk.LEFT, padx=5)
        self.batch_in_format = ttk.Combobox(format_frame, values=['csv', 'xlsx', 'json'], width=10)
        self.batch_in_format.set('csv')
        self.batch_in_format.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(format_frame, text="→").pack(side=tk.LEFT, padx=10)
        
        ttk.Label(format_frame, text="Ke:").pack(side=tk.LEFT, padx=5)
        self.batch_out_format = ttk.Combobox(format_frame, 
                                             values=['csv', 'xlsx', 'json', 'parquet', 'db'], 
                                             width=10)
        self.batch_out_format.set('xlsx')
        self.batch_out_format.pack(side=tk.LEFT, padx=5)
        
        # Batch convert button
        batch_btn = ttk.Button(tab, text="🔄 Batch Convert", 
                              command=self.convert_batch,
                              style='Accent.TButton')
        batch_btn.pack(pady=20)
        
        # Progress
        self.batch_progress = ttk.Progressbar(tab, mode='determinate')
        self.batch_progress.pack(fill=tk.X, pady=(0, 10))
        
        # Log
        self.batch_log = scrolledtext.ScrolledText(tab, height=8)
        self.batch_log.pack(fill=tk.BOTH, expand=True)
    
    def create_preview_tab(self, notebook):
        """Tab untuk preview file"""
        tab = ttk.Frame(notebook, padding="10")
        notebook.add(tab, text="Preview File")
        
        # Input file
        input_frame = ttk.Frame(tab)
        input_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.preview_file = tk.StringVar()
        input_entry = ttk.Entry(input_frame, textvariable=self.preview_file, width=50)
        input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        browse_btn = ttk.Button(input_frame, text="Browse...", 
                               command=self.browse_preview)
        browse_btn.pack(side=tk.LEFT, padx=5)
        
        preview_btn = ttk.Button(input_frame, text="Preview", 
                                command=self.preview_data)
        preview_btn.pack(side=tk.LEFT)
        
        # Info frame
        self.info_text = tk.StringVar(value="Pilih file untuk preview")
        info_label = ttk.Label(tab, textvariable=self.info_text, 
                              font=('Consolas', 9))
        info_label.pack(fill=tk.X, pady=5)
        
        # Data preview (treeview)
        preview_frame = ttk.Frame(tab)
        preview_frame.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbars
        y_scroll = ttk.Scrollbar(preview_frame, orient=tk.VERTICAL)
        x_scroll = ttk.Scrollbar(preview_frame, orient=tk.HORIZONTAL)
        
        self.preview_tree = ttk.Treeview(preview_frame, 
                                         yscrollcommand=y_scroll.set,
                                         xscrollcommand=x_scroll.set)
        
        y_scroll.config(command=self.preview_tree.yview)
        x_scroll.config(command=self.preview_tree.xview)
        
        y_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        x_scroll.pack(side=tk.BOTTOM, fill=tk.X)
        self.preview_tree.pack(fill=tk.BOTH, expand=True)
    
    def browse_input(self):
        """Browse untuk file input"""
        filetypes = [
            ('All supported', '*.csv;*.xlsx;*.xls;*.json;*.parquet;*.db;*.sqlite;*.tsv'),
            ('CSV files', '*.csv'),
            ('Excel files', '*.xlsx;*.xls'),
            ('JSON files', '*.json'),
            ('All files', '*.*')
        ]
        filename = filedialog.askopenfilename(filetypes=filetypes)
        if filename:
            self.input_file.set(filename)
            # Auto-generate output filename
            p = Path(filename)
            self.output_file.set(str(p.with_suffix('.' + self.output_format.get())))
    
    def browse_output(self):
        """Browse untuk file output"""
        fmt = self.output_format.get()
        filetypes = [(f'{fmt.upper()} file', f'*.{fmt}'), ('All files', '*.*')]
        filename = filedialog.asksaveasfilename(filetypes=filetypes, 
                                                defaultextension=f'.{fmt}')
        if filename:
            self.output_file.set(filename)
    
    def browse_folder(self, var):
        """Browse untuk folder"""
        folder = filedialog.askdirectory()
        if folder:
            var.set(folder)
    
    def browse_preview(self):
        """Browse untuk preview file"""
        filetypes = [
            ('All supported', '*.csv;*.xlsx;*.xls;*.json'),
            ('CSV files', '*.csv'),
            ('Excel files', '*.xlsx;*.xls'),
            ('JSON files', '*.json'),
            ('All files', '*.*')
        ]
        filename = filedialog.askopenfilename(filetypes=filetypes)
        if filename:
            self.preview_file.set(filename)
            self.preview_data()
    
    def convert_single(self):
        """Konversi single file"""
        input_path = self.input_file.get()
        output_path = self.output_file.get()
        
        if not input_path:
            messagebox.showerror("Error", "Pilih file input terlebih dahulu")
            return
        
        if not output_path:
            # Auto-generate output path
            p = Path(input_path)
            output_path = str(p.with_suffix('.' + self.output_format.get()))
            self.output_file.set(output_path)
        
        self.status_var.set("Mengkonversi...")
        self.root.update()
        
        try:
            self.converter.convert(input_path, output_path)
            self.status_var.set(f"✓ Berhasil: {output_path}")
            messagebox.showinfo("Sukses", f"File berhasil dikonversi ke:\n{output_path}")
        except Exception as e:
            self.status_var.set(f"✗ Error: {e}")
            messagebox.showerror("Error", str(e))
    
    def convert_batch(self):
        """Konversi batch"""
        input_dir = self.batch_input_dir.get()
        output_dir = self.batch_output_dir.get()
        in_fmt = self.batch_in_format.get()
        out_fmt = self.batch_out_format.get()
        
        if not input_dir or not output_dir:
            messagebox.showerror("Error", "Pilih folder input dan output")
            return
        
        def run_batch():
            self.batch_log.delete(1.0, tk.END)
            self.batch_log.insert(tk.END, f"Memulai batch convert...\n")
            self.batch_log.insert(tk.END, f"Input: {input_dir}\n")
            self.batch_log.insert(tk.END, f"Output: {output_dir}\n")
            self.batch_log.insert(tk.END, f"Format: {in_fmt} → {out_fmt}\n")
            self.batch_log.insert(tk.END, "-" * 40 + "\n")
            
            try:
                input_path = Path(input_dir)
                output_path = Path(output_dir)
                output_path.mkdir(parents=True, exist_ok=True)
                
                files = list(input_path.glob(f"*.{in_fmt}"))
                total = len(files)
                
                if not files:
                    self.batch_log.insert(tk.END, f"Tidak ada file .{in_fmt} ditemukan\n")
                    return
                
                for i, f in enumerate(files, 1):
                    out_file = output_path / f"{f.stem}.{out_fmt}"
                    self.batch_log.insert(tk.END, f"[{i}/{total}] {f.name}...")
                    self.batch_log.see(tk.END)
                    
                    try:
                        conv = FileConverter()
                        conv.convert(str(f), str(out_file))
                        self.batch_log.insert(tk.END, " ✓\n")
                    except Exception as e:
                        self.batch_log.insert(tk.END, f" ✗ {e}\n")
                    
                    self.batch_progress['value'] = (i / total) * 100
                    self.root.update()
                
                self.batch_log.insert(tk.END, "-" * 40 + "\n")
                self.batch_log.insert(tk.END, f"Selesai! {total} file diproses\n")
                self.status_var.set(f"Batch convert selesai: {total} file")
                
            except Exception as e:
                self.batch_log.insert(tk.END, f"\nError: {e}\n")
                self.status_var.set(f"Error: {e}")
        
        # Jalankan di thread terpisah
        thread = threading.Thread(target=run_batch)
        thread.start()
    
    def preview_data(self):
        """Preview data dalam file"""
        filepath = self.preview_file.get()
        
        if not filepath or not os.path.exists(filepath):
            messagebox.showerror("Error", "File tidak ditemukan")
            return
        
        try:
            self.converter.read_file(filepath)
            df = self.converter.df
            
            # Update info
            self.info_text.set(
                f"📊 {len(df)} baris × {len(df.columns)} kolom | "
                f"Memory: {df.memory_usage(deep=True).sum()/1024:.1f} KB"
            )
            
            # Clear treeview
            self.preview_tree.delete(*self.preview_tree.get_children())
            
            # Setup columns
            self.preview_tree['columns'] = list(df.columns)
            self.preview_tree['show'] = 'headings'
            
            for col in df.columns:
                self.preview_tree.heading(col, text=col)
                self.preview_tree.column(col, width=100, minwidth=50)
            
            # Add data (first 100 rows)
            for _, row in df.head(100).iterrows():
                values = [str(v)[:50] for v in row.values]  # Truncate long values
                self.preview_tree.insert('', tk.END, values=values)
            
            self.status_var.set(f"Preview: {filepath}")
            
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.status_var.set(f"Error: {e}")


def main():
    root = tk.Tk()
    app = ConverterGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
