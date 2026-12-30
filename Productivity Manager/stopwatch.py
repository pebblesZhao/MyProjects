import time



'''
StopWatch() considerations:
Start() will also resume if paused.
Start() will not reset the timer
'''




class StopWatch:
    '''
Attributes: 
- end_time = 0
- elapsed_time = 0
- running = False

Methods: 
+ start()
+ pause()
+ stop()
+ get_elapsed_time()
+ get_time_elapsed()
+ is_running()
    '''
    def __init__(self):
        self.start_time = 0.0
        self.curr_time = 0.0
        self.elapsed_time = 0.0
        self.running = False

    def start(self):
        if not self.running:
            now = time.perf_counter() # save this because the clock counts in miliseconds
            self.start_time = now
            self.curr_time = now
            self.running = True

    def pause(self):
        if self.running:
            now = time.perf_counter()
            self.elapsed_time += now - self.start_time # save elapsed time to add later
            self.curr_time = now 
            self.running = False

    def reset(self):
        self.pause()
        self.start_time = 0.0
        self.curr_time = 0.0
        self.elapsed_time = 0.0

    def get_time_elapsed(self) -> float:
        if self.running:
            now = time.perf_counter()
            return self.elapsed_time + (now - self.start_time) # when running, 
        return self.elapsed_time 

    def decay(self, seconds: float):
        """Subtract time from accumulated elapsed_time, clamped at 0."""
        seconds = max(0.0, seconds)

        # Fold in active segment first so clamping is accurate
        current = self.get_time_elapsed()
        new_total = max(0.0, current - seconds)
        # if self.running:
        #     now = time.perf_counter()
        #     self.start_time = now
        #     self.curr_time = now
        self.elapsed_time = new_total

    def is_running(self):
        return self.running

