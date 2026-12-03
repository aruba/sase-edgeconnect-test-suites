import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_nat_d,
    pytest.mark.datapath_nat_d,
    pytest.mark.test_ipsec_udp_change_nat_ip_ha_two_pairs_tunnel_up
]
class TestIPSecUDPChangeNATIPHATwoPairs(SystemVxoaNatDTemp, TestCase):
    """
    VXOA-51816: Create HA setup on both sides and use a NAT rule to translate the wan interface IPs to public IP.
    Verify that the tunnels are up and running
    author: Roxanne
    """
    def init_sp(self):
        self.sps_name = ['regnatd-ecva1', 'regnatd-ecva2', 'regnatd-ecvb1', 'regnatd-ecvb2']
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('a1')][0]['id']
        self.a2_ne = [x for x in appliances if x['hostName'].endswith('a2')][0]['id']
        self.b_ne = [x for x in appliances if x['hostName'].endswith('b1')][0]['id']
        self.b2_ne = [x for x in appliances if x['hostName'].endswith('b2')][0]['id']

    def init(self):
        self.isHA = True

    def test_ipsec_udp_change_nat_ip_ha_two_pairs_tunnel_up(self):
        # steps:
        # enable nat flag: wan0 and wan1, appliance a1, a2, b1, b2
        self.restore()
        self.restoreNATRuleOnVR()

        self.enableNATFlagUnderDeployment()
        self.configLabelsOnSP()
        self.configureHA()
        self.configureHA2()

        self.step.genStep("Configure NAT Rule on VR1")
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan0-ip'], None,
                                  self.tb_para['ecva1-wan0-nat-ip'], change=False)
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan1-ip'], None,
                                  self.tb_para['ecva1-wan1-nat-ip'], change=False)
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva2-wan0-ip'], None,
                                  self.tb_para['ecva2-wan0-nat-ip'], change=False)
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva2-wan1-ip'], None,
                                  self.tb_para['ecva2-wan1-nat-ip'], change=False)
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

        self.tunnel_mpls = "to_%s_MPLS1-MPLS1" % self.sps_name[2]
        self.tunnel_internet = "to_%s_INET1-INET1" % self.sps_name[3]
        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_mpls, self.tb_para['ecvb1-wan0-nat-ip'])
        self.verifyTunnelChanges(self.spsessions[1], self.tunnel_internet, self.tb_para['ecvb2-wan1-nat-ip'])

        self.restoreDeployment()

    def configLabelsOnSP(self):
        self.step.genStep('Configure Interface labels on appliances')
        # vxa1, mpls1, none; vxa2, none, inet1; vxb1,mpls1, none;  vxb2, none, inet1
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
            elif i == 1:
                sess.execute("system router %s ip %s label %s" % (
                    route_name_wan[1], wan_ips[1], self.wan_labels[self.drive_data['wan_labels'][1]]))
            elif i == 2:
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

        old_rest4 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[3])
        self.old_rest4 = copy.deepcopy(old_rest4)
        old_rest4['modeIfs'][1]['applianceIPs'][0]['behindNAT'] = "auto"
        old_rest4['modeIfs'][2]['applianceIPs'][0]['behindNAT'] = "auto"
        appliancePostBySp(RestURL.DEPLOYMENT, old_rest4, self.sps[3])

    def restore(self):
        self.removeHA()
        self.removeHA2()

    def restoreDeployment(self):
        self.step.genStep("Restore Deployment")
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest1, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest2, self.sps[1])
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest3, self.sps[2])
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest4, self.sps[3])

    def configureHA2(self):
        self.step.genStep('Configure HA on appliance A1 and A2')
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.a2_ne,
                           {"overlaySettings": {"ipsecUdpPort": "10004", "isUserDefinedIPSecUDPPort": True}})

        a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne)
        a2_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a2_ne)

        a_deployment['sysConfig']['haIf'] = "lan1"
        a2_deployment['sysConfig']['haIf'] = 'lan1'

        a_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "lan1", "applianceIPs": [
            {"ip": (lab_credentials.get('ip_2869')), "mask": 30, "wanNexthop": (lab_credentials.get('ip_2870')), "dhcp": False, "lanSide": False,
             "wanSide": True, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {"outbound": "4000"},
             "haif": True, "zone": 0, "vlan": 100}], "side": "wan"})

        a_deployment['modeIfs'].append({"devNum": "rtr5", "ifName": "lan1", "applianceIPs": [
            {"ip": (lab_credentials.get('ip_2872')), "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
             "wanSide": False, "label": "", "harden": 0, "behindNAT": "none",
             "maxBW": {}, "haif": True, "zone": 0, "vlan": 102}], "side": "lan"})

        a2_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "lan1", "applianceIPs": [
            {"ip": (lab_credentials.get('ip_2870')), "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
             "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {},
             "haif": True, "zone": 0, "vlan": 100}], "side": "lan"})
        a2_deployment['modeIfs'].append({"devNum": "rtr5", "ifName": "lan1", "applianceIPs": [
            {"ip": (lab_credentials.get('ip_2871')), "mask": 30, "wanNexthop": (lab_credentials.get('ip_2872')), "dhcp": False, "lanSide": False,
             "wanSide": True, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {"outbound": "4000"},
             "haif": True, "zone": 0, "vlan": 102}], "side": "wan"})

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne, a_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a2_ne, a2_deployment)

        postGmsRestSession(GmsRestURL.HAGROUPS,
            {"0": {"appliances": [{"nePk": self.a_ne, "haIf": "lan1"},{"nePk": self.a2_ne, "haIf": "lan1"}],
                   "subnet": (lab_credentials.get('ip_2868') + "/24"), "mask": 30, "vlanStart": 100},
             "1": {"appliances": [{"nePk": self.b_ne, "haIf": "lan1"},{"nePk": self.b2_ne, "haIf": "lan1"}],
                   "subnet": (lab_credentials.get('ip_2853') + "/24"), "mask": 30, "vlanStart": 100}})

        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)

    def removeHA2(self):
        a_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "4000", "maxInBWEnabled": False,
                       "maxInBW": "4000", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                       "inline": True,"license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "","ecTierBW": 0}},
            "modeIfs":[
            {"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan","applianceIPs": [{"ip": (lab_credentials.get('ip_1540')), "mask": "24", "subif": None,"wanNexthop": "", "wanSide": False,
                "lanSide": True, "dhcp": False, "harden": 0,"behindNAT": "none", "label": "", "maxBW": {}, "zone": 0, "comment": ""}]},
            {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan","applianceIPs": [{"ip": (lab_credentials.get('ip_1537')), "mask": "24", "subif": None,"wanNexthop": (lab_credentials.get('ip_1539')), "wanSide": True,
                "lanSide": False, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "","maxBW": {"outbound": "4000"}, "zone": 0, "comment": ""}]},
            {"devNum": "rtr3", "ifName": "wan1", "ifSide": "wan","applianceIPs": [{"ip": (lab_credentials.get('ip_1550')), "mask": "24", "subif": None,"wanNexthop": (lab_credentials.get('ip_1552')), "wanSide": True,
                "lanSide": False, "dhcp": False, "harden": 0,"behindNAT": "none", "label": "","maxBW": {"outbound": "4000"}, "zone": 0,"comment": ""}]}],"dpRoutes":[]
         }

        a2_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "4000", "maxInBWEnabled": False,
                        "maxInBW": "4000", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                        "inline": True,"license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "","ecTierBW": 0}},
            "modeIfs": [
            {"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan", "applianceIPs": [{"ip": (lab_credentials.get('ip_1541')), "mask": "24", "subif":  None, "wanNexthop": "", "wanSide": False,
                "lanSide": True, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "", "maxBW": {},"zone": 0, "comment": ""}]},
            {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan","applianceIPs": [{"ip": (lab_credentials.get('ip_1538')), "mask": "24", "subif": None,"wanNexthop": (lab_credentials.get('ip_1539')), "wanSide": True,
                "lanSide": False, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "", "maxBW": {"outbound": "4000"}, "zone": 0,"comment": ""}]},
            {"devNum": "rtr3", "ifName": "wan1", "ifSide": "wan", "applianceIPs": [{"ip": (lab_credentials.get('ip_1551')), "mask": "24", "subif": None, "wanNexthop": (lab_credentials.get('ip_1552')), "wanSide": True,
                "lanSide": False, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "","maxBW": {"outbound": "4000"}, "zone": 0, "comment": ""}]}],"dpRoutes":[]
         }

        self.step.genStep('Unconfigure HA')

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne, a_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a2_ne, a2_deployment)
        postGmsRestSession(GmsRestURL.HAGROUPS, {})

        time.sleep(20)

    def createIPSecUDPTunnels(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.startOverlayManager()
        self.applyOverlay('ha', {'primary': ['1','2'], 'backup': []})
        time.sleep(30)
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=2, loops=40, interval=20)
        self.tCli.verifyTunnelsUpCount(self.spsessions[1], max_tun=2, loops=40, interval=20)
        self.tCli.verifyTunnelsUpCount(self.spsessions[2], max_tun=2, loops=40, interval=20)
        self.tCli.verifyTunnelsUpCount(self.spsessions[3], max_tun=2, loops=40, interval=20)
