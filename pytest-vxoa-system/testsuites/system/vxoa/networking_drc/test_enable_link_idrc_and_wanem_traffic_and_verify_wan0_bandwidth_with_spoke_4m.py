import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_link_idrc,
    pytest.mark.networking_drc,
    pytest.mark.TestEnableLinkIDRCAndWanemTrafficAndVerifyWan0BandwidthWithSpoke4M
]
class TestEnableLinkIDRCAndWanemTrafficAndVerifyWan0BandwidthWithSpoke4M(SystemVxoaLinkIDRCTemp, TestCase):
    """
    VXOA-28182: Configure bandwidth value on wan0 to 4Mbps on of the spoke appliance,
                the server and other spoke appliances WAN0 set at 2Mbps,
                monitor wan0 interface,
                verify the incoming tunnel bandwidth with DRC enable and wanem traffic
    author: jhuang
    """

    def init(self):
        self.tg_names = ['offshore6-tga1', 'offshore6-tgb1', 'offshore6-tgd1']
        self.monitor_if = 'wan0'
        self.outbound_kbps = [4000, 2000, 2000]
        self.expected_kbps = [660, 340, 2000]
        self.wanem_traffic_enable = True
        self.wanem_index = 0
        self.wan_ips = {
            'wan0': [self.tb_para['vxa-wan0-ip'], self.tb_para['vxb-wan0-ip'], self.tb_para['vxd-wan0-ip']]
        }
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['a2d_wan0', self.wan_ips['wan0'][0], self.wan_ips['wan0'][2], 0],
            ['b2d_wan0', self.wan_ips['wan0'][1], self.wan_ips['wan0'][2], 1],
            ['d2a_wan0', self.wan_ips['wan0'][2], self.wan_ips['wan0'][0], 2],
            ['d2b_wan0', self.wan_ips['wan0'][2], self.wan_ips['wan0'][1], 2]
        ]

    def test_EnableLinkIDRCAndWanemTrafficAndVerifyWan0BandwidthWithSpoke4M(self):
        self.systemVxoaLinkIDRCTemp()