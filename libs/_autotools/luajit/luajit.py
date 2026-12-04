# SPDX-FileCopyrightText: 2026 Hannah von Reth <vonreth@kde.org>
# SPDX-License-Identifier: BSD-2-Clause

import info
import utils
from BuildSystem.BuildSystemBase import BuildSystemBase
from CraftCore import CraftCore
from Package.MakeFilePackageBase import MakeFilePackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        self.displayName = "LuaJIT"
        self.description = "Just-In-Time compiler for Lua 5.1"
        self.webpage = "https://luajit.org"
        self.svnTargets["master"] = "https://github.com/LuaJIT/LuaJIT.git|v2.1"

        for ver, commit in [("2.1.1795877850", "b82d612fe6d4d9901e63cb9fb9d7ddd201b03180")]:
            self.targets[ver] = f"https://github.com/LuaJIT/LuaJIT/archive/{commit}.tar.gz"
            self.archiveNames[ver] = f"luajit-{ver}.tar.gz"
            self.targetInstSrc[ver] = f"LuaJIT-{commit}"
        self.targetDigests["2.1.1795877850"] = (["f3d3ac2702e8fac5e7db30d8ac8092e5180113f769d6f5ae0ac88d1f79c2ae9e"], CraftHash.HashAlgorithm.SHA256)

        self.defaultTarget = "2.1.1795877850"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None


class Package(MakeFilePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.useShadowBuild = False
        prefix = CraftCore.standardDirs.craftRoot().as_posix()
        self.subinfo.options.make.args += [f"PREFIX={prefix}"]
        self.subinfo.options.install.args += [f"PREFIX={prefix}"]
        if CraftCore.compiler.platform.isWindows:
            self.subinfo.options.make.args += ["HOST_SYS=Windows"]

    def install(self):
        if not CraftCore.compiler.platform.isWindows:
            return super().install() and self._fixInstallPrefix()

        if not BuildSystemBase.install(self):
            return False
        version = self.buildTarget
        majorMinor = ".".join(version.split(".")[:2])
        src = self.sourceDir() / "src"
        files = [
            (src / "luajit.exe", self.installDir() / "bin"),
            (src / "lua51.dll", self.installDir() / "bin"),
            (src / "libluajit-5.1.dll.a", self.installDir() / "lib"),
        ]
        files += [
            (src / name, self.installDir() / f"include/luajit-{majorMinor}") for name in ["lua.h", "lualib.h", "lauxlib.h", "luaconf.h", "lua.hpp", "luajit.h"]
        ]
        files += [(f, self.installDir() / f"share/luajit-{majorMinor}/jit") for f in (src / "jit").glob("*.lua")]
        for f, dest in files:
            if not utils.copyFile(f, dest / f.name, linkOnly=False):
                return False

        pc = (self.sourceDir() / "etc/luajit.pc").read_text()
        pc = pc.replace("relver=ROLLING", f"relver={version.split('.')[-1]}")
        pc = pc.replace("prefix=/usr/local", f"prefix={CraftCore.standardDirs.craftRoot().as_posix()}")
        pc = pc.replace("Libs.private: -Wl,-E -lm -ldl", "Libs.private:")
        pcFile = self.installDir() / "lib/pkgconfig/luajit.pc"
        pcFile.parent.mkdir(parents=True, exist_ok=True)
        pcFile.write_text(pc, encoding="utf-8")
        return True
