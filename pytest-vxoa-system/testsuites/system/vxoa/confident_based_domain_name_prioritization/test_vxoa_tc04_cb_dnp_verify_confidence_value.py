import pytest
"""
test_vxoa_tc04_cb_dnp_verify_confidence_value
"""
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cb_domain_name_prioritization,
    pytest.mark.test_vxoa_tc04_cb_dnp_verify_confidence_value
]
class test_vxoa_tc04_cb_dnp_verify_confidence_value(SystemConfidenceBasedDNSPrioritizationTemp,
                                                    TestCase):
    """
    Verify default confidence values for multiple domains is reflected correctly as 80,75 and
    40 for user defined,AVC defined and unknown domains respectively in DNS snooping records
    in a multi domain scenario
    author: Nithya Veluswamy
    Category/group: DNS
    Feature:Confidence Based Domsin Name Prioritization
    Supported version: <redacted-ip>

    Steps:
    1. Disable DNS CB Cache
    2. Enable DNS CB Cache
    3. Verify DNS CB Cache Flushed
    4. Verify if AVC Defined Domains Have Confidence Value 75
    5. Create route policy and use self.dm2 in ACL - Verify Confidence value is 80
    6. Create UDA for domain self.dm3 with Confidence value 90 & Verify
    7. Verify Unknown Domains have confidence value of 40
    """

    def test_vxoa_tc04_cb_dnp_verify_confidence_value(self):
        """Verify default confidence values for multiple domains is reflected correctly as 80,75 and
            40 for user defined,AVC defined and unknown domains respectively in DNS snooping records
            in a multi domain scenario"""
        self.step.genStep("####### Disable DNS CB Cache ############")
        self.spsessions[2].execute("dns cache cbcache disable")

        self.step.genStep("################### Enable DNS CB Cache #####################")
        self.spsessions[2].execute("dns cache cbcache enable")

        self.dm1 = "nithya1.example.com"
        self.dm2 = "nithya2.example.com"
        self.dm3 = "nithya3.example.com"
        self.dm4 = "try1.nithya.com"

        self.step.genStep("####################  Verify if DNS CB Cache is reset using tunbug gn"
                          " ################### ")
        op1 = self.spsessions[2].execute("tunbug gn")

        assert_true(op1 == "", "Cache not Reset")

        self.step.genStep("##################### Verify Unknown Domains have confidence value of "
                          "40 ##################")
        self.tgc2_session.execute("nslookup %s" % self.dm4)
        time.sleep(5)
        self.verifyConfidenceValue(self.spsessions[2], domain_name=self.dm4, exp_conf_value=40)


        self.step.genStep("###################  Verify if AVC Defined Domains Have Confidence"
                          " Value 75 ###############")
        self.tgc2_session.execute("nslookup %s" % self.dm1)
        self.verifyConfidenceValue(self.spsessions[2], domain_name=self.dm1, exp_conf_value=75)

        self.step.genStep("####################  Create route policy and use self.dm2 in ACL "
                          "################### ")
        cmd = "route-map map1 10 match matchstr either_dns:" + self.dm2
        self.spsessions[2].execute(cmd)
        time.sleep(30)
        self.tgc2_session.execute("nslookup %s" % self.dm2)

        self.step.genStep(" #################### Verify Confidence value is 80 for Domain used "
                          "in Route Policy #######")
        self.verifyConfidenceValue(self.spsessions[2], domain_name=self.dm2, exp_conf_value=80)
        self.spsessions[2].execute("no route-map map1 10")

        self.step.genStep("# Create UDA for domain self.dm3 with Confidence value 90 & Verify")
        self.createDeleteDomainName(domain=self.dm3, uda_name="nithya_UDA", descr="nithya_uda",
                                    priority=90, status=False, delete=False)
        time.sleep(90)
        self.tgc2_session.execute("nslookup %s" % self.dm3)
        self.tgc2_session.execute("nslookup %s" % self.dm3)
        self.tgc2_session.execute("nslookup %s" % self.dm3)

        self.step.genStep(" ############### Verify Confidence value is 90 for UDA Domain #######")
        self.verifyConfidenceValue(self.spsessions[2], domain_name=self.dm3, exp_conf_value=90)
        self.createDeleteDomainName(domain=self.dm3, uda_name="nithya_UDA", descr="nithya_uda",
                                    priority=90, status=False, delete=True)

    def tearDown_case(self):
        """ Testcase Teardown"""
        self.step.genInfo("#################### Teardown started ####################")
        try:
            self.spsessions[2].execute("no route-map map1 10")
            self.step.genStep("#################### Delete UDA's ####################")
            self.createDeleteDomainName(domain=self.dm3, uda_name="nithya_UDA", descr="nithya_uda",
                                        priority=90, status=False, delete=True)
        except:
            pass
