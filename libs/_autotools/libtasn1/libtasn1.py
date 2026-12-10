# -*- coding: utf-8 -*-

import info
from CraftCore import CraftCore
from Package.AutoToolsPackageBase import AutoToolsPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        for ver in ["4.13", "4.21.0"]:
            self.targets[ver] = f"https://ftp.gnu.org/gnu/libtasn1/libtasn1-{ver}.tar.gz"
            self.targetInstSrc[ver] = f"libtasn1-{ver}"
        self.targetDigests["4.13"] = (["7e528e8c317ddd156230c4e31d082cd13e7ddeb7a54824be82632209550c8cca"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["4.21.0"] = (["1d8a444a223cc5464240777346e125de51d8e6abf0b8bac742ac84609167dc87"], CraftHash.HashAlgorithm.SHA256)
        self.defaultTarget = "4.21.0"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None
        self.buildDependencies["dev-utils/msys"] = None
        self.buildDependencies["dev-utils/gtk-doc"] = None


class Package(AutoToolsPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # gtk-doc is missing
        self.subinfo.options.configure.autoreconf = not CraftCore.compiler.platform.isWindows
        self.subinfo.options.configure.args += ["--disable-doc"]
