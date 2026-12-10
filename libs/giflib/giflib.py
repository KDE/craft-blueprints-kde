import info
from Package.CMakePackageBase import CMakePackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        for ver in ["6.1.3"]:
            self.targets[ver] = f"https://downloads.sourceforge.net/sourceforge/giflib/giflib-{ver}.tar.gz"
            self.targetInstSrc[ver] = "giflib-" + ver
        self.targetDigests["6.1.3"] = (["b65b66b99f0424b93525f987386f22fc5efb9da2bfc92ad4a532249aaffbab0e"], CraftHash.HashAlgorithm.SHA256)
        self.patchToApply["6.1.3"] = [("giflib-6.1.3-20261203.diff", 1)]

        self.description = "GIF file manipulation library (utilities and docs)"
        self.defaultTarget = "6.1.3"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/zlib"] = None


class Package(CMakePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.args += ["-DBUILD_utils=OFF", f"-DGIFLIB_EXPORTS={self.blueprintDir()}/exports.def"]
