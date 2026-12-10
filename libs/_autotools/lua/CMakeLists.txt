# SPDX-FileCopyrightText: 2026 Hannah von Reth <vonreth@kde.org>
# SPDX-License-Identifier: BSD-2-Clause

cmake_minimum_required(VERSION 3.18)

file(STRINGS src/lua.h LUA_VERSION_DEFINES REGEX "^#define[ \t]+LUA_VERSION_(MAJOR|MINOR|RELEASE)_N[ \t]+[0-9]+")
foreach(part MAJOR MINOR RELEASE)
    string(REGEX REPLACE ".*LUA_VERSION_${part}_N[ \t]+([0-9]+).*" "\\1" LUA_VERSION_${part} "${LUA_VERSION_DEFINES}")
endforeach()

project(lua VERSION ${LUA_VERSION_MAJOR}.${LUA_VERSION_MINOR}.${LUA_VERSION_RELEASE} LANGUAGES C)

include(GNUInstallDirs)

set(LUA_SOURCES
    lapi lcode lctype ldebug ldo ldump lfunc lgc llex lmem lobject lopcodes lparser lstate lstring ltable ltm lundump lvm lzio
    lauxlib lbaselib lcorolib ldblib liolib lmathlib loadlib loslib lstrlib ltablib lutf8lib linit
)
list(TRANSFORM LUA_SOURCES PREPEND src/)
list(TRANSFORM LUA_SOURCES APPEND .c)

if(APPLE)
    set(LUA_PLATFORM_DEFINES LUA_USE_POSIX LUA_USE_DLOPEN)
elseif(UNIX)
    set(LUA_PLATFORM_DEFINES LUA_USE_LINUX)
    set(LUA_PLATFORM_LIBS m ${CMAKE_DL_LIBS})
    list(TRANSFORM LUA_PLATFORM_LIBS PREPEND -l OUTPUT_VARIABLE LUA_PC_LIBS_PRIVATE)
    list(JOIN LUA_PC_LIBS_PRIVATE " " LUA_PC_LIBS_PRIVATE)
endif()

add_library(liblua SHARED ${LUA_SOURCES})
target_compile_definitions(liblua PUBLIC ${LUA_PLATFORM_DEFINES} $<$<BOOL:${WIN32}>:LUA_BUILD_AS_DLL>)
target_link_libraries(liblua PRIVATE ${LUA_PLATFORM_LIBS})
target_include_directories(liblua PUBLIC $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/src>)
if(WIN32)
    set(LUA_LIBRARY_NAME lua${PROJECT_VERSION_MAJOR}${PROJECT_VERSION_MINOR})
    set_target_properties(liblua PROPERTIES OUTPUT_NAME ${LUA_LIBRARY_NAME} PREFIX "")
else()
    set(LUA_LIBRARY_NAME lua)
    set_target_properties(liblua PROPERTIES
        OUTPUT_NAME ${LUA_LIBRARY_NAME}
        VERSION ${PROJECT_VERSION}
        SOVERSION ${PROJECT_VERSION_MAJOR}.${PROJECT_VERSION_MINOR}
    )
endif()

add_executable(lua src/lua.c)
target_link_libraries(lua PRIVATE liblua)
if(UNIX AND NOT APPLE)
    target_link_options(lua PRIVATE -Wl,-E)
endif()

add_executable(luac src/luac.c ${LUA_SOURCES})
target_compile_definitions(luac PRIVATE ${LUA_PLATFORM_DEFINES})
target_link_libraries(luac PRIVATE ${LUA_PLATFORM_LIBS})

install(TARGETS liblua lua luac
    RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
    LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
    ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR}
)
install(FILES src/lua.h src/luaconf.h src/lualib.h src/lauxlib.h src/lua.hpp DESTINATION ${CMAKE_INSTALL_INCLUDEDIR})
install(FILES doc/lua.1 doc/luac.1 DESTINATION ${CMAKE_INSTALL_MANDIR}/man1)

file(CONFIGURE OUTPUT lua.pc @ONLY CONTENT [[
prefix=${pcfiledir}/../..
libdir=${prefix}/@CMAKE_INSTALL_LIBDIR@
includedir=${prefix}/@CMAKE_INSTALL_INCLUDEDIR@

Name: Lua
Description: An Extensible Extension Language
Version: @PROJECT_VERSION@
Libs: -L${libdir} -l@LUA_LIBRARY_NAME@
Libs.private: @LUA_PC_LIBS_PRIVATE@
Cflags: -I${includedir}
]])
install(FILES ${CMAKE_CURRENT_BINARY_DIR}/lua.pc DESTINATION ${CMAKE_INSTALL_LIBDIR}/pkgconfig)
install(FILES ${CMAKE_CURRENT_BINARY_DIR}/lua.pc DESTINATION ${CMAKE_INSTALL_LIBDIR}/pkgconfig RENAME lua${PROJECT_VERSION_MAJOR}.${PROJECT_VERSION_MINOR}.pc)
