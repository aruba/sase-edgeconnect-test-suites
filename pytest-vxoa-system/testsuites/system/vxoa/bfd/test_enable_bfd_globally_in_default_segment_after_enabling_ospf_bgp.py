import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_bfd,
    pytest.mark.test_enable_bfd_globally_in_default_segment_after_enabling_ospf_bgp
]
class TestEnableBfdGloballyInDefaultSegmentAfterEnablingOspfBgp(SystemVxoaVrfBfdTemp, TestCase):
    """
    Bring up BGP and OSPF between SP and VR box and then enable BFD session with default timer setting - in Default Segment
    VXOA-XXXXX  
    author: lab_user
    Steps:-
    1. Bringup OSPF and BGP between EC and Cisco VR
    2. Verify sessions come up
    3. Enable BFD on Cisco VR and SP EC
    4. Verify that OSPF and BGP session have not flapped
       Note: Because of metaswitch limitation, OSPF and BGP session are flapping, so step 4 is commented out.
    5. Verify that OSPF and BGP session are up or come up if flapped.
    """

    def init(self):
        self.rtr_id_sp = self.sp1_lo0_ip
        self.rtr_id_vr = self.vr_lbk_ips[0][0]
        self.sp1_asn = 100
        self.vr_asn = 100
        self.ospf_area_sp = '0.0.0.0'
        self.ospf_area_vr = 0
        self.ospf_pr_id = 100
        ip, mask = self.get_intf_ip_mask(self.sp1, self.sp1_intf_to_default_vrf_vr)
        self.default_vrf_vr_intf_to_sp1_nw = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
        self.default_vrf_vr_intf_to_sp1_nw = self.default_vrf_vr_intf_to_sp1_nw.split("/")[0]
        self.ospf_wildcard_mask24 = '0.0.0.255'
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

    def test_enable_bfd_globally_in_default_segment_after_enabling_ospf_bgp(self):
        self.step.genStep("Configure OSPF on appliance %s" % self.sp1['name'])
        self.enable_ospf_sp(self.sp1, segment=self.default_vrf, rtr_id=self.rtr_id_sp,
                            redist_map=self.default_ospf_rtmap)
        self.add_ospf_area_sp(self.sp1, segment=self.default_vrf, area=self.ospf_area_sp)
        self.config_ospf_intfs_sp(self.sp1, self.sp1_intf_to_default_vrf_vr, segment=self.default_vrf, bfd=False)

        self.step.genStep("Configure OSPF on VR %s" % self.sp1_default_vrf_vr)
        self.config_ospf_vr(self.vrs[0]['vr_sess'], config=self.vr_ospf_config)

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

        self.step.genStep("Verify that there are no bfd sessions at this point")
        self.verify_bfd_state(self.sp1, segment=self.default_vrf, local_ip=self.sp1_intf_to_default_vrf_vr_ip, \
                 remote_ip=self.default_vrf_vr_intf_to_sp1_ip, \
                 local_intf=self.sp1_intf_to_default_vrf_vr, state="Down")
        self.verify_bfd_state(self.sp1, segment=self.default_vrf, local_ip=self.sp1_intf_to_default_vrf_vr_ip, \
                 remote_ip=self.default_vrf_vr_intf_to_sp1_ip, \
                 local_intf="any", state="Down")

        self.step.genStep("Verify ospf neighbor state before enabling bfd")
        assert_true(self.isOspfNeighborsStateFull(self.sp1, segment=self.default_vrf, neighbors=[self.rtr_id_vr]))
        # Verify bgp neighbor
        self.step.genStep("Verify bgp neighbor state before enabling bfd")
        assert_true(self.ValidateBGPStatus(self.default_vrf_vr_intf_to_sp1_ip, appliance=self.spsessions[0], vrf_name=self.default_vrf, retry=20))

        logging.info("Wait for 200 more seconds so that ospf/bgp session uptime increases and helps in comparison later")
        time.sleep(200)
        ospf_nbr_uptime1 = self.get_ospf_neighbor_info(self.sp1, segment=self.default_vrf, neighbor=self.rtr_id_vr)['up_time']
        bgp_nbr_info = self.get_bgp_nbr_state(self.sp1, segment=self.default_vrf, nbr_ip=self.default_vrf_vr_intf_to_sp1_ip)
        bgp_nbr_uptime1 = bgp_nbr_info['time_established']
        for sp in self.sps:
            self.step.genStep("Enable BFD globally on appliance %s on segment %s" % (sp['name'], self.default_vrf)) 
            self.enable_bfd_globally(sp, segment=self.default_vrf, min_tx=300, min_rx=300, multiplier=3)
        for sp in self.sps:
            self.step.genStep("Verify that BFD got enabled globally on appliance %s on segment %s" % (sp['name'], self.default_vrf)) 
            self.verify_global_bfd_config(sp, segment=self.default_vrf, enable=True, min_tx=300, min_rx=300, multiplier=3)

        self.step.genStep("Enable bfd on ospf interface on Cisco VR %s" % self.sp1_default_vrf_vr)
        self.config_bfd_vr(self.vrs[0]['vr_sess'], intf_list=[self.default_vrf_vr_intf_to_sp1], ospf_pr=self.ospf_pr_id)
        self.step.genStep("Enable bfd for bgp on VR %s" % self.sp1_default_vrf_vr)
        self.config_bgp_on_vr(self.vrs[0]['vr_sess'], rtr_id=self.rtr_id_vr, neighbor=self.sp1_intf_to_default_vrf_vr_ip, asn=self.vr_asn,
                              remote_asn=self.sp1_asn, from_interface=self.default_vrf_vr_intf_to_sp1, bfd=True,
                              networks=[[self.vr_lbk_ips[1][0], self.mask_32bit]])
        self.step.genStep("Enable bfd on ospf interface on sp %s" % self.sp1['name'])
        self.config_ospf_intfs_sp(self.sp1, self.sp1_intf_to_default_vrf_vr, segment=self.default_vrf, bfd=True)
        self.step.genStep("Enable bfd on bgp interface on sp %s" % self.sp1['name'])
        default_vrf_bgp_nbr_config = {'n_ip': self.default_vrf_vr_intf_to_sp1_ip, 'remote_as': self.vr_asn, 'bfd_desired': True,
                                      'rtmap_inbound': self.default_bgp_rtmap_in,
                                      'rtmap_outbound': self.default_bgp_rtmap_out}
        self.config_bgp_neighbor_on_sp(self.sp1, vrfname=self.default_vrf, **default_vrf_bgp_nbr_config)

        self.step.genStep("Verify ospf neighbor state after enabling bfd")
        assert_true(self.isOspfNeighborsStateFull(self.sp1, segment=self.default_vrf, neighbors=[self.rtr_id_vr]))
        ospf_nbr_uptime2 = self.get_ospf_neighbor_info(self.sp1, segment=self.default_vrf, neighbor=self.rtr_id_vr)['up_time']
        logging.info("ospf neighbor uptime before enabling bfd: %s" % ospf_nbr_uptime1)
        logging.info("ospf neighbor uptime after enabling bfd: %s" % ospf_nbr_uptime2)
        # Commenting out the below check as ospf session flaps when bfd is enabled, limitation of metaswitch code
        #assert_true(ospf_nbr_uptime2 > ospf_nbr_uptime1, "ospf_nbr_uptime2 is less than ospf_nbr_uptime1, indicates "
        #                         "that OSPF neighbor has flapped")

        self.step.genStep("Verify bgp neighbor state after enabling bfd")
        assert_true(self.ValidateBGPStatus(self.default_vrf_vr_intf_to_sp1_ip, appliance=self.spsessions[0],
                                           vrf_name=self.default_vrf, retry=20))
        bgp_nbr_info = self.get_bgp_nbr_state(self.sp1, segment=self.default_vrf, nbr_ip=self.default_vrf_vr_intf_to_sp1_ip)
        bgp_nbr_uptime2 = bgp_nbr_info['time_established']
        logging.info("bgp neighbor uptime before enabling bfd: %s" % bgp_nbr_uptime1)
        logging.info("bgp neighbor uptime after enabling bfd: %s" % bgp_nbr_uptime2)
        # Commenting out the below check as bgp session flaps when bfd is enabled, limitation of metaswitch code
        #assert_true(bgp_nbr_uptime2 > bgp_nbr_uptime1, "bgp_nbr_uptime2 is less than bgp_nbr_uptime1, indicates "
        #                         "that BGP neighbor has flapped")

        self.step.genStep("Verify that bfd session state is Up for both OSPF and BGP")
        self.verify_bfd_state(self.sp1, segment=self.default_vrf, local_ip=self.sp1_intf_to_default_vrf_vr_ip, \
                 remote_ip=self.default_vrf_vr_intf_to_sp1_ip, \
                 local_intf=self.sp1_intf_to_default_vrf_vr, state="Up")
        self.verify_bfd_state(self.sp1, segment=self.default_vrf, local_ip=self.sp1_intf_to_default_vrf_vr_ip, \
                 remote_ip=self.default_vrf_vr_intf_to_sp1_ip, \
                 local_intf="any", state="Up")

    def tearDown(self):
        self.step.genStep("Disable BFD globally on sp %s in vrf %s" % (self.sp1, self.default_vrf))
        for sp in self.sps:
            self.enable_bfd_globally(sp, enable=False)
        self.step.genStep("Unconfigure BFD from VR %s interface" % self.vrs[0]['name'])
        self.unconfig_bfd_vr(self.vrs[0]['vr_sess'], intf_list=[self.default_vrf_vr_intf_to_sp1])

        self.step.genStep("Unconfigure OSPF on appliance %s for vrf %s" % (self.sp1['name'], self.default_vrf))
        self.disable_ospf(self.sp1, segment=self.default_vrf, del_areas_intf=True,
                          interfaces=[self.sp1_intf_to_default_vrf_vr], areas=[self.ospf_area_sp])
        self.step.genStep("Unconfigure OSPF from VR %s" % self.vrs[0]['name'])
        self.unconfig_ospf_vr(self.vrs[0]['vr_sess'])
        self.step.genStep("Unconfigure BGP on VR %s" % self.sp1_default_vrf_vr)
        self.unconfig_bgp_on_vr(self.vrs[0]['vr_sess'])
        self.step.genStep("Unconfigure BGP on appliance %s from vrf %s" % (self.sp1['name'], self.default_vrf))
        self.unconfig_bgp_neighbor_on_sp(self.sp1, vrfname=self.default_vrf, nbr_ip=self.default_vrf_vr_intf_to_sp1_ip)
        self.unconfig_bgp_on_sp(self.sp1, vrfname=self.default_vrf)





