import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common import utils
from api.common.temp_dependency import *
import appliancehelper
import UpgradeAppliance
from testsuites.system.common.system_helpers import DhcpHelpers
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.test_VXOA_57459_dhclient_request_with_mgmt0_link_down
]
class TestVXOA_57459_dhclient_request_with_mgmt0_link_down(TestCase):
    """
    VXOA-61448: DHCP DHCLIENT continually tries to get an IP for mgmt0 which is disconnected
    author: <redacted>
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.sp_name = self.drive_data["sp_name"]
        self.sps = []
        for i, name in enumerate(self.sp_name):
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
            print(" *** *** *** ")
            print((self.sps[i]))
            print(" *** *** *** ")
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createSpecificTgInfos(self.drive_data["tg_name"], params_match_rule='full')
        self.sp1lan0 = self.tb_para[self.drive_data["sp1_lan0_ip"][0]]

    def test_VXOA_57459_dhclient_request_with_mgmt0_link_down(self):

        self.step.genInfo(
            "Add ssh server config on appliance ECVA to allow ssh login from tg if app version is >= 9.4.2")
        self.beyond9420 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0431')))
        ssh_cmds = [
            "ssh server host-key-algos ssh-rsa ecdsa-sha2-nistp256-cert-v01@openssh.com ecdsa-sha2-nistp384-cert-v01@openssh.com ecdsa-sha2-nistp521-cert-v01@openssh.com ssh-ed25519-cert-v01@openssh.com rsa-sha2-512-cert-v01@openssh.com rsa-sha2-256-cert-v01@openssh.com ecdsa-sha2-nistp256 ecdsa-sha2-nistp384 ecdsa-sha2-nistp521 ssh-ed25519 rsa-sha2-512 rsa-sha2-256",
            "ssh server mac-algos hmac-sha1-96 hmac-sha1 hmac-sha2-256 hmac-sha2-512"]
        if self.beyond9420:
            for cmd in ssh_cmds:
                try:
                    self.spsessions[0].execute("config terminal")
                    self.spsessions[0].execute(cmd)
                except Exception as e:
                    self.step.genWarning("Exception: %s" % e)
                    self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genStep("From the mgmt0 client initiate DHCP Discover message")
        self.tgs[0]['tgsess'].sendline()
        self.step.genStep("Remove all known hosts")
        self.tgs[0]['tgsess'].execute("rm -f /root/.ssh/id_rsa")
        self.tgs[0]['tgsess'].execute("rm -f /root/.ssh/id_rsa.pub")
        self.tgs[0]['tgsess'].execute("rm -f /root/.ssh/known_hosts")
        self.tgs[0]['tgsess'].sendline()
        self.tgs[0]['tgsess'].sendline()
        '''
        self.tgs[2]['tgsess'].execute(
            'sshpass -p admin ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no admin@<redacted-ip>', timeout=120)
        '''
        self.step.genStep("Establish SSH session on appliance via LAN0 interface")
        self.tgs[0]['tgsess'].sendline('ssh admin@%s' % self.sp1lan0)
        time.sleep(5)
        self.tgs[0]['tgsess'].PROMPT = r'yes/no'
        if self.tgs[0]['tgsess'].prompt():
            self.tgs[0]['tgsess'].sendline('yes')

        time.sleep(5)
        self.tgs[0]['tgsess'].sendline()

        self.tgs[0]['tgsess'].PROMPT = r'Password:'
        self.tgs[0]['tgsess'].prompt()
        self.tgs[0]['tgsess'].sendline('admin')
        self.tgs[0]['tgsess'].sendline()
        self.tgs[0]['tgsess'].PROMPT = r">"
        if self.tgs[0]['tgsess'].prompt():
            self.tgs[0]['tgsess'].sendline('enable')
        self.tgs[0]['tgsess'].PROMPT = r"#"
        self.tgs[0]['tgsess'].prompt()
        time.sleep(5)
        self.tgs[0]['tgsess'].sendline()
        self.tgs[0]['tgsess'].prompt()
        self.step.genStep("SSH session on appliance via LAN0 interface is established")
        self.step.genStep("Connect to shell mode")
        self.tgs[0]['tgsess'].sendline("_spsshell")
        time.sleep(5)
        self.tgs[0]['tgsess'].sendline()
        self.tgs[0]['tgsess'].sendline()
        self.tgs[0]['tgsess'].PROMPT = r"admin@%s:~#" % self.sp_name[0]

        if self.tgs[0]['tgsess'].prompt():
            self.step.genStep("Connected appliance is in shell mode")

        for i in range(0, 30):
            self.tgs[0]['tgsess'].sendline()
            self.tgs[0]['tgsess'].sendline("ifconfig mgmt0")
            self.tgs[0]['tgsess'].prompt()
            self.tgs[0]['tgsess'].sendline()
            self.tgs[0]['tgsess'].prompt()
            ifconfig_mgmt0 = self.tgs[0]['tgsess'].before
            if "UP BROADCAST RUNNING" in ifconfig_mgmt0 or "UP,BROADCAST,RUNNING" in ifconfig_mgmt0:
                self.step.genStep("Mgmt0 interface is up and running")
                self.step.genStep("Check if dhclient is running on mgmt0 interface")
                for j in range(0, 30):
                    self.tgs[0]['tgsess'].sendline()
                    self.tgs[0]['tgsess'].sendline("ps aux | grep dhc")
                    self.tgs[0]['tgsess'].prompt()
                    self.tgs[0]['tgsess'].sendline()
                    self.tgs[0]['tgsess'].prompt()
                    mgmt_dhcp_client = self.tgs[0]['tgsess'].before
                    if "/var/run/dhclient.mgmt0.pid" in mgmt_dhcp_client:
                        self.step.genInfo("DHCP client is running on mgmt0 interface")
                        break
                break

        if "/var/run/dhclient.mgmt0.pid" in mgmt_dhcp_client:
            self.step.genStep("Bring down mgmt0 interface")
            self.tgs[0]['tgsess'].sendline("ip link set mgmt0 down")
            self.tgs[0]['tgsess'].prompt()
            self.tgs[0]['tgsess'].sendline()
            self.tgs[0]['tgsess'].prompt()
            for i in range(0, 30):
                self.tgs[0]['tgsess'].sendline()
                self.tgs[0]['tgsess'].sendline("ifconfig mgmt0")
                self.tgs[0]['tgsess'].prompt()
                self.tgs[0]['tgsess'].sendline()
                self.tgs[0]['tgsess'].prompt()
                ifconfig_mgmt0 = self.tgs[0]['tgsess'].before
                if "BROADCAST MULTICAST" in ifconfig_mgmt0 and not ("UP BROADCAST RUNNING") in ifconfig_mgmt0:
                    self.step.genStep("Mgmt0 interface is down as expected")
                    for j in range(0, 30):
                        self.tgs[0]['tgsess'].sendline("ps aux | grep dhc")
                        self.tgs[0]['tgsess'].prompt()
                        self.tgs[0]['tgsess'].sendline()
                        self.tgs[0]['tgsess'].prompt()
                        mgmt_dhcp_client = self.tgs[0]['tgsess'].before
                        if "grep dhc" in mgmt_dhcp_client:
                            self.step.genStep("Mgmt0 interface is down as expected")
                            if not "/var/run/dhclient.mgmt0.pid" in mgmt_dhcp_client:
                                self.step.genInfo("DHCP client is not running on mgmt0 interface as expected")
                                break
                            else:
                                logging.error("DHCP client is running on mgmt0 interface")
                                assert_false("/var/run/dhclient.mgmt0.pid", mgmt_dhcp_client)

                    break

        self.teardown()

    def teardown(self):
        self.tgs[0]['tgsess'].PROMPT = r"admin@%s:~#" % self.sp_name[0]
        self.tgs[0]['tgsess'].sendline("ip link set mgmt0 up")
        self.tgs[0]['tgsess'].prompt()
        self.tgs[0]['tgsess'].sendline()
        self.tgs[0]['tgsess'].prompt()
        for i in range(0, 10):
            self.tgs[0]['tgsess'].sendline()
            self.tgs[0]['tgsess'].sendline("ifconfig mgmt0")
            self.tgs[0]['tgsess'].prompt()
            self.tgs[0]['tgsess'].sendline()
            self.tgs[0]['tgsess'].prompt()
            ifconfig_mgmt0 = self.tgs[0]['tgsess'].before
            if "UP BROADCAST RUNNING" in ifconfig_mgmt0:
                self.step.genStep("Mgmt0 interface is UP as expected")
                self.step.genStep("Check if dhclient is running on mgmt0 interface")
                for j in range(0, 15):
                    self.tgs[0]['tgsess'].sendline()
                    self.tgs[0]['tgsess'].sendline("ps aux | grep dhc")
                    self.tgs[0]['tgsess'].prompt()
                    self.tgs[0]['tgsess'].sendline()
                    self.tgs[0]['tgsess'].prompt()
                    mgmt_dhcp_client = self.tgs[0]['tgsess'].before
                    if "/var/run/dhclient.mgmt0.pid" in mgmt_dhcp_client:
                        self.step.genInfo("DHCP client is running on mgmt0 interface")
                        self.step.genInfo("Mgmt0 interface restored")
                        break
                break