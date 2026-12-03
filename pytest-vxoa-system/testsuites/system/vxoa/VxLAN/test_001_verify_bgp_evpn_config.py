import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.BGP_EVPN,
    pytest.mark.test_01_verify_bgp_evpn_config,
    pytest.mark.test_multi,
    pytest.mark.test_mini
]
class Test01VerifyBGPEVPNConfig(SystemVxoaBGPEVPN,TestCase):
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
    1. configure evpn-bgp peer (vni, route-targets); ensure the evpn peer comes up fine & no errors in the log
    2. run "show bgp evpn ip-vrf-rt" and ensure status shows UP for all RT for across all segments
    3. Enable evpn-bgp peer from CLI
    4. Ensure routes are installed with RD in local appliance, but RD are not advertised with routes over sdwan fabric
    author: <redacted>
    """

    def test_01_verify_BGP_EVPN_Config(self):
        self.init()
        self.step.genStep("Configuration on SP")

        [self.vrfId, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)

        self.sps_loopback_ip = self.get_loopback_ip(self.sps)
        self.config_Vxlan_On_SP(sp=self.sps[0], vni=self.vni_0[0], seg_name=self.sw0_vrf[0])

        self.config_BGP_on_SP(sp=self.sps[0], asn=self.sp_asn[0], remote_asn=self.sw_asn[0],
                              neighIP=self.sws_loopback_ip[0], rtr_id=self.sps[0]["mgmt_addr"])
        self.config_BGP_On_VRF_SP(sp=self.sps[0], vrf_id=self.vrfId, asn=self.sp_asn[0], rt_import=self.rd_0[0][1],
                                  rt_export=self.rd_0[0][0], rtr_id=self.sps[0]["mgmt_addr"])
        self.add_static_route_SP(self.sps[0], intf="lan0", network=self.sws_loopback_ip[0],
                                 nexthopIP=self.tb_params[f"SW-CX-B-{self.sw_vxlan_intf[0]}"],
                                 comment="route to reach loopback intf on switch")
        self.step.genStep("Configuration on sw")
        self.config_Vrf_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0], rd_import=self.rd_0[0][0],
                                  rd_export=self.rd_0[0][1])
        self.create_Loopback_On_Switch(session=self.sw_sessions[0], loopback_ip=self.sws_loopback_ip[0],
                                       vmac=self.sw0_vmac)
        self.config_Evpn_On_Switch(session=self.sw_sessions[0], vlan_id=self.sw0_vlan[0], vrf=self.sw0_vrf[0],
                                   vlan_intf_ip=self.sw0_vlan_intf_ip[0],
                                   vlan_intf=self.sw0_vlan_intf[0])
        self.config_VxLAN_on_Switch(session=self.sw_sessions[0], vni=self.vni_0[0], vrf=self.sw0_vrf[0],
                                    src_ip=self.sws_loopback_ip[0])
        self.config_BGP_EVPN_on_Switch(session=self.sw_sessions[0], as_no=self.sw_asn[0],
                                       neigh_ip=self.sps_loopback_ip[0], remote_as=self.sp_asn[0])
        self.config_BGP_EVPN_VRF_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0], as_no=self.sw_asn[0])
        self.config_Static_Routes_On_Switch(session=self.sw_sessions[0], host_nw=f'{self.sps_loopback_ip[0]}/32',
                                            nexthop_ip=self.tb_params["ECVB-LAN0"])
        self.config_ClearPass_On_Switch(session=self.sw_sessions[0], serverIP=self.serverIP)
        self.config_PortAcess_On_Switch_Intf(session=self.sw_sessions[0], client_intf=self.sw0_vlan_intf[0],role=self.roles[0],
                                             vlanId=self.sw0_vlan[0])
        self.step.genStep("Verify BGP status")
        self.verify_BGP_State_On_SP(sp=self.sps[0], peerIP=self.sws_loopback_ip[0])
        self.verify_BGP_State_On_Switch(session=self.sw_sessions[0], peerIP=self.sps_loopback_ip[0])
        time.sleep(30)
        self.step.genStep("Verify BGP EVPN learned Routes")
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[0], vrfId=self.vrfId,
                                              expected_subnet=self.sw0_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[0], expected_vni=self.vni_0[0])
        self.verify_BGP_EVPN_RT_Table(session=self.spsessions[0], vrfId=self.vrfId, vrf=self.sw0_vrf[0], status="Up")


    def tearDown(self):
        self.step.genStep("Unconfig")
        self.clearAllVRInfo(self.sws)

