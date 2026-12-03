import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_nat_d,
    pytest.mark.datapath_nat_d,
    pytest.mark.test_ipsec_udp_change_nat_ip_and_port_one_side_tunnel_rebuild_cross_connect_ha
]
class TestIPSecUDPChangeNatIPAndPortOnBothSideVerifyTunnelRebuildCrossConnectHA(SystemVxoaNatDTemp, TestCase):
    """
    VXOA-51806: Create IPSEC UDP tunnels between two sets of appliances connected in HA pair. Add cross connect.
    Verify that the tunnels are up and running.
    Change the NAT IP and port number of one side on NAT device and verify that the tunnels are rebuilt.
    author: Roxanne
    """
    def init(self):
        self.isHA = True
        self.cross = True
        self.udp_change_port = "12500"
        self.udp_change_port2 = "12600"

    def test_ipsec_udp_change_nat_ip_and_port_one_side_tunnel_rebuild_cross_connect_ha(self):
        # steps:
        # enable nat flag: wan0 and wan1, use 2 links to cross connect
        # appliance B1 wan0 nat1 default port -> wan0 nat1 port1
        # appliance B2 wan1 nat1 default port -> wan1 nat2 port2, ha require different port
        self.restore()
        self.restoreNATRuleOnVR()
        self.enableNATFlagUnderDeployment()
        self.configLabelsOnSP()
        self.configureHA()

        self.step.genStep("Configure NAT Rule on VR1")
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan0-ip'], None,
                                  self.tb_para['ecva1-wan0-nat-ip'], change=False)
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan1-ip'], None,
                                  self.tb_para['ecva1-wan1-nat-ip'], change=False)

        self.step.genStep("Configure NAT Rule on VR2")
        self.configureNATRuleOnVR(self.vrs[1]['vr_sess'], self.tb_para['ecvb1-wan0-ip'], None,
                                  self.tb_para['ecvb1-wan0-nat-ip'], change=False)
        self.configureNATRuleOnVR(self.vrs[1]['vr_sess'], self.tb_para['ecvb2-wan0-ip'], None,
                                  self.tb_para['ecvb2-wan0-nat-ip'], change=False)

        self.step.genStep("Configure NAT Rule on VR3")
        self.configureNATRuleOnVR(self.vrs[2]['vr_sess'], self.tb_para['ecvb1-wan1-ip'], None,
                                  self.tb_para['ecvb1-wan1-nat-ip'], change=False)
        self.configureNATRuleOnVR(self.vrs[2]['vr_sess'], self.tb_para['ecvb2-wan1-ip'], None,
                                  self.tb_para['ecvb2-wan1-nat-ip'], change=False)

        self.createIPSecUDPTunnels()

        self.tunnel_internet = "to_%s_INET1-INET1" % self.sps_name[2]
        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_mpls, self.tb_para['ecvb1-wan0-nat-ip'])
        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_internet, self.tb_para['ecvb2-wan1-nat-ip'])

        self.step.genStep("Change the NAT IP address on router VR2 ")
        self.changeNATPortOnVR(self.vrs[1]['vr_sess'], self.tb_para['ecvb1-wan0-ip'], self.tb_para['ecvb1-wan0-nat-ip'],
                               self.udp_change_port)
        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_mpls, self.tb_para['ecvb1-wan0-nat-ip'])
        self.checkNATIPAndPortOnGMS(self.a_ne, self.tb_para['ecvb1-wan0-nat-ip'], self.udp_change_port, self.spsessions[0],
                                    self.tunnel_mpls)

        self.sendTraffic()
        self.verifyFlow()
        self.abortTraffic()

        self.step.genStep("Change the NAT IP address on router VR3 ")
        self.port = "10004"
        self.changeNATPortOnVR(self.vrs[2]['vr_sess'], self.tb_para['ecvb2-wan1-ip'], self.tb_para['ecvb2-wan1-nat-ip'],
                               self.udp_change_port2)
        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_internet, self.tb_para['ecvb2-wan1-nat-ip'])
        self.checkNATIPAndPortOnGMS(self.a_ne, self.tb_para['ecvb2-wan1-nat-ip'], self.udp_change_port2, self.spsessions[0],
                                    self.tunnel_internet)
        self.port = "12000"

        self.restoreDeployment()

    def configLabelsOnSP(self):
        self.step.genStep('Configure Interface labels on appliances')
        # vxa1, mpls1, inet1; vxb1,mpls1, none;  vxb2, none, inet1
        for i, sess in enumerate(self.spsessions):
            script = self.sps[i]['init_script'].split('\r\n')
            create_cmd = [x for x in script if 'system router' in x and 'outbound-max-bw' in x]
            self.step.genInfo('create_cmd are %s' % create_cmd)
            route_name_wan = [create_cmd[1].split()[2], create_cmd[2].split()[2]]
            # rtr2-wan0, rtr3-wan1
            wan_ips = [create_cmd[1].split()[4], create_cmd[2].split()[4]]
            if i == 0:
                sess.execute("system router %s ip %s label %s" % (
                    route_name_wan[0], wan_ips[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
                sess.execute("system router %s ip %s label %s" % (
                    route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
            elif i == 1:
                sess.execute("system router %s ip %s label %s" % (
                    route_name_wan[0], wan_ips[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
            else:
                sess.execute("system router %s ip %s label %s" % (
                    route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))

            sess.execute("shaper outbound wan max-bandwidth 4000")
            sess.execute("shaper inbound wan max-bandwidth 4000")

    def enableNATFlagUnderDeployment(self):
        self.step.genStep("Under deployment page enable NAT flag for wan0 and wan1 interfaces on appliances")
        old_rest1 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.old_rest1 = copy.deepcopy(old_rest1)
        old_rest1['modeIfs'][1]['applianceIPs'][0]['behindNAT'] = "auto"
        old_rest1['modeIfs'][2]['applianceIPs'][0]['behindNAT'] = "auto"
        appliancePostBySp(RestURL.DEPLOYMENT, old_rest1, self.sps[0])

        old_rest2 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.old_rest2 = copy.deepcopy(old_rest2)
        old_rest2['modeIfs'][1]['applianceIPs'][0]['behindNAT'] = "auto"
        old_rest2['modeIfs'][2]['applianceIPs'][0]['behindNAT'] = "auto"
        appliancePostBySp(RestURL.DEPLOYMENT, old_rest2, self.sps[1])

        old_rest3 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.old_rest3 = copy.deepcopy(old_rest3)
        old_rest3['modeIfs'][1]['applianceIPs'][0]['behindNAT'] = "auto"
        old_rest3['modeIfs'][2]['applianceIPs'][0]['behindNAT'] = "auto"
        appliancePostBySp(RestURL.DEPLOYMENT, old_rest3, self.sps[2])

    def restore(self):
        self.removeHA()
        self.restoreNATPortOnVR(self.vrs[1]['vr_sess'], self.tb_para['ecvb1-wan0-ip'],
                                self.tb_para['ecvb1-wan0-nat-ip'], self.udp_change_port)
        self.port = "10004"
        self.restoreNATPortOnVR(self.vrs[2]['vr_sess'], self.tb_para['ecvb1-wan1-ip'],
                                self.tb_para['ecvb1-wan1-nat-ip'], self.udp_change_port2)
        self.port = "12000"

    def restoreDeployment(self):
        self.step.genStep("Restore Deployment")
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest1, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest2, self.sps[1])
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest3, self.sps[2])

    def createIPSecUDPTunnels(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.startOverlayManager()
        self.applyOverlay('ha', {'primary': ['1','2'], 'backup': []})
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=6, loops=40, interval=20)
