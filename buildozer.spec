[app]
title = Nokia Snake
package.name = nokiasnake
package.domain = org.test
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0
requirements = python3,kivy==2.2.1
orientation = portrait
fullscreen = 1
android.archs = arm64-v8a
android.ndk = 25b
android.build_tools_version = 34.0.0
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
