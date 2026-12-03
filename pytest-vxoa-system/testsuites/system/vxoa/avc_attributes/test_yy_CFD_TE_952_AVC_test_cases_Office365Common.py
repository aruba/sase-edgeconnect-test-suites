import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_avc_attributes_temp import SystemVxoaAVCAttributesTemp


pytestmark = [
    pytest.mark.systemtest_avc_attributes,
    pytest.mark.test_yy_CFD_TE_952,
    pytest.mark.test_yy_CFD_TE_952_AVC_test_case_Office365Common
]
class TestsystemtestAVCAttributesTE952(SystemVxoaAVCAttributesTemp, TestCase):
    """
    VXOA-62766: TE-952 AVC test cases to be covered.
    Description:All SaaS applications should have a confidence of 80 in the address map for the Office365Common app.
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

    def test_yy_CFD_TE_952_AVC_test_case_Office365Common(self):
        self.step.genStep("All SaaS applications should have a confidence of 80 in the address map for the Office365Common app")
        end_time = int(time.time())
        url = "spPortal/internetDb/ipIntelligence/search?ip=-1&filter=Office365Common&_="+str(end_time)
        result = self.find_in_avc_data(tail_url=url)
        time.sleep(10)
        #verfiy the requirment
        for entry in result:
            #self.step.genInfo("%s" % entry)
            if entry['priority'] != 80:
                self.step.genInfo("Confidenace  -> %s " % entry)
            assert_true(entry['priority'] == 80)

    def tearDown(self):
        pass

