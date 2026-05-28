# import os
# from dotenv import load_dotenv

# load_dotenv()

# GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
# AZURE_BASE_URL = "https://models.inference.ai.azure.com"
# AI_MODEL = "gpt-4o-mini"

# SSH_HOST = os.getenv("SSH_HOST")
# SSH_USER = os.getenv("SSH_USER")
# SSH_PASS = os.getenv("SSH_PASS")
# SSH_KEY  = os.getenv("SSH_KEY")

# PROMPT_FILE = "prompt.md"



# import os
# from dotenv import load_dotenv

# load_dotenv()

# GITHUB_TOKEN   = os.getenv("GITHUB_TOKEN")
# AZURE_BASE_URL = "https://models.inference.ai.azure.com"
# AI_MODEL       = "gpt-4o-mini"

# PROMPT_FILE = "prompt.md"

# # ── Multi-server list ─────────────────────────────────────────────────────────
# SERVERS = [
#     {
#         "name":    "inlincld127",
#         "host":    os.getenv("SSH_HOST_1"),
#         "user":    os.getenv("SSH_USER_1"),
#         # "password": os.getenv("SSH_PASS_1"),
#         # "key":     os.getenv("SSH_KEY_1"),
#         "key":  os.getenv("SSH_KEY"),
#     },
#     {
#         "name":    "inlincld128",
#         "host":    os.getenv("SSH_HOST_2"),
#         "user":    os.getenv("SSH_USER_2"),
#         # "password": os.getenv("SSH_PASS_2"),
#         # "key":     os.getenv("SSH_KEY_2"),
#         "key":  os.getenv("SSH_KEY"),
#     },
#     # Add more servers here — same pattern
# ]




# import os
# from dotenv import load_dotenv

# load_dotenv()

# # ── AI 
# GITHUB_TOKEN   = os.getenv("GITHUB_TOKEN")
# AZURE_BASE_URL = "https://models.inference.ai.azure.com"
# AI_MODEL       = "gpt-4o-mini"

# # ── Linux / SSH 
# SSH_HOST = os.getenv("SSH_HOST")   # e.g. 10.77.160.36 or inlincld127
# SSH_USER = os.getenv("SSH_USER")   # e.g. surya or root
# SSH_PASS = os.getenv("SSH_PASS")   # leave blank if using SSH_KEY
# SSH_KEY  = os.getenv("SSH_KEY")    # e.g. C:\Users\you\.ssh\rhel_master_key

# # ── Windows / WinRM 
# WIN_HOST    = os.getenv("WIN_HOST")
# WIN_USER    = os.getenv("WIN_USER")
# WIN_PASS    = os.getenv("WIN_PASS")
# WIN_PORT    = int(os.getenv("WIN_PORT", "5985"))
# WIN_USE_SSL = os.getenv("WIN_USE_SSL", "false").lower() == "true"

# # ── Prompt files 
# LINUX_PROMPT_FILE   = os.getenv("LINUX_PROMPT_FILE",   "prompt.md")
# WINDOWS_PROMPT_FILE = os.getenv("WINDOWS_PROMPT_FILE", "windows_prompt.md")



# import os
# from dotenv import load_dotenv

# load_dotenv()

# GITHUB_TOKEN   = os.getenv("GITHUB_TOKEN")
# AZURE_BASE_URL = "https://models.inference.ai.azure.com"
# AI_MODEL       = "gpt-4o-mini"

# # ── Linux / SSH (single values)
# SSH_HOST = os.getenv("SSH_HOST")
# SSH_USER = os.getenv("SSH_USER")
# SSH_PASS = os.getenv("SSH_PASS")
# # SSH_KEY  = os.getenv("SSH_KEY")
# SSH_KEY  = os.getenv("SSH_PASS_1")


# # ── Windows / WinRM 
# WIN_HOST    = os.getenv("WIN_HOST")
# WIN_USER    = os.getenv("WIN_USER")
# WIN_PASS    = os.getenv("WIN_PASS")
# WIN_PORT    = int(os.getenv("WIN_PORT", "5985"))
# WIN_USE_SSL = os.getenv("WIN_USE_SSL", "false").lower() == "true"

# # ── Prompt files 
# LINUX_PROMPT_FILE   = os.getenv("LINUX_PROMPT_FILE",   "prompt.md")
# WINDOWS_PROMPT_FILE = os.getenv("WINDOWS_PROMPT_FILE", "windows_prompt.md")

# # ✅ FIX: required by prompt_loader
# PROMPT_FILE = LINUX_PROMPT_FILE

# # # ✅ FIX: required by ssh_client (VERY IMPORTANT)
# # SERVERS = [
# #     {
# #         "name": "server1",
# #         "host": SSH_HOST,
# #         "user": SSH_USER,
# #         "key":  SSH_KEY,
# #         # If using password instead of key, uncomment below:
# #         # "password": SSH_PASS,
# #     }
# # ]


# # ✅ FIX: required by ssh_client (VERY IMPORTANT)
# SERVERS = [
#     {
#         "name": "server1",
#         "host": os.getenv("SSH_HOST_1"),
#         "user": os.getenv("SSH_USER_1"),
#         "key":  SSH_PASS,  # Using password for server1``
#     },
# #     {
# #         "name": "server2",
# #         "host": os.getenv("SSH_HOST_2"),
# #         "user": os.getenv("SSH_USER_2"),
# #         "key":  SSH_KEY,
# #     }
# ]



import os
from dotenv import load_dotenv

load_dotenv()

# =====================================================
# AI SETTINGS
# =====================================================

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

AZURE_BASE_URL = "https://models.inference.ai.azure.com"

AI_MODEL = "gpt-4o-mini"

# =====================================================
# LINUX SSH
# =====================================================

SSH_HOST = os.getenv("SSH_HOST")
SSH_USER = os.getenv("SSH_USER")
SSH_PASS = os.getenv("SSH_PASS")

SSH_KEY = os.getenv("SSH_KEY")

# =====================================================
# WINDOWS (OPTIONAL)
# =====================================================

WIN_HOST = os.getenv("WIN_HOST")
WIN_USER = os.getenv("WIN_USER")
WIN_PASS = os.getenv("WIN_PASS")

WIN_PORT = int(
    os.getenv("WIN_PORT", "5985")
)

WIN_USE_SSL = (
    os.getenv("WIN_USE_SSL", "false")
    .lower() == "true"
)

# =====================================================
# PROMPTS
# =====================================================

LINUX_PROMPT_FILE = os.getenv(
    "LINUX_PROMPT_FILE",
    "prompt.md"
)

WINDOWS_PROMPT_FILE = os.getenv(
    "WINDOWS_PROMPT_FILE",
    "windows_prompt.md"
)

PROMPT_FILE = LINUX_PROMPT_FILE

# =====================================================
# SERVERS
# =====================================================

SERVERS = [
    {
        "name": "server1",

        "host": os.getenv("SSH_HOST_1"),

        "user": os.getenv("SSH_USER_1"),

        "password": os.getenv("SSH_PASS_1"),

        "key": os.getenv("SSH_KEY"),
    }
]