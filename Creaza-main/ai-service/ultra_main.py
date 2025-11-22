from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import io
import base64
from PIL import Image
import torch
import gc
import os
import random

# Set environment variables for maximum performance
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "max_split_size_mb:1024"
os.environ["CUDA_VISIBLE_DEVICES"] = "0"

try:
    from diffusers import StableDiffusionPipeline, DPMSolverMultistepScheduler, EulerAncestralDiscreteScheduler
    DIFFUSERS_AVAILABLE = True
except ImportError:
    DIFFUSERS_AVAILABLE = False

app = FastAPI(title="Ultra High Quality AI Service", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

pipeline = None

class TextToImageRequest(BaseModel):
    prompt: str
    width: int = 1024
    height: int = 1024
    num_inference_steps: int = 50
    guidance_scale: float = 15.0
    seed: int = -1

@app.get("/")
async def root():
    return {"message": "Ultra High Quality AI Service", "status": "running"}

@app.post("/text-to-image")
async def text_to_image(request: TextToImageRequest):
    global pipeline
    
    if not DIFFUSERS_AVAILABLE:
        raise HTTPException(status_code=500, detail="Diffusers not available")
    
    if not torch.cuda.is_available():
        raise HTTPException(status_code=500, detail="CUDA not available")
    
    try:
        if pipeline is None:
            print("Loading ultra high-quality Stable Diffusion model...")
            
            # Use the best available model
            model_id = "stabilityai/stable-diffusion-2-1"
            
            pipeline = StableDiffusionPipeline.from_pretrained(
                model_id,
                torch_dtype=torch.float16,
                safety_checker=None,
                requires_safety_checker=False,
                use_safetensors=True,
                variant="fp16"
            )
            
            # Use high-quality scheduler
            pipeline.scheduler = EulerAncestralDiscreteScheduler.from_config(pipeline.scheduler.config)
            
            # GPU optimizations
            pipeline = pipeline.to("cuda")
            pipeline.enable_attention_slicing(1)
            
            # Enable all memory optimizations
            try:
                pipeline.enable_vae_slicing()
                pipeline.enable_vae_tiling()
            except:
                pass
            
            print("Ultra high-quality model loaded successfully")
        
        # Clear cache before generation
        torch.cuda.empty_cache()
        gc.collect()
        
        print(f"Generating ultra high-quality image: {request.prompt}")
        
        # Ultra high quality generation settings
        enhanced_prompt = f"{request.prompt}, masterpiece, best quality, highly detailed, sharp focus, professional photography, 8k uhd, ultra high resolution, photorealistic, award winning, cinematic lighting, perfect composition"
        
        negative_prompt = "blurry, low quality, distorted, ugly, bad anatomy, worst quality, low resolution, pixelated, artifacts, jpeg artifacts, watermark, signature, text, logo, deformed, mutated, extra limbs, missing limbs, bad proportions, cropped, out of frame"
        
        # Handle seed
        seed = request.seed if request.seed != -1 else random.randint(0, 2**32-1)
        generator = torch.Generator(device="cuda").manual_seed(seed)
        
        with torch.no_grad():
            with torch.autocast("cuda"):
                result = pipeline(
                    prompt=enhanced_prompt,
                    negative_prompt=negative_prompt,
                    width=request.width,
                    height=request.height,
                    num_inference_steps=request.num_inference_steps,
                    guidance_scale=request.guidance_scale,
                    generator=generator,
                    eta=0.0
                )
        
        # Clear cache after generation
        torch.cuda.empty_cache()
        
        image = result.images[0]
        
        # Save with maximum quality
        buffer = io.BytesIO()
        image.save(buffer, format="PNG", optimize=False, compress_level=0)
        img_str = base64.b64encode(buffer.getvalue()).decode()
        
        return {
            "success": True,
            "image": f"data:image/png;base64,{img_str}",
            "prompt": request.prompt,
            "enhanced_prompt": enhanced_prompt,
            "seed": seed,
            "width": request.width,
            "height": request.height,
            "steps": request.num_inference_steps,
            "guidance": request.guidance_scale,
            "message": "Ultra high-quality image generated successfully"
        }
        
    except Exception as e:
        torch.cuda.empty_cache()
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")

@app.get("/gpu-status")
async def gpu_status():
    if torch.cuda.is_available():
        gpu_name = torch.cuda.get_device_name(0)
        memory_allocated = torch.cuda.memory_allocated(0) / 1024**3
        memory_reserved = torch.cuda.memory_reserved(0) / 1024**3
        memory_total = torch.cuda.get_device_properties(0).total_memory / 1024**3
        return {
            "gpu_available": True,
            "gpu_name": gpu_name,
            "memory_allocated_gb": round(memory_allocated, 2),
            "memory_reserved_gb": round(memory_reserved, 2),
            "memory_total_gb": round(memory_total, 2),
            "memory_free_gb": round(memory_total - memory_reserved, 2)
        }
    return {"gpu_available": False}

@app.post("/clear-cache")
async def clear_cache():
    torch.cuda.empty_cache()
    gc.collect()
    return {"message": "GPU cache cleared successfully"}

if __name__ == "__main__":
    print("Starting Ultra High Quality AI Service...")
    print("Features enabled:")
    print("  - Ultra high resolution (up to 1024x1024)")
    print("  - Maximum quality settings")
    print("  - Advanced prompt enhancement")
    print("  - Comprehensive negative prompts")
    print("  - Seed control for reproducibility")
    print("  - Memory optimization")
    print("  - No safety restrictions")
    print("Running on http://localhost:8002")
    
    uvicorn.run(app, host="0.0.0.0", port=8002)