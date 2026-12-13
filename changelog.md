## 2026.12.12

### Dependencies

* Updated yt-dlp to 2026.12.12.
* Updateed yt-dlp-ejs to 0.9.0.

## 2026.12.07

### New Features and Improvements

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
* Added yt-dlp-ejs 0.8.0 and the QuickJS runtime so YouTube formats can be prepared for downloads.

## 2026.10.26

### New Features and Improvements

* Added a **Voice profile** setting that lets you select an NVDA configuration profile for incoming live chat messages. Chat uses the selected profile's synthesizer, voice, rate, pitch, and volume, while NVDA's regular speech remains unchanged. A separate synthesizer runs alongside NVDA, allowing chat to use a different synthesizer (such as SAPI 5) without being interrupted by key presses or NVDA speech. Available when **Automatically speak incoming live chat** is enabled. Suggested by @MichalSuchy (#13).
* Added configurable sound alerts for Super Chats, Super Stickers, and new member events. Each event type can have its own alert sound, selected from the `.wav` files in the add-on's `sounds` folder. Alerts work independently of automatic chat speech.
* New member events now appear in the live chat window and exported chat. Super Chats, Super Stickers, and new member events are prioritized over regular messages and are no longer skipped during periods of heavy chat activity.
* Added a connection announcement when starting to monitor a live stream, replacing the progress sound as the only indication that the add-on is connecting to live chat.
* Search results can now be filtered by content type (videos, channels, or playlists), duration, upload date, and sort order. Filters can be combined.
* Search History now saves the filters used for each search, allowing **Search Again** to reproduce the same filtered results.
* Selecting a channel or playlist in search results now correctly opens, copies, and expands it instead of treating it as a video.
* Added a **Within channel** option to the search dialog for searching videos from a specific channel. Channel names are suggested from Search History, Favorite Channels, and Subscribed Channels. If the entered name doesn't match any suggestions, the add-on looks up the channel on YouTube and asks you to confirm the intended channel.
* Checkbox lists in the settings dialog and Manage Subscriptions now automatically select their first item.
* Added Vietnamese (`vi`) interface translation and documentation, contributed by @ninhhoang205.

### Bug Fixes

* Pressing **L** on a stream that is already being monitored now opens its live chat window without restarting the monitoring session.
* When switching to a different live stream while monitoring another, the add-on now asks for confirmation, offers to save the chat being replaced, and fully replaces the existing session. Previously, the old session could continue running alongside the new one, resulting in duplicate or mixed messages.
* Fixed URLs without a scheme (e.g. `youtube.com/watch?v=...` or `youtu.be/...`) failing across commands and **Add from clipboard** actions that read URLs from the clipboard. These URLs are now handled correctly even without an `https://` prefix.

### Dependencies

* Updated yt-dlp to 2026.10.26.

## 2026.9.3

### New Features

* Video downloads now merge separate video and audio streams via FFmpeg, since YouTube has dropped combined progressive streams for most videos. If FFmpeg isn't found on your system, YoutubePlus offers to install it automatically via winget with a single Yes/No prompt.
* Added a new "Download Quality and Format Options" section (Alt+D) in Settings, letting you set a preferred video quality (Best down to 360p), video container (MP4/MKV/WebM), audio quality when converting (Best down to 96 kbps), and audio format (keep the original, or convert to MP3, WAV, M4A/AAC, FLAC, Opus, or Vorbis).

### Improvements

* Fixed: after a background subscription feed update, the video list now reliably keeps (or regains) keyboard focus, instead of sometimes reloading correctly but leaving the list unresponsive to the keyboard until manually re-focused.

### Bug Fixes

* Fixed video downloads failing with a "Requested format is not available" error on most videos, caused by YouTube's removal of the combined video+audio formats this feature previously relied on.

### Translations

* Corrected and completed translations for Thai, Ukrainian, Russian, Spanish, and Brazilian Portuguese — including a number of pre-existing incorrect or missing translations found during this update, in addition to strings for the new features above.

## 2026.8.21

### Improvements

* "Describe Thumbnail" (NVDA+Y -> G) is now context-aware: it describes
  the channel avatar when the current page/URL is a channel, and the
  playlist cover when it's a playlist, in addition to the existing video
  thumbnail behavior on video pages.
* When Be My Eyes can't be launched (most likely because it isn't
  installed), YoutubePlus now offers to open its Microsoft Store page
  directly, instead of only reporting the error.

### New Features

* Added a "Describe Avatar (Be My Eyes)" button to the Favorite Channels
  panel.
* Added a "Describe Cover (Be My Eyes)" button to the Favorite Playlists
  panel.
  
  ## 2026.8.19

### New Features

* **Describe Thumbnail (Be My Eyes):** New action available from the video Action menu and as a selectable Quick Action — downloads the video's largest available thumbnail and sends it straight to the Be My Eyes app for a live AI/volunteer description, without leaving NVDA.
* Favorite Channels now automatically refresh channel name, subscriber count, and description in the background whenever you browse a favorited channel's content — no extra network requests needed.
* Favorite Playlists now also sync playlist title and channel/uploader name in the background (previously only video count was refreshed).
* Favorite Channels now show a "Last synced" timestamp above the channel description.

### Bug Fixes

* Fixed background channel updates being silently overwritten if the Favorites window was left open.
* Fixed channel list losing focus position after a background refresh.

### Dependencies

* Updated yt-dlp to v2026.8.19

### Translations

* Added Russian (ru) interface translation and documentation — contributed by nvda-ru

## 2026.7.7

### New Features

* Added right-click / Application key support in the Subscription Feed dialog — opens the same Action menu as the Action button, including the Unsubscribe option.

### Bug Fixes

* Fixed `[WinError 5] Access is denied` error when renaming a user profile — caused by SQLite connections opened with `with sqlite3.connect()` not being explicitly closed after the block exited, leaving file handles open on Windows.
* Fixed profile rename failing silently when the folder name used in `ProfileManagementDialog` did not match the casing used by `get_profile_path()` (`youtubePlus` vs `YoutubePlus`).

### Dependencies

* Updated yt-dlp to v2026.7.4

### Translations

* Added Brazilian Portuguese (pt_BR) interface translation and documentation — contributed by EdilbertoFonseca
* Added Spanish (es) interface translation and documentation — contributed by ana-giselle-ar86

## 2026.6.23

### New Features

* **Quick Search (Layer: Q):** New layer command that searches YouTube immediately using the currently selected text, or clipboard content if nothing is selected — no dialog required.
* **Search History:** Every search is now saved automatically. Access the full history via the new Search History tab in the Favorites window (Layer: Control+H). Actions available: re-run a search, remove individual entries, or clear all history.
* **Search box history dropdown:** The search field in the Search dialog is now a combo box — press Down arrow or Alt+Down to browse and reselect previous keywords without retyping.
* **Favorite Videos: category support:** The Video tab in the Favorites window now uses a split layout with a category tree on the left and a video list on the right. Users can create, rename, reorder, and delete categories to organize their saved videos. Items can be moved between categories using cut/copy/paste.
* **Watch List: category support:** The Watch List tab now has the same category system as the Video tab, with its own independent set of categories. The default node is labeled "Watch List".
* **Category keyboard shortcuts (Video & Watch List tabs):**
  * Control+= — Add new category
  * F2 — Rename selected category
  * Delete — Remove selected category (prompts whether to move items to the default node or delete them along with the category)
  * Control+Shift+Up / Control+Shift+Down — Reorder selected category
* **Separate context menus in Video & Watch List:** Right-click or Application key on the category tree shows a category management menu; on the video list shows the video Action menu.
* **Sort: current category only:** New checkbox in the Sort dialog — when checked, sorting applies only to the currently selected category, leaving other categories untouched.
* **Sort: apply permanently:** New checkbox in the Sort dialog — when checked, the sorted order is written to disk immediately. When unchecked, the sort is temporary and reverts on next reload.
* **Category delete: 3-way confirmation:** Deleting a category that still contains items now asks whether to move them to the default node or delete them along with the category, instead of always moving silently.

### Improvements

* **Cross-panel paste with category awareness:** Cut/copy/paste between the Video and Watch List tabs now places items into whichever category is currently selected in the destination tab. The clipboard is shared between both panels.
* **Unified codebase for Video and Watch List:** Both panels now share the same base architecture (`BaseVideoListPanel`), reducing code duplication significantly and ensuring new features apply to both tabs automatically.

## 2026.6.13

### Bug Fixes

- Fixed crash when expanding a playlist containing unavailable (private/deleted) videos — these now display as "[Unavailable video]"

## 2026.6.9

### New Features

* Added Playlists and Podcasts as browsable content types in channel views
* Added Load All button to remove fetch limit when browsing channel content
* New collection browser dialog for playlist/podcast content with expand-to-videos support
* Escape key now requires double-press to close dialogs that load content from YouTube, preventing accidental closure

### Bug Fixes

* Fixed Ctrl+W not closing Comments dialog
* Fixed URL copy returning wrong format for playlist items
* Fixed content type menu in Favorites Channel not passing correct parameters
* download progress dialog not appearing when downloading from the current page using the keyboard shortcut
* Fixed download progress dialog freezing when video info could not be retrieved (e.g. bot detection, geo-restricted 
* Fixed Manage Subscriptions dialog not reopening after saving changes
* Manage Subscriptions now auto-saves when switching channels or closing — Save button removed

### Dependencies

* Updated yt-dlp to v2026.6.9

## 2026.5.15

### New Features

* **Rename:** Added the ability to rename items in the Favorites dialog for better personal organization.
* **Sort in Favorites:** Added sort feature in all four Favorites tabs (Videos, Watch List, Channels, Playlists).
  * Supports temporary and permanent modes, with ascending/descending order.
  * Sort fields for Videos and Watch List: Title, Channel, Duration, Date Added, Upload Date.
  * Sort fields for Channels: Channel Name, Subscribers.
  * Sort fields for Playlists: Title, Channel, Video Count.
* **Upload Date column:** Added Upload Date display in Favorites Videos and Watch List.
* **Plain text subtitle export:** Added TXT format option for subtitle downloads — exports subtitle content as plain text without timecodes or formatting tags.

### Improvements

* **Dual-Architecture Support:** Added full compatibility for both NVDA 2025.x (32-bit/Python 3.11) and NVDA 2026.1+ (64-bit/Python 3.13). Libraries are now organized in separate `x64` and `x86` subfolders and loaded automatically based on the running NVDA version. For NVDA 2026.1+, the add-on also registers the library directory using `os.add_dll_directory` to ensure native DLL resolution works correctly under 64-bit Python.
* **Cookie extraction :** Improved cookie handling for the experimental Cook ie method — `cookies_from_browser` 
* **Cancelled download cleanup:** Leftover `.part` files from cancelled downloads are now automatically removed from the download folder.

### Bug Fixes

* Fixed subscription feed not restoring focus position after a background update.
* Fixed focus not restoring correctly in other Favorites tabs after marking a video as seen.
* Fixed duplicate success sound when displaying comments or live chat replay.
* Fixed Add to Watch List quick action not working due to a typo.
* Fixed Watch List items missing the `channel_url` field.

## 2026.3.19

### New Features

* Added subtitle download feature accessible from the Action menu, quick action, and YoutubePlus layer.
* Subtitle language selection dialog shows only languages that can actually be downloaded.
* Added subtitle format setting (SRT, VTT, TTML) in Settings.
* Added shortcut to open YoutubePlus settings directly from the YoutubePlus layer (NVDA+Y → Y).

### Dependencies

* Updated yt-dlp to v2026.3.19

## 2026.3.17

### New Features

* Added cut/copy/paste support in Favorites Videos and Watch List (Ctrl+X/C/V), including cross-list support between the two panels.
* Added cut/paste support in Favorites Channels and Favorites Playlists for reordering items within each list.
* Multi-select support in all four Favorites panels using Shift+Arrow.
* Search text is now preserved per tab when switching between tabs in the Favorites dialog.
* Added manual backup button in Settings to back up the active profile on demand.
* Added automatic daily backup triggered by the background subscription update worker.
* Added restore from backup in Settings with a submenu listing up to the last 5 backups by date.
* Backup files are stored in a dedicated folder and auto-rotated to keep only the 5 most recent.
* Added Ukrainian (uk) translation by Георгій Галас.

### Bug Fixes

* Fixed NVDA reading list items twice when opening the Favorites dialog or switching tabs.
* Fixed focus not returning to the correct position after clearing the search field in Favorites.
* Fixed Watch List not focusing the newly added item after adding.
* Fixed Add button using the wrong worker for Watch List.
* Fixed Live Chat Messages dialog showing the wrong video title after viewing other content.
* Fixed Live Chat search causing IndexError when the selected item is outside the filtered results range.
* Fixed Live Chat search not restoring the correct scroll position after clearing the search field.
* Fixed profile list in Settings incorrectly including the backups folder as a selectable profile.

### Dependencies

* Updated yt-dlp to v2026.3.13

## 2026.3.3

* **Core Engine Update:** Upgraded internal **yt-dlp to v2026.3.3** for enhanced video extraction performance and stability.

## 2026.2.28

### ✨ New Features

* **User Profiles:** Introduced a dedicated user profile system, allowing users to customize and save their preferences for a more personalized experience.
* **Quick Actions:** Added a new quick access menu to trigger frequently used functions instantly.
* **Full I18n Support:** Refactored the entire codebase to support Internationalization (I18n), enabling seamless translation via Gettext and supporting translator notes.

### 🛠️ Improvements & Fixes

* **Core Engine Update:** Upgraded internal **yt-dlp to v2026.2.21** for enhanced video extraction performance and stability.
* **Dependency Resolution:** Fixed critical internal import errors; the add-on is now fully self-contained and functions correctly without relying on other installed add-ons.
* **General Bug Fixes:** Resolved multiple bugs across various modules, including video list rendering. All features are now expected to be fully operational and stable.

## 2026.2.4

* update yt-dlp to latest 2026.2.4
* Removed potentially confusing commands from the input gesture settings.

## 2026.2.1

* update yt-dlp to latest 2026.1.31
* update some description format
* fix lost library

## 2026.1.31

* remove unuseful extractors from yt-dlp

## 2026.1.29

* update YT-DLP lib to latest version
* rewrite a read me file
* add new favorites category "watch list"
* remove cookies method

## 2025.12.12

* update YT-DLP to latest
* correct cookies mode

## 2025.9.26

* update yt-dlp to 2025.9.26
* clean up code for official release

## 2025.9.23

* update yt-dlp to 2025.9.23

## 2025.8.22

* initial release
