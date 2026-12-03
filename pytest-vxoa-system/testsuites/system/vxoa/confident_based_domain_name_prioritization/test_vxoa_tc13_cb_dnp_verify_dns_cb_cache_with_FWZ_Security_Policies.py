import pytest
"""
test_vxoa_tc13_cb_dnp_verify_dns_cb_cache_with_FWZ_Security_Policies
"""
import time
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cb_domain_name_prioritization,
    pytest.mark.test_vxoa_tc13_cb_dnp_verify_dns_cb_cache_with_FWZ_Security_Policies
]
class test_vxoa_tc13_cb_dnp_verify_dns_cb_cache_with_FWZ_Security_Policies \
            (SystemConfidenceBasedDNSPrioritizationTemp, TestCase):
    """
    Verify Confidence based DNS caching when domain is used as an ACL key in ZBF
    Verify by changing Confidence value of domain used as an ACL key in ZBF when flow is active and new flow is
     started to another domain that has higher confidence
    author: Nithya Veluswamy
    Category/group: DNS
    Feature:Confidence Based Domsin Name Prioritization
    Supported version: <redacted-ip>

    Steps:
    1. Enable DNS CB Cache & Flush DNS Cache
    2. Verify DNS Ccahe is flushed
    3. Perform NS Lookup for self.dm1,self.dm2.& self.dm3
    4. Verify DNS Cache is populated as per Confidence Value
    5. Configure self.dm1 in FWZ Security Policy
    6. Send Curl request to self.dm1 from TGC2 to TGA2
    7. Flow must have self.dm2 in First Packet Dst Domain field & self.dm1 in Updated Dst Domain
    8. Increase self.dm2 Confidence Value to 95
    9. Perform NS Lookup for self.dm1,self.dm2.& self.dm3
    10. Verify DNS Cache is populated as per UDA - dm2 -95
    11. Send PING request to self.dm1 from TGC2 to TGA2
    12. Verify PING Flow has self.dm2 in First Packet Dst Domain field & self.dm1 in Updated Dst Domain
    13. Verify Curl Request flow on port 80 started before Confidence Value change is unaffected
    14. Remove UDA & Sec Policies
    15. Perform NS Lookup for self.dm1,self.dm2.& self.dm3
    16. Verify if Confidence Value is reverted back

    """

    def test_vxoa_tc13_cb_dnp_verify_dns_cb_cache_with_FWZ_Security_Policies(self):
        """ Verify Confidence based DNS caching when domain is used as an ACL key in ZBF
            Verify by changing Confidence value of domain used as an ACL key in ZBF when flow is active and new flow is
            started to another domain that has higher confidence"""
        self.step.genStep("############ Enable DNS CB Cache #############")
        self.spsessions[2].execute("dns cache cbcache enable")
        self.spsessions[2].execute("dns cache flush")
        time.sleep(300)
        self.step.genStep("############ Verify DNS Cache is flushed ############")
        op1 = self.spsessions[2].execute("tunbug gn")

        assert_true(op1 == "", "Cache not Reset")

        self.dm1 = "nithya1.example.com"
        self.dm2 = "nithya2.example.com"
        self.dm3 = "try1.nithya.com"

        self.createDeleteDomainName(domain=self.dm1, uda_name="try", descr="try", priority=90,
                                    status=False, delete=False)

        self.step.genStep("############# Configure self.dm1 in FWZ Security Policy #############")
        self.spsessions[2].execute("sec-map 0_0 10 match matchstr either_dns:%s" % self.dm2)
        self.spsessions[2].execute("sec-map 0_0 65535 set action:allow")

        time.sleep(120)

        self.step.genStep("############ Perform NS Lookup for self.dm1,self.dm2.& self.dm3 #############")
        self.step.genStep("############# Verify DNS Cache is populated as per Confidence Value #############")

        self.tgc2_session.execute("nslookup %s" % self.dm3)
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search("%s:\$\(" % self.dm3, op1), "Confidence based DNS caching Has not taken effect")

        self.tgc2_session.execute("nslookup %s" % self.dm2)
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search("%s:\$P" % self.dm2, op1), "Confidence based DNS caching Has not taken effect")

        self.tgc2_session.execute("nslookup %s" % self.dm1)
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search("%s:\$Z" % self.dm1, op1), "Confidence based DNS caching Has not taken effect")

        self.step.genStep("############# Send Curl request to self.dm2 from TGC2 to TGA2 #############")
        self.resetFlows()
        # self.tgs = createSpecificTgInfos(["TGA2", "TGC2"], 'full')
        # self.tgc2_session = self.tgs[1]['tgsess']
        self.tgc2_session.execute("pkill curl")
        time.sleep(5)
        self.tgc2_session.execute("nohup curl --limit-rate 10 http://%s:80/test_huge_file > /dev/null &" % self.dm2)

        self.step.genStep(" ############# Verify if Flow has dm1 in First Packet Dst Domain field & dm2 in Updated Dst "
                          "Domain #############")
        expected_flow_details1 = [
            {'section': 'AVC/DNS',
             'sub_section': 'DNS',
             'flow_field': 'First Packet Dst Domain',
             'value': self.dm1 + " (DNS snooped)"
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
                 'value': self.dm1
                #  },
                # {'section': 'AVC/DNS',
                #  'sub_section': 'DNS',
                #  'flow_field': 'Multiple domains found',
                #  'value': 'yes'
                }
            ]


        assert_true(self.verifyFlowDetail(src_ip=self.src_tg_ip, dst_ip=self.dest_tg_ip, sp=self.sp2, port=80,
                                          ended_flow=False, multiple_details=True,
                                          expected_flow_details=expected_flow_details1))

        time.sleep(10)

        self.step.genStep("############## Increase self.dm2 Confidence Value to 95 #############")
        self.createDeleteDomainName(domain=self.dm2, uda_name="try", descr="try", priority=95,
                                    status=False, delete=False)

        time.sleep(120)

        self.step.genStep("############ Perform NS Lookup for self.dm1,self.dm2.& self.dm3 #############")
        self.tgc2_session.execute("nslookup %s" % self.dm1)
        self.tgc2_session.execute("nslookup %s" % self.dm2)
        self.tgc2_session.execute("nslookup %s" % self.dm3)

        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search("%s:\$_" % self.dm2, op1), "Confidence based DNS caching Has not taken effect")

        self.step.genStep("############ Send PING request to self.dm1 from TGC2 to TGA2 ############")
        self.tgc2_session.execute("pkill ping")
        time.sleep(5)
        self.tgc2_session.execute("nohup ping -c 20 %s > /dev/null &" % self.dm1)

        self.step.genStep("############# Flow must have self.dm2 in First Packet Dst Domain field ###################")
        if self.beyond9520:
            expected_flow_details2 = [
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
        else:
            expected_flow_details2 = [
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

        assert_true(self.verifyFlowDetail(src_ip=self.src_tg_ip, dst_ip=self.dest_tg_ip, sp=self.sp2, port=0,
                                          ended_flow=True, multiple_details=True,
                                          expected_flow_details=expected_flow_details2))
        assert_true(self.verifyFlowDetail(src_ip=self.src_tg_ip, dst_ip=self.dest_tg_ip, sp=self.sp2, port=80,
                                          ended_flow=False, multiple_details=True,
                                          expected_flow_details=expected_flow_details1))

        self.step.genStep("############## Remove UDA & Sec Policies ###########")
        self.tgc2_session.execute("pkill ping")
        self.createDeleteDomainName(domain=self.dm2, uda_name="try", descr="try", priority=95,
                                    status=False, delete=True)
        self.createDeleteDomainName(domain=self.dm1, uda_name="try", descr="try", priority=90,
                                    status=False, delete=True)
        self.spsessions[2].execute("no sec-map 0_0 10")
        # self.spsessions[2].execute("sec-map 0_0 65535 set action:allow")

        time.sleep(160)

        self.step.genStep(" ############### Perform NS Lookup for self.dm1,self.dm2.& self.dm3 ###########")
        self.step.genStep("########## Verify if Confidence Value is reverted back ###########")

        self.spsessions[2].execute("dns cache flush")

        self.tgc2_session.execute("nslookup %s" % self.dm3)
        op1 = self.spsessions[2].execute("tunbug gn")

        assert_true(re.search("%s:\$\(" % self.dm3, op1), "Confidence based DNS caching Has not taken effect")
        self.tgc2_session.execute("nslookup %s" % self.dm2)
        op1 = self.spsessions[2].execute("tunbug gn")

        assert_true(re.search("%s:\$K" % self.dm2, op1), "Confidence based DNS caching Has not taken effect")

        self.tgc2_session.execute("nslookup %s" % self.dm1)
        op1 = self.spsessions[2].execute("tunbug gn")

        assert_true(re.search("%s:\$K" % self.dm1, op1), "Confidence based DNS caching Has not taken effect")


    def tearDown_case(self):
        """ Testcase Teardown"""
        self.step.genInfo("########### Teardown started ###############")
        self.tgc2_session.execute("pkill curl")
        self.tgc2_session.execute("pkill ping")
        try:
            self.spsessions[2].execute("no sec-map 0_0 10")
            # self.spsessions[2].execute("sec-map 0_0 65535 set action:allow")

        except:
            pass
        try:
            self.createDeleteDomainName(domain=self.dm2, uda_name="try_nithya_UDA", descr="try_nithya_uda",
                                        priority=95, status=False, delete=True)
        except:
            pass
        try:
            self.createDeleteDomainName(domain=self.dm1, uda_name="try_nithya_UDA", descr="try_nithya_uda",
                                        priority=90, status=False, delete=True)
        except:
            pass
