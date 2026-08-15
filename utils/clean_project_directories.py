"""
Dispose Development Data

A development utility to delete predefined files and directories when running
this script.
"""

# --- Standard libraries ---
# (Pythons built-in modules)
import os
import shutil


def delete_coverage_files_and_dirs() -> None:
    """
    Recursively deletes predefined files and directories in the current working
    directory and its subdirectories.
    """
    for root, dirs, files in os.walk(os.getcwd()):
        # Delete any '.coverage' files
        _remove_file(".coverage", root, files)

        # Delete any 'cov_report' directories
        _remove_dir("cov_report", root, dirs)

        # Delete any 'htmlcov' directories
        _remove_dir("htmlcov", root, dirs)

        # Delete any '.pytest_cache' directories
        _remove_dir(".pytest_cache", root, dirs)


def _remove_file(file_name: str, root: str, files: list[str]) -> None:
    if file_name in files:
        file_path = os.path.join(root, file_name)
        print(f"Deleting file: {file_path}")
        os.remove(file_path)
        # Ensures os.walk does not recurse into the deleted folder
        files.remove(file_name)


def _remove_dir(dir_name: str, root: str, dirs: list[str]) -> None:
    if dir_name in dirs:
        htmlcov_path = os.path.join(root, dir_name)
        print(f"Deleting directory: {htmlcov_path}")
        shutil.rmtree(htmlcov_path)
        # Ensures os.walk does not recurse into the deleted folder
        dirs.remove(dir_name)


if __name__ == "__main__":
    delete_coverage_files_and_dirs()
    print("Cleanup completed.")
