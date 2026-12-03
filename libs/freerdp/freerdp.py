# SPDX-License-Identifier: BSD-2-Clause
# SPDX-FileCopyrightText: 2024 Julius Künzel <julius.kuenzel@kde.org>

import info
from Blueprints.CraftVersion import CraftVersion
from CraftCore import CraftCore
from Package.CMakePackageBase import CMakePackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def registerOptions(self):
        if CraftCore.compiler.platform.isWindows:
            self.options.dynamic.setDefault("buildTests", False)

    def setTargets(self):
        self.description = "FreeRDP is a free remote desktop protocol library and clients"
        self.webpage = "http://www.freerdp.com/"
        for ver in ["2.11.7", "3.8.0", "3.34.1"]:
            self.targets[ver] = f"https://github.com/FreeRDP/FreeRDP/releases/download/{ver}/freerdp-{ver}.tar.gz"
            self.targetInstSrc[ver] = f"freerdp-{ver}"
        self.targetDigests["2.11.7"] = (["5a2d54e1ca0f1facd1632bcc94c73b9f071a80c5fdbbb3f26e79f02aaa586ca3"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["3.8.0"] = (["b068fff34e6256806deb5bcdfe9a213955850abe056d162f2b166510e4a63823"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["3.34.1"] = (["2f20a4936ee0b996e99f9c4dbedc1aabc5c780552b12a3932871a1e343211c59"], CraftHash.HashAlgorithm.SHA256)

        if CraftCore.compiler.compiler.isMinGW:
            # https://github.com/msys2/MINGW-packages/tree/66db4d3812a8b1bfde805246d2d0c97d0d9307ec/mingw-w64-freerdp
            self.patchToApply["2.11.7"] = [(".2.11.7-mingw", 1)]
            self.patchToApply["3.34.1"] = [("freerdp-3.34.1-20261203.diff", 1)]

        self.svnTargets["master"] = "https://github.com/FreeRDP/FreeRDP.git"
        self.defaultTarget = "3.34.1"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/libusb"] = None
        self.runtimeDependencies["libs/zlib"] = None
        self.runtimeDependencies["libs/openssl"] = None
        if not CraftCore.compiler.platform.isWindows:
            self.runtimeDependencies["libs/ffmpeg"] = None


class Package(CMakePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if CraftCore.compiler.platform.isMacOS and CraftCore.compiler.architecture.isX86_64:
            self.subinfo.options.configure.args += ["-DWITH_NEON=OFF"]
        if self.buildTarget >= CraftVersion("3.0.0"):
            self.subinfo.options.configure.args += [
                "-DWITH_CLIENT=OFF",
                "-DWITH_SERVER=OFF",
                "-DWITH_SAMPLE=OFF",
                "-DWITH_PROXY=OFF",
                "-DWITH_SHADOW=OFF",
                "-DWITH_PLATFORM_SERVER=OFF",
                "-DWITH_WINPR_TOOLS=OFF",
                "-DWITH_MANPAGES=OFF",
                "-DWITH_X11=OFF",
                "-DWITH_WAYLAND=OFF",
                "-DWITH_KRB5=OFF",
                "-DWITH_JSON_DISABLED=ON",
                "-DWITH_CUPS=OFF",
                "-DWITH_FUSE=OFF",
                "-DWITH_PCSC=OFF",
                "-DWITH_SMARTCARD_PCSC=OFF",
                "-DWITH_SYSTEMD=OFF",
                "-DWITH_OPENH264=OFF",
                "-DWITH_UNICODE_BUILTIN=ON",
            ]
            if CraftCore.compiler.platform.isWindows:
                self.subinfo.options.configure.args += ["-DWITH_FFMPEG=OFF", "-DWITH_SWSCALE=OFF", "-DWITH_MEDIA_FOUNDATION=ON"]
            if CraftCore.compiler.compiler.isMinGW:
                self.subinfo.options.configure.args += ["-DUSE_UNWIND=OFF"]

    def fixEncoding(self, filename):
        with open(filename, "rb") as file:
            content = file.read()

        decoded_content = content.decode("utf-16le")

        with open(filename, "wb") as file:
            file.write(decoded_content.encode("utf-8"))

    def unpack(self):
        if not super().unpack():
            return False
        if CraftCore.compiler.compiler.isMinGW and self.buildTarget < CraftVersion("3.0.0"):
            self.fixEncoding(self.sourceDir() / "client/Windows/wfreerdp.rc")
        return True
