# saiAI Video Scene Search Engine

**saiAI** - "Find every frame, instantly"  
Intelligent video discovery at the speed of thought

## 🌟 Features

- 🎬 **Video Upload & Processing** - Upload videos and extract metadata
- 🔍 **Scene Detection** - Automatic scene detection using computer vision
- 🤖 **AI-Powered Search** - Search videos and scenes with intelligent matching
- 📊 **RESTful API** - Complete API for video scene search
- 🎯 **Real-time Processing** - Fast scene detection and search
- 📱 **Modern Architecture** - Built with FastAPI, SQLAlchemy, and OpenCV

## 🚀 Quick Start

### 1. Setup Environment
```bash
cd saiai-backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Start saiAI Backend
```bash
python start_saiAI.py
```

### 4. Access API Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 📋 API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - User login

### Videos
- `POST /api/v1/videos/upload` - Upload video
- `GET /api/v1/videos/` - Get user videos
- `GET /api/v1/videos/{id}` - Get specific video

### Scenes
- `POST /api/v1/scenes/detect/{video_id}` - Detect scenes in video
- `GET /api/v1/scenes/video/{video_id}` - Get video scenes
- `GET /api/v1/scenes/{scene_id}` - Get specific scene

### Search
- `GET /api/v1/search/?q=query` - Search videos and scenes
- `GET /api/v1/search/time?start=X&end=Y` - Search by time range
- `GET /api/v1/search/similar/{scene_id}` - Find similar scenes
- `GET /api/v1/search/all` - Get all content

## 🛠️ Technology Stack

- **Backend**: FastAPI (Python)
- **Database**: SQLAlchemy with SQLite/PostgreSQL
- **Computer Vision**: OpenCV
- **Authentication**: JWT with bcrypt
- **API Documentation**: Swagger/OpenAPI
- **Testing**: Pytest

## 📊 Project Structure

```
saiai-backend/
├── app/
│   ├── api/v1/          # API endpoints
│   ├── core/            # Security and dependencies
│   ├── models/          # Database models
│   ├── services/        # Business logic
│   ├── utils/           # Utilities
│   └── tests/           # Test suite
├── uploads/             # File uploads
├── logs/                # Application logs
├── requirements.txt     # Python dependencies
└── start_saiAI.py      # Startup script
```

## 🧪 Testing

Run the test suite:
```bash
pytest app/tests/
```

## 🎯 Performance Targets

- **API Response Time**: < 200ms
- **Video Upload**: < 30s per 100MB
- **Scene Detection**: < 1s per minute of video
- **Search Query**: < 100ms

## 🔧 Configuration

Edit `.env` file to configure:
- Database settings
- Security keys
- File upload limits
- API settings

## 📝 Development Status

### ✅ Completed
- [x] FastAPI backend setup
- [x] User authentication system
- [x] Video upload and processing
- [x] Scene detection algorithm
- [x] Search functionality
- [x] API documentation
- [x] Test suite

### 🚧 In Progress
- [ ] Advanced AI search features
- [ ] Video thumbnail generation
- [ ] Performance optimization
- [ ] Docker deployment

### 📋 Planned
- [ ] Frontend React application
- [ ] Real-time WebSocket updates
- [ ] Advanced video analytics
- [ ] Cloud deployment

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

---

**saiAI** © 2024 - Intelligent video discovery, reimagined.