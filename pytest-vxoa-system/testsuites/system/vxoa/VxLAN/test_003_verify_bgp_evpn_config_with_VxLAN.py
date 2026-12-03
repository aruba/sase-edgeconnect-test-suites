import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.BGP_EVPN,
    pytest.mark.test_03_verify_bgp_evpn_config_with_VxLAN,
    pytest.mark.test_multi,
    pytest.mark.test_mini
]
class Test03VerifyBGPEVPNConfigWithVxLAN(SystemVxoaBGPEVPN,TestCase):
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
    1. Verify VxLAN tunnel is up and EVPN is up
    author: <redacted>
    """

    def test_03_verify_bgp_evpn_config_with_VxLAN(self):
        self.init()
        self.step.genStep("Configuration on SP")

        [self.vrfId, self.zoneId] = self.get_seg_zone_id(self.sw2_vrf[0], self.zone_name)

        self.sps_loopback_ip = self.get_loopback_ip(self.sps)
        self.config_Vxlan_On_SP(sp=self.sps[2],vni=self.vni_2[0],seg_name=self.sw2_vrf[0])

        self.config_BGP_on_SP(sp=self.sps[2],asn=self.sp_asn[2],remote_asn=self.sw_asn[2],neighIP=self.sws_loopback_ip[2],rtr_id=self.sps[2]["mgmt_addr"])
        self.config_BGP_On_VRF_SP(sp=self.sps[2],vrf_id=self.vrfId,asn=self.sp_asn[2],rt_import=self.rd_2[0][1],rt_export=self.rd_2[0][0],rtr_id=self.sps[2]["mgmt_addr"])
        self.add_static_route_SP(self.sps[2],intf="lan0",network=self.sws_loopback_ip[2],nexthopIP=self.tb_params[f"SW-CX-D-{self.sw_vxlan_intf[2]}"],comment="route to reach loopback intf on switch")
        self.step.genStep("Configuration on sw")
        self.config_Vrf_On_Switch(session=self.sw_sessions[2], vrf=self.sw2_vrf[0], rd_import=self.rd_2[0][0],rd_export= self.rd_2[0][1])
        self.create_Loopback_On_Switch(session=self.sw_sessions[2],loopback_ip=self.sws_loopback_ip[2],vmac=self.sw2_vmac)
        self.config_Evpn_On_Switch(session=self.sw_sessions[2], vlan_id=self.sw2_vlan[0],vrf=self.sw2_vrf[0], vlan_intf_ip=self.tb_params["SW-CX-D-%s"%self.sw2_vlan_intf[0]], vlan_intf=self.sw2_vlan_intf[0])
        self.config_VxLAN_on_Switch(session=self.sw_sessions[2], vni= self.vni_2[0],vrf=self.sw2_vrf[0], src_ip=self.sws_loopback_ip[2])
        self.config_BGP_EVPN_on_Switch(session=self.sw_sessions[2], as_no=self.sw_asn[2], neigh_ip=self.sps_loopback_ip[2], remote_as=self.sp_asn[2])
        self.config_BGP_EVPN_VRF_On_Switch(session=self.sw_sessions[2], vrf=self.sw2_vrf[0], as_no=self.sw_asn[2])
        self.config_Static_Routes_On_Switch(session=self.sw_sessions[2],host_nw=f'{self.sps_loopback_ip[2]}/32', nexthop_ip=self.tb_params["ECVD-LAN0"])
        self.config_ClearPass_On_Switch(session=self.sw_sessions[2],serverIP=self.serverIP)
        self.config_PortAcess_On_Switch_Intf(session=self.sw_sessions[2],client_intf=self.sw2_vlan_intf[0],role=self.roles[0],vlanId=self.sw2_vlan[0])
        time.sleep(30)
        self.step.genStep("Verfiy BGP status")
        self.verify_BGP_State_On_SP(sp=self.sps[2],peerIP=self.sws_loopback_ip[2])
        self.verify_BGP_State_On_Switch(session=self.sw_sessions[2],peerIP=self.sps_loopback_ip[2])

        self.step.genStep("Verify VxLAN tunnel status")
        if self.beyond_9500:
            self.verifyVxLANStatus(sp=self.sps[2])

        self.step.genStep("Verify BGP EVPN learned Routes")
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[2],vrfId=self.vrfId,expected_subnet=self.sw2_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[2],expected_vni=self.vni_2[0])
        self.verify_BGP_EVPN_RT_Table(session=self.spsessions[0],vrfId=self.vrfId, vrf=self.sw2_vrf[0],status="Up")



    def tearDown(self):
        self.step.genStep("unconfig BGP")
        self.clearAllVRInfo(self.sws)
