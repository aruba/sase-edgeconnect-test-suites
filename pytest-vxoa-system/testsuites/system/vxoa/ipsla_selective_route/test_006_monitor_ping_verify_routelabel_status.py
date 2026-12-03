import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ipsla_selective_route_temp import SystemVxoaIPSLASelectiveRouteTemp
pytestmark = [pytest.mark.systemtest_vxoa_ipsla_selectiveroute,
              pytest.mark.systemtest_vxoa_ipsla_selectiveroute_mini,
              pytest.mark.test_006_monitor_ping_with_verify_routelabel_status]


class TestMonitorPingVerifyRoutelablesStatus(SystemVxoaIPSLASelectiveRouteTemp,TestCase):
    """
    SPATMN-7768: Monitor Ping and Verify Route Label Status
    Category/group: Services
    Feature:IPSLA Selective Route and Route Labels
    Task-id : TE-1424 and TE-1447
    Supported version: 9.6.x
    author: <redacted>

    Topology:
    - Orchestrator (GMS)
    - Device Under Test (DUT): autofeat3-ecvc
    - Traffic Generator (TG): autofeat3-tge
    - WAN Emulator: WANem
    - VTI tunnel established between ecvc and tge over vr1 via WANem
    - Other appliances (ecva, ecvb, ecvd) are present but not directly involved in this test
    - The remote IP for ping is set from the drive data file (self.remote_ip)

    Topology Diagram (skeleton):

        [Orchestrator]
              |
           [ecvc] (DUT)
               |
           [WANem]
              |
           (vr1/VTI tunnel)
              |
           [tge: TG]

    Test Steps:
    1. Use the Orchestrator API to create several route labels and push them to all appliances (ecva, ecvb, ecvc, ecvd).
    2. On the DUT (ecvc), verify via API/CLI that all route labels are present and correctly configured.
    3. Configure IPSLA ping monitoring on ecvc to track one of the created route labels, using the remote IP from the drive data file (self.remote_ip). The TG is reachable via VTI tunnel over vr1 and WANem.
    4. Simulate the ping target being unreachable by one of the following methods:
       - Shutting the relevant interface on tge or ecvc (to break connectivity)
       - Using a non-existent remote IP in the IPSLA configuration
       Then verify that the route label and IPSLA state transition to DOWN.
    5. Restore the interface or remote IP, and verify that the route label and IPSLA state return to UP.
    6. Clean up by restoring interface state and deleting the IPSLA configuration and all route labels from ecvc and Orchestrator.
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
        self.expected_alarm = 1

    def test_006_monitor_ping_with_verify_routelabel_status(self):
        self.route_labels = ['RLabel0', 'RLabel-1', 'RLabel_2', 'rlabel-1',
            'RLABEL_2']
        self.step.genStep('Create Route Labels and Verify')
        self.createRouteLabels(route_label_name=self.route_labels)
        time.sleep(60)
        self.verifyRouteLabels(route_label_name=self.route_labels)
        self.verifyRouteLabelState()
        self.systemVxoaIPSLATemp(conf_ipsla=True, check_ipsla_state=True, change_int_state=True, check_action=True,
                                 delete_ipsla=True,route_label_name=self.route_labels[0])

    def tearDown(self):
        self.step.genStep('Tear Down')
        try:
            ipsladata = {}
            appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, self.sp)
            self.upInterfaceForPing()
            self.upInterfaceForPort()
            self.deleteRouteLabels()
            self.step.genInfo('Test Completed Successfully')
        except:
            self.step.genWarning('Tear Down Failed')
            raise