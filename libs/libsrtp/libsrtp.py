# SPDX-FileCopyrightText: 2026 Linus Jahn <lnj@kaidan.im>
#
# SPDX-License-Identifier: CC0-1.0

import info
from Package.MesonPackageBase import MesonPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        self.description = "Secure Real-time Transport Protocol (SRTP) library"
        self.webpage = "https://github.com/cisco/libsrtp"
        for ver in ["2.8.3"]:
            self.targets[ver] = f"https://github.com/cisco/libsrtp/archive/v{ver}.tar.gz"
            self.archiveNames[ver] = f"libsrtp-{ver}.tar.gz"
            self.targetInstSrc[ver] = f"libsrtp-{ver}"
        self.targetDigests["2.8.3"] = (["dd658603493bfca0c66acee174c9655083a267f56f69d92a9d931300eb21b059"], CraftHash.HashAlgorithm.SHA256)
        self.defaultTarget = "2.8.3"

    def setDependencies(self):
        self.buildDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/openssl"] = None


class Package(MesonPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.args += [
            "-Dcrypto-library=openssl",
            "-Dtests=disabled",
            "-Ddoc=disabled",
        ]
