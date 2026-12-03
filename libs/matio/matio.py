# SPDX-License-Identifier: BSD-2-Clause
# SPDX-FileCopyrightText: 2022 Stefan Gerlach <stefan.gerlach@uni.kn>

import info
from CraftCore import CraftCore
from CraftStandardDirs import CraftStandardDirs
from Package.CMakePackageBase import CMakePackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        self.svnTargets["master"] = "[git]https://github.com/tbeu/matio.git"
        for ver in ["1.5.21", "1.6.0"]:
            self.targets[ver] = f"https://github.com/tbeu/matio/releases/download/v{ver}/matio-{ver}.tar.gz"
            self.targetInstSrc[ver] = f"matio-{ver}"
        self.targetDigests["1.5.21"] = (["21809177e55839e7c94dada744ee55c1dea7d757ddaab89605776d50122fb065"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["1.6.0"] = (["1481dc74e01d249e90f064333f969369fe3dd11d6cc6963e8635c581aa5d7711"], CraftHash.HashAlgorithm.SHA256)
        self.description = "A library for reading and writing binary MATLAB MAT files"

        for ver in ["1.5.21"]:
            if CraftCore.compiler.platform.isMacOS:
                self.patchToApply[ver] = [("matio-macOS-linker.diff", 1)]
        self.patchToApply["1.6.0"] = [("matio-1.6.0-missing-cmake-file.diff", 1)]

        self.defaultTarget = "1.6.0"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/hdf5"] = None


class Package(CMakePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        hdf5dir = CraftStandardDirs.craftRoot() / "cmake/hdf5"
        self.subinfo.options.configure.args = [f"-DHDF5_DIR={hdf5dir}"]

    def createPackage(self):
        return super().createPackage()
