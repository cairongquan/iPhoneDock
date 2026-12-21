// J210 on Linux. Read only metadata. Never request, drive or sample a GPIO.
#include <fcntl.h>
#include <linux/gpio.h>
#include <stdio.h>
#include <string.h>
#include <sys/ioctl.h>
#include <unistd.h>

int main(void)
{
    char data[512], path[48];
    int dt = open("/proc/device-tree/compatible", O_RDONLY | O_CLOEXEC);
    if (dt < 0) return 1;
    ssize_t len = read(dt, data, sizeof data);
    close(dt);
    int board = 0;
    for (ssize_t i = 0; i + (ssize_t)sizeof("apple,j210") <= len; i++)
        if ((!i || !data[i-1]) && !memcmp(data+i, "apple,j210", sizeof("apple,j210")))
            board = 1;
    if (!board) return 2;
    const unsigned lines[] = {120, 128, 207, 209};
    for (int i = 0; i < 32; ++i) {
        snprintf(path, sizeof path, "/dev/gpiochip%d", i);
        int fd = open(path, O_RDONLY | O_CLOEXEC | O_NOFOLLOW);
        if (fd < 0) continue;
        struct gpiochip_info chip = {0};
        if (ioctl(fd, GPIO_GET_CHIPINFO_IOCTL, &chip) ||
            chip.lines != 222 || strncmp(chip.label, "23c100000.pinctrl", sizeof chip.label)) {
            close(fd);
            continue;
        }
        for (unsigned j = 0; j < sizeof lines / sizeof lines[0]; ++j) {
            struct gpio_v2_line_info info = {.offset = lines[j]};
            if (ioctl(fd, GPIO_V2_GET_LINEINFO_IOCTL, &info)) {
                perror("GPIO line metadata");
                close(fd);
                return 3;
            }
            printf("pin %u used=%d direction=%s\n", lines[j],
                   !!(info.flags & GPIO_V2_LINE_FLAG_USED),
                   info.flags & GPIO_V2_LINE_FLAG_OUTPUT ? "out" :
                   info.flags & GPIO_V2_LINE_FLAG_INPUT ? "in" : "unknown");
        }
        close(fd);
        return 0;
    }
    return 4;
}
