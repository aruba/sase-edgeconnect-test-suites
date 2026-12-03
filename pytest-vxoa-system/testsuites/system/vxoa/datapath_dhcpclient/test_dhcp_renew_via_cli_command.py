import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpclient,
    pytest.mark.TestDhcpClientRenewViaCLICommand
]
class TestDhcpClientRenewViaCLICommand(FlowsHelpers, DhcpHelpers, TestCase):
    """
    VXOA-43461: Verify appliance could renew the IP via CLI command
    author: ytan
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # Nodes info for both appliances
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        # CLI Sessions for both appliances
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.overlay_tunnel = "to_%s_%s" % (self.sps[1]['name'], GmsRest().getOverlays()[0]['name'])
        self.wan0_tunnel = "to_%s_MPLS-MPLS" % self.sps[1]['name']
        tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.wan0_subnet = re.findall(r'.*\.', tb_para['SP1_APPIP'])[0] + '0'
        self.skip_errors = True
        
    def __hasTunnelTraffic(self):
        # Get original traffic
        response = self.spsessions[0].execute("show tunnel %s" % self.overlay_tunnel)
        orig_traffic = int(re.findall(r'LAN Rx Bytes:\s+(\S+)', response)[0])
        # Wait for 1 minute
        time.sleep(60)
        # Get current traffic
        response = self.spsessions[0].execute("show tunnel")
        curr_traffic = int(re.findall(r'LAN Rx Bytes:\s+(\S+)', response)[0])
        self.step.genInfo("Orig traffic: %s, curr traffic: %s." % (orig_traffic, curr_traffic))
        # If curr_traffic is greater than orig_traffic, that means traffic is transferred via overlay tunnel in the past 1 minute
        if curr_traffic > orig_traffic:
            return True
        else:
            return False

    def test_DhcpClientRenewViaCLICommand(self):
        self.step.genStep("Enable DHCP for wan0.")
        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan0')
        time.sleep(60)
        
        self.step.genStep("Verify wan0 is able to receive IP from DHCP server.")
        response = self.spsessions[0].execute("show system")
        dhcp_ip = re.findall(r'IP Address \(wan0\):\s+([.0-9]+).*?dhcp', response)[0]
        assert_true(ipaddress.ip_address(str(dhcp_ip)) in ipaddress.ip_network(str(self.wan0_subnet + '/24')))
        
        self.step.genStep("Verify 1 ovelray tunnel and 2 underlay tunnels are created.")
        self.verifyTunnelsUpCount(self.spsessions, 3)
        
        self.step.genStep("Send traffic from tga to tgb.")
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], ['2401'])
        
        self.step.genStep("Verify traffic is transferred via overlay tunnel.")
        assert_true(self.__hasTunnelTraffic())
        
        # Get currently running config
        script = self.spsessions[0].execute("show running-config").split('\r\n')
        # Get interface name, e.g. rtr3
        name = [x for x in script if 'system router' in x and 'wan0' in x][0].strip().split()[2]
        # Get commands which create wan0 with dhcp enabled:
        # system router rtr3 create interface wan0 wan
        # system router rtr3 dhcp vlan 0 inbound-max-bw 0
        # system router rtr3 dhcp vlan 0 label 1
        # system router rtr3 dhcp vlan 0 outbound-max-bw 2000
        create_wan0_dhcp = [x for x in script if 'system router' in x and name in x]
        
        self.step.genStep("Renew wan0 via CLI)")
        res = self.spsessions[0].execute("system router %s dhcp vlan 0 renew" % name)
        assert_true("Invalid action" not in res)
        
        self.step.genStep("Verify 1 ovelray tunnel and 2 underlay tunnel are up.")
        self.verifyTunnelsUpCount(self.spsessions, 3)
        
        self.step.genStep("Re-plug wan0. (Re-add it with dhcp enabled via CLI)")
        list(map(lambda x: self.spsessions[0].execute(x.strip()), create_wan0_dhcp))
        time.sleep(3)
        
        self.step.genStep("Verify wan0 should renew IP immediately.")
        response = self.spsessions[0].execute("show system")
        dhcp_ip_new = re.findall(r'IP Address \(wan0\):\s+([.0-9]+).*?dhcp', response)[0]
        assert_equal(dhcp_ip, dhcp_ip_new)
        
        self.step.genStep("Verify appliance shouldn't require to reboot.")
        assert_true("REBOOT REQUIRED" not in response)
        
        self.step.genStep("Verify 1 overlay and 2 underlay tunnels are generated again.")
        self.verifyTunnelsUpCount(self.spsessions, 3)
        
        self.step.genStep("Verify underlay tunnel (wan0 as endpoint) using the correct IP.")
        response = self.spsessions[0].execute("show tunnel %s" % self.wan0_tunnel)
        assert_true(dhcp_ip_new in response)
        
        self.step.genStep("Verify traffic shouldn't be interrupted and is transferred via the overlay/underlay tunnel.")
        assert_true(self.__hasTunnelTraffic())
        
    def tearDown(self):
        try:
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            self.restoreInterfaces(self.spsessions, self.sps)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
