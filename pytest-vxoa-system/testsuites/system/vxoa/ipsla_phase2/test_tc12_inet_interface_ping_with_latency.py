import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla_phase2,
    pytest.mark.test_tc12_inet_interface_ping_with_latency
]
class TestInetInterfacePingLatency(SystemVxoaIPSLAPhase2Temp, TestCase):
    """
    VXOA-53507: Validate IPSLA functionality with Ping with latency over inet interface.
    author: srath
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga', 'autofeat3-tge']
        self.monitor_type = 'ip-monitor'
        self.ipsla_interface = "wan2"
        self.metric_comb = "metric-or"
        self.ipsla_source = "interface"
        self.ipsla_url = self.drive_data['ipsla_url'][1]
        self.reach_thresh = ["3", "20"]
        self.loss_thresh = ["0", "0"]
        self.rtt_thresh = ["10", "12"]
        self.delay = "5"
        self.loss = "0"
        self.delayloss_int = ['eth5', 'eth6']
        self.remote_ip = self.drive_data['ipsla_remote_address'][1]



    def test_tc12_inet_interface_ping_with_latency(self):
        self.systemVxoaIPSLATemp(conf_ipsla=True, check_ipsla_state=True, change_int_state=False, check_action=True, create_delay=True, delete_ipsla=True)