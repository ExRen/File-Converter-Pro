# File Converter Pro - Web Application

A modern, beautiful web-based file converter tool.

## Features

✨ **Beautiful UI** - Modern glassmorphism design with smooth animations  
📁 **Drag & Drop** - Simply drag your files onto the page  
👁️ **Data Preview** - See your data before converting  
🔄 **Multiple Formats** - CSV, Excel, JSON, Parquet, SQLite, HTML, Markdown, XML  
📊 **Column Selection** - Choose specific columns to export  
⚡ **Fast Processing** - Efficient conversion powered by pandas  

## Quick Start

### Option 1: Run the batch file (Windows)
```
Double-click: start_web.bat
```

### Option 2: Run manually
```bash
# Install dependencies
pip install -r requirements.txt

# Start the web server
cd web
python app.py
```

Then open **http://localhost:5000** in your browser.

## Supported Formats

| Format | Extension | Read | Write |
|--------|-----------|------|-------|
| CSV | .csv | ✅ | ✅ |
| Excel | .xlsx, .xls | ✅ | ✅ |
| JSON | .json | ✅ | ✅ |
| Parquet | .parquet | ✅ | ✅ |
| SQLite | .db, .sqlite | ✅ | ✅ |
| HTML | .html | ✅ | ✅ |
| Markdown | .md | ❌ | ✅ |
| XML | .xml | ✅ | ✅ |
| TSV | .tsv | ✅ | ✅ |

## Screenshots

The web interface features:
- Animated gradient background with floating orbs
- Dark theme with purple/pink accent colors
- Responsive design for all screen sizes
- Smooth transitions and micro-animations

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main page |
| `/api/upload` | POST | Upload a file |
| `/api/convert` | POST | Convert file to target format |
| `/api/download/<filename>` | GET | Download converted file |
| `/api/preview/<filename>` | GET | Preview file data |
| `/api/formats` | GET | Get supported formats |

## Technology Stack

- **Backend**: Flask (Python)
- **Frontend**: Vanilla HTML/CSS/JavaScript
- **Data Processing**: pandas
- **Styling**: Custom CSS with glassmorphism effects

## 🚀 Deploy to Render

### Option 1: One-Click Deploy (Recommended)

1. Push this folder to a GitHub repository
2. Go to [render.com](https://render.com) and sign up/login
3. Click **New** → **Web Service**
4. Connect your GitHub repository
5. Render will auto-detect the `render.yaml` configuration
6. Click **Create Web Service**

### Option 2: Manual Setup

1. **Create a new Web Service** on Render
2. **Connect your GitHub repo** containing the FileConverter folder
3. Configure settings:
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn --chdir web app:app --bind 0.0.0.0:$PORT`
4. Click **Create Web Service**

### Important Notes for Production

⚠️ **File Storage**: Render uses ephemeral storage. Uploaded files will be lost on redeploy.
For persistent storage, consider integrating cloud storage like AWS S3 or Cloudinary.

📦 **Free Tier Limits**: 
- 512 MB RAM
- Spins down after 15 minutes of inactivity
- First request after spin-down may take 30-60 seconds
