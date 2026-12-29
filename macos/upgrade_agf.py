#!/usr/bin/env python3
"""Upgrade Cart Life's AGS 3.4.0 Game.agf for the AGS 3.6.4 command-line tools.

The Windows editor upgrades old projects when it opens them. The command-line
tools don't: they read the XML as is, and treat most missing values as 0/False.
Without this step GUIs are hidden and disabled, fonts are half size, and the
game runs at the wrong speed.

The rules follow two parts of the AGS source:
  - Editor/AGS.Editor/Tasks.cs, SetDefaultValuesForNewFeatures()
  - the initial property values of the classes in Editor/AGS.Types

Only the rules that affect a project at VersionIndex 13 are included.

Usage: upgrade_agf.py <old Game.agf> <new Game.agf>
"""
import sys
import xml.etree.ElementTree as ET

SUPPORTED_VERSION_INDEX = 13
TARGET_VERSION_INDEX = 3060316  # LATEST_XML_VERSION_INDEX in AGSEditor.cs
GAME_FILE_NAME = "CartLife"
GLOBAL_SCRIPT = "GlobalScript.asc"
SPEECH_FONT = 1

GUI_CONTROLS = ("GUIButton", "GUILabel", "GUIInventory", "GUIListBox",
                "GUISlider", "GUITextBox", "GUITextWindowEdge")


def put(elem, tag, value):
    """Set a child element's text, creating the child if needed."""
    child = elem.find(tag)
    if child is None:
        child = ET.SubElement(elem, tag)
    child.text = str(value)


def default(elem, tag, value):
    """Set a child element's text only if the project doesn't have it."""
    if elem.find(tag) is None:
        put(elem, tag, value)


def number(elem, tag):
    return int(elem.findtext(tag) or 0)


def upgrade_settings(game):
    settings = game.find("Settings")
    width, height = map(int, settings.findtext("CustomResolution").split(","))
    high_res = width * height > 320 * 240

    put(settings, "GameFileName", GAME_FILE_NAME)
    if settings.findtext("CompressSprites") == "True":
        put(settings, "CompressSpritesType", "RLE")
    put(settings, "UseGlobalSpeechAnimationDelay",
        settings.findtext("LegacySpeechAnimationSpeed", "False"))
    put(settings, "AllowRelativeAssetResolutions", True)
    put(settings, "DefaultRoomMaskResolution", 2 if high_res else 1)
    put(settings, "ScaleMovementSpeedWithMaskResolution", True)
    put(settings, "TTFHeightDefinedBy", "NominalHeight")
    put(settings, "TTFMetricsFixup", "SetAscenderToHeight")
    put(settings, "ClipGUIControls", False)
    put(settings, "GameTextEncoding", "ANSI")
    put(settings, "GameTextLanguage", "")
    put(settings, "UseOldKeyboardHandling", True)
    put(settings, "ScaleCharacterSpriteOffsets", False)
    put(settings, "UseOldVoiceClipNaming", True)
    put(settings, "GameFPS", 40)
    # Not an editor rule: newer AGS hides GetGlobalInt, SetGlobalInt and other old
    # functions when this is on. 3.4.0 didn't, and the scripts use them everywhere.
    put(settings, "EnforceObjectBasedScript", False)
    # The editor turns v340 into Highest for projects saved by 3.4.0.
    if settings.findtext("ScriptAPIVersion") == "v340":
        put(settings, "ScriptAPIVersion", "Highest")
    return settings, high_res


def add_runtime_setup(game, settings):
    """Editor defaults, except for a macOS renderer and starting in a window."""
    old = game.find("RuntimeSetup")
    if old is not None:
        game.remove(old)
    setup = ET.SubElement(game, "RuntimeSetup")
    for tag, value in {
        "GraphicsDriver": "OpenGL",
        "Windowed": True,
        "FullscreenDesktop": True,
        "FullscreenGameScaling": "ProportionalStretch",
        "GameScaling": "MaxInteger",
        "GameScalingMultiplier": 1,
        "GraphicsFilter": "StdScale",
        "VSync": True,
        "AAScaledSprites": False,
        "RenderAtScreenResolution": False,
        "Rotation": "Unlocked",
        "DigitalSound": "Default",
        "UseVoicePack": True,
        "Translation": "",
        "AutoLockMouse": False,
        "MouseSpeed": "1.0",
        "TouchToMouseEmulation": "OneFinger",
        "SpriteCacheSize": 128,
        "TextureCacheSize": 128,
        "SoundCacheSize": 32,
        "CompressSaves": True,
        "UseCustomSavePath": False,
        "CustomSavePath": "",
        "TitleText": settings.findtext("GameName") + " Setup",
    }.items():
        put(setup, tag, value)


def upgrade_fonts(game, settings, high_res):
    double = high_res and settings.findtext("FontsForHiRes") != "True"
    for font in game.find("Fonts").iter("Font"):
        size = number(font, "PointSize")
        put(font, "SizeMultiplier", 2 if double and size == 0 else 1)
        if double and size:
            put(font, "PointSize", size * 2)
        put(font, "AutoOutlineStyle", "Squared")
        default(font, "AutoOutlineThickness", 1)
        put(font, "TTFMetricsFixup", "SetAscenderToHeight")
        put(font, "HeightDefinedBy", "NominalHeight")
        # Not an editor rule: the customer speech box reveals text through a mask
        # with rows 17 pixels apart. At the font's own 16, lower lines are clipped.
        if number(font, "ID") == SPEECH_FONT:
            put(font, "LineSpacing", 17)


def upgrade_sprites(game, high_res):
    native = "HighRes" if high_res else "LowRes"
    for sprite in game.find("Sprites").iter("Sprite"):
        if sprite.get("Resolution") == native:
            sprite.set("Resolution", "Real")


def upgrade_audio(game):
    """Clip IDs follow the editor's order: a folder's own clips, then subfolders."""
    next_id = 0

    def visit(folder):
        nonlocal next_id
        for clip in folder.findall("AudioClips/AudioClip"):
            put(clip, "ID", next_id)
            next_id += 1
        for subfolder in folder.findall("SubFolders/AudioClipFolder"):
            visit(subfolder)

    audio = game.find("AudioClips")
    for folder in audio.findall("AudioClipFolder"):
        visit(folder)
    total = sum(1 for _ in audio.iter("AudioClip"))
    if next_id != total:
        sys.exit(f"error: numbered {next_id} of {total} audio clips")


def upgrade_control(control, high_res):
    for tag in ("Clickable", "Enabled", "Visible"):
        default(control, tag, True)

    kind = control.tag
    if kind == "GUIButton":
        # Buttons with no image and no text used to be invisible.
        blank = number(control, "Image") == 0 and not control.findtext("Text")
        put(control, "SolidBackground", not blank)
        put(control, "ShowBorder", not blank)
        put(control, "BorderWidth", 1)
        put(control, "BackgroundColor", 7)
        put(control, "BorderColor", 15)
        put(control, "BorderShadeColor", 8)
        put(control, "PaddingX", 1)
        put(control, "PaddingY", 1)
    elif kind == "GUILabel":
        put(control, "Clickable", False)
    elif kind == "GUISlider":
        put(control, "ShowBorder", True)
        put(control, "SolidBackground", True)
        put(control, "BorderWidth", 1)
        put(control, "BackgroundColor", 16)
        put(control, "BorderColor", 15)
        put(control, "HandleColor", 7)
        put(control, "BorderShadeColor", 8)
    elif kind in ("GUIListBox", "GUITextBox"):
        put(control, "BorderColor", number(control, "TextColor"))
        put(control, "BorderWidth", 2 if high_res else 1)
        if kind == "GUITextBox":
            put(control, "PaddingX", 1)
            put(control, "PaddingY", 1)


def upgrade_guis(game, high_res):
    guis = game.find("GUIs")
    for gui in list(guis.iter("NormalGUI")) + list(guis.iter("TextWindowGUI")):
        default(gui, "ScriptModule", GLOBAL_SCRIPT)
    for gui in guis.iter("NormalGUI"):
        visibility = gui.find("Visibility")
        if visibility is None:
            continue
        # Visibility was split into PopupStyle and Visible.
        old = visibility.text
        gui.remove(visibility)
        put(gui, "PopupStyle", "Normal" if old == "NormalButInitiallyOff" else old)
        put(gui, "Visible", old not in ("PopupModal", "NormalButInitiallyOff"))
    for controls in guis.iter("Controls"):
        for control in controls:
            if control.tag not in GUI_CONTROLS:
                sys.exit(f"error: unknown GUI control type {control.tag}")
            upgrade_control(control, high_res)


def upgrade_characters_and_items(game):
    for character in game.find("Characters").iter("Character"):
        put(character, "IdleAnimationDelay", number(character, "AnimationDelay") + 5)
        default(character, "IdleDelay", 20)
    for item in game.find("InventoryItems").iter("InventoryItem"):
        centered = number(item, "HotspotX") == 0 and number(item, "HotspotY") == 0
        put(item, "HotspotAlignment", "MiddleCenter" if centered else "TopLeft")
    for section in ("Characters", "InventoryItems"):
        for interactions in game.find(section).iter("Interactions"):
            default(interactions, "ScriptModule", GLOBAL_SCRIPT)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    source, target = sys.argv[1:]

    tree = ET.parse(source)
    root = tree.getroot()
    version = int(root.get("VersionIndex", 0))
    if version != SUPPORTED_VERSION_INDEX:
        sys.exit(f"error: {source} has VersionIndex {version}, but this script only "
                 f"upgrades {SUPPORTED_VERSION_INDEX}. If the project was re-saved in a "
                 "newer AGS editor, update or drop this step.")

    game = root.find("Game")
    settings, high_res = upgrade_settings(game)
    add_runtime_setup(game, settings)
    upgrade_fonts(game, settings, high_res)
    upgrade_sprites(game, high_res)
    upgrade_audio(game)
    upgrade_guis(game, high_res)
    upgrade_characters_and_items(game)

    root.set("VersionIndex", str(TARGET_VERSION_INDEX))
    # The tools pass text through byte for byte, so keep the original encoding.
    tree.write(target, encoding="Windows-1252", xml_declaration=True)


if __name__ == "__main__":
    main()
