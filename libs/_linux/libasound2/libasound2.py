import info
from Package.AutoToolsPackageBase import AutoToolsPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        for ver in ["1.2.16.1"]:
            self.targets[ver] = f"http://www.alsa-project.org/files/pub/lib/alsa-lib-{ver}.tar.bz2"
            self.targetInstSrc[ver] = f"alsa-lib-{ver}"
        self.targetDigests["1.2.16.1"] = (["f740db7f488255944ffd4428416ee3390a96742856916433df468c281436480e"], CraftHash.HashAlgorithm.SHA256)
        self.defaultTarget = "1.2.16.1"
        self.description = "Advanced Linux Sound Architecture (ALSA)"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None


class Package(AutoToolsPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
