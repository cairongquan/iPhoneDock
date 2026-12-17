"""Compile the actual generated condition with mock device matching."""
import subprocess
import sys
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
subprocess.run([sys.executable, here / 'j210-9d.py'], check=True)
base = here.parents[2] / 'build/j210-protocol'
text = (base / 'candidate.c').read_text()
start = text.index('if (status == 2 && !len &&', text.index('static int apple_z2_j172_init_writes_locked'))
end = text.index('return apple_z2_advance_protocol', start)
program = r'''
#include <string.h>
struct spi { struct { const char *of_node; } dev; };
struct device { int variant; struct spi *spidev; };
#define apple_z2_is_j71b(z) ((z)->variant == 1)
#define apple_z2_is_j171a(z) ((z)->variant == 2)
#define of_device_is_compatible(n,s) (!strcmp(n,s))
static int skip(struct device *z2, int status, int len) {
''' + text[start:end] + r'''
    return 1;
    return 0;
}
int main(void) {
    for (int v=0; v<3; v++)
    for (int j=0; j<2; j++)
    for (int s=0; s<256; s++)
    for (int l=0; l<256; l++) {
        struct spi spi = {{ j ? "apple,j210-touchscreen" : "apple,j171a-touchscreen" }};
        struct device d = {v, &spi};
        int expected = (v==1 || (v==2 && j)) && s==2 && l==0;
        if (skip(&d,s,l) != expected) return 1;
    }
    return 0;
}
'''
with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp) / 'test'
    subprocess.run(['cc', '-std=c99', '-x', 'c', '-', '-o', exe],
                   input=program, text=True, check=True)
    subprocess.run([exe], check=True)
print('PASS 393216 mocked cases')
