import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_orphan_child_interface_temp import SystemVrfOrphanChildInterfaceTemp


pytestmark = [
    pytest.mark.test_orphan_child_interface,
    pytest.mark.test_tc14_vrf_OCI_ipsla_monitoring_vti_intf
]
class Test14VrfOCIIpslaMonitorVtifIntf(SystemVrfOrphanChildInterfaceTemp, TestCase):
    """
    VXOA-71416: Testcase to orphan child interface for IPSLA interface monitoring(VTI interface)
    testcase: 19
    Test steps:
    1. Configure crypto on the VR
    2. Create "IPSEC_VR2" ipsec tunnel on the VR and ecva2
    3. Verify that "IPSEC_VR2" ipsec tunnel is up
    4. Configure VTI tunnel between lan2 of ecva2 and g1 of vr2 interfaces and verify it
    5. Configure IPSLA for vti12 interface in ecva2
    6. Verify IPSLA state is Up
    7. Bring down lan2 interface in ecva2 and verify intf is down
    8. Verify IPSLA state is Down
    9. Bring up lan2 interface in ecva2 and verify intf is UP
    10. Verify IPSLA state is Up
    11. Delete lan2 interface on Deployment page of ecva2
    12. Verify IPSLA state is Down
    13. Re-add lan2 interface on Deployment page of ecva2
    14. Verify IPSLA state is Up
    Category/group: routing, interfaces
    author: Mayur Chavda
    Supported VXOA version: 9.4.1.x
    Feature: Orphan child interface
    """

    def init(self):
        self.vr_names = [self.tb_components['VR2']['name']]
        self.peer_ips = [self.tb_params['VR2-G1']]
        self.vr_peer_ip = self.tb_params['ecva2-lan2']  # '<redacted-ip>'
        self.spa2_intf_lan2 = self.dep_interfaces[5]
        self.vr1_pwd = ''
        self.pt_tun_name = "Tunnel1"
        self.ipsec_tun_name = "IPSEC_VR2"
        self.vti_int_name = "vti12"
        self.tga3_eth1_subnet = '.'.join(self.tb_params['tga3-eth1'].split(".")[:3]) + ".0/24"
        self.spa2_intf_lan2 = self.dep_interfaces[5]
        self.ipsla_manager = self.drive_data['mgr_port_monitor'][0]
        self.ipsla_interface = self.spa2_intf_lan2
        self.up_action = "def-alarm"
        self.down_action = "alarm"
        self.ipsla_interval = 30
        self.rtr = self.rtrs[1]

    def test_tc14_vrf_OCI_ipsla_monitoring_vti_intf(self):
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
        self.configIPSLAForInterface(self.spa2, interface=self.vti_int_name)
        self.checkIPSLAStateUp(self.spa2)
        self.down_interface(self.spa2, self.spa2_intf_lan2)
        data = self.getInterfaceStatus(self.spa2, self.spa2_intf_lan2)
        self.step.genInfo(data)
        self.checkIPSLAStateUp(self.spa2, status='Down')
        self.up_interface(self.spa2, self.spa2_intf_lan2)
        self.checkIPSLAStateUp(self.spa2)
        self.remove_intf_cli(self.spsession[self.spa2['name']], self.rtr)
        self.checkIPSLAStateUp(self.spa2, status='Down')
        self.restore_intf_cli(self.spsession[self.spa2['name']], self.rtr)
        self.checkIPSLAStateUp(self.spa2)

    def tearDown(self):
        self.delete_static_routes(self.spa2)
        self.deleteVTI(self.spa2, self.vti_int_name)
        self.deleteIpsecTunnelCLI(self.allspsessions[1], tunnel_name=self.ipsec_tun_name)
        self.delete_ipsec_tunnel_VR(vr_session=self.vrs[0]['vr_sess'], tunnel_name=self.pt_tun_name)
        self.delete_crypto_VR(vr_session=self.vrs[0]['vr_sess'], remote_ip=self.ecva2_lan2, key=self.ipsec_password,
                              isakmp_profile="ecva2")
        self.deleteIPSLARule(self.spa2)
        self.up_interface(self.spa2, self.spa2_intf_lan2)
