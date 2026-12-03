import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_nat_d,
    pytest.mark.datapath_nat_d,
    pytest.mark.test_ipsec_udp_change_nat_ip_both_sides_change_port_appliance_tunnel_rebuild
]
class TestIPSecUDPChangeNatIPAndPortOnBothSideVerifyTunnelRebuild(SystemVxoaNatDTemp, TestCase):
    """
    VXOA- xxx: case6: Create an IPSEC UDP tunnel between two appliances sitting behind NAT devices.
    Verify that the tunnels are up and running. Change the default port number on appliances and
    verify that the tunnels come up
    mohan: Static PAT entry on the cisco VR must match with the UDP IPsec source port.
    update steps based on mahan's comment
    author: Roxanne
    """
    def init(self):
        self.udp_change_port = "12500"

    def test_ipsec_udp_change_nat_ip_both_sides_change_port_appliance_tunnel_rebuild(self):
        # steps:
        # enable nat flag: wan0 and wan1
        # GMS-appliance A default port 12000 -> new port1 12500
        # GMS-appliance B default port 12000 -> new port2 12900
        self.restorePort()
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

        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_mpls, self.tb_para['ecvb1-wan0-nat-ip'])
        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_internet, self.tb_para['ecvb1-wan1-nat-ip'])

        # change default ipsec udp port
        self.step.genStep("Change default IPSec Udp Port to %s on appliance ECVA1" % self.udp_change_port)
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.a_ne,
                           {"overlaySettings": {"ipsecUdpPort": self.udp_change_port, "isUserDefinedIPSecUDPPort": True}})
        time.sleep(10)
        self.tunnel_mpls_2a = "to_%s_MPLS1-MPLS1" % self.sps_name[0]
        self.checkNATIPAndPortOnGMS(self.b_ne, self.tb_para['ecva1-wan0-nat-ip'], self.udp_change_port, self.spsessions[1], self.tunnel_mpls_2a)

        port_b = "12900"
        self.step.genStep("Change default IPSec Udp Port to %s on appliance ECVB1" % port_b)
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.b_ne,
                           {"overlaySettings": {"ipsecUdpPort": port_b, "isUserDefinedIPSecUDPPort": True}})
        time.sleep(10)
        self.checkNATIPAndPortOnGMS(self.a_ne, self.tb_para['ecvb1-wan0-nat-ip'], port_b, self.spsessions[0], self.tunnel_mpls)

        self.restoreDeployment()