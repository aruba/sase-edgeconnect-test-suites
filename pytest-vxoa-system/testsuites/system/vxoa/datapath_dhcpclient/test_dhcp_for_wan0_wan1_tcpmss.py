import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import SystemVxoaMaxTCPMSSTemp
from testsuites.system.common.system_helpers import FlowsHelpers, DhcpHelpers
import ipaddress


pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpclient_tcpmss,
    pytest.mark.test_dhcp_for_wan0_wan1_tcpmss
]
class TestVerifyTcpmssDhcpClientForWan0Wan1(SystemVxoaMaxTCPMSSTemp, FlowsHelpers, DhcpHelpers, TestCase):
    """
    VXOA-32003
    Verify DHCP on wan interface with TCP MSS clamping
    author: lyang
    """

    def init(self):
        self.gmsrest = GmsRest()
        self.wansession = createWanemCliSession()
        self.ol_id = list(self.gmsrest.getApplyOverlays().keys())[0]
        self.ol = genRandomChar("alphabet", 8)
        self.tunnel_overlay = "to_%s_%s" % (self.sps[1]['name'], self.ol)
        self.sp1_max_tcp_mss = "1000"
        self.sp2_max_tcp_mss = "800"
        self.traffic_port = [2015]
        self.tcp_mss_should_match = True

        self.lan0_subnet = re.findall(r'.*\.', self.tb_para['SP1_LAN0'])[0] + '0'

    def before(self):
        self.configPassthroughRoutePolicy()

    def after(self):
        self.removeRoutePolicies()
        # Re-apply the original overlay settings
        self.restoreInterfaces(self.spsessions, self.sps)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.verifyTunnelsUpCount(self.spsessions, 3)
        self.wansession.execute("ip route del %s/24 via %s dev eth1" % (self.lan0_subnet, self.wan0_dhcp_ip))
        self.wansession.execute("ip route add %s/24 via %s dev eth1" % (self.lan0_subnet, self.spa_wan0))

    def test_dhcp_for_wan0_wan1_tcpmss(self):
        self.step.genStep("Enable DHCP for wan0 and wan1.")
        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan0')
        self.enableDHCP(self.spsessions[0], self.sps[0], 'wan1')
        time.sleep(120)

        self.step.genStep("Re-configured passthrough tunnel.")
        # Remove the old overlay
        self.gmsrest.removeApplyOverlay()

        self.step.genStep("Verify both of wan0 and wan1 are able to receive IP from DHCP server.")

        response = self.spsessions[0].execute("show interface wan0")
        self.wan0_dhcp_ip = re.findall(r'IP[v4]* address:\s+(\S+)', response)[0]
        assert_true(
            ipaddress.ip_address(str(self.wan0_dhcp_ip)) in ipaddress.ip_network(str(self.wan0_subnet + '/24')))
        response = self.spsessions[0].execute("show interface wan1")
        self.wan1_dhcp_ip = re.findall(r'IP[v4]* address:\s+(\S+)', response)[0]
        assert_true(
            ipaddress.ip_address(str(self.wan1_dhcp_ip)) in ipaddress.ip_network(str(self.wan1_subnet + '/24')))

        self.wansession.execute("ip route del %s/24 via %s dev eth1" % (self.lan0_subnet, self.spa_wan0))
        self.wansession.execute("ip route add %s/24 via %s dev eth1" % (self.lan0_subnet, self.wan0_dhcp_ip))

        # Verify max tcp mss
        self.SystemVxoaMaxTCPMSSTemp()
