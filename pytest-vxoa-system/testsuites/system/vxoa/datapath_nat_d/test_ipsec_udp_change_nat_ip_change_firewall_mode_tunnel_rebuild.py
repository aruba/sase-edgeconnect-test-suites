import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_nat_d,
    pytest.mark.datapath_nat_d,
    pytest.mark.test_ipsec_udp_change_nat_ip_change_firewall_mode_tunnel_rebuild
]
class TestIPSecUDPChangeNatIPChangeFirewallModeVerifyTunnelRebuild(SystemVxoaNatDTemp, TestCase):
    """
    VXOA-51808: Create an IPSEC UDP tunnel between two appliances sitting behind NAT devices.
    Changing the firewall mode from Allow all -> Stateful -> Stateful+NAT -> Harden
    and verify tunnels are rebuilt
    Firewall mode changes + case1
    author: Roxanne
    """
    def init(self):
        self.security_mode_text = ["Allow All", "Stateful", "Stateful + SNAT", "Harden"]
        self.security_modes = [0, 2, 3, 1]
        # security-mode 3: 0: Allow All, 2: Stateful, 3: Stateful + SNAT, 1: Harden

    def test_ipsec_udp_change_nat_ip_change_firewall_mode_tunnel_rebuild(self):
        for i in range(4):
            self.systemVxoaNatTDFireWallModetemp(self.security_modes[i])

    def systemVxoaNatTDFireWallModetemp(self, security_mode):
        self.restoreNATRuleOnVR()
        self.enableNATFlagUnderDeployment()
        self.setFirewallMode(security_mode)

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
        self.configureNATRuleOnVR(self.vrs[1]['vr_sess'], self.tb_para['ecvb1-wan0-ip'],
                                  self.tb_para['ecvb1-wan0-nat-ip'], self.tb_para['ecvb1-wan0-nat-ip2'], change=True)

        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_mpls, self.tb_para['ecvb1-wan0-nat-ip2'])

        self.sendTraffic()
        self.verifyFlow()
        self.abortTraffic()

        self.step.genStep("Change the NAT IP address on router VR3")
        self.configureNATRuleOnVR(self.vrs[2]['vr_sess'], self.tb_para['ecvb1-wan1-ip'],
                                  self.tb_para['ecvb1-wan1-nat-ip'], self.tb_para['ecvb1-wan1-nat-ip2'], change=True)
        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_internet, self.tb_para['ecvb1-wan1-nat-ip2'])

        self.restoreDeployment()

    def setFirewallMode(self, security_mode):
        self.step.genStep("Change the firewall mode")
        for i, sess in enumerate(self.spsessions):
            script = self.sps[i]['init_script'].split('\r\n')
            create_cmd = [x for x in script if 'system router' in x and 'outbound-max-bw' in x]
            self.step.genInfo('create_cmd are %s' % create_cmd)
            route_name_wan = [create_cmd[1].split()[2], create_cmd[2].split()[2]]
            # rtr2-wan0, rtr3-wan1
            wan_ips = [create_cmd[1].split()[4], create_cmd[2].split()[4]]
            for j in range(2):
                sess.execute("system router %s ip %s security-mode %s" % (route_name_wan[j], wan_ips[j], security_mode))


