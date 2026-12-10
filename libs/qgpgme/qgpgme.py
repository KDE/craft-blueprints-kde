import info
from CraftCore import CraftCore
from Package.CMakePackageBase import CMakePackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def registerOptions(self):
        if CraftCore.compiler.compiler.isMSVC:
            self.options.dynamic.setDefault("buildTests", False)

    def setTargets(self):
        self.webpage = "https://gnupg.org/software/gpgme/"
        self.releaseManagerId = 378538
        for ver in ["2.2.0"]:
            self.targets[ver] = f"https://gnupg.org/ftp/gcrypt/qgpgme/qgpgme-{ver}.tar.xz"
            self.targetInstSrc[ver] = f"qgpgme-{ver}"

        self.targetDigests["2.2.0"] = (["3c6290ff5bfeab981bb48b2951703761f1dbea640cb637beb3560d5fefb0e0b3"], CraftHash.HashAlgorithm.SHA256)
        if CraftCore.compiler.compiler.isMSVC:
            self.patchToApply["2.2.0"] = [
                ("msvc.patch", 1),
                ("0001-Workaround-compile-errors-with-MSVC-2026.patch", 1),
            ]

        self.defaultTarget = "2.2.0"

    def setDependencies(self):
        self.runtimeDependencies["libs/assuan2"] = None
        self.runtimeDependencies["libs/gpg-error"] = None
        self.runtimeDependencies["libs/gpgme"] = None
        self.runtimeDependencies["libs/gpgmepp"] = None
        self.runtimeDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/gnupg"] = None
        self.runtimeDependencies["libs/qt/qtbase"] = None


class Package(CMakePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.args += ["-DBUILD_WITH_QT5=OFF"]
