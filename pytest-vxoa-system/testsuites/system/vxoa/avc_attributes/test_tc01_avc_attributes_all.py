import pytest
"""
test AVC Attributes
"""
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_avc_attributes_temp import SystemVxoaAVCAttributesTemp


pytestmark = [
    pytest.mark.systemtest_avc_attributes,
    pytest.mark.systemtest_avc_attributes_all
]
class TestsystemtestAVCAttributes(SystemVxoaAVCAttributesTemp, TestCase):
    """
    VXOA-61101: VXOA-56272Testcase for configure AVC Attributes in ACL -> Address Map.
    Description: Configure the BIO with Overlay ACL with  corresponding AVC Attributes and get the App corresponding IP range form the Application Defn, ping the IP and verfiy that
                  flow filter based on the ACL. Local breakout fron ECVA, Ping from tga.
    Supported Version: <redacted-ip>+
    config: Address Map ->service_msinstance\":\"WorldWide\",\"either_service_mscategory\":\"Allow\",\"either_service_proxy:0
    author: jkumar

    """

    def setUp(self):
        """
        setup
        """
        self.base_init()

        self.update_deployment_profile(
            sp=self.sps[0], all_update=False, label_update=True, interfaces=[
                "wan0", "wan1"], labels=[self.dep_labels[0], self.dep_labels[1]])
        self.update_deployment_profile(
            sp=self.sps[1], all_update=False, label_update=True, interfaces=[
                "wan0", "wan1"], labels=[self.dep_labels[0], self.dep_labels[1]])

        self.application_ip = self.drive_data['application_1_ip'][0]
        self.init()
        self.appname = self.drive_data['application_1_ip'][1]
        self.bio = self.drive_data['application_1_ip'][2]
        self.tunnel_ecva = self.drive_data['application_1_ip'][3]
        self.appgroupname = self.drive_data['application_1_ip'][4]
        self.biodetail = {'name': self.bio, 'wanPorts': {"primary": [], "backup": []}, 'boostTraffic': True, 'zoneId': 0, 'overlayFallbackOption': '1', 'internetPolicy': {"policyList": ["local_breakout"], "localBreakout": {"primary": ["2"], "backup": []}}, "match": {
            "overlayAcl": "{\"data\":{\"Overlay_AVC_Attributes\":{\"entry\":{\"1000\":{\"either_service\":\"Office365Common_Allow\",\"either_service_msinstance\":\"WorldWide\",\"either_service_mscategory\":\"Allow\",\"either_service_proxy\":\"0\",\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.step.genStep('GMS remove Apply Overlay')
        self.gmsrest.removeApplyOverlay()
        self.step.genStep('GMS remove Overlay')
        self.gmsrest.delOverlays()
        self.createBIO(BIOdetail=self.biodetail)
        self.applyBIO(BIO=self.bio, sps=[self.sps[0]])

    def test_tc01_systemtest_avc_attributes_all(self):
        """
          test steps
        """
        # self.ping_application(
        #     src_tgs_name=self.src_tg_name,
        #     src_tg_ip=self.src_tg_eth1_ip,
        #     application_ip=self.application_ip)
        self.sendallTraffic(ping=False, url=self.application_ip, dst_type='internet', internet_ip=self.application_ip,
                            src=self.src_tg_name, http=True, src_ip=self.src_tg_eth1_ip)

        time.sleep(30)

        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats',
             'flow_field': 'Source IP', 'value': self.src_tg_eth1_ip},
            {'section': 'General', 'sub_section': 'Route',
             'flow_field': 'Tx Action', 'value': self.tunnel_ecva},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application',
             'value': "%s (address-map)" % self.appname},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Application Group',
             'value': self.appgroupname},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow',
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
        """
        tear down the config
        """
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.removeBIO()
        self.abortTraffic()
        if self.traffic_src_sess:
            self.traffic_src_sess.close()
