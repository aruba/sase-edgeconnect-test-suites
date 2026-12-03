import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.VRF_ipsla,
    pytest.mark.test_ipsla_interface_data_disablesubnetsharing_interval_1_vrf
]
class TestIpslaInterfaceDataDisableSubnetSharingInterval1vrf(system_vxoa_ipsla_vrf_temp,SystemVxoaVRFTemp,TestCase):
    """
    VXOA: IP SLA - Interface monitor - set monitor type=interface;select-interface=data;interval=1 sec;down-action=disable subnet sharing & up-action=default subnet action
    author: Natasha
    """

    def init(self):
        self.interval = self.drive_data['interval'][0]
        self.attributes_type = self.drive_data['attributes_type'][2]
        self.up_action = self.drive_data['up_action'][0]
        self.monitor_type = self.drive_data['monitor_type'][0]
        self.action_port = self.drive_data['action_port'][1]
        self.monitor_label = 'Voice'
        self.dn_action = self.drive_data['dn_action'][1]
        self.mgr_port_monitor = self.drive_data['mgr_port_monitor'][1]
        self.opr_port_monitor = self.drive_data['opr_port_monitor'][1]

        self.update_deployment_profile(sp=self.sps[0], label_update=True, interfaces=['lan2'],labels=['Data'])
        self.vrf_init()
        self.interface = [[self.drive_data["apply_vrf_interface"][2]], [self.drive_data["apply_vrf_interface"][0]]]
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Red"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Red"], zones=["Default"])

    def enableLocalSubnets(self):
        pass

    def checkUpResults(self):
        response = self.spsessions[1].execute("show subnet")
        lines = response.splitlines()
        lines_count = len(lines)
        spb_prefix_len = self.tb_para['ECVA-LAN2'][:-2] + '0/24'
        find = False
        for i in range(lines_count):
            if spb_prefix_len in lines[i].strip():
                find = True
                self.step.genStep("IP SLA rule work")
            else:
                continue
        assert_true(find, "Subnet %s not found from peer appliance." % spb_prefix_len)

    def checkDownResults(self):
        time.sleep(30)
        response = self.spsessions[1].execute("show subnet")
        lines = response.splitlines()
        lines_count = len(lines)
        spb_prefix_len = self.tb_para['ECVA-LAN2'][:-2] + '0/24'
        for i in range(lines_count):
            if spb_prefix_len in lines[i].strip():
                self.step.genStep("The specified IP %s is in subnet list, there is issue." % spb_prefix_len)
                assert_true(False, "Restore subnet failed")

    def test_ipsla_interface_data_disablesubnetsharing_interval_1_vrf(self):
        self.systemVxoaIPSLAvrfTemp()

    def tearDown_Case(self):
        if hasattr(self, "pt_name"):
            self.deletePassthroughTunnel()
        deleteTunnel([self.spsessions[1], self.spsessions[0]], wait_time=15)
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=self.interface[0], vrfs=["Default"], zones=["Default"])
