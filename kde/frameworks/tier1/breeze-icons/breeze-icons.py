# SPDX-License-Identifier: BSD-2-Clause
# SPDX-FileCopyrightText: 2023 Julius Künzel <julius.kuenzel@kde.org>
# SPDX-FileCopyrightText: 2016 Kevin Funke <kfunk@kde.org>
# SPDX-FileCopyrightText: 2015 Hannah von Reth <vonreth@kde.org>

import info
from Blueprints.CraftPackageObject import CraftPackageObject
from Blueprints.CraftVersion import CraftVersion
from CraftCore import CraftCore


class subinfo(info.infoclass):
    def setTargets(self):
        self.versionInfo.setDefaultValues()
        self.patchToApply["6.29.0"] = [("breeze-icons-6.23.0-symlink-fix.diff", 1)]
        self.patchLevel["6.29.0"] = 1
        self.patchToApply["6.30.0"] = [("breeze-icons-6.23.0-symlink-fix.diff", 1)]
        self.patchLevel["6.30.0"] = 1
        self.patchToApply["6.31.0"] = [("breeze-icons-6.23.0-symlink-fix.diff", 1)]
        self.patchLevel["6.31.0"] = 1
        self.patchToApply["6.32.0"] = [("breeze-icons-6.23.0-symlink-fix.diff", 1)]
        self.patchLevel["6.32.0"] = 1
        self.patchToApply["6.33.0"] = [("breeze-icons-6.23.0-symlink-fix.diff", 1)]
        self.patchLevel["6.33.0"] = 1

        self.description = "Breeze icon theme."

    def registerOptions(self):
        self.parent.package.categoryInfo.platforms = ~CraftCore.compiler.Platforms.Android

    def setDependencies(self):
        self.buildDependencies["virtual/base"] = None
        self.buildDependencies["kde/frameworks/extra-cmake-modules"] = None
        self.buildDependencies["python-modules/lxml"] = None
        self.runtimeDependencies["libs/qt/qtbase"] = None


class Package(CraftPackageObject.get("kde/frameworks").pattern):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.args += [
            f"-DPython_ROOT_DIR={(CraftCore.standardDirs.craftRoot() / 'bin').as_posix()}",
            "-DSKIP_INSTALL_ICONS=ON",
            "-DICONS_LIBRARY=ON",
        ]
        if CraftCore.compiler.isCrossCompiling:
            self.subinfo.options.configure.args += [f"-DKF6_HOST_TOOLING={(CraftCore.standardDirs.craftHostRoot() / 'bin').as_posix()}"]
        else:
            self.subinfo.options.configure.args += ["-DINSTALL_HOST_TOOLS=ON"]
        self.subinfo.options.unpack.keepSymlinksOnWindows = CraftVersion(self.buildTarget) > "6.2.99"
