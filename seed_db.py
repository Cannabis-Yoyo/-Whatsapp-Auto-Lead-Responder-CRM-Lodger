"""
Seed Database - Run from CRM_Logger root directory
Usage: python seed_db.py
"""
from app import create_app
from app.repositories import TemplateRepository

# Default templates
DEFAULT_TEMPLATES = [
    {
        'name': 'Greeting',
        'keywords': ['hello', 'hi', 'hey', 'good morning', 'good afternoon', 'good evening'],
        'response': 'Hi! Thanks for contacting Tech Support. How can I help you today?',
        'priority': 100
    },
    {
        'name': 'Password Reset',
        'keywords': ['reset password', 'forgot password', 'locked out', 'can\'t login', 'cannot login'],
        'response': 'I can help with that! Please share your email address and I\'ll create a reset ticket for you.',
        'priority': 90
    },
    {
        'name': 'System Down',
        'keywords': ['server down', 'can\'t access', 'not working', 'system down', 'offline'],
        'response': 'Sorry to hear that! What system are you unable to access?',
        'priority': 80
    },
    {
        'name': 'Pricing',
        'keywords': ['price', 'cost', 'how much', 'pricing', 'quote'],
        'response': 'For pricing info, please contact sales@company.com or call 1-800-XXX-XXXX.',
        'priority': 70
    },
    {
        'name': 'Hours',
        'keywords': ['hours', 'open', 'available', 'timing', 'schedule'],
        'response': 'Our support is available 24/7. You can always reach us here!',
        'priority': 60
    },
    {
        'name': 'Thank You',
        'keywords': ['thank you', 'thanks', 'appreciate'],
        'response': 'You\'re welcome! Feel free to reach out if you need anything else.',
        'priority': 50
    }
]

if __name__ == '__main__':
    print("=" * 60)
    print("DATABASE SEEDING SCRIPT")
    print("=" * 60)
    
    app = create_app()
    
    with app.app_context():
        template_repo = TemplateRepository()
        
        print("\nSeeding response templates...")
        print("-" * 60)
        
        for template_data in DEFAULT_TEMPLATES:
            existing = template_repo.get_by_name(template_data['name'])
            
            if existing:
                print(f"✓ Template '{template_data['name']}' already exists (Use count: {existing.use_count})")
            else:
                template_repo.create_template(
                    name=template_data['name'],
                    keywords=template_data['keywords'],
                    response_text=template_data['response'],
                    priority=template_data['priority']
                )
                print(f"✓ Created template: {template_data['name']}")
        
        print("-" * 60)
        print(f"\n✅ Seeding complete! Total templates: {len(template_repo.get_all())}")
        print("=" * 60)