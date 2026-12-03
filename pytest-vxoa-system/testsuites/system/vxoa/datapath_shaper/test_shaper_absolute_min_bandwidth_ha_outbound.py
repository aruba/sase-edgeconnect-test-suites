import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_shaper2,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_absolute_min_bandwidth_ha_outbound
]
class TestShaperAbsoluteMinBandwidthHAOutbound(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32493: HA cluster with shaper

    author: yizhang
    """

    def init(self):
        self.max_bw = 50000
        self.sps_name = ['a', 'c', 'b']
        self.tgs_name = ['tga', 'tgb']
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '1', '1', '1', '1']
        self.min_bw_pc = [10, 20, 30, 20, 10]
        self.min_bw_abs = [8000, 4500, 5000, 12000, 2500]
        self.spb_wan0 = self.tb_params['ecvb-wan0-ip']
        self.spa_wan0 = self.tb_params['ecva-wan0-ip']

    def getOtherBw(self):
        bw1 = appliancePostBySp(RestURL.REALTIME_STATS,
                                {"type": "tunnel", "name": self.underlay_tunnels[0]['id'], "filter": "0"}, self.sps[0])
        bw2 = appliancePostBySp(RestURL.REALTIME_STATS,
                                {"type": "tunnel", "name": self.underlay_tunnels[1]['id'], "filter": "0"}, self.sps[0])
        bw3 = appliancePostBySp(RestURL.REALTIME_STATS,
                                {"type": "tunnel", "name": self.overlay_tunnel[0]['id'], "filter": "0"}, self.sps[0])
        return [bw1, bw2, bw3]

    def getExpBW(self):
        bw1 = max(self.max_bw * self.min_bw_pc[0] / 100, self.min_bw_abs[0])  # 8000
        bw2 = max(self.max_bw * self.min_bw_pc[1] / 100, self.min_bw_abs[1])  # 10000
        bw3 = max(self.max_bw * self.min_bw_pc[2] / 100, self.min_bw_abs[2])  # 15000
        bw4 = max(self.max_bw * self.min_bw_pc[3] / 100, self.min_bw_abs[3])  # 12000
        bw5 = max(self.max_bw * self.min_bw_pc[4] / 100, self.min_bw_abs[4])  # 5000

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5, 0, self.max_bw, self.max_bw]

    def restoreShaper(self):
        self.step.genInfo("Restore default settings for total wan shaper.")
        if compareApplianceVersion(self.spsessions[0], '8.1.9'):
            def_shaper = {"wan": {"max_bw": self.max_bw, "dyn_bw_enable": 'false', "accuracy": 5000, "enable": 'true',
                                  "traffic-class": self.def_tc}}
        else:
            def_shaper = {
                "wan": {"max_bw": self.max_bw, "accuracy": 5000, "enable": 'true', "traffic-class": self.def_tc}}
        list(map(lambda x: appliancePostBySp(RestURL.SHAPERS, def_shaper, x), self.sps))
        list(map(lambda x: appliancePostBySp(RestURL.SHAPERS_INBOUND, {}, x), self.sps))
        def_max_bw = {"max_bw": self.max_bw}
        list(map(lambda x: appliancePostBySp(RestURL.SHAPERS_PASSTHROUGH, def_max_bw, x), self.sps))

        self.step.genStep("Configure interfaces %s bandwith with the max one." % self.direction)
        self.spsessions[2].execute("system router rtr2 ip %s outbound-max-bw %s" % (self.spb_wan0, self.max_bw))
        self.spsessions[2].execute("system router rtr2 ip %s inbound-max-bw %s" % (self.spb_wan0, self.max_bw))
        self.spsessions[0].execute("system router rtr3 ip %s outbound-max-bw %s" % (self.spa_wan0, self.max_bw))
        self.spsessions[0].execute("system router rtr3 ip %s inbound-max-bw %s" % (self.spa_wan0, self.max_bw))

        self.step.genStep("Erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

    def configureHA(self):
        self.step.genStep('Configure HA')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.ecva_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        self.ecvb_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        self.ecvc_ne = [x for x in appliances if x['hostName'].endswith('c')][0]['id']
        ecva_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "50000", "maxInBWEnabled": False,
                          "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True, "haIf": "lan1",
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "",
                                      "ecTierBW": 0}}, "modeIfs": [{"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1608')), "mask": "24",
                                                                         "subif": None, "wanNexthop": "",
                                                                         "wanSide": False, "lanSide": True,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "", "maxBW": {},
                                                                         "zone": 0, "comment": "", "version": 4}]},
                                                                   {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1605')), "mask": "24",
                                                                         "subif": None, "wanNexthop": (lab_credentials.get('ip_1604')),
                                                                         "wanSide": True, "lanSide": False,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "1",
                                                                         "maxBW": {"outbound": "50000"}, "zone": 0,
                                                                         "comment": "", "version": 4}]},
                                                                   {"devNum": "rtr3", "ifName": "lan1",
                                                                    "applianceIPs": [{"ip": (lab_credentials.get('ip_2854')), "mask": 30,
                                                                                      "wanNexthop": (lab_credentials.get('ip_2855')),
                                                                                      "dhcp": False, "lanSide": False,
                                                                                      "wanSide": True, "label": "2",
                                                                                      "harden": 0, "behindNAT": "none",
                                                                                      "maxBW": {"outbound": "50000",
                                                                                                "inbound": "50000"},
                                                                                      "haif": True, "zone": 0,
                                                                                      "vlan": 100}], "side": "wan"},
                                                                   {"devNum": "rtr4", "ifName": "lan1",
                                                                    "applianceIPs": [{"ip": (lab_credentials.get('ip_2858')), "mask": 30,
                                                                                      "wanNexthop": "", "dhcp": False,
                                                                                      "lanSide": True, "wanSide": False,
                                                                                      "label": "", "harden": 0,
                                                                                      "behindNAT": "none", "maxBW": {},
                                                                                      "haif": True, "zone": 0,
                                                                                      "vlan": 101}], "side": "lan"}],
            "dpRoutes": [], "dhcpFailover": {}}

        ecvc_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "50000", "maxInBWEnabled": False,
                          "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True, "haIf": "lan1",
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "",
                                      "ecTierBW": 0}}, "modeIfs": [{"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1609')), "mask": "24",
                                                                         "subif": None, "wanNexthop": "",
                                                                         "wanSide": False, "lanSide": True,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "", "maxBW": {},
                                                                         "zone": 0, "comment": "", "version": 4}]},
                                                                   {"devNum": "rtr3", "ifName": "wan0", "ifSide": "wan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1623')), "mask": "24",
                                                                         "subif": None, "wanNexthop": (lab_credentials.get('ip_1622')),
                                                                         "wanSide": True, "lanSide": False,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "2",
                                                                         "maxBW": {"inbound": "50000",
                                                                                   "outbound": "50000"}, "zone": 0,
                                                                         "comment": "", "version": 4}]},
                                                                   {"devNum": "rtr2", "ifName": "lan1",
                                                                    "applianceIPs": [{"ip": (lab_credentials.get('ip_2855')), "mask": 30,
                                                                                      "wanNexthop": "", "dhcp": False,
                                                                                      "lanSide": True, "wanSide": False,
                                                                                      "label": "", "harden": 0,
                                                                                      "behindNAT": "none", "maxBW": {},
                                                                                      "haif": True, "zone": 0,
                                                                                      "vlan": 100}], "side": "lan"},
                                                                   {"devNum": "rtr4", "ifName": "lan1",
                                                                    "applianceIPs": [{"ip": (lab_credentials.get('ip_2857')), "mask": 30,
                                                                                      "wanNexthop": (lab_credentials.get('ip_2858')),
                                                                                      "dhcp": False, "lanSide": False,
                                                                                      "wanSide": True, "label": "1",
                                                                                      "harden": 0, "behindNAT": "none",
                                                                                      "maxBW": {"outbound": "50000"},
                                                                                      "haif": True, "zone": 0,
                                                                                      "vlan": 101}], "side": "wan"}],
            "dpRoutes": [], "dhcpFailover": {}}
        ecvb_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "50000", "maxInBWEnabled": False,
                          "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True,
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "",
                                      "ecTierBW": 0}}, "modeIfs": [{"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1621')), "mask": "24",
                                                                         "subif": None, "wanNexthop": "",
                                                                         "wanSide": False, "lanSide": True,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "", "maxBW": {},
                                                                         "zone": 0, "comment": "", "version": 4}]},
                                                                   {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1619')), "mask": "24",
                                                                         "subif": None, "wanNexthop": (lab_credentials.get('ip_1618')),
                                                                         "wanSide": True, "lanSide": False,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "1",
                                                                         "maxBW": {"outbound": "50000"}, "zone": 0,
                                                                         "comment": "", "version": 4},
                                                                        {"ip": (lab_credentials.get('ip_1620')), "mask": "24", "vlan": "",
                                                                         "subif": None, "wanNexthop": (lab_credentials.get('ip_1618')),
                                                                         "wanSide": True, "lanSide": False,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "2",
                                                                         "maxBW": {"outbound": "50000"}, "zone": 0,
                                                                         "comment": "", "version": 4}]},
                                                                   {"devNum": "rtr3", "ifName": "wan1", "ifSide": "wan",
                                                                    "applianceIPs": [
                                                                        {"ip": "", "mask": "", "subif": None,
                                                                         "wanNexthop": "", "wanSide": True,
                                                                         "lanSide": False, "dhcp": True, "harden": 0,
                                                                         "behindNAT": "none", "label": "",
                                                                         "maxBW": {"outbound": "50000"}, "zone": 0,
                                                                         "comment": "", "version": 4}]}],
            "dpRoutes": [], "dhcpFailover": {}}
        # ha_data = {"0": {"appliances": [{"nePk": self.ecva_ne, "haIf": "lan1"}, {"nePk": self.ecvc_ne, "haIf": "lan1"}],
        #                  "subnet": "<redacted-ip>/24", "mask": 30, "vlanStart": 100}}
        ha_data = {
            "0": {
                "appliances": [
                    {
                        "nePk": self.ecva_ne,
                        "haIf": "lan1",
                        "haSyncInfo": {
                            "haSyncInterface": "lan1.164",
                            "localIP": (lab_credentials.get('ip_2867')),
                            "peerIP": (lab_credentials.get('ip_2866')),
                            "vlanMask": 0
                        }
                    },
                    {
                        "nePk": self.ecvc_ne,
                        "haIf": "lan1",
                        "haSyncInfo": {
                            "haSyncInterface": "lan1.164",
                            "localIP": (lab_credentials.get('ip_2866')),
                            "peerIP": (lab_credentials.get('ip_2867')),
                            "vlanMask": 0
                        }
                    }
                ],
                "subnet": (lab_credentials.get('ip_2853') + "/24"),
                "mask": 30,
                "vlanStart": 100
            }
        }
        for i in range(10):
            try:
                postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecva_ne, ecva_deployment)
                postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecvb_ne, ecvb_deployment)
                postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.ecvc_ne, ecvc_deployment)
                postGmsRestSession(GmsRestURL.HAGROUPS, ha_data)
                break
            except Exception as e:
                self.step.genStep("Failed to apply HA deployment: %s." % e)
                self.step.genStep("Sleep 30 seconds and try again.")
                time.sleep(30)
        if i == 9:
            raise Exception("Failed to apply HA deployment.")
        self.step.genStep('Configure VRRP on appliance on spa and spb.')
        vrrp_cmds_spa = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_1607')),
                         "interface lan0 vrrp 50 admin up",
                         "interface lan0 vrrp 50 priority 118"]
        for cmd in vrrp_cmds_spa:
            self.spsessions[1].execute(cmd)
        vrrp_cmds_spc = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_1607')),
                         "interface lan0 vrrp 50 admin up",
                         "interface lan0 vrrp 50 priority 128"]
        for cmd in vrrp_cmds_spc:
            self.spsessions[0].execute(cmd)
        self.step.genStep("Update different IPSec UDP Ports for appliances.")
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.ecva_ne,
                           {"overlaySettings": {"ipsecUdpPort": "13010", "isUserDefinedIPSecUDPPort": True},
                            "contact": {"name": "", "email": ""},
                            "location": {"address": "", "address2": "", "city": "", "country": "", "state": "",
                                         "zipCode": ""}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.ecvc_ne,
                           {"overlaySettings": {"ipsecUdpPort": "13000", "isUserDefinedIPSecUDPPort": True},
                            "contact": {"name": "", "email": ""},
                            "location": {"address": "", "address2": "", "city": "", "country": "", "state": "",
                                         "zipCode": ""}})
        overlay_json = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        overlay_json['enable'] = True
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, overlay_json)

    def removeHA(self):
        a_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "50000", "maxInBWEnabled": False,
                          "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True,
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "",
                                      "ecTierBW": 0}}, "modeIfs": [{"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1608')), "mask": "24",
                                                                         "subif": None, "wanNexthop": "",
                                                                         "wanSide": False, "lanSide": True,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "", "maxBW": {},
                                                                         "zone": 0, "comment": "", "version": 4}]},
                                                                   {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1605')), "mask": "24",
                                                                         "subif": None, "wanNexthop": (lab_credentials.get('ip_1604')),
                                                                         "wanSide": True, "lanSide": False,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "1",
                                                                         "maxBW": {"outbound": "50000"}, "zone": 0,
                                                                         "comment": "", "version": 4}]},
                                                                   {"devNum": "rtr3", "ifName": "wan1", "ifSide": "wan",
                                                                    "applianceIPs": [{"ip": "", "mask": "", "vlan": "",
                                                                                      "subif": None, "wanNexthop": "",
                                                                                      "wanSide": True, "lanSide": False,
                                                                                      "dhcp": True, "harden": 0,
                                                                                      "behindNAT": "none", "label": "2",
                                                                                      "maxBW": {"outbound": "50000"},
                                                                                      "zone": 0, "comment": "",
                                                                                      "version": 4}]}], "dpRoutes": [],
            "dhcpFailover": {}}
        c_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "50000", "maxInBWEnabled": False,
                          "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True,
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "",
                                      "ecTierBW": 0}}, "modeIfs": [{"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1609')), "mask": "24",
                                                                         "subif": None, "wanNexthop": "",
                                                                         "wanSide": False, "lanSide": True,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "", "maxBW": {},
                                                                         "zone": 0, "comment": "", "version": 4}]},
                                                                   {"devNum": "rtr2", "ifName": "lan2", "ifSide": "lan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1625')), "mask": "24", "vlan": "",
                                                                         "subif": None, "wanNexthop": "",
                                                                         "wanSide": False, "lanSide": True,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "", "maxBW": {},
                                                                         "zone": 0, "comment": "", "version": 4}]},
                                                                   {"devNum": "rtr3", "ifName": "wan0", "ifSide": "wan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1623')), "mask": "24",
                                                                         "subif": None, "wanNexthop": (lab_credentials.get('ip_1622')),
                                                                         "wanSide": True, "lanSide": False,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "1",
                                                                         "maxBW": {"inbound": "50000",
                                                                                   "outbound": "50000"}, "zone": 0,
                                                                         "comment": "", "version": 4}]}],
            "dpRoutes": [], "dhcpFailover": {}}
        b_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "50000", "maxInBWEnabled": False,
                          "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True,
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "",
                                      "ecTierBW": 0}}, "modeIfs": [{"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1621')), "mask": "24",
                                                                         "subif": None, "wanNexthop": "",
                                                                         "wanSide": False, "lanSide": True,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "", "maxBW": {},
                                                                         "zone": 0, "comment": "", "version": 4}]},
                                                                   {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan",
                                                                    "applianceIPs": [
                                                                        {"ip": (lab_credentials.get('ip_1619')), "mask": "24",
                                                                         "subif": None, "wanNexthop": (lab_credentials.get('ip_1618')),
                                                                         "wanSide": True, "lanSide": False,
                                                                         "dhcp": False, "harden": 0,
                                                                         "behindNAT": "none", "label": "1",
                                                                         "maxBW": {"outbound": "50000"}, "zone": 0,
                                                                         "comment": "", "version": 4}]},
                                                                   {"devNum": "rtr3", "ifName": "wan1", "ifSide": "wan",
                                                                    "applianceIPs": [
                                                                        {"ip": "", "mask": "", "subif": None,
                                                                         "wanNexthop": "", "wanSide": True,
                                                                         "lanSide": False, "dhcp": True, "harden": 0,
                                                                         "behindNAT": "none", "label": "2",
                                                                         "maxBW": {"outbound": "50000"}, "zone": 0,
                                                                         "comment": "", "version": 4}]}],
            "dpRoutes": [], "dhcpFailover": {}}
        self.step.genStep('Unconfigure HA')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        c_ne = [x for x in appliances if x['hostName'].endswith('c')][0]['id']

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % a_ne, a_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne, b_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % c_ne, c_deployment)
        postGmsRestSession(GmsRestURL.HAGROUPS, {})

        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)

    def adminDownPrimaryLink(self, ifdown=True):
        self.step.genStep("Admin down the primary link, make the traffic go to the backup-ha link.")
        self.spsessions[0].execute("interface tunnel %s admin down" % self.underlay_tunnels[0]['id'])
        self.step.genInfo("Sleep 30 seconds.")
        time.sleep(30)

    def test_shaper_absolute_min_bandwidth_ha_outbound(self):
        self.configureHA()
        self.restoreOverlay()
        tmp_sess = list(self.spsessions)
        self.spsessions = [tmp_sess[2]]  # Only verify tunnel up count number on vxb
        self.applyOverlay('he', {'primary': ['1'], 'backup': ['2']})
        self.spsessions = list(tmp_sess)

        peer_name = self.sps[2]['name']
        self.underlay_tunnels = [
            applianceGetBySp('tunnelAliases?limit=10&matchingAlias=%s_MPLS1' % peer_name, self.sps[0])[0]]
        self.underlay_tunnels.append(
            applianceGetBySp('tunnelAliases?limit=10&matchingAlias=%s_INET1' % peer_name, self.sps[0])[0])
        self.overlay_tunnel = applianceGetBySp('bondedTunnels/aliases?limit=10&matchingAlias=%s' % peer_name,
                                               self.sps[0])
        self.adminDownPrimaryLink()
        self.systemVxoaShaperTemp()

    def restore(self):
        self.restoreOverlay()
        self.removeHA()
