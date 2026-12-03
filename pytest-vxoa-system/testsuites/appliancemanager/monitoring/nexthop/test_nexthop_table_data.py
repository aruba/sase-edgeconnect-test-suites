import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.nexthop,
    pytest.mark.test_nexthop_table_data
]
class TestNextHopTableData(unittest.TestCase):
    """
    Verify the table data is consistent with Rest data in Next-hop Reachability page.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_NextHopTableData(self):
        self.step.genStep("Navigate to Next-hop Reachability, and get table data from WebUI.")
        nh = NextHop()
        webui_data = nh.tb.data(columns=[nh.el['table uptime']], included=False)
        self.step.genStep("Get data from Rest API.")
        rest_data = nh.parseRest(applianceGet(nh.rest))
        self.step.genInfo("WebUI: %s. Rest: %s." % (webui_data,rest_data))
        assert_true(assertRecordsEqual(webui_data,rest_data))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
