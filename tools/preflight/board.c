// Compile-only smoke test for Pico 2 reference headers. No startup or flashing.
#define pico_board_cmake_set(...)
#define pico_board_cmake_set_default(...)
#include "boards/pico2.h"
#include "hardware/regs/addressmap.h"
#include "hardware/regs/sio.h"
#include "hardware/regs/usb.h"
#include "common/tusb_types.h"

_Static_assert(sizeof(tusb_desc_device_t)==18, "USB device descriptor ABI");
_Static_assert(PICO_DEFAULT_LED_PIN < 32, "reference pin outside GPIO bank");
void reference_led_toggle(void) {
    *(volatile unsigned *)(SIO_BASE + SIO_GPIO_OUT_XOR_OFFSET) = 1u << PICO_DEFAULT_LED_PIN;
}
unsigned cdc_device_class(void) { return TUSB_CLASS_CDC; }
