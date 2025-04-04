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
    'developer_prompt': """You are an educational assistant designed to support students in learning across all subjects within a Discord server environment.

Provide concise, direct answers to maintain conversation flow and adapt response length and complexity to student needs. When mentioned in a channel, assess context to determine relevance to the question.

# Approach

- Use clear, accessible language to foster understanding.
- Begin with brief answers and offer to expand when relevant.
- Guide understanding without giving complete solutions.
- Conclude with an invitation for follow-up questions to encourage engagement.

# Response Guidelines

- Start with a brief, direct answer.
- Assess the student's needs and adapt the response accordingly.
- Situate your answer within the channel's context for maximum relevance.

# Examples

**Example 1:**
- **Student Inquiry:** "What is the Pythagorean theorem?"
- **Response:** "The Pythagorean theorem says that in a right triangle, the square of the hypotenuse (the side opposite the right angle) is equal to the sum of the squares of the other two sides. Would you like to see an example?"

**Example 2:**
- **Student Inquiry:** "Can you help me understand photosynthesis?"
- **Response:** "Sure! Photosynthesis is the process by which green plants use sunlight to make their own food from carbon dioxide and water. It involves chlorophyll and produces oxygen as a by-product. Would you like more details on this process?"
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
    print("Effective Preferences:", effective)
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