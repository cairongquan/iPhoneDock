obj-m += j210-usb-host.o
KDIR ?= /home/tablet/j210-host/src

all:
	$(MAKE) -C $(KDIR) M=$(CURDIR) modules

clean:
	$(MAKE) -C $(KDIR) M=$(CURDIR) clean
