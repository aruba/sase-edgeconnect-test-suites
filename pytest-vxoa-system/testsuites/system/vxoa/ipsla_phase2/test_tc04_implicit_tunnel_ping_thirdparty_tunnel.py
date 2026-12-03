import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla_phase2,
    pytest.mark.test_tc04_implicit_tunnel_ping_thirdparty_tunnel
]
class TestImplicitTunnelPingThirdpartyTunnel(SystemVxoaIPSLAPhase2Temp, TestCase):
    """
    VXOA-53499: Validate IPSLA functionality with Ping over third party tunnel on vti interface.
    author: srath
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga', 'autofeat3-tge']
        self.monitor_type = 'ip-monitor'
        self.ipsla_interface = "vti1"
        self.metric_comb = "metric-or"
        self.ipsla_source = "interface"
        self.ipsla_url = self.drive_data['ipsla_url'][1]
        self.reach_thresh = ["3", "20"]
        self.loss_thresh = ["10", "20"]
        self.rtt_thresh = ["10", "20"]
        self.delay = "5"
        self.loss = "5"
        self.delayloss_int = ['eth5', 'eth6']
        self.remote_ip = self.drive_data['ipsla_remote_address'][1]



    def test_tc04_implicit_tunnel_ping_thirdparty_tunnel(self):
        self.systemVxoaIPSLATemp(conf_ipsla=True, check_ipsla_state=True, change_int_state=True, check_action=True, delete_ipsla=True)