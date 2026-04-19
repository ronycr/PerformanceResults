# 🏋️ Performance Results - User Guide

## Welcome!

Performance Results is a desktop application for tracking your CrossFit workouts, weightlifting sessions, and personal records. This guide will help you get started and make the most of all features.

## 📥 Installation & Setup

### Option 1: Standalone Executable (Recommended)
**No Python installation required!**

1. Download `PerformanceResults.exe` from the releases
2. Double-click to run
3. That's it! All dependencies are included

### Option 2: Run from Source
**For developers or advanced users**

#### Requirements
- Windows operating system
- Python 3.x installed
- Required Python packages: `pandas`, `openpyxl`, `pillow`

#### First-Time Setup
1. Install required packages:
   ```
   pip install pandas openpyxl pillow
   ```

2. Run the application:
   ```
   python PerformanceResults.py
   ```

3. The app will start with an empty database (or auto-load if `performance_data.json` exists)

### Building Your Own Executable

To create the standalone executable:

1. Install PyInstaller:
   ```
   pip install pyinstaller
   ```

2. Run the build script:
   ```
   python build_exe.py
   ```

3. Find your executable at `dist/PerformanceResults.exe`

## 🎯 Getting Started

### Importing Your Data

**File → Import DB**
1. Click **File** → **Import DB**
2. Select your Excel file (.xlsx)
3. The app will:
   - Import new records
   - Skip duplicates (based on date + workout name)
   - Show how many records were added
   - Save to local database (`performance_data.json`)

**Note**: You can import multiple Excel files. Records with the same date and workout name will not be duplicated.

### Understanding the Tabs

The app has three main tabs:

#### 📊 Metcons Tab
- View all your Metcon workouts
- Columns: Date, Name, Description, Result, Division (RX/RX+/SCL), Comment
- Shows workouts in a flat list

#### 🏋️ Weightlifting Tab
- View all weightlifting sessions
- Columns: Date, Name, Description (Rep Scheme), Result, Comment
- Workouts are grouped by name (e.g., all "Back Squat" entries together)
- Click **+** to expand a category and see all records
- Click **-** to collapse a category

#### 🏆 PRs Tab
- View all your Personal Records
- Same structure as Weightlifting tab
- Shows only workouts marked as PRs
- Grouped by workout name

## ✨ Key Features

### 🔍 Filtering Workouts

Each tab has filtering options at the top:

**Date Range Filter**
- Enter **Start Date** and/or **End Date** (format: YYYY-MM-DD)
- Example: `2024-01-01` to `2024-12-31`

**Text Search**
- Searches in workout name, description, and comments
- Case-insensitive
- Example: Search "squat" to find all squat variations

**Using Filters**
1. Enter your filter criteria
2. Click **Apply Filters**
3. Click **Clear Filters** to see all records again

### 📑 Sorting Data

Click any column header to sort by that column:
- First click: Sort ascending (A→Z, oldest→newest)
- Second click: Sort descending (Z→A, newest→oldest)

**Note**: In Weightlifting and PRs tabs, sorting maintains the grouped structure.

### 📖 Viewing Full Details

**Details Panel** (bottom of screen)
- Click any workout to see its full details
- Shows: Workout Name, Date, Result, Division, Comments
- Description field shows the full text (not truncated)

**Full Description Popup**
- Double-click any workout to open a popup window
- Displays the complete description or rep scheme
- Useful for long, multi-line descriptions
- Click **Close** or press Esc to dismiss

### ➕ Adding New Records

**File → Add Record**

1. Click **File** → **Add Record**
2. Fill in the form:
   - **Date**: Pre-filled with today's date (can be changed)
   - **Workout Name**: Required (e.g., "Fran", "Back Squat")
   - **Type**: Select Metcon or Weightlifting
   - **Rep Scheme / Description**: Workout details
   - **Result**: Required (e.g., "5:23", "225 lbs")
   - **Division**: For Metcons only (RX, RX+, or Scaled)
   - **Personal Record**: Check if this is a PR
   - **Comment**: Optional notes

3. Click **Save** to add the record
4. The record appears in the appropriate tab(s) immediately

**Duplicate Warning**: If a record with the same date and name already exists, you'll be asked to confirm before adding.

### 💾 Exporting Data

**File → Export DB**

1. Click **File** → **Export DB**
2. Choose what to export:
   - **All Records**: Everything in your database
   - **Metcon Only**: Just Metcon workouts
   - **Weightlifting Only**: Just weightlifting sessions
   - **PRs Only**: Just personal records

3. Click **Export**
4. Choose where to save the file
5. File is saved as Excel (.xlsx) format

**Use Cases**:
- Create backups of your data
- Share specific workout types with others
- Open in Excel for custom analysis
- Re-import into the app later

### 🗑️ Cleaning the Database

**File → Clean DB**

⚠️ **Warning**: This deletes ALL records permanently!

1. Click **File** → **Clean DB**
2. Read the warning carefully
3. Click **Yes, Delete All** to confirm (or **Cancel** to abort)
4. All records are deleted and the database is reset

**Best Practice**: Export your data before cleaning, just in case!

## 💡 Tips & Tricks

### Navigation
- Use the tab buttons at the top to switch between Metcons, Weightlifting, and PRs
- In hierarchical tabs (Weightlifting/PRs), categories start collapsed - click + to expand

### Data Entry
- Use consistent naming (e.g., always "Back Squat", not "back squat" or "BS")
- This helps with grouping in the Weightlifting and PRs tabs
- Date format: YYYY-MM-DD (e.g., 2024-01-15)

### Finding Workouts
- Use the search box to quickly find specific workouts
- Example: Search "fran" to find all Fran workouts
- Combine date range + search for precise filtering

### Managing PRs
- When you beat a PR, add the new record and check "Personal Record"
- Both records will appear in their respective tabs
- Old PRs remain in Weightlifting/Metcons tabs
- Only the newest PR (per workout name) typically matters

### Backup Strategy
1. Export your data regularly (weekly or monthly)
2. Save exports with date in filename (e.g., `crossfit_backup_2024-04-18.xlsx`)
3. Keep original Excel files from your gym/tracking system
4. The app auto-saves to `performance_data.json` on every change

## 🔧 Troubleshooting

### App won't start
- Check that Python is installed: `python --version`
- Install missing packages: `pip install pandas openpyxl pillow`

### Import fails
- Check that file is .xlsx format (not .xls or .csv)
- Ensure file has correct column names
- Try opening file in Excel first to verify it's not corrupted

### "nan" appearing in display
- This is from the original Excel file
- Future imports will clean these automatically
- Edit the Excel file to remove "nan" values

### Columns look truncated
- Double-click the workout to see full description
- Or check the Details panel at the bottom

### Lost data after closing
- Data is auto-saved to `performance_data.json`
- If this file is deleted, data is lost
- Always keep Excel backups!

### Categories not expanding
- Click directly on the **+** symbol
- Make sure you're in Weightlifting or PRs tab (Metcons doesn't have categories)

## 📋 Keyboard Shortcuts

- **Esc**: Close popup windows
- **Tab**: Navigate between fields in forms
- **Enter**: Confirm dialogs (in some cases)

## ❓ Frequently Asked Questions

**Q: Can I edit existing records?**
A: Currently, no built-in edit feature. You can delete from the JSON file or Excel and re-import, or add a new corrected record.

**Q: What happens to old PRs when I set a new one?**
A: Old records remain in the database but lose the "Is Personal Record" flag. You can still see them in Metcons/Weightlifting tabs.

**Q: Can I use this on Mac or Linux?**
A: The code is Python/Tkinter, so it should work, but the icon feature is Windows-specific.

**Q: How many records can the app handle?**
A: Tested with thousands of records. Very large datasets (10,000+) may slow down.

**Q: Can I track other workout types?**
A: Currently only Metcon and Weightlifting. Other types require code modifications.

**Q: Where is my data stored?**
A: In `performance_data.json` in the same folder as the app. Back this up regularly!

## 📧 Support

For technical issues, feature requests, or questions:
- Email: rony.crr@gmail.com
- Check `DEVELOPMENT.md` for technical documentation

## 🎉 Quick Start Checklist

- [ ] Install Python and required packages
- [ ] Run `python PerformanceResults.py`
- [ ] Import your first Excel file
- [ ] Explore the three tabs
- [ ] Try filtering and sorting
- [ ] Add a manual record
- [ ] Export a backup
- [ ] Celebrate! You're tracking your CrossFit PRs! 🏋️‍♀️

---

**App Version**: 2.0  
**Last Updated**: April 2026  
**Made with** ❤️ **for CrossFit athletes**
