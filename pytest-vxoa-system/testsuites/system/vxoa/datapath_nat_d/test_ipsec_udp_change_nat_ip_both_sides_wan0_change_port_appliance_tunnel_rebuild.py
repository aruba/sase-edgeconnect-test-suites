import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa_nat_d,
    pytest.mark.datapath_nat_d,
    pytest.mark.test_ipsec_udp_change_nat_ip_both_sides_wan0_change_port_appliance_tunnel_rebuild
]
class TestIPSecUDPChangeNatIPBothSidesWan0ChangePortApplianceVerifyTunnelRebuild(SystemVxoaNatDTemp, TestCase):
    """
    VXOA-51794: Create an IPSEC UDP tunnel between two appliances sitting behind NAT devices.
    Verify that the tunnels are up and running.
    Change the NAT IP of both sides on NAT device one at a time and verify that the tunnels are rebuilt.
    Now change the default port on appliances one at a time and verify that the tunnels are rebuilt
    author: Roxanne
    """
    def init(self):
        pass

    def test_ipsec_udp_change_nat_ip_both_sides_wan0_change_port_appliance_tunnel_rebuild(self):
        # steps:
        # enable nat flag: wan0, use 2 links to cross connect
        # appliance B1 wan0 nat1-> wan0 nat2
        # appliance A wan0 nat1-> wan0 nat2
        # GMS-appliance A default port 12000 -> 12500
        # GMS-appliance B default port 12000 -> 12600
        self.restoreNATRuleOnVR()
        self.restorePort()
        self.enableNATFlagUnderDeployment()

        self.step.genStep("Configure NAT Rule on VR2")
        self.configureNATRuleOnVR(self.vrs[1]['vr_sess'], self.tb_para['ecvb1-wan0-ip'], None,
                                  self.tb_para['ecvb1-wan0-nat-ip'], change=False)
        self.step.genStep("Configure NAT Rule on VR1")
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan0-ip'], None,
                                  self.tb_para['ecva1-wan0-nat-ip'], change=False)

        self.createIPSecUDPTunnels()

        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_mpls, self.tb_para['ecvb1-wan0-nat-ip'])

        self.step.genStep("Change the NAT IP address on router VR2 ")
        self.configureNATRuleOnVR(self.vrs[1]['vr_sess'], self.tb_para['ecvb1-wan0-ip'],
                                  self.tb_para['ecvb1-wan0-nat-ip'], self.tb_para['ecvb1-wan0-nat-ip2'], change=True)

        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_mpls, self.tb_para['ecvb1-wan0-nat-ip2'])
        self.tunnel_mpls_b = "to_%s_MPLS1-MPLS1" % self.sps_name[0]
        self.verifyTunnelChanges(self.spsessions[1], self.tunnel_mpls_b, self.tb_para['ecva1-wan0-nat-ip'])

        self.sendTraffic()
        self.verifyFlow()
        self.abortTraffic()

        self.step.genStep("Change the NAT IP address on router VR1")
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan0-ip'],
                                  self.tb_para['ecva1-wan0-nat-ip'], self.tb_para['ecva1-wan0-nat-ip2'], change=True)

        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_mpls, self.tb_para['ecvb1-wan0-nat-ip2'])
        self.verifyTunnelChanges(self.spsessions[1], self.tunnel_mpls_b, self.tb_para['ecva1-wan0-nat-ip2'])

        self.port = "12500"
        self.step.genStep("Change default IPSec Udp Port to %s on appliance ECVA1" % self.port)
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.a_ne, {"overlaySettings": {"ipsecUdpPort": self.port, "isUserDefinedIPSecUDPPort":True}})
        time.sleep(10)
        self.tunnel_mpls_2a = "to_%s_MPLS1-MPLS1" % self.sps_name[0]
        self.checkNATIPAndPortOnGMS(self.b_ne, self.tb_para['ecva1-wan0-nat-ip2'], self.port, self.spsessions[1], self.tunnel_mpls_2a)

        self.port = "12600"
        self.step.genStep("Change default IPSec Udp Port to %s on appliance ECVB1" % self.port)
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.b_ne, {"overlaySettings": {"ipsecUdpPort": self.port, "isUserDefinedIPSecUDPPort":True}})
        time.sleep(10)
        self.checkNATIPAndPortOnGMS(self.a_ne, self.tb_para['ecvb1-wan0-nat-ip2'], self.port, self.spsessions[0], self.tunnel_mpls)

        self.restoreDeployment()

    def enableNATFlagUnderDeployment(self):
        self.step.genStep("Under deployment page enable NAT flag for wan0 interface on appliances")
        old_rest1 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.old_rest1 = copy.deepcopy(old_rest1)
        old_rest1['modeIfs'][1]['applianceIPs'][0]['behindNAT'] = "auto"
        old_rest1['modeIfs'][1]['applianceIPs'][0]['label'] = "1"
        appliancePostBySp(RestURL.DEPLOYMENT, old_rest1, self.sps[0])

        old_rest2 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.old_rest2 = copy.deepcopy(old_rest2)
        old_rest2['modeIfs'][1]['applianceIPs'][0]['behindNAT'] = "auto"
        old_rest2['modeIfs'][1]['applianceIPs'][0]['label'] = "1"
        appliancePostBySp(RestURL.DEPLOYMENT, old_rest2, self.sps[1])

    def createIPSecUDPTunnels(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.startOverlayManager()
        self.applyOverlay('ha', {'primary': ['1'], 'backup': []})
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=2, loops=40, interval=20)