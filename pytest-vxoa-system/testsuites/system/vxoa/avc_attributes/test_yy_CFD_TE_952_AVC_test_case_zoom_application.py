import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_avc_attributes_temp import SystemVxoaAVCAttributesTemp


pytestmark = [
    pytest.mark.systemtest_avc_attributes,
    pytest.mark.test_yy_CFD_TE_952,
    pytest.mark.test_yy_CFD_TE_952_AVC_test_case_zoom
]
class TestsystemtestAVCAttributesTE952Zoom(SystemVxoaAVCAttributesTemp, TestCase):
    """
    VXOA-62770: TE-952 AVC test cases to be covered.
    Description:<redacted-ip>/16 should be added to AVC Dataset for zoom application.
    Supported Version: All
    Config: Search the AVC Data and verfiy the results.
    author: jkumar

    Steps:
    1. Search the App defn with the keyword.
    2. Verfiy the result for required data.
    3. send the icmp flow and verfiy floe details.



    """
    def setUp(self):
        self.init()

    def test_yy_CFD_TE_952_AVC_test_case_zoom(self):
        self.step.genStep((lab_credentials.get('ip_2880') + "/16 should be added to AVC Dataset for zoom application"))
        ip1 = self.drive_data['zoom'][0]
        flag = 0
        var = self.drive_data['zoom'][2]
        app_ip = self.drive_data['zoom'][1]
        end_time = int(time.time())
        url = "spPortal/internetDb/ipIntelligence/search?ip=-1&filter=" + var + "&_=" + str(end_time)
        logger.info(url)
        result = self.find_in_avc_data(tail_url=url)
        time.sleep(10)
        for entry in result:
            # self.step.genInfo("%s" % entry)
            if self.iptoint(ip1) == entry['ip_start'] and entry['name'] == var:
                self.step.genInfo("%s" % entry)
                flag += 1
                break
        assert_true(flag >= 1)

        self.step.genInfo((lab_credentials.get('ip_2880') + " ping and verfiy the AVC data in Flow Details"))
        # self.ping_application(
        #     src_tgs_name=self.src_tg_name,
        #     src_tg_ip=self.src_tg_eth1_ip,
        #     application_ip=app_ip)
        self.sendallTraffic(ping=False, url=app_ip, dst_type='internet', internet_ip=app_ip,
                            src=self.src_tg_name, http=True, src_ip=self.src_tg_eth1_ip)
        time.sleep(30)

        expected_flow_details = [{'section': 'General',
                                  'sub_section': 'Stats',
                                  'flow_field': 'Dest IP',
                                  'value': app_ip},
                                 {'section': 'General',
                                  'sub_section': 'Route',
                                  'flow_field': 'Application',
                                  'value': "%s (address-map)" % var},
                                 {'section': 'General',
                                  'sub_section': 'Route',
                                  'flow_field': 'Internet flow',
                                  'value': 'Yes'}]
        assert_true(
            self.verifyFlowDetail(
                netpk=self.netpk1,
                src=self.src_tg_eth1_ip,
                dst=app_ip,
                protocol='tcp',
                multiple_details=True,
                expected_flow_details=expected_flow_details))


    def tearDown(self):
        self.abortTraffic()

