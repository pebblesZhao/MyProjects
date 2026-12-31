# =========================
# IMPORT
# =========================
from classification.sample import get_curr_class
from managers.session import SessionManager
from util.screenshot import get_screenshot
from database.database import create_db
from util import gui
from time import sleep
from classification.training.collect_training_data import get_training_data

# =========================
# INITIALISE
# =========================

s_manager = SessionManager()
create_db()

# =========================
# CONFIGURATION
# =========================

CAPTURE_INTERVAL = 5


def get_user_input():
    menu = """
--------------------------------Please enter an what you would like to do:
                                    (1) Run Productivity Tracker
                                    (2) Collect Training Data
"""
    print(menu)
    user_input = input()
    return user_input

def run_app():
    while True:
        image = get_screenshot()
        (curr_mode, curr_activity) = get_curr_class(image)
        print(curr_mode, curr_activity)
        s_manager.update(curr_mode,curr_activity) 

        # Process Tkinter events
        gui.root.update()

        # sleep(CAPTURE_INTERVAL)
    
if __name__ == "__main__":
    user_input = get_user_input()
    if user_input == "1":
        run_app()
    elif user_input == "2":
        # get_training_data()
        print("Run in Notebook")
    else: 
        print("Invalid input. Please try again.")