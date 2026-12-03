# After each build, also writes firmware-full.bin next to firmware.bin: the
# bootloader, partition table, boot selector and app in one image, for a
# brand new board. Flash it at 0x0, e.g.
#   esptool.py --chip esp32s3 write_flash 0x0 firmware-full.bin
# firmware.bin stays the one for updates from the web page.
Import("env")


def merge_bin(source, target, env):
    images = []
    for offset, image in env.get("FLASH_EXTRA_IMAGES", []):
        images += [offset, image]
    images += ["$ESP32_APP_OFFSET", "$BUILD_DIR/${PROGNAME}.bin"]
    # esptool comes as a Python script on older platforms and as a native
    # program on newer ones (9.x); only the script needs Python in front
    esptool = env.subst("$OBJCOPY")
    with open(esptool, "rb") as f:
        launcher = ['"$PYTHONEXE"'] if f.read(2) == b"#!" or esptool.endswith(".py") else []
    if env.Execute(" ".join(launcher + [
        '"%s"' % esptool, "--chip", "esp32s3", "merge_bin",
        "-o", '"$BUILD_DIR/firmware-full.bin"',
        # Mode and speed as in the bootloader's header
        "--flash_mode", "keep", "--flash_freq", "keep",
        "--flash_size", env.BoardConfig().get("upload.flash_size", "4MB"),
    ] + ['"%s"' % env.subst(x) for x in images])):
        env.Exit(1)


env.AddPostAction("$BUILD_DIR/${PROGNAME}.bin", merge_bin)
