# SPDX-FileCopyrightText: 2026 Melvin Keskin <melvo@olomono.de>
#
# SPDX-License-Identifier: CC0-1.0

import info
import utils
from CraftCore import CraftCore
from Package.MesonPackageBase import MesonPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        self.svnTargets["master"] = "https://gitlab.freedesktop.org/gstreamer/gstreamer.git"
        for ver in ["1.28.10"]:
            self.targets[ver] = f"https://gstreamer.freedesktop.org/src/gstreamer/gstreamer-{ver}.tar.xz"
            self.targetInstSrc[ver] = f"gstreamer-{ver}"
        self.targetDigests["1.28.10"] = (["041320e1889a998af84084546dbc4028d977727c4b9e247e67b6716dc0e597f8"], CraftHash.HashAlgorithm.SHA256)
        self.defaultTarget = "1.28.10"

    def setDependencies(self):
        self.buildDependencies["virtual/base"] = None
        self.buildDependencies["dev-utils/flexbison"] = None
        self.runtimeDependencies["libs/glib"] = None


class Package(MesonPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.args += [
            "-Dexamples=disabled",
            f"-Dtests={self.subinfo.options.dynamic.buildTests.asEnabledDisabled}",
        ]
        self.subinfo.options.configure.ldflags += " -lintl"

    def postInstall(self):
        if not super().postInstall():
            return False
        if CraftCore.compiler.platform.isMacOS:
            # GStreamer installs its plugins to lib/gstreamer-1.0. When the app is bundled,
            # craft moves the whole lib/ directory into the .app's Contents/Frameworks, and
            # codesign rejects the plugin directory ("bundle format unrecognized, invalid,
            # or unsuitable"), because a directory whose name contains a dot is treated as a
            # bundle. Move the plugins to plugins/gstreamer, so they end up in
            # Contents/PlugIns/gstreamer, next to Qt's dot-free plugin directories.
            # Consumers must point GST_PLUGIN_SYSTEM_PATH at that directory at runtime.
            plugins = self.imageDir() / "lib/gstreamer-1.0"
            if plugins.is_dir():
                if not utils.mergeTree(plugins, self.imageDir() / "plugins/gstreamer"):
                    return False
        return True
