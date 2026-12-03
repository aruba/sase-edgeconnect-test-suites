import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_avc_attributes_temp import SystemVxoaAVCAttributesTemp


pytestmark = [
    pytest.mark.systemtest_avc_attributes,
    pytest.mark.systemtest_avc_attributes_uda_07
]
class TestsystemtestAVCAttributesUDA07(SystemVxoaAVCAttributesTemp, TestCase):
    """
    VXOA-61106: VXOA-56272 Testcase for configure AVC Attributes in ACL -> Address Map.
    Description: Create UDA->Addres Map with AVC Attributes/IP Range, Configure the OverlayACL with  AVC Attributes and get the App corresponding IP range form the UDA Addres Map, ping the IP and verfiy that
                  flow filter based on the ACL.
    Supported Version: <redacted-ip>+
    Config: configure MS_category, MS Instance. proxy.
    UDA Address Map: service_msinstance\":\\USGCC\",\"either_service_mscategory\":\"Optimize\",\"either_service_proxy:0
    author: jkumar

    """

    def setUp(self):
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(
            sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        #self.application_ip = self.drive_data['application_1_ip'][0]
        self.init()
        # creating UDA
        self.uda = self.drive_data['uda1']
        self.ip_start = self.uda[0]
        self.ip_end = self.uda[1]
        self.address_map_name = self.uda[2]
        beyond9600 = compareApplianceVersion(self.spsession['autovrf10-ecva'], "9.6.0")
        if beyond9600:
            self.address_map_desc = None
            self.country = None
            self.country_code = None
            self.org = None
        else:
            self.address_map_desc = ""
            self.country = ""
            self.country_code = ""
            self.org = ""
        self.msinstance = self.uda[6]
        self.mscategory = self.uda[7]
        self.ipIntelligenceConfig = {
            "ip_start": self.iptoint(
                self.ip_start),
            "ip_end": self.iptoint(
                self.ip_end),
            "name": self.address_map_name,
            "description": self.address_map_desc,
            "priority": 99,
            "country": self.country,
            "country_code": self.country_code,
            "org": self.org,
            "subattributes": "{\"msinstance\":\"%s\",\"mscategory\":\"%s\",\"proxy\":\"0\"}" %
            (self.msinstance,
             self.mscategory)}
        # create UDA
        self.createAddressMap()
        self.synchronizeApplianceConfiguration()
        time.sleep(240)
        self.appName = self.address_map_name
        self.BIO = self.drive_data['application_1_ip'][2]
        self.tunnel_ecva = self.drive_data['application_1_ip'][3]
        self.appGroupName = self.drive_data['application_1_ip'][4]
        self.BIOdetail = {'name': self.BIO, 'wanPorts': {"primary": [], "backup": []}, 'boostTraffic': True, 'zoneId': 0, 'overlayFallbackOption': '1', 'internetPolicy': {"policyList": ["local_breakout"], "localBreakout": {"primary": ["2"], "backup": []}}, "match": {
            "overlayAcl": "{\"data\":{\"Overlay_AVC_Attributes\":{\"entry\":{\"1000\":{\"either_service\":\"SkypeForBusiness1\",\"either_service_msinstance\":\"USGCC\",\"either_service_mscategory\":\"Optimize\",\"either_service_proxy\":\"0\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(BIO=self.BIO, sps=[self.sps[0]])

    def test_tc07_avc_attributes_on_uda(self):
        time.sleep(30)
        self.ping_application(
            src_tgs_name=self.src_tg_name,
            src_tg_ip=self.src_tg_eth1_ip,
            application_ip=self.ip_start)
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
                                  'flow_field': 'Internet flow',
                                  'value': 'Yes'}]
        assert_true(
            self.verifyFlowDetail(
                netpk=self.netpk1,
                src=self.src_tg_eth1_ip,
                dst=self.ip_start,
                protocol='icmp',
                multiple_details=True,
                expected_flow_details=expected_flow_details))

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.removeBIO()
        self.deleteAppDefinition()
        self.abortTraffic()
        if self.traffic_src_sess:
            self.traffic_src_sess.close()
