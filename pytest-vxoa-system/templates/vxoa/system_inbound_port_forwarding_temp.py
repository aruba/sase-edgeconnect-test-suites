import lab_credentials
from api.common.apmgm_dependency import *
from api.common.gms_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from testsuites.system.common.system_helpers import ChangeApplianceModeHelpers

class SystemInboundPortForwardingTemp(FlowsHelpers, ChangeApplianceModeHelpers, unittest.TestCase):
    """
    Steps of this template:
    1. Configure 2 port inline router mode with stateful firewall on spb
    2. Configure the Inbound Port Forwarding Rules to forward UDP traffic to port 5000 on tgb
    3. Configure the return path route
    4. Start traffic from WanEm
    5. Verify that traffic reaches TFTP server, Verify the information is correct in the flow details
    6. Stop the traffic change the rule to allow TCP traffic instead of UDP on same port, Verify that
    7. Stop the traffic and change the fule to allow ICMP traffic, Verify that traffic doesn't flow
    8. Change to UDP port 80, Start traffic again and verify that traffic doesn't flow
    9. Change source IP/Subnet to exclude the WanEm, Change UDP port to 5000, Verify that traffic is 10. Change destination IP/Subnet to exclude Ecorg Wan Interfaces, Change Source IP/Subnet to 11. Change back to correct source and destination IP's and port 5000 with UDP protocol, Restart the traffic, Verify that traffic flows without any issues and flow details show the correct flow information
    12. Change the setting to stateful firewall with snat, and repeat the above steps
    author: ytan
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sp_names = ['OFFSHORE2-VXA', 'OFFSHORE2-VXC', 'OFFSHORE2-VXB']
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        # CLI Sessions for both appliances
        self.tb = GmsTestGlobals.getTestbed().name
        self.pt_tunnel = 'test1_pt'
        self.port = 5000
        self.prot = "udp"
        self.bonding_policy = 2
        self.prot_others = ["tcp", "icmp"]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.fCli = FlowsCli()
        self.tg_names = ['offshore2-tgb']
        self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        self.wanemsession = createWanemCliSession()
        self.components = ApMgmGlobals.getTestbed().testbed['components']
        self.gmsrest = GmsRest()
        self.step.genStep("Remove old overlay")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.beyond819 = compareApplianceVersion(self.spsessions[0], "8.1.9")
        self.beyond8200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0367')))
        self.beyond940 = compareApplianceVersion(self.spsessions[2], (lab_credentials.get('ip_0429')))
        self.tgs[0]['tgsess'].execute('killall iperf')
        self.wanemsession.execute('killall iperf')
        self.init()

    def init(self):
        self.interfaces = ['wan0', 'wan1']

    # Overload the 'before' method for some special cases
    def before(self):
        pass

    # Overload the 'after' method for some special cases
    def after(self):
        pass

    def configureNAT(self):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']
        b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne)
        for i, modeIf in enumerate(b_deployment['modeIfs']):
            if modeIf['ifName'] == 'wan0':
                b_deployment['modeIfs'][i]['applianceIPs'][0]["behindNAT"] = 'auto'
            elif modeIf['ifName'] == 'bvi0':
                b_deployment['modeIfs'][i]['applianceIPs'][0]['brifs']['wan0']["behindNAT"] = 'auto'

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % b_ne, b_deployment)
        time.sleep(10)

    def systemInboundPortForwardingTemp(self):
        """
        1. Configure 2 port inline router mode with stateful firewall on spb
        2. Configure the Inbound Port Forwarding Rules to forward UDP traffic to port 5000 on tgb
        3. Configure the return path route
        4. Start traffic from WanEm
        5. Verify that traffic reaches TFTP server, Verify the information is correct in the flow details
        6. Stop the traffic change the rule to allow TCP traffic instead of UDP on same port, Verify that
        7. Stop the traffic and change the fule to allow ICMP traffic, Verify that traffic doesn't flow
        8. Change to UDP port 80, Start traffic again and verify that traffic doesn't flow
        9. Change source IP/Subnet to exclude the WanEm, Change UDP port to 5000, Verify that traffic
        10. Change destination IP/Subnet to exclude Ecorg Wan Interfaces, Change Source IP/Subnet to include WanEm Interfaces, Start traffic and verify that it's still dropped at the firewall
        11. Change back to correct source and destination IP's and port 5000 with UDP protocol, Restart the traffic, Verify that traffic flows without any issues and flow details show the correct flow information
        12. Change the setting to stateful firewall with snat, and repeat the above steps
        """
        #security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.before()

        for mode in [2, 3]:
            for interface in self.interfaces:
                self.step.genStep("1. Configure inline router mode with stateful firewall on spb")
                self.spsessions[2].execute("interface %s security-mode %d" % (interface, mode))
                self.spsessions[2].execute("no cli session paging enable")
                cmds = [x for x in self.spsessions[2].execute('show running-config').splitlines() if 'system router rtr3' in x and "security-mode" in x]
                for i in range(len(cmds)):
                    self.spsessions[2].execute('%s %d' % (' '.join(cmds[i].split()[:6]), mode))

            self.step.genStep("2. Configure the Inbound Port Forwarding Rules to forward %s traffic to port %d on tgb" % (self.prot, self.port))
            self.spsessions[2].execute("interface %s security-mode %d" % (interface, mode))
            self.spsessions[2].execute(('system dnat-rules add "0.0.0.0/0,0.0.0.0/0,%d,%s,%s,%d,false,port service"') % (self.port, self.prot, self.tb_para['TG2_DPIP'], self.port))
            self.spsessions[2].execute('show system dnat-rules')

            self.step.genStep("3. Configure the return path route")
            self.spsessions[2].execute("no interface tunnel %s" % self.pt_tunnel)
            time.sleep(10)
            self.spsessions[2].execute(("interface tunnel %s create %s 0.0.0.0 32 auto no_encap") % (self.pt_tunnel, self.tb_para['SP2_APPIP']))
            self.spsessions[2].execute("interface tunnel %s nat-mode snat" % self.pt_tunnel)
            self.spsessions[2].execute("interface tunnel %s admin up" % self.pt_tunnel)

            deleteRoutePolicies(self.spsessions[2])
            self.spsessions[2].execute("route-map map1 10 match matchstr protocol:%s,either_port:%d" % (self.prot, self.port))
            self.spsessions[2].execute('route-map map1 10 set tunnel %s if-down pass-through' % self.pt_tunnel)

            self.step.genStep("4. Start traffic from WanEm")
            self.sendTraffic(self.prot)

            self.step.genStep("5. Verify that traffic reaches iperf %s server, Verify the information is correct in the flow details" % self.prot)
            assert_true(self.verifyFlows(ports=[str(self.port)], ips=[self.tb_para['WANEM1_ETH2_PUBLICIP'], self.tb_para['TG2_DPIP']], prot=self.prot, tunnel=self.pt_tunnel))
            self.verifyPTFlow()

            self.step.genStep("6. Stop the traffic change the rule to allow %s traffic instead of %s on same port, Verify that traffic doesn't flow" % (self.prot_others[0], self.prot))
            self.verifyWrongProtNoTraffic(self.prot_others[0])

            self.step.genStep("7. Stop the traffic and change the fule to allow %s traffic, Verify that traffic doesn't flow" % self.prot_others[1])
            self.verifyWrongProtNoTraffic(self.prot_others[1])

            self.step.genStep("8. Change to port 80, Start traffic again and verify that traffic doesn't flow")
            self.verifyWrongPortNoTraffic(80)

            self.step.genStep("9. Change source IP/Subnet to exclude the WanEm, Change port to %d, Verify that traffic doesn't flow" % self.port)
            self.verifyExcludeSrcIPNoTraffic('%s/32' % ('.'.join(re.split(r'\.', self.tb_para['WANEM1_ETH2_PUBLICIP'])[0:3]) + ".30"), self.prot)

            self.step.genStep("10. Change destination IP/Subnet to exclude Ecorg Wan Interfaces, Change Source IP/Subnet to include WanEm Interfaces, Start traffic and verify that it's still dropped at the firewall")
            self.verifyExcludeDestIPNoTraffic('%s/32' % ('.'.join(re.split(r'\.', self.tb_para['SP2_WAN0_PUBLICIP'])[0:3]) + ".30"), self.prot)

            self.step.genStep("11. Change back to correct source and destination IP's and port %d with UDP protocol, Restart the traffic, Verify that traffic flows without any issues and flow details show the correct flow information" % self.port)
            self.verifyIncludeSrcDestIPNoTraffic(self.tb_para['WANEM1_ETH2_PUBLICIP'], self.tb_para['TG2_DPIP'], self.prot)

            self.step.genStep("12. Change the setting to stateful firewall with snat, and repeat the above steps")

        self.after()

    def verifyWrongProtNoTraffic(self, prot):
        self.wanemsession.execute("killall iperf")
        self.tgs[0]['tgsess'].execute('killall iperf')
        self.spsessions[2].execute('active-flows reset-all')
        self.spsessions[2].execute(('system dnat-rules add "0.0.0.0/0,0.0.0.0/0,%d,%s,%s,%d,false,port forwarding service"') % (self.port, prot, self.tb_para['TG2_DPIP'], self.port))
        self.spsessions[2].execute('show system dnat-rules')
        self.sendTraffic(prot)
        self.verifyNoFlows(ports=[str(self.port)], ips=[self.tb_para['WANEM1_ETH2_PUBLICIP'], self.tb_para['TG2_DPIP']], prot=prot, tunnel=self.pt_tunnel)

    def verifyExcludeSrcIPNoTraffic(self, sip, prot):
        self.wanemsession.execute("killall iperf")
        self.tgs[0]['tgsess'].execute('killall iperf')
        self.spsessions[2].execute('active-flows reset-all')
        self.spsessions[2].execute(('system dnat-rules add "%s,0.0.0.0/0,%d,%s,%s,%d,false,port forwarding service"') % (sip, self.port, prot, self.tb_para['TG2_DPIP'], self.port))

        self.spsessions[2].execute('show system dnat-rules')
        self.sendTraffic(prot)
        self.verifyNoFlows(ports=[str(self.port)], ips=[self.tb_para['WANEM1_ETH2_PUBLICIP'], self.tb_para['TG2_DPIP']], prot=prot, tunnel=self.pt_tunnel)

    def verifyExcludeDestIPNoTraffic(self, dip, prot):
        self.wanemsession.execute("killall iperf")
        self.tgs[0]['tgsess'].execute('killall iperf')
        self.spsessions[2].execute('active-flows reset-all')
        self.spsessions[2].execute(('system dnat-rules add "0.0.0.0/0,%s,%d,%s,%s,%d,false,port forwarding service"') % (dip, self.port, prot, self.tb_para['TG2_DPIP'], self.port))
        self.spsessions[2].execute('show system dnat-rules')
        self.sendTraffic(prot)
        self.verifyNoFlows(ports=[str(self.port)], ips=[self.tb_para['WANEM1_ETH2_PUBLICIP'], self.tb_para['TG2_DPIP']], prot=prot, tunnel=self.pt_tunnel)

    def verifyIncludeSrcDestIPNoTraffic(self, sip, dip, prot):
        self.wanemsession.execute("killall iperf")
        self.tgs[0]['tgsess'].execute('killall iperf')
        self.spsessions[2].execute('active-flows reset-all')
        self.spsessions[2].execute('system dnat-rules add "%s,%s,%d,%s,%s,%d,false,port forwarding service"' % (sip, dip, self.port, prot, self.tb_para['TG2_DPIP'], self.port))
        self.spsessions[2].execute('show system dnat-rules')
        self.sendTraffic(prot)
        self.verifyFlows(ports=[str(self.port)], ips=[self.tb_para['WANEM1_ETH2_PUBLICIP'], self.tb_para['TG2_DPIP']], prot=prot, tunnel=self.pt_tunnel)

    def verifyWrongPortNoTraffic(self, port):
        self.wanemsession.execute("killall iperf")
        self.tgs[0]['tgsess'].execute('killall iperf')
        self.spsessions[2].execute('active-flows reset-all')
        self.spsessions[2].execute(('system dnat-rules add "0.0.0.0/0,0.0.0.0/0,%d,%s,%s,%d,false,port forwarding service"') % (port, self.prot, self.tb_para['TG2_DPIP'], port))
        self.spsessions[2].execute('show system dnat-rules')
        self.sendTraffic(self.prot)
        self.verifyNoFlows(ports=[str(self.port)], ips=[self.tb_para['WANEM1_ETH2_PUBLICIP'], self.tb_para['TG2_DPIP']], prot=self.prot, tunnel=self.pt_tunnel)

    def sendTraffic(self, prot):
        if prot == "udp":
            self.tgs[0]['tgsess'].execute('nohup iperf -s -u -p %d &' % self.port)
            time.sleep(2)
            self.wanemsession.execute('nohup iperf -c %s -u -p %d -t 10 &' % (self.tb_para['SP2_WAN0_PUBLICIP'], self.port))
            time.sleep(10)
            self.wanemsession.execute('nohup iperf -c %s -u -p %d -t 120 &' % (self.tb_para['SP2_WAN0_PUBLICIP'], self.port))
        elif prot == "tcp":
            self.tgs[0]['tgsess'].execute('nohup iperf -s -p %d &' % self.port)
            time.sleep(2)
            self.wanemsession.execute('nohup iperf -c %s -p %d -t 120 &' % (self.tb_para['SP2_WAN0_PUBLICIP'], self.port))

    def verifyFlows(self, ports=None, ips=[], prot="icmp", tunnel=None):
        for i in range(20):
            self.flows = self.fCli.getFlows(self.spsessions[2], ports=ports)['Flows']
            self.step.genInfo("---------Loop %s: %s." % (i + 1, self.flows))
            if len(self.flows) == 0:
                pass
            else:
                for flow in self.flows:
                    if sorted([flow['ip1'], flow['ip2']]) == sorted(ips) and prot == flow['protocol'] and tunnel == \
                            flow['tunnel']:
                        return True
            time.sleep(10)
        return False

    def verifyNoFlows(self, ports=None, ips=[], prot="icmp", tunnel=None):
        found = False
        for i in range(20):
            found = False
            self.flows = self.fCli.getFlows(self.spsessions[2], ports=ports)['Flows']
            self.step.genInfo("---------Loop %s: %s." % (i + 1, self.flows))
            if len(self.flows) == 0:
                return True
            else:
                for flow in self.flows:
                    if sorted([flow['ip1'], flow['ip2']]) == sorted(ips) and prot == flow['protocol'] and tunnel == \
                            flow['tunnel']:
                        found = True
                        break
                if found:
                    pass
                else:
                    return True
            time.sleep(10)
        return False

    def getFlowDetailRestByIPs(self, col=17, val='2401', ips=[], other_app='yes'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if str(x[col]) == val and (str(x[9]) in ips or str(x[16]) in ips)]
        details = {}
        for flow in flows:
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), other_app)
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def verifyPTFlow(self):
        loop_times = 0
        self.step.genInfo("Check if via passthrough tunnel and NATed")
        for loop_times in range(6):
            details = self.getFlowDetailRest(val=str(self.port), other_app='yes')
            if len(details) > 0:
                if self.beyond8200:
                    if "NAT" in details and "WAN DNAT" in details['NAT'] and 'NAT type' in details['NAT']['WAN DNAT']:
                        if details['NAT']['WAN DNAT']['NAT type'] == "dest-nat" and details['NAT']['WAN DNAT']['NAT IP'] == self.tb_para["SP2_APPIP"]\
                                and details['NAT']['WAN DNAT']['NAT Port'] == str(self.port):
                            found = True
                            break
                    else:
                        time.sleep(2)
                else:
                    if 'NAT' in list(details.keys()):
                        assert_equal(details['NAT']['NAT']['NAT type'], "dest-nat")
                        assert_equal(details['NAT']['NAT']['NAT Port'], str(self.port))
                        assert_equal(details['NAT']['NAT']['NAT flow state'], "Forward NAT")
                        if 'Original IP' in list(details['NAT']['NAT'].keys()):
                            assert_true(details['NAT']['NAT']['Original IP'] == self.tb_para["SP2_APPIP"])
                        if 'NAT IP' in list(details['NAT']['NAT'].keys()):
                            assert_true(details['NAT']['NAT']['NAT IP'] == self.tb_para["SP2_APPIP"])
                    elif 'NAT Info' in list(details.keys()):
                        assert_equal(details['NAT Info']['NAT']['NAT type'], "dest-nat")
                        assert_equal(details['NAT Info']['NAT']['NAT Port'], str(self.port))
                        assert_equal(details['NAT Info']['NAT']['NAT flow state'], "Forward NAT")
                        if 'Original IP' in list(details['NAT Info']['NAT'].keys()):
                            assert_true(details['NAT Info']['NAT']['Original IP'] == self.tb_para["SP2_APPIP"])
                        if 'NAT IP' in list(details['NAT Info']['NAT'].keys()):
                            assert_true(details['NAT Info']['NAT']['NAT IP'] == self.tb_para["SP2_APPIP"])
                    elif 'NAT Info (Passthrough)' in list(details.keys()):
                        assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT type'], "dest-nat")
                        assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT Port'], str(self.port))
                        assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['NAT flow state'], "Forward NAT")
                        assert_equal(details['NAT Info (Passthrough)']['NAT (Passthrough)']['Original IP'], self.tb_para["SP2_APPIP"])
                    break
            else:
                time.sleep(2)
        assert_true(loop_times < 5)

    def configureTG(self):
        self.step.genInfo("Change network on tg")
        if self.sys_mode == 'router-inline':
            dest_mode = 'inline'
        else:
            dest_mode = 'bridge'
        self.tgs[0]['tgsess'].execute("yes | cp -rf /root/network_backup/%s/*eth* /etc/sysconfig/network-scripts/" % dest_mode)
        self.tgs[0]['tgsess'].execute("service network restart")

    def createOverlay(self):
        bonding_policy_map = {"1": "High availability",
                              "2": "High quality",
                              "3": "High throughput",
                              "4": "High efficiency"}
        self.step.genStep("Configure ACL on appliances.")
        self.acl_name = "yotan_acl"
        self.ol_name = "yotan_overlay"
        for spsession in self.spsessions:
            spsession.execute("no access-list %s" % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        self.step.genStep("Add and apply Overlay with %s on GMS." % bonding_policy_map[str(self.bonding_policy)])
        self.step.genStep(
            "Add a new overlay '%s' with traffic access policy(acl) set as '%s' and apply it to appliances." % (
                self.ol_name, self.acl_name))
        wan_labels = self.gmsrest.getWANLabels()

        overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": []},
                        "match": {"acl": self.acl_name},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],
                                     "backup": [], "crossConnect": []},
                        "bondingPolicy": self.bonding_policy,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                           "localBreakout": {"primary": [],
                                                             "backup": [wan_labels[self.drive_data['wan_labels'][0]]]}}}

        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        select_appliances = [x for x in appliances if x['hostName'].endswith('B') or x['hostName'].endswith('A')]
        nepks = [x['nePk'] for x in select_appliances]

        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.verify_tunnel_up()

    def verify_tunnel_up(self):
        self.step.genStep("Verify 2 tunnels are applied by overlay on spa.")
        self.verifyTunnelsUpCount([self.spsessions[0]], max_tun=2, loops=80, interval=20)
        self.step.genStep("Verify 2 tunnels are applied by overlay on spc.")
        self.verifyTunnelsUpCount([self.spsessions[1]], max_tun=2, loops=80, interval=20)



    def tearDown_Case(self):
        pass

    def tearDown(self):
        try:
            self.tearDown_Case()
            self.step.genStep('Restore all settings.')
            for tgs in self.tgs:
                tgs['tgsess'].execute("killall iperf")
            self.wanemsession.execute("killall iperf")
            self.wanemsession.close()
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

