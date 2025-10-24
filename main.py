import pyautogui
import time
import signal
import sys
import asyncio

# Disable pyautogui safety features for maximum speed
pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0


class ClickTracker:
    def __init__(self):
        self.click_count = 0
        self.start_time = time.time()
        self.initial_x = 0
        self.initial_y = 0
        self.should_stop = False


tracker = ClickTracker()


def signal_handler(_sig, _frame):
    print("\nStopping auto-clicker...")
    sys.exit(0)


async def auto_clicker(x, y):
    print(f"Starting auto-clicker at ({x}, {y})")
    while not tracker.should_stop:
        try:
            pyautogui.click(x, y)
            tracker.click_count += 1
            # Reasonable delay to reduce CPU usage while maintaining speed
            await asyncio.sleep(0.01)  # 10ms = ~100 clicks/second
        except Exception as e:
            print(f"Click error: {e}")
            break
    print("Auto-clicker stopped")


async def mouse_monitor():
    """Monitor mouse position and stop if it moves"""
    while not tracker.should_stop:
        current_x, current_y = pyautogui.position()
        if current_x != tracker.initial_x or current_y != tracker.initial_y:
            print(f"\nMouse moved from ({tracker.initial_x}, {tracker.initial_y}) to ({current_x}, {current_y})")
            print("Stopping auto-clicker...")
            tracker.should_stop = True
            break
        await asyncio.sleep(0.1)  # Check every 100ms - less frequent monitoring


async def click_counter():
    while not tracker.should_stop:
        await asyncio.sleep(1)
        elapsed_time = time.time() - tracker.start_time
        clicks_per_second = tracker.click_count / elapsed_time if elapsed_time > 0 else 0
        print(f"Clicks per second: {clicks_per_second:.2f}")


async def main():
    signal.signal(signal.SIGINT, signal_handler)

    print("Auto-clicker starting in 3 seconds...")
    print("Position your mouse where you want to click, then wait...")

    await asyncio.sleep(3)

    try:
        x, y = pyautogui.position()
        tracker.initial_x = x
        tracker.initial_y = y
        print(f"Clicking at position: ({x}, {y})")
        print("Press Ctrl+C or move mouse to stop")
        print("Testing single click first...")

        # Test single click
        pyautogui.click(x, y)
        print("Single click successful")

        await asyncio.sleep(1)

        # Run all coroutines concurrently
        await asyncio.gather(
            auto_clicker(x, y),
            click_counter(),
            mouse_monitor()
        )
    except Exception as e:
        print(f"Error: {e}")
        print("Note: On macOS, you may need to grant accessibility permissions to Terminal/Python")


if __name__ == "__main__":
    asyncio.run(main())
