import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.security_policy_rule_check,
    pytest.mark.test_aa_security_policy_rule_check_setup
]
class TestAaSecurityPolicyRuleCheckSetup(SystemVxoaSecurityPolicyRuleCheckTemp,SystemVxoaVRFTemp, TestCase):
    """
    VXOA-60428 : test_aa_security_policy_rule_check_setup
    CFD VXOA-54702 and GMS-17882 , TE-803
    1. Create 2 LAN labels
    2. Create sub-interface with ipod1 label
    3. Create overlay with ACLs
    4. Create security policy
    5. Send flows
    6. verify flows
    Features covered: Security policy rule, ACL, VLAN
    author: bharath.g-m
    """

    def init(self):
        # VXs
        self.sp_name = ['autovrfhp-ecva', 'autovrfhp-ecvb', 'autovrfhp-ecvc']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # TGs
        self.tgs_name = ['autovrfhp-tga1', 'autovrfhp-tgb1']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        # vxa wan0
        self.spa_wan0 = self.tb_para['ecva-wan0-ip']
        # vxa lan0
        self.spa_lan0 = self.tb_para['ecva-lan0-ip']
        # vxa wan0
        self.spb_wan0 = self.tb_para['ecvb-wan0-ip']
        # vxa lan0
        self.spb_lan0 = self.tb_para['ecvb-lan0-ip']
        # vxc wan0
        self.spc_wan0 = self.tb_para['ecvc-wan0-ip']
        # sometime outbound tunnel is 'None' for iperf return
        self.exp_tn = ['to_autovrfhp-ecvb_hairpin_vrf', 'to_autovrfhp-ecva_hairpin_vrf', 'None']
        json_data = {
          "wan": {
            "1": {
              "name": "MPLS1",
              "active": True,
              "topology": 0
            },
            "2": {
              "name": "INET1",
              "active": True,
              "topology": 0
            },
            "3": {
              "name": "LTE",
              "active": True,
              "topology": 2
            },
            "6": {
              "name": "INET2",
              "active": True,
              "topology": 0
            },
            "7": {
              "name": "MPLS2",
              "active": True,
              "topology": 0
            }
          },
          "lan": {
            "4": {
              "name": "Voice",
              "active": True,
              "topology": 0
            },
            "5": {
              "name": "Data",
              "active": True,
              "topology": 0
            }
          }
        }
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, json_data)
        # Create lan labels
        self.create_label(type="lan", name=self.new_lan_labels[0], active=True)
        self.create_label(type="lan", name=self.new_lan_labels[1], active=True)

    def test_aa_security_policy_rule_check_setup(self):
        self.confgiHairPin(self.spsessions[2], 'enable')
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.enableRegionalRouting()
        self.unassignRegions()
        self.removeRegions()
        self.addRegions()
        self.assignRegions()
        json_data={
          "id": "%s" % self.hub_nepk,
          "networkRole": 1,
          "site": "",
          "sitePriority": 0
        }
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.hub_nepk, json_data)
        json_data = {
            "id": "%s" % self.hub2_nepk,
            "networkRole": 1,
            "site": "",
            "sitePriority": 0
        }
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.hub2_nepk, json_data)
        #
        self.enable_vrf()
        #
        self.add_segments(segments=self.all_segments)
        #

        self.enableSubnetSharing_vrf(self.sps)
        # enable hair-pin on hub
        self.confgiHairPin(self.spsessions[2], 'enable')

        # Create Overlay
        self.configOverlay()
        self.step.genStep("add route in tga to tgb")
        try:
            self.traffic_sess = self.tgs[0]['tgsess']
            self.traffic_sess.execute(
                "ip route add %s/32 via %s" % (
                    self.tgs[1]['datapath_ip'], self.spa_lan0))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        self.step.genStep("add route in tgb to tga")
        try:
            self.traffic_sess = self.tgs[1]['tgsess']
            self.traffic_sess.execute(
                "ip route add %s/32 via %s" % (
                    self.tgs[0]['datapath_ip'], self.spb_lan0))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        # erase network memory
        self.systemNetworkMemoryErase()