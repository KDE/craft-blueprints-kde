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
        self.description = "GStreamer base plugins"
        self.webpage = "https://gstreamer.freedesktop.org/"
        for ver in ["1.28.10"]:
            self.targets[ver] = f"https://gstreamer.freedesktop.org/src/gst-plugins-base/gst-plugins-base-{ver}.tar.xz"
            self.targetInstSrc[ver] = f"gst-plugins-base-{ver}"
        self.targetDigests["1.28.10"] = (["b8794b37bf24ab961444a32e4584d80718ef46f6172b5894a1cff472703520ab"], CraftHash.HashAlgorithm.SHA256)
        self.defaultTarget = "1.28.10"

    def setDependencies(self):
        self.buildDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/gstreamer"] = None
        self.runtimeDependencies["libs/glib"] = None
        self.runtimeDependencies["libs/libopus"] = None
        if CraftCore.compiler.platform.isLinux:
            # needed for the Wayland support of the OpenGL library
            self.buildDependencies["libs/wayland-protocols"] = None


class Package(MesonPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Only build what is needed, so that no undeclared dependencies are picked up.
        self.subinfo.options.configure.args += [
            "-Dauto_features=disabled",
            "-Dexamples=disabled",
            "-Dtests=disabled",
            "-Dtools=disabled",
            "-Dapp=enabled",
            "-Daudioconvert=enabled",
            "-Daudioresample=enabled",
            "-Daudiotestsrc=enabled",
            "-Dgl=enabled",
            "-Dopus=enabled",
            "-Dplayback=enabled",
            "-Dtypefind=enabled",
            "-Dvideoconvertscale=enabled",
            "-Dvideotestsrc=enabled",
            "-Dvolume=enabled",
        ]
        if CraftCore.compiler.platform.isLinux:
            self.subinfo.options.configure.args += ["-Dx11=enabled"]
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
