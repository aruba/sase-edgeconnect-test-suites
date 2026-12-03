import pytest
"""
test_vxoa_tc05_cb_dnp_verify_conf_value_change_without_affecting_existing_flows
"""
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cb_domain_name_prioritization,
    pytest.mark.test_vxoa_tc05_cb_dnp_verify_conf_value_change_without_affecting_existing_flows
]
class test_vxoa_tc05_cb_dnp_verify_conf_value_change_without_affecting_existing_flows(
    SystemConfidenceBasedDNSPrioritizationTemp, TestCase):
    """
    Verify confidence value for a domain can be changed in the application definition without
     effecting existing flows to the multi domain IP
    Verify flows to all the domains hosted on a multi domain IP are classified as per the highest
    domain confidence value available in the cache when they are running together or alone
    Verify flow details highlight existense of multiple domains on same IP in multidomain
    scenario using flags

    author: Nithya Veluswamy
    Category/group: DNS
    Feature:Confidence Based Domsin Name Prioritization
    Supported version: <redacted-ip>

    Steps:
    1. Disable DNS CB Cache
    2. Enable DNS CB Cache
    3. Verify DNS CB Cache Flushed
    4. Create UDA for domain self.dm1 with Confidence value 90
    4. Create UDA for domain self.dm2 with Confidence value 80
    5. Do NSlookup for self.dm1 & self.dm2
    6. Verify Confidence Value is 90 & 80 for self.dm1 & self.dm2
    7. Start curl request for self.dm1 from TGC2
    8. Flow must show self.dm1 in ip2 field or First Packet Dst Domain field
    9. Delete UDA with dm1 , now self.dm1 UDA Priority changes from 90 to 75
    10. Do NSlookup for self.dm1 & self.dm2 & Verify Confidence Value
    11. PING to self.dm1 from TGC2
    12. Verify the existing flow is not affected after priority change
    13. Verify Domain name self.dm1 is seen in the ping flow First packet Dst Domain field
    """

    def test_vxoa_tc05_cb_dnp_verify_conf_value_change_without_affecting_existing_flows(self):
        self.step.genStep("#################### Disable DNS CB Cache ####################")
        self.spsessions[2].execute("dns cache cbcache disable")
        self.step.genStep(" #################### Enable DNS CB Cache ####################")
        self.spsessions[2].execute("dns cache cbcache enable")
        self.step.genStep(" #################### Verify if DNS CB Cache is reset using tunbug gn"
                          "####################")
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(op1 == "", "Cache not Reset")
            
        self.step.genStep("#################### Create UDA for domain self.dm1 with Confidence "
                          "value 90 ###################")
        self.dm1 = "nithya1.example.com"
        self.dm2 = "nithya2.example.com"
        self.createDeleteDomainName(domain=self.dm1, uda_name="try_nithya_UDA",
                                    descr="try_nithya_uda", priority=90, status=False, delete=False)
        self.step.genStep("#################### Create UDA for domain self.dm2 with Confidence value "
                          "80 ###################")
        self.createDeleteDomainName(domain=self.dm2, uda_name="try_nithya_UDA",
                                    descr="try_nithya_uda", priority=80, status=False, delete=False)
        time.sleep(100)
        self.step.genStep("#################### Do NSlookup for self.dm2 ####"
                          "################")
        self.tgc2_session.execute("nslookup %s" % self.dm2)
        self.step.genStep(" #################### Verify Confidence Value is 80 for "
                          " self.dm2 #######")
        self.verifyConfidenceValue(self.spsessions[2], domain_name=self.dm2, exp_conf_value=80)

        self.step.genStep("#################### Do NSlookup for self.dm1 ####"
                          "################")
        self.tgc2_session.execute("nslookup %s" % self.dm1)
        self.step.genStep(" #################### Verify Confidence Value is 90 for "
                          "self.dm1  #######")
        self.verifyConfidenceValue(self.spsessions[2], domain_name=self.dm1, exp_conf_value=90)


        self.step.genStep("#################### Start curl request for self.dm1 from TGC2 ########"
                          "##########")
        self.tgc2_session.execute("nohup curl http://%s:80/test_huge_file >/dev/null &" % self.dm1)
        self.step.genStep("#################### Verify Flow has self.dm1(nithya1.example.com)"
                          " in ip2 field or First Packet Dst Domain field ####################")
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
                 }
                # {'section': 'AVC/DNS',
                #  'sub_section': 'DNS',
                #  'flow_field': 'Multiple domains found',
                #  'value': 'yes'
                #  }
            ]
        assert_true(self.verifyFlowDetail(src_ip=self.src_tg_ip, dst_ip=self.dest_tg_ip,
                                          sp=self.sp2, port=80, ended_flow=False,
                                          multiple_details=True,
                                          expected_flow_details=expected_flow_details1))

        self.step.genStep(" #################### Delete %s UDA ####################" % self.dm1)
        self.createDeleteDomainName(domain=self.dm1, uda_name="try_nithya_UDA",
                                    descr="try_nithya_uda", priority=90, status=False, delete=True)

        time.sleep(100)
        self.step.genStep("#################### Do NSlookup for self.dm1 & self.dm2 & "
                          "Verify Confidence Value ########")
        self.tgc2_session.execute("nslookup %s" % self.dm1)
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search("%s:\$K" % self.dm1, op1), "Confidence based DNS caching Has not"
                                                         " taken effect")

        self.tgc2_session.execute("nslookup %s" % self.dm2)
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search("%s:\$P" % self.dm2, op1), "Confidence based DNS caching Has not"
                                                         " taken effect")

        self.step.genStep("#################### PING to self.dm1 from TGC2 ####################")
        self.tgc2_session.execute("nohup ping -c 10 %s > /dev/null &" % self.dm1)

        expected_flow_details2 = [
            {'section': 'AVC/DNS',
             'sub_section': 'DNS',
             'flow_field': 'First Packet Dst Domain',
             'value': self.dm2 + " (DNS snooped)"
             }
            # },
            # {'section': 'AVC/DNS',
            #  'sub_section': 'DNS',
            #  'flow_field': 'Multiple domains found',
            #  'value': 'yes'
            #  }
        ]
        if self.beyond9520:
            expected_flow_details2 = [
                {'section': 'AVC/DNS',
                 'sub_section': 'DNS',
                 'flow_field': 'First Packet Dst Domain',
                 'value': self.dm2
                 }
                # },
                # {'section': 'AVC/DNS',
                #  'sub_section': 'DNS',
                #  'flow_field': 'Multiple domains found',
                #  'value': 'yes'
                #  }
            ]
        self.step.genStep("#################### Verify Domain name %s is seen in the Fisrt Packet "
                          "Dst Domain field in Flow ####################" % self.dm2)
        assert_true(self.verifyFlowDetail(src_ip=self.src_tg_ip, dst_ip=self.dest_tg_ip,
                                          sp=self.sp2, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details2))

        self.step.genStep("#################### Verify the existing flow is not affected after priority change "
                          "#################### ")
        assert_true(self.verifyFlowDetail(src_ip=self.src_tg_ip, dst_ip=self.dest_tg_ip,
                                          sp=self.sp2, port=80, multiple_details=True,
                                          expected_flow_details=expected_flow_details1))

    def tearDown_case(self):
        self.step.genInfo("#################### Teardown started ####################")
        self.dm1 = "nithya1.example.com"
        self.dm2 = "nithya2.example.com"
        try:
            self.tgc2_session.execute("killall -9 ping")
            self.tgc2_session.execute("pkill curl")

            self.step.genStep("#################### Delete UDA's ####################")
            self.createDeleteDomainName(domain=self.dm1, uda_name="try_nithya_UDA",
                                        descr="try_nithya_uda", priority=60,
                                        status=False, delete=True)
            self.createDeleteDomainName(domain=self.dm2, uda_name="try_nithya_UDA",
                                        descr="try_nithya_uda", priority=80,
                                        status=False, delete=True)
        except:
            pass
