"""Seed script to populate default response templates."""
from app import create_app
from app.repositories import TemplateRepository

# Default templates from architecture document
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


def seed_templates():
    """Seed database with default templates."""
    app = create_app()
    
    with app.app_context():
        template_repo = TemplateRepository()
        
        print("Seeding response templates...")
        
        for template_data in DEFAULT_TEMPLATES:
            # Check if template already exists
            existing = template_repo.get_by_name(template_data['name'])
            
            if existing:
                print(f"✓ Template '{template_data['name']}' already exists")
            else:
                # Create new template
                template_repo.create_template(
                    name=template_data['name'],
                    keywords=template_data['keywords'],
                    response_text=template_data['response'],
                    priority=template_data['priority']
                )
                print(f"✓ Created template: {template_data['name']}")
        
        print(f"\nSeeding complete! Total templates: {len(template_repo.get_all())}")


if __name__ == '__main__':
    seed_templates()
