# SPDX-License-Identifier: BSD-2-Clause
# SPDX-FileCopyrightText: 2026 Stefan Gerlach <stefan.gerlach@uni.kn>

import info
from CraftCore import CraftCore
from Package.CMakePackageBase import CMakePackageBase
from Blueprints.CraftPackageObject import CraftPackageObject
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        self.description = "Apache Thrift C++ library"
        self.webpage = "https://thrift.apache.org/"

        for ver in ["0.25.0"]:
            url = f"https://archive.apache.org/dist/thrift/{ver}/thrift-{ver}.tar.gz"
            self.targets[ver] = url
            self.targetInstSrc[ver] = f"thrift-{ver}"
            # fetch the checksum from Apache instead of hardcoding it
            self.targetDigestUrls[ver] = (url + ".sha256", CraftHash.HashAlgorithm.SHA256)

        self.defaultTarget = "0.25.0"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None
        self.buildDependencies["libs/boost"] = None
        self.runtimeDependencies["libs/zlib"] = None


class Package(CMakePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.args += [
            "-DBUILD_TESTING=OFF",
            "-DBUILD_TUTORIALS=OFF",
            "-DBUILD_COMPILER=OFF",
            "-DBUILD_CPP=ON",
            "-DBUILD_C_GLIB=OFF",
            "-DBUILD_NODEJS=OFF",
            "-DBUILD_PYTHON=OFF",
            "-DBUILD_KOTLIN=OFF",
            "-DBUILD_JAVA=OFF",
            "-DBUILD_JAVASCRIPT=OFF",
            "-DWITH_QT5=OFF",
        ]
        if CraftCore.compiler.compiler.isMSVC:
            boost_version = CraftPackageObject.get("libs/boost").instance.version
            boost_suffix = "_".join(boost_version.split(".")[:2])
            self.subinfo.options.configure.args += f"-DBoost_INCLUDE_DIR={CraftCore.standardDirs.craftRoot()}/include/boost-{boost_suffix}"
