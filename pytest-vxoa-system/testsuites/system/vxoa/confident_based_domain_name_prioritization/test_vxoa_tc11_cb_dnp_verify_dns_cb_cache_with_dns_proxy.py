import lab_credentials
import pytest
"""
test_vxoa_tc11_cb_dnp_verify_dns_cb_cache_with_dns_proxy
"""

import time
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_cb_domain_name_prioritization,
    pytest.mark.test_vxoa_tc11_cb_dnp_verify_dns_cb_cache_with_dns_proxy
]
class test_vxoa_tc11_cb_dnp_verify_dns_cb_cache_with_dns_proxy(SystemConfidenceBasedDNSPrioritizationTemp, TestCase):
    """
    Verify Confidence based DNS caching with DNS Proxy enabled
    author: Nithya Veluswamy
    Category/group: DNS
    Feature:Confidence Based Domsin Name Prioritization
    Supported version: <redacted-ip>

    Steps:
    1. Enable DNS CB Cache
    2. Flus DNS Cache & Verify if its reset
    3. Configure DNS Proxy
    4. Check DNS proxy is running on ECVA
    5. Create route policy and use dm2 in ACL
    6. Perform NS Lookup for dm1,dm2.& dm3
    7. Verify DNS Cache is populated as per Confidence Value
    8. Disable DNS CB Cache Feature
    9. Enable DNS CB Cache Feature
    10.  Perform NS Lookup for dm1,dm2.& dm3
    11. Verify DNS Cache is populated as per Confidence Value
    12. PING to dm1 from TGC2 to TGA2
    13. Verify if Flow has dm2 in First Packet Dst Domain field & Multidomain Yes

    """

    def test_vxoa_tc11_cb_dnp_verify_dns_cb_cache_with_dns_proxy(self):
        """Verify Confidence based DNS caching with DNS Proxy enabled"""
        self.step.genStep("############ Enable DNS CB Cache ############")
        self.spsessions[2].execute("dns cache cbcache enable")
        self.spsessions[2].execute("dns cache flush")
        op1 = self.spsessions[2].execute("tunbug gn")

        assert_true(op1 == "", "Cache not Reset")
        self.step.genStep("############# Configure DNS Proxy ############")
        self.createLoopbackInterfaceRestAPI(self.sp2, local_ip=(lab_credentials.get('ip_2374')),
                                            loopback_interface="lo11")

        data = {"0":{"enable":'true',"interface":"lo11","profile":{"profile_A":
                {"servers":self.dest_tg_ip,"caching":"on"},"profile_B":{"servers":(lab_credentials.get('ip_0149')),"caching":"on"}},
                "domaingroup":{"group_A":{"domains":"*.com"}},"map":{"map1":{"prio":{"10":{"match":
                "domain_group:group_A","set":"profile_name:profile_A","comment":""},"65535":{"match":"any","set":
                "profile_name:profile_B","comment":""}}}},"active":"map1"}}


        self.step.genInfo("DNS Proxy Post_data : %s" % data)
        appliancePostBySp(tail_url=RestURL.DNS_PROXY, sp=self.sps[2], data=data)

        self.step.genStep("############ Check DNS proxy is running ############")
        time.sleep(60)  # sometimes it takes time for dns process to start
        proxypid = self.checkdnsproxyprocess(sps=[self.sps[2]])

        self.dm1 = "nithya1.example.com"
        self.dm2 = "nithya2.example.com"
        self.dm3 = "try1.nithya.com"

        self.step.genStep("############ Create route policy and use dm2 in ACL ############")
        cmd = "route-map map1 10 match matchstr either_dns:%s" % self.dm2
        self.spsessions[2].execute(cmd)
        time.sleep(120)

        self.step.genStep("############ Perform NS Lookup for dm1,dm2 & dm3 ############")
        self.tgc2_session.execute("nslookup %s" % self.dm3)
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search("%s:\$\(" % self.dm3, op1), "Confidence based DNS caching Has not "
                                                          "taken effect")

        self.tgc2_session.execute("nslookup %s" % self.dm1)
        self.step.genStep("############ Verify DNS Cache is populated as per Confidence Value "
                          "############")
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search("%s:\$K" % self.dm1, op1), "Confidence based DNS caching Has not "
                                                         "taken effect")

        self.tgc2_session.execute("nslookup %s" % self.dm2)
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search("%s:\$P" % self.dm2, op1), "Confidence based DNS caching Has not "
                                                         "taken effect")

        self.step.genStep("############ Send Curl Request to dm1 from TGC2 to TGA2 ############")

        self.tgc2_session.execute("pkill curl")
        self.tgc2_session.execute("nohup curl --limit-rate 10 http://%s:80/test_huge_file > "
                                 "/dev/null &" % self.dm1)

        self.step.genStep(" ############ Verify if Flow has dm2 in First Packet Dst Domain field &"
                          " Multi Domain Yes############ ")
        expected_flow_details1 = [
            {'section': 'AVC/DNS',
             'sub_section': 'DNS',
             'flow_field': 'First Packet Dst Domain',
             'value': self.dm2 + " (DNS snooped)"
             },
            {'section': 'AVC/DNS',
             'sub_section': 'DNS',
             'flow_field': 'Multiple domains found',
             'value': 'yes'
             }
        ]

        if self.beyond9520:
            expected_flow_details1 = [
                {'section': 'AVC/DNS',
                 'sub_section': 'DNS',
                 'flow_field': 'First Packet Dst Domain',
                 'value': self.dm2
                #  },
                # {'section': 'AVC/DNS',
                #  'sub_section': 'DNS',
                #  'flow_field': 'Multiple domains found',
                #  'value': 'yes'
                 }
            ]


        assert_true(self.verifyFlowDetail(src_ip=self.src_tg_ip, dst_ip=self.dest_tg_ip,
                                          sp=self.sp2, port=80, ended_flow=False,
                                          multiple_details=True,
                                          expected_flow_details=expected_flow_details1))

    def tearDown_case(self):
        """ Testcase Teardown"""
        self.step.genInfo("############ Teardown started ############")
        cmd = "no route-map map1 10"
        self.tgc2_session.execute("pkill ping")
        self.spsessions[2].execute(cmd)
        appliancePostBySp(tail_url=RestURL.DNS_PROXY, sp=self.sps[2], data={})
        #Remove Loopback interface
        appliancePostBySp("/virtualif/loopback", {}, self.sp2)


    def checkdnsproxyprocess(self, sps=[]):
        """
        Check dns proxy process running on appliances
        """
        if not sps:
            sps = self.sps
        for sp in sps:
            self.step.genStep("############ Check dns proxy process ############")
            cmd = "ps -ef | grep dns"
            applianceCliToShell(self.spsession[sp['name']])
            output = self.spsession[sp['name']].execute(cmd)
            assert_true('pdnsd.conf' in output, "DNS proxy not running")
            pid_match = re.search(r'(\d+).*(pdnsd)', output)
            assert_not_equal(pid_match, None, "No process id found for dns proxy")
            applianceShellToCli(self.spsession[sp['name']])
            pid = pid_match.groups()[0]
            return pid

    def createLoopbackInterfaceRestAPI(self, sp, local_ip="", loopback_interface="", zone=0):
        """ Create Loopback Interface Using Restapi """
        json_data = {loopback_interface: {"nmask": 24, "zone": zone, "admin": True, "label": "",
                                          "ipaddr": local_ip}}
        self.step.genInfo("Create Loopback Post_data : %s" % json_data)
        appliancePostBySp("/virtualif/loopback",json_data,sp)
