# Source from XFCE's .xsessionrc. Keep Xorg and the compositor unchanged.
# A failed probe or missing full boot leaves the session environment intact.
j210_login_check() (
    cd "$HOME/.local/share/j210-gpu" || exit 1
    [ ! -e disable-login ] && [ -n "${DISPLAY:-}" ] || exit 1
    [ "${XDG_SESSION_TYPE:-x11}" = x11 ] || exit 1
    [ -z "${LIBGL_ALWAYS_SOFTWARE:-}${VK_ICD_FILENAMES:-}${LIBGL_KOPPER_DISABLE:-}" ] || exit 1
    LC_ALL=C sha256sum -c --status <<'PINS' || exit 1
8644ad46d2c658678dfe75131837ec09d09fc00f02ed96cd7f8b7dd6da82c2e4  icd.json
4ae94e73888f976877a40d86a2bd073485cf925763bc503f4e832e25d62e8555  gpu-session.py
dd76333965ad14f348cdbefc9e91dabea03c05d8c225480e8f604c9c796465c7  libvulkan_asahi.so
c0c314ecf1e018e0f7feb3647934ffe2d266cd9a99e4978ecb75b452d7326c48  libdisplay-info.so.3
3f74c0461e048fdef8396254466bf936fac142cb13e1dcc36de294ec1dc4b6d3  libSPIRV-Tools.so
ccae8b4a09ec07ce893cf276697bab766d7e406efe4c42e0149680c755b96437  libwayland-client.so.0
PINS
    info=$(LC_ALL=C timeout -k 1 6 /usr/bin/python3 -B gpu-session.py run /usr/bin/glxinfo -B) || exit 1
    printf '%s\n' "$info" | grep -q 'Accelerated: yes' &&
        printf '%s\n' "$info" | grep -Fq 'OpenGL renderer string: zink Vulkan 1.3(Apple A12 (G11P 11)'
)
if j210_login_check; then
    export VK_DRIVER_FILES="$HOME/.local/share/j210-gpu/icd.json"
    export LD_LIBRARY_PATH="$HOME/.local/share/j210-gpu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    export MESA_LOADER_DRIVER_OVERRIDE=zink GALLIUM_DRIVER=zink LIBGL_KOPPER_DRI2=true
    export MESA_VK_WSI_DEBUG=sw MESA_SHADER_CACHE_DISABLE=true
fi
unset -f j210_login_check
