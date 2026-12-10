import os
import shutil

import info
from CraftCore import CraftCore
from Package.CMakePackageBase import CMakePackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def registerOptions(self):
        self.options.dynamic.setDefault("buildTests", False)

    def setTargets(self):
        self.svnTargets["master"] = "https://github.com/commonmark/cmark"

        # use latest stable version
        self.defaultTarget = "0.31.2"
        self.targets[self.defaultTarget] = "https://github.com/commonmark/cmark/archive/%s.tar.gz" % self.defaultTarget
        self.archiveNames[self.defaultTarget] = "cmark-%s.tar.gz" % self.defaultTarget
        self.targetInstSrc[self.defaultTarget] = "cmark-%s" % self.defaultTarget

        # fix clash of bin artifacts and lib artifacts
        self.patchToApply[self.defaultTarget] = ("cmark-no-exe.diff", 1)

        self.targetDigests["0.31.2"] = (["f9bc5ca38bcb0b727f0056100fac4d743e768872e3bacec7746de28f5700d697"], CraftHash.HashAlgorithm.SHA256)
        self.description = "CommonMark parsing and rendering library and program in C"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None


class Package(CMakePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def postInstall(self):
        # remove API docs here as there is no build option for that
        baseDir = os.path.join(self.installDir(), os.path.relpath(CraftCore.standardDirs.locations.data, CraftCore.standardDirs.craftRoot()))
        shutil.rmtree(os.path.join(baseDir, "man"), ignore_errors=True)
        return True
