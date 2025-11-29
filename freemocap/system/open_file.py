import os
import subprocess
import sys
from pathlib import Path
import shutil

try:
    # Optional import; only used for Blender fallback
    from freemocap.core_processes.export_data.blender_stuff.get_best_guess_of_blender_path import (
        get_best_guess_of_blender_path,
    )
except Exception:  # pragma: no cover
    get_best_guess_of_blender_path = None


def open_file(filename):
    if sys.platform == "win32":
        try:
            os.startfile(filename)  # noqa
            return
        except OSError as e:
            # If no application is associated with the file type (common for .blend), try Blender directly
            is_no_assoc = getattr(e, "winerror", None) in (-2147221003, 1155) or "Application not found" in str(e)
            if str(filename).lower().endswith(".blend") and is_no_assoc:
                # Try to find Blender on PATH first
                blender_exe = shutil.which("blender.exe") or shutil.which("blender")
                if not blender_exe and get_best_guess_of_blender_path is not None:
                    try:
                        guess = get_best_guess_of_blender_path()
                        if guess and Path(guess).exists():
                            blender_exe = guess
                    except Exception:
                        pass

                if blender_exe:
                    subprocess.Popen([blender_exe, str(filename)])
                    return

            # Re-raise original error if we couldn't handle it
            raise
    else:
        opener = "open" if sys.platform == "darwin" else "xdg-open"
        subprocess.call([opener, filename])
