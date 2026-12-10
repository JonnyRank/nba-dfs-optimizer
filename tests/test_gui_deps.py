"""The GUI's dependencies are complete: Gooey's GUI modules import in this environment.

Gooey 1.0.8.1 imports `six` without declaring it; when `six` went missing, the
pythonw shortcut died silently on launch. Skipped where the GUI isn't installed
(Linux CI and cloud sessions: the `gui` group is Windows-only).
"""

import pytest


def test_gooey_gui_modules_import():
    pytest.importorskip("wx")
    pytest.importorskip("gooey")
    import gooey.gui.application  # noqa: F401  (pulls in six, PIL, psutil, pygtrie)
