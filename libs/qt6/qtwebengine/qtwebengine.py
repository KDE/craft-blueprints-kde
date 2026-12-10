import os

import info
import utils
from Blueprints.CraftPackageObject import BlueprintException, CraftPackageObject
from Blueprints.CraftVersion import CraftVersion
from CraftCore import CraftCore
from Utils import CraftHash
from Utils.CraftShortPath import CraftShortPath


class subinfo(info.infoclass):
    def registerOptions(self):
        self.parent.package.categoryInfo.compiler &= ~CraftCore.compiler.Compiler.MinGW
        self.options.dynamic.registerOption("withICU", self.options.isActive("libs/icu"))
        self.options.dynamic.registerOption("withHarfBuzz", self.options.isActive("libs/harfbuzz"))

    def setTargets(self):
        self.versionInfo.setDefaultValues()

        for ver in ["6.140.0"]:
            majorMinor = ver.rsplit(".", 1)[0]
            self.targets[ver] = f"https://download.qt.io/official_releases/qtwebengine/{majorMinor}/{ver}/src/qtwebengine-everywhere-src-{ver}.tar.xz"
            self.targetInstSrc[ver] = f"qtwebengine-everywhere-src-{ver}"
        self.targetDigests["6.140.0"] = (["82352854a1d01dfe6abeefaf023554e4722c1d7df48ba3ce0078f6c0a9c7e1a3"], CraftHash.HashAlgorithm.SHA256)

        for ver in self.targets.keys():
            self.patchToApply[ver] = []

        self.patchLevel["6.4.0"] = 1
        self.patchToApply["6.5.3"] += [(".6.5.3", 1)]
        self.patchToApply["6.6.0"] += [(".6.5.3", 1)]
        self.patchToApply["6.9.1"] += [(".6.9.1", 1)]
        self.patchToApply["6.9.2"] += [(".6.9.2", 1)]
        self.patchToApply["6.11.1"] += [(".6.11.1", 1)]
        self.patchToApply["6.12.0-beta1"] += [(".6.11.1", 1)]
        self.patchLevel["6.7.0"] = 3

        for ver in ["6.6.1", "6.6.2"]:
            self.patchToApply[ver] += [
                # don't confuse gn
                ("qtwebengine-6.6.1-20240105.diff", 1),
            ]

        self.patchToApply["6.6.1"] += [
            # QTBUG-120229
            # while the patch is undocumented it apparently fixes
            # qtwebengine-everywhere-src-6.6.1\src\3rdparty\chromium\third_party\highway\src\hwy\ops\emu128-inl.h(69) : fatal error C1002: compiler is out of heap space in pass 2
            ("msvc-template.patch", 1),
            # https://codereview.qt-project.org/c/qt/qtwebengine-chromium/+/528036
            ("chromium-119.0.6045.159-icu-74.patch", 1),
        ]

        # https://invent.kde.org/qt/qt/qtwebengine-chromium/-/commit/3aba63e62a86aeb157ad73df0fe0f44f01cf0e02
        self.patchToApply["6.7.2"] += [("3aba63e62a86aeb157ad73df0fe0f44f01cf0e02.patch", 1)]

        # https://bugreports.qt.io/browse/QTBUG-128907
        self.patchToApply["6.8.0"] += [("bfeea6231dfacb37de3ca5ee2e0167c71b540b90.patch", 1)]
        if CraftCore.compiler.platform.isLinux:
            for ver in ["6.10.1", "6.10.2", "6.11.1", "6.11.2", "6.11.3", "6.12.0-beta1", "6.140.0"]:
                # https://qt-project.atlassian.net/browse/QTBUG-146971
                self.patchToApply[ver] += [("qtwebengine-6.10.1-20251209.diff", 1)]

        for ver in ["6.11.2", "6.140.0"]:
            self.patchToApply[ver] += [("qtwebengine-6.11.2-20261019.diff", 1)]
        # https://code.videolan.org/videolan/dav1d/-/commit/a34e0685
        self.patchToApply["6.140.0"] += [("qtwebengine-6.140.0-20261208.diff", 1)]
        # https://chromium.googlesource.com/chromium/src/+/24ba0573aba5
        self.patchToApply["6.140.0"] += [("chromium-24ba0573aba5.diff", 1)]

        self.patchLevel["6.6.1"] = 1
        self.patchLevel["6.8.1"] = 1

        # qtwebengine hast a creative new release cycle, so the version is not always the same as qtbase
        self.defaultTarget = "6.140.0"

    def setDependencies(self):
        self.buildDependencies["dev-utils/gperf"] = None
        self.buildDependencies["dev-utils/flexbison"] = None
        self.buildDependencies["dev-utils/nodejs"] = None
        self.buildDependencies["python-modules/html5lib"] = None

        if CraftCore.compiler.compiler.isMSVC:
            self.buildDependencies["libs/llvm"] = None

        self.runtimeDependencies["libs/qt6/qtbase"] = None
        self.runtimeDependencies["libs/qt6/qtdeclarative"] = None
        self.runtimeDependencies["libs/qt6/qtpositioning"] = None
        self.buildDependencies["libs/qt6/qttools"] = None
        self.runtimeDependencies["libs/qt6/qtwebchannel"] = None
        self.runtimeDependencies["libs/nss"] = None
        self.runtimeDependencies["libs/cups"] = None
        self.runtimeDependencies["libs/libxml2"] = None
        self.runtimeDependencies["libs/libxslt"] = None
        self.runtimeDependencies["libs/libjpeg-turbo"] = None
        self.runtimeDependencies["libs/openjpeg"] = None
        self.runtimeDependencies["libs/webp"] = None
        self.runtimeDependencies["libs/zlib"] = None
        self.runtimeDependencies["libs/libpng"] = None
        self.runtimeDependencies["libs/tiff"] = None
        self.runtimeDependencies["libs/lcms2"] = None
        self.runtimeDependencies["libs/glib"] = None

        if self.options.dynamic.withICU and CraftCore.compiler.platform.isLinux:
            self.runtimeDependencies["libs/icu"] = None
        if self.options.dynamic.withHarfBuzz:
            self.runtimeDependencies["libs/harfbuzz"] = None


class Package(CraftPackageObject.get("libs/qt6").pattern):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # together with the patch based on https://gitweb.gentoo.org/repo/gentoo.git/tree/dev-qt/qtwebengine/qtwebengine-6.5.2-r1.ebuild

        # qtwebengine handles long paths very badly, rename the src dir to shorten it
        self.subinfo.options.unpack.renameSourceDir = True

        if CraftCore.settings.ciMode:
            self.subinfo.options.make.parallelMakeJobs = max(1, int(self.subinfo.options.make.parallelMakeJobs / 2))

        # use a short path for Windows
        if not self.subinfo.options.isActive("libs/python"):
            pythonRoot = CraftCore.standardDirs.craftRoot() / "dev-utils/"
        else:
            pythonRoot = CraftCore.standardDirs.craftRoot()
        self.subinfo.options.configure.args += [
            # no idea why cmake ignores the path env
            f"-DPython3_EXECUTABLE={(CraftShortPath(pythonRoot / 'bin').shortPath / 'python').as_posix()}{CraftCore.compiler.platform.executableSuffix}",
            f"-DQT_FEATURE_qtwebengine_build={CraftCore.compiler.compiler.isMinGW.inverted.asOnOff}",
            # Package harfbuzz-subset was not found
            f"-DQT_FEATURE_webengine_system_harfbuzz={self.subinfo.options.dynamic.withHarfBuzz.asOnOff}",
            "-DQT_FEATURE_webengine_system_libwebp=ON",
            "-DQT_FEATURE_webengine_system_libjpeg=ON",
            "-DQT_FEATURE_webengine_system_libopenjpeg2=ON",
            "-DQT_FEATURE_webengine_system_libtiff=ON",
            "-DQT_FEATURE_webengine_system_libxml=ON",
            "-DQT_FEATURE_webengine_system_freetype=ON",
            "-DQT_FEATURE_webengine_system_glib=ON",
            "-DQT_FEATURE_webengine_system_lcms2=ON",
            "-DQT_FEATURE_webengine_system_pulseaudio=OFF",
            "-DQT_FEATURE_webengine_system_ffmpeg=OFF",  # needs a patched ffmpeg  https://gitweb.gentoo.org/repo/gentoo.git/tree/dev-qt/qtwebengine/qtwebengine-6.10.1.ebuild#n208
            "-DQT_FEATURE_webengine_vaapi=OFF",
        ]
        # See https://bugs.kde.org/show_bug.cgi?id=486905 and https://github.com/Homebrew/homebrew-core/issues/104008 :
        # option not correctly supported on Windows and MacOS (as of Qt 6.7.0)
        if CraftCore.compiler.platform.isLinux:
            self.subinfo.options.configure.args += [f"-DQT_FEATURE_webengine_system_icu={self.subinfo.options.dynamic.withICU.asOnOff}"]
        else:
            self.subinfo.options.configure.args += ["-DQT_FEATURE_webengine_system_icu=OFF"]

        if CraftCore.compiler.compiler.isMSVC:
            # full paths, CMake would drop its cache when configure runs again with a bare name
            clangCl = (CraftCore.standardDirs.craftRoot() / "bin/clang-cl.exe").as_posix()
            lldLink = (CraftCore.standardDirs.craftRoot() / "bin/lld-link.exe").as_posix()
            self.subinfo.options.configure.args += [
                f"-DCMAKE_CXX_COMPILER={clangCl}",
                f"-DCMAKE_C_COMPILER={clangCl}",
                f"-DCMAKE_C_LINK_EXECUTABLE={lldLink}",
                f"-DCMAKE_CXX_LINK_EXECUTABLE={lldLink}",
            ]

        if (
            (
                CraftCore.compiler.platform.isMacOS
                and CraftVersion(self.buildTarget) >= CraftVersion("6.5.2")
                and CraftVersion(self.buildTarget) < CraftVersion("6.6.2")
            )
            # macOS is fixed with 6.6.2, Windows still not :-(
            or CraftCore.compiler.platform.isWindows
        ):
            # See https://bugreports.qt.io/browse/QTBUG-115357
            self.subinfo.options.configure.args += ["-DQT_FEATURE_webengine_system_libpng=OFF"]
        else:
            self.subinfo.options.configure.args += ["-DQT_FEATURE_webengine_system_libpng=ON"]

        if CraftCore.compiler.compiler.isMSVC and CraftVersion(self.buildTarget) >= CraftVersion("6.6.0"):
            self.subinfo.options.configure.args += ["-DQT_FEATURE_webengine_system_zlib=OFF"]
        else:
            self.subinfo.options.configure.args += ["-DQT_FEATURE_webengine_system_zlib=ON"]

    def _getEnv(self):
        env = {}
        # webengine requires enormous amounts of ram
        env["QTWEBENGINE_GN_THREADS"] = self.subinfo.options.make.parallelMakeJobs
        env["NINJAFLAGS"] = f"-j{self.subinfo.options.make.parallelMakeJobs}"
        if CraftCore.compiler.platform.isWindows:
            env["PATH"] = os.pathsep.join(
                str(x)
                for x in [
                    # shims in here might use relative paths to dev-utils
                    CraftShortPath(CraftCore.standardDirs.craftRoot() / "dev-utils").shortPath / "bin",
                    # clang-cl looks for its headers in ../lib, relative to the path it was started from
                    CraftShortPath(CraftCore.standardDirs.craftRoot()).shortPath / "bin",
                    os.environ["PATH"],
                ]
            )
        elif CraftCore.compiler.platform.isLinux:
            # this build system is broken and ignore ldflags
            env["LD_LIBRARY_PATH"] = CraftCore.standardDirs.craftRoot() / "lib"
        return env

    def configure(self):
        if CraftPackageObject.get("libs/protobuf").isInstalled:
            raise BlueprintException("qtwebengine does clash with our system protobuf, please remove libs/protobuf before building qtwebengine", self.package)

        with utils.ScopedEnv(self._getEnv()):
            return super().configure()

    def make(self):
        with utils.ScopedEnv(self._getEnv()):
            return super().make()

    def install(self):
        if not super().install():
            return False

        if CraftCore.compiler.platform.isWindows and os.path.isdir(self.imageDir() / "resources"):
            # move webengine resource files into location where they will still be found after deplyoment
            # see https://doc.qt.io/qt-6/qtwebengine-deploying.html for lookup rules
            if not utils.mergeTree(self.imageDir() / "resources", self.imageDir() / "bin"):
                return False

        return True
