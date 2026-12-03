import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.BGP_EVPN,
    pytest.mark.test_05_verify_bgp_evpn_config_on_multi_segments,
    pytest.mark.test_multi,
    pytest.mark.test_mini
]
class Test05VerifyBGPEVPNConfigOnMultiSegments(SystemVxoaBGPEVPN,TestCase):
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
    1. Verify appliance learns and install  in appropriate segments & doesn't advertises them to local routing peers as well as sd-wan fabric
    2. Verify appliance distribute routes from all VRFs to evpn-bgp peer configured

    author: <redacted>
    """

    def test_05_verify_bgp_evpn_config_on_multi_segments(self):
        self.init()
        self.step.genStep("Configuration on SP")
        self.sps_loopback_ip = self.get_loopback_ip(self.sps)
        for i in range(3):
            # Get segment and zone IDs
            [vrfId_0, zoneId] = self.get_seg_zone_id(self.__dict__[f"sw{i}_vrf"][0], self.zone_name)
            [vrfId_1, zoneId] = self.get_seg_zone_id(self.__dict__[f"sw{i}_vrf"][1], self.zone_name)

            # Get loopback IP
            sps_loopback_ip = self.get_loopback_ip(self.sps)

            # Determine the role based on the index
            role = self.roles[1] if i == 0 else self.roles[2]

            # Call the modular function for each configuration
            self.configure_evpn_on_sp_and_switch(
                vrf=vrfId_1,
                zone_id=zoneId,
                loopback_ip=sps_loopback_ip[i],
                sp=self.sps[i],
                vni=self.__dict__[f'vni_{i}'][1],
                seg_name=self.__dict__[f'sw{i}_vrf'][1],
                sp_asn=self.sp_asn[i],
                sw_asn=self.sw_asn[i],
                rd_import=self.__dict__[f'rd_{i}'][1][1],
                rd_export=self.__dict__[f'rd_{i}'][1][0],
                rtr_id=self.sps[i]["mgmt_addr"],
                session=self.sw_sessions[i],
                vlan_id=self.__dict__[f'sw{i}_vlan'][1],
                vlan_intf_ip=self.tb_params[f"SW-CX-{chr(66 + i)}-{self.__dict__[f'sw{i}_vlan_intf'][1]}"],
                vlan_intf=self.__dict__[f'sw{i}_vlan_intf'][1],
                src_ip=self.sws_loopback_ip[i],
                role=role,
                vlan=self.__dict__[f'sw{i}_vlan'][1]
            )

            # Step 2: Verify BGP Status
            self.step.genStep(f"Verify BGP status for SP {i} and Switch {i}")
            self.verify_BGP_State_On_SP(sp=self.sps[i], peerIP=self.sws_loopback_ip[i])
            self.verify_BGP_State_On_Switch(session=self.sw_sessions[i], peerIP=self.sps_loopback_ip[i])
            time.sleep(20)  # Wait for BGP to stabilize

            # Step 3: Verify BGP EVPN Learned Routes
            self.step.genStep(f"Verify BGP EVPN learned Routes for SP {i} and Switch {i}")
            self.verify_EVPN_Routes_learned_On_SP(
                sp=self.sps[i],
                vrfId=vrfId_0,
                expected_subnet=self.__dict__[f'sw{i}_expected_subnet'][0],
                learned_from=self.sws_loopback_ip[i],
                expected_vni=self.__dict__[f'vni_{i}'][0]
            )
            self.verify_EVPN_Routes_learned_On_SP(
                sp=self.sps[i],
                vrfId=vrfId_1,
                expected_subnet=self.__dict__[f'sw{i}_expected_subnet'][1],
                learned_from=self.sws_loopback_ip[i],
                expected_vni=self.__dict__[f'vni_{i}'][1]
            )

            # Step 4: Verify BGP EVPN RT Tables
            self.step.genStep(f"Verify BGP EVPN RT Tables for SP {i} and Switch {i}")
            self.verify_BGP_EVPN_RT_Table(
                session=self.spsessions[i],
                vrfId=vrfId_0,
                vrf=self.__dict__[f'sw{i}_vrf'][0],
                status="Up"
            )
            self.verify_BGP_EVPN_RT_Table(
                session=self.spsessions[i],
                vrfId=vrfId_1,
                vrf=self.__dict__[f'sw{i}_vrf'][1],
                status="Up"
            )


    def configure_evpn_on_multisegments(self):
        self.step.genStep("configuring EVPN on multi segments on SP and Switch")
        [self.vrfId_0, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)
        [self.vrfId_1, self.zoneId] = self.get_seg_zone_id(self.sw0_vrf[1], self.zone_name)
        self.sps_loopback_ip = self.get_loopback_ip(self.sps)

        self.step.genStep("Add segment %s to VxLAN On SP and enable BGP on it" % self.sw0_vrf[1])
        self.config_Vxlan_On_SP(sp=self.sps[0], vni=self.vni_0[1], seg_name=self.sw0_vrf[1])
        self.step.genStep("Enable BGP on vrf %s" % self.sw0_vrf[1])
        self.config_BGP_On_VRF_SP(sp=self.sps[0], vrf_id=self.vrfId_1, asn=self.sp_asn[0], rt_import=self.rd_0[1][1],
                                  rt_export=self.rd_0[1][0], rtr_id=self.sps[0]["mgmt_addr"])

        self.step.genStep("Configuration on sw")

        self.config_Vrf_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[1], rd_import=self.rd_0[1][0],
                                  rd_export=self.rd_0[1][1])
        self.config_Evpn_On_Switch(session=self.sw_sessions[0], vlan_id=self.sw0_vlan[1], vrf=self.sw0_vrf[1],
                                   vlan_intf_ip=self.tb_params["SW-CX-B-%s" % self.sw0_vlan_intf[1]],
                                   vlan_intf=self.sw0_vlan_intf[1])
        self.config_VxLAN_on_Switch(session=self.sw_sessions[0], vni=self.vni_0[1], vrf=self.sw0_vrf[1],
                                    src_ip=self.sws_loopback_ip[0])
        self.config_BGP_EVPN_VRF_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[1], as_no=self.sw_asn[0])

        self.config_PortAcess_On_Switch_Intf(session=self.sw_sessions[0], client_intf=self.sw0_vlan_intf[1],
                                             role=self.roles[1], vlanId=self.sw0_vlan[1])

        self.step.genStep("configuring EVPN on multi segments on SP and Switch")
        [self.vrfId_0, self.zoneId] = self.get_seg_zone_id(self.sw1_vrf[0], self.zone_name)
        [self.vrfId_1, self.zoneId] = self.get_seg_zone_id(self.sw1_vrf[1], self.zone_name)
        self.sps_loopback_ip = self.get_loopback_ip(self.sps)

        self.step.genStep("Add segment %s to VxLAN On SP and enable BGP on it" % self.sw0_vrf[1])
        self.config_Vxlan_On_SP(sp=self.sps[1], vni=self.vni_1[1], seg_name=self.sw1_vrf[1])
        self.step.genStep("Enable BGP on vrf %s" % self.sw1_vrf[1])
        self.config_BGP_On_VRF_SP(sp=self.sps[1], vrf_id=self.vrfId_1, asn=self.sp_asn[1], rt_import=self.rd_1[1][1],
                                  rt_export=self.rd_1[1][0], rtr_id=self.sps[1]["mgmt_addr"])

        self.step.genStep("Configuration on sw")

        self.config_Vrf_On_Switch(session=self.sw_sessions[1], vrf=self.sw1_vrf[1], rd_import=self.rd_1[1][0],
                                  rd_export=self.rd_1[1][1])
        self.config_Evpn_On_Switch(session=self.sw_sessions[1], vlan_id=self.sw1_vlan[1], vrf=self.sw1_vrf[1],
                                   vlan_intf_ip=self.tb_params["SW-CX-C-%s" % self.sw1_vlan_intf[1]],
                                   vlan_intf=self.sw1_vlan_intf[1])
        self.config_VxLAN_on_Switch(session=self.sw_sessions[1], vni=self.vni_1[1], vrf=self.sw1_vrf[1],
                                    src_ip=self.sws_loopback_ip[1])
        self.config_BGP_EVPN_VRF_On_Switch(session=self.sw_sessions[1], vrf=self.sw1_vrf[1], as_no=self.sw_asn[1])

        self.config_PortAcess_On_Switch_Intf(session=self.sw_sessions[1], client_intf=self.sw1_vlan_intf[1],
                                             role=self.roles[2], vlanId=self.sw1_vlan[1])

        self.step.genStep("configuring EVPN on multi segments on SP and Switch")
        [self.vrfId_0, self.zoneId] = self.get_seg_zone_id(self.sw2_vrf[0], self.zone_name)
        [self.vrfId_1, self.zoneId] = self.get_seg_zone_id(self.sw2_vrf[1], self.zone_name)
        self.sps_loopback_ip = self.get_loopback_ip(self.sps)

        self.step.genStep("Add segment %s to VxLAN On SP and enable BGP on it" % self.sw2_vrf[1])
        self.config_Vxlan_On_SP(sp=self.sps[2], vni=self.vni_2[1], seg_name=self.sw2_vrf[1])
        self.step.genStep("Enable BGP on vrf %s" % self.sw2_vrf[1])
        self.config_BGP_On_VRF_SP(sp=self.sps[2], vrf_id=self.vrfId_1, asn=self.sp_asn[2], rt_import=self.rd_2[1][1],
                                  rt_export=self.rd_2[1][0], rtr_id=self.sps[2]["mgmt_addr"])

        self.step.genStep("Configuration on sw")

        self.config_Vrf_On_Switch(session=self.sw_sessions[2], vrf=self.sw2_vrf[1], rd_import=self.rd_2[1][0],
                                  rd_export=self.rd_2[1][1])
        self.config_Evpn_On_Switch(session=self.sw_sessions[2], vlan_id=self.sw2_vlan[1], vrf=self.sw2_vrf[1],
                                   vlan_intf_ip=self.tb_params["SW-CX-D-%s" % self.sw2_vlan_intf[1]],
                                   vlan_intf=self.sw2_vlan_intf[1])
        self.config_VxLAN_on_Switch(session=self.sw_sessions[2], vni=self.vni_2[1], vrf=self.sw2_vrf[1],
                                    src_ip=self.sws_loopback_ip[2])
        self.config_BGP_EVPN_VRF_On_Switch(session=self.sw_sessions[2], vrf=self.sw2_vrf[1], as_no=self.sw_asn[2])

        self.config_PortAcess_On_Switch_Intf(session=self.sw_sessions[2], client_intf=self.sw2_vlan_intf[1],
                                             role=self.roles[1], vlanId=self.sw2_vlan[1])

    def tearDown(self):
        self.step.genStep("unconfig BGP")
        self.clearAllVRInfo(self.sws)
        #unconfig_bgp = ["enable", "config term", "bgp delete segment 0", "bgp delete segment %s" % self.vrfId, "exit"]
       # for cmd in unconfig_bgp:
         #   self.spsessions[0].execute(cmd)
        #unconfig_inf = ["config term", "interface %s" % self.sw0_vlan_intf, "no vlan access %s" % self.sw0_vlan,
       #                 "ip address %s/24" % self.tb_params["SW-CX-B-%s" % self.sw0_vlan_intf]]
       # for cmd in unconfig_inf:
       #     self.sw_sessions[0].execute(cmd)
