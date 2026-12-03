import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_orphan_child_interface_temp import SystemVrfOrphanChildInterfaceTemp


pytestmark = [
    pytest.mark.test_orphan_child_interface,
    pytest.mark.test_aa_vrf_orphan_child_interface_setup
]
class TestVrfOrphanChildInterfaceSetup(SystemVrfOrphanChildInterfaceTemp, TestCase):
    """
    VXOA-71485: Testcase to setup configuration for orphan child interface.
    Test steps:
    1. Add segments(Red, Green)
    2. Enable subnet sharing for VRF
    3. Update deployment profile to default config
    4. Configure VRRP
    Category/group:
    Supported VXOA version: 9.4.1.x
    Feature: Orphan child interface
    author: Mayur Chavda
    """

    def init(self):
        self.interfaces_sp1 = [self.dep_interfaces[3], self.dep_interfaces[5], self.dep_interfaces[0],
                               self.dep_interfaces[1]]
        self.interfaces_sp2 = [self.dep_interfaces[3], self.dep_interfaces[5], self.dep_interfaces[0],
                               self.dep_interfaces[1]]
        self.interfaces_sp3 = [self.dep_interfaces[3], self.dep_interfaces[4], self.dep_interfaces[0],
                               self.dep_interfaces[1]]
        self.interfaces_sp4 = [self.dep_interfaces[3], self.dep_interfaces[0], self.dep_interfaces[1],
                               self.dep_interfaces[2]]
        self.zones = [self.trust_zone, self.untrust_zone]
        self.ecva1_ints_ip = [self.tb_params['ecva1-lan0'], self.tb_params['ecva1-lan2'], self.tb_params['ecva1-wan0'],
                              self.tb_params['ecva1-wan1']]
        self.ecva2_ints_ip = [self.tb_params['ecva2-lan0'], self.tb_params['ecva2-lan2'], self.tb_params['ecva2-wan0'],
                              self.tb_params['ecva2-wan1']]
        self.ecvb_ints_ip = [self.tb_params['ecvb-lan0'], self.tb_params['ecvb-lan1'], self.tb_params['ecvb-wan0'],
                             self.tb_params['ecvb-wan1']]
        self.ecvc_ints_ip = [self.tb_params['ecvc-lan0'], self.tb_params['ecvc-wan0'], self.tb_params['ecvc-wan1'],
                             self.tb_params['ecvc-wan2']]
        self.ecva1_labels = [self.dep_labels[3], self.dep_labels[4], self.dep_labels[0], self.dep_labels[1]]
        self.ecva2_labels = [self.dep_labels[3], self.dep_labels[4], self.dep_labels[0], self.dep_labels[1]]
        self.ecvb_labels = [self.dep_labels[3], self.dep_labels[4], self.dep_labels[0], self.dep_labels[1]]
        self.ecvc_labels = [self.dep_labels[3], self.dep_labels[0], self.dep_labels[1], self.dep_labels[3]]
        self.ecva1_fwmodes = [self.dep_fwmodes[2], self.dep_fwmodes[3], self.dep_fwmodes[0], self.dep_fwmodes[1]]
        self.ecva2_fwmodes = [self.dep_fwmodes[2], self.dep_fwmodes[3], self.dep_fwmodes[0], self.dep_fwmodes[1]]
        self.ecvb_fwmodes = [self.dep_fwmodes[2], self.dep_fwmodes[3], self.dep_fwmodes[0], self.dep_fwmodes[1]]
        self.ecvc_fwmodes = [self.dep_fwmodes[2], self.dep_fwmodes[3], self.dep_fwmodes[1], self.dep_fwmodes[0]]

    def test_aa_vrf_orphan_child_interface_setup(self):
        self.update_deployment_profile(sp=self.spa1, all_update=False, ip_update=True, label_update=True,
                                       fwmode_update=True, ips=self.ecva1_ints_ip, interfaces=self.interfaces_sp1,
                                       labels=self.ecva1_labels, fwmodes=self.ecva1_fwmodes)
        self.update_deployment_profile(sp=self.spa2, all_update=False, ip_update=True, label_update=True,
                                       fwmode_update=True, ips=self.ecva2_ints_ip, interfaces=self.interfaces_sp2,
                                       labels=self.ecva2_labels, fwmodes=self.ecva2_fwmodes)
        self.update_deployment_profile(sp=self.spb, all_update=False, ip_update=True, label_update=True,
                                       fwmode_update=True, ips=self.ecvb_ints_ip, interfaces=self.interfaces_sp3,
                                       labels=self.ecvb_labels, fwmodes=self.ecvb_fwmodes)
        self.update_deployment_profile(sp=self.spc, all_update=False, ip_update=True, label_update=True,
                                       fwmode_update=True, ips=self.ecvc_ints_ip, interfaces=self.interfaces_sp4,
                                       labels=self.ecvc_labels, fwmodes=self.ecvc_fwmodes)

        self.add_segments(segments=[self.red_segment, self.green_segment])
        self.enableSubnetSharing_vrf(self.sps)
        self.configVRRPByRest(sps=self.HA_appliances, exp_cfg=self.vrrp_cfg)

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.resetFlows()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
