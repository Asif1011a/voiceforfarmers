# 📞 Button Phone Integration (Feature Phones)

## Problem
Most farmers use button phones (not smartphones), so they need voice call support.

## FREE Solutions

### Option 1: Twilio Free Trial (Best for Testing)
- **Cost**: $15 free credit (lasts ~500 minutes)
- **After free tier**: ~₹1/minute
- **Setup time**: 10 minutes

### Option 2: Exotel (India-focused)
- **Cost**: Free tier for startups
- **Limitations**: Limited minutes/month
- **Setup time**: 1-2 days (verification needed)

### Option 3: Plivo Free Trial
- **Cost**: $10 free credit
- **After free tier**: Similar to Twilio
- **Setup time**: 15 minutes

---

## Quick Setup (Twilio Free Trial)

### Step 1: Create Twilio Account
1. Go to https://www.twilio.com/try-twilio
2. Sign up (no credit card for trial)
3. Get free phone number
4. Get $15 free credit

### Step 2: Install ngrok (for local testing)
```bash
# Download from https://ngrok.com/download
# Extract and run:
ngrok http 5001
```

This gives you public URL like: `https://abc123.ngrok.io`

### Step 3: Configure Twilio Phone Number
1. Go to Twilio Console → Phone Numbers
2. Click your phone number
3. Under "Voice & Fax":
   - **A CALL COMES IN**: Webhook
   - **URL**: `https://abc123.ngrok.io/incoming_call`
   - **HTTP**: POST
4. Save

### Step 4: Start Services

**Terminal 1** - RAG API:
```bash
python rag_api_server.py
```

**Terminal 2** - IVR Service:
```bash
python ivr_phone_service.py
```

**Terminal 3** - ngrok:
```bash
ngrok http 5001
```

### Step 5: Test Call
1. Call your Twilio number from any phone (button phone works!)
2. Listen to welcome message
3. Press 1 (Tamil), 2 (Hindi), or 3 (English)
4. Speak your question after beep
5. Listen to answer
6. Press 1 for another question or 2 to end

---

## How It Works

```
Farmer calls Twilio number
    ↓
IVR: "Press 1 for Tamil, 2 for Hindi, 3 for English"
    ↓
Farmer presses button (e.g., 2 for Hindi)
    ↓
IVR: "Beep ke baad apna sawal puchiye" (beep)
    ↓
Farmer speaks: "Gehun mein patte peele ho rahe hain"
    ↓
Twilio transcribes speech to text
    ↓
Translate to English → RAG query → Get answer
    ↓
Translate answer to Hindi
    ↓
IVR speaks answer in Hindi
    ↓
"Press 1 for another question, 2 to end"
    ↓
Farmer continues or ends call
```

---

## Cost Breakdown

### Twilio Pricing (after free trial)
- **Incoming call**: $0.0085/minute (~₹0.70/minute)
- **Speech recognition**: $0.02/request (~₹1.65/question)
- **Text-to-Speech**: $0.04/1000 chars (~₹3.30/1000 chars)

**Example**: 5-minute call with 3 questions = ~₹10

### Making it FREE Forever

**Option A**: Apply for Twilio Impact Access
- For nonprofits/social impact projects
- Get discounted/free credits
- Apply: https://www.twilio.org/

**Option B**: Use Exotel Free Tier
- Register as startup
- Get limited free minutes
- India-specific service

**Option C**: Government Partnership
- Partner with local agriculture department
- They can sponsor phone service costs
- Farmers call toll-free number

---

## For Production (Scaling to 1000s of Farmers)

### Recommended: Exotel + Government Partnership

1. **Register with Exotel** (India-based)
   - Better Hindi/Tamil support
   - Cheaper than Twilio for India
   - Local customer support

2. **Get Toll-Free Number** (1800-XXX-XXXX)
   - Farmers call for free
   - You pay incoming call cost
   - ~₹0.50/minute

3. **Partner with Agriculture Department**
   - They fund the service
   - You provide technology
   - Farmers use for free

4. **Deploy on Cloud**
   - Use AWS/GCP free tier
   - Or Railway.app (free)
   - Keep RAG API running 24/7

---

## Alternative: Missed Call System (100% FREE)

If you have ZERO budget, use missed call + SMS:

1. Farmer gives missed call to number
2. System sends SMS with WhatsApp link
3. Farmer uses WhatsApp voice messages
4. Works on button phones with WhatsApp

**Services**:
- Exotel Missed Call API (free)
- SMS gateway (₹0.10/SMS)
- WhatsApp Business API (free)

---

## Testing Without Phone Service

For development, test with web interface:
```bash
# Use existing web UI
python -m http.server 8000
# Open http://localhost:8000
```

---

## Summary

| Solution | Cost | Best For |
|----------|------|----------|
| Twilio Trial | Free ($15 credit) | Testing (1-2 weeks) |
| Exotel Free Tier | Free (limited) | Small pilot (100 farmers) |
| Twilio Impact | Discounted | NGO/nonprofit projects |
| Govt Partnership | Free for farmers | Large scale (1000s) |
| Missed Call + SMS | ~₹0.10/farmer | Zero budget option |

**Recommendation**: Start with Twilio free trial for testing, then apply for Twilio Impact Access or partner with local agriculture department for scaling.
