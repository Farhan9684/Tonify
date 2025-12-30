# 🎨 Tonify: AI-Based Image Transformation Tool for Cartoon Effect Generation

Transform your photos into stunning cartoon-style images using AI! Tonify uses Stable Diffusion, ControlNet, and AnimeGAN2 to create professional artistic transformations.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Django](https://img.shields.io/badge/django-5.1-green.svg)
![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-red.svg)

## ✨ Features

- **6 Artistic Styles**: Painting, Pencil Sketch, 3D Disney, 2D Anime, Ghibli, and Comic
- **User Authentication**: Login, registration, and profile management
- **Credit System**: Free tier (4 images) + Premium unlimited access
- **Processing History**: Track and download all your generated images
- **Responsive Design**: Modern interface with drag-and-drop upload

## 🎯 Available Styles

| Style | Technology | Processing Time |
|-------|-----------|-----------------|
| 🎨 **Painting** | OpenCV | 2-5 seconds |
| ✏️ **Pencil Sketch** | OpenCV | 2-5 seconds |
| 🌟 **3D Disney** | SD 1.5 + ControlNet-Depth | 30-120 seconds (GPU) |
| 📱 **2D** | SD 1.5 + ControlNet-Canny | 30-120 seconds (GPU) |
| 🎨 **Anime** | SD 1.5 + ControlNet-Canny | 30-120 seconds (GPU) |
| 👾 **Ghibli Style** | Ghibli-Diffusion | 30-120 seconds (GPU) |
| 💭 **Comic Art** | AnimeGAN2 | 15-40 seconds |

## 🚀 Quick Start (Google Colab)

### Run this command beore running the project
1. python manage.py makemigrations
2. python manage.py migrate

### Create a super user by this command

python manage.py createsuperuser

Enter Username, Email, Password
### Step 1: Open in Google Colab

1. Open `Milestone_3.ipynb` in Google Colab
2. Click `Runtime` → `Change runtime type` → Select `T4 GPU` → Save

### Step 2: Run All Cells

Simply execute **all cells in order** from top to bottom:
- Click `Runtime` → `Run all` OR press `Ctrl+F9`
- The notebook will automatically:
  - ✅ Install all dependencies (Django, PyTorch, etc.)
  - ✅ Download AI models (~10GB, 5-10 minutes first time)
  - ✅ Start Django server
  - ✅ Expose app via ngrok

### Step 3: Access Your App

After all cells complete, you'll see: the ngrock link of project

