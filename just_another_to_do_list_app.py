#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File: just_another_to_do_list.py
Project: To-Do List Manager
Author: Geza Porkolab
Date: 2025-10-24
Description: To Do List Application, tailored to project tracking purposes.
License: MIT License
"""

import sys # For system-specific parameters and functions
import os # For operating system dependent functionality
from pathlib import Path # For object-oriented filesystem paths
import json # For JSON file handling
from datetime import datetime, timedelta # For date and time manipulation



# Constants (module-level configuration)
BASE_DIR = Path(__file__).resolve().parent # Get the absolute path of the current script's directory
PROJECTS_PATH = BASE_DIR / "projects.json"
ITALIC = '\x1B[3m'
RESET = '\x1B[0m'


def load_projects():
    '''
    Load projects from the JSON file if present.

    Returns an empty list instead of raising an error when the file
    does not exist; this avoids program interruption and lets the
    user create data from scratch later.
    '''
    if os.path.exists(PROJECTS_PATH):
        with open(PROJECTS_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    else:
        return []
    




def current_projects(projects):
    '''
    Return all projects that are not archived or deleted, printed as a table.
    '''
    filtered = [p for p in projects if p.get("Status", False) not in ("archived", "deleted")]
    if not filtered:
        print("\nNo current projects found.")
    else:
        # Define columns you want to show
        columns = ["No.", "ProjectName", "Status"]

        # Prepare data rows with index
        data_rows = []
        for i, project in enumerate(filtered, start=1):
            project_name = project.get("ProjectName", "Unnamed Project")
            status = project.get("Status", "unknown status").capitalize()
            data_rows.append([str(i), project_name, status])

        # Call the reusable print_table function
        print_table(columns, data_rows)

    return filtered



def active_projects(projects):
    '''
    Display projects in new and pending status in a table.
    '''
    filtered = [p for p in projects if p.get("Status", "").lower() in ("new", "pending")]
    if not filtered:
        print("\nNo active projects found.")
    else:
        columns = ["No.", "ProjectName", "Status", "CreatedOn"]
        data_rows = []
        for i, project in enumerate(filtered, start=1):
            project_name = project.get("ProjectName", "Unnamed Project")
            status = project.get("Status", "unknown status").capitalize()
            created_on = project.get("CreatedOn", "unknown date")
            data_rows.append([str(i), project_name, status, created_on])

        print_table(columns, data_rows)

    return filtered


            

def completed_projects(projects):
    '''
    Display projects marked as completed in a table.
    '''
    filtered = [p for p in projects if p.get("Status", "").lower() == "completed"]
    if not filtered:
        print("\nNo project marked as completed.")
    else:
        columns = ["No.", "ProjectName", "CreatedOn", "CompletedOn"]
        data_rows = []
        for i, project in enumerate(filtered, start=1):
            project_name = project.get("ProjectName", "Unnamed Project")
            created_on = project.get("CreatedOn", "unknown date")
            completed_on = project.get("CompletedOn", "unknown date")
            data_rows.append([str(i), project_name, created_on, completed_on])

        print_table(columns, data_rows)

    return filtered



def add_new_project(projects):
    '''
    Add a new project with the option to cancel by typing '0'.
    '''
    while True:
        project_name = input("\nEnter the new project name (or 0 to cancel): ").strip()
        if project_name == '0':
            print("Cancelled project creation.")
            return
        if not project_name:
            print("Project name cannot be empty. Please try again.")
            continue
        # Only block duplicates among active projects (not archived or deleted)
        if any(
            project_name.lower() == p.get("ProjectName", "").strip().lower()
            for p in projects
            if p.get("Status", "").lower() not in ("archived", "deleted")
        ):
            print("A project with this name already exists among active projects. Choose a different name.")
            continue
        break # Valid name entered

    while True:
        project_description = input("\nEnter the project description (or 0 to cancel): ").strip()
        if project_description == '0':
            print("Cancelled project creation.")
            return
        if not project_description:
            print("Project description cannot be empty. Please try again.")
        else:
            break

    new_project = {
        "ProjectName": project_name,                                                                                                                                                                                                                                                                                                                            
        "Description": project_description,
        "Status": "new",
        "CreatedOn": datetime.now().strftime("%Y-%m-%d"),
        "CompletedOn": None,
        "ArchivedOn": None,
        "DeletedOn": None
    }
    projects.append(new_project)
    save_projects(projects)
    print(f"\nProject '{project_name}' added successfully.")




def is_new_project(project):
    '''
    Returns True if the project’s CreatedOn date is less than 24h ago.
    '''
    created_str = project.get("CreatedOn")
    if not created_str:
        return False  # Default fall-back

    try:
        created_date = datetime.strptime(created_str, "%Y-%m-%d")
    except ValueError:
        return False

    return (datetime.now() - created_date) < timedelta(hours=24)




def change_project_status(projects):
    while True:
        filtered_projects = current_projects(projects)
        if not filtered_projects:
            return

        choice = input("\nSelect project number (0 to cancel): ").strip()
        if choice == "0":
            break

        if not choice.isdigit() or not (1 <= int(choice) <= len(filtered_projects)):
            print("Invalid selection. Please enter a valid project number.")
            continue

        selected_project = filtered_projects[int(choice) - 1]
        project_name = selected_project.get("ProjectName", "Unnamed Project")
        current_status = selected_project.get("Status", "unknown").lower()

        # Determine allowed next status
        if current_status == "new":
            allowed_status = "completed"
        elif current_status == "pending":
            allowed_status = "completed"
        elif current_status == "completed":
            if is_new_project(selected_project):
                allowed_status = "new"
            else:
                allowed_status = "pending"
        else:
            print("No valid status changes available for this project.")
            continue

        confirm = input(f"\nChange status of {ITALIC}{project_name}{RESET} from {current_status.capitalize()} to {allowed_status.capitalize()}? (y/n): ").strip().lower()
        if confirm not in ('y', 'yes'):
            print("Status change cancelled.")
            return

        selected_project["Status"] = allowed_status

        if allowed_status == "completed":
            selected_project["CompletedOn"] = datetime.now().strftime("%Y-%m-%d")
        else:
            selected_project["CompletedOn"] = "" # None was causing TypeError: unsupported format string passed to NoneType.__format__

        save_projects(projects)
        print(f"Status updated to {allowed_status.capitalize()}.")

        cont = input("Change another project status? (y/n): ").strip().lower()
        if cont != 'y':
            break


def archive_or_remove_projects(projects):
    while True:
        filtered_projects = current_projects(projects)
        if not filtered_projects:
            return

        choice = input("\nSelect project number (0 to cancel): ").strip()
        if choice == "0":
            break

        if not choice.isdigit() or not (1 <= int(choice) <= len(filtered_projects)):
            print("Invalid selection. Please enter a valid project number.")
            continue

        selected_project = filtered_projects[int(choice) - 1]
        project_name = selected_project.get("ProjectName", "Unnamed Project")
        current_status = selected_project.get("Status", "unknown").lower()

        status_options = ["archived", "deleted"]
        print("\nChoose the new status (0 to cancel): ")
        for idx, status in enumerate(status_options, 1):
            print(f"{idx} - {status.capitalize()}")
        
        status_choice = input("Enter choice number: ").strip()
        if status_choice == "0":
            print("Cancelled status change.")
            return
        if not status_choice.isdigit() or not (1 <= int(status_choice) <= len(status_options)):
            print("Invalid selection. Please enter a valid choice number.")
            continue

        new_status = status_options[int(status_choice) - 1]

        confirm = input(f"\nThis change is not reversible. Are you certain you want to change status of {ITALIC}{project_name}{RESET} from {current_status.capitalize()} to {new_status.capitalize()}? (y/n): ").strip().lower()
        if confirm not in ('y', 'yes'):
            print("Status change cancelled.")
            return
        
        selected_project["Status"] = new_status 
        if new_status == "archived":
            selected_project["ArchivedOn"] = datetime.now().strftime("%Y-%m-%d")
        elif new_status == "deleted":
            selected_project["DeletedOn"] = datetime.now().strftime("%Y-%m-%d")
            keys_to_keep = ["ProjectName", "Status", "DeletedOn"]
            keys_to_remove = set(selected_project.keys()) - set(keys_to_keep)
            for key in keys_to_remove:
                selected_project.pop(key, None)

        save_projects(projects)
        print(f"Status updated to {new_status.capitalize()}.")

        cont = input("Would you like to archive or delete another project? (y/n): ").strip().lower()
        if cont != 'y':
            break


def projects_history_and_statistics(projects):
    '''
    Display statistics about projects history.
    '''
    if not projects:
        print("\nNo projects found for statistics.")
        return

    # Get keys from first project preserving order
    first_project_keys = list(projects[0].keys())

    # Reorder keys: move 'Description' to end if present
    if "Description" in first_project_keys:
        first_project_keys.remove("Description")
        first_project_keys.append("Description")

    columns = first_project_keys

    # Prepare data rows
    data_rows = []
    for project in projects:
        row = []
        for key in columns:
            value = project.get(key, "")
            row.append(str(value) if value is not None else "")
        data_rows.append(row)

    # Call the reusable print_table function
    print_table(columns, data_rows)



def auto_update_project_status(projects):
    updated = False
    now = datetime.now()

    for project in projects:
        status = project.get("Status", "").lower()

        # Check for "new" projects older than 24 hours
        if status == "new":
            created_str = project.get("CreatedOn")
            if created_str:
                try:
                    created_date = datetime.strptime(created_str, "%Y-%m-%d")
                    if now - created_date > timedelta(hours=24):
                        project["Status"] = "pending"
                        updated = True
                        print(f"Project '{project.get('ProjectName', '')}' status auto-changed from New to Pending.")
                except Exception:
                    pass  # Ignore malformed dates

        # Check for "archived" projects older than 30 days
        elif status == "archived":
            archived_str = project.get("ArchivedOn")
            if archived_str:
                try:
                    archived_date = datetime.strptime(archived_str, "%Y-%m-%d")
                    if now - archived_date > timedelta(days=30):
                        project["Status"] = "deleted"
                        keys_to_keep = ["ProjectName", "Status", "DeletedOn"]
                        keys_to_remove = set(project.keys()) - set(keys_to_keep)
                        for key in keys_to_remove:
                            project.pop(key, None)

                        updated = True
                        print(f"Project '{project.get('ProjectName', '')}' status auto-changed from Archived to Deleted.")
                except Exception:
                    pass  # Ignore malformed dates

    if updated:
        save_projects(projects)



def print_table(headers, rows):
    '''
    Display results within a table.
    '''
    # Calculate max width for each column
    widths = [max(len(str(cell)) for cell in col) for col in zip(headers, *rows)]

    # Prepare format string with column widths
    fmt = " | ".join(f"{{:<{w}}}" for w in widths)

    # Print header
    print(fmt.format(*headers))
    print("-+-".join("-" * w for w in widths))

    # Print rows
    for row in rows:
        print(fmt.format(*row))




def save_projects(projects):
    """
    Save the list of projects to the JSON file.
    """
    with open(PROJECTS_PATH, "w", encoding="utf-8") as f:
        json.dump(projects, f, indent=4, ensure_ascii=False) # Ensures non‑ASCII characters (like accents or emojis) are written correctly.
        



def menu():
    '''
    Display a simple text-based menu for managing the To-Do List.
    '''
    projects = load_projects()
    auto_update_project_status(projects)
    while True:
        print("\nProjects Menu")
        print("0 - Exit")
        print("1 - Display Current Projects")
        print("2 - Active Projects")
        print("3 - Completed Projects")
        print("4 - Add a New Project")
        print("5 - Change Project Status")
        print("6 - Archive or Remove Projects")
        print("7 - Projects - History and Statistics")
        choice = input("\nSelect an option: ").strip()


        if choice == "0":
            print("Exiting the Project List Manager.")
            break
        elif choice == "1":
            current_projects(projects)
        elif choice == "2":
            active_projects(projects)
        elif choice == "3":
            completed_projects(projects)
        elif choice == "4":
            add_new_project(projects)
        elif choice == "5":
            change_project_status(projects)
        elif choice == "6":
            archive_or_remove_projects(projects)
        elif choice == "7":
            projects_history_and_statistics(projects)
        else:
            print("Invalid option. Please select a number between 0 and 7.")


def main():
    try:
        menu()
    except KeyboardInterrupt:
        print("\n\nExiting gracefully. Goodbye!")
        exit()

if __name__ == "__main__":
    main()