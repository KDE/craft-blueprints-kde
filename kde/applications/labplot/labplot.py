# SPDX-License-Identifier: BSD-2-Clause
# SPDX-FileCopyrightText: 2025 Stefan Gerlach <stefan.gerlach@uni.kn>

import glob
import os
import shutil
import subprocess

import utils

import info
from Blueprints.CraftPackageObject import CraftPackageObject
from Blueprints.CraftVersion import CraftVersion
from CraftCore import CraftCore
from CraftOS.osutils import OsUtils
from Package.CMakePackageBase import CMakePackageBase
from Packager.AppImagePackager import AppImagePackager
from Packager.AppxPackager import AppxPackager
from Packager.NullsoftInstallerPackager import NullsoftInstallerPackager


class subinfo(info.infoclass):
    def setTargets(self):
        self.versionInfo.setDefaultValues()
        self.description = "A FREE, open-source and cross-platform Data Visualization and Analysis software accessible to everyone"
        self.webpage = "https://labplot.org/"
        self.displayName = "LabPlot"

        for ver in ["2.9.0"]:
            self.targets[ver] = "https://download.kde.org/stable/labplot/%s/labplot-%s.tar.xz" % (ver, ver)
        for ver in ["2.10.0", "2.10.1", "2.11.1", "2.12.0", "2.12.1", "3.0.0"]:
            self.targets[ver] = "https://download.kde.org/stable/labplot/labplot-%s.tar.xz" % ver
        for ver in ["2.9.0", "2.10.0", "2.10.1", "2.11.1", "2.12.0", "2.12.1", "3.0.0"]:
            self.targetInstSrc[ver] = "labplot-%s" % ver
        # beta versions
        # for ver in ["2.8.99"]:
        #    self.targets[ver] = "https://download.kde.org/stable/labplot/2.9.0/labplot-2.9.0-beta.tar.xz"
        #    self.targetInstSrc[ver] = "labplot-2.9.0-beta"

        self.patchToApply["2.9.0"] = [("labplot-2.9.0.patch", 1)]
        self.patchLevel["2.9.0"] = 1
        self.patchToApply["2.12.1"] = [("labplot-2.12.1.patch", 1)]
        self.patchLevel["2.12.1"] = 1

        self.defaultTarget = "3.0.0"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None
        self.buildDependencies["kde/frameworks/extra-cmake-modules"] = None
        self.runtimeDependencies["libs/gsl"] = None
        self.runtimeDependencies["libs/zlib"] = None
        self.runtimeDependencies["libs/libzip"] = None
        self.runtimeDependencies["libs/liblz4"] = None
        # netcdf installation is broken for MSVC atm
        if not CraftCore.compiler.compiler.isMSVC:
            self.runtimeDependencies["libs/netcdf"] = None
        self.runtimeDependencies["libs/hdf5"] = None
        self.runtimeDependencies["libs/orcus"] = None
        self.runtimeDependencies["libs/cfitsio"] = None
        self.runtimeDependencies["libs/libfftw"] = None
        self.runtimeDependencies["libs/arrow"] = None

        if CraftCore.compiler.platform.isMacOS:
            self.runtimeDependencies["libs/expat"] = None
            self.runtimeDependencies["libs/webp"] = None

        self.runtimeDependencies["kde/applications/cantor"] = None
        self.runtimeDependencies["libs/qt6/qtserialport"] = None
        self.runtimeDependencies["libs/qt6/qtmqtt"] = None
        self.runtimeDependencies["kde/frameworks/tier1/breeze-icons"] = None
        self.runtimeDependencies["kde/frameworks/tier1/karchive"] = None
        self.runtimeDependencies["kde/frameworks/tier1/kconfig"] = None
        self.runtimeDependencies["kde/frameworks/tier1/ki18n"] = None
        self.runtimeDependencies["kde/frameworks/tier1/kcoreaddons"] = None
        self.runtimeDependencies["kde/frameworks/tier1/syntax-highlighting"] = None
        self.runtimeDependencies["kde/frameworks/tier1/kuserfeedback"] = None
        self.runtimeDependencies["kde/frameworks/tier2/kcrash"] = None
        self.runtimeDependencies["kde/frameworks/tier3/kiconthemes"] = None
        self.runtimeDependencies["kde/plasma/breeze"] = None
        self.runtimeDependencies["qt-libs/poppler"] = None
        self.runtimeDependencies["libs/matio"] = None
        self.runtimeDependencies["libs/discount"] = None
        if CraftCore.compiler.platform.isWindows:
            self.runtimeDependencies["libs/qt6/qtwebsockets"] = None
        # required on macOS currently
        self.runtimeDependencies["libs/readstat"] = None
        if self.buildTarget == "master" or self.buildTarget > CraftVersion("2.10.1"):
            self.runtimeDependencies["libs/eigen3"] = None
            # optional dep, but needs more ressources
            # self.runtimeDependencies["kde/frameworks/tier3/purpose"] = None
        # needed by packager
        self.runtimeDependencies["libs/brotli"] = None
        self.runtimeDependencies["libs/boost"] = None
        self.runtimeDependencies["libs/ixion"] = None
        self.runtimeDependencies["python-modules/pyside6"] = None
        if CraftCore.compiler.platform.isMacOS:
            self.runtimeDependencies["libs/libpng"] = None
            self.runtimeDependencies["kde/frameworks/tier3/ktexteditor"] = None
            self.buildDependencies["python-modules/build"] = None


class Package(CMakePackageBase):
    # Define the inimal PySide6 files needed for pylabplot runtime
    PYSIDE6_REQUIRED_PYFILES = ["__init__.py", "_config.py", "_git_pyside_version.py"]
    PYSIDE6_REQUIRED_MODULES = ["QtCore", "QtGui", "QtWidgets"]

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.args += ["-DLOCAL_DBC_PARSER=ON", "-DLOCAL_VECTOR_BLF=ON", "-DENABLE_TESTS=OFF"]
        self.subinfo.options.configure.args += [f"-DPython3_ROOT_DIR={CraftCore.standardDirs.craftRoot()}"]
        if CraftCore.compiler.platform.isMacOS:
            # readstat fails with ninja
            self.supportsNinja = False
            # cerf.h is not found when using libcerf from ports
            self.subinfo.options.configure.args += ["-DENABLE_LIBCERF=OFF"]
            # eigen/Sparse not found in gitlab builds
            self.subinfo.options.configure.args += ["-DENABLE_EIGEN3=OFF"]

        # to find mdds and ixion header
        ixion_version = CraftPackageObject.get("libs/ixion").instance.version
        ixion_suffix = ".".join(ixion_version.split(".")[:2])
        orcus_version = CraftPackageObject.get("libs/orcus").instance.version
        orcus_suffix = ".".join(orcus_version.split(".")[:2])
        self.subinfo.options.configure.args += [
            f"-DIxion_INCLUDE_DIR={OsUtils.toUnixPath(CraftCore.standardDirs.craftRoot())}/include/ixion-{ixion_suffix}",
            f"-DOrcus_INCLUDE_DIR={OsUtils.toUnixPath(CraftCore.standardDirs.craftRoot())}/include/orcus-{orcus_suffix}",
        ]
        if CraftCore.compiler.compiler.isMSVC:
            boost_version = CraftPackageObject.get("libs/boost").instance.version
            boost_suffix = "_".join(boost_version.split(".")[:2])
            self.subinfo.options.configure.args += f'-DCMAKE_CXX_FLAGS="-I{OsUtils.toUnixPath(CraftCore.standardDirs.craftRoot())}/include/boost-{boost_suffix} -EHsc"'

    # required on macOS to find type_traits
    def _getEnv(self):
        env = {}
        if not CraftCore.compiler.platform.isMacOS:
            return env
        sdk = subprocess.check_output(["xcrun", "--show-sdk-path"], text=True).strip()
        env["SDKROOT"] = sdk
        # Find Python site-packages dynamically
        pythonSitePackages = glob.glob(os.path.join(CraftCore.standardDirs.craftRoot(), "lib/python*/site-packages"))
        if pythonSitePackages:
            env["PYTHONPATH"] = pythonSitePackages[0]
        return env

    def configure(self):
        # create missing Qt header paths for shiboken6 on macOS
        if CraftCore.compiler.platform.isMacOS:
            for subpath in ["QtCore", "QtGui", "QtWidgets"]:
                if not os.path.exists(CraftCore.standardDirs.craftRoot() / "include" / subpath):
                    utils.createSymlink(
                        CraftCore.standardDirs.craftRoot() / "lib" / f"{subpath}.framework" / "Versions/A/Headers",
                        CraftCore.standardDirs.craftRoot() / "include" / subpath,
                        targetIsDirectory=True,
                    )
        with utils.ScopedEnv(self._getEnv()):
            return super().configure()

    def make(self):
        with utils.ScopedEnv(self._getEnv()):
            return super().make()

    def install(self):
        with utils.ScopedEnv(self._getEnv()):
            return super().install()

    def createPackage(self):
        self.defines["appname"] = "LabPlot"
        # org.kde.labplot.desktop for AppImage
        self.defines["desktopFile"] = "labplot"

        self.blacklist_file.append(self.blueprintDir() / "blacklist.txt")
        # Some plugin files break codesigning on macOS, which is picky about file names
        if CraftCore.compiler.platform.isMacOS:
            self.blacklist_file.append(self.blueprintDir() / "blacklist_mac.txt")
        if CraftCore.compiler.platform.isWindows:
            self.blacklist_file.append(self.blueprintDir() / "blacklist_win.txt")
        # Bundle python3 for all packaged distributions (Windows, macOS, AppImage, Flatpak)
        self.addExecutableFilter(r"(bin|libexec)/(?!(labplot|cantor_|QtWebEngineProcess|python3)).*")

        self.defines["website"] = "https://labplot.org/"
        self.defines["executable"] = "bin\\labplot.exe"
        self.defines["shortcuts"] = [{"name": "LabPlot", "target": "bin/labplot.exe", "description": self.subinfo.description, "icon": "$INSTDIR\\labplot.ico"}]
        self.defines["icon"] = self.blueprintDir() / "labplot.ico"
        self.defines["icon_png"] = self.sourceDir() / "icons/150-apps-labplot.png"
        self.defines["icon_png_44"] = self.sourceDir() / "icons/44-apps-labplot.png"
        self.defines["icon_png_310"] = self.sourceDir() / "icons/310-apps-labplot.png"

        # see NullsoftInstaller.nsi and NullsoftInstallerPackager.py
        if isinstance(self, NullsoftInstallerPackager):
            # register application and .lml file type
            self.defines["registry_hook"] = (
                """WriteRegStr SHCTX "Software\\Classes\\.lml" "" "LabPlot"\n"""
                """WriteRegStr SHCTX "Software\\Classes\\LabPlot" "" "LabPlot project"\n"""
                """WriteRegStr SHCTX "Software\\Classes\\LabPlot\\DefaultIcon" "" "$INSTDIR\\bin\\data\\labplot\\application-x-labplot.ico"\n"""
                """WriteRegStr SHCTX "Software\\Classes\\LabPlot\\shell" "" "open"\n"""
                """WriteRegStr SHCTX "Software\\Classes\\LabPlot\\shell\\open\\command" "" '"$INSTDIR\\bin\\labplot.exe" "%1"'\n"""
            )

            # remove old version if exists
            self.defines["preInstallHook"] = r"""
                Exec "$INSTDIR\unins000.exe"
                """

            # add option for desktop shortcut (see kdeconnect-kde.py) and update file associations
            # SHChangeNotify(SHCNE_ASSOCCHANGED,SHCNF_FLUSH,0,0)
            # SHCNE_ASSOCCHANGED = 0x08000000, SHCNF_IDLIST = 0, SHCNF_FLUSH = 0x1000, SHCNF_FLUSHNOWAIT = 0x2000
            self.defines["sections"] = r"""
                Section "Desktop Shortcut"
                        CreateShortCut "$DESKTOP\\@{productname}.lnk" "$INSTDIR\\bin\\@{appname}.exe"
                SectionEnd
                Section "Update new .lml file type"
                        System::Call "shell32::SHChangeNotify(i,i,i,i) (0x08000000, 0x1000, 0, 0)"
                SectionEnd
                """
            self.defines["un_sections"] = r"""
                Section "Un.Remove Shortcuts"
                    Delete "$DESKTOP\\@{productname}.lnk"
                SectionEnd
                """

        if isinstance(self, AppxPackager):
            self.defines["display_name"] = "LabPlot"
        else:
            self.defines["mimetypes"] = ["application/x-labplot"]
        self.defines["file_types"] = [".lml"]

        self.ignoredPackages.append("binary/r-base")
        self.ignoredPackages.append("libs/sdl2")
        # AppImage requires several libs; video codecs and LLVM not needed elsewhere
        if not CraftCore.compiler.platform.isLinux or not isinstance(self, AppImagePackager):
            self.ignoredPackages.append("libs/aom")
            self.ignoredPackages.append("libs/dav1d")
            self.ignoredPackages.append("libs/ffmpeg")
            self.ignoredPackages.append("libs/svtav1")
            self.ignoredPackages.append("libs/x265")
            self.ignoredPackages.append("libs/qt6/qtshadertools")
            self.ignoredPackages.append("libs/llvm")
        # skip dbus for macOS and Windows, we don't use it there and it only leads to issues
        if not CraftCore.compiler.platform.isLinux:
            self.ignoredPackages.append("libs/dbus")

        return super().createPackage()

    def preArchive(self):
        # Windows: Bundle Python stdlib and packages for Python scripting
        # Done in preArchive() so files aren't filtered out during packaging
        # Structure: bin/python3.exe, bin/python311.dll, bin/Lib/, bin/DLLs/
        if CraftCore.compiler.platform.isWindows:
            craftRoot = CraftCore.standardDirs.craftRoot()
            archiveDir = self.archiveDir()
            destBin = archiveDir / "bin"

            # Exclude large unnecessary stdlib directories
            def _excludeStdlib(d, files):
                excludes = {
                    "test",
                    "tests",
                    "idlelib",
                    "tkinter",
                    "turtledemo",
                    "lib2to3",
                    "ensurepip",
                    "distutils",
                    "site-packages",
                    "__pycache__",
                    "unittest",
                    "pydoc_data",
                    "curses",
                    "venv",
                    "lib-dynload",
                }  # DLLs/ has Windows extensions separately
                return [f for f in files if f in excludes]

            # Copy Python stdlib to bin/Lib/
            srcLib = craftRoot / "bin" / "Lib"
            destLib = destBin / "Lib"
            CraftCore.log.info(f"preArchive: Python stdlib srcLib={srcLib}, exists={srcLib.exists()}")
            if srcLib.exists():
                encInit = srcLib / "encodings" / "__init__.py"
                CraftCore.log.info(f"preArchive: encodings/__init__.py exists={encInit.exists()}")
                shutil.copytree(srcLib, destLib, dirs_exist_ok=True, ignore=_excludeStdlib)
                CraftCore.log.info("preArchive: Copied Python stdlib to bin/Lib/")
                destEncInit = destLib / "encodings" / "__init__.py"
                CraftCore.log.info(f"preArchive: dest encodings/__init__.py exists={destEncInit.exists()}")

            # Copy Python extension modules to bin/DLLs/
            srcDLLs = craftRoot / "bin" / "DLLs"
            destDLLs = destBin / "DLLs"
            if srcDLLs.exists():
                shutil.copytree(srcDLLs, destDLLs, dirs_exist_ok=True)
                CraftCore.log.info("preArchive: Copied Python DLLs to bin/DLLs/")

            # Copy PySide6 and shiboken6 packages to bin/Lib/site-packages/
            # PySide6 6.12 installs to bin/Lib/site-packages on Windows
            sitePackages = craftRoot / "bin" / "Lib" / "site-packages"
            pysideDir = sitePackages / "PySide6"
            shibokenDir = sitePackages / "shiboken6"
            destSitePackages = destLib / "site-packages"

            # Copy only required PySide6 files - not the entire package
            destPyside = destSitePackages / "PySide6"
            if pysideDir.exists():
                os.makedirs(destPyside, exist_ok=True)

                # Required Python files
                for pyfile in self.PYSIDE6_REQUIRED_PYFILES:
                    src = pysideDir / pyfile
                    if src.exists():
                        shutil.copy2(src, destPyside / pyfile)

                # Required .pyd modules (Qt bindings) - only what pylabplot needs
                for mod in self.PYSIDE6_REQUIRED_MODULES:
                    for ext in [".pyd", ".pyi"]:
                        src = pysideDir / f"{mod}{ext}"
                        if src.exists():
                            shutil.copy2(src, destPyside / f"{mod}{ext}")

                # The main PySide6 runtime DLL
                src = pysideDir / "pyside6.abi3.dll"
                if src.exists():
                    shutil.copy2(src, destPyside / "pyside6.abi3.dll")

                CraftCore.log.info("preArchive: Copied PySide6 (minimal) to bin/Lib/site-packages/")

            # Copy shiboken6 package - must include __init__.py for Python import
            destShiboken = destSitePackages / "shiboken6"
            CraftCore.log.info(f"preArchive: shibokenDir={shibokenDir}, exists={shibokenDir.exists()}")
            if shibokenDir.exists():
                shibokenInit = shibokenDir / "__init__.py"
                CraftCore.log.info(f"preArchive: shiboken6 __init__.py exists={shibokenInit.exists()}")
                if destShiboken.exists():
                    shutil.rmtree(destShiboken)
                shutil.copytree(shibokenDir, destShiboken, ignore=shutil.ignore_patterns("include", "lib", "*.dylib"))
                CraftCore.log.info("preArchive: Copied shiboken6 to bin/Lib/site-packages/")
                destShibokenInit = destShiboken / "__init__.py"
                CraftCore.log.info(f"preArchive: dest shiboken6 __init__.py exists={destShibokenInit.exists()}")

            # Copy PySide6 and Shiboken ABI3 DLLs to bin/ for DLL loading at runtime
            for dll in ["pyside6.abi3.dll", "shiboken6.abi3.dll"]:
                src = (pysideDir if "pyside" in dll else shibokenDir) / dll
                if src.exists():
                    shutil.copy2(src, destBin / dll)
                    CraftCore.log.info(f"preArchive: Copied {dll} to bin/")

        if CraftCore.compiler.platform.isMacOS and not CraftCore.compiler.architecture.isX86_64:
            defines = self.setDefaults(self.defines)
            appPath = self.getMacAppPath(defines)

            # Remove any pythonX.Y directories that MacDylibBundler wrongly copied to Frameworks
            # (it copies lib/pythonX.Y/site-packages as Frameworks/pythonX.Y/site-packages,
            # which rcodesign tries to treat as a bundle and fails because it lacks Info.plist)
            frameworksDir = appPath / "Contents" / "Frameworks"
            if frameworksDir.exists():
                for item in frameworksDir.iterdir():
                    if item.is_dir() and item.name.startswith("python3."):
                        shutil.rmtree(item)
                        CraftCore.log.info(f"preArchive: Removed {item} (wrong bundler artifact)")

            # Copy entitlements next to .app for signing
            entitlementsSource = self.sourceDir() / "labplot.entitlements"
            if entitlementsSource.exists():
                entitlementsDest = appPath.parent / "labplot.entitlements"
                utils.copyFile(entitlementsSource, entitlementsDest, linkOnly=False)
                CraftCore.log.info(f"Copied entitlements next to .app: {entitlementsDest}")
            else:
                CraftCore.log.warning(f"Entitlements source not found at: {entitlementsSource}")

            # Find the Python version dynamically
            pythonSitePackageLocations = glob.glob(os.path.join(CraftCore.standardDirs.craftRoot(), "lib/python*/site-packages"))
            if not pythonSitePackageLocations:
                CraftCore.log.error("preArchive: No Python site-packages found")
                return False
            pythonSitePackages = pythonSitePackageLocations[0]
            # Extract version from path (e.g., "lib/python3.14/site-packages" -> "3.14")
            pythonVersion = os.path.basename(os.path.dirname(pythonSitePackages)).replace("python", "")
            CraftCore.log.info(f"preArchive: Detected Python version {pythonVersion}")

            pysideLocation = os.path.join(pythonSitePackages, "PySide6")
            shibokenLocation = os.path.join(pythonSitePackages, "shiboken6")

            # Copy dylibs to Frameworks
            utils.copyFile(
                os.path.join(pysideLocation, "libpyside6.abi3.6.12.dylib"),
                os.path.join(appPath, "Contents", "Frameworks", "libpyside6.abi3.6.12.dylib"),
                linkOnly=False,
            )
            utils.copyFile(
                os.path.join(pysideLocation, "libpyside6qml.abi3.6.12.dylib"),
                os.path.join(appPath, "Contents", "Frameworks", "libpyside6qml.abi3.6.12.dylib"),
                linkOnly=False,
            )
            utils.copyFile(
                os.path.join(shibokenLocation, "libshiboken6.abi3.6.12.dylib"),
                os.path.join(appPath, "Contents", "Frameworks", "libshiboken6.abi3.6.12.dylib"),
                linkOnly=False,
            )

            # Copy PySide6/shiboken6 Python packages to Python.framework site-packages
            frameworksSitePackages = os.path.join(appPath, f"Contents/Frameworks/Python.framework/Versions/{pythonVersion}/lib/python{pythonVersion}/site-packages")
            pysidePath = os.path.join(frameworksSitePackages, "PySide6")
            shibokenPath = os.path.join(frameworksSitePackages, "shiboken6")

            # Copy only required PySide6 modules (not all *.so which includes multimedia, 3D, etc.)
            os.makedirs(pysidePath, exist_ok=True)
            for mod in self.PYSIDE6_REQUIRED_MODULES:
                soFile = os.path.join(pysideLocation, f"{mod}.abi3.so")
                if os.path.exists(soFile):
                    utils.copyFile(soFile, pysidePath, linkOnly=False)

            os.makedirs(shibokenPath, exist_ok=True)
            utils.copyFile(os.path.join(shibokenLocation, "Shiboken.abi3.so"), shibokenPath, linkOnly=False)

            # Copy required Python files
            for pyfile in self.PYSIDE6_REQUIRED_PYFILES:
                src = os.path.join(pysideLocation, pyfile)
                if os.path.exists(src):
                    utils.copyFile(src, pysidePath, linkOnly=False)
            utils.copyFile(os.path.join(shibokenLocation, "__init__.py"), shibokenPath, linkOnly=False)

            # Copy Cantor server executables for notebook backends (Python, R)
            for server in ["cantor_pythonserver", "cantor_rserver"]:
                serverSrc = CraftCore.standardDirs.craftRoot() / "Applications" / "KDE" / f"{server}.app" / "Contents" / "MacOS" / server
                serverDest = appPath / "Contents" / "MacOS" / server
                if serverSrc.exists():
                    shutil.copy2(serverSrc, serverDest)
                    CraftCore.log.info(f"preArchive: Copied {server} to {serverDest}")

            # Copy hicolor icons for Cantor backends (pythonbackend, etc.)
            hicolorSrc = CraftCore.standardDirs.craftRoot() / "share" / "icons" / "hicolor"
            hicolorDest = appPath / "Contents" / "Resources" / "icons" / "hicolor"
            if hicolorSrc.exists():
                shutil.copytree(hicolorSrc, hicolorDest, dirs_exist_ok=True)
                CraftCore.log.info(f"preArchive: Copied hicolor icons to {hicolorDest}")
            else:
                CraftCore.log.warning(f"preArchive: hicolor icons not found at {hicolorSrc}")

        return super().preArchive()
