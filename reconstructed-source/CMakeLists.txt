cmake_minimum_required(VERSION 3.27)
project(MobiCoreRecovery VERSION 0.2.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
find_package(Qt6 6.8.3 EXACT REQUIRED COMPONENTS Core Gui Qml Quick QuickControls2 QuickDialogs2)
qt_standard_project_setup(REQUIRES 6.8)

qt_add_executable(MobiCoreRecovery
    desktop/main.cpp
    desktop/licensing/DevLicense.cpp desktop/licensing/DevLicense.h
    desktop/devices/DeviceSessions.cpp desktop/devices/DeviceSessions.h
    desktop/profiles/ProfileStore.cpp desktop/profiles/ProfileStore.h
)

set(qml_files
    Main.qml ConnectView.qml IosConnectPanel.qml IosKeymapEditor.qml
    DesktopKeymapOverlay.qml KeymapInspector.qml ProfileLibrary.qml
    VideoView.qml Theme.qml SettingsModal.qml ProAccessGateView.qml
)
foreach(file IN LISTS qml_files)
    set_source_files_properties(desktop/ui/${file} PROPERTIES QT_RESOURCE_ALIAS ${file})
    list(APPEND qml_sources desktop/ui/${file})
endforeach()
set_source_files_properties(desktop/ui/Theme.qml PROPERTIES QT_QML_SINGLETON_TYPE TRUE)
qt_add_qml_module(MobiCoreRecovery URI MobiCore.Recovery VERSION 1.0 QML_FILES ${qml_sources})
target_link_libraries(MobiCoreRecovery PRIVATE Qt6::Core Qt6::Gui Qt6::Qml Qt6::Quick Qt6::QuickControls2 Qt6::QuickDialogs2)
if(MSVC)
    target_compile_options(MobiCoreRecovery PRIVATE /utf-8 /W4)
endif()
add_custom_command(TARGET MobiCoreRecovery POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E copy_if_different "${CMAKE_CURRENT_SOURCE_DIR}/ios-sidecar/probe_ios.py"
        "$<TARGET_FILE_DIR:MobiCoreRecovery>/probe_ios.py" VERBATIM)

# Accept either an independently installed OpenSSL 3 binary or a verified local copy.
set(MOBICORE_CRYPTO_DLL "" CACHE FILEPATH "Path to libcrypto-3-x64.dll for the development verifier")
if(MOBICORE_CRYPTO_DLL)
    add_custom_command(TARGET MobiCoreRecovery POST_BUILD
        COMMAND ${CMAKE_COMMAND} -E copy_if_different "${MOBICORE_CRYPTO_DLL}"
            "$<TARGET_FILE_DIR:MobiCoreRecovery>/libcrypto-3-x64.dll" VERBATIM)
endif()

include(CTest)
if(BUILD_TESTING)
    find_package(Python3 3.11 REQUIRED COMPONENTS Interpreter)
    add_test(NAME recovery.integration COMMAND ${Python3_EXECUTABLE}
        ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_recovery.py $<TARGET_FILE:MobiCoreRecovery> $<TARGET_FILE_DIR:Qt6::Core>)
    set_tests_properties(recovery.integration PROPERTIES TIMEOUT 90)
endif()

include(GNUInstallDirs)
install(TARGETS MobiCoreRecovery RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR})
install(FILES ios-sidecar/probe_ios.py DESTINATION ${CMAKE_INSTALL_BINDIR})
if(MOBICORE_CRYPTO_DLL)
    install(FILES "${MOBICORE_CRYPTO_DLL}" DESTINATION ${CMAKE_INSTALL_BINDIR} RENAME libcrypto-3-x64.dll)
endif()
qt_generate_deploy_qml_app_script(TARGET MobiCoreRecovery OUTPUT_SCRIPT deploy_script NO_UNSUPPORTED_PLATFORM_ERROR)
install(SCRIPT ${deploy_script})
