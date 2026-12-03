import pytest
"""
test_vxoa_tc14_cb_dnp_verify_dns_cb_cache_with_segmentation
"""
import time
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp


pytestmark = [
    pytest.mark.systemtest_cb_domain_name_prioritization,
    pytest.mark.test_vxoa_tc14_cb_dnp_verify_dns_cb_cache_with_segmentation
]
class test_vxoa_tc14_cb_dnp_verify_dns_cb_cache_with_segmentation \
            (SystemConfidenceBasedDNSPrioritizationTemp, TestCase):
    """
    Verify Confidence based DNS caching with segmentation enabled. For overlapping destination IP
    author: Nithya Veluswamy
    Category/group: DNS
    Feature:Confidence Based Domsin Name Prioritization
    Supported version: <redacted-ip>

    Steps:
    1. Enable Segmentation & Add Segments 'Red & Blue'
    2. Verify Segemnts are created & Enable Subnet Sharing on all Segments
    3. Update Deployment Page & Put Lan2 interfaces on both ECVA & ECVC on Segment 'Blue'
    4. Enable DNS CB Cache & Flush DNS Cache
    5. Verify DNS Ccahe is flushed
    6. Perform NS Lookup for dm1,dm2
    7. Verify DNS Cache is populated as per Confidence Value '(','K'
    8. Send Curl request to dm1 from TGC2 to TGA2
    9. Verify First Packet Dst Domain is dm2 & Updated Dst Domain is dm1 in flow
    10. Update Deployment Page & Put Lan2 interfaces on both ECVA & ECVC on Segment 'Red'
    11. Create UDA with Domain Name dm1 & put Priority as 90
    12. Perform NS Lookup for dm1,dm2
    13. Verify if Confidence Value is 'Z' for dm1,'K' for dm2
    14. Send Curl Request to dm1 from TGC2 to TGA2
    15. Verify First Packet Dst Domain is dm1 & Updated Dst Domain is dm2 in flow
    16. Update Deployment Page & Put Lan2 interfaces on both ECVA & ECVC on Segment 'Blue'
    17. Send Curl Request to dm1 from TGC2 to TGA2
    18. Verify First Packet Dst Domain is dm2 & Updated Dst Domain is dm1 in flow
    """

    def test_vxoa_tc14_cb_dnp_verify_dns_cb_cache_with_segmentation(self):
        """Verify Confidence based DNS caching with segmentation enabled. For overlapping destination IP"""
        self.step.genStep("########### Enable Segmentation & Add Segments Red & Blue ##########")
        self.app_int = "lan2"
        self.add_segments(self.all_segments)
        self.step.genStep("############# Verify Segemnts are created #############")
        segments = self.get_segments()
        self.step.genStep("Available segments: %s" % segments)
        assert_true(all(seg in [seg_details['name'] for seg_details in segments] for seg in
                        self.all_segments), "Unable to find added segments")

        self.step.genStep("############# Enable Subnet Sharing on all Segments #############")
        self.enableSubnetSharing_vrf(self.sps, vrf="all")

        self.step.genStep("############# Update Deployment Page & Put Lan2 interfaces on both "
                          "ECVA & ECVC on Segment 'Blue' #############")
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.app_int],
                                           only_vrf_update=True, vrfs=['Blue'])
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.app_int],
                                           only_vrf_update=True, vrfs=['Blue'])

        self.dm1 = "try1.nithya.com"
        self.dm2 = "nithya1.example.com"

        time.sleep(10)

        self.step.genStep("########### Enable DNS CB Cache & Flush DNS Cache & Verify ###########")
        self.spsessions[2].execute("dns cache cbcache enable")
        self.spsessions[2].execute("dns cache flush")
        self.spsessions[2].execute("dns cache http enable")
        op1 = self.spsessions[2].execute("tunbug gn")

        assert_true(op1 == "", "Cache not Reset")

        time.sleep(50)
        self.step.genStep("############# Perform NS Lookup for dm1,dm2#############")
        self.step.genStep("############# Verify DNS Cache is populated as per Confidence Value ####"
                          "#########")
        ns_op1 = self.tgc2_session.execute("nslookup %s" % self.dm1)
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search("%s:\$\(" % self.dm1, op1), "Confidence based DNS caching Has "
                                                          "not taken effect")
        ns_op2 = self.tgc2_session.execute("nslookup %s" % self.dm2)
        self.step.genInfo("NS Lookup OutPUT: %s , %s" % (ns_op1, ns_op2))
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search("%s:\$K" % self.dm2, op1), "Confidence based DNS caching Has "
                                                         "not taken effect")

        self.step.genStep("############# Send Curl Request to dm1 from TGC2 to TGA2 #############")
        self.resetFlows()
        self.tgc2_session.execute("pkill curl")
        self.tgc2_session.execute("nohup curl --limit-rate 10 http://%s:80/test_huge_file > "
                                  "/dev/null &" % self.dm1)

        self.step.genStep("############# Verify Flow has dm2 in First Packet Dst Domain field"
                          " & dm1 in Updated Dst Domain #############")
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

        self.step.genStep("############# Update Deployment Page & Put Lan2 interfaces on both "
                          "ECVA & ECVC on Segment 'Red' #############")
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.app_int],
                                           only_vrf_update=True, vrfs=['Red'])
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.app_int],
                                           only_vrf_update=True, vrfs=['Red'])

        self.step.genStep("############# Create UDA with Domain Name dm1 & put Priority as 90 ##"
                          "###########")
        self.createDeleteDomainName(domain=self.dm1, uda_name="try1.nithya_UDA",
                                    descr="try1.nithya_UDA", priority=90,
                                    status=False, delete=False)

        self.step.genStep("############# Sleeping for 180 Sec #####################")
        time.sleep(180)

        self.step.genStep("Perform NS Lookup for dm1,dm2")
        self.step.genStep("############# Verify if Confidence Value is 'Z' for dm1,'K' for dm2 "
                          " #############")

        self.tgc2_session.execute("nslookup %s" % self.dm2)
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search("%s:\$K" % self.dm2, op1), "Confidence based DNS caching Has not "
                                                         "taken effect")

        self.tgc2_session.execute("nslookup %s" % self.dm1)
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search("%s:\$Z" % self.dm1, op1), "Confidence based DNS caching Has not "
                                                         "taken effect")

        self.step.genStep("############# Send PING Request to dm1 from TGC2 to TGA2 #############")
        self.resetFlows()

        self.tgc2_session.execute("pkill ping")
        self.tgc2_session.execute("nohup ping -c 10 %s > /dev/null &" % self.dm1)
        time.sleep(2)
        self.step.genStep("############# Verify First Packet Dst Domain is dm1 & Updated Dst "
                          "Domain is dm2 in flow #############")
        expected_flow_details2 = [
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
            expected_flow_details2 = [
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

        time.sleep(3)
        assert_true(self.verifyFlowDetail(src_ip=self.src_tg_ip, dst_ip=self.dest_tg_ip,
                                          sp=self.sp2, port=0,
                                          ended_flow=True, multiple_details=True,
                                          expected_flow_details=expected_flow_details2))
        self.tgc2_session.execute("pkill ping")

        self.step.genStep("############# Verify Flow has dm2 in First Packet Dst Domain field "
                          "& dm1 in Updated Dst Domain #############")
        assert_true(self.verifyFlowDetail(src_ip=self.src_tg_ip, dst_ip=self.dest_tg_ip,
                                          sp=self.sp2, port=80,
                                          ended_flow=True, multiple_details=True,
                                          expected_flow_details=expected_flow_details1))

    def tearDown_case(self):
        """ Testcase Teardown"""
        self.step.genStep("Teardown started")
        self.createDeleteDomainName(domain=self.dm1, uda_name="try1.nithya_UDA",
                                    descr="try1.nithya_UDA", priority=90,
                                    status=False, delete=True)
        self.step.genStep("############# Update Deployment Page & Put Lan2 interfaces on both "
                          "ECVA & ECVC on Segment 'Default' #############")
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.app_int],
                                           only_vrf_update=True, vrfs=['Default'])
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.app_int],
                                           only_vrf_update=True, vrfs=['Default'])
