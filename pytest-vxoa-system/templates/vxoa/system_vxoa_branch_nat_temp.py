# coding=utf-8
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from collections import OrderedDict
import ipaddress

class SystemVxoaBranchNatTemp(FlowsHelpers, object):
    """
    Five Node Testbed in the following configuration
    TG1 - SP1 - WanEm - SP2 - TG2
    Steps of this template:
    1) Create IPSec Tunnel between SP1 and SP2
    2) Create nat pool
    3) Create nat rules

    NAT is supported in inline-router mode only.
    author: Roxanne
    """
    def init(self):
        pass

    def init_sps(self):
        self.sps_name = ['AutoSFW4-ECVB', 'AutoSFW4-ECVA']
        self.tgs = createSpecificTgInfos(['tgb1', 'tga1'], 'full')
        self.tgb = self.tgs[0]  # Traffic Client B
        self.tga = self.tgs[1]  # Traffic Server A

    def setUp(self):
        self.timeout = 120
        self.step = StepGenerator(self.__class__.__doc__)
        self.init_sps()
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.gmsrest = GmsRest()
        self.fCli = FlowsCli()
        self.tCli = TunnelsCli()
        self.priority = 10
        self.tab = "LAN SNAT"
        self.nat_type = "source-nat"
        self.direction = "outbound"
        self.pool_name = ""
        self.pool_subnet = ""
        self.src_subnet = ""
        self.dst_subnet = ""
        # Translated source IP address / NAT pool
        self.trans_src = ""
        # Translated destination IP address
        self.trans_dst = ""
        # Translated destination port
        self.trans_dport = ""
        # 0- no port address translation, 1-port address translation
        self.pat = 0
        self.proto = "any"
        self.subnet = ""
        self.dst_port = ""
        self.trans_dport = ""
        self.nat_ip = (lab_credentials.get('ip_2396'))
        self.check_snapshot_flag = 0
        self.use_nat_pool = False

        self.vlan_id = 0

        self.tunnel_names = ["b2c", "c2b"]

        self.beyond821 = compareApplianceVersion(self.spsessions[0], "8.2.1")
        if self.beyond821:
            self.advertize = ""
        else:
            self.advertize = "advertize enable"

        self.security_modes = [0, 1, 2, 3]
        # security-mode 3: 0: Allow All, 1: Harden, 2: Stateful, 3: Stateful + SNAT

        self.init()

        if self.direction == "inbound":
            self.interface = "any"
        elif self.vlan_id != 0:
            self.interface = "lan0.%s" % self.vlan_id
        else:
            self.interface = "lan0"

    def systemVxoaBranchNatTemp(self):
        self.before()
        self.createTunnels()
        self.configSubnetSharing()
        self.addStaticRoute()
        self.configNATPool(self.sps[0])
        self.configNATRule(self.sps[0])
        self.configureProtocals()
        time.sleep(30)
        self.checkRuleCreatedByTunbug(self.spsessions[0])
        self.sendTraffic()
        self.checkNatTranslationByTunbug()
        self.verifyFlow()
        self.verifyOthers()
        if self.check_snapshot_flag:
            self.check_snapshots(self.spsessions[0])

    def systemVxoaBranchNatZoneBasedFirewallTemp(self):
        self.addFirewallZones()
        self.configSubnetSharing()
        self.addStaticRoute()
        self.configNATPool(self.sps[0])
        self.configNATRule(self.sps[0])
        self.restoreLabels()
        self.setInterfaceZone()
        self.addOverlays()
        self.configureSecurityPolicy()
        time.sleep(5)
        self.sendTraffic()
        self.checkNatTranslationByTunbug()
        self.verifyFlowWithSecurityPolicy()

    def addOverlays(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        #zones_rest = getGmsRestSession(GmsRestURL.ZONES)
        #business_zoneid = int(zones_rest.keys()[zones_rest.values().index({'name': self.business})])
        ol_business = {'name': self.business,
                       'wanPorts': {"primary": ['1'], "backup": []},
                       'zoneId': int(self.overlay_zone_id),
                       'overlayFallbackOption': '1',
                       'match': {
                           "overlayAcl": "{\"data\":{\"Overlay_Business\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        ol_id = self.gmsrest.addOverlay(ol_business)

        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in self.sps_name]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=ol_id)
        time.sleep(30)

        self.step.genStep("Apply this overlay to both appliances, wait for a few seconds for overlay settings ready.")
        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)

    def addFirewallZones(self):
        self.step.genStep("Add firewall zones: %s." % self.zones)
        zones_nextid_data = getGmsRestSession(GmsRestURL.ZONES_NEXTID)
        zone_next_id = int(zones_nextid_data["nextId"])
        zones_dict = {}
        for i, zone in enumerate(self.zones):
            zones_dict[str(zone_next_id)] = {'name': zone}
            zone_next_id += 1
        postGmsRestSession(GmsRestURL.ZONES, zones_dict)

    def delFirewallZones(self):
        postGmsRestSession(GmsRestURL.ZONES, {})

    def setInterfaceZone(self):
        self.step.genStep("Set interface lan0")
        self.spsessions[0].execute("system router rtr1 ip %s zone %s" % (self.tb_para['ecvb-lan0-ip'], self.zbf_zone_id))
        self.spsessions[0].execute("system router rtr3 ip %s zone %s" % (self.tb_para['ecvb-wan0-ip'], self.overlay_zone_id))

    def before(self):
        self.tgb['tgsess'].execute(('ifconfig eth1 ' + lab_credentials.get('ip_1599') + ' netmask 255.255.255.0 up'))
        self.tgb['tgsess'].execute(('ip route add 0.0.0.0/0 via ' + lab_credentials.get('ip_1598') + ' dev eth1'))

    def configureProtocals(self):
        pass

    def configureSecurityPolicy(self):
        pass

    def createTunnels(self):
        spb_wan0 = self.tb_para['ecvb-wan0-ip']
        spa_wan0 = self.tb_para['ecva-wan0-ip']
        self.tunnel_names = ["b2a", "a2b"]
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create a new tunnel between appliances.')
        for i, sess in enumerate(self.spsessions):
            local_ip = spb_wan0 if i == 0 else spa_wan0
            remote_ip = spa_wan0 if i == 0 else spb_wan0
            sess.execute("interface tunnel %s create %s %s 32 auto gre" % (self.tunnel_names[i], local_ip, remote_ip))
            sess.execute("interface tunnel %s admin up" % self.tunnel_names[i])

    def configNATRule(self, sp):
        self.step.genStep('Configure nat rule on appliance.')

        branchNatMapRulePostData1 = {
            "match": {
                "intf": self.interface,
                "proto": self.proto,
                "src_subnet": self.src_subnet,
                "dst_subnet": self.dst_subnet,
                "dst_port": ""
            },
            "dir": self.direction,
            "comment": "",
            "gms_marked": False,
            "set": {
                "trans_src": self.trans_src,
                "trans_dst": self.trans_dst,
                "trans_dport": ""}
        }
        # RestURL.NAT_PRIORITY, use fixed json data to post
        # RestURL.NAT_PRIORITY, RestURL.BRANCH_NAT_RULES all can be used to configure nat rules

        if not self.use_nat_pool:
            data = json.loads(
                '{"map1": {"prio": {"%s": {"dir": "%s", "enable": true, "comment": "", "gms_marked": false,"match": {"intf": "%s", "proto": "%s", "src_subnet": "%s","dst_subnet": "%s", "dst_port": "%s"},"set": {"trans_src": "%s", "trans_dst": "%s", "trans_dport": "%s"}}}}}'
                % (self.priority, self.direction,self.interface, self.proto, self.src_subnet,self.dst_subnet, self.dst_port, self.trans_src, self.trans_dst, self.trans_dport),
                object_pairs_hook=OrderedDict)
        else:
            data = json.loads(
                '{"map1": {"prio": {"%s": {"dir": "%s", "enable": true, "comment": "", "gms_marked": false,"match": {"intf": "%s", "proto": "%s", "src_subnet": "%s","dst_subnet": "%s", "dst_port": "%s"},"set": {"trans_src": "%s", "trans_dst": "%s", "trans_dport": "%s"}}}}}'
                % (self.priority, self.direction, self.interface, self.proto, self.src_subnet, self.dst_subnet, self.dst_port, self.pool_id, self.trans_dst, self.trans_dport),
                object_pairs_hook=OrderedDict)
        appliancePostBySp(RestURL.BRANCH_NAT_RULES, data, sp)

    def deleteNatRules(self):
        self.step.genStep('Delete nat rule on appliances.')
        for sp in self.sps:
            self.step.genInfo(sp)
            nat_rule_data = applianceGetBySp(RestURL.NAT_SET_MAPS, sp)
            self.step.genInfo(nat_rule_data)
            for nat_rule_map in nat_rule_data.keys():
                if isinstance(nat_rule_data[nat_rule_map], dict):
                    self.step.genInfo("============================")
                    self.step.genInfo(nat_rule_data[nat_rule_map])
                    self.step.genInfo("----------------------------")
                    for nat_prio in nat_rule_data[nat_rule_map]['prio'].keys():
                        applianceRestDeleteBySp(RestURL.NAT_PRIORITY % (nat_rule_map, nat_prio), sp)

    def deleteNatPools(self):
        self.step.genStep('Delete Nat pool on appliances.')
        for sp in self.sps:
            self.step.genInfo(sp['name'])
            pool_data = applianceGetBySp(RestURL.NAT_POOL_POST, sp)
            self.step.genInfo(pool_data)
            for pool_id in pool_data.keys():
                applianceRestDeleteBySp(RestURL.NAT_POOL % pool_id, sp)

    def configNATPool(self, sp):
        self.step.genStep('Configure Nat pool on appliances.')
        self.pool_id = 0
        natPool = {
            "name": self.pool_name,
            "dir": self.direction,
            "comment": "",
            "pat": self.pat,
            "subnet": self.pool_subnet
            }
        appliancePostBySp(RestURL.NAT_POOL % self.pool_id, natPool, sp)

    def checkRuleCreatedByTunbug(self, sess):
        response = sess.execute("tunbug nf9")
        assert_true(self.direction in response)
        assert_true(self.src_subnet.split("/")[0] in response)
        assert_true(self.dst_subnet.split("/")[0] in response)

    def checkNatTranslationByTunbug(self):
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("rm -rf /tmp/cflow*")
        applianceShellToCli(self.spsessions[0])
        self.spsessions[0].execute("tunbug 722")
        """
        LAN NAT: (type)source-nat (dir)outbound (NAT-IP:NAT-Port)<redacted-ip>:30759 (Orig IP:Orig Port)<redacted-ip>:30759 (intf)2 (prio)20 (init done)yes
        LAN NAT  :  (type)dest-nat (dir)inbound (NAT-IP:NAT-Port)<redacted-ip>:16951 (Orig IP:Orig Port)<redacted-ip>:16951 (prio)10 (init done)yes
        """
        for i in range(10):
            response = self.spsessions[0].execute("tunbug 723")
            ret = re.findall(r'LAN NAT  :(.*)', response)
            if len(ret) > 0:
                ret = ret[0]
                actual_nat_ip = re.findall(r'\(NAT-IP:NAT-Port\)(\S+):', ret)[0]
                assert_true(self.direction in ret)
                assert_true(self.nat_type in ret)
                assert_true(actual_nat_ip in self.nat_ip)
                self.nat_ip = actual_nat_ip
            else:
                time.sleep(5)
                continue

    def configSubnetSharing(self):
        configLocalSubnetsSharing(self.spsessions[0], status='disable')
        configLocalSubnetsSharing(self.spsessions[1], status='enable')
        time.sleep(10)

    def addStaticRoute(self):
        self.step.genStep("Add a static route without next hop and interface and advertise it to Ecorg Peers")
        if self.direction == "inbound":
            #self.spsessions[0].execute("subnet %s %s" % (self.dst_subnet, self.advertize))
            self.spsessions[0].execute("subnet %s segment Default nexthop %s interface lan0 %s" % (self.dst_subnet, self.tb_para['tgb1-eth1'], self.advertize))
        elif self.pool_name == "":
            self.spsessions[0].execute("subnet %s %s" % (self.trans_src, self.advertize))
        else:
            self.spsessions[0].execute("subnet %s %s" % (self.pool_subnet, self.advertize))
        time.sleep(10)

    def restoreStaticRoute(self):
        self.step.genStep("Restore static route")
        if self.direction == "inbound":
            #self.spsessions[0].execute("no subnet %s" % self.dst_subnet)
            self.spsessions[0].execute("no subnet %s segment Default nexthop %s interface lan0" % (self.dst_subnet, self.tb_para['tgb1-eth1']))
        elif self.pool_name == "":
            self.spsessions[0].execute("no subnet %s" % self.trans_src)
        else:
            self.spsessions[0].execute("no subnet %s" % self.pool_subnet)

    def sendTraffic(self):
        self.abortTraffic()
        if self.direction == "inbound":
            if self.sps_name == ['AutoSFW4-ECVB', 'AutoSFW4-ECVC']:
                assert_true(self.verifyFlowsCount(0, self.tgc['datapath_ip'], self.nat_ip))
                self.step.genStep("Send ping traffic from tgc1 to nat ip.")
                self.step.genInfo(self.tgc['tgsess'].execute('ping %s &' % self.nat_ip))
            else:
                assert_true(self.verifyFlowsCount(0, self.tga['datapath_ip'], self.nat_ip))
                self.step.genStep("Send ping traffic from tga1 to nat ip.")
                self.step.genInfo(self.tga['tgsess'].execute('nohup ping %s &' % self.nat_ip))
        else:
            if self.sps_name == ['AutoSFW4-ECVB', 'AutoSFW4-ECVC']:
                assert_true(self.verifyFlowsCount(0, self.nat_ip, self.tgc['datapath_ip']))
                self.step.genStep("Send ping traffic from tgb1 to tgc1.")
                self.tgb['tgsess'].execute('nohup ping %s &' % self.tgc['datapath_ip'])
            else:
                assert_true(self.verifyFlowsCount(0, self.nat_ip, self.tga['datapath_ip']))
                self.step.genStep("Send ping traffic from tgb1 to tga1.")
                if self.vlan_id != 0:
                    self.tgb['tgsess'].execute('nohup ping -I eth1.%s %s &' % (self.vlan_id, self.tga['datapath_ip']))
                else:
                    self.tgb['tgsess'].execute('nohup ping %s &' % self.tga['datapath_ip'])
        time.sleep(3)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        if self.direction == "inbound":
            if self.sps_name == ['AutoSFW4-ECVB', 'AutoSFW4-ECVC']:
                self.tgc['tgsess'].execute('killall -9 ping')
            else:
                self.tga['tgsess'].execute('killall -9 ping')
        else:
            self.tgb['tgsess'].execute('killall -9 ping')

    def enableBGP(self):
        self.step.genStep("Enable BGP")
        self.peer_ip = self.tb_para['VR1-eth1']
        self.router_id = self.tb_para['ecvc-wan0-ip']
        self.spsessions[1].execute("bgp disable")
        self.spsessions[1].execute("ospf disable")
        self.spsessions[1].execute("bgp asn 300")
        self.spsessions[1].execute("bgp neighbor %s export-map 4294967295" % self.peer_ip)
        self.spsessions[1].execute("bgp neighbor %s local-interface wan0" % self.peer_ip)
        self.spsessions[1].execute("no bgp neighbor %s next-hop-self enable" % self.peer_ip)
        self.spsessions[1].execute("bgp neighbor %s remote-as 400" % self.peer_ip)
        self.spsessions[1].execute("bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound" % self.peer_ip)
        self.spsessions[1].execute("bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound" % self.peer_ip)
        self.spsessions[1].execute("bgp router-id %s" % self.router_id)
        self.spsessions[1].execute("bgp enable")
        time.sleep(30)

    def checkBGPStatus(self):
        self.step.genStep("Check BGP Status")
        # BGP Activation status: Routerd Active
        flag = False
        for i in range(10):
            response = self.spsessions[1].execute("show bgp summary")
            if "Routerd Active" in response:
                flag = True
                break
            else:
                time.sleep(10)
                continue

        assert_true(flag)

    def verifyPeerLearnt(self):
        self.step.genStep("Verify peer is learnt")
        flag = False
        for i in range(10):
            response = self.spsessions[1].execute("show bgp neighbors")
            if "Established" in response:
                flag = True
                break
            else:
                time.sleep(15)
                continue

        assert_true(flag)

    def configureRedistribution(self, proto, enable=True):
        self.step.genStep("configure %s Redistribution" % proto)
        action = "permit" if enable else "deny"
        priority = "65535" if proto == "bgp" else "65525"
        self.spsessions[1].execute("rtmap default_rtmap_to_subsh %s set setstr action:%s" % (priority, action))
        time.sleep(10)

    def checkSubnetLearnt(self, proto):
        self.step.genStep("Check subnet is learnt from VR")
        flag = False
        for i in range(10):
            response = self.spsessions[1].execute("show subnet %s" % proto)
            if self.peer_ip in response:
                flag = True
                break
            else:
                time.sleep(10)
                continue
        assert_true(flag)

    def checkSubnetLearntFromRemote(self, proto, enable=True):
        self.step.genStep("Check subnet is learnt from remote")
        response = self.spsessions[0].execute("show subnet %s" % proto)
        if enable:
            assert_true("LRN_SPS,%s" % self.router_id in response)
        else:
            assert_true("LRN_SPS,%s" % self.router_id not in response)

    def enableOSPF(self):
        self.step.genStep("Enable OSPF")
        self.peer_ip = self.tb_para['VR1-eth1']
        self.router_id = self.tb_para['ecvc-wan0-ip']
        self.spsessions[1].execute("bgp disable")
        self.spsessions[1].execute("ospf disable")
        self.spsessions[1].execute(("ospf interface wan0 area " + lab_credentials.get('ip_0449')))
        self.spsessions[1].execute("ospf router-id %s" % self.router_id)
        self.spsessions[1].execute("ospf enable")
        time.sleep(30)

    def checkOSPFStatus(self):
        self.step.genStep("Check OSPF Status")
        flag = False
        for i in range(10):
            response = self.spsessions[1].execute("show ospf summary")
            enable = re.findall(r'OSPF Enabled.* (.*)', response)[0].strip()
            state = re.findall(r'OSPF State.* (.*)', response)[0].strip()
            if enable == "true" and state == "Up":
                flag = True
                break
            else:
                time.sleep(10)
                continue

        assert_true(flag)

    def verifyOSPFPeerLearnt(self):
        self.step.genStep("Verify ospf peer is learnt")
        flag = False
        for i in range(10):
            response = self.spsessions[1].execute("show ospf neighbors")
            if "Full" in response:
                flag = True
                break
            else:
                time.sleep(15)
                continue

        assert_true(flag)

    def addSubnet(self):
        self.step.genStep("Add static route")
        self.spsessions[1].execute("subnet %s interface default metric 50" % self.subnet)
        time.sleep(15)

    def verifyRouteLearnt(self, expect_ip, enable=True):
        self.step.genStep("Verify that %s route is learned from peer appliance or not" % expect_ip)
        response = self.spsessions[0].execute("show subnet learned")
        if enable:
            assert_true(expect_ip in response)
        else:
            assert_true(expect_ip not in response)

    def verifyFlowsCount(self, expected, src_ip, dst_ip, loops=10, interval=10, ports=['0']):
        """
        Verify count for flow with specified src/dst ips and port is as expected.
        :param expected:
        :param src_ip:
        :param dst_ip:
        :param loops:
        :param interval:
        :param ports:
        :return:
        """
        self.step.genStep("Verify %s flows are generated(src: %s, dst:%s)." % (expected, src_ip, dst_ip))
        for i in range(loops):
            self.flows = self.fCli.getFlows(self.spsessions[0], ports)
            self.flows['Flows'] = [x for x in self.flows['Flows'] if sorted([src_ip, dst_ip]) == sorted([x['ip1'], x['ip2']])]
            if expected == 0 and self.flows['Result'] == False:
                return True
            logging.info("---------Loop %s: %s." % (i+1, self.flows["Flows"]))
            if len(self.flows["Flows"]) == expected:
                return True
            time.sleep(interval)
        return False

    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        if self.direction == "inbound":
            if self.sps_name == ['AutoSFW4-ECVB', 'AutoSFW4-ECVC']:
                details_all = self.getFlowDetailRest(self.tgc['datapath_ip'], self.nat_ip, '0', self.sps[0])
            else:
                details_all = self.getFlowDetailRest(self.tga['datapath_ip'], self.nat_ip, '0', self.sps[0])
            details = details_all['NAT'][self.tab]
            self.step.genInfo(
                "Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.tgb['datapath_ip']))
            assert_equal(details['Original IP'], self.tgb['datapath_ip'])

        else:
            if self.sps_name == ['AutoSFW4-ECVB', 'AutoSFW4-ECVC']:
                details_all = self.getFlowDetailRest(self.nat_ip, self.tgc['datapath_ip'], '0', self.sps[0])

            else:
                details_all = self.getFlowDetailRest(self.nat_ip, self.tga['datapath_ip'], '0', self.sps[0])

            details = details_all['NAT'][self.tab]
            self.step.genInfo("Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.src_subnet.split("/")[0]))
            if self.src_subnet.split("/")[1] == 32:
                assert_equal(details['Original IP'], self.src_subnet.split("/")[0])
            else:
                assert_true(ipaddress.ip_address(str(details['Original IP'])) in ipaddress.ip_network(
                    str(self.src_subnet)))

        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo("Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)

        #tx_action = details_all['General']['Route']['Tx Action']
        #self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (tx_action, self.tunnel_names[0]))
        #assert_equal(tx_action, self.tunnel_names[0])

    def verifyFlowWithSecurityPolicy(self):
        self.step.genStep("Verify NAT info")
        details_all = self.getFlowDetailRest(self.nat_ip, self.dst_subnet.split("/")[0], '0', self.sps[0])
        details = details_all['NAT'][self.tab]

        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo("Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.src_subnet.split("/")[0]))
        if self.src_subnet.split("/")[1] == 32:
            assert_equal(details['Original IP'], self.src_subnet.split("/")[0])
        else:
            assert_true(ipaddress.ip_address(str(details['Original IP'])) in ipaddress.ip_network(str(self.src_subnet)))

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)

        self.step.genStep("Verify Security policy")
        details = details_all['General']['Security']
        self.step.genInfo("Verify  Action: Actual: %s, Expected: %s." % (details['Action'], "Deny"))
        assert_equal(details['Action'], "Deny")

    def getFlowDetailRest(self, src_ip, dst_ip, port, sp):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo(flows)
        flow = \
        [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])][
            0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def configureFirewallSetting(self, firewall_mode):
        self.step.genStep("Configure Firewall Setting")
        self.spsessions[0].execute('system router rtr3 ip %s security-mode %s' % (self.tb_para['ecvb-wan0-ip'], firewall_mode))
        self.spsessions[1].execute('system router rtr3 ip %s security-mode %s' % (self.tb_para['ecva-wan0-ip'], firewall_mode))
        time.sleep(5)

    def after(self):
        pass

    def verifyOthers(self):
        pass

    def restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

    def enableDHCPInterfaceOnTG(self, tg, interfaceNO):
        self.step.genStep("Enable dhcp on tg interface")
        response = tg['tgsess'].execute("ifconfig")
        self.step.genInfo(response)
        self.tgb['tgsess'].execute("ifdown eth%s" % interfaceNO)
        res = tg['tgsess'].execute("cp /etc/sysconfig/network-scripts/ifcfg-eth%s.dhcp.bak /etc/sysconfig/network-scripts/ifcfg-eth%s" % (interfaceNO, interfaceNO))
        if res == "cp: overwrite '/etc/sysconfig/network-scripts/ifcfg-eth%s'? " % interfaceNO:
            tg['tgsess'].execute("yes")
        tg['tgsess'].execute("ifdown eth%s" % (interfaceNO))
        time.sleep(10)
        tg['tgsess'].execute("ifup eth%s" % (interfaceNO))
        time.sleep(10)
        self.step.genInfo(res)
        response = tg['tgsess'].execute("ifconfig eth%s" % interfaceNO)
        self.step.genInfo(response)

    def restoreStaticInterfaceOnTG(self, tg, interfaceNO):
        self.step.genStep("Restore eth%s on tgb back to static ip configuration." % interfaceNO)
        res = tg['tgsess'].execute(
            "cp /etc/sysconfig/network-scripts/ifcfg-eth%s.bak /etc/sysconfig/network-scripts/ifcfg-eth%s" % (interfaceNO, interfaceNO))
        if res == "cp: overwrite '/etc/sysconfig/network-scripts/ifcfg-eth%s'? " % interfaceNO:
            tg['tgsess'].execute("yes")
        tg['tgsess'].execute("ifdown eth%s;ifup eth%s" % (interfaceNO, interfaceNO))
        response = tg['tgsess'].execute("ifconfig eth%s" % interfaceNO)
        self.step.genInfo(response)

    def verifyIPAllocationOnTG(self, tg, interfaceNO, ipaddr):
        response = tg['tgsess'].execute("ifconfig eth%s" % interfaceNO)
        dhcp_ip = re.findall(r'inet (.*)  netmask', response)[0]
        subnet = re.findall(r'.*\.', ipaddr)[0] + '0'
        assert_true(ipaddress.ip_address(str(dhcp_ip)) in ipaddress.ip_network(str(subnet + '/24')))
        self.step.genInfo("Get Dynamic IP: %s" % dhcp_ip)
        return dhcp_ip

    def configNewFirewallZoning(self, enable=True):
        self.step.genStep("Configure new firewall zone")
        self.e2e_status = getGmsRestSession(GmsRestURL.ZONES_EE_ENABLE)
        if self.e2e_status['enable'] != enable:
            zone_e2e_data = {"enable": enable}
            postGmsRestSession(GmsRestURL.ZONES_EE_ENABLE, zone_e2e_data)
            time.sleep(60)
            self.e2e_status = getGmsRestSession(GmsRestURL.ZONES_EE_ENABLE)
            if self.e2e_status['enable'] != enable:
                self.step.genInfo("E2E is not {}".format(enable))
                time.sleep(60)
                self.e2e_status = getGmsRestSession(GmsRestURL.ZONES_EE_ENABLE)
        else:
            self.step.genInfo("New firewall zoning is {}".format(self.e2e_status['enable']))
        assert_equal(self.e2e_status['enable'], enable, "New Firewall Zoning is ".format(self.e2e_status['enable']))

    def tearDown(self):
        try:
            self.step.genStep("Restore settings")
            self.after()
            self.abortTraffic()
            deleteTunnel(self.spsessions)
            self.spsessions[1].execute("bgp disable")
            self.spsessions[1].execute("ospf disable")
            self.restoreStaticRoute()
            self.deleteNatRules()
            self.deleteNatPools()
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
