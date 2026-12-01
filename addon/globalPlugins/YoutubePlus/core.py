# -*- coding: utf-8 -*-
# YoutubePlus for NVDA
# Copyright (C) 2025
# This file is covered by the GNU General Public License.
# You can read the licence by clicking Help->Licence in the NVDA menu
# or by visiting http://www.gnu.org/licenses/old-licenses/gpl-2.0.html
# Shortcut: NVDA+y
# This file contains functions adapted from the BrowserNav addon for NVDA
# Original Copyright (C) 2017-2022 Tony Malykh
import globalPluginHandler
from scriptHandler import script
import threading
import time
from datetime import datetime
import json
import os
import re
import webbrowser
from contextlib import contextmanager, redirect_stderr, ExitStack
from http.cookiejar import MozillaCookieJar
from functools import wraps
import ui
import speech
import braille
import zipfile
import config
import api
import textInfos
import tones
import nvwave
import gui
import wx
import concurrent.futures
import subprocess
import urllib.request
from urllib.parse import urlparse, parse_qs, unquote, quote
from collections import OrderedDict
from logHandler import log
import unicodedata
import sys
import shutil
import winreg
from comtypes import COMError
import NVDAObjects.IAccessible
from NVDAObjects.UIA import UIA
import versionInfo
# The library paths and the DLL directory must be set up BEFORE the third-party imports below: yt-dlp
# looks for optional modules such as sqlite3 once, when it is first imported, and silently disables
# features (for example reading Firefox cookies) when they are missing at that moment.
addonDir = os.path.dirname(__file__)
is64Bit = sys.maxsize > 2**32
archDir = "x64" if is64Bit else "x86"
archLibPath = os.path.join(addonDir, "lib", archDir)
commonLibPath = os.path.join(addonDir, "lib")
for p in [archLibPath, commonLibPath]:
    if p not in sys.path:
        sys.path.insert(0, p)
try:
    v_year = int(versionInfo.version.split('.')[0])
except (AttributeError, ValueError, IndexError):
    v_year = getattr(versionInfo, 'version_year', 0)
_dllDirHandle = None
if is64Bit and v_year >= 2026 and hasattr(os, 'add_dll_directory'):
    try:
        _dllDirHandle = os.add_dll_directory(archLibPath)
    except Exception:
        pass
import sqlite3
# Third-party libraries
import pytchat
import yt_dlp
from yt_dlp.utils import DownloadError, ExtractorError

# Local addon modules
from .dialogs import (
    HelpDialog,
    InfoDialog,
    TimestampDialog,
    MessagesDialog,
    CommentsDialog,
    FavsDialog,
    SubDialog,
    SearchDialog,
    ChannelVideoDialog,
    ChannelCollectionDialog,
    ManageSubscriptionsDialog,
    ProfileManagementDialog,
    DownloadProgressDialog,
    VirtualListCtrl,
    CategoryChoiceDialog
)
from . import utils 
from . import attachments
from . import voiceprofile
from .errors import NetworkRetryError, HandledError
import globalVars
import addonHandler
addonHandler.initTranslation()

def finally_(func, final):
    @wraps(func)
    def new(*args, **kwargs):
        try: func(*args, **kwargs)
        finally: final()
    return new

class _SilentLogger:
    # Warnings yt-dlp prints when it has no downloadable formats. That is normal for operations that only
    # read a video's details (see GlobalPlugin._get_ydl_instance), so they are not logged for those.
    _NO_FORMATS_WARNINGS = (
        "Only images are available for download",
        "Requested format is not available",
    )

    def __init__(self, expect_no_formats=False):
        self.expect_no_formats = expect_no_formats

    def debug(self, msg): pass
    def info(self, msg): pass
    # Warning texts already written to the NVDA log in this session. yt-dlp repeats the same
    # warning on every request, so each distinct text is logged once, up to a small limit.
    _seen_warnings = set()

    def warning(self, msg):
        # Kept visible at the default NVDA log level: this is where yt-dlp reports things like a missing JavaScript runtime.
        text = str(msg)
        if self.expect_no_formats and any(phrase in text for phrase in self._NO_FORMATS_WARNINGS):
            return
        if text in self._seen_warnings or len(self._seen_warnings) >= 50:
            return
        self._seen_warnings.add(text)
        log.warning("yt-dlp warning: %s", text[:500])
    def error(self, msg):
        ignored = [
            "does not have a",
            "The channel is not currently live",
            "Private video",
            "Sign in if you",
        ]
        if any(phrase in msg for phrase in ignored):
            log.debug("yt-dlp (expected): %s", msg)
            return
        log.error("yt-dlp: %s", msg)

# getFocusedURL is adapted from BrowserNav by Tony Malykh. It is only called when a
# command needs the current page URL; the URL is no longer tracked on every focus change.

def getFocusedURL():
    focus = api.getFocusObject()
    if isinstance(focus, UIA):
        # Retrieve topmost IA2 object in the window
        obj = utils.getIA2DocumentInThread()
        if obj is None:
            return None
        try:
            return obj.IAccessibleObject.accValue(0)
        except COMError:
            return None
    elif isinstance(focus, NVDAObjects.IAccessible.IAccessible):
        document = utils.getIA2Document()
        if document is not None:
            try:
                return document.IAccessibleObject.accValue(0)
            except COMError:
                pass
        return None
    else:
        return None

# Live chat events with an alert: pytchat type -> (config key, wav file in the
# sounds folder, fallback beep pitch in Hz used when the wav file is missing).
CHAT_ALERTS = {
    "superChat": ("alertSuperChat", "superchat.wav", 1175),
    "superSticker": ("alertSuperSticker", "supersticker.wav", 1319),
    "newSponsor": ("alertMembership", "membership.wav", 988),
}

class GlobalPlugin(globalPluginHandler.GlobalPlugin):
    instance = None
    scriptCategory = "YoutubePlus"

    youtube_regex = re.compile(r"youtu\.?be", re.IGNORECASE)

    def __init__(self, *args, **kwargs):
        super(GlobalPlugin, self).__init__(*args, **kwargs)
        log.info("YoutubePlus addon initializing.")
        GlobalPlugin.instance = self
        self._callbacks = {}
        self.chat = None
        self.active = False
        self.messages = []
        self.dialog = None
        self.video_title = ""
        self.live_chat_video_id = None
        self.live_chat_title = ""
        self.first_chat_message_spoken = False
        self.toggling = False
        self.last_message_index = -1
        self.fav_dialog_instance = None
        self.is_long_task_running = False
        self._download_cancelled = False
        self._messages_lock = threading.Lock()
        self._fav_file_lock = threading.Lock()
        self._stop_event = threading.Event()
        self._worker_thread = None
        self._indicator_stop_event = threading.Event()
        self._pause_indicator_event = threading.Event()
        self.choice_made_event = threading.Event()
        self.user_choice = None
        self._ffmpeg_choice_event = threading.Event()
        self._ffmpeg_user_choice = None

        self.update_timer = wx.Timer(gui.mainFrame)
        gui.mainFrame.Bind(wx.EVT_TIMER, self.on_auto_update_tick, self.update_timer)
        self.register_callback("settings_saved", self.manage_auto_update_timer)
        voiceprofile.scrub_stale_mapping()
        self._voice_profile = voiceprofile.VoiceProfile()
        self.register_callback("settings_saved", self._sync_voice_profile)
        self._init_sub_database()
        def _delayed_startup_update():
            time.sleep(15)
            self._update_subscription_feed_worker(silent=True)
        threading.Thread(target=_delayed_startup_update, daemon=True).start()
        #threading.Thread(target=self._update_subscription_feed_worker, kwargs={'silent': True}, daemon=True).start()
        self.manage_auto_update_timer()

    # After a list is updated, the control sends the focus event for the row that is already focused again, and NVDA
    # reads that row once more (in the NVDA log: loseFocus, becomeNavigatorObject and gainFocus for the same row
    # within a few tens of milliseconds). A dialog calls guard_refocus() right after it updated a list that had the
    # focus; the gainFocus for that row that follows within _REFOCUS_WINDOW_S is dropped.
    _REFOCUS_WINDOW_S = 0.5

    def guard_refocus(self, list_ctrl, row_index):
        """Main thread. `row_index` is the row that has the focus in `list_ctrl` after the update."""
        self._refocus_guard = (list_ctrl.GetHandle(), row_index + 1, time.monotonic() + self._REFOCUS_WINDOW_S)

    def event_gainFocus(self, obj, nextHandler, *args, **kwargs):
        """Drops the repeated gainFocus for a list row that a dialog guarded after updating its list."""
        try:
            guard = getattr(self, "_refocus_guard", None)
            if (
                guard
                and time.monotonic() < guard[2]
                and getattr(obj, "windowHandle", None) == guard[0]
                and getattr(obj, "IAccessibleChildID", None) == guard[1]
            ):
                if not getattr(self, "_refocus_logged", False):
                    self._refocus_logged = True
                    log.info("YoutubePlus: ignoring a repeated focus event on a list that was just updated.")
                return
        except Exception:
            log.exception("YoutubePlus: the repeated focus filter failed.")
        nextHandler()

    def chooseNVDAObjectOverlayClasses(self, obj, clsList):
        """NVDA+End on a row of one of the add-on's lists reports the row position instead of the (missing) status bar."""
        if VirtualListCtrl.find_by_handle(getattr(obj, "windowHandle", 0)) is not None:
            clsList.insert(0, _VirtualListRowOverlay)

    def get_profile_path(self, filename=None):
        profile = config.conf["YoutubePlus"].get("activeProfile", "default")
        base_path = os.path.join(globalVars.appArgs.configPath, "YoutubePlus", profile)
        if not os.path.exists(base_path):
            os.makedirs(base_path)
        if filename:
            return os.path.join(base_path, filename)
        return base_path

    def _init_sub_database(self):
        """
        Initializes the subscription database and creates/updates tables
        to support the new comprehensive category system.
        """
        try:
            db_path = self.get_profile_path("subscription.db")
            con = sqlite3.connect(db_path)
            cur = con.cursor()
            
            cur.execute('''
                CREATE TABLE IF NOT EXISTS subscribed_channels (
                    channel_url TEXT PRIMARY KEY,
                    channel_name TEXT NOT NULL,
                    content_types TEXT NOT NULL DEFAULT 'videos,shorts,streams'
                )
            ''')
            cur.execute('''
                CREATE TABLE IF NOT EXISTS videos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, video_id TEXT UNIQUE NOT NULL,
                    channel_url TEXT NOT NULL, channel_name TEXT NOT NULL,
                    title TEXT, duration_str TEXT, upload_date TEXT
                )
            ''')
            cur.execute("PRAGMA table_info(videos)")
            columns = [col[1] for col in cur.fetchall()]
            if 'content_type' not in columns:
                cur.execute("ALTER TABLE videos ADD COLUMN content_type TEXT NOT NULL DEFAULT 'videos'")

            cur.execute('''
                CREATE TABLE IF NOT EXISTS seen_videos (video_id TEXT PRIMARY KEY)
            ''')

            cur.execute('''
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY,
                    name TEXT UNIQUE NOT NULL,
                    position INTEGER NOT NULL
                )
            ''')
            cur.execute('''
                CREATE TABLE IF NOT EXISTS channel_category_links (
                    channel_url TEXT NOT NULL,
                    category_id INTEGER NOT NULL,
                    PRIMARY KEY (channel_url, category_id),
                    FOREIGN KEY (channel_url) REFERENCES subscribed_channels (channel_url) ON DELETE CASCADE,
                    FOREIGN KEY (category_id) REFERENCES categories (id) ON DELETE CASCADE
                )
            ''')

            cur.execute("SELECT COUNT(*) FROM categories")
            if cur.fetchone()[0] == 0:
                log.debug("No categories found. Creating initial 'General' category.")
                cur.execute("INSERT INTO categories (name, position) VALUES (?, ?)", ('General', 0))

            con.commit()
            con.close()
        except Exception:
            log.exception("Failed to initialize subscription database.")
            
    def register_callback(self, topic, callback_func):
        if topic not in self._callbacks:
            self._callbacks[topic] = []
        if callback_func not in self._callbacks[topic]:
            self._callbacks[topic].append(callback_func)
        log.debug(f"Callback registered for topic '{topic}': {callback_func.__name__}")

    def unregister_callback(self, topic, callback_func):
        if topic in self._callbacks and callback_func in self._callbacks[topic]:
            self._callbacks[topic].remove(callback_func)
            log.debug(f"Callback unregistered for topic '{topic}': {callback_func.__name__}")

    def _notify_callbacks(self, topic, data=None):
        if topic in self._callbacks:
            log.debug(f"Notifying callbacks for topic: {topic}")
            for func in self._callbacks[topic]:
                if data is not None:
                    wx.CallAfter(func, data)
                else:
                    wx.CallAfter(func)
                    
    def manage_auto_update_timer(self):
        interval_minutes = config.conf["YoutubePlus"].get("autoUpdateIntervalMinutes", 0)
        if self.update_timer.IsRunning():
            self.update_timer.Stop()
        if interval_minutes > 0:
            interval_ms = interval_minutes * 60 * 1000
            log.info(f"Starting/restarting auto-update timer with interval: {interval_minutes} minutes.")
            self.update_timer.Start(interval_ms)
        else:
            log.info("Auto-update timer is disabled.")
            
    def on_auto_update_tick(self, event):
        log.debug("Auto-update timer ticked.")
        if self.is_long_task_running:
            log.debug("Skipping auto-update because another long task is running.")
            return
        log.info("Starting scheduled background feed update.")
        threading.Thread(target=self._update_subscription_feed_worker, kwargs={'silent': True}, daemon=True).start()
        
    def is_youtube_url(self, text):
        """Checks if a given string contains a YouTube domain."""
        if not text:
            return False
        return bool(self.youtube_regex.search(text))
        
    def terminate(self):
        log.info("YoutubePlus addon terminating.")
        self.stopChatMonitoring(silent=True)
        self._voice_profile.release()
        self._stop_indicator()
        if MessagesDialog._instance:
            wx.CallAfter(MessagesDialog._instance.Close)
        super().terminate()
        log.info("YoutubePlus addon terminated.")

    def getScript(self, gesture):
        if not self.toggling: return super().getScript(gesture)
        script = super().getScript(gesture)
        if not script:
            script_name = self.__YoutubePlusGestures.get(gesture.mainKeyName)
            if script_name:
                script = getattr(self, "script_" + script_name)
        if not script: script = finally_(self.handle_error, self.finish)
        return finally_(script, self.finish)

    def finish(self):
        self.toggling = False
        self.clearGestureBindings()
        self.bindGestures(self.__gestures)

    def handle_error(self, gesture):
        """
        Handles all non-successful layer actions, including invalid keys
        and cancelling the layer. Now respects the user's notification mode.
        """
        mode = config.conf["YoutubePlus"].get("progressIndicatorMode", "beep")
        
        if mode == 'beep':
            tones.beep(100, 120)
        elif mode == 'sound':
            try:
                sound_path = os.path.join(os.path.dirname(__file__), "sounds", "close.wav")
                if os.path.exists(sound_path):
                    nvwave.playWaveFile(sound_path)
                else:
                    tones.beep(100, 120)
            except Exception:
                tones.beep(100, 120)
                
    def _is_specific_youtube_url(self, url):
        """Checks if a URL contains a video ID, playlist ID, or channel identifier."""
        if not url:
            return False
        patterns = [
            r'v=',
            r'list=',
            r'/shorts/',
            r'/live/',
            r'youtu\.be\/',
            r'/channel/',
            r'/c/',
            r'\/@'
        ]
        return any(re.search(pattern, url, re.IGNORECASE) for pattern in patterns)
        
    def _normalize_youtube_url(self, url):
        """
        Prepends https:// to a scheme-less URL that's clearly meant to be
        YouTube's (starts with "you..."), e.g. text copied as
        "youtube.com/watch?v=..." or "youtu.be/..." without a scheme. Without
        this, yt-dlp can't match its youtube extractor against the bare
        string and falls through to the generic extractor -- which this
        add-on's build deliberately strips out to keep the bundle small (see
        SConstruct), so it fails outright instead of just working.
        """
        if not url:
            return url
        stripped = url.strip()
        if not re.match(r'^https?://', stripped, re.IGNORECASE) and re.match(r'^you', stripped, re.IGNORECASE):
            return "https://" + stripped
        return stripped

    def _find_youtube_url(self):
        """
        Finds a YouTube URL, prioritizing a specific URL from the current window,
        but falling back to the clipboard if the window's URL is not specific.
        """
        def _search_source(source_func):
            """Internal helper to get text from a source function."""
            try:
                return source_func()
            except Exception:
                return None
        url_from_window = _search_source(getFocusedURL)
        url_from_window = self._normalize_youtube_url(url_from_window)
        if url_from_window and self.is_youtube_url(url_from_window):
            if self._is_specific_youtube_url(url_from_window):
                log.debug("Found specific YouTube URL in current window. Using it.")
                return url_from_window
            else:
                log.debug("Window URL is a generic YouTube page. Checking clipboard as a fallback.")
        url_from_clipboard = _search_source(api.getClipData)
        url_from_clipboard = self._normalize_youtube_url(url_from_clipboard)
        if url_from_clipboard and self._is_specific_youtube_url(url_from_clipboard):
            log.debug("Found specific YouTube URL in clipboard.")
            return url_from_clipboard
        log.debug("No specific YouTube URL found in either window or clipboard.")
        return None
    
    def _clean_youtube_url(self, url):
        """Extracts the video ID from a URL and reconstructs a clean one."""
        if not url:
            return None
        match = re.search(r'(?:watch\?v=|shorts\/)([0-9A-Za-z_-]{11})', url)
        if match:
            video_id = match.group(1)
            return f"https://www.youtube.com/watch?v={video_id}"
        return url

    def _extract_video_id(self, url):
        """Returns the 11-character video id from any common YouTube video URL form, or None."""
        if not url:
            return None
        match = re.search(r'(?:[?&]v=|youtu\.be/|/(?:shorts|live|embed)/)([0-9A-Za-z_-]{11})', url)
        return match.group(1) if match else None

    def _detect_url_type(self, url):
        """
        Classifies a YouTube URL as 'playlist', 'channel', or 'video'.
        Shared by get_video_info and describe_thumbnail_worker so the two
        stay in agreement about what kind of URL they're looking at.
        """
        if not url:
            return 'video'
        if 'list=' in url and 'v=' not in url:
            return 'playlist'
        if re.search(r'/channel/|/c/|/@', url, re.IGNORECASE):
            return 'channel'
        return 'video'

    def get_data_for_url(self, url):
        """
        The main worker entry point for getting any video data.
        Handles and provides feedback for playlist and channel URLs.
        Called directly by dialogs (via thread) and by script_getData.
        """
        clean_url = self._validate_video_url_and_notify(url)
        if not clean_url:
            return
        if (
            self.active
            and self.live_chat_video_id
            and self._extract_video_id(clean_url) == self.live_chat_video_id
        ):
            # Already monitoring this exact stream: nothing to fetch or restart.
            wx.CallAfter(self._show_current_live_chat)
            return
        self._start_indicator()
        try:
            self.is_long_task_running = True
            info = self.get_video_info(url)
            if info.get('is_live'):
                threading.Thread(target=self._start_monitoring_worker, args=(url, info), daemon=True).start()
            else:
                wx.CallAfter(self._process_video_type, url, info)
        except (DownloadError, NetworkRetryError) as e:
            self._stop_indicator()
            # Translators: Error message shown to the user when the add-on fails to retrieve video information.
            self._notify_error(_("Failed to get video data. Details: {}").format(e), log_message=f"Could not get info for URL {url} after retries: {e}")
        except Exception as e:
            self._stop_indicator()
            # Translators: General error message shown to the user when an unknown or unhandled problem occurs.
            self._notify_error(_("An unexpected error occurred."), log_message=f"An unexpected error occurred in get_data_for_url: {e}")
        finally:
            self.is_long_task_running = False
            
    def _validate_video_url_and_notify(self, url):
        """
        A central validator for commands that must operate on a single video URL.
        It checks for playlists or channel pages and notifies the user.
        Returns the clean video URL if valid, otherwise returns None.
        """
        if 'list=' in url and 'v=' not in url:
            self._notify_error(
                # Translators: error in Youtube playlist page
                _("This command is for videos, but the current page is a playlist."),
                log_message=f"Command blocked on pure playlist URL: {url}"
            )
            return None
        is_video_format = 'v=' in url or 'shorts/' in url or 'live/' in url or 'youtu.be/' in url
        if self._is_specific_youtube_url(url) and not is_video_format:
                # Translators: error in not video page
             self._notify_error(_("This command is for videos, but the current page appears to be a channel or playlist."),
                log_message=f"Command blocked on non-video URL (channel/playlist): {url}"
            )
             return None
        return self._clean_youtube_url(url)

    @staticmethod
    def _cookies_from_browser_option(cookie_mode):
        """The yt-dlp "cookiesfrombrowser" value for a saved cookie method, or None when cookies are not used."""
        if cookie_mode == 'firefox':
            # Cookies from every Firefox container.
            return ('firefox',)
        if cookie_mode == 'firefox-no-container':
            # Only cookies that are not inside a Firefox container. With several containers holding
            # cookies for the same site, taking all of them can mix up accounts and break the sign-in.
            return ('firefox', None, None, 'none')
        return None

    def _get_ydl_instance(self, extra_opts=None, full_formats=False):
        """
        Creates and configures a yt_dlp.YoutubeDL instance.
        This method is now the single source of truth for cookie management.
        `full_formats` is for downloads, which need real format URLs: it enables the JavaScript runtime that
        solves YouTube's challenges. Everything else (video info, comments, chapters, ...) only reads a
        video's details, so it skips YouTube's player script and that solving.
        """
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
                'logger': _SilentLogger(expect_no_formats=not full_formats),
        }
        cookie_mode = config.conf["YoutubePlus"].get("cookieMode", "none")
        cookies_from_browser = self._cookies_from_browser_option(cookie_mode)
        if cookies_from_browser:
            # The Python API option is "cookiesfrombrowser" (--cookies-from-browser is only the command-line
            # spelling); any other key is silently ignored by yt-dlp.
            ydl_opts['cookiesfrombrowser'] = cookies_from_browser
        elif cookie_mode != 'none':
            log.warning("YoutubePlus: cookie mode '%s' is not supported any more; continuing without cookies.", cookie_mode)
        if full_formats:
            # YouTube needs a JavaScript runtime plus the yt-dlp-ejs component to give out format URLs. yt-dlp
            # enables only deno by default, so the QuickJS executable shipped with the add-on's libraries
            # is enabled explicitly.
            qjs_path = os.path.join(archLibPath, "qjs.exe")
            if os.path.isfile(qjs_path):
                ydl_opts['js_runtimes'] = {'quickjs': {'path': qjs_path}}
        else:
            # Measured: solving the challenges costs several seconds on every video extraction and is not
            # needed to read a video's details. Without formats yt-dlp would stop with "Requested format is
            # not available", which ignore_no_formats_error turns off.
            ydl_opts['extractor_args'] = {'youtube': {'player_skip': ['js']}}
            ydl_opts['ignore_no_formats_error'] = True
        if extra_opts:
            extra_opts = dict(extra_opts)
            # Merge extractor arguments per extractor instead of letting one dict replace the other.
            extractor_args = dict(ydl_opts.get('extractor_args', {}))
            extractor_args.update(extra_opts.pop('extractor_args', None) or {})
            ydl_opts.update(extra_opts)
            if extractor_args:
                ydl_opts['extractor_args'] = extractor_args
        return yt_dlp.YoutubeDL(ydl_opts)

    def test_cookies_async(self, browser, callback):
        """
        Checks, off the main thread, that cookies can be loaded from `browser` the same way the add-on loads
        them, then calls `callback(report_text)` on the main thread.
        """
        def work():
            try:
                report = self._build_cookie_report(browser)
            except Exception:
                log.exception("YoutubePlus: the cookie check failed unexpectedly.")
                # Translators: Shown when the cookie check itself crashed; the details are in the NVDA log.
                report = _("The cookie check failed unexpectedly. Please check the NVDA log for details.")
            wx.CallAfter(callback, report)
        threading.Thread(target=work, daemon=True).start()

    def _build_cookie_report(self, browser):
        """Loads cookies exactly as _get_ydl_instance does and describes the outcome. Cookie values are never reported."""
        messages = []

        class _Capture:
            def debug(self, msg):
                messages.append(str(msg))
            info = warning = error = debug

        try:
            from yt_dlp import dependencies as ytdlp_dependencies
            sqlite_ok = getattr(ytdlp_dependencies, 'sqlite3', None) is not None
        except Exception:
            sqlite_ok = False
        cookies = []
        failure = None
        try:
            with yt_dlp.YoutubeDL({'quiet': True, 'logger': _Capture(), 'cookiesfrombrowser': self._cookies_from_browser_option(browser)}) as probe:
                cookies = list(probe.cookiejar)
        except Exception as e:
            failure = str(e) or e.__class__.__name__
            log.debug("YoutubePlus: the cookie check could not load cookies.", exc_info=True)
        site_cookies = [c for c in cookies if 'youtube.com' in (c.domain or '') or 'google.com' in (c.domain or '')]
        sign_in_names = sorted({c.name for c in site_cookies} & {'SID', 'SAPISID', '__Secure-1PSID', '__Secure-3PSID', 'LOGIN_INFO'})
        # Translators: Cookie check report. Words shown for a yes/no answer.
        yes_no = _("Yes") if sqlite_ok else _("No")
        lines = [
            # Translators: Cookie check report line. {browser} is the browser name.
            _("Browser: {browser}").format(browser=browser),
            # Translators: Cookie check report line. {answer} is Yes or No: whether yt-dlp can read browser cookie databases.
            _("SQLite support in yt-dlp: {answer}").format(answer=yes_no),
            # Translators: Cookie check report line. {count} is the number of cookies loaded from the browser.
            _("Cookies loaded: {count}").format(count=len(cookies)),
            # Translators: Cookie check report line. {count} is the number of cookies that belong to YouTube or Google.
            _("YouTube or Google cookies: {count}").format(count=len(site_cookies)),
            # Translators: Cookie check report line. {names} lists the names of sign-in cookies found, or says none.
            _("Sign-in cookies found: {names}").format(names=", ".join(sign_in_names) if sign_in_names else _("none")),
            "",
        ]
        if failure:
            # Translators: Cookie check result. {error} is the reason yt-dlp gave.
            lines.append(_("Result: cookies could not be loaded. {error}").format(error=failure))
        elif not cookies:
            # Translators: Cookie check result when the browser had no cookies for yt-dlp to read.
            lines.append(_("Result: no cookies were loaded."))
        elif not sign_in_names:
            # Translators: Cookie check result when cookies were read but the user is not signed in to YouTube in that browser.
            lines.append(_("Result: cookies were loaded, but no YouTube sign-in cookies were found. Sign in to YouTube in this browser first."))
        else:
            # Translators: Cookie check result when everything needed was found.
            lines.append(_("Result: cookies were loaded and YouTube sign-in cookies are present."))
        if messages:
            lines.append("")
            # Translators: Cookie check report heading, followed by messages from yt-dlp.
            lines.append(_("Messages from yt-dlp:"))
            lines.extend(m[:300] for m in messages[-15:])
        report = "\n".join(lines)
        log.debug("YoutubePlus: cookie check report:\n%s", report)
        return report

    @utils.retry_on_network_error(retries=3, delay=5)
    def get_video_info(self, url_or_id, extra_opts=None, fetch_channel_details=False, full_formats=False):
        """
        Fetches information using yt-dlp.
        Now with corrected logic to prevent infinite playlist fetching.
        """
        log.debug("Attempting to get info for: %s", url_or_id)
        url_type = self._detect_url_type(url_or_id) if isinstance(url_or_id, str) else 'video'
        if extra_opts is None:
            extra_opts = {}
        if url_type == 'playlist':
            # Probe a single entry so the playlist's own metadata/thumbnail
            # populates, mirroring the channel fetch_channel_details path.
            extra_opts['playlistend'] = 1
        elif url_type == 'channel':
            if fetch_channel_details:
                extra_opts['playlistend'] = 1
            else:
                extra_opts['playlist_items'] = '0'
        else:
            extra_opts['noplaylist'] = True
        try:
            with self._get_ydl_instance(extra_opts=extra_opts, full_formats=full_formats) as ydl:
                info = ydl.extract_info(url_or_id, download=False)
            return info
        except DownloadError as e:
            error_str = str(e)
            for cutoff in [" Use --", " See https", "\n"]:
                if cutoff in error_str:
                    error_str = error_str.split(cutoff)[0].strip()
            if ": " in error_str:
                error_str = error_str.split(": ", 2)[-1].strip()
            raise DownloadError(error_str) 
        except Exception:
            raise
            
    def _channel_fetch_opts(self, detailed_fetch=False):
        """yt-dlp options used for every channel tab fetch."""
        fetch_count = config.conf["YoutubePlus"].get("playlist_fetch_count", 20)
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'playlistend': fetch_count,
            'extractor_args': {
                'youtubetab': {'skip': ['authcheck']}
            }
        }
        if not detailed_fetch:
            ydl_opts['extract_flat'] = 'in_playlist'
        return ydl_opts

    @utils.retry_on_network_error(retries=3, delay=5)
    def get_channel_videos(self, channel_url, detailed_fetch=False, channel_name_override=None, ydl=None):
        """
        Fetches videos from a channel URL.
        Can receive a channel_name_override to ensure consistency.
        `ydl`, if given, is a YoutubeDL instance built with _channel_fetch_opts(detailed_fetch)
        that the caller keeps open and reuses, so a long run (the feed update) creates the
        instance, and loads browser cookies when that is enabled, only once.
        """
        try:
            with open(os.devnull, 'w') as devnull:
                with redirect_stderr(devnull):
                    if ydl is not None:
                        playlist_info = ydl.extract_info(channel_url, download=False)
                    else:
                        with self._get_ydl_instance(extra_opts=self._channel_fetch_opts(detailed_fetch)) as own_ydl:
                            playlist_info = own_ydl.extract_info(channel_url, download=False)
        except (DownloadError, ExtractorError) as e:
            if "The channel is not currently live" in str(e) or "does not have a" in str(e):
                return []
            raise
        video_list = []
        determined_channel_name = channel_name_override
        if not determined_channel_name:
            determined_channel_name = (
                playlist_info.get('uploader') or 
                playlist_info.get('channel') or 
                playlist_info.get('title')  # Sometimes channel name is in title for channel URLs
            )
        if 'entries' in playlist_info:
            for entry in playlist_info.get('entries', []):
                if entry and entry.get('id'):
                    if not determined_channel_name or determined_channel_name == 'Unknown Channel':
                        entry_channel_name = (
                            entry.get('uploader') or 
                            entry.get('channel') or 
                            entry.get('uploader_id')
                        )
                        if entry_channel_name and entry_channel_name != 'Unknown Channel':
                            determined_channel_name = entry_channel_name
                    video_data = {
                        'id': entry.get('id'),
                        'title': entry.get('title', 'N/A'),
                        'duration_str': self._format_duration_verbose(entry.get('duration', 0)),
                        'channel_url': channel_url,
                        'channel_name': determined_channel_name or 'Unknown Channel'
                    }
                    if detailed_fetch:
                        video_data['upload_date'] = entry.get('upload_date')
                    video_list.append(video_data)
        if detailed_fetch:
            sort_order = config.conf["YoutubePlus"].get("sortOrder", "newest")
            reverse_flag = (sort_order == 'newest')
            video_list.sort(key=lambda v: v.get('upload_date') or '19700101', reverse=reverse_flag)
        else:
            sort_order = config.conf["YoutubePlus"].get("sortOrder", "newest")
            if sort_order == 'oldest':
                video_list.reverse()
        return video_list
        
    def _progress_indicator_worker(self):
        """Worker that provides progress feedback (beep or sound) for background tasks."""
        mode = config.conf["YoutubePlus"].get("progressIndicatorMode", "beep")
        sound_path = None
        if mode == 'sound':
            sound_path = os.path.join(os.path.dirname(__file__), "sounds", "tictac.wav")
            if not os.path.exists(sound_path):
                log.warning("Sound file not found: %s. Falling back to beep mode.", sound_path)
                mode = 'beep'
        while not self._indicator_stop_event.is_set():
            if self._pause_indicator_event.is_set():
                self._indicator_stop_event.wait(0.5)
                continue
            if mode == 'beep':
                try:
                    tones.beep(440, 100)
                except Exception:
                    # A failing beep must not end the indicator thread.
                    log.exception("YoutubePlus: the progress beep failed.")
                self._indicator_stop_event.wait(2.5)
            elif mode == 'sound':
                try:
                    nvwave.playWaveFile(sound_path)
                except Exception as e:
                    log.error("Failed to play wave file %s: %s", sound_path, e)
                    mode = 'beep'
                self._indicator_stop_event.wait(1)
            else:
                self._indicator_stop_event.wait(1)

    def _start_indicator(self):
        """Starts the progress indicator thread."""
        self._indicator_stop_event.clear()
        self._pause_indicator_event.clear()
        threading.Thread(target=self._progress_indicator_worker, daemon=True).start()

    def _stop_indicator(self):
        """Stops the progress indicator thread."""
        self._indicator_stop_event.set()

    def _pause_indicator(self):
        """Pauses the progress indicator."""
        self._pause_indicator_event.set()

    def _resume_indicator(self):
        """Resumes the progress indicator."""
        self._pause_indicator_event.clear()
        
    def _play_sound(self, beep_freq, beep_dur, sound_filename):
        """Central helper for playing a beep or WAV sound based on user settings."""
        mode = config.conf["YoutubePlus"].get("progressIndicatorMode", "beep")
        if mode == 'beep':
            tones.beep(beep_freq, beep_dur)
        elif mode == 'sound':
            sound_path = os.path.join(os.path.dirname(__file__), "sounds", sound_filename)
            try:
                if os.path.exists(sound_path):
                    nvwave.playWaveFile(sound_path)
                else:
                    tones.beep(beep_freq, beep_dur)
            except Exception:
                tones.beep(beep_freq, beep_dur)

    def _notify_success(self, message):
        """Plays a success sound/beep and shows a UI message based on user settings."""
        self._play_sound(880, 100, "finish.wav")
        wx.CallAfter(ui.message, message)

    def _notify_error(self, message, log_message=None):
        """Plays an error sound/beep, shows a UI message, and logs the error."""
        log.debug(log_message or message)
        self._play_sound(220, 200, "error.wav")
        wx.CallAfter(ui.message, message)

    def _notify_delete(self, message):
        """Plays a delete sound/beep and shows a UI message."""
        self._play_sound(220, 100, "delete.wav")
        wx.CallAfter(ui.message, message)

    def _play_success_sound(self):
        """Plays only the success sound/beep based on user settings."""
        self._play_sound(880, 100, "finish.wav")

    def _notify_layer_activated(self):
        """Plays a sound/beep for layer activation based on user settings."""
        self._play_sound(440, 75, "start.wav")
        # Translators: anouce for YoutubePlus main layer command
        wx.CallAfter(ui.message, _("activate YoutubePlus"))

    def _format_comments_for_display(self, raw_comments):
        """
        Takes the raw comment data from yt-dlp and formats it into a flat list
        for display, handling pinned comments, sorting, and threading.
        """
        log.debug("Formatting %d raw comments for display.", len(raw_comments))
        pinned_comments = [c for c in raw_comments if c.get('is_pinned')]
        other_comments = [c for c in raw_comments if not c.get('is_pinned')]
        log.debug("Found %d pinned and %d other comments.", len(pinned_comments), len(other_comments))
        comments_map = {c['id']: {**c, 'replies': []} for c in other_comments if 'id' in c}
        top_level_comments = []
        for cid, c in comments_map.items():
            parent_id = c.get('parent')
            if parent_id and parent_id != 'root' and parent_id in comments_map:
                comments_map[parent_id]['replies'].append(c)
            else:
                top_level_comments.append(c)
        for c in comments_map.values():
            c['replies'].sort(key=lambda r: r.get('timestamp', 0))
        sort_order = config.conf["YoutubePlus"].get("sortOrder", "newest")
        reverse_flag = (sort_order == 'newest')
        top_level_comments.sort(key=lambda c: c.get('timestamp', 0), reverse=reverse_flag)
        log.debug("Sorted top-level comments by '%s' order.", sort_order)
        final_list = self._flatten_comments(pinned_comments)
        final_list.extend(self._flatten_comments(top_level_comments))
        return final_list
            
    def _flatten_comments(self, comments, level=0, parent_author=None):
        """
        Recursively flattens a list of comments and their replies into a single list,
        handling indentation levels for threading.
        """
        flat_list = []
        for c in comments:
            author = c.get('author')
            message = ""
            if paid_info := c.get('paid'):
                original_text = c.get('text', '')
                message = f"Super Thanks ({paid_info}): {original_text}"
            else:
                message = c.get('text', '')
            if parent_author and not paid_info:
                message = "reply to {author}: ".format(author=parent_author) + message
            flat_list.append({
                'author': author,
                'message': message.strip(),
                'time': c.get('_time_text', ''),
                'level': level
            })
            if c.get('replies'):
                flat_list.extend(self._flatten_comments(c['replies'], level + 1, parent_author=c.get('author')))
        return flat_list

    def _format_replay_for_display(self, replay_data):
        """
        Takes the raw live chat replay data (from the JSON subtitle file)
        and formats it into a flat list for display.
        """
        log.debug("Formatting %d raw replay items.", len(replay_data))
        flat_list = []
        for item in replay_data:
            action_item = item.get('replayChatItemAction', {}).get('actions', [{}])[0].get('addChatItemAction', {}).get('item', {})
            if not action_item:
                continue
            author = ""
            message = ""
            if text_renderer := action_item.get('liveChatTextMessageRenderer'):
                log.debug("Processing a liveChatTextMessageRenderer item.")
                author = text_renderer.get('authorName', {}).get('simpleText', '')
                message_parts = []
                for run in text_renderer.get('message', {}).get('runs', []):
                    if 'text' in run:
                        message_parts.append(run['text'])
                    elif 'emoji' in run:
                        emoji_data = run['emoji']
                        if emoji_data.get('isCustomEmoji', False):
                            label = emoji_data.get('image', {}).get('accessibility', {}).get('accessibilityData', {}).get('label', '')
                            if not label:
                                label = emoji_data.get('shortcuts', ['emoji'])[0]
                            message_parts.append(f"[{label}]")
                        else:
                            message_parts.append(emoji_data.get('emojiId', ''))
                message = "".join(message_parts)
                flat_list.append({
                    'author': author,
                    'message': message,
                    'time': '',
                    'level': 0,
                    'type': 'textMessage',
                    'amount': ''
                })
            elif paid_renderer := action_item.get('liveChatPaidMessageRenderer'):
                log.debug("Processing a liveChatPaidMessageRenderer item (Super Chat).")
                author = paid_renderer.get('authorName', {}).get('simpleText', '')
                amount = paid_renderer.get('purchaseAmountText', {}).get('simpleText', '')
                paid_message = "".join(p.get('text', '') for p in paid_renderer.get('message', {}).get('runs', []))
                # Translators: Message shown when a Super Chat is received, indicating the amount and the sender's message.
                message = _("Super Chat ({amount}): {paid_message}").format(amount=amount, paid_message=paid_message)
                flat_list.append({
                    'author': author,
                    'message': message,
                    'time': '',
                    'level': 0,
                    'type': 'superChat',
                    'amount': amount
                })
            elif sticker_renderer := action_item.get('liveChatPaidStickerRenderer'):
                log.debug("Processing a liveChatPaidStickerRenderer item (Super Sticker).")
                author = sticker_renderer.get('authorName', {}).get('simpleText', '')
                amount = sticker_renderer.get('purchaseAmountText', {}).get('simpleText', '')
                # Translators: Message shown when a Super Sticker is received, indicating the amount.
                message = _("Super Sticker ({amount})").format(amount=amount)
                flat_list.append({
                    'author': author,
                    'message': message,
                    'time': '',
                    'level': 0,
                    'type': 'superSticker',
                    'amount': amount
                })
            elif membership_renderer := action_item.get('liveChatMembershipItemRenderer'):
                log.debug("Processing a liveChatMembershipItemRenderer item.")
                message_runs = membership_renderer.get('headerSubtext', {}).get('runs', [])
                full_message = "".join(run.get('text', '') for run in message_runs)
                if full_message:
                    author = "YouTube Membership"
                    message = full_message
                    flat_list.append({
                        'author': author,
                        'message': message,
                        'time': '',
                        'level': 0,
                        'type': 'membership',
                        'amount': ''
                    })
            elif mode_change_renderer := action_item.get('liveChatModeChangeMessageRenderer'):
                log.debug("Processing a liveChatModeChangeMessageRenderer item.")
                message_runs = mode_change_renderer.get('text', {}).get('runs', [])
                icon_type = mode_change_renderer.get('icon', {}).get('iconType', '')
                full_message = "".join(run.get('text', '') for run in message_runs)
                if full_message:
                    # Translators: Label for a system-generated message or author from YouTube, with the type of icon/badge in parentheses.
                    author = _("YouTube System ({icon_type})").format(icon_type=icon_type)
                    message = full_message
                    flat_list.append({
                        'author': author,
                        'message': message,
                        'time': '',
                        'level': 0,
                        'type': 'modeChange',
                        'amount': ''
                    })
        sort_order = config.conf["YoutubePlus"].get("sortOrder", "newest")
        if sort_order == 'newest':
            flat_list.reverse()
        return flat_list

    def _format_duration_verbose(self, seconds):
        if not isinstance(seconds, (int, float)) or seconds <= 0: return ""
        seconds = int(seconds)
        parts = []
        h, rem = divmod(seconds, 3600)
        m, s = divmod(rem, 60)
        # Translators: Label for duration in hours when the value is exactly 1.
        hour_singular = _("{h} Hour").format(h=h)
        # Translators: Label for duration in hours when the value is greater than 1.
        hour_plural = _("{h} Hours").format(h=h)
        if h > 0: 
            parts.append(hour_singular if h == 1 else hour_plural)
        # Translators: Label for duration in minutes when the value is exactly 1.
        # Translators: Label for duration in minutes when the value is other than 1.
        if m > 0: parts.append(_("{m} Minute").format(m=m) if m == 1 else _("{m} Minutes").format(m=m))
        # Translators: Label for duration in seconds when the value is exactly 1.
        # Translators: Label for duration in seconds when the value is 0 or more than 1.
        if s > 0 or not parts: parts.append(_("{s} Second").format(s=s) if s == 1 else _("{s} Seconds").format(s=s))
        return " ".join(parts)

    def get_total_paid_amount_from_list(self, message_list):
        """
        Calculates the total amount from Super Chat and Super Sticker messages.
        """
        log.debug("Calculating total paid amount from a list of %d items.", len(message_list))
        total_amounts = {}
        for message_obj in message_list:
            if message_obj.get('type') in ('superChat', 'superSticker'):
                amount_string = message_obj.get('amount', '')
                if amount_string:
                    match = re.match(r'([^\d\s.,]+)?\s*([\d,.]+)\s*([^\d\s.,]+)?', amount_string.strip())
                    if match:
                        currency_part = (match.group(1) or match.group(3) or "").strip()
                        numeric_value_str = match.group(2).replace(',', '')
                        try:
                            amount_value = float(numeric_value_str)
                            currency_code = currency_part
                            if currency_part == '$': currency_code = 'USD'
                            elif currency_part == '¥': currency_code = 'JPY'
                            elif currency_part == '€': currency_code = 'EUR'
                            elif currency_part == '฿': currency_code = 'THB'
                            elif not currency_code and amount_value > 0: currency_code = "UNKNOWN"
                            if currency_code:
                                total_amounts[currency_code] = total_amounts.get(currency_code, 0.0) + amount_value
                        except ValueError:
                            log.warning("Could not parse amount value from string: %s", numeric_value_str)
        log.debug("Paid amount calculation result: %s", total_amounts)
        return total_amounts
        
    def _show_info_dialog(self, title, info_text):
        gui.mainFrame.prePopup()
        # Translators: Title of a dialog box that displays information about a specific video.
        dialog_title = _("Info of {title}").format(title=title)
        dialog = InfoDialog(gui.mainFrame, dialog_title, info_text)
        dialog.Show()
        self._play_success_sound()
        gui.mainFrame.postPopup()
        
    def show_chapters_dialog(self, title, chapters, url):
        gui.mainFrame.prePopup()
        dialog = TimestampDialog(gui.mainFrame, title, chapters, url)
        dialog.Show()
        self._play_success_sound()
        gui.mainFrame.postPopup()     

    def _show_choice_dialog(self, event, info):
        comment_count = info.get('comment_count', 0)
        # Translators: The message in a dialog box asking the user whether they want to view the live chat replay.
        # Translators: The title (caption) of the choice dialog box.
        dlg = wx.MessageDialog(gui.mainFrame, _("This video has a live chat replay. What would you like to view?"), _("Choice"), wx.YES_NO | wx.CANCEL | wx.ICON_QUESTION)
        # Translators: Label for a button to show comments, including the total count. The '&' indicates the keyboard shortcut.
        # Translators: Label for a button to show the live chat replay. The '&' indicates the keyboard shortcut.
        # Translators: Label for the cancel button. The '&' indicates the keyboard shortcut.
        dlg.SetYesNoCancelLabels(_("Show {comment_count} &Comments").format(comment_count=comment_count), _("Show &Live Chat Replay"), _("Ca&ncel"))
        result = dlg.ShowModal()
        dlg.Destroy()
        if result == wx.ID_YES: self.user_choice = 'comments'
        elif result == wx.ID_NO: self.user_choice = 'replay'
        else: self.user_choice = 'cancel'
        event.set()

    def _process_video_type(self, url, info):
        """Determines if a VOD has replay or just comments and starts the fetch process."""
        log.debug("Processing VOD type for video: %s", info.get('title'))
        self.video_title = info.get('title', 'Unknown Title')
        has_replay = False
        subtitles = info.get('subtitles', {})
        auto_captions = info.get('automatic_captions', {})
        if 'live_chat' in subtitles or 'live_chat' in auto_captions:
            has_replay = True
        comment_count = info.get('comment_count') or 0
        if info.get('was_live') and has_replay:
            self._pause_indicator()
            self.choice_made_event.clear()
            self.user_choice = None
            wx.CallAfter(self._show_choice_dialog, self.choice_made_event, info)
        else:
            self.user_choice = 'comments'
            self.choice_made_event.set()
        threading.Thread(target=self._start_fetch_worker_after_choice, args=(url, comment_count), daemon=True).start()

    def _start_fetch_worker_after_choice(self, url, comment_count=0):
        """Waits for the user's choice (replay vs comments) and starts the actual fetch worker."""
        log.debug("Waiting for user choice...")
        self.choice_made_event.wait()
        data_to_fetch = self.user_choice
        if data_to_fetch == 'cancel' or data_to_fetch is None:
            self._stop_indicator()
            return
        if data_to_fetch == 'comments' and comment_count == 0:
            self._stop_indicator()
            # Translators: Notification shown when the add-on finds that the selected video has zero comments.
            self._notify_error(_("This video has no comments."), log_message="Aborting fetch: Video has no comments.")            
            return
        if data_to_fetch == 'comments':
            # Translators: Status message shown when the add-on starts loading a specific number of comments.
            wx.CallAfter(ui.message, _("Loading {count} comments...").format(count=comment_count))
        else:
            # Translators: Status message shown when the add-on starts loading the live chat replay.
            wx.CallAfter(ui.message, _("Loading live chat replay..."))
        self._resume_indicator()
        threading.Thread(target=self._fetch_and_process_data_worker, args=(url, self.video_title, data_to_fetch, ), daemon=True).start()
        
    def _get_info_worker(self, url):
        clean_url = self._validate_video_url_and_notify(url)
        if not clean_url:
            return
        self._start_indicator()
        try:
            self.is_long_task_running = True
            info = self.get_video_info(url)
            if info.get('is_live'):
                # Translators: Message shown when a user tries to get video info for a live stream, 
                wx.CallAfter(ui.message, _("Live stream detected. Please use the 'Monitor live chat' command instead."))
                return
            title = info.get('title', 'N/A')
            uploader = info.get('uploader', 'N/A')
            duration = self._format_duration_verbose(info.get('duration', 0))
            upload_date_str = info.get('upload_date')
            upload_date = datetime.strptime(upload_date_str, '%Y%m%d').strftime('%d %B %Y') if upload_date_str else 'N/A'
            view_count_num = info.get('view_count') or 0
            like_count_num = info.get('like_count') or 0
            comment_count_num = info.get('comment_count') or 0
            view_count = f"{view_count_num:,}"
            like_count = f"{like_count_num:,}"
            comment_count = f"{comment_count_num:,}"
            description = info.get('description', 'N/A')
            # Translators: Labels for video information details.
            info_text = (
                _("Title: {title}").format(title=title) + "\n" +
                _("Channel: {uploader}").format(uploader=uploader) + "\n" +
                _("Duration: {duration}").format(duration=duration) + "\n" +
                _("Uploaded: {upload_date}").format(upload_date=upload_date) + "\n" +
                _("Views: {view_count}").format(view_count=view_count) + "\n" +
                _("Likes: {like_count}").format(like_count=like_count) + "\n" +
                _("Comments: {comment_count}").format(comment_count=comment_count) + "\n" +
                "--------------------\n" +
                _("Description:\n{description}").format(description=description)
            )
            wx.CallAfter(self._show_info_dialog, title, info_text)
        except DownloadError as e:
            error_msg = str(e)
            for cutoff in [" Use --", " See https", "\n"]:
                if cutoff in error_msg:
                    error_msg = error_msg.split(cutoff)[0].strip()
            if ": " in error_msg:
                error_msg = error_msg.split(": ", 2)[-1].strip()
            log.warning("Could not get video info: %s", error_msg)
            # Translators: Error message shown when the add-on cannot retrieve video details. {error} is the reason.
            self._notify_error(_("Could not get video info: {error}").format(error=error_msg))
        except Exception as e:
            log.exception("Unexpected error in 'Get Info' worker.")
            # Translators: General error message encouraging the user to check the log file for more technical information.
            self._notify_error(_("An unexpected error occurred. Please check the log for details."))
        finally:
            self.is_long_task_running = False
            self._stop_indicator()
            
    def _show_chapters_worker(self, url):
        clean_url = self._validate_video_url_and_notify(url)
        if not clean_url:
            return
        self._start_indicator()
        try:
            self.is_long_task_running = True
            info = self.get_video_info(url)
            chapters = info.get('chapters')
            if chapters and len(chapters) > 0:
                title = info.get('title', 'Unknown Video')
                # Translators: Title of the dialog that displays a list of chapters for the current video.
                dialog_title = _("Chapters for {title}").format(title=title)
                wx.CallAfter(self.show_chapters_dialog, dialog_title, chapters, url)
            else:
                # Translators: Error message shown when the user tries to list chapters but the video doesn't have any.
                self._notify_error(_("No chapters found in this video."))
        except (DownloadError, NetworkRetryError) as e:
            # Translators: Error message shown when chapters cannot be retrieved, possibly due to privacy settings or connection issues.
            self._notify_error(_("Failed to get chapters. Details: {}").format(e), log_message=f"Could not get chapters for {url}: {e}")
        except Exception as e:
            log.exception("Unexpected error in 'Show Chapters' worker.")
            # Translators: General error message encouraging the user to check the log file for more technical information.
            self._notify_error(_("An unexpected error occurred. Please check the log for details."))
        finally:
            self.is_long_task_running = False
            self._stop_indicator()

    def _fetch_and_process_data_worker(self, url_or_id, video_title, data_to_fetch):
        try:
            display_list, dialog_title = None, None
            is_replay_data = False # Flag to pass to CommentsDialog
            if data_to_fetch == 'comments':
                log.debug("Fetching comments via yt-dlp.")
                opts = {'getcomments': True, 'extract_flat': True}
                with self._get_ydl_instance(extra_opts=opts) as ydl:
                    info = ydl.extract_info(url_or_id, download=False)
                raw_data = info.get('comments')
                if not raw_data: raise ValueError("No comments found in video data.")
                display_list = self._format_comments_for_display(raw_data)
                # Translators: Title of the dialog showing a list of comments, including the number of comments and the video title.
                dialog_title = _("{count} comments of {title}").format(count=len(display_list), title=video_title)
            elif data_to_fetch == 'replay':
                log.debug("Fetching live chat replay subtitles via yt-dlp.")
                opts = {'skip_download': True, 'writesubtitles': True, 'subtitleslangs': ['live_chat']}
                with self._get_ydl_instance(extra_opts=opts) as ydl:
                    res = ydl.extract_info(url_or_id, download=True)
                requested_subs = res.get('requested_subtitles')
                if not requested_subs or 'live_chat' not in requested_subs:
                    raise FileNotFoundError("Live chat replay subtitles not available for this video.")
                chat_filepath = requested_subs['live_chat'].get('filepath')
                if not chat_filepath or not os.path.exists(chat_filepath):
                    raise FileNotFoundError("Could not find downloaded live chat replay file.")
                with open(chat_filepath, 'r', encoding='utf-8') as f: raw_data = [json.loads(line) for line in f]
                os.remove(chat_filepath)
                if not raw_data: raise ValueError("Live chat replay file was empty.")
                display_list = self._format_replay_for_display(raw_data)
                # Translators: Title of the dialog showing a list of live chat replay messages, including the count and the video title.
                dialog_title = _("{count} live chat replay of {title}").format(count=len(display_list), title=video_title)
                is_replay_data = True
            self._stop_indicator()
            wx.CallAfter(self.show_comments_dialog, dialog_title, display_list, is_replay_data)
        except (DownloadError, FileNotFoundError, ValueError) as e:
            self._stop_indicator()
            log.error("Could not load VOD data: %s", e)
            # Translators: Message shown when data loading fails, including the specific error message.
            self._notify_error(_("Could not load data: {error}").format(error=e))
        except Exception as e:
            self._stop_indicator()
            log.exception("An unexpected error occurred while fetching VOD data.")
            # Translators: General error message encouraging the user to check the log file for more technical information.
            wx.CallAfter(ui.message, _("An unexpected error occurred. Please check the log for details."))
            
    def _chat_monitor_worker(self, chat_instance, stop_event):
        """
        The main worker loop for fetching live chat messages.
        `stop_event` belongs to this monitoring session only, so a replaced
        worker can never be revived by (or stop) a newer session.
        """
        # Define the hard limit as a constant inside the worker
        HARD_MESSAGE_LIMIT = 200000
        first_message_received = False
        limit_warning_sent = False
        while not stop_event.is_set():
            try:
                if not chat_instance.is_alive():
                    if stop_event.is_set():
                        # We terminated this chat ourselves (stop or switch): not a lost connection.
                        break
                    # Translators: Message shown when the connection to a YouTube live chat is lost, often because the stream has ended.
                    wx.CallAfter(ui.message, _("Connection to live chat lost. The stream may have ended."))
                    wx.CallAfter(self._stop_chat_if_current, stop_event)
                    break
                new_messages_batch = []
                for c in chat_instance.get().sync_items():
                    message_obj = None
                    if c.type == "textMessage":
                        message_obj = {'datetime': c.datetime, 'author': c.author.name, 'message': c.message, 'type': c.type, 'amount': ''}
                    elif c.type in ("superChat", "superSticker"):
                        message_content = c.message if hasattr(c, 'message') else ''
                        prefix = "Super Chat" if c.type == "superChat" else "Super Sticker"
                        full_message = f"{prefix} ({c.amountString}): {message_content}".strip()
                        message_obj = {'datetime': c.datetime, 'author': c.author.name, 'message': full_message, 'type': c.type, 'amount': c.amountString}
                    elif c.type == "newSponsor":
                        message_content = c.message if hasattr(c, 'message') else ''
                        # Translators: Label put before the text of a "new member" live chat event.
                        prefix = _("New member")
                        full_message = f"{prefix}: {message_content}".strip()
                        message_obj = {'datetime': c.datetime, 'author': c.author.name, 'message': full_message, 'type': c.type, 'amount': ''}
                    if message_obj:
                        new_messages_batch.append(message_obj)
                if new_messages_batch and not stop_event.is_set():
                    if not self.is_long_task_running:
                        self._stop_indicator()
                    with self._messages_lock:
                        self.messages.extend(new_messages_batch)
                        # Memory Safety Net using the hard-coded constant
                        if len(self.messages) > HARD_MESSAGE_LIMIT:
                            self.messages = self.messages[-HARD_MESSAGE_LIMIT:]
                            if not limit_warning_sent:
                                log.warning("Hard message limit (%d) reached. Older messages are being discarded.", HARD_MESSAGE_LIMIT)
                                # Translators: Notification shown when the add-on deletes older chat messages from memory to maintain performance.
                                wx.CallAfter(ui.message, _("To conserve memory, older chat messages have been discarded."))
                                limit_warning_sent = True
                    if MessagesDialog._instance and MessagesDialog._instance.IsShown():
                        wx.CallAfter(MessagesDialog._instance.add_new_messages, new_messages_batch)
                    if not first_message_received:
                        first_message_received = True
                        if config.conf["YoutubePlus"]["autoSpeak"]:
                            # Translators: Message shown when the add-on starts receiving and displaying live chat messages for a specific video.
                            wx.CallAfter(ui.message, _("Receiving live chat of {video_title}").format(video_title=self.video_title))
                        else:
                            wx.CallAfter(self.openMessagesDialog)
                    # One sound per kind of alert per batch, so a burst doesn't turn into a wall of sound.
                    for alert_type in {m['type'] for m in new_messages_batch if m['type'] in CHAT_ALERTS}:
                        wx.CallAfter(self._play_chat_alert, alert_type)
                    if config.conf["YoutubePlus"]["autoSpeak"]:
                        for msg_obj in new_messages_batch:
                            speak_text = f"{msg_obj['author']}: {msg_obj['message']}"
                            wx.CallAfter(self._speak_chat_message, speak_text, msg_obj['type'] in CHAT_ALERTS)
                    else:
                        # Automatic reading is off, so an alert sound alone would be a mystery: say what it is about.
                        for msg_obj in new_messages_batch:
                            if msg_obj['type'] in CHAT_ALERTS and config.conf["YoutubePlus"].get(CHAT_ALERTS[msg_obj['type']][0], True):
                                wx.CallAfter(self._speak_chat_message, f"{msg_obj['author']}: {msg_obj['message']}", True)
            except Exception as e:
                if stop_event.is_set():
                    # Errors raised while this session is being torn down are expected.
                    break
                log.exception("Error in chat monitor worker loop. The monitor will stop.")
                # Translators: Error message shown when the live chat monitoring process encounters an issue and has to stop.
                wx.CallAfter(ui.message, _("An error occurred while receiving live chat. Monitoring stopped."))
                wx.CallAfter(self._stop_chat_if_current, stop_event)
                break
            refresh_interval = config.conf["YoutubePlus"].get("refreshInteval", 5)
            stop_event.wait(timeout=refresh_interval)
        if chat_instance:
            chat_instance.terminate()

    def _play_chat_alert(self, message_type):
        """Main thread. Plays the alert sound for a Super Chat, Super Sticker or new member, if enabled."""
        config_key, wav_name, beep_hz = CHAT_ALERTS[message_type]
        if not config.conf["YoutubePlus"].get(config_key, True):
            return
        sound_path = os.path.join(os.path.dirname(__file__), "sounds", wav_name)
        try:
            if os.path.exists(sound_path):
                nvwave.playWaveFile(sound_path)
                return
        except Exception:
            log.exception("YoutubePlus: could not play the alert sound %s", sound_path)
        tones.beep(beep_hz, 150)

    def _sync_voice_profile(self):
        """
        Main thread. Arms the live chat voice profile only while a chat is being
        monitored with auto-speak on and a profile chosen, and releases it
        otherwise, so NVDA's private trigger mapping exists no longer than needed.
        """
        wanted = ""
        alerts_on = any(config.conf["YoutubePlus"].get(alert[0], True) for alert in CHAT_ALERTS.values())
        if self.active and (config.conf["YoutubePlus"].get("autoSpeak", True) or alerts_on):
            wanted = config.conf["YoutubePlus"].get("voiceProfile", "")
        if not wanted:
            self._voice_profile.release()
        elif self._voice_profile.name != wanted:
            if not self._voice_profile.arm(wanted):
                # Translators: Spoken when the NVDA configuration profile chosen as the live chat voice cannot be used (for example it was deleted or its synthesizer failed to start).
                ui.message(_("The live chat voice profile could not be used. Chat will be read in the current voice."))

    def _speak_chat_message(self, text, priority=False):
        """
        Main thread. Speaks one live chat message (and shows it in braille, like
        ui.message does), in the chosen voice profile when one is armed.
        """
        if not self.active:
            return
        if not self._voice_profile.speak(text, priority=priority):
            # No voice profile in use: normal NVDA speech and braille.
            ui.message(text, speechPriority=speech.Spri.NEXT if priority else None)
            return
        braille.handler.message(text)

    def _stop_chat_if_current(self, stop_event):
        """
        Main thread. Used by a worker that hit a fatal condition: stops
        monitoring only if that worker still belongs to the current session,
        so a late failure of a replaced session can't tear down the new one.
        """
        if self._stop_event is stop_event:
            self.stopChatMonitoring(silent=True)

    def _show_current_live_chat(self):
        """
        Main thread. Used when the user asks to monitor the stream that is
        already being monitored: nothing is restarted, the message list is
        simply brought up (or raised if it is already open).
        """
        dialog = MessagesDialog._instance
        if dialog:
            dialog.Raise()
            # Translators: Spoken when the user asks to receive a live chat that is already being received and its message list is already open. {title} is the video title.
            ui.message(_("Already receiving the live chat of {title}.").format(title=self.live_chat_title))
            return
        self.openMessagesDialog()

    def _perform_export(self, messages=None, title=None):
        """
        Worker function to perform the actual file export.
        This should be run in a separate thread.
        `messages` and `title` are a snapshot of the chat to save; by default
        the current chat is used.
        """
        try:
            export_path = config.conf["YoutubePlus"].get("exportPath", "") or os.path.join(os.path.expanduser("~"), "Desktop")
            if not os.path.exists(export_path):
                os.makedirs(export_path)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_title = unicodedata.normalize('NFC', title if title is not None else self.live_chat_title)
            safe_title = "".join(c for c in safe_title if c not in '\\/*?:"<>|').strip()
            if not safe_title:
                safe_title = "LiveChat"
            filename = f"LiveChat_{safe_title}_{timestamp}.txt"
            filepath = os.path.join(export_path, filename)
            if messages is None:
                with self._messages_lock:
                    messages = list(self.messages)
            with open(filepath, 'w', encoding='utf-8') as f:
                for msg_obj in messages:
                    author = msg_obj.get('author', '')
                    message = msg_obj.get('message', '')
                    f.write(f"@{author}: {message}\n\n")
            # Translators: Notification shown when the live chat history has been successfully saved to a file.
            wx.CallAfter(ui.message, _("Live chat saved to {filename}").format(filename=filename))
            return True
        except Exception as e:
            log.error(f"Failed to export chat: {e}")
            log.exception("Full traceback:")
            # Translators: Error message shown when the add-on fails to write the live chat history to a file.
            wx.CallAfter(ui.message, _("Failed to save chat history."))
            return False

    def _export_chat(self, switching=False):
        """
        Ask user to confirm export in the main thread.
        If confirmed, it spawns a new worker thread to handle the export.
        `switching` is True when the chat is being replaced by another stream
        rather than having ended.
        """
        if not self.messages:
            log.warning("No messages to export")
            return
        # Snapshot now: a new session may reset self.messages before the export thread runs.
        with self._messages_lock:
            messages = list(self.messages)
        title = self.live_chat_title
        message_count = len(messages)
        if switching:
            # Translators: A prompt asking the user if they want to save the chat history of the previous live chat before switching to another one. {count} is the number of messages collected.
            prompt = _("You are switching to another live chat. You have {count} chat messages from the previous one.\n\nWould you like to save them first?").format(count=message_count)
        else:
            # Translators: A prompt asking the user if they want to save the chat history after a live stream ends.
            # {count} is the number of messages collected.
            prompt = _("The stream has ended. You have {count} chat messages.\n\nWould you like to save the chat history?").format(count=message_count)
        dlg = wx.MessageDialog(
            gui.mainFrame,
            prompt,
            # Translators: The title of the confirmation dialog for saving the chat history.
            _("Save Chat History?"),
            wx.YES_NO | wx.ICON_QUESTION
        )
        result = dlg.ShowModal()
        dlg.Destroy()
        if result == wx.ID_YES:
            threading.Thread(target=self._perform_export, args=(messages, title), daemon=True).start()
        else:
            return
                        
    def _start_monitoring_worker(self, url, info):
        """Prepares and starts the live chat monitoring."""
        try:
            if not info.get('is_live'):
                raise ValueError("The video is not currently live.")
            # Delegate to the main thread to finish setup, as it involves GUI elements.
            wx.CallAfter(self._finish_chat_setup, info['id'], info['title'])
        except Exception as e:
            self._stop_indicator()
            log.error("Could not start live chat monitoring. Error: %s", e)
            # Translators: Error message shown when the add-on fails to start or continue receiving live chat messages.
            wx.CallAfter(ui.message, _("Could not receive live chat: {error}").format(error=e))

    def _load_json_list(self, path):
        """Load a JSON list from disk. Returns an empty list on missing file or parse error."""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _save_json_list(self, path, data):
        """Save a list as JSON to disk."""
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def _add_search_history(self, keyword, result_count, filters=None, channel_name=None, channel_url=None):
        """
        Save a search keyword to history (MRU, max 50 entries).
        Entries are deduped by (keyword, channel_url) together, not keyword
        alone -- the same keyword searched globally and searched within a
        channel are kept as two separate entries. `filters`, if given, is
        stored so "Search Again" reproduces the same filtered results.
        `channel_name`/`channel_url`, if given, mark this as a "Search in
        channel" entry: SearchHistoryPanel shows the channel name alongside
        the keyword, "Search Again" re-runs it scoped to that channel, and
        SearchDialog's "Within channel" field is populated from these
        entries too (see SearchDialog._load_channel_picker_choices).
        """
        try:
            path = self.get_profile_path("search_history.json")
            history = self._load_json_list(path)
            history = [
                h for h in history
                if not (h.get('keyword', '').lower() == keyword.lower() and h.get('channel_url') == channel_url)
            ]
            history.insert(0, {
                'keyword': keyword,
                'result_count': result_count,
                'filters': filters or {},
                'channel_name': channel_name,
                'channel_url': channel_url,
                'searched_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            history = history[:50]
            self._save_json_list(path, history)
            self._notify_callbacks("search_history_updated")
        except Exception as e:
            log.error(f"Failed to save search history: {e}")

    def add_item_to_favorites_worker(self, url, category_id=None):
        """Worker to handle adding a favorite in the background with file lock and dialog refresh."""
        # Translators: Status message shown when a video is being added to the favorites list.
        ui.message(_("Adding to favorites..."))
        self._start_indicator()
        self.is_long_task_running = True
        try:
            info = self.get_video_info(url)
            if not info or info.get('_type', 'video') != 'video':
                # Translators: Error message shown when the user provides a link that is not a direct video URL (e.g., a playlist or channel link).
                wx.CallAfter(ui.message, _("The provided link is not for a single video."))
                return
            video_id = info.get('id')
            with self._fav_file_lock:
                fav_video_path = self.get_profile_path("fav_video.json")
                favorites = self._load_json_list(fav_video_path)
                if any(item['video_id'] == video_id for item in favorites):
                    # Translators: Message shown when the user tries to add a video to favorites that is already present in the list.
                    wx.CallAfter(ui.message, _("This video is already in your favorites."))
                    return
                new_item = {
                    "video_id": video_id,
                    "title": info.get('title'),
                    "channel_name": info.get('uploader'),
                    "channel_url": info.get('channel_url'),
                    "duration_str": self._format_duration_verbose(info.get('duration', 0)),
                    "upload_date": info.get('upload_date', ''),
                    "added_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "category_id": category_id
                }
                favorites.append(new_item)
                self._save_json_list(fav_video_path, favorites)
            self._notify_callbacks("fav_video_updated", {"action": "add", "category_id": category_id})
            # Translators: Success message shown after a video has been successfully added to the favorites list.
            # {title} is the name of the video.
            self._notify_success(_("Added '{title}' to favorites.").format(title=new_item['title']))
        except Exception as e:
            # Translators: Error message shown to the user when a video could not be added to the favorites list.
            self._notify_error(_("Failed to add favorite. Details: {}").format(e), log_message=f"Failed to add favorite for URL {url}: {e}")
        finally:
            self.is_long_task_running = False
            self._stop_indicator()

    def add_channel_to_favorites_worker(self, url):
        """
        Worker to handle adding a channel to favorites.
        Now performs a two-step fetch to ensure correct channel description.
        """
        # Translators: Status message shown when a channel is being added to the favorites list.
        ui.message(_("Adding to favorite channels..."))
        self._start_indicator()
        self.is_long_task_running = True
        try:
            initial_info = self.get_video_info(url, extra_opts={'playlist_items': '1'})
            if isinstance(initial_info, dict) and initial_info.get('entries'):
                initial_info = initial_info['entries'][0]
            channel_url = initial_info.get('channel_url')
            if not channel_url:
                raise ValueError("Could not determine a valid channel URL from the provided link.")
            channel_info = self.get_video_info(channel_url, fetch_channel_details=True)
            if not channel_info:
                raise ValueError("Could not retrieve detailed information for the channel.")
            channel_name = channel_info.get('channel') or channel_info.get('uploader')
            description = channel_info.get('description', '')
            subscriber_count = channel_info.get('channel_follower_count')
            with self._fav_file_lock:
                fav_channel_path = self.get_profile_path("fav_channel.json")
                favorites = self._load_json_list(fav_channel_path)
                if any(item.get('channel_url') == channel_url for item in favorites):
                    # Translators: Message shown when the user tries to add a channel to favorites that is already present in the list.
                    wx.CallAfter(ui.message, _("This channel is already in your favorites."))
                    return
                new_item = {
                    "channel_name": channel_name,
                    "channel_url": channel_url,
                    "subscriber_count": subscriber_count,
                    "description": description,
                    "added_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                favorites.append(new_item)
                self._save_json_list(fav_channel_path, favorites)
            self._notify_callbacks("fav_channel_updated", {"action": "add"})
            # Translators: Success message shown after a YouTube channel has been successfully added to the favorites list.
            # {channel} is the name of the channel.
            self._notify_success(_("Added '{channel}' to favorites.").format(channel=new_item['channel_name']))
        except Exception as e:
            # Translators: Error message shown to the user when a channel could not be added to the favorites list.
            self._notify_error(_("Failed to add favorite."), log_message=f"Failed to add favorite for URL {url}: {e}")
        finally:
            self.is_long_task_running = False
            self._stop_indicator()
            
    def add_playlist_to_favorites_worker(self, url):
        """Worker to handle adding a playlist to favorites."""
        # Translators: Status message shown when the add-on starts the process of adding a playlist to favorites.
        ui.message(_("Adding playlist to favorites..."))
        self._start_indicator()
        self.is_long_task_running = True
        try:
            list_match = re.search(r'[?&]list=([^&]+)', url)
            if not list_match or 'youtube.com' not in url.lower():
                raise ValueError("URL does not contain a valid YouTube playlist ID.")
            playlist_id = list_match.group(1)
            clean_playlist_url = f"https://www.youtube.com/playlist?list={playlist_id}"
            log.debug(f"Cleaned mixed URL to pure playlist URL: {clean_playlist_url}")
            ydl_opts = {'quiet': True, 'no_warnings': True, 'extract_flat': True}
            with self._get_ydl_instance(extra_opts=ydl_opts) as ydl:
                info = ydl.extract_info(clean_playlist_url, download=False)
            with self._fav_file_lock:
                fav_playlist_path = self.get_profile_path("fav_playlist.json")
                favorites = self._load_json_list(fav_playlist_path)
                if any(item.get('playlist_id') == playlist_id for item in favorites):
                    # Translators: Message shown when the user tries to add a playlist that is already in their favorites list.
                    wx.CallAfter(ui.message, _("This playlist is already in your favorites."))
                    return
                new_item = {
                # Translators: Fallback title used when the actual name of the playlist cannot be retrieved.
                    "playlist_title": info.get('title', _("Unknown Playlist")),
                    "playlist_url": f"https://www.youtube.com/playlist?list={playlist_id}",
                    "playlist_id": playlist_id,
                    "video_count": info.get('playlist_count') or len(info.get('entries', [])),
                    "uploader": info.get('uploader', 'Unknown'),
                    "uploader_channel_id": info.get('uploader_id', ''),
                    "uploader_url": info.get('uploader_url', ''),
                    "description": (info.get('description', '')[:500] if info.get('description') else ""),
                    "added_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                favorites.append(new_item)
                self._save_json_list(fav_playlist_path, favorites)
            self._notify_callbacks("fav_playlist_updated", {"action": "add"})
            # Translators: Success message shown after a playlist has been added to favorites. {playlist} is the title of the playlist.
            self._notify_success(_("Added '{playlist}' to favorites.").format(playlist=new_item['playlist_title']))
        except Exception as e:
            # Translators: Error message shown when the process of adding a playlist to favorites fails for any reason.
            self._notify_error(_("Failed to add favorite playlist."), log_message=f"Failed to add playlist for URL {url}: {e}")
        finally:
            self.is_long_task_running = False
            self._stop_indicator()
            
    def _update_playlist_data_worker(self, playlist_id, new_data):
        """
        Safely updates playlist metadata (title, uploader, video_count) for a
        specific favorited playlist and notifies the UI with targeted update data.
        """
        if not playlist_id or not new_data:
            return
        with self._fav_file_lock:
            fav_playlist_path = self.get_profile_path("fav_playlist.json")
            playlists = self._load_json_list(fav_playlist_path)
            item_updated = False
            for playlist in playlists:
                if playlist.get('playlist_id') == playlist_id:
                    for key, val in new_data.items():
                        if val is not None and playlist.get(key) != val:
                            playlist[key] = val
                            item_updated = True
                    break
            if item_updated:
                try:
                    self._save_json_list(fav_playlist_path, playlists)
                    update_data = {'playlist_id': playlist_id, **new_data}
                    self._notify_callbacks("fav_playlist_item_updated", update_data)
                except IOError:
                    log.error("Could not save updated playlist file.")

    def _update_channel_data_worker(self, channel_url, new_data):
        """
        Safely updates channel metadata (name, subscriber_count, description)
        for a specific favorited channel and notifies the UI with targeted update data.
        """
        if not channel_url or not new_data:
            return
        with self._fav_file_lock:
            fav_channel_path = self.get_profile_path("fav_channel.json")
            channels = self._load_json_list(fav_channel_path)
            item_updated = False
            for channel in channels:
                if channel.get('channel_url') == channel_url:
                    for key, val in new_data.items():
                        if val is not None and channel.get(key) != val:
                            channel[key] = val
                            item_updated = True
                    break
            if item_updated:
                try:
                    self._save_json_list(fav_channel_path, channels)
                    update_data = {'channel_url': channel_url, **new_data}
                    self._notify_callbacks("fav_channel_item_updated", update_data)
                except IOError:
                    log.error("Could not save updated channel file.")

    def _offer_bemyeyes_install(self):
        """
        Runs on the main thread (via wx.CallAfter) when launching Be My
        Eyes failed -- most likely because it isn't installed. Offers to
        open its Microsoft Store page so the user doesn't have to go
        hunting for the download link themselves.
        """
        self._play_sound(220, 200, "error.wav")
        if wx.MessageBox(
            # Translators: Prompt asking whether to open the Microsoft Store page for Be My Eyes after launching it failed.
            _("Could not open Be My Eyes. It may not be installed.\n\nOpen the Microsoft Store to install it?"),
            # Translators: Title of the Be My Eyes install prompt dialog.
            _("Be My Eyes Not Found"),
            wx.YES_NO | wx.ICON_QUESTION
        ) == wx.YES:
            if not attachments.open_bemyeyes_install_page():
                # Translators: Error message when even the fallback web page could not be opened.
                ui.message(_("Could not open the Microsoft Store page."))

    def describe_thumbnail_worker(self, url):
        """
        Fetches the largest available thumbnail for a video, channel, or
        playlist via yt-dlp, downloads it to a temp file, and hands it off
        to Be My Eyes for a live description. The URL type is auto-detected
        so NVDA+Y -> G works whether the user is on a video, channel, or
        playlist page (or has the corresponding URL on the clipboard).
        Mirrors the start/stop indicator + notify pattern used by the other
        single-item workers (see _show_chapters_worker).
        """
        if not url:
            # Translators: Error message when no URL could be determined for the thumbnail request.
            self._notify_error(_("No URL to describe."))
            return
        url_type = self._detect_url_type(url)
        # Translators: Status messages announcing the fetch, keyed by URL type. Spoken
        # before the progress indicator starts, so the announcement always leads and
        # any indicator beep (for a slow fetch) follows -- not the other way around.
        downloading_messages = {
            'video': _("Downloading thumbnail..."),
            'channel': _("Downloading channel avatar..."),
            'playlist': _("Downloading playlist cover..."),
        }
        wx.CallAfter(ui.message, downloading_messages[url_type])
        self._start_indicator()
        try:
            info = self.get_video_info(url)
            thumbnails = info.get('thumbnails') or []
            thumbnail_url = None
            if thumbnails:
                # Pick the entry with the largest reported resolution
                # rather than trusting yt-dlp's 'thumbnail' pick, so the
                # image handed to Be My Eyes is always the biggest one
                # yt-dlp knows about.
                best = max(
                    thumbnails,
                    key=lambda t: (t.get('width') or 0) * (t.get('height') or 0)
                )
                thumbnail_url = best.get('url')
            if not thumbnail_url:
                thumbnail_url = info.get('thumbnail')
            if not thumbnail_url:
                # Translators: Error messages when no thumbnail/avatar/cover is available, keyed by URL type.
                no_thumb_messages = {
                    'video': _("No thumbnail available for this video."),
                    'channel': _("No avatar available for this channel."),
                    'playlist': _("No cover available for this playlist."),
                }
                self._notify_error(no_thumb_messages[url_type])
                return
            file_path = attachments.download_to_temp(thumbnail_url)
            if attachments.send_to_bemyeyes(file_path):
                # Translators: Success message once the image has been sent to the Be My Eyes app.
                self._notify_success(_("Thumbnail sending to Be My Eyes..."))
            else:
                wx.CallAfter(self._offer_bemyeyes_install)
        except (DownloadError, NetworkRetryError) as e:
            # Translators: Error message when info could not be fetched to find the thumbnail/avatar/cover.
            self._notify_error(_("Could not get information. Details: {}").format(e),
                log_message=f"Could not get info for thumbnail on {url}: {e}")
        except OSError as e:
            # Translators: Error message when the image could not be downloaded or converted.
            self._notify_error(_("Could not download the image."),
                log_message=f"Thumbnail download failed for {url}: {e}")
        except Exception as e:
            log.exception("Unexpected error in 'Describe Thumbnail' worker.")
            # Translators: General error message encouraging the user to check the log file for more technical information.
            self._notify_error(_("An unexpected error occurred. Please check the log for details."))
        finally:
            self._stop_indicator()

    def add_to_watchlist_worker(self, url, mark_seen=False, category_id=None):
        self._start_indicator()
        try:
            info = self.get_video_info(url)
            if not info:
                return
            video_id = info.get('id')
            title = info.get('title')
            with self._fav_file_lock:
                watchlist_path = self.get_profile_path("watch_list.json")
                watchlist = self._load_json_list(watchlist_path)
                if any(item.get('video_id') == video_id for item in watchlist):
                    # Translators: Message shown when a video cannot be added because it already exists in the Watch List. {title} is the video title.
                    ui.message(_("'{title}' is already in Watch List.").format(title=title))
                else:
                    new_item = {
                        "video_id": video_id,
                        "title": title,
                        "channel_name": info.get('uploader'),
                        "channel_url": info.get('channel_url'),
                        "duration_str": self._format_duration_verbose(info.get('duration', 0)),
                        "upload_date": info.get('upload_date', ''),
                        "added_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "category_id": category_id
                    }
                    watchlist.append(new_item)
                    self._save_json_list(watchlist_path, watchlist)
                    # Translators: Success message shown when a video is successfully added to the Watch List. {title} is the video title.
                    self._notify_success(_("Added '{title}' to Watch List.").format(title=new_item['title']))
            if mark_seen:
                self.mark_videos_as_seen(video_id, notify=True)
            else:
                self._notify_callbacks("watch_list_updated", {"action": "add", "category_id": category_id})
        except Exception as e:
            log.error(f"Add to watchlist worker error: {e}")
            # Translators: Error message shown when the add-on fails to save the video to the Watch List file.
            self._notify_error(_("Error: Could not add video to Watch List. Details: {}").format(e))
        finally:
            self._stop_indicator()
    
    def start_channel_search(self, channel_name, channel_url, keyword, count):
        """
        Shared entry point for "search within a channel" -- used directly by
        SearchDialog.on_search when the channel is already known/typed as a
        URL, and by _show_channel_picker once a free-typed channel name has
        been resolved. Records the search in history (as a channel-scoped
        entry, see _add_search_history) and launches the same
        _view_channel_worker path "Show channel videos" uses, just against
        a /search?query= URL instead of /videos.
        """
        self._add_search_history(keyword=keyword, result_count=count, channel_name=channel_name, channel_url=channel_url)
        search_url = f"{channel_url.rstrip('/')}/search?query={quote(keyword)}"
        threading.Thread(
            target=self._view_channel_worker,
            kwargs={
                'url': search_url,
                # Translators: Status message spoken while searching within a specific channel. {query} is the search text, {channel} is the channel name.
                'dialog_title_template': _("Searching '{query}' in {channel}...").format(query=keyword, channel=channel_name),
                'base_channel_url': channel_url,
                'base_channel_name': channel_name,
                # Translators: Title of the results dialog when searching within one channel. {query} is the search text, {channel} is the channel name.
                'dialog_title_override': _("Results for '{query}' in {channel}").format(query=keyword, channel=channel_name),
                'fetch_count_override': count,
            },
            daemon=True
        ).start()

    def resolve_channel_by_name_worker(self, channel_query, keyword, count):
        """
        Looks up channels matching a free-typed name from SearchDialog's
        "Within channel" field (used when it doesn't match a known
        history/favorite/subscribed channel and isn't a recognizable
        channel URL) via a real YouTube search restricted to channels
        (content_type='channel' -- see utils.build_youtube_search_params),
        then asks the user to confirm/pick the right one on the main thread
        before actually searching within it. Never guesses silently.
        """
        try:
            opts = {'quiet': True, 'no_warnings': True, 'extract_flat': 'in_playlist', 'playlistend': 5}
            url = utils.build_youtube_search_url(channel_query, content_type='channel')
            with self._get_ydl_instance(extra_opts=opts) as ydl:
                info = ydl.extract_info(url, download=False)
            candidates = []
            for entry in (info.get('entries') or []):
                if not entry or not entry.get('id'):
                    continue
                name = entry.get('title') or entry.get('channel')
                entry_id = entry.get('id')
                c_url = (
                    entry.get('url') or entry.get('webpage_url') or entry.get('channel_url')
                    or (f"https://www.youtube.com/{entry_id}" if str(entry_id).startswith('@')
                        else f"https://www.youtube.com/channel/{entry_id}")
                )
                if name and c_url:
                    candidates.append((name, c_url))
            if not candidates:
                # Translators: Message shown when no channel matches the name typed into "Within channel". {name} is what was typed.
                wx.CallAfter(ui.message, _("Could not find a channel named '{name}'.").format(name=channel_query))
                return
            wx.CallAfter(self._show_channel_picker, candidates, keyword, count)
        except Exception as e:
            log.warning("Channel lookup failed for '%s': %s", channel_query, e)
            # Translators: Error message shown when looking up a channel name fails.
            wx.CallAfter(ui.message, _("Failed to look up that channel."))

    def _show_channel_picker(self, candidates, keyword, count):
        """Runs on the main thread. Lets the user pick which resolved channel to search in."""
        labels = [name for name, _url in candidates]
        gui.mainFrame.prePopup()
        try:
            with wx.SingleChoiceDialog(
                gui.mainFrame,
                # Translators: Prompt asking the user to pick which channel they meant.
                _("Select the channel to search in:"),
                # Translators: Title of the channel-picker dialog.
                _("Choose Channel"),
                labels
            ) as dlg:
                if dlg.ShowModal() != wx.ID_OK:
                    return
                name, url = candidates[dlg.GetSelection()]
        finally:
            gui.mainFrame.postPopup()
        self.start_channel_search(name, url, keyword, count)

    def _view_channel_worker(self, url, dialog_title_template, content_type_label="videos", base_channel_url=None, base_channel_name=None, load_all=False, is_collection=False, dialog_title_override=None, fetch_count_override=None):
        """
        Generic worker to fetch a list of videos from any URL (channel or playlist)
        and display them in the ChannelVideoDialog.
        `dialog_title_override`, if given, is used verbatim as the final
        dialog title instead of the computed "Recent {count} {type} from
        {channel}" -- needed for "Search in channel", where that phrasing
        would misleadingly claim the results are just "recent videos".
        `fetch_count_override`, if given, replaces the playlist_fetch_count
        config setting below -- also needed for "Search in channel", which
        has its own "Number of results to fetch" field in SearchDialog and
        shouldn't be silently overridden by the global channel-browsing
        default meant for "Show channel videos" (which has no such field).
        """
        message = dialog_title_template.format(type=content_type_label)
        ui.message(message)
        self._start_indicator()
        self.is_long_task_running = True
        try:
            is_playlist = 'list=' in url
            playlist_id_to_update = None
            new_playlist_data_to_update = None
            channel_url_to_update = None
            new_channel_data_to_update = None
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': 'in_playlist',
            }
            if not is_playlist and not load_all:
                fetch_count = fetch_count_override or config.conf["YoutubePlus"].get("playlist_fetch_count", 20)
                ydl_opts['playlistend'] = fetch_count
            with open(os.devnull, 'w') as devnull:
                with redirect_stderr(devnull):
                    try:
                        with self._get_ydl_instance(extra_opts=ydl_opts) as ydl:
                            info = ydl.extract_info(url, download=False)
                    except (DownloadError, ExtractorError) as e:
                        if "does not have a" in str(e) or "The channel is not currently live" in str(e):
                            log.debug(f"Gracefully handling expected yt-dlp info: {e}")
                            info = {'entries': []}
                        else:
                            raise e
            video_list = []
            if 'entries' in info:
                info_channel_name = info.get('uploader') or info.get('channel')
                info_channel_url = info.get('uploader_url') or info.get('channel_url')
                for entry in info.get('entries', []):
                    if entry and entry.get('id'):
                        if is_collection:
                            video_list.append({
                                'id': entry.get('id'),
                                'playlist_url': f"https://www.youtube.com/playlist?list={entry.get('id')}",
                                # Translators: Abbreviation for "Not Available", used when a video title cannot be found.
                                'title': entry.get('title') or _("[Unavailable video]"),
                                'duration_str': str(entry.get('playlist_count') or ''),
                                'channel_url': base_channel_url or info_channel_url,
                                'channel_name': base_channel_name or info_channel_name,
                                'is_collection': True,
                            })
                        else:
                            video_list.append({
                                'id': entry.get('id'),
                                # Translators: Abbreviation for "Not Available", used when a video title cannot be found.
                                'title': entry.get('title') or _("[Unavailable video]"),
                                'duration_str': self._format_duration_verbose(entry.get('duration', 0)),
                                'channel_url': base_channel_url or info_channel_url,
                                'channel_name': base_channel_name or info_channel_name,
                                'is_collection': False,
                            })
            sort_order = config.conf["YoutubePlus"].get("sortOrder", "newest")
            if sort_order == 'oldest':
                video_list.reverse()
            if not video_list:
                # Translators: Error message shown when a channel or playlist is empty or no videos can be retrieved.
                self._notify_error(_("No videos found."), log_message=f"No videos found for URL: {url}")
                return
            if is_playlist:
                playlist_id_to_update = info.get('id')
                new_playlist_data_to_update = {
                    'video_count': info.get('playlist_count') or len(info.get('entries', [])),
                    'playlist_title': info.get('title'),
                    'uploader': info.get('uploader'),
                    'uploader_url': info.get('uploader_url'),
                }
                # Translators: Title of the video list dialog for a playlist. 
                # {count} is the number of videos, {playlist} is the playlist name.
                dialog_title = _("{count} videos in {playlist}").format(count=len(video_list), playlist=info.get('title', _("Playlist")))
            else:
                # Translators: Title of the video list dialog for a channel. 
                # {count} is the number of videos, {type} is the content type (e.g., videos/shorts), {channel} is the channel name.
                if dialog_title_override:
                    dialog_title = dialog_title_override
                elif load_all:
                    dialog_title = _("All {count} {type} from {channel}").format(count=len(video_list), type=content_type_label, channel=info.get('uploader', _("Channel")))
                else:
                    dialog_title = _("Recent {count} {type} from {channel}").format(count=len(video_list), type=content_type_label, channel=info.get('uploader', _("Channel")))
                channel_url_to_update = info.get('channel_url') or info.get('uploader_url')
                new_channel_data_to_update = {
                    'channel_name': info.get('channel') or info.get('uploader'),
                    'subscriber_count': info.get('channel_follower_count'),
                    'description': (info.get('description', '')[:500] if info.get('description') else None),
                    'last_synced': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                }
            def show_dialog():
                if is_collection:
                    dialog = ChannelCollectionDialog(
                        gui.mainFrame, dialog_title, video_list, self,
                            source_url=url if not is_playlist else None,
                            content_type_label=content_type_label,
                    )
                else:
                    dialog = ChannelVideoDialog(
                        gui.mainFrame, dialog_title, video_list, self,
                        playlist_id_to_update=playlist_id_to_update,
                        new_playlist_data_to_update=new_playlist_data_to_update,
                        channel_url_to_update=channel_url_to_update,
                        new_channel_data_to_update=new_channel_data_to_update,
                        source_url=url if not is_playlist else None,
                        content_type_label=content_type_label,
                    )
                dialog.Show()
                self._play_success_sound()
            wx.CallAfter(show_dialog)
        except Exception as e:
            log.warning("Failed to fetch video list for %s", e)
            # Translators: Error message shown when the add-on fails to download the list of videos from YouTube.
            self._notify_error(_("Failed to fetch video list."), log_message=f"Failed to fetch video list for {url}: {e}")
        finally:
            self.is_long_task_running = False
            self._stop_indicator()
    
    def subscribe_to_channel_worker(self, url):
        """Worker to handle subscribing, now correctly handling playlist URLs and tagging content types."""
        # Translators: Status message shown when the add-on begins the process of subscribing to a YouTube channel.
        ui.message(_("Subscribing to channel..."))
        self._start_indicator()
        self.is_long_task_running = True
        try:
            db_path = self.get_profile_path("subscription.db")
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'playlist_items': '1',
            }
            with self._get_ydl_instance(extra_opts=ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
            video_info = info['entries'][0] if info.get('_type') == 'playlist' and info.get('entries') else info
            if not video_info:
                raise ValueError("Could not retrieve valid video information from the URL.")
            channel_url = video_info.get('channel_url')
            if not channel_url:
                raise ValueError("Channel URL could not be found from the provided link.")
            con = sqlite3.connect(db_path)
            cur = con.cursor()
            cur.execute("SELECT channel_name FROM subscribed_channels WHERE channel_url = ?", (channel_url,))
            existing = cur.fetchone()
            if existing:
                con.close()
                
                def ask_unsubscribe():
                    if wx.MessageBox(
                    # Translators: A confirmation prompt shown when the user tries to subscribe to a channel they are already subscribed to. 
                    # {channel} is the name of the YouTube channel.
                        _("You are already subscribed to '{channel}'.\nWould you like to unsubscribe instead?").format(channel=existing[0]),
                        # Translators: The title of the confirmation dialog when a user is already subscribed to a channel.
                        _("Already Subscribed"),
                        wx.YES_NO | wx.ICON_QUESTION) == wx.YES:
                        self.unsubscribe_from_channel_worker(channel_url, existing[0])
                
                wx.CallAfter(ask_unsubscribe)
                return
            default_content_types = config.conf["YoutubePlus"].get("contentTypesToFetch", ["videos", "shorts", "streams"])
            all_videos = []
            for content_type in default_content_types:
                try:
                    full_url = f"{channel_url.rstrip('/')}/{content_type}"
                    tab_videos = self.get_channel_videos(full_url, channel_name_override=video_info.get('uploader'))
                    if tab_videos:
                        for v in tab_videos:
                            v['content_type'] = content_type
                        all_videos.extend(tab_videos)
                except Exception as e:
                    log.warning("Failed to get videos from %s tab: %s", content_type, e)
            unique_videos = {v['id']: v for v in all_videos if v.get('id')}
            initial_videos = list(unique_videos.values())
            # Translators: Fallback name used when the YouTube channel name cannot be identified.
            channel_name = video_info.get('uploader', _("Unknown Channel"))
            content_types_str = ",".join(default_content_types)
            cur.execute("INSERT INTO subscribed_channels (channel_url, channel_name, content_types) VALUES (?, ?, ?)", (channel_url, channel_name, content_types_str))
            if initial_videos:
                videos_to_insert = [
                    (v.get('id'), channel_url, channel_name, v.get('title'), v.get('duration_str'), v.get('upload_date'), v.get('content_type', 'videos'))
                    for v in initial_videos
                ]
                cur.executemany("INSERT OR IGNORE INTO videos (video_id, channel_url, channel_name, title, duration_str, upload_date, content_type) VALUES (?, ?, ?, ?, ?, ?, ?)", videos_to_insert)
            con.commit()
            con.close()
            new_channel_data = (channel_url, channel_name)
            self._notify_callbacks("subscription_added", new_channel_data)
            # Translators: Success message shown after successfully subscribing to a YouTube channel. 
            # {channel} is the name of the channel.
            self._notify_success(_("Subscribed to {channel}.").format(channel=channel_name))
        except Exception as e:
            # Translators: Error message shown when the subscription process fails.
            self._notify_error(_("Failed to subscribe."), log_message=f"Failed to subscribe to URL {url}: {e}")
        finally:
            self.is_long_task_running = False
            self._stop_indicator()
            
    def unsubscribe_from_channel_worker(self, channel_url, channel_name):
        """Worker to handle unsubscribing from a channel."""
        try:
            db_path = self.get_profile_path("subscription.db")
            con = sqlite3.connect(db_path)
            cur = con.cursor()
            cur.execute("DELETE FROM subscribed_channels WHERE channel_url = ?", (channel_url,))
            deleted_subs = cur.rowcount
            if deleted_subs > 0:
                cur.execute("DELETE FROM videos WHERE channel_url = ?", (channel_url,))
                cur.execute("DELETE FROM seen_videos WHERE video_id NOT IN (SELECT DISTINCT video_id FROM videos WHERE video_id IS NOT NULL)")
                con.commit()
                self._notify_callbacks("subscription_removed", {"channel_url": channel_url})
                # Translators: Success message shown after successfully unsubscribing from a YouTube channel.
                # {channel} is the name of the channel.
                self._notify_delete(_("Successfully unsubscribed from {channel}").format(channel=channel_name))
            else:
                # Translators: Error message shown when trying to unsubscribe from a channel that isn't in the database.
                self._notify_error(_("Failed to unsubscribe - channel not found in database"))
            con.close()
        except Exception as e:
            # Translators: Error message shown when an unexpected database or system error occurs during unsubscription.
            self._notify_error(_("Critical error during unsubscribe."), log_message=f"Critical error unsubscribing {channel_url}: {e}")
            
    def _update_subscription_feed_worker(self, progress_topic=None, silent=False):
        """
        Worker to check for new videos and report detailed progress back to the dialog,
        including the final summary message. Supports aborting mid-process.
        """
        self.backup_profile(auto=True)
        self.is_long_task_running = True
        self._update_aborted = False
        feed_stack = ExitStack()
        try:
            db_path = self.get_profile_path("subscription.db")
            if not silent: self._start_indicator()
            with sqlite3.connect(db_path) as con:
                cur = con.cursor()
                cur.execute("SELECT video_id FROM videos")
                existing_video_ids = {row[0] for row in cur.fetchall()}
                cur.execute("SELECT channel_url, channel_name, content_types FROM subscribed_channels")
                subscribed_channels = cur.fetchall()
                if not subscribed_channels:
                    if progress_topic:
                        # Translators: Progress message shown when no channels are available for update.
                        wx.CallAfter(self._notify_callbacks, progress_topic, {"current": 1, "total": 1, "message": _("No channels to update.")})
                    elif not silent:
                        # Translators: Message shown when the user tries to update the feed but hasn't subscribed to any channels.
                        wx.CallAfter(ui.message, _("No channels to update."))
                    self._notify_callbacks("subscriptions_updated")
                    con.close()
                    return
                feed_ydl = feed_stack.enter_context(self._get_ydl_instance(extra_opts=self._channel_fetch_opts()))
                total_tasks = sum(len(c[2].split(',')) for c in subscribed_channels if c[2])
                current_task = 0
                new_videos_to_cache = []
                for channel_url, channel_name, content_types_str in subscribed_channels:
                    if self._update_aborted:
                        break
                    content_types = content_types_str.split(',') if content_types_str else ["videos", "shorts", "streams"]
                    for content_type in content_types:
                        if self._update_aborted:
                            break
                        current_task += 1
                        if progress_topic:
                            # Translators: Progress message shown while checking a specific channel for new content. 
                            # {channel} is the channel name, {type} is the type of content (videos, shorts, or streams).
                            progress_message = _("Checking {channel} ({type})...").format(channel=channel_name, type=content_type)
                            progress_data = {"current": current_task, "total": total_tasks, "message": progress_message}
                            wx.CallAfter(self._notify_callbacks, progress_topic, progress_data)
                        try:
                            latest_videos = self.get_channel_videos(f"{channel_url}/{content_type}", ydl=feed_ydl)
                            if latest_videos:
                                for video in latest_videos:
                                    video_id = video.get('id')
                                    if video_id and video_id not in existing_video_ids:
                                        new_videos_to_cache.append((
                                            video_id, channel_url, channel_name,
                                            video.get('title'), video.get('duration_str'),
                                            video.get('upload_date'), content_type
                                        ))
                                        existing_video_ids.add(video_id)
                        except Exception as e:
                            log.warning("Could not update %s for %s: %s", content_type, channel_name, e)
                    if self._update_aborted:
                        break
                if new_videos_to_cache:
                    cur.executemany("""
                        INSERT OR IGNORE INTO videos (video_id, channel_url, channel_name, title, duration_str, upload_date, content_type) 
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, new_videos_to_cache)
                    con.commit()
            con.close()  
            if self._update_aborted:
                if progress_topic:
                    # Translators: Message shown in the progress dialog when the update is cancelled by the user.
                    wx.CallAfter(self._notify_callbacks, progress_topic, {"current": current_task, "total": total_tasks, "message": _("Update cancelled.")})
                elif not silent:
                    # Translators: Announcement when the update is aborted.
                    wx.CallAfter(ui.message, _("Update cancelled."))
            else:
                if progress_topic:
                    final_message = _("Update complete. Found {count} new videos.").format(count=len(new_videos_to_cache))
                    final_data = {"current": total_tasks, "total": total_tasks, "message": final_message}
                    wx.CallAfter(self._notify_callbacks, progress_topic, final_data)
                elif not silent:
                    if len(new_videos_to_cache) > 0:
                        # Translators: Message spoken when the update process completes and new videos are found. 
# {count} is the number of new videos discovered.
                        wx.CallAfter(ui.message, _("Found and added {count} new videos.").format(count=len(new_videos_to_cache)))
                    else:
                        # Translators: Message spoken when the update process completes but no new videos were found.
                        wx.CallAfter(ui.message, _("No new videos found."))
            self._notify_callbacks("subscriptions_updated")
        except Exception as e:
            log.exception("Error updating subscription feed.")
            if progress_topic:
                # Translators: Error message shown if the update process fails due to an unexpected error.
                wx.CallAfter(self._notify_callbacks, progress_topic, {"message": _("Error updating feed."), "current": 1, "total": 1})
        finally:
            feed_stack.close()
            self.is_long_task_running = False
            self._update_aborted = False
            if not silent: self._stop_indicator()

    def stop_subscription_update(self):
        self._update_aborted = True
        
    def _download_choice_worker(self, url):
        clean_url = self._validate_video_url_and_notify(url)
        if not clean_url:
            return
        self._start_indicator()
        try:
            self.is_long_task_running = True
            info = self.get_video_info(url)
            # Translators: Fallback title used when the name of the video to be downloaded cannot be retrieved.
            title = info.get('title', _("Unknown Video"))
            duration = self._format_duration_verbose(info.get('duration', 0))
            wx.CallAfter(self._show_download_dialog, url, title, duration)
        except Exception as e:  
            log.warning("Could not get video info for download. Error: %s", e)
            # Translators: Error message shown when the add-on cannot fetch video details (like title or formats) before downloading.
            self._notify_error(_("Failed to get video info for download. Details: {}").format(e))
            self._stop_indicator()
        finally:
            self.is_long_task_running = False

    def _direct_download_worker(self, url, choice):
        # Translators: Status message shown when the add-on is fetching video details before starting a direct download.
        ui.message(_("Getting video info for download..."))
        self._start_indicator()
        try:
            self.is_long_task_running = True
            info = self.get_video_info(url)
            # Translators: Fallback title used when the name of the video cannot be retrieved during direct download.
            title = info.get('title', _("Unknown Video"))
            self._perform_download_worker(url, choice, title)
        except Exception as e:
            log.warning("Failed to initiate direct download for %s", e)
            wx.CallAfter(
                self._notify_callbacks,
                "download_progress",
                {'status': 'error'}
            )
            # Translators: Error message shown when a direct download fails to start. {error} is the technical error message.
            self._notify_error(_("Failed to start download: {error}").format(error=e))
        finally:
            self.is_long_task_running = False
            self._stop_indicator()
            
    def _show_download_dialog(self, url, title, duration):
        self._pause_indicator()
        # Translators: Question shown in the dialog when asking the user to choose between downloading video or audio.
        dlg = wx.MessageDialog(gui.mainFrame, _("What would you like to download?"),
            # Translators: Title of the download selection dialog. {title} is the video title, {duration} is the length of the video.
            _("Download: {title} ({duration})").format(title=title, duration=duration),
            wx.YES_NO | wx.CANCEL | wx.ICON_QUESTION)
            # Translators: Labels for buttons in the download dialog. 
        # The ampersand (&) precedes the character used as a keyboard shortcut.
        dlg.SetYesNoCancelLabels(_("Download &Video"), _("Download &Audio"), _("Ca&ncel"))
        result = dlg.ShowModal()
        dlg.Destroy()
        choice = None
        if result == wx.ID_YES:
            choice = 'video'
        elif result == wx.ID_NO:
            choice = 'audio'
        if choice:
            self._resume_indicator()
            wx.CallAfter(lambda: DownloadProgressDialog(gui.mainFrame, self).Show())
            threading.Thread(target=self._perform_download_worker, args=(url, choice, title, ), daemon=True).start()
        else:
            self._stop_indicator()

    def _download_progress_hook(self, d):
        """
        Progress hook for yt-dlp. Called frequently during download.
        Fires 'download_progress' callbacks consumed by DownloadProgressDialog.
        Raises DownloadCancelled if user requested cancel.
        """
        if self._download_cancelled:
            raise yt_dlp.utils.DownloadCancelled()
        if d['status'] == 'downloading':
            downloaded = d.get('downloaded_bytes', 0)
            total = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
            speed = d.get('speed') or 0
            eta = d.get('eta')
            percent = int(downloaded / total * 100) if total else -1
            wx.CallAfter(
                self._notify_callbacks,
                "download_progress",
                {
                    'status': 'downloading',
                    'percent': percent,
                    'downloaded_bytes': downloaded,
                    'total_bytes': total,
                    'speed': speed,
                    'eta': eta,
                }
            )
        elif d['status'] == 'finished':
            wx.CallAfter(
                self._notify_callbacks,
                "download_progress",
                {'status': 'finished', 'percent': 100}
            )

    def cancel_download(self):
        """Called by DownloadProgressDialog when user presses Cancel."""
        self._download_cancelled = True

    def _convert_srt_to_txt(self, srt_path):
        """
        Convert SRT file to plain text.
        Strips timecodes, index numbers, and HTML tags.
        Skips consecutive duplicate lines.
        Returns path of the generated .txt file.
        """
        import re as _re
        txt_path = _re.sub(r'\.[^.]+$', '.txt', srt_path)
        with open(srt_path, 'r', encoding='utf-8-sig') as f:
            content = f.read()
        blocks = _re.split(r'\n{2,}', content.replace('\r\n', '\n').replace('\r', '\n'))
        lines_out = []
        last_text = None
        for block in blocks:
            parts = block.strip().split('\n')
            if len(parts) < 3:
                continue
            if not _re.match(r'\d{2}:\d{2}:\d{2},\d{3}\s*-->', parts[1]):
                continue
            text_lines = []
            for line in parts[2:]:
                line = _re.sub(r'<[^>]+>', '', line)
                line = _re.sub(r'^>>\s*', '', line).strip()
                if line:
                    text_lines.append(line)
            text = '\n'.join(text_lines)
            if not text or text == last_text:
                continue
            last_text = text
            lines_out.append(text)
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines_out))
        return txt_path

    def _refresh_path_env_from_registry(self):
        """
        Re-reads PATH from both HKCU and HKLM Environment registry keys and
        merges it into this process's os.environ['PATH']. Needed because
        installers like winget update the persistent (registry) PATH, but a
        long-running process like NVDA doesn't pick that up automatically --
        without this, a freshly-installed ffmpeg would stay invisible to
        shutil.which() until NVDA is restarted.
        """
        try:
            paths = [os.environ.get('PATH', '')]
            for hive, subkey in [
                (winreg.HKEY_CURRENT_USER, r'Environment'),
                (winreg.HKEY_LOCAL_MACHINE, r'SYSTEM\CurrentControlSet\Control\Session Manager\Environment'),
            ]:
                try:
                    with winreg.OpenKey(hive, subkey) as key:
                        value, _reg_type = winreg.QueryValueEx(key, 'Path')
                        paths.append(value)
                except OSError:
                    pass
            os.environ['PATH'] = os.pathsep.join(p for p in paths if p)
        except Exception:
            log.exception("YoutubePlus: failed to refresh PATH from registry after FFmpeg install.")

    def _find_ffmpeg_path(self):
        """
        Locates ffmpeg.exe. Prefers the normal PATH lookup, but falls back to
        WinGet's per-user Links folder -- winget updates the registry PATH on
        install, but a long-running process like NVDA won't see that until
        restarted, so this fallback lets a freshly-installed FFmpeg be used
        immediately by yt-dlp (via ffmpeg_location) without an NVDA restart.
        """
        ffmpeg_path = shutil.which("ffmpeg")
        if ffmpeg_path:
            return ffmpeg_path
        local_appdata = os.environ.get("LOCALAPPDATA", "")
        if local_appdata:
            winget_link = os.path.join(local_appdata, "Microsoft", "WinGet", "Links", "ffmpeg.exe")
            if os.path.exists(winget_link):
                os.environ["PATH"] = os.path.dirname(winget_link) + os.pathsep + os.environ.get("PATH", "")
                return winget_link
        return None

    def _ask_install_ffmpeg(self):
        """Runs on the main thread. Asks the user whether to auto-install FFmpeg via winget."""
        result = wx.MessageBox(
            # Translators: Prompt asking whether to automatically install FFmpeg via winget, needed for video downloads.
            _("FFmpeg was not found on this system, which is required to download videos. Would you like YoutubePlus to install it automatically via winget?"),
            # Translators: Title of the FFmpeg installation prompt dialog.
            _("FFmpeg Required"),
            wx.YES_NO | wx.ICON_QUESTION
        )
        self._ffmpeg_user_choice = (result == wx.YES)
        self._ffmpeg_choice_event.set()

    def _ensure_ffmpeg_available(self):
        """
        Returns a path to ffmpeg.exe (installing it via winget first if
        necessary) so the caller can pass it straight into yt-dlp's
        ffmpeg_location option -- returns None if the download should be
        aborted. Used both for video downloads (always, since merging is
        mandatory) and for audio downloads when the user has selected a
        format that requires conversion. Pauses the progress indicator while waiting on the user's
        yes/no answer so it doesn't keep beeping through a decision point;
        resumes it right after (which also means it keeps beeping throughout
        the winget install itself, since that runs in this same thread).
        """
        ffmpeg_path = self._find_ffmpeg_path()
        if ffmpeg_path:
            return ffmpeg_path
        if not shutil.which("winget"):
            # Translators: Error shown when neither FFmpeg nor winget can be found, so a video download cannot proceed.
            wx.CallAfter(ui.message, _("Could not find FFmpeg or winget on this system. Video downloads require FFmpeg. Please install FFmpeg manually or update the Windows App Installer."))
            return None
        self._pause_indicator()
        self._ffmpeg_choice_event.clear()
        self._ffmpeg_user_choice = None
        wx.CallAfter(self._ask_install_ffmpeg)
        self._ffmpeg_choice_event.wait()
        self._resume_indicator()
        if not self._ffmpeg_user_choice:
            wx.CallAfter(ui.message, _("Download cancelled."))
            return None
        # Translators: Status message shown while FFmpeg is being installed automatically via winget.
        wx.CallAfter(ui.message, _("Installing FFmpeg via winget..."))
        # Translators: Shown in the download progress window's title/filename fields while FFmpeg
        # is installing, so it's clear this isn't the video's own filename.
        wx.CallAfter(self._notify_callbacks, "download_started", {'title': _("FFmpeg (via winget)")})
        # Kick the progress dialog into a dedicated "installing" pulse mode, since
        # winget's own install progress isn't parsed here (unlike yt-dlp's
        # progress_hooks, subprocess.run() gives us no data until it exits) --
        # without this the dialog just sits at "Preparing..." with no activity.
        wx.CallAfter(self._notify_callbacks, "download_progress", {'status': 'installing'})
        try:
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
            result = subprocess.run(
                ["winget", "install", "--id", "Gyan.FFmpeg", "-e",
                 "--silent", "--accept-package-agreements", "--accept-source-agreements"],
                startupinfo=startupinfo,
                creationflags=subprocess.CREATE_NO_WINDOW,
                capture_output=True,
                text=True,
                timeout=600,
            )
            log.debug(f"YoutubePlus: winget install exit code {result.returncode}. stdout: {result.stdout} stderr: {result.stderr}")
        except Exception as e:
            log.error(f"YoutubePlus: winget install failed to run: {e}")
            # Translators: Error shown when running winget to install FFmpeg fails outright.
            wx.CallAfter(ui.message, _("Failed to install FFmpeg."))
            return None
        self._refresh_path_env_from_registry()
        ffmpeg_path = self._find_ffmpeg_path()
        if ffmpeg_path:
            # Translators: Success message shown once FFmpeg has been installed automatically.
            wx.CallAfter(ui.message, _("FFmpeg installed successfully."))
            return ffmpeg_path
        else:
            log.error("YoutubePlus: winget install finished but ffmpeg still not found.")
            # Translators: Error shown when the FFmpeg installation via winget did not result in a usable ffmpeg.
            wx.CallAfter(ui.message, _("FFmpeg installation did not complete successfully."))
            return None

    def _perform_download_worker(self, url, choice, title):
        self._download_cancelled = False
        resolved_ffmpeg_path = None
        try:
            self.is_long_task_running = True
            audio_format = config.conf["YoutubePlus"].get("audioFormat", "source")
            needs_ffmpeg = (choice == 'video') or (choice == 'audio' and audio_format != 'source')
            if needs_ffmpeg:
                resolved_ffmpeg_path = self._ensure_ffmpeg_available()
                if not resolved_ffmpeg_path:
                    wx.CallAfter(self._notify_callbacks, "download_progress", {'status': 'error'})
                    return
            # Translators: Status message shown when a download process begins. {title} is the video title.
            wx.CallAfter(ui.message, _("Starting download of {title}...").format(title=title))
            save_path = config.conf["YoutubePlus"].get("exportPath", "") or os.path.join(os.path.expanduser("~"), "Desktop")
            output_template = os.path.join(save_path, '%(title)s.%(ext)s')
            if not os.path.exists(save_path):
                os.makedirs(save_path)
            opts = {'progress_hooks': [self._download_progress_hook]}
            if needs_ffmpeg:
                opts['ffmpeg_location'] = resolved_ffmpeg_path
            if choice == 'video':
                # YouTube no longer serves progressive (muxed) streams for most
                # videos, so merging separate video+audio via FFmpeg is required.
                video_quality = config.conf["YoutubePlus"].get("videoQuality", "best")
                video_container = config.conf["YoutubePlus"].get("videoContainer", "mp4")
                height_filter = f"[height<={video_quality}]" if video_quality != "best" else ""
                opts['format'] = (
                    f'bv*{height_filter}[ext={video_container}]+ba[ext=m4a]/'
                    f'b{height_filter}[ext={video_container}]/'
                    f'bv*{height_filter}+ba/b{height_filter}/best'
                )
                opts['merge_output_format'] = video_container
                opts['outtmpl'] = output_template
            elif choice == 'audio':
                if audio_format == 'source':
                    opts['format'] = 'bestaudio[acodec=aac]/140/bestaudio[ext=m4a]/bestaudio'
                else:
                    opts['format'] = 'bestaudio/best'
                    audio_quality = config.conf["YoutubePlus"].get("audioQuality", "best")
                    postprocessor = {'key': 'FFmpegExtractAudio', 'preferredcodec': audio_format}
                    if audio_quality != 'best':
                        postprocessor['preferredquality'] = audio_quality
                    opts['postprocessors'] = [postprocessor]
                opts['outtmpl'] = output_template
            wx.CallAfter(self._notify_callbacks, "download_started", {'title': title})
            try:
                with self._get_ydl_instance(extra_opts=opts, full_formats=True) as ydl:
                    ydl.download([url])
                if not self._download_cancelled:
                    wx.CallAfter(self._notify_callbacks, "download_progress", {'status': 'complete'})
                    # Translators: Success message shown when a video or audio file has finished downloading. {title} is the file name.
                    self._notify_success(_("Download complete: {title}").format(title=title))
            except yt_dlp.utils.DownloadCancelled:
                wx.CallAfter(self._notify_callbacks, "download_progress", {'status': 'cancelled'})
                self._cleanup_part_files(save_path)
                # Translators: Message shown when the user cancels a download in progress.
                wx.CallAfter(ui.message, _("Download cancelled."))
            except DownloadError as e:
                if "Requested format is not available" in str(e) and choice == 'audio':
                    # Translators: Warning message shown when the requested audio-only format isn't available,
                    # and the add-on is switching to download a video file instead.
                    wx.CallAfter(ui.message, _("Audio-only format not found. Attempting to download a video file with audio instead..."))
                    log.warning("Audio-only format not found. Falling back to video format 18.")
                    fallback_opts = opts.copy()
                    fallback_opts['format'] = '18'
                    with self._get_ydl_instance(extra_opts=fallback_opts, full_formats=True) as ydl:
                        ydl.download([url])
                    wx.CallAfter(self._notify_callbacks, "download_progress", {'status': 'complete'})
                    # Translators: Success message shown when the download finished by using a video format as a fallback for audio.
                    self._notify_success(_("Download complete (as MP4 video file): {title}").format(title=title))
                else:
                    raise e
        except DownloadError as e:
            wx.CallAfter(self._notify_callbacks, "download_progress", {'status': 'error'})
            # Translators: Error message shown when the download process fails.
            self._notify_error(_("Download failed."), log_message=f"Download failed for {title}: {e}")
        except Exception as e:
            wx.CallAfter(self._notify_callbacks, "download_progress", {'status': 'error'})
            # Translators: Error message shown when the download process fails.
            self._notify_error(_("Download failed."), log_message=f"Download failed for {title}: {e}")
        finally:
            self._download_cancelled = False
            self.is_long_task_running = False
            self._stop_indicator()

    def _cleanup_part_files(self, directory):
        """ลบ .part files ที่ yt-dlp สร้างค้างไว้หลัง cancel"""
        try:
            for fname in os.listdir(directory):
                if fname.endswith('.part'):
                    fpath = os.path.join(directory, fname)
                    os.remove(fpath)
                    log.debug(f"Removed partial download: {fpath}")
        except Exception as e:
            log.warning(f"Could not clean up .part files in {directory}: {e}")
        

    def _Youtube_worker(self, query, count, source_dialog, filters=None):
        """
        A simplified worker that takes a raw query and the desired number of results.
        `filters`, if given, is a dict with any of the keys 'sort_by',
        'upload_date', 'content_type', 'duration' (see
        utils.build_youtube_search_params for allowed values). When omitted
        or empty, this keeps using the original ytsearchN: pseudo-URL, since
        that extractor is faster and remains the common case -- filters
        require hitting the real search results page instead (see
        utils.build_youtube_search_url for why ytsearchN: can't do this).

        Channel and playlist results get their own item shape (is_channel /
        is_collection flags + a proper channel_url / playlist_url) instead
        of being treated as videos -- VideoActionMixin.on_open_video and
        .on_copy dispatch on these flags so opening/copying a channel or
        playlist result doesn't build a broken youtu.be/watch?v= link.
        """
        # Translators: Status message shown when the add-on starts searching YouTube. {query} is the search text.
        ui.message(_("Searching for '{query}'...").format(query=query))
        self._start_indicator()
        self.is_long_task_running = True
        try:
            opts = {'quiet': True, 'no_warnings': True, 'extract_flat': 'in_playlist'}
            if filters:
                search_prefix = utils.build_youtube_search_url(query, **filters)
                opts['playlistend'] = count
            else:
                search_prefix = f"ytsearch{count}:{query}"
            with self._get_ydl_instance(extra_opts=opts) as ydl:
                info = ydl.extract_info(search_prefix, download=False)
            results_list = []
            # If a content-type filter was explicitly requested, trust it
            # instead of guessing from entry['_type'] -- YouTube already
            # constrained the result set server-side via `sp=`, so every
            # entry returned is that type by construction. `_type` is only
            # needed as a fallback for the unfiltered ("Any") case, where
            # results legitimately mix videos/channels/playlists and we have
            # no other way to tell them apart per-entry.
            forced_type = (filters or {}).get('content_type')
            if 'entries' in info:
                for entry in info.get('entries', []):
                    if entry and entry.get('id'):
                        entry_id = entry.get('id')
                        entry_type = forced_type or entry.get('_type')
                        if entry_type == 'channel':
                            channel_url = (
                                entry.get('url') or entry.get('webpage_url')
                                or entry.get('channel_url')
                                or (f"https://www.youtube.com/{entry_id}" if str(entry_id).startswith('@')
                                    else f"https://www.youtube.com/channel/{entry_id}")
                            )
                            item = {
                                'id': entry_id,
                                # Translators: Abbreviation for "Not Available".
                                'title': entry.get('title') or entry.get('channel') or _("[Unavailable video]"),
                                # Translators: Label shown in search results to indicate the item is a YouTube channel.
                                'duration_str': _("Channel"),
                                'channel_name': entry.get('title') or entry.get('channel'),
                                'channel_url': channel_url,
                                'is_channel': True,
                            }
                        elif entry_type == 'playlist':
                            playlist_url = (
                                entry.get('url') or entry.get('webpage_url')
                                or f"https://www.youtube.com/playlist?list={entry_id}"
                            )
                            # playlist_count isn't reliably populated on the
                            # compact stub entries a search results page
                            # returns (unlike fetching a real playlist), so
                            # don't try to show a count at all here --
                            # _show_search_results renders this column as
                            # "Type" (not "Videos") for search results, and
                            # this literal word is the value shown there.
                            item = {
                                'id': entry_id,
                                'playlist_url': playlist_url,
                                # Translators: Abbreviation for "Not Available".
                                'title': entry.get('title') or _("[Unavailable video]"),
                                # Translators: Value shown in the "Type" column for a playlist search result.
                                'duration_str': _("Playlist"),
                                'channel_name': entry.get('channel') or entry.get('uploader'),
                                'channel_url': entry.get('channel_url') or entry.get('uploader_url'),
                                'is_collection': True,
                            }
                        else:
                            item = {
                                'id': entry_id,
                                # Translators: Abbreviation for "Not Available".
                                'title': entry.get('title') or _("[Unavailable video]"),
                                'duration_str': self._format_duration_verbose(entry.get('duration', 0)),
                                'channel_name': entry.get('channel'),
                                'channel_url': entry.get('channel_url')
                            }
                        results_list.append(item)
            if not results_list:
                # Translators: Message shown when a YouTube search returns no results. {query} is the search text.
                wx.CallAfter(ui.message, _("No results found for '{query}'.").format(query=query))
            else:
                self._add_search_history(keyword=query, result_count=count, filters=filters)
                # Translators: Title of the dialog that displays YouTube search results. {query} is the search text.
                dialog_title = _("Search Results for '{query}'").format(query=query)
                wx.CallAfter(self._show_search_results, results_list, dialog_title, source_dialog, forced_type)
        except Exception as e:
            log.warning("Failed to perform Youtube for '%s': %s", query, e)
            # Translators: Error message shown when an error occurs during the YouTube search process.
            wx.CallAfter(ui.message, _("Failed to perform search."))
        finally:
            self.is_long_task_running = False
            self._stop_indicator()

    def openMessagesDialog(self):
        gui.mainFrame.prePopup()
        # Translators: Title of the live chat window.
        # The first string is used when the chat is active ({title} is the video title).
        # The second string "(stopped)" is used when the chat session has ended or is disconnected.
        dialog_title = _("Live chat of {title}").format(title=self.live_chat_title) if self.active else _("Live chat (stopped)")
        self.dialog = MessagesDialog(gui.mainFrame, dialog_title, self)
        self.dialog.Show()
        self._play_success_sound()
        gui.mainFrame.postPopup()
        
    def _finish_chat_setup(self, video_id, title):
        """Finalizes chat setup on the main thread and starts the worker."""
        if self.active:
            if video_id == self.live_chat_video_id:
                # Same stream as the one already being monitored: nothing to restart.
                self._stop_indicator()
                self._show_current_live_chat()
                return
            # A different stream: only switch after the user confirms.
            self._pause_indicator()
            dlg = wx.MessageDialog(
                gui.mainFrame,
                # Translators: Confirmation shown when the user asks to receive a live chat while another one is already being received. {current} is the title of the chat being received, {new} is the title of the new one.
                _("You are already receiving the live chat of '{current}'.\n\nStop it and receive the live chat of '{new}' instead? You will be asked whether to save the messages collected so far.").format(current=self.live_chat_title, new=title),
                # Translators: Title of the dialog asking whether to switch to another live chat.
                _("Switch Live Chat?"),
                wx.YES_NO | wx.NO_DEFAULT | wx.ICON_QUESTION
            )
            result = dlg.ShowModal()
            dlg.Destroy()
            if result != wx.ID_YES:
                self._stop_indicator()
                return
            if MessagesDialog._instance:
                MessagesDialog._instance.Close()
            self.stopChatMonitoring(silent=True, offer_export=False)
            # Offer to save the chat being replaced before it is discarded.
            self._export_chat(switching=True)
            self._resume_indicator()
        # Translators: Status message shown when the add-on starts connecting to the live chat of a stream. {title} is the video title.
        ui.message(_("Connecting to live chat of {title}...").format(title=title))
        try:
            self.chat = pytchat.create(video_id=video_id)
            if not self.chat.is_alive():
                raise RuntimeError("Chat is not active on this video (pytchat check).")
            self.video_title = title
            self.live_chat_title = title  
            self.active = True
            self.live_chat_video_id = video_id
            with self._messages_lock:
                self.messages = []
            self.first_chat_message_spoken = False
            # A fresh event per session: a replaced worker that is slow to exit keeps
            # seeing its own (set) event and can never be revived by a new session.
            self._stop_event = threading.Event()
            self._worker_thread = threading.Thread(target=self._chat_monitor_worker, args=(self.chat, self._stop_event), daemon=True)
            self._worker_thread.start()
            self._sync_voice_profile()
        except Exception as e:
            self._stop_indicator()
            log.exception("Failed to finalize chat setup.")
            # Translators: Error message shown when the add-on fails to connect to the YouTube live chat. 
            # {error} is the technical details of the failure.
            wx.CallAfter(ui.message, _("Could not receive live chat: {error}").format(error=e))
            self.stopChatMonitoring(silent=True)

    def stopChatMonitoring(self, silent=False, offer_export=True):
        if not self.active and self._worker_thread is None:
            if not silent:
                # Translators: Message shown when the user tries to stop live chat monitoring, but it's not currently running.
                ui.message(_("Chat monitoring is not active."))
            return
        self._stop_event.set() # Signal the thread to stop
        if self.chat:
            self.chat.terminate()
        if self._worker_thread and self._worker_thread.is_alive():
            # The thread will exit quickly due to the responsive sleep. A short join is fine.
            self._worker_thread.join(timeout=2.0)
        if not silent:
            # Translators: Status message shown when the live chat monitoring has been successfully stopped.
            ui.message(_("Chat monitoring stopped."))
        if self.messages and offer_export:
            wx.CallAfter(self._export_chat)
        # Reset state
        self.active = False
        self._voice_profile.release()
        self.live_chat_video_id = None
        self._worker_thread = None
        self.chat = None
        self.last_message_index = -1
        # No need to clear self.messages here, so users can review the chat after stopping.
        if MessagesDialog._instance:
            # Translators: The title of the live chat window after it has been stopped. 
            # {title} is the name of the YouTube video.
            wx.CallAfter(MessagesDialog._instance.SetTitle, _("Live chat of {title} (stopped)").format(title=self.video_title))
    def show_comments_dialog(self, title, comments_data, is_replay_data=False):
        gui.mainFrame.prePopup()
        # The CommentsDialog is self-contained after receiving the data.
        dialog = CommentsDialog(gui.mainFrame, title, comments_data, is_replay_data)
        dialog.Show()
        self._play_success_sound()
        gui.mainFrame.postPopup()

    def _show_subscription_feed_directly(self):
        """Directly shows the new tabbed subscription feed dialog."""
        #log.critical("!!! _show_subscription_feed_directly was called. This is the trigger for SubDialog to appear. !!!")
        try:
            db_path = self.get_profile_path("subscription.db")
            con = sqlite3.connect(db_path)
            cur = con.cursor()
            cur.execute("SELECT COUNT(*) FROM subscribed_channels")
            if cur.fetchone()[0] == 0:
                con.close()
                # Translators: Message shown when the user tries to open the subscription feed but has not added any channels yet.
                ui.message(_("You haven't subscribed to any channels yet."))
                return
            con.close()
            gui.mainFrame.prePopup()
            dialog = SubDialog(gui.mainFrame, self)
            dialog.Show()
            gui.mainFrame.postPopup()
        except Exception as e:
            log.exception("Failed to load subscription feed from database.")
            # Translators: Error message shown when the add-on cannot read the subscription data from the local database.
            ui.message(_("Error loading subscription feed from database."))

    def _show_search_results(self, results_list, title, parent_dialog, content_type=None):
        """
        Creates and shows the search results dialog with the correct parent.
        When results were filtered to playlists only (content_type ==
        'playlist'), uses ChannelCollectionDialog instead of
        ChannelVideoDialog -- that dialog already has the right actions for
        browsing a playlist (Show Videos, Open on Browser, Add to
        Favorites, Describe Cover) instead of forcing playlist rows through
        VideoActionMixin's video-only Action menu, where "expanding" a
        playlist result never actually worked.
        """
        gui.mainFrame.prePopup()
        # ถ้า parent เป็น mainFrame (เรียกจาก script หรือ SearchHistoryPanel) ใช้ Show
        # ถ้า parent เป็น SearchDialog ใช้ ShowModal แล้ว Destroy
        is_modal = parent_dialog is not None and parent_dialog is not gui.mainFrame
        dialog_parent = parent_dialog if is_modal else gui.mainFrame
        if content_type == 'playlist':
            dialog = ChannelCollectionDialog(
                dialog_parent, title, results_list, self,
                content_type_label=_("Playlists"),
                # Translators: Column header used instead of "Videos" for
                # search results filtered to playlists, since a reliable
                # video count usually isn't available here.
                list_column_label=_("Type"),
            )
        elif content_type == 'channel':
            dialog = ChannelVideoDialog(
                dialog_parent, title, results_list, self,
                is_channel_list=True,
            )
        else:
            dialog = ChannelVideoDialog(
                dialog_parent, title, results_list, self
            )
        if is_modal:
            dialog.ShowModal()
            if dialog:
                try:
                    dialog.Destroy()
                except RuntimeError:
                    pass
        else:
            dialog.Show()
        gui.mainFrame.postPopup()

    
    def prune_all_videos_worker(self):
            """Worker to delete ALL videos from the database after confirmation."""
            # Translators: A heavy warning message shown before deleting all videos from the local database. 
            # It warns that the action is permanent but keeps the subscribed channels.
            confirm_msg = _("This will permanently delete ALL videos from your subscription feed, leaving only the list of subscribed channels. This action cannot be undone.\n\nAre you sure you want to continue?")
            
            def ask_confirmation():
                # Translators: Title of the confirmation dialog for clearing all videos in the database.
                confirm = wx.MessageBox(confirm_msg, _("Confirm Clearing All Videos"), wx.YES_NO | wx.ICON_EXCLAMATION)
                if confirm != wx.YES:
                    return
                # Translators: Status message shown when the process of deleting all videos begins.
                ui.message(_("Clearing all feed videos..."))
                threading.Thread(target=self._execute_pruning_all, daemon=True).start()
            wx.CallAfter(ask_confirmation)

    def _execute_pruning_all(self):
            """The actual database deletion part for clearing ALL videos."""
            try:
                db_path = self.get_profile_path("subscription.db")
                con = sqlite3.connect(db_path)
                cur = con.cursor()
                cur.execute("DELETE FROM videos")
                rows_deleted = cur.rowcount
                con.commit()
                con.close()
                # Translators: Success message shown after finishing the process of clearing videos from the database. 
                # {count} is the total number of video records that were removed.
                self._notify_delete(_("Clearing complete. All {count} videos were deleted.").format(count=rows_deleted))
                self._notify_callbacks("subscriptions_updated")
            except Exception as e:
                log.exception("Failed to prune all videos from database.")
                # Translators: Error message shown if the process of deleting all videos from the database fails due to a technical issue.
                wx.CallAfter(ui.message, _("An error occurred while clearing all videos."))

    @script(description=_("an YoutubePlus layer commands."),
    gesture="kb:NVDA+y")
    def script_YoutubePlusLayer(self, gesture):
        if self.toggling:
            self.handle_error(gesture)
            return
        self.bindGestures(self.__YoutubePlusGestures)
        self.toggling = True
        self._notify_layer_activated()
        
    @script(description="Show Live chat or Comments / live chat Replay from current page or clipboard URL.")
    def script_getData(self, gesture):
        messy_url = self._find_youtube_url()
        if not messy_url:
            # Translators: Error message shown when the add-on cannot find a YouTube URL neither in the active browser window nor in the clipboard.
            return ui.message(_("YouTube URL not found in current window or clipboard."))
        url = self._clean_youtube_url(messy_url)
        threading.Thread(target=self.get_data_for_url, args=(url,), daemon=True).start()

    @script(description="Show video info from current page or clipboard URL.")
    def script_getInfo(self, gesture):
        messy_url = self._find_youtube_url()
        if not messy_url:
            # Translators: Error message shown when the add-on cannot find a YouTube URL neither in the active browser window nor in the clipboard.
            return ui.message(_("YouTube URL not found in current window or clipboard."))
        url = self._clean_youtube_url(messy_url)
        # Translators: Generic status message shown when the add-on is fetching data about a video from YouTube.
        ui.message(_("Getting video info..."))
        threading.Thread(target=self._get_info_worker, args=(url, ), daemon=True).start()

    @script(description="Show video chapters/timestamps from current page or clipboard URL.")
    def script_showChapters(self, gesture):
        messy_url = self._find_youtube_url()
        if not messy_url:
            # Translators: Error message shown when the add-on cannot find a YouTube URL neither in the active browser window nor in the clipboard.
            return ui.message(_("YouTube URL not found in current window or clipboard."))
        url = self._clean_youtube_url(messy_url)
        # Translators: Status message shown when the add-on is fetching the list of timestamps or chapters from a video's description.
        ui.message(_("Getting chapters..."))
        threading.Thread(target=self._show_chapters_worker, args=(url, ), daemon=True).start()

    @script(
        # Translators: Presented in input help mode.
        description=_("Download subtitles from current page or clipboard URL.")
    )
    def script_downloadSubtitle(self, gesture):
        messy_url = self._find_youtube_url()
        if not messy_url:
            # Translators: Error message shown when the add-on cannot find a YouTube URL neither in the active browser window nor in the clipboard.
            return ui.message(_("YouTube URL not found in current window or clipboard."))
        url = self._clean_youtube_url(messy_url)
        threading.Thread(target=self._subtitle_worker, args=(url,), daemon=True).start()
        
    @script(description="Download video or audio from current page or clipboard URL.")
    def script_downloadClip(self, gesture):
        messy_url = self._find_youtube_url()
        if not messy_url:
            # Translators: Error message shown when the add-on cannot find a YouTube URL neither in the active browser window nor in the clipboard.
            return ui.message(_("YouTube URL not found in current window or clipboard."))
        url = self._clean_youtube_url(messy_url)
        # Translators: Status message shown when the add-on is fetching technical details (like available formats) specifically for starting a download.
        ui.message(_("Getting video info for download..."))
        threading.Thread(target=self._download_choice_worker, args=(url, ), daemon=True).start()

    @script(description="Describe the video's thumbnail using Be My Eyes, from current page or clipboard URL.")
    def script_describeThumbnail(self, gesture):
        messy_url = self._find_youtube_url()
        if not messy_url:
            # Translators: Error message shown when the add-on cannot find a YouTube URL neither in the active browser window nor in the clipboard.
            return ui.message(_("YouTube URL not found in current window or clipboard."))
        url = self._clean_youtube_url(messy_url)
        threading.Thread(target=self.describe_thumbnail_worker, args=(url,), daemon=True).start()

    @script(description="Show help dialog.")
    def script_displayHelp(self, gesture):
        gui.mainFrame.prePopup()
        dialog = HelpDialog(gui.mainFrame)
        dialog.Show()
        gui.mainFrame.postPopup()

    @script(description="Stop live chat monitoring.")
    def script_stopMonitor(self, gesture):
        self.stopChatMonitoring()

    @script(description="Show live chat messages  dialog.")
    def script_showMessagesDialog(self, gesture):
        if not self.active:
            # Translators: Message shown when the user tries to perform a live chat action, but no chat monitoring session is active.
            ui.message(_("No stream is currently being monitored."))
            return
        self.openMessagesDialog()

    @script(description="Toggle automatic speaking of incoming messages from live chat monitroring.")
    def script_toggleAutoSpeak(self, gesture):
        is_enabled = not config.conf["YoutubePlus"].get("autoSpeak", True)
        config.conf["YoutubePlus"]["autoSpeak"] = is_enabled
        self._sync_voice_profile()
        # Translators: Status messages shown when toggling the automatic reading of live chat messages.
        # The first string is for when it's turned on, the second for when it's turned off.
        ui.message(_("Automatic message speaking enabled.") if is_enabled else _("Automatic message speaking disabled."))

    @script(description=_("Show favorite videos dialog."))
    def script_showFavVideoDialog(self, gesture):
        gui.mainFrame.prePopup()
        dialog = FavsDialog(gui.mainFrame, self, 0)
        dialog.Show()
        gui.mainFrame.postPopup()
    
    @script(description=_("Show favorite channels dialog."))
    def script_showFavChannelDialog(self, gesture):
        gui.mainFrame.prePopup()
        dialog = FavsDialog(gui.mainFrame, self, 1)
        dialog.Show()
        gui.mainFrame.postPopup()
        
    @script(description=_("Show favorite playlists dialog."))
    def script_showFavPlaylistDialog(self, gesture):
        gui.mainFrame.prePopup()
        dialog = FavsDialog(gui.mainFrame, self, 2)
        dialog.Show()
        gui.mainFrame.postPopup()

    @script(description=_("Show watch list dialog."))
    def script_showWatchListDialog(self, gesture):
        gui.mainFrame.prePopup()
        dialog = FavsDialog(gui.mainFrame, self, 3)
        dialog.Show()
        gui.mainFrame.postPopup()

    @script(description=_("Show a menu to add the current page URL to favorites or subscriptions."))
    def script_showAddMenu(self, gesture):
        url = self._find_youtube_url()
        if not url:
            # Translators: Message shown when the add-on finds a URL, but it is not a valid YouTube link, or no link is found at all.
            ui.message(_("No specific YouTube URL found in the current window or clipboard."))
            return
        gui.mainFrame.prePopup()
        try:
            temp_frame = wx.Frame(gui.mainFrame, -1, "AddMenu Host", size=(1,1), pos=(-100,-100))
            temp_frame.Show()
            menu = wx.Menu()
            self.add_menu_choices = {
                # Translators: Menu item to add a video to the favorites list.
                wx.ID_HIGHEST + 10: (_("Add to Favorite &Videos"), lambda: self._on_add_to_video_fav(url)),
                # Translators: Menu item to add a channel to the favorite channels list.
                wx.ID_HIGHEST + 11: (_("Add to Favorite &Channels"), lambda: self._on_add_to_channel_fav(url)),
                # Translators: Menu item to add a playlist to the favorite playlists list.
                wx.ID_HIGHEST + 12: (_("Add to Favorite &Playlists"), lambda: self._on_add_to_playlist_fav(url)),
                # Translators: Menu item to subscribe to the current YouTube channel.
                wx.ID_HIGHEST + 13: (_("&Subscribe to Channel"), lambda: self._on_subscribe_to_channel(url)),
                # Translators: Menu item to add a video to the watch later/watch list.
                wx.ID_HIGHEST + 14: (_("Add to &Watch List"), lambda: self._on_add_to_watchList(url)),
            }
            self._add_menu_handlers = {id: handler for id, (label, handler) in self.add_menu_choices.items()}
            for menu_id, (label, handler) in self.add_menu_choices.items():
                menu.Append(menu_id, label)
            temp_frame.Bind(wx.EVT_MENU, self._on_add_menu_select)
            temp_frame.Bind(wx.EVT_MENU_CLOSE, lambda evt: wx.CallAfter(temp_frame.Destroy))
            wx.CallAfter(temp_frame.PopupMenu, menu)
        finally:
            gui.mainFrame.postPopup()
            
    def _on_add_menu_select(self, event):
        """Handles the selection from the 'Add' context menu."""
        menu_id = event.GetId()
        label, handler = self.add_menu_choices.get(menu_id)
        if handler:
            handler()

    def _choose_category(self, kind):
        """
        Main thread. Asks which category a video goes to; `kind` is 'fav' (Favorite Videos) or 'watch' (Watch List).
        Returns the category id, None for the main list (also when asking is off or there are no categories),
        or False when the user cancelled.
        """
        if not config.conf["YoutubePlus"].get("askCategoryOnAdd", True):
            return None
        if kind == 'fav':
            categories_file, last_key = "fav_video_categories.json", "favVideoLastCatId"
            # Translators: Title of the dialog that asks which category a video is added to.
            title = _("Add to Favorite Videos")
            # Translators: Name of the main (uncategorized) list of Favorite Videos.
            default_label = _("Videos")
        else:
            categories_file, last_key = "watch_list_categories.json", "watchListLastCatId"
            # Translators: Title of the dialog that asks which category a video is added to.
            title = _("Add to Watch List")
            # Translators: Name of the main (uncategorized) Watch List.
            default_label = _("Watch List")
        categories = sorted(self._load_json_list(self.get_profile_path(categories_file)), key=lambda c: c.get("position", 0))
        if not categories:
            return None
        choices = [(c["id"], c["name"]) for c in categories] + [(None, default_label)]
        last_category = config.conf["YoutubePlus"].get(last_key, "__default__")
        default_index = len(choices) - 1
        for index, (category_id, _name) in enumerate(choices):
            if category_id == last_category:
                default_index = index
        gui.mainFrame.prePopup()
        try:
            dialog = CategoryChoiceDialog(gui.mainFrame, title, choices, default_index)
            result = dialog.ShowModal()
            category_id, dont_ask_again = dialog.GetValues()
            dialog.Destroy()
        finally:
            gui.mainFrame.postPopup()
        if result != wx.ID_OK:
            return False
        if dont_ask_again:
            config.conf["YoutubePlus"]["askCategoryOnAdd"] = False
        return category_id

    def add_video_with_category(self, kind, url, **worker_kwargs):
        """Main thread. Asks for the category if needed, then adds the video in the background."""
        category_id = self._choose_category(kind)
        if category_id is False:
            return
        worker = self.add_item_to_favorites_worker if kind == 'fav' else self.add_to_watchlist_worker
        threading.Thread(target=worker, args=(url,), kwargs=dict(worker_kwargs, category_id=category_id), daemon=True).start()

    def _on_add_to_video_fav(self, url):
        """Starts the worker to add the URL to video favorites."""
        self.add_video_with_category('fav', url)
        
    def _on_add_to_channel_fav(self, url):
        """Starts the worker to add the URL to channel favorites."""
        threading.Thread(target=self.add_channel_to_favorites_worker, args=(url,), daemon=True).start()
        
    def _on_add_to_playlist_fav(self, url):
        """Starts the worker to add the URL to playlist favorites."""
        threading.Thread(target=self.add_playlist_to_favorites_worker, args=(url,), daemon=True).start()

    def _on_subscribe_to_channel(self, url):
        """Starts the worker for subscribing to a channel."""
        threading.Thread(target=self.subscribe_to_channel_worker, args=(url,), daemon=True).start()
        
    def _on_add_to_watchList(self, url):
        """Starts the worker to add the URL to watch list."""
        self.add_video_with_category('watch', url)

    @script(description=_("Show subscription feed dialog."))
    def script_showSubDialog(self, gesture):
        wx.CallAfter(self._show_subscription_feed_directly)

    @script(description=_("Search YouTube for videos, channels, or playlists."))
    def script_showSearchDialog(self, gesture):
        gui.mainFrame.prePopup()
        dialog = SearchDialog(gui.mainFrame, self)
        dialog.Show()
        gui.mainFrame.postPopup()

    @script(description=_("Open favorites dialog on Search History tab."))
    def script_showSearchHistory(self, gesture):
        from .dialogs import FavsDialog
        if FavsDialog._instance:
            FavsDialog._instance.Raise()
            return
        # หา index ของ search_history tab จาก default order
        default_tabs = ['videos', 'channels', 'playlists', 'watchlist', 'search_history']
        tab_index = default_tabs.index('search_history')
        wx.CallAfter(self._open_fav_at_tab, tab_index)

    def _open_fav_at_tab(self, tab_index):
        from .dialogs import FavsDialog
        gui.mainFrame.prePopup()
        dialog = FavsDialog(gui.mainFrame, self, initial_tab_index=tab_index)
        dialog.Show()
        gui.mainFrame.postPopup()

    @script(description=_("Search YouTube using selected text or clipboard content and show results directly."))
    def script_quickSearch(self, gesture):
        query = ""
        try:
            obj = api.getCaretObject()
            info = obj.makeTextInfo(textInfos.POSITION_SELECTION)
            if info and not info.isCollapsed:
                query = info.text.strip()
        except (RuntimeError, NotImplementedError):
            pass
        except Exception as e:
            log.debug(f"Could not get selected text: {e}")
        if not query:
            try:
                query = api.getClipData().strip()
            except Exception as e:
                log.debug(f"Could not get clipboard data: {e}")
        if not query:
            # Translators: Error shown when no text is selected and clipboard is empty.
            ui.message(_("No text selected and clipboard is empty."))
            return
        count = config.conf["YoutubePlus"].get("searchResultCount", 20)
        threading.Thread(target=self._Youtube_worker,
                         args=(query, count, gui.mainFrame),
                         daemon=True).start()

    @script(description=_("Show manage subscriptions dialog."))
    def script_showManageSubDialog(self, gesture):
        gui.mainFrame.prePopup()
        dialog = ManageSubscriptionsDialog(gui.mainFrame, self)
        dialog.Show()
        gui.mainFrame.postPopup()

    def mark_videos_as_seen(self, video_ids, notify=True):
        """
        Mark one or multiple videos as seen in the database.
        video_ids: can be a string (single ID) or a list of strings.
        """
        if isinstance(video_ids, str):
            video_ids = [video_ids]
        if not video_ids:
            return
        try:
            db_path = self.get_profile_path("subscription.db")
            with sqlite3.connect(db_path) as con:
                con.executemany(
                    "INSERT OR IGNORE INTO seen_videos (video_id) VALUES (?)",
                    [(vid,) for vid in video_ids]
                )
            con.close()  
            if notify:
                self._notify_callbacks("subscriptions_updated")
            return True
        except Exception as e:
            log.error(f"Error marking videos as seen: {e}")
            return False

    @script(description=_("Show user profile manager dialog."))
    def script_showUserProfileManagerDialog(self, gesture):
        gui.mainFrame.prePopup()
        dialog = ProfileManagementDialog(gui.mainFrame)
        dialog.Show()
        gui.mainFrame.postPopup()

    @script(description=_("Opens YoutubePlus settings dialog."))
    def script_openSettings(self, gesture):
        from .settings import YoutubePlusSettingsPanel
        wx.CallAfter(gui.mainFrame.popupSettingsDialog, gui.settingsDialogs.NVDASettingsDialog, YoutubePlusSettingsPanel)

    def _subtitle_worker(self, url):
        clean_url = self._validate_video_url_and_notify(url)
        if not clean_url:
            return
        self._start_indicator()
        try:
            self.is_long_task_running = True
            info = self.get_video_info(url, full_formats=True)
            # Translators: Fallback title used when the video title cannot be retrieved for subtitle download.
            title = info.get('title', _("Unknown Video"))
            subtitles = info.get('subtitles', {})
            auto_captions = info.get('automatic_captions', {})
            original_lang = info.get('language', '')
            if original_lang:
                auto_captions = {k: v for k, v in auto_captions.items() if k.startswith(original_lang)}
            all_langs = sorted(set(list(subtitles.keys()) + list(auto_captions.keys())))
            all_langs = [l for l in all_langs if re.match(r'^[a-z]{2,3}(-[A-Za-z]{2,4})?$', l)]
            seen_base = {}
            for lang in all_langs:
                base_lang = lang.split('-')[0]
                if base_lang not in seen_base:
                    seen_base[base_lang] = lang
                elif len(lang) == 2 and len(seen_base[base_lang]) != 2:
                    seen_base[base_lang] = lang
                elif len(lang) < len(seen_base[base_lang]) and len(seen_base[base_lang]) != 2:
                    seen_base[base_lang] = lang
            options = []
            seen = set()
            for lang in all_langs:
                base_lang = lang.split('-')[0]
                best_lang = seen_base[base_lang]
                if lang in subtitles:
                    key = (base_lang, 'manual')
                    if key not in seen:
                        seen.add(key)
                        # Translators: Label suffix shown in subtitle language list indicating a manually created subtitle track.
                        options.append((f"{base_lang} ({_('manual')})", best_lang, 'manual'))
                if lang in auto_captions:
                    key = (base_lang, 'auto')
                    if key not in seen:
                        seen.add(key)
                        # Translators: Label suffix shown in subtitle language list indicating an automatically generated subtitle track.
                        options.append((f"{base_lang} ({_('auto')})", best_lang, 'auto'))
            if not options:
                # Translators: Message shown when no subtitles are available for the selected video.
                wx.CallAfter(ui.message, _("No subtitles available for this video."))
                self._stop_indicator()
                return
            wx.CallAfter(self._show_subtitle_dialog, url, title, options)
        except Exception as e:
            log.warning("Failed to fetch subtitle info: %s", e)
            # Translators: Error message shown when the add-on cannot fetch subtitle information for a video.
            self._notify_error(_("Failed to get subtitle info. Details: {}").format(e))
            self._stop_indicator()
        finally:
            self.is_long_task_running = False

    def _show_subtitle_dialog(self, url, title, options):
        self._pause_indicator()
        gui.mainFrame.prePopup()
        try:
            labels = [opt[0] for opt in options]
            with wx.SingleChoiceDialog(
                gui.mainFrame,
                # Translators: Prompt shown in the subtitle language selection dialog asking the user to choose a subtitle language.
                _("Select subtitle language:"),
                # Translators: Title of the subtitle download dialog. {title} is the video title.
                _("Download subtitles: {title}").format(title=title),
                labels
            ) as dlg:
                result = dlg.ShowModal()
                selected_index = dlg.GetSelection()
        finally:
            gui.mainFrame.postPopup()
        if result != wx.ID_OK:
            self._stop_indicator()
            return
        _label, lang_code, sub_type = options[selected_index]
        self._resume_indicator()
        threading.Thread(
            target=self._perform_subtitle_download,
            args=(url, title, lang_code, sub_type),
            daemon=True
        ).start()

    def _perform_subtitle_download(self, url, title, lang_code, sub_type):
        # Translators: Status message shown when subtitle download begins. {title} is the video title.
        wx.CallAfter(ui.message, _("Downloading subtitles for {title}...").format(title=title))
        try:
            self.is_long_task_running = True
            save_path = config.conf["YoutubePlus"].get("exportPath", "") or os.path.join(os.path.expanduser("~"), "Desktop")
            if not os.path.exists(save_path):
                os.makedirs(save_path)
            sub_format = config.conf["YoutubePlus"].get("subtitleFormat", "srt")
            download_format = "srt" if sub_format == "txt" else sub_format
            opts = {
                'skip_download': True,
                'outtmpl': os.path.join(save_path, '%(title)s.%(ext)s'),
                'subtitleslangs': [lang_code],
                'subtitlesformat': download_format,
            }
            if sub_type == 'auto':
                opts['writeautomaticsub'] = True
            else:
                opts['writesubtitles'] = True
            with self._get_ydl_instance(extra_opts=opts, full_formats=True) as ydl:
                ydl.download([url])
            if sub_format == "txt":
                import glob
                pattern = os.path.join(save_path, f'*.{lang_code}.srt')
                srt_files = glob.glob(pattern)
                if not srt_files:
                    srt_files = glob.glob(os.path.join(save_path, '*.srt'))
                for srt_path in srt_files:
                    self._convert_srt_to_txt(srt_path)
                    os.remove(srt_path)
            # Translators: Success message shown when subtitles have been downloaded successfully. {title} is the video title.
            self._notify_success(_("Subtitles downloaded: {title}").format(title=title))
        except Exception as e:
            # Translators: Error message shown when subtitle download fails.
            self._notify_error(_("Subtitle download failed. Details: {}").format(e), log_message=f"Subtitle download failed for {title}: {e}")
        finally:
            self.is_long_task_running = False
            self._stop_indicator()
            
    def backup_profile(self, auto=False):
        profile = config.conf["YoutubePlus"].get("activeProfile", "default")
        profile_path = self.get_profile_path()
        backup_dir = os.path.join(globalVars.appArgs.configPath, "YoutubePlus", "_back_ups_db")
        if not os.path.exists(backup_dir):
            os.makedirs(backup_dir)
        today = datetime.now().strftime("%Y%m%d")
        backup_filename = f"{profile}_backup_{today}.zip"
        backup_path = os.path.join(backup_dir, backup_filename)
        if auto and os.path.exists(backup_path):
            return
        with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for filename in os.listdir(profile_path):
                file_path = os.path.join(profile_path, filename)
                if os.path.isfile(file_path):
                    #zf.write(file_path, filename)
                    zf.write(file_path, os.path.join(profile, filename))
        all_backups = sorted([
            f for f in os.listdir(backup_dir)
            if f.startswith(f"{profile}_backup_") and f.endswith(".zip")
        ])
        for old_backup in all_backups[:-5]:
            os.remove(os.path.join(backup_dir, old_backup))
        return backup_filename

    def get_backup_list(self):
        profile = config.conf["YoutubePlus"].get("activeProfile", "default")
        backup_dir = os.path.join(globalVars.appArgs.configPath, "YoutubePlus", "_back_ups_db")
        if not os.path.exists(backup_dir):
            return []
        return sorted([
            f for f in os.listdir(backup_dir)
            if f.startswith(f"{profile}_backup_") and f.endswith(".zip")
        ], reverse=True)

    def restore_profile(self, backup_filename):
        profile = config.conf["YoutubePlus"].get("activeProfile", "default")
        backup_dir = os.path.join(globalVars.appArgs.configPath, "YoutubePlus", "_back_ups_db")
        backup_path = os.path.join(backup_dir, backup_filename)
        profile_path = self.get_profile_path()
        with zipfile.ZipFile(backup_path, 'r') as zf:
            for member in zf.namelist():
                filename = os.path.basename(member)
                if not filename:  # ข้าม folder entry
                    continue
                target_path = os.path.join(profile_path, filename)
                with zf.open(member) as src, open(target_path, 'wb') as dst:
                    dst.write(src.read())
                
    __YoutubePlusGestures = {
        "kb:a": "showAddMenu",
        "kb:f": "showFavVideoDialog",
        "kb:c": "showFavChannelDialog",
        "kb:p": "showFavPlaylistDialog",
        "kb:w": "showWatchListDialog",
        "kb:b": "downloadSubtitle",
        "kb:d": "downloadClip",
        "kb:e": "showSearchDialog",
        "kb:q": "quickSearch",
        "kb:control+h": "showSearchHistory",
        "kb:i": "getInfo",
        "kb:t": "showChapters",
        "kb:m": "showManageSubDialog",
        "kb:s": "showSubDialog",
        "kb:l": "getData",
        "kb:shift+l": "stopMonitor",
        "kb:r": "toggleAutoSpeak",
        "kb:v": "showMessagesDialog",
        "kb:u": "showUserProfileManagerDialog",
        "kb:y": "openSettings",
        "kb:h": "displayHelp",
        "kb:g": "describeThumbnail"
    }

class _VirtualListRowOverlay(NVDAObjects.NVDAObject):
    """
    Overlay for the rows of the add-on's lists. The dialogs have no status bar, so NVDA+End has nothing useful to
    say there; it reports the position of the current row instead, like "Report object position information".
    """

    @script(
        # Translators: Input help description of NVDA+End on a row of one of the add-on's lists.
        description=_("Reports the position of the current row in the list."),
        gestures=["kb(desktop):NVDA+end", "kb(laptop):NVDA+shift+end"]
    )
    def script_reportListPosition(self, gesture):
        try:
            list_ctrl = VirtualListCtrl.find_by_handle(self.windowHandle)
            row = list_ctrl.GetFirstSelected()
            total = list_ctrl.GetItemCount()
        except Exception:
            row, total = -1, 0
        if row == -1 or not total:
            # Translators: Reported by NVDA+End in a list of the add-on when no row is selected.
            ui.message(_("No row selected."))
            return
        # Translators: Position of the current row in a list, as reported by NVDA+End. {index} is the row number, {total} the number of rows.
        ui.message(_("{index} of {total}").format(index=row + 1, total=total))
