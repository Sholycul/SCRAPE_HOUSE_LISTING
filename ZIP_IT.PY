import getpass
import os
import sys

FOLDER = "file"  # Change to your folder name
PASSWORD = "your name"    # Change to your desired password

def hide_folder():
    os.system(f'attrib +h +s "{FOLDER}"')
    print("Folder is now hidden.")

def unhide_folder():
    os.system(f'attrib -h -s "{FOLDER}"')
    print("Folder is now visible.")

def main():
    action = input("Type 'lock' to hide or 'unlock' to unhide the folder: ").strip().lower()
    if action == "lock":
        hide_folder()
    elif action == "unlock":
        pwd = input("Enter password: ")
        if pwd == PASSWORD:
            unhide_folder()
        else:
            print("Incorrect password!")
    else:
        print("Invalid action.")

if __name__ == "__main__":
    main()

