# SPDX-License-Identifier: BSD-2-Clause
# SPDX-FileCopyrightText: 2026 Hannah von Reth <vonreth@kde.org>
import info
from Package.AutoToolsPackageBase import AutoToolsPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        for ver in ["2.42.4"]:
            self.targets[ver] = f"https://www.kernel.org/pub/linux/utils/util-linux/v{ver[:4]}/util-linux-{ver}.tar.xz"
            self.targetInstSrc[ver] = f"util-linux-{ver}"
        self.targetDigests["2.42.4"] = (["fbd62a100ab7bb8746ba0661255c3c48185b1e9021507c624da01fbc696330ec"], CraftHash.HashAlgorithm.SHA256)
        self.defaultTarget = "2.42.4"

    def setDependencies(self):
        self.buildDependencies["virtual/base"] = None


class Package(AutoToolsPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.autoreconf = False
        self.subinfo.options.configure.args += [
            "--disable-all-programs",
            "--disable-bash-completion",
            "--disable-asciidoc",
            "--disable-poman",
            "--without-systemd",
            "--without-python",
            "--enable-libblkid",
            "--enable-libmount",
            "--disable-pylibmount",
        ]
