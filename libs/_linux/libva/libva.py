import info
from Package.MesonPackageBase import MesonPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        for ver in ["2.18.0", "2.20.0", "2.22.0"]:
            self.targets[ver] = f"https://github.com/intel/libva/archive/refs/tags/{ver}.tar.gz"
            self.targetInstSrc[ver] = "libva-" + ver
        self.targetDigests["2.18.0"] = (["9d666c70c12dfefcdd27ae7dea771557f75e24961d0ed4cb050d96fb6136f438"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["2.20.0"] = (["117f8d658a5fc9ea406ca80a3eb4ae1d70b15a54807c9ed77199c812bed73b60"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["2.22.0"] = (["467c418c2640a178c6baad5be2e00d569842123763b80507721ab87eb7af8735"], CraftHash.HashAlgorithm.SHA256)
        self.description = "an implementation for VA-API (Video Acceleration API)"
        self.patchLevel["2.22.0"] = 1
        self.defaultTarget = "2.22.0"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None
        self.buildDependencies["python-modules/meson"] = None


class Package(MesonPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # The drivers are part of the system, use the paths of the common distributions (Debian, Fedora and Arch).
        self.subinfo.options.configure.args += ["-Ddriverdir=/usr/lib/x86_64-linux-gnu/dri:/usr/lib64/dri:/usr/lib/dri"]
