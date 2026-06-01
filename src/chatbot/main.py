import asyncio
import logging
import os

from .client import OllamaClient
from .config import BASE_DIR, Settings

# Set up logging for the chatbot
def setup_logger(settings: Settings) -> logging.Logger:
    logger = logging.getLogger("chatbot")
    log_level = getattr(logging, settings.LOG_LEVEL, logging.INFO)
    logger.setLevel(log_level)
    if logger.handlers:
        return logger

    # Use an absolute path for the log file
    log_file_path = settings.LOG_FILE
    if not os.path.isabs(log_file_path):
        log_file_path = os.path.join(str(BASE_DIR), log_file_path)

    # Create the logs folder if it is missing
    log_dir = os.path.dirname(log_file_path)
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)

    formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    file_handler = logging.FileHandler(log_file_path)
    file_handler.setLevel(log_level)
    file_handler.setFormatter(formatter)
    stream_handler = logging.StreamHandler()
    stream_handler.setLevel(log_level)
    stream_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)
    logger.propagate = False
    return logger

# Run the main chat loop
async def chat_loop() -> None:
    settings = Settings()
    logger = setup_logger(settings)
    client = OllamaClient(settings, logger)
    try:
        # Keep asking for input and replying
        while True:
            user_message = await asyncio.to_thread(input, "You > ")
            user_message = user_message.strip()
            if not user_message:
                continue
            lower_message = user_message.lower()
            if lower_message in {"exit", "quit"}:
                print("Goodbye!")
                break
            try:
                print("Bot > ", end="", flush=True)
                await client.send_message(user_message)
            except Exception as error:
                logger.error("Chat request failed: %s", error)
    except KeyboardInterrupt:
        print("\nInterrupted. Goodbye!")

# Start the program
def main() -> None:
    asyncio.run(chat_loop())

# Run main when the file is executed directly
if __name__ == "__main__":
    main()
