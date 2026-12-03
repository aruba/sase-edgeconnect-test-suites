import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import re

class SystemVxoaVrfDNSProxyTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    Steps of this template:
    1. Enable DNS proxy with vrf if needed.
    3. clear dns cache if required
    3. Execute dns lookup command and verify that it works

    author: srath
    """
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[2]
        #self.allspsessions = []
        self.loopbackint0 = self.drive_data['loopbacks'][0]
        self.loopbackipmask0 = self.drive_data['loopbacks'][1]
        self.loopbackip0 = self.loopbackipmask0.split("/")[0]
        self.loopbackmask0 = int(self.loopbackipmask0.split("/")[1])
        self.loopbackzone0 = self.drive_data['loopbacks'][2]
        self.loopbackvrf0 = self.drive_data['loopbacks'][3]
        self.loopbackint1 = self.drive_data['loopback1'][0]
        self.loopbackipmask1 = self.drive_data['loopback1'][1]
        self.loopbackip1 = self.loopbackipmask1.split("/")[0]
        self.loopbackmask1 = int(self.loopbackipmask1.split("/")[1])
        self.loopbackzone1 = self.drive_data['loopback1'][2]
        self.loopbackvrf1 = self.drive_data['loopback1'][3]
        self.loopbackint2 = self.drive_data['loopback2'][0]
        self.loopbackipmask2 = self.drive_data['loopback2'][1]
        self.loopbackip2 = self.loopbackipmask2.split("/")[0]
        self.loopbackmask2 = int(self.loopbackipmask2.split("/")[1])
        self.loopbackzone2 = self.drive_data['loopback2'][2]
        self.loopbackvrf2 = self.drive_data['loopback2'][3]
        self.loopbackint3 = self.drive_data['loopback3'][0]
        self.loopbackipmask3 = self.drive_data['loopback3'][1]
        self.loopbackip3 = self.loopbackipmask3.split("/")[0]
        self.loopbackmask3 = int(self.loopbackipmask3.split("/")[1])
        self.loopbackzone3 = self.drive_data['loopback3'][2]
        self.loopbackvrf3 = self.drive_data['loopback3'][3]
        self.dnsservervrf = self.drive_data['dnsservervrf']
        self.dnsserversA_addr = ",".join(self.drive_data['dnsserversA'])
        self.dnsserversA_addr1 = self.drive_data['dnsserversA'][0]
        self.dnsserversA_addr2 = self.drive_data['dnsserversA'][1]
        self.dnsserversB_addr = ",".join(self.drive_data['dnsserversB'])
        self.dnsserversB_addr1 = self.drive_data['dnsserversB'][0]
        self.dnsserversB_addr2 = self.drive_data['dnsserversB'][1]
        self.dnsserversA_domain = ",".join(self.drive_data['dnsdomainsA'])
        self.dnsserversA_domain1 = self.drive_data['dnsdomainsA'][0]
        self.dnsserversA_domain2 = self.drive_data['dnsdomainsA'][1]
        self.wildcard_domains = ",".join(self.drive_data['wildcarddomainsA'])
        self.wildcard_domain1 = self.drive_data['wildcarddomainsA'][0]
        self.apply_vrf_interface = self.drive_data["apply_vrf_interface"]
        self.BIO1 = self.drive_data["BIO"][0]
        self.dns_proxy_zones = self.drive_data["dns_proxy_zones"]
        self.HA_appliances = self.drive_data["HA_appliances"]
        self.flow_count = 1
        self.flow_index = 0
        self.ports = ['53']
        self.wan_fw = {"wan0": "0"}
        self.intf_zone = {'lan0': '0', 'lan1': '0', 'wan0': '0', 'wan1': '0'}
        self.error = "server can't find"
        self.step.genStep("Testcase specific initialization started")
        self.traffic_src = self.drive_data['traffic_src']
        self.src_ip = self.drive_data['flow_src_ip']
        self.dst_ip = self.drive_data['flow_dst_ip']
        self.init() # Testcase specific init will override this
        self.step.genStep("Testcase specific initialization done")
        self.dst_ip_localdns = self.drive_data['dnsserversA']
        self.dst_ip_globaldns = self.drive_data['dnsserversB']
        self.localdns = self.drive_data['dnsdomainsA']
        self.resetFlows()
        self.step.genStep("Completed Initial setup")

    def checkalarm(self, sp=None, name=None, severity=None, expected_alarm=1):
        self.step.genStep("Check Alarm")
        if sp is None:
            sp = self.sp
        if severity is None:
            severity = "WARNING"
        if name is None:
            name = "DNS proxy down"
        appliance_id = self.gmsrest.getAppliancesNepk(self.sp['name'])
        alarms_detail = self.gmsrest.getApplianceAlarmById(appliance_id)
        alarm_count = 0
        for alarm in alarms_detail:
            self.step.genInfo(str(alarm))
            if (alarm['name'] == name) and (alarm['severity'] == severity):
                alarm_count += 1
        assert_equal(alarm_count, expected_alarm, "Expected number of alarms not found")

    def setdnsproxy(self, sp=None, vrf=None, enable=True, loopback=None, serverA_caching='off', serverB_caching='off', serverA_addr=None, serverB_addr=None, serverA_domains=None, append=False):
        self.step.genStep("Configuring DNS proxy for vrf %s" % vrf)
        if not sp:
            sp = self.sps[0]
        if vrf is None:
            vrf = self.dnsservervrf[0]
        if serverA_addr is None:
            serverA_addr = self.dnsserversA_addr
        if serverB_addr is None:
            serverB_addr = self.dnsserversB_addr
        if serverA_domains is None:
            serverA_domains = self.dnsserversA_domain
        if loopback is None:
            loopback = self.loopbackint

        seg_id = self.get_segment_id(segment=vrf)
        new_dnsproxy_data = {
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
        if append:
            dnsproxy_data = applianceGetBySp(RestURL.DNS_PROXY, sp)
        else:
            dnsproxy_data = {}
        dnsproxy_data[seg_id] = new_dnsproxy_data
        self.step.genInfo(str(dnsproxy_data))
        appliancePostBySp(RestURL.DNS_PROXY, dnsproxy_data, sp)

    def deletednsproxy(self, sp=None, vrf=None):
        self.step.genStep("Deleting DNS proxy for vrf %s" % vrf)
        if sp is None:
            sp = self.sps[0]
        if vrf is None:
            vrf = self.dnsservervrf[0]
        seg_id = self.get_segment_id(segment=vrf)
        tail_url = RestURL.DNS_PROXY + "/" + str(seg_id)
        applianceRestDeleteBySp(tail_url, sp)

    def enablednsproxy(self, sps=[]):
        if not sps:
            sps = self.sps
        self.step.genStep("Enabling DNS proxy")
        for sp in sps:
            cmd = "dns-proxy enable"
            self.spsession[sp['name']].execute(cmd)

    def disablednsproxy(self, sps=[]):
        if not sps:
            sps = self.sps
        self.step.genStep("Disabling DNS proxy")
        for sp in sps:
            cmd = "dns-proxy disable"
            self.spsession[sp['name']].execute(cmd)

    def cleardnscache(self, sps=[]):
        """
        Clear dns cache on appliances
        """
        if not sps:
            sps = self.sps
        for sp in sps:
            self.step.genStep("Clearing dns-proxy cache")
            cmd = "dns-proxy cache flush"
            self.spsession[sp['name']].execute(cmd)

    def killdnsproxyprocess(self, sp=None, process_id=None):
        """
        Kill dns process on appliances
        """
        if sp is None:
            sp = self.sps[0]
        self.step.genStep("Killing dns proxy process")
        cmd = "ps -ef | grep dns"
        applianceCliToShell(self.spsession[sp['name']])
        output = self.spsession[sp['name']].execute(cmd)
        assert_true('pdnsd.conf' in output, "DNS proxy not running")
        pids = re.findall(r'(\d+).*(?:pdnsd)', output)
        for pid in pids:
            if process_id is None or str(process_id) == pid:
                cmd2 = "kill -9 " + str(pid)
                self.spsession[sp['name']].execute(cmd2)
        applianceShellToCli(self.spsession[sp['name']])
        self.step.genInfo("Killed required dns proxy processes")

    def getdnsproxyprocess(self, sp=None, vrf=None):
        """
        Check dns proxy process running on appliances
        """
        if sp is None:
            sp = self.sps[0]
        cmd = "ps -ef | grep dns"
        applianceCliToShell(self.spsession[sp['name']])
        output = self.spsession[sp['name']].execute(cmd)
        applianceShellToCli(self.spsession[sp['name']])
        assert_true('pdnsd.conf' in output, "DNS proxy not running")
        if vrf is None:
            self.step.genStep("Fetching all dns proxy process ids")
            pids = re.findall(r'(\d+).*(?:pdnsd)', output)
            return pids
        else:
            self.step.genStep("Fetching dns proxy process id for vrf %s" % vrf)
            seg_id = self.get_segment_id(segment=vrf)
            pid_conf_file_tuples = re.findall(r'(\d+).*(/var/opt/tms/dnsproxy/\d+/pdnsd.conf)', output)
            for data in pid_conf_file_tuples:
                pid = data[0]
                conf_file = data[1]
                required_conf_file = "/var/opt/tms/dnsproxy/%s/pdnsd.conf" % str(seg_id)
                if conf_file == required_conf_file:
                    return str(pid)
            return "no process"

    def senddnsTraffic(self, tg=None, domain=None, ip=None, reverse_lookup=False, ipv6=False, name_server=(lab_credentials.get('ip_0385'))):
        """
        Execute 'nslookup' command on source TG
        """
        tgs_name=[tg]
        tgs = createSpecificTgInfos(tgs_name, 'full')
        tg_sess = tgs[0]['tgsess']
        if not ipv6:
            if reverse_lookup:
                assert_false(ip is None, "ip is required for reverse lookup")
                self.step.genInfo("Executing nslookup for IP %s" % ip)
                cmd = "nslookup " + ip
            else:
                assert_false(domain is None, "domain is required for lookup")
                self.step.genInfo("Executing nslookup for Domain %s" % domain)
                if name_server is None:
                    cmd = "nslookup -type=A " + domain
                else:
                    cmd = "nslookup -type=A " + domain + " " + name_server
        result = tg_sess.execute(cmd)
        return result

    def verify_dns_traffic(self, tg=None, domain=None, ip=None, reverse_lookup=False, ipv6=False, expected_ip=None, expected_domain=None):
        """
        Execute 'nslookup' command on source TG and verify DNS resolution
        """
        self.step.genStep("Verifying DNS resolution")
        result = self.senddnsTraffic(tg=tg, domain=domain, ip=ip, reverse_lookup=reverse_lookup, ipv6=ipv6)
        if not reverse_lookup:
            assert "Non-authoritative answer:" in result, "No DNS resolution from Non-authoritative server"
            result_domain = re.findall(r'Name:\s+(.*)', result)[0].rstrip()
            assert domain == result_domain, "Resolved to a different domain"
            if expected_ip is not None:
                result_ip = re.findall(r'Address:\s+(.*)', result)[1]
                self.step.genInfo(str(result_ip))
                assert expected_ip == result_ip, "Resolved IP is not expected"

        self.step.genInfo("DNS resolution verified")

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
            self.resetFlows()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
