import info
from CraftCore import CraftCore
from Package.AutoToolsPackageBase import AutoToolsPackageBase
from Utils import CraftHash


class subinfo(info.infoclass):
    def setTargets(self):
        for ver in ["2.4.45", "2.5.16", "2.6.6", "2.6.10", "2.6.16"]:
            self.targets[ver] = f"https://www.openldap.org/software/download/OpenLDAP/openldap-release/openldap-{ver}.tgz"
            self.targetInstSrc[ver] = f"openldap-{ver}"

        self.svnTargets["master"] = "https://git.openldap.org/openldap/openldap.git"

        self.patchToApply["2.4.45"] = [
            ("openldap-2.4.45-20231209.diff", 1)
        ]  # https://gitweb.gentoo.org/repo/gentoo.git/tree/net-nds/openldap/openldap-2.4.59-r2.ebuild#n380
        self.patchToApply["2.6.10"] = [
            # https://github.com/microsoft/vcpkg/tree/d1ff36c6520ee43f1a656c03cd6425c2974a449e/ports/openldap
            ("cyrus-sasl.diff", 1),
            ("openssl.patch", 1),
            ("no-openssl-version-check.diff", 1),
            ("autotools_is_awesome.diff", 1),
        ]
        self.patchToApply["2.6.16"] = list(self.patchToApply["2.6.10"])
        self.patchToApply["2.6.16"] += [("openldap-2.6.16-bundled-lmdb.diff", 1)]
        if CraftCore.compiler.platform.isWindows:
            self.patchToApply["2.6.16"] += [("openldap-2.6.16-20261204.diff", 1), ("openldap-2.6.16-windows-cert-store.diff", 1)]

        self.targetDigests["2.4.45"] = (["cdd6cffdebcd95161a73305ec13fc7a78e9707b46ca9f84fb897cd5626df3824"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["2.5.16"] = (["546ba591822e8bb0e467d40c4d4a30f89d937c3a507fe83a578f582f6a211327"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["2.6.6"] = (["082e998cf542984d43634442dbe11da860759e510907152ea579bdc42fe39ea0"], CraftHash.HashAlgorithm.SHA256)
        self.targetDigests["2.6.10"] = (
            ["18129ad9a385457941e3203de5f130fe2571701abf24592c5beffb01361aae3182c196b2cd48ffeecb792b9b0e5f82c8d92445a7ec63819084757bdedba63b20"],
            CraftHash.HashAlgorithm.SHA512,
        )
        self.targetDigests["2.6.16"] = (["8d8452bc3f56aa7a392c62dd377733f83d1314eed6c52fe44028439a3bb4df18"], CraftHash.HashAlgorithm.SHA256)

        self.description = "an open source implementation of the Lightweight Directory Access Protocol"

        self.patchLevel["2.4.45"] = 1
        self.patchLevel["2.6.10"] = 1
        self.patchLevel["2.6.16"] = 3
        self.defaultTarget = "2.6.16"

    def setDependencies(self):
        if not CraftCore.compiler.platform.isWindows:
            self.buildDependencies["libs/groff"] = None
        else:
            self.buildDependencies["dev-utils/msys"] = None
            self.runtimeDependencies["libs/pcre2"] = None
        self.runtimeDependencies["virtual/base"] = None
        self.runtimeDependencies["libs/cyrus-sasl"] = None
        self.runtimeDependencies["libs/openssl"] = None


class Package(AutoToolsPackageBase):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.subinfo.options.configure.args += ["--with-tls=openssl", "--without-systemd"]
        if CraftCore.compiler.platform.isWindows:
            self.subinfo.options.configure.args += ["--disable-slapd", "--enable-dynamic"]
        if CraftCore.compiler.compiler.isMSVC:
            self.shell.useMSVCCompatEnv = True
            self.subinfo.options.configure.args += [
                "LIBS=-lws2_32",
                "ac_cv_func_memcpy=yes",
                "ac_cv_func_memmove=yes",
                "ac_cv_func_snprintf=yes",
                "ac_cv_func_vsnprintf=yes",
            ]
            self.subinfo.options.configure.cflags += " -Dstrcasecmp=_stricmp -Dstrncasecmp=_strnicmp"
        if CraftCore.compiler.compiler.isMinGW:
            self.subinfo.options.configure.args += ["--without-cyrus_sasl"]
        else:
            self.subinfo.options.configure.args += ["--with-cyrus_sasl"]
