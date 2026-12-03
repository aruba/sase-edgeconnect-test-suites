import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpclient,
    pytest.mark.TestDhcpClientForVlanInterface
]
class TestDhcpClientForVlanInterface(DhcpHelpers, TestCase):
    """
    vxoa-3211:Verify appliance could receive IP for wan1 and its vlan from DHCP server
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # Nodes info for both appliances
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        # CLI Sessions for both appliances
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.vlan = tb_para['SP1_WAN1_VLAN0']
        self.vlan_subnet = tb_para['SP1_WAN1_VLAN0_DHCP_SUBNET']
        self.wan1_subnet = re.findall(r'.*\.', tb_para['SP3_APPIP'])[0] + '0'

    def test_DhcpClientForVlanInterface(self):
        self.step.genStep("Enable DHCP for wan1.")
        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan1')
        
        self.step.genStep("Create a vlan interface under wan1 and enable DHCP for it.")
        # system router rtr4 dhcp vlan 98 inbound-max-bw 0
        # system router rtr4 dhcp vlan 98 outbound-max-bw 2000
        name = [x for x in self.sps[0]['init_script'].split('\r\n') if 'system router' in x and 'wan1' in x][0].split()[2]
        self.spsessions[0].execute("system router %s dhcp vlan %s inbound-max-bw 0" % (name, self.vlan))
        self.spsessions[0].execute("system router %s dhcp vlan %s outbound-max-bw 2000" % (name, self.vlan))
        time.sleep(60)
        
        self.step.genStep("Verify both of wan1 and its vlan are able to receive IP from DHCP server.")
        response = self.spsessions[0].execute("show interface wan1")
        dhcp_ip = re.findall(r'IP[v4]* address:\s+(\S+)', response)[0]
        assert_true(ipaddress.ip_address(str(dhcp_ip)) in ipaddress.ip_network(str(self.wan1_subnet + '/24')))
        response = self.spsessions[0].execute("show interface wan1.%s" % self.vlan)
        dhcp_ip = re.findall(r'IP[v4]* address:\s+(\S+)', response)[0]
        assert_true(ipaddress.ip_address(str(dhcp_ip)) in ipaddress.ip_network(str(self.vlan_subnet + '/24')))
        
    def tearDown(self):
        try:
            self.restoreInterfaces(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
