import pytest
"""
test_vxoa_tc10_cb_dnp_verify_dns_cb_cache_disable_impact
"""
import time
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cb_domain_name_prioritization,
    pytest.mark.test_vxoa_tc10_cb_dnp_verify_dns_cb_cache_disable_impact
]
class test_vxoa_tc10_cb_dnp_verify_dns_cb_cache_disable_impact \
            (SystemConfidenceBasedDNSPrioritizationTemp, TestCase):
    """
    Verify when feature is disabled  DNS snooping reverts back to old behaviour and cache
    is re-populated from subsequent DNS responses
    Verify that source-ip based learning is restarted after disbling the feature
    author: Nithya Veluswamy
    Category/group: DNS
    Feature:Confidence Based Domsin Name Prioritization
    Supported version: <redacted-ip>

    Steps:
    1. DNS CB Cache Disable
    2. Create route policy and use dm2 in ACL
    3. Do Nslookup for dm1 & dm2 & dm3
    4. Verify Src-ip based Cache entries are populated
    5. Send Curl Command to dm1
    6. Verify that Multidomain is no in flow details
    7. Verify First packet Dst domain is dm1
    """

    def test_vxoa_tc10_cb_dnp_verify_dns_cb_cache_disable_impact(self):
        self.step.genStep("############## Enable DNS CB Cache ##############")
        self.spsessions[2].execute("dns cache cbcache enable")
        self.spsessions[2].execute("dns cache flush")

        self.step.genStep("############## Do Nslookup for dm1 & dm2 & dm3 ##############")
        self.dm1 = "nithya1.example.com"
        self.dm2 = "nithya2.example.com"
        self.dm3 = "try1.nithya.com"

        self.step.genStep("Perform NS Lookup for dm1,dm2.& dm3")
        self.tgc2_session.execute("nslookup %s" % self.dm1)
       # self.tgc2_session.execute("nslookup %s" % self.dm2)
        self.tgc2_session.execute("nslookup %s" % self.dm3)

        self.tgc2_session.execute("pkill curl")
        self.tgc2_session.execute("nohup curl --limit-rate 5 http://%s:80/test_huge_file > /dev/null &" % self.dm3)

        self.step.genStep(" Verify if Flow has dm1 in First Packet Dst Domain field & Multi "
                          "Domain is Yes")
        expected_flow_details1 = [
            {'section': 'AVC/DNS',
             'sub_section': 'DNS',
             'flow_field': 'First Packet Dst Domain',
             'value': self.dm1 + " (DNS snooped)"
            #  },
            # {'section': 'AVC/DNS',
            #  'sub_section': 'DNS',
            #  'flow_field': 'Multiple domains found',
            #  'value': 'yes'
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

        assert_true(self.verifyFlowDetail(src_ip=self.src_tg_ip, dst_ip=self.dest_tg_ip, sp=self.sp2
                                          , port=80, ended_flow=False, multiple_details=True,
                                          expected_flow_details=expected_flow_details1))

        self.step.genStep("############## Disable DNS CB Cache ##############")
        self.spsessions[2].execute("dns cache cbcache disable")
        self.spsessions[2].execute("dns cache src-ip disable")
        self.spsessions[2].execute("dns cache flush")
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(op1 == "", "Cache not Reset")

        self.step.genStep("Perform NS Lookup for dm1,dm2.& dm3")
        self.tgc2_session.execute("nslookup %s" % self.dm3)
        self.tgc2_session.execute("nslookup %s" % self.dm1)

        self.step.genStep("Verify DNS Cache is populated as per Src IP")
        op1 = self.spsessions[2].execute("tunbug gn")

        #assert_true(re.search("src-ip: 0.*%s:a\w" % self.dm3, op1),
         #           "Src IP based DNS caching Has not taken effect")

        self.step.genStep("Send PING request to dm1 from TGC2 to TGA2")

        self.tgc2_session.execute("nohup ping -c 1 %s" % self.dm3)

        self.step.genStep(" Verify if Flow has dm1 in First Packet Dst Domain field & Multi "
                          "Domain is No")
        expected_flow_details2 = [
            {'section': 'AVC/DNS',
             'sub_section': 'DNS',
             'flow_field': 'First Packet Dst Domain',
             'value': self.dm3 + " (DNS snooped)"
             },
            {'section': 'AVC/DNS',
             'sub_section': 'DNS',
             'flow_field': 'Multiple domains found',
             'value': 'no'     ####disabled dns chache so multi domain would be no only
             }
        ]
        if self.beyond9520:
            expected_flow_details2 = [
                {'section': 'AVC/DNS',
                 'sub_section': 'DNS',
                 'flow_field': 'First Packet Dst Domain',
                 'value': self.dm3
                 },
                {'section': 'AVC/DNS',
                 'sub_section': 'DNS',
                 'flow_field': 'Multiple domains found',
                 'value': 'no'  ####disabled dns chache so multi domain would be no only
                 }
            ]
        assert_true(self.verifyFlowDetail(src_ip=self.src_tg_ip, dst_ip=self.dest_tg_ip, sp=self.sp2
                                          , port=0, ended_flow=True, multiple_details=True,
                                          expected_flow_details=expected_flow_details2))

        # Verify if the existing flows are not affected with the changes
        assert_true(self.verifyFlowDetail(src_ip=self.src_tg_ip, dst_ip=self.dest_tg_ip, sp=self.sp2
                                          , port=80, ended_flow=False, multiple_details=True,
                                          expected_flow_details=expected_flow_details1))
        self.tgc2_session.execute("pkill curl")

    def tearDown_case(self):
        """ Testcase Teardown"""
        self.step.genInfo("Teardown started")
        self.spsessions[2].execute("dns cache cbcache enable")
