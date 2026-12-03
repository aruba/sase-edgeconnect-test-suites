import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_ipsla_selective_route_temp import SystemVxoaIPSLASelectiveRouteTemp
pytestmark = [pytest.mark.systemtest_vxoa_ipsla_selectiveroute,
              pytest.mark.systemtest_vxoa_ipsla_selectiveroute_mini,
              pytest.mark.test_003_monitor_interface_verify_routelabel_status]


class TestMonitorInterfaceVerifyRoutelablesStatus(SystemVxoaIPSLASelectiveRouteTemp,TestCase):
    """
    SPATMN-7765: Monitor Interface and Verify Route Label Status
    Category/group: Services
    Feature: IPSLA Selective Route and Route Labels
    Task-id : TE-1424 and TE-1447
    Supported version: 9.6.x
    author: <redacted>

    Topology:
    - Orchestrator (GMS)
    - Appliance(s): autofeat3-ecva, autofeat3-ecvb, autofeat3-ecvc, autofeat3-ecvd
    - The default appliance used for IPSLA and interface monitoring is set by the temp file (self.sp, typically autofeat3-ecvc).

    Test Steps:
    1. Create multiple Route Labels in the Orchestrator and push them to all appliances.
    2. On the default appliance (self.sp, typically autofeat3-ecvc), verify the configuration of all created Route Labels.
    3. Configure IPSLA monitoring on the default appliance to track a Route Label using interface monitoring.
    4. Simulate the monitored interface going down on the default appliance and verify that the Route Label and IPSLA state are updated accordingly.
    5. Restore the interface state on the default appliance and verify that the Route Label and IPSLA state return to normal.
    6. Clean up by deleting the IPSLA configuration and all Route Labels from the default appliance and Orchestrator.
    """

    def test_003_monitor_interface_verify_routelabel_status(self):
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
            #self.deleteIPSLARule()
            self.step.genStep('Tear Down')
            self.upInterfaceForPort()
            time.sleep(10)
            ipsladata = {}
            appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, ipsladata, self.sps[0])
            self.deleteRouteLabels()
            self.step.genInfo('Test Completed Successfully')
        except:
            self.step.genWarning('Tear Down Failed')
            raise