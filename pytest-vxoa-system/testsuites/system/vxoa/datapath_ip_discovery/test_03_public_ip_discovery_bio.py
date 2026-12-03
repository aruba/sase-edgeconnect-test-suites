import pytest
import lab_credentials
from api.common.apmgm_dependency import *
import appliancehelper
import boto3
#import requests
from templates.vxoa.system_vxoa_ip_discovery_temp import *

pytestmark = [
    pytest.mark.system_test_vxoa_ip_discovery,
    pytest.mark.test_03_public_ip_discovery_bio
]
class TestPublicIpDiscoveryWithBioBackhaulHub(SystemVxoaIpDiscoveryTemp, TestCase):
    """
    VXOA-56486: Testcase to create a BIO to match all the traffic and backhaul it to hub. Verify that the portal flows are not matching this BIO
    author: mchavda
    """
    def test_03_public_ip_discovery_bio(self):
        self.applyBIO(BIO=self.BIO2, sps=[self.sp1, self.sp2])
        self.applyBIO(BIO=self.BIO3, sps=[self.sp1, self.sp2])
        self.applyBIO(BIO=self.BIO4, sps=[self.sp1, self.sp2])
        self.applyBIO(BIO=self.BIO5, sps=[self.sp1, self.sp2])

        self.step.genStep("Create a BIO and Apply")
        data = {
            "name": "Portal_Traffic",
            "topology": {"topologyType": 2,
                         "hubs": [],
                         "useRegions": False,
                         "externalHubs": []
                         },
            "match": {
                "overlayAcl": "{\"data\":{\"Overlay_Portal_Traffic\":{\"entry\":{\"1000\":{\"either_dns\":\"" + lab_credentials.get('portal_host') + "\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"
            },
            "wanPorts": {
                "primary": ["1", "2"],
                "backup": [],
                "multiCrossConnect": {},
                "secondary": []
            },
            "internetPolicy": {
                "policyList": ["backhaul_via_overlay"],
                "localBreakout": {
                    "primary": [],
                    "backup": []
                }
            }
        }
        self.createBIO(BIOdetail=data)
        self.applyOverlayWithHub()

        self.step.genStep("Change the URL for portal on appliances")
        self.applianceOperationConfig(self.portal_host_alt, self.sp1)
        self.applianceOperationConfig(self.portal_host_alt, self.sp2)
        self.step.genStep("Sleep for 340 secs")
        for i in range(340):
            self.step.genInfo(i + 1)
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
             'sub_section': 'Route',
             'flow_field': 'Rx Action',
             'value': 'pass-through-unshaped'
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

