#include <stdio.h>
#include "pico/stdlib.h"
int main(void) {
#ifdef CHECK_CDC
    stdio_init_all();
    while (true) {
        puts("Pico 2 serial check");
        sleep_ms(1000);
    }
#else
    gpio_init(PICO_DEFAULT_LED_PIN);
    gpio_set_dir(PICO_DEFAULT_LED_PIN, GPIO_OUT);
    while (true) {
        gpio_put(PICO_DEFAULT_LED_PIN, true);
        sleep_ms(250);
        gpio_put(PICO_DEFAULT_LED_PIN, false);
        sleep_ms(750);
    }
#endif
}
