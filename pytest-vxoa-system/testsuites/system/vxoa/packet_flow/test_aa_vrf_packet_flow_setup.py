import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vrf_packet_flow_temp import SystemVrfPacketFlowTemp

pytestmark = [
    pytest.mark.test_seg_disable_with_old_zbf,
    pytest.mark.pf_seg_dis_old_zbf_l2w,
    pytest.mark.pf_seg_dis_old_zbf_l2w_ext,
    pytest.mark.pf_seg_dis_old_zbf_w2l,
    pytest.mark.test_aa_vrf_packet_flow_setup
]
class TestVrfPacketFlowSetup(SystemVrfPacketFlowTemp, TestCase):
    """
    VXOA-68965: Testcase to setup configuration for packet flow.
    Test steps:
    1. Restore interfaces, IPs,  labels and firewall mode
    2. Delete segment
    3. Disable VRF
    4. Remove BIO
    5. Add non default zone (Trust, Untrust)
    6. Disable new firewall zoning
    7. Configure VRRP
    Category/group: test_seg_disable_with_old_zbf, pf_seg_dis_old_zbf_l2w, pf_seg_dis_old_zbf_l2w_ext, pf_seg_dis_old_zbf_w2l
    Supported VXOA version: 9.0.x
    author: mhavda
    Feature: Packet flow - 9.0 segmentation disable with old ZBF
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

    def test_aa_vrf_packet_flow_setup(self):
        self.update_deployment_profile(sp=self.sp1, all_update=False, ip_update=True, label_update=True,
                                       fwmode_update=True, ips=self.ecva1_ints_ip, interfaces=self.interfaces_sp1,
                                       labels=self.ecva1_labels, fwmodes=self.ecva1_fwmodes)
        self.update_deployment_profile(sp=self.sp2, all_update=False, ip_update=True, label_update=True,
                                       fwmode_update=True, ips=self.ecva2_ints_ip, interfaces=self.interfaces_sp2,
                                       labels=self.ecva2_labels, fwmodes=self.ecva2_fwmodes)
        self.update_deployment_profile(sp=self.sp3, all_update=False, ip_update=True, label_update=True,
                                       fwmode_update=True, ips=self.ecvb_ints_ip, interfaces=self.interfaces_sp3,
                                       labels=self.ecvb_labels, fwmodes=self.ecvb_fwmodes)
        self.update_deployment_profile(sp=self.sp4, all_update=False, ip_update=True, label_update=True,
                                       fwmode_update = True, ips=self.ecvc_ints_ip, interfaces=self.interfaces_sp4,
                                       labels=self.ecvc_labels, fwmodes=self.ecvc_fwmodes)

        self.delete_segments()
        self.disable_vrf()
        self.removeBIO()
        self.add_zones(self.zones)
        self.enable_e2e_zbf(enable=False)
        self.configVRRPByRest(sps=self.HA_appliances, exp_cfg=self.vrrp_cfg)

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.resetFlows()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)