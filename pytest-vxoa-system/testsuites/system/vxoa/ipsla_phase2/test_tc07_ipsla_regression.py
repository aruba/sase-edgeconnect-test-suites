import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla_phase2,
    pytest.mark.test_tc07_ipsla_regression
]
class TestIpslaRegression(SystemVxoaIPSLAPhase2Temp, TestCase):
    """
    VXOA-53502: Validate IPSLA functionality for Interface (Regression).
    author: srath
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga', 'autofeat3-tge']
        self.monitor_type = 'port-monitor'
        self.ipsla_interface = "wan2"
        self.metric_comb = "metric-or"
        self.ipsla_source = "interface"
        self.reach_thresh = ["3", "20"]
        self.loss_thresh = ["10", "20"]
        self.rtt_thresh = ["10", "20"]
        self.delay = "0"
        self.loss = "0"
        self.delayloss_int = ['eth5', 'eth6']
        self.ipsla_url = self.drive_data['ipsla_url'][1]
        self.remote_ip = self.drive_data['ipsla_remote_address'][1]


    def test_tc07_ipsla_regression(self):
        self.monitor_type = 'port-monitor'
        self.ipsla_manager = self.ipsla_manager_dict[self.monitor_type]
        self.systemVxoaIPSLATemp(conf_ipsla=True, check_ipsla_state=True, change_int_state=True, check_action=True, delete_ipsla=True)
        self.monitor_type = 'ip-monitor'
        self.ipsla_manager = self.ipsla_manager_dict[self.monitor_type]
        self.systemVxoaIPSLATemp(conf_ipsla=True, check_ipsla_state=True, change_int_state=True, check_action=True, delete_ipsla=True)
        self.monitor_type = 'http-monitor'
        self.ipsla_manager = self.ipsla_manager_dict[self.monitor_type]
        self.systemVxoaIPSLATemp(conf_ipsla=True, check_ipsla_state=True, change_int_state=True, check_action=True, delete_ipsla=True)
