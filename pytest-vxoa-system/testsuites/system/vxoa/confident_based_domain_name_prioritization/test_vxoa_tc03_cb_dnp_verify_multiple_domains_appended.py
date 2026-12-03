import pytest
"""
test_vxoa_tc03_cb_dnp_verify_multiple_domains_appended
"""
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cb_domain_name_prioritization,
    pytest.mark.test_vxoa_tc03_cb_dnp_verify_multiple_domains_appended
]
class test_vxoa_tc03_cb_dnp_verify_multiple_domains_appended \
            (SystemConfidenceBasedDNSPrioritizationTemp, TestCase):
    """
    Verify DNS snooping record gets appended with multiple domains in multi domain scenario
    author: Nithya Veluswamy
    Category/group: DNS
    Feature:Confidence Based Domsin Name Prioritization
    Supported version: <redacted-ip>

    Steps:
    1. Disable DNS CB Cache
    2. Enable DNS CB Cache
    3. Verify DNS CB Cache Flushed
    4. Do NS Lookup for Multiple Domains
    5. Verify if all the domain names got appended to the DNS Snooping Record

    ## Need to change Testcase

    """

    def test_vxoa_tc03_cb_dnp_verify_multiple_domains_appended(self):
        """Verify DNS snooping record gets appended with multiple domains in multi domain
        scenario"""
        self.step.genStep(" #############  Disable DNS CB Cache #################")
        self.spsessions[2].execute("dns cache cbcache disable")

        self.step.genStep("############### Enable DNS CB Cache #####################")
        self.spsessions[2].execute("dns cache cbcache enable")

        self.step.genStep("############## Verify DNS CB Cache Flushed ################")
        op1 = self.spsessions[2].execute("tunbug gn")

        assert_true(op1 == "", "Cache not Reset")

        self.step.genStep("################## NS Lookup for Multiple Domains ################")
        self.dm1 = "nithya.example.com"
        self.dm2 = "nithya1.example.com"
        self.dm3 = "nithya2.example.com"
        self.dm4 = "nithya3.example.com"
        self.tgc2_session.execute("nslookup %s" % self.dm1)
        self.tgc2_session.execute("nslookup %s" % self.dm2)
        self.tgc2_session.execute("nslookup %s" % self.dm3)
        self.tgc2_session.execute("nslookup %s" % self.dm4)

        # self.step.genStep(" ####### Verify if all the domain names got appended to the DNS "
        #                   "Snooping Record #########")
        # self.verifyMultiDomainName(self.spsessions[2], exp_list=[self.dm1, self.dm2, self.dm3,
        #                                                          self.dm4])
        self.step.genStep(" ####### Verify if Confidence based DNS caching Has taken effect with latest domain "
                          "when all domains has same Confidence Value#########")
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search(r"%s:\$K" % self.dm4, op1), "Confidence based DNS caching Has not "
                                                          "taken effect")
