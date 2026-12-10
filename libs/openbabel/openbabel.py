import info
from Package.CMakePackageBase import CMakePackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        self.targets["3.2.1"] = "https://github.com/openbabel/openbabel/archive/refs/tags/openbabel-3-2-1.tar.gz"
        self.targetInstSrc["3.2.1"] = "openbabel-openbabel-3-2-1"
        self.targetDigests["3.2.1"] = (["e140c25480fe1678d00b9a52462368fa4e7805fba67b12ee496784437f3e239e"], CraftHash.HashAlgorithm.SHA256)
        self.patchToApply["3.2.1"] = [("openbabel-3.2.1-mingw-inchi.diff", 1)]

        self.description = "library to convert the various file formats used in chemical software"
        self.defaultTarget = "3.2.1"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None
        self.buildDependencies["libs/boost"] = None
        self.buildDependencies["libs/eigen3"] = None
        self.runtimeDependencies["libs/zlib"] = None
        self.runtimeDependencies["libs/libxml2"] = None


class Package(CMakePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
