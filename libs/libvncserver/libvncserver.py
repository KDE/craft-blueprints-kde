# SPDX-License-Identifier: BSD-2-Clause
# SPDX-FileCopyrightText: 2024 Julius Künzel <julius.kuenzel@kde.org>

import info
from CraftCore import CraftCore
from Package.CMakePackageBase import CMakePackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def registerOptions(self):
        if CraftCore.compiler.compiler.isMSVC:
            self.options.dynamic.setDefault("buildTests", False)

    def setTargets(self):
        self.description = (
            "LibVNCServer/LibVNCClient are cross-platform C libraries that allow you to easily implement VNC server or client functionality in your program"
        )
        self.webpage = "https://libvnc.github.io/"
        for ver in ["0.9.14", "0.9.15"]:
            self.targets[ver] = f"https://github.com/LibVNC/libvncserver/archive/refs/tags/LibVNCServer-{ver}.tar.gz"
            self.targetInstSrc[ver] = f"libvncserver-LibVNCServer-{ver}"
        self.targetDigests["0.9.14"] = (["83104e4f7e28b02f8bf6b010d69b626fae591f887e949816305daebae527c9a5"], CraftHash.HashAlgorithm.SHA256)

        self.targetDigests["0.9.15"] = (["62352c7795e231dfce044beb96156065a05a05c974e5de9e023d688d8ff675d7"], CraftHash.HashAlgorithm.SHA256)
        self.patchToApply["0.9.15"] = [("libvncserver-0.9.15-CVE-2026-32853.patch", 1), ("libvncserver-0.9.15-CVE-2026-32854.patch", 1)]
        self.svnTargets["master"] = "https://github.com/LibVNC/libvncserver.git"
        self.defaultTarget = "0.9.15"

    def setDependencies(self):
        self.runtimeDependencies["libs/libjpeg-turbo"] = None
        self.runtimeDependencies["libs/zlib"] = None
        self.runtimeDependencies["libs/libsdl2"] = None


class Package(CMakePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.args += [
            "-DCMAKE_POLICY_VERSION_MINIMUM=3.5",
            "-DWITH_EXAMPLES=OFF",
            "-DWITH_GTK=OFF",
            f"-DWITH_TESTS={self.subinfo.options.dynamic.buildTests.asOnOff}",
        ]
