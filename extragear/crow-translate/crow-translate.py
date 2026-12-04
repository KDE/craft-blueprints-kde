# SPDX-License-Identifier: BSD-2-Clause
# SPDX-FileCopyrightText: 2024 Hennadii Chernyshchyk <genaloner@gmail.com>

import info
from Blueprints.CraftPackageObject import CraftPackageObject
from CraftCore import CraftCore
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        self.displayName = "Crow Translate"
        self.description = "A simple and lightweight translator that allows you to translate and speak text."
        self.webpage = "https://apps.kde.org/crow-translate"
        self.svnTargets["master"] = "https://invent.kde.org/office/crow-translate.git|master"
        for ver in ["4.1.0"]:
            self.targets[ver] = f"https://download.kde.org/stable/crow-translate/{ver}/crow-translate-{ver}.tar.gz"
            self.targetInstSrc[ver] = "crow-translate"
            self.targetDigests[ver] = ("70cab22a089aa976627fb0f04ea2bf2e918a138c36ff0337d4a7709ea5462fa3", CraftHash.HashAlgorithm.SHA256)
        self.defaultTarget = "4.1.0"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None
        self.buildDependencies["kde/frameworks/extra-cmake-modules"] = None
        self.runtimeDependencies["libs/openssl"] = None
        self.runtimeDependencies["libs/qt/qtbase"] = None
        self.runtimeDependencies["libs/qt/qtmultimedia"] = None
        self.runtimeDependencies["libs/qt/qtsvg"] = None
        self.runtimeDependencies["libs/qt/qtscxml"] = None
        self.runtimeDependencies["libs/qt/qtspeech"] = None
        self.runtimeDependencies["libs/qt/qttranslations"] = None
        self.buildDependencies["libs/qt/qttools"] = None
        self.runtimeDependencies["libs/tesseract"] = None
        if CraftCore.compiler.platform.isLinux:
            self.runtimeDependencies["kde/frameworks/tier1/kwindowsystem"] = None
        self.runtimeDependencies["kde/frameworks/tier3/kiconthemes"] = None


class Package(CraftPackageObject.get("kde").pattern):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.fetch.checkoutSubmodules = True
        # only 4.1.0 knows this option, later versions use kwindowsystem
        self.subinfo.options.configure.args += ["-DWITH_KWAYLAND=OFF"]
        self.subinfo.options.configure.args += ["-DWITH_PIPER_TTS=OFF"]

    def createPackage(self):
        self.defines["appname"] = "CrowTranslate"
        self.defines["executable"] = r"bin\crow.exe"
        self.addExecutableFilter(r"(bin|libexec)/(?!(crow|update-mime-database)).*")
        if not CraftCore.compiler.platform.isLinux:
            self.ignoredPackages.append("libs/dbus")
        return super().createPackage()
