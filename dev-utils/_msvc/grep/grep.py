import info
import utils
from Package.BinaryPackageBase import BinaryPackageBase
from VersionInfo import VersionInfo


class subinfo(info.infoclass):
    def setTargets(self):
        version = VersionInfo(subinfo=self, fileName=self.parent.package.blueprintRoot / "libs/_msvc/version.ini").defaultTarget()
        self.addCachedBuild(f"https://files.kde.org/craft/prebuilt/packages/{version}", packageName="dev-utils/_autotools/grep", targetInstallPath="dev-utils")

    def setDependencies(self):
        self.buildDependencies["virtual/base"] = None


class Package(BinaryPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def postInstall(self):
        return utils.createShim(self.imageDir() / "dev-utils/bin/grep.exe", self.installDir() / "bin/grep.exe")
