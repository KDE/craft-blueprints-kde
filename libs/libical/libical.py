import info
from CraftCore import CraftCore
from Package.CMakePackageBase import CMakePackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def registerOptions(self):
        if CraftCore.compiler.platform.isAndroid:
            self.options.dynamic.setDefault("buildStatic", True)

    def setTargets(self):
        for ver in ["2.0.0", "3.0.1", "3.0.2", "3.0.9", "3.0.20"]:
            self.targets[ver] = f"https://github.com/libical/libical/archive/v{ver}.tar.gz"
            self.targetInstSrc[ver] = f"libical-{ver}"
            self.archiveNames[ver] = f"libical-{ver}.tar.gz"

        self.patchToApply["2.0.0"] = [("001-libical-2.0.0-search-snprintf.diff", 1)]
        self.targetDigests["2.0.0"] = (["20f4a98475052e1200d2691ba50b27969e4bedc6e50bffd5e2fa81f4ac90de9a"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["3.0.1"] = (["6405964d596aac64fc82c03c4486387fd6a9c09b1f7af1ff251238e66b9e66e1"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["3.0.2"] = (["f9699be8521e1aea190a7c87802805d3388e0a3f59a9b9faedec490f596807a0"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["3.0.9"] = (["bd26d98b7fcb2eb0cd5461747bbb02024ebe38e293ca53a7dfdcb2505265a728"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["3.0.20"] = (["e73de92f5a6ce84c1b00306446b290a2b08cdf0a80988eca0a2c9d5c3510b4c2"], CraftHash.HashAlgorithm.SHA256)
        self.patchToApply["3.0.20"] = [("libical-3.0.20-CVE-2026-88383.patch", 1), ("libical-3.0.20-CVE-2026-111269.patch", 1)]
        self.patchLevel["3.0.20"] = 1

        self.description = "Reference implementation of the icalendar data type and serialization format"
        self.webpage = "http://libical.github.io/libical/"
        self.defaultTarget = "3.0.20"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None
        self.buildDependencies["dev-utils/flexbison"] = None
        self.runtimeDependencies["libs/qt/qtbase"] = None
        self.runtimeDependencies["libs/icu"] = None


class Package(CMakePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.args += ["-DUSE_BUILTIN_TZDATA=ON", "-DICAL_UNIX_NEWLINE=OFF", "-DICAL_GLIB=OFF"]
        if self.subinfo.options.buildStatic:
            self.subinfo.options.configure.args += ["-DSTATIC_ONLY=ON"]
            self.supportsNinja = False
        else:
            self.subinfo.options.configure.args += ["-DSHARED_ONLY=ON"]
