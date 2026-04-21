# 🤖 Telegram → AI Reimagine → Facebook Auto Poster
## Complete Setup Guide (Urdu/Hindi)

---

## ✅ YEH BOT KYA KARTA HAI?
1. Aapke dost ke PUBLIC Telegram channel se images leta hai
2. AI (HuggingFace) se image ko reimagine karta hai (copyright safe!)
3. Caption se links, mentions, extra cheezain hatata hai
4. Automatically Facebook Page par post karta hai
5. Din mein 10 baar chalta hai - 24/7 GitHub par (FREE!)

---

## 📋 STEP 1: GitHub Account Banao (Free)
1. https://github.com par jao
2. "Sign Up" karo - FREE hai
3. Naya repository banao: "telegram-fb-bot" naam rakh do
4. Yeh saare files upload karo (ya zip upload karo)

---

## 📋 STEP 2: HuggingFace API Key (Free)
1. https://huggingface.co par account banao
2. Profile → Settings → Access Tokens par jao
3. "New Token" banao - "Read" permission kaafi hai
4. Token copy kar lo (hf_xxxxxxxxxxxx)

---

## 📋 STEP 3: Facebook Page Access Token
1. https://developers.facebook.com par jao
2. "My Apps" → "Create App" → "Business" type chunno
3. App banao, phir "Add Product" mein "Facebook Login" add karo
4. Graph API Explorer par jao: https://developers.facebook.com/tools/explorer
5. Apna App select karo
6. Permissions add karo:
   - `pages_manage_posts`
   - `pages_read_engagement`
7. "Generate Access Token" karo
8. Page ID: Aapke Facebook Page ki "About" section mein milega

⚠️ NOTE: Long-lived token ke liye:
```
https://graph.facebook.com/v19.0/oauth/access_token?
grant_type=fb_exchange_token&
client_id={APP_ID}&
client_secret={APP_SECRET}&
fb_exchange_token={SHORT_TOKEN}
```

---

## 📋 STEP 4: GitHub Secrets Set Karo
1. GitHub repository mein jao
2. Settings → Secrets and Variables → Actions
3. "New repository secret" karo - YEH SECRETS ADD KARO:

| Secret Name | Value |
|-------------|-------|
| `TELEGRAM_CHANNEL` | @aapke_dost_ka_channel |
| `HF_API_KEY` | hf_xxxxxxxxxxxxx |
| `FB_PAGE_ID` | 1234567890 |
| `FB_ACCESS_TOKEN` | EAAxxxxxxxxxxxxx |
| `REIMAGINE_PROMPT` | high quality, photorealistic, vibrant, professional |
| `REPLICATE_API_KEY` | r8_xxxxx (optional, backup) |

---

## 📋 STEP 5: Bot Test Karo
1. GitHub repository mein jao
2. "Actions" tab par click karo
3. "Telegram to Facebook Auto Post" workflow dhundho
4. "Run workflow" button dabao
5. Log dekho - success hona chahiye!

---

## ⏰ SCHEDULE (Pakistan Time)
Bot automatically in times par chalta hai:
- 🌅 5:00 AM
- 🌄 7:00 AM  
- ☀️ 9:00 AM
- 🕙 10:30 AM
- 🌞 1:00 PM
- 🕝 2:30 PM
- 🌆 4:00 PM
- 🌇 6:00 PM
- 🌃 7:30 PM
- 🌙 9:00 PM

---

## ❓ PROBLEMS & SOLUTIONS

### Problem: "HuggingFace model loading"
**Solution:** Pehli baar model load hota hai, 30-60 second wait karo. Bot automatic retry karta hai.

### Problem: "No posts found"
**Solution:** TELEGRAM_CHANNEL mein @ sign check karo. Channel public hona chahiye.

### Problem: "Facebook error: OAuthException"
**Solution:** Access token expire ho gaya. Step 3 dobara karo aur naya token generate karo.

### Problem: "Same post baar baar post ho raha hai"
**Solution:** GitHub Actions mein artifacts properly save ho rahe hain ya nahi check karo.

---

## 💡 REIMAGINE PROMPT EXAMPLES
Aap REIMAGINE_PROMPT secret mein yeh likhein jo aapko chahiye:

- **News/General:** `high quality, photorealistic, detailed, sharp, professional`
- **Nature:** `beautiful nature, vibrant colors, 4K, landscape photography`
- **Food:** `food photography, restaurant quality, appetizing, soft lighting`
- **Technology:** `futuristic, clean, modern, tech aesthetic, high resolution`

---

## 💰 COST: BILKUL FREE!
| Service | Cost |
|---------|------|
| GitHub Actions | FREE (2000 min/month) |
| HuggingFace API | FREE |
| RSS Feed | FREE |
| Facebook Graph API | FREE |
| **TOTAL** | **₹0 / $0** |
