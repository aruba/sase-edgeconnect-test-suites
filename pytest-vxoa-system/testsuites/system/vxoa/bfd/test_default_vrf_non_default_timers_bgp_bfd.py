import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_bfd,
    pytest.mark.test_default_vrf_non_default_timers_bgp_bfd
]
class TestbDefaultVrfNonDefaultTimersBgpBfd(SystemVxoaVrfBfdTemp, TestCase):
    """
    Bring up BGP session between SP and VR box and enable BFD session with non-default timer setting - in Default Segment
    VXOA-XXXXX  
    author: lab_user
    """

    def init(self):
        self.rtr_id_sp = self.sp1_lo0_ip
        self.rtr_id_vr = self.vr_lbk_ips[0][0]
        self.ospf_pr_id = 100
        self.sp1_asn = 100
        self.vr_asn = 100
        self.min_rx = 900
        self.min_tx = 900
        self.multiplier = 3

        # Configure static routes on VRs to reach loopback ip of appliance
        self.step.genStep("Configure static routes on VRs to reach loopback ip (rtr id) of appliance")
        cmd_list1 = ['conf t', 'ip route %s 255.255.255.255 %s' % (self.sp1_lo0_ip, self.sp1_intf_to_default_vrf_vr_ip), 'end']
        cmd_list2 = ['conf t', 'ip route %s 255.255.255.255 %s' % (self.sp1_lo1_ip, self.sp1_intf_to_red_vrf_vr_ip), 'end']
        cmd_list3 = ['conf t', 'ip route %s 255.255.255.255 %s' % (self.sp1_lo2_ip, self.sp1_intf_to_blue_vrf_vr_ip), 'end']
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=cmd_list1)
        self.config_vr(self.vrs[1]['vr_sess'], cmd_list=cmd_list2)
        self.config_vr(self.vrs[2]['vr_sess'], cmd_list=cmd_list3)

        # Configure static route on appliance to reach loopback ip of VRs
        self.step.genStep("Configure static route on appliance to reach loopback ip of VRs")
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][0]+"/32",
                                 nhop=self.default_vrf_vr_intf_to_sp1_ip, vrf=self.default_vrf)
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][1]+"/32",
                                 nhop=self.red_vrf_vr_intf_to_sp1_ip, vrf=self.red_vrf)
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][2]+"/32",
                                 nhop=self.blue_vrf_vr_intf_to_sp1_ip, vrf=self.blue_vrf)

    def test_default_vrf_non_default_timers_bgp_bfd(self):
        for sp in self.sps:
            self.step.genStep("Enable BFD globally on appliance %s on segment %s" % (sp['name'], self.default_vrf)) 
            self.enable_bfd_globally(sp, segment=self.default_vrf, min_tx=self.min_tx, min_rx=self.min_rx, multiplier=self.multiplier)
        for sp in self.sps:
            self.step.genStep("Verify that BFD got enabled globally on appliance %s on segment %s" % (sp['name'], self.default_vrf)) 
            self.verify_global_bfd_config(sp, segment=self.default_vrf, enable=True, min_tx=self.min_tx, min_rx=self.min_rx, multiplier=self.multiplier)

        self.step.genStep("Configure bgp on VR %s" % self.sp1_default_vrf_vr)
        self.config_bgp_on_vr(self.vrs[0]['vr_sess'], rtr_id=self.rtr_id_vr, neighbor=self.sp1_intf_to_default_vrf_vr_ip, asn=self.vr_asn,
                              remote_asn=self.sp1_asn, from_interface=self.default_vrf_vr_intf_to_sp1, bfd=True,
                              networks=[[self.vr_lbk_ips[1][0], self.mask_32bit]])
        self.step.genStep("Configure bgp on appliance %s in vrf %s" % (self.sp1['name'], self.default_vrf))
        default_vrf_bgp_config = {'rtr_id': self.sp1_lo0_ip, 'asn': self.sp1_asn}
        self.config_bgp_on_sp(self.sp1, vrfname=self.default_vrf, **default_vrf_bgp_config)
        self.step.genStep("Configure bgp neighbour on appliance %s for vrf %s" % (self.sp1['name'], self.default_vrf))
        default_vrf_bgp_nbr_config = {'n_ip': self.default_vrf_vr_intf_to_sp1_ip, 'remote_as': self.vr_asn, 'bfd_desired': True,
                                      'rtmap_inbound': self.default_bgp_rtmap_in,
                                      'rtmap_outbound': self.default_bgp_rtmap_out}
        self.config_bgp_neighbor_on_sp(self.sp1, vrfname=self.default_vrf, **default_vrf_bgp_nbr_config)

        self.config_bfd_vr(self.vrs[0]['vr_sess'], intf_list=[self.default_vrf_vr_intf_to_sp1], ospf_pr=self.ospf_pr_id)

        time.sleep(30)
        self.step.genStep("Verify bgp neighbor state")
        assert_true(self.ValidateBGPStatus(self.default_vrf_vr_intf_to_sp1_ip, appliance=self.spsessions[0], vrf_name=self.default_vrf, retry=20))
 
        self.step.genStep("Verify bfd state")
        self.verify_bfd_state(self.sp1, segment=self.default_vrf, local_ip=self.sp1_intf_to_default_vrf_vr_ip, \
                 remote_ip=self.default_vrf_vr_intf_to_sp1_ip, \
                 local_intf='any', state="Up")

    def tearDown(self):
        #for sp in self.sps:
        #    self.enable_bfd_globally(sp, enable=False)
        pass
