# =========================
# IMPORT
# =========================
from managers.session import SessionManager
from util.screenshot import get_screenshot
from util.window_info import getForegroundWindow
from util import gui
from database.database import create_db
from time import sleep
from GetModeActivity import get_curr_mode_activity

# =========================
# INITIALISE
# =========================

s_manager = SessionManager()
create_db()

# =========================
# CONFIGURATION
# =========================

CAPTURE_INTERVAL = 5


def run_app():
    while True:
        sleep(CAPTURE_INTERVAL)

        image = get_screenshot()
        (windows_title, process_name) = getForegroundWindow()

        temp = get_curr_mode_activity(image,windows_title,process_name)
        print(temp)
        s_manager.update(temp["Mode"],temp["Activity"]) 

        # Process Tkinter events
        gui.root.update()


    
if __name__ == "__main__":
    run_app()
