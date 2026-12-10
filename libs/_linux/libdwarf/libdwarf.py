# -*- coding: utf-8 -*-
import info
from Package.AutoToolsPackageBase import AutoToolsPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        for ver in ["2.3.3"]:
            self.targets[ver] = f"https://www.prevanders.net/libdwarf-{ver}.tar.xz"
            self.targetInstSrc[ver] = "libdwarf-" + ver
        self.targetDigests["2.3.3"] = (["bde13d1c49be6f2467326a6e0b3919247471455d16eefc3c6be26c7d4baca36a"], CraftHash.HashAlgorithm.SHA256)
        self.description = "Libdwarf is a C library intended to simplify reading (and writing) applications using DWARF2, DWARF3, DWARF4 and DWARF5."
        self.defaultTarget = "2.3.3"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None


class Package(AutoToolsPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.autoreconf = False
        self.platform = ""
