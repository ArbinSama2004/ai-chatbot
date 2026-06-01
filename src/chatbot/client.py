import json
import httpx
from .config import OllamaRequest, Settings

# Send messages to Ollama using simple HTTP calls
class OllamaClient:

    # Store config and logger for later use
    def __init__(self, config: Settings, logger) -> None:
        self._base_url = config.OLLAMA_BASE_URL
        self._model = config.OLLAMA_MODEL
        self._timeout = config.REQUEST_TIMEOUT
        self._logger = logger

    # Send a user message and stream the reply to the screen
    async def send_message(self, user_message: str) -> None:
        # Build the request data for Ollama
        model_name = self._model
        prompt_text = user_message
        stream_flag = True
        request_model = OllamaRequest(model=model_name, prompt=prompt_text, stream=stream_flag)
        request_payload = request_model.model_dump()
        url = f"{self._base_url}/api/generate"

        # Stream the response and print each chunk
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                async with client.stream("POST", url, json=request_payload) as response:
                    response.raise_for_status()
                    async for line in response.aiter_lines():
                        if line:
                            try:
                                chunk = json.loads(line)
                            except json.JSONDecodeError as error:
                                print("Error: Could not read Ollama response.")
                                self._logger.error("JSON decode error: %s", error)
                                return
                            response_text = chunk.get("response", "")
                            if response_text:
                                print(response_text, end="", flush=True)
                            if chunk.get("done"):
                                break
            print()
        except httpx.TimeoutException as error:
            print("Error: Ollama took too long to respond.")
            self._logger.error("Timeout error: %s", error)
        except httpx.ConnectError as error:
            print("Error: Could not connect to Ollama. Is it running?")
            self._logger.error("Connection error: %s", error)
        except httpx.HTTPStatusError as error:
            status_code = error.response.status_code
            print(f"Error: Ollama returned an error. Status: {status_code}")
            self._logger.error("HTTP status error: %s", error)
        except Exception as error:
            print(f"Unexpected error: {error}")
            self._logger.error("Unexpected error: %s", error)
