"""
Telegram → AI Reimagine → Facebook Auto Poster
Public Telegram Channel se image lo, AI se reimagine karo, FB par post karo
"""

import os
import re
import random
import requests
import feedparser
import json
import time
from datetime import datetime
from io import BytesIO
from PIL import Image
import base64

# ─────────────────────────────────────────
# CONFIGURATION - GitHub Secrets se aayega
# ─────────────────────────────────────────
TELEGRAM_CHANNEL = os.environ.get("TELEGRAM_CHANNEL", "@your_channel_username")
HF_API_KEY        = os.environ.get("HF_API_KEY", "")           # HuggingFace API
REPLICATE_API_KEY = os.environ.get("REPLICATE_API_KEY", "")    # Replicate API (backup)
FB_PAGE_ID        = os.environ.get("FB_PAGE_ID", "")           # Facebook Page ID
FB_ACCESS_TOKEN   = os.environ.get("FB_ACCESS_TOKEN", "")      # Facebook Access Token
REIMAGINE_PROMPT  = os.environ.get("REIMAGINE_PROMPT",
    "high quality, photorealistic, detailed, sharp, vibrant colors, professional photography")
LAST_POST_FILE    = "last_post_id.json"


# ─────────────────────────────────────────
# STEP 1: Telegram se latest posts fetch karo
# ─────────────────────────────────────────
def get_telegram_posts():
    """Public Telegram channel se RSS ke zariye posts lo"""
    channel = TELEGRAM_CHANNEL.lstrip("@")
    
    # Method 1: rsshub.app (free RSS for telegram)
    rss_urls = [
        f"https://rsshub.app/telegram/channel/{channel}",
        f"https://rss.app/feeds/telegram/{channel}.xml",  # backup
    ]
    
    posts = []
    
    for rss_url in rss_urls:
        try:
            feed = feedparser.parse(rss_url)
            if feed.entries:
                print(f"✅ RSS se {len(feed.entries)} posts mile: {rss_url}")
                for entry in feed.entries[:5]:  # sirf last 5
                    post = {
                        "id": entry.get("id", entry.get("link", "")),
                        "title": entry.get("title", ""),
                        "summary": entry.get("summary", ""),
                        "images": [],
                        "caption": "",
                    }
                    
                    # Image extract karo
                    content = entry.get("content", [{}])[0].get("value", "") or entry.get("summary", "")
                    img_tags = re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', content)
                    post["images"] = img_tags
                    
                    # Caption clean karo (links hatao, sirf text rakho)
                    raw_text = re.sub(r'<[^>]+>', '', content)  # HTML tags hatao
                    raw_text = re.sub(r'http\S+|www\S+', '', raw_text)  # Links hatao
                    raw_text = re.sub(r'@\w+', '', raw_text)  # Mentions hatao
                    raw_text = re.sub(r'#\w+\s*', '', raw_text)  # Hashtags hatao (optional rakhna)
                    raw_text = re.sub(r'\s+', ' ', raw_text).strip()  # Extra spaces hatao
                    post["caption"] = raw_text[:500]  # Max 500 chars
                    
                    if post["images"]:  # Sirf wo posts jo images hon
                        posts.append(post)
                break
        except Exception as e:
            print(f"⚠️ RSS error {rss_url}: {e}")
            continue
    
    return posts


# ─────────────────────────────────────────
# STEP 2: Last posted ID check karo
# ─────────────────────────────────────────
def get_last_post_id():
    try:
        if os.path.exists(LAST_POST_FILE):
            with open(LAST_POST_FILE, "r") as f:
                return json.load(f).get("last_id", "")
    except:
        pass
    return ""

def save_last_post_id(post_id):
    with open(LAST_POST_FILE, "w") as f:
        json.dump({"last_id": post_id, "time": str(datetime.now())}, f)


# ─────────────────────────────────────────
# STEP 3: Image download karo
# ─────────────────────────────────────────
def download_image(url):
    """Image URL se download karo"""
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        resp = requests.get(url, headers=headers, timeout=15)
        if resp.status_code == 200:
            img = Image.open(BytesIO(resp.content)).convert("RGB")
            print(f"✅ Image downloaded: {img.size}")
            return img
    except Exception as e:
        print(f"❌ Image download error: {e}")
    return None


# ─────────────────────────────────────────
# STEP 4: AI se Image Reimagine karo
# ─────────────────────────────────────────
def image_to_base64(img: Image.Image) -> str:
    """PIL Image ko base64 string mein convert karo"""
    buffer = BytesIO()
    img.save(buffer, format="JPEG", quality=90)
    return base64.b64encode(buffer.getvalue()).decode("utf-8")

def reimagine_with_huggingface(img: Image.Image, prompt: str) -> Image.Image | None:
    """HuggingFace Stable Diffusion img2img - BILKUL FREE"""
    try:
        # Resize input (SD requirement)
        img_resized = img.resize((768, 768), Image.LANCZOS)
        img_b64 = image_to_base64(img_resized)
        
        API_URL = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-refiner-1.0"
        headers = {"Authorization": f"Bearer {HF_API_KEY}"}
        
        payload = {
            "inputs": prompt,
            "image": img_b64,
            "parameters": {
                "strength": 0.6,           # 0.4-0.7 = original jaise rahe lekin reimagined
                "num_inference_steps": 30,
                "guidance_scale": 7.5,
            }
        }
        
        response = requests.post(API_URL, headers=headers, json=payload, timeout=120)
        
        if response.status_code == 200:
            result_img = Image.open(BytesIO(response.content)).convert("RGB")
            print("✅ HuggingFace reimagine successful!")
            return result_img
        elif response.status_code == 503:
            print("⏳ HuggingFace model loading, 30s wait...")
            time.sleep(30)
            return reimagine_with_huggingface(img, prompt)  # retry
        else:
            print(f"❌ HF Error {response.status_code}: {response.text[:200]}")
    except Exception as e:
        print(f"❌ HuggingFace error: {e}")
    return None

def reimagine_with_replicate(img: Image.Image, prompt: str) -> Image.Image | None:
    """Replicate API - Flux model (Backup option)"""
    if not REPLICATE_API_KEY:
        return None
    try:
        import replicate
        
        buffer = BytesIO()
        img.save(buffer, format="JPEG")
        buffer.seek(0)
        
        output = replicate.run(
            "black-forest-labs/flux-dev",
            input={
                "image": buffer,
                "prompt": prompt,
                "strength": 0.6,
                "num_outputs": 1,
            }
        )
        
        if output:
            img_url = output[0] if isinstance(output, list) else str(output)
            resp = requests.get(img_url, timeout=30)
            result_img = Image.open(BytesIO(resp.content)).convert("RGB")
            print("✅ Replicate reimagine successful!")
            return result_img
    except Exception as e:
        print(f"❌ Replicate error: {e}")
    return None

def reimagine_image(img: Image.Image) -> Image.Image:
    """
    Multiple AI APIs try karo - jo pehle kaam kare use karo
    Priority: HuggingFace → Replicate → Original (fallback)
    """
    prompt = REIMAGINE_PROMPT
    
    print("🎨 AI reimagine start...")
    
    # Try 1: HuggingFace (Free)
    if HF_API_KEY:
        result = reimagine_with_huggingface(img, prompt)
        if result:
            return result
    
    # Try 2: Replicate (Backup)
    if REPLICATE_API_KEY:
        result = reimagine_with_replicate(img, prompt)
        if result:
            return result
    
    # Fallback: Original image use karo (better than nothing)
    print("⚠️ AI reimagine fail, original image use ho rahi hai")
    return img


# ─────────────────────────────────────────
# STEP 5: Facebook par post karo
# ─────────────────────────────────────────
def post_to_facebook(img: Image.Image, caption: str) -> bool:
    """Facebook Page par image + caption post karo"""
    try:
        # Image ko bytes mein convert karo
        buffer = BytesIO()
        img.save(buffer, format="JPEG", quality=92)
        buffer.seek(0)
        
        # FB Graph API - Photo upload
        url = f"https://graph.facebook.com/v19.0/{FB_PAGE_ID}/photos"
        
        files = {"source": ("image.jpg", buffer, "image/jpeg")}
        data = {
            "message": caption,
            "access_token": FB_ACCESS_TOKEN,
        }
        
        response = requests.post(url, files=files, data=data, timeout=30)
        result = response.json()
        
        if "id" in result:
            print(f"✅ Facebook post successful! Post ID: {result['id']}")
            return True
        else:
            print(f"❌ Facebook error: {result}")
            return False
            
    except Exception as e:
        print(f"❌ Facebook post error: {e}")
        return False


# ─────────────────────────────────────────
# MAIN FUNCTION
# ─────────────────────────────────────────
def main():
    print(f"\n{'='*50}")
    print(f"🤖 Bot Start: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*50}")
    
    # Validate credentials
    if not FB_PAGE_ID or not FB_ACCESS_TOKEN:
        print("❌ Facebook credentials missing! Secrets check karo.")
        return
    
    # Step 1: Telegram posts fetch karo
    print(f"\n📱 Telegram channel: {TELEGRAM_CHANNEL}")
    posts = get_telegram_posts()
    
    if not posts:
        print("📭 Koi naya post nahi mila.")
        return
    
    # Step 2: Last posted ID check karo
    last_id = get_last_post_id()
    print(f"📌 Last posted ID: {last_id[:50] if last_id else 'None'}")
    
    # Sirf naye posts filter karo
    new_posts = []
    for post in posts:
        if post["id"] != last_id:
            new_posts.append(post)
        else:
            break  # Yahan tak naye the, aage purane hain
    
    if not new_posts:
        print("✅ Sab posts already post ho chuke hain.")
        return
    
    # Sirf 1 post karo is run mein (scheduling se multiple runs honge din mein)
    post = new_posts[0]
    print(f"\n📝 Processing post: {post['id'][:60]}...")
    print(f"📸 Images found: {len(post['images'])}")
    print(f"💬 Caption preview: {post['caption'][:100]}...")
    
    if not post["images"]:
        print("⚠️ Is post mein koi image nahi, skip kar raha hoon.")
        save_last_post_id(post["id"])
        return
    
    # Step 3: Image download karo
    img = download_image(post["images"][0])
    if not img:
        print("❌ Image download fail, skip.")
        return
    
    # Step 4: AI Reimagine
    reimagined = reimagine_image(img)
    
    # Step 5: Caption prepare karo
    caption = post["caption"]
    if not caption:
        caption = "✨ New Post"
    
    # Step 6: Facebook par post karo
    print(f"\n📤 Facebook par post kar raha hoon...")
    success = post_to_facebook(reimagined, caption)
    
    if success:
        save_last_post_id(post["id"])
        print(f"\n🎉 SUCCESS! Post ho gaya Facebook par!")
    else:
        print(f"\n❌ Post fail ho gaya.")

if __name__ == "__main__":
    main()
