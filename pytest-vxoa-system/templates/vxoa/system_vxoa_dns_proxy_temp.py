from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import re

class SystemVxoaDNSProxyTemp(FlowsHelpers, object):
    """
    Steps of this template:
    1. Enable DNS proxy if needed.
    3. clear dns cache if required
    3. Execute dns lookup command and verify that it works
    4. Verify flow is generated as per dns proxy rules.

    author: srath
    """
    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.gms_rest = GmsRest()
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sps= ApMgmGlobals.getallAppliance()
        self.allspsessions = []
        self.spsession = {}
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess
        self.tunnelspsessions = [self.allspsessions[0], self.allspsessions[2]]
        self.src_sess = None
        self.zone_ids = self.drive_data['zone_ids']
        self.overlays = self.drive_data['overlays']
        self.loopbackint = self.drive_data['loopbacks'][0]
        self.loopbackipmask = self.drive_data['loopbacks'][1]
        self.loopbackip = self.loopbackipmask.split("/")[0]
        self.loopbackmask = self.loopbackipmask.split("/")[1]
        self.loopbackzone = 0
        self.new_lan_labels = self.drive_data['new_lan_labels']
        self.src_nat_ipmask = self.drive_data['sourcenatip'][0]
        self.src_nat_ip = self.src_nat_ipmask.split("/")[0]
        self.nat_enable = True
        self.proto = "udp"
        self.dnsserversA_addr = ",".join(self.drive_data['dnsserversA'])
        self.dnsserversB_addr = ",".join(self.drive_data['dnsserversB'])
        self.dnsserversC_addr = ",".join(self.drive_data['dnsserversC'])
        self.dnsserversA_domain = ",".join(self.drive_data['dnsdomainsA'])
        self.wildcard_domain = ",".join(self.drive_data['wildcarddomainsA'])
        self.wildcard_domainB = ",".join(self.drive_data['wildcarddomainsB'])
        self.flow_count = 1
        self.flow_index = 0
        self.ports = ['53']
        self.wan_fw = {"wan0": "0"}
        self.intf_zone = {'lan0': '0', 'lan1': '0', 'wan0': '0', 'wan1': '0'}
        self.error = "server cant find"
        self.step.genStep("Testcase specific initialization started")
        self.sp = self.sps[2]
        self.init() # Testcase specific init will override this
        self.step.genStep("Testcase specific initialization done")
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        if self.src_sess == None:
            self.src_sess = self.tgs[0]['tgsess']
            self.src_ip = self.tgs[0]['datapath_ip']
        self.dst_ip_localdns = self.drive_data['dnsserversA'][0]
        self.dst_ip_globaldns = self.drive_data['dnsserversB'][0]
        self.domain_localdns = self.drive_data['dnsdomainsA'][0]
        self.resetFlows()
        self.step.genStep("Completed Initial setup")

    def verifyFlowsCount(self, expected, loops=10, interval=10, ports=None, protocol=None, sp=None, src_ip=None, dst_ip=None):
        """
        Verify count for flow with specified src/dst ips and port is as expected.
        """
        if src_ip is None:
            src_ip = self.src_ip
        if dst_ip is None:
            dst_ip = self.dst_ip
        if sp is None:
            sp = self.sp
        if ports is None:
            ports = self.ports

        self.step.genInfo("Verify %s flows are generated(src: %s, dst:%s, ports: %s)." % (expected, src_ip, dst_ip, ports))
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
            if expected is None:
                return True
            elif expected == 0:
                assert_equal(len(self.flows), expected, "Found %s flows. Expected %s flows." % (str(len(self.flows)), str(expected)))
                return True
            if len(self.flows) >= expected:
                return True
            else:
                self.step.genInfo("Found %s flows. Expected %s flows." % (str(len(self.flows)), str(expected)))
            logging.info("---------Loop %s: %s." % (i + 1, self.flows))
            time.sleep(interval)
        return False

    def getFlowDetailRest(self, port, index=0, src_ip=None, dst_ip=None, sp=None):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        """
        if src_ip is None:
            src_ip = self.src_ip
        if dst_ip is None:
            dst_ip = self.dst_ip
        if sp is None:
            sp = self.sp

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

    def verifyFlowDetail(self, src_ip=None, dst_ip=None, sp=None, ports=['53'], proxy_processed=True):
        """
        Verify flow detail for DNS proxy
        """
        if src_ip is None:
            src_ip = self.src_ip
        if dst_ip is None:
            dst_ip = self.dst_ip
        if sp is None:
            sp = self.sp
        if not ports:
            ports = self.ports

        for i, port in enumerate(ports):
            assert_true(self.verifyFlowsCount(self.flow_count, ports=[port], src_ip=src_ip, dst_ip=dst_ip, sp=sp))
            if proxy_processed:
                act_details = self.getFlowDetailRest(port, self.flow_index, src_ip=src_ip, dst_ip=dst_ip, sp=sp)['General']
                self.step.genInfo("DNS Proxy Processed, actual: %s, expected: %s." % (
                    act_details['Stats']['DNS Proxy Processed'], "Yes"))
                assert_equal(act_details['Stats']['DNS Proxy Processed'], "Yes")

    def resetFlows(self, sps=[]):
        """
        Reset all flows
        """
        if not sps:
            sps = self.sps
        self.step.genStep("Reset flows.")
        for sp in sps:
            self.spsession[sp['name']].execute("active-flows reset-all")
        time.sleep(3)

    def tearDown(self):
        try:
            self.step.genStep("Restore settings as part of Tear down process.")
            self.disablednsproxy(sps=[self.sp])
            if self.src_sess != None:
                self.resetFlows()
                self.src_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def addloopback(self, sps=None, interface=None, ip=None, mask=None, label="", zone=None):
        if interface is None:
            interface = self.loopbackint
        if ip is None:
            ip = self.loopbackip
        if mask is None:
            mask = self.loopbackmask
        if sps is None:
            sps = self.sps
        if zone is None:
            zone = self.loopbackzone

        loopback_data = {interface: {"admin": 'true', "ipaddr": ip, "nmask": mask, "label": label, "zone": zone}}
        list(map(lambda x: appliancePostBySp(RestURL.LOOPBACK, loopback_data, x), sps))

    def checkalarm(self, sp=None, name=None, severity=None, expected_alarm=1):
        self.step.genStep("Check Alarm")
        if sp is None:
            sp = self.sp
        if severity is None:
            severity = "WARNING"
        if name is None:
            name = "DNS proxy down"
        appliance_id = self.gms_rest.getAppliancesNepk(self.sp['name'])
        alarms_detail = self.gms_rest.getApplianceAlarmById(appliance_id)
        alarm_count = 0
        for alarm in alarms_detail:
            self.step.genInfo(str(alarm))
            if (alarm['name'] == name) and (alarm['severity'] == severity):
                alarm_count += 1
        assert_equal(alarm_count, expected_alarm, "Expected number of alarms not found")


    def setdnsproxy(self, sps=[], enable="true", loopback=None, serverA_caching='off', serverB_caching='off', serverA_addr=None, serverB_addr=None, serverA_domains=None, wildcard_domain=False):
        if not sps:
            sps = self.sps
        if serverA_addr is None:
            serverA_addr = self.dnsserversA_addr
        if serverB_addr is None:
            serverB_addr = self.dnsserversB_addr
        if wildcard_domain:
            serverA_domains = self.wildcard_domain
        elif serverA_domains is None:
            serverA_domains = self.dnsserversA_domain
        if loopback is None:
            loopback = self.loopbackint

        dnsproxy_data = {
            "0": {
                "enable": enable,
                "interface": loopback,
                "active": "map1",
                "profile": {
                    "profile_A": {
                        "servers": serverA_addr,
                        "caching": serverA_caching
                    },
                    "profile_B": {
                        "servers": serverB_addr,
                        "caching": serverB_caching
                    }
                },
                "domaingroup": {
                    "group_A": {
                        "domains": serverA_domains
                    }
                },
                "map": {
                    "map1": {
                        "prio": {
                            "10": {
                                "match": "domain_group:group_A",
                                "set": "profile_name:profile_A",
                                "comment": "",
                                "gms_marked": "false"
                            },
                            "65535": {
                                "match": "any",
                                "set": "profile_name:profile_B",
                                "comment": "",
                                "gms_marked": "false"
                            }
                        }
                    }
                }
            }
        }
        list(map(lambda x: appliancePostBySp(RestURL.DNS_PROXY, dnsproxy_data, x), sps))

    def disablednsproxy(self, sps=[], enable="false"):
        if not sps:
            sps = self.sps
        self.step.genInfo("Disable DNS proxy")
        dnsproxy_data = {
            "config": {
                "enable": enable
            }
        }
        list(map(lambda x: appliancePostBySp(RestURL.DNS_PROXY, dnsproxy_data, x), sps))

    def cleardnscache(self, sps=[]):
        """
        Clear dns cache on appliances
        """
        if not sps:
            sps = self.sps
        for sp in sps:
            self.step.genStep("Clear dns cache")
            cmd = "dns-proxy cache flush"
            self.spsession[sp['name']].execute(cmd)

    def killdnsproxyprocess(self, sps=[]):
        """
        Kill dns process on appliances
        """
        if not sps:
            sps = self.sps
        for sp in sps:
            self.step.genStep("Kill dns proxy process")
            cmd = "ps -ef | grep dns"
            applianceCliToShell(self.spsession[sp['name']])
            output = self.spsession[sp['name']].execute(cmd)
            assert_true('pdnsd.conf' in output, "DNS proxy not running")
            pid_match = re.search(r'(\d+).*(pdnsd)', output)
            assert_not_equal(pid_match, None, "No process id found for dns proxy")
            pid = pid_match.groups()[0]
            cmd2 = "kill -9 " + pid
            self.spsession[sp['name']].execute(cmd2)
            applianceShellToCli(self.spsession[sp['name']])
            return pid

    def checkdnsproxyprocess(self, sps=[]):
        """
        Check dns proxy process running on appliances
        """
        if not sps:
            sps = self.sps
        for sp in sps:
            self.step.genStep("Check dns proxy process")
            cmd = "ps -ef | grep dns"
            applianceCliToShell(self.spsession[sp['name']])
            output = self.spsession[sp['name']].execute(cmd)
            assert_true('pdnsd.conf' in output, "DNS proxy not running")
            pid_match = re.search(r'(\d+).*(pdnsd)', output)
            assert_not_equal(pid_match, None, "No process id found for dns proxy")
            applianceShellToCli(self.spsession[sp['name']])
            pid = pid_match.groups()[0]
            return pid


    def senddnsTraffic(self, tg_sess=None, domain=None, ip=None, reverse_lookup=False, ipv6=False):
        """
        Execute 'nslookup' command on source TG
        """
        if tg_sess is None:
            tg_sess = self.src_sess
        if not ipv6:
            if reverse_lookup:
                assert_false(ip is None, "ip is required for reverse lookup")
                cmd = "nslookup " + ip
            else:
                assert_false(domain is None, "domain is required for lookup")
                cmd = "nslookup -type=A " + domain

        self.step.genStep("Execute nslookup for Domain %s" % domain)
        result = tg_sess.execute(cmd)
        self.step.genInfo(result)
        return result

    def setWanFirewall(self, wan_fw=None, sps=[]):
        if not sps:
            sps = self.sps
        if wan_fw is None:
            wan_fw = self.wan_fw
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

    def setInterfaceZone(self, intf_zone=None, restore=False, sps=[]):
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
                if intf_zone is None:
                    intf_zone = self.intf_zone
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
                    rtr_name = re.findall(r'rtr\d', [x for x in running_config if rtr_ip in x][0])[0]
                    cmd = re.findall(r'.*ip [.\d]+ ',
                                     [x for x in running_config if rtr_name in x and 'ip' in x and rtr_ip in x][0])[
                              0] + "zone " + zone
                    self.spsession[sp['name']].execute(cmd)

    def setNAT(self, sps=[], enable="true", intf="lan0", proto=None, src_subnet=None, dst_subnet="any", dstport=None, direction="Outbound", trans_src=None, trans_dst="", trans_port=""):
        if not sps:
            sps = self.sps
        if proto is None:
            proto = self.proto
        if src_subnet is None:
            src_subnet = self.src_ip + "/32"
        if dstport is None:
            dstport = self.ports[0]
        if trans_src is None:
            trans_src = self.src_nat_ipmask

        nat_data = {
          "map1": {
            "prio": {
              "10": {
                "match": {
                  "intf": intf,
                  "proto": proto,
                  "src_subnet": src_subnet,
                  "dst_subnet": dst_subnet,
                  "dst_port": dstport
                },
                "dir": direction,
                "enable": enable,
                "comment": "",
                "gms_marked": 'false',
                "set": {
                  "trans_src": trans_src,
                  "trans_dst": trans_dst,
                  "trans_dport": trans_port
                }
              }
            }
          }
        }
        list(map(lambda x: appliancePostBySp(RestURL.BRANCH_NAT_RULES, nat_data, x), sps))

    def deleteNAT(self, sps=[], mapname="map1"):
        tail_url = RestURL.MANAGE_NAT_MAPS + "/" + mapname
        list(map(lambda x: applianceRestDeleteBySp(tail_url, x), sps))

    def systemVxoaDnsProxy(self, sp=None, tgsession=None, enablednsproxy=True, clear_dns_cache=False, serverA_caching="off", serverB_caching="off", wildcard_domain=False, dns_ip=None, domain=None, check_loopback_flow=True, reverse_lookup=False, reverse_lookup_ip=None, set_wan_firewall=False, set_firewallzone=False, addloopback=False, resolution_expected=True, set_nat=False, expected_nat_flow=False, rebootapp=False):
        if sp is None:
            sp = self.sp
        if tgsession is None:
            tgsession = self.src_sess
        if dns_ip is None:
            dns_ip = self.dst_ip_localdns
        if domain is None:
            domain = self.domain_localdns
        proxypid = None
        # Test steps starts here
        if addloopback:
            self.addloopback(sps=[sp])
        if set_wan_firewall:
            self.setWanFirewall(sps=[sp])
        if set_firewallzone:
            self.setInterfaceZone(sps=[sp])
        if set_nat:
            self.setNAT(sps=[sp])
        if enablednsproxy:
            self.step.genStep("Configure DNS proxy settings")
            self.setdnsproxy(sps=[sp], serverA_caching=serverA_caching, serverB_caching=serverB_caching, wildcard_domain=wildcard_domain)
            self.step.genStep("Check DNS proxy is running")
            time.sleep(30) # sometime it takes time for dns process to start
            proxypid = self.checkdnsproxyprocess(sps=[sp])
        if clear_dns_cache:
            self.cleardnscache(sps=[sp])
        time.sleep(10) #Waiting for 10 sec before sending traffic
        response = self.senddnsTraffic(tg_sess=tgsession, domain=domain, ip=reverse_lookup_ip, reverse_lookup=reverse_lookup)
        if resolution_expected:
            assert_true("Non-authoritative answer" in response, "Expected DNS server not resolved")
            match_result = re.search("Name:\\s" + domain, response)
            assert_true(match_result is not None, "expected domain name not found as name server")
            assert_false(self.error in response, "Domain is not resolved")
        else:
            assert_true(self.error in response, "Domain is resolved which is not expected")
        self.step.genStep("Verify source to loopback flow")
        time.sleep(10) # waiting for flows to be observed in orch
        if expected_nat_flow:
            self.verifyFlowDetail(src_ip=self.src_nat_ip, dst_ip=self.loopbackip, sp=sp, ports=self.ports, proxy_processed=False)
        else:
            self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.loopbackip, sp=sp, ports=self.ports)
        self.step.genStep("Verify loopback to DNS server flow")
        if not check_loopback_flow:
            self.flow_count = 0 # changing expected flow count to 0
        self.verifyFlowDetail(src_ip=self.loopbackip, dst_ip=dns_ip, sp=sp, ports=self.ports, proxy_processed=False)
        self.flow_count = 1 # Resetting expected flow count to 1
        self.resetFlows()
        if rebootapp:
            reboot_data = {"reboot_type": "Normal", "save_db": 'true', "clear_nm": 'false', "next_partition": '',
                           "delay": 0, "applyBeforeReboot": {"hostname": ""}}
            self.step.genStep("Reboot appliance")
            appliancePostBySp(RestURL.REBOOT, reboot_data, sp)
            time.sleep(300) # waiting for the appliance to come back after a reboot
            self.allspsessions = []
            for sp in self.sps:
                app_sess = ApplianceSession(sp)
                self.allspsessions.append(app_sess)
                self.spsession[sp['name']] = app_sess
        return proxypid








