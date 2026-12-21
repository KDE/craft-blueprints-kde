import info
from CraftCore import CraftCore
from Package.CMakePackageBase import CMakePackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def registerOptions(self):
        self.options.dynamic.setDefault("buildTools", not CraftCore.compiler.platform.isAndroid)

    def setTargets(self):
        self.description = "a library to manipulate TIFF image files"
        self.webpage = "http://www.simplesystems.org/libtiff/"

        for ver in ["4.7.1", "4.7.2"]:
            self.targets[ver] = f"http://download.osgeo.org/libtiff/tiff-{ver}.tar.gz"
            self.targetInstSrc[ver] = f"tiff-{ver}"
        self.targetDigests["4.7.1"] = (["f698d94f3103da8ca7438d84e0344e453fe0ba3b7486e04c5bf7a9a3fabe9b69"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["4.7.2"] = (["672bd7d10aee4606171afb864f3570b83340f6a33e2c186dc0512f7145ffdf6a"], CraftHash.HashAlgorithm.SHA256)
        self.patchToApply["4.7.2"] = [("tiff-static-config-deps.diff", 1)]
        self.defaultTarget = "4.7.2"

    def setDependencies(self):
        self.runtimeDependencies["libs/zlib"] = None
        self.runtimeDependencies["libs/liblzma"] = None
        self.runtimeDependencies["libs/libjpeg-turbo"] = None
        self.runtimeDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/webp"] = None


class Package(CMakePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.subinfo.options.configure.args += [
            f"-Dtiff-tools={self.subinfo.options.dynamic.buildTools.asOnOff}",
            f"-Dtiff-tests={self.subinfo.options.dynamic.buildTests.asOnOff}",
            f"-Dtiff-contrib={CraftCore.compiler.platform.isAndroid.inverted.asOnOff}",
            "-Dtiff-framework=OFF",
        ]
        if self.subinfo.options.buildStatic:
            self.subinfo.options.configure.args += ["-DCMAKE_FIND_PACKAGE_PREFER_CONFIG=ON"]
