import sys
import os

project_home = '/home/yourusername/CRM_Logger'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

from dotenv import load_dotenv
env_path = os.path.join(project_home, '.env')
load_dotenv(env_path)

from app import create_app

application = create_app()