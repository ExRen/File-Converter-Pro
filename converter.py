"""
File Converter Tool
====================
Alat untuk mengkonversi berbagai format file data:
- CSV ↔ Excel (.xlsx)
- CSV ↔ JSON
- Excel ↔ JSON
- CSV/Excel/JSON → SQLite Database
- CSV/Excel → Parquet

Author: Antigravity AI
"""

import argparse
import sys
import os
from pathlib import Path

try:
    import pandas as pd
except ImportError:
    print("ERROR: pandas tidak terinstall.")
    print("Jalankan: pip install pandas openpyxl xlrd pyarrow")
    sys.exit(1)


class FileConverter:
    """Class untuk konversi berbagai format file data"""
    
    SUPPORTED_FORMATS = {
        'csv': 'CSV (Comma Separated Values)',
        'xlsx': 'Excel Workbook',
        'xls': 'Excel 97-2003',
        'json': 'JSON (JavaScript Object Notation)',
        'parquet': 'Apache Parquet',
        'sqlite': 'SQLite Database',
        'db': 'SQLite Database',
        'html': 'HTML Table',
        'md': 'Markdown Table',
        'tsv': 'TSV (Tab Separated Values)',
        'xml': 'XML Format',
    }
    
    def __init__(self, encoding='utf-8-sig'):
        self.encoding = encoding
        self.df = None
    
    def get_format(self, filepath):
        """Deteksi format berdasarkan ekstensi file"""
        ext = Path(filepath).suffix.lower().lstrip('.')
        return ext if ext in self.SUPPORTED_FORMATS else None
    
    def read_file(self, input_path, **kwargs):
        """Baca file ke DataFrame"""
        fmt = self.get_format(input_path)
        
        if not fmt:
            raise ValueError(f"Format file tidak didukung: {input_path}")
        
        print(f"📖 Membaca {self.SUPPORTED_FORMATS[fmt]}: {input_path}")
        
        if fmt == 'csv':
            self.df = pd.read_csv(input_path, encoding=self.encoding, **kwargs)
        elif fmt == 'tsv':
            self.df = pd.read_csv(input_path, sep='\t', encoding=self.encoding, **kwargs)
        elif fmt in ['xlsx', 'xls']:
            self.df = pd.read_excel(input_path, **kwargs)
        elif fmt == 'json':
            self.df = pd.read_json(input_path, encoding=self.encoding, **kwargs)
        elif fmt == 'parquet':
            self.df = pd.read_parquet(input_path, **kwargs)
        elif fmt in ['sqlite', 'db']:
            import sqlite3
            table_name = kwargs.get('table_name', 'data')
            conn = sqlite3.connect(input_path)
            self.df = pd.read_sql(f"SELECT * FROM {table_name}", conn)
            conn.close()
        elif fmt == 'html':
            dfs = pd.read_html(input_path, encoding=self.encoding, **kwargs)
            self.df = dfs[0] if dfs else pd.DataFrame()
        elif fmt == 'xml':
            self.df = pd.read_xml(input_path, **kwargs)
        else:
            raise ValueError(f"Format belum didukung untuk read: {fmt}")
        
        print(f"   ✓ {len(self.df)} baris, {len(self.df.columns)} kolom")
        return self.df
    
    def write_file(self, output_path, **kwargs):
        """Tulis DataFrame ke file"""
        if self.df is None or self.df.empty:
            raise ValueError("Tidak ada data untuk ditulis")
        
        fmt = self.get_format(output_path)
        
        if not fmt:
            raise ValueError(f"Format output tidak didukung: {output_path}")
        
        print(f"💾 Menulis {self.SUPPORTED_FORMATS[fmt]}: {output_path}")
        
        # Pastikan folder ada
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        if fmt == 'csv':
            self.df.to_csv(output_path, index=False, encoding=self.encoding, **kwargs)
        elif fmt == 'tsv':
            self.df.to_csv(output_path, index=False, sep='\t', encoding=self.encoding, **kwargs)
        elif fmt == 'xlsx':
            self.df.to_excel(output_path, index=False, engine='openpyxl', **kwargs)
        elif fmt == 'xls':
            self.df.to_excel(output_path, index=False, **kwargs)
        elif fmt == 'json':
            orient = kwargs.pop('orient', 'records')
            indent = kwargs.pop('indent', 2)
            self.df.to_json(output_path, orient=orient, indent=indent, 
                           force_ascii=False, **kwargs)
        elif fmt == 'parquet':
            self.df.to_parquet(output_path, index=False, **kwargs)
        elif fmt in ['sqlite', 'db']:
            import sqlite3
            table_name = kwargs.get('table_name', 'data')
            conn = sqlite3.connect(output_path)
            self.df.to_sql(table_name, conn, if_exists='replace', index=False)
            conn.close()
        elif fmt == 'html':
            self.df.to_html(output_path, index=False, **kwargs)
        elif fmt == 'md':
            self.df.to_markdown(output_path, index=False, **kwargs)
        elif fmt == 'xml':
            self.df.to_xml(output_path, index=False, **kwargs)
        else:
            raise ValueError(f"Format belum didukung untuk write: {fmt}")
        
        file_size = os.path.getsize(output_path) / 1024
        print(f"   ✓ Berhasil ({file_size:.1f} KB)")
        return output_path
    
    def convert(self, input_path, output_path, **kwargs):
        """Konversi file dari satu format ke format lain"""
        self.read_file(input_path, **kwargs.get('read_options', {}))
        self.write_file(output_path, **kwargs.get('write_options', {}))
        return True
    
    def preview(self, n=10):
        """Preview data"""
        if self.df is None:
            print("Tidak ada data untuk di-preview")
            return
        
        print(f"\n📊 Preview Data ({n} baris pertama):")
        print("-" * 60)
        print(self.df.head(n).to_string())
        print("-" * 60)
        print(f"Total: {len(self.df)} baris, {len(self.df.columns)} kolom")
        print(f"Kolom: {', '.join(self.df.columns.tolist())}")
    
    def info(self):
        """Tampilkan info DataFrame"""
        if self.df is None:
            print("Tidak ada data")
            return
        
        print("\n📋 Informasi Data:")
        print("-" * 40)
        print(f"Jumlah baris  : {len(self.df)}")
        print(f"Jumlah kolom  : {len(self.df.columns)}")
        print(f"Memory usage  : {self.df.memory_usage(deep=True).sum() / 1024:.1f} KB")
        print("\nTipe kolom:")
        for col in self.df.columns:
            null_count = self.df[col].isnull().sum()
            null_pct = (null_count / len(self.df)) * 100 if len(self.df) > 0 else 0
            print(f"  - {col}: {self.df[col].dtype} ({null_count} null, {null_pct:.1f}%)")
    
    def select_columns(self, columns):
        """Filter hanya kolom tertentu"""
        if self.df is None:
            raise ValueError("Tidak ada data")
        
        if isinstance(columns, str):
            columns = [c.strip() for c in columns.split(',')]
        
        missing = [c for c in columns if c not in self.df.columns]
        if missing:
            raise ValueError(f"Kolom tidak ditemukan: {missing}")
        
        self.df = self.df[columns]
        print(f"✓ Memilih {len(columns)} kolom: {', '.join(columns)}")
        return self.df


def batch_convert(input_dir, output_dir, input_format, output_format, converter=None):
    """Konversi batch untuk semua file dalam folder"""
    if converter is None:
        converter = FileConverter()
    
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    files = list(input_path.glob(f"*.{input_format}"))
    
    if not files:
        print(f"Tidak ada file .{input_format} ditemukan di {input_dir}")
        return []
    
    print(f"\n🔄 Batch Convert: {len(files)} file")
    print(f"   {input_format.upper()} → {output_format.upper()}")
    print("-" * 40)
    
    results = []
    for i, f in enumerate(files, 1):
        out_file = output_path / f"{f.stem}.{output_format}"
        print(f"\n[{i}/{len(files)}] {f.name}")
        try:
            converter.convert(str(f), str(out_file))
            results.append((f, out_file, True))
        except Exception as e:
            print(f"   ✗ Error: {e}")
            results.append((f, out_file, False))
    
    success = sum(1 for r in results if r[2])
    print(f"\n{'=' * 40}")
    print(f"✓ Selesai: {success}/{len(files)} berhasil")
    
    return results


def interactive_mode():
    """Mode interaktif untuk konversi"""
    print("=" * 60)
    print("FILE CONVERTER - Mode Interaktif")
    print("=" * 60)
    
    converter = FileConverter()
    
    print("\nFormat yang didukung:")
    for ext, desc in FileConverter.SUPPORTED_FORMATS.items():
        print(f"  .{ext:8} - {desc}")
    
    while True:
        print("\n" + "-" * 40)
        print("Opsi:")
        print("  1. Konversi file")
        print("  2. Batch convert (folder)")
        print("  3. Preview file")
        print("  4. Info file")
        print("  5. Keluar")
        
        choice = input("\nPilih (1-5): ").strip()
        
        if choice == '1':
            input_file = input("File input: ").strip().strip('"')
            if not os.path.exists(input_file):
                print(f"File tidak ditemukan: {input_file}")
                continue
            
            output_file = input("File output: ").strip().strip('"')
            
            try:
                converter.convert(input_file, output_file)
                print("\n✓ Konversi berhasil!")
            except Exception as e:
                print(f"\n✗ Error: {e}")
        
        elif choice == '2':
            input_dir = input("Folder input: ").strip().strip('"')
            output_dir = input("Folder output: ").strip().strip('"')
            input_fmt = input("Format input (csv/xlsx/json): ").strip().lower()
            output_fmt = input("Format output (csv/xlsx/json): ").strip().lower()
            
            try:
                batch_convert(input_dir, output_dir, input_fmt, output_fmt, converter)
            except Exception as e:
                print(f"\n✗ Error: {e}")
        
        elif choice == '3':
            input_file = input("File untuk preview: ").strip().strip('"')
            try:
                converter.read_file(input_file)
                n = input("Jumlah baris (default 10): ").strip() or "10"
                converter.preview(int(n))
            except Exception as e:
                print(f"\n✗ Error: {e}")
        
        elif choice == '4':
            input_file = input("File untuk info: ").strip().strip('"')
            try:
                converter.read_file(input_file)
                converter.info()
            except Exception as e:
                print(f"\n✗ Error: {e}")
        
        elif choice == '5':
            print("\nSampai jumpa! 👋")
            break
        
        else:
            print("Pilihan tidak valid")


def main():
    parser = argparse.ArgumentParser(
        description='File Converter - Konversi berbagai format file data',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Format yang didukung:
  CSV, TSV, Excel (xlsx/xls), JSON, Parquet, SQLite, HTML, Markdown, XML

Contoh penggunaan:
  python converter.py data.csv data.xlsx
  python converter.py data.xlsx data.json
  python converter.py --batch input_folder output_folder csv xlsx
  python converter.py --interactive
  python converter.py --preview data.csv
  python converter.py data.csv data.xlsx --columns "Nama,Tanggal,Konten"
        """
    )
    
    parser.add_argument('input', nargs='?', help='File input')
    parser.add_argument('output', nargs='?', help='File output')
    parser.add_argument('--interactive', '-i', action='store_true',
                       help='Mode interaktif')
    parser.add_argument('--batch', '-b', nargs=4,
                       metavar=('INPUT_DIR', 'OUTPUT_DIR', 'IN_FMT', 'OUT_FMT'),
                       help='Batch convert: input_dir output_dir input_format output_format')
    parser.add_argument('--preview', '-p', action='store_true',
                       help='Preview data sebelum konversi')
    parser.add_argument('--info', action='store_true',
                       help='Tampilkan info file')
    parser.add_argument('--columns', '-c', type=str,
                       help='Pilih kolom tertentu (pisahkan dengan koma)')
    parser.add_argument('--encoding', '-e', type=str, default='utf-8-sig',
                       help='Encoding untuk file CSV (default: utf-8-sig)')
    parser.add_argument('--rows', '-n', type=int,
                       help='Jumlah baris untuk preview')
    
    args = parser.parse_args()
    
    # Mode interaktif
    if args.interactive or (not args.input and not args.batch):
        interactive_mode()
        return
    
    # Batch mode
    if args.batch:
        batch_convert(*args.batch)
        return
    
    # Single file conversion
    if not args.input:
        parser.print_help()
        return
    
    converter = FileConverter(encoding=args.encoding)
    
    # Read input
    try:
        converter.read_file(args.input)
    except Exception as e:
        print(f"✗ Error membaca file: {e}")
        sys.exit(1)
    
    # Select columns if specified
    if args.columns:
        try:
            converter.select_columns(args.columns)
        except Exception as e:
            print(f"✗ Error memilih kolom: {e}")
            sys.exit(1)
    
    # Preview/Info mode
    if args.preview or args.info:
        if args.preview:
            converter.preview(args.rows or 10)
        if args.info:
            converter.info()
        
        if not args.output:
            return
    
    # Write output
    if args.output:
        try:
            converter.write_file(args.output)
            print("\n✓ Konversi berhasil!")
        except Exception as e:
            print(f"✗ Error menulis file: {e}")
            sys.exit(1)


if __name__ == "__main__":
    main()
