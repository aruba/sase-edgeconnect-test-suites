import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ipsla_selective_route_temp import SystemVxoaIPSLASelectiveRouteTemp
pytestmark = [pytest.mark.systemtest_vxoa_ipsla_selectiveroute,
              pytest.mark.systemtest_vxoa_ipsla_selectiveroute_mini,
              pytest.mark.test_025_monitor_vrrp_with_verify_routelabel_status]


class TestMonitorVrrpVerifyRoutelablesStatus(SystemVxoaIPSLASelectiveRouteTemp,TestCase):
    """
    SPATMN-7796: Monitor VRRP and Verify Route Label Status
    Category/group: Services
    Feature:IPSLA Selective Route and Route Labels
    Task-id : TE-1424 and TE-1447
    Supported version: 9.6.x
    author: <redacted>
    Test Steps:
    1. Configure VRRP on HA appliances using the Orchestrator REST API.
    2. Create multiple Route Labels in the Orchestrator and verify their configuration on the appliances.
    3. Track a Route Label in IPSLA monitoring by associating it with a monitored interface (VRRP interface).
    4. Verify that the Route Label status and IPSLA behavior are correct when the monitored interface is up.
    5. Simulate interface down and verify that the Route Label status and IPSLA alarm/behavior are updated accordingly.
    6. Clean up by restoring interface state, removing Route Labels, and deleting VRRP configuration.
    """

    def init(self):
        self.tgs_name = ['autofeat3-tgc', 'autofeat3-tga', 'autofeat3-tge']
        self.monitor_type = "vrrp-monitor"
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
        self.expected_alarm = 1
        self.HA_appliances = self.drive_data['HA_appliances']
        self.vrrp_vip_address = self.drive_data['vrrp_vip_address'][0]
        self.vrrp_rest_type = 'gms'
        self.vrrp_priority = int(self.drive_data['vrrp_priority'][0])
        self.vrrp_interface=self.drive_data['vrrp_interface'][0]
        self.vrrp_cfg = {
            # SP
            '0': {
                # Group ID
                '10': {
                    "group_id": 10,
                    "interface": self.vrrp_interface,
                    "enable": "Up",
                    "vipaddr": self.vrrp_vip_address,
                    "adv_timer": 1,
                    "priority": self.vrrp_priority,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecva_vrrp_by_default"
                }
            },
            '1': {
                '10': {
                    "group_id": 10,
                    "interface": self.vrrp_interface,
                    "enable": "Up",
                    "vipaddr": self.vrrp_vip_address,
                    "adv_timer": 1,
                    "priority": self.vrrp_priority,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecvb_vrrp_by_default"
                }
            }
        }
        self.ipsla_interface = self.vrrp_interface
        self.sp = self.sps[0]
        self.sp_session = self.allspsessions[0]

    def test_025_monitor_vrrp_with_verify_routelabel_status(self):
        self.configVRRPByRest(sps=self.HA_appliances, exp_cfg=self.vrrp_cfg)
        self.route_labels = ['Vrrp_Label', 'RLabel-1', 'RLabel_2', 'rlabel-1',
            'RLABEL_2']
        self.step.genStep('Create Route Labels and Verify')
        self.createRouteLabels(route_label_name=self.route_labels)
        time.sleep(60)
        self.verifyRouteLabels(route_label_name=self.route_labels)
        self.verifyRouteLabelState()
        self.systemVxoaIPSLATemp(conf_ipsla=True, check_ipsla_state=True, change_int_state=False, check_action=True,
                                 delete_ipsla=True,route_label_name=self.route_labels[0])


    def tearDown(self):
        self.step.genStep('Tear Down')
        self.upInterfaceForPort(int=self.ipsla_interface[0], sess=self.sp_session)
        self.upInterfaceForPing()
        time.sleep(10)
        ipsladata = {}
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, self.sp)
        self.deleteRouteLabels()
        self.deleteVRRPByRest(sps=self.HA_appliances)
        self.step.genInfo('Test Completed Successfully')
