# CIVICSHIELD — Smart Civic Complaint Management System

Offline-first desktop MVP built with **Python 3.15.x + C**, Tkinter and SQLite.

## Supported Python version

- **Target runtime: Python 3.15.x (64-bit on Windows).**
- The project uses Python standard-library modules only; no `pip install` step is required.
- Tkinter must be included in the Python installation. Use the standard Windows installer that includes Tcl/Tk.
- The optional C engine is compiled separately with a 64-bit MinGW-w64 GCC toolchain.

The current Python release listed by python.org when this package was prepared is Python 3.15.3. The project code is targeted at the Python 3.15 series. Run the environment check and unit tests on the actual target computer before the hackathon; this package was not executed inside a Python 3.15 interpreter during preparation.

## Features
- Submit civic complaints with title, description, category, area and optional contact.
- Rule-based category suggestions (Road, Garbage, Streetlight, Water, Drainage, Other).
- Priority score from 0–100 using category, urgency words and a simple repeat-count signal.
- Possible-duplicate warning using category, area and text similarity. A human reviews it.
- Unique reference IDs and complaint tracking.
- Admin queue with status filters and status updates.
- Dashboard counts and CSV export.
- Local SQLite storage; no cloud or external AI API.

## Windows setup (Python 3.15.x)

1. Install Python 3.15.x (64-bit) from the official [Python release page](https://www.python.org/downloads/release/python-3153/). Ensure the installation includes Tcl/Tk and select **Add Python to PATH**.
2. Open Command Prompt in the `CIVICSHIELD_MVP` folder.
3. Verify the interpreter:
   ```bat
   py -3.15 --version
   ```
4. Check Tkinter and SQLite:
   ```bat
   py -3.15 check_environment.py
   ```
5. Run the app:
   ```bat
   py -3.15 main.py
   ```
6. Run automated tests:
   ```bat
   py -3.15 -m unittest discover -s tests -v
   ```

If the `py` launcher is unavailable, use `python --version` and `python main.py` after confirming that `python` points to Python 3.15.x.

## Optional C engine

The application works without the compiled DLL because a Python fallback is included. To enable the C engine:

1. Install a **64-bit MinGW-w64 GCC** toolchain and ensure `gcc` is on PATH.
2. Run `build_c.bat` from the project folder.
3. Confirm `c_engine\civic_engine.dll` was created, then restart the app.

The C module is a standalone shared library loaded through Python's `ctypes`; it does not use the Python C API. Compile it for the same architecture as the Python interpreter (normally x86-64/64-bit on Windows).

## Demo scenario
1. Submit: title `Streetlight not working near Community Park`; description `Streetlight is not working and the road is dark`; area `Demo Area`.
2. Save the displayed reference ID.
3. Submit a similar complaint in the same area to demonstrate the possible-duplicate warning.
4. Open Admin Dashboard, select a row and change its status to `Under Review`.
5. Open Overview to show the updated totals.
6. Use Export CSV to create a report.

## Three-person team split
- Member 1: Tkinter screens, form validation and user experience.
- Member 2: C scoring/similarity functions and ctypes integration.
- Member 3: SQLite database, admin dashboard, testing and presentation.

## Important limitations
- This is a student prototype, not an official municipal service.
- It does not send reports to authorities or verify locations/GPS.
- Category suggestions and similarity flags are heuristic; they can be wrong.
- Priority scores are decision-support hints, not emergency assessments.
- Use fictional sample data in public demos. Contact is optional and stored locally.
- The admin screen is not protected by production-grade authentication.

## Project structure
```
CIVICSHIELD_MVP/
  main.py
  check_environment.py
  pyproject.toml
  build_c.bat
  database/
    __init__.py
    db.py
  core/
    __init__.py
    classifier.py
    engine.py
  c_engine/
    civic_engine.c
    civic_engine.h
  data/                 # database is created automatically
  tests/
    test_core.py
  README.md
```

## Companion files
The submission ZIP also contains the technical report PDF, editable hackathon presentation and demo/testing guide. Their project architecture remains Python + C + SQLite; this README is the authoritative setup guide for Python 3.15.x.
