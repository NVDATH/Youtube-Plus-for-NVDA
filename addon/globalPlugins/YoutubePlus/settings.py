# -*- coding: utf-8 -*-
# settings.py for Youtube Plus NVDA Addon
# Copyright (C) 2025
# This file is covered by the GNU General Public License.
# You can read the licence by clicking Help->Licence in the NVDA menu
# or by visiting http://www.gnu.org/licenses/old-licenses/gpl-2.0.html
# Shortcut: Windows+y

import wx
import gui
import ui
import config
import os
import globalVars
import logging
import addonHandler
from .core import GlobalPlugin
from .voiceprofile import available_profile_names
import globalCommands
# Initialize translations for this file
addonHandler.initTranslation()

class YoutubePlusSettingsPanel(gui.settingsDialogs.SettingsPanel):
#class YoutubePlusSettingsPanel(SettingsPanel):
    # Translators: The title of the category in the NVDA Settings dialog.
    title = _("Youtube Plus")

    def makeSettings(self, sizer):
        sHelper = gui.guiHelper.BoxSizerHelper(self, orientation=wx.VERTICAL)

        # Translators: Label for the active profile selection.
        sHelper.addItem(wx.StaticText(self, label=_("Active &Profile (Requires Restart):")))
        
        profiles = self._get_available_profiles()
        self.profileCombo = sHelper.addItem(wx.ComboBox(self, choices=profiles, style=wx.CB_READONLY))
        
        # Translators: Default profile name.
        current_profile = config.conf["YoutubePlus"].get("activeProfile", _("default"))
        self.profileCombo.SetStringSelection(current_profile)
        self.old_profile = current_profile

        # Translators: Button to open the profile management dialog.
        self.manageProfilesBtn = sHelper.addItem(wx.Button(self, label=_("&Manage Profiles...")))
        self.manageProfilesBtn.Bind(wx.EVT_BUTTON, self.on_manage_profiles)

        # Translators: Label for a setting to choose the action performed when pressing the space bar.
        sHelper.addItem(wx.StaticText(self, label=_("&Quick Action (Space bar):")))
        self.quickActionChoices = [
        # Translators: Option to open the video URL in a web browser.
            _("Open video URL"),
            # Translators: Option to view detailed information about the video.
            _("View video info"),
            # Translators: Option to view video comments.
            _("View comments"),
            # Translators: Option to view video chapters.
            _("View chapters"),
            # Translators: Option to download the video file.
            _("Download video"),
            # Translators: Option to download only the audio from the video.
            _("Download audio"),
            # Translators: Option to download subtitles for the video.
            _("Download subtitles"),
            # Translators: Option to add the video to favorites.
            _("Add to Favorites video"),
            # Translators: Option to add the video channel to favorites.
            _("Add to Favorites channel"),
            # Translators: Option to add the video to the watch list.
            _("Add to Watch List"),
            # Translators: Option to copy the video URL to the clipboard.
            _("Copy video URL"),
            # Translators: Option to copy the video title to the clipboard.
            _("Copy video title"),
            # Translators: Option to copy the channel name to the clipboard.
            _("Copy channel name"),
            # Translators: Option to copy the channel URL to the clipboard.
            _("Copy channel URL"),
            # Translators: Option to copy the video summary to the clipboard.
            _("Copy video summary"),
            # Translators: Option to open video channel in a webbrowser.
            _("Open video channel"),
            # Translators: Option to show channel videos.
            _("Show channel videos"),
        # Translators: Option to show channel shorts.
            _("Show channel shorts"),
        # Translators: Option to show channel lives.
            _("Show channel lives"),
                    # Translators: Option to show channel playlists.
            _("Show channel playlists"),
        # Translators: Option to show channel podcasts.
            _("Show channel podcasts"),
            # Translators: Option to describe the video thumbnail using Be My Eyes.
            _("Describe thumbnail (Be My Eyes)"),
        ]
        self.quickActionCombo = sHelper.addItem(wx.ComboBox(self, choices=self.quickActionChoices, style=wx.CB_READONLY))
        
        self.qa_values = [
            'open_video', 'info', 'comments', 'chapters', 
            'download_video', 'download_audio', 'download_subtitles', 'add_to_fav_video', 'add_to_fav_channel', 'add_to_watchlist',
            'copy_url', 'copy_title', 'copy_channel_name', 'copy_channel_url', 'copy_summary',
            'open_channel', 'show_channel_videos', 'show_channel_shorts', 'show_channel_lives', 'show_channel_playlists', 'show_channel_podcasts',
            'describe_thumbnail'
        ]
        current_qa = config.conf["YoutubePlus"].get("quickAction", "open_video")
        try:
            self.quickActionCombo.SetSelection(self.qa_values.index(current_qa))
        except ValueError:
            self.quickActionCombo.SetSelection(0)

        # Translators: Label for a setting to choose how the add-on notifies progress.
        sHelper.addItem(wx.StaticText(self, label=_("&Notification mode:")))
        # Translators: Options for notification mode. 
        # Beep: use system beeps; Sound: use audio files; Silent: no notification.
        indicator_choices = [_("Beep"), _("Sound"), _("Silent")]
        self.indicatorModeCombo = sHelper.addItem(wx.ComboBox(self, choices=indicator_choices, style=wx.CB_READONLY))
        mode_map = {'beep': 0, 'sound': 1, 'silent': 2}
        current_mode = config.conf["YoutubePlus"].get("progressIndicatorMode", "beep")
        self.indicatorModeCombo.SetSelection(mode_map.get(current_mode, 0))

        # Translators: Label for a setting to choose the default sort order of videos.
        sHelper.addItem(wx.StaticText(self, label=_("Default &sort order:")))
        # Translators: Options for video sorting order.
        sort_choices = [_("Newest First"), _("Oldest First")]
        self.sortOrderCombo = sHelper.addItem(wx.ComboBox(self, choices=sort_choices, style=wx.CB_READONLY))
        current_sort = config.conf["YoutubePlus"].get("sortOrder", "newest")
        self.sortOrderCombo.SetSelection(0 if current_sort == 'newest' else 1)


        # Translators: Label for a setting to set how many items (videos/shorts) to fetch per channel.
        sHelper.addItem(wx.StaticText(self, label=_("&Items to fetch for each content type:")))
        self.playlistFetchCountSpin = sHelper.addItem(wx.SpinCtrl(self, min=5, max=100, initial=config.conf["YoutubePlus"].get("playlist_fetch_count", 20)))

        # Translators: Label for a setting to choose which content types to fetch when adding a new subscription.
        contentTypesLabel = _("Default content &types for new subscriptions:")
        # Translators: Options for content types to fetch.
        contentChoices = [_("Videos"), _("Shorts"), _("Live")]
        self.contentTypesList = sHelper.addLabeledControl(
            contentTypesLabel, gui.nvdaControls.CustomCheckListBox, choices=contentChoices)
        checkedItems = []
        internalValues = ["videos", "shorts", "streams"]
        savedValues = config.conf["YoutubePlus"].get("contentTypesToFetch", internalValues)
        for value in savedValues:
            if value in internalValues:
                checkedItems.append(internalValues.index(value))
        self.contentTypesList.CheckedItems = checkedItems
        self.contentTypesList.SetSelection(0)

        # Translators: Options for the background update interval.
        self.interval_choices = [
            _("Disabled"), _("15 minutes"), _("30 minutes"), _("1 hour"), _("2 hours"),
            _("4 hours"), _("6 hours"), _("12 hours"), _("24 hours")
        ]
        self.interval_values = [0, 15, 30, 60, 120, 240, 360, 720, 1440]
        # Translators: Label for a setting to choose how often the add-on checks for new videos in the background.
        sHelper.addItem(wx.StaticText(self, label=_("Background &update interval:")))
        self.intervalCombo = sHelper.addItem(wx.ComboBox(self, choices=self.interval_choices, style=wx.CB_READONLY))
        current_interval = config.conf["YoutubePlus"].get("autoUpdateIntervalMinutes", 0)
        try:
            self.intervalCombo.SetSelection(self.interval_values.index(current_interval))
        except ValueError:
            self.intervalCombo.SetSelection(0)

        # Translators: Label for a checkbox. When checked, adding a video to Favorite Videos or the Watch List first asks which category to use.
        self.askCategoryCheck = sHelper.addItem(wx.CheckBox(self, label=_("Ask which cate&gory to use when adding a video to favorites or the watch list")))
        self.askCategoryCheck.SetValue(config.conf["YoutubePlus"].get("askCategoryOnAdd", True))

        sHelper.addItem(wx.StaticLine(self, style=wx.LI_HORIZONTAL), flag=wx.EXPAND | wx.TOP | wx.BOTTOM, border=5)

        # Translators: Label for a checkbox to toggle automatic reading of new live chat messages.
        self.autoSpeak = sHelper.addItem(wx.CheckBox(self, label=_("&Automatically speak incoming live chat")))
        self.autoSpeak.SetValue(config.conf["YoutubePlus"].get("autoSpeak", True))

        # Translators: Label for a setting to choose the NVDA configuration profile whose voice is used only while reading live chat aloud.
        sHelper.addItem(wx.StaticText(self, label=_("&Voice profile:")))
        # The stored value is the profile name; "" means no profile.
        self._voiceProfileNames = [""] + available_profile_names()
        voice_profile_choices = [
            # Translators: First entry of the voice profile list: no profile is used and live chat is read in the voice currently in use.
            _("(None, keep the current voice)")
        ] + self._voiceProfileNames[1:]
        self.voiceProfileCombo = sHelper.addItem(wx.ComboBox(self, choices=voice_profile_choices, style=wx.CB_READONLY))
        current_voice_profile = config.conf["YoutubePlus"].get("voiceProfile", "")
        try:
            self.voiceProfileCombo.SetSelection(self._voiceProfileNames.index(current_voice_profile))
        except ValueError:
            self.voiceProfileCombo.SetSelection(0)
        self.autoSpeak.Bind(wx.EVT_CHECKBOX, self.on_auto_speak_toggled)

        # Translators: Label for a list of checkboxes choosing which live chat events play an alert sound.
        alertsLabel = _("Alert s&ounds for live chat:")
        alertChoices = [
            # Translators: Live chat events that can play an alert sound.
            _("Super Chat"), _("Super Sticker"), _("New member"),
        ]
        self.alertList = sHelper.addLabeledControl(
            alertsLabel, gui.nvdaControls.CustomCheckListBox, choices=alertChoices)
        self._alertKeys = ["alertSuperChat", "alertSuperSticker", "alertMembership"]
        self.alertList.CheckedItems = [
            i for i, key in enumerate(self._alertKeys) if config.conf["YoutubePlus"].get(key, True)
        ]
        self.alertList.SetSelection(0)
        self.alertList.Bind(wx.EVT_CHECKLISTBOX, self.on_auto_speak_toggled)
        self._update_voice_profile_state()

        # Translators: Label for a setting to set the live chat refresh rate in seconds.
        sHelper.addItem(wx.StaticText(self, label=_("&Live chat refresh interval (seconds):")))
        self.refreshIntevalSpin = sHelper.addItem(wx.SpinCtrl(self, min=1, max=60, initial=config.conf["YoutubePlus"].get("refreshInteval", 5)))

        # Translators: Label for a setting to set the maximum number of messages stored in the chat history.
        sHelper.addItem(wx.StaticText(self, label=_("Message &history limit (live chat):")))
        self.messageLimitSpin = sHelper.addItem(wx.SpinCtrl(self, min=100, max=200000, initial=config.conf["YoutubePlus"].get("messageLimit", 50000)))
        
        sHelper.addItem(wx.StaticLine(self, style=wx.LI_HORIZONTAL), flag=wx.EXPAND | wx.TOP | wx.BOTTOM, border=5)
        
        # === COOKIE SETTINGS ===
        # Cookie file picker (recommended method)
        """
        sHelper.addItem(wx.StaticText(self, label=_("&Cookie file (cookies.txt):")))
        cookiePathSizer = wx.BoxSizer(wx.HORIZONTAL)
        self.cookieFileTextCtrl = wx.TextCtrl(self, value=config.conf["YoutubePlus"].get("cookieFilePath", ""))
        cookiePathSizer.Add(self.cookieFileTextCtrl, 1, wx.EXPAND | wx.RIGHT, 5)
        self.browseCookieBtn = wx.Button(self, label=_("B&rowse..."))
        cookiePathSizer.Add(self.browseCookieBtn, 0)
        sHelper.addItem(cookiePathSizer, flag=wx.EXPAND)
        self.browseCookieBtn.Bind(wx.EVT_BUTTON, self.onBrowseCookie)
        
        # Help text
        cookieHelpText = wx.StaticText(
            self,
            label=_("Recommended: Use browser extension 'Get cookies.txt LOCALLY' to export cookies.\n"
                   "Leave empty to proceed without cookies.")
        )
        sHelper.addItem(cookieHelpText)
        """
        
        # Browser cookie method (experimental - commented out)
        #"""
        sHelper.addItem(wx.StaticText(self, label=_("&Cookie method (Experimental - may not work):")))
        cookie_choices = [
            _("Do not use cookies (Default)"),
            # Translators: Cookie method: read the cookies of every Firefox container.
            _("Firefox (all containers)"),
            # Translators: Cookie method: read only the Firefox cookies that are not inside a container. Use it when several containers hold YouTube cookies and sign-in fails.
            _("Firefox (cookies outside containers only)"),
        ]
        self.cookieModeCombo = sHelper.addItem(wx.ComboBox(self, choices=cookie_choices, style=wx.CB_READONLY))
        cookie_map = {
            'none': 0,
            'firefox': 1,
            'firefox-no-container': 2,
        }
        current_cookie_mode = config.conf["YoutubePlus"].get("cookieMode", "none")
        self.cookieModeCombo.SetSelection(cookie_map.get(current_cookie_mode, 0))
        # Translators: Button that checks whether cookies can be read from the selected browser.
        self.verifyCookiesBtn = sHelper.addItem(wx.Button(self, label=_("Verif&y cookies...")))
        self.verifyCookiesBtn.Bind(wx.EVT_BUTTON, self.on_verify_cookies)
        #"""
        
        sHelper.addItem(wx.StaticLine(self, style=wx.LI_HORIZONTAL), flag=wx.EXPAND | wx.TOP | wx.BOTTOM, border=5)

        self.formatPane = wx.CollapsiblePane(self, label=self._get_format_pane_label(False), style=wx.CP_DEFAULT_STYLE)
        self.formatPane.Collapse(True)
        paneContent = self.formatPane.GetPane()
        paneSizer = wx.BoxSizer(wx.VERTICAL)
        paneHelper = gui.guiHelper.BoxSizerHelper(self, sizer=paneSizer)

        # Translators: Label for a setting to choose the preferred video resolution for downloads.
        paneHelper.addItem(wx.StaticText(paneContent, label=_("Preferred &video quality:")))
        self.video_quality_values = ["best", "2160", "1440", "1080", "720", "480", "360"]
        video_quality_choices = [
            # Translators: Video quality options for downloads.
            _("Best available"), _("2160p (4K)"), _("1440p (2K)"), _("1080p"), _("720p"), _("480p"), _("360p"),
        ]
        self.videoQualityCombo = paneHelper.addItem(wx.ComboBox(paneContent, choices=video_quality_choices, style=wx.CB_READONLY))
        current_vq = config.conf["YoutubePlus"].get("videoQuality", "best")
        try:
            self.videoQualityCombo.SetSelection(self.video_quality_values.index(current_vq))
        except ValueError:
            self.videoQualityCombo.SetSelection(0)

        # Translators: Label for a setting to choose the preferred video container/file type for downloads.
        paneHelper.addItem(wx.StaticText(paneContent, label=_("Preferred video co&ntainer:")))
        self.video_container_values = ["mp4", "mkv", "webm"]
        video_container_choices = [
            # Translators: Video container format options for downloads.
            _("MP4 (most compatible)"), _("MKV (best quality, no re-encoding)"), _("WebM"),
        ]
        self.videoContainerCombo = paneHelper.addItem(wx.ComboBox(paneContent, choices=video_container_choices, style=wx.CB_READONLY))
        current_vc = config.conf["YoutubePlus"].get("videoContainer", "mp4")
        try:
            self.videoContainerCombo.SetSelection(self.video_container_values.index(current_vc))
        except ValueError:
            self.videoContainerCombo.SetSelection(0)

        # Translators: Label for a setting to choose the preferred audio bitrate when converting audio downloads.
        paneHelper.addItem(wx.StaticText(paneContent, label=_("Preferred audio q&uality (when converting):")))
        self.audio_quality_values = ["best", "320", "256", "192", "128", "96"]
        audio_quality_choices = [
            # Translators: Audio quality/bitrate options for downloads.
            _("Best available"), _("320 kbps"), _("256 kbps"), _("192 kbps"), _("128 kbps"), _("96 kbps"),
        ]
        self.audioQualityCombo = paneHelper.addItem(wx.ComboBox(paneContent, choices=audio_quality_choices, style=wx.CB_READONLY))
        current_aq = config.conf["YoutubePlus"].get("audioQuality", "best")
        try:
            self.audioQualityCombo.SetSelection(self.audio_quality_values.index(current_aq))
        except ValueError:
            self.audioQualityCombo.SetSelection(0)

        # Translators: Label for a setting to choose the preferred audio file format for downloads.
        paneHelper.addItem(wx.StaticText(paneContent, label=_("Preferred audio for&mat:")))
        self.audio_format_values = ["source", "mp3", "wav", "m4a", "flac", "opus", "vorbis"]
        audio_format_choices = [
            # Translators: Audio format options for downloads. "Best available (no conversion)" keeps
            # whatever format YouTube already serves, without needing FFmpeg to convert it.
            _("Best available (no conversion)"), _("MP3"), _("WAV"), _("M4A/AAC"), _("FLAC"), _("Opus"), _("Vorbis (OGG)"),
        ]
        self.audioFormatCombo = paneHelper.addItem(wx.ComboBox(paneContent, choices=audio_format_choices, style=wx.CB_READONLY))
        current_af = config.conf["YoutubePlus"].get("audioFormat", "source")
        try:
            self.audioFormatCombo.SetSelection(self.audio_format_values.index(current_af))
        except ValueError:
            self.audioFormatCombo.SetSelection(0)

        paneSizer.Fit(paneContent)
        paneContent.SetSizer(paneSizer)
        sHelper.addItem(self.formatPane, flag=wx.EXPAND)
        self.formatPane.Bind(wx.EVT_COLLAPSIBLEPANE_CHANGED, self.on_format_pane_toggle)

        sHelper.addItem(wx.StaticLine(self, style=wx.LI_HORIZONTAL), flag=wx.EXPAND | wx.TOP | wx.BOTTOM, border=5)

        # Translators: Label for a setting to choose the default subtitle format for downloads.
        sHelper.addItem(wx.StaticText(self, label=_("Default subtitle &format:")))
        self.subtitle_format_values = ["srt", "vtt", "ttml", "txt"]
        self.subtitleFormatCombo = sHelper.addItem(wx.ComboBox(self, choices=self.subtitle_format_values, style=wx.CB_READONLY))
        current_subtitle_format = config.conf["YoutubePlus"].get("subtitleFormat", "srt")
        try:
            self.subtitleFormatCombo.SetSelection(self.subtitle_format_values.index(current_subtitle_format))
        except ValueError:
            self.subtitleFormatCombo.SetSelection(0)
    
        # Translators: Label for the setting to choose the default folder for downloads and exported files.
        sHelper.addItem(wx.StaticText(self, label=_("Default download and &export folder path:")))
        pathSizer = wx.BoxSizer(wx.HORIZONTAL)
        self.exportPathTextCtrl = wx.TextCtrl(self, value=config.conf["YoutubePlus"].get("exportPath", ""))
        pathSizer.Add(self.exportPathTextCtrl, 1, wx.EXPAND | wx.RIGHT, 5)
        # Translators: Button to browse for a folder.
        self.browseBtn = wx.Button(self, label=_("&Browse..."))
        pathSizer.Add(self.browseBtn, 0)
        sHelper.addItem(pathSizer, flag=wx.EXPAND)
        self.browseBtn.Bind(wx.EVT_BUTTON, self.onBrowse)

        # Translators: Button to manually back up all data for the current profile.
        self.backupBtn = sHelper.addItem(wx.Button(self, label=_("Bac&kup data now")))
        self.backupBtn.Bind(wx.EVT_BUTTON, self.on_backup)

        # Translators: Button to restore data from a previous backup.
        self.restoreBtn = sHelper.addItem(wx.Button(self, label=_("&Restore data from backup...")))
        self.restoreBtn.Bind(wx.EVT_BUTTON, self.on_restore)
        
        sHelper.addItem(wx.StaticLine(self, style=wx.LI_HORIZONTAL), flag=wx.EXPAND | wx.TOP | wx.BOTTOM, border=10)

        # wx.CollapsiblePane's built-in toggle button doesn't participate in the
        # dialog's native mnemonic/accelerator dispatch, so the "&D" underline
        # alone only responds to Alt+D while the pane itself has focus. An
        # accelerator table is the mechanism wx provides for a shortcut that
        # works panel-wide regardless of which child control currently has
        # focus, so we use that instead of relying on the mnemonic.
        toggle_format_pane_id = wx.NewIdRef()
        self.Bind(wx.EVT_MENU, self.on_toggle_format_pane, id=toggle_format_pane_id)
        self.SetAcceleratorTable(wx.AcceleratorTable([
            (wx.ACCEL_ALT, ord('D'), toggle_format_pane_id),
        ]))

    def _update_voice_profile_state(self):
        # The voice profile is used for automatic reading and for the messages read with an alert sound.
        self.voiceProfileCombo.Enable(self.autoSpeak.GetValue() or bool(self.alertList.CheckedItems))

    def on_auto_speak_toggled(self, event):
        self._update_voice_profile_state()
        event.Skip()

    def on_toggle_format_pane(self, event):
        is_expanded = self.formatPane.IsExpanded()
        self.formatPane.Collapse(is_expanded)
        self.formatPane.SetLabel(self._get_format_pane_label(not is_expanded))
        self.Layout()
        self.formatPane.SetFocus()

    def _get_format_pane_label(self, is_expanded):
        # Translators: Label for the collapsible section holding advanced download quality/format options.
        base = _("&Download Quality and Format Options")
        if is_expanded:
            # Translators: Suffix appended to the label above when the section is currently expanded.
            return base + _(" (expanded)")
        else:
            # Translators: Suffix appended to the label above when the section is currently collapsed.
            return base + _(" (collapsed)")

    def _get_available_profiles(self):
        """Helper to scan directories for profiles."""
        base_path = os.path.join(globalVars.appArgs.configPath, "youtubePlus")
        if not os.path.exists(base_path):
            try:
                os.makedirs(base_path)
            except OSError:
                return [_("default")]
        
        profiles = [f for f in os.listdir(base_path) if os.path.isdir(os.path.join(base_path, f)) and f != "_back_ups_db"]
        # Translators: Ensure 'default' is always in the list.
        if not profiles:
            profiles = [_("default")]
        return sorted(profiles)

    def on_manage_profiles(self, event):
        from .dialogs import ProfileManagementDialog
        with ProfileManagementDialog(self) as dlg:
            dlg.ShowModal()
        
        current_sel = self.profileCombo.GetStringSelection()
        profiles = self._get_available_profiles()
        self.profileCombo.Set(profiles)
        if current_sel in profiles:
            self.profileCombo.SetStringSelection(current_sel)
        else:
            self.profileCombo.SetSelection(0)

    def ask_for_restart(self, profile_name, message=None):
        if message is None:
            # Translators: Message shown when user changes the active profile.
            message = _("The active profile has been changed to '{profile_name}'. NVDA must be restarted to apply this change. Restart now?").format(profile_name=profile_name)
        # Translators: Title of the restart confirmation dialog.
        title = _("Restart NVDA")
        if gui.messageBox(message, title, wx.YES_NO | wx.ICON_QUESTION) == wx.YES:
            globalCommands.commands.script_restart(None)
        
    def on_format_pane_toggle(self, event):
        is_expanded = self.formatPane.IsExpanded()
        self.formatPane.SetLabel(self._get_format_pane_label(is_expanded))
        self.Layout()
        event.Skip()

    def onSave(self):
        new_profile = self.profileCombo.GetStringSelection()
        if new_profile != self.old_profile:
            config.conf["YoutubePlus"]["activeProfile"] = new_profile
            wx.CallAfter(self.ask_for_restart, new_profile)

        selection = self.quickActionCombo.GetSelection()
        config.conf["YoutubePlus"]["quickAction"] = self.qa_values[selection]
        selection_map_indicator = {0: 'beep', 1: 'sound', 2: 'silent'}
        config.conf["YoutubePlus"]["progressIndicatorMode"] = selection_map_indicator.get(self.indicatorModeCombo.GetSelection(), 'beep')
        config.conf["YoutubePlus"]["sortOrder"] = 'newest' if self.sortOrderCombo.GetSelection() == 0 else 'oldest'

        config.conf["YoutubePlus"]["playlist_fetch_count"] = self.playlistFetchCountSpin.GetValue()
        selected_index = self.intervalCombo.GetSelection()
        if selected_index != wx.NOT_FOUND:
            config.conf["YoutubePlus"]["autoUpdateIntervalMinutes"] = self.interval_values[selected_index]
        content_types = []
        internalValues = ["videos", "shorts", "streams"]
        for index in self.contentTypesList.CheckedItems:
            content_types.append(internalValues[index])
        config.conf["YoutubePlus"]["contentTypesToFetch"] = content_types

        config.conf["YoutubePlus"]["autoSpeak"] = self.autoSpeak.GetValue()
        config.conf["YoutubePlus"]["askCategoryOnAdd"] = self.askCategoryCheck.GetValue()
        voice_profile_index = self.voiceProfileCombo.GetSelection()
        if 0 <= voice_profile_index < len(self._voiceProfileNames):
            config.conf["YoutubePlus"]["voiceProfile"] = self._voiceProfileNames[voice_profile_index]
        checked_alerts = set(self.alertList.CheckedItems)
        for index, key in enumerate(self._alertKeys):
            config.conf["YoutubePlus"][key] = index in checked_alerts
        config.conf["YoutubePlus"]["refreshInteval"] = self.refreshIntevalSpin.GetValue()
        config.conf["YoutubePlus"]["messageLimit"] = self.messageLimitSpin.GetValue()
        
        # Save cookie file path
        #config.conf["YoutubePlus"]["cookieFilePath"] = self.cookieFileTextCtrl.GetValue()
        
        # Browser cookie mode (commented out)
        #"""
        selection_map_cookie = {
            0: 'none',
            1: 'firefox',
            2: 'firefox-no-container',
        }
        config.conf["YoutubePlus"]["cookieMode"] = selection_map_cookie.get(self.cookieModeCombo.GetSelection(), 'none')
        #"""
        config.conf["YoutubePlus"]["subtitleFormat"] = self.subtitle_format_values[self.subtitleFormatCombo.GetSelection()]
        config.conf["YoutubePlus"]["videoQuality"] = self.video_quality_values[self.videoQualityCombo.GetSelection()]
        config.conf["YoutubePlus"]["videoContainer"] = self.video_container_values[self.videoContainerCombo.GetSelection()]
        config.conf["YoutubePlus"]["audioQuality"] = self.audio_quality_values[self.audioQualityCombo.GetSelection()]
        config.conf["YoutubePlus"]["audioFormat"] = self.audio_format_values[self.audioFormatCombo.GetSelection()]
        config.conf["YoutubePlus"]["exportPath"] = self.exportPathTextCtrl.GetValue()
        
        if GlobalPlugin.instance:
            GlobalPlugin.instance._notify_callbacks("settings_saved")
        logging.info("YoutubePlus settings saved.")
    
    def onBrowseCookie(self, event):
        """Browse for cookies.txt file."""
        logging.debug("Opening file dialog for cookie file.")
        with wx.FileDialog(
            self,
            message=_("Select cookies.txt file"),
            wildcard="Text files (*.txt)|*.txt|All files (*.*)|*.*",
            style=wx.FD_OPEN | wx.FD_FILE_MUST_EXIST
        ) as dlg:
            if dlg.ShowModal() == wx.ID_OK:
                path = dlg.GetPath()
                logging.info("User selected cookie file: %s", path)
                self.cookieFileTextCtrl.SetValue(path)
        
    def on_verify_cookies(self, event):
        browser = {0: 'none', 1: 'firefox', 2: 'firefox-no-container'}.get(self.cookieModeCombo.GetSelection(), 'none')
        if browser == 'none':
            gui.messageBox(
                # Translators: Shown when the user asks to verify cookies but no browser is selected.
                _("Select Firefox as the cookie method first."),
                # Translators: Title of the cookie check result dialog.
                _("Verify cookies"),
                wx.OK | wx.ICON_INFORMATION,
                self
            )
            return
        if not GlobalPlugin.instance:
            return
        self.verifyCookiesBtn.Disable()
        # Translators: Spoken when the cookie check starts.
        ui.message(_("Checking cookies..."))
        GlobalPlugin.instance.test_cookies_async(browser, self._show_cookie_report)

    def _show_cookie_report(self, report):
        try:
            self.verifyCookiesBtn.Enable()
            gui.messageBox(report, _("Verify cookies"), wx.OK | wx.ICON_INFORMATION, self)
        except RuntimeError:
            # The settings dialog was closed while the check was running.
            pass

    def onBrowse(self, event):
        logging.debug("Opening directory dialog for export path.")
        with wx.DirDialog(self, message=_("Select default folder to export files"), style=wx.DD_DEFAULT_STYLE) as dlg:
            if dlg.ShowModal() == wx.ID_OK:
                path = dlg.GetPath()
                logging.info("User selected new export path: %s", path)
                self.exportPathTextCtrl.SetValue(path)

    def on_backup(self, event):
        try:
            filename = GlobalPlugin.instance.backup_profile()
            # Translators: Success message after backup is completed. {filename} is the backup file name.
            gui.messageBox(
                _("Backup completed successfully.\n{filename}").format(filename=filename),
                # Translators: Title of the backup success dialog.
                _("Backup"),
                wx.OK | wx.ICON_INFORMATION
            )
        except Exception as e:
            # Translators: Error message when backup fails. {error} is the error details.
            gui.messageBox(
                _("Backup failed: {error}").format(error=e),
                # Translators: Title of the backup error dialog.
                _("Backup Error"),
                wx.OK | wx.ICON_ERROR
            )

    def on_restore(self, event):
        backups = GlobalPlugin.instance.get_backup_list()
        if not backups:
            profile = config.conf["YoutubePlus"].get("activeProfile", "default")
            # Translators: Message shown when no backup files are found for the current profile.
            gui.messageBox(
                _("No backup files found for profile '{profile}'.").format(profile=profile),
                # Translators: Title of the no backup found dialog.
                _("Restore"),
                wx.OK | wx.ICON_INFORMATION
            )
            return
        menu = wx.Menu()
        for i, backup_name in enumerate(backups):
            date_str = backup_name.split("_backup_")[1].replace(".zip", "")
            display_date = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:]}" if len(date_str) == 8 else date_str
            menu.Append(wx.ID_HIGHEST + i, display_date)

        def on_select(e):
            idx = e.GetId() - wx.ID_HIGHEST
            selected_backup = backups[idx]
            date_str = selected_backup.split("_backup_")[1].replace(".zip", "")
            display_date = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:]}" if len(date_str) == 8 else date_str
            profile = config.conf["YoutubePlus"].get("activeProfile", "default")
            # Translators: Confirmation message before restoring a backup. {date} is the backup date, {profile} is the profile name.
            confirm_msg = _(
                "Restore data from {date} for profile '{profile}'?\nThis will overwrite all current data and requires a restart."
            ).format(date=display_date, profile=profile)
            # Translators: Title of the restore confirmation dialog.
            if gui.messageBox(confirm_msg, _("Confirm Restore"), wx.YES_NO | wx.ICON_WARNING) != wx.YES:
                return
            try:
                GlobalPlugin.instance.restore_profile(selected_backup)
                # Translators: Message shown after restore is successful, asking user to restart NVDA to apply changes.
                self.ask_for_restart(
                    profile,
                    message=_("YoutubePlus Data restored successfully. NVDA must be restarted to apply the changes. Restart now?")
                )
            except Exception as e:
                # Translators: Error message when restore fails. {error} is the error details.
                gui.messageBox(
                    _("Restore failed: {error}").format(error=e),
                    # Translators: Title of the restore error dialog.
                    _("Restore Error"),
                    wx.OK | wx.ICON_ERROR
                )

        menu.Bind(wx.EVT_MENU, on_select)
        self.restoreBtn.PopupMenu(menu)
        menu.Destroy()

gui.settingsDialogs.NVDASettingsDialog.categoryClasses.append(YoutubePlusSettingsPanel)