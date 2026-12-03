import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_avc_attributes_temp import SystemVxoaAVCAttributesTemp


pytestmark = [
    pytest.mark.systemtest_avc_attributes,
    pytest.mark.test_yy_CFD_TE_952,
    pytest.mark.test_yy_CFD_TE_952_AVC_test_case_salesforce
]
class TestsystemtestAVCAttributesTE952salesforce(SystemVxoaAVCAttributesTemp, TestCase):
    """
    VXOA-62767: TE-952 AVC test cases to be covered.
    Description: <redacted-ip>/24 subnet should be present in the address map for the salesforce application.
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

    def test_yy_CFD_TE_952_AVC_test_case_salesforce(self):
        self.step.genStep((lab_credentials.get('ip_3109') + "/24 subnet should be present in the address map for the salesforce application"))
        ip1 = self.drive_data['salesforce'][0]
        ip2 = self.drive_data['salesforce'][1]
        flag = 0
        var =  self.drive_data['salesforce'][2]
        end_time = int(time.time())
        url = "spPortal/internetDb/ipIntelligence/search?ip=-1&filter="+var+"&_="+str(end_time)
        logger.info(url)
        result = self.find_in_avc_data(tail_url=url)
        time.sleep(10)
        for entry in result:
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

    def tearDown(self):
        pass

