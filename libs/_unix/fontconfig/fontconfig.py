# -*- coding: utf-8 -*-
import info
from CraftCore import CraftCore
from Package.AutoToolsPackageBase import AutoToolsPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        for ver in ["2.18.3"]:
            self.targets[ver] = f"https://gitlab.freedesktop.org/fontconfig/fontconfig/-/archive/{ver}/fontconfig-{ver}.tar.gz"
            self.targetInstSrc[ver] = f"fontconfig-{ver}"
        self.targetDigests["2.18.3"] = (["9ae01e1d53acdef56010c5451cd34aa41d325b2faccd8606448d8fa01b2496b3"], CraftHash.HashAlgorithm.SHA256)

        self.description = "Fontconfig is a library for configuring and customizing font access. "
        self.webpage = "https://www.freedesktop.org/wiki/Software/fontconfig/"
        self.defaultTarget = "2.18.3"

    def setDependencies(self):
        self.buildDependencies["dev-utils/gperf"] = None
        self.runtimeDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/freetype"] = None
        self.runtimeDependencies["libs/gettext"] = None
        self.runtimeDependencies["libs/expat"] = None
        self.runtimeDependencies["libs/uuid"] = None


class Package(AutoToolsPackageBase):
    def __init__(self, **args):
        super().__init__(**args)
        if CraftCore.compiler.platform.isLinux and CraftCore.compiler.isCrossCompiling:
            self.subinfo.options.configure.args += ["ac_cv_va_copy=C99", "fc_cv_c99_vsnprintf=yes"]
