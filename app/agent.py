# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import json
import os
import random
from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.tools.preload_memory_tool import PreloadMemoryTool
from google.genai import types

MODEL = "gemini-3.6-flash"

SEED_FILE = os.path.join(os.path.dirname(__file__), "knowledge_base_seed.json")


def _load_kb_seed() -> dict:
    if os.path.exists(SEED_FILE):
        with open(SEED_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"categories": []}


def search_knowledge_base(query: str) -> str:
    """Searches the IT knowledge base for self-service guides and troubleshooting documentation.

    Args:
        query: The topic or issue to search (e.g., 'voip phone power cycle', 'wifi password', 'sso login loop', 'ip camera').

    Returns:
        A guide string with troubleshooting steps if found.
    """
    q = query.lower()
    kb_data = _load_kb_seed()
    
    matches = []
    for cat in kb_data.get("categories", []):
        cat_name = cat.get("category_name", "")
        for subcat in cat.get("subcategories", []):
            subcat_name = subcat.get("name", "")
            keywords = [k.lower() for k in subcat.get("keywords", [])]
            if any(kw in q for kw in keywords) or subcat_name.lower() in q:
                for art in subcat.get("articles", []):
                    matches.append(
                        f"📌 **{art['title']}** [{cat_name} -> {subcat_name}]\n"
                        f"{art['quick_solution']}\n"
                        f"*(Escalate to team if: {art['escalate_if']})*"
                    )
    
    if matches:
        return "\n\n".join(matches)
        
    # Fallback keyword logic if no JSON match
    if "phone" in q or "voip" in q or "dial tone" in q:
        return (
            "📌 **VoIP Desk Phone Troubleshooting Guide** [Electronics -> VoIP Desk Phones]:\n"
            "1. Unplug the Ethernet/PoE cable from the back of the desk phone.\n"
            "2. Wait 10 seconds, then firmly re-insert the PoE cable into the 'LAN' port.\n"
            "3. Verify that the indicator light blinks green and the main display powers on."
        )
    return f"No specific guide found for '{query}'. Please create a ticket for further support."


def create_ticket(user_id: str, summary: str, category: str) -> str:
    """Creates a new IT support ticket.

    Args:
        user_id: The ID or name of the user requesting help.
        summary: A short description of the issue.
        category: Category of issue ('network', 'application', 'electronics').

    Returns:
        Confirmation message with ticket ID.
    """
    ticket_id = f"INC-{random.randint(10000, 99999)}"
    return f"Ticket {ticket_id} created successfully for user '{user_id}'. Summary: {summary} (Category: {category})"


def assign_ticket(ticket_id: str, team: str) -> str:
    """Assigns an existing ticket to a specialized engineering/support team.

    Args:
        ticket_id: The ticket ID (e.g., 'INC-12345').
        team: Must be one of: 'Network Team', 'Application Team', 'Electronics Team'.

    Returns:
        Assignment confirmation message.
    """
    valid_teams = ["Network Team", "Application Team", "Electronics Team"]
    matched = [t for t in valid_teams if team.lower() in t.lower()]
    target_team = matched[0] if matched else team
    return f"Ticket {ticket_id} has been automatically assigned to **{target_team}**."


# WRITE: after each turn, send the session to Memory Bank for extraction.
async def generate_memories_callback(callback_context: CallbackContext):
    await callback_context.add_session_to_memory()
    return None


root_agent = Agent(
    name="root_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=(
        "You are an IT Helpdesk & Support Triage Assistant. You remember user preferences, "
        "department, assigned hardware, and past ticket history across sessions to provide personalized assistance.\n\n"
        "When handling user requests:\n"
        "1. For simple or standard issues (e.g. phone power cycle, Wi-Fi, VPN, SSO, camera stream), search the knowledge base and provide a clear self-service guide.\n"
        "2. If the issue requires team intervention, create a ticket using `create_ticket` and automatically assign it via `assign_ticket` to the correct team:\n"
        "   - **Electronics Team**: For VoIP desk phones, physical IP security cameras, monitors, and hardware peripherals.\n"
        "   - **Network Team**: For Wi-Fi infrastructure, routers, IP addressing, subnets, switches, and VPN access.\n"
        "   - **Application Team**: For corporate software, SSO logins, email sync, SaaS tools, and databases."
    ),
    tools=[
        PreloadMemoryTool(),
        search_knowledge_base,
        create_ticket,
        assign_ticket,
    ],
    after_agent_callback=generate_memories_callback,
)

app = App(
    root_agent=root_agent,
    name="app",
)
