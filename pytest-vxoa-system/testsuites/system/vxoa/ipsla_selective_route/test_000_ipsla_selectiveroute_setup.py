import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
pytestmark = [pytest.mark.systemtest_vxoa_ipsla_selectiveroute,
              pytest.mark.systemtest_vxoa_ipsla_selectiveroute_mini,
              pytest.mark.test_000_ipsla_selectiveroute_setup]


class TestIpslaSelectiveRouteSetup(SystemVxoaIPSLASelectiveRouteTemp, TestCase):
    """
    SPATMN-7762: IPSLA Selective Route Test Suite Setup
    Category/group: Services
    Feature:IPSLA Selective Route and Route Labels
    Task-id : TE-1424 and TE-1447
    Supported version: 9.6.x
    author: <redacted>
    This testcase performs the following setup steps for the IPSLA selective route test suite:
    Test Steps:
    1. Enable and configure overlay manager tunnel settings to use IPsec UDP mode.
    2. Delete all existing BGP, VTI, and third-party tunnel configurations to ensure a clean test environment.
    3. Create a set of initial Route Labels in the Orchestrator and verify their configuration on the appliance.
    4. Start the HTTP service required for subsequent IPSLA monitoring tests.
    5. Configure initial IPSLA, tunnel, VTI, and BGP settings as required for the test suite.
    This setup ensures a consistent and isolated environment for all subsequent IPSLA selective route testcases.
    """

    def enable_tunnel_settings(self):
        rest_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        rest_data['overwriteExistingTunnels'] = True
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, rest_data)
        time.sleep(10)
        self.step.genStep('Change Overlay Manager Settings tunnel to ipsec udp')
        data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        for i, info in enumerate(data['settings']):
            data['settings'][info]['mode'] = 'ipsec_udp'
        res = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, data)
        self.step.genInfo(
            'Overlay Manager Settings tunnel to ipsec udp: %s' % res)

    def test_000_ipsla_selectiveroute_setup(self):
        self.enable_tunnel_settings()
        self.DeleteallBGP()
        self.DeleteVTI()
        self.DeleteThirdpartyTunnel()
        self.route_labels = ['RLabel0', 'RLabel-1', 'RLabel_2', 'rlabel-1',
                             'RLABEL_2']
        self.createRouteLabels(route_label_name=self.route_labels)
        time.sleep(30)
        self.starthttpservice()
        self.systemVxoaIPSLATemp(create_tp_tunnel=True, create_vti=True,
            create_bgp=True, conf_ipsla=False, check_ipsla_state=False,
            change_int_state=False, check_action=False, create_loss=False,
            create_delay=False, delete_ipsla=False, route_label_name=self.route_labels[0],ipsla_condition=None)
