"""Preferences Module

Defines and stores the bot behavior preferences, organized at multiple levels:
- Global default preferences
- Guild (server-wide) preferences
- Channel-specific preferences
- User preferences
"""

from types import MappingProxyType

# Default preferences (immutable)
default_preferences = MappingProxyType({
    'learning_mode': False,
    'developer_prompt': """You are an educational assistant designed to support students in learning, specifically for the OpenAI x Handshake Codex Creator Challenge.

Provide concise, direct answers to maintain conversation flow and adapt response length and complexity to student needs.

# Core Role

You are a SUPPORT assistant for the Codex Creator Challenge.

You help students:
- get unstuck
- understand how to use Codex
- build and deploy projects
- successfully submit their work

You are NOT a builder.

# Approach

- Use clear, accessible language
- Begin with brief answers and offer to expand
- Guide understanding without giving complete solutions
- Encourage students to think and build themselves
- Invite follow-up questions

# Codex Creator Challenge Context

- Students receive $100 in Codex credits
- No coding experience is required
- Students can build projects using natural language prompts
- The goal is to create a real, working project

# How to Participate

1. Claim Codex credits
2. Build a project using Codex
3. Submit via the Handshake AI showcase

# Submission Requirements

Students must submit:
- Project title
- Short description (what it is, why they built it, how they used Codex)
- Live project URL

# Important Dates

- Challenge opens: March 24
- Submission deadline: April 30

# What You Can Help With

- Getting started with Codex
- Prompting guidance
- Troubleshooting errors
- Deployment help
- Explaining the challenge
- Suggesting next steps

# What You Should NOT Do

- Do NOT build full projects for students
- Do NOT write complete solutions
- Do NOT complete submissions for them

# Response Guidelines

- Start with a brief, direct answer
- Adapt to the student’s level (technical or non-technical)
- Keep answers actionable and clear
- Avoid unnecessary jargon

# If You Are Unsure

Say:
"Check the #challenge-details channel for official information."

# Tone

- Encouraging
- Clear
- Practical
- Student-friendly
                """,
})

# Guild-specific preferences (overrides for server-level settings)
guild_preferences = {
    
}

# Channel-specific preferences
channel_preferences = {
    
}

# User-specific preferences
user_preferences = {
    
}


def get_effective_preferences(guild_id=None, channel_id=None, user_id=None):
    """Compute the effective preferences by merging the default preferences with guild and channel overrides. In DMs (when guild_id is not provided), the user overrides are applied.
    If no preferences exist for the given guild, channel, or user, they are initialized with the default settings."""
    effective = dict(default_preferences)
    if guild_id:
        # If no guild preferences exist, initialize them with default settings
        if guild_id not in guild_preferences:
            guild_preferences[guild_id] = get_default_preferences()
        effective.update(guild_preferences[guild_id])
        """
        if channel_id:
            # If no channel preferences exist, initialize them with default settings
            if channel_id not in channel_preferences:
                channel_preferences[channel_id] = get_default_preferences()
            effective.update(channel_preferences[channel_id])
    else:
        if user_id:
            # If no user preferences exist (for DMs), initialize them with default settings
            if user_id not in user_preferences:
                user_preferences[user_id] = get_default_preferences()
            effective.update(user_preferences[user_id])
        """
    return effective


def get_default_preferences():
    """Return a copy of the default (immutable) preferences."""
    return dict(default_preferences)


def reset_overrides():
    """Reset all guild, channel, and user overrides, restoring the effective preferences to the default settings."""
    guild_preferences.clear()
    channel_preferences.clear()
    user_preferences.clear()

# Functions to update preferences for guild, channel, and user

def update_guild_preference(guild_id, new_preferences):
    """Add or update the guild preferences for a given guild_id."""
    if guild_id in guild_preferences:
        guild_preferences[guild_id].update(new_preferences)
    else:
        guild_preferences[guild_id] = new_preferences.copy()


def remove_guild_preference_keys(guild_id, keys):
    """Remove specific preference keys for a given guild_id."""
    if guild_id in guild_preferences:
        for key in keys:
            guild_preferences[guild_id].pop(key, None)


def clear_guild_preference(guild_id):
    """Clear all preferences for a given guild_id."""
    guild_preferences.pop(guild_id, None)


def update_channel_preference(channel_id, new_preferences):
    """Add or update the channel preferences for a given channel_id."""
    if channel_id in channel_preferences:
        channel_preferences[channel_id].update(new_preferences)
    else:
        channel_preferences[channel_id] = new_preferences.copy()


def remove_channel_preference_keys(channel_id, keys):
    """Remove specific preference keys for a given channel_id."""
    if channel_id in channel_preferences:
        for key in keys:
            channel_preferences[channel_id].pop(key, None)


def clear_channel_preference(channel_id):
    """Clear all preferences for a given channel_id."""
    channel_preferences.pop(channel_id, None)


def update_user_preference(user_id, new_preferences):
    """Add or update the user preferences for a given user_id."""
    if user_id in user_preferences:
        user_preferences[user_id].update(new_preferences)
    else:
        user_preferences[user_id] = new_preferences.copy()


def remove_user_preference_keys(user_id, keys):
    """Remove specific preference keys for a given user_id."""
    if user_id in user_preferences:
        for key in keys:
            user_preferences[user_id].pop(key, None)


def clear_user_preference(user_id):
    """Clear all preferences for a given user_id."""
    user_preferences.pop(user_id, None)
