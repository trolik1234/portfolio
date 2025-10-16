mode = ["assistant", "translator", "writer", "accountant"]

user_modes = {}

def set_user_mode(user_id: int, mode: str):
    user_modes[user_id] = mode


def get_user_mode(user_id: int):
    return user_modes[user_id]