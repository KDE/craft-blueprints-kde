from CraftCore import CraftCore
from Package.CMakePackageBase import CMakePackageBase
from Utils.CraftShortPath import CraftShortPath


class Pattern(CMakePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Qt has a silent config step for unknown reasons
        self.subinfo.options.configure.args += ["--log-level=STATUS"]
        # Updating this always needs a corresponding change to the host tools in the CI image!
        if CraftCore.compiler.platform.isAndroid:
            self.subinfo.defaultTarget = "6.11.2"
            # needed for Gradle to work with Qt >= 6.12
            self.subinfo.options.configure.args += ["-DQT_ALLOW_DOWNLOAD=ON"]
        elif CraftCore.compiler.platform.isWindows:
            self.subinfo.options.configure.args += ["-DQT_GENERATE_SBOM=OFF"]

    def workDir(self):
        return CraftShortPath(super().workDir(), CraftShortPath.createSubstShortPath).shortPath
