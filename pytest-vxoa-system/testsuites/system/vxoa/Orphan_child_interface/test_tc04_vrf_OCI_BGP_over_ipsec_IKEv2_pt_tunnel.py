import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_orphan_child_interface_temp import SystemVrfOrphanChildInterfaceTemp


pytestmark = [
    pytest.mark.test_orphan_child_interface,
    pytest.mark.test_tc04_vrf_OCI_BGP_over_ipsec_IKEv2_pt_tunnel
]
class Test04VrfOCIBgpOverIpsecIkev2VtiIntf(SystemVrfOrphanChildInterfaceTemp, TestCase):
    """
    VXOA-71406: Testcase to orphan child interface for BGP over VTI LAN side interface with passthrough IPSEC IKEv2 tunnel (without segmentation)
    testcase: 5.2
    Test steps:
    1. Configure crypto "IKEv2" on the VR
    2. Create "IPSEC_VR2" ipsec IKEv2 tunnel on the VR and ecva2
    3. Verify that "IPSEC_VR2" ipsec tunnel is up
    4. Configure VTI tunnel between lan2 of ecva2 and g1 of vr2 interfaces
    5. Configure BGP on the VR2 with ASN-200 and lan2 interface of ecva2 with ASM-100
    6. Verify BGP peer state is "Established" on ecva2
    7. Make lan2 interface down on ecva2
    8. Verify BGP peer state is "Idle" on ecva2
    9. Make lan2 interface up on ecva2
    10. Verify BGP peer state is "Established" on ecva2
    11. Clear all the configuration on ecva2 and vr2
    Category/group: routing, interface
    author: Mayur Chavda
    Supported VXOA version: 9.4.1.x
    Feature: Orphan child interface
    """

    def init(self):
        self.sp_bgp_conf_data = [{'segment': self.default_segment,
                                  'sp': self.spa2,
                                  'rtr_id': self.sp_router_id_10[0],
                                  'peers_cnt': 1,
                                  # 'no_of_peers_on_vlan_id': {self.ecvb_lan0_vlan_ids[6]: 65},
                                  'peer_ip': self.tb_params['VR2-G1'],
                                  'sp_asn': self.sp_asn_no_100,
                                  'peer_asn': self.vr_asn_no_200}]
        self.vr_names = [self.tb_components['VR2']['name']]
        self.peer_ips = [self.tb_params['VR2-G1']]
        self.vr_peer_ip = self.tb_params['ecva2-lan2']  # '<redacted-ip>'
        self.spa2_intf_lan2 = self.dep_interfaces[5]
        self.vr1_pwd = ''
        self.ipsec_profile = "ecva2"  # IKEV2_QA
        self.pt_tun_name = "Tunnel1"
        self.ipsec_tun_name = "IPSEC_VR2"
        self.vti_int_name = "vti12"
        self.tga3_eth1_subnet = '.'.join(self.tb_params['tga3-eth1'].split(".")[:3]) + ".0/24"

    def test_tc04_vrf_OCI_BGP_over_ipsec_IKEv2_pt_tunnel(self):
        self.config_crypto_IKEv2_VR(vr_session=self.vrs[0]['vr_sess'], peer_name=self.ipsec_vr2,
                                    remote_ip=self.ecva2_lan2, key=self.ipsec_password,
                                    ipsec_profile=self.ipsec_profile)
        self.configIpsecTunnelVR(self.vrs[0]['vr_sess'], self.pt_tun_name, self.vti_ip_vr[1], self.VR2_G1,
                                 self.ecva2_lan2, ipsec_profile=self.ipsec_profile)

        self.create_ikev2_ipsec_tunnel_cli(self.allspsessions[1], tunnel_name=self.ipsec_tun_name, s_ip=self.ecva2_lan2,
                                           d_ip=self.VR2_G1, key=self.ipsec_password, ike_rekey_timer=10,
                                           ipsec_lifebytes=0, ipsec_rekey_timer=30, enable_state="enable", pfs_group=14)
        time.sleep(15)
        self.step.genStep("######### Verifing IPSEC Tunnel {} #########".format(self.ipsec_tun_name))
        self.verifyIpsecTunnelUp(self.allspsessions[1], tunnel=self.ipsec_tun_name)

        self.createVTI(sp=self.spa2, vtidata=None, vti_name=self.vti_int_name, tunnel_name=self.ipsec_tun_name,
                       vti_ip=self.vti_ip_appliance[1], mask=24, side="lan", label="")
        self.create_static_route(self.spa2, subnet=self.tga3_eth1_subnet, interface=self.vti_int_name)
        time.sleep(25)
        self.verifyVTIInterface(self.allspsessions[1], vti_interface=self.vti_int_name,
                                ip_address=self.vti_ip_appliance[1])

        self.configBgpOnVr(vrsession=self.vrs[0]['vr_sess'], asn=self.vr_asn_no_200, remote_asn=self.sp_asn_no_100,
                           neighbor=self.vti_ip_appliance[1], from_interface=self.pt_tun_name)
        self.configBgpOnSp(self.sp_bgp_conf_data)
        self.addBgpPeersOnSp(self.spa2, segment=self.default_segment, peer_ips=[self.vti_ip_vr[1]],
                             peer_asn=self.vr_asn_no_200, local_interface=self.vti_int_name)
        self.verifyBgpPeersStateOnSp()
        self.down_interface(self.spa2, self.spa2_intf_lan2)
        data = self.getInterfaceStatus(self.spa2, self.spa2_intf_lan2)
        self.step.genInfo(data)
        self.verifyBgpPeersStateOnSp(bgp_state='Idle')
        self.up_interface(self.spa2, self.spa2_intf_lan2)
        self.verifyBgpPeersStateOnSp()

    def tearDown(self):
        self.delete_static_routes(self.spa2)
        self.deleteVTI(self.spa2, self.vti_int_name)
        self.deleteIpsecTunnelCLI(self.allspsessions[1], tunnel_name=self.ipsec_tun_name)
        self.step.genStep("############ Delete IPsec tunnel on VR1 ############")
        self.delete_ipsec_tunnel_VR(self.vrs[0]['vr_sess'], self.pt_tun_name)
        self.delete_crypto_VR_v2(self.vrs[0]['vr_sess'], ipsec_profile=self.ipsec_profile)
        self.step.genStep("############ Get ECVA tunnel id ############")
        ecva_tunnel_id = self.get_tunnel_id_using_alias(sp=self.spa2, tunnel_name=self.ipsec_ecva2)
        self.step.genStep("############ Delete tunnel {} on ECVA ############".format(ecva_tunnel_id))
        self.delete_3rd_party_tunnel(sp=self.spa2, tunnel_id=ecva_tunnel_id)
        self.up_interface(self.spa2, self.spa2_intf_lan2)
        self.deleteBgpPeersOnSp(self.spa2, self.default_segment)
        self.removeBgpOnSp(self.sp_bgp_conf_data)
        self.deleteBgpOnVr(vr_session=self.vrs[0]['vr_sess'], vr_asn=self.vr_asn_no_200)
        clean_crypto_conf = ['conf t', 'no crypto isakmp profile ecva2', 'end']
        for cmd in clean_crypto_conf:
            self.vrs[0]['vr_sess'].execute(cmd)
