import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla_phase2,
    pytest.mark.test_tc19_ipsla_probe_pasthrough_tunnel_down_action
]
class TestIpslaProbePassthroughTunnelDownAction(SystemVxoaIPSLAPhase2Temp, TestCase):
    """
    VXOA-53514: Validate IPSLA probes on thrid party tunnel after passthrough tunnel down action.
    author: srath
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga', 'autofeat3-tge']
        self.monitor_type = 'http-monitor'
        self.ipsla_interface = "wan2"
        self.metric_comb = "metric-or"
        self.ipsla_source = "tunnel"
        self.ipsla_url = self.drive_data['ipsla_url'][1]
        self.reach_thresh = ["3", "20"]
        self.loss_thresh = ["10", "20"]
        self.rtt_thresh = ["10", "20"]
        self.delay = "5"
        self.loss = "5"
        self.delayloss_int = ['eth5', 'eth6']
        self.remote_ip = self.drive_data['ipsla_remote_address'][1]
        self.expected_action = "passtunnel"

    def test_tc19_ipsla_probe_passthrough_tunnel_down_action(self):
        self.systemVxoaIPSLATemp(conf_ipsla=True, check_ipsla_state=True, change_int_state=True, check_action=True, delete_ipsla=True)
        self.expected_action = "alarm"