# SPDX-License-Identifier: BSD-2-Clause
# SPDX-FileCopyrightText: 2023 Hannah von Reth <vonreth@kde.org>
import info
import utils
from CraftCore import CraftCore
from Package.AutoToolsPackageBase import AutoToolsPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        for ver in ["2.4.20"]:
            self.targets[ver] = f"https://github.com/OpenPrinting/cups/releases/download/v{ver}/cups-{ver}-source.tar.gz"
            self.targetInstSrc[ver] = f"cups-{ver}"
        self.targetDigests["2.4.20"] = (["ab4d9cd7f3e58060091d2b24972223d6401675f11c49b65abf4f6ef31dea22ff"], CraftHash.HashAlgorithm.SHA256)
        # Fix the build without DNS-SD, https://github.com/OpenPrinting/cups/pull/1740
        self.patchToApply["2.4.20"] = [("23a183b63a4c94ae7cd0f36c63ee7eb905be60fd.patch", 1)]

        self.description = "The Common Unix Printing System"

        self.defaultTarget = "2.4.20"

    def setDependencies(self):
        self.buildDependencies["dev-utils/automake"] = None
        self.buildDependencies["dev-utils/autoconf"] = None
        self.buildDependencies["dev-utils/pkgconf"] = None
        self.runtimeDependencies["libs/openssl"] = None
        self.runtimeDependencies["libs/zlib"] = None
        self.runtimeDependencies["libs/dbus"] = None


class Package(AutoToolsPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # autoheader: warning: missing template: CUPS_DEFAULT_ACCESS_LOG_LEVEL
        # autoheader: warning: Use AC_DEFINE([CUPS_DEFAULT_ACCESS_LOG_LEVEL], [], [Description])
        # autoheader: warning: missing template: HAVE_ABS
        # autoheader: warning: missing template: HAVE_MALLINFO
        self.subinfo.options.configure.autoreconf = False
        self.subinfo.options.useShadowBuild = False
        self.subinfo.options.configure.args += [
            "--with-cupsd-file-perm=0755",
            "--with-exe-file-perm=755",
            "--with-log-file-perm=0640",
        ]
        self.subinfo.options.install.args = ["install-headers", "install-libs"]

    def make(self, dummyBuildType=None):
        env = {}
        if CraftCore.compiler.platform.isUnix:
            # make it find iconv
            env["LIBRARY_PATH"] = CraftCore.standardDirs.craftRoot() / "lib"
        with utils.ScopedEnv(env):
            return super().make()

    def install(self):
        if not super().install():
            return False
        return utils.copyFile(self.buildDir() / "cups-config", self.imageDir() / "bin/cups-config")
