# -*- coding: utf-8 -*-
import info
from CraftCore import CraftCore
from Package.AutoToolsPackageBase import AutoToolsPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def registerOptions(self):
        # We need this as a host tool. Craft at this point isn't set up to produce both
        # host and target binaries, so on Android we have host tools in the docker image.
        self.parent.package.categoryInfo.platforms &= ~CraftCore.compiler.Platforms.Android

    def setDependencies(self):
        self.buildDependencies["dev-utils/msys"] = None
        self.buildDependencies["dev-utils/texinfo"] = None
        self.runtimeDependencies["virtual/base"] = None
        self.runtimeDependencies["dev-utils/m4"] = None
        self.buildDependencies["dev-utils/sed"] = None
        self.buildDependencies["dev-utils/help2man"] = None
        self.buildDependencies["libs/gettext"] = None

    def setTargets(self):
        self.description = "Bison is a general-purpose parser generator that converts an annotated context-free grammar into a deterministic LR or generalized LR (GLR) parser employing LALR(1) parser tables"
        self.webpage = "https://www.gnu.org/software/bison/"
        self.releaseManagerId = 193
        self.svnTargets["master"] = "git://git.savannah.gnu.org/bison.git"
        for ver in ["3.0.4", "3.3.2", "3.7.6", "3.8.2"]:
            self.targets[ver] = f"https://ftp.gnu.org/gnu/bison/bison-{ver}.tar.xz"
            self.targetInstSrc[ver] = f"bison-{ver}"
        self.patchToApply["3.0.4"] = [("vasnprintf-macos.diff", 1), ("bison-3.0.4-20180904.diff", 1)]
        self.patchToApply["3.3.2"] = [("bison-3.0.4-20180904.diff", 1)]
        self.patchToApply["3.8.2"] = [("bison-3.8.2-20261203.diff", 1)]
        self.targetDigests["3.0.4"] = (["a72428c7917bdf9fa93cb8181c971b6e22834125848cf1d03ce10b1bb0716fe1"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["3.3.2"] = (["039ee45b61d95e5003e7e8376f9080001b4066ff357bde271b7faace53b9d804"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["3.7.6"] = (["67d68ce1e22192050525643fc0a7a22297576682bef6a5c51446903f5aeef3cf"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["3.8.2"] = (["9bba0214ccf7f1079c5d59210045227bcf619519840ebfa80cd3849cff5a5bf2"], CraftHash.HashAlgorithm.SHA256)

        self.defaultTarget = "3.8.2"


class Package(AutoToolsPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def postInstall(self):
        hardCoded = [(self.installDir() / x) for x in ["bin/yacc"]]
        return self.patchInstallPrefix(hardCoded, self.subinfo.buildPrefix, CraftCore.standardDirs.craftRoot())
