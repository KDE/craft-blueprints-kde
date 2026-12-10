import info
from Package.CMakePackageBase import CMakePackageBase


class subinfo(info.infoclass):
    def setTargets(self):
        self.svnTargets["master"] = "https://github.com/witwall/mman-win32.git"
        self.svnTargets["780b16c"] = "https://github.com/witwall/mman-win32.git||780b16cdbc8e845eaa2bef3baf762011f6a7036d"
        self.patchToApply["780b16c"] = [("mman-780b16c-msvc-bool.diff", 1)]
        self.description = "A light implementation of the mmap functions for Windows."
        self.defaultTarget = "780b16c"

    def setDependencies(self):
        self.runtimeDependencies["virtual/base"] = None


class Package(CMakePackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.args += ["-DCMAKE_POLICY_VERSION_MINIMUM=3.5"]
