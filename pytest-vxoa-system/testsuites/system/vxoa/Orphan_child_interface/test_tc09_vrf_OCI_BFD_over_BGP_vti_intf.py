import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_orphan_child_interface_temp import SystemVrfOrphanChildInterfaceTemp


pytestmark = [
    pytest.mark.test_orphan_child_interface,
    pytest.mark.test_tc09_vrf_OCI_BFD_over_BGP_vti_intf
]
class Test09VrfOCIBfdOverBgpVtiIntf(SystemVrfOrphanChildInterfaceTemp, TestCase):
    """
    VXOA-71411: Testcase to orphan child interface for BGP over VTI interface with passthrough IPSEC IKEv2 tunnel
    testcase: 12
    Test steps:
    1. Configure crypto on the VR
    2. Create "IPSEC_VR2" ipsec tunnel on the VR and ecva2
    3. Verify that "IPSEC_VR2" ipsec tunnel is up
    4. Configure VTI tunnel between lan2 of ecva2 and g1 of vr2 interfaces and verify it
    5. Configure BGP on the VR2 with ASN-200 and lan2 interface of ecva2 with ASM-100
    6. Verify BGP peer state is "Established" on ecva2
    7. Enable BFD globally and verify it enabled on ecva2
    8. Configure BFD on the VR2
    9. Enable BFD flag for bgp neighbor on ecva2
    10. Verify BGP peer state is "Established" with BFD flag enabled on ecva2
    11. Make lan2 interface down on ecva2
    12. Verify BGP peer state is "Idle" on ecva2
    13. Make lan2 interface up on ecva2
    14. Verify BGP peer state is "Established" on ecva2
    Category/group: routing, interfaces
    author: Mayur Chavda
    Supported VXOA version: 9.4.1.x
    Feature: Orphan child interface
    """

    def init(self):
        self.sp_bgp_conf_data = [{'segment': self.default_segment,
                                  'sp': self.spa2,
                                  'rtr_id': self.sp_router_id_10[0],
                                  'peers_cnt': 1,
                                  'peer_ip': self.tb_params['VR2-G1'],
                                  'sp_asn': self.sp_asn_no_100,
                                  'peer_asn': self.vr_asn_no_200}]
        self.vr_names = [self.tb_components['VR2']['name']]
        self.peer_ips = [self.tb_params['VR2-G1']]
        self.vr_peer_ip = self.tb_params['ecva2-lan2']  # '<redacted-ip>'
        self.spa2_intf_lan2 = self.dep_interfaces[5]
        self.vr1_pwd = ''
        self.pt_tun_name = "tunnel1"
        self.ipsec_tun_name = "IPSEC_VR2"
        self.vti_int_name = "vti12"
        self.tga3_eth1_subnet = '.'.join(self.tb_params['tga3-eth1'].split(".")[:3]) + ".0/24"

    def test_tc09_vrf_OCI_BFD_over_BGP_vti_intf(self):
        self.configCryptoVR(vr_session=self.vrs[0]['vr_sess'], local_ip=self.VR2_G1, remote_ip=self.ecva2_lan2,
                            key=self.ipsec_password, isakmp_profile="ecva2")
        self.configIpsecTunnelVR(vr_session=self.vrs[0]['vr_sess'], tunnel_name=self.pt_tun_name,
                                 tunnel_ip=self.vti_ip_vr[1], local_ip=self.VR2_G1, remote_ip=self.ecva2_lan2)
        self.createIpsecTunnelCLI(self.allspsessions[1], tunnel_name=self.ipsec_tun_name, s_ip=self.ecva2_lan2,
                                  d_ip=self.VR2_G1, key=self.ipsec_password)
        self.verifyIpsecTunnelUp(self.allspsessions[1], tunnel=self.ipsec_tun_name)
        self.createVTI(sp=self.spa2, vtidata=None, vti_name=self.vti_int_name, tunnel_name=self.ipsec_tun_name,
                       vti_ip=self.vti_ip_appliance[1], mask=24, side="lan", label="")
        self.create_static_route(self.spa2, subnet=self.tga3_eth1_subnet, interface=self.vti_int_name)
        time.sleep(25)
        self.verifyVTIInterface(self.allspsessions[1], vti_interface=self.vti_int_name,
                                ip_address=self.vti_ip_appliance[1])
        self.configBgpOnVr(self.vrs[0]['vr_sess'], rtr_id=self.vr_router_id_20[0],
                           neighbor=self.vti_ip_appliance[1], asn=self.vr_asn_no_200,
                           remote_asn=self.sp_asn_no_100, from_interface=self.pt_tun_name, networks=[])
        self.configBgpOnSp(self.sp_bgp_conf_data)
        self.addBgpPeersOnSp(self.spa2, segment=self.default_segment, peer_ips=[self.vti_ip_vr[1]],
                             peer_asn=self.vr_asn_no_200, local_interface=self.vti_int_name)
        self.verifyBgpPeersStateOnSp()
        self.step.genStep(
            "Enable BFD globally on appliance {} on segment {}".format(self.spa2['name'], self.default_segment))
        self.enable_bfd_globally(self.spa2, segment=self.default_segment, min_tx=300, min_rx=300, multiplier=3)
        self.step.genStep("Verify that BFD got enabled globally on appliance {} on segment {}".format(self.spa2['name'],
                                                                                                      self.default_segment))
        self.verify_global_bfd_config(self.spa2, segment=self.default_segment, enable=True, min_tx=300, min_rx=300,
                                      multiplier=3)
        self.config_bfd_vr(self.vrs[0]['vr_sess'], intf_list=[self.pt_tun_name], ospf_pr=100)
        self.configBfdOverBgpOnVr(self.vrs[0]['vr_sess'], neighbor=self.vti_ip_appliance[1], asn=self.vr_asn_no_200)
        self.addBgpPeersOnSp(self.spa2, segment=self.default_segment, peer_ips=[self.vti_ip_vr[1]],
                             peer_asn=self.vr_asn_no_200, local_interface=self.vti_int_name, bfd=True)
        retVal = self.verify_bfd_state(self.spa2, segment=self.default_segment, local_ip=self.vti_ip_appliance[1],
                                       remote_ip=self.vti_ip_vr[1], local_intf="any", state="Up")
        self.step.genInfo(retVal)
        self.down_interface(self.spa2, self.spa2_intf_lan2)
        data = self.getInterfaceStatus(self.spa2, self.spa2_intf_lan2)
        self.step.genInfo(data)
        self.verifyBgpPeersStateOnSp(bgp_state='Idle')
        self.up_interface(self.spa2, self.spa2_intf_lan2)
        self.verifyBgpPeersStateOnSp()
        retVal = self.verify_bfd_state(self.spa2, segment=self.default_segment, local_ip=self.vti_ip_appliance[1],
                                       remote_ip=self.vti_ip_vr[1], local_intf="any", state="Up")
        self.step.genInfo(retVal)

    def tearDown(self):
        self.enable_bfd_globally(self.spa2, enable=False)
        self.unconfig_bfd_vr(self.vrs[0]['vr_sess'], intf_list=[self.pt_tun_name])
        self.delete_static_routes(self.spa2)
        self.deleteVTI(self.spa2, self.vti_int_name)
        self.deleteIpsecTunnelCLI(self.allspsessions[1], tunnel_name=self.ipsec_tun_name)
        self.delete_ipsec_tunnel_VR(vr_session=self.vrs[0]['vr_sess'], tunnel_name=self.pt_tun_name)
        self.delete_crypto_VR(vr_session=self.vrs[0]['vr_sess'], remote_ip=self.ecva2_lan2, key=self.ipsec_password,
                              isakmp_profile="ecva2")
        self.up_interface(self.spa2, self.spa2_intf_lan2)
        self.deleteBgpPeersOnSp(self.spa2, self.default_segment)
        self.removeBgpOnSp(self.sp_bgp_conf_data)
        self.deleteBgpOnVr(vr_session=self.vrs[0]['vr_sess'], vr_asn=self.vr_asn_no_200)
