import json
import os

PROFILE_FILE = "profiles.json"

def load_profiles():
    """
    Load all user profiles from the JSON file.
    Handles missing or empty files gracefully by returning an empty dictionary.
    """
    if not os.path.exists(PROFILE_FILE) or os.path.getsize(PROFILE_FILE) == 0:
        return {}  # Return empty dictionary if file is missing or empty

    with open(PROFILE_FILE, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}  # Return empty dictionary if JSON is malformed

def save_profile(username, profile):
    """
    Save or update a user's profile in the profiles.json file.
    """
    profiles = load_profiles()
    profiles[username] = profile

    with open(PROFILE_FILE, "w") as f:
        json.dump(profiles, f, indent=4)

def get_profile(username):
    """
    Retrieve a single user's profile using their username.
    Returns None if the user does not exist.
    """
    profiles = load_profiles()
    return profiles.get(username)
