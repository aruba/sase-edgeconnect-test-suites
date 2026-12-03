import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_nat_d,
    pytest.mark.datapath_nat_d,
    pytest.mark.test_ipsec_udp_change_ha_link_subnet_tunnel_rebuild
]
class TestIPSecUDPChangeHALinkSubnetVerifyTunnelRebuild(SystemVxoaNatDTemp, TestCase):
    """
    VXOA-51812: Apply NAT on Edge-HA side of links. Verify that tunnels are up.
    Now change the IP address for HA link from <redacted-ip>/24 to some other subnet and
    verify that the tunnels are rebuilt
    author: Roxanne
    """
    def init(self):
        self.isHA = True

    def test_ipsec_udp_change_ha_link_subnet_tunnel_rebuild(self):
        # steps:
        # enable nat flag: wan0 and wan1, appliance a, b1, b2
        # change ha link subnet
        # change ha link vlan range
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

        self.updateHASubnet()

        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_mpls, self.tb_para['ecvb1-wan0-nat-ip'])
        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_internet, self.tb_para['ecvb2-wan1-nat-ip'])

        self.updateHAVlanRange()

        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_mpls, self.tb_para['ecvb1-wan0-nat-ip'])
        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_internet, self.tb_para['ecvb2-wan1-nat-ip'])

        self.restoreDeployment()

    def updateHASubnet(self):
        self.step.genStep('Update HA subnet to %s' % (lab_credentials.get('ip_2868') + "/24"))
        postGmsRestSession(GmsRestURL.HAGROUPS, {
            "0": {"appliances": [{"nePk": self.b_ne, "haIf": "lan1"}, {"nePk": self.b2_ne, "haIf": "lan1"}],
                  "subnet": (lab_credentials.get('ip_2868') + "/24"), "mask": 30, "vlanStart": 100}})
        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)

    def updateHAVlanRange(self):
        self.step.genStep('Update HA Vlan start from option from 100 to 200')
        postGmsRestSession(GmsRestURL.HAGROUPS, {
            "0": {"appliances": [{"nePk": self.b_ne, "haIf": "lan1"}, {"nePk": self.b2_ne, "haIf": "lan1"}],
                  "subnet": (lab_credentials.get('ip_2868') + "/24"), "mask": 30, "vlanStart": 200}})
        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)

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

    def restoreDeployment(self):
        self.step.genStep("Restore Deployment")
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest1, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest2, self.sps[1])
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest3, self.sps[2])

