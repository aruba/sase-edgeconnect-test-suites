import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import re

class SystemVxoaZoneBasedFirewallRemoteLogTemp(FlowsHelpers, object):
    """
    Steps of this template:
    1. Apply overlay to appliances if needed.
    2. Assign zones to interfaces or overlays.
    3. Apply security policy if needed.
    3. Send traffic from one zone to another.
    4. Verify traffic is sent correctly as per the firewall policies, allow or deny.

    author: srath
    """
    def init(self):
        pass
    def applyOverlays(self):
        """
        Apply overlays to appliances
        """
        self.step.genStep("Apply overlay to appliances. %s" % self.apply_overlays)
        overlays = self.gms_rest.getOverlays()
        for ol, nepk in list(self.apply_overlays.items()):
            id = None if ol == None else [x for x in overlays if x['name'] == ol][0]['id']
            if nepk != None:
                app_rest = getGmsRestSession(GmsRestURL.APPLIANCE)
                for i, ne in enumerate(nepk):
                    nepk[i] = [x for x in app_rest if x['hostName'].lower().endswith(ne)][0]['id']
            self.gms_rest.addApplyOverlays(nepk=nepk, overlayid=id)

    def setInterfaceZone(self, intf_zone={}, restore=False, sps=[]):
        """
        Assign zone to interface
        :param intf_zone: {interface: zone_id} e.g. {'lan0':'1'} or {} to reset zones to default
        """
        if not sps:
            sps = self.sps
        for sp in sps:
            self.step.genStep("Add zones to interfaces. %s" % str(intf_zone))
            init_script = [x for x in sp['init_script'].splitlines() if 'system rout' in x]
            running_config = [x for x in self.spsession[sp['name']].execute("show running-config").splitlines() if 'system rout' in x]
            if restore:
                # Restore interfaces with init_script config
                cmds = ['no system router rtr1', 'no system router rtr2', 'no system router rtr3',
                        'no system router rtr4'] + init_script
                list(map(lambda x: self.spsession[sp['name']].execute(x), cmds))
            else:
                intf_rest = None
                if intf_zone == {}:
                    intf_zone = {'lan0': '0', 'lan1': '0', 'wan0': '0', 'wan1': '0'}
                for intf, zone in list(intf_zone.items()):
                    # Assign zones to pppoe interface
                    if intf.startswith("ppp"):
                        rtr_name = re.findall(r'rtr\d', [x for x in running_config if intf in x][0])[0]
                        cmd = "system router " + rtr_name + " pppoe " + re.findall(r'\d', intf)[0] + " zone " + zone
                        self.spsession[sp['name']].execute(cmd)
                        continue
                    # Assign zones to lan/wan, vlan, sub interface
                    if intf_rest == None:
                        intf_rest = applianceGetBySp(RestURL.NETWORK_INTERFACES, sp)['ifInfo']
                        self.step.genInfo(intf_rest)
                    for ifinfo in intf_rest:
                        if ifinfo['ifname'] == intf:
                            rtr_ip = ifinfo['ipv4']
                            break
                    if rtr_ip != '':
                        rtr_name = re.findall(r'rtr\d', [x for x in running_config if rtr_ip in x][0])[0]
                        cmd = re.findall(r'.*ip [.\d]+ ',
                                         [x for x in running_config if rtr_name in x and 'ip' in x and rtr_ip in x][0])[
                                  0] + "zone " + zone
                        self.spsession[sp['name']].execute(cmd)

    def setWanFirewall(self, wan_fw, sps=[]):
        if not sps:
            sps = self.sps
        if wan_fw:
            for sp in sps:
                deploy = applianceGetBySp(RestURL.DEPLOYMENT, sp)
                for wan, fw in list(wan_fw.items()):
                    self.step.genStep(
                        "Set %s firewall to %s. (0-Allow All, 1-Hardened, 2-Stateful Firewall, 3-Stateful+SNAT)" % (
                        wan, fw))
                    for mIf in deploy['modeIfs']:
                        if mIf['ifName'] == wan:
                            devNum = mIf['devNum']
                            ip = mIf['applianceIPs'][0]['ip']
                    self.spsession[sp['name']].execute('system router %s ip %s security-mode %s' % (devNum, ip, fw))
            time.sleep(5)


    def verifyFlowsCount(self, expected, loops=10, interval=10, ports=['0'], protocol=None, sp=None, src_ip=None, dst_ip=None):
        """
        Verify count for flow with specified src/dst ips and port is as expected.
        """
        if src_ip is None:
            src_ip=self.src_ip

        if dst_ip is None:
            dst_ip=self.dst_ip

        if sp is None:
            sp=self.sps[0]

        self.step.genInfo("Verify %s flows are generated(src: %s, dst:%s, ports: %s, protocol: %s)." % (expected, src_ip, dst_ip, ports, protocol))
        for i in range(loops):
            self.step.genInfo("looping")
            flows_rest = applianceGetBySp(RestURL.FLOWS, sp)['flows']
            self.step.genInfo(flows_rest)
            self.flows = []
            if ports is None:
                self.flows += [x for x in flows_rest if sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])]
            else:
                for port in ports:
                    self.flows += [x for x in flows_rest if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted(
                            [x[9], x[16]])]
            if protocol != None:
                self.flows = [x for x in self.flows if protocol == x[26]]
            if expected == None:
                return True
            if len(self.flows) == expected:
                return True
            logging.info("---------Loop %s: %s." % (i + 1, self.flows))
            time.sleep(interval)
        return False
    '''
    def verifyFlowDetail(self, src=None, dst=None, sp=None, ports=[]):
        """
        Verify flow detail is consistent with what is given
        """
        if src is None:
            src_ip=self.src_ip
        else:
            src_ip=src['datapath_ip']
        if dst is None:
            dst_ip=self.dst_ip
        else:
            dst_ip=dst['datapath_ip']
        if sp is None:
            sp=self.sps[0]
        if not ports:
            ports = self.ports

        for i, port in enumerate(ports):
            assert_true(self.verifyFlowsCount(self.flow_count, ports=[port], src_ip=src_ip, dst_ip=dst_ip, sp=sp))
            if self.flow_count != 0:
                act_details = self.getFlowDetailRest(port, self.flow_index, src_ip=src_ip, dst=dst_ip, sp=sp)['General']
                if port not in self.udp_ports:
                    if self.route_priority != None:
                        pri_key = 'Priority in Map' if act_details['Route'].has_key(
                            "Priority in Map") else 'Priority in Map (ACL)'
                        act_details['Route'][pri_key] = re.sub(r"\s.*\)", "", act_details['Route'][pri_key])
                        self.step.genInfo(
                            "Route-Priority, act: %s, exp: %s." % (act_details['Route'][pri_key], self.route_priority))
                        assert_equal(act_details['Route'][pri_key], self.route_priority)
                    if self.route_rx_action != None:
                        self.step.genInfo("Route-Rx Action, act: %s, exp: %s." % (
                        act_details['Route']['Rx Action'], self.route_rx_action))
                        assert_equal(act_details['Route']['Rx Action'], self.route_rx_action)
                    if self.route_tx_action != None:
                        self.step.genInfo("Route-Tx Action, act: %s, exp: %s." % (
                        act_details['Route']['Tx Action'], self.route_tx_action))
                        assert_equal(act_details['Route']['Tx Action'], self.route_tx_action)
                    if self.route_internet_flow != None:
                        self.step.genInfo("Route-Internet flow, act: %s, exp: %s." % (
                        act_details['Route']['Internet flow'], self.route_internet_flow))
                        assert_equal(act_details['Route']['Internet flow'], self.route_internet_flow)
                    if self.route_wan_routing != None:
                        self.step.genInfo("Route-WAN Routing, act: %s, exp: %s." % (
                        act_details['Route']['WAN routing'], self.route_wan_routing))
                        assert_equal(act_details['Route']['WAN routing'], self.route_wan_routing)
                    if self.route_lan_routing != None:
                        self.step.genInfo("Route-LAN Routing, act: %s, exp: %s." % (
                        act_details['Route']['LAN routing'], self.route_lan_routing))
                        assert_equal(act_details['Route']['LAN routing'], self.route_lan_routing)
                if self.security_priority != None:
                    sec_key = 'Priority in Map' if act_details['Security'].has_key(
                        "Priority in Map") else 'Priority in Map (ACL)'
                    act_details['Security'][sec_key] = re.sub(r"\s.*\)", "", act_details['Security'][sec_key])
                    self.step.genInfo("Security-Priority, act: %s, exp: %s." % (
                    act_details['Security'][sec_key], self.security_priority))
                    assert_equal(act_details['Security'][sec_key], self.security_priority)
                if self.security_map != None:
                    self.step.genInfo(
                        "Security-Map, act: %s, exp: %s." % (act_details['Security']['Map Name'], self.security_map))
                    assert_equal(act_details['Security']['Map Name'], self.security_map)
                if self.security_action != None:
                    self.step.genInfo("Security-Action, act: %s, exp: %s." % (
                    act_details['Security']['Action'], self.security_action))
                    assert_equal(act_details['Security']['Action'], self.security_action)
                if self.security_reason != None:
                    self.step.genInfo("Security-Reason, act: %s, exp: %s." % (
                    act_details['Security']['Reason'], self.security_reason))
                    assert_equal(act_details['Security']['Reason'], self.security_reason)
                if self.security_egress_zone != None:
                    self.step.genInfo("Security-Egress Zone, act: %s, exp: %s." % (
                    act_details['Security']['Egress Zone'], self.security_egress_zone))
                    assert_equal(act_details['Security']['Egress Zone'], self.security_egress_zone)
                if self.security_ingress_zone != None:
                    self.step.genInfo("Security-Ingress Zone, act: %s, exp: %s." % (
                    act_details['Security']['Ingress Zone'], self.security_ingress_zone))
                    assert_equal(act_details['Security']['Ingress Zone'], self.security_ingress_zone)
                if self.opt_accel_status != None:
                    self.step.genInfo("Optimization-TCP Acceleration Status, act: %s, exp: %s." % (
                    act_details['Optimization']['TCP Acceleration Status'], self.opt_accel_status))
                    assert_equal(act_details['Optimization']['TCP Acceleration Status'], self.opt_accel_status)
                if self.opt_accel_info != None:
                    self.step.genInfo("Optimization-TCP Acceleration Info, act: %s, exp: %s." % (
                    act_details['Optimization']['TCP Acceleration Info'], self.opt_accel_info))
                    assert_equal(act_details['Optimization']['TCP Acceleration Info'], self.opt_accel_info)
                if self.opt_accel_configured != None:
                    self.step.genInfo("Optimization-TCP Acceleration Configured, act: %s, exp: %s." % (
                    act_details['Optimization']['TCP Acceleration Configured'], self.opt_accel_configured))
                    assert_equal(act_details['Optimization']['TCP Acceleration Configured'], self.opt_accel_configured)
    '''
    def getFlowDetailRest(self, port, index=0, src_ip=None, dst_ip=None, sp=None):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        """
        if src_ip is None:
            src_ip=self.src_ip
        if dst_ip is None:
            dst_ip=self.dst_ip
        if sp is None:
            sp=self.sps[0]

        self.step.genInfo("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        flow = sorted(self.flows, key=lambda x: x[0])[index]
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

    def addRemoteLogServerByRest(self, sp, server_ip=None, min_severity='Info', facility='all'):
        """
        #Add Remote log servers using rest url.
        :param sp: Appliance on which servers need to be added.
        :param server_ip: Remote server ip.
        :param min_severity: minimum severity to be logged. default 'info'
        :param facility: default 'all'
        :return: None
        """
        if server_ip is None:
            logger.error("server ip can not be None")
        server_data = []
        server_data_dict = {'self': {}, 'ip': server_ip}
        server_data_dict['self']['fac'] = facility
        server_data_dict['self']['min_severity'] = min_severity
        server_data.append(server_data_dict)
        appliancePostBySp(RestURL.LOGGING_REMOTE, server_data, sp)

    def postSecurityMapsSettings(self, sp, map='map1', imp_fw_drop_log_level=7):
        """
        #Set Log level for "Deny all" events in security policies.
        :param sp: Appliance security map settings need to be applied.
        :param map: map name. default is map1
        :param imp_fw_drop_log_level: log level for 'Deny All' events. Default is 7 ('Info')
        :return: None
        """
        security_map_data = {map: {'logging': {'imp_fw_drop': imp_fw_drop_log_level}}}
        appliancePostBySp(RestURL.SECURITY_MAPS_SETTINGS, security_map_data, sp)

    def inoundPortForwardingByRest(self, sp=None, ipf_data=[]):
        """
        #Set port forwarding rules by Rest.
        :param ipf_data: Has to be a correct value. can't be None
        :return: None
        """
        if sp is None:
            logger.error("sp data can not be None")
        else:
            appliancePostBySp(RestURL.INBOUND_PORT_FORWARDING2, ipf_data, sp)

    def checksyslog(self, tg, file='/var/log/messages', pattern_list=[], additional_command=False):
        """
        author: srath

        find specific pattern in syslog file in specified TG
        """
        if tg is None:
            return False
        elif not isinstance(pattern_list, list):
            logging.error('Patten_list is expected to be a list')
            return False
        elif len(pattern_list) == 0:
            cmd = "cat " + file
        else:
            cmd = "cat " + file
            for pattern in pattern_list:
                cmd = cmd + "| grep " + pattern
        if additional_command:
            cmd = cmd + "| " + additional_command

        try:
            check_file_cmd = "[ -f " + file + " ] && echo 'Found' || echo 'Not Available'"
            file_status = tg['tgsess'].execute(check_file_cmd)
            if "Found" in file_status:
                result = tg['tgsess'].execute(cmd)
                logging.info('successfully executed the command ' + cmd + ' on ' + tg['name'])
                return result
            else:
                raise Exception("File %s not found" % file)
        except Exception as e:
            logging.error('unable to execute the command ' + cmd + ' on ' + tg['name'])
            return e

    def deletesyslog(self, tg, file='/var/log/messages', pattern_list=[]):
        """
        author: srath

        Delete specific pattern in syslog file in specified TG
        """
        if tg is None:
            return False
        elif not isinstance(pattern_list, list):
            logging.error('Patten_list is expected to be a list')
            return False
        elif len(pattern_list) == 0:
            cmd = "sed -i '/.*/d' " + file
        else:
            cmd = "sed -i '/"
            for pattern in pattern_list:
                cmd = cmd + pattern + ".*"
            cmd = cmd + "/d' " + file

        try:
            check_file_cmd = "[ -f " + file + " ] && echo 'Found' || echo 'Not Available'"
            file_status = tg['tgsess'].execute(check_file_cmd)
            if "Found" in file_status:
                result = tg['tgsess'].execute(cmd)
                logging.info('successfully executed the command ' + cmd + ' on ' + tg['name'])
                return result
            else:
                raise Exception("File %s not found" % file)
        except Exception as e:
            logging.error('unable to execute the command ' + cmd + ' on ' + tg['name'])
            return e

    def startstopRsyslog(self, tg, start=False, restart=True, stop=False):
        """
        author: srath

        start/stop/restart rsyslog in specified TG
        """
        if tg is None:
            return False
        if start:
            cmd = "service rsyslog start"
        elif restart:
            cmd = "service rsyslog restart"
        elif stop:
            cmd = "service rsyslog stop"

        tg['tgsess'].execute(cmd)

    def sendallTraffic(self, src=None, dst=None, ping=True, tcp_ports=[], udp_ports=[], all_tg_info=None):
        """
        Send icmp, tcp, udp traffic from src tg to dst tg
        author:srath
        """
        if all_tg_info is None:
            tgs_name = [src, dst]
            all_tg_info = createSpecificTgInfos(tgs_name, 'full')
        src_sess = src['tgsess']
        dst_sess = dst['tgsess']
        src_ip = src['datapath_ip']
        dst_ip = dst['datapath_ip']

        if ping:
            logging.info("Send ping traffic, src: %s, dst: %s." % (src_ip, dst_ip))
            src_sess.execute("nohup ping %s > /dev/null &" % dst_ip)
        if udp_ports:
            for port in udp_ports:
                logging.info("Send udp traffic, src: %s, dst: %s, port: %s." % (src_ip, dst_ip, port))
                dst_sess.execute("nohup iperf -s -p %s -u > /dev/null &" % port)
                src_sess.execute("nohup iperf -c %s -p %s -u -t 800 > /dev/null &" % (dst_ip, port))
        if tcp_ports:
            for port in tcp_ports:
                logging.info("Send tcp traffic, src: %s, dst: %s, port: %s." % (src_ip, dst_ip, port))
                dst_sess.execute("nohup iperf -s -p %s > /dev/null &" % port)
                src_sess.execute("nohup iperf -c %s -p %s -t 1200 > /dev/null &" % (dst_ip, port))

    def abortTraffic(self,sps=[]):
        """
        Abort all traffic
        """
        if not sps:
            sps = self.sps
        self.step.genStep("Abort traffic and reset flows.")
        list(map(lambda x: x.execute("killall -9 ping iperf"), [self.src_sess, self.dst_sess]))
        for sp in sps:
            self.spsession[sp['name']].execute("active-flows reset-all")
        time.sleep(3)

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.gms_rest = GmsRest()
        self.fCli = FlowsCli()
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps= ApMgmGlobals.getallAppliance()
        self.allspsessions=[]
        self.spsession={}
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess
        self.tunnelspsessions=[self.allspsessions[0], self.allspsessions[2]]
        self.src_sess = None
        self.dst_sess = None
        self.apply_overlays = {None: None}
        self.zones = self.drive_data['zones']
        self.zone_ids = self.drive_data['zone_ids']
        self.overlays = self.drive_data['overlays']
        self.ports = ['0']
        self.flow_count = 1
        self.flow_index = 0
        self.intf_zone = {}
        self.tunnelUpCount = None
        self.acls = {"data":
                    {"acl_tcp_allow":
                         {"entry":
                              {"10": {"application": "Microsoft", "comment": "TCP Port: 4125", "permit": True},
                               "20": {"application": "Netiq", "comment": "TCP Port: 10116", "permit": True},
                               }},
                     "acl_http_allow":
                         {"entry":
                               {"10": {"application": "Http", "comment": "TCP Port: 80", "permit": True},
                                "20": {"application": "Https", "comment": "TCP Port: 443", "permit": True},
                               }},
                     "acl_udp_icmp_allow":
                         {"entry":
                              {"10": {"application": "Ventrilo", "comment": "UDP Port: 3785", "permit": True},
                               "20": {"protocol": "icmp", "comment": "", "permit": True}}}},
                "options": {"merge": False, "delDependent": True}}

        self.step.genStep("Testcase specific initialization started")
        self.init() # Testcase specific init will override this
        self.step.genStep("Testcase specific initialization done")
        if self.apply_overlays != {None: 'all'}: self.gms_rest.removeApplyOverlay()
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        if self.src_sess == None:
            self.src_sess = self.tgs[0]['tgsess']
            self.src_ip = self.tgs[0]['datapath_ip']
        if self.dst_sess == None:
            self.dst_sess = self.tgs[1]['tgsess']
            self.dst_ip = self.tgs[1]['datapath_ip']
        self.abortTraffic()
        #deleteTunnel(self.allspsessions)
        self.step.genStep("Completed Initial setup")

    def tearDown(self):
        try:
            self.step.genStep("Restore settings as part of Tear down process.")
            if self.intf_zone: self.setInterfaceZone()  # Restore zone to default
            if self.src_sess != None and self.dst_sess != None:
                self.abortTraffic()
                list(map(lambda x: x.close(), [self.src_sess, self.dst_sess]))
            if self.apply_overlays != {None: None}: self.gms_rest.removeApplyOverlay()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def addAcl(self, acls=None, sps=[]):
        if acls is None:
            acls = self.acls
        self.step.genStep("Add ACLs")
        if not sps:
            sps = self.sps
        list(map(lambda x: appliancePostBySp(RestURL.ACLS, acls, x), sps))

    def addSecurityPolicies(self, policy_map=None, sps=[]):
        if policy_map is None:
            raise Exception("Policy map can't be None")
        if not sps:
            sps = self.sps
        self.step.genStep("Add Security policies")
        list(map(lambda x: appliancePostBySp(RestURL.SECURITY_MAPS, policy_map, x), sps))

    def delSecurityPolicy(self, smap='map1', from_zone_id=None, to_zone_id=None, sps=[]):
        if not sps:
            sps = self.sps
        if from_zone_id is None or to_zone_id is None:
            raise Exception("Zone Ids can't be None")
        zonemap = str(from_zone_id) + "_" + str(to_zone_id)
        tail_url = "securityMaps/" + smap + "/" + zonemap
        self.step.genStep("Delete Security policy")
        list(map(lambda x: applianceRestDeleteBySp(tail_url, x), sps))

    def setInboundPortForwarding(self, ipf_data=[], sps=[]):
        if not sps:
            sps = self.sps
        self.step.genStep("Set Inbound Port forwarding rules")
        for sp in sps:
            self.inoundPortForwardingByRest(sp=sp, ipf_data=ipf_data)

    def compareFlowDetailSyslog(self, syslog_server=None, syslog_file='/var/log/messages', sp=None, src=None, dst=None, ports=None, loop=10, interval=5, protocol=None, syslog_expected=True):
        """
        Verify flow detail should match with syslog flow entry
        """
        self.beyond952 = compareApplianceVersion(self.allspsessions[0], '9.5.2')
        if src is None:
            src_ip = self.src_ip
        else:
            src_ip=src['datapath_ip']
        if dst is None:
            dst_ip = self.dst_ip
        else:
            dst_ip=dst['datapath_ip']
        if sp is None:
            sp=self.sps[0]

        flow_ids = []
        if ports is None:
            ports = self.ports

        for i, port in enumerate(ports):
            protocol = self.port_protocol_map[port]
            assert_true(self.verifyFlowsCount(self.flow_count, loops=loop, ports=[port], sp=sp, src_ip=src_ip, dst_ip=dst_ip, protocol=protocol))
            time.sleep(20)
            flow_patterns = ['netflowd', 'Action', src_ip, dst_ip, port, protocol]
            if syslog_expected:
                syslog_loop = loop
            else:
                syslog_loop = 1
            for j in range(syslog_loop):
                result = self.checksyslog(syslog_server, file=syslog_file, pattern_list=flow_patterns,
                                 additional_command="tail -1")
                output_list = result.split("\n")
                self.step.genInfo("syslog entry: %s" % str(output_list))
                if output_list[0] != '':
                    break
                else:
                    time.sleep(interval)
            if output_list[0] != '':
                fields = output_list[0].split(",")
                self.beyond9210 = compareApplianceVersion(self.spsession[sp['name']], (lab_credentials.get('ip_0413')))
                if self.beyond9210:
                    flow_level = ((re.split(r'\s+', fields[0])[9]).split(']')[0]).split('[')[1]
                    fields[0] = re.split(r':\s+', fields[0])[-1]
                else:
                    flow_level = ((re.split(r'\s+', fields[0])[5]).split(']')[0]).split('[')[1]
                    fields[0] = re.split(r'\s+', fields[0])[-1]
                # python
                flow_dict = {k.strip(): (v.strip() or None) for field in fields if field and field.strip() for k, v in
                             [field.split(':', 1) if ':' in field else (field, '')]}
                self.step.genInfo("Flow found in syslog server for %s from %s to %s port:%s " % (self.port_protocol_map[port], src_ip, dst_ip, port))
            else:
                self.step.genInfo("No matching flow found in syslog server for %s from %s to %s port:%s " % (self.port_protocol_map[port], src_ip, dst_ip, port))
                continue
            if self.flow_count != 0:
                fl_details = self.getFlowDetailRest(port, self.flow_index, sp=sp)['General']
                self.step.genInfo(str(fl_details))
                self.step.genInfo("Route-Protocol- Flow: %s, Syslog: %s" % (
                    fl_details['Route']['Protocol'], flow_dict['Protocol']))
                assert_equal(fl_details['Route']['Protocol'], flow_dict['Protocol'], "protocol name not matching")

                self.step.genInfo("Route-Overlay- Flow: %s, Syslog: %s" % (
                    fl_details['Route']['Overlay'], flow_dict['Overlay']))
                assert_equal(fl_details['Route']['Overlay'], flow_dict['Overlay'], "Overlay not matching")

                self.step.genInfo("Route-Flow Direction- Flow: %s, Syslog: %s" % (
                    fl_details['Route']['Flow Direction'], flow_dict['Direction']))
                assert_equal(fl_details['Route']['Flow Direction'], flow_dict['Direction'])

                if fl_details['Security']['Reason'] == 'Policy':
                    zones = fl_details['Security']['Map Name'].split(" ")
                    self.step.genInfo(
                        "Security-Ingress Zone- Flow: %s, Syslog: %s" % (zones[0], flow_dict['FromZone']))
                    assert_equal(zones[0], flow_dict['FromZone'])

                    self.step.genInfo("Security-Egress Zone- Flow: %s, Syslog: %s" % (zones[2], flow_dict['ToZone']))
                    assert_equal(zones[2], flow_dict['ToZone'])
                else:
                    if self.beyond952:
                        self.step.genInfo(
                            "Security-Ingress Zone- Flow: %s, Syslog: %s" % (fl_details['Security']['Flow Source Zone'], flow_dict['FromZone']))
                        assert_equal(str(fl_details['Security']['Flow Source Zone'].split(' ')[0]), flow_dict['FromZone'])

                        self.step.genInfo("Security-Egress Zone- Flow: %s, Syslog: %s" % (fl_details['Security']['Flow Dest Zone'], flow_dict['ToZone']))
                        assert_equal(str(fl_details['Security']['Flow Dest Zone'].split(' ')[0]), flow_dict['ToZone'])
                    else:
                        self.step.genInfo(
                            "Security-Ingress Zone- Flow: %s, Syslog: %s" % (
                            fl_details['Security']['Source Zone'], flow_dict['FromZone']))
                        assert_equal(str(fl_details['Security']['Source Zone'].split(' ')[0]),
                                     flow_dict['FromZone'])

                        self.step.genInfo("Security-Egress Zone- Flow: %s, Syslog: %s" % (
                        fl_details['Security']['Dest Zone'], flow_dict['ToZone']))
                        assert_equal(str(fl_details['Security']['Dest Zone'].split(' ')[0]), flow_dict['ToZone'])

                action_dict = {'Deny': 'drop', 'Allow': 'allow'}
                self.step.genInfo("Security-Action- Flow: %s, Syslog: %s" % (
                    fl_details['Security']['Action'], flow_dict['Action']))
                assert_equal(action_dict[fl_details['Security']['Action']], flow_dict['Action'])
                '''
                # This verification is commented because this field does not appear in old build.
                self.step.genInfo("Route-Ingress interface- Flow: %s, Syslog: %s" % (
                    fl_details['Route']['Ingress interface'], flow_dict['InputInt']))
                assert_equal(fl_details['Route']['Ingress interface'].lower(), flow_dict['InputInt'])
                '''
                self.step.genInfo("Stats-Source IP- Flow: %s, Syslog: %s" % (
                    fl_details['Stats']['Source IP'], flow_dict['SrcAddr']))
                assert_equal(fl_details['Stats']['Source IP'].lower(), flow_dict['SrcAddr'])

                self.step.genInfo("Stats-Dest IP- Flow: %s, Syslog: %s" % (
                    fl_details['Stats']['Dest IP'], flow_dict['DstAddr']))
                assert_equal(fl_details['Stats']['Dest IP'].lower(), flow_dict['DstAddr'])
                flow_ids.append(fl_details['Stats']['Flow ID'])
        return flow_ids

    def systemVxoaZoneBasedFirewallRemoteLog(self, sp=None, map_name='map1', syslog_server=None, file='/var/log/messages', expected_syslog=True, deny_all_log_level=0, remote_log_sev='Info', rebootapp = False, tunnelspessions=None, traffic_src=None, traffic_dst=None, traffic_ports=[], apply_overlay=True, internet_ip=None, checkpassthrough=False, traffic_type='all'):
        if sp is None:
            sp = self.sps[2]
        if syslog_server is None:
            syslog_server = self.tgs[0]
            syslog_server_ip = self.tgs[0]['mgmt_addr']
        if traffic_src is None:
            traffic_src = self.tgs[0]
        if traffic_dst is None:
            traffic_dst = self.tgs[1]
        if not traffic_ports:
            traffic_ports = self.ports
            tcp_ports = [traffic_ports[-2], traffic_ports[-3]]
            udp_ports = [traffic_ports[-1]]
        all_tg_info=self.tgs
        if internet_ip is None:
            internet_ip = self.dst_ip
        if tunnelspessions is None:
            tunnelspessions = self.tunnelspsessions
        # Test steps starts here
        if apply_overlay:
            self.applyOverlays()
        self.step.genStep("Verify Tunnels on SP")
        self.verifyTunnelsUpCount(tunnelspessions, self.tunnelUpCount, interval=10)
        self.step.genStep("Add Remote logging server on SP")
        self.addRemoteLogServerByRest(sp, server_ip=syslog_server_ip, min_severity=remote_log_sev)
        self.step.genStep("Enable logging level for 'Deny all' events on source SP")
        self.postSecurityMapsSettings(sp, map=map_name, imp_fw_drop_log_level=deny_all_log_level)
        '''Below two steps are work around to get appropriate flow entry in syslog as there is not flowid exported to 
        syslog.refer bug-VXOA-50225 '''

        self.step.genInfo("Deleting older flow entries from syslog")
        self.deletesyslog(syslog_server, file=file, pattern_list=['netflowd', 'Action', 'Reason'])
        self.startstopRsyslog(syslog_server,restart=True) # this is required as we deleted some entries from syslog

        self.step.genStep("Send traffic")
        if checkpassthrough:
            pinginternet(src_tg=traffic_src, dst=internet_ip)
        elif traffic_type == 'http':
            self.sendallTraffic(src=traffic_src, dst=traffic_dst, ping=False, tcp_ports=['80','443'], all_tg_info=all_tg_info)
        elif traffic_type == 'all':
            self.sendallTraffic(src=traffic_src, dst=traffic_dst, tcp_ports=tcp_ports, udp_ports=udp_ports, all_tg_info=all_tg_info)
        self.step.genInfo("Sleep 3 seconds.")
        time.sleep(3)
        self.step.genStep("Verify flow details in remote syslog server")
        flow_ids = self.compareFlowDetailSyslog(syslog_server=syslog_server, sp=sp, ports=traffic_ports, syslog_expected=expected_syslog)
        self.abortTraffic()
        if not expected_syslog:
            assert_equal(len(flow_ids), 0)
            self.step.genInfo("No flow observed in syslog as expected")
            return True
        else:
            assert_not_equal(len(flow_ids), 0, "No expected flows observed in syslog.")
            self.step.genInfo("Total %s flows are observed in syslog" % str(len(flow_ids)))
            time.sleep(20)
            for flow in flow_ids:
                flow_delete_patterns = ['cflow_event_enqueue_delete', flow]
                self.step.genStep("Verify flow deletion in remote syslog server")
                self.checksyslog(syslog_server, file=file, pattern_list=flow_delete_patterns, additional_command="tail -1")

        if rebootapp:
            reboot_data = {"reboot_type": "Normal", "save_db": 'true', "clear_nm": 'false', "next_partition": '',
                           "delay": 0, "applyBeforeReboot": {"hostname": ""}}
            self.step.genStep("Reboot appliance")
            appliancePostBySp(RestURL.REBOOT, reboot_data, sp)
            assert_true(session.waitForAppliancesToReboot([self.spsession[sp['name']]]))
            self.allspsessions = []
            for sp in self.sps:
                self.spsession[sp['name']].close()
                app_sess = ApplianceSession(sp)
                self.allspsessions.append(app_sess)
                self.spsession[sp['name']] = app_sess
            self.tunnelspsessions = [self.allspsessions[0], self.allspsessions[2]]
