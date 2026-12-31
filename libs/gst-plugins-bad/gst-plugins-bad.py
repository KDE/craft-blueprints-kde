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
        self.description = "GStreamer bad plugins"
        self.webpage = "https://gstreamer.freedesktop.org/"
        for ver in ["1.28.10"]:
            self.targets[ver] = f"https://gstreamer.freedesktop.org/src/gst-plugins-bad/gst-plugins-bad-{ver}.tar.xz"
            self.targetInstSrc[ver] = f"gst-plugins-bad-{ver}"
        self.targetDigests["1.28.10"] = (["d1f977b31a955f2e4056bf76e4140aedb6514dd4ac6cf827677053b6778b37ae"], CraftHash.HashAlgorithm.SHA256)
        self.patchLevel["1.28.10"] = 1
        self.defaultTarget = "1.28.10"

    def setDependencies(self):
        self.buildDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/gstreamer"] = None
        self.runtimeDependencies["libs/gst-plugins-base"] = None
        self.runtimeDependencies["libs/libsrtp"] = None
        self.runtimeDependencies["libs/openssl"] = None
        if CraftCore.compiler.platform.isWindows:
            # needed by qml6d3d11sink
            self.runtimeDependencies["libs/qt/qtbase"] = None
            self.runtimeDependencies["libs/qt/qtdeclarative"] = None
        elif CraftCore.compiler.platform.isLinux:
            self.runtimeDependencies["libs/libva"] = None


class Package(MesonPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Only build what is needed, so that no undeclared dependencies are picked up.
        self.subinfo.options.configure.args += [
            "-Dauto_features=disabled",
            "-Dexamples=disabled",
            "-Dtests=disabled",
            "-Ddtls=enabled",
            "-Dgl=enabled",
            "-Dsrtp=enabled",
            # needed in front of hardware decoders
            "-Dvideoparsers=enabled",
        ]
        if CraftCore.compiler.platform.isMacOS:
            self.subinfo.options.configure.args += ["-Dapplemedia=enabled"]
        elif CraftCore.compiler.platform.isWindows:
            self.subinfo.options.configure.args += [
                # The libraries of the GPU drivers (AMD, NVIDIA and Intel) are loaded at runtime.
                "-Damfcodec=enabled",
                "-Dd3d11=enabled",
                "-Dmediafoundation=enabled",
                "-Dnvcodec=enabled",
                "-Dqt-method=qmake",
                "-Dqsv=enabled",
                "-Dqt6d3d11=enabled",
                "-Dwasapi2=enabled",
            ]
        elif CraftCore.compiler.platform.isLinux:
            # The libraries of the NVIDIA driver are loaded at runtime.
            self.subinfo.options.configure.args += [
                "-Dnvcodec=enabled",
                "-Dva=enabled",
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
