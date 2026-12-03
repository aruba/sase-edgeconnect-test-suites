import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_ipsec_mbb_temp import SystemVxoaVrfIpsecMbbTemp

pytestmark = [
    pytest.mark.test_vrf_ipsec_make_before_break_3rd_party,
    pytest.mark.test_aa_vrf_3rd_party_ipsec_mbb_setup
]
class TestVrf3rdPartyIpsecMbbSetup(SystemVxoaVrfIpsecMbbTemp, TestCase):
    """
    VXOA-60263: Setup for vrf 3rd party IKEv1/IPsec Make Before Break test cases.
    Features: IPsec, IKEv1, IKEv2, Keyrotation, 3rd_party, Cisco_ipsec, VTI, crypto, Static_Routing, VRF
    author: Anil Rao
    """

    def test_aa_vrf_3rd_party_ipsec_mbb_setup(self):
        self.add_segments()
        self.set_label()
        self.enableSubnetSharing_vrf(self.sps)
        self.update_deployment_profile_vrf(self.sp1)
        self.update_deployment_profile_vrf(self.sp2)
        self.removeBIO()
        self.MPLS1 = self.get_label_ids(labels=[self.drive_data['all_wan_labels'][0]])
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": self.MPLS1, "backup": []},
                     'boostTraffic': True,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": [], "localBreakout": {"primary": [], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO_vrf(BIOdetail=BIOdetail)
        self.applyBIO(BIO=self.Catchall, sps=[self.sp1, self.sp2])

        self.hostname_spa = applianceGetBySp(RestURL.HOSTNAME, self.sp1)
        self.hostname_spb = applianceGetBySp(RestURL.HOSTNAME, self.sp2)
        self.label_MPLS1 = self.drive_data["all_wan_labels"][0]
        self.tunnel_alias_spa = "to_" + self.hostname_spb['hostname'] + "_" + self.label_MPLS1 + "-" + self.label_MPLS1
        self.MPLS1 = self.get_label_ids(labels=[self.drive_data['all_wan_labels'][0]])
        self.ipsec_udp_mode = self.drive_data["encryption"][1]
        self.tunnel_down(sp=self.sp1, tunnel_name=self.tunnel_alias_spa)
        self.edit_tunnel_settings(wan_labelid=self.MPLS1[0], mode=self.ipsec_udp_mode, ike_rekey_timer=360,
                                  ipsec_rekey_timer=360, pfs_enable=False, exchangeMode=self.exchangeMode[0])
        self.tunnel_up(sp=self.sp1, tunnel_name=self.tunnel_alias_spa, ike_rekey_timer=360, ipsec_rekey_timer=360)

        # Create IPSEC_VR1
        self.step.genStep("############ Configuring {} on VR1 ############".format(self.tunnel_name1_ikev1))
        self.configCryptoVR(self.vrs[0]['vr_sess'], self.ecva_lan2_ip, self.ipsec_password, self.appliances[0])
        self.configIpsecTunnelVR(self.vrs[0]['vr_sess'], self.tunnel_name1_ikev1, self.tunnel_ip_vr[0], self.VR1_G1, self.ecva_lan2_ip)

        self.step.genStep("############ Configuring {} on ECVA ############".format(self.ipsec_ecva))
        self.createIpsecTunnelCLI(self.spsessions[0], tunnel_name=self.ipsec_ecva, s_ip=self.ecva_lan2_ip,
                                  d_ip=self.VR1_G1, key=self.ipsec_password)
        time.sleep(15)
        self.step.genStep("######### Verifing IPSEC Tunnel {} #########".format(self.ipsec_ecva))
        self.verifyIpsecTunnelUp(self.spsessions[0], tunnel=self.ipsec_ecva)

        self.step.genStep("############ Configuring VTI1 on ECVA ############")
        self.createVTIInterfaceCLI(self.spsessions[0], local_ip=self.vti_ip_appliance[0], ipsec_tunnel=self.ipsec_ecva,
                                   vti_interface="vti1", interface_type="lan")
        time.sleep(25)
        self.step.genStep("######### Verifing VTI1 on ECVA #########")
        self.verifyVTIInterface(self.spsessions[0], vti_interface="vti1", ip_address=self.vti_ip_appliance[0])

        self.step.genStep("########## Add static route to tga3 eth1 in Default VRF via vti1 on ECVA #############")
        self.add_route_vrf(sps=[self.sps[0]], prefix=self.tg_ip_nw[0], nexthop=self.tunnel_ip_vr[0],
                           interface="vti1", metric=50, dir="ANY", vrf='Default')

        self.step.genStep("########## Add static route to tgb3 eth1 via {} on VR1 #############".format(self.tunnel_name1_ikev1))
        cmd_list1 = ["conf t",
                     "no ip route "+self.tg_ip_nw[2]+" "+self.tg_ip_nw[3]+" "+self.ecva_lan2_ip,
                     "ip route "+self.tg_ip_nw[2]+" "+self.tg_ip_nw[3]+" "+self.tunnel_name1_ikev1,
                     "end",
                     "wr"]
        self.configVR(self.vrs[0]['vr_sess'], cmd_list1)
        time.sleep(25)

        self.step.genStep("############ Configuring {} on VR2 ############".format(self.tunnel_name2_ikev1))
        self.configCryptoVR(self.vrs[1]['vr_sess'], self.ecvb_lan2_ip, self.ipsec_password, self.appliances[1])
        self.configIpsecTunnelVR(self.vrs[1]['vr_sess'], self.tunnel_name2_ikev1, self.tunnel_ip_vr[1],self.VR2_G1, self.ecvb_lan2_ip)
        self.step.genStep("############ Configuring {} on ECVB ############".format(self.ipsec_ecvb))
        self.createIpsecTunnelCLI(self.spsessions[1], tunnel_name=self.ipsec_ecvb, s_ip=self.ecvb_lan2_ip,
                                d_ip=self.VR2_G1, key=self.ipsec_password)
        self.step.genStep("############ Verifying {} on ECVB ############".format(self.ipsec_ecvb))
        time.sleep(25)
        self.verifyIpsecTunnelUp(self.spsessions[1], tunnel=self.ipsec_ecvb)

        self.step.genStep("########### Add static route to tgb3 eth1 in Default VRF via VR2-G1 on ECVB ##############")
        self.add_route_vrf(sps=[self.sps[1]], prefix=self.tg_ip_nw[1], nexthop=self.VR2_G1,
                           interface="lan2", metric=50, dir="ANY", vrf='Default')
