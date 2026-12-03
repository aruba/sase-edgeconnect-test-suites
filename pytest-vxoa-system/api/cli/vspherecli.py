import time
import logging
import paramiko



from api.common.apmgm_dependency import *
#from api.common.temp_dependency import *
from api.common.vrcli import *
from api.common.appliancecli import *
from api.common.appliancerestsession import *

class VsphereCli(object):
    """
    Used to do basic operations on VSphere using CLI.
    """

    def __init__(self, ip_addr, username, passwd):
        """
        ip_addr: ESXI IP address
        username: ESXI username
        passwd: ESXI password
        """
        self.ip_addr = ip_addr
        self.username = username
        self.passwd = passwd
        self.client = None
        self.shell = None
        self.step = StepGenerator(self.__class__.__doc__)

    
    def create_session(self):
        # Create SSH client
        self.client = paramiko.SSHClient()
        # Automatically add host keys
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        logging.info("SSH connection to ESXI %s is being established and invoking shell to execute commands." % self.ip_addr)
        self.client.connect(hostname=self.ip_addr, username=self.username, password=self.passwd)
        time.sleep(5)
        # invoke shell
        self.shell = self.client.invoke_shell()
        time.sleep(5)

    def close_session(self):
        logging.info("ESXI %s: Closing SSH connection." % self.ip_addr)
        if self.client:
            self.client.close()
            logging.info("ESXI '%s' Connection closed successfully." % self.ip_addr)
        else:
            logging.info("ESXI %s: No connection to close." % self.ip_addr)

    def get_vm_id(self, vm_name):
        self.shell.send('vim-cmd vmsvc/getallvms' + '\n')
        time.sleep(10)
        output = self.shell.recv(1000000000)
        # logging.info(output.decode())
        for line in output.decode().splitlines():
            if vm_name in line:
                logging.info("line containing given inputed vm details is as below \n %s" % line)
                res = [x for x in line.split(" ") if x != ""]
                logging.info("list of vm details is  \n %s." % res)
                vm_id = res[0]
                logging.info("vm id  of %s is %s." % (vm_name, vm_id))
                break
        return vm_id

    def power_on_vm(self, vm_name):
        vm_id = self.get_vm_id(vm_name)

        logging.info("powering on VM %s on ESXI %s." % (vm_name, self.ip_addr))
        self.shell.send('vim-cmd vmsvc/power.on %s \n' % vm_id)
        time.sleep(3)
        output = self.shell.recv(1000000)
        logging.info(output.decode())

    def power_off_vm(self, vm_name):
        vm_id = self.get_vm_id(vm_name)

        logging.info("powering off VM %s on ESXI %s." % (vm_name, self.ip_addr))
        self.shell.send('vim-cmd vmsvc/power.off %s \n' % vm_id)
        time.sleep(3)
        output = self.shell.recv(1000000)
        logging.info(output.decode())

    def shutdown_interface_on_vm(self,vm_name,vm_file_name,interface='ethernet1'):
        vm_id = self.get_vm_id(vm_name)
        self.shell.send('vim-cmd vmsvc/power.off %s \n' % vm_id)
        logging.info("Shutting Down  Interface %s on VM %s ESXI %s." % (interface,vm_name,
                                                                        self.ip_addr))

        cmd = "sed -i 's/ethernet1.present = \"TRUE\"/ethernet1.present = \"FALSE\"/g' " \
              "/vmfs/volumes/datastore2-Data/%s/%s.vmx \n" % (vm_file_name, vm_file_name)
        # cmd = "sed -i \'s/ethernet1.present = \"TRUE\"/ethernet1.present = \"FALSE\"/g\' " \
        #       "/vmfs/volumes/datastore2-Data/%s/%s.vmx" %(vm_file_name,vm_file_name)
        self.step.genInfo(cmd)
        op1 = self.shell.send(cmd)
        time.sleep(5)
        cmd1 = "cat /vmfs/volumes/6696fb83-4d343f0b-a8cb-d4f5efb51ea4/%s/%s.vmx | " \
               "grep 'ethernet1.present'\n" % (vm_file_name,vm_file_name)
        op2 = self.shell.send(cmd1)
        time.sleep(5)
        self.shell.send('vim-cmd vmsvc/power.on %s \n' % vm_id)
        time.sleep(30)
        output = self.shell.recv(1000000)
        logging.info(output.decode())

    def unshutdown_interface_on_vm(self, vm_name,vm_file_name, interface='ethernet1'):
        vm_id = self.get_vm_id(vm_name)
        self.shell.send('vim-cmd vmsvc/power.off %s \n' % vm_id)
        logging.info("UNShutting Interface %s on VM %s ESXI %s." % (interface, vm_name,
                                                                        self.ip_addr))

        cmd1 = "sed -i 's/ethernet1.present = \"FALSE\"/ethernet1.present = \"TRUE\"/g' " \
               "/vmfs/volumes/datastore2-Data/%s/%s.vmx \n" % (vm_file_name, vm_file_name)
        op1 = self.shell.send(cmd1)

        time.sleep(5)
        cmd1 = "cat /vmfs/volumes/6696fb83-4d343f0b-a8cb-d4f5efb51ea4/%s/%s.vmx | " \
               "grep 'ethernet1.present'\n" % (vm_file_name,vm_file_name)
        op2 = self.shell.send(cmd1)

        self.shell.send('vim-cmd vmsvc/power.on %s \n' % vm_id)
        time.sleep(30)
        output = self.shell.recv(1000000)
        logging.info(output.decode())



