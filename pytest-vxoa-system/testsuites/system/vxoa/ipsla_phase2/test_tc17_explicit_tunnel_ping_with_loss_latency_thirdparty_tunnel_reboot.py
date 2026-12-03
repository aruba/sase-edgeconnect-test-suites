import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla_phase2,
    pytest.mark.test_tc17_explicit_tunnel_ping_with_loss_latency_thirdparty_tunnel_reboot
]
class TestExplicitTunnelPingLossLatencyThirdpartyTunnelReboot(SystemVxoaIPSLAPhase2Temp, TestCase):
    """
    VXOA-53512: Validate IPSLA functionality with Ping with loss and latency over third party tunnel after reboot.
    author: srath
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga', 'autofeat3-tge']
        self.monitor_type = 'ip-monitor'
        self.ipsla_interface = "wan2"
        self.metric_comb = "metric-and"
        self.ipsla_source = "tunnel"
        self.ipsla_url = self.drive_data['ipsla_url'][1]
        self.reach_thresh = ["20", "1"]
        self.loss_thresh = ["12", "13"]
        self.rtt_thresh = ["85", "86"]
        self.delay = "20"
        self.loss = "20"
        self.delayloss_int = ['eth5', 'eth6']
        self.remote_ip = self.drive_data['ipsla_remote_address'][1]



    def test_tc17_explicit_tunnel_ping_with_loss_latency_thirdparty_tunnel_reboot(self):
        self.ipsla_state_expected = "Down"
        self.expected_alarm = 1
        self.systemVxoaIPSLATemp(conf_ipsla=True, check_ipsla_state=True, change_int_state=False, check_action=True, create_loss=True, create_delay=True, delete_ipsla=False, rebootapp=True)
        self.ipsla_state_expected = "Up"
        self.expected_alarm = 0
        self.reach_thresh = ["3", "20"]
        self.delay = "20"
        self.loss = "2"
        self.systemVxoaIPSLATemp(conf_ipsla=False, check_ipsla_state=True, change_int_state=False, check_action=True, create_loss=True, create_delay=True, delete_ipsla=True)
        self.delay="0"
        self.loss = "0"
        self.createDelayLoss(delay=self.delay, loss=self.loss)