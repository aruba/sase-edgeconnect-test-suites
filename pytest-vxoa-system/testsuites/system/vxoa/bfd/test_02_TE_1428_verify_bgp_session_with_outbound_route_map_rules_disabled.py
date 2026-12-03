import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_bfd,
    pytest.mark.test_02_TE_1428_verify_bgp_session_with_outbound_route_map_rules_disabled
]

class test02Te1428VerifyBgpSessionWithOutboundRouteMapRulesDisabled(SystemVxoaVrfBfdTemp, TestCase):
    """
    TE-1428 BGP session not coming up when outbound route map rules are all disabled
    VXOA-78993 BGP stuck in Idle, when outbound map has all rules disabled. EC-V(Azure) | <redacted-ip>_96870
    author: pavan

    Topology:

    ecv--------cisco VR

    Steps :

    1)Establish ebgp session between ecv and cisco vr on lan side
    2)Verify that bgp session is up and running
    3)Now on ecv, edit bgp outbound routemap rules and disable all the rules in that
    4)Save the config
    5)Now flap the bgp session on ecv
    6)Verify that bgp session should be up and running
    at step 6, BGP session is down. Shows as idle/active which is wrong and CFD TE-1428 is reproduced

    """

    def init(self):
        self.rtr_id_sp = self.sp1_lo0_ip
        self.rtr_id_vr = self.vr_lbk_ips[0][0]
        self.ospf_area_sp = ('0.0.0.0')
        self.ospf_area_vr = 0
        self.ospf_pr_id = 100
        self.sp1_asn = 100
        self.vr_asn = 100
        ip, mask = self.get_intf_ip_mask(self.sp1, self.sp1_intf_to_default_vrf_vr)
        self.default_vrf_vr_intf_to_sp1_nw = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
        self.default_vrf_vr_intf_to_sp1_nw = self.default_vrf_vr_intf_to_sp1_nw.split("/")[0]
        self.ospf_wildcard_mask24 = ('0.0.0.255')
        self.vr_ospf_config = {
            'process_id': self.ospf_pr_id,
            'router_id': self.rtr_id_vr,
            'redistribute': [],
            'networks': [
                [self.default_vrf_vr_intf_to_sp1_nw, self.ospf_wildcard_mask24, self.ospf_area_vr]
            ]
        }

        # Configure static routes on VRs to reach loopback ip of appliance
        self.step.genStep("Configure static routes on VRs to reach loopback ip (rtr id) of appliance")
        cmd_list1 = ['conf t', ('ip route %s 255.255.255.255 %s') % (self.sp1_lo0_ip, self.sp1_intf_to_default_vrf_vr_ip), 'end']
        cmd_list2 = ['conf t', ('ip route %s 255.255.255.255 %s') % (self.sp1_lo1_ip, self.sp1_intf_to_red_vrf_vr_ip), 'end']
        cmd_list3 = ['conf t', ('ip route %s 255.255.255.255 %s') % (self.sp1_lo2_ip, self.sp1_intf_to_blue_vrf_vr_ip), 'end']
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=cmd_list1)
        self.config_vr(self.vrs[1]['vr_sess'], cmd_list=cmd_list2)
        self.config_vr(self.vrs[2]['vr_sess'], cmd_list=cmd_list3)

        # Configure static route on appliance to reach loopback ip of VRs
        self.step.genStep("Configure static route on appliance to reach loopback ip of VRs")
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][0]+"/32",
                                 nhop=self.default_vrf_vr_intf_to_sp1_ip, vrf=self.default_vrf)
        time.sleep(10)
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][1]+"/32",
                                 nhop=self.red_vrf_vr_intf_to_sp1_ip, vrf=self.red_vrf)
        time.sleep(10)
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][2]+"/32",
                                 nhop=self.blue_vrf_vr_intf_to_sp1_ip, vrf=self.blue_vrf)
        time.sleep(10)

    def test_02_TE_1428_verify_bgp_session_with_outbound_route_map_rules_disabled(self):
        # for sp in self.sps:
        #     self.step.genStep("Enable BFD globally on appliance %s on segment %s" % (sp['name'], self.default_vrf))
        #     self.enable_bfd_globally(sp, segment=self.default_vrf, min_tx=300, min_rx=300, multiplier=3)
        # for sp in self.sps:
        #     self.step.genStep("Verify that BFD got enabled globally on appliance %s on segment %s" % (sp['name'], self.default_vrf))
        #     self.verify_global_bfd_config(sp, segment=self.default_vrf, enable=True, min_tx=300, min_rx=300, multiplier=3)
        #
        # self.step.genStep("Configure bfd on VR %s" % self.vrs[1]['name'])
        # self.config_bfd_vr(self.vrs[0]['vr_sess'], intf_list=[self.default_vrf_vr_intf_to_sp1], ospf_pr=self.ospf_pr_id)

        self.step.genStep("Configure bgp on VR %s" % self.sp1_default_vrf_vr)
        self.config_bgp_on_vr(self.vrs[0]['vr_sess'], rtr_id=self.rtr_id_vr, neighbor=self.sp1_intf_to_default_vrf_vr_ip, asn=self.vr_asn,
                              remote_asn=self.sp1_asn, from_interface=self.default_vrf_vr_intf_to_sp1, bfd=False,
                              networks=[[self.vr_lbk_ips[1][0], self.mask_32bit]])
        self.step.genStep("Configure bgp on appliance %s in vrf %s" % (self.sp1['name'], self.default_vrf))
        default_vrf_bgp_config = {'rtr_id': self.sp1_lo0_ip, 'asn': self.sp1_asn}
        self.config_bgp_on_sp(self.sp1, vrfname=self.default_vrf, **default_vrf_bgp_config)
        self.step.genStep("Configure bgp neighbour on appliance %s for vrf %s" % (self.sp1['name'], self.default_vrf))
        default_vrf_bgp_nbr_config = {'n_ip': self.default_vrf_vr_intf_to_sp1_ip, 'remote_as': self.vr_asn, 'bfd_desired': False,
                                      'rtmap_inbound': self.default_bgp_rtmap_in,
                                      'rtmap_outbound': self.default_bgp_rtmap_out}
        self.config_bgp_neighbor_on_sp(self.sp1, vrfname=self.default_vrf, **default_vrf_bgp_nbr_config)

        time.sleep(30)
        self.step.genStep("Verify bgp neighbor state before disabling outbound rules")
        assert_true(self.ValidateBGPStatus(self.default_vrf_vr_intf_to_sp1_ip, appliance=self.spsessions[0], vrf_name=self.default_vrf, retry=20))

        self.cur_data = applianceGetBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.sp1)
        self.old_data = copy.deepcopy(self.cur_data)

        self.step.genInfo("Disabling all outbound rules in the BGP redistribution map")
        data = self.cur_data['default_rtmap_bgp_outbound_br']['prio']

        for key, value in data.items():
            if isinstance(value, dict) and 'enabled' in value:
                value['enabled'] = False

        data_after_post = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.cur_data, self.sp1)
        assert_true('Maps updated successfully' in data_after_post, "Failed to disable outbound rules in BGP redistribution map")

        self.step.genInfo("Bounce BGP session on appliance %s" % self.sp1['name'])
        self.unconfig_bgp_on_sp(self.sp1, vrfname=self.default_vrf)
        time.sleep(30)
        self.config_bgp_on_sp(self.sp1, vrfname=self.default_vrf)
        time.sleep(30)
        self.step.genStep("Verify bgp neighbor state before enabling bouncing with disabled outbound rules")
        assert_true(self.ValidateBGPStatus(self.default_vrf_vr_intf_to_sp1_ip, appliance=self.spsessions[0], vrf_name=self.default_vrf, retry=20),
                    "BGP session is not UP after disabling outbound rules and bouncing BGP | CFD TE-1428 is still seen")

    def tearDown(self):
        self.step.genInfo("restoring outbound rules of BGP redistribution map")
        restore_after_post = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_BGP_OUT, self.old_data, self.sp1)
        # self.step.genStep("Disable BFD globally on sp %s in vrf %s" % (self.sp1, self.default_vrf))
        # for sp in self.sps:
        #     self.enable_bfd_globally(sp, enable=False)
        # self.step.genStep("Unconfigure BFD from VR %s interface" % self.vrs[0]['name'])
        # self.unconfig_bfd_vr(self.vrs[0]['vr_sess'], intf_list=[self.default_vrf_vr_intf_to_sp1])
        self.step.genStep("Unconfigure bgp on VR %s" % self.sp1_default_vrf_vr)
        self.unconfig_bgp_on_vr(self.vrs[0]['vr_sess'])
        self.step.genStep("Unconfigure BGP on appliance %s from vrf %s" % (self.sp1['name'], self.default_vrf))
        self.unconfig_bgp_neighbor_on_sp(self.sp1, vrfname=self.default_vrf, nbr_ip=self.default_vrf_vr_intf_to_sp1_ip)
        self.unconfig_bgp_on_sp(self.sp1, vrfname=self.default_vrf)

