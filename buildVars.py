# -*- coding: UTF-8 -*-
# buildVars.py - variables used by SCons when building the addon.

def _(x):
    return x

# Add-on information variables
addon_info = {
    "addon_name": "YoutubePlus",
    "addon_version": "2026.11.29",
# Translators: Summary for this add-on
    "addon_summary": _("YouTubePlus"),
    # Translators: Long description to be shown for this add-on on add-on information from add-ons manager
    "addon_description": _("""YoutubePlus is an add-on for those who enjoy YouTube but find many web features difficult to access, such as reading comments or live chat.
We bring these features to you through the NVDA user interface in an accessible, shortcut-driven, and customizable format.
Users do not need to deal with API keys or link any personal data to the add-on.

Features:
• Follow your favorite channels and be certain you'll see every video they post, without being filtered out by YouTube's algorithm.
• A full Favorites system for videos, channels, and playlists, plus a Watch List for videos you want to watch later — with categories, sorting, and background updates to keep channel and playlist info current.
• Built-in search with saved search history, plus a Quick Search shortcut that searches instantly using selected text or clipboard content.
• Browse a channel's videos, shorts, streams, playlists, and podcasts directly, without leaving the accessible interface.
• Read comments and live chat replays, and follow a live chat as it happens: read it aloud in a separate voice of your choice, with alert sounds for Super Chats, Super Stickers and new channel members.
• Send a video's thumbnail straight to the Be My Eyes app for a live description (Be My Eyes must be installed)
• Download videos, audio, or subtitles (with multiple format options) for offline use.
• Supports multiple user profiles, with backup and restore built in."""),
    "addon_author": "NVDA_TH <nvdainth@gmail.com>, assisted by A.I.",
    "addon_url": "https://nvda.in.th/youtube-plus",
    "addon_docFileName": "readme.html",
    "addon_minimumNVDAVersion": "2025.1",
    "addon_lastTestedNVDAVersion": "2026.3",
    "addon_updateChannel": "stable",
    # Translators: What's new text for this add-on version, shown in NVDA's Add-on Store.
    # NOTE: content between the CHANGELOG markers below is auto-replaced by
    # scripts/sync_changelog.py using the latest "## " section of changelog.md.
    # Do not edit by hand; edit changelog.md instead and re-run the sync script.
    "addon_changelog": _(
        # CHANGELOG-START
        """### New Features and Improvements

* Choose the category when adding a video to **Favorite Videos** or the **Watch List**. A dialog asks which category to use (the last used one is preselected). Tick **Do not ask again** to always add to the main list, as before; the question can be turned back on with a new checkbox in the settings. Nothing is asked when you have no categories.
* Live chat: when automatic reading is off, an alert sound (Super Chat, Super Sticker, new member) is now followed by the message that triggered it, read in the chosen voice profile. The **Voice profile** setting is available when automatic reading or any alert sound is enabled.
* Live chat: the window can now hold up to 200,000 messages (default 50,000, previously 5,000 with a maximum of 20,000).
* All large lists (live chat, comments, chat replay, favorites, feed, search results) are now virtual lists, so they open and scroll quickly with thousands of items.
* A list cell with more than 511 characters now ends with "(more...)". Read the full text in the read-only box beside the list.
* **NVDA+End** (NVDA+Shift+End with the laptop layout) on a row of any list reports the position of the row, for example "23 of 67".
* The Subscription Feed refreshes in place when a background update finishes: no flicker, no repeated reading of the focused row, and each tab keeps the focus on the same video (or the next one if it was marked as seen). It only rebuilds its tabs when the categories change.
* NVDA no longer reads the focused row again when the live chat list receives new messages.
* Cookies: the cookie method now offers **Firefox (all containers)** and **Firefox (cookies outside containers only)**. Use the second one if you have several Firefox containers with YouTube cookies and sign-in fails. A new **Verify cookies** button in the settings checks that cookies can be read and that YouTube sign-in cookies are present.
* Video info, comments, chapters and similar commands are much faster: they no longer prepare YouTube's download formats. Downloads and subtitle downloads still do, using the bundled QuickJS runtime.
* yt-dlp warnings are now written to the NVDA log (each distinct warning once per session), so problems such as a missing JavaScript runtime are visible.
* The Subscription Feed update reuses one yt-dlp session for the whole run instead of one per channel and content type.
* The add-on no longer tracks the current page URL on every focus change; the URL is read only when a command needs it. This removes a hook that was shared with BrowserNav.

### Bug Fixes

* Fixed browser cookies never being used: the option was passed to yt-dlp under the wrong name, and yt-dlp could not see sqlite3 because it was imported before the library folders were set up. Chrome, Edge, Opera, Brave and Vivaldi were removed from the options, since their cookies cannot be read.
* Fixed an error when pressing Alt with some keys in the live chat window, and Ctrl+W now closes that window.
* Fixed Search History: after filtering, **Search Again** and **Remove** acted on the wrong entry.
* Fixed the log messages of a failed feed update, search and "clear all videos", which lost their error details, and a database connection left open when there were no subscribed channels.
* Fixed adding a video to a category other than the one shown moving the focus to an unrelated row.
* The hard-coded browser User-Agent was removed; yt-dlp now uses its own.

### Dependencies

* Updated yt-dlp to 2026.11.23.
* Added yt-dlp-ejs 0.8.0 and the QuickJS runtime so YouTube formats can be prepared for downloads."""
        # CHANGELOG-END
    ),
}

pythonSources = [
    "addon/globalPlugins",
]

i18nSources = [
    "buildVars.py",
    "addon/installTasks.py",
    "addon/globalPlugins/YoutubePlus/*.py",
]

docFiles = ["readme.html"]

tests = []
excludedFiles = []
baseLanguage = "en"
markdownExtensions = []