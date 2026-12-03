import info
from CraftCore import CraftCore
from Package.MesonPackageBase import MesonPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        for ver in ["1.0.10", "1.0.18"]:
            self.targets[ver] = f"https://github.com/fribidi/fribidi/archive/v{ver}.tar.gz"
            self.targetInstSrc[ver] = "fribidi-" + ver
        self.targetDigests["1.0.10"] = (["3ebb19c4184ed6dc324d2e291d7465bc6108a20be019f053f33228e07e879c4f"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["1.0.18"] = (["01f15887e32a9d84503121e2da031f166ac07ca8e0c350aef2dbbeaad0f75b1d"], CraftHash.HashAlgorithm.SHA256)
        self.patchLevel["1.0.10"] = 1
        self.description = "Unicode Bidirectional Algorithm"
        self.defaultTarget = "1.0.18"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None
        self.buildDependencies["python-modules/meson"] = None


class Package(MesonPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.args += ["-Ddocs=false"]
        if CraftCore.compiler.platform.isAndroid:
            self.subinfo.options.configure.args += ["-Ddefault_library=static"]
