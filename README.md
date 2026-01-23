# Tonify: AI-Based Image Transformation Tool for Cartoon Effect Generation

**Project developed during the Infosys Springboard Internship.**

**Tonify** is a powerful AI application that transforms standard photos into stunning cartoon and anime-style artwork. By leveraging **Stable Diffusion**, **ControlNet**, **AnimeGAN2**, and **OpenCV**, it delivers professional-grade artistic transformations directly in your browser.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Django](https://img.shields.io/badge/Django-5.0+-green.svg)
![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-red.svg)
![Colab](https://img.shields.io/badge/Google_Colab-Ready-orange.svg)

---

## ✨ Key Features

- **7 Unique Artistic Styles:** Painting, Pencil Sketch, 3D Disney, 2D, Anime, Ghibli, and Comic Art.
- **User Authentication:** Secure login, registration, and user profile management.
- **Credit System:** Free tier (4 images) + Premium options for unlimited access.
- **Processing History:** Automatically saves your generation history; view and download past images anytime.
- **Responsive Design:** Modern, user-friendly interface with drag-and-drop image upload.
- **Admin Panel:** Full control over users and data via Django Admin.

---

## 🎯 Available Styles & Performance

| Style | Technology | Processing Time |
| :--- | :--- | :--- |
| 🎨 **Painting** | OpenCV | 2–5 seconds |
| ✏️ **Pencil Sketch** | OpenCV | 2–5 seconds |
| 🌟 **3D Disney** | Stable Diffusion 1.5 + ControlNet-Depth | 30–120 seconds (GPU) |
| 📱 **2D** | Stable Diffusion 1.5 + ControlNet-Canny | 30–120 seconds (GPU) |
| 🎨 **Anime** | Stable Diffusion 1.5 + ControlNet-Canny | 30–120 seconds (GPU) |
| 👾 **Ghibli Style** | Ghibli-Diffusion | 30–120 seconds (GPU) |
| 💭 **Comic Art** | AnimeGAN2 | 15–40 seconds |

---

## 🔑 Prerequisites: API Tokens (Required)

To run this project without errors, you must generate two tokens **before starting**.

### 1. Hugging Face Token (For downloading AI models)
1. Create an account or log in at [Hugging Face](https://huggingface.co/).
2. Navigate to **Settings** → **Access Tokens**.
3. Click **Create new token**.
4. Set the type to **Read** (Write access is not needed).
5. **Copy the token** and save it safely.

### 2. ngrok Authtoken (For public URL access)
1. Sign up for a free account at [ngrok](https://ngrok.com/).
2. Log in to your **Dashboard**.
3. Go to **Your Authtoken** on the sidebar.
4. **Copy your Authtoken**.

---

## 🚀 Quick Start Guide (Google Colab)

Follow these steps to deploy Tonify on Google Colab's free GPU tier.

### Step 1: Open in Google Colab & Enable GPU
1. Upload/Open the `Milestone_3.ipynb` file in Google Colab.
2. In the top menu, click **Runtime** → **Change runtime type**.
3. Under **Hardware accelerator**, select **T4 GPU**.
4. Click **Save**.

### Step 2: Configure Tokens
Find the cell in the notebook where environment variables or tokens are set (usually near the top) and paste your tokens:

```python
# Example of where to paste in the notebook cells:
from huggingface_hub import login
login(token="PASTE_YOUR_HUGGING_FACE_TOKEN_HERE")

# Run this in the terminal cell provided in the notebook:
!ngrok config add-authtoken PASTE_YOUR_NGROK_TOKEN_HERE
```
### Step 3: Run Setup Cells
Execute the initial cells to install dependencies. Once the environment is ready, you must set up the database.

**Run these commands** (either in a notebook cell starting with ! or in the Colab terminal):
```python
# 1. Create Database Tables
!python manage.py makemigrations
!python manage.py migrate

# 2. Create Admin Account (Superuser)
!python manage.py createsuperuser
# You will be prompted to enter a Username, Email, and Password.
```

### Step 4: Run All Cells
Once the database is set up:

Click Runtime → Run all (or press Ctrl+F9).

The notebook will automatically:

- Install all remaining dependencies.
- Download AI models (~10GB, takes 5–10 mins on first run).
- Start the Django server.
- Expose the app via ngrok.

### Step 5: Access the Application
Scroll to the bottom of the last running cell. You will see a public URL ending in .ngrok-free.app.

App Link: Click the link to open the Tonify interface.

Admin Panel: Add /admin/ to the end of the URL (e.g., https://xxxx.ngrok-free.app/admin/) and login with the superuser credentials you created in Step 3.

