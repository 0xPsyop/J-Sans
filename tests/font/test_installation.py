#!/usr/bin/env python3
"""Verify the built TTF/OTF are genuinely installable desktop font files.

On Windows this loads the font into the process font table with AddFontResourceExW
(FR_PRIVATE) and asks GDI for font data by family name, then removes it. On other
platforms, file format and metadata checks are performed and GDI-specific steps
are skipped.
"""
import ctypes
from ctypes import wintypes
from pathlib import Path

import pytest
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent.parent
BIN = ROOT / "font" / "binaries"


@pytest.mark.parametrize("filename", ["EpsteinSans-Regular.ttf", "EpsteinSans-Regular.otf", "EpsteinSans-Bold.ttf"])
def test_installable_desktop_font(filename):
    path = BIN / filename
    assert path.exists()
    f = TTFont(path)
    assert f["OS/2"].fsType == 0
    assert f["name"].getDebugName(1) == "Epstein Sans"


@pytest.mark.skipif(not hasattr(ctypes, "WinDLL"), reason="Windows GDI installation check")
def test_windows_private_install_and_gdi_load():
    gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    path = str((BIN / "EpsteinSans-Regular.ttf").resolve())

    gdi32.AddFontResourceExW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, ctypes.c_void_p]
    gdi32.AddFontResourceExW.restype = ctypes.c_int
    gdi32.RemoveFontResourceExW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, ctypes.c_void_p]
    gdi32.RemoveFontResourceExW.restype = ctypes.c_int
    gdi32.CreateFontW.argtypes = [ctypes.c_int] * 5 + [wintypes.DWORD] * 8 + [wintypes.LPCWSTR]
    gdi32.CreateFontW.restype = wintypes.HFONT
    gdi32.GetFontData.argtypes = [wintypes.HDC, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p]
    gdi32.GetFontData.restype = ctypes.c_long
    gdi32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
    gdi32.SelectObject.restype = wintypes.HGDIOBJ
    gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
    user32.GetDC.argtypes = [wintypes.HWND]
    user32.GetDC.restype = wintypes.HDC
    user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]

    FR_PRIVATE = 0x10
    added = gdi32.AddFontResourceExW(path, FR_PRIVATE, None)
    assert added == 1, "AddFontResourceExW failed"
    try:
        hdc = user32.GetDC(None)
        hfont = gdi32.CreateFontW(0, 0, 0, 0, 400, 0, 0, 0, 0, 0, 0, 0, 0, "Epstein Sans")
        assert hfont, "CreateFontW failed to match Epstein Sans"
        old = gdi32.SelectObject(hdc, hfont)
        try:
            size = gdi32.GetFontData(hdc, 0, 0, 0, None)
            assert size > 1000, f"GDI returned no font data for Epstein Sans ({size})"
        finally:
            gdi32.SelectObject(hdc, old)
            gdi32.DeleteObject(hfont)
            user32.ReleaseDC(None, hdc)
    finally:
        gdi32.RemoveFontResourceExW(path, FR_PRIVATE, None)
