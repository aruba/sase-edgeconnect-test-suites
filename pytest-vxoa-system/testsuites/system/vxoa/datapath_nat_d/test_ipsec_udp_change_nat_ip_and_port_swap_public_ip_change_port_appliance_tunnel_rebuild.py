import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_nat_d,
    pytest.mark.datapath_nat_d,
    pytest.mark.test_ipsec_udp_change_nat_ip_and_port_swap_public_ip_change_port_appliance_tunnel_rebuild,
    pytest.mark.skip()
]
class TestIPSecUDPChangeNatIPAndPortSwapIPChangePortApplianceVerifyTunnelRebuild(SystemVxoaNatDTemp, TestCase):
    """
    VXOA- xxx: case10: Create two IPSEC UDP tunnels between two appliances sitting behind NAT devices.
    Translate IP address of interfaces to public IP addresses and port to a new port number.
    Verify that the tunnels are up and running. Now swap the public IP addresses on router and
    verify that the tunnels are re-built.
    Now change the default port number on one appliance at a time and verify that the tunnels come up
    change default port on gms + case9
    author: Roxanne
    """
    def init(self):
        self.udp_change_port = "13000"
        self.udp_change_port2 = "14000"

    def test_ipsec_udp_change_nat_ip_and_port_swap_public_ip_change_port_appliance_tunnel_rebuild(self):
        # steps:
        # enable nat flag: wan0 and wan1
        # appliance A wan0:12000 -> wan0 nat1:13000
        # appliance A wan1:12000 -> wan1 nat1:14000
        # swap:
        # appliance A wan0:12000 -> wan1 nat1:14000
        # appliance A wan1:12000 -> wan0 nat1:13000
        # GMS-appliance B default port 12000 -> new port2 12900
        self.restore()
        self.restoreNATRuleOnVR()
        self.enableNATFlagUnderDeployment()
        self.step.genStep("Configure NAT Rule on VR2")
        self.configureNATRuleOnVR(self.vrs[1]['vr_sess'], self.tb_para['ecvb1-wan0-ip'], None,
                                  self.tb_para['ecvb1-wan0-nat-ip'], change=False)
        self.step.genStep("Configure NAT Rule on VR3")
        self.configureNATRuleOnVR(self.vrs[2]['vr_sess'], self.tb_para['ecvb1-wan1-ip'], None,
                                  self.tb_para['ecvb1-wan1-nat-ip'], change=False)
        self.step.genStep("Configure NAT Rule on VR1")
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan0-ip'], None,
                                  self.tb_para['ecva1-wan0-nat-ip'], change=False)
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan1-ip'], None,
                                  self.tb_para['ecva1-wan1-nat-ip'], change=False)

        self.createIPSecUDPTunnels()

        self.tunnel_mpls = "to_%s_MPLS1-MPLS1" % self.sps_name[0]
        self.tunnel_internet = "to_%s_INET1-INET1" % self.sps_name[0]

        self.verifyTunnelChanges(self.spsessions[1], self.tunnel_mpls, self.tb_para['ecva1-wan0-nat-ip'])
        self.verifyTunnelChanges(self.spsessions[1], self.tunnel_internet, self.tb_para['ecva1-wan1-nat-ip'])

        self.step.genStep("Change the NAT IP address on router VR1 with port")
        self.configureNATRuleWithPortOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan0-ip'],
                                          self.tb_para['ecva1-wan0-nat-ip'], self.port, self.udp_change_port)
        self.configureNATRuleWithPortOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan1-ip'],
                                          self.tb_para['ecva1-wan1-nat-ip'], self.port, self.udp_change_port2)

        self.verifyTunnelChanges(self.spsessions[1], self.tunnel_mpls, self.tb_para['ecva1-wan0-nat-ip'])
        self.verifyTunnelChanges(self.spsessions[1], self.tunnel_internet, self.tb_para['ecva1-wan1-nat-ip'])
        self.checkNATIPAndPortOnGMS(self.b_ne, self.tb_para['ecva1-wan0-nat-ip'], self.udp_change_port,
                                    self.spsessions[1], self.tunnel_mpls)
        self.checkNATIPAndPortOnGMS(self.b_ne, self.tb_para['ecva1-wan1-nat-ip'], self.udp_change_port2,
                                    self.spsessions[1], self.tunnel_internet)

        self.step.genStep("Change the NAT IP address on router VR1 with swap port")
        self.swapNATRuleWithPortOnVR(self.vrs[0]['vr_sess'])

        self.verifyTunnelChanges(self.spsessions[1], self.tunnel_mpls, self.tb_para['ecva1-wan1-nat-ip'])
        self.verifyTunnelChanges(self.spsessions[1], self.tunnel_internet, self.tb_para['ecva1-wan0-nat-ip'])
        self.checkNATIPAndPortOnGMS(self.b_ne, self.tb_para['ecva1-wan1-nat-ip'], self.udp_change_port2,
                                    self.spsessions[1], self.tunnel_mpls)
        self.checkNATIPAndPortOnGMS(self.b_ne, self.tb_para['ecva1-wan0-nat-ip'], self.udp_change_port,
                                    self.spsessions[1], self.tunnel_internet)

        # change default ipsec udp port
        port_b = "12900"
        self.tunnel_mpls = "to_%s_MPLS1-MPLS1" % self.sps_name[1]
        self.tunnel_internet = "to_%s_INET1-INET1" % self.sps_name[1]
        self.step.genStep("Change default IPSec Udp Port to %s on appliance ECVB1" % port_b)
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.b_ne,
                           {"overlaySettings": {"ipsecUdpPort": port_b, "isUserDefinedIPSecUDPPort": True}})
        time.sleep(10)
        self.checkNATIPAndPortOnGMS(self.a_ne, self.tb_para['ecvb1-wan0-nat-ip'], port_b, self.spsessions[0],
                                    self.tunnel_mpls)
        self.checkNATIPAndPortOnGMS(self.a_ne, self.tb_para['ecvb1-wan1-nat-ip'], port_b, self.spsessions[0],
                                    self.tunnel_internet)

        self.restoreDeployment()

    def swapNATRuleWithPortOnVR(self, vr_session):
        vr_session.execute("configure terminal")
        cmd1 = "no ip nat inside source static udp %s %s %s %s" % (self.tb_para['ecva1-wan0-ip'], self.port, self.tb_para['ecva1-wan0-nat-ip'], self.udp_change_port)
        cmd2 = "no ip nat inside source static udp %s %s %s %s" % (self.tb_para['ecva1-wan1-ip'], self.port, self.tb_para['ecva1-wan1-nat-ip'], self.udp_change_port2)
        cmd3 = "ip nat inside source static udp %s %s %s %s" % (self.tb_para['ecva1-wan0-ip'], self.port, self.tb_para['ecva1-wan1-nat-ip'], self.udp_change_port2)
        cmd4 = "ip nat inside source static udp %s %s %s %s" % (self.tb_para['ecva1-wan1-ip'], self.port, self.tb_para['ecva1-wan0-nat-ip'], self.udp_change_port)
        self.step.genInfo(vr_session.execute(cmd1))
        self.step.genInfo(vr_session.execute(cmd2))
        self.step.genInfo(vr_session.execute(cmd3))
        self.step.genInfo(vr_session.execute(cmd4))
        self.step.genInfo(vr_session.execute("exit"))
        self.step.genInfo(vr_session.execute("show ip nat translations"))

    def restore(self):
        self.restoreNATPortOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan0-ip'],
                                self.tb_para['ecva1-wan1-nat-ip'], self.udp_change_port2)
        self.restoreNATPortOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan0-ip'],
                                self.tb_para['ecva1-wan0-nat-ip'], self.udp_change_port)
        self.restoreNATPortOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan1-ip'],
                                self.tb_para['ecva1-wan0-nat-ip'], self.udp_change_port)
        self.restoreNATPortOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan1-ip'],
                                self.tb_para['ecva1-wan0-nat-ip'], self.udp_change_port)
        self.restoreNATPortOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan1-ip'],
                                self.tb_para['ecva1-wan1-nat-ip'], self.udp_change_port2)