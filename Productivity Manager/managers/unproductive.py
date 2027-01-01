

from time import sleep
from util.stopwatch import StopWatch
from classification.modes import mode_productivity
from util.gui import warn, lock

#==========================
# CONFIGURATION
#==========================
TIME_BEFORE_WARN = 20 # 1 hour
WARN_LOCK_DELAY = 20 # minimum pause between warning and lock. for user to get back on task
LOCK_TIME = TIME_BEFORE_WARN + WARN_LOCK_DELAY
DELAY_TIME = 10



class UnproductivityManager:

    def __init__(self):
        self.unproductive_timer = StopWatch()
        self.delay_timer = StopWatch()

        self.is_warned = False


    def is_productive(self, new_mode):
        return mode_productivity[new_mode]

    def flash_warning(self):
        print("Unproductive time exceeded 1 hour.")
        warn()

    def soft_lock(self):
        print("Restriction triggered.")
        lock()

    def too_unproductive(self):
        duration = self.unproductive_timer.get_time_elapsed()

        if duration >= LOCK_TIME:
            if self.is_warned: # at least warn them before 
                self.soft_lock()

                # Start a new tracking period
                self.unproductive_timer.reset()
                self.unproductive_timer.start()

                # reset warn state
                self.is_warned = False

        elif duration >= TIME_BEFORE_WARN:
            if not self.is_warned:
                self.flash_warning()
                self.is_warned = True

    def update(self, new_mode):
        if new_mode is None: 
            return

        # productive session
        if self.is_productive(new_mode):
            # if delay is longer than 10minutes
            if self.delay_timer.get_time_elapsed() >= DELAY_TIME:
                # reset unproductive timer
                # reset delay timer
                self.unproductive_timer.reset()
                self.delay_timer.reset()

            # if delay not longer than 10 minutes
            elif self.delay_timer.get_time_elapsed() < DELAY_TIME:
                # pause unproductive timer
                # start delay timer
                self.unproductive_timer.pause()
                self.delay_timer.start()

        # unproductive session
        else: 
            # start unproductive timer
            # reset delay timer
            self.unproductive_timer.start()
            self.delay_timer.reset()

            # check if too unproductive
            self.too_unproductive()

