"""Adraxz.exe is only this launcher. Adraxz's own code sits next to it in
_internal/adraxz_core.py (a copy of app.py), so an update replaces that small
file instead of the whole exe."""
import importlib.util
import os
import sys

if sys.argv[0] == "\0":  # never true: tells PyInstaller what Adraxz's code needs.
    # Listed by hand (not "import app") so the exe doesn't change when app.py does.
    # build.py stops if app.py imports something missing here. A new entry means a new exe.
    import base64, ctypes.wintypes, datetime, faulthandler, hashlib, http.server, json, pathlib  # noqa
    import queue, random, re, shutil, socket, struct, subprocess, tempfile, threading, time  # noqa
    import urllib.parse, urllib.request, uuid, webbrowser, zipfile  # noqa
    import clr, webview, webview.platforms.winforms  # noqa

base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("adraxz_core", os.path.join(base, "adraxz_core.py"))
core = importlib.util.module_from_spec(spec)
sys.modules["adraxz_core"] = core
spec.loader.exec_module(core)
core.main()
