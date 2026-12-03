import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_bfd,
    pytest.mark.test_01_TE_1430_verify_bfd_when_disassociated_with_bgp
]

class test01Te1430VerifyBfdWhenDisassociatedWithBgp(SystemVxoaVrfBfdTemp, TestCase):
    """
    TE-1430 BFD session is persisting (still UP) after disassociating with BGP
    VXOA-79061 | BFD session is persisting (still UP) after disassociating with BGP
    author: pavan

    Topology:
    ECVA <----- > VR1

    Steps :
    1.Bring up BGP session with BFD enabled.
    2.Monitor if BGP and BFD sessions are UP
    3.Configure static route with BGP peer as next hop IP address.
    4.The static route should also be in a UP state.
    5.Now After disassociating the BFD with BGP, the BFD will not get deleted and will still be in the UP state.
    """

    def init(self):
        self.rtr_id_sp = self.sp1_lo0_ip
        self.rtr_id_vr = self.vr_lbk_ips[0][0]
        self.ospf_area_sp = '0.0.0.0'
        self.ospf_area_vr = 0
        self.ospf_pr_id = 100
        self.sp1_asn = 100
        self.vr_asn = 100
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
        time.sleep(10)
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][1]+"/32",
                                 nhop=self.red_vrf_vr_intf_to_sp1_ip, vrf=self.red_vrf)
        time.sleep(10)
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][2]+"/32",
                                 nhop=self.blue_vrf_vr_intf_to_sp1_ip, vrf=self.blue_vrf)
        time.sleep(10)

    def test_01_TE_1430_verify_bfd_when_disassociated_with_bgp(self):
        for sp in self.sps:
            self.step.genStep("Enable BFD globally on appliance %s on segment %s" % (sp['name'], self.default_vrf)) 
            self.enable_bfd_globally(sp, segment=self.default_vrf, min_tx=300, min_rx=300, multiplier=3)
        for sp in self.sps:
            self.step.genStep("Verify that BFD got enabled globally on appliance %s on segment %s" % (sp['name'], self.default_vrf)) 
            self.verify_global_bfd_config(sp, segment=self.default_vrf, enable=True, min_tx=300, min_rx=300, multiplier=3)

        self.step.genStep("Configure bfd on VR %s" % self.vrs[1]['name'])
        self.config_bfd_vr(self.vrs[0]['vr_sess'], intf_list=[self.default_vrf_vr_intf_to_sp1], ospf_pr=self.ospf_pr_id)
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

        time.sleep(30)
        self.step.genStep("Verify bgp neighbor state before enabling bfd")
        assert_true(self.ValidateBGPStatus(self.default_vrf_vr_intf_to_sp1_ip, appliance=self.spsessions[0], vrf_name=self.default_vrf, retry=20))
        bgp_nbr_info = self.get_bgp_nbr_state(self.sp1, segment=self.default_vrf, nbr_ip=self.default_vrf_vr_intf_to_sp1_ip)
        bgp_nbr_uptime1 = bgp_nbr_info['time_established']

        self.step.genStep("Verify bfd state before clearing bgp peer on VR")
        retVal = self.verify_bfd_state(self.sp1, segment=self.default_vrf, local_ip=self.sp1_intf_to_default_vrf_vr_ip, \
                 remote_ip=self.default_vrf_vr_intf_to_sp1_ip, \
                 local_intf="any", state="Up")
        logging.info(retVal)
        bfd_session_uptime1 = retVal['sessionUpTime']
        assert_true(retVal['stateDescription'] == "Up", "bfd session is not in up state, current state is %s" % retVal['stateDescription'])

        default_vrf_bgp_nbr_config = {'n_ip': self.default_vrf_vr_intf_to_sp1_ip, 'remote_as': self.vr_asn, 'bfd_desired': False,
                                      'rtmap_inbound': self.default_bgp_rtmap_in,
                                      'rtmap_outbound': self.default_bgp_rtmap_out}
        self.config_bgp_neighbor_on_sp(self.sp1, vrfname=self.default_vrf, **default_vrf_bgp_nbr_config)

        time.sleep(30)

        self.step.genStep("Verify bfd state after disabling BFD on BGP")
        url = RestURL.BFD_STATE
        rest_data = applianceGetBySp(url, self.sp1)
        logging.info("\nTE-1430 |VXOA-79061 | BFD session is persisting (still UP) after disassociating with BGP\n\n"
                     "BFD state after disabling BFD on BGP: %s \n" % rest_data)
        assert_true(len(rest_data['bfdSessions']) == 0,
                    "BFD session is not deleted after disabling BFD on BGP CFD TE-1430 is still seen")

    def tearDown(self):
        self.step.genStep("Disable BFD globally on sp %s in vrf %s" % (self.sp1, self.default_vrf))
        for sp in self.sps:
            self.enable_bfd_globally(sp, enable=False)
        self.step.genStep("Unconfigure BFD from VR %s interface" % self.vrs[0]['name'])
        self.unconfig_bfd_vr(self.vrs[0]['vr_sess'], intf_list=[self.default_vrf_vr_intf_to_sp1])
        self.step.genStep("Unconfigure bgp on VR %s" % self.sp1_default_vrf_vr)
        self.unconfig_bgp_on_vr(self.vrs[0]['vr_sess'])
        self.step.genStep("Unconfigure BGP on appliance %s from vrf %s" % (self.sp1['name'], self.default_vrf))
        self.unconfig_bgp_neighbor_on_sp(self.sp1, vrfname=self.default_vrf, nbr_ip=self.default_vrf_vr_intf_to_sp1_ip)
        self.unconfig_bgp_on_sp(self.sp1, vrfname=self.default_vrf)

