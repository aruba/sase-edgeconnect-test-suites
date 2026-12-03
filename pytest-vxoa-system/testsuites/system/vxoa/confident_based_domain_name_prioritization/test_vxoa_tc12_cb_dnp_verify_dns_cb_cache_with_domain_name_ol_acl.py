import pytest
"""
test_vxoa_tc12_cb_dnp_verify_dns_cb_cache_with_domain_name_ol_acl
"""
import time
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_cb_domain_name_prioritization,
    pytest.mark.test_vxoa_tc12_cb_dnp_verify_dns_cb_cache_with_domain_name_ol_acl
]
class test_vxoa_tc12_cb_dnp_verify_dns_cb_cache_with_domain_name_ol_acl\
            (SystemConfidenceBasedDNSPrioritizationTemp, TestCase):
    """
    Verify Confidence based DNS caching when domain is used as an ACL key in Overlay ACLs
    Verify by changing Confidence value of domain used as an ACL key in Overlay ACLs when
    flow is active and new flow
     is started to another domain that has higher confidence
    author: Nithya Veluswamy
    Category/group: DNS
    Feature:Confidence Based Domsin Name Prioritization
    Supported version: <redacted-ip>

    Steps:
    1. Enable DNS CB Cache & Flush DNS Cache
    2. Verify DNS Ccahe is flushed
    3. Perform NS Lookup for dm1,dm2.& dm3
    4. Configure Overlay ACL with dm1 as ACL Key
    5. Verify DNS Cache is populated as per Confidence Value
    6. Ping to dm2 from TGC2 to TGA2
    7. Verify First Packet Dst Domain is dm1 in flow
    8. Remove Overlay ACL from BIO
    9. Verify if Confidence Value is reverted back
    """

    def test_vxoa_tc12_cb_dnp_verify_dns_cb_cache_with_domain_name_ol_acl(self):
        """"
        Verify Confidence based DNS caching when domain is used as an ACL key in Overlay ACLs
        Verify by changing Confidence value of domain used as an ACL key in Overlay ACLs when
        flow is active and new flow is started to another domain that has higher confidence
        """
        self.step.genStep("########## Enable DNS CB Cache ##########")
        self.spsessions[2].execute("dns cache cbcache enable")
        self.spsessions[2].execute("dns cache flush")

        self.step.genStep("##########  Verify DNS Cache is flushed ##########")
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(op1 == "", "Cache not Reset")

        dm1 = "try1.nithya.com"
        dm2 = "nithya1.example.com"
        dm3 = "try2.nithya.com"

        self.step.genStep("############ Configure Overlay ACL with dm1 as ACL Key "
                          "############")

        self.put_data = \
            {'1': {'0': {'name': 'Catchall', 'id': 1,
                         'topology': {'topologyType': 1, 'hubs': [], 'useRegions': 'false', 'externalHubs': []},
                         'match': {
                             'overlayAcl': '{"data":{"Overlay_Catchall":{"entry":{"1000":{"permit":true,"comment":""},'
                                           '"1010":{"either_dns":"try1.nithya.com","permit":true,"comment":""}}}},'
                                           '"options":{"merge":true,"delDependent":true}}'},
                         'brownoutThresholds': {'loss': 0, 'latency': 0, 'jitter': 0},
                         'wanPorts': {'primary': ['1', '2'], 'secondary': [], 'backup': [], 'multiCrossConnect': {}},
                         'bondingPolicy': 1, 'useBackupOnBrownout': 'false', 'pathLoading': 3, 'minFecPercentage': 100,
                         'maxFecPercentage': 100, 'disqualifyBehavior': 1, 'linkReorderFrequency': 2, 'minPOCWait': 5,
                         'maxPOCWait': 100, 'fecWaitTime': 2,
                         'wanLabelMap': {'1': {'priority': 0, 'cost': 0, 'boundaryBehavior': 1},
                                         '2': {'priority': 0, 'cost': 0, 'boundaryBehavior': 1}}, 'trafficClass': '1',
                         'tunnelUsagePolicy': {'1': {'condition': 1, 'links': ['1-1', '2-2']},
                                               '2': {'condition': 2, 'links': ['1-1', '2-2']}}, 'boostTraffic': 'true',
                         'overlayFallbackOption': '1', 'lanDscp': 'trust-lan', 'wanDscp': 'trust-lan',
                         'internetPolicy': {'policyList': ['backhaul_via_overlay', 'local_breakout'],
                                            'localBreakout': {'primary': ['2'], 'backup': []}, 'pathLoad': 1,
                                            'serviceLevelObjective': 1, 'brownoutLossThreshold': 0,
                                            'brownoutLatencyThreshold': 0, 'brownoutJitterThreshold': 0,
                                            'bandwidthThreshold': 80, 'excludeBrownoutLinks': 'false'}, 'zoneId': 0}}}
        self.step.genInfo("OVERLAY CONFIG data : %s" % self.put_data)
        putGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_REGION, self.put_data)

        self.rem_data = \
            {'1': {'0': {'name': 'Catchall', 'id': 1,
                         'topology': {'topologyType': 1, 'hubs': [], 'useRegions': 'false', 'externalHubs': []},
                         'match': {
                             'overlayAcl': '{"data":{"Overlay_Catchall":{"entry":{"1000":'
                                           '{"permit":true,"comment":""}}}},"options":{"merge":true,"delDependent":true}}'},
                         'brownoutThresholds': {'loss': 0, 'latency': 0, 'jitter': 0},
                         'wanPorts': {'primary': ['1', '2'], 'secondary': [], 'backup': [],
                                      'multiCrossConnect': {}},
                         'bondingPolicy': 1, 'useBackupOnBrownout': 'false', 'pathLoading': 3,
                         'minFecPercentage': 100,
                         'maxFecPercentage': 100, 'disqualifyBehavior': 1, 'linkReorderFrequency': 2,
                         'minPOCWait': 5,
                         'maxPOCWait': 100, 'fecWaitTime': 2,
                         'wanLabelMap': {'1': {'priority': 0, 'cost': 0, 'boundaryBehavior': 1},
                                         '2': {'priority': 0, 'cost': 0, 'boundaryBehavior': 1}},
                         'trafficClass': '1',
                         'tunnelUsagePolicy': {'1': {'condition': 1, 'links': ['1-1', '2-2']},
                                               '2': {'condition': 2, 'links': ['1-1', '2-2']}},
                         'boostTraffic': 'true',
                         'overlayFallbackOption': '1', 'lanDscp': 'trust-lan', 'wanDscp': 'trust-lan',
                         'internetPolicy': {'policyList': ['backhaul_via_overlay', 'local_breakout'],
                                            'localBreakout': {'primary': ['2'], 'backup': []}, 'pathLoad': 1,
                                            'serviceLevelObjective': 1, 'brownoutLossThreshold': 0,
                                            'brownoutLatencyThreshold': 0, 'brownoutJitterThreshold': 0,
                                            'bandwidthThreshold': 80, 'excludeBrownoutLinks': 'false'},
                         'zoneId': 0}}}
        self.step.genStep("########## Sleeping 120 Sec ############")
        time.sleep(60)

        self.step.genStep("########## Perform NS Lookup for dm1,dm2 & dm3 ##########")
        self.step.genStep("########## Verify DNS Cache is populated as per Confidence Value ##"
                          "#######")

        self.tgc2_session.execute("nslookup %s" % dm3)
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search("%s:\$\(" % dm3, op1), "Confidence based DNS caching Has "
                                                     "not taken effect")

        self.tgc2_session.execute("nslookup %s" % dm2)
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search("%s:\$K" % dm2, op1), "Confidence based DNS caching Has "
                                                    "not taken effect")

        self.tgc2_session.execute("nslookup %s" % dm1)
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search("%s:\$P" % dm1, op1), "Confidence based DNS caching Has "
                                                    "not taken effect")

        self.step.genStep(" ########## Send Curl Request to dm1 from TGC2 to TGA2 ##########")
        self.resetFlows()
        self.tgs = createSpecificTgInfos(["TGA2", "TGC2"], 'full')
        self.tgc2_session = self.tgs[1]['tgsess']
        self.tgc2_session.execute("pkill curl")
        self.tgc2_session.execute("nohup curl --limit-rate 10 http://%s:80/test_huge_file > "
                                  "/dev/null &" % dm1)

        self.step.genStep("############## Verify Flow has dm1 in First Packet Dst Domain field "
                          "##########")
        expected_flow_details1 = [
            {'section': 'AVC/DNS',
             'sub_section': 'DNS',
             'flow_field': 'First Packet Dst Domain',
             'value': dm1 + " (DNS snooped)"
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
                 'value': dm1
                #  },
                # {'section': 'AVC/DNS',
                #  'sub_section': 'DNS',
                #  'flow_field': 'Multiple domains found',
                #  'value': 'yes'
                 }
            ]

        assert_true(self.verifyFlowDetail(src_ip=self.src_tg_ip, dst_ip=self.dest_tg_ip,
                                          sp=self.sp2, port=80,
                                          ended_flow=False, multiple_details=True,
                                          expected_flow_details=expected_flow_details1))

        self.step.genStep("############ Removing Overlay ACL from BIO ############")

        putGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_REGION, self.rem_data)
        time.sleep(100)

        self.step.genStep("########## Perform NS Lookup for dm1,dm2 & dm3 ##########")
        self.tgc2_session.execute("nslookup %s" % dm1)
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search("%s:\$\(" % dm1, op1), "Confidence based DNS caching Has "
                                                     "not taken effect")

        self.tgc2_session.execute("nslookup %s" % dm2)
        op1 = self.spsessions[2].execute("tunbug gn")
        assert_true(re.search("%s:\$K" % dm2, op1), "Confidence based DNS caching Has "
                                                    "not taken effect")
        self.tgc2_session.execute("nslookup %s" % dm3)
        op1 = self.spsessions[2].execute("tunbug gn")
        self.step.genStep("########### Verify if Confidence Values are reverted back "
                          "##########")
        op1 = self.spsessions[2].execute("tunbug gn")
        # assert_true(re.search("%s:\$\(" % dm3, op1), "Confidence based DNS caching Has "
        #                                              "not taken effect")

        self.step.genStep(" ########## Ping to dm1 from TGC2 to TGA2 ##########")
        # self.resetFlows()
        # self.tgs = createSpecificTgInfos(["TGA2", "TGC2"], 'full')
        # self.tgc2_session = self.tgs[1]['tgsess']
        self.tgc2_session.execute("pkill ping")
        self.tgc2_session.execute("nohup ping -c 10 %s > /dev/null &" % dm1)

        self.step.genStep("############## Verify Flow has dm1 in First Packet Dst "
                          "Domain field ##########")
        expected_flow_details2 = [
            {'section': 'AVC/DNS',
             'sub_section': 'DNS',
             'flow_field': 'First Packet Dst Domain',
             'value': dm2 + " (DNS snooped)"
            #  },
            # {'section': 'AVC/DNS',
            #  'sub_section': 'DNS',
            #  'flow_field': 'Multiple domains found',
            #  'value': 'yes'
             }
        ]

        if self.beyond9520:
            expected_flow_details2 = [
                {'section': 'AVC/DNS',
                 'sub_section': 'DNS',
                 'flow_field': 'First Packet Dst Domain',
                 'value': dm2
                #  },
                # {'section': 'AVC/DNS',
                #  'sub_section': 'DNS',
                #  'flow_field': 'Multiple domains found',
                #  'value': 'yes'
                 }
            ]

        assert_true(self.verifyFlowDetail(src_ip=self.src_tg_ip, dst_ip=self.dest_tg_ip,
                                          sp=self.sp2, port=0,
                                          ended_flow=True, multiple_details=True,
                                          expected_flow_details=expected_flow_details2))

        self.step.genStep("############### Verify if existing flow is not affected on deleting "
                          "Overlay ACL & Confidence Value change ##################")
        assert_true(self.verifyFlowDetail(src_ip=self.src_tg_ip, dst_ip=self.dest_tg_ip,
                                          sp=self.sp2, port=80,
                                          ended_flow=False, multiple_details=True,
                                          expected_flow_details=expected_flow_details1))
        self.tgc2_session.execute("pkill curl")
        self.tgc2_session.execute("pkill ping")


    def tearDown_case(self):
        """ Testcase Teardown"""
        self.step.genInfo("Teardown started")
        self.step.genStep("############ Removing Overlay from BIO ############")
        putGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_REGION, self.rem_data)
