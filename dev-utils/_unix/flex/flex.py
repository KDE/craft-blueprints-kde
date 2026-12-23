# -*- coding: utf-8 -*-
import info
import utils
from CraftCore import CraftCore
from Package.AutoToolsPackageBase import AutoToolsPackageBase
from Package.SourceOnlyPackageBase import SourceOnlyPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def registerOptions(self):
        self.parent.package.categoryInfo.platforms |= CraftCore.compiler.Platforms.Mobile

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None
        if not CraftCore.compiler.platform.isMobile:
            self.buildDependencies["dev-utils/msys"] = None
            self.buildDependencies["libs/gettext"] = None

    def setTargets(self):
        self.description = "Flex is a tool for generating scanners: programs which recognize lexical patterns in text."
        self.svnTargets["master"] = "https://github.com/westes/flex.git"
        for ver in ["2.6.4"]:
            self.targets[ver] = f"https://github.com/westes/flex/releases/download/v{ver}/flex-{ver}.tar.gz"
            self.targetInstSrc[ver] = f"flex-{ver}"

        self.targetDigests["2.6.4"] = (["e87aae032bf07c26f85ac0ed3250998c37621d95f8bd748b31f15b33c45ee995"], CraftHash.HashAlgorithm.SHA256)
        self.patchToApply["2.6.4"] = [
            ("0001-flex-disable-documentation.patch", 1),
            ("0002-build-AC_USE_SYSTEM_EXTENSIONS-in-configure.ac.patch", 1),
        ]  # https://git.busybox.net/buildroot/commit/?id=c128c5f3c79b31d89256ffbc5c650ba613d3d52b
        self.releaseManagerId = 819
        self.defaultTarget = "2.6.4"


class PackageAutoTools(AutoToolsPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.shelveAble = False
        # autoreconf is not enough here
        self.subinfo.options.configure.bootstrap = True
        self.subinfo.options.configure.args += ["--disable-nls"]
        if CraftCore.compiler.isCrossCompiling:
            # the malloc replacement of the build tools is not valid C23
            self.subinfo.options.configure.args += ["CFLAGS_FOR_BUILD=-g -O2 -std=gnu17"]


class PackageHeaders(SourceOnlyPackageBase):
    def install(self):
        return utils.copyFile(self.sourceDir() / "src/FlexLexer.h", self.installDir() / "include/FlexLexer.h", linkOnly=False)


if CraftCore.compiler.platform.isMobile:

    class Package(PackageHeaders):
        pass

else:

    class Package(PackageAutoTools):
        pass
