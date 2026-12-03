import lab_credentials
from datetime import time

import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ipsla_selective_route_temp import SystemVxoaIPSLASelectiveRouteTemp
pytestmark = [pytest.mark.systemtest_vxoa_ipsla_selectiveroute,
              pytest.mark.systemtest_vxoa_ipsla_selectiveroute_mini,
              pytest.mark.test_015_verify_deleting_route_label_in_use]


class TestDeletingInUseRoutelabel(SystemVxoaIPSLASelectiveRouteTemp,TestCase):
    """
    SPATMN-7777: Verify Deleting Route Label in Use
    Category/group: Services
    Feature:IPSLA Selective Route and Route Labels
    Task-id : TE-1424 and TE-1447
    Supported version: 9.6.x
    author: <redacted>
    Test Steps:
    1. Create multiple Route Labels using API and verify their configuration on the appliance.
    2. Track a Route Label in IPSLA monitoring (Interface) using API and verify behavior when the interface goes down.
    3. Attempt to delete a Route Label that is currently in use by IPSLA using API and verify that the system returns an error and does not allow deletion.
    4. Remove the Route Label from IPSLA, then add it to a static route, and again attempt to delete it while in use; verify error handling and state.
    5. After each deletion attempt, verify the state of remaining Route Labels.
    6. Clean up by removing all Route Labels and restoring configuration.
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
        self.static_route = (lab_credentials.get('ip_1367') + "/24")

    def test_015_verify_deleting_route_label_in_use(self):
        ipsladata = {}
        appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, self.sp)
        self.route_labels = ['DefRouteLabel','IntfLabel', 'PingLabel', 'HttpLabel', 'VrrpLabel']
        self.step.genStep('Create Route Labels and Verify')
        self.createRouteLabels(route_label_name=self.route_labels)
        time.sleep(60)
        self.verifyRouteLabels(route_label_name=self.route_labels)
        self.routeLabelId=self.fetchRouteLabelId(route_label_name=self.route_labels[0])
        self.configIPSLAForInterface(routeLabel=self.route_labels[0])
        self.verifyRouteLabelState()
        error_msg=self.deleteRouteLabels(route_label_name=self.route_labels[0],expect_errors=True)
        time.sleep(60)
        del self.route_labels[0]
        self.verifyRouteLabelState()
        self.addStaticRouteOnSP(sp=self.sp, prefix=self.static_route, routeLabel=self.route_labels[0])
        error_msg= self.deleteRouteLabels(route_label_name=self.route_labels[0], expect_errors=True)
        time.sleep(60)
        del self.route_labels[0]
        self.verifyRouteLabelState()



    def tearDown(self):
        self.step.genStep('Tear Down')
        try:
            ipsladata = {}
            appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, self.sp)
            self.deleteRouteLabels()
            self.step.genInfo('Test Completed Successfully')
        except:
            self.step.genWarning('Tear Down Failed')
            raise