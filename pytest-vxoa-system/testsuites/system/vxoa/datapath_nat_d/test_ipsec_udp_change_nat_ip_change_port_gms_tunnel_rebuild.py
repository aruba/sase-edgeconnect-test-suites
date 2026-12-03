import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_nat_d,
    pytest.mark.datapath_nat_d,
    pytest.mark.test_ipsec_udp_change_nat_ip_change_port_gms_tunnel_rebuild
]
class TestIPSecUDPChangeNatIPChangePortGMSVerifyTunnelRebuild(SystemVxoaNatDTemp, TestCase):
    """
    VXOA-51814: Change the default port range on Orchestrator -> Orchestration Settings -> Default port
    and verify that all tunnels come up after going down
    author: Roxanne
    """
    def init(self):
        self.udp_port = "13000"

    def test_ipsec_udp_change_nat_ip_change_port_gms_tunnel_rebuild(self):
        # steps:
        # enable nat flag: wan0 and wan1
        # appliance A,B wan0 -> wan0 nat1
        # appliance A,B wan1 -> wan1 nat1
        # gms change udp port
        self.restorePort()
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

        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_mpls, self.tb_para['ecvb1-wan0-nat-ip'])
        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_internet, self.tb_para['ecvb1-wan1-nat-ip'])

        self.changeIPSecUdpPortOnGMS()

        self.checkNATIPAndPortOnGMS(self.a_ne, self.tb_para['ecvb1-wan0-nat-ip'], self.udp_port, self.spsessions[0],
                                    self.tunnel_mpls)
        self.checkNATIPAndPortOnGMS(self.a_ne, self.tb_para['ecvb1-wan1-nat-ip'], self.udp_port, self.spsessions[0],
                                    self.tunnel_internet)

        self.restoreDeployment()

    def restore(self):
        self.step.genStep("Restore default IPSec Udp Port to %s on GMS" % self.port)
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, {'ipsecUdpGlobalPort': self.port})
        time.sleep(10)

    def restorePort(self):
        self.default_port = "12000"
        self.step.genStep("Restore ipsec udp port to %s" % self.default_port)
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.a_ne,
                           {"overlaySettings": {"ipsecUdpPort": self.default_port, "isUserDefinedIPSecUDPPort": False}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.b_ne,
                           {"overlaySettings": {"ipsecUdpPort": self.default_port, "isUserDefinedIPSecUDPPort": False}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.b2_ne,
                           {"overlaySettings": {"ipsecUdpPort": self.default_port, "isUserDefinedIPSecUDPPort": False}})

    def changeIPSecUdpPortOnGMS(self):
        self.step.genStep("Change default IPSec Udp Port to %s on GMS" % self.udp_port)
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data["ipsecUdpGlobalPort"] = 13000
        manager_data["enable"] = True
        manager_data["overwriteExistingTunnels"] = True
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
        time.sleep(40)

