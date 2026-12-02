"""Optional adapter for a configured OpenAI-compatible chat-completions server."""
import json
import os
import sys
import urllib.request


def generate(envelope):
    url = os.environ["RESEARCH_CHAT_URL"]
    model = os.environ["RESEARCH_MODEL"]
    if not (url.startswith("https://") or url.startswith("http://127.0.0.1:") or url.startswith("http://localhost:")):
        raise ValueError("Use HTTPS or a loopback development server.")
    body = {"model":model,"messages":[
        {"role":"system","content":envelope["instructions"]+"\nReturn a single JSON object without Markdown."},
        {"role":"user","content":json.dumps(envelope["input"],ensure_ascii=False)}]}
    headers = {"Content-Type":"application/json"}
    token = os.environ.get("RESEARCH_API_KEY")
    if token:
        headers["Authorization"] = "Bearer "+token
    req = urllib.request.Request(url,data=json.dumps(body).encode(),headers=headers,method="POST")
    with urllib.request.urlopen(req,timeout=100) as resp:
        answer = json.load(resp)
    parsed = json.loads(answer["choices"][0]["message"]["content"])
    if not isinstance(parsed,dict):
        raise ValueError("Response must be a JSON object.")
    parsed["_provider_model"] = answer.get("model",model)
    parsed["_usage"] = answer.get("usage",{})
    return parsed


if __name__ == "__main__":
    print(json.dumps(generate(json.loads(sys.stdin.buffer.read())),ensure_ascii=True))
