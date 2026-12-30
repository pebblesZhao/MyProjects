
import time
import sqlite3

from enum import Enum, auto


# ============================================================
# CONFIGURATION
# ============================================================

POLL_INTERVAL = 5

CLASSIFICATION_BUFFER = 120       # 2 minutes
UNPRODUCTIVE_GRACE_PERIOD = 600   # 10 minutes
RESTRICTED_THRESHOLD = 3600       # 1 hour
RESTRICTION_DURATION = 600        # 10 minutes

DATABASE_NAME = "activity.db"

RESTRICTED_CATEGORIES = {
    "gaming",
    "social_media",
    "reddit",
    "explicit_content"
}


# ============================================================
# ENUMERATIONS
# ============================================================

class ClassificationState(Enum):
    IDLE = auto()
    STABLE = auto()
    PENDING = auto()


class SessionState(Enum):
    IDLE = auto()
    ACTIVE = auto()


class UnproductiveState(Enum):
    INACTIVE = auto()
    TRACKING = auto()
    PAUSED = auto()


class RestrictionState(Enum):
    NORMAL = auto()
    RESTRICTED = auto()


# ============================================================
# STOPWATCH
# ============================================================

class StopWatch:

    def __init__(self):
        self.start_time = None
        self.elapsed_before_pause = 0
        self.running = False

    def start(self):
        """Start or resume without resetting elapsed time."""

        if self.running:
            return

        self.start_time = time.monotonic()
        self.running = True

    def pause(self):
        """Pause while preserving elapsed time."""

        if not self.running:
            return

        self.elapsed_before_pause += (
            time.monotonic() - self.start_time
        )

        self.running = False
        self.start_time = None

    def reset(self):
        """Completely reset the stopwatch."""

        self.start_time = None
        self.elapsed_before_pause = 0
        self.running = False

    def stop(self):
        """Stop and reset."""

        self.reset()

    def get_time_elapsed(self):

        elapsed = self.elapsed_before_pause

        if self.running:
            elapsed += time.monotonic() - self.start_time

        return elapsed

    def is_running(self):
        return self.running


# ============================================================
# CLASSIFICATION MANAGER FSM
# ============================================================

class ClassificationManager:

    def __init__(self):

        self.state = ClassificationState.IDLE

        self.current_class = None
        self.pending_class = None
        self.active_class = None

        self.buffer_timer = StopWatch()

    def update(self, classification):

        self.current_class = classification

        # ----------------------------------------------------
        # Initial classification
        # ----------------------------------------------------

        if self.state == ClassificationState.IDLE:

            if classification != "unknown":

                self.active_class = classification
                self.state = ClassificationState.STABLE

                print(f"[CLASSIFICATION] Initial: {classification}")

                return classification

            return None

        # ----------------------------------------------------
        # Current classification matches active classification
        # ----------------------------------------------------

        if classification == self.active_class:

            self._clear_pending()

            self.state = ClassificationState.STABLE

            return None

        # ----------------------------------------------------
        # New candidate classification
        # ----------------------------------------------------

        if self.state == ClassificationState.STABLE:

            self.pending_class = classification

            self.buffer_timer.reset()
            self.buffer_timer.start()

            self.state = ClassificationState.PENDING

            print(
                f"[CLASSIFICATION] Pending: {classification}"
            )

            return None

        # ----------------------------------------------------
        # Already pending
        # ----------------------------------------------------

        if self.state == ClassificationState.PENDING:

            # A different candidate appeared.
            if classification != self.pending_class:

                self.pending_class = classification

                self.buffer_timer.reset()
                self.buffer_timer.start()

                print(
                    f"[CLASSIFICATION] Candidate changed: "
                    f"{classification}"
                )

                return None

            # Same candidate: check confirmation timer.
            if (
                self.buffer_timer.get_time_elapsed()
                >= CLASSIFICATION_BUFFER
            ):

                confirmed_class = self.pending_class

                self.active_class = confirmed_class

                self._clear_pending()

                self.state = ClassificationState.STABLE

                print(
                    f"[CLASSIFICATION] Confirmed: "
                    f"{confirmed_class}"
                )

                return confirmed_class

        return None

    def _clear_pending(self):

        self.buffer_timer.reset()
        self.pending_class = None


# ============================================================
# DATABASE MANAGER
# ============================================================

class DatabaseManager:

    def __init__(self):

        self.connection = sqlite3.connect(DATABASE_NAME)

        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS SessionLog (

                SessionID INTEGER PRIMARY KEY AUTOINCREMENT,

                Category TEXT NOT NULL,

                StartTime TEXT NOT NULL,

                EndTime TEXT,

                Duration REAL
            )
        """)

        self.connection.commit()

    def start_session(self, category):

        cursor = self.connection.execute(
            """
            INSERT INTO SessionLog
            (Category, StartTime)
            VALUES (?, ?)
            """,
            (category, time.strftime("%Y-%m-%d %H:%M:%S"))
        )

        self.connection.commit()

        return cursor.lastrowid

    def end_session(self, session_id, start_timestamp):

        end_timestamp = time.monotonic()

        duration = end_timestamp - start_timestamp

        self.connection.execute(
            """
            UPDATE SessionLog
            SET EndTime = ?, Duration = ?
            WHERE SessionID = ?
            """,
            (
                time.strftime("%Y-%m-%d %H:%M:%S"),
                duration,
                session_id
            )
        )

        self.connection.commit()

    def close(self):
        self.connection.close()


# ============================================================
# SESSION MANAGER FSM
# ============================================================

class SessionManager:

    def __init__(self, database):

        self.state = SessionState.IDLE

        self.active_class = None

        self.session_timer = StopWatch()

        self.database = database
        self.session_id = None

        self.session_start_timestamp = None

    def update(self, confirmed_class):

        if confirmed_class is None:
            return

        # ----------------------------------------------------
        # Start initial session
        # ----------------------------------------------------

        if self.state == SessionState.IDLE:

            self._start_session(confirmed_class)

            return

        # ----------------------------------------------------
        # Same category: nothing to change
        # ----------------------------------------------------

        if confirmed_class == self.active_class:
            return

        # ----------------------------------------------------
        # Category transition confirmed
        # ----------------------------------------------------

        self._end_session()

        self._start_session(confirmed_class)

    def _start_session(self, category):

        self.active_class = category

        self.session_timer.reset()
        self.session_timer.start()

        self.session_start_timestamp = time.monotonic()

        self.session_id = self.database.start_session(category)

        self.state = SessionState.ACTIVE

        print(f"[SESSION] Started: {category}")

    def _end_session(self):

        if self.state != SessionState.ACTIVE:
            return

        self.database.end_session(
            self.session_id,
            self.session_start_timestamp
        )

        print(
            f"[SESSION] Ended: {self.active_class} "
            f"({self.session_timer.get_time_elapsed():.1f}s)"
        )

        self.session_timer.reset()

        self.active_class = None
        self.session_id = None

        self.state = SessionState.IDLE


# ============================================================
# UNPRODUCTIVE MANAGER FSM
# ============================================================

class UnproductiveManager:

    def __init__(self):

        self.state = UnproductiveState.INACTIVE

        self.unproductive_timer = StopWatch()
        self.delay_timer = StopWatch()

        self.warning_triggered = False

    def update(self, active_class):

        is_restricted = (
            active_class in RESTRICTED_CATEGORIES
        )

        # ----------------------------------------------------
        # Restricted category detected
        # ----------------------------------------------------

        if is_restricted:

            if self.state == UnproductiveState.INACTIVE:

                self.unproductive_timer.reset()
                self.unproductive_timer.start()

                self.state = UnproductiveState.TRACKING

                print("[UNPRODUCTIVE] Tracking started")

            elif self.state == UnproductiveState.PAUSED:

                self.unproductive_timer.start()

                self.delay_timer.reset()

                self.state = UnproductiveState.TRACKING

                print("[UNPRODUCTIVE] Tracking resumed")

            # Already tracking:
            # start() is not necessary.
            # Elapsed time remains intact.

        # ----------------------------------------------------
        # Productive or unrestricted category detected
        # ----------------------------------------------------

        else:

            if self.state == UnproductiveState.TRACKING:

                self.unproductive_timer.pause()

                self.delay_timer.reset()
                self.delay_timer.start()

                self.state = UnproductiveState.PAUSED

                print("[UNPRODUCTIVE] Tracking paused")

            elif self.state == UnproductiveState.PAUSED:

                if (
                    self.delay_timer.get_time_elapsed()
                    >= UNPRODUCTIVE_GRACE_PERIOD
                ):

                    self._reset()

                    print("[UNPRODUCTIVE] Tracking reset")

        # ----------------------------------------------------
        # Check restricted activity threshold
        # ----------------------------------------------------

        if self.state == UnproductiveState.TRACKING:

            elapsed = self.unproductive_timer.get_time_elapsed()

            if (
                elapsed >= RESTRICTED_THRESHOLD
                and not self.warning_triggered
            ):

                self.warning_triggered = True

                print(
                    "[RESTRICTION] One-hour threshold reached!"
                )

                return True

        return False

    def _reset(self):

        self.unproductive_timer.reset()
        self.delay_timer.reset()

        self.warning_triggered = False

        self.state = UnproductiveState.INACTIVE


# ============================================================
# RESTRICTION MANAGER FSM
# ============================================================

class RestrictionManager:

    def __init__(self):

        self.state = RestrictionState.NORMAL

        self.restriction_timer = StopWatch()

    def activate(self):

        if self.state == RestrictionState.RESTRICTED:
            return

        self.state = RestrictionState.RESTRICTED

        self.restriction_timer.reset()
        self.restriction_timer.start()

        print(
            "[RESTRICTION] Interruption activated "
            "for 10 minutes."
        )

    def update(self):

        if self.state == RestrictionState.NORMAL:
            return

        if (
            self.restriction_timer.get_time_elapsed()
            >= RESTRICTION_DURATION
        ):

            self.restriction_timer.reset()

            self.state = RestrictionState.NORMAL

            print("[RESTRICTION] Interruption ended.")


# ============================================================
# CLASSIFICATION ENGINE PLACEHOLDER
# ============================================================

def classify_screen():

    """
    Temporary simulation input.

    Replace this function with:
        1. Screenshot capture
        2. Image processing
        3. OCR
        4. ML inference

    Return a category string.
    """

    print(
        "\nAvailable categories: "
        "study, educational, gaming, social_media, "
        "reddit, entertainment, unknown"
    )

    return input("Classification (q to quit): ").strip().lower()


# ============================================================
# MAIN APPLICATION CONTROLLER
# ============================================================

class MainController:

    def __init__(self):

        self.database = DatabaseManager()

        self.classification_manager = ClassificationManager()

        self.session_manager = SessionManager(
            self.database
        )

        self.unproductive_manager = UnproductiveManager()

        self.restriction_manager = RestrictionManager()

        self.running = True

    def run(self):

        print("=" * 50)
        print("LOCAL ACTIVITY MONITOR")
        print("=" * 50)

        try:

            while self.running:

                # --------------------------------------------
                # 1. Capture and classify screen
                # --------------------------------------------

                current_class = classify_screen()

                if current_class == "q":
                    break

                if not current_class:
                    current_class = "unknown"

                # --------------------------------------------
                # 2. Classification FSM
                # --------------------------------------------

                confirmed_class = (
                    self.classification_manager.update(
                        current_class
                    )
                )

                # --------------------------------------------
                # 3. Session FSM
                # --------------------------------------------

                self.session_manager.update(
                    confirmed_class
                )

                # --------------------------------------------
                # 4. Unproductive FSM
                # --------------------------------------------

                restriction_triggered = (
                    self.unproductive_manager.update(
                        self.session_manager.active_class
                    )
                )

                # --------------------------------------------
                # 5. Restriction FSM
                # --------------------------------------------

                if restriction_triggered:
                    self.restriction_manager.activate()

                self.restriction_manager.update()

                # --------------------------------------------
                # 6. Display current status
                # --------------------------------------------

                self.display_status()

                # --------------------------------------------
                # 7. Wait for next observation
                # --------------------------------------------

                # Simulation mode uses manual input.
                # Real monitoring will use timed polling.

        except KeyboardInterrupt:

            print("\n[APPLICATION] Interrupted.")

        finally:

            self.shutdown()

    def display_status(self):

        print("\n--- APPLICATION STATUS ---")

        print(
            "Current classification:",
            self.classification_manager.current_class
        )

        print(
            "Pending classification:",
            self.classification_manager.pending_class
        )

        print(
            "Active session:",
            self.session_manager.active_class
        )

        print(
            "Session duration:",
            round(
                self.session_manager.session_timer
                .get_time_elapsed(),
                1
            ),
            "seconds"
        )

        print(
            "Unproductive state:",
            self.unproductive_manager.state.name
        )

        print(
            "Unproductive duration:",
            round(
                self.unproductive_manager
                .unproductive_timer
                .get_time_elapsed(),
                1
            ),
            "seconds"
        )

        print(
            "Restriction state:",
            self.restriction_manager.state.name
        )

        print("-" * 30)

    def shutdown(self):

        print("[APPLICATION] Shutting down.")

        # Save the currently active session.
        self.session_manager._end_session()

        self.database.close()


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    application = MainController()

    application.run()
