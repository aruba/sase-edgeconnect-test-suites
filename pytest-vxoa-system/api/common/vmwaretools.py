try:
    from pyVim.connect import Disconnect
    from pyVim import connect
except ImportError:
    from pyvim.connect import Disconnect
    from pyvim import connect
from pyVmomi import vim, vmodl
"""
Should install this software package:
# wget https://github.com/vmware/pyvmomi/archive/master.zip
# unzip master.zip
# cd pyvmomi-master
# python setup.py install
"""
import atexit
import time
import ssl

ssl._create_default_https_context = ssl._create_unverified_context

class VmWareTools:

    def __init__(self, IpAddr, Port, UserName, PassWord):

        self.ipAddr = IpAddr
        self.User = UserName
        self.Passwd = PassWord
        self.Port = Port
     
    def vSphereLogin(self):
        try:
            self.si = connect.Connect(host=self.ipAddr,
                              port=int(self.Port),
                              user=self.User,
                              pwd=self.Passwd) 
        except Exception as exc:
            raise Exception(exc)    
        finally:
            if not self.si:
                print("Could not connect to the specified host using specified "
                      "username and password")
                return -1
            else:
                atexit.register(Disconnect, self.si)
    
    def changeVmNic(self, vm_name, network_name):
        # Used to modify the NIC/Network mgmt0 is connected to
        #logger.info('VM Ware changeVmNic')
        content = self.si.RetrieveContent()
        vm = self.get_obj(content, [vim.VirtualMachine], vm_name)

        # atexit.register(connect.Disconnect, self.si)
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
                nicspec.device.connectable.connected = True
                nicspec.device.connectable.status = 'ok' # 'untried'
                device_change.append(nicspec)
                break

        try:
            config_spec = vim.vm.ConfigSpec(deviceChange=device_change)
            task = vm.ReconfigVM_Task(spec=config_spec)
            self.wait_for_task(task, self.si) 
        except vmodl.MethodFault as error:
            print("Caught vmodl fault : " + error.msg)
            raise SystemExit(-1)

        print("Successfully changed network")
    
    def get_obj(self, content, vimtype, name):
        """
         Get the vsphere object associated with a given text name
        """
        obj = None
        container = content.viewManager.CreateContainerView(content.rootFolder, vimtype, True)
        for c in container.view:
            if name:
                if c.name == name:
                    obj = c
                    break
            else:
                obj = c
                break
        return obj
    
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
            # task = vm_folder.CreateVM_Task(config=config, pool=resource_pool)
            # WaitForTasks(tasks, self.si)

        except Exception as e:
            print(("Caught Exception : " + str(e)))

    def retrieveVmByName(self, vm_name):
        content = self.si.RetrieveContent()
        vm = self.get_obj(content, [vim.VirtualMachine], vm_name)
        return vm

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
                PrintVmInfo(c, depth + 1)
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

    def update_virtual_nic_state(self, vm_name='offshore3-vxb', nic_number=4, new_nic_state='connect'):
        """
        :param vm_name: Virtual Machine Name
        :param nic_number: Network Interface Controller Number
        :param new_nic_state: Either Connect, Disconnect or Delete
        :return: True if success
        """
        vm_obj = self.retrieveVmByName(vm_name)
        nic_prefix_label = 'Network adapter '
        nic_label = nic_prefix_label + str(nic_number)
        virtual_nic_device = None
        for dev in vm_obj.config.hardware.device:
            if isinstance(dev, vim.vm.device.VirtualEthernetCard) \
                    and dev.deviceInfo.label == nic_label:
                virtual_nic_device = dev
        if not virtual_nic_device:
            raise RuntimeError('Virtual {} could not be found.'.format(nic_label))

        virtual_nic_spec = vim.vm.device.VirtualDeviceSpec()
        virtual_nic_spec.operation = \
            vim.vm.device.VirtualDeviceSpec.Operation.remove \
            if new_nic_state == 'delete' \
            else vim.vm.device.VirtualDeviceSpec.Operation.edit
        virtual_nic_spec.device = virtual_nic_device
        virtual_nic_spec.device.key = virtual_nic_device.key
        virtual_nic_spec.device.macAddress = virtual_nic_device.macAddress
        virtual_nic_spec.device.backing = virtual_nic_device.backing
        virtual_nic_spec.device.wakeOnLanEnabled = \
            virtual_nic_device.wakeOnLanEnabled
        connectable = vim.vm.device.VirtualDevice.ConnectInfo()
        if new_nic_state == 'connect':
            connectable.connected = True
            connectable.startConnected = True
        elif new_nic_state == 'disconnect':
            connectable.connected = False
            connectable.startConnected = False
        else:
            connectable = virtual_nic_device.connectable
        virtual_nic_spec.device.connectable = connectable
        dev_changes = []
        dev_changes.append(virtual_nic_spec)
        spec = vim.vm.ConfigSpec()
        spec.deviceChange = dev_changes
        task = vm_obj.ReconfigVM_Task(spec=spec)
        self.wait_for_task(task, self.si)
        return True