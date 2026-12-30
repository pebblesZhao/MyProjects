

# =========================
# IMPORT
# =========================
from classification.sample import get_curr_class
from managers.session import SessionManager
from capture.screenshot import get_screenshot


#==========================
# INITIALISE
#==========================

s_manager = SessionManager()


#==========================
# CONFIGURATION
#==========================
CAPTURE_INTERVAL = 5




def run():
    run_state = True
    while run_state is True:
        image = get_screenshot()
        mode = get_curr_class()######################################## to implement
        s_manager.update(mode)
        



if __name__ == "__main__":
    run()



