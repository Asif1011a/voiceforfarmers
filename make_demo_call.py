"""
Make Twilio call YOU for demo (uses trial credit)
"""
from twilio.rest import Client
import os

# Your Twilio credentials (get from environment or input)
import os
account_sid = os.getenv('TWILIO_ACCOUNT_SID', input('Enter your Twilio Account SID: ').strip())
auth_token = input('Enter your Twilio Auth Token: ').strip()
twilio_number = os.getenv('TWILIO_PHONE_NUMBER', input('Enter your Twilio phone number: ').strip())
ngrok_url = os.getenv('NGROK_URL', input('Enter your ngrok URL (e.g., https://abc123.ngrok-free.dev): ').strip())

# Your verified phone number
to_number = input('Enter your verified phone number (e.g., +919876543210): ').strip()

print("\n🔄 Initiating call...")

client = Client(account_sid, auth_token)

# Make call
try:
    call = client.calls.create(
        to=to_number,  # Your verified Indian number
        from_=twilio_number,  # Your Twilio number
        url=f'{ngrok_url}/incoming_call'
    )
    
    print(f"\n✅ Call initiated! SID: {call.sid}")
    print("📞 Your phone will ring in 5-10 seconds...")
    print("\nDemo Flow:")
    print("1. Answer the call")
    print("2. Press 2 for Hindi (or 1 for Tamil, 3 for English)")
    print("3. Speak your question after beep")
    print("4. Wait for AI answer")
    print("5. Press 1 to ask another, or 2 to end")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    print("\nMake sure:")
    print("- Auth token is correct")
    print("- Phone number is verified in Twilio")
    print("- Phone number format: +919876543210")
