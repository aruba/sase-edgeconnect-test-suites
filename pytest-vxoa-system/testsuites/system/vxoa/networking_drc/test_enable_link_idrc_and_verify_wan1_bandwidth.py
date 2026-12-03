import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_link_idrc,
    pytest.mark.networking_drc,
    pytest.mark.TestEnableLinkIDRCAndVerifyWan1Bandwidth
]
class TestEnableLinkIDRCAndVerifyWan1Bandwidth(SystemVxoaLinkIDRCTemp, TestCase):
    """
    VXOA-28023: Configure bandwidth value on wan1 to 2Mbps, monitor wan1 interface,
                verify the incoming tunnel bandwidth with DRC enable
    author: jhuang
    """

    def init(self):
        self.tg_names = ['offshore6-tga2', 'offshore6-tgb2', 'offshore6-tgd2']
        self.monitor_if = 'wan1'
        self.expected_kbps = [1000, 1000, 2000]
        self.enable_tcp_icmp_traffic = True
        self.wan_ips = {
            'wan1': [self.tb_para['vxa-wan1-ip'], self.tb_para['vxb-wan1-ip'], self.tb_para['vxd-wan1-ip']]
        }
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['a2d_wan1', self.wan_ips['wan1'][0], self.wan_ips['wan1'][2], 0],
            ['b2d_wan1', self.wan_ips['wan1'][1], self.wan_ips['wan1'][2], 1],
            ['d2a_wan1', self.wan_ips['wan1'][2], self.wan_ips['wan1'][0], 2],
            ['d2b_wan1', self.wan_ips['wan1'][2], self.wan_ips['wan1'][1], 2]
        ]

    def test_EnableLinkIDRCAndVerifyWan1Bandwidth(self):
        self.systemVxoaLinkIDRCTemp()