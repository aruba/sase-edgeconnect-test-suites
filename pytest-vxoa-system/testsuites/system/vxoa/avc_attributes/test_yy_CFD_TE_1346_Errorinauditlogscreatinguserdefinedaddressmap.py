import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_avc_attributes_temp import SystemVxoaAVCAttributesTemp


pytestmark = [
    pytest.mark.systemtest_avc_attributes,
    pytest.mark.test_yy_CFD_TE_1346_Errorinauditlogscreatinguserdefinedaddressmap
]
class test_yy_CFD_TE_1346_Errorinauditlogscreatinguserdefinedaddressmap(SystemVxoaAVCAttributesTemp, TestCase):
    """
    VXOA-xxxx: GMS-31222:Error seen in audit logs while creating user defined address map.
    Description: Create UDA Addres Map with AVC Attributes/IP Rang
    Supported Version: <redacted-ip>+
    author: Natasha

    """

    def setUp(self):
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(
            sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")

        #self.application_ip = self.drive_data['application_1_ip'][0]
        self.init()

        # creating UDA
        self.uda = self.drive_data['uda5']
        self.ip_start = self.uda[0]
        self.ip_end = self.uda[1]
        self.address_map_name = self.uda[2]

        self.ipIntelligenceConfig = {
            "appType": 4,
            "ip_start": self.iptoint(
                self.ip_start),
            "ip_end": self.iptoint(
                self.ip_end),
            "name": self.address_map_name,
            "description": "",
            "priority": 100,
            "country": "",
            "country_code": "",
            "org": "",
            "subattributes": "{\"msinstance\":\"\",\"mscategory\":\"\",\"proxy\":\"0\"}" }
        # create UDA
        self.createAddressMap()
        self.synchronizeApplianceConfiguration()
        time.sleep(240)
        self.appName = self.address_map_name
        self.BIO = "testol1"
        self.tunnel_ecva = self.drive_data['application_1_ip'][3]
        self.appGroupName = self.drive_data['application_1_ip'][4]
        self.BIOdetail ={'name': self.BIO, "wanPorts": {"primary": ["1"],"secondary": [],"backup": [],"multiCrossConnect": {}},
        'boostTraffic': False, 'zoneId': 0, 'overlayFallbackOption': '1', "internetPolicy": {"policyList": ["backhaul_via_overlay"],"localBreakout": {"primary": [],"backup": []},
        "pathLoad": 1,"serviceLevelObjective": 1,"brownoutLossThreshold": 0,"brownoutLatencyThreshold": 0,"brownoutJitterThreshold": 0,"bandwidthThreshold": 80,"excludeBrownoutLinks": False},
        "match": {"overlayAcl": "{\"data\":{\"Overlay_testol1\":{\"entry\":{\"1000\":{\"either_service\":\"test5\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(BIO=self.BIO, sps=[self.sps[0],self.sps[1]])

    def test_yy_CFD_TE_1346_Errorinauditlogscreatinguserdefinedaddressmap(self):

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
                                  'flow_field': 'Application',
                                  'value': "%s (address-map)" % self.appName}]
        assert_true(
            self.verifyFlowDetail(
                netpk=self.netpk1,
                src=self.src_tg_eth1_ip,
                dst=self.ip_start,
                protocol='icmp',
                multiple_details=True,
                expected_flow_details=expected_flow_details))

        self.label = "Merge IpIntelligence Data"
        assert_true(self.verify_audit_log(label=self.label))

    def verify_audit_log(self, **kwargs):
        """
        Verify the audit log
        """
        name = kwargs.get("action", 'Merge IpIntelligence Data')
        label = kwargs.get("label")
        i = 0
        status = False
        while i < 10:
            response = self.get_audit_log(duration=5+i)
            for entry in response:
                if entry["name"] == name:
                    if entry['description'] == 'Merge IpIntelligence Data':
                        value = entry['result']
                        # pattern = r'Details\:\sEndEntityProfile\s\[(.*)\]'
                        pattern = r'Data has been merged successfully'
                        if (re.search(pattern, value)) and (entry["taskStatus"] == "COMPLETED") and (entry['intTaskStatus'] == 2):
                            self.step.genInfo("Audit log verification for {} \'{}\' creation is "
                                              "success".format(name, label))
                            status = True
                            break
            if not status:
                i += 1
                self.step.genInfo("Retry:{} audit log verification.".format(i))
                time.sleep(5)
                continue
            break
        return status

    def get_audit_log(self, start_time=None, end_time=None, limit=100, log_level=1,duration=5):
        url = "action?startTime=%d&endTime=%d&limit=%d&logLevel=%d&&"
        if start_time == None and end_time == None:
            end_time = time.time()
            start_time = end_time - duration * 60
        result = getGmsRestSession(url % (start_time * 1000, end_time * 1000, limit, log_level))
        end_date_time = datetime.datetime.fromtimestamp(end_time).strftime("%Y-%m-%d %H:%M:%S")
        start_date_time = datetime.datetime.fromtimestamp(start_time).strftime("%Y-%m-%d %H:%M:%S")
        self.step.genInfo("Start Time:%s,End Time:%s" % (start_date_time,end_date_time))
        for log in result:
            self.step.genInfo(log)
        return result

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.removeBIO()
        self.deleteAppDefinition()
        self.abortTraffic()
        if self.traffic_src_sess:
            self.traffic_src_sess.close()
