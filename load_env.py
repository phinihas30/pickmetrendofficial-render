import os
import sys
from dotenv import load_dotenv

def load_env_file(env_file='.env.local'):
    """Load environment variables from the specified .env file."""
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), env_file)
    if os.path.exists(env_path):
        load_dotenv(env_path)
        print(f"Loaded environment variables from {env_path}")
    else:
        print(f"Warning: {env_path} not found")

if __name__ == "__main__":
    env_file = sys.argv[1] if len(sys.argv) > 1 else '.env.local'
    load_env_file(env_file)
