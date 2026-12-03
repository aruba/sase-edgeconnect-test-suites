import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_avc_attributes_temp import SystemVxoaAVCAttributesTemp


pytestmark = [
    pytest.mark.systemtest_avc_attributes,
    pytest.mark.test_yy_CFD_TE_952,
    pytest.mark.test_yy_CFD_TE_952_AVC_test_case_bloomberg
]
class TestsystemtestAVCAttributesTE952bloomberg(SystemVxoaAVCAttributesTemp, TestCase):
    """
    VXOA-62768: TE-952 AVC test cases to be covered.
    Description: <redacted-ip> & <redacted-ip> should be added for bloomberg application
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

    def test_yy_CFD_TE_952_AVC_test_case_bloomberg(self):
        self.step.genStep((lab_credentials.get('ip_3110') + " & " + lab_credentials.get('ip_2604') + " should be added for bloomberg application"))
        ip1 = self.drive_data['bloomberg'][0]
        ip2 = self.drive_data['bloomberg'][1]
        app_ip = self.drive_data['bloomberg'][2]
        flag = 0
        var = self.drive_data['bloomberg'][3]
        end_time = int(time.time())
        url = "spPortal/internetDb/ipIntelligence/search?ip=-1&filter="+var+"&_="+str(end_time)
        logger.info(url)
        result = self.find_in_avc_data(tail_url=url)
        time.sleep(10)
        for entry in result:
            #self.step.genInfo("%s" % entry)
            if self.iptoint(ip1) == entry['ip_start'] and entry['name'] == var:
                self.step.genInfo("%s" % entry)
                flag +=1
                if flag == 2:
                    break
            elif self.iptoint(ip2) == entry['ip_start'] and entry['name'] == var:
                self.step.genInfo("%s" % entry)
                flag +=1
                if flag == 2:
                    break
        assert_true(flag ==2)
        self.step.genInfo(("ping " + lab_credentials.get('ip_2605') + " and verfiy the AVC data in Flow Details"))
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

