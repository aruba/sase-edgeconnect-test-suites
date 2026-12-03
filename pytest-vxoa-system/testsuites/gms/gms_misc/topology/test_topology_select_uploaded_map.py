import pytest
from random import randrange
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_misc,
    pytest.mark.topology,
    pytest.mark.test_topology_select_uploaded_map
]
class TestTopologySelectUploadedMap(unittest.TestCase):
    """
    Select a new image file from 'Uploaded' section of the images. Verify that it is displayed on the Topology page
    author:xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.topo =  Topology()
        menu = Menu()
        menu.open(self.topo.menu_nav[0],self.topo.menu_nav[1])

    def test_topologySelectUploadedMap(self):
        self.step.genStep("Delete uploaded maps first")
        uploaded = self.topo.getUploadedMapsList()
        if uploaded:
            self.topo.openUploadMapUiDlg()
            for mapname in uploaded:
                self.topo.delTopoMap(mapname)
            self.topo.be.button(ui_name=self.topo.el['button close'],ignore_hidden=True).click()
        
        self.step.genStep("Upload maps: jpg, jpeg, png, gif and small 50x50 image")
        maps = self.drive_data["maps"]
        self.topo.uploadMap(maps)
        Sel().refresh()
        
        time.sleep(10)        
        self.step.genStep("Select uploaded map one by one and verify the map is shown as topology background")
        uploadedmaps = self.topo.getUploadedMapsList()
        for selected in uploadedmaps:
            self.topo.selectMap(selected)
            assert_equal(selected, self.topo.getTopoBgMap())

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
