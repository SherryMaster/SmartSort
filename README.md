# SmartSort

SmartSort is a desktop file organization app that automatically sorts files into category folders based on extension and custom rules. It supports manual sorting, live folder monitoring, activity history, and selective undo for supported actions.

## What SmartSort Does

SmartSort helps keep a folder organized by moving files into category folders such as Images, Documents, Videos, Audio, Archives, Code, and Executables. It can also apply your own custom rules, so files can be routed by filename patterns or by extension.

When SmartSort runs, it:

- Watches a chosen folder for new files
- Sorts files on demand with a single action
- Creates category folders automatically when needed
- Skips files that are already inside a category folder
- Resolves name collisions by renaming files when necessary
- Records file moves in history for later review and undo

## Download and Install

For normal use, download the latest Windows release from the GitHub Releases page.

1. Open the latest release on GitHub.
2. Download the SmartSort installer from the release assets.
3. Run the installer and follow the prompts.
4. Launch SmartSort from the Start Menu or desktop shortcut if you created one.

SmartSort is designed to be used from the release build, so there is no need to build the project from source for regular use.

## Quick Start

1. Open SmartSort.
2. Click Choose Folder and select the folder you want to organize.
3. Click Run Sort Now to sort the current contents immediately, or Start Monitoring to keep the folder organized as new files appear.
4. Open Settings to adjust monitoring behavior and add custom sorting rules.
5. Use View History to review recent actions and undo supported moves.

## Main Features

### Automatic Sorting

SmartSort categorizes files using built-in default groups and your custom rules. Default categories include:

- Images
- Documents
- Videos
- Audio
- Archives
- Code
- Executables

### Live Folder Monitoring

You can monitor a folder so SmartSort sorts newly added files automatically. When monitoring starts, SmartSort also processes files that are already in the folder, so the directory is brought into order right away.

### Manual Sorting

Run a one-time sorting pass whenever you want without leaving monitoring enabled. Manual sorting runs in the background so the interface stays responsive.

### Custom Rules

Custom rules let you route files using:

- Filename contains text
- File extension
- Both filename and extension together

Rule priority is deterministic:

- Filename + extension rules have the highest priority
- Filename-only rules come next
- Extension-only rules are used last

### Activity Dashboard and History

The main window shows a live activity dashboard with status updates as SmartSort runs. A separate history viewer displays recent file operations in a structured format.

### Undo for Supported Actions

SmartSort supports undoing eligible file operations from the history viewer. This is available for actions that are still undoable and have not been invalidated by later file changes.

## How to Use SmartSort

### Choose a Folder

Select the folder you want SmartSort to manage. The app validates the folder and blocks unsafe destinations.

### Start Monitoring

When monitoring is enabled, SmartSort watches the selected folder and sorts new files automatically after a short debounce delay. This helps avoid repeated processing during rapid file creation.

### Run a One-Time Sort

Use Run Sort Now when you want to organize the current contents of the folder immediately without keeping monitoring active.

### Review History

Use View History to see recent file actions. From the history window, you can inspect eligible entries and undo supported moves.

## Custom Rules

Open Settings and go to the Sorting Rules tab to create and manage custom rules.

Each rule can include:

- Filename contains
- Extension
- Target directory

Rules are grouped and sorted by priority so the most specific match wins. Duplicate rules are rejected, and SmartSort validates rule structure before saving.

## Settings

SmartSort stores its settings in your user data folder, not in the installation directory. The Settings window lets you manage options such as:

- Auto-start monitoring on launch
- Custom sorting rules
- Monitoring target directory
- Recursive monitoring behavior

The Settings window also includes a shortcut to open the SmartSort logs folder.

## History and Logs

SmartSort keeps separate records for activity and logging:

- Live activity appears in the dashboard on the main window
- File operation history is saved so you can review and undo supported actions
- Application log files are written to your user profile logs folder

Your SmartSort data is stored in a per-user application data directory, so it remains writable even if the app is installed in a protected location.

## Safety and Behavior

SmartSort includes validation and safety checks to reduce risky file operations.

- It validates folder paths before sorting or monitoring
- It blocks unsafe destination targets
- It skips files already located inside category folders
- It avoids overlapping sort runs
- It keeps monitoring and manual sort work off the UI thread

## Supported File Matching

By default, SmartSort recognizes a broad set of common file types, including:

- Images: jpg, jpeg, png, gif, bmp, svg, webp, ico, tiff
- Documents: pdf, docx, xlsx, pptx, txt, doc, xls, ppt, odt
- Videos: mp4, avi, mkv, mov, flv, wmv, webm, m4v
- Audio: mp3, wav, flac, aac, ogg, wma, m4a
- Archives: zip, rar, 7z, tar, gz, bz2, iso
- Code: py, js, java, cpp, c, php, rb, go, rs
- Executables: exe, msi, dmg, app, deb, rpm

## Project Version

Current version: 1.0.0

## Release Notes for Users

If you are looking for the app to use day to day, always download the latest release from GitHub Releases. That page contains the installer and any release assets intended for end users.

## License

Add your project license here if you want to publish one with the repository.
