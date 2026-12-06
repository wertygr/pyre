from core.data import Data

def add_notification(data: Data, text: str) -> None:
    if data.settings["notifications"]:
        data.prompt.notifications.append(text)