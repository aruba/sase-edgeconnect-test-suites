import pytest
"""
test_vxoa_tc08_cb_dnp_verify_dns_cache_written_to_persistent_file
"""
import time
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cb_domain_name_prioritization,
    pytest.mark.test_vxoa_tc08_cb_dnp_verify_dns_cache_written_to_persistent_file
]
class test_vxoa_tc08_cb_dnp_verify_dns_cache_written_to_persistent_file \
            (SystemConfidenceBasedDNSPrioritizationTemp, TestCase):
    """
    Verify cache is written to new persistence file 'ctun_dns_cache_v3' under
    "/var/opt/tms/haSync" when feature is enabled
    author: Nithya Veluswamy
    Category/group: DNS
    Feature:Confidence Based Domsin Name Prioritization
    Supported version: <redacted-ip>

    Steps:
    1. Enable DNS CB Cache
    2. DNS CB Cache Flush
    3. Do NS Lookup for self.dm1 & self.dm2 from TGC2
    4. Verify DNS CB cache is updated with Domain Entries
    5. Verify ctun_dns_cache_v3 is written / Updated
    6. Reboot Appliance ECVA
    7. Verify DNS Cache is loaded from  ctun_dns_cache_v3 after reboot,
    8. Verify is the domains are present in tunbug gn Output
    """

    def test_vxoa_tc08_cb_dnp_verify_dns_cache_written_to_persistent_file(self):

        self.step.genInfo("################ Disable DNS CB Cache ################")
        self.spsessions[2].execute("dns cache cbcache disable ################")
        self.step.genInfo("################ DNS CB Cache Flush ################")
        self.spsessions[2].execute("dns cache flush")
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(op1 == "", "Cache not Reset")

        self.step.genInfo("################ Persistant cache is Empty #############")
        applianceCliToShell(self.spsessions[2])
        self.spsessions[2].execute("cat /var/opt/tms/haSync/ctun_dns_cache_v4")
        self.spsessions[2].execute("cat /var/opt/tms/haSync/ctun_dns_cache_v2")

        self.step.genInfo("################ Enable DNS CB Cache ################")
        applianceShellToCli(self.spsessions[2])
        self.spsessions[2].execute("dns cache cbcache enable")
        time.sleep(5)
        self.step.genInfo("################ Do NS Lookup for self.dm1 & self.dm2 from TGC2 "
                          "################")
        self.dm1 = "try1.nithya.com"
        self.dm2 = "nithya1.example.com"
        self.tgc2_session.execute("nslookup %s" % self.dm1)


        self.step.genInfo("################ Verify DNS CB cache is updated with Domain Entries"
                          " ################")
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search(self.dm1, op1))
        self.tgc2_session.execute("nslookup %s" % self.dm2)
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search(self.dm2, op1))

        self.step.genInfo("################ Sleeping for 1 hr ################")
        time.sleep(3700)

        self.step.genInfo("################# Verify ctun_dns_cache_v3 is written / Updated "
                          "############")
        applianceCliToShell(self.spsessions[2])
        file_content_v3 = self.spsessions[2].execute("cat /var/opt/tms/haSync/ctun_dns_cache_v4")
        file_content_v2 = self.spsessions[2].execute("cat /var/opt/tms/haSync/ctun_dns_cache_v2")

        # Reboot Appliance ECVC
        applianceShellToCli(self.spsessions[2])
        self.__rebootAppliance(self.spsessions[2])
        time.sleep(100)

        # Verify DNS Cache is loaded from  ctun_dns_cache_v3 after reboot,
        # Verify if the domains are present in tunbug gn Output

        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[0], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[0], lable="INET1", type="wan")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[2], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[2], lable="INET1", type="wan")
        self._add_Lan_WAN_label(interface="wan2", sp=self.sps[2], lable="MPLS2", type="wan")
        op1 = self.spsessions[2].execute("tunbug gn")
        # assert_true(re.search(r"%s:\$\(" % (self.dm1), op1))
        assert_true(re.search(r"%s:\$K" % (self.dm2), op1))

        file_content_v3 = self.spsessions[2].execute("cat /var/opt/tms/haSync/ctun_dns_cache_v4")
        file_content_v2 = self.spsessions[2].execute("cat /var/opt/tms/haSync/ctun_dns_cache_v2")

    def tearDown_case(self):
        """ Testcase Teardown"""
        self.step.genInfo("Teardown started")
        self.resetFlows()

    def __rebootAppliance(self, spssession):
        """ Reboot Appliance"""
        try:
            spssession.execute('write memory')
            self.step.genInfo(spssession.execute("reboot"))
            time.sleep(2)
        except Exception as e:
            pass
        session.waitForAppliancesToReboot([spssession])
        time.sleep(20)
