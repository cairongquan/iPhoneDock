obj-m += j210-usb-host-nodes.o
KDIR ?= /home/tablet/j210-host/src-client288

all:
	$(MAKE) -C $(KDIR) M=$(CURDIR) modules

clean:
	$(MAKE) -C $(KDIR) M=$(CURDIR) clean
