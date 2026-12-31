import time

'''
StopWatch() considerations:
Start() will also resume if paused.
Start() will not reset the timer
'''




class StopWatch:
    def __init__(self):
        self.start_time = 0.0 # does not change 
        self.curr_time = 0.0 # should be updated every function
        self.elapsed_time = 0.0 # should be updated every function
        self.running = False # pause --> False

    def get_start_time(self) -> float:
        return self.start_time
    
    def get_current_time(self) -> float:
        self.curr_time = time.time()
        self.elapsed_time = self.curr_time - self.start_time
        return self.curr_time

    def start(self):
        if not self.running:
            now = time.time() # save this because the clock counts in miliseconds
            self.start_time = now
            self.curr_time = now
            self.running = True

    def pause(self): # 
        if self.running:
            now = time.time()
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
            now = time.time()
            return self.elapsed_time + (now - self.start_time) # when running, 
        return self.elapsed_time 

    def is_running(self):
        return self.running

    def __str__(self):
        now = self.get_current_time()
        duration = self.get_time_elapsed()
        s = f"""
================
STOPWATCH STATUS
================
Start time  : {self.start_time}
Current Time: {self.get_current_time()}
Duration    : {self.get_time_elapsed()}
Is Paused   : {self.is_running()}
"""
        return s







if __name__ == "__main__":
    s = StopWatch()

    s.start()
    print(s)
    time.sleep(5)

    s.pause()
    print(s)
    time.sleep(5)

    s.start()
    time.sleep(5)
    print(s)
    
