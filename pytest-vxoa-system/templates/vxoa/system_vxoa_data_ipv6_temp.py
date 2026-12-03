import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.system_helpers import FlowsHelpers

class SystemVxoaDataIPv6Temp(FlowsHelpers, object):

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
        self.def_lan_routing = ''

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.fCli = FlowsCli()
        self.pass_through = 'pass-through'
        self.pass_through_unshaped = 'pass-through-unshaped'
        self.priority = '10'
        self.def_priority = 'default'
        self.bridge = 'BRIDGE'
        self.sps_name = []
        self.tgs_name = []
        self.vrs_name = []

        self.init()

        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        if self.vrs_name: self.vrs = createSpecificVRInfo(self.vrs_name)
        self.wanemsession = createWanemCliSession()
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        deleteTunnel(self.spsessions)

        self.beyond8192 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0357')))
        self.beyond8196 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0361')))
        self.beyond8200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0367')))
        self.beyond9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))
        self.beyond_9520 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0441')))
    def addSubnets(self):
        pass

    def changeDeployment(self):
        pass

    def restore(self):
        pass

    def changeExpected(self):
        pass

    def before(self):
        pass

    def after(self):
        pass

    def restoreDeployment(self):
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
        action = "set" if down else "delete"
        cmd = "%s interfaces ethernet %s disable" % (action, self.interface)
        vr_session.execute("configure")
        vr_session.execute(cmd)
        vr_session.execute("commit")
        vr_session.execute("save")
        vr_session.execute("exit")
        self.step.genInfo(vr_session.execute("show interfaces"))

    def adminDownTGWanemInterface(self, tgwanem_session, nexthop, down=True):
        """
        Admin down or bring up interface on TG or Wanem.
        :param tgwanem_session:
        :param nexthop: interface IP
        :param down: True: admin down; False: bring up
        :return:
        """
        self.step.genStep("Admin down interface with IP %s: %s." % (nexthop, down))
        action = "ifdown" if down else "ifup"
        cmd = "%s %s " % (action, self.interface)
        self.step.genInfo(tgwanem_session.execute(cmd))
        self.step.genInfo(tgwanem_session.execute('ifconfig'))

    def verifyArpNeighborExist(self, spsession, ip, exist=True):
        """
        Verify expected IP exist or not in arp table or neighbor table
        :param spsession:
        :param ip: nexthop ip of appliance interface
        :param exist: True: exist; False: not exist
        :return:
        """
        flag = False
        self.step.genStep("Verify IP %s exists: %s." % (ip, exist))
        arp_state = "REACHABLE" if exist else "INCOMPLETE"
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
        if len(self.wan_ips) == 1:
            self.step.genStep("Create a pass-through tunnel.")
            # interface tunnel pss create <redacted-ip> :: 32 auto no_encap
            self.spsessions[0].execute(("interface tunnel %s create %s :: 32 auto no_encap") % (self.cus_tunnel, self.wan_ips[0]))
            self.spsessions[0].execute("interface tunnel %s admin up" % self.cus_tunnel)
        else:
            self.step.genStep("Create a tunnel between %s and %s" % (self.sps[0]['name'], self.sps[1]['name']))
            #tunnel_a = "%s_to_%s" % (self.sps[0]['name'], self.sps[1]['name'])
            #tunnel_b = "%s_to_%s" % (self.sps[1]['name'], self.sps[0]['name'])
            tunnel_a = "tunnela"
            tunnel_b = "tunnelb"
            self.cus_tunnel = tunnel_a
            self.spsessions[0].execute(
                "interface tunnel %s create %s %s 32 auto gre" % (tunnel_a, self.wan_ips[0], self.wan_ips[1]))
            self.spsessions[0].execute("interface tunnel %s ipsec preshared-key 12345678" % tunnel_a)
            self.spsessions[0].execute("interface tunnel %s ipsec enable" % tunnel_a)
            self.spsessions[0].execute("interface tunnel %s admin up" % tunnel_a)
            self.spsessions[1].execute(
                "interface tunnel %s create %s %s 32 auto gre" % (tunnel_b, self.wan_ips[1], self.wan_ips[0]))
            self.spsessions[1].execute("interface tunnel %s ipsec preshared-key 12345678" % tunnel_b)
            self.spsessions[1].execute("interface tunnel %s ipsec enable" % tunnel_b)
            self.spsessions[1].execute("interface tunnel %s admin up" % tunnel_b)
        assert_true(self.verifyTunnelUp(self.cus_tunnel))
        time.sleep(3)

    def createRoutePolicy(self, unshaped=True):
        if unshaped:
            self.step.genStep("Create a route policy and set Destination with the user added tunnel.")
            self.spsessions[0].execute("route-map map1 %s match matchstr any" % self.priority)
            self.spsessions[0].execute("route-map map1 %s set tunnel %s if-down pass-through" % (self.priority, self.cus_tunnel))
        else:
            self.step.genStep("Create a route policy and set Destination with pass-through-unshaped")
            self.spsessions[0].execute("route-map map1 %s match matchstr any" % self.priority)
            self.spsessions[0].execute("route-map map1 %s set pass-through unshaped" % self.priority)

    def sendTraffic(self):
        self.step.genStep("Send ping traffic.")
        self.tgs[0]['tgsess'].execute('nohup ping6 %s &' % self.tgs[1]['datapath_ip'])
        time.sleep(3)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tgs[0]['tgsess'].execute('killall -9 ping6')
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))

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
        assert_true(self.verifyFlowsCount(1, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
        old_exp_lan_routing = exp_lan_routing
        old_exp_wan_routing = exp_wan_routing
        # changes done to handle VXOA-62085/VXOA-62638 on <redacted-ip>+
        if self.beyond9200 and exp_lan_routing:
            if len(exp_lan_routing.split("_")) > 1:
                temp = exp_lan_routing.split("_")
                exp_lan_routing = temp[1] + "," + temp[2]

        # if self.beyond9200 and exp_wan_routing:
        #     if len(exp_wan_routing.split(" ")) > 1:
        #         temp = exp_wan_routing.split(" ")
        #         if self.bridge in exp_wan_routing and self.pass_through in exp_wan_routing:
        #             logger.info("Bridge and Passthrough case")
        #         elif self.pass_through in temp[0] and len(temp[1].split("_")) > 1:
        #             temp1 = temp[1].split("_")
        #             exp_wan_routing = temp[0] + " (" + temp1[1] + "," + temp1[2]
        #         else:
        #             exp_wan_routing = temp[0]
        if self.beyond_9520 and exp_priority:
            exp_prio = [exp_priority, 'Enforce Return Path']
        else:
            exp_prio = [exp_priority]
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
            flag = False
            details = \
                self.getFlowDetailRest(self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'], '0', self.sps[0])[
                    'General'][
                    'Route']
            self.step.genStep("Verify flow is transmitted via tunnel %s." % (exp_tx_action))
            self.step.genInfo("Verify flow details-Priority in Map: Actual: %s, Expected in: %s." % (
                details['Priority in Map'], exp_prio))
            assert_true(details['Priority in Map'] in exp_prio)
            self.step.genInfo("Verify flow details-Configured Tx Action: Actual: %s, Expected: %s." % (
                details['Configured Tx Action'], exp_tx_action))
            assert_equal(details['Configured Tx Action'], exp_tx_action)
            self.step.genInfo(
                "Verify flow details-Tx Action: Actual: %s, Expected: %s." % (details['Tx Action'], exp_tx_action))
            assert_true(details['Tx Action'] in exp_tx_action)
            self.step.genInfo(
                "Verify flow details-WAN routing: Actual: %s, Expected: %s, Old: %s." % (
                details['WAN routing'], exp_wan_routing,old_exp_wan_routing))

            if exp_wan_routing not in re.sub(r'-\w{0,2}\d+\w*', '',
                                             details['WAN routing']) and exp_wan_routing_1 not in re.sub(
                    r'-\w{0,2}\d+\w*', '', details['WAN routing'] if exp_wan_routing_1 else 1):

                time.sleep(5)
                self.step.genInfo("-------loop %s--------" % (i + 1))
                continue
            else:
                flag = True


            self.step.genInfo(
                "Verify flow details-LAN routing: Actual: %s, Expected: %s, Old: %s." % (
                details['LAN routing'], exp_lan_routing, old_exp_lan_routing))
            if exp_lan_routing not in re.sub(r'-\w{0,2}\d+\w*', '', details['LAN routing']):
                time.sleep(5)
                self.step.genInfo("-------loop %s--------" % (i + 1))
                continue
            else:
                flag = True
                break

        assert_true(flag)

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

    def confVrRoute(self, vr_session, dst_ip, nexthop_new, nexthop_old):
        """
        Configure VR route policy
        :param vr_spsession:
        :param dst_ip: destination ip
        :param nexthop_new: set new next-hop
        :param nexthop_old: delete old next-hop
        :return:
        """
        self.step.genStep("Configure vr route nexthop with ip %s." % nexthop_new)
        cmd1 = "set protocols static route6 %s next-hop %s " % (dst_ip, nexthop_new)
        cmd2 = "delete protocols static route6 %s next-hop %s " % (dst_ip, nexthop_old)
        vr_session.execute("configure")
        self.step.genInfo(vr_session.execute(cmd1))
        self.step.genInfo(vr_session.execute(cmd2))
        self.step.genInfo(vr_session.execute("commit"))
        self.step.genInfo(vr_session.execute("save"))
        self.step.genInfo(vr_session.execute("show protocols static route6"))
        vr_session.execute("exit")

    def deleteCfgSubnets(self, spsession):
        subnets = spsession.execute("show subnet dump")
        cfg_subnets = re.findall('([0-9a-f:/64]+|default) via ([0-9a-f:]+).*CFG', subnets) + re.findall(
            r'^([0-9a-f:/64]+|default) dev.*CFG', subnets, re.M)
        for sub in cfg_subnets:
            if len(sub) == 2:
                spsession.execute("no subnet %s nexthop %s" % (('::/0') if sub[0] == 'default' else sub[0], sub[1]))
            else:
                spsession.execute("no subnet %s" % (('::/0') if sub == 'default' else sub))

    def deleteDfTgRoute(self):
        self.step.genStep("Delete %s default route." % self.tgs_name[0])
        route_result = [x for x in self.tgs[0]['tgsess'].execute('ip -6 route').splitlines() if 'default' in x]
        for route in route_result:
            self.tgs[0]['tgsess'].execute('ip route delete %s' % route)

    def addDfTgRoute(self, route_ip):
        self.step.genStep("Add %s default route." % self.tgs_name[0])
        self.tgs[0]['tgsess'].execute('ip route add default via %s dev eth1 metric 1  mtu 1500 advmss 1440 hoplimit 0' % route_ip)

    def systemVxoaIPv6PassthroughTemp(self):
        """
        Steps of this template:
        1. Add subnet if need
        2. Send traffic by ping6
        3. Check flows (default pass-through)
        4. Abort traffic
        5. Create a pass-through tunnel
        6. Create route policy
        7. Check flows is empty
        8. Send traffic by ping6 again
        9. Check flows (tunnel)
        10. Abort traffic
        author: Roxanne
        """
        self.changeExpected()
        self.before()

        self.changeDeployment()
        self.addSubnets()

        self.sendTraffic()
        #self.verifyFlowRouting(self.pass_through, self.def_wan_routing)
        self.verifyFlowRouting(self.pass_through, self.def_wan_routing, self.def_lan_routing, self.def_priority)
        self.abortTraffic()

        self.createTunnel()
        self.createRoutePolicy()

        self.verifyFlowEmpty()

        self.sendTraffic()
        #self.verifyFlowRouting(self.cus_tunnel, self.cus_wan_routing)
        self.verifyFlowRouting(self.cus_tunnel, self.cus_wan_routing, self.def_lan_routing, self.priority)
        self.abortTraffic()

    def systemVxoaIPv6PassthroughUnshapedTemp(self):
        """
        Steps of this template:
        1. Add subnet if need
        2. Create route policy with destination is pass-through-unshaped
        3. Check flows is empty
        4. Send traffic by ping6
        5. Check flows (pass-through-unshaped)
        6. Abort traffic
        author: Roxanne
        """
        self.changeDeployment()
        self.addSubnets()

        self.createRoutePolicy(unshaped=False)
        self.verifyFlowEmpty()

        self.sendTraffic()
        self.verifyFlowRouting(self.pass_through_unshaped, self.def_wan_routing, self.def_lan_routing, self.priority)
        self.abortTraffic()

    def systemVxoaIPv6ArpDisconnectTemp(self):
        """
        Steps of this template:
        1. Add subnet if need
        2. Show arp and show neighbor to verify next-hop is exist
        3. Admin down the next-hop(VR  or TG or Wanem interface)
        4. Show arp and show neighbor to verify next-hop is not exist
        5. Admin up the next-hop(VR or TG or Wanem interface)
        6. Show arp and show neighbor to verify next-hop is exist
        author: Roxanne
        """
        self.before()

        self.changeDeployment()
        self.addSubnets()

        self.verifyArpNeighborExist(self.spsessions[0], self.nexthop, exist=True)

        # nexthop is vr
        if self.vrs_name:
            self.adminDownVRInterface(self.vrs[0]['vr_sess'], self.nexthop, down=True)
            self.verifyArpNeighborExist(self.spsessions[0], self.nexthop, exist=False)
            self.adminDownVRInterface(self.vrs[0]['vr_sess'], self.nexthop, down=False)
            self.verifyArpNeighborExist(self.spsessions[0], self.nexthop, exist=True)

        # nexthop is tg
        elif self.tgs_name:
            self.adminDownTGWanemInterface(self.tgs[0]['tgsess'], self.nexthop, down=True)
            self.verifyArpNeighborExist(self.spsessions[0], self.nexthop, exist=False)
            self.adminDownTGWanemInterface(self.tgs[0]['tgsess'], self.nexthop, down=False)
            self.verifyArpNeighborExist(self.spsessions[0], self.nexthop, exist=True)

        # nexthop is wanem
        else:
            self.adminDownTGWanemInterface(self.wanemsession, self.nexthop, down=True)
            self.verifyArpNeighborExist(self.spsessions[0], self.nexthop, exist=False)
            self.adminDownTGWanemInterface(self.wanemsession, self.nexthop, down=False)
            self.verifyArpNeighborExist(self.spsessions[0], self.nexthop, exist=True)

    def systemVxoaIPv6TunnelTemp(self):
        """
        Steps of this template:
        1. Configure vr route policy if need
        2. Create VLAN interface in appliance if need
        3. Add subnet if need
        4. Create tunnel between appliances
        5. Create route policy
        6. Check flows is empty
        7. Send traffic by ping6
        8. Check flows (tunnel)
        9. Abort traffic
        author: Roxanne
        """
        self.before()

        self.changeDeployment()
        self.addSubnets()
        time.sleep(5)

        self.createTunnel()
        self.createRoutePolicy()

        self.verifyFlowEmpty()

        self.sendTraffic()
        self.verifyFlowRouting(self.cus_tunnel, self.cus_tunnel, self.def_lan_routing, self.priority)
        self.abortTraffic()

        self.after()

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.restore()
            self.restoreDeployment()
            if self.tgs_name:
                self.abortTraffic()
                clearAllTgInfos(self.tgs)
            if self.vrs_name: clearAllVRInfo(self.vrs)
            list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
            list(map(lambda x: self.deleteCfgSubnets(x), self.spsessions))
            deleteTunnel(self.spsessions)
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)