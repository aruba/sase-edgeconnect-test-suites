import pytest
"""
    test_vxoa_tc09_cb_dnp_verify_http_snooping_disable_impact
"""
import time
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cb_domain_name_prioritization,
    pytest.mark.test_vxoa_tc09_cb_dnp_verify_http_snooping_disable_impact
]
class test_vxoa_tc09_cb_dnp_verify_http_snooping_disable_impact \
            (SystemConfidenceBasedDNSPrioritizationTemp, TestCase):
    """
    Verify  only payload packet mismatch detection is impacted after disabling HTTPS snooping
    Verify confidence based mapping of flows is not impacted  after disabling  HTTPS snooping
    author: Nithya Veluswamy
    Category/group: DNS
    Feature:Confidence Based Domsin Name Prioritization
    Supported version: <redacted-ip>

    Steps:

    1. Clear DNS Counters & Disable DNS CB Cache
    2. Enable DNS CB Cache
    3. Verify DNS CB Cache Flushed
    4. Verify HTTP Snooping is Enabled by Default
    5. Create route policy and use self.dm2 in ACL
    6. Do NSLookup for self.dm1,self.dm2,self.dm3 - Verify Confidence value is 80
    7. Send Curl request to self.dm1 from TGC2 to TGA2
    8. Verify Flow details - Update Dest domian name has snooped Value self.dm1
    9. Disable HTTP Snooping
    10. Verify HTTP Snoopong is Disabled
    11. Send Curl request to self.dm1 from TGC2 to TGA2
    12. Verify Flow Details has self.dm2 in First Packet Dst Domain & Update Dst Domain field is
        not there
    """

    def test_vxoa_tc09_cb_dnp_verify_http_snooping_disable_impact(self):
        """
            Verify  only payload packet mismatch detection is impacted after disabling HTTPS
            snooping
            Verify confidence based mapping of flows is not impacted  after disabling  HTTPS
            snooping
        """
        time.sleep(120)
        self.step.genStep("############# Clear DNS Counters #################")
        self.spsessions[2].execute("tunbug gz")

        self.step.genStep("############## Disable DNS CB Cache ###############")
        self.spsessions[2].execute("dns cache cbcache disable")

        self.step.genStep("############## Enable DNS CB Cache ###############")
        self.spsessions[2].execute("dns cache cbcache enable")

        self.step.genStep("############ Verify HTTP Snoopong is Enabled by Default #############")
        op1 = self.spsessions[2].execute("show dns cache")
        assert_true(re.search("HTTP Host header snooping: enabled", op1), "HTTP Snooping not "
                                                                          "enabled by default")

        self.dm1 = "nithya1.example.com"
        self.dm2 = "nithya2.example.com"
        self.dm3 = "try1.nithya.com"

        self.step.genStep("############## Create route policy and use self.dm2 in ACL - "
                          "Verify Confidence value is 80 ###############")
        cmd = "route-map map1 10 match matchstr either_dns:" + self.dm2
        self.spsessions[2].execute(cmd)
        time.sleep(120)

        self.step.genStep("############### Do NSLookup for self.dm1,self.dm2,self.dm3")

        self.tgc2_session.execute("nslookup %s" % self.dm3)
        self.verifyConfidenceValue(self.spsessions[2], domain_name=self.dm3, exp_conf_value=40)

        self.tgc2_session.execute("nslookup %s" % self.dm1)
        self.verifyConfidenceValue(self.spsessions[2], domain_name=self.dm1, exp_conf_value=75)

        self.tgc2_session.execute("nslookup %s" % self.dm2)
        self.verifyConfidenceValue(self.spsessions[2], domain_name=self.dm2, exp_conf_value=80)

        self.step.genStep("############### Send Curl request to self.dm1 from TGC2 to TGA2 #####"
                          "##########")
        # self.tgs = createSpecificTgInfos(["TGA2", "TGC2"], 'full')
        # self.tgc2_session = self.tgs[1]['tgsess']

        self.tgc2_session.execute("pkill curl")
        time.sleep(10)
        self.tgc2_session.execute("nohup curl http://%s:80/test_huge_file > /dev/null &" %
                                  self.dm1)

        self.step.genStep(" ############### Verify if Flow has self.dm2 in First Packet Dst Domain"
                          " field & self.dm1 in Updated Dst Domain ###############")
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

        self.step.genStep("############### Disable HTTP Snooping ###############")
        self.spsessions[2].execute("dns cache http disable")
        time.sleep(5)

        self.step.genStep("############### Verify HTTP Snoopong is Disabled")
        op1 = self.spsessions[2].execute("show dns cache")
        assert_true(re.search("HTTP Host header snooping: disabled", op1), "HTTP Snooping not "
                                                                           "enabled by default")

        self.step.genStep("############### Send Curl request to self.dm1 from TGC2 to TGA2")
        self.resetFlows()
        self.tgc2_session.execute("pkill curl")
        time.sleep(5)
        self.tgc2_session.execute("nohup curl http://%s:80/test_huge_file > /dev/null &" %
                                  self.dm1)

        self.step.genStep("############### Verify if Flow has self.dm2 in First Packet Dst "
                          "Domain field ############### ")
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

        assert_true(self.verifyFlowDetail(src_ip=self.src_tg_ip, dst_ip=self.dest_tg_ip,
                                          sp=self.sp2, port=80, ended_flow=False,
                                          multiple_details=True,
                                          expected_flow_details=expected_flow_details2))


    def tearDown_case(self):
        """ Testcase Teardown """
        self.step.genInfo("############### Teardown started ###############")
        self.step.genInfo("################ Enable HTTP Snooping ###############")
        self.spsessions[2].execute("dns cache http enable")
        self.spsessions[2].execute("no route-map map1 10")
        self.tgc2_session.execute("pkill curl")
