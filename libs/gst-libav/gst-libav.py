# SPDX-FileCopyrightText: 2026 Linus Jahn <lnj@kaidan.im>
#
# SPDX-License-Identifier: CC0-1.0

import info
import utils
from CraftCore import CraftCore
from Package.MesonPackageBase import MesonPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        self.description = "GStreamer plugin for the FFmpeg libraries"
        self.webpage = "https://gstreamer.freedesktop.org/"
        for ver in ["1.28.10"]:
            self.targets[ver] = f"https://gstreamer.freedesktop.org/src/gst-libav/gst-libav-{ver}.tar.xz"
            self.targetInstSrc[ver] = f"gst-libav-{ver}"
        self.targetDigests["1.28.10"] = (["0a1988dff6fee52a238544187c58a843091d054b2c93bcb559cb505153930153"], CraftHash.HashAlgorithm.SHA256)
        self.defaultTarget = "1.28.10"

    def setDependencies(self):
        self.buildDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/gstreamer"] = None
        self.runtimeDependencies["libs/gst-plugins-base"] = None
        self.runtimeDependencies["libs/ffmpeg"] = None


class Package(MesonPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.args += [
            "-Ddoc=disabled",
            "-Dtests=disabled",
        ]
        self.subinfo.options.configure.ldflags += " -lintl"

    def postInstall(self):
        if not super().postInstall():
            return False
        if CraftCore.compiler.platform.isMacOS:
            # Move the plugins to plugins/gstreamer like libs/gstreamer does, so codesign accepts them in the app bundle.
            # Only move the plugins, lib/gstreamer-1.0/include contains headers of the GStreamer libraries.
            plugins = self.imageDir() / "lib/gstreamer-1.0"
            if plugins.is_dir():
                if not utils.createDir(self.imageDir() / "plugins/gstreamer"):
                    return False
                for plugin in plugins.glob("*.dylib"):
                    if not utils.moveFile(plugin, self.imageDir() / "plugins/gstreamer" / plugin.name):
                        return False
        return True
