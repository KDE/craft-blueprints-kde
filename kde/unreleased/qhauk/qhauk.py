# SPDX-FileCopyrightText: 2026 by Hannah von Reth <vonreth@kde.org>
# SPDX-License-Identifier: BSD-2-Clause

import os

import info
import utils
from Blueprints.CraftPackageObject import CraftPackageObject


class subinfo(info.infoclass):
    def setTargets(self):
        self.displayName = "QHauk"  # not final
        self.description = "Hauk is a fully open source, self-hosted location sharing service. "

        self.svnTargets["master"] = "https://invent.kde.org/vonreth/qhauk.git"
        self.defaultTarget = "master"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/qt6/qtbase"] = None
        self.runtimeDependencies["libs/qt6/qtdeclarative"] = None
        self.runtimeDependencies["libs/qt6/qtopenapi"] = None
        self.runtimeDependencies["libs/qt6/qtlocation"] = None
        self.runtimeDependencies["libs/qt6/qtpositioning"] = None
        self.buildDependencies["kde/frameworks/extra-cmake-modules"] = None
        self.buildDependencies["dev-utils/jdk"] = None
        self.buildDependencies["dev-utils/openapi-generator-cli"] = None


class Package(CraftPackageObject.get("kde").pattern):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def configure(self):
        javaHome = CraftPackageObject.get("dev-utils/jdk").instance.JAVA_HOME
        with utils.ScopedEnv({"JAVA_HOME": javaHome, "PATH": f"{javaHome}/bin{os.path.pathsep}{os.environ['PATH']}"}):
            return super().configure()

    def createPackage(self):
        self.defines["appname"] = "Korvus"
        return super().createPackage()
