import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.tcp_mss_mtu_TE_1234,
    pytest.mark.test_vxoa_tc_zz_99_cleanup
]
class testVxoaTcZz99(SystemVxoaTcpMssMtuTemp, FlowsHelpers, TestCase):
    """
    TE-1234:    Tunnel coalescing/decoalescing(with TCP accelerated)
    author:     Pavan
    Topology:
                TGA[client] eth1------------------------wan0 ECVA------------eth1 wanem eth2------------ECVB wan0------------------------eth1 TGB[Server]
                  Iperf client                          ========================= tunnel =========================                          Iperf Server
                                                       |***********************    ORCH   ***********************|

    Testcase: Tunnel coalescing/decoalescing(with TCP MSS 8800)

    Test steps:
                1. Restore TG mtus , delete and restore v4 & v6 routes
                2. Restore wanem  mtus , delete and restore v4 and v6 routes
                3. Restore mss value to default on both ecva nad ecvb appliances
                4. Restore mtu to default 1500 on  both ecva nad ecvb appliances
                5. Restore Deployment pages on both ecva nad ecvb appliances
                6. Remove BIO

    Supported VXOA version: NA
    Feature:                MTU, TCP MSS
    Keyword:                MTU, TCP MSS
    Category/Group:         tcp_mss_mtu_TE_1234
    """
    def init(self):
        self.client_wan0_mtu = '1500'
        self.server_wan0_mtu = '1500'
        self.expected_tunnel_mtu = [1488,1492]
        self.expected_tcp_mss = '1328'
        self.max_tcp_mss_configured = '1328'
        self.mtu_lan0_tg_wanem_eth1 = 1500
        self.mtu_lan0_tg_wanem_eth2 = 1500
        self.interface_list = ['lan0', 'wan0']

    def test_vxoa_tc_zz_99_cleanup(self):

        self.restoreConfigureTG()
        self.restoreConfigureTGv6()

        self.modifyTGsMtu(mtu=self.mtu_lan0_tg_wanem_eth1)

        self.restoreConfigureWanemV6route(self.wanem_session)
        self.modifyWanemMtu(self.wanem_session, mtu_list=[self.mtu_lan0_tg_wanem_eth1, self.mtu_lan0_tg_wanem_eth2], interface_list=['eth1', 'eth2'])

        self.interfaceConfig(self.sps[0], self.interface_list[1], self.client_wan0_mtu, intf_bounce=True)
        self.interfaceConfig(self.sps[1], self.interface_list[1], self.server_wan0_mtu, intf_bounce=True)
        self.interfaceConfig(self.sps[0], self.interface_list[0], self.mtu_lan0_tg_wanem_eth1, intf_bounce=True)
        self.interfaceConfig(self.sps[1], self.interface_list[0], self.mtu_lan0_tg_wanem_eth1, intf_bounce=True)

        self.applianceTCPMSSConfig(self.sps[0], self.max_tcp_mss_configured)
        self.applianceTCPMSSConfig(self.sps[1], self.max_tcp_mss_configured)

        self.update_deployment_profile(sp=self.sps[0], label_update=True, interfaces=['wan0'], labels=["NoLabel"])
        self.update_deployment_profile(sp=self.sps[1], label_update=True, interfaces=['wan0'], labels=["NoLabel"])

        self.removeBIO()

    def tearDown(self):
        self.step.genStep("Testcase TearDown")
