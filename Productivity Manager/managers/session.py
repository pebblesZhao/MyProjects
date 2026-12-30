


from util.stopwatch import StopWatch
import database.database as dtb
from managers.unproductive import UnproductivityManager
from managers.modes import activity_productivity


class SessionManager():
    def __init__(self):
        self.current_mode = None
        self.active_mode = None
        self.pending_mode = None

        self.buffer_timer = StopWatch()
        self.session_timer = StopWatch()
        
        self.unproductive_manager = UnproductivityManager()

    def is_valid_mode(self, new_mode):
        if new_mode in activity_productivity.keys():
            return new_mode
        else:
            return "Unrecognised Mode"

    def insert_session(self):
        # insert last session data in database
        isproductive = activity_productivity[self.active_mode]

        dtb.insert(
            mode= self.active_mode,
            productive=isproductive,
            start_time=self.session_timer.get_start_time(), 
            end_time=self.session_timer.get_current_time(),
            duration=self.session_timer.get_time_elapsed(),
        )

    def start_session(self):
        # start new session 
        self.session_timer.reset()
        self.active_mode = self.pending_mode
        self.session_timer.start()
    
        # cancel pending
        self.pending_mode = None
        
    def start_buffer(self):
        self.buffer_timer.reset()
        self.buffer_timer.start()
        self.pending_mode = self.current_mode

    def end_buffer(self):
        self.buffer_timer.reset()

    def update(self, new_mode):
        print(f"Received new mode: {new_mode}")
        if new_mode is None:
            return 

        self.current_mode = self.is_valid_mode(new_mode)

        # Initial session
        if self.active_mode is None: 
            self.active_mode = self.current_mode
            self.session_timer.start()
            print("Starting a new session")
            # Notify unproductive manager here
            return

        # Current mode matches active mode
        if self.current_mode == self.active_mode:
            if self.pending_mode is not None: 
                self.end_buffer()
                self.pending_mode = None
            # Notify unproductive manager here
            return

        # Current mode matches pending mode
        elif self.current_mode == self.pending_mode:
            if self.buffer_timer.get_time_elapsed() >= 120:
                self.insert_session()
                self.start_session()
                self.end_buffer()
                print(f"New SessionTimer for {self.active_mode} mode Started")

                # Notify unproductive manager here
                return

        # New candidate detected
        else:
            self.start_buffer()
            return

 