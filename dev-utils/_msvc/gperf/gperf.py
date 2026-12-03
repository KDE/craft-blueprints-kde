# SPDX-License-Identifier: BSD-2-Clause
# SPDX-FileCopyrightText: 2026 Hannah von Reth <vonreth@kde.org>

import info
import utils
from CraftStandardDirs import CraftStandardDirs
from Package.MsysPackageBase import MsysPackageBase
from Package.PackageBase import PackageBase


class subinfo(info.infoclass):
    def setTargets(self):
        self.targets["latest"] = ""
        self.defaultTarget = "latest"

    def setDependencies(self):
        self.buildDependencies["virtual/base"] = None


class Package(MsysPackageBase):
    def install(self):
        if not super().install():
            return False
        return utils.createShim(
            self.imageDir() / "dev-utils/bin/gperf.exe",
            CraftStandardDirs.msysDir() / "usr/bin/gperf.exe",
            useAbsolutePath=True,
        )

    def qmerge(self, dbOnly=False):
        return PackageBase.qmerge(self, dbOnly=dbOnly)
