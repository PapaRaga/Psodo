# app/services/llm_service.py
from app.services.services_imports import *
import os

# --- ENVIRONMENT DETECTION ---
IS_LOCAL = os.getenv("ENVIRONMENT", "local").lower() == "local"

# --- BEDROCK CONFIG ---
BEDROCK_REGION = "ap-southeast-2"
BEDROCK_MODEL_ID = "au.anthropic.claude-sonnet-4-5-20250929-v1:0"

# --- OLLAMA CONFIG ---
OLLAMA_URL = "http://host.docker.internal:11434/api/generate"
OLLAMA_MODEL = "llama3"
OLLAMA_STREAM = True

if not IS_LOCAL:
    from botocore.config import Config
    import boto3
    bedrock = boto3.client(
        "bedrock-runtime",
        region_name=BEDROCK_REGION,
        config=Config(max_pool_connections=50)
    )


async def prompt_llm(prompt: str, cancel: asyncio.Event | None = None) -> dict:
    print("\n[prompt_llm] Sending request to:", "Ollama (local)" if IS_LOCAL else "Bedrock (AWS)")
    print("-" * 80)
    print(prompt)
    print("-" * 80)

    if cancel and cancel.is_set():
        raise asyncio.CancelledError

    if IS_LOCAL:
        return await _prompt_ollama(prompt, cancel)
    else:
        return await _prompt_bedrock(prompt, cancel)


async def _prompt_ollama(prompt: str, cancel: asyncio.Event | None = None) -> dict:
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": OLLAMA_STREAM
    }

    parts: list[str] = []
    prompt_tokens = 0
    completion_tokens = 0

    async with httpx.AsyncClient(timeout=None) as client:
        async with client.stream("POST", OLLAMA_URL, json=payload) as response:
            try:
                async for line in response.aiter_lines():
                    if cancel and cancel.is_set():
                        await response.aclose()
                        raise asyncio.CancelledError

                    if not line or not line.strip():
                        continue

                    try:
                        data = json.loads(line)
                    except json.JSONDecodeError:
                        continue

                    chunk = data.get("response")
                    if chunk:
                        parts.append(chunk)

                    if data.get("done"):
                        prompt_tokens = data.get("prompt_eval_count", 0)
                        completion_tokens = data.get("eval_count", 0)
                        break

            except httpx.HTTPError as e:
                print(f"[prompt_llm] Ollama HTTP error: {e}")
            except Exception as e:
                print(f"[prompt_llm] Ollama unexpected error: {e}")

    return {
        "text": "".join(parts).strip(),
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": prompt_tokens + completion_tokens
    }


async def _prompt_bedrock(prompt: str, cancel: asyncio.Event | None = None) -> dict:
    body = json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 10000,
        "messages": [
            {"role": "user", "content": prompt}
        ]
    })

    def invoke_and_stream() -> dict:

        stream = None
        
        try:
            response = bedrock.invoke_model_with_response_stream(
                modelId=BEDROCK_MODEL_ID,
                body=body
            )
            stream = response.get("body")
            if not stream:
                return {"text": "", "prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}

            parts: list[str] = []
            prompt_tokens = 0
            completion_tokens = 0
    
            for event in stream:
    
                if cancel and cancel.is_set():
                    raise asyncio.CancelledError
                
                chunk = event.get("chunk")
                if not chunk:
                    continue
    
                try:
                    data = json.loads(chunk["bytes"].decode("utf-8"))
                except (json.JSONDecodeError, KeyError):
                    continue
    
                event_type = data.get("type")
    
                if event_type == "content_block_delta":
                    delta = data.get("delta", {})
                    if delta.get("type") == "text_delta":
                        parts.append(delta.get("text", ""))
                elif event_type == "message_start":
                    usage = data.get("message", {}).get("usage", {})
                    prompt_tokens = usage.get("input_tokens", 0)
                elif event_type == "message_delta":
                    usage = data.get("usage", {})
                    completion_tokens = usage.get("output_tokens", 0)
                elif event_type == "message_stop":
                    pass
                    
            if cancel and cancel.is_set():
                raise asyncio.CancelledError

            print(
                "[prompt_llm] Bedrock stream completed successfully"
            )
    
            return {
                "text": "".join(parts).strip(),
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens
            }
        except asyncio.CancelledError:
            print(
                "[prompt_llm] Bedrock request cancelled"
            )
            raise

        except Exception as e:
                print(f"[prompt_llm] Bedrock invocation error: {e}")
                return {"text": "", "prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}

        finally:
            if stream is not None:
                try:
                    stream.close()
                except Exception as e:
                    print(
                        "[prompt_llm] "
                        f"Error closing Bedrock stream: {e}"
                    )

    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, invoke_and_stream)


def cancel_generation(request: Request):
    cancellation = getattr(request.app.state, "cancel_event", None)
    if cancellation and not cancellation.is_set():
        cancellation.set()
        return JSONResponse({"status": "cancelled"}, status_code=OK)
    raise HTTPException(status_code=CONFLICT, detail="Nothing to cancel")
