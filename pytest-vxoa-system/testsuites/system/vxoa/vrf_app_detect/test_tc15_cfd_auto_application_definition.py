import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vrf_app_detect,
    pytest.mark.test_tc15_CFD_automation_application_definistion
]
class TestVrfApplicationDefinitionCFDs(SystemVxoaVrfAppDetectTemp, TestCase):
    """
    CFD automation related to application definition.
    TE-933 Two important application definition / respective port aren't present in application definition
    TE-934 Update SaaS Application Definitions for 8x8
    TE-936 Webex subnet needs to updated in the dataset
    author: Daneswari
    """

    def init(self):
        pass

    def test_tc15_te_933(self):
        application_def = getGmsRestSession(GmsRestURL.SPPORTAL_PORTPROTOCOL_CLASSIFICATION)
        # application_def['portProtocolWithPriority']['2598'] name should be 'Citrix-cgp'
        # application_def['portProtocolWithPriority']['9100']
        # name should be 'Printer_pdl'
        req_data = {"2598": "Citrix-cgp", "9100": "Printer_pdl"}
        for port, app_name in req_data.items():
            assert_true(len(application_def["portProtocolWithPriority"][port]) == 2)
            for each_potocol in application_def["portProtocolWithPriority"][port]:
                assert_equal(each_potocol['name'], app_name, "application name should be " + str(app_name))
    def test_tc16_te_934(self):
        dest_ip = (lab_credentials.get('ip_2848'))
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Application',
             'value': "8X8 (address-map)"
             }]
        self.sendallTraffic(src=self.traffic_src[1], dst_type='internet', wget=True, url=dest_ip)
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip[1], dst_ip=dest_ip, sp=self.sp1, port=80,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        #<redacted-ip>
        dest_ip = (lab_credentials.get('ip_2820'))
        self.sendallTraffic(src=self.traffic_src[1], dst_type='internet', wget=True, url=dest_ip)
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip[1], dst_ip=dest_ip, sp=self.sp1, port=80,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
    def test_tc17_te_936(self):

        ip_relatedto_webex = (lab_credentials.get('ip_2879'))
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Application',
             'value': "WebEx (address-map)"
             }]
        self.sendallTraffic(src=self.traffic_src[1], dst_type='internet', wget=True, url=ip_relatedto_webex)
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip[1], dst_ip=ip_relatedto_webex, sp=self.sp1, port=80,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
