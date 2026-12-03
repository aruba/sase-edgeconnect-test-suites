import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_bfd,
    pytest.mark.test_disable_bfd_on_sp_and_then_on_peer_and_check_ospf_behavior
]
class TestDisableBfdOnSpAndThenOnPeerAndCheckOspfBehavior(SystemVxoaVrfBfdTemp, TestCase):
    """
    Verify disabling BFD locally on SP first and then on Peer VR and monitor OSPF behavior.
    VXOA-XXXXX  
    author: lab_user
    """

    def init(self):
        self.rtr_id_sp = self.sp1_lo0_ip
        self.rtr_id_vr = self.vr_lbk_ips[0][0]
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

    def test_disable_bfd_on_sp_and_then_on_peer_and_check_ospf_behavior(self):
        for sp in self.sps:
            self.enable_bfd_globally(sp)

        self.step.genStep("Configure OSPF on appliance %s" % self.sp1['name'])
        self.enable_ospf_sp(self.sp1, segment=self.default_vrf, rtr_id=self.rtr_id_sp, redist_map=self.default_ospf_rtmap)
        self.add_ospf_area_sp(self.sp1, segment=self.default_vrf, area=self.ospf_area_sp)
        self.config_ospf_intfs_sp(self.sp1, self.sp1_intf_to_default_vrf_vr, segment=self.default_vrf)

        self.step.genStep("Configure OSPF on VR %s" % self.sp1_default_vrf_vr)
        self.config_ospf_vr(self.vrs[0]['vr_sess'], config=self.vr_ospf_config)
        
        self.config_bfd_vr(self.vrs[0]['vr_sess'], intf_list=[self.default_vrf_vr_intf_to_sp1], ospf_pr=self.ospf_pr_id)

        time.sleep(30)
        self.step.genStep("Verify ospf neighbor state")
        assert_true(self.isOspfNeighborsStateFull(self.sp1, segment=self.default_vrf, neighbors=[self.rtr_id_vr]))
 
        self.step.genStep("Verify bfd state")
        self.verify_bfd_state(self.sp1, segment=self.default_vrf, local_ip=self.sp1_intf_to_default_vrf_vr_ip, \
                 remote_ip=self.default_vrf_vr_intf_to_sp1_ip, \
                 local_intf=self.sp1_intf_to_default_vrf_vr, state="Up")

        self.step.genStep("Wait for 200 more seconds so that uptime increases and helps later in comparison")
        time.sleep(200)
        ospf_nbr_uptime1 = self.get_ospf_neighbor_info(self.sp1, segment=self.default_vrf, neighbor=self.rtr_id_vr)['up_time']
        logging.info("OSPF neighbor uptime before disabling bfd: %s" % ospf_nbr_uptime1)
        self.step.genStep("Disable BFD on interface %s on appliance %s" % (self.sp1_intf_to_default_vrf_vr, self.sp1['name']))
        self.enable_bfd_on_intf(self.sp1, self.sp1_intf_to_default_vrf_vr, segment=self.default_vrf, enable=False)
        self.step.genStep("Disable BFD on interface %s on vr %s" % (self.default_vrf_vr_intf_to_sp1, self.sp1_default_vrf_vr))
        self.unconfig_bfd_vr(self.vrs[0]['vr_sess'], intf_list=[self.default_vrf_vr_intf_to_sp1])

        time.sleep(30)
        self.step.genStep("Verify that ospf neighbor state is up for next 100 seconds")
        start_time = time.time()
        while ((time.time() - start_time) < 100):
            ospf_nbr_state = self.isOspfNeighborsStateFull(self.sp1, segment=self.default_vrf, neighbors=[self.rtr_id_vr])
            assert_true(ospf_nbr_state, "OSPF neighbor didn't return to Full state after disabling bfd on SP and then on peer VR")
            time.sleep(10)
        #ospf_nbr_uptime2 = self.get_ospf_neighbor_info(self.sp1, segment=self.default_vrf, neighbor=self.rtr_id_vr)['up_time']
        #logging.info("OSPF neighbor uptime after disabling bfd: %s" % ospf_nbr_uptime2)
        #assert_true(ospf_nbr_uptime2 < ospf_nbr_uptime1, "OSPF Neighbor has not flapped after disabling bfd on SP itself")

        self.step.genStep("Verify that there is no bfd session or bfd session is down")
        self.verify_bfd_state(self.sp1, segment=self.default_vrf, local_ip=self.sp1_intf_to_default_vrf_vr_ip, \
                              remote_ip=self.default_vrf_vr_intf_to_sp1_ip, \
                              local_intf=self.sp1_intf_to_default_vrf_vr, state="Down")

    def tearDown(self):
        for sp in self.sps:
            self.enable_bfd_globally(sp, enable=False)
