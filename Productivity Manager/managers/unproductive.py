


from util.stopwatch import StopWatch
from managers.modes import activity_productivity
from util.gui import warn, lock

#==========================
# CONFIGURATION
#==========================
WARNING_TIME = 20 # 1 hour
LOCK_TIME = WARNING_TIME + 10 


class UnproductivityManager:

    def __init__(self):
        self.unproductive_timer = StopWatch()
        self.delay_timer = StopWatch()

        self.is_warned = False
        self.is_locked = False

        self.is_tracking = False
        self.is_paused = False

    def is_productive(self, new_mode):
        return activity_productivity[new_mode]

    def check_commitment(self):
        # currently in productive session
        if not self.is_paused: 
            return

        # unproductive session
        if self.delay_timer.get_time_elapsed() >= 600:
            self.unproductive_timer.reset()
            self.delay_timer.reset()

            self.is_warned = False
            self.is_locked = False

            self.is_tracking = False
            self.is_paused = False

    def too_unproductive(self):
        duration = self.unproductive_timer.get_time_elapsed()

        if duration >= LOCK_TIME:
            if not self.is_locked:
                self.soft_lock()
                self.is_locked = True

                # Start a new tracking period
                self.unproductive_timer.reset()
                self.unproductive_timer.start()

        elif duration >= WARNING_TIME:
            if not self.is_warned:
                self.flash_warning()
                self.is_warned = True

    def flash_warning(self):
        print("Unproductive time exceeded 1 hour.")
        warn()

    def soft_lock(self):
        print("Restriction triggered.")
        lock()

    def update(self, new_mode):

        if new_mode is None:
            return

        # productive session
        if self.is_productive(new_mode):
            if self.is_tracking and not self.is_paused:
                self.unproductive_timer.pause()
                self.delay_timer.reset()
                self.delay_timer.start()

                self.is_paused = True
        # unproductive session
        else:
            # not tracking
            if not self.is_tracking:
                # start tracking
                self.unproductive_timer.reset()
                self.unproductive_timer.start()

                self.is_tracking = True
            
            elif self.is_paused:

                self.unproductive_timer.start()
                self.delay_timer.reset()

                self.is_paused = False
            print(f"Unproductive Duration: {self.unproductive_timer.get_time_elapsed()}")
            self.too_unproductive()

    