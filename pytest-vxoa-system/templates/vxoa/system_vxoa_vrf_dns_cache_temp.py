import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import re

class SystemVxoaVrfDNSCacheTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    Steps of this template:
    1. Clear dns cache if required
    2. Execute dns lookup command and verify cache entries per vrf
    3. Execute HTTP request and verify cache entries per vrf

    author: srath
    """
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[2]
        #self.allspsessions = []
        self.apply_vrf_interface = self.drive_data["apply_vrf_interface"]
        self.BIO1 = self.drive_data["BIO"][0]
        self.flow_count = 1
        self.flow_index = 0
        self.intf_zone = {'lan0': '0', 'lan1': '0', 'wan0': '0', 'wan1': '0'}
        self.step.genStep("Testcase specific initialization started")
        self.traffic_src = self.drive_data['traffic_src']
        self.src_ip = self.drive_data['flow_src_ip']
        self.dst_ip = self.drive_data['flow_dst_ip']
        self.dst_ip_localdns = self.drive_data['dnsserversA']
        self.dst_ip_globaldns = self.drive_data['dnsserversB']
        self.localdns = self.drive_data['dnsdomainsA']
        self.cache_domains = self.drive_data['cachedomains']
        self.change_interface = self.drive_data['change_interface']
        self.change_TG = self.drive_data['change_TG']
        self.old_interface = self.drive_data['old_interface']
        self.old_TG = self.drive_data['old_TG']
        self.init() # Testcase specific init will override this
        self.step.genStep("Testcase specific initialization done")
        self.resetFlows()
        self.beyond9600 = compareApplianceVersion(self.spsession[self.sp1["name"]], (lab_credentials.get('ip_0444')))
        self.step.genStep("Completed Initial setup")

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

    def verify_dns_traffic(self, tg=None, domain=None, ip=None, reverse_lookup=False, ipv6=False, expected_ip=None, expected_domain=None, name_server=None):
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
                result_ip = re.findall(r'Address:\s+(.*)', result)[1]
                self.step.genInfo(str(result_ip))
                assert expected_ip == result_ip, "Resolved IP is not expected"

        self.step.genInfo("DNS resolution verified")

    def verify_HTTPS_Traffic(self, tg=None, domain=None, https=False, public_domain=False):
        """
        Execute 'curl' command on source TG
        """
        tgs_name = [tg]
        tgs = createSpecificTgInfos(tgs_name, 'full')
        tg_sess = tgs[0]['tgsess']
        self.step.genInfo("Executing curl for Domain %s" % domain)
        if https:
            cmd = "curl -I -k https://" + domain
        else:
            cmd = "curl -I http://" + domain
        result = tg_sess.execute(cmd)
        expected_pattern = "HTTP/.*\s+200"
        match = re.search(expected_pattern,result)
        self.step.genInfo(str(result))
        assert_true(match,"Expected page not retrieved")
        return result

    def add_internal_subnet(self, vrfs=['Default'], subnets=[]):
        self.step.genStep("Adding new internal subnets")
        if not subnets:
            subnets = self.internal_subnets
        seg_ids = [self.get_segment_id(segment=vrf) for vrf in vrfs]
        segment_ipv4 = [str(seg_ids[i])+":"+subnets[i] for i in range(len(subnets))]
        subnet_data = {
                          "ipv4": [
                            (lab_credentials.get('ip_2851') + "/16"),
                            (lab_credentials.get('ip_3021') + "/16"),
                            (lab_credentials.get('ip_2905') + "/12"),
                            (lab_credentials.get('ip_0449') + "/8")
                          ],
                          "ipv6": [],
                          "segmentIpv4": segment_ipv4,
                          "nonDefaultRoutes": False
                        }
        postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
        time.sleep(60) # Waiting for sync
        self.step.genInfo("New internal subnets added")



    def keep_default_internal_subnet(self):
        self.step.genStep("Keeping default internal subnets")
        subnet_data = {
                          "ipv4": [
                            (lab_credentials.get('ip_2851') + "/16"),
                            (lab_credentials.get('ip_3021') + "/16"),
                            (lab_credentials.get('ip_2905') + "/12"),
                            (lab_credentials.get('ip_0449') + "/8")
                          ],
                          "ipv6": [],
                          "segmentIpv4": [],
                          "nonDefaultRoutes": False
                        }
        postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
        time.sleep(60) # Waiting for sync
        self.step.genInfo("Default internal subnets added")

    def check_dns_Cache_entry(self, sp=None, domain="google.com", vrf="Default"):
        if sp is None:
            sp = self.sps[0]
        self.step.genInfo("checking dns cache entries for specific vrf on sp using tunbug")
        if vrf == "Default":
            vrf_id = 'default'
            if self.beyond9600:
                vrf_id = '0'
        else:
            vrf_id = self.get_segment_id(segment=vrf)
        result = self.spsession[sp['name']].execute("tunbug gn")
        if self.beyond9600:
            expected_pattern = "dest-vrf: " + str(vrf_id) + "," + " Domains: ," + domain
        else:
            #expected_pattern = str(vrf_id) + "," + domain
            if vrf == "Default":
                expected_pattern = "dest-vrf: " + str(vrf_id) + "," + " Domains: ," + domain
            else:
                expected_pattern = "dest-vrf: ," + str(vrf_id) + "," + " Domains: ," + domain

        assert expected_pattern in result, "vrf related dns entry not found"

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

    def tearDown(self):
        try:
            self.step.genStep("Restore settings as part of Tear down process.")
            self.resetFlows()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
