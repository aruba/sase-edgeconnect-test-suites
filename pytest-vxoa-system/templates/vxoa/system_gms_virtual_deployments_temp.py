import os
import re
import time
import lab_credentials

from api.common.apmgm_dependency import *
from pexpect.pxssh import pxssh, ExceptionPxssh
import session
import subprocess
import logging
from api.cli.configurationcli import *

logger = logging.getLogger(__name__)
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
from api.common.globals import GmsTestGlobals
from retry import retry
from api.gms.login import Login
from api.gms.logout import Logout
import subprocess
import gmsCliHelper


class SystemGmsVirtualDeploymentsTemp(SystemVxoaTemp):
    """
    system_gms_virtual_deployments
    Author: jkumar
    """

    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.src_tg = self.drive_data['src_tg'][0]
        self.gms_build = os.environ['GMS_BRANCH']
        self.step.genStep("GMS version is: {}".format(self.gms_build))
        self.TESTBED_PATH = os.environ['TESTBED_PATH']
        self.portal_url = self.tb_params['PORTAL_HOST']
        # self.mac_address = self.tb_params['VM_MAC_ADDRESS']
        self.network_bridge = self.tb_params['Network_Bridge']
        self.cli_cmd = '''/home/gms/gms/db/bin/mysql --defaults-file=/home/gms/gms/properties/mysql.properties --socket=/home/gms/gms/db/data/mysql.socket --port=1026 -u root -proot -D vistapoint -e 'UPDATE gmsconfig SET CONFIG_DATA='"'"'{"'"host":"'"portal.example.com"'", "port":443,"registration":{"account":"'"ExampleAccount"'","key":"'"<portal-account-key>"'","group":"","site":""}}"'"'"" WHERE RESOURCE_BASE='/spPortal'"
        '''
        self.portal_account_id = self.tb_params['PORTAL_ACCOUNT']
        self.portal_account_key = self.tb_params['PORTAL_ACCOUNT_KEY']
        # self.gms_ip_address = self.tb_params['GMS_IP_ADDR']
        # self.gms_details = {'mgmt_addr': self.gms_ip_address, 'login': 'admin', 'password': '<redacted>'}
        self.gms_details = {'login': 'admin', 'password': '<set-password>'}
        self.gms_details_1 = {'login': 'admin', 'password': '<set-password>'}
        self.portal = PortalRest()
        self.vm_name = "GMS_0"
        self.vm_name_1 = "GMS_1"
        self.def_usr_gms = self.drive_data['users'][0]
        self.def_usr_admin = self.drive_data['users'][1]

        self.syslog_proxy_ports = self.drive_data['syslog_proxy_ports']
        self.tcp_ip_ports = self.drive_data['tcp_ip_port']

        self.syslog_proxy_ports_9_6 = self.drive_data['syslog_proxy_ports_9_6']
        self.tcp_ip_ports_9_6 = self.drive_data['tcp_ip_port_9_6']

        # self.sshd_ip_port = self.drive_data['tcp_ip_port'][0]
        # self.mysqld_ip_port = self.drive_data['tcp_ip_port'][1]
        # self.sshd_ipv6_port = self.drive_data['tcp_ip_port'][2]
        # self.https_ipv6_port = self.drive_data['tcp_ip_port'][3]
        # self.http_ipv6_port = self.drive_data['tcp_ip_port'][4]

        self.firewall_state = self.drive_data['firewall_state'][0]
        self.firewall_services = self.drive_data['firewall_services'][0]

        self.default_usr_war = self.drive_data['default_usr_war'][0]
        self.swap_mem = int(self.drive_data['swap_mem'][0])
        self.swap_mem_64 = int(self.drive_data['swap_mem'][0])
        self.swap_mem_81 = int(self.drive_data['swap_mem'][1])

        self.hyperv = self.drive_data['hypervisor'][0]
        self.kvm = self.drive_data['hypervisor'][1]
        self.vmware = self.drive_data['hypervisor'][2]
        self.xen = self.drive_data['hypervisor'][3]

        self.db_stopped_msg = self.drive_data['db_server_msg'][0]
        self.db_started_msg = self.drive_data['db_server_msg'][1]
        self.mysql_starting_msg = self.drive_data['mysql_server_msg'][0]
        self.mysql_started_msg = self.drive_data['mysql_server_msg'][1]
        self.mysql_not_running_msg = self.drive_data['mysql_server_msg'][2]
        self.mysql_running_msg = self.drive_data['mysql_server_msg'][3]

        # self.db_stop_msg = self.drive_data['db_server_msg'][0]
        # self.db_start_msg = self.drive_data['db_server_msg'][1]
        # self.db_not_run_msg = self.drive_data['db_server_msg'][2]
        # self.db_started_msg = self.drive_data['db_server_msg'][3]

        self.ulimit = self.drive_data['ulimit'][0]
        self.ulimit_65535 = self.drive_data['ulimit'][0]
        self.ulimit_1048576 = self.drive_data['ulimit'][1]
        if self.compare_gms_version(self.gms_build, "9.4.7"):
            self.openssl_ver = self.drive_data['openssl_ver'][2]
        else:
            self.openssl_ver = self.drive_data['openssl_ver'][0]
        self.openssl_ver_2023 = self.drive_data['openssl_ver'][1]

        self.operating_system = self.drive_data['os'][0]
        self.operating_system_rocky_linux = self.drive_data['os'][1]

        self.whois = self.drive_data['whois'][0]
        self.nslookup = self.drive_data['nslookup'][0]
        self.dig = self.drive_data['dig'][0]
        self.csrf_token = None

        self.fips_disabled = self.drive_data['fips_mode'][0]
        self.fips_enabled = self.drive_data['fips_mode'][1]
        if self.compare_gms_version(self.gms_build, "9.4.7"):
            self.python_version = self.drive_data['python_version'][1]
        else:
            self.python_version = self.drive_data['python_version'][0]

        self.base_url1 = ('http://' + lab_credentials.get('ip_2170') + '/builds/orchestrator/')  # ip for img-server
        self.base_url2 = ('http://' + lab_credentials.get('ip_2170') + '/builds/releases/gms/')



    @retry(Exception, delay=15, tries=10)
    def ping_gms(
            self,
            src_tgs_name=None,
            src_tg_ip=None,
            gms_ip=None, connection_expected=True):
        self.ping_output_file = "ping_result.txt"
        if (src_tg_ip is None) or (gms_ip is None):
            self.step.genStep("Provide Source TG IP and application_ip ")
        else:
            tgs_name = [src_tgs_name]
            tgs = createSpecificTgInfos(tgs_name, 'full')
            self.traffic_src_sess = tgs[0]['tgsess']
            self.step.genInfo(
                "Send ping traffic, src: %s, dst: %s connection_expected:%s." %
                (src_tg_ip, gms_ip, connection_expected))
            self.traffic_src_sess.execute(
                "nohup ping %s | while read endlooop; do echo \"$(date): $endlooop\"; done > %s &" % (
                gms_ip, self.ping_output_file))
            try:
                self.validate_ping_traffic(ping_src_sess=self.traffic_src_sess, connection_expected=connection_expected)
            except Exception as error:
                logger.info(error)
                raise
    def create_second_gms_vm_on_kvm_hypervisor(self, hypervisor_sess):
        try:
            self.step.genStep("create second vm_on_kvm_hypervisor")
            hypervisor_sess.execute("cd /root/Desktop")
            hypervisor_sess.execute("virsh destroy {}".format(self.vm_name_1))
            hypervisor_sess.execute("virsh undefine {}".format(self.vm_name_1))
            hypervisor_sess.execute("rm -rf /root/Desktop/{}".format(self.gms_build))
            self.step.genStep("create dir and download the {} image".format(self.gms_build))
            hypervisor_sess.execute("mkdir {}".format(self.gms_build))
            hypervisor_sess.execute("cd {}".format(self.gms_build))
            self.step.genInfo(("wget http://" + lab_credentials.get('ip_2170') + "/builds/orchestrator/{}/Orchestrator-{}.qcow2").format(
                self.gms_build, self.gms_build.rsplit(".", 1)[0]))
            hypervisor_sess.execute(
                ("wget http://" + lab_credentials.get('ip_2170') + "/builds/orchestrator/{}/Orchestrator-{}.qcow2").format(
                    self.gms_build, self.gms_build.rsplit(".", 1)[0]))
            logger.info(hypervisor_sess.execute(
                "virt-install --name={} --import --noautoconsole --vcpus=2 --ram=4096 "
                "--disk path=/root/Desktop/{}/Orchestrator-{}.qcow2,format=qcow2,bus=virtio,cache=none --network "
                "bridge=mgmt0,model=virtio --os-type=linux --os-variant=fedora26 -m={}".format(self.vm_name_1,
                    self.gms_build, self.gms_build.rsplit(".", 1)[0], self.gms_details_1['gms_mac'])))
            time.sleep(120)
            self.clear_buffer(hypervisor_sess)
            # virsh domiflist
            virsh_list = hypervisor_sess.execute("virsh list")
            logger.info(virsh_list)
            # assert_true("GMS" in virsh_list and "running" in virsh_list)
            virsh_domiflist = hypervisor_sess.execute("virsh domiflist GMS_1")
            logger.info(virsh_domiflist)
            # assert_true(self.mac_address in virsh_domiflist)
        except AssertionError as e:
            self.step.genWarning("Exception: %s" % e)
            raise

    def create_gms_vm_on_kvm_hypervisor(self, hypervisor_sess):
        try:
            self.step.genStep("create_vm_on_kvm_hypervisor")
            hypervisor_sess.execute("cd /root/Downloads")
            hypervisor_sess.execute("virsh destroy {}".format(self.vm_name))
            hypervisor_sess.execute("virsh undefine {}".format(self.vm_name))
            hypervisor_sess.execute("rm -rf /root/Downloads/{}".format(self.gms_build))
            self.step.genStep("create dir and download the {} image".format(self.gms_build))
            hypervisor_sess.execute("mkdir {}".format(self.gms_build))
            hypervisor_sess.execute("cd {}".format(self.gms_build))
            self.step.genInfo(("wget http://" + lab_credentials.get('ip_2170') + "/builds/orchestrator/{}/Orchestrator-{}.qcow2").format(
                self.gms_build, self.gms_build.rsplit(".", 1)[0]))
            hypervisor_sess.execute(
                ("wget http://" + lab_credentials.get('ip_2170') + "/builds/orchestrator/{}/Orchestrator-{}.qcow2").format(
                    self.gms_build, self.gms_build.rsplit(".", 1)[0]))
            logger.info(hypervisor_sess.execute(
                "virt-install --name={} --import --noautoconsole --vcpus=2 --ram=4096 "
                "--disk path=/root/Downloads/{}/Orchestrator-{}.qcow2,format=qcow2,bus=virtio,cache=none --network "
                "bridge=mgmt0,model=virtio --os-type=linux --os-variant=fedora26 -m={}".format(self.vm_name,
                    self.gms_build, self.gms_build.rsplit(".", 1)[0], self.gms_details['gms_mac'])))
            time.sleep(120)
            self.clear_buffer(hypervisor_sess)
            # virsh domiflist
            virsh_list = hypervisor_sess.execute("virsh list")
            logger.info(virsh_list)
            # assert_true("GMS" in virsh_list and "running" in virsh_list)
            virsh_domiflist = hypervisor_sess.execute("virsh domiflist GMS_0")
            logger.info(virsh_domiflist)
            # assert_true(self.mac_address in virsh_domiflist)
        except AssertionError as e:
            self.step.genWarning("Exception: %s" % e)
            raise


    @retry(Exception, delay=5, tries=2)
    def remove_gms_vm_on_kvw_hypervisor(self, hypervisor_sess):
        try:
            self.step.genStep("remove_vm_on_kvw_hypervisor")
            self.clear_buffer(hypervisor_sess)
            logger.info(hypervisor_sess.execute("virsh destroy %s" % self.vm_name))
            logger.info(hypervisor_sess.execute("virsh undefine %s" % self.vm_name))
            logger.info(hypervisor_sess.execute("rm -rf /root/Downloads/%s" % self.gms_build))
            self.clear_buffer(hypervisor_sess)
            self.step.genStep("verify clean up of vm on hypervisor")
            virsh_list = hypervisor_sess.execute("virsh list")
            logger.info(virsh_list)
            assert_false(self.vm_name in virsh_list)
        except Exception as error:
            logger.info(error)
            raise

    @retry(Exception, delay=5, tries=2)
    def remove_secondgms_vm_on_kvw_hypervisor(self, hypervisor_sess):
        try:
            self.step.genStep("remove_vm_on_kvw_hypervisor")
            self.clear_buffer(hypervisor_sess)
            logger.info(hypervisor_sess.execute("virsh destroy %s" % self.vm_name_1))
            logger.info(hypervisor_sess.execute("virsh undefine %s" % self.vm_name_1))
            logger.info(hypervisor_sess.execute("rm -rf /root/Desktop/%s" % self.gms_build))
            self.clear_buffer(hypervisor_sess)
            self.step.genStep("verify clean up of vm on hypervisor")
            virsh_list = hypervisor_sess.execute("virsh list")
            logger.info(virsh_list)
            assert_false(self.vm_name in virsh_list)
        except Exception as error:
            logger.info(error)
            raise

    @retry(Exception, delay=30, tries=10)
    def gms_portal_config_and_approve(self, cli_session):
        try:
            self.step.genStep("Removing Known_hosts on the local-vm/slave-node")
            os.system("ssh-keygen -R {}".format(self.gms_details['mgmt_addr']))
            self.step.genStep("Config the Portal details and approve gms on portal")
            self.deployed_gmssession = session.Gms_Shell(self.gms_details)
            self.portal.decommissionAllGMS(self.portal_account_id)
            time.sleep(60)
            cli_session.sendline("cd /home/gms/gms")
            cli_session.expect("gms@orchestrator:/home/gms/gms\$")
            cli_session.sendline("./mysql.sh")
            cli_session.expect(["mysql>"], timeout=60)
            cli_session.sendline("select * from gmsconfig where RESOURCE_BASE='/spPortal';")
            cli_session.expect(["mysql>"], timeout=30)
            output = (cli_session.before).decode('UTF-8')
            self.step.genInfo(output)
            cli_session.sendline(
                "UPDATE gmsconfig SET CONFIG_DATA='{\"host\":\"portal.example.com\", \"port\":443, \"registration\":{\"account\":\"ExampleAccount\",\"key\":\"<portal-account-key>\",\"group\":\"\",\"site\":\"\"}}' WHERE RESOURCE_BASE='/spPortal';"
            )
            cli_session.expect(["mysql>"], timeout=30)
            output = (cli_session.before).decode('UTF-8')
            self.step.genInfo(output)
            cli_session.sendline("select * from gmsconfig where RESOURCE_BASE='/spPortal';")
            cli_session.expect(["mysql>"], timeout=30)
            output = (cli_session.before).decode('UTF-8')
            self.step.genInfo(output)
            cli_session.sendline("exit")
            cli_session.sendline("cd")
            cli_session.expect("gms@orchestrator:/home/gms\$")
            GmsTestGlobals.GMSHOST = GmsTestGlobals.getGMSHost()
            GmsTestGlobals.GMSHOST['mgmt_addr'] = self.gms_details['mgmt_addr']
            postGmsRestSession(GmsRestURL.SPPORTAL_REGISTRATION, {})
            time.sleep(60)
            # self.portal.approveAll(self.portal_account_id)
            self.verfiy_gms_staus()
        except Exception as error:
            logger.info(error)
            raise

    @retry(Exception, delay=30, tries=10)
    def verfiy_gms_staus(self):
        try:
            self.portal.approveAll(self.portal_account_id)
            self.step.genStep("verify gms status on gms CLI")
            status = self.deployed_gmssession.execute("/bin/systemctl status gms.service", timeout=10)
            assert_true("active (running)" in status)
            self.step.genStep("succesfully verified gms status on gms CLI")
            self.step.genStep("verify portal registration status on gms")
            out = getGmsRestSession(GmsRestURL.SPPORTAL_REGISTRATION)
            logger.info(out)
            assert_true(True == out["registered"], "GMS not registered with portal")
        except Exception as error:
            logger.info(error)
            raise

    # @retry(Exception, delay=10, tries=2)
    def gms_admin_and_root_password_change(self, hypervisor_session, mgmt_addr=None):
        if mgmt_addr is None:
            mgmt_addr = self.gms_details['mgmt_addr']
        self.step.genStep("Removing Known_hosts on the centos")
        hypervisor_session.sendline("ssh-keygen -R {}".format(mgmt_addr))
        hypervisor_session.expect(["updated", pexpect.EOF, pexpect.TIMEOUT], timeout=30)
        self.step.genStep("ssh to newly created VM")
        hypervisor_session.sendline("ssh admin@%s" % mgmt_addr)
        hypervisor_session.expect(r'Are you sure you want to continue connecting \(yes/no/\[fingerprint\]\)\?')
        hypervisor_session.sendline('yes')
        hypervisor_session.expect(r"admin@.*'s password:")
        hypervisor_session.sendline(lab_credentials.get('lab_password'))
        # Admin password prompts
        hypervisor_session.expect(r">>> New admin password:")
        hypervisor_session.sendline(self.gms_details['password'])
        hypervisor_session.expect(r">>> Password is valid")
        hypervisor_session.expect(r">>> Confirm new admin password:")
        hypervisor_session.sendline(self.gms_details['password'])
        hypervisor_session.expect(r">>> Confirmation matches")

        # Root password prompts
        hypervisor_session.expect(r">>> New root password:")
        hypervisor_session.sendline(self.gms_details['password'])
        hypervisor_session.expect(r">>> Password is valid")
        hypervisor_session.expect(r">>> Confirm new root password:")
        hypervisor_session.sendline(self.gms_details['password'])
        hypervisor_session.expect(r">>> Confirmation matches")

        # Success message
        hypervisor_session.expect(r"Sucessfully updated passwords")
        hypervisor_session.sendline("exit")
        self.step.genInfo(hypervisor_session.before)

    def wait_for_nginx_service_running(self, vm_session, retries=20, delay=30):
        """
        Waits for the GMS service to be active (running) on the VM.
        :param vm_session: Session object to execute commands on the VM.
        :param retries: Number of times to check the service status.
        :param delay: Seconds to wait between retries.
        :raises Exception: If service is not running after all retries.
        """
        self.step.genStep("Waiting for nginx service to be active (running)")
        for attempt in range(retries):
            vm_session.sendline("service nginx status")
            vm_session.expect("gms@orchestrator:", timeout=30)
            output = (vm_session.before).decode('UTF-8')
            self.step.genInfo(output)
            if "Active: activating" in output:
                self.step.genInfo("Still activating nginx service, wait for next retry")
            if "active (running)" in output:
                self.step.genInfo("nginx service is running now")
                return True
            time.sleep(delay)
        raise Exception("nginx service is not running after {} retries.".format(retries))

    def wait_for_gms_service_running(self, vm_session, retries=20, delay=30):
        """
        Waits for the GMS service to be active (running) on the VM.
        :param vm_session: Session object to execute commands on the VM.
        :param retries: Number of times to check the service status.
        :param delay: Seconds to wait between retries.
        :raises Exception: If service is not running after all retries.
        """
        self.step.genStep("Waiting for gms service to be active (running)")
        for attempt in range(retries):
            vm_session.sendline("service gms status")
            vm_session.expect("gms@orchestrator:", timeout=30)
            output = (vm_session.before).decode('UTF-8')
            self.step.genInfo(output)
            if "Active: activating" in output:
                self.step.genInfo("Still activating gms service, wait for next retry")
            elif "active (running)" in output:
                self.step.genInfo("gms service is running now")
                return True
            time.sleep(delay)
        raise Exception("GMS service is not running after {} retries.".format(retries))

    @retry(Exception, delay=30, tries=10)
    def remove_orchestrator_from_portal(self):
        try:
            self.portal.decommissionAllGMS(self.portal_account_id)
            time.sleep(60)
        except Exception as e:
            logger.info(e)
            raise

    def clear_buffer(self, *child):
        for s in child:
            try:
                s.sendline(' ')
                time.sleep(4)
                s.sendline('')
                time.sleep(4)
                s.read_nonblocking(1000000, 2)
            except pexpect.TIMEOUT or pexpect.EOF:
                pass
            finally:
                s.prompt(1)

    @retry(Exception, delay=60, tries=5)
    def login_to_VM(self, vm_ip, username='admin', password=None, os_name='centos'):
        if password is None:
            password = lab_credentials.get('lab_password')
        self.step.genInfo("Login to {} as user {}".format(vm_ip, username))
        self.step.genInfo('/usr/bin/ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no {}@{}'.format(
            username, vm_ip))
        try:
            vm_session = pexpect.spawn(
                '/usr/bin/ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no {}@{}'.format(username, vm_ip),
                timeout=120)
            vm_session.expect("{}@{}'s password:".format(username, vm_ip), timeout=120)
            vm_session.sendline(password)
            if os_name == 'rockylinuxos':
                vm_session.expect("[{}@orchestrator ~]$".format(username))
                vm_session.sendline("sudo su - gms")
                vm_session.expect("\[sudo\] password for admin: ", timeout=60)
                vm_session.sendline(lab_credentials.get('lab_password'))
                vm_session.expect("gms@orchestrator:/home/gms\$", timeout=60)
            else:
                vm_session.expect("gms@orchestrator:/home/gms\$")
            self.step.genStep("logged in")
            return vm_session
        except Exception as error:
            logger.info(error),
            raise

    def login_as_default_usr_pass(self, vm_ip, username='admin', password=None):
        if password is None:
            password = lab_credentials.get('lab_password')
        self.step.genInfo("Login to {} as user {}".format(vm_ip, username))
        vm_session1 = pexpect.spawn(
            '/usr/bin/ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no {}@{}'.format(username, vm_ip),
            timeout=120)
        vm_session1.expect("{}@{}'s password:".format(username, vm_ip), timeout=120)
        vm_session1.sendline(password)
        vm_session1.expect("{}@{}'s password:".format(username, vm_ip), timeout=120)
        self.step.genStep("login failed")
        output = (vm_session1.before).decode('UTF-8')
        self.step.genInfo(output)
        time.sleep(60)
        return output

    def logout_from_VM(self, vm_sess):
        vm_sess.sendline("exit")
        self.step.genStep("logged out")

    @retry(Exception, delay=30, tries=3)
    def get_gms_service_details(self, vm_session):
        self.step.genStep("Get gms service status through cli command")
        data = None
        try:
            for i in range(20):
                vm_session.sendline("service gms status")
                # time.sleep(3)
                # vm_session.sendline('\x03')
                vm_session.expect("gms@orchestrator:")
                output = (vm_session.before).decode('UTF-8')
                self.step.genInfo(output)
                if "active (running)" in output:
                    data = output
                    break
                else:
                    time.sleep(10)
            return data
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise
    @retry(Exception, delay=30, tries=3)
    def get_sc_service_details(self, vm_session):
        self.step.genStep("Default users 'gms' and 'admin' on the VM")
        data = None
        try:
            for i in range(20):
                vm_session.sendline("service sc status")
                # time.sleep(3)
                # vm_session.sendline('\x03')
                vm_session.expect("gms@orchestrator:")
                output = (vm_session.before).decode('UTF-8')
                self.step.genInfo(output)
                if "active (running)" in output:
                    self.step.genInfo("Checking the SC service five times, with a 5-second interval each time")
                    data = output
                    for j in range(5):
                        vm_session.sendline("service sc status")
                        vm_session.expect("gms@orchestrator:")
                        output1 = (vm_session.before).decode('UTF-8')
                        self.step.genInfo(output1)
                        if "active (running)" in output1:
                            time.sleep(5)
                        else:
                            data = output1
                            break
                    break
                else:
                    time.sleep(10)
            return data
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    def verify_gms_users(self, vm_session):
        self.step.genStep("Default users 'gms' and 'admin' on the VM")
        try:
            vm_session.sendline("cat /etc/passwd")
            # vm_session.expect("\r\n")
            # self.step.genInfo(vm_session.before)
            vm_session.expect("gms@orchestrator:")
            output = (vm_session.before).decode('UTF-8')
            self.step.genInfo(output)
            return output
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    def verify_firewall(self, vm_session):
        self.step.genStep("Verify firewall is running and ")
        try:
            vm_session.sendline("su - root")
            vm_session.expect("Password:")
            vm_session.sendline(lab_credentials.get('lab_password'))
            vm_session.expect("root@orchestrator:")
            vm_session.sendline("firewall-cmd --state")
            vm_session.expect("root@orchestrator:")
            output = (vm_session.before).decode('UTF-8')
            self.step.genInfo(output)
            vm_session.sendline("firewall-cmd --list-services")
            vm_session.expect("root@orchestrator:")
            output1 = (vm_session.before).decode('UTF-8')
            if "cockpit" in output1:
                vm_session.sendline("firewall-cmd --permanent --remove-service cockpit")
                vm_session.expect("root@orchestrator:")
                vm_session.sendline("firewall-cmd --reload")
                vm_session.expect("root@orchestrator:")
                time.sleep(10)
            vm_session.sendline("firewall-cmd --list-services")
            vm_session.expect("root@orchestrator:")
            output2 = (vm_session.before).decode('UTF-8')
            vm_session.sendline("exit")
            vm_session.expect("gms@orchestrator:")
            self.step.genInfo(output2)
            return output.strip().split("\r\n"), output2.strip().split("\r\n")
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    def update_resolve_conf(self, vm_session, os_name='centos'):
        self.step.genStep(("Add nameserver " + lab_credentials.get('ip_0385') + " in resolve.conf file"))
        try:
            if os_name == 'rockylinuxos':
                vm_session.sendline("exit")
                vm_session.expect("admin@orchestrator:/home/admin\$")
                vm_session.sendline("sudo -s")
                # vm_session.expect('\[sudo\] password for admin:', timeout=60)
                # vm_session.sendline("<redacted>")
                vm_session.expect("root@orchestrator:/home/admin\$")
                vm_session.sendline("firewall-cmd --state")
                vm_session.expect("root@orchestrator:\/home\/admin\$")
                output = (vm_session.before).decode('UTF-8')
                self.step.genInfo(output)
                vm_session.sendline(("sed -i '3 i nameserver " + lab_credentials.get('ip_0385') + "' /etc/resolv.conf"))
                vm_session.expect("root@orchestrator:\/home\/admin\$")
                output1 = (vm_session.before).decode('UTF-8')
                vm_session.sendline("exit")
                vm_session.expect("admin@orchestrator:\/home\/admin\$")
                self.step.genInfo((vm_session.before).decode('UTF-8'))
                self.step.genInfo(output1)
                vm_session.sendline("sudo su - gms")
                vm_session.expect("gms@orchestrator:/home/gms\$")
                return output1
            else:
                vm_session.sendline("su - root")
                vm_session.expect("Password:", timeout=120)
                vm_session.sendline(lab_credentials.get('lab_password'))
                vm_session.expect("root@orchestrator:")
                vm_session.sendline("firewall-cmd --state")
                vm_session.expect("root@orchestrator:")
                output = (vm_session.before).decode('UTF-8')
                self.step.genInfo(output)
                vm_session.sendline(("sed -i '3 i nameserver " + lab_credentials.get('ip_0385') + "' /etc/resolv.conf"))
                vm_session.expect("root@orchestrator:")
                output1 = (vm_session.before).decode('UTF-8')
                vm_session.sendline("exit")
                vm_session.expect("gms@orchestrator:")
                self.step.genInfo((vm_session.before).decode('UTF-8'))
                self.step.genInfo(output1)
                return output1
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    def verify_syslog_proxy_open_ports(self, vm_session, syslog_proxy_ports):
        self.step.genStep("Verify only these tcp ports are open")
        try:
            vm_session.sendline("su - root")
            vm_session.expect("Password:", timeout=120)
            vm_session.sendline(lab_credentials.get('lab_password'))
            vm_session.expect("root@orchestrator:")
            vm_session.sendline("netstat -tulpn | grep LISTEN")
            vm_session.expect("root@orchestrator:")
            output = (vm_session.before).decode('UTF-8')
            vm_session.sendline("exit")
            vm_session.expect("gms@orchestrator:")
            self.step.genInfo((vm_session.before).decode('UTF-8'))
            self.step.genInfo(output)
            all_lines = output.splitlines()
            final_list = []
            all_lines.pop(0)
            for line in all_lines:
                sub_list = line.split()
                final_list.append(sub_list[3])
            if not self.compare_gms_version(self.gms_build, "9.4.0"):
                self.step.genInfo("Ignore the {} tcp port check, it is supported from 9.4.x".format(
                    self.syslog_proxy_ports[3]))
                self.syslog_proxy_ports.pop(3)
                syslog_proxy_ports.pop(3)
            self.step.genInfo("Expected: {}".format(syslog_proxy_ports))
            self.step.genInfo("Actual: {}".format(final_list))
            for val in syslog_proxy_ports:
                if val in final_list:
                    ind = final_list.index(val)
                    final_list.pop(ind)
            self.step.genInfo("Unexpected port list {}".format(final_list))
            return final_list
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    def verify_tcp_open_ports(self, vm_session, open_ports):
        self.step.genStep("Verify only these tcp ports are open")
        try:
            vm_session.sendline("su - root")
            vm_session.expect("Password:", timeout=120)
            vm_session.sendline(lab_credentials.get('lab_password'))
            vm_session.expect("root@orchestrator:")
            vm_session.sendline("netstat -tulpn")
            vm_session.expect("root@orchestrator:")
            output = (vm_session.before).decode('UTF-8')
            vm_session.sendline("exit")
            vm_session.expect("gms@orchestrator:")
            self.step.genInfo((vm_session.before).decode('UTF-8'))
            self.step.genInfo(output)
            all_lines = output.splitlines()
            lines = copy.deepcopy(all_lines)
            proto_ind = [ind for ind, val in enumerate(all_lines) if val.startswith('Proto')][0]
            lines = lines[proto_ind + 1:]
            main_list = []
            for line in lines:
                sub_list = line.split()
                if len(sub_list) == 6 and "LISTEN" not in line:
                    sub_list.insert(-1, "-")
                main_list.append(sub_list)
            final_list = [col[3] for col in main_list]
            if not self.compare_gms_version(self.gms_build, "9.4.0"):
                self.step.genInfo("Ignore the {} tcp port check, it is supported from 9.4.x".format(
                    self.tcp_ip_ports[3]))
                self.syslog_proxy_ports.pop(3)
                open_ports.pop(3)
            self.step.genInfo("Expected: {}".format(open_ports))
            self.step.genInfo("Actual: {}".format(final_list))
            for val in open_ports:
                if val in final_list:
                    ind = final_list.index(val)
                    final_list.pop(ind)
            self.step.genInfo("Unexpected port list {}".format(final_list))
            return final_list
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    def verify_os(self, vm_session):
        self.step.genStep("Default current OS")
        try:
            vm_session.sendline("cat /etc/redhat-release")
            vm_session.expect("gms@orchestrator:")
            output = (vm_session.before).decode('UTF-8')
            self.step.genInfo(output)
            rl_flag = False
            if self.compare_gms_version(self.gms_build, "9.4.0"):
                rl_flag = True
            elif self.gms_build.startswith("9.3"):
                if self.compare_gms_version(self.gms_build, "9.3.2"):
                    rl_flag = True
            elif self.gms_build.startswith("9.2"):
                if self.compare_gms_version(self.gms_build, "9.2.9"):
                    rl_flag = True
            elif self.gms_build.startswith("9.1"):
                if self.compare_gms_version(self.gms_build, "9.1.8"):
                    rl_flag = True
            if rl_flag:
                return self.operating_system_rocky_linux in output
            else:
                return self.operating_system in output
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    def verify_python_version(self, vm_session):
        self.step.genStep("Default current OS")
        try:
            vm_session.sendline("python3 --version")
            vm_session.expect("gms@orchestrator:")
            output = (vm_session.before).decode('UTF-8')
            self.step.genInfo(output)
            return output
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    def verify_orch_setup_options(self, vm_session, vm_platform):
        self.step.genStep("Verify orch-setup script(as admin user) options")
        try:
            if vm_platform == "xen" or vm_platform == "kvm" or vm_platform == "hyperv":
                vm_session.sendline("exit")
                vm_session.expect("admin@orchestrator:/home/admin\$")
                vm_session.sendline("cd /home/gms/gms")
                vm_session.expect("admin@orchestrator:/home/gms/gms\$")
                vm_session.sendline("python orch-setup.py -u")
                vm_session.expect("admin@orchestrator:/home/gms/gms\$")
                output = (vm_session.before).decode('UTF-8')
                self.step.genInfo(output)
                vm_session.sendline("python orch-setup.py -c")
                time.sleep(3)
                vm_session.sendline('\x03')
                vm_session.expect("admin@orchestrator:/home/gms/gms\$")
                output1 = (vm_session.before).decode('UTF-8')
                self.step.genInfo(output1)
                vm_session.sendline("python orch-setup.py -p")
                time.sleep(3)
                vm_session.sendline('\x03')
                vm_session.expect("admin@orchestrator:/home/gms/gms\$")
                output2 = (vm_session.before).decode('UTF-8')
                self.step.genInfo(output2)
                # vm_session.sendline("python orch-setup.py -m")
                # time.sleep(3)
                # vm_session.sendline('\x03')
                # vm_session.expect("admin@orchestrator:/home/gms/gms\$")
                # output3 = (vm_session.before).decode('UTF-8')
                # self.step.genInfo(output3)
                vm_session.sendline("sudo su - gms")
                # vm_session.expect("[gms@orchestrator:\/home\/gms]", timeout=60)
                index = vm_session.expect(["password for admin:", "gms@orchestrator:/home/gms\$"], timeout=60)
                if index == 0:
                    vm_session.sendline(lab_credentials.get('lab_password'))
            else:
                vm_session.sendline("exit")
                vm_session.expect("[admin@orchestrator ~]$")
                vm_session.sendline("cd /home/gms/gms")
                vm_session.expect("\[admin@orchestrator gms\]\$")
                vm_session.sendline("python orch-setup.py -u")
                vm_session.expect("\[admin@orchestrator gms\]\$")
                output = (vm_session.before).decode('UTF-8')
                self.step.genInfo(output)
                vm_session.sendline("python orch-setup.py -c")
                time.sleep(3)
                vm_session.sendline('\x03')
                vm_session.expect("\[admin@orchestrator gms\]\$")
                output1 = (vm_session.before).decode('UTF-8')
                self.step.genInfo(output1)
                vm_session.sendline("python orch-setup.py -p")
                time.sleep(3)
                vm_session.sendline('\x03')
                vm_session.expect("\[admin@orchestrator gms\]\$")
                output2 = (vm_session.before).decode('UTF-8')
                self.step.genInfo(output2)
                # vm_session.sendline("python orch-setup.py -m")
                # time.sleep(3)
                # vm_session.sendline('\x03')
                # vm_session.expect("\[admin@orchestrator gms\]\$")
                # output3 = (vm_session.before).decode('UTF-8')
                # self.step.genInfo(output3)
                vm_session.sendline("sudo su - gms")
                # vm_session.expect("[gms@orchestrator:\/home\/gms]", timeout=60)
                index = vm_session.expect(["password for admin:", "[gms@orchestrator:\/home\/gms]"], timeout=60)
                if index == 0:
                    vm_session.sendline(lab_credentials.get('lab_password'))

            # return output, output1, output2, output3
            return output, output1, output2, None
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    retry(Exception, delay=30, tries=3)
    def verify_swap_memory(self, vm_session):
        self.step.genStep("Verify Swap memory on the VM")
        try:
            vm_session.sendline("free -h")
            vm_session.expect(["gms@orchestrator"], timeout= 10)
            output = (vm_session.before).decode('UTF-8')
            self.step.genInfo(output)
            a = output.split('\n')
            b = a[-2].split()
            swap_dict = dict()
            swap_dict['swap'] = dict()
            swap_dict['swap']['total'] = b[1]
            swap_dict['swap']['used'] = b[2]
            swap_dict['swap']['free'] = b[3]
            self.step.genInfo(swap_dict)
            return swap_dict
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    retry(Exception, delay=30, tries=3)
    def verify_uuid_from_mysql(self, vm_session):
        self.step.genStep("Verify UUID on the VM")
        try:
            vm_session.sendline("cd /home/gms/gms")
            vm_session.sendline("./mysql.sh")
            vm_session.expect(["mysql>"], timeout=60)
            vm_session.sendline(
                'select * from gmsconfig where resource_Base in (\'\/gmsUuid\', \'\/gms\/usageInfo\/uuid\', \'\/gmsPortalObjectId\');')
            vm_session.expect(["mysql>"], timeout=30)
            output = (vm_session.before).decode('UTF-8')
            vm_session.sendline("exit")
            vm_session.expect("gms@orchestrator:")
            vm_session.sendline("cd")
            vm_session.expect("gms@orchestrator:")
            self.step.genInfo(output)
            a = output.split('\r\n')
            b = a[-5].split('|')[-4].strip()
            self.step.genInfo(b)
            return b
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    retry(Exception, delay=30, tries=3)
    def verify_platforms(self, vm_session):
        self.step.genStep("Default users 'gms' and 'admin' on the VM")
        try:
            vm_session.sendline("cat /home/gms/platform.conf")
            vm_session.expect("gms@orchestrator:")
            output = (vm_session.before).decode('UTF-8')
            self.step.genInfo(output)
            a = output.split('\r\n')
            return a[-2]
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    retry(Exception, delay=30, tries=3)
    def verify_db_server_stop_start(self, vm_session):
        self.step.genStep("Verify dbserver start/stop")
        try:
            # vm_session.sendline("su - root")
            # vm_session.expect("Password:", timeout=120)
            # vm_session.sendline("<redacted>")
            # vm_session.expect("root@orchestrator:")
            vm_session.sendline("cd /home/gms/gms")
            vm_session.expect("gms@orchestrator:")
            vm_session.sendline("./dbserver status")
            time.sleep(5)
            index = vm_session.expect(["[sudo] password for admin:", "gms@orchestrator:"], timeout=120)
            if index == 0:
                vm_session.sendline(lab_credentials.get('lab_password'))
            output2 = (vm_session.before).decode('UTF-8')
            d = output2.split('\r\n')
            self.step.genInfo("DB server status: {}".format(d))
            vm_session.sendline("./dbserver stop")
            vm_session.expect("gms@orchestrator:", timeout=240)
            output = (vm_session.before).decode('UTF-8')
            a = output.split('\r\n')
            self.step.genInfo("DB server stop: {}".format(a))
            # vm_session.sendline("systemctl stop gms")
            # vm_session.expect("root@orchestrator:\/home\/gms\/gms\$", timeout=240)
            # vm_session.sendline("systemctl start gms")
            # vm_session.expect("root@orchestrator:\/home\/gms\/gms\$", timeout=180)
            vm_session.sendline("./dbserver start")
            # time.sleep(120)
            # self.step.genStep("ctrl + c")
            # vm_session.sendline('\x03')
            vm_session.expect("gms@orchestrator:", timeout=120)
            output1 = (vm_session.before).decode('UTF-8')
            vm_session.sendline("cd /home/gms")
            vm_session.expect("gms@orchestrator:")
            b = output1.split('\r\n')
            self.step.genInfo("DB server start: {}".format(d))
            self.step.genInfo("DB server start: {}".format(a))
            self.step.genInfo("DB server start: {}".format(b))
            return a, b, d
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    retry(Exception, delay=30, tries=3)
    def verify_dot_not_in_path_var(self, vm_session):
        self.step.genStep("Dot(.) should not be in $PATH")
        try:
            vm_session.sendline("cat $PATH")
            vm_session.expect("gms@orchestrator:")
            output = (vm_session.before).decode('UTF-8')
            self.step.genInfo(output)
            a = output.split('\r\n')
            self.step.genInfo(a[-2])
            return a[-2]
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    retry(Exception, delay=30, tries=3)
    def verify_nslookup_output(self, vm_session):
        self.step.genStep("Verify nslookup output")
        try:
            vm_session.sendline("nslookup google.com")
            vm_session.expect("gms@orchestrator:", timeout=120)
            output = (vm_session.before).decode('UTF-8')
            self.step.genInfo(output)
            return output
            # a = output.split('\r\n')
            # self.step.genInfo(a[-2])
            # return a[-2]
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    retry(Exception, delay=30, tries=3)
    def verify_dig_output(self, vm_session):
        self.step.genStep("Verify dig output")
        try:
            vm_session.sendline("dig google.com")
            vm_session.expect("gms@orchestrator:", timeout=120)
            output = (vm_session.before).decode('UTF-8')
            self.step.genInfo(output)
            return output
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    retry(Exception, delay=30, tries=3)
    def verify_whois_output(self, vm_session):
        self.step.genStep("Verify whois output")
        try:
            vm_session.sendline(("whois " + lab_credentials.get('ip_0385')))
            vm_session.expect("gms@orchestrator:", timeout=120)
            output = (vm_session.before).decode('UTF-8')
            self.step.genInfo(output)
            return output
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    retry(Exception, delay=30, tries=3)
    def verify_ulimit_output(self, vm_session):
        self.step.genStep("Verify \'ulimit -n\' output")
        try:
            vm_session.sendline("ulimit -n")
            vm_session.expect("gms@orchestrator:")
            output = (vm_session.before).decode('UTF-8')
            self.step.genInfo(output)
            a = output.split('\r\n')
            self.step.genInfo(a[-2])
            return a[-2]
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    retry(Exception, delay=30, tries=3)
    def verify_openssl_version(self, vm_session, os_name='centos'):
        self.step.genStep("Verify openssl version")
        try:
            vm_session.sendline("openssl version")
            vm_session.expect("gms@orchestrator:")
            output = (vm_session.before).decode('UTF-8')
            if os_name == 'centos':
                if "1.0.2zg" not in output:
                    vm_session.sendline("su - root")
                    vm_session.expect("Password:", timeout=120)
                    vm_session.sendline(lab_credentials.get('lab_password'))
                    vm_session.expect("root@orchestrator:")
                    vm_session.sendline(("wget http://" + lab_credentials.get('ip_2170') + "/builds/openssl/Orchestrator_CentOS_RPM_2023_03_13.zip"))
                    vm_session.expect("root@orchestrator:")
                    vm_session.sendline("unzip Orchestrator_CentOS_RPM_2023_03_13.zip")
                    index = vm_session.expect(["openssl-1.0.2zg-2.el7.x86_64.rpm?", "root@orchestrator:"])
                    if index == 0:
                        vm_session.sendline("A")
                        vm_session.expect("root@orchestrator:")
                    vm_session.sendline("./install_orchestrator_rpms.sh")
                    vm_session.expect("root@orchestrator:")
                    vm_session.sendline("exit")
                    vm_session.expect("gms@orchestrator:")
                    vm_session.sendline("openssl version")
                    vm_session.expect("gms@orchestrator:")
                    output = (vm_session.before).decode('UTF-8')
            self.step.genInfo(output)
            a = output.split('\r\n')
            self.step.genInfo(a[-2])
            return a[-2]
            # return output
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    def get_fips_mode(self, vm_session):
        self.step.genStep("Getting FIPS mode details")
        vm_session.sendline("cat /proc/sys/crypto/fips_enabled")
        index = vm_session.expect(["[sudo] password for admin:", "gms@orchestrator:/home/gms\$"], timeout=60)
        if index == 0:
            vm_session.sendline(lab_credentials.get('lab_password'))
        output = (vm_session.before).decode('UTF-8')
        self.step.genInfo(output)
        a = output.split('\r\n')
        self.step.genInfo(a[-2])
        return a[-2]

    def verify_fips_mode(self, vm_session):
        curr_mode = self.get_fips_mode(vm_session)
        rl_flag = False
        if self.compare_gms_version(self.gms_build, "9.4.0"):
            rl_flag = False
        if rl_flag:
            return self.fips_enabled == curr_mode
        else:
            return self.fips_disabled == curr_mode

    def config_fips_mode(self, vm_session, mode='enable'):
        self.step.genStep("Config FIPS mode {}".format(mode))
        curr_mode = self.get_fips_mode(vm_session)
        self.step.genInfo(curr_mode)
        if mode == 'enable':
            if curr_mode != "1":
                vm_session.sendline("su - root")
                index = vm_session.expect(["Password:", "root@orchestrator"], timeout=10)
                if index == 0:
                    vm_session.sendline(lab_credentials.get('lab_password'))
                vm_session.expect("root@orchestrator")
                self.step.genStep("fips mode enable")
                vm_session.sendline("fips-mode-setup --enable")
                time.sleep(300)
                vm_session.expect("root@orchestrator")
                self.step.genStep("rebooting GMS VM")
                vm_session.sendline("reboot")
                time.sleep(60)
        if mode == 'disable':
            if curr_mode != "0":
                vm_session.sendline("su - root")
                index = vm_session.expect(["Password:", "root@orchestrator"], timeout=10)
                if index == 0:
                    vm_session.sendline(lab_credentials.get('lab_password'))
                vm_session.expect("root@orchestrator")
                self.step.genStep("fips mode disable")
                vm_session.sendline("fips-mode-setup --disable")
                time.sleep(300)
                vm_session.expect("root@orchestrator")
                self.step.genStep("rebooting GMS VM")
                vm_session.sendline("reboot")
                time.sleep(120)

    def reboot_gms(self, vm_session, username='admin'):
        self.step.genStep("rebooting GMS VM")
        vm_session.sendline("reboot")

    def compare_gms_version(self, gms_ver, exp_ver):
        self.step.genStep("GMS ")
        gms_build = ".".join(gms_ver.split(".")[:-1])
        gms_num = int(gms_build.replace(".", ""))
        exp_num = int(exp_ver.replace(".", ""))
        if gms_num >= exp_num:
            return True
        return False

    def create_gms_rest_session(self):
        login_url = "https://{}/gms/rest/authentication/login".format(self.gms_details['mgmt_addr'])
        login_data = {
            "loginType": 0,
            "password": self.gms_details['password'],
            "token": "",
            "user": self.gms_details['login'],
            "randomizer": "",
            "isEncrypted": False
        }
        self.step.genInfo(login_data)
        # response = self.session.post(login_url, json=login_data, verify=False)
        max_retries = 5
        retry_count = 0
        cookies = None
        while retry_count < max_retries:
            try:
                # Code block to attempt to configure the job right
                # ...
                response = self.session.post(login_url, json=login_data, verify=False, timeout=120)
                response.raise_for_status()
                self.step.genInfo("Success login")
                cookies = response.cookies
                # If the code block succeeds, break out of the loop
                break
            except Exception as e:
                self.step.genInfo("Error occurred: {e}")
                time.sleep(10)
                # Increment the retry count
                retry_count += 1
                self.step.genInfo("Retrying... ({retry_count}/{max_retries})")
        else:
            self.step.genInfo("Maximum number of retries reached. Exiting...")
        self.csrf_token = cookies.get_dict()['orchCsrfToken']
        self.get_headers = {
            "accept": "*/*",
            "X-XSRF-Token": self.csrf_token,
            "Content-Type": 'application/json; charset=utf-8',
        }
        return cookies

    def create_gms_back_up(self, tg_sess, protocol=3):
        """
        @param tg_sess: TG session to verify the no backup file present in /tmp/ directory
        @type tg_sess: object
        @param backup_path: directory where backup file is stored in TG
        @type backup_path: str
        @param protocol: 3 (SCP), 2 (FTP), 6 (SFTP), 4 (HTTP), 5 (HTTPS)
        @type protocol: int
        @param hostname: <redacted-ip> (tg1-fc14)
        @type hostname: str
        @param username: TG username
        @type username: str
        @param password: TG password
        @type password: str
        @return: API response
        @rtype: str
        """
        self.remove_gms_back_up_in_tg(tg_sess)
        self.create_gms_rest_session()
        self.add_new_label()
        time.sleep(5)
        self.verify_new_label()

        post_url = "https://{}/gms/rest/gms/backup/config".format(self.gms_details['mgmt_addr'])
        post_data = {
            "protocol": protocol,
            "hostname": self.tg1_fc14_ip,
            "username": self.tg1_fc14_username,
            "password": self.tg1_fc14_password,
            "directory": '/tmp/',
            "port": 22,
            "maxBackups": 10
        }
        response = self.session.post(post_url, headers=self.get_headers, json=post_data, verify=False)
        response.raise_for_status()
        res = response.json()
        self.config_back_up_job()
        time.sleep(60)
        return res

    def config_back_up_job(self):
        post_data = {
            "jobCategory": 3,
            "schedule": {
                "runNow": True
            },
            "config": {
                "protocol": 3,
                "hostname": self.tg1_fc14_ip,
                "username": self.tg1_fc14_username,
                "password": self.tg1_fc14_password,
                "directory": '/tmp/',
                "port": 22,
                "maxBackups": 10
            },
            "targetAppliance": {
                "groupPks": [
                    "0.Network"
                ],
                "nePks": []
            }
        }
        post_url = "https://{}/gms/rest/gms/job".format(self.gms_details['mgmt_addr'])
        response = self.session.post(post_url, headers=self.get_headers, json=post_data, verify=False)
        response.raise_for_status()
        res = response.json()
        self.step.genInfo(res)
        return res

    def add_new_label(self):
        self.step.genStep('Get Interface lables before Restore Backup')

        get_url = "https://{}/gms/rest/gms/interfaceLabels?active=true".format(self.gms_details['mgmt_addr'])

        response = self.session.get(get_url, headers=self.get_headers, verify=False)
        response.raise_for_status()
        labels = response.json()
        self.step.genInfo(labels)

        labels['lan'].update({'9': {'active': True, 'name': 'Store', 'topology': 0}})
        response = self.session.post(get_url, headers=self.get_headers, json=labels, verify=False)
        response.raise_for_status()
        # res = response.json()
        self.step.genInfo(response)

    def verify_new_label(self):
        self.step.genStep('Verify interface labels before/after restore the backup')
        self.create_gms_rest_session()
        get_url = "https://{}/gms/rest/gms/interfaceLabels?active=true".format(self.gms_details['mgmt_addr'])
        response = self.session.get(get_url, headers=self.get_headers, verify=False)
        response.raise_for_status()
        labels = response.json()
        self.step.genInfo(labels)
        assert_true(labels["lan"]["9"]["name"] == 'Store')

    def remove_gms_back_up_in_tg(self, tg_sess):
        self.step.genStep("Delete all GMS back file from /tmp/ direcotry in TG")
        back_files = tg_sess.execute("ls -ltr /tmp/")
        self.step.genInfo(back_files)
        clear_data = tg_sess.execute("rm -rf /tmp/*.zip")
        self.step.genInfo(clear_data)
        return clear_data

    def get_files_list_from_tg(self, tg_sess):
        self.step.genStep("Get backup files from TG")
        data = tg_sess.execute("ls -ltr /tmp/*.zip")
        # '-rw------- 1 root root 53481476 Apr 15 04:00 /tmp/9.1.9.40023gms.backup-15-Apr-24-04-00.zip'
        # 'ls: cannot access /tmp/*.zip: No such file or directory'
        self.step.genInfo(data)
        return data

    def get_file_name_from_tg(self, tg_sess):
        data = self.get_files_list_from_tg(tg_sess)
        filename = data.split()[-1]
        self.step.genInfo(filename)
        return filename

    def gms_restore_with_gms_user(self, tg_sess, orch_sess):
        self.step.genStep('Taking backup with gms user by stopping GMS service and restart it after backup restored')
        filename_ftp = self.get_file_name_from_tg(tg_sess)

        # scp root@<redacted-ip>:/tmp/9.1.9.40023gms.backup-17-Apr-24-22-41.zip /home/gms/gms.zip
        self.step.genInfo('scp {}@{}:{} /home/gms/gms.zip'.format(self.tg1_fc14_username, self.tg1_fc14_ip,
                                                                  filename_ftp))
        orch_sess.sendline('scp {}@{}:{} /home/gms/gms.zip'.format(self.tg1_fc14_username, self.tg1_fc14_ip,
                                                                      filename_ftp))
        self.step.genInfo('<redacted>')
        orch_sess.sendline(lab_credentials.get('root_password'))
        self.step.genInfo('systemctl stop gms')
        orch_sess.sendline('systemctl stop gms')
        self.step.genInfo('<redacted>')
        orch_sess.sendline(lab_credentials.get('lab_password'))
        self.step.genInfo('Stopping gms service')
        self.step.genInfo('/home/gms/gms/setup/restore.sh 2>&1 | tee /tmp/restorelog')
        orch_sess.sendline('/home/gms/gms/setup/restore.sh 2>&1 | tee /tmp/restorelog')
        self.step.genInfo('systemctl restart gms')
        orch_sess.sendline('systemctl restart gms')
        self.step.genInfo('<redacted>')
        orch_sess.sendline(lab_credentials.get('lab_password'))
        self.step.genInfo('Deleting backup file in /home/gms/gms.zip')
        orch_sess.sendline('rm -rf /home/gms/gms.zip')
        self.verify_new_label()
        orch_sess.close()

    def gms_restore_with_root_user(self, tg_sess, orch_sess):
        self.step.genStep('Taking backup with root user by stopping GMS service and restart it after backup restored')
        filename_ftp = self.get_file_name_from_tg(tg_sess)

        # scp root@<redacted-ip>:/tmp/9.1.9.40023gms.backup-17-Apr-24-22-41.zip /home/gms/gms.zip
        self.step.genInfo('scp {}@{}:{} /home/gms/gms.zip'.format(self.tg1_fc14_username, self.tg1_fc14_ip,
                                                                  filename_ftp))
        self.step.genInfo('scp {}@{}:{} /home/gms/gms.zip'.format(self.tg1_fc14_username, self.tg1_fc14_ip,
                                                                  filename_ftp))
        orch_sess.sendline('scp {}@{}:{} /home/gms/gms.zip'.format(self.tg1_fc14_username, self.tg1_fc14_ip,
                                                                      filename_ftp))
        self.step.genInfo('<redacted>')
        orch_sess.sendline(lab_credentials.get('root_password'))
        self.step.genInfo('sudo -s')
        orch_sess.sendline('sudo -s')
        self.step.genInfo('<redacted>')
        orch_sess.sendline(lab_credentials.get('lab_password'))
        self.step.genInfo('systemctl stop gms')
        orch_sess.sendline('systemctl stop gms')
        self.step.genInfo('Stopping gms service')
        self.step.genInfo('exit from root user and become gms user')
        orch_sess.sendline('exit')
        self.step.genInfo('/home/gms/gms/setup/restore.sh 2>&1 | tee /tmp/restorelog')
        orch_sess.sendline('/home/gms/gms/setup/restore.sh 2>&1 | tee /tmp/restorelog')
        self.step.genInfo('sudo -s')
        orch_sess.sendline('sudo -s')
        self.step.genInfo('<redacted>')
        orch_sess.sendline(lab_credentials.get('lab_password'))
        self.step.genInfo('systemctl restart gms')
        orch_sess.sendline('systemctl restart gms')
        self.step.genInfo('exit from root user and become gms user')
        orch_sess.sendline('exit')
        self.step.genInfo('Deleting backup file in /home/gms/gms.zip')
        orch_sess.sendline('rm -rf /home/gms/gms.zip')
        self.verify_new_label()
        orch_sess.close()

    def login_to_gms_ui_user_admin_passwd_admin_change_passwd(self):
    ################## UI ##########################
        self.step.genStep("Verify admin/admin UI access and change passwd to <redacted>")
        self.driver = GmsTestGlobals.getWebDriver()
        time.sleep(100)     # This sleep is loading the UI fully in the chrome browser.
        assert_true(Login().login(username="admin", password=lab_credentials.get('lab_password'),change_passwd=True))


    def enable_ssh_for_root_user(self, vm_session):
        self.step.genStep("Enable ssh for root ")
        try:
            vm_session.sendline("su - root")
            vm_session.expect("Password:")
            vm_session.sendline(lab_credentials.get('lab_password'))
            vm_session.expect("root@orchestrator:")
            vm_session.sendline("sed -i 's/PermitRootLogin no/PermitRootLogin yes/g' /etc/ssh/sshd_config")
            vm_session.expect("root@orchestrator:")
            vm_session.sendline("sed -i 's/AllowUsers admin/AllowUsers admin root/g' /etc/ssh/sshd_config")
            vm_session.expect("root@orchestrator:")
            vm_session.sendline("service sshd restart")
            vm_session.expect("root@orchestrator:", timeout=60)
            vm_session.sendline('exit')
            vm_session.expect("gms@orchestrator:")
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    @retry(Exception, delay=60, tries=3)
    def upgrade_gms(self,vm_session):
        # try:
        #     self.step.genStep("Upgrade GMS to upper version")
        #     file_path = self.TESTBED_PATH+'/New_upgrade_gms.py'
        #     ans = subprocess.run(["python", file_path, "-v", self.ver,"-u","admin","-p","<redacted>"])
        #     logger.info("return code: %s." % ans)
        #     assert_true(ans.returncode == 0, "GMS upgrade failed")
        # except Exception as error:
        #     logger.info(error),
        #     raise
        try:
            latest_ver, url_used = self.get_latest_gms_image_version(self.ver, self.base_url1, self.base_url2)
            url = url_used + 'GMS' + latest_ver + '.gip'
            vm_session.sendline("exit")
            vm_session.sendline("su - root")
            vm_session.expect("Password:")
            vm_session.sendline(lab_credentials.get('lab_password'))
            vm_session.expect("root@orchestrator:")
            self.step.genInfo("executing dnf update -y")
            vm_session.sendline("dnf update -y")
            vm_session.expect("root@orchestrator:",timeout=None)
            # while index==1:
            #     # vm_session.sendline("dnf list installed | grep gms")
            #     index = vm_session.expect(["root@orchestrator:", pexpect.TIMEOUT], timeout=1000)
            #         break
            #     time.sleep(100)
                # output = (vm_session.before).decode('UTF-8')
                # if "gms" in output:
                #     break
            output = (vm_session.before).decode('UTF-8')
            self.step.genInfo(output)
            vm_session.sendline("echo 'ynI understand the risks' | /home/gms/gms/setup/install_orchestrator.sh %s" % url)
            self.step.genInfo("GMS upgrade started")
            vm_session.expect("root@orchestrator:", timeout=None)
            output = (vm_session.before).decode('UTF-8')
            self.step.genInfo(output)
            if "Installation completed successfully" not in output:
                raise Exception("GMS upgrade failed")
            self.step.genInfo(output)
            vm_session.sendline("exit")

        except Exception as error:
            logger.info(error),
            raise

    def verify_update_packges(self,vm_session):
        self.step.genStep("Verify update packages using dnf update -y")
        vm_session.sendline("su - root")
        vm_session.expect("Password:")
        vm_session.sendline(lab_credentials.get('lab_password'))
        vm_session.expect("root@orchestrator:")
        self.step.genInfo("executing dnf update -y")
        vm_session.sendline("dnf update -y")
        vm_session.expect("root@orchestrator:", timeout=None)
        vm_session.sendline("exit")
        output = (vm_session.before).decode('UTF-8')
        self.step.genInfo(output)
        return output

    def modify_gms_ip_on_json(self, mgmt_addr=("0.0.0.0")):
        self.step.genStep("modify json file with gms ip:%s" % mgmt_addr)
        file_path = self.TESTBED_PATH+'/testbed_json/testbed_files/one-arm-gms.json'
        with open(file_path, 'r+') as f:
            data = json.load(f)
            data["components"]["GMS"]["mgmt_addr"] = mgmt_addr  # <--- add `id` value.
            f.seek(0)  # <--- should reset file position to the beginning.
            json.dump(data, f, indent=4)
            f.truncate()

    def get_latest_gms_image_version(self,ver, url1, url2):
        try:
            resp = urllib.request.urlretrieve(url1)
            logger.info("file %s is created in tmp folder using url1" % resp[0])
            with open(resp[0]) as f:
                content = f.readlines()
            patt = re.compile('GMS' + ver + '(?:.\d+)*' + '.gip')
            matches = patt.findall(str(content))
            latest_build_num = str(matches[-1].split(".gip")[0].split("GMS")[1])
            logger.info("The latest GMS image available for upgrade in %s branch is %s" % (ver, latest_build_num))
            logger.info("Removing the build details file %s from tmp folder" % resp[0])
            if os.path.exists(resp[0]):
                logger.info("file %s is present in tmp folder using url1" % resp[0])
                os.system("rm -rf %s" % resp[0])
            else:
                logger.info("file %s is not present in tmp folder using url1" % resp[0])
            return latest_build_num, url1
        except Exception as error:
            logger.info(error),
            raise
    def gmsadmintorootuser(self,vm_session):
        self.step.genStep('switching to root user from admin')
        vm_session.PROMPT = "Password: "
        vm_session.sendline("su - root")
        vm_session.prompt()
        time.sleep(3)
        vm_session.PROMPT = '\\[PEXPECT\\][\\$\\#] '
        vm_session.sendline(lab_credentials.get('lab_password'))
        vm_session.prompt()
    def gmsroottoadminuser(self,vm_session):
        self.step.genStep('switching to root user from admin')
        vm_session.execute('exit')

    retry(Exception, delay=30, tries=3)
    def get_orch_ha_id_conf(self,vm_session):
        self.step.genStep('27. Check and delete orch-ha-id.conf if exist ')
        try:
            vm_session.sendline("su - root")
            vm_session.expect("Password:", timeout=120)
            vm_session.sendline(lab_credentials.get('lab_password'))
            vm_session.expect("root@orchestrator:")
            vm_session.sendline("cat /home/gms/gms/properties/orch-ha-id.conf")
            vm_session.expect("root@orchestrator:",timeout=120)
            output = (vm_session.before).decode('UTF-8')
            self.step.genInfo(output)
            return output
            # if "orch-ha-id.conf" in output:
            #     self.step.genStep('deleting orch-ha-id.conf')
            #     vm_session.sendline('rm -f /home/gms/gms/properties/orch-ha-id.conf')
            #     vm_session.expect("root@orchestrator:")
            # vm_session.sendline("exit")
            # vm_session.expect("gms@orchestrator:")
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    retry(Exception, delay=30, tries=3)
    def get_gms_uuid(self,vm_session):
        vm_session.sendline('cd /home/gms/gms')
        vm_session.expect("gms@orchestrator:\/home\/gms\/gms\$", timeout=60)
        vm_session.sendline("./mysql.sh")
        vm_session.expect ("mysql>")
        vm_session.sendline('select * from gmsconfig where resource_Base in ("/gmsUuid", "/gms/usageInfo/uuid", "/gmsPortalObjectId");')
        vm_session.expect ("mysql>")
        uuid_out = (vm_session.before).decode('UTF-8')
        self.step.genStep("UUID:%s" % uuid_out)

        vm_session.sendline("exit")
        vm_session.expect("gms@orchestrator:\/home\/gms\/gms\$", timeout=60)
        vm_session.sendline("cd ..")
        vm_session.expect("gms@orchestrator:", timeout=60)
        uuid = re.findall(r'"UUID":"[0-9A-Za-z]+(?:-[A-Za-z0-9]+)*"', uuid_out)[0].split(':')[1]
        self.step.genStep("UUID:%s" % uuid)
        return uuid

    retry(Exception, delay=30, tries=3)
    def get_server_cert_and_key(self,vm_session):
        self.step.genStep("get server.crt/key")
        try:
            vm_session.sendline("cat /home/gms/gms/properties/server.crt")
            vm_session.expect("gms@orchestrator:",timeout=120)
            cert = (vm_session.before).decode('UTF-8')
            self.step.genInfo(cert)
            vm_session.sendline("cat /home/gms/gms/properties/server.key")
            vm_session.expect("gms@orchestrator:",timeout=120)
            key = (vm_session.before).decode('UTF-8')
            self.step.genInfo(key)
            return cert,key
        except AssertionError as e:
            logger.info(e)
            raise
        except Exception as error:
            print(error)
            raise

    retry(Exception, delay=30, tries=3)
    def get_sc_publickeys(self,vm_session):
        try:
            self.step.genStep("get publickeys")
            vm_session.sendline("cat /home/gms/sc/publickeys/*.pub")
            vm_session.expect("gms@orchestrator:",timeout=120)
            sc_publickeys = (vm_session.before).decode('UTF-8')
            self.step.genInfo(sc_publickeys)
            return sc_publickeys

        except AssertionError as e:
            logger.info(e)
            raise

        except Exception as error:
            print(error)
            raise

    retry(Exception, delay=30, tries=3)
    def get_ssh_keys(self,vm_session):
        ssh_keys=[]
        try:
            vm_session.sendline("su - root")
            vm_session.expect("Password:", timeout=120)
            vm_session.sendline(lab_credentials.get('lab_password'))
            vm_session.expect("root@orchestrator:")
            vm_session.sendline("cat /etc/ssh/ssh_host_rsa_key.pub")
            vm_session.expect("root@orchestrator:", timeout=120)
            key1 = (vm_session.before).decode('UTF-8')
            self.step.genInfo(key1)
            ssh_keys.append(key1)
            vm_session.sendline("cat /etc/ssh/ssh_host_rsa_key")
            vm_session.expect("root@orchestrator:", timeout=120)
            key2 = (vm_session.before).decode('UTF-8')
            self.step.genInfo(key2)
            ssh_keys.append(key2)
            vm_session.sendline("cat /etc/ssh/ssh_host_ecdsa_key.pub")
            vm_session.expect("root@orchestrator:", timeout=120)
            key3 = (vm_session.before).decode('UTF-8')
            self.step.genInfo(key3)
            ssh_keys.append(key3)
            vm_session.sendline("cat /etc/ssh/ssh_host_ecdsa_key")
            vm_session.expect("root@orchestrator:", timeout=120)
            key4 = (vm_session.before).decode('UTF-8')
            self.step.genInfo(key4)
            ssh_keys.append(key4)
            vm_session.sendline("exit")
            vm_session.expect("gms@orchestrator:")
            return ssh_keys
        except AssertionError as e:
            logger.info(e)
            raise

        except Exception as error:
            print(error)
            raise

    retry(Exception, delay=30, tries=3)
    def get_machine_id(self, vm_session):
        try:
            self.step.genStep("check /etc/machine-id")
            vm_session.sendline("cat /etc/machine-id")
            vm_session.expect("gms@orchestrator:", timeout=120)
            machine_id = (vm_session.before).decode('UTF-8')
            self.step.genInfo(machine_id)
            return machine_id

        except AssertionError as e:
            logger.info(e)
            raise

        except Exception as error:
            print(error)
            raise

    retry(Exception, delay=30, tries=3)
    def get_directories(self, vm_session,cmd):
        try:
            self.step.genStep("get_directories")
            vm_session.sendline(cmd)
            vm_session.expect("gms@orchestrator:", timeout=120)
            detail = (vm_session.before).decode('UTF-8')
            self.step.genInfo(detail)
            out = re.findall(r"\d+\s\d\d:\d\d\sdata", detail)
            return out

        except AssertionError as e:
            logger.info(e)
            raise

        except Exception as error:
            print(error)
            raise

    def verfiy_uniquness(self,first_gms_sess, second_gms_sess):
        ########################################################################################
        self.step.genStep("GMS uuid and cer and key uniqness verification")
        first_gms_uuid = self.verify_uuid_from_mysql(first_gms_sess)
        second_gms_uuid = self.verify_uuid_from_mysql(second_gms_sess)
        assert_true(first_gms_uuid != second_gms_uuid, "GMS uuid are not unique")

        ###########################################################################################
        self.step.genStep("GMS /home/gms/gms/properties/server.crt and server.key uniqness verification")
        cert1, key1 = self.get_server_cert_and_key(first_gms_sess)
        cert2, key2 = self.get_server_cert_and_key(second_gms_sess)
        assert_true(cert1 != cert2, "GMS /home/gms/gms/properties/server.crt are not unique")
        assert_true(key1 != key2, "GMS /home/gms/gms/properties/server.key are not unique")
        #################################################################################################
        self.step.genStep("cat /home/gms/sc/publickeys/*.pub uniqness verification")
        publickey1 = self.get_sc_publickeys(first_gms_sess)
        publickey2 = self.get_sc_publickeys(second_gms_sess)
        assert_true(publickey1 != publickey2, "GMS /home/gms/sc/publickeys/*.pub are not unique")
        ################################################################################################
        self.step.genStep("cls -lrt /etc/ssh ssh_keys uniqness verification")
        ssh_keys1 = self.get_ssh_keys(first_gms_sess)
        ssh_keys2 = self.get_ssh_keys(second_gms_sess)
        for i in range(len(ssh_keys1)):
            assert_true(ssh_keys1[i] != ssh_keys2[i], "GMS /etc/ssh keys are not unique")
        #######################################################################################
        self.step.genStep("GMS machine-id uniqness verification")
        machine_id_1 = self.get_machine_id(first_gms_sess)
        machine_id_2 = self.get_machine_id(second_gms_sess)
        assert_true(machine_id_1 != machine_id_2, "GMS machine-id are not unique")
        ###########################################################################################
        # self.step.genStep(""" these directories also should be uniquely generated.
        #                         [root@ip-10-216-254-236 ec2-user]# ls -lrt /home/gms/sc/statsdb/data
        #                         [root@ip-10-216-254-236 ec2-user]# ls -lrt /home/gms/gms/db/data""")
        # dict1 = self.get_directories(first_gms_sess, "ls -lrt /home/gms/sc/statsdb")
        # dict2 = self.get_directories(second_gms_sess, "ls -lrt /home/gms/sc/statsdb")
        # assert_true(dict1 != dict2, "GMS /home/gms/sc/statsdb are not unique")

        dict1 = self.get_directories(first_gms_sess, "ls -lrt /home/gms/gms/db")
        dict2 = self.get_directories(second_gms_sess, "ls -lrt /home/gms/gms/db")
        assert_true(dict1 != dict2, "GMS /home/gms/gms/db are not unique")

        ################
        self.step.genStep("GMS orch-ha uniqness verification")
        orch_ha_id_1 = self.get_orch_ha_id_conf(first_gms_sess)
        orch_ha_id_2 = self.get_orch_ha_id_conf(second_gms_sess)
        assert_true(orch_ha_id_1 != orch_ha_id_2, "GMS get_orch_ha_id_conf are not unique")
