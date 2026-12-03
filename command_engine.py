import json
import re
from ai_engine import ask_gemini


def interpret_command(user_command):
    """Convert natural-language requests into a small, validated action schema."""
    prompt = f"""
You are JARVIS, an intelligent Windows desktop assistant.
Understand the user's request and choose exactly ONE action.
Return valid JSON only, with no markdown fences or extra text.

Supported actions:
1. Launch an installed desktop application:
{{"action":"launch_app","target_app":"application name","message":"short status"}}
2. Search Google for a phrase, topic, question, or requested content:
{{"action":"google_search","query":"precise search query","message":"short status"}}
3. Open a website directly when the user clearly asks to open a named website, without searching for it:
{{"action":"open_website","url":"https://example.com","message":"short status"}}
4. Answer a general knowledge question or have a conversation:
{{"action":"chat","message":"helpful answer"}}

Decision rules:
- "Open Google" means open https://www.google.com using open_website.
- "Open Google and search/type/find [X]" means google_search with query X.
- "Search [X]", "Google [X]", "find information about [X]" mean google_search.
- "Open YouTube" means open https://www.youtube.com using open_website.
- "Open [desktop app]" means launch_app. Do not assume every named service is a desktop app.
- If the user asks a factual question and does not request a browser search, answer it in chat.
- If the user explicitly asks to search the web/Google, use google_search even if it is phrased as a question.
- Do not claim you performed an action; the desktop application will perform it.
- Never generate code, shell commands, PowerShell, or arbitrary executable instructions.
- Never invent URLs. For well-known websites only, use their official domain.
- Keep search queries faithful to the user's requested topic; don't silently change the meaning.

User request: {user_command}
"""

    response = ask_gemini(prompt)
    if not response or response.startswith("Gemini Error:"):
        return {"action": "error", "message": response or "Empty Gemini response."}

    try:
        # Tolerate a JSON code fence, while still parsing only the JSON object.
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", response.strip(), flags=re.IGNORECASE)
        start = cleaned.find("{")
        end = cleaned.rfind("}") + 1
        if start < 0 or end <= start:
            raise ValueError("Invalid AI response: JSON object not found.")
        data = json.loads(cleaned[start:end])
        action = data.get("action")
        if action not in {"launch_app", "google_search", "open_website", "chat"}:
            raise ValueError(f"Unsupported action: {action}")

        if action == "launch_app":
            target = str(data.get("target_app", "")).strip()
            if not target:
                raise ValueError("Application name is missing.")
            data["target_app"] = target
        elif action == "google_search":
            query = str(data.get("query", "")).strip()
            if not query:
                raise ValueError("Search query is missing.")
            data["query"] = query
        elif action == "open_website":
            url = str(data.get("url", "")).strip()
            if not url:
                raise ValueError("Website URL is missing.")
            # Only allow ordinary web URLs; no file:, javascript:, or custom schemes.
            if not re.match(r"^https?://", url, flags=re.IGNORECASE):
                url = "https://" + url
            if not re.match(r"^https?://[A-Za-z0-9.-]+(?::[0-9]+)?(?:/.*)?$", url):
                raise ValueError("Invalid website URL.")
            data["url"] = url
        else:
            data["message"] = str(data.get("message", "I can help with that."))

        return data
    except Exception as error:
        return {"action": "error", "message": f"Could not understand AI response: {error}"}


if __name__ == "__main__":
    print(interpret_command("Open Google and search YouTube tutorials"))
