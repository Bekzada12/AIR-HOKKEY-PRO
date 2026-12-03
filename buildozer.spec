[app]

title = AIR HOCKEY PRO
package.name = airhockeypro
package.domain = org.ramazan

source.dir = .
source.include_exts = py,png,jpg
version = 1.0

requirements = python3,pygame

orientation = portrait
fullscreen = 1

android.archs = arm64-v8a
android.api = 35
android.minapi = 24
android.accept_sdk_license = True

p4a.bootstrap = sdl2

[buildozer]

log_level = 2
warn_on_root = 1
