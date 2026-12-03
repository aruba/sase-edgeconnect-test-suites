import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_avc_attributes_temp import SystemVxoaAVCAttributesTemp


pytestmark = [
    pytest.mark.systemtest_avc_attributes,
    pytest.mark.test_tc11_avc_attributes_flow_matching_without_portal_connectivty
]
class TestsystemtestAVCAttributesFlowMatchWithoutPortal(
        SystemVxoaAVCAttributesTemp, TestCase):
    """
    VXOA-61111: VXOA-56272 Testcase for configure AVC Attributes in ACL -> Address Map.
    Description;Configure the OverlayACL with  AVC Attributes and get the App corresponding IP range form App def, ping the IP and verfiy that
                  flow filter based on the ACL.flow matching without portal connectivty.
    Supported Version: <redacted-ip>+
    Config: configure MS_category, MS Instance. proxy.
    Address Map: service_msinstance\":\"WorldWide\",\"either_service_mscategory\":\"Allow\",\"either_service_proxy:0
    author: jkumar

    """

    def setUp(self):
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(
            sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.application_ip = self.drive_data['application_1_ip'][0]
        self.init()
        self.appName = self.drive_data['application_1_ip'][1]
        self.BIO = self.drive_data['application_1_ip'][2]
        self.tunnel_ecva = self.drive_data['application_1_ip'][3]
        self.appGroupName = self.drive_data['application_1_ip'][4]
        self.BIOdetail = {'name': self.BIO, 'wanPorts': {"primary": [], "backup": []}, 'boostTraffic': True, 'zoneId': 0, 'overlayFallbackOption': '1', 'internetPolicy': {"policyList": ["local_breakout"], "localBreakout": {"primary": ["2"], "backup": []}}, "match": {
            "overlayAcl": "{\"data\":{\"Overlay_AVC_Attributes\":{\"entry\":{\"1000\":{\"either_service\":\"Office365Common_Allow\",\"either_service_msinstance\":\"WorldWide\",\"either_service_proxy\":\"0\",\"either_service_mscategory\":\"Allow\",\"either_service_proxy\":\"0\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(BIO=self.BIO, sps=[self.sps[0]])

        self.portal_disconnect = {
            "host": "portal.example.com",
            "port": 443,
            "registration": {
                "accountId": "",
                "account": "sqa_auto_vrf00",
                "key": "",
                "oldKey": "",
                "group": "Unassigned",
                "site": "Unassigned",
                "initiateTrustAccountId": "6188b605856770001a67d226"
            },
            "accountId": ""
        }

        self.portal_connect = {
            "host": "portal.example.com",
            "port": 443,
            "registration": {
                "accountId": "",
                "account": "sqa_auto_vrf10",
                "key": "",
                "oldKey": "",
                "group": "Unassigned",
                "site": "Unassigned",
                        "initiateTrustAccountId": "6188b605856770001a67d226"
            },
            "accountId": ""
        }

    def test_tc11_avc_attributes_flow_matching_without_portal_connectivty(
            self):
        postGmsRestSession(GmsRestURL.SPPORTAL_CONFIG, self.portal_disconnect)
        time.sleep(120)
        self.sendallTraffic(ping=False, url=self.application_ip, dst_type='internet', internet_ip=self.application_ip,
                            src=self.src_tg_name, http=True, src_ip=self.src_tg_eth1_ip)
        time.sleep(30)

        expected_flow_details = [{'section': 'General',
                                  'sub_section': 'Stats',
                                  'flow_field': 'Source IP',
                                  'value': self.src_tg_eth1_ip},
                                 {'section': 'General',
                                  'sub_section': 'Route',
                                  'flow_field': 'Tx Action',
                                  'value': self.tunnel_ecva},
                                 {'section': 'General',
                                  'sub_section': 'Route',
                                  'flow_field': 'Application',
                                  'value': "%s (address-map)" % self.appName},
                                 {'section': 'General',
                                  'sub_section': 'Route',
                                  'flow_field': 'Application Group',
                                  'value': self.appGroupName},
                                 {'section': 'General',
                                  'sub_section': 'Route',
                                  'flow_field': 'Internet flow',
                                  'value': 'Yes'}]
        assert_true(
            self.verifyFlowDetail(
                netpk=self.netpk1,
                src=self.src_tg_eth1_ip,
                dst=self.application_ip,
                protocol='tcp',
                multiple_details=True,
                expected_flow_details=expected_flow_details))
        postGmsRestSession(GmsRestURL.SPPORTAL_CONFIG, self.portal_connect)
        time.sleep(120)
        out = getGmsRestSession(GmsRestURL.SPPORTAL_REGISTRATION)
        assert_true(True == out["registered"])

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        postGmsRestSession(GmsRestURL.SPPORTAL_CONFIG, self.portal_connect)
        self.removeBIO()
        self.abortTraffic()
        if self.traffic_src_sess:
            self.traffic_src_sess.close()
