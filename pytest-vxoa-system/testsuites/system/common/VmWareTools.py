#from pyVim.connect import SmartConnect, Disconnect
import lab_credentials
from testsuites.system.common.system_helpers import *
#replaceFileLine
#from pyVim import connect
#from pyVmomi import vim, vmodl
import atexit
import threading
#import pysed
import time, pdb


class VmWareTools:

    def __init__(self, IpAddr, UserName, PassWord, Port):

        self.ipAddr = IpAddr
        self.User = UserName
        self.Passwd = PassWord
        self.Port = Port

     
    def vSphereLogin(self):

        self.si = connect.Connect(host=self.ipAddr,
                          port=int(self.Port),
                          user=self.User,
                          pwd=self.Passwd,
                          version = "vim.version.version8") 
        if not self.si:
            print("Could not connect to the specified host using specified "
                  "username and password")
            return -1

    def editVmPVSC(self, vm_name):
        content = self.si.RetrieveContent()
        vm = self.get_obj(content, [vim.VirtualMachine], vm_name)
        vSpec = vim.vm.device.VirtualDeviceSpec()
        vSpec.operation = vim.vm.device.VirtualDeviceSpec.Operation.edit
        vSpec.device = vim.vm.device.ParaVirtualSCSIController()
        vSpec.device.key = 1000
        vSpec.device.controllerKey = 100
        vSpec.device.unitNumber = 3
        vSpec.device.busNumber = 0
        vSpec.device.device = [int(2000),int(2001)]
        vSpec.device.hotAddRemove = True
        vSpec.device.sharedBus = 'noSharing'
        vSpec.device.scsiCtlrUnitNumber = 7

        vSpec.device.deviceInfo = vim.Description()
        vSpec.device.deviceInfo.label = 'SCSI controller 0'
        vSpec.device.deviceInfo.summary = 'VMware paravirtual SCSI'
        
        vSpec.device.slotInfo = vim.vm.device.VirtualDevice.PciBusSlotInfo()
        vSpec.device.slotInfo.pciSlotNumber = 160
        
        # commit changes here
        vmconf = vim.vm.ConfigSpec()
        dev_changes = []
        dev_changes.append(vSpec)
        vmconf.deviceChange = dev_changes
        try:
            task = vm.ReconfigVM_Task(spec=vmconf)
            self.wait_for_task(task, self.si) 
        except vmodl.MethodFault as e:
            print(("Caught vmodl fault : " + e.msg))
            raise SystemExit(-1)
        print("ParaVirtualSCSIController set")

    def editVmVVD(self, vm_name):
        content = self.si.RetrieveContent()
        vm = self.get_obj(content, [vim.VirtualMachine], vm_name)
        vSpec = vim.vm.device.VirtualDeviceSpec()
        vSpec.operation = vim.vm.device.VirtualDeviceSpec.Operation.edit
        vSpec.device = vim.vm.device.VirtualVMCIDevice()

        #pdb.set_trace()
        vSpec.device.key = 12000
        vSpec.device.controllerKey = 100
        vSpec.device.unitNumber = 17
        vSpec.device.id = -1
        vSpec.device.allowUnrestrictedCommunication = False
        
        vSpec.device.deviceInfo = vim.Description()
        vSpec.device.deviceInfo.label = 'VMCI device'
        vSpec.device.deviceInfo.summary = 'Device on the virtual machine PCI bus that provides support for the virtual machine communication interface'
        
        vSpec.device.slotInfo = vim.vm.device.VirtualDevice.PciBusSlotInfo()
        vSpec.device.slotInfo.pciSlotNumber = 32
        
        # commit changes here
        vmconf = vim.vm.ConfigSpec()
        dev_changes = []
        dev_changes.append(vSpec)
        vmconf.deviceChange = dev_changes
        try:
            task = vm.ReconfigVM_Task(spec=vmconf)
            self.wait_for_task(task, self.si) 
        except vmodl.MethodFault as e:
            print(("Caught vmodl fault : " + e.msg))
            raise SystemExit(-1)
        print("VirtualVMCIDevice set")

        
    def editVmVN3(self, vm_name):
        content = self.si.RetrieveContent()
        vm = self.get_obj(content, [vim.VirtualMachine], vm_name)
        #pdb.set_trace()
        vSpec = vim.vm.device.VirtualDeviceSpec()
        vSpec.operation = vim.vm.device.VirtualDeviceSpec.Operation.edit
        vSpec.device = vim.vm.device.VirtualVmxnet3()
        vSpec.device.key = 4000
        vSpec.device.controllerKey = 100
        vSpec.device.unitNumber = 7
        vSpec.device.addressType = 'generated'
        #device = vm.summary.runtime.device[some_index] 
        #if hasattr(device, 'macAddress'): 
        #macs.append(device.macAddress)         
        vSpec.device.macAddress = self.get_obj(content, [vim.Network], 'macAddress')
        #vSpec.device.macAddress = '00:0c:29:76:d1:1b'
        vSpec.device.wakeOnLanEnabled = True

        vSpec.device.deviceInfo = vim.Description()
        vSpec.device.deviceInfo.label = 'Network adapter 1'
        vSpec.device.deviceInfo.summary = 'VM Network'

        vSpec.device.backing = vim.vm.device.VirtualEthernetCard.NetworkBackingInfo()
        vSpec.device.backing.deviceName = 'VM Network'
        vSpec.device.backing.useAutoDetect = False
        vSpec.device.backing.network = self.get_obj(content, [vim.Network], 'HaNetwork-VM Network')

        vSpec.device.connectable = vim.vm.device.VirtualDevice.ConnectInfo()
        vSpec.device.connectable.startConnected = True
        vSpec.device.connectable.allowGuestControl = True
        vSpec.device.connectable.connected = False
        vSpec.device.connectable.status = 'untried'
        
        vSpec.device.slotInfo = vim.vm.device.VirtualDevice.PciBusSlotInfo()
        vSpec.device.slotInfo.pciSlotNumber = 192

        
        # commit changes here
        vmconf = vim.vm.ConfigSpec()
        dev_changes = []
        dev_changes.append(vSpec)
        vmconf.deviceChange = dev_changes
        try:
            task = vm.ReconfigVM_Task(spec=vmconf)
            self.wait_for_task(task, self.si) 
        except vmodl.MethodFault as e:
            print(("Caught vmodl fault : " + e.msg))
            raise SystemExit(-1)
        print("VirtualVmxnet3 set")

    # to add a hard disk which uses a vmdk file
    def editVmHardDrive(self, vm_name, vmdk_file):
        content = self.si.RetrieveContent()
        vm = self.get_obj(content, [vim.VirtualMachine], vm_name)
        unit_number = 0
        # get all disks on a VM, set unit_number to the next available
        #pdb.set_trace()

        # the details we will need to make the disk:
        #new_disk_kb = 32 * 1024 * 1024
        #disk_label = 'Hard disk {0}'.format(unit_number+1)
        disk_label = 'Hard disk 1'
        disk_path = '[datastore1] {0}'.format(vmdk_file)

        disk_spec = vim.vm.device.VirtualDeviceSpec()
        #disk_spec.fileOperation = "create"  # don't use if using a vmdk file 
        disk_spec.operation = vim.vm.device.VirtualDeviceSpec.Operation.edit

        disk_spec.device = vim.vm.device.VirtualDisk()
        disk_spec.device.unitNumber = unit_number
        disk_spec.device.capacityInKB = new_disk_kb
        disk_spec.device.controllerKey = controller.key
        disk_spec.device.key = 2001   # Find this out?
        
        disk_spec.device.deviceInfo = vim.Description()
        disk_spec.device.deviceInfo.label = disk_label
        
        disk_spec.device.backing = vim.vm.device.VirtualDisk.FlatVer2BackingInfo()
        disk_spec.device.backing.fileName = disk_path
        datastore = self.get_obj(content=content, vim_type=[vim.Datastore], name='datastore1')
        disk_spec.device.backing.datastore = datastore
        disk_spec.device.backing.diskMode = 'persistent'
        #disk_spec.device.backing.thinProvisioned = True
        disk_spec.device.shares = vim.SharesInfo()
        disk_spec.device.shares.shares = 1000
        disk_spec.device.shares.level = 'normal'
        
        disk_spec.device.storageIOAllocation = vim.StorageResourceManager.IOAllocationInfo()
        disk_spec.device.storageIOAllocation.limit = -1
        disk_spec.device.storageIOAllocation.shares = disk_spec.device.shares
        
        # edit disk here
        vmconf = vim.vm.ConfigSpec()
        dev_changes = []
        dev_changes.append(disk_spec)
        vmconf.deviceChange = dev_changes
        try:
            task = vm.ReconfigVM_Task(spec=vmconf)
            self.wait_for_task(task, self.si) 
        except vmodl.MethodFault as e:
            print(("Caught vmodl fault : " + e.msg))
            raise SystemExit(-1)
        print("%sGB disk added to %s" % (new_disk_kb, vm.config.name))

    def changeVmNic(self, vm_name, network_name):
        content = self.si.RetrieveContent()
        vm = self.get_obj(content, [vim.VirtualMachine], vm_name)
        #pdb.set_trace()

        #atexit.register(connect.Disconnect, self.si)
        # This code is for changing only one Interface. For multiple Interface
        # Iterate through a loop of network names.
        device_change = []
        for device in vm.config.hardware.device:
            if isinstance(device, vim.vm.device.VirtualEthernetCard):
                nicspec = vim.vm.device.VirtualDeviceSpec()
                nicspec.operation = vim.vm.device.VirtualDeviceSpec.Operation.edit
                nicspec.device = device
                nicspec.device.wakeOnLanEnabled = True
                
                nicspec.device.backing = vim.vm.device.VirtualEthernetCard.NetworkBackingInfo()
                nicspec.device.backing.network = self.get_obj(content, [vim.Network], network_name)
                nicspec.device.backing.deviceName = network_name
 
                nicspec.device.connectable = vim.vm.device.VirtualDevice.ConnectInfo()
                nicspec.device.connectable.startConnected = True
                nicspec.device.connectable.allowGuestControl = True
                device_change.append(nicspec)
                break

        try:
            config_spec = vim.vm.ConfigSpec(deviceChange=device_change)
            task = vm.ReconfigVM_Task(config_spec)
            tasks.wait_for_tasks(service_instance, [task])
            print("Successfully changed network")
    
        except vmodl.MethodFault as error:
            print("Caught vmodl fault : " + error.msg)
            return -1
    
        return 0

    # to add a hard disk which uses a vmdk file
    def addHardDriveToVm(self, vm_name, vmdk_file):
        content = self.si.RetrieveContent()
        vm = self.get_obj(content, [vim.VirtualMachine], vm_name)
        unit_number = 0
        # get all disks on a VM, set unit_number to the next available
        for dev in vm.config.hardware.device:
            if hasattr(dev.backing, 'fileName'):
                unit_number = int(dev.unitNumber) + 1
                # unit_number 7 reserved for scsi controller
                if unit_number == 7:
                    unit_number += 1
                if unit_number >= 16:
                    print("we don't support this many disks")
                    return
            if isinstance(dev, vim.vm.device.VirtualSCSIController):
                controller = dev

        # the details we will need to make the disk:
        new_disk_kb = 32 * 1024 * 1024
        disk_label = 'Hard disk {0}'.format(unit_number+1)
        disk_path = '[datastore1] {0}/{0}.vmdk'.format(vmdk_file)

        disk_spec = vim.vm.device.VirtualDeviceSpec()
        #disk_spec.fileOperation = "create"  # don't use if using a vmdk file 
        disk_spec.operation = vim.vm.device.VirtualDeviceSpec.Operation.add

        disk_spec.device = vim.vm.device.VirtualDisk()
        disk_spec.device.unitNumber = unit_number
        disk_spec.device.capacityInKB = new_disk_kb
        disk_spec.device.controllerKey = controller.key
        disk_spec.device.key = 2001   # Find this out?
        
        disk_spec.device.deviceInfo = vim.Description()
        disk_spec.device.deviceInfo.label = disk_label
        
        disk_spec.device.backing = vim.vm.device.VirtualDisk.FlatVer2BackingInfo()
        disk_spec.device.backing.fileName = disk_path
        datastore = self.get_obj(content=content, vim_type=[vim.Datastore], name='datastore1')
        disk_spec.device.backing.datastore = datastore
        disk_spec.device.backing.diskMode = 'persistent'
        
        disk_spec.device.shares = vim.SharesInfo()
        disk_spec.device.shares.shares = 1000
        disk_spec.device.shares.level = 'normal'
        
        disk_spec.device.storageIOAllocation = vim.StorageResourceManager.IOAllocationInfo()
        disk_spec.device.storageIOAllocation.limit = -1
        disk_spec.device.storageIOAllocation.shares = disk_spec.device.shares
        
        # add disk here
        vmconf = vim.vm.ConfigSpec()
        dev_changes = []
        dev_changes.append(disk_spec)
        vmconf.deviceChange = dev_changes
        #pdb.set_trace()
        try:
            task = vm.ReconfigVM_Task(spec=vmconf)
            self.wait_for_task(task, self.si) 
        except vmodl.MethodFault as e:
            print(("Caught vmodl fault : " + e.msg))
            raise SystemExit(-1)
        print("%sGB disk added to %s" % (new_disk_kb, vm.config.name))
        
        
    def addCdDvdToVm(self, vm_name, iso):
        # debug p vm.config.hardware.device
        content = self.si.RetrieveContent()
        vm = self.get_obj(content, [vim.VirtualMachine], vm_name)

        print(("Attaching iso {0} to CD drive".format(iso)))
        cdspec = None

        cdspec = vim.vm.device.VirtualDeviceSpec()
        #cdspec.fileOperation = "create"
        cdspec.operation = vim.vm.device.VirtualDeviceSpec.Operation.add

        cdspec.device = vim.vm.device.VirtualDisk()
        cdspec.device.key = 3000
        cdspec.device.controllerKey = 200
        cdspec.device.unitNumber = 0
        #cdspec.device.capacityInKB = 210000L # 0L
        
        cdspec.device.deviceInfo = vim.Description()
        cdspec.device.deviceInfo.label = 'CD/DVD drive 1'
        cdspec.device.deviceInfo.summary = 'ISO [{0}] {1}'.format('datastore1', iso)
        #cdspec.device.deviceInfo.summary = 'ISO [{0}] {1}'.format('datastore2', iso)

        cdspec.device.backing = []
        cdspec.device.backing = vim.vm.device.VirtualCdrom.IsoBackingInfo()
        cdspec.device.backing.fileName = '[{0}] {1}'.format('datastore1', iso)
        datastore = self.get_obj(content=content, vim_type=[vim.Datastore], name='datastore1')
        #datastore = self.get_obj(content=content, vim_type=[vim.Datastore], name='datastore2')
        cdspec.device.backing.datastore = datastore
        
        cdspec.device.connectable = vim.vm.device.VirtualDevice.ConnectInfo()
        cdspec.device.connectable.startConnected = True
        cdspec.device.connectable.allowGuestControl = False
        cdspec.device.connectable.connected = False
        cdspec.device.connectable.status = 'untried'

        # create the Cd-Dvd drive
        vmconf = vim.vm.ConfigSpec()
        dev_changes = []
        dev_changes.append(cdspec)
        vmconf.deviceChange = dev_changes
        #pdb.set_trace()
        try:
            task = vm.ReconfigVM_Task(spec=vmconf) 
            self.wait_for_task(task, self.si) 
        except vmodl.MethodFault as e:
            print(("Caught vmodl fault : " + e.msg))
            raise SystemExit(-1)

            
    def clone_vm(self, vmToClone, vm_name, vm_folder=None, datacenter_name=None, 
            datastore_name='datastore1',cluster_name=None, resource_pool=None):
        """
        Clone a VM from a template/VM, datacenter_name, vm_folder, datastore_name
        cluster_name, resource_pool, and power_on are all optional.
        """
        content = self.si.RetrieveContent()
        template = self.get_obj(content, [vim.VirtualMachine], vmToClone)
        x = self.get_obj(content, [vim.Datacenter], datacenter_name)
        # if none git the first one
        datacenter = self.get_obj(content, [vim.Datacenter], datacenter_name)
        #objview = content.viewManager.CreateContainerView(content.rootFolder, [vim.HostSystem],True)
        vm_folder = template.parent
        # vm_folder = vim.Folder()
        #vm_folder = template.parent.CreateFolder(vm_name)
        pdb.set_trace()    
    
        if vm_folder:            
            #destfolder = vm_folder
            destfolder = self.get_obj(content, [vim.Folder], rootFolder)
        else:
            destfolder = self.get_obj(content, [vim.Folder], vm_name)
        #    destfolder = datacenter.vmFolder
    
        if datastore_name:
            datastore = self.get_obj(content, [vim.Datastore], datastore_name)
        else:
            datastore = self.get_obj(
                content, [vim.Datastore], template.datastore[0].info.name)
    
        # if None, get the first one
        cluster = self.get_obj(content, [vim.ClusterComputeResource], cluster_name)
        
        # set relospec
        relospec = vim.vm.RelocateSpec()
        relospec.datastore = datastore
        if 1: # resource_pool
            resource_pool = self.get_obj(content, [vim.ResourcePool], resource_pool)
    
        clonespec = vim.vm.CloneSpec()
        clonespec.location = relospec
        clonespec.powerOn = power_on
        clonespec.template = False
    
        print("cloning VM...")
    
        try:
            task = template.CloneVM_Task(folder=destfolder, name=vm_name, spec=clonespec)
            #self.wait_for_task2(task) 
            time.sleep(10)
        except vmodl.MethodFault as e:
            print(("Caught vmodl fault : " + e.msg))
            raise SystemExit(-1)
        
            
    def deployVmOvfAndVmdk(self, vm_name, ovfFile, vmdkFile):
        # http://stormbeard.net/jekyll/update/2015/04/13/pyvmomi-ovf-deployment.html
        # Get an OVF descriptor
        # debug p vm.config.hardware.device

        print(("Get {0}".format(ovfFile)))
        f = open(ovfFile, 'r') # "mfg.ovf"
        ovfd = f.read() 
        f.close()

        # Create the objects needed for the import spec
        datacenter_list = self.si.content.rootFolder.childEntity
        dc_obj = datacenter_list[0]

        datastore_list = dc_obj.datastoreFolder.childEntity
        ds_obj = datastore_list[0]
 
        network_list = dc_obj.networkFolder.childEntity
        net_obj = network_list[0]
        
        resource_pool = dc_obj.hostFolder.childEntity[0].resourcePool
        
        # Now we create the import spec
        manager = self.si.content.ovfManager
        isparams = vim.OvfManager.CreateImportSpecParams(entityName=vm_name) # , resourceMapping=resMap
        
        import_spec = manager.CreateImportSpec(ovfd, resource_pool, ds_obj, isparams)
        pdb.set_trace()
                
        try:
            lease = resource_pool.ImportVApp(import_spec.importSpec) # , '/vmfs/volumes'
            #self.wait_for_task(lease, 'Deploy OVF', hideResult=False)
        except vmodl.MethodFault as e:
            print(("Caught vmodl fault : " + e.msg))
            raise SystemExit(-1)
        # wait thread 
        time.sleep(2)
        
        while(True): 
            if (lease.state == vim.HttpNfcLease.State.ready):
                url = lease.info.deviceUrl[0].url.replace('*', (lab_credentials.get('ip_0525')))
                # Spawn a daemon thread to keep the lease active while we copy the vmdk
                keepalive_thread = threading.Thread(target=self.keep_lease_alive,
                    args=(lease,))
                keepalive_thread.daemon = True
                keepalive_thread.start()
                # Post a vmdk to the ESX host here if not there already
                curl_cmd = ("curl -Ss -X POST --insecure -T {0}".format(vmdkFile) + url)
                #         "'Content-Type: application/x-vnd.vmware-streamVmdk' " + url)
                os.system(curl_cmd)
                 
                lease.HttpNfcLeaseComplete()
                keepalive_thread.join()
                return 0
            elif (lease.state == vim.HttpNfcLease.State.error):
                # Print some error message out if you feel so inclined.
                sys.exit(1)        
            
                #curl_cmd = ("curl -Ss -X POST --insecure -T {0} -H ".format(vmdkFile) +
                #         "'Content-Type: application/x-vnd.vmware-streamVmdk' " + url)
        content = self.si.RetrieveContent()
        vm = self.get_obj(content, [vim.VirtualMachine], vm_name)
        
    # ovfFile is the mfg.ovf file located on the script runner pc    
    def deployVmOvfTemplate(self, template, vm_name):
        # http://stormbeard.net/jekyll/update/2015/04/13/pyvmomi-ovf-deployment.html
        # Get an OVF descriptor
        print(("Get {0}".format(template)))
        f = open(template, 'r') # "mfg.ovf"
        ovfd = f.read() 
        f.close()

        # Create the objects needed for the import spec
        datacenter_list = self.si.content.rootFolder.childEntity
        dc_obj = datacenter_list[0]

        datastore_list = dc_obj.datastoreFolder.childEntity
        ds_obj = datastore_list[0]

        datastore = self.get_obj(content=self.si.content, vim_type=[vim.Datastore], name='datastore1')
        #destfolder = 'datastore1' # datacenter.vmFolder

        network_list = dc_obj.networkFolder.childEntity
        net_obj = network_list[0]

        # Now we create the import spec
        manager = self.si.content.ovfManager
        resPool = dc_obj.hostFolder.childEntity[0].resourcePool

        pdb.set_trace() # , resourceMapping=resMap
        
        # set the datastore and vm name with vim.Datastore
        #vsInfo = vim.Datastore.Info()
        #vsInfo.name = 'datastore1'
        #vsInfo.url = '/vmfs/volumes/'
        #vsInfo.freeSpace = 0L
        #vsInfo.maxFileSize = 0L
        #vsSum = vim.Datastore.Summary()
        #vsSum.name = 'datastore1'  # vm_name
        #vsSum.url = '/vmfs/volumes/'
        #vsSum.capacity = 0L
        #vsSum.freeSpace = 0L
        #vsSum.accessible = 0
        #vsSum.type = 'vmfs'
        #vsSum = vim.Datastore.Summary()

        #vsDstore = vim.Datastore(vsInfo) # vsInfo,vsSum
    
        # modify datastore, folder name, with resource map
        #resMap = vim.OvfManager.ResourceMap()
        #resMap.datastore = vsDstore 
        #resMap.source = vm_name
        
        isparams = vim.OvfManager.CreateImportSpecParams(entityName=vm_name) # , resourceMapping=resMap
        import_spec = manager.CreateImportSpec(ovfd, resPool, ds_obj, isparams)

        try:
            lease = resPool.ImportVApp(import_spec.importSpec) #'/vmfs/volumes'
            #self.wait_for_task(lease, 'Deploy OVF', hideResult=False)
        except vmodl.MethodFault as e:
            print(("Caught vmodl fault : " + e.msg))
            raise SystemExit(-1)
 
        while(True):
            if (lease.state == vim.HttpNfcLease.State.ready):
                url = lease.info.deviceUrl[0].url.replace('*', "X.X.X.X")
                # Spawn a daemon thread to keep the lease active while we copy the vmdk
                keepalive_thread = threading.Thread(target=self.keep_lease_alive,
                    args=(lease,))
                keepalive_thread.daemon = True
                keepalive_thread.start()
                # Post a vmdk to the ESX host here if not there already
               
                lease.HttpNfcLeaseComplete()
                keepalive_thread.join()
                return 0
            elif (lease.state == vim.HttpNfcLease.State.error):
                # Print some error message out if you feel so inclined.
                sys.exit(1)        
            
    def exportVmOvfVmdk(self, vm_name):
        # areas related to export ovf files
        # vim.OvfManager.CreateDescriptorParams
        #   ovfFiles, name, description, includeImageFiles, exportOption, snapshot 
        # CreateImportSpecParams should let you tweak what's found in the OVF descriptor. 
        # See the link below for details on that.
        # https://www.vmware.com/support/developer/vc-sdk/visdk400pubs/ReferenceGuide/vim.OvfManager.CreateImportSpecParams.html

        content = self.si.RetrieveContent()
        vm = self.get_obj(content, [vim.VirtualMachine], vm_name)
        #disk_path = '[datastore1] {0}'.format(vm_name)
        disk_path = 'datastore1/{0}'.format(vm_name)

        # Create the objects needed for the import spec
        datacenter_list = self.si.content.rootFolder.childEntity
        dc_obj = datacenter_list[0]

        datastore_list = dc_obj.datastoreFolder.childEntity
        ds_obj = datastore_list[0]
        #datastore = self.get_obj(content=content, vim_type=[vim.Datastore], name='datastore1')
        datastore = self.get_obj(content=content, vim_type=[vim.Datastore], name='datastore2')
        
        #network_list = dc_obj.networkFolder.childEntity
        #net_obj = network_list[0]
        
        resource_pool = dc_obj.hostFolder.childEntity[0].resourcePool

        pdb.set_trace()

        #ovfFile = vim.OvfManager.OvfFile(deviceId=vm_name, path=disk_path, size=31500000L)
        cdp = vim.OvfManager.CreateDescriptorParams(ovfFiles=ovfFile) # , name=vm_name, includeImageFiles=1
        ovfd = vim.OvfManager.CreateDescriptor(vm, cdp)

        # Now we create the import spec
        manager = self.si.content.ovfManager
        isparams = vim.OvfManager.CreateImportSpecParams(entityName=vm_name)
        import_spec = manager.CreateImportSpec(ovfd, resource_pool, datastore, isparams) # ds_obj
        
        #ovfd = self.get_ovf_descriptor(disk_path) # ovf_path
        #manager = content.ovfManager
        # Need to edit name and network mapping of OVF template
        #spec_vm_name = "%s-%s" % (FLAGS.uvm_name_prefix, str(uvm_num))
        #spec_network_mapping = vim.OvfManager.NetworkMapping(name="svm-iscsi-pg",
        #    network=network_mapping)
        #import_spec = manager.CreateImportSpec(ovfd, resource_pool, datastore,
        #    vim.OvfManager.CreateImportSpecParams(entityName=spec_vm_name,
        #    networkMapping=[spec_network_mapping]))
        #return import_spec

        try:
            lease = vm.exportVm()
            #lease = resource_pool.exportVm(import_spec.importSpec) # , '/vmfs/volumes'
        except vmodl.MethodFault as e:
            print(("Caught vmodl fault : " + e.msg))
            raise SystemExit(-1)

        while(True):
            if (lease.state == vim.HttpNfcLease.State.ready):
                #url = lease.info.deviceUrl[0].url.replace('*', "X.X.X.X")
                # Spawn a daemon thread to keep the lease active while we copy the vmdk
                keepalive_thread = threading.Thread(target=self.keep_lease_alive,
                    args=(lease,))
                keepalive_thread.daemon = True
                keepalive_thread.start()
                # export the the ovf related files
                
                lease.HttpNfcLeaseComplete()
                keepalive_thread.join()
                return 0
            elif (lease.state == vim.HttpNfcLease.State.error):
                # Print some error message out if you feel so inclined.
                sys.exit(1)        


    def keep_thread_alive(self, lease):
        while(True):
            if (lease.state == vim.HttpNfcLease.State.ready):
                #url = lease.info.deviceUrl[0].url.replace('*', "X.X.X.X")
                # Spawn a daemon thread to keep the lease active while we copy the vmdk
                keepalive_thread = threading.Thread(target=self.keep_lease_alive,
                    args=(lease,))
                keepalive_thread.daemon = True
                keepalive_thread.start()
                # Post a vmdk to the ESX host here if not there already
                lease.HttpNfcLeaseComplete()
                keepalive_thread.join()
                return 0
            elif (lease.state == vim.HttpNfcLease.State.error):
                # Print some error message out if you feel so inclined.
                sys.exit(1)        
            
            
    def keep_lease_alive(self, lease):
        while(True):
            time.sleep(5)
            try:
                # This keeps the lease alive.
                lease.HttpNfcLeaseProgress(50)
                if (lease.state == vim.HttpNfcLease.State.done):
                    return
            # If the lease is released, we get an exception.
            except:
                return

    def wait_for_task(self, task, actionName='job', hideResult=False): 
        """ 
        Waits and provides updates on a vSphere task 
        """ 
        while task.info.state == vim.TaskInfo.State.running: 
            time.sleep(2) 
    
        if task.info.state == vim.TaskInfo.State.success: 
            if task.info.result is not None and not hideResult: 
                out = '%s completed successfully, result: %s' % (actionName, task.info.result) 
                print(out) 
            else: 
                out = '%s completed successfully.' % actionName 
                print(out) 
        else: 
            out = '%s did not complete successfully: %s' % (actionName, task.info.error) 
            raise task.info.error 
            print(out) 

        return task.info.result 

    def wait_for_task2(self, task):
        """ wait for a vCenter task to finish """
        task_done = False
        while not task_done:
            if task.info.state == 'success':
                return task.info.result
    
            if task.info.state == 'error':
                print("there was an error")
                task_done = True
            
        
    def retrieveVmByIp(self, tgi_ip):
        content = self.si.RetrieveContent()
        VM = content.searchIndex.FindByIp(None, tgi_ip, True)
        return VM
        
    def retrieveVmByName(self, vm_name):
        content = self.si.RetrieveContent()
        vm = self.get_obj(content, [vim.VirtualMachine], vm_name)
        return vm
        
    def renameVm(self, vm_name_cur, vm_name_new):
        content = self.si.RetrieveContent()
        vm = self.get_obj(content, [vim.VirtualMachine], vm_name_cur)
        task = vm.Rename(vm_name_new)


    def changeVersion(self,vm_name):
        ''' edit file /vmfs/volumes/datastore?/vm_name to change version string '''
        #vim.Datacenter.ConfigSpec.defaultHardwareVersionKey = 'vmx-9'
        content = self.si.RetrieveContent()
        vm = self.get_obj(content, [vim.VirtualMachine], vm_name)
        #vim.vm.ConfigSpec.version = 'vmx-09'
        
        summary = vm.summary 
        vmName = summary.config.name
        dsStr = summary.config.vmPathName
        datastore = dsStr.split()[0]
        dstore = datastore.translate(None, '][')
        dsPath = dsStr.split()[1]
        # /vmfs/volumes/datastore2/mfg-<redacted-ip>_55540/mfg-<redacted-ip>_55540.vmx
        #Name = '/vmfs/volumes/{0}/{1}'.format(dstore,dsPath)
        fName = '/home/ekundel/Downloads/{0}.vmx'.format(vmName)
        print('Change version on {0}'.format(dsPath))
        pdb.set_trace()
        
        replaceFileLine(fName, 'virtualHW.version = \"10\"', 'virtualHW.version = \"9\"')
        # edit 3rd line to virtualHW.version = "9"

    def get_obj(self, content, vim_type, name):
        """
         Get the vsphere object associated with a given text name
        """
        obj = None
        container = content.viewManager.CreateContainerView(content.rootFolder, vim_type, True)
        for c in container.view:
            if c.name == name:
                obj = c
                break
        return obj
            
    def vSpherePower(self, vm_name, on=1):

        vm = self.retrieveVmByName(vm_name)
        try:
            if vm is None:
                raise SystemExit("Unable to locate VirtualMachine.")
            if on:
                vm.PowerOn()
            else:
                vm.PowerOff()

            print("The current powerState is: {0}".format(vm.runtime.powerState))
            # Wait for power on to complete
            #task = vm_folder.CreateVM_Task(config=config, pool=resource_pool)            
            #WaitForTasks(tasks, self.si)
      
        except Exception as e:
            print(("Caught Exception : " + str(e)))
        
    def retrieveVmContent(self, tgi_ip):
    
        atexit.register(Disconnect, self.si)
    
        content = self.si.RetrieveContent()
        for child in content.rootFolder.childEntity:
           if hasattr(child, 'vmFolder'):
              datacenter = child
              vmFolder = datacenter.vmFolder
              self.vmList = vmFolder.childEntity
              for vm in vmList:
                 self.PrintVmInfo(vm)
        return 0
        

    def PrintVmInfo(self, vm, depth=1):
       """
       Print information for a particular virtual machine or recurse into a folder
        with depth protection
       """
       maxdepth = 10
    
       # if this is a group it will have children. if it does, recurse into them
       # and then return
       if hasattr(vm, 'childEntity'):
          if depth > maxdepth:
             return
          vmList = vm.childEntity
          for c in vmList:
             PrintVmInfo(c, depth+1)
          return
    
       summary = vm.summary
       print(("Name       : ", summary.config.name))
       print(("Path       : ", summary.config.vmPathName))
       print(("Guest      : ", summary.config.guestFullName))
       annotation = summary.config.annotation
       if annotation != None and annotation != "":
          print(("Annotation : ", annotation))
       print(("State      : ", summary.runtime.powerState))
       if summary.guest != None:
          ip = summary.guest.ipAddress
          if ip != None and ip != "":
             print(("IP         : ", ip))
       if summary.runtime.question != None:
          print(("Question  : ", summary.runtime.question.text))
       print("")
            
    def disconnectHost(self):
        connect.Disconnect(self.si)
