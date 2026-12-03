# -*- coding: utf-8 -*-
# Copyright Hannah von Reth <vonreth@kde.org>
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions
# are met:
# 1. Redistributions of source code must retain the above copyright
#    notice, this list of conditions and the following disclaimer.
# 2. Redistributions in binary form must reproduce the above copyright
#    notice, this list of conditions and the following disclaimer in the
#    documentation and/or other materials provided with the distribution.
#
# THIS SOFTWARE IS PROVIDED BY THE REGENTS AND CONTRIBUTORS ``AS IS'' AND
# ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
# IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
# ARE DISCLAIMED.  IN NO EVENT SHALL THE REGENTS OR CONTRIBUTORS BE LIABLE
# FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
# DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS
# OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION)
# HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
# LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY
# OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF
# SUCH DAMAGE.

import os

import info
import utils
from CraftCore import CraftCore
from Package.CMakePackageBase import CMakePackageBase
from Package.MesonPackageBase import MesonPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def registerOptions(self):
        self.parent.package.categoryInfo.platforms = ~CraftCore.compiler.Platforms.Android

    def setTargets(self):
        for ver in ["1.16.4"]:
            self.targets[ver] = f"http://dbus.freedesktop.org/releases/dbus/dbus-{ver}.tar.xz"
            self.targetInstSrc[ver] = f"dbus-{ver}"

        self.svnTargets["master"] = "git://anongit.freedesktop.org/git/dbus/dbus"
        self.targetSrcSuffix["master"] = "git"

        self.targetDigests["1.16.4"] = (["d08b05526c2cb7966a5fb79210d6112b1aca3d135f315c1b302e14b4b0297dac"], CraftHash.HashAlgorithm.SHA256)

        self.description = "Freedesktop message bus system (daemon and clients)"
        self.webpage = "http://www.freedesktop.org/wiki/Software/dbus/"
        self.defaultTarget = "1.16.4"

    def setDependencies(self):
        self.buildDependencies["dev-utils/pkgconf"] = None
        self.runtimeDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/expat"] = None
        if not CraftCore.compiler.platform.isWindows:
            self.buildDependencies["python-modules/meson"] = None


class PackageCMake(CMakePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.args = [f"-DDBUS_={self.subinfo.options.dynamic.buildTests.asOnOff}", "-DDBUS_ENABLE_XML_DOCS=OFF"]

        if self.buildType() == "Debug":
            self.subinfo.options.configure.args += ["-DDBUS_ENABLE_VERBOSE_MODE=ON"]
        else:
            self.subinfo.options.configure.args += ["-DDBUS_ENABLE_VERBOSE_MODE=OFF", "-DDBUS_DISABLE_ASSERT=ON"]

        if CraftCore.compiler.platform.isWindows:
            # kde uses debugger output, so dbus should do too
            self.subinfo.options.configure.args += [
                "-DDBUS_USE_OUTPUT_DEBUG_STRING=ON",
                "-DCMAKE_INSTALL_DATADIR:STRING=bin/data",
                "-DENABLE_TRADITIONAL_ACTIVATION=ON",
                "-DDBUS_SESSION_BUS_LISTEN_ADDRESS:STRING=autolaunch:scope=*install-path",
                "-DDBUS_SESSION_BUS_CONNECT_ADDRESS:STRING=autolaunch:scope=*install-path",
                "-DDBUS_SYSTEM_BUS_DEFAULT_ADDRESS:STRING=autolaunch:scope=*install-path",
            ]

    def install(self):
        if not super().install():
            return False
        # TODO: fix
        if self.buildType() == "Debug":
            imagedir = self.installDir() / "lib"
            if CraftCore.compiler.compiler.isMSVC:
                if os.path.exists(imagedir / "dbus-1d.lib"):
                    utils.copyFile(imagedir / "dbus-1d.lib", imagedir / "dbus-1.lib")
                if not os.path.exists(imagedir / "dbus-1d.lib"):
                    utils.copyFile(imagedir / "dbus-1.lib", imagedir / "dbus-1d.lib")
            if CraftCore.compiler.compiler.isMinGW:
                if os.path.exists(imagedir / "libdbus-1.dll.a"):
                    utils.copyFile(imagedir / "libdbus-1.dll.a", imagedir / "libdbus-1d.dll.a")

        return True


class PackageMeson(MesonPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.args += [
            "-Ddoxygen_docs=disabled",
            "-Dducktype_docs=disabled",
            "-Dqt_help=disabled",
            "-Dxml_docs=disabled",
            "-Dverbose_mode=true",
            "-Dx11_autolaunch=disabled",
            "-Dmodular_tests=disabled",
            "-Dselinux=disabled",
            "-Dapparmor=disabled",
            "-Dlibaudit=disabled",
        ]
        if CraftCore.compiler.platform.isMacOS:
            self.subinfo.options.configure.args += [
                "-Dlaunchd=enabled",
                f"-Dlaunchd_agent_dir={CraftCore.standardDirs.craftRoot() / 'Library/LaunchAgents'}",
            ]

    def postInstall(self):
        hardCodedFiles = []
        if CraftCore.compiler.platform.isMacOS:
            hardCodedFiles += [self.installDir() / "Library/LaunchAgents/org.freedesktop.dbus-session.plist"]
        return self.patchInstallPrefix(hardCodedFiles, self.subinfo.buildPrefix, CraftCore.standardDirs.craftRoot())

    def postQmerge(self):
        if CraftCore.compiler.platform.isMacOS:
            utils.system(["launchctl", "load", CraftCore.standardDirs.craftRoot() / "Library/LaunchAgents/org.freedesktop.dbus-session.plist"])
        return True


if not CraftCore.compiler.platform.isWindows:

    class Package(PackageMeson):
        pass

else:

    class Package(PackageCMake):
        pass
