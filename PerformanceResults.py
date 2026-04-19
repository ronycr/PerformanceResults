import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.filedialog import askopenfilename
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import datetime

class CrossFitApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🏋️ CrossFit Performance Data")
        self.root.geometry("1000x600")
        
        # Set custom icon if available
        try:
            self.root.iconbitmap("crossfit_icon.ico")
        except:
            pass  # If icon file doesn't exist, use default

        # Initialize data
        self.data = None
        
        # Track sort state for Metcons tab
        self.metcons_sort_column = None
        self.metcons_sort_reverse = False

        # Create the main layout
        self.create_widgets()
        
        # Auto-load JSON file if it exists
        self.auto_load_json()

    def create_widgets(self):
        # Create menu bar
        menu_bar = tk.Menu(self.root)
        self.root.config(menu=menu_bar)
        
        # Create File menu
        file_menu = tk.Menu(menu_bar, tearoff=0)
        menu_bar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Import DB", command=self.import_db)
        file_menu.add_command(label="Export DB", command=self.export_db)
        file_menu.add_command(label="Add Record", command=self.add_record)
        file_menu.add_command(label="Clean DB", command=self.clean_db)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.metcons_tab = ttk.Frame(self.notebook)
        self.weightlifting_tab = ttk.Frame(self.notebook)
        self.prs_tab = ttk.Frame(self.notebook)

        # Ensure treeviews are initialized only once
        self.metcons_tree = self.create_metcons_tab()
        self.weightlifting_tree = self.create_weightlifting_tab()
        self.prs_tree = self.create_prs_tab()

        # Ensure treeviews are added to the notebook
        self.notebook.add(self.metcons_tab, text="Metcons")
        self.notebook.add(self.weightlifting_tab, text="Weightlifting")
        self.notebook.add(self.prs_tab, text="PRs")

        # Detail panel
        self.detail_frame = ttk.LabelFrame(self.root, text="Details", padding="10")
        self.detail_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Create a main container for left and right columns
        detail_container = ttk.Frame(self.detail_frame)
        detail_container.pack(fill="both", expand=True)
        
        # Left side - regular label fields
        left_frame = ttk.Frame(detail_container)
        left_frame.pack(side="left", fill="y", padx=(0, 10))
        
        self.detail_labels = {}
        
        for field in ["Workout Name", "Date", "Result", "Division", "Comments"]:
            frame = ttk.Frame(left_frame)
            frame.pack(fill="x", pady=2)
            ttk.Label(frame, text=f"{field}:", width=15).pack(side="left")
            self.detail_labels[field] = ttk.Label(frame, text="", anchor="w")
            self.detail_labels[field].pack(fill="x", side="left", padx=(5, 0))
        
        # Right side - Description text widget for multiline display
        right_frame = ttk.Frame(detail_container)
        right_frame.pack(side="right", fill="both", expand=True)
        
        desc_label = ttk.Label(right_frame, text="Description:")
        desc_label.pack(anchor="nw", pady=(0, 5))
        
        # Create a frame for description text and scrollbar
        desc_content_frame = ttk.Frame(right_frame)
        desc_content_frame.pack(fill="both", expand=True)
        
        self.description_text = tk.Text(desc_content_frame, height=6, wrap=tk.WORD, font=("Arial", 9))
        self.description_text.pack(side="left", fill="both", expand=True)
        
        # Add vertical scrollbar
        desc_scrollbar = ttk.Scrollbar(desc_content_frame, orient="vertical", command=self.description_text.yview)
        desc_scrollbar.pack(side="right", fill="y")
        self.description_text.configure(yscroll=desc_scrollbar.set)
        
        self.description_text.config(state=tk.DISABLED)

    def create_metcons_tab(self):
        # Create a frame for the treeview and scrollbar
        tree_frame = ttk.Frame(self.metcons_tab)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Create the Metcons Treeview with additional columns
        columns = ("Date", "Name", "Description", "Result", "Division", "Comment")
        self.metcons_tree = ttk.Treeview(tree_frame, columns=columns, show="headings")

        for col in columns:
            self.metcons_tree.heading(col, text=col, command=lambda _col=col: self.sort_metcons_by_column(_col))
            # Adjust column widths
            if col == "Date":
                self.metcons_tree.column(col, width=100)
            elif col == "Name":
                self.metcons_tree.column(col, width=200)
            elif col == "Description":
                self.metcons_tree.column(col, width=300)
            elif col == "Result":
                self.metcons_tree.column(col, width=80)
            elif col == "Division":
                self.metcons_tree.column(col, width=70)
            else:
                self.metcons_tree.column(col, width=100)
        
        # Bind double-click to show full description
        self.metcons_tree.bind("<Double-1>", self.show_description_popup)
        # Bind single-click to update details panel
        self.metcons_tree.bind("<ButtonRelease-1>", self.update_details)

        # Create scrollbar and configure it with the treeview
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.metcons_tree.yview)
        self.metcons_tree.configure(yscroll=scrollbar.set)
        
        # Pack treeview and scrollbar
        self.metcons_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Add filtering options
        filter_frame = ttk.Frame(self.metcons_tab, padding="10")
        filter_frame.pack(fill="x")

        ttk.Label(filter_frame, text="Start Date:").pack(side="left", padx=5)
        self.start_date_entry = ttk.Entry(filter_frame, width=15)
        self.start_date_entry.pack(side="left", padx=5)

        ttk.Label(filter_frame, text="End Date:").pack(side="left", padx=5)
        self.end_date_entry = ttk.Entry(filter_frame, width=15)
        self.end_date_entry.pack(side="left", padx=5)

        ttk.Label(filter_frame, text="Search:").pack(side="left", padx=5)
        self.description_search_entry = ttk.Entry(filter_frame, width=25)
        self.description_search_entry.pack(side="left", padx=5)

        ttk.Button(filter_frame, text="Apply Filters", command=self.filter_metcons).pack(side="left", padx=5)
        ttk.Button(filter_frame, text="Clear Filters", command=self.clear_filters_metcons).pack(side="left", padx=5)

        return self.metcons_tree

    def clean_html_tags(self, text):
        """Remove HTML tags and replace <p> tags with newlines."""
        if not isinstance(text, str):
            return str(text)
        # Replace </p> with newline
        text = text.replace("</p>", "\n")
        # Remove <p> and other HTML tags
        import re
        text = re.sub(r'<[^>]+>', '', text)
        # Remove leading/trailing whitespace from each line
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        return '\n'.join(lines)

    def format_date(self, date_obj):
        """Format date to show only YYYY-MM-DD."""
        if isinstance(date_obj, str):
            # If it's already a string, extract just the date part
            return date_obj.split(' ')[0] if ' ' in date_obj else date_obj
        else:
            # If it's a datetime object, format it
            return str(date_obj).split(' ')[0] if ' ' in str(date_obj) else str(date_obj)
    
    def show_description_popup(self, event):
        """Show full description in a popup window when double-clicked."""
        try:
            item = self.metcons_tree.selection()[0]
            values = self.metcons_tree.item(item, 'values')
            if len(values) > 2:
                # Get the full description from the data instead of the truncated table value
                name_str = values[1]
                full_description = ""
                
                if self.data is not None:
                    matching_rows = self.data[(self.data["Component Type"] == "Metcon") & 
                                             (self.data["Component Name"] == name_str)]
                    if not matching_rows.empty:
                        row = matching_rows.iloc[0]
                        full_description = self.clean_html_tags(row.get("Component Description", ""))
                
                # Create a popup window
                popup = tk.Toplevel(self.root)
                popup.title("Full Description")
                popup.geometry("700x500")
                
                # Create a text widget with wrapping
                text_widget = tk.Text(popup, wrap=tk.WORD, padx=10, pady=10, font=("Arial", 10))
                text_widget.pack(fill=tk.BOTH, expand=True)
                text_widget.insert(tk.END, full_description)
                text_widget.config(state=tk.DISABLED)  # Make read-only
                
                # Add a close button
                close_btn = ttk.Button(popup, text="Close", command=popup.destroy)
                close_btn.pack(pady=5)
        except:
            pass

    def auto_load_json(self):
        """Automatically load data from JSON file if it exists."""
        import os
        if os.path.exists("performance_data.json"):
            try:
                self.data = pd.read_json("performance_data.json")
                self.populate_tabs()
            except Exception as e:
                print(f"Failed to auto-load JSON: {e}")
        else:
            # Initialize empty dataframe with proper structure
            self.data = None

    def create_treeview(self, parent):
        tree = ttk.Treeview(parent, columns=("Date", "Workout", "Result"), show="headings")
        tree.heading("Date", text="Date")
        tree.heading("Workout", text="Workout")
        tree.heading("Result", text="Result")
        tree.column("Date", width=100)
        tree.column("Workout", width=200)
        tree.column("Result", width=150)
        tree.pack(fill="both", expand=True, padx=10, pady=10)
        tree.bind("<ButtonRelease-1>", self.update_details)
        return tree

    def create_prs_tab(self):
        # Create a frame for the treeview and scrollbar
        tree_frame = ttk.Frame(self.prs_tab)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Create the PRs Treeview with columns
        columns = ("Date", "Name", "Description", "Result", "Comment")
        self.prs_tree = ttk.Treeview(tree_frame, columns=columns, show="tree headings")
        
        # Configure the tree column (for expand/collapse indicators)
        self.prs_tree.column("#0", width=30, stretch=False)

        for col in columns:
            self.prs_tree.heading(col, text=col, command=lambda _col=col: self.sort_prs_by_column(_col))
            # Adjust column widths
            if col == "Date":
                self.prs_tree.column(col, width=100)
            elif col == "Name":
                self.prs_tree.column(col, width=200)
            elif col == "Description":
                self.prs_tree.column(col, width=300)
            elif col == "Result":
                self.prs_tree.column(col, width=80)
            else:
                self.prs_tree.column(col, width=100)
        
        # Bind double-click to show full description
        self.prs_tree.bind("<Double-1>", self.show_prs_description_popup)
        # Bind single-click to update details panel
        self.prs_tree.bind("<ButtonRelease-1>", self.update_details)

        # Create scrollbar and configure it with the treeview
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.prs_tree.yview)
        self.prs_tree.configure(yscroll=scrollbar.set)
        
        # Pack treeview and scrollbar
        self.prs_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Add filtering options
        filter_frame = ttk.Frame(self.prs_tab, padding="10")
        filter_frame.pack(fill="x")

        ttk.Label(filter_frame, text="Start Date:").pack(side="left", padx=5)
        self.prs_start_date_entry = ttk.Entry(filter_frame, width=15)
        self.prs_start_date_entry.pack(side="left", padx=5)

        ttk.Label(filter_frame, text="End Date:").pack(side="left", padx=5)
        self.prs_end_date_entry = ttk.Entry(filter_frame, width=15)
        self.prs_end_date_entry.pack(side="left", padx=5)

        ttk.Label(filter_frame, text="Search:").pack(side="left", padx=5)
        self.prs_search_entry = ttk.Entry(filter_frame, width=25)
        self.prs_search_entry.pack(side="left", padx=5)

        ttk.Button(filter_frame, text="Apply Filters", command=self.filter_prs).pack(side="left", padx=5)
        ttk.Button(filter_frame, text="Clear Filters", command=self.clear_filters_prs).pack(side="left", padx=5)

        return self.prs_tree

    def create_weightlifting_tab(self):
        # Create a frame for the treeview and scrollbar
        tree_frame = ttk.Frame(self.weightlifting_tab)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Create the Weightlifting Treeview with columns
        columns = ("Date", "Name", "Description", "Result", "Comment")
        self.weightlifting_tree = ttk.Treeview(tree_frame, columns=columns, show="tree headings")
        
        # Configure the tree column (for expand/collapse indicators)
        self.weightlifting_tree.column("#0", width=30, stretch=False)

        for col in columns:
            self.weightlifting_tree.heading(col, text=col, command=lambda _col=col: self.sort_weightlifting_by_column(_col))
            # Adjust column widths
            if col == "Date":
                self.weightlifting_tree.column(col, width=100)
            elif col == "Name":
                self.weightlifting_tree.column(col, width=200)
            elif col == "Description":
                self.weightlifting_tree.column(col, width=300)
            elif col == "Result":
                self.weightlifting_tree.column(col, width=80)
            else:
                self.weightlifting_tree.column(col, width=100)
        
        # Bind double-click to show full description
        self.weightlifting_tree.bind("<Double-1>", self.show_weightlifting_description_popup)
        # Bind single-click to update details panel
        self.weightlifting_tree.bind("<ButtonRelease-1>", self.update_details)

        # Create scrollbar and configure it with the treeview
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.weightlifting_tree.yview)
        self.weightlifting_tree.configure(yscroll=scrollbar.set)
        
        # Pack treeview and scrollbar
        self.weightlifting_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Add filtering options
        filter_frame = ttk.Frame(self.weightlifting_tab, padding="10")
        filter_frame.pack(fill="x")

        ttk.Label(filter_frame, text="Start Date:").pack(side="left", padx=5)
        self.wl_start_date_entry = ttk.Entry(filter_frame, width=15)
        self.wl_start_date_entry.pack(side="left", padx=5)

        ttk.Label(filter_frame, text="End Date:").pack(side="left", padx=5)
        self.wl_end_date_entry = ttk.Entry(filter_frame, width=15)
        self.wl_end_date_entry.pack(side="left", padx=5)

        ttk.Label(filter_frame, text="Search:").pack(side="left", padx=5)
        self.wl_search_entry = ttk.Entry(filter_frame, width=25)
        self.wl_search_entry.pack(side="left", padx=5)

        ttk.Button(filter_frame, text="Apply Filters", command=self.filter_weightlifting).pack(side="left", padx=5)
        ttk.Button(filter_frame, text="Clear Filters", command=self.clear_filters_weightlifting).pack(side="left", padx=5)

        return self.weightlifting_tree

    def import_db(self):
        """Import records from Excel file, merging with existing data."""
        file_path = askopenfilename(filetypes=[("Excel files", "*.xlsx")])
        if not file_path:
            return

        try:
            imported_data = pd.read_excel(file_path)
            
            if self.data is None or self.data.empty:
                # No existing data, use imported data as is
                self.data = imported_data
                added_count = len(imported_data)
            else:
                # Merge with existing data, avoiding duplicates
                # Normalize dates for comparison
                imported_data['Date'] = pd.to_datetime(imported_data['Date'])
                self.data['Date'] = pd.to_datetime(self.data['Date'])
                
                # Create a key for identifying duplicates (Date + Component Name)
                imported_data['_key'] = imported_data['Date'].dt.strftime('%Y-%m-%d') + '|' + imported_data['Component Name'].astype(str)
                self.data['_key'] = self.data['Date'].dt.strftime('%Y-%m-%d') + '|' + self.data['Component Name'].astype(str)
                
                # Filter out records that already exist
                existing_keys = set(self.data['_key'])
                new_records = imported_data[~imported_data['_key'].isin(existing_keys)]
                
                added_count = len(new_records)
                
                if added_count > 0:
                    # Combine existing and new records
                    self.data = pd.concat([self.data, new_records], ignore_index=True)
                
                # Remove the temporary key column
                self.data = self.data.drop(columns=['_key'])
            
            # Save merged data to JSON
            backup_file = "performance_data.json"
            self.data.to_json(backup_file, orient="records", date_format="iso")
            
            self.populate_tabs()
            
            if added_count > 0:
                messagebox.showinfo("Success", f"Imported {added_count} new record(s).\nDuplicates were skipped.")
            else:
                messagebox.showinfo("Info", "No new records to import. All records already exist in the database.")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to import Excel file: {e}")
    
    def export_db(self):
        """Export database to Excel file with user-selected filter."""
        if self.data is None or self.data.empty:
            messagebox.showerror("Error", "No data to export. Please import or add records first.")
            return
        
        # Create selection dialog
        selection_popup = tk.Toplevel(self.root)
        selection_popup.title("Export Database")
        selection_popup.geometry("300x250")
        selection_popup.resizable(False, False)
        
        ttk.Label(selection_popup, text="Select records to export:", font=("Arial", 12, "bold")).pack(pady=20)
        
        export_var = tk.StringVar(value="All")
        
        ttk.Radiobutton(selection_popup, text="All Records", variable=export_var, value="All").pack(anchor="w", padx=40, pady=5)
        ttk.Radiobutton(selection_popup, text="Metcon Only", variable=export_var, value="Metcon").pack(anchor="w", padx=40, pady=5)
        ttk.Radiobutton(selection_popup, text="Weightlifting Only", variable=export_var, value="Weightlifting").pack(anchor="w", padx=40, pady=5)
        ttk.Radiobutton(selection_popup, text="PRs Only", variable=export_var, value="PRs").pack(anchor="w", padx=40, pady=5)
        
        def do_export():
            from tkinter.filedialog import asksaveasfilename
            
            selection = export_var.get()
            
            # Filter data based on selection
            if selection == "All":
                export_data = self.data.copy()
            elif selection == "Metcon":
                export_data = self.data[self.data["Component Type"] == "Metcon"].copy()
            elif selection == "Weightlifting":
                export_data = self.data[self.data["Component Type"] == "Weightlifting"].copy()
            elif selection == "PRs":
                export_data = self.data[self.data.get("Is Personal Record", False) == True].copy()
            
            if export_data.empty:
                messagebox.showwarning("Warning", f"No {selection} records to export.")
                selection_popup.destroy()
                return
            
            # Ask for save location
            file_path = asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx")],
                initialfile=f"crossfit_export_{selection.lower()}_{datetime.datetime.now().strftime('%Y%m%d')}.xlsx"
            )
            
            if not file_path:
                selection_popup.destroy()
                return
            
            try:
                # Export to Excel with same structure
                export_data.to_excel(file_path, index=False, engine='openpyxl')
                messagebox.showinfo("Success", f"Exported {len(export_data)} record(s) to {file_path}")
                selection_popup.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export: {e}")
        
        button_frame = ttk.Frame(selection_popup)
        button_frame.pack(pady=20)
        ttk.Button(button_frame, text="Export", command=do_export).pack(side="left", padx=10)
        ttk.Button(button_frame, text="Cancel", command=selection_popup.destroy).pack(side="left", padx=10)

    def clean_db(self):
        """Clean all records from the database with confirmation."""
        # Create confirmation dialog
        confirm_popup = tk.Toplevel(self.root)
        confirm_popup.title("⚠️ Clean Database")
        confirm_popup.geometry("400x220")
        confirm_popup.resizable(False, False)
        
        # Warning message
        warning_frame = ttk.Frame(confirm_popup)
        warning_frame.pack(fill="x", padx=20, pady=20)
        
        ttk.Label(
            warning_frame, 
            text="⚠️ WARNING ⚠️", 
            font=("Arial", 14, "bold"),
            foreground="red"
        ).pack(pady=10)
        
        ttk.Label(
            warning_frame,
            text="This action will delete ALL records\nfrom the database permanently.",
            font=("Arial", 11),
            justify="center"
        ).pack(pady=10)
        
        ttk.Label(
            warning_frame,
            text="This action CANNOT be undone!",
            font=("Arial", 10, "bold"),
            foreground="red"
        ).pack(pady=5)
        
        def confirm_clean():
            """Execute the database cleaning."""
            try:
                import os
                
                # Clear the data
                self.data = None
                
                # Delete the JSON file if it exists
                if os.path.exists("performance_data.json"):
                    os.remove("performance_data.json")
                
                # Clear all treeviews
                for tree in [self.metcons_tree, self.weightlifting_tree, self.prs_tree]:
                    if tree is not None:
                        tree.delete(*tree.get_children())
                
                confirm_popup.destroy()
                messagebox.showinfo("Success", "Database cleaned successfully.\nAll records have been deleted.")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to clean database: {e}")
        
        # Buttons
        button_frame = ttk.Frame(confirm_popup)
        button_frame.pack(pady=10)
        
        ttk.Button(
            button_frame, 
            text="Yes, Delete All", 
            command=confirm_clean
        ).pack(side="left", padx=10)
        
        ttk.Button(
            button_frame, 
            text="Cancel", 
            command=confirm_popup.destroy
        ).pack(side="left", padx=10)

    def add_record(self):
        """Open a popup window to add a new record to the database."""
        if self.data is None:
            messagebox.showerror("Error", "No database loaded. Please load a database first.")
            return
        
        # Create popup window
        popup = tk.Toplevel(self.root)
        popup.title("Add New Record")
        popup.geometry("500x600")
        popup.resizable(False, False)
        
        # Create form fields
        row = 0
        
        # Date
        ttk.Label(popup, text="Date (YYYY-MM-DD):").grid(row=row, column=0, sticky="w", padx=10, pady=5)
        date_entry = ttk.Entry(popup, width=30)
        date_entry.insert(0, datetime.datetime.now().strftime("%Y-%m-%d"))
        date_entry.grid(row=row, column=1, padx=10, pady=5)
        row += 1
        
        # Component Name
        ttk.Label(popup, text="Workout Name:").grid(row=row, column=0, sticky="w", padx=10, pady=5)
        name_entry = ttk.Entry(popup, width=30)
        name_entry.grid(row=row, column=1, padx=10, pady=5)
        row += 1
        
        # Component Type
        ttk.Label(popup, text="Type:").grid(row=row, column=0, sticky="w", padx=10, pady=5)
        type_var = tk.StringVar(value="Metcon")
        type_frame = ttk.Frame(popup)
        type_frame.grid(row=row, column=1, sticky="w", padx=10, pady=5)
        ttk.Radiobutton(type_frame, text="Metcon", variable=type_var, value="Metcon").pack(side="left", padx=5)
        ttk.Radiobutton(type_frame, text="Weightlifting", variable=type_var, value="Weightlifting").pack(side="left", padx=5)
        row += 1
        
        # Rep Scheme (for Weightlifting) / Component Description
        ttk.Label(popup, text="Rep Scheme / Description:").grid(row=row, column=0, sticky="nw", padx=10, pady=5)
        description_text = tk.Text(popup, width=30, height=4)
        description_text.grid(row=row, column=1, padx=10, pady=5)
        row += 1
        
        # Result
        ttk.Label(popup, text="Result:").grid(row=row, column=0, sticky="w", padx=10, pady=5)
        result_entry = ttk.Entry(popup, width=30)
        result_entry.grid(row=row, column=1, padx=10, pady=5)
        row += 1
        
        # Division (for Metcon)
        ttk.Label(popup, text="Division (Metcon only):").grid(row=row, column=0, sticky="w", padx=10, pady=5)
        division_var = tk.StringVar(value="SCL")
        division_frame = ttk.Frame(popup)
        division_frame.grid(row=row, column=1, sticky="w", padx=10, pady=5)
        ttk.Radiobutton(division_frame, text="RX", variable=division_var, value="RX").pack(side="left", padx=5)
        ttk.Radiobutton(division_frame, text="RX+", variable=division_var, value="RX+").pack(side="left", padx=5)
        ttk.Radiobutton(division_frame, text="SCL", variable=division_var, value="SCL").pack(side="left", padx=5)
        row += 1
        
        # Is Personal Record
        ttk.Label(popup, text="Personal Record:").grid(row=row, column=0, sticky="w", padx=10, pady=5)
        is_pr_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(popup, text="Mark as PR", variable=is_pr_var).grid(row=row, column=1, sticky="w", padx=10, pady=5)
        row += 1
        
        # Comment
        ttk.Label(popup, text="Comment:").grid(row=row, column=0, sticky="nw", padx=10, pady=5)
        comment_text = tk.Text(popup, width=30, height=3)
        comment_text.grid(row=row, column=1, padx=10, pady=5)
        row += 1
        
        # Buttons
        button_frame = ttk.Frame(popup)
        button_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        def save_record():
            """Save the new record to the database."""
            try:
                # Get values from form
                date_str = date_entry.get()
                name = name_entry.get()
                workout_type = type_var.get()
                description = description_text.get("1.0", tk.END).strip()
                result = result_entry.get()
                division = division_var.get()
                is_pr = is_pr_var.get()
                comment = comment_text.get("1.0", tk.END).strip()
                
                # Validate required fields
                if not name or not result:
                    messagebox.showerror("Error", "Workout Name and Result are required fields.")
                    return
                
                # Parse date
                try:
                    workout_date = pd.to_datetime(date_str)
                except:
                    messagebox.showerror("Error", "Invalid date format. Use YYYY-MM-DD.")
                    return
                
                # Check for duplicate (same date and name)
                if self.data is not None and not self.data.empty:
                    duplicate_check = self.data[
                        (pd.to_datetime(self.data['Date']).dt.strftime('%Y-%m-%d') == workout_date.strftime('%Y-%m-%d')) &
                        (self.data['Component Name'] == name)
                    ]
                    if not duplicate_check.empty:
                        response = messagebox.askyesno(
                            "Duplicate Record",
                            f"A record for '{name}' on {date_str} already exists.\nDo you want to add it anyway?"
                        )
                        if not response:
                            return
                
                # Create new record
                new_record = {
                    "Date": workout_date,
                    "Component Name": name,
                    "Component Type": workout_type,
                    "Component Description": description if workout_type == "Metcon" else "",
                    "Rep Scheme": description if workout_type == "Weightlifting" else "",
                    "Fully Formatted Result": result,
                    "Is Rx": division == "RX" if workout_type == "Metcon" else False,
                    "Is Rx Plus": division == "RX+" if workout_type == "Metcon" else False,
                    "Is Personal Record": is_pr,
                    "Comment": comment
                }
                
                # Add to dataframe
                if self.data is None or self.data.empty:
                    self.data = pd.DataFrame([new_record])
                else:
                    self.data = pd.concat([self.data, pd.DataFrame([new_record])], ignore_index=True)
                
                # Save to JSON
                backup_file = "performance_data.json"
                self.data.to_json(backup_file, orient="records", date_format="iso")
                
                # Refresh tabs
                self.populate_tabs()
                
                messagebox.showinfo("Success", "Record added successfully!")
                popup.destroy()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add record: {e}")
        
        ttk.Button(button_frame, text="Save", command=save_record).pack(side="left", padx=10)
        ttk.Button(button_frame, text="Cancel", command=popup.destroy).pack(side="left", padx=10)

    def populate_tabs(self):
        if self.data is None:
            return

        # Debugging: Log treeview initialization
        if self.metcons_tree is None:
            print("Error: metcons_tree is not initialized.")
        if self.weightlifting_tree is None:
            print("Error: weightlifting_tree is not initialized.")
        if self.prs_tree is None:
            print("Error: prs_tree is not initialized.")

        # Ensure treeviews are properly initialized
        if self.metcons_tree is None or self.weightlifting_tree is None or self.prs_tree is None:
            messagebox.showerror("Error", "Treeviews are not initialized properly.")
            return

        # Clear existing data
        for tree in [self.metcons_tree, self.weightlifting_tree, self.prs_tree]:
            if tree is not None:
                tree.delete(*tree.get_children())

        # Populate data
        for _, row in self.data.iterrows():
            if row["Component Type"] == "Metcon":
                division = "RX" if row.get("Is Rx", False) else ("RX+" if row.get("Is Rx Plus", False) else "SCL")
                # Clean HTML tags from description
                description = self.clean_html_tags(row.get("Component Description", ""))
                # Format date to show only date without time
                formatted_date = self.format_date(row["Date"])
                # Truncate description to one line for display (full description available on double-click)
                display_description = description.split('\n')[0] if description else ""
                # Clean "nan" from comments
                comment = row.get("Comment", "")
                comment = "" if str(comment).lower() == "nan" else comment
                self.metcons_tree.insert("", "end", values=(
                    formatted_date, 
                    row["Component Name"], 
                    display_description,
                    row["Fully Formatted Result"], 
                    division, 
                    comment
                ))
        # Populate Weightlifting with hierarchical grouping by Component Name
        weightlifting_data = self.data[self.data["Component Type"] == "Weightlifting"]
        self.populate_hierarchical_tree(self.weightlifting_tree, weightlifting_data)
        
        # Populate PRs with hierarchical grouping by Component Name
        prs_data = self.data[self.data.get("Is Personal Record", False) == True]
        self.populate_hierarchical_tree(self.prs_tree, prs_data)

    def populate_hierarchical_tree(self, tree, data):
        """Populate a tree with hierarchical grouping by Component Name."""
        # Group data by Component Name
        grouped = data.groupby("Component Name")
        
        for name, group in grouped:
            # Insert parent item (category) - only show the workout name in the Name column
            parent_id = tree.insert("", "end", values=("", name, "", "", ""), tags=("category",))
            
            # Insert child items (individual workout records)
            for _, row in group.iterrows():
                # Use Rep Scheme for Description column, fallback to Component Description if empty
                rep_scheme = row.get("Rep Scheme", "")
                rep_scheme = "" if str(rep_scheme).lower() == "nan" else rep_scheme
                
                # If Rep Scheme is empty, use Component Description
                if not rep_scheme:
                    description = self.clean_html_tags(row.get("Component Description", ""))
                    rep_scheme = description if description else ""
                    # Also filter out "nan" from the fallback
                    rep_scheme = "" if str(rep_scheme).lower() == "nan" else rep_scheme
                
                formatted_date = self.format_date(row["Date"])
                comment = row.get("Comment", "")
                comment = "" if str(comment).lower() == "nan" else comment
                
                # Insert as child of the parent category
                tree.insert(parent_id, "end", values=(
                    formatted_date,
                    row["Component Name"],
                    rep_scheme,
                    row["Fully Formatted Result"],
                    comment
                ))

    def filter_metcons(self):
        if self.data is None:
            messagebox.showerror("Error", "No data loaded.")
            return

        try:
            start_date = self.start_date_entry.get()
            end_date = self.end_date_entry.get()
            search_term = self.description_search_entry.get().lower()

            filtered_data = self.data[self.data["Component Type"] == "Metcon"].copy()

            if start_date:
                start_date = datetime.datetime.strptime(start_date, "%Y-%m-%d")
                filtered_data = filtered_data[pd.to_datetime(filtered_data["Date"]) >= start_date]

            if end_date:
                end_date = datetime.datetime.strptime(end_date, "%Y-%m-%d")
                filtered_data = filtered_data[pd.to_datetime(filtered_data["Date"]) <= end_date]

            if search_term:
                # Search in Description, Name, and Comments fields (case insensitive)
                description_match = filtered_data["Component Description"].astype(str).str.lower().str.contains(search_term, case=False, na=False)
                name_match = filtered_data["Component Name"].astype(str).str.lower().str.contains(search_term, case=False, na=False)
                comment_match = filtered_data["Comment"].astype(str).str.lower().str.contains(search_term, case=False, na=False)
                filtered_data = filtered_data[description_match | name_match | comment_match]

            # Clear existing rows
            self.metcons_tree.delete(*self.metcons_tree.get_children())

            # Populate filtered rows
            for _, row in filtered_data.iterrows():
                division = "RX" if row.get("Is Rx", False) else ("RX+" if row.get("Is Rx Plus", False) else "SCL")
                description = self.clean_html_tags(row.get("Component Description", ""))
                formatted_date = self.format_date(row["Date"])
                display_description = description.split('\n')[0] if description else ""
                comment = row.get("Comment", "")
                comment = "" if str(comment).lower() == "nan" else comment
                self.metcons_tree.insert("", "end", values=(
                    formatted_date,
                    row["Component Name"],
                    display_description,
                    row["Fully Formatted Result"],
                    division,
                    comment
                ))

        except Exception as e:
            messagebox.showerror("Error", f"Failed to apply filters: {e}")

    def clear_filters_metcons(self):
        """Clear all filters for Metcons tab."""
        self.start_date_entry.delete(0, tk.END)
        self.end_date_entry.delete(0, tk.END)
        self.description_search_entry.delete(0, tk.END)
        # Repopulate all data
        self.populate_tabs()

    def filter_prs(self):
        """Filter PRs data based on date range and search term."""
        if self.data is None:
            messagebox.showerror("Error", "No data loaded.")
            return

        try:
            start_date = self.prs_start_date_entry.get()
            end_date = self.prs_end_date_entry.get()
            search_term = self.prs_search_entry.get().lower()

            filtered_data = self.data[self.data.get("Is Personal Record", False) == True].copy()

            if start_date:
                start_date = datetime.datetime.strptime(start_date, "%Y-%m-%d")
                filtered_data = filtered_data[pd.to_datetime(filtered_data["Date"]) >= start_date]

            if end_date:
                end_date = datetime.datetime.strptime(end_date, "%Y-%m-%d")
                filtered_data = filtered_data[pd.to_datetime(filtered_data["Date"]) <= end_date]

            if search_term:
                description_match = filtered_data["Component Description"].astype(str).str.lower().str.contains(search_term, case=False, na=False)
                name_match = filtered_data["Component Name"].astype(str).str.lower().str.contains(search_term, case=False, na=False)
                comment_match = filtered_data["Comment"].astype(str).str.lower().str.contains(search_term, case=False, na=False)
                filtered_data = filtered_data[description_match | name_match | comment_match]

            # Clear existing rows
            self.prs_tree.delete(*self.prs_tree.get_children())

            # Populate filtered rows with hierarchical structure
            self.populate_hierarchical_tree(self.prs_tree, filtered_data)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to apply filters: {e}")

    def clear_filters_prs(self):
        """Clear all filters for PRs tab."""
        self.prs_start_date_entry.delete(0, tk.END)
        self.prs_end_date_entry.delete(0, tk.END)
        self.prs_search_entry.delete(0, tk.END)
        # Repopulate PRs data with hierarchical structure
        self.prs_tree.delete(*self.prs_tree.get_children())
        prs_data = self.data[self.data.get("Is Personal Record", False) == True]
        self.populate_hierarchical_tree(self.prs_tree, prs_data)

    def filter_weightlifting(self):
        """Filter Weightlifting data based on date range and search term."""
        if self.data is None:
            messagebox.showerror("Error", "No data loaded.")
            return

        try:
            start_date = self.wl_start_date_entry.get()
            end_date = self.wl_end_date_entry.get()
            search_term = self.wl_search_entry.get().lower()

            filtered_data = self.data[self.data["Component Type"] == "Weightlifting"].copy()

            if start_date:
                start_date = datetime.datetime.strptime(start_date, "%Y-%m-%d")
                filtered_data = filtered_data[pd.to_datetime(filtered_data["Date"]) >= start_date]

            if end_date:
                end_date = datetime.datetime.strptime(end_date, "%Y-%m-%d")
                filtered_data = filtered_data[pd.to_datetime(filtered_data["Date"]) <= end_date]

            if search_term:
                description_match = filtered_data["Component Description"].astype(str).str.lower().str.contains(search_term, case=False, na=False)
                name_match = filtered_data["Component Name"].astype(str).str.lower().str.contains(search_term, case=False, na=False)
                comment_match = filtered_data["Comment"].astype(str).str.lower().str.contains(search_term, case=False, na=False)
                filtered_data = filtered_data[description_match | name_match | comment_match]

            # Clear existing rows
            self.weightlifting_tree.delete(*self.weightlifting_tree.get_children())

            # Populate filtered rows with hierarchical structure
            self.populate_hierarchical_tree(self.weightlifting_tree, filtered_data)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to apply filters: {e}")

    def clear_filters_weightlifting(self):
        """Clear all filters for Weightlifting tab."""
        self.wl_start_date_entry.delete(0, tk.END)
        self.wl_end_date_entry.delete(0, tk.END)
        self.wl_search_entry.delete(0, tk.END)
        # Repopulate Weightlifting data with hierarchical structure
        self.weightlifting_tree.delete(*self.weightlifting_tree.get_children())
        weightlifting_data = self.data[self.data["Component Type"] == "Weightlifting"]
        self.populate_hierarchical_tree(self.weightlifting_tree, weightlifting_data)

    def sort_metcons_by_column(self, column):
        """Sort Metcons by clicking column header. Toggle direction if same column clicked."""
        if self.data is None:
            messagebox.showerror("Error", "No data loaded.")
            return

        # Toggle sort direction if clicking the same column
        if self.metcons_sort_column == column:
            self.metcons_sort_reverse = not self.metcons_sort_reverse
        else:
            self.metcons_sort_column = column
            self.metcons_sort_reverse = False
        
        # Map display column names to data column names
        column_map = {
            "Date": "Date",
            "Name": "Component Name",
            "Description": "Component Description",
            "Result": "Fully Formatted Result",
            "Division": "Is Rx",
            "Comment": "Comment"
        }
        
        data_column = column_map.get(column, column)
        self.sort_metcons_data(data_column, self.metcons_sort_reverse)

    def sort_metcons_data(self, column, reverse):
        """Sort Metcons data by the specified column."""
        if self.data is None:
            messagebox.showerror("Error", "No data loaded.")
            return

        try:
            sorted_data = self.data[self.data["Component Type"] == "Metcon"].copy()
            
            # Special handling for Division column
            if column == "Is Rx":
                sorted_data["Division_Sort"] = sorted_data.apply(
                    lambda row: "RX" if row.get("Is Rx", False) else ("RX+" if row.get("Is Rx Plus", False) else "SCL"),
                    axis=1
                )
                sorted_data = sorted_data.sort_values("Division_Sort", ascending=not reverse)
                sorted_data = sorted_data.drop("Division_Sort", axis=1)
            else:
                sorted_data = sorted_data.sort_values(column, ascending=not reverse)
            
            # Clear existing rows
            self.metcons_tree.delete(*self.metcons_tree.get_children())
            
            # Populate sorted rows
            for _, row in sorted_data.iterrows():
                division = "RX" if row.get("Is Rx", False) else ("RX+" if row.get("Is Rx Plus", False) else "SCL")
                description = self.clean_html_tags(row.get("Component Description", ""))
                formatted_date = self.format_date(row["Date"])
                display_description = description.split('\n')[0] if description else ""
                comment = row.get("Comment", "")
                comment = "" if str(comment).lower() == "nan" else comment
                self.metcons_tree.insert("", "end", values=(
                    formatted_date,
                    row["Component Name"],
                    display_description,
                    row["Fully Formatted Result"],
                    division,
                    comment
                ))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to sort data: {e}")

    def sort_treeview(self, tree, col, reverse):
        try:
            data = [(tree.set(k, col), k) for k in tree.get_children("")]
            data.sort(reverse=reverse)

            for index, (val, k) in enumerate(data):
                tree.move(k, "", index)

            tree.heading(col, command=lambda: self.sort_treeview(tree, col, not reverse))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to sort: {e}")

    def sort_prs_by_column(self, column):
        """Sort PRs by clicking column header. Toggle direction if same column clicked."""
        if self.data is None:
            messagebox.showerror("Error", "No data loaded.")
            return

        # Toggle sort direction if clicking the same column
        if not hasattr(self, 'prs_sort_column'):
            self.prs_sort_column = None
            self.prs_sort_reverse = False
            
        if self.prs_sort_column == column:
            self.prs_sort_reverse = not self.prs_sort_reverse
        else:
            self.prs_sort_column = column
            self.prs_sort_reverse = False
        
        # Map display column names to data column names
        column_map = {
            "Date": "Date",
            "Name": "Component Name",
            "Description": "Rep Scheme",
            "Result": "Fully Formatted Result",
            "Comment": "Comment"
        }
        
        data_column = column_map.get(column, column)
        self.sort_prs_data(data_column, self.prs_sort_reverse)

    def sort_prs_data(self, column, reverse):
        """Sort PRs data by the specified column."""
        if self.data is None:
            messagebox.showerror("Error", "No data loaded.")
            return

        try:
            sorted_data = self.data[self.data.get("Is Personal Record", False) == True].copy()
            
            sorted_data = sorted_data.sort_values(column, ascending=not reverse)
            
            # Clear existing rows
            self.prs_tree.delete(*self.prs_tree.get_children())
            
            # Populate sorted rows with hierarchical structure
            self.populate_hierarchical_tree(self.prs_tree, sorted_data)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to sort data: {e}")

    def sort_weightlifting_by_column(self, column):
        """Sort Weightlifting by clicking column header. Toggle direction if same column clicked."""
        if self.data is None:
            messagebox.showerror("Error", "No data loaded.")
            return

        # Toggle sort direction if clicking the same column
        if not hasattr(self, 'weightlifting_sort_column'):
            self.weightlifting_sort_column = None
            self.weightlifting_sort_reverse = False
            
        if self.weightlifting_sort_column == column:
            self.weightlifting_sort_reverse = not self.weightlifting_sort_reverse
        else:
            self.weightlifting_sort_column = column
            self.weightlifting_sort_reverse = False
        
        # Map display column names to data column names
        column_map = {
            "Date": "Date",
            "Name": "Component Name",
            "Description": "Rep Scheme",
            "Result": "Fully Formatted Result",
            "Comment": "Comment"
        }
        
        data_column = column_map.get(column, column)
        self.sort_weightlifting_data(data_column, self.weightlifting_sort_reverse)

    def sort_weightlifting_data(self, column, reverse):
        """Sort Weightlifting data by the specified column."""
        if self.data is None:
            messagebox.showerror("Error", "No data loaded.")
            return

        try:
            sorted_data = self.data[self.data["Component Type"] == "Weightlifting"].copy()
            
            sorted_data = sorted_data.sort_values(column, ascending=not reverse)
            
            # Clear existing rows
            self.weightlifting_tree.delete(*self.weightlifting_tree.get_children())
            
            # Populate sorted rows with hierarchical structure
            self.populate_hierarchical_tree(self.weightlifting_tree, sorted_data)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to sort data: {e}")

    def show_prs_description_popup(self, event):
        """Show full Rep Scheme in a popup window when double-clicked on PRs tab."""
        try:
            item = self.prs_tree.selection()[0]
            # Only show popup for child items, not category parents
            if not self.prs_tree.parent(item):
                return
            
            values = self.prs_tree.item(item, 'values')
            if len(values) > 2:
                # Get the full Rep Scheme from the data
                date_str = values[0]
                name_str = values[1]
                full_description = ""
                
                if self.data is not None:
                    # Match by both date and name to get the exact row
                    matching_rows = self.data[(self.data.get("Is Personal Record", False) == True) & 
                                             (self.data["Component Name"] == name_str) &
                                             (pd.to_datetime(self.data["Date"]).dt.strftime("%Y-%m-%d") == date_str)]
                    if not matching_rows.empty:
                        row = matching_rows.iloc[0]
                        # Get Rep Scheme first, fallback to Component Description
                        rep_scheme = row.get("Rep Scheme", "")
                        rep_scheme = "" if str(rep_scheme).lower() == "nan" else rep_scheme
                        if rep_scheme:
                            full_description = rep_scheme
                        else:
                            full_description = self.clean_html_tags(row.get("Component Description", ""))
                            # Also filter out "nan" from the fallback
                            full_description = "" if str(full_description).lower() == "nan" else full_description
                
                # Create a popup window
                popup = tk.Toplevel(self.root)
                popup.title("Full Description")
                popup.geometry("700x500")
                
                # Create a text widget with wrapping
                text_widget = tk.Text(popup, wrap=tk.WORD, padx=10, pady=10, font=("Arial", 10))
                text_widget.pack(fill=tk.BOTH, expand=True)
                text_widget.insert(tk.END, full_description)
                text_widget.config(state=tk.DISABLED)  # Make read-only
                
                # Add a close button
                close_btn = ttk.Button(popup, text="Close", command=popup.destroy)
                close_btn.pack(pady=5)
        except:
            pass

    def show_weightlifting_description_popup(self, event):
        """Show full Rep Scheme in a popup window when double-clicked on Weightlifting tab."""
        try:
            item = self.weightlifting_tree.selection()[0]
            # Only show popup for child items, not category parents
            if not self.weightlifting_tree.parent(item):
                return
            
            values = self.weightlifting_tree.item(item, 'values')
            if len(values) > 2:
                # Get the full Rep Scheme from the data
                date_str = values[0]
                name_str = values[1]
                full_description = ""
                
                if self.data is not None:
                    # Match by both date and name to get the exact row
                    matching_rows = self.data[(self.data["Component Type"] == "Weightlifting") & 
                                             (self.data["Component Name"] == name_str) &
                                             (pd.to_datetime(self.data["Date"]).dt.strftime("%Y-%m-%d") == date_str)]
                    if not matching_rows.empty:
                        row = matching_rows.iloc[0]
                        # Get Rep Scheme first, fallback to Component Description
                        rep_scheme = row.get("Rep Scheme", "")
                        rep_scheme = "" if str(rep_scheme).lower() == "nan" else rep_scheme
                        if rep_scheme:
                            full_description = rep_scheme
                        else:
                            full_description = self.clean_html_tags(row.get("Component Description", ""))
                            # Also filter out "nan" from the fallback
                            full_description = "" if str(full_description).lower() == "nan" else full_description
                
                # Create a popup window
                popup = tk.Toplevel(self.root)
                popup.title("Full Description")
                popup.geometry("700x500")
                
                # Create a text widget with wrapping
                text_widget = tk.Text(popup, wrap=tk.WORD, padx=10, pady=10, font=("Arial", 10))
                text_widget.pack(fill=tk.BOTH, expand=True)
                text_widget.insert(tk.END, full_description)
                text_widget.config(state=tk.DISABLED)  # Make read-only
                
                # Add a close button
                close_btn = ttk.Button(popup, text="Close", command=popup.destroy)
                close_btn.pack(pady=5)
        except:
            pass

    def update_details(self, event):
        selected_tree = event.widget
        selected_item = selected_tree.selection()
        if not selected_item:
            return
        
        # Only show details for child items, not category parents
        # For Weightlifting and PRs tabs, check if item has a parent
        if selected_tree in [self.weightlifting_tree, self.prs_tree]:
            if not selected_tree.parent(selected_item[0]):
                return

        item_values = selected_tree.item(selected_item, "values")
        
        # Helper function to clean "nan" values
        def clean_value(val):
            if val == "nan" or str(val).lower() == "nan":
                return ""
            return str(val)
        
        # Metcons has 6 columns: Date, Name, Description, Result, Division, Comment
        # PRs and Weightlifting have 5 columns: Date, Name, Description, Result, Comment
        if len(item_values) >= 5:
            self.detail_labels["Workout Name"].config(text=item_values[1])
            self.detail_labels["Date"].config(text=item_values[0])
            self.detail_labels["Result"].config(text=item_values[3])
            
            # For Metcons (6 columns), show Division
            if selected_tree == self.metcons_tree and len(item_values) >= 6:
                self.detail_labels["Division"].config(text=item_values[4])
                self.detail_labels["Comments"].config(text=clean_value(item_values[5]))
            else:
                # For PRs and Weightlifting (5 columns), no Division/Scheme shown
                self.detail_labels["Division"].config(text="")
                self.detail_labels["Comments"].config(text=clean_value(item_values[4]))
            
            # Get full description from data
            try:
                if self.data is not None:
                    # Find the matching row in the data by both date and name
                    date_str = item_values[0]
                    name_str = item_values[1]
                    
                    # Determine which tab is active and match by both date and name
                    if selected_tree == self.metcons_tree:
                        matching_rows = self.data[(self.data["Component Type"] == "Metcon") & 
                                                 (self.data["Component Name"] == name_str) &
                                                 (pd.to_datetime(self.data["Date"]).dt.strftime("%Y-%m-%d") == date_str)]
                    elif selected_tree == self.prs_tree:
                        matching_rows = self.data[(self.data.get("Is Personal Record", False) == True) & 
                                                 (self.data["Component Name"] == name_str) &
                                                 (pd.to_datetime(self.data["Date"]).dt.strftime("%Y-%m-%d") == date_str)]
                    elif selected_tree == self.weightlifting_tree:
                        matching_rows = self.data[(self.data["Component Type"] == "Weightlifting") & 
                                                 (self.data["Component Name"] == name_str) &
                                                 (pd.to_datetime(self.data["Date"]).dt.strftime("%Y-%m-%d") == date_str)]
                    else:
                        matching_rows = self.data[(self.data["Component Name"] == name_str) &
                                                 (pd.to_datetime(self.data["Date"]).dt.strftime("%Y-%m-%d") == date_str)]
                    
                    if not matching_rows.empty:
                        row = matching_rows.iloc[0]
                        
                        # For Weightlifting and PRs, show Rep Scheme; for Metcons, show Component Description
                        if selected_tree == self.metcons_tree:
                            full_description = self.clean_html_tags(row.get("Component Description", ""))
                        else:
                            # For Weightlifting and PRs, show Rep Scheme first, fallback to Component Description
                            rep_scheme = row.get("Rep Scheme", "")
                            rep_scheme = "" if str(rep_scheme).lower() == "nan" else rep_scheme
                            if rep_scheme:
                                full_description = rep_scheme
                            else:
                                full_description = self.clean_html_tags(row.get("Component Description", ""))
                                # Also filter out "nan" from the fallback
                                full_description = "" if str(full_description).lower() == "nan" else full_description
                        
                        # Update the description text widget
                        self.description_text.config(state=tk.NORMAL)
                        self.description_text.delete(1.0, tk.END)
                        self.description_text.insert(tk.END, full_description)
                        self.description_text.config(state=tk.DISABLED)
            except Exception as e:
                print(f"Error updating description: {e}")
            self.description_text.config(state=tk.DISABLED)

if __name__ == "__main__":
    root = tk.Tk()
    app = CrossFitApp(root)
    root.mainloop()
