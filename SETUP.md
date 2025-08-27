# Setup Guide - AI Quiz & Exam Generator

This guide will help you set up and run the AI-based Quiz & Exam Generator on your local machine.

## 📋 Prerequisites

- **Python 3.8+** (for backend)
- **Node.js 16+** (for frontend)
- **Google Gemini API Key** (required for AI functionality)
- **Git** (for version control)

### Optional (for enhanced functionality):
- **Tesseract OCR** (for image text extraction)

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone <repository-url>
cd AI-based-quiz-and-Exam-paper-generator
```

### 2. Backend Setup

#### Install Python Dependencies
```bash
cd backend
pip install -r requirements.txt
```

#### Install spaCy Language Model
```bash
python -m spacy download en_core_web_sm
```

#### Environment Configuration
1. Copy the environment template:
   ```bash
   cp env_example.txt .env
   ```

2. Edit `.env` file and add your API keys:
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   FLASK_ENV=development
   SECRET_KEY=your-secret-key-here
   ```

#### Get Google Gemini API Key
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new project or select existing one
3. Generate an API key
4. Copy the key to your `.env` file

### 3. Frontend Setup

#### Install Node Dependencies
```bash
cd frontend
npm install
```

### 4. Optional: Tesseract OCR Setup

#### Windows:
1. Download Tesseract installer from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
2. Install to `C:\Program Files\Tesseract-OCR\`
3. The path is already configured in the code

#### macOS:
```bash
brew install tesseract
```

#### Ubuntu/Debian:
```bash
sudo apt update
sudo apt install tesseract-ocr
```

## 🔧 Running the Application

### Start Backend Server
```bash
cd backend
python run.py
```
The backend will be available at: `http://localhost:5000`

### Start Frontend Development Server
```bash
cd frontend
npm start
```
The frontend will be available at: `http://localhost:3000`

## 🧪 Testing the Setup

1. **Health Check**: Visit `http://localhost:5000` to verify backend is running
2. **Frontend Check**: Visit `http://localhost:3000` to access the web interface
3. **Upload Test**: Try uploading a sample text file to test the complete pipeline

## 📁 Project Structure

```
AI-based-quiz-and-Exam-paper-generator/
├── backend/
│   ├── app.py                 # Main Flask application
│   ├── config.py             # Configuration settings
│   ├── requirements.txt      # Python dependencies
│   ├── run.py               # Development server runner
│   ├── services/            # Core services
│   │   ├── text_extraction.py
│   │   ├── gemini_service.py
│   │   ├── ner_service.py
│   │   └── question_generator.py
│   ├── utils/               # Utility functions
│   └── static/              # Static files and uploads
├── frontend/
│   ├── public/              # Public assets
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/          # Application pages
│   │   └── services/       # API service calls
│   ├── package.json
│   └── tailwind.config.js
├── README.md
└── SETUP.md
```

## 🔧 Configuration Options

### Backend Configuration (`backend/config.py`)
- `MCQ_COUNT`: Number of MCQ questions (default: 10)
- `SHORT_COUNT`: Number of short answer questions (default: 5)
- `LONG_COUNT`: Number of long answer questions (default: 5)
- `MAX_CONTENT_LENGTH`: Maximum file upload size (default: 16MB)

### Frontend Configuration
- API URL can be configured in `frontend/src/services/api.js`
- Default: `http://localhost:5000`

## 🐛 Troubleshooting

### Common Issues

#### Backend Issues

**1. "SpaCy model not found" error**
```bash
python -m spacy download en_core_web_sm
```

**2. "Gemini API key not found" error**
- Ensure `.env` file exists in backend directory
- Verify `GEMINI_API_KEY` is set correctly
- Check API key is valid and has quota

**3. "Tesseract not found" error**
- Install Tesseract OCR (see Optional Setup)
- Update path in `backend/services/text_extraction.py` if needed

**4. File upload issues**
- Check file size (max 16MB)
- Verify file format is supported
- Ensure `static/uploads` directory exists

#### Frontend Issues

**1. "Cannot connect to backend" error**
- Ensure backend server is running on port 5000
- Check CORS configuration
- Verify API URL in frontend configuration

**2. "Module not found" errors**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

**3. Build errors**
```bash
npm run build
```

### Environment Variables

Create a `.env` file in the backend directory:
```
# Required
GEMINI_API_KEY=your_api_key_here

# Optional
FLASK_ENV=development
SECRET_KEY=your-secret-key
FLASK_HOST=0.0.0.0
FLASK_PORT=5000
```

## 📚 Usage Examples

### Upload Formats Supported
- **Text files**: `.txt`
- **Documents**: `.pdf`, `.docx`, `.pptx`
- **Images**: `.png`, `.jpg`, `.jpeg`, `.gif`

### Sample Input
You can test with any educational content such as:
- Course notes
- Textbook chapters
- Research papers
- Lecture slides

### Expected Output
- **MCQ**: 10 questions × 2 marks = 20 marks
- **Short Answer**: 5 questions × 4 marks = 20 marks
- **Long Answer**: 5 questions × 12 marks = 60 marks
- **Total**: 100 marks

## 🔐 Security Notes

- Never commit `.env` files to version control
- Keep your API keys secure
- Use environment variables for sensitive configuration
- Consider rate limiting for production deployment

## 📞 Support

If you encounter issues:
1. Check this troubleshooting guide
2. Verify all prerequisites are installed
3. Check the console logs for error messages
4. Ensure all environment variables are set correctly

## 🚀 Production Deployment

For production deployment:
1. Set `FLASK_ENV=production` in environment variables
2. Use a proper WSGI server like Gunicorn
3. Configure proper CORS settings
4. Set up SSL certificates
5. Use environment variables for all sensitive configuration
6. Consider using Docker for containerization

### Example Production Command
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.
