// A transient ARM64 guest. Only the builder gets an ISO and a shared directory.
#import <Virtualization/Virtualization.h>

static NSURL *path(NSString *name) { return [NSURL fileURLWithPath:name]; }

@interface Observer : NSObject<VZVirtualMachineDelegate>
@end
@implementation Observer
- (void)guestDidStopVirtualMachine:(VZVirtualMachine *)vm { exit(0); }
- (void)virtualMachine:(VZVirtualMachine *)vm didStopWithError:(NSError *)error {
    NSLog(@"%@",error);
    exit(1);
}
@end

static VZVirtualMachine *vm;
static Observer *observer;
int main(int argc, const char *argv[]) {
  @autoreleasepool {
    if (argc != 2) return 2;
    NSString *mode = @(argv[1]);
    BOOL desktop = [mode isEqualToString:@"desktop"];
    BOOL lab = [mode isEqualToString:@"lab"];
    BOOL reject = [mode isEqualToString:@"candidate-test"];
    BOOL online = [mode isEqualToString:@"prepare"];
    if (!desktop && !reject && !lab && !online && ![mode isEqualToString:@"build"]) return 2;
    VZVirtualMachineConfiguration *config = [[VZVirtualMachineConfiguration alloc] init];
    VZLinuxBootLoader *boot = [[VZLinuxBootLoader alloc] initWithKernelURL:path(@"Image")];
    boot.initialRamdiskURL = path(reject ? @"exchange/candidate.cpio.gz" : lab ? @"exchange/lab.cpio.gz" : @"boot/initramfs-virt");
    boot.commandLine = reject ? @"console=hvc0 quiet iphonedock.diagnostic=1" : lab ? @"console=hvc0 quiet iphonedock_lab=1" :
        @"console=hvc0 modules=loop,squashfs,virtio_blk,virtio_pci,virtio_net,iso9660 alpine_dev=vda:iso9660 quiet";
    if (desktop) {
      boot.initialRamdiskURL = path(@"initrd");
      boot.commandLine = @"console=hvc0 root=/dev/vda rw panic=2 quiet systemd.run=/usr/local/sbin/desktop-test systemd.run_success_action=poweroff systemd.run_failure_action=poweroff";
    }
    config.bootLoader = boot;
    config.CPUCount = (desktop || lab) ? 2 : 4;
    config.memorySize = (lab ? 1ULL : 6ULL) << 30;
    VZVirtioConsoleDeviceSerialPortConfiguration *serial = [[VZVirtioConsoleDeviceSerialPortConfiguration alloc] init];
    serial.attachment = [[VZFileHandleSerialPortAttachment alloc]
        initWithFileHandleForReading:NSFileHandle.fileHandleWithStandardInput
        fileHandleForWriting:NSFileHandle.fileHandleWithStandardOutput];
    config.serialPorts = @[serial];
    config.entropyDevices = @[[[VZVirtioEntropyDeviceConfiguration alloc] init]];
    NSError *error = nil;
    if (online) {
      VZVirtioNetworkDeviceConfiguration *net = [[VZVirtioNetworkDeviceConfiguration alloc] init];
      net.attachment = [[VZNATNetworkDeviceAttachment alloc] init];
      config.networkDevices = @[net];
    }
    if (!lab && !reject) {
      id disk = [[VZDiskImageStorageDeviceAttachment alloc] initWithURL:path(desktop ? @"trial.img" : @"alpine.iso") readOnly:!desktop error:&error];
      if (!disk) { NSLog(@"%@",error); return 1; }
      config.storageDevices = @[[[VZVirtioBlockDeviceConfiguration alloc] initWithAttachment:disk]];
      VZVirtioFileSystemDeviceConfiguration *share = [[VZVirtioFileSystemDeviceConfiguration alloc] initWithTag:@"exchange"];
      share.share = [[VZSingleDirectoryShare alloc] initWithDirectory:
          [[VZSharedDirectory alloc] initWithURL:path(@"exchange") readOnly:NO]];
      config.directorySharingDevices = @[share];
    }
    if (![config validateWithError:&error]) { NSLog(@"%@",error); return 1; }
    vm = [[VZVirtualMachine alloc] initWithConfiguration:config];
    observer = [Observer new];
    vm.delegate = observer;
    [vm startWithCompletionHandler:^(NSError *err) {
        if (err) { NSLog(@"%@",err); exit(1); }
    }];
    dispatch_main();
  }
}
