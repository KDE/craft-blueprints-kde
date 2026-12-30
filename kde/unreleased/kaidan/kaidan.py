import info
from CraftCore import CraftCore
from Package.CMakePackageBase import CMakePackageBase


class subinfo(info.infoclass):
    def setTargets(self):
        self.displayName = "Kaidan"
        self.description = "Modern chat app for every device"
        self.webpage = "https://www.kaidan.im/"
        self.svnTargets["master"] = "https://invent.kde.org/network/kaidan.git"
        self.defaultTarget = "master"

    def setDependencies(self):
        self.runtimeDependencies["kde/frameworks/tier1/kirigami"] = None
        self.runtimeDependencies["kde/frameworks/tier1/kitemmodels"] = None
        self.runtimeDependencies["kde/frameworks/tier1/prison"] = None
        self.runtimeDependencies["kde/frameworks/tier3/kio"] = None
        self.runtimeDependencies["kde/frameworks/tier3/knotifications"] = None
        self.runtimeDependencies["kde/libs/kquickimageeditor"] = None
        self.runtimeDependencies["kde/unreleased/kirigami-addons"] = None
        self.runtimeDependencies["libs/gstreamer"] = None
        # GStreamer plugins used for calls
        self.runtimeDependencies["libs/gst-plugins-bad"] = None
        self.runtimeDependencies["libs/gst-plugins-base"] = None
        self.runtimeDependencies["libs/gst-plugins-good"] = None
        self.runtimeDependencies["libs/icu"] = None
        self.runtimeDependencies["libs/qt/qtbase"] = None
        self.runtimeDependencies["libs/qt/qtdeclarative"] = None
        self.runtimeDependencies["libs/qt/qtlocation"] = None
        self.runtimeDependencies["libs/qt/qtmultimedia"] = None
        self.runtimeDependencies["libs/qt/qtsvg"] = None
        self.runtimeDependencies["libs/qt6/qtpositioning"] = None
        self.runtimeDependencies["libs/zxing-cpp"] = None
        self.runtimeDependencies["qt-libs/qtkeychain"] = None
        self.runtimeDependencies["qt-libs/qxmpp"] = None

        if not CraftCore.compiler.platform.isAndroid:
            self.runtimeDependencies["kde/frameworks/tier1/breeze-icons"] = None
            self.runtimeDependencies["kde/frameworks/tier2/kcrash"] = None
            self.runtimeDependencies["kde/frameworks/tier3/qqc2-desktop-style"] = None
            self.runtimeDependencies["kde/plasma/breeze"] = None
            # H.264 for video calls, x264 is not available on Android
            self.runtimeDependencies["libs/gst-libav"] = None
            self.runtimeDependencies["libs/gst-plugins-ugly"] = None
            self.runtimeDependencies["libs/kdsingleapplication"] = None


class Package(CMakePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        if CraftCore.compiler.platform.isMacOS:
            # The GStreamer plugins are relocated into Contents/PlugIns/gstreamer when
            # bundling (see libs/gstreamer). Tell Kaidan where to find them, relative to the
            # executable in Contents/MacOS.
            self.subinfo.options.configure.args += ["-DTARGET_GSTREAMER_PLUGINS=../PlugIns/gstreamer"]

    def createPackage(self):
        if CraftCore.compiler.platform.isMacOS:
            self.blacklist_file.append(self.blueprintDir() / "excludelist_mac.txt")
            self.addExecutableFilter(r"(bin|libexec)/(?!(kaidan|update-mime-database|kioworker)).*")

        if CraftCore.compiler.platform.isWindows:
            icon = self.buildDir() / "src/app/kaidan.ico"
            if icon.exists():
                self.defines["icon"] = icon
            # Windows takes the name and icon shown in notifications from the start menu entry with their app ID.
            # KNotifications uses the application name as the app ID.
            self.defines["shortcuts"] = [{"name": "Kaidan", "target": "bin/kaidan.exe", "appId": "kaidan"}]
            # open XMPP URIs with Kaidan
            self.defines["registry_hook"] = (
                """WriteRegStr SHCTX "Software\\Classes\\xmpp" "" "URL:XMPP"\n"""
                """WriteRegStr SHCTX "Software\\Classes\\xmpp" "URL Protocol" ""\n"""
                """WriteRegStr SHCTX "Software\\Classes\\xmpp\\DefaultIcon" "" "$INSTDIR\\bin\\kaidan.exe,0"\n"""
                """WriteRegStr SHCTX "Software\\Classes\\xmpp\\shell\\open\\command" "" '"$INSTDIR\\bin\\kaidan.exe" "%1"'\n"""
            )

        return super().createPackage()
