import sys
import time
import requests

def check_ollama_connection(OLLAMA_BASE_URL: str) -> bool:
    try:
        r = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        return r.status_code == 200
    except Exception:
        return False

def check_model_available(model: str, OLLAMA_BASE_URL: str) -> bool:
    try:
        r = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        if r.status_code == 200:
            models = [m["name"] for m in r.json().get("models", [])]
            return any(
                model == m or m.startswith(model + ":")
                for m in models
            )
    except Exception:
        pass
    return False

def ollama_generate(
    model: str, prompt: str, OLLAMA_BASE_URL: str, temperature: float = 0.0,
    max_tokens: int = 512, retries: int = 2,
) -> str:
    for attempt in range(retries + 1):
        try:
            response = requests.post(
                f"{OLLAMA_BASE_URL}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                        "num_predict": max_tokens,
                    },
                },
                timeout=300,
            )
            response.raise_for_status()
            return response.json().get("response", "").strip()
        except requests.exceptions.ConnectionError:
            print(f"\nCannot connect to Ollama at {OLLAMA_BASE_URL}")
            print("Make sure Ollama is running: ollama serve")
            sys.exit(1)
        except requests.exceptions.Timeout:
            if attempt < retries:
                print(f"Timeout, retrying ({attempt + 1}/{retries})…")
                continue
            print(f"Request timed out after {retries + 1} attempts.")
            return ""
        except Exception as e:
            if attempt < retries:
                print(
                    f"Error: {e}, retrying "
                    f"({attempt + 1}/{retries})…"
                )
                time.sleep(2)
                continue
            print(f"Ollama error: {e}")
            return ""
    return ""
