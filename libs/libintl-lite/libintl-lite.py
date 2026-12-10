# SPDX-License-Identifier: BSD-2-Clause
# SPDX-FileCopyrightText: 2021 Volker Krause <vkrause@kde.org>

import info
from CraftCore import CraftCore
from Package.CMakePackageBase import CMakePackageBase


class subinfo(info.infoclass):
    def registerOptions(self):
        # On other platforms we use gettext instead
        self.parent.package.categoryInfo.platforms = CraftCore.compiler.Platforms.Android

    def setTargets(self):
        self.description = "libintl lite - gettext replacement for Android"

        self.svnTargets["edbb306"] = "https://github.com/j-jorge/libintl-lite.git||edbb3064b2ee7ed42ffc5a4b9e0b8c3616d54cbf"
        self.svnTargets["master"] = "https://github.com/j-jorge/libintl-lite.git"

        self.defaultTarget = "edbb306"

    def setDependencies(self):
        self.buildDependencies["virtual/base"] = None


class Package(CMakePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
