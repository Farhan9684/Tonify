import os
import cv2
import numpy as np
from PIL import Image

# Try to import AI packages (only available if installed)
try:
    import torch
    TORCH_AVAILABLE = True
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"✅ PyTorch loaded successfully! Device: {device}")
except ImportError:
    TORCH_AVAILABLE = False
    device = "cpu"
    print("⚠️ PyTorch not installed. AI styles (3D, 2D, Anime, Ghibli, Comic) will not work.")
    print("   Only Pencil and Painting styles available (OpenCV-based).")

# Global model cache
_models = {}


def get_model(style):
    """Load and cache models (only if PyTorch is available)"""
    if not TORCH_AVAILABLE:
        raise ImportError(f"Cannot load {style} model: PyTorch not installed")
    
    if style in _models:
        return _models[style]
    
    # 1. 3D Disney/Pixar Model
    if style == '3d':
        from diffusers import StableDiffusionControlNetImg2ImgPipeline, ControlNetModel, UniPCMultistepScheduler
        from controlnet_aux import MidasDetector
        
        print(f"📥 Loading 3D Disney model... (first time only)")
        midas = MidasDetector.from_pretrained("lllyasviel/ControlNet")
        controlnet = ControlNetModel.from_pretrained(
            "lllyasviel/sd-controlnet-depth",
            torch_dtype=torch.float16 if device == "cuda" else torch.float32
        )
        pipe = StableDiffusionControlNetImg2ImgPipeline.from_pretrained(
            "runwayml/stable-diffusion-v1-5",
            controlnet=controlnet,
            safety_checker=None,
            torch_dtype=torch.float16 if device == "cuda" else torch.float32
        )
        pipe.scheduler = UniPCMultistepScheduler.from_config(pipe.scheduler.config)
        pipe = pipe.to(device)
        _models[style] = {'pipe': pipe, 'detector': midas}
        print(f"✅ 3D model loaded!")
        
    # 2. 2D General Anime Model
    elif style == '2d':
        from diffusers import StableDiffusionControlNetImg2ImgPipeline, ControlNetModel, UniPCMultistepScheduler
        from controlnet_aux import CannyDetector
        
        print(f"📥 Loading 2D Anime model... (first time only)")
        canny = CannyDetector()
        controlnet = ControlNetModel.from_pretrained(
            "lllyasviel/sd-controlnet-canny",
            torch_dtype=torch.float16 if device == "cuda" else torch.float32
        )
        pipe = StableDiffusionControlNetImg2ImgPipeline.from_pretrained(
            "runwayml/stable-diffusion-v1-5",
            controlnet=controlnet,
            safety_checker=None,
            torch_dtype=torch.float16 if device == "cuda" else torch.float32
        )
        pipe.scheduler = UniPCMultistepScheduler.from_config(pipe.scheduler.config)
        pipe = pipe.to(device)
        _models[style] = {'pipe': pipe, 'detector': canny}
        print(f"✅ 2D model loaded!")

    # 3. New High-Quality Anime Model (ReV Animated)
    elif style == 'anime':
        from diffusers import StableDiffusionControlNetImg2ImgPipeline, ControlNetModel, UniPCMultistepScheduler
        from controlnet_aux import CannyDetector
        
        print(f"📥 Loading ReV Animated Anime model... (first time only)")
        canny = CannyDetector()
        controlnet = ControlNetModel.from_pretrained(
            "lllyasviel/sd-controlnet-canny",
            torch_dtype=torch.float16 if device == "cuda" else torch.float32
        )
        pipe = StableDiffusionControlNetImg2ImgPipeline.from_pretrained(
            "stablediffusionapi/rev-animated",
            controlnet=controlnet,
            safety_checker=None,
            torch_dtype=torch.float16 if device == "cuda" else torch.float32
        )
        # Using standard scheduler or UniPC
        pipe.scheduler = UniPCMultistepScheduler.from_config(pipe.scheduler.config)
        pipe = pipe.to(device)
        _models[style] = {'pipe': pipe, 'detector': canny}
        print(f"✅ ReV Animated model loaded!")
        
    # 4. Studio Ghibli Model
    elif style == 'ghibli':
        from diffusers import StableDiffusionControlNetImg2ImgPipeline, ControlNetModel, UniPCMultistepScheduler
        from controlnet_aux import CannyDetector
        
        print(f"📥 Loading Ghibli Anime model... (first time only)")
        canny = CannyDetector()
        controlnet = ControlNetModel.from_pretrained(
            "lllyasviel/sd-controlnet-canny",
            torch_dtype=torch.float16 if device == "cuda" else torch.float32
        )
        pipe = StableDiffusionControlNetImg2ImgPipeline.from_pretrained(
            "nitrosocke/Ghibli-Diffusion",
            controlnet=controlnet,
            safety_checker=None,
            torch_dtype=torch.float16 if device == "cuda" else torch.float32
        )
        pipe.scheduler = UniPCMultistepScheduler.from_config(pipe.scheduler.config)
        pipe = pipe.to(device)
        _models[style] = {'pipe': pipe, 'detector': canny}
        print(f"✅ Ghibli model loaded!")
        
    # 5. Comic Model (AnimeGAN)
    elif style == 'comic':
        print(f"📥 Loading Comic model... (first time only)")
        model = torch.hub.load(
            "bryandlee/animegan2-pytorch:main",
            "generator",
            pretrained="face_paint_512_v2",
            device=device,
            trust_repo=True
        )
        model.eval()
        face2paint = torch.hub.load(
            'bryandlee/animegan2-pytorch:main',
            'face2paint',
            size=512,
            device=device
        )
        _models[style] = {'model': model, 'face2paint': face2paint}
        print(f"✅ Comic model loaded!")
    
    return _models[style]


def process_3d(image_path, output_path):
    """3D Disney/Pixar style (requires PyTorch)"""
    if not TORCH_AVAILABLE:
        raise ImportError("PyTorch not installed. Cannot process 3D style.")
    
    models = get_model('3d')
    pipe = models['pipe']
    midas = models['detector']
    
    img = Image.open(image_path).convert("RGB").resize((512, 512))
    depth_map = midas(img)
    
    prompt = (
        "3D animated film style portrait, Disney Pixar look, soft stylized shading, "
        "large expressive eyes, smooth skin, cinematic rim light, warm lighting, "
        "Pixar character style, high detail, soft background blur"
    )
    negative_prompt = "ugly, deformed, realistic, text, watermark, extra limbs"
    
    generator = torch.Generator(device=device).manual_seed(42)
    result = pipe(
        prompt=prompt,
        negative_prompt=negative_prompt,
        image=img,
        control_image=depth_map,
        num_inference_steps=30,
        guidance_scale=8.0,
        controlnet_conditioning_scale=1.0,
        strength=0.6,
        generator=generator
    ).images[0]
    
    result.save(output_path)
    return output_path


def process_2d(image_path, output_path):
    """2D anime style (RunwayML Model)"""
    if not TORCH_AVAILABLE:
        raise ImportError("PyTorch not installed. Cannot process 2D style.")
    
    models = get_model('2d')
    pipe = models['pipe']
    canny = models['detector']
    
    img = Image.open(image_path).convert("RGB").resize((512, 512))
    control_image = canny(img)
    
    prompt = (
        "anime illustration, 2D art style, cel shading, clean lines, vibrant colors, "
        "sharp outlines, smooth flat shading, digital art, masterpiece"
    )
    negative_prompt = "realistic, 3d, photo, texture, text, watermark, blurry"
    
    generator = torch.Generator(device=device).manual_seed(42)
    result = pipe(
        prompt=prompt,
        negative_prompt=negative_prompt,
        image=img,
        control_image=control_image,
        num_inference_steps=25,
        guidance_scale=10.0,
        controlnet_conditioning_scale=1.0,
        strength=0.55,
        generator=generator
    ).images[0]
    
    result.save(output_path)
    return output_path


def process_anime(image_path, output_path):
    """ReV Animated style (High Quality Anime)"""
    if not TORCH_AVAILABLE:
        raise ImportError("PyTorch not installed. Cannot process Anime style.")
    
    models = get_model('anime')
    pipe = models['pipe']
    canny = models['detector']
    
    img = Image.open(image_path).convert("RGB").resize((512, 512))
    
    # Generate edge map using Canny
    control_image = canny(img, low_threshold=50, high_threshold=150)
    
    prompt = "anime style, cel shading, vibrant colors, anime character illustration"
    negative_prompt = "photograph, realistic, different clothes, different face, ugly, deformed, blurry, low quality"
    
    # Using the specific parameters for ReV Animated
    generator = torch.Generator(device=device).manual_seed(42)
    result = pipe(
        prompt=prompt,
        negative_prompt=negative_prompt,
        image=img,
        control_image=control_image,
        strength=0.55,
        guidance_scale=7.0,
        controlnet_conditioning_scale=0.8,
        num_inference_steps=40,
        generator=generator
    ).images[0]
    
    result.save(output_path)
    return output_path


def process_ghibli(image_path, output_path):
    """Studio Ghibli style (Specific Ghibli Model)"""
    if not TORCH_AVAILABLE:
        raise ImportError("PyTorch not installed. Cannot process Ghibli style.")
    
    models = get_model('ghibli')
    pipe = models['pipe']
    canny = models['detector']
    
    img = Image.open(image_path).convert("RGB").resize((512, 512))
    control_image = canny(img)
    
    prompt = (
        "studio ghibli style, hand-painted animation, vibrant colors, "
        "soft lighting, detailed backgrounds, whimsical atmosphere, masterpiece"
    )
    negative_prompt = "realistic, 3d, photo, texture, text, watermark, blurry"
    
    generator = torch.Generator(device=device).manual_seed(42)
    result = pipe(
        prompt=prompt,
        negative_prompt=negative_prompt,
        image=img,
        control_image=control_image,
        num_inference_steps=30,
        guidance_scale=9.5,
        controlnet_conditioning_scale=1.0,
        strength=0.6,
        generator=generator
    ).images[0]
    
    result.save(output_path)
    return output_path


def process_comic(image_path, output_path):
    """Comic/cartoon style (requires PyTorch)"""
    if not TORCH_AVAILABLE:
        raise ImportError("PyTorch not installed. Cannot process Comic style.")
    
    models = get_model('comic')
    model = models['model']
    face2paint = models['face2paint']
    
    img = Image.open(image_path).convert("RGB")
    result = face2paint(model, img)
    result.save(output_path)
    return output_path


def process_pencil(image_path, output_path):
    """Pencil sketch (OpenCV - works without PyTorch)"""
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Cannot read image: {image_path}")
    
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    inv_gray = 255 - gray
    blur = cv2.GaussianBlur(inv_gray, (21, 21), 0)
    inv_blur = 255 - blur
    sketch = cv2.divide(gray, inv_blur, scale=256.0)
    cv2.imwrite(output_path, sketch)
    return output_path


def process_painting(image_path, output_path):
    """Oil painting style (OpenCV - works without PyTorch)"""
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Cannot read image: {image_path}")
    
    img = cv2.resize(img, (512, 512))
    
    # Apply stylization
    stylized = cv2.stylization(img, sigma_s=60, sigma_r=0.6)
    
    # Enhance colors
    hsv = cv2.cvtColor(stylized, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[:, :, 1] = hsv[:, :, 1] * 1.3
    hsv[:, :, 1] = np.clip(hsv[:, :, 1], 0, 255)
    result = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    
    cv2.imwrite(output_path, result)
    return output_path