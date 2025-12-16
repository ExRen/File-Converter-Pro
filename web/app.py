"""
File Converter Web Application
==============================
Modern web-based file converter with attractive UI
"""

from flask import Flask, render_template, request, jsonify, send_file, session
from werkzeug.utils import secure_filename
import os
import sys
import uuid
import json
from pathlib import Path
from datetime import datetime
import shutil

# Add parent directory to path for importing converter
sys.path.insert(0, str(Path(__file__).parent.parent))

from converter import FileConverter

app = Flask(__name__)
app.secret_key = os.urandom(24)
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size

# Upload and converted files directories
UPLOAD_FOLDER = Path(__file__).parent / 'uploads'
CONVERTED_FOLDER = Path(__file__).parent / 'converted'
UPLOAD_FOLDER.mkdir(exist_ok=True)
CONVERTED_FOLDER.mkdir(exist_ok=True)


def cleanup_old_files(folder, max_age_hours=24):
    """Remove files older than max_age_hours"""
    now = datetime.now()
    for f in Path(folder).iterdir():
        if f.is_file():
            age = (now - datetime.fromtimestamp(f.stat().st_mtime)).total_seconds() / 3600
            if age > max_age_hours:
                f.unlink()


@app.route('/')
def index():
    """Main page"""
    formats = FileConverter.SUPPORTED_FORMATS
    return render_template('index.html', formats=formats)


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file upload"""
    if 'file' not in request.files:
        return jsonify({'success': False, 'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'success': False, 'error': 'No file selected'}), 400
    
    # Generate unique filename
    original_name = secure_filename(file.filename)
    unique_id = str(uuid.uuid4())[:8]
    filename = f"{unique_id}_{original_name}"
    filepath = UPLOAD_FOLDER / filename
    
    file.save(str(filepath))
    
    # Get file info
    converter = FileConverter()
    try:
        converter.read_file(str(filepath))
        
        # Handle NaN and convert to JSON-serializable format
        preview_df = converter.df.head(10).fillna('')
        # Convert all values to strings to avoid JSON serialization issues
        preview_records = []
        for _, row in preview_df.iterrows():
            record = {}
            for col in preview_df.columns:
                val = row[col]
                # Convert to string for JSON serialization
                if val == '' or val is None:
                    record[col] = ''
                else:
                    record[col] = str(val)[:200]  # Limit length for preview
            preview_records.append(record)
        
        file_info = {
            'rows': len(converter.df),
            'columns': len(converter.df.columns),
            'column_names': converter.df.columns.tolist(),
            'memory_kb': converter.df.memory_usage(deep=True).sum() / 1024,
            'dtypes': {col: str(dtype) for col, dtype in converter.df.dtypes.items()},
            'preview': preview_records
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 400
    
    return jsonify({
        'success': True,
        'filename': filename,
        'original_name': original_name,
        'format': converter.get_format(str(filepath)),
        'file_info': file_info
    })



@app.route('/api/convert', methods=['POST'])
def convert_file():
    """Convert file to target format"""
    data = request.json
    
    if not data or 'filename' not in data or 'target_format' not in data:
        return jsonify({'success': False, 'error': 'Missing required fields'}), 400
    
    input_filename = data['filename']
    target_format = data['target_format'].lower()
    selected_columns = data.get('columns', None)
    
    input_path = UPLOAD_FOLDER / input_filename
    
    if not input_path.exists():
        return jsonify({'success': False, 'error': 'File not found'}), 404
    
    # Generate output filename
    output_filename = f"{input_path.stem}.{target_format}"
    output_path = CONVERTED_FOLDER / output_filename
    
    converter = FileConverter()
    
    try:
        converter.read_file(str(input_path))
        
        # Apply column selection if specified
        if selected_columns:
            converter.select_columns(selected_columns)
        
        converter.write_file(str(output_path))
        
        file_size = output_path.stat().st_size / 1024
        
        return jsonify({
            'success': True,
            'output_filename': output_filename,
            'file_size_kb': round(file_size, 2),
            'rows': len(converter.df),
            'columns': len(converter.df.columns)
        })
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/download/<filename>')
def download_file(filename):
    """Download converted file"""
    filepath = CONVERTED_FOLDER / secure_filename(filename)
    
    if not filepath.exists():
        return jsonify({'success': False, 'error': 'File not found'}), 404
    
    return send_file(
        str(filepath),
        as_attachment=True,
        download_name=filename
    )


@app.route('/api/preview/<filename>')
def preview_file(filename):
    """Preview file data"""
    filepath = UPLOAD_FOLDER / secure_filename(filename)
    
    if not filepath.exists():
        return jsonify({'success': False, 'error': 'File not found'}), 404
    
    converter = FileConverter()
    
    try:
        converter.read_file(str(filepath))
        rows = int(request.args.get('rows', 20))
        
        preview_data = converter.df.head(rows).fillna('').to_dict(orient='records')
        columns = converter.df.columns.tolist()
        
        return jsonify({
            'success': True,
            'data': preview_data,
            'columns': columns,
            'total_rows': len(converter.df),
            'total_columns': len(columns)
        })
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/formats')
def get_formats():
    """Get supported formats"""
    return jsonify({
        'success': True,
        'formats': FileConverter.SUPPORTED_FORMATS
    })


# Cleanup old files on startup
cleanup_old_files(UPLOAD_FOLDER)
cleanup_old_files(CONVERTED_FOLDER)


if __name__ == '__main__':
    print("=" * 50)
    print("🚀 File Converter Web App")
    print("=" * 50)
    print(f"📁 Upload folder: {UPLOAD_FOLDER}")
    print(f"📁 Converted folder: {CONVERTED_FOLDER}")
    print("\n🌐 Open: http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
