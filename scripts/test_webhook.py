"""Test script to simulate Twilio webhook locally."""
import requests

# Local server URL
WEBHOOK_URL = "http://localhost:5000/webhook/whatsapp"

# Test message data
test_message = {
    'From': 'whatsapp:+923001234567',
    'Body': 'Hello, I need help with password reset',
    'MessageSid': 'SM1234567890',
    'To': 'whatsapp:+14155238886',
    'ProfileName': 'Test User'
}


def test_webhook():
    """Send test webhook request."""
    print("Sending test webhook request...")
    print(f"URL: {WEBHOOK_URL}")
    print(f"Data: {test_message}")
    print("-" * 50)
    
    try:
        response = requests.post(WEBHOOK_URL, data=test_message)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            print("\n✓ Webhook test successful!")
        else:
            print("\n✗ Webhook test failed!")
            
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")


if __name__ == '__main__':
    print("=" * 50)
    print("WhatsApp Webhook Test Script")
    print("=" * 50)
    print("\nMake sure the development server is running:")
    print("  python run.py")
    print("\nThen run this script to test the webhook.\n")
    print("=" * 50)
    print()
    
    test_webhook()
