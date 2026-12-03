import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VxLAN,
    pytest.mark.test_910_verify_changing_fallback_role_at_src_and_dst_with_traffic,
    pytest.mark.test_mini
]
class Test910VerifyFallbackRoleAtSourceAndDstWithTraffic(SystemVxoaBGPEVPN,TestCase):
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
    1. Verify that fallback role is applied if gpid does not match the gpid/role config at the source EC.
    2. Verify that fallback role is applied if gpid does not match the gpid/role config at the destination EC.
    3. Verify changing fallback role at the src EC with traffic.
    4. Verify changing fallback role at the dst EC with traffic.
    5. Verify VXLAN to VXLAN role transport over SDWAN.
    6. Verify role transition with flow reclassification.

    author: <redacted>

    Traffic is sent between TGB1 and TGD1
    TGB1(Employee)------CxB======ECVB===================ECVD======CxD-------(Finance)TGD1
                    GPID 101--->>>                    <<<---GPID 3010
                GPID 101 is mapped to Employee
                GPID 3010 is mapped to Finance
    Note: Only GPID information is added in VxLAN header so role mapping may differ in GMS, once the packet is reached
    the appliance based on the GPID, role is mapped and respective fabric ID is used in SDWAN tunnel, at endpoint
    reverse mapping is done.
    Ex: CX switch authenticated TGB1 and role Employee is assigned from clearpass based on mac-auth, In CX Switch role Employee is
    mapped to GPID 101 which is added in VxLAN header, when the packet reaches ECVB, the GPID 101 is mapped to role Employee and
    it's Fabric ID will be internally mapped say 35, this fabric Id is sent over SDWAN tunnel, at ECVD role information is 35 from source,
    First packet is leaked to get the role mapping of destination, once we get the response,
    Example TGD1 is authenticated with role Finance, respective GPID mapping in CxD is 3010, in GMS for GPID or role Finance is 78,
    For SDWAN tunnel we use Fabric ID and tunnel endpoint we use GPID that can be identified by CX switch
    """

    def test_910_verify_changing_fallback_role_at_src_and_dst_with_traffic(self):
        src_tg=self.tgs[0]['tgsess']
        dst_tg=self.tgs[4]['tgsess']
        self.init()
        self.step.genStep("Configuration on SP")
        self.configRolesOnSP(clearRoles=True)
        self.configRolesOnSP(createRoles=True)

        self.sps_loopback_ip = self.get_loopback_ip(self.sps)
        self.step.genStep("Configuration on SP")

        self.configure_sp_and_switch(0, 0, self.sw0_vrf[0], self.vni_0[0], self.sp_asn[0], self.sw_asn[0],
                                     self.sws_loopback_ip[0], self.sw0_vmac, self.sw0_vlan[0], self.sw0_vlan_intf_ip[0],
                                     self.sw0_vlan_intf[0], self.sw0_expected_subnet[0], self.vni_0[0])
        self.configure_sp_and_switch(2, 2, self.sw2_vrf[0], self.vni_2[0], self.sp_asn[2], self.sw_asn[2],
                                     self.sws_loopback_ip[2], self.sw2_vmac, self.sw2_vlan[0],
                                     self.tb_params[f"SW-CX-D-{self.sw2_vlan_intf[0]}"], self.sw2_vlan_intf[0],
                                     self.sw2_expected_subnet[0], self.vni_2[0])

        # Configuring RoutMap for all SPs
        self.step.genStep("Configure RoutMap")
        for sp in self.sps:
            self.update_rtmap_subsh(sp=sp)
        [vrfId_0, zoneId_0] = self.get_seg_zone_id(self.sw0_vrf[0], self.zone_name)
        [vrfId_2, zoneId_2] = self.get_seg_zone_id(self.sw2_vrf[0], self.zone_name)
        # Verifying routes with subnet sharing
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[0], vrfId=vrfId_0,
                                                                 expected_subnet=self.tb_params['TGD1-ETH1'],
                                                                 learned_from=self.tb_params["ECVD-WAN0"])
        self.verify_EVPN_Routes_learned_On_SP_With_SubnetSharing(sp=self.sps[2], vrfId=vrfId_2,
                                                                 expected_subnet=self.tb_params['TGB1-ETH1'],
                                                                 learned_from=self.tb_params["ECVB-WAN0"])
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[0], vrf=self.sw0_vrf[0],
                                                expected_subnet=self.tb_params['TGD1-ETH1'],
                                                next_hop=self.sps_loopback_ip[0], origin="B/EV", dist='200')
        self.verify_VRF_Route_Learned_On_Switch(session=self.sw_sessions[2], vrf=self.sw2_vrf[0],
                                                expected_subnet=self.tb_params['TGB1-ETH1'],
                                                next_hop=self.sps_loopback_ip[2], origin="B/EV", dist='200')

        self.step.genStep(
            "Verify that fallback role is applied if gpid does not match the gpid/role config at the source EC.")
        self.update_roles_on_SP(role=self.roles[0], remove=True)
        fabric_id = self.get_Fabric_Id(role=self.roles[-2])
        self.step.genStep(f"Change Fallback Role associated with VNI from default to {self.roles[-2]} on {self.sps[0]['name']}")
        self.config_Vxlan_On_SP(sp=self.sps[0], vni=self.vni_0[0], seg_name=self.sw0_vrf[0], role=fabric_id)

        self.step.genStep("At this point we have removed the gpid to role mapping config on GMS "
                          "to see if fallback role is applied for the flows not matching GPID at source")
        self.step.genStep("Send End to End traffic between tgb1 to tgd1")
        self.sendtraffic(src_tg=src_tg,dst_tg=dst_tg,dst_ip=self.tb_params['TGD1-ETH1'],traffic_type="ICMP")
        self.verify_role_in_the_flow(sp=self.sps[0],src_ip=self.tb_params['TGB1-ETH1'],dst_ip=self.tb_params['TGD1-ETH1'],
                                     src_role=self.roles[-2], dst_role=self.roles[-1])
        self.step.genInfo("With ongoing flow change the fallback role, verify the flow is updated with new role after reclassification time")
        self.step.genStep("Verify changing fallback role at the src EC with traffic")
        fabric_id = self.get_Fabric_Id(role=self.roles[-4])
        self.step.genStep(
            f"Change Fallback Role associated with VNI from {self.roles[-2]} to {self.roles[-4]} on {self.sps[0]['name']}")
        self.config_Vxlan_On_SP(sp=self.sps[0], vni=self.vni_0[0], seg_name=self.sw0_vrf[0], role=fabric_id)
        time.sleep(5)
        self.verify_role_in_the_flow(sp=self.sps[0], src_ip=self.tb_params['TGB1-ETH1'],
                                     dst_ip=self.tb_params['TGD1-ETH1'],
                                     src_role=self.roles[-4], dst_role=self.roles[-1])

        self.aborttraffic(sess=src_tg)
        self.step.genStep("Verify that fallback role is applied if gpid does not match the gpid/role config at the destination EC.")

        self.update_roles_on_SP(role=self.roles[-1], remove=True)
        fabric_id = self.get_Fabric_Id(role=self.roles[-3])
        self.step.genStep(f"Change Fallback Role associated with VNI from default to {self.roles[-3]} on {self.sps[2]['name']}")
        self.config_Vxlan_On_SP(sp=self.sps[2], vni=self.vni_2[0], seg_name=self.sw2_vrf[0], role=fabric_id)
        self.step.genStep("At this point we have removed the gpid to role mapping config on GMS "
                          "to see if fallback role is applied for the flows not matching GPID at source")
        self.step.genStep("Send End to End traffic between tgb1 to tgd1")
        self.sendtraffic(src_tg=src_tg, dst_tg=dst_tg, dst_ip=self.tb_params['TGD1-ETH1'], traffic_type="ICMP")
        self.verify_role_in_the_flow(sp=self.sps[0], src_ip=self.tb_params['TGB1-ETH1'],
                                     dst_ip=self.tb_params['TGD1-ETH1'],
                                     src_role=self.roles[-4], dst_role=self.roles[-3])
        self.step.genStep("Verify changing fallback role at the dst EC with traffic")
        new_role="Server"
        new_gpId=1207
        self.update_roles_on_SP(role=new_role, gpId=new_gpId, add_role=True)
        time.sleep(30)
        fabric_id = self.get_Fabric_Id(role=new_role)
        self.step.genStep(
            f"Change Fallback Role associated with VNI from {self.roles[-2]} to {self.roles[0]} on {self.sps[2]['name']}")
        self.config_Vxlan_On_SP(sp=self.sps[2], vni=self.vni_2[0], seg_name=self.sw2_vrf[0], role=fabric_id)
        time.sleep(30)
        self.verify_role_in_the_flow(sp=self.sps[0], src_ip=self.tb_params['TGB1-ETH1'],
                                     dst_ip=self.tb_params['TGD1-ETH1'],
                                     src_role=self.roles[-4], dst_role=new_role)
        self.aborttraffic(sess=src_tg)




    def tearDown(self):
        self.init()
        self.step.genStep("Unconfig")
        self.clearAllVRInfo(self.sws)
        self.aborttraffic(sess=self.tgs[0]['tgsess'])
        self.update_roles_on_SP(role=self.roles[0], gpId=self.gpId[0], add_role=True)
        time.sleep(5)
        self.update_roles_on_SP(role=self.roles[-1], gpId=self.gpId[-1], add_role=True)
        self.config_Vxlan_On_SP(sp=self.sps[0], vni=self.vni_0[0], seg_name=self.sw0_vrf[0])
        self.config_Vxlan_On_SP(sp=self.sps[2], vni=self.vni_2[0], seg_name=self.sw2_vrf[0])

