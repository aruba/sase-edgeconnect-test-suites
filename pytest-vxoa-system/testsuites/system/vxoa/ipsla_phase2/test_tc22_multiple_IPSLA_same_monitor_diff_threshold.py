import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla_phase2,
    pytest.mark.test_tc22_multiple_IPSLA_same_monitor_diff_threshold
]
class TestMultipleIPSLASameMonitorDiffThreshold(SystemVxoaIPSLAPhase2Temp, TestCase):
    """
    VXOA-53517: Validate multiple IPSLAs (ping) with different thresholds (delay and loss).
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
        self.loss_thresh = ["0", "0"]
        self.rtt_thresh = ["10", "12"]
        self.reach_thresh2 = ["3", "20"]
        self.loss_thresh2 = ["10", "12"]
        self.rtt_thresh2 = ["0", "0"]
        self.delay = "5"
        self.loss = "0"
        self.delayloss_int = ['eth5', 'eth6']
        self.remote_ip = self.drive_data['ipsla_remote_address'][1]
        self.multiple_ipsla_state_expected = {"MGR_port-monitor_2" : "Down", "MGR_ip-monitor_2" : "Down", "MGR_http-monitor_2": "Down", "MGR_ip-monitor_3" : "Down", "MGR_ip-monitor_4" : "Up"}
        self.changed_multiple_ipsla_state_expected = {"MGR_port-monitor_2" : "Up", "MGR_ip-monitor_2" : "Up", "MGR_http-monitor_2": "Up", "MGR_ip-monitor_3" : "Up", "MGR_ip-monitor_4" : "Up"}
        self.multiple_ipsla_combination = "pingping"
        self.ipsla_manager_list = ["MGR_ip-monitor_3", "MGR_ip-monitor_4"]


    def test_tc22_multiple_IPSLA_same_monitor_diff_threshold(self):
        self.systemVxoaIPSLATemp(conf_ipsla=False, conf_multiple_ipsla=True, check_ipsla_state=True, change_int_state=False, create_delay=True, check_action=True, delete_ipsla=True)