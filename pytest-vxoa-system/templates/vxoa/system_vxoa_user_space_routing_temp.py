import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper


class SystemVxoaUserSpaceRoutingTemp(FlowsHelpers, object):
    """
    Steps of this template:
    1.Add subnets if needed
    2.Send traffic from one tg to another through specified interfaces
    3.Verify one flow is generated
    4.Verify flow is transmitted via default pass-through tunnel
    5.Abort the traffic
    6.Create a route policy and set Destination with a user defined pass-through tunnel
    7.Send traffic from one tg to another through specified interfaces
    8.Verify flow is transmitted via the user defined pass-through tunnel
    9.Restore settings

    author: yizhang
    """

    def init(self):
        self.sps_name = []
        self.tgs_name = []
        self.wan_nh = ''
        self.lan_nh = ''
        self.wan_ips = []
        self.def_tunnel = ''
        self.cus_tunnel = ''
        self.def_wan_routing = ''
        self.cus_wan_routing = ''

    def before(self):
        pass

    def changeDeployment(self):
        pass

    def addSubnets(self):
        pass

    def confTgDefRoute(self, nexthop, tg_index=0):
        """
        Configure default ip route on tg with specified next-hop.
        :param nexthop: ip address
        :param tg_index: 0 for spa, 1 for spb
        :return:
        """
        self.step.genStep("Configure tg default route nexthop with ip %s." % nexthop)
        routes_for_del = [x for x in self.tgs[tg_index]['tgsess'].execute('ip route').splitlines() if
                          x.startswith('default')]
        list(map(lambda x: self.tgs[tg_index]['tgsess'].execute("ip route del %s" % x), routes_for_del))
        self.tgs[tg_index]['tgsess'].execute("ip route add default via %s" % nexthop)
        self.step.genInfo(self.tgs[tg_index]['tgsess'].execute('ip route'))

    def deleteCfgSubnets(self, spsession):
        """
        Delete all subnets configured by user.
        :param spsession:
        :return:
        """
        subnets = spsession.execute("show subnet dump")
        cfg_subnets = re.findall('([0-9./]+|default) via ([0-9.]+).*CFG', subnets) + re.findall(
            r'^([0-9./]+|default) dev.*CFG', subnets, re.M)
        for sub in cfg_subnets:
            if len(sub) == 2:
                spsession.execute("no subnet %s nexthop %s" % (('0.0.0.0/0') if sub[0] == 'default' else sub[0], sub[1]))
            else:
                spsession.execute("no subnet %s" % (('0.0.0.0/0') if sub == 'default' else sub))

    def restore(self):
        pass

    def adminDownVRInterface(self, vr_session, nexthop, down=True):
        """
        Admin down or bring up interface on VR(vyos).
        :param vr_session:
        :param nexthop: interface IP
        :param down: True: admin down; False: bring up
        :return:
        """
        self.step.genStep("Admin down interface with IP %s: %s." % (nexthop, down))
        interface = re.findall(r'(eth[\d.]+).*%s' % nexthop, vr_session.execute("show interfaces"))[0]
        action = "set" if down else "delete"
        interface_part = interface.split('.')
        if len(interface_part) == 1:
            cmd = "%s interfaces ethernet %s disable" % (action, interface_part[0])
        else:
            cmd = "%s interfaces ethernet %s vif %s disable" % (action, interface_part[0], interface_part[1])
        vr_session.execute("configure")
        vr_session.execute(cmd)
        vr_session.execute("commit")
        vr_session.execute("save")
        vr_session.execute("exit")
        self.step.genInfo(vr_session.execute("show interfaces"))

    def verifyArpNeighborExist(self, spsession, ip, exist=True):
        """
        Verify expected IP exist or not in arp table or neighber table
        :param spsession:
        :param ip: nexthop ip of appliance interface
        :param exist: True: exist; False: not exist
        :return:
        """
        flag = False
        self.step.genStep("Verify IP %s exists: %s." % (ip, exist))
        #arp_state = "REACHABLE" if exist else "INCOMPLETE"
        arp_state = "REACHABLE" if exist else "FAILED"
        for i in range(50):
            self.step.genInfo("Loop %s." % i)
            arp = spsession.execute("show arp")
            neighbor = spsession.execute("show neighbor")
            arp_result = [x for x in arp.splitlines() if ip in x and arp_state in x]
            neighbor_result = [x for x in neighbor.splitlines() if ip in x]
            if arp_result and (bool(neighbor_result) == exist):
                flag = True
                break
            time.sleep(3)
        assert_true(flag)

    def createTunnel(self):
        """
        Create passthrough tunnel or sp-to-sp tunnel.
        :return:
        """
        if len(self.wan_ips) == 1:
            self.step.genStep("Create a pass-through tunnel.")
            self.spsessions[0].execute(
                ("interface tunnel %s create %s 0.0.0.0 32 auto no_encap") % (self.cus_tunnel, self.wan_ips[0]))
            self.spsessions[0].execute("interface tunnel %s admin up" % self.cus_tunnel)
        else:
            self.step.genStep("Create a tunnel between %s and %s" % (self.sps[0]['name'], self.sps[1]['name']))
            tunnel_a = "%s_to_%s" % (self.sps[0]['name'], self.sps[1]['name'])
            tunnel_b = "%s_to_%s" % (self.sps[1]['name'], self.sps[0]['name'])
            self.cus_tunnel = tunnel_a
            self.spsessions[0].execute(
                "interface tunnel %s create %s %s 32 auto gre_sp" % (tunnel_a, self.wan_ips[0], self.wan_ips[1]))
            self.spsessions[0].execute("interface tunnel %s admin up" % tunnel_a)
            self.spsessions[0].execute("interface tunnel %s ipsec enable" % tunnel_a)
            self.spsessions[1].execute(
                "interface tunnel %s create %s %s 32 auto gre_sp" % (tunnel_b, self.wan_ips[1], self.wan_ips[0]))
            self.spsessions[1].execute("interface tunnel %s admin up" % tunnel_b)
            self.spsessions[1].execute("interface tunnel %s ipsec enable" % tunnel_b)
        assert_true(self.verifyTunnelUp(self.cus_tunnel))

    def createRoutePolicy(self):
        """
        Create route policy to navigate flow matching the criteria into tunnel
        :return:
        """
        self.step.genStep("Create a route policy and set Destination with the user added tunnel.")
        self.spsessions[0].execute("route-map map1 %s match matchstr src_ip:%s/32,dst_ip:%s/32" % (
        self.priority, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
        self.spsessions[0].execute(
            "route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))

    def sendTraffic(self, params=''):
        """
        Send icmp traffic.
        :param parameters
        :return:
        """
        self.step.genStep("Send ping traffic.")
        pinging(self.tgs[0], self.tgs[1], params)
        time.sleep(3)

    def abortTraffic(self):
        """
        Abort icmp traffic.
        :return:
        """
        self.step.genStep("Abort traffic.")
        pingAbort(self.tgs[0])
        flows = [x for x in applianceGetBySp(RestURL.FLOWS, self.sps[0])['flows'] if
                 self.tgs[0]['datapath_ip'] in [x[9], x[16]]]
        flows_id = [int(x[0]) for x in flows]
        self.step.genInfo("Reset flows: %s." % flows)
        appliancePostBySp(RestURL.FLOW_RESET, {"spIds": flows_id}, self.sps[0])

    def verifyFlowEmpty(self):
        """
        Verify no noisy flows before flow testing.
        :return:
        """
        assert_true(self.verifyFlowsCount(0, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))

    def verifyFlowRouting(self, exp_tx_action, exp_wan_routing, exp_lan_routing, exp_priority):
        """
        Verify flow is routed correctly by checking flow details.
        "Priority in Map", "Configured Tx Action", "Tx Action", "WAN routing", "LAN routing"
        :param exp_tx_action:
        :param exp_wan_routing:
        :param exp_lan_routing:
        :param exp_priority:
        :return:
        """
        time.sleep(10)
        assert_true(self.verifyFlowsCount(1, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
        flag = False

        # changes done to handle VXOA-62085/VXOA-62638 on <redacted-ip>
        if self.beyond_9200 and exp_lan_routing:
            # This to handle nexthop_<redacted-ip>_bvi0.71 --> <redacted-ip>,bvi0.71
            if len(exp_lan_routing.split("_")) > 1:
                temp = exp_lan_routing.split("_")
                exp_lan_routing = temp[1] + "," + temp[2]
        if  self.beyond_9520 and exp_priority:
            exp_prio=[exp_priority,'Enforce Return Path']
        else:
            exp_prio=[exp_priority]

        if exp_wan_routing:
            # No changes in underlay tunnel and overlay tunnel cases.(sk-vxc1_to_sk-vxa1)
            exp_wan_routing_1=None
            if len(exp_wan_routing.split(" ")) > 1:
                temp = exp_wan_routing.split(" ")
                if self.bridge in exp_wan_routing and self.pass_through in exp_wan_routing:
                    logger.info("Bridge and Passthrough case No Change required")

                # Following pass-through cases are handled in elif condition.
                # pass-through-unshaped (nexthop_<redacted-ip>_lan1)->pass-through-unshaped (<redacted-ip>,lan1)
                # pass-through (nexthop_<redacted-ip>_wan0)->pass-through (<redacted-ip>,wan0)
                elif self.pass_through in temp[0] and len(temp[1].split("_")) > 1:
                    temp1 = temp[1].split("_")
                    exp_wan_routing_1 = temp[0] + " (" + temp1[1] + "," + temp1[2]

                # Following cases are handled in below else condition
                # pt_tunnel_vxc1_<redacted-ip> (nexthop_<redacted-ip>_wan0)->pt_tunnel_vxc1_<redacted-ip>
                # pt_tunnel_vxb1_<redacted-ip> (BRIDGE wan0)->pt_tunnel_vxb1_<redacted-ip>
                # Passthrough_Internet_OTest7 (<redacted-ip>,wan1)-> Passthrough_Internet_OTest7
                else:
                    exp_wan_routing_1 = temp[0]

        for i in range(20):
            details = \
                self.getFlowDetailRest(self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'], '0', self.sps[0])[
                    'General']['Route']
            pri_key = "Priority in Map" if "Priority in Map" in details else "Priority in Map (ACL)"
            self.step.genStep("Verify flow is transmitted via tunnel %s." % (exp_tx_action))
            self.step.genInfo(
                "Verify flow details-%s: Actual: %s, Expected Either of: %s." % (pri_key, details[pri_key], exp_prio))
            assert_true(details[pri_key] in exp_prio)
            self.step.genInfo(
                "Verify flow details-Tx Action: Actual: %s, Expected: %s." % (details['Tx Action'], exp_tx_action))
            assert_true(details['Tx Action'] in exp_tx_action)
            self.step.genInfo("Verify flow details-LAN routing: Actual: %s, Expected: %s." % (
                details['LAN routing'], exp_lan_routing))
            if exp_lan_routing not in re.sub(r'-\w{0,2}\d+\w*', '', details['LAN routing']):
                time.sleep(5)
                self.step.genInfo("-------loop %s--------" % (i + 1))
                continue

            self.step.genInfo("Verify flow details-WAN routing: Actual: %s, Expected: %s or %s." % (
            details['WAN routing'], exp_wan_routing, exp_wan_routing_1))
            if exp_wan_routing not in re.sub(r'-\w{0,2}\d+\w*', '', details['WAN routing']) and exp_wan_routing_1 not in re.sub(r'-\w{0,2}\d+\w*', '', details['WAN routing'] if exp_wan_routing_1 else 1):
                time.sleep(5)
                self.step.genInfo("-------loop %s--------" % (i + 1))
                continue
            else:
                flag = True
                break

        assert_true(flag)

    def verifyFlowsCount(self, expected, src_ip, dst_ip, loops=10, interval=30, ports=['0']):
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
            self.flows['Flows'] = [x for x in self.flows['Flows'] if
                                   sorted([src_ip, dst_ip]) == sorted([x['ip1'], x['ip2']])]
            if expected == 0 and self.flows['Result'] == False:
                return True
            logging.info("---------Loop %s: %s." % (i + 1, self.flows["Flows"]))
            if len(self.flows["Flows"]) == expected:
                return True
            time.sleep(interval)
        return False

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
        [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])][0]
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

    def verifyTtlWithTcpDump(self):
        """
        Get ttl from tcpdump log
        :param tg: tg dict
        :return:
        """
        self.step.genStep("Run tcpdump on remote tg: tcpdump -i %s -v dst %s" % (self.tcpdump_intf, self.tcpdump_ip))
        self.tcpdump_sess.execute(
            "nohup /usr/sbin/tcpdump -i %s -v dst %s > /tmp/tcpdump.log &" % (self.tcpdump_intf, self.tcpdump_ip))
        self.step.genInfo("Sleep 120 seconds.")
        time.sleep(120)
        self.step.genInfo("Abort tcpdump.")
        self.tcpdump_sess.execute("killall -9 tcpdump")
        exp_ttl = self.ttl - self.ttl_decrement
        self.step.genStep("Verify ttl value is %s." % exp_ttl)
        output = self.tcpdump_sess.execute("cat /tmp/tcpdump.log")
        self.step.genInfo("Tcpdump log: %s" % output)
        assert_equal(bool(re.findall(r'ttl\s+%s.*proto.*icmp' % exp_ttl, output, re.IGNORECASE)), self.tcpdump_result)

    def verifyHardenWithTcpDump(self, allow):
        """
        Verify flow exits with tcpdump
        :return:
        """
        self.step.genStep("Run tcpdump on remote tg: tcpdump -i eth1 src %s" % self.tgs[1]['datapath_ip'])
        self.tgs[0]['tgsess'].execute(
            "nohup /usr/sbin/tcpdump -i eth1 src %s > /tmp/tcpdump.log &" % self.tgs[1]['datapath_ip'])
        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)
        self.step.genInfo("Abort tcpdump.")
        self.tgs[0]['tgsess'].execute("killall -9 tcpdump")
        output = self.tgs[0]['tgsess'].execute("cat /tmp/tcpdump.log")
        self.step.genInfo("Tcpdump log: %s" % output)
        assert_equal(bool(re.findall(r'IP.*%s' % self.tgs[1]['datapath_ip'], output)), allow)

    def verifySubnetUP(self, subnet, nexthop, loops=10, interval=5):
        self.step.genStep("Verify subnet entry %s with nexthop %s is UP." % (subnet, nexthop))
        for i in range(loops):
            subnets = self.spsessions[0].execute("show subnet dump")
            result = re.findall(r'%s.*%s.*flags:UP' % (subnet, nexthop), subnets)
            if result: break
            time.sleep(interval)
        assert_true(result)

    def delRoute(self, sess, subnet, nexthop=None):
        raw_routes = sess.execute("ip route")
        if nexthop:
            routes = [x for x in raw_routes.splitlines() if subnet in x and nexthop in x]
        else:
            routes = [x for x in raw_routes.splitlines() if subnet in x]
        list(map(lambda x: sess.execute("ip route del %s" % x), routes))

    def addRoute(self, sess, subnet, nexthop):
        sess.execute("ip route add %s via %s" % (subnet, nexthop))

    def installImage(self, spsession, branch, fresh_install=True):
        version = '' if branch == '8.1.5' else appliancehelper.getLatestImageVersion(branch)
        self.step.genInfo("VXOA %s will be installed, fresh install: %s." % (version, fresh_install))
        if branch == '8.1.5':
            image_url = ("http://hq-img-srv.speak.local/builds/releases/" + lab_credentials.get('ip_0328') + "_73764/image-" + lab_credentials.get('ip_0328') + "_73764.zip")
        else:
            image_url = self.image_url + "/image-%s.img" % version
        if fresh_install:
            UpgradeAppliance.upgrade_func(spsession, version, image_url)
        else:
            spsession.execute("image upgrade %s" % image_url)
            self.step.genInfo("Wait for appliance to boot.")
            result = session.waitForAppliancesToReboot([spsession], unreachableTimeout=300, rebootTimeout=300)
            if not result: self.step.genInfo(
                "Upgrade was failed for this reason: %s." % self.spssession.execute("show image status"))
        self.step.genInfo("Wait for 180 seconds.")
        time.sleep(180)

    def setParamsForTcpdump(self):
        pass

    def setWanHarden(self, mode):
        """
        Set firewall for wan interface
        :param mode: Integer 0-Open, 1-Hardened, 2-Stateful Firewall, 3-Stateful+SNAT
        :return:
        """
        self.spsessions[0].execute('system router rtr3 ip %s security-mode %s' % (self.tb_params['vxc1-wan0-ip'], mode))
        time.sleep(10)

    def verifyFlowsViaTcpdump(self, sess, interface, host, result):
        self.step.genStep("Verify flow is routed to appropriate route.")
        self.step.genStep("Run tcpdump: tcpdump -i %s dst %s" % (interface, host))
        sess.execute("nohup /usr/sbin/tcpdump -i %s dst %s > /tmp/tcpdump.log &" % (interface, host))

        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)
        self.step.genInfo("Abort tcpdump.")
        sess.execute("killall -9 tcpdump")

        output = sess.execute("cat /tmp/tcpdump.log")
        self.step.genInfo("Tcpdump log: %s" % output)
        assert_equal(bool(re.findall(r'IP.*%s' % host, output)), result)

    def setInternalSubnets(self, subnets):
        self.step.genStep("Set internal subnets: %s." % subnets)
        postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS, {'subnets': subnets})

    def getOriginalPartnerFlowsDetails(self, src_ip, dst_ip, sp, port='0'):
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        flows = [x for x in flows if
                 port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])]
        self.step.genInfo(flows)
        details = []
        for flow in flows:
            route = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)[0]['General']['Route']
            self.step.genInfo(route)
            r = {}
            for i in route: r.update(i)
            r['WAN routing'] = re.sub(r'-\w?\d+\w*', '', r['WAN routing'])
            r['LAN routing'] = re.sub(r'-\w?\d+\w*', '', r['LAN routing'])
            if 'Map Name' in r:
                key = "Priority in Map" if "Priority in Map" in r else "Priority in Map (ACL)"
                r[key] = re.sub(r"\s.*\)", "", r[key]) if "Priority in Map" not in r else r[key]
                details.append([r['Map Name'], str(r[key]), r['Rx Action'], r['Internet flow'], r['WAN routing'],
                                r['LAN routing']])
            else:
                details.append([r['Rx Action'], r['WAN routing'].rstrip(), r['LAN routing']])
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def verifyOriginalPartnerFlows(self, exp_details=None):
        self.step.genStep("Verify original flow (HAIRPIN1) & Partner flow (HAIRPIN2) both matches same overlay policy.")
        src_ip = self.tgs[0]['datapath_ip']
        dst_ip = self.destine_host
        map = 'map1'
        priority = '20001' if self.beyond830 else '20000'
        # VXOA-50567 Hairpin2 Flow Details - Rx Action is incorrect
        if self.beyond819:
            exp_rx_action = 'None'
        else:
            exp_rx_action = 'to_%s_%s' % (self.sps[1]['name'], self.ol_name)
        # 8.2.1 new changes
        if self.beyond820:
            wan_labels = self.gmsrest.getWANLabels()
            label = list(wan_labels.keys())[list(wan_labels.values()).index('2')]
            exp_wan_routing = 'Passthrough_%s_%s (nexthop_%s_wan0)' % (label, self.ol_name, self.nexthop)
        if self.beyond_9200:
            exp_wan_routing = 'Passthrough_%s_%s (%s,wan0)' % (label, self.ol_name, self.nexthop)
        else:
            exp_wan_routing = '%s (nexthop_%s_wan0)' % (self.pass_through, self.nexthop)

        exp_details = [[map, priority, exp_rx_action, 'Yes', exp_wan_routing, 'HAIRPIN2'],
                       ['to_%s_%s' % (self.sps[1]['name'], self.ol_name), 'None',
                        'HAIRPIN1']] if exp_details == None else exp_details
        assert_true(self.verifyFlowsCount(2, src_ip, dst_ip))
        act_details = self.getOriginalPartnerFlowsDetails(src_ip, dst_ip, self.sps[0])
        self.step.genInfo('Exp details: %s, act details: %s' % (exp_details, act_details))
        assert_true(assertRecordsEqual(exp_details, act_details))

    def applyOverlayWithHub(self):
        self.ol_name = genRandomChar('alphabet', 8)
        appliance_rest_data = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.sps_ids = []
        for sp in self.sps:
            self.sps_ids.append([x for x in appliance_rest_data if x['hostName'] == sp['name']][0]['id'])
        self.hub_spid = [x for x in appliance_rest_data if x['hostName'] == self.sps[0]['name']][0]['id']
        self.beyond_87 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '8.7')
        def_data = {'name': self.ol_name,
                    'topology': {'topologyType': 2, 'hubs': [self.hub_spid]},
                    'match': {
                        'overlayAcl': '{"data":{"Overlay_%s":{"entry":{"1000":{"permit":true,"comment":""}}}},"options":{"merge":true,"delDependent":true}}' % self.ol_name},
                    'wanPorts': {'primary': ['1', '2'], 'backup': []},
                    'internetPolicy': {'policyList': ['backhaul_via_overlay', 'local_breakout'],
                                       'localBreakout': {'backup': [], 'primary': ['2']}}
                    }
        for key in list(self.conf_ol_data.keys()): def_data[key] = self.conf_ol_data[key]
        self.step.genStep("Apply overlay with below settings: %s." % def_data)
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        if self.beyond_87:
            # Set hub
            self.step.genStep("Restore all appliances to Role Mesh.")
            list(map(lambda id: postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % id,
                                                   {"id": id, "networkRole": 0}), self.sps_ids))
            self.step.genStep("Set appliance %s to Role Hub." % self.hub_spid)
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.hub_spid,
                               {"id": self.hub_spid, "networkRole": 1})
        ol_id = self.gms_rest.addOverlay(def_data)
        self.gms_rest.addApplyOverlays(nepk=self.sps_ids, overlayid=ol_id)

    def enableIpslaRule(self, enable):
        self.step.genStep("Enable Ipsla Rule: %s." % enable)
        overlay_json = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        overlay_json['enableIpslaRuleOrchestration'] = True
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, overlay_json)
        # postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, {'enableIpslaRuleOrchestration':enable})

    def setServiceName(self, service_name={}):
        self.step.genStep("Set service name %s." % service_name)
        postGmsRestSession(GmsRestURL.OVERLAY_SERVICE, service_name)

    def configVrRoutes(self, vr_sess, subnet, nexthop=None, add=True):
        cmd = "%s protocols static route %s %s" % (
        "set" if add else "delete", subnet, ("next-hop %s" % nexthop) if nexthop else "")
        self.step.genInfo(vr_sess.execute("configure"))
        self.step.genInfo(vr_sess.execute(cmd))
        self.step.genInfo(vr_sess.execute("commit"))
        self.step.genInfo(vr_sess.execute("save"))
        self.step.genInfo(vr_sess.execute("exit"))

    def configLabels(self):
        self.step.genStep("Configure labels for interfaces on both appliances.")
        self.gmsrest.pushLabels()
        for i, sp in enumerate(self.sps):
            cmds = [x for x in sp['init_script'].splitlines() if 'label' in x]
            list(map(lambda x: self.spsessions[i].execute(x), cmds))

    def enableInternalHairpin(self):
        self.spsessions[0].execute("system int-hairpin enable")

    def disableEnforceOverlay(self):
        list(map(lambda x: x.execute("system enforce-overlay disable"), self.spsessions))

    def after(self):
        pass

    def restoreDeployment(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.fCli = FlowsCli()
        self.gmsrest = GmsRest()
        self.pass_through = 'pass-through'
        self.pass_through_unshaped = 'pass-through-unshaped'
        self.image_url = self.drive_data['image_url'][0]
        self.bridge = 'BRIDGE'
        self.priority = '10'
        self.def_priority = 'default'
        self.tcpdump_ip = None
        self.tcpdump_sess = None
        self.tcpdump_intf = None
        self.tcpdump_result = True
        self.allow_flow = False
        self.exp_tunnel_count = 5
        self.gmsbeyond_881 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '8.8.1')
        if self.gmsbeyond_881: self.exp_tunnel_count = 9
        self.wan_ips = []
        self.sps_name = []
        self.tgs_name = []
        self.vrs_name = []
        self.init()

        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        if self.vrs_name: self.vrs = createSpecificVRInfo(self.vrs_name)
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        list(map(lambda x: self.deleteCfgSubnets(x), self.spsessions))
        deleteTunnel(self.spsessions)
        self.gms_rest = GmsRest()

        self.beyond819 = compareApplianceVersion(self.spsessions[0], '8.1.9')
        self.beyond820 = compareApplianceVersion(self.spsessions[0], '8.2.0')
        self.beyond830 = compareApplianceVersion(self.spsessions[0], '8.3.0')
        self.beyond831 = compareApplianceVersion(self.spsessions[0], '8.3.1')
        self.beyond_9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))
        self.beyond_9520 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0441')))

    def systemVxoaUserSpaceRoutingPassthroughTemp(self):
        self.before()

        self.changeDeployment()
        self.addSubnets()

        self.sendTraffic()
        self.verifyFlowRouting(self.pass_through, self.def_wan_routing, self.def_lan_routing, self.def_priority)
        self.abortTraffic()

        self.createTunnel()
        self.createRoutePolicy()

        self.verifyFlowEmpty()
        self.sendTraffic()
        self.verifyFlowRouting(self.cus_tunnel, self.cus_wan_routing, self.def_lan_routing, self.priority)
        self.abortTraffic()

        self.after()

    def systemVxoaUserSpaceRoutingPassthroughUnshapedTemp(self):
        self.before()

        self.changeDeployment()
        self.addSubnets()

        self.createRoutePolicy()

        self.verifyFlowEmpty()
        self.sendTraffic()
        self.verifyFlowRouting(self.pass_through_unshaped, self.cus_wan_routing, self.def_lan_routing, self.priority)
        self.abortTraffic()

        self.after()

    def systemVxoaUserSpaceRoutingLanToLanPassthroughUnshapedTemp(self):
        self.before()

        self.changeDeployment()
        self.addSubnets()

        self.verifyFlowEmpty()
        self.sendTraffic()
        self.verifyFlowRouting(self.pass_through_unshaped, self.def_wan_routing, self.def_lan_routing, "default")
        self.abortTraffic()

        self.after()

    def systemVxoaUserSpaceRoutingArpDisconnectTemp(self):
        self.before()

        self.changeDeployment()
        self.addSubnets()
        self.verifyArpNeighborExist(self.spsessions[0], self.nexthop, exist=True)
        self.adminDownVRInterface(self.vrs[0]['vr_sess'], self.nexthop, down=True)
        self.verifyArpNeighborExist(self.spsessions[0], self.nexthop, exist=False)
        self.adminDownVRInterface(self.vrs[0]['vr_sess'], self.nexthop, down=False)
        self.verifyArpNeighborExist(self.spsessions[0], self.nexthop, exist=True)

        self.after()

    def systemVxoaUserSpaceRoutingTunnelTemp(self):
        self.before()

        self.changeDeployment()
        self.addSubnets()

        self.createTunnel()
        self.createRoutePolicy()

        self.verifyFlowEmpty()
        self.sendTraffic()
        self.verifyFlowRouting(self.cus_tunnel, self.cus_tunnel, self.def_lan_routing, self.priority)
        self.abortTraffic()

        self.after()

    def systemVxoaUserSpaceRoutingCoreTtlTemp(self):
        self.before()

        self.changeDeployment()
        self.addSubnets()

        if self.wan_ips != []:
            self.createTunnel()
        self.createRoutePolicy()

        self.sendTraffic('-t %s' % self.ttl)
        self.setParamsForTcpdump()
        self.verifyTtlWithTcpDump()
        self.abortTraffic()

        self.after()

    def systemVxoaUserSpaceRoutingCoreHardenTemp(self):
        self.before()

        if self.wan_ips != []:
            self.createTunnel()
        self.createRoutePolicy()

        self.setWanHarden(1)

        self.sendTraffic()
        self.verifyHardenWithTcpDump(self.allow_flow)
        self.abortTraffic()

        self.after()

    def systemVxoaUserSpaceRoutingCoreInboundTunnelToPtOnWanInterface(self, beyond_version=(lab_credentials.get('ip_0333'))):
        if compareApplianceVersion(self.spsessions[0], beyond_version):
            self.before()

            self.createTunnel()
            self.addSubnets()
            self.step.genStep("Sleep 30 seconds to make subnets advertised to peer appliance.")
            time.sleep(30)
            self.sendTraffic()
            self.verifyFlowsViaTcpdump(self.tcpdump_sess, self.tcpdump_intf, self.tcpdump_ip, self.tcpdump_result)
            self.abortTraffic()

            self.after()
        else:
            self.step.genStep("Test case should be executed on higher version %s+." % beyond_version)

    def systemVxoaUserSpaceRoutingCoreInternalHairpinInterentTraffic(self, beyond_version=(lab_credentials.get('ip_0333'))):
        if compareApplianceVersion(self.spsessions[0], beyond_version):
            self.before()

            self.configLabels()
            self.addSubnets()
            self.enableInternalHairpin()
            self.disableEnforceOverlay()
            self.setInternalSubnets([self.drive_data['internal_subnets'][0]])
            self.enableIpslaRule(False)
            self.applyOverlayWithHub()
            self.verifyTunnelsUpCount([self.spsessions[0]], self.exp_tunnel_count, passthroughinclude=True)
            time.sleep(10)
            self.sendTraffic()
            self.verifyOriginalPartnerFlows()
            self.abortTraffic()

            self.after()
        else:
            self.step.genStep("Test case should be executed on higher version %s+." % beyond_version)

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.restore()
            if self.tgs_name:
                self.abortTraffic()
                clearAllTgInfos(self.tgs)
            if self.vrs_name: clearAllVRInfo(self.vrs)
            self.restoreDeployment()
            list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
            list(map(lambda x: self.deleteCfgSubnets(x), self.spsessions))
            deleteTunnel(self.spsessions)
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
            if self.tcpdump_sess: self.tcpdump_sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
