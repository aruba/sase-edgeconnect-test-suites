import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpclient,
    pytest.mark.TestDhcpClientEnable
]
class TestDhcpClientEnable(DhcpHelpers, TestCase):
    """
    vxoa-3200:Verify appliance could receive IP for wan0 from DHCP server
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
        self.wan0_subnet = re.findall(r'.*\.', tb_para['SP1_APPIP'])[0] + '0'

    def test_DhcpClientEnable(self):
        self.step.genStep("Enable DHCP for wan0.")
        # Defined in class DhcpHelpers, enable dhcp for wan0 on spa
        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan0')
        time.sleep(60)
        self.step.genStep("Verify wan0 is able to receive IP from DHCP server.")
        self.step.genInfo("Output of 'show system'.")
        response = self.spsessions[0].execute("show system")
        # Sign 'dhcp' will follow the IP if the interface is dhcp enabled
        dhcp_ip = re.findall(r'IP Address \(wan0\):\s+([.0-9]+).*?dhcp', response)[0]
        self.step.genInfo("Received dhcp IP is '%s'." % dhcp_ip)
        self.step.genInfo("Verify IP is in the expected subnet %s/24." % self.wan0_subnet)
        # Verify dhcp IP is in the expected network
        # 0.0.0.0/0 means interface is trying to acquire IP from DHCP server
        assert_true(ipaddress.ip_address(str(dhcp_ip)) in ipaddress.ip_network(str(self.wan0_subnet + '/24')))
        self.step.genInfo("Output of 'show interface wan0'.")
        response = self.spsessions[0].execute("show interface wan0")
        assert_true(dhcp_ip in response)
        self.step.genStep("Wait for 60 seconds to ensure tunnel rebuilt using the new IP.")
        # Overlay will rebuild the tunnel using the new IP from DHCP server
        # It needs some time
        time.sleep(60)
        self.step.genInfo("Output of 'show tunnel <primary_underlay_tunnel>'.")
        tunnel = "to_%s_MPLS-MPLS" % self.sps[1]['name']
        response = self.spsessions[0].execute("show tunnel %s" % tunnel)
        assert_true(dhcp_ip in response)

    def tearDown(self):
        try:
            # Defined in class DhcpHelpers, restore interfaces to init settings
            # To use default static IP instead of DHCP IP
            self.restoreInterfaces(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
