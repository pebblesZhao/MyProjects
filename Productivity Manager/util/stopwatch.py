import time



'''
StopWatch() considerations:
Start() will also resume if paused.
Start() will not reset the timer
'''




class StopWatch:
    def __init__(self):
        self.start_time = 0.0
        self.curr_time = 0.0
        self.elapsed_time = 0.0
        self.running = False

    def get_start_time(self) -> float:
        return self.start_time
    def get_current_time(self) -> float:
        return self.curr_time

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

    def is_running(self):
        return self.running

