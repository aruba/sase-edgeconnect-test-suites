import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_link_idrc,
    pytest.mark.networking_drc,
    pytest.mark.TestEnableLinkIDRCAndWanemTrafficAndVerifyWan1BandwidthWithSpoke4M
]
class TestEnableLinkIDRCAndWanemTrafficAndVerifyWan1BandwidthWithSpoke4M(SystemVxoaLinkIDRCTemp, TestCase):
    """
    VXOA-28239: Configure bandwidth value on wan1 to 2Mbps, monitor wan1 interface,
                verify the incoming tunnel bandwidth with DRC enable and wanem traffic
    author: jhuang
    """

    def init(self):
        self.tg_names = ['offshore6-tga2', 'offshore6-tgb2', 'offshore6-tgd2']
        self.monitor_if = 'wan1'
        self.outbound_kbps = [4000, 2000, 2000]
        self.expected_kbps = [660, 340, 2000]
        self.wanem_traffic_enable = True
        self.wanem_index = 1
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

    def test_EnableLinkIDRCAndWanemTrafficAndVerifyWan1BandwidthWithSpoke4M(self):
        self.systemVxoaLinkIDRCTemp()