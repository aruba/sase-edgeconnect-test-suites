from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import re

class SystemVxoaVrfSrcBasedDNSCacheTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    Steps of this template:
    1. Clear dns cache if required
    2. Execute dns lookup command and verify cache entries per vrf
    3. Execute HTTP request and verify cache entries per vrf

    author: mchavda
    """
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_src2 = self.drive_data['traffic_src'][1]
        self.traffic_src3 = self.drive_data['traffic_src'][2]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.traffic_dst2 = self.drive_data['traffic_dst'][1]
        self.traffic_dst3 = self.drive_data['traffic_dst'][2]
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        self.dnat_dest_ip1 = self.drive_data["dnat_dest_ip"][0]
        self.dnat_dest_ip2 = self.drive_data["dnat_dest_ip"][1]
        self.BIO1 = self.drive_data["BIO"][0]
        self.ports = self.drive_data['ports']
        self.dnat_rule_id = self.drive_data['dnat_rule_id']
        self.snat_ip = self.drive_data['snat_ip']
        self.apply_vrf_interface1 = self.drive_data["apply_vrf_interface"][0]
        self.apply_vrf_interface2 = self.drive_data["apply_vrf_interface"][1]
        self.tgs_name = [self.traffic_src1, self.traffic_src2, self.traffic_src3, self.traffic_dst1, self.traffic_dst2, self.traffic_dst3]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        self.src_ip1 = self.tgs[0]['datapath_ip']
        self.src_sess2 = self.tgs[1]['tgsess']
        self.all_src_sess.append(self.src_sess2)
        self.src_ip2 = self.tgs[1]['datapath_ip']
        self.src_sess3 = self.tgs[2]['tgsess']
        self.all_src_sess.append(self.src_sess3)
        self.src_ip3 = self.tgs[2]['datapath_ip']
        self.dst_sess1 = self.tgs[3]['tgsess']
        self.all_dst_sess.append(self.dst_sess1)
        self.dst_ip1 = self.tgs[3]['datapath_ip']
        self.dst_sess2 = self.tgs[4]['tgsess']
        self.all_dst_sess.append(self.dst_sess2)
        self.dst_ip2 = self.tgs[4]['datapath_ip']
        self.dst_sess3 = self.tgs[5]['tgsess']
        self.all_dst_sess.append(self.dst_sess3)
        self.dst_ip3 = self.tgs[5]['datapath_ip']
        self.src_ip = self.drive_data['flow_src_ip']
        self.dst_ip = self.drive_data['flow_dst_ip']
        self.dst_ip_localdns = self.drive_data['dnsserversA']
        self.dst_ip_globaldns = self.drive_data['dnsserversB']
        # self.localdns = self.drive_data['dnsdomainsA']
        self.cache_domain1 = self.drive_data['cachedomains'][0]
        self.cache_domain2 = self.drive_data['cachedomains'][1]

        self.wanems = unittest_globals.UnitTestGlobals.getTestbed().WEs()
        self.wanem_sess = session.Wan_Emulator(self.wanems[0], ssh_private_key=None)
        op = self.wanem_sess.execute("nslookup %s" % self.cache_domain1)
        domain_ip_list = re.findall("Address:\s+(\d+\.\d+\.\d+\.\d+)", op)
        self.domain1_ip = domain_ip_list[-1]

        # #self.domain1_ip = self.drive_data['domain_ips'][0]
        # op = self.tgs[0]['tgsess'].execute("nslookup %s" % self.cache_domain1)
        # domain_ip_list = re.findall("Address:\s+(\d+\.\d+\.\d+\.\d+)",op)
        # ####op = self.allspsessions[0].execute("ping %s -c 4" % self.cache_domain1)
        # ####domain_ip_list = re.findall("PING (\d+\.\d+\.\d+\.\d+)", op)
        # self.domain1_ip = domain_ip_list[-1]

        self.tunnel_name = self.drive_data['tunnel_name']
        self.vrf_blue = self.all_segments[0]
        self.vrf_red = self.all_segments[1]
        self.vrf_green = self.all_segments[2]
        self.snoop1 = self.drive_data["snoop"][0]
        self.snoop2 = self.drive_data["snoop"][1]
        self.snoop3 = self.drive_data["snoop"][2]
        self.snoop4 = self.drive_data["snoop"][4]
        self.appname1 = self.drive_data['application_names'][0]
        self.appname2 = self.drive_data['application_names'][1]
        self.beyond910 = compareApplianceVersion(self.allspsessions[0], "9.1.0")
        self.beyond920 = compareApplianceVersion(self.allspsessions[0], "9.2.0")
        self.beyond943 = compareApplianceVersion(self.allspsessions[0], "9.4.3")
        self.beyond952 = compareApplianceVersion(self.allspsessions[0], "9.5.2")
        if self.beyond920:
            self.app_snoop = self.snoop2
        elif self.beyond910:
            self.app_snoop = self.snoop3
        else:
            self.app_snoop = self.snoop2

        if self.beyond943 :
            self.app_snoop = self.snoop3

        self.apply_vrf_interface = self.drive_data["apply_vrf_interface"]
        self.init()  # Testcase specific init will override this
        self.step.genInfo("Completed Initial setup")

    def get_all_seg_ids(self):
        self.step.genInfo("Get segment id assigned it to variable")
        self.segments = self.get_segments(detail=True)
        self.segments_ids = {}
        for seg in self.segments:
            self.segments_ids[seg['name']] = seg['id']
        self.default_seg_id = self.segments_ids['Default']
        self.blue_seg_id = self.segments_ids[self.vrf_blue]  # blue
        self.red_seg_id = self.segments_ids[self.vrf_red]  # red
        self.green_seg_id = self.segments_ids[self.vrf_green]  # green

    def verify_dns_cache_entry(self, sp=None, find=True, src_ip=None, src_vrf=None, dest_ip=None, dest_vrf=None, domain=None):
        """
        Verify the DNS catch entry in output of tunbug gn command
        sp: Appliance name
        src_ip: source ip address # <redacted-ip> or 0 if src ip is None
        src_vrf: source vrf # default
        dest_ip: destination ip address # <redacted-ip> or 0 if dest ip is None
        dest_vrf: source vrf # red
        domain: google.com or google.com,yahoo.com
        """
        result = self.spsession[sp['name']].execute("tunbug gn")
        st = ''
        found = False
        if src_ip is None:
            st += "src-ip: 0, "
        else:
            st += "src-ip: {}\s*, ".format(src_ip)
        if src_vrf is None:
            st += "src-vrf: default, "
        else:
            st += "src-vrf: {}, ".format(src_vrf)
        if dest_ip is None:
            st += "dest-ip: 0, "
        else:
            st += "dest-ip: {}\s*, ".format(dest_ip)
        if dest_vrf is None:
            st += "dest-vrf: default, "
        else:
            st += "dest-vrf: {}, ".format(dest_vrf)
        if domain:
            dms = [","+i+":[a-zA-Z]{2}" for i in domain.split(',')]
            st += "Domains:\s%s" % (''.join(dms))
        count = 0
        for line in result.split('\n'):
            r1 = re.findall(st, line)
            if r1:
                found = True
                count += 1
                self.step.genInfo("DNS cache entry: %s found" % st)
        self.step.genInfo("DNS cache match count: {}".format(count))
        if found and count <= 1:
            assert_true(found, "DNS cache entry not found")
        else:
            assert_false(found, "DNS cache entry found")

    def verify_HTTPS_Traffic(self, tg=None, domain=None, https=False, public_domain=False):
        """
        Execute 'curl' command on source TG
        """
        self.step.genInfo("Executing curl for Domain %s" % domain)
        if https:
            cmd = "curl -I -k https://" + domain
        else:
            cmd = "curl -I http://" + domain
        result = tg.execute(cmd)
        expected_pattern = "HTTP/.*\s+200"
        expected_pattern2 = "301 Moved Permanently"
        if expected_pattern2 in result:
            expected_pattern = "HTTP/.*\s+301 Moved Permanently"
        match = re.search(expected_pattern,result)
        self.step.genInfo(str(result))
        assert_true(match,"Expected page not retrieved")
        return result

    def senddnsTraffic(self, tg=None, domain=None, ip=None, reverse_lookup=False, ipv6=False, name_server=None):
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

    def verify_dns_resolution(self, tg=None, domain=None, ip=None, reverse_lookup=False, ipv6=False, expected_ip=None, expected_domain=None, name_server=None):
        """
        Execute 'nslookup' command on source TG and verify DNS resolution
        """
        self.step.genStep("Verifying DNS resolution")
        result = self.senddnsTraffic(tg=tg, domain=domain, ip=ip, reverse_lookup=reverse_lookup, ipv6=ipv6, name_server=name_server)
        self.step.genInfo(str(result))
        if not reverse_lookup:
            result_domain = re.findall(r'Name:\s+(.*)', result)[0].rstrip()
            assert domain == result_domain, "Resolved to a different domain"
            if expected_ip is not None:
                result_ip = re.findall(r'Address:\s+(.*)', result)
                self.step.genInfo(str(result_ip))
                match_ip = [ip.strip() for ip in result_ip if ip.strip() == expected_ip]
                assert expected_ip in match_ip, "Resolved IP is not expected"

        self.step.genInfo("DNS resolution verified")

    def flush_dns_Cache(self, sp=None):
        if sp is None:
            sp = self.sps[0]
        self.step.genInfo("Flushing dns cache on sp")
        self.spsession[sp['name']].execute("dns cache flush")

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

    def change_tg_intf_ip(self, tg, intf, ip, nexthop):
        self.step.genInfo("Configure tg interface ip")
        tg.execute("ifconfig %s %s/24 up" % (intf, ip))
        tg.execute("ip route add default via %s dev %s" % (nexthop, intf))

    def reset_tg_intf_ip(self, tg, intf):
        self.step.genInfo("Reset tg interface ip")
        tg.execute("ifdown %s" % intf)
        tg.execute("ifup %s" % intf)

    def add_custom_domain_app(self, app_name, domain):
        data = {
            "appType": 3,
            "domain": domain,
            "name": app_name,
            "description": "",
            "priority": 100,
            "disabled": False
        }
        postGmsRestSession(GmsRestURL.APP_DEFINITION_DOMAIN_NAME_POST2,  data)

    def delete_custom_domain_app(self, app_name, domain):
        data = {
            "appType": 3,
            "domain": domain,
            "name": app_name,
            "description": "",
            "priority": 100,
            "disabled": False
        }
        postGmsRestSession(GmsRestURL.APP_DEFINITION_DOMAIN_NAME_DELETE2, data)

    def after(self):
        pass

    def tearDown(self):
        try:
            self.step.genStep("Restore settings as part of Tear down process.")
            self.after()
            self.resetFlows()
            map(lambda x: x.execute("write memory"), self.allspsessions)
            map(lambda x: x.close(), self.allspsessions)
            time.sleep(300)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
