import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.VRF_ipsla,
    pytest.mark.test_ipsla_interface_data_disabletunnel_interval_1_vrf
]
class TestIpslaInterfaceDataDisableTunnelInterval1vrf(system_vxoa_ipsla_vrf_temp,SystemVxoaVRFTemp,TestCase):
    """
    VXOA: IP SLA - Interface monitor - set monitor type=interface;select-interface=data;interval=1 sec;down-action=disable tunnel & up-action=enable tunnel
    author: Natasha
    """

    def init(self):
        self.interval = self.drive_data['interval'][0]
        self.attributes_type = self.drive_data['attributes_type'][4]
        self.up_action = self.drive_data['up_action'][2]
        self.monitor_type = self.drive_data['monitor_type'][0]
        self.action_port = self.drive_data['action_port'][1]
        self.monitor_label = 'Voice'
        self.dn_action = self.drive_data['dn_action'][1]
        self.mgr_port_monitor = self.drive_data['mgr_port_monitor'][1]
        self.opr_port_monitor = self.drive_data['opr_port_monitor'][1]

        self.vrf_init()
        self.interface = [[self.drive_data["apply_vrf_interface"][2]], [self.drive_data["apply_vrf_interface"][0]]]
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Red"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Red"], zones=["Default"])

    def before(self):
        self.createPassthroughTunnel()

    def after(self):
        self.deletePassthroughTunnel()
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Default"], zones=["Default"])

    def checkDownResults(self):
        sess = self.spsessions[0]
        response = sess.execute("show tunnel test_aa summary")
        count = response.count("Down - IP SLA Disabled")
        count1 = response.count("Up - IP SLA Disabled")
        if count == 1 or count1 == 1:
            self.step.genInfo("IP SLA disable the tunnel.")
        else:
            assert_true(False, 'Disable tunnel failed.')

    def checkUpResults(self):
        sess = self.spsessions[0]
        response = sess.execute("show tunnel test_aa summary")
        count = response.count("Up - Active")
        if count == 1:
            self.step.genInfo("Tunnels resotre to up/active.")
        else:
            assert_true(False, 'Enable tunnel failed.')

    def test_ipsla_interface_data_disabletunnel_interval_1_vrf(self):
        self.systemVxoaIPSLAvrfTemp()
