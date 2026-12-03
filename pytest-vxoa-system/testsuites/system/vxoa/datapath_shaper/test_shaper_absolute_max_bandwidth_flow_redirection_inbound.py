import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from retry import retry


pytestmark = [
    pytest.mark.systemtest_vxoa_shaper2,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_absolute_max_bandwidth_flow_redirection_inbound
]
class TestShaperAbsoluteMaxBandwidthFlowRedirectionInbound(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32490: Flow redirection with shaper

    author: yizhang
    """

    def init(self):
        self.fr_interface = 'lan0'
        self.sps_name = ['ecvc', 'ecva', 'ecvb']
        # TGs
        self.tgs_name = ['tga', 'tgb']
        # wan0
        self.spa_wan0 = self.tb_params['ecva-wan0-ip']
        self.spb_wan0 = self.tb_params['ecvb-wan0-ip']
        self.spc_wan0 = self.tb_params['ecvc-wan0-ip']
        # lan0
        self.spa_lan0 = self.tb_params['ecva-lan0-ip']
        self.spc_lan0 = self.tb_params['ecvc-lan0-ip']
        # Tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['c2b', self.spc_wan0, self.spb_wan0, 0],
            ['a2b', self.spa_wan0, self.spb_wan0, 1],
            ['b2c', self.spb_wan0, self.spc_wan0, 2],
            ['b2a', self.spb_wan0, self.spa_wan0, 2]
        ]
        # verify tunnels
        self.exp_tn = [1, 1, 2]
        self.flowRedirections = {self.fr_interface: [self.spa_lan0, self.spc_lan0]}
        # shaper
        self.protocol = 'tcp'
        self.direction = 'inbound'
        self.max_bw = 50000
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '2', '3', '4', '5']
        self.max_bw_pc = [100, 100, 10, 80, 50]
        self.max_bw_abs = [12500, 10000, 40000, 8000, 25000]
        self.min_bw_pc = [100, 100, 100, 100, 100]
        self.realtime_inbound_filter = 'WRX_BYTES'
        self.deviation = 0.1


    def getExpBW(self):
        bw1 = min(self.max_bw * self.max_bw_pc[0] / 100, self.max_bw_abs[0]) #12500
        bw2 = min(self.max_bw * self.max_bw_pc[1] / 100, self.max_bw_abs[1]) #10000
        bw3 = min(self.max_bw * self.max_bw_pc[2] / 100, self.max_bw_abs[2]) #5000
        bw4 = min(self.max_bw * self.max_bw_pc[3] / 100, self.max_bw_abs[3]) #8000
        bw5 = self.max_bw - bw1 - bw2 - bw3 - bw4 #14500

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5]

    def __configTunnels(self):
        # Create tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        for num, sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sps_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto gre" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s ipsec enable" % tn[0])
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Verify tunnels are created and up/active
        for i, sess in enumerate(self.spsessions):
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (self.exp_tn[i], self.sps_name[i]))
            count = 0
            for j in range(30):
                response = sess.execute("show tunnel summary")
                count = response.count("Up - Active")
                pt_count = response.count(("0.0.0.0"))
                count = count - pt_count
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == self.exp_tn[i]:
                    break
                time.sleep(10)
            assert_equal(count, self.exp_tn[i])

    def __configRoutePolicies(self):
        self.step.genStep('Delete all Route Policies on %s.' % self.sps_name[0])
        deleteRoutePolicies(self.spsessions[0])
        self.step.genStep('Add new Route Policies on %s.' % self.sps_name[0])
        self.spsessions[0].execute("route-map map1 10 match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 10 set tunnel c2b")
        self.step.genStep('Delete all Route Policies on %s.' % self.sps_name[2])
        deleteRoutePolicies(self.spsessions[2])
        self.step.genStep('Add new Route Policies on %s.' % self.sps_name[2])
        self.spsessions[2].execute("route-map map1 10 match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip']))
        self.spsessions[2].execute("route-map map1 10 set tunnel b2c")

    def __configFlowRedirection(self, sp, interface):
        self.__clearOldClusterPeer(sp)
        self.step.genStep("Enable Flow Redirection on %s on %s" % (interface, self.sps_name[sp]))
        self.spsessions[sp].execute('cluster interface %s' % interface)
        self.spsessions[sp].execute('cluster peer %s' % self.flowRedirections[interface][sp])
        self.spsessions[sp].execute('flow-redirection enable')

    def __clearOldClusterPeer(self, sp):
        self.step.genStep("Clear old cluster peer on %s" % self.sps_name[sp])
        for fr in self.flowRedirections:
            self.spsessions[sp].execute('no cluster peer %s' % self.flowRedirections[fr][sp])

    def __verifyClusterState(self, sp, interface, loops=10, interval=10):
        self.step.genStep("Verify Cluster State on %s" % self.sps_name[sp])
        cluster_if = ''
        cluster_ok = 0
        # Wait untill the peer state is OK
        for i in range(loops):
            response = self.spsessions[sp].execute('show cluster')
            cluster_if = re.findall(r'Cluster interface:\s*(\w+)', response, re.M)[0]
            cluster_ok = response.count('OK')
            if cluster_ok >= 1:
                break
            time.sleep(interval)
        assert_equal(cluster_if, interface)
        assert_true(cluster_ok >= 1)
        
    @retry(Exception, delay=15, tries=10)
    def __verifyFlowRedirection(self, sp, from_to, expected_flow):
        try:
            fr_str = 'To Owner' if from_to == 1 else 'From Peer'
            self.step.genStep("Verify Flow Redirection %s on %s" % (fr_str, self.sps_name[sp]))
            output = self.spsessions[sp].execute('show flow-redirection')
            fr_num = int(re.findall(r'TOTAL:\s*(\w+)', output, re.M)[from_to])
            self.step.genStep("TOTAL Flows of Flow Redirection: %s" % fr_num)
            assert_true(fr_num >= expected_flow)
        except Exception as error:
                logger.info(error)
                raise

    def restoreShaper(self):
        self.step.genInfo("Restore default settings for total wan shaper.")
        if compareApplianceVersion(self.spsessions[0],'8.1.9'):
            def_shaper = {"wan": {"max_bw": self.max_bw, "dyn_bw_enable": 'false', "accuracy": 5000, "enable": 'true', "traffic-class": self.def_tc}}
        else:
            def_shaper = {"wan": {"max_bw": self.max_bw, "accuracy": 5000, "enable": 'true',"traffic-class": self.def_tc}}
        list(map(lambda x: appliancePostBySp(RestURL.SHAPERS, def_shaper, x), self.sps))
        list(map(lambda x: appliancePostBySp(RestURL.SHAPERS_INBOUND, {}, x), self.sps))
        def_max_bw = {"max_bw": self.max_bw}
        list(map(lambda x: appliancePostBySp(RestURL.SHAPERS_PASSTHROUGH, def_max_bw, x), self.sps))

        self.step.genStep("Configure interfaces %s bandwith with the max one." % self.direction)
        self.spsessions[2].execute("system router rtr2 ip %s outbound-max-bw %s" % (self.spb_wan0, self.max_bw))
        self.spsessions[2].execute("system router rtr2 ip %s inbound-max-bw %s" % (self.spb_wan0, self.max_bw))
        self.spsessions[0].execute("system router rtr3 ip %s outbound-max-bw %s" % (self.spc_wan0, self.max_bw))
        self.spsessions[0].execute("system router rtr3 ip %s inbound-max-bw %s" % (self.spc_wan0, self.max_bw))
        #added due to VXOA-66057//VXOA-57535
        self.spsessions[2].execute("system eclicense boost bandwidth 50000")
        self.spsessions[2].execute("system eclicense boost enable")
        self.spsessions[0].execute("system eclicense boost bandwidth 50000")
        self.spsessions[0].execute("system eclicense boost enable")
        self.spsessions[1].execute("system eclicense boost bandwidth 50000")
        self.spsessions[1].execute("system eclicense boost enable")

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
                          "inline": True, "haIf": "lan1","vrrpCompatible": True,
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
                          "inline": True, "haIf": "lan1","vrrpCompatible": True,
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
                         "interface lan0 vrrp 50 priority 128"]
        for cmd in vrrp_cmds_spa:
            self.spsessions[1].execute(cmd)
        vrrp_cmds_spc = [("interface lan0 vrrp 50 ip " + lab_credentials.get('ip_1607')),
                         "interface lan0 vrrp 50 admin up",
                         "interface lan0 vrrp 50 priority 118"]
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

    def test_shaper_absolute_max_bandwidth_flow_redirection_inbound(self):
        # Config Tunnels
        self.configureHA()
        self.__configTunnels()
        # Config Route Policies
        self.__configRoutePolicies()
        self.step.genStep("Test Flow Redirection on interface: %s" % self.fr_interface)
        # Config Flow Redirection
        self.__configFlowRedirection(0, self.fr_interface)
        self.__configFlowRedirection(1, self.fr_interface)
        # We may need to wait a few seconds before the peer state is OK
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)
        # Verify Cluster State
        self.__verifyClusterState(0, self.fr_interface)
        self.__verifyClusterState(1, self.fr_interface)

        self.systemVxoaShaperTemp()

        # Verify Flow Redirection
        self.__verifyFlowRedirection(0, 0, 5)
        self.__verifyFlowRedirection(1, 1, 5)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.restoreShaper()
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            deleteTunnel(self.spsessions)
            self.__clearOldClusterPeer(0)
            self.__clearOldClusterPeer(1)
            for sess in self.spsessions:
                deleteRoutePolicies(sess)
                deleteQoSPolicies(sess)
                sess.execute('cluster interface mgmt1')
                sess.execute('flow-redirection disable')
                sess.execute("system eclicense boost disable")
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.removeHA()