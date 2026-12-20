import info
from Package.AutoToolsPackageBase import AutoToolsPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        self.webpage = "https://github.com/util-linux/util-linux"
        self.releaseManagerId = 8179

        ver = "2.42"
        minor_ver = "2.42.4"
        self.targets[minor_ver] = f"https://cdn.kernel.org/pub/linux/utils/util-linux/v{ver}/util-linux-{minor_ver}.tar.xz"
        self.targetInstSrc[minor_ver] = f"util-linux-{minor_ver}"
        self.targetDigests[minor_ver] = (["fbd62a100ab7bb8746ba0661255c3c48185b1e9021507c624da01fbc696330ec"], CraftHash.HashAlgorithm.SHA256)
        self.defaultTarget = minor_ver

    def setDependencies(self):
        self.buildDependencies["libs/python"] = None
        self.buildDependencies["dev-utils/system-python3"] = None
        self.buildDependencies["dev-utils/gtk-doc"] = None
        self.runtimeDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/iconv"] = None
        self.runtimeDependencies["libs/gettext"] = None
        self.runtimeDependencies["libs/zlib"] = None


class Package(AutoToolsPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.args += ["--disable-all-programs", "--enable-libuuid"]
