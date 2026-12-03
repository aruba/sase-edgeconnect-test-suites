import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.confappgroup,
    pytest.mark.test_confappgroup_data,
    pytest.mark.skip()
]
class TestConfAppGroupData(unittest.TestCase):
    """
    Verify the table data of Application Groups
    author: jlin
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_confappgroup_data(self):
        self.page = ConfAppGroup()
        self.step.genStep('Get table data from WebUI')
        webui_data = self.page.getAGTable()
        self.step.genStep('Get data from REST API')
        rest_data = self.page.parseAGRest()
        assert_true(assertRecordsEqual(webui_data, rest_data))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
