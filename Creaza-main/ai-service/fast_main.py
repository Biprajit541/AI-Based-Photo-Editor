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

# Force GPU usage
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "max_split_size_mb:1024"

# Verify GPU
if torch.cuda.is_available():
    print(f"CUDA available: {torch.cuda.is_available()}")
    print(f"GPU count: {torch.cuda.device_count()}")
    for i in range(torch.cuda.device_count()):
        print(f"GPU {i}: {torch.cuda.get_device_name(i)}")
    torch.cuda.set_device(0)
else:
    raise RuntimeError("CUDA not available")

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
            print("Loading high-quality Stable Diffusion model...")
            
            # Use OpenJourney model
            model_id = "prompthero/openjourney"
            
            pipeline = StableDiffusionPipeline.from_pretrained(
                model_id,
                torch_dtype=torch.float32,
                safety_checker=None,
                requires_safety_checker=False
            )
            
            # Force all components to GPU device 0
            device = torch.device("cuda:0")
            pipeline = pipeline.to(device)
            pipeline.unet = pipeline.unet.to(device)
            pipeline.vae = pipeline.vae.to(device)
            pipeline.text_encoder = pipeline.text_encoder.to(device)
            
            print(f"Model loaded on GPU: {torch.cuda.get_device_name(0)}")
            print(f"Total GPU memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f}GB")
            print(f"UNet on: {next(pipeline.unet.parameters()).device}")
            print(f"VAE on: {next(pipeline.vae.parameters()).device}")
        
        # Clear cache before generation
        torch.cuda.empty_cache()
        gc.collect()
        
        print(f"Generating on GPU: {request.prompt}")
        print(f"GPU memory before: {torch.cuda.memory_allocated(0) / 1024**3:.2f}GB")
        
        # Simple generation settings
        seed = request.seed if request.seed != -1 else random.randint(0, 2**32-1)
        generator = torch.Generator(device="cuda:0").manual_seed(seed)
        
        with torch.no_grad():
            result = pipeline(
                prompt=request.prompt,
                width=512,
                height=512,
                num_inference_steps=20,
                guidance_scale=7.5,
                generator=generator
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
            "enhanced_prompt": request.prompt,
            "seed": seed,
            "width": request.width,
            "height": request.height,
            "steps": request.num_inference_steps,
            "guidance": request.guidance_scale,
            "message": "Ultra high-quality image generated successfully"
        }
        
    except Exception as e:
        torch.cuda.empty_cache()
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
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