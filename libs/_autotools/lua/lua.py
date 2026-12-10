import info
import utils
from Package.CMakePackageBase import CMakePackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        self.displayName = "lua"
        self.description = "Lua is a powerful, efficient, lightweight, embeddable scripting language."

        for ver in ["5.5.1"]:
            self.targets[ver] = f"https://www.lua.org/ftp/lua-{ver}.tar.gz"
            self.targetInstSrc[ver] = f"lua-{ver}"
        self.targetDigests["5.5.1"] = (["1c4b4068d67061f2a2231ad2b5422e77acea1487ea9890f6320af614f4373dce"], CraftHash.HashAlgorithm.SHA256)

        self.defaultTarget = "5.5.1"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None


class Package(CMakePackageBase):
    def unpack(self):
        if not super().unpack():
            return False
        return utils.copyFile(self.blueprintDir() / "CMakeLists.txt", self.sourceDir() / "CMakeLists.txt", linkOnly=False)
