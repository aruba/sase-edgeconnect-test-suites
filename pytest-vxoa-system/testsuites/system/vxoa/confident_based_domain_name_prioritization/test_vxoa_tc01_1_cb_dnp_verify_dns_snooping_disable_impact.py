import pytest
"""
test_vxoa_tc01_1_cb_dnp_verify_dns_snooping_disable_impact
"""
import time
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cb_domain_name_prioritization,
    pytest.mark.test_vxoa_tc01_1_cb_dnp_verify_dns_snooping_disable_impact
]
class test_vxoa_tc01_1_cb_dnp_verify_dns_snooping_disable_impact \
            (SystemConfidenceBasedDNSPrioritizationTemp, TestCase):
    """
    Verify Confidence based DNS caching with DNS Snooping disabled/enabled
    author: Nithya Veluswamy
    Category/group: DNS
    Feature:Confidence Based Domsin Name Prioritization
    Supported version: <redacted-ip>

    Step:

    1. Clear DNS Counters & Disable DNS CB Cache
    2. Enable DNS CB Cache
    3. Verify DNS CB Cache Flushed
    4. Verify DNS Snooping is Enabled by Default
    6. Do NSLookup for dm1,dm2,dm3 - Verify Confidence value is 75('K') * 40('(')
        & Multiple Domains found is 'yes'
    7. Send Curl request to dm1 from TGC2 to TGA2
    8. Verify Flow details - Update Dest domian name has snooped Value dm1
    9. Disable DNS Snooping
    10. Verify DNS Snoopong is Disabled
    11. Send Curl request to dm1 from TGC2 to TGA2
    12. Verify Flow Details has 'unknown' in First Packet Dst Domain
    """

    def test_vxoa_tc01_1_cb_dnp_verify_dns_snooping_disable_impact(self):
        """    Verify Confidence based DNS caching with DNS Snooping disabled/enabled"""
        self.step.genStep("############# Clear DNS Counters #################")
        self.spsessions[2].execute("tunbug gz")

        self.step.genStep("############## Disable DNS CB Cache ###############")
        self.spsessions[2].execute("dns cache cbcache disable")

        self.step.genStep("############## Enable DNS CB Cache ###############")
        self.spsessions[2].execute("dns cache cbcache enable")

        self.step.genStep("########### Verify DNS Snoopong is Enabled by Default ###############")
        op1 = self.spsessions[2].execute("show dns cache")
        assert_true(re.search("DNS snooping: enabled", op1), "DNS Snooping not enabled by default")

        self.dm1 = "nithya1.example.com"
        self.dm2 = "try1.nithya.com"

        self.step.genStep("############### Do NSLookup for dm1,dm2")

        self.tgc2_session.execute("nslookup %s" % self.dm2)

        self.step.genStep("########Verify DNS Cache is populated as per Confidence Value ########")
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search(r"%s:\$\(" % self.dm2, op1), "Confidence based DNS caching Has not "
                                                           "taken effect")

        self.tgc2_session.execute("nslookup %s" % self.dm1)
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search(r"%s:\$K" % self.dm1, op1), "Confidence based DNS caching Has not "
                                                          "taken effect")

        self.step.genStep("###########Send Curl request to dm2 from TGC2 to TGA2 ###############")
        # self.resetFlows()
        # self.tgs = createSpecificTgInfos(["TGA2", "TGC2"], 'full')
        # self.tgc2_session = self.tgs[1]['tgsess']
        self.tgc2_session.execute("pkill ping")
        self.tgc2_session.execute("nohup ping -c 10 %s > /dev/null &" % self.dm2)

        self.step.genStep(" ############### Verify if Flow has dm1 in First Packet Dst Domain "
                          "field & dm2 in Updated Dst Domain ###############")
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

        if self.beyond9520 :
            expected_flow_details1 = [
                {'section': 'AVC/DNS',
                 'sub_section': 'DNS',
                 'flow_field': 'First Packet Dst Domain',
                 'value': self.dm1
                }
                # },
                # {'section': 'AVC/DNS',
                #  'sub_section': 'DNS',
                #  'flow_field': 'Multiple domains found',
                #  'value': 'yes'
                #  }
            ]

        assert_true(self.verifyFlowDetail(src_ip=self.src_tg_ip, dst_ip=self.dest_tg_ip,
                                          sp=self.sp2, port=0, ended_flow=True,
                                          multiple_details=True,
                                          expected_flow_details=expected_flow_details1))

        self.step.genStep("############### Disable DNS Snooping ###############")
        self.spsessions[2].execute("dns cache dns-snoop disable")
        self.spsessions[2].execute("dns cache flush")

        self.step.genStep("############### Do NSLookup for dm1,dm2,dm3")
        self.tgc2_session.execute("nslookup %s" % self.dm1)
        self.tgc2_session.execute("nslookup %s" % self.dm2)

        self.step.genStep("############### Verify DNS Snoopong is Disabled")
        op1 = self.spsessions[2].execute("show dns cache")
        assert_true(re.search("DNS snooping: disabled", op1), "DNS Snooping is not dsabled yet")

        time.sleep(5)

        self.step.genStep("############### Send Curl request to dm2 from TGC2 to TGA2")
        self.resetFlows()
        self.tgc2_session.execute("nohup ping -c 50 %s > /dev/null &" % self.dm2)

        self.step.genStep("############### Verify if Flow has 'Unknown' in First Packet Dst "
                          "Domain field ############### ")
        expected_flow_details2 = [
            {'section': 'AVC/DNS',
             'sub_section': 'DNS',
             'flow_field': 'First Packet Dst Domain',
             'value': "unknown"
             },
            {'section': 'AVC/DNS',
             'sub_section': 'DNS',
             'flow_field': 'Multiple domains found',
             'value': 'no'
             },
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.src_tg_ip, dst_ip=self.dest_tg_ip,
                                          sp=self.sp2, port=0, ended_flow=False,
                                          multiple_details=True,
                                          expected_flow_details=expected_flow_details2))

    def tearDown_case(self):
        """ Testcase Teardown"""
        self.step.genInfo("############### Teardown started ###############")
        self.step.genInfo("################ Enable DNS Snooping ###############")
        self.spsessions[2].execute("dns cache dns-snoop enable")
        self.tgc2_session.execute("pkill ping")
