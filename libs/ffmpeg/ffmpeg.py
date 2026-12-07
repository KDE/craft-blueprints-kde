import os

import info
import utils
from Blueprints.CraftVersion import CraftVersion
from CraftCore import CraftCore
from CraftStandardDirs import CraftStandardDirs
from Package.AutoToolsPackageBase import AutoToolsPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        for ver in ["6.1.1", "7.0.1", "7.1", "8.0.1", "8.1.1", "8.1.3", "8.1.4", "9.1"]:
            self.targets[ver] = f"https://ffmpeg.org/releases/ffmpeg-{ver}.tar.bz2"
            self.targetInstSrc[ver] = f"ffmpeg-{ver}"
            self.patchToApply[ver] = []
        self.svnTargets["master"] = "https://git.ffmpeg.org/ffmpeg.git"

        self.targetDigests["6.1.1"] = (["5e3133939a61ef64ac9b47ffd29a5ea6e337a4023ef0ad972094b4da844e3a20"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["7.0.1"] = (["5e77e84b6434d656106fafe3bceccc77176449014f3eba24d33db3fbd0939dc9"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["7.1"] = (["fd59e6160476095082e94150ada5a6032d7dcc282fe38ce682a00c18e7820528"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["8.0.1"] = (["65ff433fab5727fb2dc41f1d508dc60e6192fea44cab2e0301194feee4bcf1d7"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["8.1.1"] = (["b08594a47ca475ddda21c7990d8e9e3ceb5cd74f9709b4b5995b24d11cafa467"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["8.1.3"] = (["f3dff3070372593fe579535a9f03b76ec3600c82b7170f8ff8f5aa6927e18fe2"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["8.1.4"] = (["b8d3569db0adc489e3a0b718fe33e2690be6634c33d8613bad3e64714672913b"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["9.1"] = (["1ba978f21a9cdf3506a98afb6b410f62c42a7225b08952ff437204156dfe7bef"], CraftHash.HashAlgorithm.SHA256)

        if CraftCore.compiler.compiler.isMSVC:
            for ver in self.targets:
                if CraftVersion(ver) < CraftVersion("8.1.0"):
                    self.patchToApply[ver] += [("ffmpeg-4.4-20210413.diff", 1)]
                else:
                    self.patchToApply[ver] += [("ffmpeg-8.1.1-20260608.diff", 1)]

        # https://aur.archlinux.org/cgit/aur.git/tree/040-ffmpeg-add-av_stream_get_first_dts-for-chromium.patch?h=ffmpeg-git
        # This patch is for Chromium (in QtWebEngine), it has the awful requirement for a FFmpeg with add av_stream_get_first_dts
        # This function is not upstreamed and hence requires patching, for more context see eg. https://bugs.gentoo.org/831487
        self.patchToApply["7.1"] += [("040-ffmpeg-add-av_stream_get_first_dts-for-chromium.patch", 1)]

        # Fix rotation metadata lost on transcoding
        # https://code.ffmpeg.org/FFmpeg/FFmpeg/issues/23383
        for ver in ["8.1.1", "8.1.3", "8.1.4"]:
            self.patchToApply[ver] += [("ffmpeg-8.1.1-metadata.diff", 1)]

        self.patchLevel["6.1.1"] = 2
        self.patchLevel["7.1"] = 5
        self.patchLevel["8.0"] = 1
        self.patchLevel["8.1.1"] = 6

        self.description = "A complete, cross-platform solution to record, convert and stream audio and video."
        self.webpage = "https://ffmpeg.org/"
        self.defaultTarget = "9.1"

    def setDependencies(self):
        self.buildDependencies["dev-utils/msys"] = None
        self.buildDependencies["dev-utils/nasm"] = None
        self.buildDependencies["dev-utils/gas-preprocessor"] = None
        self.runtimeDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/zlib"] = None
        self.runtimeDependencies["libs/openssl"] = None
        if not CraftCore.compiler.platform.isAndroid:
            self.runtimeDependencies["libs/liblame"] = None
            self.runtimeDependencies["libs/libopus"] = None
            self.runtimeDependencies["libs/x265"] = None
            self.runtimeDependencies["libs/libvorbis"] = None
            self.runtimeDependencies["libs/libsdl2"] = None
            self.runtimeDependencies["libs/aom"] = None
            self.runtimeDependencies["libs/dav1d"] = None
            self.runtimeDependencies["libs/onevpl"] = None
        if CraftCore.compiler.compiler.isGCCLike:
            if not CraftCore.compiler.platform.isAndroid:
                self.runtimeDependencies["libs/zimg"] = None
        if not CraftCore.compiler.platform.isAndroid:
            self.runtimeDependencies["libs/libass"] = None
            self.runtimeDependencies["libs/libvpx"] = None
            self.runtimeDependencies["libs/webp"] = None
            self.runtimeDependencies["libs/x264"] = None
        if not CraftCore.compiler.platform.isMacOS and not CraftCore.compiler.platform.isAndroid:
            self.buildDependencies["libs/amf"] = None
            self.buildDependencies["libs/nvidia-codecs"] = None
            self.runtimeDependencies["libs/svtav1"] = None
        if CraftCore.compiler.platform.isLinux:
            self.runtimeDependencies["libs/libva"] = None
            self.runtimeDependencies["libs/libvdpau"] = None


class Package(AutoToolsPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.platform = ""
        self._ndkToolchainPath = (
            os.path.join(
                os.environ["ANDROID_NDK"],
                "toolchains/llvm/prebuilt",
                os.environ.get("ANDROID_NDK_HOST", "linux-x86_64"),
                "bin",
            )
            if CraftCore.compiler.platform.isAndroid
            else None
        )
        self.subinfo.options.configure.noDataRootDir = True
        self.subinfo.options.configure.noCacheFile = True
        self.subinfo.options.configure.autoreconf = False
        # with msvc it does not support shadowbuilds
        self.subinfo.options.useShadowBuild = not CraftCore.compiler.compiler.isMSVC

        if not CraftCore.compiler.platform.isAndroid:
            self.subinfo.options.configure.args += ["--enable-libmp3lame", "--enable-libass", "--enable-libvpx"]
        else:
            self.subinfo.options.configure.args += ["--disable-programs"]
        if "CC" in os.environ:
            cc = os.environ["CC"]
            if CraftCore.compiler.platform.isMacOS and not CraftCore.compiler.isHostArchitecture:
                cc = f"{cc} -arch {CraftCore.compiler.architecture.key.name.lower()}"
            self.subinfo.options.configure.args += [f"--cc={cc}"]
        if "CXX" in os.environ:
            cxx = os.environ["CXX"]
            if CraftCore.compiler.platform.isMacOS and not CraftCore.compiler.isHostArchitecture:
                cxx = f"{cxx} -arch {CraftCore.compiler.architecture.key.name.lower()}"
            self.subinfo.options.configure.args += [f"--cxx={cxx}"]

        architecture = CraftCore.compiler.architecture.key.name.lower()
        if CraftCore.compiler.platform.isAndroid:
            if CraftCore.compiler.architecture.isArm64:
                architecture = "aarch64"
                compiler = "aarch64-linux-android"
            elif CraftCore.compiler.architecture.isArm32:
                architecture = "arm"
                compiler = "armv7a-linux-androideabi"
            elif CraftCore.compiler.architecture.isX86_32:
                architecture = "x86"
                compiler = "i686-linux-android"
                self.subinfo.options.configure.args += ["--disable-asm", "--enable-pic"]
            else:
                architecture = CraftCore.compiler.architecture.androidArchitecture
                compiler = f"{CraftCore.compiler.architecture.androidArchitecture}-linux-android"
            self.subinfo.options.configure.args += [f"--cc={self._ndkToolchainPath}/{compiler}{CraftCore.compiler.androidApiLevel()}-clang"]
            self.subinfo.options.configure.args += [f"--cxx={self._ndkToolchainPath}/{compiler}{CraftCore.compiler.androidApiLevel()}-clang++"]
            self.subinfo.options.configure.args += ["--enable-cross-compile", "--target-os=android", "--cross-prefix=llvm-"]
            # needed with NDK r25, otherwise build fails due to not finding vulkan_beta.h
            self.subinfo.options.configure.args += ["--extra-cflags=-DVK_ENABLE_BETA_EXTENSIONS=0"]

        if CraftCore.compiler.platform.isWindows:
            self.subinfo.options.configure.args += ["--enable-dxva2"]
        if CraftCore.compiler.compiler.isMSVC:
            self.subinfo.options.configure.cflags += "-FS"
            self.subinfo.options.configure.cxxflags += "-FS"
            self.subinfo.options.configure.args += ["--toolchain=msvc"]
        elif not CraftCore.compiler.platform.isAndroid:
            self.subinfo.options.configure.args += [
                "--enable-libzimg",
            ]

        self.subinfo.options.configure.args += [
            f"--arch={architecture}",
            "--disable-debug",
            "--disable-doc",
            "--enable-gpl",
            "--enable-version3",
            "--enable-nonfree",
            "--enable-openssl",
            "--disable-xlib",
            f"--{CraftCore.compiler.platform.isLinux.asEnableDisable}-libxcb",
        ]

        if not CraftCore.compiler.platform.isAndroid:
            # This disables H.264/H.265 **encoding** and not decoding (that is handled by avcodec)
            # No one is encoding videos on Android (yet?) and ffmpeg doesn't pick these up properly on Android yet anyway.
            if self.subinfo.options.isActive("libs/x264"):
                self.subinfo.options.configure.args += ["--enable-libx264"]

            if self.subinfo.options.isActive("libs/x265"):
                self.subinfo.options.configure.args += ["--enable-libx265"]
            # vorbis.pc & ogg.pc currently not generated by patch to use CMake
            self.subinfo.options.configure.args += [
                "--enable-libopus",
                "--enable-libvorbis",
                "--enable-libaom",
                "--enable-libdav1d",
                "--enable-libwebp",
            ]

        if CraftCore.compiler.platform.isAndroid:
            # Work around https://github.com/android/ndk/issues/1974 in ndk26.
            # But also Vulkan video decode isn't well supported on Android anyway.
            self.subinfo.options.configure.args += ["--disable-vulkan"]

        if CraftCore.compiler.platform.isMacOS:
            self.subinfo.options.configure.args += ["--enable-rpath", "--install-name-dir=@rpath"]
        elif not CraftCore.compiler.platform.isAndroid and not (CraftCore.compiler.platform.isWindows and CraftCore.compiler.architecture.isArm64):
            self.subinfo.options.configure.args += [
                "--enable-ffnvcodec",
                "--enable-nvdec",
                "--enable-nvenc",
                "--enable-cuvid",
                "--enable-amf",
                "--enable-libsvtav1",
            ]
            if self.subinfo.options.isActive("libs/onevpl"):
                self.subinfo.options.configure.args += ["--enable-libvpl"]

        if CraftCore.compiler.platform.isLinux:
            self.subinfo.options.configure.args += ["--enable-vaapi", "--enable-vdpau"]

    def configure(self):
        if CraftCore.compiler.compiler.isMSVC:
            # ffmpeg >= 9 treats link.exe's LNK4044 warning for -L as a failed link test, LIB already contains the craft root
            self.shell.environment["LDFLAGS"] = " ".join(flag for flag in self.shell.environment["LDFLAGS"].split() if not flag.startswith("-L"))
        with utils.ScopedEnv(self._ffmpegEnv()):
            return super().configure()

    def make(self, dummyBuildType=None):
        with utils.ScopedEnv(self._ffmpegEnv()):
            return super().make()

    def install(self):
        if not super().install():
            return False

        if CraftCore.compiler.platform.isWindows:
            files = ["avcodec", "avdevice", "avfilter", "avformat", "avutil", "postproc", "swresample", "swscale"]
            for file in files:
                file += ".lib"
                src = self.installDir() / "bin" / file
                if os.path.isfile(src):
                    os.rename(src, self.installDir() / "lib" / file)

        return True

    def _ffmpegEnv(self):
        if CraftCore.compiler.compiler.isMSVC:
            return {
                "LIB": f"{os.environ['LIB']};{CraftStandardDirs.craftRoot() / 'lib'}",
                "INCLUDE": f"{os.environ['INCLUDE']};{CraftStandardDirs.craftRoot() / 'include'}",
            }
        if CraftCore.compiler.platform.isAndroid:
            return {"PATH": os.pathsep.join([self._ndkToolchainPath, os.environ["PATH"]])}
        return {}
