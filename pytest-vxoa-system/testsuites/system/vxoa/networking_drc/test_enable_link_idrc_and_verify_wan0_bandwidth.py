import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_link_idrc,
    pytest.mark.networking_drc,
    pytest.mark.TestEnableLinkIDRCAndVerifyWan0Bandwidth
]
class TestEnableLinkIDRCAndVerifyWan0Bandwidth(SystemVxoaLinkIDRCTemp, TestCase):
    """
    VXOA-28014: Configure bandwidth value on wan0 to 2Mbps, monitor wan0 interface,
                verify the incoming tunnel bandwidth with DRC enable
    author: jhuang
    """

    def init(self):
        self.tg_names = ['offshore6-tga1', 'offshore6-tgb1', 'offshore6-tgd1']
        self.monitor_if = 'wan0'
        self.expected_kbps = [1000, 1000, 2000]
        self.enable_tcp_icmp_traffic = True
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

    def test_EnableLinkIDRCAndVerifyWan0Bandwidth(self):
        self.systemVxoaLinkIDRCTemp()