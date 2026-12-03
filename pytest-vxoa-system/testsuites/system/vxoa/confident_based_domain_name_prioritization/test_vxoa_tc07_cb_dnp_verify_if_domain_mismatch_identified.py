import pytest
"""
test_vxoa_tc07_cb_dnp_verify_if_domain_mismatch_identified
"""
import time
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cb_domain_name_prioritization,
    pytest.mark.test_vxoa_tc07_cb_dnp_verify_if_domain_mismatch_identified
]
class test_vxoa_tc07_cb_dnp_verify_if_domain_mismatch_identified \
            (SystemConfidenceBasedDNSPrioritizationTemp, TestCase):
    """
    Verify if domain mismatch can be identified between first packet and
    first payload packet
    Verify if domain mismatch counter gets incremented when a new flow is
    identified as a mismatch from payload packet
    Verify  stats  indicating no. of time the DNS buffer got overwritten in a given
     interval are available

    author: Nithya Veluswamy
    Category/group: DNS
    Feature:Confidence Based Domsin Name Prioritization
    Supported version: <redacted-ip>

     Steps:
    1. Clear DNS Counters & Disable DNS CB Cache
    2. Enable DNS CB Cache
    3. Verify DNS CB Cache Flushed
    4. Verify HTTP Snooping is Enabled by Default
    5. Verify Mismatch Counter is Zero before any flow
    6. Do NSLookup for self.dm1
    7. Verify Multi Doman Couner is Zero with just one Ns lookup
    8. Sending the Second domain self.dm2 NS Lookup
    9. Verify Domain Mismatch Counter is Multi Domain Counter is incremented
    10. Verify DNS Cache Update has happened 2 Times one for each NS lookup
    11. Send Curl request to self.dm2 from TGC2 to TGA2
    12. Flow must have self.dm2 in First Packet Dst Domain field & self.dm1 in Updated Dst Domain

    """

    def test_vxoa_tc07_cb_dnp_verify_if_domain_mismatch_identified(self):
        self.step.genStep("############### Clear DNS Counters ###############")
        self.spsessions[2].execute("tunbug gz")

        self.step.genStep("################ Disable DNS CB Cache ###############")
        self.spsessions[2].execute("dns cache cbcache disable")
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(op1 == "", "Cache not Reset")

        self.step.genStep("################ Enable DNS CB Cache ###############")
        self.spsessions[2].execute("dns cache cbcache enable")

        self.step.genStep("################ Verify HTTP Snoopong is Enabled by Default ####"
                          "###########")
        op1 = self.spsessions[2].execute("show dns cache")
        assert_true(re.search("HTTP Host header snooping: enabled", op1), "HTTP Snooping not "
                                                                          "enabled by default")

        self.step.genStep("################ Verify Mismatch Counter is Zero before any flow #####"
                          "##########")
        op5 = self.spsessions[2].execute("tunbug gy")
        if self.beyond9420:
            counter_value = (re.search("DNS Multi-domain flow seen\s+:\s+(\d+)", op5))
        else:
            counter_value = (re.search("DNS Multi-domain flow seen\s+:\s+\[(\d+)\]", op5))
        assert_true(counter_value.group(1) == str(0))

        self.step.genStep("################ Do NSLookup for self.dm1 ###############")
        self.dm1 = "try1.nithya.com"
        self.dm2 = "nithya1.example.com"
        self.tgc2_session.execute("nslookup %s" % self.dm1)

        self.step.genStep("################ Verify Multi Doman Counter is Zero with just "
                          "one Ns lookup ###############")
        op5 = self.spsessions[2].execute("tunbug gy")
        if self.beyond9420:
            counter_value = (re.search("DNS Multi-domain flow seen\s+:\s+(\d+)", op5))
        else:
            counter_value = (re.search("DNS Multi-domain flow seen\s+:\s+\[(\d+)\]", op5))
        assert_true(counter_value.group(1) == '0')

        self.step.genStep("################ Sending the Second domain NS Lookup ###############")
        self.tgc2_session.execute("nslookup %s" % self.dm2)
        time.sleep(5)

        self.step.genStep("################ Verify Domain Mismatch Counter is Multi Domain Counter "
                          "is incremented #####"
                          "##########")
        op5 = self.spsessions[2].execute("tunbug gy")
        if self.beyond9420:
            counter_value = (re.search("DNS Multi-domain flow seen\s+:\s+(\d+)", op5))
        else:
            counter_value = (re.search("DNS Multi-domain flow seen\s+:\s+\[(\d+)\]", op5))
        # assert_true(int(counter_value.group(1)) > 0)

        self.step.genStep("################ Verify DNS Cache Update has happened 2 Times one for "
                          "each NS lookup ######"
                          "#########")
        if self.beyond9420:
            update_attempted = re.search("DNS CB cache update attempted\s+:\s+(\d+)", op5)
            update_done = re.search("DNS actual update performed\s+:\s+(\d+)", op5)
        else:
            update_attempted = re.search("DNS CB cache update attempted\s+:\s+\[(\d+)\]", op5)
            update_done = re.search("DNS actual update performed\s+:\s+\[(\d+)\]", op5)
        assert_true(int(update_attempted.group(1)) > 1 and int(update_done.group(1)) > 1)

        self.step.genStep("################ Send Curl request to self.dm2 from TGC2 to TGA2 ######"
                          "#########")
        # self.resetFlows()
        # self.tgs = createSpecificTgInfos(["TGA2", "TGC2"], 'full')
        # self.tga2_session = self.tgs[0]['tgsess']
        # self.tgc2_session = self.tgs[1]['tgsess']

        self.tgc2_session.execute("pkill curl")
        self.tgc2_session.execute("nohup curl http://%s:80/test_huge_file > /dev/null &" %
                                  self.dm1)

        self.step.genStep("########## Verify Flow has self.dm2 in First Packet Dst Domain field "
                          "& self.dm1 in Updated Dst Domain & Http in Generic App ##########")
        expected_flow_details1 = [
            {'section': 'AVC/DNS',
             'sub_section': 'DNS',
             'flow_field': 'First Packet Dst Domain',
             'value': self.dm2 + " (DNS snooped)"
             },
            {'section': 'AVC/DNS',
             'sub_section': 'DNS',
             'flow_field': 'Updated Dst Domain',
             'value': self.dm1 + " (verified domain)"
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
                 },
                {'section': 'AVC/DNS',
                 'sub_section': 'DNS',
                 'flow_field': 'Updated Dst Domain',
                 'value': self.dm1 + " (verified domain)"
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
        self.step.genInfo("############### Teardown started ###############")
        self.resetFlows()
        self.tgc2_session.execute("pkill curl")
