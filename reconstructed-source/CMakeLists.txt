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
set(original_assets "${CMAKE_CURRENT_SOURCE_DIR}/../recovered-source/resources/desktop/0x25d58f0/0-1/MobiCore")
qt_add_resources(MobiCoreRecovery restored_brand PREFIX /mobicore BASE "${original_assets}"
    FILES "${original_assets}/assets/wordmark_transparent.png"
          "${original_assets}/ui/fonts/BeVietnamPro-Regular.ttf"
          "${original_assets}/ui/fonts/BeVietnamPro-SemiBold.ttf")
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
    find_package(Qt6 6.8.3 EXACT REQUIRED COMPONENTS Test)
    find_package(Python3 3.11 REQUIRED COMPONENTS Interpreter)
    add_test(NAME recovery.integration COMMAND ${Python3_EXECUTABLE}
        ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_recovery.py $<TARGET_FILE:MobiCoreRecovery> $<TARGET_FILE_DIR:Qt6::Core>)
    set_tests_properties(recovery.integration PROPERTIES TIMEOUT 90)
    add_executable(FakeAndroid tests/FakeAndroid.cpp)
    add_executable(AndroidSessionTest tests/AndroidSessionTest.cpp
        desktop/devices/DeviceSessions.cpp desktop/devices/DeviceSessions.h)
    target_link_libraries(AndroidSessionTest PRIVATE Qt6::Core Qt6::Test)
    add_test(NAME recovery.android-session COMMAND AndroidSessionTest)
    set_tests_properties(recovery.android-session PROPERTIES TIMEOUT 20 ENVIRONMENT
        "MOBICORE_TEST_TOOL=$<TARGET_FILE:FakeAndroid>" ENVIRONMENT_MODIFICATION
        "PATH=path_list_prepend:$<TARGET_FILE_DIR:Qt6::Core>")
    if(WIN32)
        add_executable(MobiCoreLoopbackCanary tools/SandboxObserver/LoopbackCanary.cpp)
        target_link_libraries(MobiCoreLoopbackCanary PRIVATE ws2_32)
    endif()
    if(MSVC)
        target_compile_options(AndroidSessionTest PRIVATE /utf-8)
    endif()
endif()

include(GNUInstallDirs)
install(TARGETS MobiCoreRecovery RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR})
install(FILES ios-sidecar/probe_ios.py DESTINATION ${CMAKE_INSTALL_BINDIR})
if(MOBICORE_CRYPTO_DLL)
    install(FILES "${MOBICORE_CRYPTO_DLL}" DESTINATION ${CMAKE_INSTALL_BINDIR} RENAME libcrypto-3-x64.dll)
endif()
# Qt 6.8.3's generated qml deployment script can split an unquoted Windows path.
# Invoke the official deploy tool with a separate, quoted argument for each path.
if(WIN32)
    get_target_property(qmake_executable Qt6::qmake IMPORTED_LOCATION)
    get_filename_component(qt_bin "${qmake_executable}" DIRECTORY)
    get_filename_component(qt_root "${qt_bin}" DIRECTORY)
    find_program(windeployqt_executable windeployqt HINTS "${qt_bin}" REQUIRED NO_DEFAULT_PATH)
    install(CODE "
        execute_process(COMMAND \"${windeployqt_executable}\" --release --no-translations
            --qmldir \"${CMAKE_CURRENT_SOURCE_DIR}/desktop/ui\"
            --qmlimport \"${CMAKE_CURRENT_BINARY_DIR}\"
            \"\${CMAKE_INSTALL_PREFIX}/${CMAKE_INSTALL_BINDIR}/MobiCoreRecovery.exe\"
            COMMAND_ERROR_IS_FATAL ANY)")
    if(BUILD_TESTING)
        install(FILES "${qt_root}/plugins/platforms/qoffscreen.dll"
            DESTINATION ${CMAKE_INSTALL_BINDIR}/platforms)
    endif()
endif()
