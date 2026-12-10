# SPDX-License-Identifier: BSD-2-Clause
# SPDX-FileCopyrightText: 2024 Hennadii Chernyshchyk <genaloner@gmail.com>

import info
from CraftCore import CraftCore
from Package.CMakePackageBase import CMakePackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        for ver in ["5.5.5"]:
            self.targets[ver] = f"https://github.com/tesseract-ocr/tesseract/archive/{ver}/tesseract-{ver}.tar.gz"
            self.targetInstSrc[ver] = "tesseract-" + ver
        self.targetDigests["5.5.5"] = (["b02cf6f37cfc95be5bf7e4b2d39e51997b1ac41f7beb4e2bd16777bb67561c79"], CraftHash.HashAlgorithm.SHA256)

        self.description = "An OCR program"
        self.webpage = "https://github.com/tesseract-ocr/tesseract"
        self.defaultTarget = "5.5.5"

    def registerOptions(self):
        self.parent.package.categoryInfo.platforms = ~CraftCore.compiler.Platforms.MacOS

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/leptonica"] = None
        self.runtimeDependencies["libs/libarchive"] = None
        self.runtimeDependencies["libs/libcurl"] = None


class Package(CMakePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.args += ["-DSW_BUILD=OFF", "-DBUILD_TRAINING_TOOLS=OFF"]
