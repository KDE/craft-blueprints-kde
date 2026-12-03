import info
from Package.CMakePackageBase import CMakePackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        for ver in ["3.3.0"]:
            self.targets[ver] = f"https://archive.apache.org/dist/xerces/c/3/sources/xerces-c-{ver}.tar.gz"
            self.targetInstSrc[ver] = f"xerces-c-{ver}"
        self.targetDigests["3.3.0"] = (["9555f1d06f82987fbb4658862705515740414fd34b4db6ad2ed76a2dc08d3bde"], CraftHash.HashAlgorithm.SHA256)
        self.patchToApply["3.3.0"] = [("xerces-c-3.3.0-cxx17.diff", 1)]

        self.description = "A Validating XML Parser"
        self.defaultTarget = "3.3.0"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/icu"] = None


class Package(CMakePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.args += ["-Dnetwork=OFF", "-Dtranscoder=icu"]
