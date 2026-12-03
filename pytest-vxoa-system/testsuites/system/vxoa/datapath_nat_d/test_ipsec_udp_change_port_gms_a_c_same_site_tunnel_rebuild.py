import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_nat_d,
    pytest.mark.datapath_nat_d,
    pytest.mark.test_ipsec_udp_change_port_gms_a_c_same_site_tunnel_rebuild
]
class TestIPSecUDPChangePortGMSACSameSiteVerifyTunnelRebuild(SystemVxoaNatDTemp, TestCase):
    """
    VXOA-51810: Add appliances A and C to same site. Create IPSEC UDP tunnels between appliances A, B and C.
    Tunnels will not form between appliances A and C. Change the default port on orchestrator from 12000 to 13000.
    Verify that the tunnels are re-built with the new ports
    author: Roxanne
    """
    def init_sp(self):
        self.sps_name = ['regnatd-ecva1', 'regnatd-ecvb1', 'regnatd-ecvc']
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('a1')][0]['id']
        self.b_ne = [x for x in appliances if x['hostName'].endswith('b1')][0]['id']
        self.c_ne = [x for x in appliances if x['hostName'].endswith('c')][0]['id']

    def init(self):
        self.udp_change_port = "13000"

    def test_ipsec_udp_change_port_gms_a_c_same_site_tunnel_rebuild(self):
        # steps:
        # configure appliance a and c in same site
        # appliance a: wan0 label: MPLS1
        # appliance c: wan0 label: INET1
        # create ipsec udp tunnels in a,b,c
        # a-c should no tunnel
        # change udp port on gms: 12000 -> 13000 appliance b
        # change udp port on gms: 12000 -> 13000 appliance a
        # change udp port on gms: 12000 -> 14000 appliance c
        self.restore()
        self.restoreNATRuleOnVR()
        self.changeUdpPort()
        self.__configSameSiteName()
        self.enableNATFlagUnderDeployment()
        self.configLabelsOnSP()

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

        # change default ipsec udp port
        self.step.genStep("Change default IPSec Udp Port to %s on appliance ECVB1" % self.udp_change_port)
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.b_ne,
                           {"overlaySettings": {"ipsecUdpPort": self.udp_change_port, "isUserDefinedIPSecUDPPort": True}})
        time.sleep(10)
        # a-b,c-b
        self.checkNATIPAndPortOnGMS(self.a_ne, self.tb_para['ecvb1-wan0-nat-ip'], self.udp_change_port,
                                    self.spsessions[0], self.tunnel_mpls)
        self.tunnel_internet = "to_%s_INET1-INET1" % self.sps_name[1]
        self.checkNATIPAndPortOnGMS(self.c_ne, self.tb_para['ecvb1-wan1-nat-ip'], self.udp_change_port,
                                    self.spsessions[2], self.tunnel_internet)

        self.step.genStep("Change default IPSec Udp Port to %s on appliance ECVA1" % self.udp_change_port)
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.a_ne,
                           {"overlaySettings": {"ipsecUdpPort": self.udp_change_port, "isUserDefinedIPSecUDPPort": True}})
        time.sleep(10)
        # b-a
        self.tunnel_mpls = "to_%s_MPLS1-MPLS1" % self.sps_name[0]
        self.checkNATIPAndPortOnGMS(self.b_ne, self.tb_para['ecva1-wan0-nat-ip'], self.udp_change_port,
                                    self.spsessions[1], self.tunnel_mpls)

        self.udp_change_port = "14000"
        self.step.genStep("Change default IPSec Udp Port to %s on appliance ECVC" % self.udp_change_port)
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.c_ne,
                           {"overlaySettings": {"ipsecUdpPort": self.udp_change_port, "isUserDefinedIPSecUDPPort": True}})
        time.sleep(10)
        # b-c
        self.tunnel_internet = "to_%s_INET1-INET1" % self.sps_name[2]
        self.checkNATIPAndPortOnGMS(self.b_ne, self.tb_para['ecvc-wan0-ip'], self.udp_change_port,
                                    self.spsessions[1], self.tunnel_internet)

    def __configSameSiteName(self, site_name="sitey"):
        self.step.genStep('Configure same site name for Appliance A and C: %s' % site_name)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        appliance = []
        app_data_a = [x for x in appliances if x['hostName'].endswith('a1')][0]
        app_data_c = [x for x in appliances if x['hostName'].endswith('c')][0]
        appliance.append(app_data_a)
        appliance.append(app_data_c)
        for app_data in appliance:
            app_info = {
                "id": app_data['id'],
                "IP": app_data['ip'],
                "networkRole": app_data['networkRole'],
                "userName": app_data['userName'],
                "password": "",
                "webProtocolType": app_data['webProtocolType'],
                "site": "%s" % site_name
            }
            postGmsRestSession(GmsRestURL.APPLIANCE_NEPK % app_data['id'], app_info)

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

    def configLabelsOnSP(self):
        self.step.genStep('Configure Interface labels on appliances')
        # vxa1, mpls1; vxb1, mpls1, inet1; vxc, inet1
        for i, sess in enumerate(self.spsessions):
            script = self.sps[i]['init_script'].split('\r\n')
            create_cmd = [x for x in script if 'system router' in x and 'outbound-max-bw' in x]
            self.step.genInfo('create_cmd are %s' % create_cmd)
            if i != 2:
                route_name_wan = [create_cmd[1].split()[2], create_cmd[2].split()[2]]
                # rtr2-wan0, rtr3-wan1
                wan_ips = [create_cmd[1].split()[4], create_cmd[2].split()[4]]
                if i == 0:
                    sess.execute("system router %s ip %s label %s" % (
                        route_name_wan[0], wan_ips[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
                elif i == 1:
                    sess.execute("system router %s ip %s label %s" % (
                        route_name_wan[0], wan_ips[0], self.wan_labels[self.drive_data['wan_labels'][0]]))
                    sess.execute("system router %s ip %s label %s" % (
                        route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
            else:
                sess.execute("system router rtr2 dhcp vlan 0 label %s" % (self.wan_labels[self.drive_data['wan_labels'][1]]))

            sess.execute("shaper outbound wan max-bandwidth 4000")
            sess.execute("shaper inbound wan max-bandwidth 4000")

    def createIPSecUDPTunnels(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.startOverlayManager()
        self.applyOverlay('ha', {'primary': ['1','2'], 'backup': []})
        # a, no tunnel with c
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=2, loops=40, interval=20)
        self.tCli.verifyTunnelsUpCount(self.spsessions[1], max_tun=4, loops=40, interval=20)
        self.tCli.verifyTunnelsUpCount(self.spsessions[2], max_tun=2, loops=40, interval=20)

    def restorePort(self):
        self.default_port = "12000"
        self.step.genStep("Restore ipsec udp port to %s" % self.default_port)
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.a_ne,
                           {"overlaySettings": {"ipsecUdpPort": self.default_port, "isUserDefinedIPSecUDPPort": True}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.b_ne,
                           {"overlaySettings": {"ipsecUdpPort": self.default_port, "isUserDefinedIPSecUDPPort": True}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.c_ne,
                           {"overlaySettings": {"ipsecUdpPort": self.default_port, "isUserDefinedIPSecUDPPort": True}})

    def restore(self):
        self.restorePort()
        self.__configSameSiteName(site_name="")

    def changeUdpPort(self):
        self.step.genStep("Change appliance ECVC upp port to 10004, same site should different udp port ")
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.c_ne,
                           {"overlaySettings": {"ipsecUdpPort": "10004", "isUserDefinedIPSecUDPPort": True}})

    def restoreDeployment(self):
        self.step.genStep("Restore Deployment")
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest1, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest2, self.sps[1])
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest3, self.sps[2])