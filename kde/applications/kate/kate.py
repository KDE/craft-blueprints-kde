from Blueprints.CraftPackageObject import CraftPackageObject
from CraftCore import CraftCore


class Package(CraftPackageObject.get("kde").pattern):
    def createPackage(self):
        self.blacklist_file.append(self.blueprintDir() / "blacklist.txt")
        self.addExecutableFilter(r"(bin|libexec)/(?!(kate|update-mime-database|kioworker)).*")

        self.defines["shortcuts"] = [{"name": "Kate", "target": "bin/kate.exe", "description": self.subinfo.description}]

        # kate icons
        self.defines["icon"] = self.buildDir() / "apps/kate/ICONS_SOURCES.ico"

        # use special windows icons
        self.defines["icon_png"] = self.sourceDir() / "apps/kate/icons/windows/150-apps-kate.png"
        self.defines["icon_png_44"] = self.sourceDir() / "apps/kate/icons/windows/44-apps-kate.png"

        self.defines["registry_hook"] = (
            """WriteRegStr SHCTX "Software\\Classes\\*\\shell\\EditWithKate" "" "Edit with Kate"\n"""
            """WriteRegStr SHCTX "Software\\Classes\\*\\shell\\EditWithKate\\command" "" '"$INSTDIR\\bin\\kate.exe" "%V"'\n"""
        )

        self.defines["mimetypes"] = [
            "text/plain",
            "text/html",
            "text/xml",
            "text/css",
            "text/csv",
            "application/json",
            "application/xml",
            "application/javascript",
        ]
        self.defines["file_types"] = [".txt", ".ini", ".conf", ".cfg", ".cpp", ".hpp", ".py", ".yaml", ".toml", ".log", ".md"]

        self.defines["alias"] = "kate"

        # skip some dependencies we don't need during runtime
        self.ignoredPackages.append("libs/llvm")

        # skip dbus for macOS and Windows, we don't use it there and it only leads to issues
        if not CraftCore.compiler.platform.isLinux:
            self.ignoredPackages.append("libs/dbus")

        return super().createPackage()
