import info
from Blueprints.CraftPackageObject import CraftPackageObject
from CraftCore import CraftCore


class subinfo(info.infoclass):
    def setTargets(self):
        self.versionInfo.setDefaultValues()
        for ver in ["6.6.0", "6.6.1"]:
            self.patchToApply[ver] = [("qtmultimedia-android-suspend-crash-fix.diff", 1)]
        for ver in ["6.6.2", "6.6.3", "6.7.0"]:
            self.patchToApply[ver] = [("change-551770-backport.diff", 1)]
        if CraftCore.compiler.platform.isAndroid:
            self.patchToApply["6.11.2"] = [("qtmultimedia-android-rhi-removal-revert.patch", 1)]
        self.patchLevel["6.6.0"] = 4
        self.patchLevel["6.6.1"] = 1
        self.patchLevel["6.6.2"] = 1
        self.patchLevel["6.6.3"] = 1
        self.patchLevel["6.11.2"] = 1

    def registerOptions(self):
        self.options.dynamic.registerOption("buildWithFfmpegOnAndroid", False)

    def setDependencies(self):
        self.runtimeDependencies["libs/qt6/qtbase"] = None
        self.runtimeDependencies["libs/qt6/qtdeclarative"] = None
        self.runtimeDependencies["libs/qt6/qtshadertools"] = None
        self.runtimeDependencies["libs/pulseaudio"] = None
        if not CraftCore.compiler.platform.isAndroid or self.options.dynamic.buildWithFfmpegOnAndroid:
            self.runtimeDependencies["libs/ffmpeg"] = None


class Package(CraftPackageObject.get("libs/qt6").pattern):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if CraftCore.compiler.platform.isLinux:
            self.subinfo.options.configure.args += ["-DQT_FEATURE_pulseaudio=ON"]
        if CraftCore.compiler.platform.isAndroid:
            if self.subinfo.options.dynamic.buildWithFfmpegOnAndroid:
                self.subinfo.options.configure.args += ["-DQT_FEATURE_ffmpeg=ON"]
            else:
                self.subinfo.options.configure.args += ["-DQT_FEATURE_ffmpeg=OFF"]
