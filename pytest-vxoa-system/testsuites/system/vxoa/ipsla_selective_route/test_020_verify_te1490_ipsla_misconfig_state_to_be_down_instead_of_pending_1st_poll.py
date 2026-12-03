import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ipsla_selective_route_temp import SystemVxoaIPSLASelectiveRouteTemp
pytestmark = [pytest.mark.systemtest_vxoa_ipsla_selectiveroute,
              pytest.mark.systemtest_vxoa_ipsla_selectiveroute_mini,
              pytest.mark.test_020_verify_te1490_ipsla_misconfig_state_to_be_down_instead_of_pending_1st_poll
              ]


class TestVerifyTE1490IPSLAMisconfigStateToBeDownInsteadOfPending1stPoll(SystemVxoaIPSLASelectiveRouteTemp,TestCase):
    """
    SPATMN-7793: Verify IPSLA Misconfig State is Down Instead of Pending on First Poll
    Category/group: Services
    Feature:IPSLA Selective Route and Route Labels
    Task-id : TE-1424, TE-1490 and TE-1447
    Supported version: 9.6.x
    author: <redacted>
    Test Steps:
    1. Create multiple Route Labels using API and verify their configuration on the appliance via CLI/API.
    2. Add a static route associated with a Route Label.
    3. Update the Route Label to enable IPSLA condition.
    4. Intentionally misconfigure the IPSLA manager (e.g., wrong interface or unreachable destination).
    5. Verify that on the first poll, the IPSLA state is set to Down (not Pending) due to misconfiguration.
    6. Clean up by restoring interface state, removing static routes, and deleting Route Labels.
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
        self.ipsla_manager_list = ["MGR_http-monitor_2", "MGR_port-monitor_2"]
        self.remote_ip = self.drive_data['ipsla_remote_address'][2]
        self.static_route = (lab_credentials.get('ip_1367') + "/24")
        self.expected_alarm = 2
        self.ipsla_state_expected = "Down"
        self.ipsla_misconfig =True


    def test_020_verify_te1490_ipsla_misconfig_state_to_be_down_instead_of_pending_1st_poll(self):
        self.route_labels = ['IPSLA_Overlay', 'Hub-Label', 'Spoke-Label', 'test-Label']
        self.step.genStep('Create Route Labels and Verify')
        self.createRouteLabels(route_label_name=self.route_labels)
        time.sleep(60)
        self.verifyRouteLabels(route_label_name=self.route_labels)
        self.verifyRouteLabelState()
        self.addStaticRouteOnSP(sp=self.sps[2], prefix=self.static_route, routeLabel=self.route_labels[0])
        self.updateRouteLabel(route_label_name=self.route_labels[0], ipsla_condition="True")
        self.systemVxoaIPSLATemp(conf_ipsla=True, check_ipsla_state=True, change_int_state=True, check_action=True,
                                 delete_ipsla=True, route_label_name=self.route_labels[0])

    def tearDown(self):
        self.step.genStep('Tear Down')
        self.upInterfaceForPort()
        self.upInterfaceForPing()
        time.sleep(10)
        ipsladata = {}
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, self.sp)
        self.deleteStaticRouteOnSP(sp=self.sp, prefix=self.static_route, routeLabel=self.route_labels[1])
        self.deleteRouteLabels()
        self.step.genInfo('Test Completed Successfully')