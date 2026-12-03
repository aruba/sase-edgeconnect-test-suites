import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.BGP_EVPN,
    pytest.mark.test_02_verify_bgp_evpn_config_with_port_access,
    pytest.mark.test_multi,
    pytest.mark.test_mini
]
class Test02VerifyBGPEVPNConfigWithPortAccess(SystemVxoaBGPEVPN, TestCase):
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
    Testcases Covered:
    1. Configure Port-access and verify the port is authenticated

    author: <redacted>
    """

    def test_02_verify_bgp_evpn_config_with_port_access(self):
        self.init()
        self.step.genStep("Configuration on SP")

        [self.vrfId, self.zoneId] = self.get_seg_zone_id(self.sw1_vrf[0], self.zone_name)

        self.sps_loopback_ip = self.get_loopback_ip(self.sps)
        self.config_Vxlan_On_SP(sp=self.sps[1], vni=self.vni_1[0], seg_name=self.sw1_vrf[0])

        self.config_BGP_on_SP(sp=self.sps[1], asn=self.sp_asn[1], remote_asn=self.sw_asn[1],
                              neighIP=self.sws_loopback_ip[1], rtr_id=self.sps[1]["mgmt_addr"])
        self.config_BGP_On_VRF_SP(sp=self.sps[1], vrf_id=self.vrfId, asn=self.sp_asn[1], rt_import=self.rd_1[0][1],
                                  rt_export=self.rd_1[0][0], rtr_id=self.sps[1]["mgmt_addr"])
        self.add_static_route_SP(self.sps[1], intf="lan0", network=self.sws_loopback_ip[1],
                                 nexthopIP=self.tb_params[f"SW-CX-C-{self.sw_vxlan_intf[1]}"],
                                 comment="route to reach loopback intf on switch")
        self.step.genStep("Configuration on sw")
        self.config_Vrf_On_Switch(session=self.sw_sessions[1], vrf=self.sw1_vrf[0], rd_import=self.rd_1[0][0],
                                  rd_export=self.rd_1[0][1])
        self.create_Loopback_On_Switch(session=self.sw_sessions[1], loopback_ip=self.sws_loopback_ip[1],
                                       vmac=self.sw1_vmac)
        self.config_Evpn_On_Switch(session=self.sw_sessions[1], vlan_id=self.sw1_vlan[0], vrf=self.sw1_vrf[0],
                                   vlan_intf_ip=self.sw1_vlan_intf_ip[0],
                                   vlan_intf=self.sw1_vlan_intf[0])
        self.config_VxLAN_on_Switch(session=self.sw_sessions[1], vni=self.vni_1[0], vrf=self.sw1_vrf[0],
                                    src_ip=self.sws_loopback_ip[1])
        self.config_BGP_EVPN_on_Switch(session=self.sw_sessions[1], as_no=self.sw_asn[1],
                                       neigh_ip=self.sps_loopback_ip[1], remote_as=self.sp_asn[1])
        self.config_BGP_EVPN_VRF_On_Switch(session=self.sw_sessions[1], vrf=self.sw1_vrf[0], as_no=self.sw_asn[1])
        self.config_Static_Routes_On_Switch(session=self.sw_sessions[1], host_nw=f'{self.sps_loopback_ip[1]}/32',
                                            nexthop_ip=self.tb_params["ECVC-LAN0"])
        self.config_ClearPass_On_Switch(session=self.sw_sessions[1], serverIP=self.serverIP)
        self.config_PortAcess_On_Switch_Intf(session=self.sw_sessions[1], client_intf=self.sw1_vlan_intf[0], role=self.roles[1],vlanId=self.sw1_vlan[0])
        self.step.genStep("Verfiy BGP status")
        self.verify_BGP_State_On_SP(sp=self.sps[1], peerIP=self.sws_loopback_ip[1])
        self.verify_BGP_State_On_Switch(session=self.sw_sessions[1], peerIP=self.sps_loopback_ip[1])
        time.sleep(30)
        self.step.genStep("Verify that client port is authenticated and respective role is assigned")
        response=self.verify_PortAccess_Clients(session=self.sw_sessions[1], client_intf=self.sw1_vlan_intf[0],expected_role=self.roles[1])
        assert_true(response)
        self.step.genStep("Verify BGP EVPN learned Routes")
        self.verify_EVPN_Routes_learned_On_SP(sp=self.sps[1], vrfId=self.vrfId,
                                              expected_subnet=self.sw1_expected_subnet[0],
                                              learned_from=self.sws_loopback_ip[1], expected_vni=self.vni_1[0])
        self.verify_BGP_EVPN_RT_Table(session=self.spsessions[1], vrfId=self.vrfId, vrf=self.sw1_vrf[0], status="Up")

    def tearDown(self):
        self.step.genStep("unconfig BGP")
        self.clearAllVRInfo(self.sws)