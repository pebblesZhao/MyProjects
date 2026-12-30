


from util.stopwatch import StopWatch
from managers.modes import activity_productivity
from util.warn import warn
from util.soft_lock import lock

#==========================
# CONFIGURATION
#==========================
WARNING_TIME = 60*60 # 1 hour
LOCK_TIME = WARNING_TIME + 120 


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
        warn()
        print("Unproductive time exceeded 1 hour.")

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

            self.too_unproductive()

    