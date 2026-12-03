import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.BGP_EVPN,
    pytest.mark.test_22_verify_bgp_evpn_with_two_peers_with_diff_asn,
    pytest.mark.test_multi,
    pytest.mark.test_mini
]
class Test22VerifyBGPEVPNWithTwoPeersWithDiffASN(SystemVxoaBGPEVPN,TestCase):
    """
    configure evpn-bgp peer (vni, route-targets); ensure the evpn peer comes up fine & no errors in the log.
    VXOA-XXXX	Testcase to configure bgp evpn
    steps:
    1. Configure loopback orchestration and loopback intefaces with respective subnets
    2. Configure VxLAN on GMS
    3. Configure BGP and EVPN on SP
    4. Configure route to reach loopback intf of CX switch
    5. Configure VxLAN on switch
    6. Configure BGP EVPN on switch
    7. Configure static route to reach loopback intf of sp on switch

    Testcases covered:
    1. Configure two evpn-bgp peer (lan0 & lan1) with different ASN;
    verify routes being learned & redistribute appropriately to both peers and advertised to other local routing peers & fabric

    Topology:
    TGAB2-----------CXAB==============ECVB==================ECVC========CXC----------TGC1
                    (ASN 401)          ||
                                       ||
                                       ||
                    (ASN 101)         CXB--------TGB1
    EVPN is bought up on vrf EMP on CXB and vrf Eng on CXAB as peer with different ASN
    Verify routes are learnt and distribued over Fabric

    author: <redacted>
    """

    def test_22_verify_bgp_evpn_with_two_peers_with_diff_asn(self):
        self.init()

        # Define lists or dictionaries for the variables that change in each iteration
        vrf_list = [self.sw0_vrf, self.sw3_vrf]
        vni_list = [self.vni_0, self.vni_3]
        rd_list = [self.rd_0, self.rd_3]
        sw_sessions_list = [self.sw_sessions[0], self.sw_sessions[3]]
        sws_loopback_ip_list = [self.sws_loopback_ip[0], self.sws_loopback_ip[3]]
        sw_asn_list = [self.sw_asn[0], self.sw_asn[3]]
        sw_vlan_list = [self.sw0_vlan, self.sw3_vlan]
        sw_vlan_intf_list = [self.sw0_vlan_intf, self.sw3_vlan_intf]
        sw_vlan_intf_ip_list = [self.sw0_vlan_intf_ip, self.sw3_vlan_intf_ip]
        sw_vmac_list = [self.sw0_vmac, self.sw3_vmac]
        sw_expected_subnet_list = [self.sw0_expected_subnet, self.sw3_expected_subnet]
        self.metric= "150"

        # Loop through the configuration steps
        for i in range(2):
            # Get the segment and zone ID
            [self.vrfId, self.zoneId] = self.get_seg_zone_id(vrf_list[i][0], self.zone_name)

            # Configure SP
            self.sps_loopback_ip = self.get_loopback_ip(self.sps)
            self.config_Vxlan_On_SP(sp=self.sps[0], vni=vni_list[i][0], seg_name=vrf_list[i][0])

            self.config_BGP_on_SP(sp=self.sps[0], asn=self.sp_asn[0], remote_asn=sw_asn_list[i],
                                  neighIP=sws_loopback_ip_list[i], rtr_id=self.sps[0]["mgmt_addr"])
            self.config_BGP_On_VRF_SP(sp=self.sps[0], vrf_id=self.vrfId, asn=self.sp_asn[0],
                                      rt_import=rd_list[i][0][1], rt_export=rd_list[i][0][0],
                                      rtr_id=self.sps[0]["mgmt_addr"])
            self.add_static_route_SP(self.sps[0], intf=f"lan{i}", network=sws_loopback_ip_list[i],
                                     nexthopIP=self.tb_params[f"SW-CX-{['B', 'AB'][i]}-{self.sw_vxlan_intf[0]}"],
                                     comment="route to reach loopback intf on switch")

            # Configure the switch
            self.step.genStep("Configuration on switch")
            self.config_Vrf_On_Switch(session=sw_sessions_list[i], vrf=vrf_list[i][0],
                                      rd_import=rd_list[i][0][0], rd_export=rd_list[i][0][1])
            self.create_Loopback_On_Switch(session=sw_sessions_list[i], loopback_ip=sws_loopback_ip_list[i],
                                           vmac=sw_vmac_list[i])
            self.config_Evpn_On_Switch(session=sw_sessions_list[i], vlan_id=sw_vlan_list[i][0],
                                       vrf=vrf_list[i][0], vlan_intf_ip=sw_vlan_intf_ip_list[i][0],
                                       vlan_intf=sw_vlan_intf_list[i][0])
            self.config_VxLAN_on_Switch(session=sw_sessions_list[i], vni=vni_list[i][0],
                                        vrf=vrf_list[i][0], src_ip=sws_loopback_ip_list[i])
            self.config_BGP_EVPN_on_Switch(session=sw_sessions_list[i], as_no=sw_asn_list[i],
                                           neigh_ip=self.sps_loopback_ip[0], remote_as=self.sp_asn[0])
            self.config_BGP_EVPN_VRF_On_Switch(session=sw_sessions_list[i], vrf=vrf_list[i][0], as_no=sw_asn_list[i])
            self.config_Static_Routes_On_Switch(session=sw_sessions_list[i], host_nw=f'{self.sps_loopback_ip[0]}/32',
                                                nexthop_ip=self.tb_params[f"ECVB-LAN{i}"])

            # Verify BGP status and EVPN learned routes
            self.step.genStep("Verify BGP status")
            self.verify_BGP_State_On_SP(sp=self.sps[0], peerIP=sws_loopback_ip_list[i])
            self.verify_BGP_State_On_Switch(session=sw_sessions_list[i], peerIP=self.sps_loopback_ip[0])
            time.sleep(30)

            self.step.genStep("Verify BGP EVPN learned Routes")
            self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                                  expected_subnet=sw_expected_subnet_list[i][0],
                                                  learned_from=sws_loopback_ip_list[i], expected_vni=vni_list[i][0])
            self.verify_BGP_EVPN_RT_Table(session=self.spsessions[0], vrfId=self.vrfId,
                                          vrf=vrf_list[i][0], status="Up")
        self.step.genStep("Configure RoutMap")
        for sp in self.sps:
            self.update_rtmap_subsh(sp=sp)

        self.step.genStep("Verify Routes are learnt across the fabric")
        [self.vrfId_0, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)
        [self.vrfId_3, self.zoneId] = self.get_seg_zone_id(self.sw3_vrf[0], self.zone_name)

        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[1], vrfId=self.vrfId_0,
                                                                 expected_subnet=self.tb_params['TGB1-ETH1'],
                                                                 learned_from=self.tb_params["ECVB-WAN1"])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId_0,
                                                                 expected_subnet=self.tb_params['TGB1-ETH1'],
                                                                 learned_from=self.tb_params["ECVB-WAN1"])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[1], vrfId=self.vrfId_3,
                                                                 expected_subnet=self.tb_params['TGAB2-ETH1'],
                                                                 learned_from=self.tb_params["ECVB-WAN1"])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=self.vrfId_3,
                                                                 expected_subnet=self.tb_params['TGAB2-ETH1'],
                                                                 learned_from=self.tb_params["ECVB-WAN1"])


    def tearDown(self):
        self.init()
        self.step.genStep("Unconfig")
        self.clearAllVRInfo(self.sws)

