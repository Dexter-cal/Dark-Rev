from plyer import notification
from modules.utils.helpers import print_info, print_error

class Notifier:
    """Handles sending desktop notifications."""

    def __init__(self):
        try:
            # Check if notifications are supported
            notification.notify(title="Test", message="Test")
            self.supported = True
        except Exception:
            self.supported = False
            print_error("Desktop notifications not supported on this system.")

    def send(self, title: str, message: str):
        """
        Sends a desktop notification.

        Args:
            title (str): The title of the notification.
            message (str): The body of the notification.
        """
        if not self.supported:
            print_info(f"Notification (not sent): {title} - {message}")
            return

        try:
            notification.notify(
                title=title,
                message=message,
                app_name='SecureForge',
                timeout=10  # Notification will disappear after 10 seconds
            )
            print_info("Notification sent.")
        except Exception as e:
            print_error(f"Failed to send notification: {e}")
