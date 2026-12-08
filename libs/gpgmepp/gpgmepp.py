import info
from CraftCore import CraftCore
from Package.CMakePackageBase import CMakePackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        self.webpage = "https://gnupg.org/software/gpgme/"
        self.releaseManagerId = 378536
        for ver in ["2.2.0"]:
            self.targets[ver] = f"https://gnupg.org/ftp/gcrypt/gpgmepp/gpgmepp-{ver}.tar.xz"
            self.targetInstSrc[ver] = f"gpgmepp-{ver}"

        self.targetDigests["2.2.0"] = (["6651c5f7f801543d5b676719df9fec8053b0a6f5aba40b98ca0d2bee11136f30"], CraftHash.HashAlgorithm.SHA256)
        if CraftCore.compiler.compiler.isMSVC:
            self.patchToApply["2.2.0"] = [
                ("msvc.patch", 1),
            ]

        self.defaultTarget = "2.2.0"

    def setDependencies(self):
        self.runtimeDependencies["libs/assuan2"] = None
        self.runtimeDependencies["libs/gpg-error"] = None
        self.runtimeDependencies["libs/gpgme"] = None
        self.runtimeDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/gnupg"] = None


class Package(CMakePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
