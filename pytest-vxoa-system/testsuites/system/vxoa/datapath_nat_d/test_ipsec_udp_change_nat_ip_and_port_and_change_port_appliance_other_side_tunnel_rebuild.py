import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_nat_d,
    pytest.mark.datapath_nat_d,
    pytest.mark.test_ipsec_udp_change_nat_ip_and_port_and_change_port_appliance_other_side_tunnel_rebuild
]
class TestIPSecUDPChangeNatIPAndPortOnOneSideVerifyTunnelRebuild(SystemVxoaNatDTemp, TestCase):
    """
    VXOA-51796: Create an IPSEC UDP tunnel between two appliances sitting behind NAT devices.
    Verify that the tunnels are up and running.
    Change the NAT IP and port number of one side on NAT device and verify that the tunnels are rebuilt.
    Change the default port number on appliances and verify that the tunnels come up
    author: Roxanne
    """
    def init(self):
        self.udp_change_port = "12500"

    def test_ipsec_udp_change_nat_ip_and_port_and_change_port_appliance_other_side_tunnel_rebuild(self):
        # steps:
        # enable nat flag: wan0 and wan1
        # appliance B wan0 nat1 port1 -> wan0 nat1 port2
        # appliance B wan1 nat1 port1 -> wan1 nat2 port2
        # GMS-appliance A default port 12000 -> new port1 12500
        self.restore()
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

        self.step.genStep("Change the NAT IP address on router VR2 ")
        self.changeNATPortOnVR(self.vrs[1]['vr_sess'], self.tb_para['ecvb1-wan0-ip'], self.tb_para['ecvb1-wan0-nat-ip'], self.udp_change_port)
        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_mpls, self.tb_para['ecvb1-wan0-nat-ip'])
        self.checkNATIPAndPortOnGMS(self.a_ne, self.tb_para['ecvb1-wan0-nat-ip'], self.udp_change_port, self.spsessions[0], self.tunnel_mpls)

        self.sendTraffic()
        self.verifyFlow()
        self.abortTraffic()

        self.step.genStep("Change the NAT IP address on router VR3 ")
        self.changeNATPortOnVR(self.vrs[2]['vr_sess'], self.tb_para['ecvb1-wan1-ip'], self.tb_para['ecvb1-wan1-nat-ip'], self.udp_change_port)
        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_internet, self.tb_para['ecvb1-wan1-nat-ip'])
        self.checkNATIPAndPortOnGMS(self.a_ne, self.tb_para['ecvb1-wan1-nat-ip'], self.udp_change_port, self.spsessions[0], self.tunnel_internet)

        # change default ipsec udp port
        self.step.genStep("Change default IPSec Udp Port to %s on appliance ECVA1" % self.udp_change_port)
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.a_ne,
                           {"overlaySettings": {"ipsecUdpPort": self.udp_change_port,
                                                "isUserDefinedIPSecUDPPort": True}})
        time.sleep(10)
        self.tunnel_mpls_2a = "to_%s_MPLS1-MPLS1" % self.sps_name[0]
        self.checkNATIPAndPortOnGMS(self.b_ne, self.tb_para['ecva1-wan0-nat-ip'], self.udp_change_port,
                                    self.spsessions[1], self.tunnel_mpls_2a)

        self.restoreDeployment()

    def restore(self):
        self.restoreNATPortOnVR(self.vrs[1]['vr_sess'], self.tb_para['ecvb1-wan0-ip'],
                                self.tb_para['ecvb1-wan0-nat-ip'], self.udp_change_port)
        self.restoreNATPortOnVR(self.vrs[2]['vr_sess'], self.tb_para['ecvb1-wan1-ip'],
                                self.tb_para['ecvb1-wan1-nat-ip'], self.udp_change_port)