import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_avc_attributes_temp import SystemVxoaAVCAttributesTemp


pytestmark = [
    pytest.mark.systemtest_avc_attributes,
    pytest.mark.systemtest_avc_attributes_3_bio_with_diff_config
]
class TestsystemtestAVCAttributes3BIOWithDiffConfig(
        SystemVxoaAVCAttributesTemp, TestCase):
    """
    VXOA-61105:VXOA-56272 Testcase for configure AVC Attributes in ACL -> Address Map.
    Description: Configure the BIO with Overlay ACL with  corresponding AVC Attributes and get the App corresponding IP range form the Application Defn, ping the IP and verfiy that
                  flow filter based on the ACL. Local breakout fron ECVA, Ping from tga.
    Supported Version: <redacted-ip>+
    Test Jira: VXOA-61105
    Config: configure MS_category, MS Instance. proxy.
    Address Map: service_msinstance\":\"USGovGCC\",\"either_service_mscategory\":\"Allow\",\"either_service_proxy:0
                 service_msinstance\":\"China\",\"either_service_mscategory\":\"Allow\",\"either_service_proxy:0
                 Skypeforbusiness:service_msinstance\":\"China\",\"either_service_mscategory\":\"Allow\",\"either_service_proxy:0
    author: jkumar

    """

    def __createBIO(self, BIOdetail=None):
        self.step.genStep("Creating overlays")
        if BIOdetail is None:
            BIOdetail = {
                'name': "Catchall", 'wanPorts': {
                    "primary": [
                        '1', '2'], "backup": []}, 'boostTraffic': True, 'zoneId': 0, 'overlayFallbackOption': '1', 'internetPolicy': {
                    "policyList": [
                        "backhaul_via_overlay", "local_breakout"], "localBreakout": {
                        "primary": ["2"], "backup": []}}, 'match': {
                    "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.gmsrest.addOverlay(BIOdetail)
        self.step.genInfo("Overlays created")

    def setUp(self):
        self.init()
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(
            sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.application_ip = self.drive_data['application_5_ip'][0]
        self.application_ip_1 = self.drive_data['application_5_ip'][1]
        self.application_ip_2 = self.drive_data['application_5_ip'][2]
        self.appName = "Office365Common"
        self.BIO = "AVC_Attributes"
        self.tunnel_ecva = "Passthrough_INET1_AVC_Attributes"
        self.appGroupName = "Microsoft"
        self.step.genInfo("Creating BIO %s" % self.BIO)
        self.BIOdetail = {'name': self.BIO, 'wanPorts': {"primary": ["1"], "backup": []}, 'boostTraffic': True, 'zoneId': 0, 'overlayFallbackOption': '1', 'internetPolicy': {"policyList": ["local_breakout"], "localBreakout": {"primary": ["2"], "backup": []}}, "match": {
            "overlayAcl": "{\"data\":{\"Overlay_AVC_Attributes\":{\"entry\":{\"1000\":{\"either_service\":\"Office365Common_Allow\",\"either_service_msinstance\":\"USGovDoD\",\"either_service_mscategory\":\"Allow\",\"either_service_proxy\":\"0\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(BIO=self.BIO)
        self.appName1 = "SkypeForBusiness"
        self.BIO_1 = "AVC_Attributes_1"
        self.tunnel_ecva_1 = "Passthrough_INET1_AVC_Attributes_1"
        self.step.genInfo("Creating BIO %s" % self.BIO_1)
        self.BIOdetail = {'name': self.BIO_1, 'wanPorts': {"primary": ["1"], "backup": ["2"]}, 'boostTraffic': True, 'zoneId': 0, 'overlayFallbackOption': '1', 'internetPolicy': {"policyList": ["local_breakout"], "localBreakout": {"primary": ["2"], "backup": []}}, "match": {
            "overlayAcl": "{\"data\":{\"Overlay_AVC_Attributes_1\":{\"entry\":{\"1000\":{\"either_service\":\"SkypeForBusiness_Optimize\",\"either_service_msinstance\":\"WorldWide\",\"either_service_proxy\":\"0\",\"either_service_mscategory\":\"Optimize\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.__createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(BIO=self.BIO_1)

        self.appName_2 = "SharePointOnline"
        self.BIO_2 = "AVC_Attributes_2"
        self.tunnel_ecva_2 = "Passthrough_INET1_AVC_Attributes_2"
        self.step.genInfo("Creating BIO %s" % self.BIO_2)
        self.BIOdetail = {'name': self.BIO_2, 'wanPorts': {"primary": ["1"], "backup": ["2"]}, 'boostTraffic': True, 'zoneId': 0, 'overlayFallbackOption': '1', 'internetPolicy': {"policyList": ["local_breakout"], "localBreakout": {"primary": ["2"], "backup": []}}, "match": {
            "overlayAcl": "{\"data\":{\"Overlay_AVC_Attributes_2\":{\"entry\":{\"1000\":{\"either_service\":\"SharePointOnline_Optimize\",\"either_service_msinstance\":\"WorldWide\",\"either_service_mscategory\":\"Optimize\",\"either_service_proxy\":\"0\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.__createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(BIO=self.BIO_2)

    def test_tc05_avc_attributes_3_bio_with_diff_config(self):
        time.sleep(30)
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

        # self.ping_application(
        #     src_tgs_name=self.src_tg_name,
        #     src_tg_ip=self.src_tg_eth1_ip,
        #     application_ip=self.application_ip_1)
        self.sendallTraffic(ping=False, url=self.application_ip_1, dst_type='internet', internet_ip=self.application_ip_1,
                            src=self.src_tg_name, http=True, src_ip=self.src_tg_eth1_ip)
        time.sleep(30)

        expected_flow_details = [{'section': 'General',
                                  'sub_section': 'Stats',
                                  'flow_field': 'Source IP',
                                  'value': self.src_tg_eth1_ip},
                                 {'section': 'General',
                                  'sub_section': 'Route',
                                  'flow_field': 'Tx Action',
                                  'value': self.tunnel_ecva_1},
                                 {'section': 'General',
                                  'sub_section': 'Route',
                                  'flow_field': 'Application',
                                  'value': "%s (address-map)" % self.appName1},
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
                dst=self.application_ip_1,
                protocol='tcp',
                multiple_details=True,
                expected_flow_details=expected_flow_details))

        # self.ping_application(
        #     src_tgs_name=self.src_tg_name,
        #     src_tg_ip=self.src_tg_eth1_ip,
        #     application_ip=self.application_ip_2)
        self.sendallTraffic(ping=False, url=self.application_ip_2, dst_type='internet', internet_ip=self.application_ip_2,
                            src=self.src_tg_name, http=True, src_ip=self.src_tg_eth1_ip)

        time.sleep(30)

        expected_flow_details = [{'section': 'General',
                                  'sub_section': 'Stats',
                                  'flow_field': 'Source IP',
                                  'value': self.src_tg_eth1_ip},
                                 {'section': 'General',
                                  'sub_section': 'Route',
                                  'flow_field': 'Tx Action',
                                  'value': self.tunnel_ecva_2},
                                 {'section': 'General',
                                  'sub_section': 'Route',
                                  'flow_field': 'Application',
                                  'value': "%s (address-map)" % self.appName_2},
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
                dst=self.application_ip_2,
                protocol='tcp',
                multiple_details=True,
                expected_flow_details=expected_flow_details))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.removeBIO()
        self.abortTraffic()
        if self.traffic_src_sess:
            self.traffic_src_sess.close()
