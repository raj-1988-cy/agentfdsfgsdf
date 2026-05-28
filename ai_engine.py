# from openai import OpenAI
# from config import GITHUB_TOKEN, AZURE_BASE_URL, AI_MODEL
# from prompt_loader import load_system_prompt

# client = OpenAI(api_key=GITHUB_TOKEN, base_url=AZURE_BASE_URL)

# SYSTEM_PROMPT = load_system_prompt()


# # def get_ai_command(user_input: str) -> str | None:
# #     """
# #     Call the AI model to convert natural language into a Linux command.
# #     Returns the command string, or None on failure.
# #     """
# #     try:
# #         response = client.chat.completions.create(
# #             model=AI_MODEL,
# #             max_tokens=256,
# #             messages=[
# #                 {"role": "system", "content": SYSTEM_PROMPT},
# #                 {"role": "user",   "content": user_input},
# #             ],
# #         )
# #         raw = response.choices[0].message.content.strip()
# #         # Strip markdown fences if the model accidentally adds them
# #         cmd = (
# #             raw.replace("```bash", "")
# #                .replace("```sh", "")
# #                .replace("```", "")
# #                .strip()
# #         )
# #         if cmd == "CANNOT_HELP":
# #             print("[AI] Model indicated it cannot help with this request.")
# #             return None
# #         return cmd or None

# #     except Exception as e:
# #         print(f"[ERROR] AI API call failed: {e}")
# #         return None


# from safety import is_safe

# def get_ai_command(user_input: str) -> str | None:
#     try:
#         response = client.chat.completions.create(
#             model=AI_MODEL,
#             max_tokens=256,
#             messages=[
#                 {"role": "system", "content": SYSTEM_PROMPT},
#                 {"role": "user",   "content": user_input},
#             ],
#         )

#         raw = response.choices[0].message.content.strip()

#         cmd = (
#             raw.replace("```bash", "")
#                .replace("```sh", "")
#                .replace("```", "")
#                .strip()
#         )

#         if not cmd:
#             return None

#         # ✅ ADD THIS SAFETY CHECK
#         safe, _ = is_safe(cmd)
#         if not safe:
#             print("[BLOCKED] AI generated unsafe command")
#             return None

#         return cmd

#     except Exception as e:
#         print(f"[ERROR] AI API call failed: {e}")
#         return None




# from openai import OpenAI
# from config import GITHUB_TOKEN, AZURE_BASE_URL, AI_MODEL
# from prompt_loader import load_system_prompt
# from safety import is_safe

# client = OpenAI(api_key=GITHUB_TOKEN, base_url=AZURE_BASE_URL)


# def get_ai_command(user_input: str) -> str | None:
#     """
#     Convert user's natural language into a shell command using AI.

#     Routing logic (handled inside load_system_prompt):
#       - Oracle install/deploy request → uses oracle_install.md prompt
#       - All other requests            → uses basic_agent.md prompt

#     Returns the command string, or None on failure.
#     """
#     try:
#         # ✅ Pass user_input so prompt_loader can pick the right prompt
#         system_prompt = load_system_prompt(user_input)

#         response = client.chat.completions.create(
#             model=AI_MODEL,
#             max_tokens=1024,  # Oracle workflow needs more tokens
#             messages=[
#                 {"role": "system", "content": system_prompt},
#                 {"role": "user",   "content": user_input},
#             ],
#         )

#         raw = response.choices[0].message.content.strip()

#         # Strip markdown fences if model accidentally adds them
#         cmd = (
#             raw.replace("```bash", "")
#                .replace("```sh", "")
#                .replace("```", "")
#                .strip()
#         )

#         if not cmd:
#             return None

#         if cmd == "CANNOT_HELP":
#             print("[AI] Model indicated it cannot help with this request.")
#             return None

#         # Safety check — skip for Oracle workflow responses
#         # (Oracle prompt returns multi-line structured output, not a single command)
#         from prompt_loader import is_oracle_request
#         if not is_oracle_request(user_input):
#             safe, reason = is_safe(cmd)
#             if not safe:
#                 print(f"[BLOCKED] AI generated unsafe command: {reason}")
#                 return None

#         return cmd

#     except Exception as e:
#         print(f"[ERROR] AI API call failed: {e}")
#         return None




from openai import OpenAI
from config import GITHUB_TOKEN, AZURE_BASE_URL, AI_MODEL
from prompt_loader import load_system_prompt, is_oracle_request
from safety import is_safe

client = OpenAI(api_key=GITHUB_TOKEN, base_url=AZURE_BASE_URL)

# ── Oracle conversation history (in-memory, per session) ─────────────────────
_oracle_history: list[dict] = []


def reset_oracle_history():
    """Clear Oracle conversation history (called when Oracle session ends)."""
    global _oracle_history
    _oracle_history = []


# def get_ai_command(user_input: str) -> str | None:
#     """
#     Convert user's natural language into a shell command or Oracle workflow step.

#     Routing:
#       - Oracle request → oracle_install.md prompt + conversation history kept
#       - Basic request  → basic_agent.md prompt + single-turn, no history
#     """
#     global _oracle_history

#     try:
#         oracle_mode = is_oracle_request(user_input)
#         system_prompt = load_system_prompt(user_input)

#         if oracle_mode:
#             # ── Oracle: multi-turn conversation ──────────────────────────────
#             # Add user message to history
#             _oracle_history.append({"role": "user", "content": user_input})

#             response = client.chat.completions.create(
#                 model=AI_MODEL,
#                 max_tokens=4096,        # Oracle needs more tokens
#                 timeout=120,            # 2 min timeout for Oracle responses
#                 messages=[
#                     {"role": "system", "content": system_prompt},
#                     *_oracle_history,   # Full conversation history
#                 ],
#             )

#             raw = response.choices[0].message.content.strip()

#             # Save assistant reply to history for next turn
#             _oracle_history.append({"role": "assistant", "content": raw})

#             # Clean markdown fences
#             result = (
#                 raw.replace("```bash", "")
#                    .replace("```sql", "")
#                    .replace("```sh", "")
#                    .replace("```", "")
#                    .strip()
#             )

#             return result if result else None

#         else:
#             # ── Basic mode: single-turn, safety checked ───────────────────────
#             # Reset Oracle history when user goes back to basic commands
#             _oracle_history = []

#             response = client.chat.completions.create(
#                 model=AI_MODEL,
#                 max_tokens=256,
#                 timeout=30,
#                 messages=[
#                     {"role": "system", "content": system_prompt},
#                     {"role": "user",   "content": user_input},
#                 ],
#             )

#             raw = response.choices[0].message.content.strip()

#             cmd = (
#                 raw.replace("```bash", "")
#                    .replace("```sh", "")
#                    .replace("```", "")
#                    .strip()
#             )

#             if not cmd:
#                 return None

#             if cmd == "CANNOT_HELP":
#                 print("[AI] Model indicated it cannot help with this request.")
#                 return None

#             safe, reason = is_safe(cmd)
#             if not safe:
#                 print(f"[BLOCKED] AI generated unsafe command: {reason}")
#                 return None

#             return cmd

#     except Exception as e:
#         print(f"[ERROR] AI API call failed: {e}")
#         return None




def get_ai_command(user_input: str):

    global _oracle_history
    global _oracle_session_active

    try:

        # =====================================================
        # EXIT ORACLE SESSION
        # =====================================================

        if user_input.lower() in [
            "exit oracle",
            "cancel oracle",
            "quit oracle",
        ]:

            _oracle_history = []

            _oracle_session_active = False

            return None, False

        # =====================================================
        # START ORACLE MODE
        # =====================================================

        if is_oracle_request(user_input):

            _oracle_session_active = True

        oracle_mode = _oracle_session_active

        # =====================================================
        # LOAD PROMPT
        # =====================================================

        if oracle_mode:
            system_prompt = load_system_prompt(
                "oracle"
            )
        else:
            system_prompt = load_system_prompt(
                user_input
            )

        # =====================================================
        # ORACLE CHAT MODE
        # =====================================================

        if oracle_mode:

            _oracle_history.append({
                "role": "user",
                "content": user_input
            })

            response = client.chat.completions.create(
                model=AI_MODEL,

                max_tokens=4096,

                timeout=120,

                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },

                    *_oracle_history
                ],
            )

            raw = response.choices[0].message.content.strip()

            _oracle_history.append({
                "role": "assistant",
                "content": raw
            })

            result = (
                raw.replace("```bash", "")
                   .replace("```sql", "")
                   .replace("```sh", "")
                   .replace("```", "")
                   .strip()
            )

            return result, True

        # =====================================================
        # NORMAL MODE
        # =====================================================

        response = client.chat.completions.create(
            model=AI_MODEL,

            max_tokens=256,

            timeout=30,

            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },

                {
                    "role": "user",
                    "content": user_input
                },
            ],
        )

        raw = response.choices[0].message.content.strip()

        cmd = (
            raw.replace("```bash", "")
               .replace("```sh", "")
               .replace("```", "")
               .strip()
        )

        if not cmd:

            return None, False

        if cmd == "CANNOT_HELP":

            print(
                "[AI] Model indicated it "
                "cannot help with this request."
            )

            return None, False

        safe, reason = is_safe(cmd)

        if not safe:

            print(
                f"[BLOCKED] AI generated "
                f"unsafe command: {reason}"
            )

            return None, False

        return cmd, False

    except Exception as e:

        print(f"[ERROR] AI API call failed: {e}")

        return None, False