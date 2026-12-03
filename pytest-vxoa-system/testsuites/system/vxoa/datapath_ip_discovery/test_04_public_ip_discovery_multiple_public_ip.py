import pytest
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_ip_discovery_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_ip_discovery,
    pytest.mark.test_04_multiple_public_ip
]
class TestPublicIpDiscoveryMultipleIpsForPortal(SystemVxoaIpDiscoveryTemp, TestCase):
    """
    VXOA-56482: Testcase to verify that all the flows going to portal goes through to the same IP address and uses the built in policy, If there are multiple public IP addresses for portal,
    author: mchavda
    """
    def init(self):
        self.flow_count = None
        self.flow_index = 0
        self.overlay_id = None
        self.route_policy = False
        self.BIO6 = self.drive_data["BIO"][5]

    def test_04_multiple_public_ip(self):
        self.applyBIO(BIO=self.BIO2, sps=[self.sp1, self.sp2])
        self.applyBIO(BIO=self.BIO3, sps=[self.sp1, self.sp2])
        self.applyBIO(BIO=self.BIO4, sps=[self.sp1, self.sp2])
        self.applyBIO(BIO=self.BIO5, sps=[self.sp1, self.sp2])

        self.step.genStep("Create a BIO and Apply")
        data = {'name': "Portal_Traffic",
                'topology': {"topologyType": 2},
                 'wanPorts': {"primary": ['1', '2'], "backup": []},
                 'boostTraffic': False,
                 'zoneId': 0,
                 'overlayFallbackOption': '3',
                 'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                    "localBreakout": {"primary": [], "backup": []}},
                 'match': {
                     "overlayAcl": "{\"data\":{\"Overlay_Portal_Traffic\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=data)
        self.applyOverlayWithHub()

        self.step.genStep("Change the URL for portal on appliances")
        self.applianceOperationConfig(self.portal_host_alt, self.sp1)
        self.applianceOperationConfig(self.portal_host_alt, self.sp2)
        self.step.genStep("Sleep for 340 secs")
        for i in range(340):
            self.step.genInfo(i+1)
            time.sleep(1)
        self.step.genStep("Change the correct URL for portal on appliances")
        self.applianceOperationConfig(self.portal_host, self.sp1)
        self.applianceOperationConfig(self.portal_host, self.sp2)

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Map Name',
             'value': 'Built-in Policy'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Priority in Map',
             'value': '65508'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'pass-through-unshaped'
             },
            {'section': 'General',
             'sub_section': 'Stats',
             'flow_field': 'Active',
             'value': 'Yes'
             }
        ]

        self.step.genStep("# Verify flow details on SP1")
        sp1_wan0_flow_detail = self.checkFlowDetails(self.sp1, src_ip=self.drive_data["ecva-wan-ip"][0],
                                                 portal=self.portal_host, expected_flow=expected_flow_details)
        assert_true(sp1_wan0_flow_detail)
        sp1_wan3_flow_detail = self.checkFlowDetails(self.sp1, src_ip=self.drive_data["ecva-wan-ip"][1],
                                                 portal=self.portal_host, expected_flow=expected_flow_details)
        assert_true(sp1_wan3_flow_detail)
        sp1_wan15_flow_detail = self.checkFlowDetails(self.sp1, src_ip=self.drive_data["ecva-wan-ip"][2],
                                                  portal=self.portal_host, expected_flow=expected_flow_details)
        assert_true(sp1_wan15_flow_detail)
        self.step.genInfo("Cloud portal IP: {0}".format(sp1_wan0_flow_detail[0][16]))
        self.step.genInfo("Cloud portal IP: {0}".format(sp1_wan3_flow_detail[0][16]))
        self.step.genInfo("Cloud portal IP: {0}".format(sp1_wan15_flow_detail[0][16]))

        self.step.genStep("# Verify flow details on SP2")
        sp2_wan0_flow_detail = self.checkFlowDetails(self.sp2, src_ip=self.drive_data["ecvb-wan-ip"][0],
                                                 portal=self.portal_host, expected_flow=expected_flow_details)
        assert_true(sp2_wan0_flow_detail)
        sp2_wan3_flow_detail = self.checkFlowDetails(self.sp2, src_ip=self.drive_data["ecvb-wan-ip"][1],
                                                 portal=self.portal_host, expected_flow=expected_flow_details)
        assert_true(sp2_wan3_flow_detail)
        sp2_wan15_flow_detail = self.checkFlowDetails(self.sp2, src_ip=self.drive_data["ecvb-wan-ip"][2],
                                                  portal=self.portal_host, expected_flow=expected_flow_details)
        assert_true(sp2_wan15_flow_detail)

        self.step.genInfo("Cloud portal IP: {0}".format(sp2_wan0_flow_detail[0][16]))
        self.step.genInfo("Cloud portal IP: {0}".format(sp2_wan3_flow_detail[0][16]))
        self.step.genInfo("Cloud portal IP: {0}".format(sp2_wan15_flow_detail[0][16]))

        build_in_policy_portal = self.getBuiltInPolicy()
        self.step.genInfo("Flow portal IP: {0}".format(build_in_policy_portal[self.netpks[0]][0]['matchCriteria']['Dst IP']))
        self.step.genInfo(sp1_wan0_flow_detail[0][16])
        assert_true(sp1_wan0_flow_detail[0][16] in build_in_policy_portal[self.netpks[0]][0]['matchCriteria']['Dst IP'])
        self.step.genInfo("Flow portal IP: {0}".format(build_in_policy_portal[self.netpks[1]][0]['matchCriteria']['Dst IP']))
        self.step.genInfo(sp2_wan0_flow_detail[0][16])
        assert_true(sp2_wan0_flow_detail[0][16] in build_in_policy_portal[self.netpks[1]][0]['matchCriteria']['Dst IP'])
