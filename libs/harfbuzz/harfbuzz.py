import info
from CraftCore import CraftCore
from Package.MesonPackageBase import MesonPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        for ver in ["15.2.0"]:
            self.targets[ver] = f"https://github.com/harfbuzz/harfbuzz/archive/{ver}.tar.gz"
            self.targetInstSrc[ver] = f"harfbuzz-{ver}"
            if CraftCore.compiler.platform.isAndroid:
                self.patchToApply[ver] = [("no-so-version.patch", 1)]
        self.targetDigests["15.2.0"] = (["4e0a74d85b38a5ade5e4556e00d07fbfb9fa6b0ef24816949d46518fea89e2df"], CraftHash.HashAlgorithm.SHA256)
        self.description = "Text shaping library"
        self.defaultTarget = "15.2.0"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None
        self.buildDependencies["python-modules/meson"] = None
        self.runtimeDependencies["libs/icu"] = None
        self.runtimeDependencies["libs/freetype"] = None
        if not CraftCore.compiler.platform.isAndroid:
            self.runtimeDependencies["libs/cairo"] = None


class Package(MesonPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.args += [
            "-Ddocs=disabled",
            "-Dbenchmark=disabled",
            f"-Dtests={self.subinfo.options.dynamic.buildTests.asEnabledDisabled}",
            "-Dglib=disabled",
            "-Dgobject=disabled",
            "-Dfreetype=enabled",
            f"-Dicu={self.subinfo.options.isActive('libs/icu').asEnabledDisabled}",
            f"-Dcairo={CraftCore.compiler.platform.isAndroid.inverted.asEnabledDisabled}",
        ]
