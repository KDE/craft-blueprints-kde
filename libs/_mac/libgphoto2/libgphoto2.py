# -*- coding: utf-8 -*-
import os

import info
import utils
from CraftCore import CraftCore
from Package.AutoToolsPackageBase import AutoToolsPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        for ver in ["2.5.34"]:
            self.targets[ver] = f"https://downloads.sourceforge.net/project/gphoto/libgphoto/{ver}/libgphoto2-{ver}.tar.bz2"
            self.archiveNames[ver] = f"libgphoto2-{ver}.tar.gz"
            self.targetInstSrc[ver] = f"libgphoto2-{ver}"
        self.description = "Gphoto2 digital camera library"
        self.targetDigests["2.5.34"] = (["5df9e774eb4ab6087a193afff84dcafe9f666e3443fe29e73e6779f659ff7f28"], CraftHash.HashAlgorithm.SHA256)
        self.defaultTarget = "2.5.34"

    def setDependencies(self):
        self.buildDependencies["libs/gettext"] = None
        self.buildDependencies["dev-utils/pkgconf"] = None
        self.runtimeDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/libusb-compat"] = None
        self.runtimeDependencies["dev-utils/libtool"] = None
        # gd and libexif might be needed too


class Package(AutoToolsPackageBase):
    def fixLibraryFolder(self, folder):
        craftLibDir = os.path.join(CraftCore.standardDirs.craftRoot(), "lib")
        for library in utils.filterDirectoryContent(str(folder)):
            for path in utils.getLibraryDeps(str(library)):
                if path.startswith(craftLibDir):
                    utils.system(["install_name_tool", "-change", path, os.path.join("@rpath", os.path.basename(path)), library])
            if library.endswith(".dylib"):
                utils.system(["install_name_tool", "-id", os.path.join("@rpath", os.path.basename(library)), library])
            utils.system(["install_name_tool", "-add_rpath", craftLibDir, library])

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.autoreconf = False
        self.subinfo.options.useShadowBuild = False
        self.subinfo.options.configure.cflags += " -Wno-implicit-function-declaration"
        self.subinfo.options.configure.args += ["--disable-dependency-tracking", "--disable-silent-rules"]

    def install(self):
        ret = super().install()
        if CraftCore.compiler.platform.isMacOS:
            self.fixLibraryFolder(self.imageDir() / "lib")
            for folder in [*(self.imageDir() / "lib/libgphoto2").iterdir(), *(self.imageDir() / "lib/libgphoto2_port").iterdir()]:
                if folder.is_dir():
                    self.fixLibraryFolder(folder)
        return ret
