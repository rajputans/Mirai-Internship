import streamlit as st
import os
import json
import time
from datetime import datetime
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
st.title("AI CHAT with Chat HISTORY")

# ---------------------------------------------------------------------------
# RATE LIMIT CONFIG
# ---------------------------------------------------------------------------
MAX_MESSAGES = 7                 # how many free messages allowed
COOLDOWN_SECONDS = 5 * 60        # how long the lock stays on (5 min)
RATE_LIMIT_FILE = "rate_limit.json"    # stored on disk -> survives refresh
CHAT_HISTORY_FILE = "chat_history.json"  # stored on disk -> survives refresh
API_CONTEXT_MESSAGES = 8         # only send the last N messages to the model (keeps requests small)

SYSTEM_PROMPT = (
    "You are a professional, helpful AI assistant. Always respond clearly, "
    "politely, and thoroughly. Give complete, well-structured answers rather "
    "than one-word replies. If the user's message is short or casual (like "
    "'hi'), greet them warmly and ask how you can help, instead of just "
    "echoing their message back."
)

def load_rate_limit():
    if os.path.exists(RATE_LIMIT_FILE):
        try:
            with open(RATE_LIMIT_FILE, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {"count": 0, "blocked_until": 0}

def save_rate_limit(data):
    with open(RATE_LIMIT_FILE, "w") as f:
        json.dump(data, f)

def load_chat_history():
    if os.path.exists(CHAT_HISTORY_FILE):
        try:
            with open(CHAT_HISTORY_FILE, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return []

def save_chat_history(messages):
    with open(CHAT_HISTORY_FILE, "w") as f:
        json.dump(messages, f)

def format_remaining(seconds):
    seconds = max(0, int(seconds))
    mins, secs = divmod(seconds, 60)
    return f"{mins}m {secs}s"

# current state read on every run (so refresh reflects real remaining time)
now = time.time()
rl = load_rate_limit()

# agar cooldown khatam ho chuka hai to auto reset kar do
if rl["blocked_until"] != 0 and now >= rl["blocked_until"]:
    rl = {"count": 0, "blocked_until": 0}
    save_rate_limit(rl)

is_blocked = rl["blocked_until"] != 0 and now < rl["blocked_until"]

# ---------------------------------------------------------------------------
@st.cache_resource
def get_ai_client():
    return Groq(api_key=os.getenv("GROQ_API_KEY"))

client = get_ai_client()

if "messages" not in st.session_state:
    # load previously saved chat history from disk so a refresh doesn't wipe it
    st.session_state.messages = load_chat_history()


def build_chat_export(messages):
    """Turn the message history into a plain-text transcript."""
    lines = [f"Chat Export - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", "=" * 40, ""]
    for msg in messages:
        speaker = "You" if msg["role"] == "user" else "AI"
        lines.append(f"{speaker}: {msg['content']}")
        lines.append("")
    return "\n".join(lines)


with st.sidebar:
    st.header("Chat Options")

    remaining_msgs = max(0, MAX_MESSAGES - rl["count"])
    if is_blocked:
        st.error(f"🔒 Limit reached. Try again in {format_remaining(rl['blocked_until'] - now)}")
    else:
        st.info(f"💬 Messages left in this window: {remaining_msgs}/{MAX_MESSAGES}")

    if st.session_state.messages:
        chat_text = build_chat_export(st.session_state.messages)
        st.download_button(
            label="📥 Download Chat as .txt",
            data=chat_text,
            file_name=f"chat_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain",
            use_container_width=True,
        )
    else:
        st.caption("Start chatting to enable export.")

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        save_chat_history([])
        st.rerun()


for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# input box stays enabled even when blocked - user can still type,
# but no reply will be generated until the cooldown is over
if is_blocked:
    st.warning(
        f"⏳ You've reached the {MAX_MESSAGES} message limit. "
        f"Please try again in **{format_remaining(rl['blocked_until'] - now)}**."
    )

user_message = st.chat_input("Say something")

if user_message:

    if is_blocked:
        # user typed while blocked -> show their message + a limit notice, no AI call
        with st.chat_message("user"):
            st.write(user_message)
        st.session_state.messages.append({"role": "user", "content": user_message})

        notice = (
            f"🔒 Message limit reached. Please try again in "
            f"{format_remaining(rl['blocked_until'] - now)}."
        )
        with st.chat_message("assistant"):
            st.write(notice)
        st.session_state.messages.append({"role": "assistant", "content": notice})

        save_chat_history(st.session_state.messages)
        st.rerun()

    elif rl["count"] >= MAX_MESSAGES:
        # this is the message that trips the limit -> lock now, don't reply
        rl["blocked_until"] = now + COOLDOWN_SECONDS
        save_rate_limit(rl)

        with st.chat_message("user"):
            st.write(user_message)
        st.session_state.messages.append({"role": "user", "content": user_message})

        notice = (
            f"🔒 Message limit reached. Please try again in "
            f"{format_remaining(COOLDOWN_SECONDS)}."
        )
        with st.chat_message("assistant"):
            st.write(notice)
        st.session_state.messages.append({"role": "assistant", "content": notice})

        save_chat_history(st.session_state.messages)
        st.rerun()

    else:
        with st.chat_message("user"):
            st.write(user_message)

        st.session_state.messages.append({"role": "user", "content": user_message})

        with st.spinner("Thinking...."):
            try:
                # always include the system prompt + only the last N messages
                api_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + \
                    st.session_state.messages[-API_CONTEXT_MESSAGES:]
                completion = client.chat.completions.create(
                    model="openai/gpt-oss-120b",
                    messages=api_messages,
                )
                reply_text = completion.choices[0].message.content
            except Exception as e:
                reply_text = f"⚠️ Something went wrong: {e}"

        with st.chat_message("assistant"):
            st.write(reply_text)

        st.session_state.messages.append({"role": "assistant", "content": reply_text})

        # bump count and persist to disk -> refresh-proof
        rl["count"] += 1
        save_rate_limit(rl)
        save_chat_history(st.session_state.messages)

        # if this message just hit the limit, update sidebar right away
        st.rerun()