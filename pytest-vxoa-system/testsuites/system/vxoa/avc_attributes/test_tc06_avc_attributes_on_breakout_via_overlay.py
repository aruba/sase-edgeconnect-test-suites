import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_avc_attributes_temp import SystemVxoaAVCAttributesTemp


pytestmark = [
    pytest.mark.systemtest_avc_attributes,
    pytest.mark.systemtest_avc_attributes_on_breakout_via_overlay
]
class TestsystemtestAVCAttributesOffice365BreakoutOverlay(
        SystemVxoaAVCAttributesTemp, TestCase):
    """
    VXOA-61106: VXOA-56272 Testcase for configure AVC Attributes in ACL -> Address Map.
    Description: Configure the 3 BIO with Diff Overlay ACL with  corresponding AVC Attributes and get the App corresponding IP range form the Application Defn, ping the IP and verfiy that
                  flow filter based on the ACL. Local breakout fron ECVA, Ping from tga.
    Supported Version: <redacted-ip>+
    Config: configure MS_category, MS Instance. proxy.
    Address Map: service_msinstance\":\\USGovDoD\",\"either_service_mscategory\":\"Allow\",\"either_service_proxy:0
    author: jkumar

    """

    def setUp(self):
        self.init()
        self.inet_ip = (lab_credentials.get('ip_2192'))
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.application_ip = self.drive_data['application_3_ip'][0]
        self.appName = "Office365Common"
        self.BIO = "AVC_Attributes"
        self.tunnel_ecva = "to_autovrf10-ecvb"
        self.appGroupName = "Microsoft"
        self.BIOdetail = {'name': self.BIO, 'wanPorts': {"primary": ["1"], "backup": [2]}, 'boostTraffic': True, 'zoneId': 0, 'overlayFallbackOption': '1', 'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"], "localBreakout": {"primary": ["2"], "backup": []}}, "match": {
            "overlayAcl": "{\"data\":{\"Overlay_AVC_Attributes\":{\"entry\":{\"1000\":{\"either_service\":\"Office365Common_Allow\",\"either_service_msinstance\":\"USGovDoD\",\"either_service_mscategory\":\"Allow\",\"either_service_proxy\":\"0\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(BIO=self.BIO)
        time.sleep(30)
        self.app1_sess = ApplianceSession(self.sp1)
        self.app2_sess = ApplianceSession(self.sp2)
        self.step.genInfo("Shutdown the wan1 on ECVA")
        self.app1_sess.execute("interface wan1 shutdown")
        self.step.genInfo("Add the default route on ECVB for local breakout")
        self.app2_sess.execute(
            ("subnet 0.0.0.0/0 nexthop %s metric 50") %
            self.inet_ip)
        time.sleep(60)

    def test_tc06_avc_attributes_on_breakout_via_overlay(self):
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

    def tearDown(self):
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.removeBIO()
        self.abortTraffic()
        self.app2_sess.execute(
            ("no subnet 0.0.0.0/0 nexthop %s ") %
            self.inet_ip)
        self.app1_sess.execute("no interface wan1 shutdown")
        self.app1_sess.execute("wr mem")
        self.app2_sess.execute("wr mem")
        self.app1_sess.close()
        self.app2_sess.close()
        if self.traffic_src_sess:
            self.traffic_src_sess.close()
