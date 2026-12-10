# SPDX-License-Identifier: BSD-2-Clause
# SPDX-FileCopyrightText: 2018 Łukasz Wojniłowicz <lukasz.wojnilowicz@gmail.com>

import info
import utils
from CraftCore import CraftCore
from Package.AutoToolsPackageBase import AutoToolsPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        self.webpage = "https://gnupg.org/software/gpgme/"
        self.releaseManagerId = 1239
        for ver in ["2.3.1"]:
            self.targets[ver] = f"https://www.gnupg.org/ftp/gcrypt/gpgme/gpgme-{ver}.tar.bz2"
            self.targetInstSrc[ver] = f"gpgme-{ver}"

        self.targetDigests["2.3.1"] = (["2bf94e0e677e5a8fc31f79dd323f91c5416b36fb851058bc1e8bce39f2642434"], CraftHash.HashAlgorithm.SHA256)

        self.defaultTarget = "2.3.1"

    def setDependencies(self):
        self.buildDependencies["dev-utils/msys"] = None
        self.runtimeDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/gpg-error"] = None
        self.runtimeDependencies["libs/assuan2"] = None
        self.runtimeDependencies["libs/gnupg"] = None


class Package(AutoToolsPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.cflags += " -Wno-incompatible-pointer-types"
        self.subinfo.options.configure.args += ["--disable-gpg-test"]

    def install(self):
        if not super().install():
            return False
        if CraftCore.compiler.platform.isWindows:
            return utils.mergeTree(self.installDir() / "libexec", self.installDir() / "bin")
        return True
