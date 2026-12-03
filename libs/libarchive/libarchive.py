import info
from CraftCore import CraftCore
from Package.CMakePackageBase import CMakePackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def registerOptions(self):
        self.parent.package.categoryInfo.platforms = ~CraftCore.compiler.Platforms.Android

    def setTargets(self):
        for v in ["3.6.2", "3.5.1", "3.7.9", "3.8.11"]:
            self.targets[v] = f"https://github.com/libarchive/libarchive/archive/v{v}.tar.gz"
            self.targetInstSrc[v] = "libarchive-" + v

        self.targetDigests["3.5.1"] = (["6d92e669e259a55a0119c135873469778f2718acbe605717f9d341487b4d0cba"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["3.6.2"] = (["652b84588488c2ff38db8f666cd7f781163f85bff4449dcb2e16d3c734f96697"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["3.7.9"] = (["6191ea9756a7a0b116d701f3bce30ee3dc8c1f0a16b1e6221d273c85b57ce8c6"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["3.8.11"] = (["6e9560b2e0659ff688c5efb7717a68bb06b28ef65a69addcd6c424eaf9c319b1"], CraftHash.HashAlgorithm.SHA256)
        self.description = "C library and command-line tools for reading and writing tar, cpio, zip, ISO, and other archive formats"
        self.webpage = "https://github.com/libarchive/libarchive"
        self.defaultTarget = "3.8.11"

    def setDependencies(self):
        self.runtimeDependencies["libs/liblzma"] = None
        self.runtimeDependencies["libs/libb2"] = None
        self.runtimeDependencies["libs/libbzip2"] = None
        self.runtimeDependencies["libs/zlib"] = None
        self.runtimeDependencies["libs/libzstd"] = None
        self.runtimeDependencies["libs/openssl"] = None
        self.runtimeDependencies["libs/libxml2"] = None
        self.runtimeDependencies["libs/pcre2"] = None
        self.runtimeDependencies["libs/iconv"] = None
        self.runtimeDependencies["virtual/base"] = None
        #        self.runtimeDependencies["libs/expat"] = None


class Package(CMakePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # use openssl for encryption
        self.subinfo.options.configure.args += [
            "-DENABLE_OPENSSL=ON",
            "-DENABLE_CNG=OFF",
            "-DENABLE_NETTLE=OFF",
            "-DENABLE_WERROR=OFF",
            f"-DENABLE_LIBB2={self.subinfo.options.isActive('libs/libb2').asOnOff}",
            "-DENABLE_LZ4=OFF",
            "-DENABLE_TEST=OFF",
            "-DENABLE_PCREPOSIX=OFF",
        ]
        if CraftCore.compiler.platform.isAndroid:
            self.subinfo.options.configure.args += [f"-DCMAKE_C_FLAGS='-I {self.sourceDir()}/contrib/android/include'"]
