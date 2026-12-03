import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.diskmgmt,
    pytest.mark.test_diskmgmt_rest_data
]
class TestDiskManagememtRestData(unittest.TestCase):
    """
    Verify the data is correct in Disk Management page
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_DiskManagememtRestData(self):
        dm = DiskMgmt()
        self.step.genStep("Verify the table data is consistent with REST API.")
        webui_table = dm.tb.data()
        rest = dm.parseDiskRest()
        rest_table = rest['table']
        self.step.genInfo("WebUI table: %s. Rest table: %s." % (webui_table, rest_table))
        assert_true(assertRecordsEqual(webui_table, rest_table))
        self.step.genStep("Verify the image is consistent with REST API.")
        webui_image = dm.be.icon(attr=dm.el['icon image']).loc.get_attribute('src')
        rest_image = rest['image']
        self.step.genInfo("WebUI image: %s. Rest image: %s." % (webui_image, rest_image))
        assert_true(rest_image in webui_image)
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
