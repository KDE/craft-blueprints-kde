# SPDX-FileCopyrightText: 2021 Tobias Fella <fella@posteo.de>
# SPDX-License-Identifier: BSD-2-Clause

import info
from CraftCore import CraftCore
from Package.AutoToolsPackageBase import AutoToolsPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        self.svnTargets["master"] = "https://github.com/jedisct1/libsodium"
        for ver in ["1.0.22"]:
            self.targets[ver] = f"https://github.com/jedisct1/libsodium/releases/download/{ver}-RELEASE/libsodium-{ver}.tar.gz"
            self.targetInstSrc[ver] = f"libsodium-{ver}"
        self.targetDigests["1.0.22"] = (["adbdd8f16149e81ac6078a03aca6fc03b592b89ef7b5ed83841c086191be3349"], CraftHash.HashAlgorithm.SHA256)

        self.defaultTarget = "1.0.22"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None


class Package(AutoToolsPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.autoreconf = False
        if CraftCore.compiler.compiler.isMSVC:
            self.subinfo.options.configure.cflags += " -FS"
            self.subinfo.options.configure.args += ["ac_cv_func_getpid=no"]
