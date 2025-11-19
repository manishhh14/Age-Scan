# Age Scan - Bone Age Prediction Application

A Flask-based web application that uses deep learning to predict bone age from X-ray images. The application provides an intuitive interface for uploading medical images and receiving AI-powered bone age predictions along with detailed analysis reports.

## Features

- 🖼️ **Image Upload & Processing** - Upload X-ray images for analysis
- 🤖 **AI-Powered Predictions** - Deep learning model (Keras) for accurate bone age prediction
- 📊 **Detailed Reports** - Generate comprehensive analysis reports with visualizations
- 📱 **Responsive UI** - Mobile-friendly web interface
- 🔄 **Real-time Processing** - Fast inference and result generation
- 📈 **QR Code Generation** - Easy sharing of results via QR codes

## Project Structure

```
Age-Scan/
├── app.py                      # Main Flask application
├── wsgi.py                     # WSGI configuration for deployment
├── convert.py                  # Image conversion utilities
├── test.py                     # Testing module
├── bone_age_model.keras        # Pre-trained Keras model (86MB via Git LFS)
├── requirements.txt            # Python dependencies
├── runtime.txt                 # Python version specification
├── static/
│   ├── css/
│   │   └── styles.css          # Application styling
│   └── js/
│       └── scripts.js          # Frontend JavaScript
├── templates/
│   ├── index.html              # Home page
│   └── result.html             # Results page
├── uploads/                    # Temporary upload directory
└── reports/                    # Generated report storage
```

## Installation

### Prerequisites
- Python 3.10+
- Git LFS (for handling large model files)
- pip

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone https://github.com/manishhh14/Age-Scan.git
   cd Age-Scan
   ```

2. **Install Git LFS** (if not already installed)
   ```bash
   # Windows
   choco install git-lfs
   # or download from https://git-lfs.github.com
   
   # macOS
   brew install git-lfs
   
   # Linux
   sudo apt-get install git-lfs
   ```

3. **Pull LFS files**
   ```bash
   git lfs pull
   ```

4. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   
   # Activate virtual environment
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

5. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Running Locally

```bash
python app.py
```

The application will start at `http://localhost:5000`

### Using the Application

1. Navigate to the home page
2. Upload an X-ray image (JPEG, PNG, etc.)
3. Click "Analyze" to process the image
4. View the predicted bone age and detailed analysis
5. Download or share the generated report

### Deployment

The application includes `wsgi.py` for deployment on platforms like Heroku, PythonAnywhere, or other WSGI-compatible servers.

```bash
gunicorn wsgi:app
```

## Model Information

- **Model Type**: Keras Deep Learning Model
- **File**: `bone_age_model.keras` (86MB)
- **Storage**: Git LFS (Large File Storage)
- **Input**: X-ray images
- **Output**: Predicted bone age with confidence score

## Dependencies

Key dependencies include:
- **Flask** - Web framework
- **Keras/TensorFlow** - Deep learning framework
- **NumPy** - Numerical computing
- **Pillow** - Image processing
- **Matplotlib** - Report visualization
- **Werkzeug** - WSGI utilities

See `requirements.txt` for complete list and versions.

## API Endpoints

- `GET /` - Home page
- `POST /predict` - Upload image and get prediction
- `GET /report/<report_id>` - View generated report
- `GET /download/<report_id>` - Download report as PDF

## File Information

- **bone_age_model.keras**: Pre-trained Keras model for bone age prediction (stored via Git LFS)
- **app.py**: Core Flask application with routes and logic
- **requirements.txt**: Python package dependencies
- **runtime.txt**: Python version for deployment

## Important Notes

### Git LFS Setup
This project uses **Git Large File Storage (LFS)** for the large model file. If you don't have Git LFS installed:

```bash
# Install Git LFS
git lfs install

# Pull LFS files
git lfs pull
```

### Virtual Environment
It's recommended to use a virtual environment to avoid dependency conflicts:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Performance

- Average inference time: ~2-5 seconds per image
- Model accuracy: Based on training dataset
- Supports batch processing for multiple images

## Troubleshooting

### Issue: Model file not found
**Solution**: Ensure Git LFS is installed and run `git lfs pull`

### Issue: Missing dependencies
**Solution**: Run `pip install -r requirements.txt` with virtual environment activated

### Issue: Port 5000 already in use
**Solution**: Modify the port in `app.py` or use `flask run --port 5001`

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is provided as-is for educational and research purposes.

## Contact

For issues or inquiries, please open an issue on the GitHub repository:
https://github.com/manishhh14/Age-Scan/issues

## Changelog

### Version 1.0 (Nov 2025)
- Initial release
- Core prediction functionality
- Web interface with file upload
- Report generation with visualizations
- QR code sharing feature

---

**Made with ❤️ for medical imaging analysis**
