import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_avc_attributes_temp import SystemVxoaAVCAttributesTemp


pytestmark = [
    pytest.mark.systemtest_avc_attributes,
    pytest.mark.systemtest_avc_attributes_app_office365_china
]
class TestsystemtestAVCAttributesOffice365China(
        SystemVxoaAVCAttributesTemp, TestCase):
    """
    VXOA-61103:VXOA-56272 Testcase for configure AVC Attributes in ACL -> Address Map.
    Description: Configure the BIO with Overlay ACL with  corresponding AVC Attributes and get the App corresponding IP range form the Application Defn, ping the IP and verfiy that
                  flow filter based on the ACL. Local breakout fron ECVA, Ping from tga.
    Supported Version: <redacted-ip>+
    Config: configure MS_category, MS Instance. proxy.
    Address Map: service_msinstance\":\China\",\"either_service_mscategory\":\"Allow\",\"either_service_proxy:0
    author: jkumar

    """

    def setUp(self):
        self.init()
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(
            sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.application_ip = self.drive_data['application_12_ip'][0]
        self.appName = self.drive_data['application_12_ip'][1]
        self.BIO = self.drive_data['application_12_ip'][2]
        self.tunnel_ecva = self.drive_data['application_12_ip'][3]
        self.appGroupName = self.drive_data['application_12_ip'][4]
        self.BIOdetail = {'name': self.BIO, 'wanPorts': {"primary": ["1"], "backup": []}, 'boostTraffic': True, 'zoneId': 0, 'overlayFallbackOption': '1', 'internetPolicy': {"policyList": ["local_breakout"], "localBreakout": {"primary": ["2"], "backup": []}}, "match": {
            "overlayAcl": "{\"data\":{\"Overlay_AVC_Attributes\":{\"entry\":{\"1000\":{\"either_service\":\"Office365Common_Allow\",\"either_service_msinstance\":\"China\",\"either_service_mscategory\":\"Allow\",\"either_service_proxy\":\"0\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(BIO=self.BIO, sps=[self.sps[0]])

    def test_tc12_avc_attribute_app_office365_china(self):
        # self.ping_application(
        #     src_tgs_name=self.src_tg_name,
        #     src_tg_ip=self.src_tg_eth1_ip,
        #     application_ip=self.application_ip)
        # time.sleep(30)

        self.sendallTraffic(ping=False,url=self.application_ip,dst_type='internet',internet_ip=self.application_ip,src=self.src_tg_name,http=True,src_ip=self.src_tg_eth1_ip)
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

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.removeBIO()
        self.abortTraffic()
        if self.traffic_src_sess:
            self.traffic_src_sess.close()
