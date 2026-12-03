from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


class SystemVxoaZoneBasedFirewallTemp(FlowsHelpers, object):
    """
    Steps of this template:
    1. Apply overlay to appliances if needed.
    2. Assign zones to interfaces or overlays.
    3. Send traffic from one zone to another.
    4. Verify traffic is sent correctly as per the firewall policies, allow or deny.

    author: yizhang
    """

    def init(self):
        self.tgs_name = []

    def before(self):
        pass

    def applyOverlays(self):
        """
        Apply overlays to appliances
        """
        self.restoreLabels()
        self.step.genStep("Apply overlay to appliances. %s" % self.apply_overlays)
        overlays = self.gms_rest.getOverlays()
        for ol,nepk in list(self.apply_overlays.items()):
            id = None if ol == None else [x for x in overlays if x['name'] == ol][0]['id']
            if nepk != None:
                app_rest = getGmsRestSession(GmsRestURL.APPLIANCE)
                for i,ne in enumerate(nepk):
                    nepk[i] = [x for x in app_rest if x['hostName'].lower().endswith(ne)][0]['id']
            self.gms_rest.addApplyOverlays(nepk=nepk, overlayid=id)

    def restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

    def setInterfaceZone(self, intf_zone={}, restore=False):
        """
        Assign zone to interface
        :param intf_zone: {interface: zone_id} e.g. {'lan0':'1'} or {} to reset zones to default
        """
        self.step.genStep("Add zones to interfaces. %s. ('Default': '0', 'Store': '1', 'Wireless': '2', 'Corporate': '3', 'Business': '4', 'Catchall': '5', 'Breakout': '6')" % intf_zone)
        if restore:
            # Restore interfaces with init_script config
            init_script = [x for x in self.sps[1]['init_script'].splitlines() if 'system rout' in x]
            cmds = ['no system router rtr1', 'no system router rtr2', 'no system router rtr3', 'no system router rtr4'] + init_script
            list(map(lambda x: self.spb_session.execute(x), cmds))
        else:
            intf_rest = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])['modeIfs']
            if intf_zone == {}:
                intf_zone = {'lan0': '0', 'lan1': '0', 'wan0': '0', 'wan1': '0'}
            for intf, zone in list(intf_zone.items()):
                ifinfo = [x for x in intf_rest if x['ifName'] in intf][0]
                rtr_name = ifinfo['devNum']
                if intf.startswith("ppp"):
                    # Assign zones to pppoe interface
                    cmd = "system router " + rtr_name + " pppoe "+ re.findall(r'\d', intf)[0] + " zone " + zone
                else:
                    # Assign zones to lan/wan, vlan, sub interface
                    intf_split = re.split("\.|\:", intf)
                    num = 0 if len(intf_split) == 1 else 1
                    rtr_ip = ifinfo['applianceIPs'][num]['ip']
                    cmd = "system router " + rtr_name + " ip " + rtr_ip + " zone " + zone
                self.spb_session.execute(cmd)

    def setWanFirewall(self, wan_fw):
        if wan_fw:
            self.deploy = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
            for wan, fw in list(wan_fw.items()):
                self.step.genStep("Set %s firewall to %s. (0-Allow All, 1-Hardened, 2-Stateful Firewall, 3-Stateful+SNAT)" % (wan, fw))
                for mIf in self.deploy['modeIfs']:
                    if mIf['ifName'] == wan:
                        devNum = mIf['devNum']
                        ip = mIf['applianceIPs'][0]['ip']
                self.spb_session.execute('system router %s ip %s security-mode %s' % (devNum, ip, fw))
            time.sleep(5)

    def sendTraffic(self):
        """
        Send icmp, tcp, udp traffic
        """
        if '0' in self.ports:
            self.step.genStep("Send ping traffic, src: %s, dst: %s." % (self.src_ip, self.dst_ip))
            self.src_sess.execute("nohup ping %s > /dev/null &" % self.dst_ip)
        self.step.genStep("Send udp traffic, src: %s, dst: %s, port: %s." % (self.src_ip, self.dst_ip, self.ports[-1]))
        self.dst_sess.execute("nohup iperf -s -p %s -u > /dev/null &" % self.ports[-1])
        self.src_sess.execute("nohup iperf -c %s -p %s -u -t 1200 > /dev/null &" % (self.dst_ip, self.ports[-1]))
        self.step.genStep("Send tcp traffic, src: %s, dst: %s, port: %s." % (self.src_ip, self.dst_ip, self.ports[-2]))
        self.dst_sess.execute("nohup iperf -s -p %s > /dev/null &" % self.ports[-2])
        self.src_sess.execute("nohup iperf -c %s -p %s -t 1200 > /dev/null &" % (self.dst_ip, self.ports[-2]))
        self.step.genStep("Send tcp traffic, src: %s, dst: %s, port: %s." % (self.src_ip, self.dst_ip, self.ports[-3]))
        self.dst_sess.execute("nohup iperf -s -p %s > /dev/null &" % self.ports[-3])
        self.src_sess.execute("nohup iperf -c %s -p %s -t 1200 > /dev/null &" % (self.dst_ip, self.ports[-3]))
        self.step.genInfo("Sleep %s seconds." % self.flow_sleep)
        time.sleep(self.flow_sleep)

    def verifyFlowsCount(self, app, expected, loops=10, interval=10, ports=['0'], protocol=None):
        """
        Verify count for flow with specified src/dst ips and port is as expected.
        """
        self.step.genStep("Verify %s flows are generated(src: %s, dst:%s, ports: %s, protocol: %s)." % (expected, self.src_ip, self.dst_ip, ports, protocol))
        for i in range(loops):
            flows_rest = applianceGetByIndex(RestURL.FLOWS, app)['flows']
            self.step.genInfo(flows_rest)
            self.flows = []
            if ports == None:
                self.flows += [x for x in flows_rest if sorted([self.src_ip, self.dst_ip]) == sorted([x[9], x[16]])]
            else:
                for port in ports:
                    self.flows += [x for x in flows_rest if port in [str(x[10]), str(x[17])] and sorted([self.src_ip, self.dst_ip]) == sorted([x[9], x[16]])]
            if protocol != None:
                self.flows = [x for x in self.flows if protocol == x[26]]
            if expected == None:
                return True
            if len(self.flows) == expected:
                return True
            logging.info("---------Loop %s: %s." % (i+1,self.flows))
            time.sleep(interval)
        return False

    def verifySpoofingFlowDetail(self, app):
        self.step.genStep("Get matched spoofing flows.")
        for i in range(10):
            self.verifyFlowsCount(app, expected=None, ports=None, protocol=self.protocol)
            if len(self.flows) >= 1:
                port = [self.flows[0][17]]
                break
            time.sleep(10)
        self.step.genStep("Verify flow details are correct.")
        act_details = self.getFlowDetailRest(app, port)['General']
        if self.route_priority:
            self.step.genInfo("Route-Protocol, act: %s, exp: %s." % (act_details['Route']['Protocol'], self.protocol))
            assert_equal(act_details['Route']['Protocol'], self.protocol)
        if self.security_priority:
            self.step.genInfo("Security-Priority, act: %s, exp: %s." % (act_details['Security']['Priority in Map'], self.security_priority))
            assert_equal(act_details['Security']['Priority in Map'], self.security_priority)
        if self.security_map:
            self.step.genInfo("Security-Map, act: %s, exp: %s." % (act_details['Security']['Map Name'], self.security_map))
            assert_equal(act_details['Security']['Map Name'], self.security_map)
        if self.security_action:
            self.step.genInfo("Security-Action, act: %s, exp: %s." % (act_details['Security']['Action'], self.security_action))
            assert_equal(act_details['Security']['Action'], self.security_action)
        if self.security_reason:
            self.step.genInfo("Security-Reason, act: %s, exp: %s." % (act_details['Security']['Reason'], self.security_reason))
            assert_equal(act_details['Security']['Reason'], self.security_reason)
        if self.security_egress_zone:
            self.step.genInfo("Security-Dest Zone, act: %s, exp: %s." % (
            act_details['Security']['Dest Zone'], self.security_egress_zone))
            assert_equal(act_details['Security']['Dest Zone'], self.security_egress_zone)
        if self.security_ingress_zone:
            self.step.genInfo("Security-Source Zone, act: %s, exp: %s." % (
            act_details['Security']['Source Zone'], self.security_ingress_zone))
            assert_equal(act_details['Security']['Source Zone'], self.security_ingress_zone)

    def verifyFlowDetail(self, app='b'):
        """
        Verify flow detail is consistent with what is given
        """
        for i,port in enumerate(self.ports):
            assert_true(self.verifyFlowsCount(app, self.flow_count, ports=[port]))
            if self.flow_count != 0:
                act_details = self.getFlowDetailRest(app, port, self.flow_index)
                act_details_general = act_details['General']
                if port not in self.udp_ports:
                    """
                    if self.route_priority != None:
                        tag = False
                        if act_details_general['Route'].has_key('Configured Tx Action'):
                            if act_details_general['Route']['Configured Tx Action'] == 'pass-through':
                                tag = True
                        if self.beyond820 and self.route_priority == '20000' and ((self.security_action == 'Deny') or tag):
                            self.route_priority = '20001'
                        pri_key = 'Priority in Map' if act_details_general['Route'].has_key("Priority in Map") else 'Priority in Map (ACL)'
                        act_details_general['Route'][pri_key] = re.sub(r"\s.*\)", "", act_details_general['Route'][pri_key])
                        self.step.genInfo("Route-Priority, act: %s, exp: %s." % (act_details_general['Route'][pri_key], self.route_priority))
                        assert_equal(act_details_general['Route'][pri_key], self.route_priority)
                    """
                    if self.route_rx_action != None:
                        self.step.genInfo("Route-Rx Action, act: %s, exp: %s." % (act_details_general['Route']['Rx Action'], self.route_rx_action))
                        assert_equal(act_details_general['Route']['Rx Action'], self.route_rx_action)
                    if self.route_tx_action != None:
                        self.step.genInfo("Route-Tx Action, act: %s, exp: %s." % (act_details_general['Route']['Tx Action'], self.route_tx_action))
                        assert_equal(act_details_general['Route']['Tx Action'], self.route_tx_action)
                    if self.route_internet_flow != None:
                        self.step.genInfo("Route-Internet flow, act: %s, exp: %s." % (act_details_general['Route']['Internet flow'], self.route_internet_flow))
                        assert_equal(act_details_general['Route']['Internet flow'], self.route_internet_flow)
                    if self.route_wan_routing != None:
                        self.step.genInfo("Route-WAN Routing, act: %s, exp: %s." % (act_details_general['Route']['WAN routing'], self.route_wan_routing))
                        assert_true(self.route_wan_routing in act_details_general['Route']['WAN routing'])
                        # assert_equal(act_details_general['Route']['WAN routing'], self.route_wan_routing)
                    if self.route_lan_routing != None:
                        self.step.genInfo("Route-LAN Routing, act: %s, exp: %s." % (act_details_general['Route']['LAN routing'], self.route_lan_routing))
                        assert_equal(act_details_general['Route']['LAN routing'], self.route_lan_routing)

                if self.security_reason != None:
                    self.step.genInfo("Security-Reason, act: %s" % act_details_general['Security']['Reason'])
                    if act_details_general['Security']['Reason'] == 'Checked by hairpin flow':
                        self.step.genInfo("This is hairpin flow. Verify Security Action, Source Zone and Dest Zone further")
                        if self.security_action != None:
                            self.step.genInfo("Security-Action, act: %s, exp: %s." % (act_details_general['Security']['Action'], self.security_action))
                            assert_equal(act_details_general['Security']['Action'], self.security_action)
                        if self.security_egress_zone != None:
                            if self.beyond952:
                                self.step.genInfo("Security-%s, act: %s, exp: %s." % (
                                                 'Dest Zone', act_details_general['Security']['Flow Dest Zone'], self.security_egress_zone))
                                assert_equal(act_details_general['Security']['Flow Dest Zone'].lower().split(' ')[0],
                                             self.security_egress_zone.lower())
                            else:
                                self.step.genInfo("Security-%s, act: %s, exp: %s." % (
                                    'Dest Zone', act_details_general['Security']['Dest Zone'],
                                    self.security_egress_zone))
                                assert_equal(act_details_general['Security']['Dest Zone'].lower().split(' ')[0],
                                             self.security_egress_zone.lower())
                        if self.security_ingress_zone != None:
                            if self.beyond952:
                                self.step.genInfo("Security-%s, act: %s, exp: %s." % (
                                                 'Source Zone', act_details_general['Security']['Flow Source Zone'], self.security_ingress_zone))
                                assert_equal(act_details_general['Security']['Flow Source Zone'].lower().split(' ')[0],
                                             self.security_ingress_zone.lower())
                            else:
                                self.step.genInfo("Security-%s, act: %s, exp: %s." % (
                                    'Source Zone', act_details_general['Security']['Source Zone'],
                                    self.security_ingress_zone))
                                assert_equal(act_details_general['Security']['Source Zone'].lower().split(' ')[0],
                                             self.security_ingress_zone.lower())
                    else:
                        if self.security_priority != None:
                            sec_key = 'Priority in Map' if "Priority in Map" in act_details_general['Security'] else 'Priority in Map (ACL)'
                            act_details_general['Security'][sec_key] = re.sub(r"\s.*\)", "", act_details_general['Security'][sec_key])
                            self.step.genInfo("Security-Priority, act: %s, exp: %s." % (act_details_general['Security'][sec_key], self.security_priority))
                            assert_equal(act_details_general['Security'][sec_key], self.security_priority)
                        if self.security_map != None:
                            self.step.genInfo("Security-Map, act: %s, exp: %s." % (act_details_general['Security']['Map Name'], self.security_map))
                            assert_equal(act_details_general['Security']['Map Name'], self.security_map)
                        if self.security_action != None:
                            self.step.genInfo("Security-Action, act: %s, exp: %s." % (act_details_general['Security']['Action'], self.security_action))
                            assert_equal(act_details_general['Security']['Action'], self.security_action)
                        self.step.genInfo("Security-Reason, act: %s, exp: %s." % (act_details_general['Security']['Reason'], self.security_reason))
                        assert_equal(act_details_general['Security']['Reason'], self.security_reason)
                        if self.security_egress_zone != None:
                            if self.beyond952:
                                self.step.genInfo("Security-%s, act: %s, exp: %s." % ('Dest Zone', act_details_general['Security']['Flow Dest Zone'], self.security_egress_zone))
                                assert_equal(act_details_general['Security']['Flow Dest Zone'].lower().split(' ')[0], self.security_egress_zone.lower())
                            else:
                                self.step.genInfo("Security-%s, act: %s, exp: %s." % (
                                'Dest Zone', act_details_general['Security']['Dest Zone'],
                                self.security_egress_zone))
                                assert_equal(act_details_general['Security']['Dest Zone'].lower().split(' ')[0],
                                             self.security_egress_zone.lower())
                        if self.security_ingress_zone != None:
                            if self.beyond952:
                                self.step.genInfo("Security-%s, act: %s, exp: %s." % ('Source Zone', act_details_general['Security']['Flow Source Zone'], self.security_ingress_zone))
                                assert_equal(act_details_general['Security']['Flow Source Zone'].lower().split(' ')[0], self.security_ingress_zone.lower())
                            else:
                                self.step.genInfo("Security-%s, act: %s, exp: %s." % (
                                'Source Zone', act_details_general['Security']['Source Zone'],
                                self.security_ingress_zone))
                                assert_equal(act_details_general['Security']['Source Zone'].lower().split(' ')[0],
                                             self.security_ingress_zone.lower())
                if self.opt_accel_status != None:
                    if self.beyond830:
                        self.step.genInfo("Optimization-TCP Acceleration Status, act: %s, exp: %s." % (
                        act_details['Optimization']['Optimization']['TCP Acceleration Status'], self.opt_accel_status))

                        assert_equal(act_details['Optimization']['Optimization']['TCP Acceleration Status'], self.opt_accel_status)
                    else:
                        self.step.genInfo("Optimization-TCP Acceleration Status, act: %s, exp: %s." % (
                        act_details_general['Optimization']['TCP Acceleration Status'], self.opt_accel_status))

                        assert_equal(act_details_general['Optimization']['TCP Acceleration Status'], self.opt_accel_status)
                if self.opt_accel_info != None:
                    if self.beyond830:
                        self.step.genInfo("Optimization-TCP Acceleration Info, act: %s, exp: %s." % (
                        act_details['Optimization']['Optimization']['TCP Acceleration Info'], self.opt_accel_info))
                        assert_equal(act_details['Optimization']['Optimization']['TCP Acceleration Info'],
                                     self.opt_accel_info)
                    else:
                        self.step.genInfo("Optimization-TCP Acceleration Info, act: %s, exp: %s." % (
                        act_details_general['Optimization']['TCP Acceleration Info'], self.opt_accel_info))
                        assert_equal(act_details_general['Optimization']['TCP Acceleration Info'], self.opt_accel_info)
                if self.opt_accel_configured != None:
                    if self.beyond830:
                        self.step.genInfo("Optimization-TCP Acceleration Configured, act: %s, exp: %s." % (
                        act_details['Optimization']['Optimization']['TCP Acceleration Configured'], self.opt_accel_configured))

                        assert_equal(act_details['Optimization']['Optimization']['TCP Acceleration Configured'],
                                     self.opt_accel_configured)
                    else:
                        self.step.genInfo("Optimization-TCP Acceleration Configured, act: %s, exp: %s." % (
                        act_details_general['Optimization']['TCP Acceleration Configured'], self.opt_accel_configured))
                        assert_equal(act_details_general['Optimization']['TCP Acceleration Configured'], self.opt_accel_configured)
                if self.nat_type != None:
                    if self.beyond819 and not self.beyond830:
                        self.step.genInfo("NAT-NAT type, act: %s, exp: %s." % (act_details['NAT']['NAT']['NAT type'], self.nat_type))
                        assert_equal(act_details['NAT']['NAT']['NAT type'], self.nat_type)
                    else:
                        self.step.genInfo("NAT-NAT type, act: %s, exp: %s." % (act_details['NAT']['WAN DNAT']['NAT type'], self.nat_type))
                        assert_equal(act_details['NAT']['WAN DNAT']['NAT type'], self.nat_type)
                if self.nat_direction != None:
                    if self.beyond819 and not self.beyond830:
                        self.step.genInfo("NAT-NAT direction, act: %s, exp: %s." % (act_details['NAT']['NAT']['NAT direction'], self.nat_direction))
                        assert_equal(act_details['NAT']['NAT']['NAT direction'], self.nat_direction)
                    else:
                        self.step.genInfo("NAT-NAT direction, act: %s, exp: %s." % (act_details['NAT']['WAN DNAT']['NAT direction'], self.nat_direction))
                        assert_equal(act_details['NAT']['WAN DNAT']['NAT direction'], self.nat_direction)
                if self.nat_ip != None:
                    if self.beyond819 and not self.beyond830:
                        self.step.genInfo("NAT-NAT IP, act: %s, exp: %s." % (act_details['NAT']['NAT']['NAT IP'], self.nat_ip))
                        assert_equal(act_details['NAT']['NAT']['NAT IP'], self.nat_ip)
                    else:
                        self.step.genInfo("NAT-NAT IP, act: %s, exp: %s." % (act_details['NAT']['WAN DNAT']['NAT IP'], self.nat_ip))
                        assert_equal(act_details['NAT']['WAN DNAT']['NAT IP'], self.nat_ip)
                #self.step.genInfo("Optimization-TCP Acceleration Info, act: %s, exp: %s." % (act_details_general['Optimization']['TCP Acceleration Status'], 'Yes' if port in self.tcp_opt_ports and self.security_action == 'Allow' else 'No'))
                #assert_equal(act_details_general['Optimization']['TCP Acceleration Status'], 'Yes' if port in self.tcp_opt_ports and self.security_action == 'Allow' else 'No')

    def getFlowDetailRest(self, app, port, index=0):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (self.src_ip, self.dst_ip, port))
        flow = sorted(self.flows, key=lambda x: x[0])[index]
        details = {}
        raw_info = applianceGetByIndex(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), app)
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

    def abortTraffic(self):
        """
        Abort all traffic
        """
        self.step.genStep("Abort traffic.")
        list(map(lambda x: x.execute("killall -9 ping iperf"), [self.src_sess, self.dst_sess]))
        self.spb_session.execute("active-flows reset-all")
        time.sleep(3)


    def deleteCfgSubnets(self, spsession):
        """
        Delete all subnets configured by user.
        """
        subnets = spsession.execute("show subnet dump")
        cfg_subnets = re.findall('([0-9./]+|default) via ([0-9.]+).*CFG', subnets) + re.findall(r'^([0-9./]+|default) dev.*CFG', subnets, re.M)
        for sub in cfg_subnets:
            if len(sub) == 2:
                spsession.execute("no subnet %s nexthop %s" % ('0.0.0.0/0' if sub[0] == 'default' else sub[0], sub[1]))
            else:
                spsession.execute("no subnet %s" % ('0.0.0.0/0' if sub == 'default' else sub))

    def setInternalSubnets(self, subnets=[]):
        self.step.genStep("Set internal subnets: %s." % subnets)
        postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS, {'subnets': subnets})

    def addPtTunnelWithServiceName(self):
        pass

    def addsubnets(self):
        pass

    def createSdwanTunnel(self):
        spa_dpip = self.tb_params["SP1_APPIP"]
        spb_dpip = self.tb_params["SP2_APPIP"]
        self.spa_session.execute(
            "interface tunnel %s create %s %s 32 auto gre_sp" % (self.sdwan_tunnel, spa_dpip, spb_dpip))
        self.spa_session.execute("interface tunnel %s admin up" % self.sdwan_tunnel)
        self.spa_session.execute("interface tunnel %s ipsec enable" % self.sdwan_tunnel)
        self.spb_session.execute(
            "interface tunnel %s create %s %s 32 auto gre_sp" % (self.sdwan_tunnel, spb_dpip, spa_dpip))
        self.spb_session.execute("interface tunnel %s admin up" % self.sdwan_tunnel)
        self.spb_session.execute("interface tunnel %s ipsec enable" % self.sdwan_tunnel)

    def createPtTunnel(self):
        local_ip = self.tb_params["SP2_APPIP"] if self.pt_tunnel_local_ip == None else self.pt_tunnel_local_ip
        self.spb_session.execute("interface tunnel %s create %s 0.0.0.0 32 auto no_encap" % (self.pt_tunnel, local_ip))
        self.spb_session.execute("interface tunnel %s admin up" % self.pt_tunnel)

    def createRoutePolicies(self):
        self.spb_session.execute("route-map map1 10 match matchstr any")
        self.spb_session.execute("route-map map1 10 set tunnel %s" % self.pt_tunnel)

    def delRoute(self, sess, subnet, nexthop=None):
        raw_routes = sess.execute("ip route")
        if nexthop:
            routes = [x for x in raw_routes.splitlines() if subnet in x and nexthop in x]
        else:
            routes = [x for x in raw_routes.splitlines() if subnet in x]
        list(map(lambda x: sess.execute("ip route del %s" % x), routes))

    def addRoute(self, sess, subnet, nexthop):
        sess.execute("ip route add %s via %s" % (subnet, nexthop))

    def additionalSettings(self):
        pass

    def createInterfaces(self):
        pass

    def after(self):
        pass

    def restore(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.gms_rest = GmsRest()
        self.fCli = FlowsCli()
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in ['a', 'b', 'c']]
        self.sp_names = [x['name'].upper() for x in self.sps]
        self.spa_session = ApplianceSession(self.sps[0])
        self.spb_session = ApplianceSession(self.sps[1])
        self.spc_session = ApplianceSession(self.sps[2])
        self.spsessions = []
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wesessions = []
        self.apply_overlays = {None: None}
        self.zones = self.drive_data['zones']
        self.zone_ids = self.drive_data['zone_ids']
        self.overlays = self.drive_data['overlays']
        self.labels = self.drive_data['labels']
        self.udp_ports = [self.drive_data['ports_business'][-1], self.drive_data['ports_store_to_corporate'][-1], self.drive_data['ports_for_negative'][-1], self.drive_data['ports_for_allow_all'][-1]]
        self.tcp_opt_ports = [self.drive_data['ports_business'][-3], self.drive_data['ports_store_to_corporate'][-3], self.drive_data['ports_for_negative'][-3]]
        self.ports = ['0']
        self.passthrough = 'pass-through'
        self.passthroughunshaped = 'pass-through-unshaped'
        self.sdwan_tunnel = genRandomChar("alphabet", 8)
        self.pt_tunnel = genRandomChar("alphabet", 8)
        self.route_priority = None
        self.route_tx_action = None
        self.route_rx_action = None
        self.route_wan_routing = None
        self.route_lan_routing = None
        self.route_internet_flow = None
        self.security_priority = None
        self.security_map = None
        self.security_action = None
        self.security_reason = None
        self.security_ingress_zone = None
        self.security_egress_zone = None
        self.opt_accel_status = None
        self.opt_accel_info = None
        self.opt_accel_configured = None
        self.nat_type = None
        self.nat_direction = None
        self.nat_ip = None
        self.nat_flow_state = None
        self.flow_count = 1
        self.flow_index = 0
        self.flow_sleep = 3
        self.intf_zone = {}
        self.tunnelUpCount = None
        self.src_sess = None
        self.dst_sess = None
        self.src_ip = None
        self.dst_ip = None
        self.internal_subnets = None
        self.passthroughinclude = False
        self.pt_tunnel_local_ip = None
        self.protocol = None
        self.wan_fw = {}
        self.init()

        # for sess in [self.spa_session, self.spb_session, self.spc_session]:
        #     if sess: self.spsessions.append(sess)
        self.beyond830 = compareApplianceVersion(self.spsessions[0], '8.3.0')
        self.beyond831 = compareApplianceVersion(self.spsessions[0], '8.3.1')
        self.beyond819 = compareApplianceVersion(self.spsessions[0], '8.1.9')
        self.beyond0000 = compareApplianceVersion(self.spsessions[0], '0.0.0.0')
        self.beyond952 = compareApplianceVersion(self.spsessions[0], '9.5.2')

        if self.apply_overlays != {None: None}: self.gms_rest.removeApplyOverlay()
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        if self.src_sess == None:
            self.src_sess = self.tgs[0]['tgsess']
            self.src_ip = self.tgs[0]['datapath_ip']
        if self.dst_sess == None:
            self.dst_sess = self.tgs[1]['tgsess']
            self.dst_ip = self.tgs[1]['datapath_ip']
        self.abortTraffic()
        deleteTunnel(self.spsessions)
        self.app_ecva_zone_change = False

    def systemVxoaZoneBasedFirewallBIOFlowsTemp(self):
        self.before()

        self.addsubnets()
        self.setInterfaceZone(self.intf_zone)
        self.applyOverlays()
        self.verifyTunnelsUpCount([self.spb_session], self.tunnelUpCount, interval=10)
        self.step.genStep("Sleep 15 seconds.")
        time.sleep(15)
        self.sendTraffic()
        self.verifyFlowDetail()
        self.abortTraffic()

        self.after()

    def systemVxoaZoneBasedFirewallBIOFlowsTemp1(self):
        self.before()

        self.addsubnets()
        self.setInterfaceZone(self.intf_zone)
        self.applyOverlays()
        self.verifyTunnelsUpCount([self.spb_session], self.tunnelUpCount, interval=10)
        self.step.genStep("Sleep 15 seconds.")
        time.sleep(15)
        self.sendTraffic()
        self.verifyFlowDetail(app='a')
        self.abortTraffic()

        self.after()

    def systemVxoaZoneBasedFirewallBIOInternetFlowsTemp(self):
        self.before()

        self.addsubnets()
        self.setInternalSubnets(self.internal_subnets)
        self.addPtTunnelWithServiceName()
        self.setInterfaceZone(self.intf_zone)
        self.applyOverlays()
        self.verifyTunnelsUpCount([self.spb_session], self.tunnelUpCount, interval=10, passthroughinclude=self.passthroughinclude)
        self.step.genStep("Sleep 80 seconds.")
        time.sleep(80)

        self.sendTraffic()
        self.step.genStep("Reclassify current flows.")
        list(map(lambda x: appliancePostBySp(RestURL.FLOW_RECLASSIFICATION, {"spIds": []}, x), self.sps))
        self.verifyFlowDetail()  # act:20001, after reclassified change to 20000
        self.abortTraffic()

        self.after()

    def systemVxoaZoneBasedFirewallBIOInternetFlowsTemp1(self):
        self.before()

        self.addsubnets()
        self.setInternalSubnets(self.internal_subnets)
        self.addPtTunnelWithServiceName()
        self.setInterfaceZone(self.intf_zone)
        self.applyOverlays()
        self.verifyTunnelsUpCount([self.spb_session], self.tunnelUpCount, interval=10, passthroughinclude=self.passthroughinclude)
        self.step.genStep("Sleep 15 seconds.")
        time.sleep(15)

        self.sendTraffic()
        self.step.genStep("Reclassify current flows.")
        list(map(lambda x: appliancePostBySp(RestURL.FLOW_RECLASSIFICATION, {"spIds": []}, x), self.sps))
        self.verifyFlowDetail(app='a')  # act:20001, after reclassified change to 20000
        self.abortTraffic()

        self.after()

    def systemVxoaZoneBasedFirewallNonBIOSdwanFlowsTemp(self):
        self.before()

        self.setInterfaceZone(self.intf_zone)
        self.createSdwanTunnel()
        self.verifyTunnelsUpCount([self.spb_session], self.tunnelUpCount, interval=10)
        self.step.genStep("Sleep 15 seconds.")
        time.sleep(15)
        self.sendTraffic()
        self.verifyFlowDetail()
        self.abortTraffic()

        self.after()

    def systemVxoaZoneBasedFirewallNonBIOSdwanFlowsTemp1(self):
        self.before()

        self.setInterfaceZone(self.intf_zone)
        self.createSdwanTunnel()
        self.verifyTunnelsUpCount([self.spb_session], self.tunnelUpCount, interval=10)
        self.step.genStep("Sleep 15 seconds.")
        time.sleep(15)
        self.sendTraffic()
        self.verifyFlowDetail(app='a')
        self.abortTraffic()

        self.after()

    def systemVxoaZoneBasedFirewallNonBIOInternetFlowsTemp(self):
        self.before()

        self.createPtTunnel()
        self.createRoutePolicies()
        self.setInterfaceZone(self.intf_zone)
        self.verifyTunnelsUpCount([self.spb_session], self.tunnelUpCount, interval=10, passthroughinclude=self.passthroughinclude)
        self.step.genStep("Sleep 15 seconds.")
        time.sleep(15)
        self.sendTraffic()
        self.verifyFlowDetail()
        self.abortTraffic()

        self.after()

    def systemVxoaZoneBasedFirewallAntiSpoofingTemp(self):
        self.before()

        self.security_priority = '10'
        # Corporate -> Store, allow
        self.intf_zone = {'lan0': self.zone_ids[2], 'lan1': self.zone_ids[0]}
        self.security_map = '%s to %s (%s_%s)' % (self.zones[2], self.zones[0], self.zone_ids[2], self.zone_ids[0])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'
        self.src_ip = self.drive_data['spoofing_ip'][0]

        self.setInterfaceZone(self.intf_zone)
        time.sleep(3)
        self.sendTraffic()
        self.verifySpoofingFlowDetail(app='b')
        self.abortTraffic()

        # Store -> Wireless, deny
        self.intf_zone = {'lan0': self.zone_ids[0], 'lan1': self.zone_ids[1]}
        self.security_priority = None
        self.security_map = None
        self.security_action = 'Deny'
        self.security_reason = 'Implicit Policy'
        self.security_ingress_zone = self.zones[0]
        self.security_egress_zone = self.zones[1]
        self.src_ip = self.drive_data['spoofing_ip'][1]

        self.setInterfaceZone(self.intf_zone)
        self.sendTraffic()
        self.verifySpoofingFlowDetail(app='b')
        self.abortTraffic()

        self.after()

    def systemVxoaZoneBasedFirewallInterfacesTemp(self):
        # Intra zones, Implicit Allow
        # Inter zones, Policy Allow
        # Inter zones, Implicit Deny
        self.before()

        self.createInterfaces()
        self.setInterfaceZone(self.intf_zone)
        self.setWanFirewall(self.wan_fw)

        self.step.genStep("Sleep 5 seconds.")
        time.sleep(5)

        for self.seq in range(len(self.security_group)):

            if self.seq == 0:
                desc = "Scenario#1, test flows transmission across intra zones(same zones), the result is 'Implicit Allow'."
            elif self.seq == 1:
                desc = "Scenario#2, test flows transmission across inter zones(different zones), the result is 'Policy Allow'."
            elif self.seq == 2:
                desc = "Scenario#3, test flows transmission across inter zones(different zones), the result is 'Implicit Deny'."
            self.step.genStep(desc)

            self.src_sess = self.session_group[self.seq][0]
            self.dst_sess = self.session_group[self.seq][1]
            self.src_ip = self.dpip_group[self.seq][0]
            self.dst_ip = self.dpip_group[self.seq][1]

            self.security_priority = self.security_group[self.seq][0]
            self.security_map = self.security_group[self.seq][1]
            self.security_action = self.security_group[self.seq][2]
            self.security_reason = self.security_group[self.seq][3]
            self.security_ingress_zone = self.security_group[self.seq][4]
            self.security_egress_zone = self.security_group[self.seq][5]

            self.route_wan_routing = self.route_group[self.seq][0]
            self.route_lan_routing = self.route_group[self.seq][1]

            self.additionalSettings()
            time.sleep(20)
            self.sendTraffic()
            self.verifyFlowDetail()
            self.abortTraffic()

        self.after()

    def systemVxoaZoneBasedFirewallIntraZoneTemp(self):
        self.intf_zone = {'lan0': str(self.intra_zoneid), 'lan1': str(self.intra_zoneid)}
        self.setInterfaceZone(self.intf_zone)
        time.sleep(60)
        self.sendTraffic()
        time.sleep(10)
        self.verifyFlowDetail()
        self.abortTraffic()

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            if self.app_ecva_zone_change:
                self.changeInterfaceZone(intf_zone={'lan0': '0'}, sp=self.sps[0] ,sp_sess=self.spa_session)
            self.restore()
            if self.intf_zone: self.setInterfaceZone() # Restore zone to default
            if self.internal_subnets: self.setInternalSubnets()
            if self.src_sess != None and self.dst_sess != None:
                self.abortTraffic()
                list(map(lambda x: x.close(), [self.src_sess, self.dst_sess]))
            if self.apply_overlays != {None: None}: self.gms_rest.removeApplyOverlay()
            deleteTunnel(self.spsessions)
            list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
            if self.wesessions: list(map(lambda x: x.close(), self.wesessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def changeInterfaceZone(self, intf_zone={}, restore=False,sp=None,sp_sess=None):
        """
        Assign zone to interface
        :param intf_zone: {interface: zone_id} e.g. {'lan0':'1'} or {} to reset zones to default
        """
        self.step.genStep("Add zones to interfaces. %s. ('Default': '0', 'Store': '1', 'Wireless': '2', 'Corporate': '3', 'Business': '4', 'Catchall': '5', 'Breakout': '6')" % intf_zone)
        if restore:
            # Restore interfaces with init_script config
            init_script = [x for x in self.sps[1]['init_script'].splitlines() if 'system rout' in x]
            cmds = ['no system router rtr1', 'no system router rtr2', 'no system router rtr3', 'no system router rtr4'] + init_script
            list(map(lambda x: self.spb_session.execute(x), cmds))
        else:
            intf_rest = applianceGetBySp(RestURL.DEPLOYMENT, sp)['modeIfs']
            if intf_zone == {}:
                intf_zone = {'lan0': '0', 'lan1': '0', 'wan0': '0', 'wan1': '0'}
            for intf, zone in list(intf_zone.items()):
                ifinfo = [x for x in intf_rest if x['ifName'] in intf][0]
                rtr_name = ifinfo['devNum']
                if intf.startswith("ppp"):
                    # Assign zones to pppoe interface
                    cmd = "system router " + rtr_name + " pppoe "+ re.findall(r'\d', intf)[0] + " zone " + zone
                else:
                    # Assign zones to lan/wan, vlan, sub interface
                    intf_split = re.split("\.|\:", intf)
                    num = 0 if len(intf_split) == 1 else 1
                    rtr_ip = ifinfo['applianceIPs'][num]['ip']
                    cmd = "system router " + rtr_name + " ip " + rtr_ip + " zone " + zone
                sp_sess.execute(cmd)
