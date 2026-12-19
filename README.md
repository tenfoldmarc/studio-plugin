# Creator Studio

You film your clips. Claude edits the reel.

This is the plugin for buyers of Creator Studio. The walkthrough videos and support are in your portal: https://portal.tenfoldmarketing.com

## Creator Studio 2.8.2

When a new version is available, the Studio explains what changed and asks before installing. It checks once a day when you use it. To update immediately, say “Update my video studio plugin.” Start a new chat after the update. Your saved styles and picks stay in place.

[See the update and try three previews in your portal](https://portal.tenfoldmarketing.com/portal/#/updates).

## The 33 effects from the Reel

Version 2.8.1 includes 33 effects to the 46 existing choices. Ask to open the Studio Picker, then choose Effects and scroll to Video Mosaic. These 33 cards, from Video Mosaic through Shortcut Keys, follow the video in order. The new social post version of Frame Break has its own entry. Existing picks still work. On a shot with a real phone, ask the Studio to track its screen. Use the floating phone option for shots without one. The results depend on the clip, the available images and the quality of the cutout.

Try “Use Reel effect 05, Paper Rip, when I reveal the result” or “Use Depth Captions behind me on the first line.” You can supply your own stills for the galleries, tutorial and background. The Studio uses your footage for the edit. The silent preview clips only appear in the picker. The first use of these effects needs OpenCV. Some shots also need a subject cutout or a tracking point.

## Install in the Claude desktop app

1. Open the Claude desktop app and go to the **Code** tab.
2. Click the **+** next to the message box, then **Plugins**, then **Browse plugins**.
3. Click **Add** in the top right, then **Add marketplace**, then **Add from a repository**.
4. Paste this link and click **Sync**:

```
https://github.com/tenfoldmarc/studio-plugin
```

5. Install **Creator Studio** from the list.
6. Start a new chat and type:

```
/video-studio setup
```

Setup asks where your clips land, then builds your editing style with you: send links to reels whose editing you love (or describe it, or pick from the Studio's built-in looks), and name it. It downloads its tools in the background while you do that. Your first edit dials the style in, and after that you just drop clips in and say: edit these in [your style].

## Install from a terminal instead

Only if you use Claude Code in Terminal (Mac) or PowerShell (Windows). Run these yourself, not inside Claude. Each line is one paste.

```bash
claude plugin marketplace add tenfoldmarc/studio-plugin
```

```bash
claude plugin install video-studio@creator-studio
```

On Windows this route needs [Git for Windows](https://git-scm.com/downloads) installed first.

Then open Claude Code and type `/video-studio setup`.

## Carousels

The Studio makes carousels too, in your own look. In any chat, say:

```
make a carousel about [your topic]
```

or

```
turn my last reel into a carousel
```

The first time, it asks for your handle and your look: send screenshots of carousels you love and it rebuilds that style, or pick one of the 3 looks it comes with. Then it writes the copy for every slide, waits for your OK, designs the slides and opens a preview you can swipe through like the real post. The slides land in a Carousels folder in your home folder, ready to post.

## Getting updates

Fixes and new effects arrive as updates to this plugin. Your picks and your own style are kept.

**The easy way:** when there is a new version, Claude tells you and asks if you want it. Say yes. You can also say this at any time:

```
update the Studio
```

**From a terminal instead:** each line is one paste.

```bash
claude plugin marketplace update creator-studio
```

```bash
claude plugin update video-studio@creator-studio
```

Start a new chat after an update so Claude loads the new version.

## Help

Email info@tenfoldmarketing.com. Say what you were doing and what happened. A screenshot helps.

---

© Ten Fold Marketing. For buyers of Creator Studio, under the terms you agreed to at purchase. Not affiliated with or endorsed by Anthropic or Instagram.
