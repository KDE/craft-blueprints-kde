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
        self.description = "GStreamer good plugins"
        self.webpage = "https://gstreamer.freedesktop.org/"
        for ver in ["1.28.10"]:
            self.targets[ver] = f"https://gstreamer.freedesktop.org/src/gst-plugins-good/gst-plugins-good-{ver}.tar.xz"
            self.targetInstSrc[ver] = f"gst-plugins-good-{ver}"
        self.targetDigests["1.28.10"] = (["1d5b4eadb355abebc73007431040802697331f50800b301369dcdbe1435ecd80"], CraftHash.HashAlgorithm.SHA256)
        self.defaultTarget = "1.28.10"

    def setDependencies(self):
        self.buildDependencies["virtual/base"] = None
        self.buildDependencies["libs/qt6/qtshadertools"] = None
        self.runtimeDependencies["libs/gstreamer"] = None
        self.runtimeDependencies["libs/gst-plugins-base"] = None
        self.runtimeDependencies["libs/libvpx"] = None
        self.runtimeDependencies["libs/qt/qtbase"] = None
        self.runtimeDependencies["libs/qt/qtdeclarative"] = None
        if CraftCore.compiler.platform.isLinux:
            self.runtimeDependencies["libs/pulseaudio"] = None
            self.runtimeDependencies["libs/qt/qtwayland"] = None


class Package(MesonPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Only build what is needed, so that no undeclared dependencies are picked up.
        self.subinfo.options.configure.args += [
            "-Dauto_features=disabled",
            "-Dexamples=disabled",
            "-Dtests=disabled",
            "-Dautodetect=enabled",
            "-Dlaw=enabled",
            "-Dqt6=enabled",
            "-Dqt-method=qmake",
            "-Drtp=enabled",
            "-Drtpmanager=enabled",
            "-Dudp=enabled",
            "-Dvpx=enabled",
        ]
        if CraftCore.compiler.platform.isMacOS:
            self.subinfo.options.configure.args += ["-Dosxaudio=enabled"]
        elif CraftCore.compiler.platform.isLinux:
            self.subinfo.options.configure.args += [
                "-Dpulse=enabled",
                "-Dqt-egl=enabled",
                "-Dqt-wayland=enabled",
                "-Dqt-x11=enabled",
                "-Dv4l2=enabled",
            ]
        elif CraftCore.compiler.platform.isWindows:
            self.subinfo.options.configure.args += ["-Ddirectsound=enabled"]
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
