# =========================
# IMPORT
# =========================
from classification.sample import get_curr_class
from managers.session import SessionManager
from capture.screenshot import get_screenshot
from database.database import create_db
from util import gui
from time import sleep

# =========================
# INITIALISE
# =========================

s_manager = SessionManager()
create_db()

# =========================
# CONFIGURATION
# =========================

CAPTURE_INTERVAL = 5


def run():
    while True:
        image = get_screenshot()
        mode = get_curr_class(image)

        s_manager.update(mode)

        # Process Tkinter events
        gui.root.update()

        sleep(CAPTURE_INTERVAL)


if __name__ == "__main__":
    run()