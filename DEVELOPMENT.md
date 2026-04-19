# CrossFit Performance Tracker - Development Documentation

## 📋 Overview

A Python/Tkinter desktop application for tracking CrossFit workout performance, including Metcons, Weightlifting, and Personal Records (PRs). The app provides hierarchical organization, filtering, import/export capabilities, and comprehensive data management.

## 🏗️ Architecture

### Technology Stack
- **Language**: Python 3.x
- **GUI Framework**: Tkinter/ttk
- **Data Management**: pandas
- **Data Storage**: JSON (local cache) + Excel (import/export)
- **Icon Format**: .ico (Windows)

### Project Structure
```
PerformanceResults/
├── PerformanceResults.py      # Main application file
├── convert_icon.py             # Icon conversion utility
├── performance_data.json       # Database cache (auto-generated)
├── crossfit_icon.png          # Source icon image
├── crossfit_icon.ico          # Windows application icon
├── README.md                  # User guide
├── DEVELOPMENT.md             # This file
└── backups/                   # Legacy code backups
    ├── crossfit_gui.py
    └── PerformanceResults_0.py
```

## 🎨 Application Components

### Main Class: CrossFitApp

**Initialization** (`__init__`)
- Creates root window with custom icon and title
- Initializes data structures
- Builds UI components
- Auto-loads JSON database if available

**Data Structure**
The app uses pandas DataFrame with the following key columns:
- `Date`: Workout date (datetime)
- `Component Name`: Workout name (e.g., "Back Squat", "Fran")
- `Component Type`: "Metcon" or "Weightlifting"
- `Component Description`: HTML-formatted description for Metcons
- `Rep Scheme`: Scheme for Weightlifting (e.g., "5x5 @80%")
- `Fully Formatted Result`: Workout result
- `Is Rx`: Boolean for RX division
- `Is Rx Plus`: Boolean for RX+ division
- `Is Personal Record`: Boolean marking PRs
- `Comment`: User notes

### UI Layout

#### Menu Bar
- **File Menu**
  - Import DB: Merge Excel data with existing database
  - Export DB: Export filtered data to Excel
  - Add Record: Manual record entry
  - Clean DB: Delete all records (with confirmation)
  - Exit: Close application

#### Three Tabs

1. **Metcons Tab**
   - Columns: Date, Name, Description, Result, Division, Comment
   - Flat list structure
   - Filters: Date range, search term
   - Sorting: Click column headers

2. **Weightlifting Tab**
   - Columns: Date, Name, Description (Rep Scheme), Result, Comment
   - Hierarchical tree structure grouped by workout name
   - Expandable/collapsible categories
   - Filters: Date range, search term
   - Sorting: Maintains hierarchy

3. **PRs Tab**
   - Columns: Date, Name, Description (Rep Scheme), Result, Comment
   - Hierarchical tree structure grouped by workout name
   - Expandable/collapsible categories
   - Filters: Date range, search term
   - Sorting: Maintains hierarchy

#### Details Panel
- Displays selected workout details
- Shows full description/Rep Scheme
- Updates on row selection

### Key Features Implementation

#### Hierarchical Tree Structure
```python
def populate_hierarchical_tree(tree, data):
    """Groups workouts by Component Name with expand/collapse functionality"""
    # Parent items show only workout name
    # Child items show full record details
```

**Configuration:**
- Tree column width: 30px (for +/- indicators)
- Display mode: `show="tree headings"`

#### Import/Export System

**Import (Merge) Logic:**
1. Load Excel file
2. Create unique key: `Date + Component Name`
3. Filter out existing records
4. Append only new records
5. Update JSON cache

**Export Options:**
- All Records
- Metcon Only
- Weightlifting Only
- PRs Only
- Maintains original Excel structure for re-import

#### Duplicate Detection
- Compares: `Date` + `Component Name`
- Used in: Import and Add Record features
- Prompts user for confirmation on duplicates

#### Data Filtering
**Metcons**: Component Type == "Metcon"
**Weightlifting**: Component Type == "Weightlifting"
**PRs**: Is Personal Record == True

All tabs support:
- Date range filtering
- Text search (name, description, comments)
- Column sorting (with hierarchy preservation for WL/PRs)

## 🔧 Development Guidelines

### Adding New Features

#### Adding a New Column to Tables
1. Update column definitions in `create_[tab]_tab()`
2. Modify `populate_tabs()` or `populate_hierarchical_tree()`
3. Update filter functions: `filter_[tab]()`
4. Update sort functions: `sort_[tab]_by_column()`
5. Update popup/details display functions

#### Adding a New Tab
1. Create tab frame in `create_widgets()`
2. Add to notebook: `self.notebook.add(...)`
3. Create tree structure with `ttk.Treeview`
4. Implement populate, filter, and sort methods
5. Bind events (click, double-click)

#### Adding Menu Items
1. Define menu command in `create_widgets()`
2. Implement handler function
3. Update data and JSON if modifying database
4. Call `populate_tabs()` to refresh UI

### Code Patterns

#### Safe Value Retrieval
```python
# Filter "nan" strings from Excel
value = row.get("Column Name", "")
value = "" if str(value).lower() == "nan" else value
```

#### Date Formatting
```python
# Display format (YYYY-MM-DD)
formatted_date = self.format_date(row["Date"])

# Comparison format
date_str = pd.to_datetime(df["Date"]).dt.strftime("%Y-%m-%d")
```

#### Hierarchical Tree Population
```python
# Parent (category) - empty values except name
parent_id = tree.insert("", "end", values=("", name, "", "", ""), tags=("category",))

# Child (record) - full details
tree.insert(parent_id, "end", values=(date, name, desc, result, comment))
```

#### Event Handling for Hierarchical Trees
```python
# Check if item is a child (not category parent)
if not tree.parent(item):
    return  # Skip category parents
```

## 📊 Data Flow

```
Excel File → Import DB → pandas DataFrame → JSON Cache
                              ↓
                    populate_hierarchical_tree()
                              ↓
                    Treeview Widgets (UI)
                              ↓
              User Interaction (filter/sort/select)
                              ↓
                    Update Details Panel
```

## 🐛 Common Issues & Solutions

### Issue: "nan" appearing in display
**Solution**: Filter at both retrieval and fallback:
```python
value = row.get("Field", "")
value = "" if str(value).lower() == "nan" else value
```

### Issue: Tree expansion indicators not showing
**Solution**: Set display mode and configure tree column:
```python
tree = ttk.Treeview(..., show="tree headings")
tree.column("#0", width=30, stretch=False)
```

### Issue: Duplicate detection not working
**Solution**: Normalize dates for comparison:
```python
pd.to_datetime(df["Date"]).dt.strftime("%Y-%m-%d")
```

### Issue: Description not showing in details panel
**Solution**: Match by both date and name, not just name:
```python
matching = data[(data["Component Name"] == name) & 
                (pd.to_datetime(data["Date"]).dt.strftime("%Y-%m-%d") == date)]
```

## 🚀 Future Enhancement Ideas

### Features to Consider
- [ ] Analytics dashboard with charts (matplotlib integration)
- [ ] Goal setting and tracking
- [ ] Workout history graphs (progress over time)
- [ ] Search across all tabs simultaneously
- [ ] Edit existing records (right-click menu)
- [ ] Delete individual records
- [ ] Bulk operations (delete multiple, mark as PR)
- [ ] Export to PDF reports
- [ ] Backup/restore database
- [ ] Data validation (ensure result formats)
- [ ] Custom filters (save filter presets)
- [ ] Statistics panel (total workouts, PRs, etc.)
- [ ] Dark mode theme
- [ ] Keyboard shortcuts
- [ ] Multiple database support

### Technical Improvements
- [ ] Unit tests for core functions
- [ ] Configuration file for settings
- [ ] Logging system for debugging
- [ ] Error handling improvements
- [ ] Database migration system
- [ ] Internationalization (i18n)
- [ ] Performance optimization for large datasets
- [ ] Async data loading for large files

## 🔒 Data Safety

### Current Safeguards
- JSON backup on every import/add
- Duplicate prevention
- Confirmation dialogs for destructive operations
- Clean DB requires explicit confirmation

### Recommended Practices
- Regular exports to Excel (manual backup)
- Keep original Excel files
- Test imports with small datasets first
- Use Clean DB sparingly

## 📝 Code Maintenance

### Key Functions to Maintain
1. `populate_hierarchical_tree()` - Central to WL/PR tabs
2. `import_db()` - Critical for data integrity
3. `export_db()` - Must maintain Excel compatibility
4. `add_record()` - Entry point for manual data
5. Filter/sort functions - Keep synchronized across tabs

### Testing Checklist
- [ ] Import Excel with duplicates
- [ ] Import Excel with no duplicates
- [ ] Export each category type
- [ ] Add record (new and duplicate)
- [ ] Filter by date range
- [ ] Filter by search term
- [ ] Sort all columns
- [ ] Expand/collapse categories
- [ ] Double-click for full description
- [ ] Select record to view details
- [ ] Clean database

## 📧 Contact
Developer: rony.crr@gmail.com

## 📄 License
Internal project - CrossFit Performance Tracking

---
**Last Updated**: April 2026
**Version**: 2.0
